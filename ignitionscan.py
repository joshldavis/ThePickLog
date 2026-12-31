#!/usr/bin/env python3
"""
ThePickLog — daily logger / grader (v0.2, personal paper-trading tool)
=======================================================================
Implements Part 1 (pick log) and Part 2 (cost-honest grading) of
VALIDATION-PLAN.md.

DATA SOURCE: Yahoo Finance via the `yfinance` library. No API key needed,
and unlike the FMP free tier it covers low-float / small-cap names with real
public float and daily history. (FMP free is large-cap-only; revisit a paid
feed when this becomes a real product — see VALIDATION-PLAN.md.)

COMMANDS
  scan    Pull the universe, score each name, append an IMMUTABLE row to picks.csv.
  grade   For picks >= GRADE_AFTER_DAYS old, compute realizable (cost-net) returns -> outcomes.csv.
  report  Print the A/B/C/D tier table from graded picks.
  demo    Run on bundled sample data with no network.

TYPICAL USE (paper trading yourself)
  python3 ignitionscan.py scan      # each market morning
  python3 ignitionscan.py grade     # each evening
  python3 ignitionscan.py report    # weekly
  (Or let the included GitHub Action run it automatically — see README.md.)

SETUP:  pip install yfinance
NOTHING HERE IS INVESTMENT ADVICE. The model is unvalidated until report says otherwise.
"""

import argparse, csv, os, sys, uuid, statistics, time
import math
from datetime import datetime, timedelta, timezone
# One shared definition of "before the open" — see market_time.py and the
# 2026-08-04 late-cohort correction in AUDIT_LOG.md.
from market_time import pre_open_guard, before_scan_floor, is_session, trading_date_et, sessions_between
from quote_integrity import (is_stale_candidate, stale_quote_ids,
                             is_corporate_action, scale_mismatch_ids,
                             scale_preflight, PREFLIGHT_FIELDS)
from collections import defaultdict

MODEL_VERSION = "v0.2-yf"
# v0.3 (H-UNIV1, registered 2026-07-08): market-wide criteria-defined universe via
# Alpaca screener (universe.py). Separate cohort tag — the v0.2 fixed-16 record is a
# CLOSED COHORT and every existing hypothesis/gate reads v0.2 rows only.
MODEL_VERSION_V3_PREFIX = "v0.3"   # full tag = v0.3-<source>, e.g. v0.3-yf (free) / v0.3-alpaca (SIP)
HERE = os.path.dirname(os.path.abspath(__file__))
PICKS_CSV    = os.path.join(HERE, "picks.csv")
OUTCOMES_CSV = os.path.join(HERE, "outcomes.csv")
PATHS_CSV    = os.path.join(HERE, "paths.csv")
EDGAR_SNAPSHOT_CSV = os.path.join(HERE, "edgar_snapshot.csv")  # forward-only Group-B + quality sidecar
CANDIDATES_CSV = os.path.join(HERE, "candidates.csv")  # v0.3 control pool (H-CTRL)

CONFIG = {
    "UNIVERSE": ["BJDX","MASK","SUGP","GCDT","CODX","VMAR","PW","NCT","HKIT",
                 "IOTR","SVRN","RKDA","BNZI","CUPR","ATPC","JAGX"],
    "WEIGHTS":  {"float":0.30, "rvol":0.35, "gap":0.25, "price":0.10},  # sum=1
    "FILTERS":  {"price_min":0.50, "price_max":10.0, "float_max_m":50.0},
    "WATCH_LEVEL_PCT": 0.20,
    "COST_HAIRCUT_PCT": 2.0,
    "GRADE_AFTER_DAYS": 5,
    "CAPTURE_EDGAR": True,   # forward-only SEC-EDGAR Group-B + quality snapshot (non-fatal)
}

PICK_FIELDS = [
    "pick_id","published_at","trading_date","model_version",
    "ticker","price_at_screen","float_shares","rvol","gap_pct",
    "float_score","rvol_score","gap_score","price_score","score","tier","watch_level",
    "catalyst_type","dilution_flag","short_interest_pct","market_regime",
]
CANDIDATE_FIELDS = [
    "candidate_id","captured_at","trading_date","model_version",
    "ticker","price_at_screen","prev_close","day_volume","gap_pct","rvol","float_shares",
    "score","tier","eligible","published","pick_id",
]
OUTCOME_FIELDS = [
    "pick_id","ticker","trading_date","graded_at",
    "entry_open","same_day_close",
    "ret_open_close_net","ret_open_5dclose_net","mfe_5d","mae_5d","win","note",
]
# Immutable daily-OHLC path of each graded pick (entry session + 5 sessions). Captured at
# grade time so the exit-rule study (exit_sim.py) is reproducible from COMMITTED data rather
# than re-fetching Yahoo (which can silently revise history) — i.e. so a stranger can verify
# the exit numbers from the record alone. Daily (not intraday) on purpose: intraday history
# expires ~60 days on Yahoo and isn't reproducible, which would break the verifiability standard.
PATH_FIELDS = [
    "pick_id","ticker","trading_date","session_idx","bar_date",
    "open","high","low","close","volume",
]

def clamp(x, lo, hi): return max(lo, min(hi, x))

# ----------------------------------------------------------------------------- scoring
def float_score(float_m):
    fmax = CONFIG["FILTERS"]["float_max_m"]
    if float_m <= 3: return 100.0
    if float_m >= fmax: return 0.0
    return clamp(100*(1-(float_m-3)/(fmax-3)), 0, 100)
def rvol_score(rvol):  return clamp((rvol/10)*100, 0, 100)
def gap_score(gap):    return clamp((abs(gap)/20)*100, 0, 100)
def price_score(p):
    lo, hi = CONFIG["FILTERS"]["price_min"], CONFIG["FILTERS"]["price_max"]
    if lo <= p <= hi: return 100.0
    if p < lo: return clamp((p/lo)*100, 0, 100)
    return clamp(100-(p-hi)*8, 0, 100)
def tier_of(s): return "A" if s>=75 else "B" if s>=60 else "C" if s>=45 else "D"

def score_inputs(price, prev, vol, avg, float_shares):
    float_m = (float_shares or 0)/1e6
    rvol = (vol/avg) if avg else 0.0
    gap  = ((price-prev)/prev*100) if prev else 0.0
    w = CONFIG["WEIGHTS"]
    fs, rs, gs, ps = float_score(float_m), rvol_score(rvol), gap_score(gap), price_score(price)
    score = fs*w["float"] + rs*w["rvol"] + gs*w["gap"] + ps*w["price"]
    return {
        "price_at_screen": round(price,4), "float_shares": int(float_shares or 0),
        "rvol": round(rvol,2), "gap_pct": round(gap,2),
        "float_score": round(fs,1), "rvol_score": round(rs,1),
        "gap_score": round(gs,1), "price_score": round(ps,1),
        "score": round(score,1), "tier": tier_of(score),
        "watch_level": round(price*(1+CONFIG["WATCH_LEVEL_PCT"]),4),
    }

# ----------------------------------------------------------------------------- yahoo data
def _yf():
    try:
        import yfinance as yf
        return yf
    except ImportError:
        sys.exit("yfinance not installed. Run:  pip install yfinance")

def fetch_one(yf, symbol, retries=3):
    """Return dict of price/prev/vol/avg/float for a symbol, or None.
    yfinance .info is intermittently throttled on CI, so retry with backoff."""
    info = None
    for attempt in range(retries):
        try:
            info = yf.Ticker(symbol).info
            if info and (info.get("regularMarketPrice") or info.get("currentPrice")):
                break
        except Exception:
            if attempt == retries - 1:
                raise
        time.sleep(1.5 * (attempt + 1))  # 1.5s, 3s, 4.5s backoff
    if not info:
        return None
    price = info.get("regularMarketPrice") or info.get("currentPrice")
    prev  = info.get("regularMarketPreviousClose") or info.get("previousClose")
    vol   = info.get("regularMarketVolume") or info.get("volume")
    avg   = info.get("averageVolume") or info.get("averageDailyVolume3Month") or info.get("averageVolume10days")
    flt   = info.get("floatShares") or info.get("sharesOutstanding")
    if price is None:
        return None
    # Group B instrumentation (captured, NOT scored — see VALIDATION-PLAN.md Part 1).
    # Pulled from the .info dict we already fetched above, so this adds ZERO extra
    # network calls / throttle risk. Short interest is the one Group-B variable Yahoo
    # exposes for free; catalyst_type and dilution_flag still need other feeds.
    si  = info.get("shortPercentOfFloat")
    si_pct = round(si*100, 2) if isinstance(si, (int, float)) else ""
    return {"symbol":symbol, "price":float(price), "prev":float(prev or 0),
            "vol":float(vol or 0), "avg":float(avg or 0), "float_shares":int(flt or 0),
            "short_interest_pct": si_pct}

def market_regime(yf):
    try:
        info = yf.Ticker("SPY").info
        p, pc = info.get("regularMarketPrice"), info.get("regularMarketPreviousClose")
        chg = (p-pc)/pc*100 if (p and pc) else 0
        return "risk-on" if chg > 0.3 else "risk-off" if chg < -0.3 else "neutral"
    except Exception:
        return "unknown"

# ----------------------------------------------------------------------------- csv io
def ensure_csv(path, fields):
    if not os.path.exists(path):
        with open(path,"w",newline="") as f: csv.DictWriter(f,fieldnames=fields).writeheader()
def append_row(path, fields, row):
    ensure_csv(path, fields)
    with open(path,"a",newline="") as f: csv.DictWriter(f,fieldnames=fields).writerow(row)
def read_rows(path):
    if not os.path.exists(path): return []
    with open(path,newline="") as f: return list(csv.DictReader(f))

# ----------------------------------------------------------------------------- commands
# NYSE full-day closures. Weekends are already excluded by the cron (Mon-Fri); this catches
# weekday holidays. Moved into market_time.py on 2026-08-29 so the watchdog can consult the
# SAME calendar (it now asserts the log contains the last completed session, which requires
# knowing which days were sessions). Re-exported here because the scanner's stale/duplicate-quote
# guard message refers to it by name. That guard remains the SOURCE-AGNOSTIC backstop for anything
# the list misses (future years, half days, feed outages): on a closed market the feed returns the
# prior session's quotes unchanged — exactly the bug that logged a phantom 2026-06-19 (Juneteenth)
# cohort identical to the 06-22 session.
from market_time import NYSE_HOLIDAYS


def _is_stale_duplicate_scan(today, rows):
    """Phantom-scan detector. A closed market / frozen feed returns the previous session's
    quotes unchanged, so if today's screen is a near-exact price clone of the most recently
    logged session, it is not a real scan. Returns (is_stale: bool, detail: str)."""
    prior = read_rows(PICKS_CSV)
    dates = [r["trading_date"] for r in prior if r.get("trading_date") and r["trading_date"] < today]
    if not dates:
        return False, ""
    last_date = max(dates)
    last_px = {r["ticker"]: r["price_at_screen"] for r in prior if r["trading_date"] == last_date}
    overlap = [s for s in rows if s["ticker"] in last_px]
    if len(overlap) < 3:
        return False, ""
    def same(a, b):
        try:
            return abs(float(a) - float(b)) < 1e-9
        except (TypeError, ValueError):
            return False
    ident = [s["ticker"] for s in overlap if same(s["price_at_screen"], last_px[s["ticker"]])]
    if len(ident) / len(overlap) >= 0.8:
        return True, f"{len(ident)}/{len(overlap)} quotes byte-identical to last session {last_date}"
    return False, ""


def cmd_record_failure():
    """Record a scan that failed for a reason OTHER than the pre-open gate.

    Until now the only lost session the public record could EXPLAIN was a late
    dispatch: the gate wrote a skipped_sessions row and exited loudly. Every other
    failure — a throttled feed, an unhandled exception, a bad deploy — produced a red
    run and a missing session with no public trace at all, readable only by someone
    with repo access. On 2026-09-03 that cost a full day of diagnosis: two dispatches
    landed INSIDE the pre-open window, the scan died in seconds, and the reason was
    unreadable because GitHub gates run logs behind a login.

    A session lost to a broken scanner is exactly as absent from the record as one
    lost to a late cron. It belongs in the same ledger, on the same terms. Reads the
    captured scan output from $SCAN_LOG; never raises, because this runs on the
    failure path and must not mask the failure it is describing.
    """
    try:
        today = trading_date_et()
        if not is_session(today):
            print(f"{today} is not a trading day — nothing to record.")
            return
        if today in {r.get("trading_date") for r in read_rows(SKIPPED_CSV)}:
            print(f"{today} is already in {os.path.basename(SKIPPED_CSV)} — leaving it alone.")
            return
        detail, path = "", os.environ.get("SCAN_LOG", "")
        if path and os.path.exists(path):
            try:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    lines = [l.strip() for l in fh.read().splitlines() if l.strip()]
                keys = ("ERROR", "Error", "Traceback", "Exception", "error:")
                hits = [l for l in lines if any(k in l for k in keys)]
                detail = (hits[-1] if hits else (lines[-1] if lines else ""))[:400]
            except Exception as e:
                detail = f"(scan log unreadable: {type(e).__name__})"
        record_skipped_session(
            today,
            detail or "scan failed with no captured output",
            reason="scan error")
    except Exception as e:                      # never mask the real failure
        print(f"record-failure bookkeeping failed ({type(e).__name__}) — ignored.")


def cmd_gate_check():
    """Decide, before any scan runs, whether this dispatch may log a cohort.

    Prints exactly one line:
      gate=ok           the scan may proceed
      gate=notrading    weekend or NYSE holiday - nothing owed, no ledger row
      gate=early        before the 06:00 ET floor - clean no-op, a later rung will scan
      gate=refused      at or past the 09:20 ET cutoff - session lost, ledger row written

    Always exits 0. A refusal is a fact about the clock, not a failure of this
    program: the workflow turns it into a skipped session plus a deliberate
    dead-man's-switch failure, rather than a red build that says nothing about
    whether the scanner works. The gate itself is unchanged and is still enforced
    independently inside cmd_scan(), which remains the load-bearing check.
    """
    today = trading_date_et()   # market time, not the CI runner's clock
    if today in NYSE_HOLIDAYS or not is_session(today):
        print("gate=notrading")
        return
    early, why_early = before_scan_floor(today)
    if early:
        print(f"gate=early  {why_early}")
        return
    blocked, why = pre_open_guard(today)
    if blocked:
        record_skipped_session(today, why)
        print(f"gate=refused  {why}")
        return
    print("gate=ok")


def cmd_scan(sample=False):
    today = trading_date_et()   # market time, not the CI runner's clock
    now_iso = datetime.now(timezone.utc).isoformat()
    f = CONFIG["FILTERS"]
    rows = []
    if sample:
        regime = "sample"
        for q in SAMPLE_QUOTES:
            s = score_inputs(q["price"], q["prev"], q["vol"], q["avg"], q["float_shares"])
            s["ticker"] = q["symbol"]; rows.append(s)
    else:
        if today in NYSE_HOLIDAYS:
            # Known market closure: clean no-op (exit 0), not a failure. Logging nothing is
            # correct — a closed day must NOT produce a screen (cf. the 2026-06-19 phantom bug).
            print(f"Market holiday ({today}) — NYSE closed. No scan; nothing logged.")
            return

        # HARD PRE-OPEN GATE (added 2026-08-04 after the late-cohort correction).
        # GitHub Actions cron is best-effort and drifted past the opening bell on 7
        # occasions before anyone noticed. The entire record rests on picks being
        # written down before the outcome could be known, so a late run must produce
        # NOTHING rather than a cohort that quietly contaminates the headline.
        # NOT A TRADING DAY (added 2026-09-02). NYSE_HOLIDAYS above catches weekday
        # closures, but weekends were excluded only by the cron's `1-5` day field. An
        # EXTERNAL trigger can now dispatch this workflow on any day, so the scanner
        # enforces the calendar itself instead of trusting whoever called it.
        if not is_session(today):
            print(f"{today} is not a trading day — no scan; nothing logged.")
            return
        
        # SCAN-WINDOW FLOOR (added 2026-09-02). The cron ladder can dispatch at 03:00 ET
        # on the days GitHub is punctual, and pre-market quotes do not exist that early.
        # This is a clean no-op, NOT a refusal: nothing is lost and a later rung will run
        # the scan, so it must never write a skipped-session row. See market_time.SCAN_FLOOR.
        early, why_early = before_scan_floor(today)
        if early:
            print(f"Too early — {why_early}. Nothing logged; a later dispatch will scan.")
            return
        
        blocked, why = pre_open_guard(today)
        if blocked:
            record_skipped_session(today, why)
            sys.exit(f"ERROR: refusing to scan — {why}. A pick logged at or after the "
                     f"opening auction cannot be graded against that session's open, so "
                     f"no rows were written. Re-run before the bell, or skip the session.")

        yf = _yf()
        regime = market_regime(yf)
        fetched = 0
        si_by_sym = {}  # Group B: short interest captured at scan time, keyed by ticker
        for sym in CONFIG["UNIVERSE"]:
            try:
                q = fetch_one(yf, sym)
                if not q: print(f"  skip {sym}: no price"); continue
                fetched += 1
                s = score_inputs(q["price"], q["prev"], q["vol"], q["avg"], q["float_shares"])
                s["ticker"] = sym; rows.append(s)
                si_by_sym[sym] = q.get("short_interest_pct", "")
                time.sleep(0.4)  # be gentle with Yahoo
            except Exception as e:
                print(f"  skip {sym}: {type(e).__name__} {str(e)[:80]}")
        # Total data outage → fail loudly so the run is flagged, not a silent gap.
        if fetched == 0:
            sys.exit("ERROR: data feed returned nothing for the entire universe "
                     "(likely throttled). No picks logged for today — run will be marked failed.")
    rows = [s for s in rows if f["price_min"] <= s["price_at_screen"] <= f["price_max"]]
    rows.sort(key=lambda s: s["score"], reverse=True)

    print(f"\n{today}  |  {len(rows)} names screened  |  regime: {regime}")
    print(f"{'TICK':<7}{'TIER':<5}{'SCORE':>6}{'PRICE':>9}{'GAP%':>8}{'RVOL':>7}{'FLOAT':>10}{'WATCH':>9}")
    for s in rows:
        print(f"{s['ticker']:<7}{s['tier']:<5}{s['score']:>6.1f}{s['price_at_screen']:>9.2f}"
              f"{s['gap_pct']:>7.1f}%{s['rvol']:>6.1f}x{s['float_shares']/1e6:>9.2f}M{s['watch_level']:>9.2f}")

    if sample:
        print("\n(SAMPLE mode — nothing written.)"); return
    # Phantom-scan backstop: if the feed handed back the prior session's quotes unchanged
    # (closed market not in NYSE_HOLIDAYS, or a frozen data source), fail LOUDLY and log
    # nothing rather than recording a fake screen. This would have caught the 06-19 cohort.
    stale, detail = _is_stale_duplicate_scan(today, rows)
    if stale:
        sys.exit(f"ERROR: stale/duplicate feed — {detail}. Likely a market holiday or frozen "
                 f"data source. No picks logged for {today}; run flagged failed so it is caught. "
                 "(If this is a known closure, add the date to NYSE_HOLIDAYS.)")
    # Dedupe guard: never log the same ticker twice for the same trading date
    # (e.g. a manual run after the scheduled run must not double-count picks).
    # Scoped to the v0.2 cohort: a legacy name may legitimately ALSO qualify in the
    # market-wide v0.3 scan the same day — each cohort's log must stay complete on
    # its own terms (H-UNIV1), so cross-version rows never suppress each other.
    already = {(r["ticker"], r["trading_date"]) for r in read_rows(PICKS_CSV)
               if (r.get("model_version") or "").startswith("v0.2")}
    skipped = [s["ticker"] for s in rows if (s["ticker"], today) in already]
    rows = [s for s in rows if (s["ticker"], today) not in already]
    if skipped:
        print(f"Dedupe guard: skipped {len(skipped)} already-logged picks for {today}: {', '.join(skipped)}")
    # FROZEN-QUOTE GUARD (added 2026-08-29). The cohort-level phantom detector below
    # compares the WHOLE screen to the prior session, so it catches a dead feed but is
    # blind to a single dead ticker inside a live cohort: the other 23 names moved, so
    # the cohort looks fine. BNZI slipped through exactly that way for 13 sessions —
    # halted, Yahoo returning its last quote forever, gap printing 0.00% every day,
    # and a new pick logged each session off a price that no longer existed. A quote
    # that has not moved since we last screened it is not a screen. See
    # quote_integrity.py and AUDIT_LOG.md 2026-08-29.
    # NON-FATAL BY CONSTRUCTION (2026-09-03). This is a HYGIENE filter — it removes
    # candidates whose quote has not moved. On 09-03 it raised AttributeError on the
    # first candidate and destroyed a complete, timely, 14-name screen taken at 07:57
    # ET: a session lost not to a bad quote, but to a bug in the thing checking the
    # quotes. A guard that ADDS safety must never be able to SUBTRACT availability.
    # If it cannot run, log the cohort and say so loudly; the cohort-level phantom
    # detector above is still the backstop for a genuinely dead feed, and the derived
    # exclusion re-applies at read time from the public CSV anyway.
    _prior_all = read_rows(PICKS_CSV)
    try:
        frozen = [s for s in rows if is_stale_candidate(s["ticker"], s, _prior_all)]
    except Exception as e:
        frozen = []
        print(f"WARNING: frozen-quote guard failed ({type(e).__name__}: {e}) — cohort "
              f"logged UNFILTERED; phantom-scan backstop and read-time exclusion still apply.")
    # CORPORATE-ACTION GUARD (2026-09-12). A stale SCALE passes every staleness test:
    # VMAR reverse-split ~1:10 on 08-18, our feed did not follow, and for seven graded
    # sessions we screened a $0.67-0.72 price against a stock opening at $6.48-7.56. The
    # frozen-quote guard saw nothing wrong — correctly, the price was CHANGING, just on a
    # scale that no longer existed. The signature was in our own CSV the whole time: on
    # 08-26 the float divided by ten while the price did not, so that row screened a 227K
    # float against a $0.72 price and the score rewards exactly that combination.
    # Non-fatal for the same reason as the guard above.
    try:
        rescaled = []
        for s in rows:
            hit, why = is_corporate_action(s["ticker"], s, _prior_all)
            if hit:
                rescaled.append((s, why))
        # WARN ONLY — do NOT drop. Replayed over the live log this signal fires 11 times
        # against one genuine defect, because reported float is revised between sessions
        # on these names. Dropping on it would be a selection distortion: the same harm
        # class as the contamination it looks for. The precise instrument is the read-time
        # scale exclusion, which reconciles against entry_open and has no false positives.
        for r, why in rescaled:
            print(f"NOTE: possible feed-scale disagreement on {r['ticker']} — {why}")
    except Exception as e:
        print(f"WARNING: corporate-action guard failed ({type(e).__name__}: {e}) — "
              f"cohort logged UNFILTERED; the read-time scale exclusion still applies.")
    if frozen:
        rows = [s for s in rows if s not in frozen]
        print(f"Frozen-quote guard: dropped {len(frozen)} candidate(s) whose quote has not "
              f"moved since the last screen: {', '.join(s['ticker'] for s in frozen)}")
    # Forward-only SEC-EDGAR enrichment: dilution_flag/catalyst_type (into the existing
    # picks.csv columns, like short_interest did) + a quality snapshot into a sidecar so
    # Finding B stays testable OOS. NON-FATAL: if edgar_lens or SEC is unavailable, every
    # field degrades to blank and picks still log exactly as before.
    edgar_mod = None
    if CONFIG.get("CAPTURE_EDGAR", True):
        try:
            import edgar_lens as edgar_mod
        except Exception as e:
            print(f"  edgar_lens unavailable — Group-B capture skipped: {type(e).__name__} {str(e)[:60]}")

    published = []
    for s in rows:
        pid = str(uuid.uuid4())
        published.append((pid, s))
        snap = {}
        if edgar_mod:
            try:
                snap = edgar_mod.snapshot(s["ticker"], today)
            except Exception as e:
                snap = {"snapshot_note": f"{type(e).__name__}:{str(e)[:40]}"}
        append_row(PICKS_CSV, PICK_FIELDS, {
            "pick_id":pid, "published_at":now_iso, "trading_date":today,
            "model_version":MODEL_VERSION, **s,
            "catalyst_type": snap.get("catalyst_type", ""), "dilution_flag": snap.get("dilution_flag", ""),
            "short_interest_pct": si_by_sym.get(s["ticker"], ""), "market_regime":regime,
        })
        if snap and edgar_mod:
            row = {k: snap.get(k, "") for k in edgar_mod.SNAPSHOT_FIELDS}
            row.update({"pick_id":pid, "ticker":s["ticker"], "trading_date":today, "captured_at":now_iso})
            append_row(EDGAR_SNAPSHOT_CSV, edgar_mod.SNAPSHOT_FIELDS, row)
    print(f"\nLogged {len(rows)} picks -> {PICKS_CSV}")
    record_scale_preflight(yf, published, today, MODEL_VERSION)   # shadow: after the write

def cmd_scan_market():
    """v0.3 market-wide scan (H-UNIV1, registered 2026-07-08). Criteria-defined
    universe via universe.py (Alpaca screener), scored with the UNCHANGED v0.2
    formula, top-10 published to picks.csv as model_version v0.3-alpaca. EVERY
    screened candidate (eligible or not, published or not) is logged to
    candidates.csv — the eligible-but-unpublished names are H-CTRL's forward-only
    control pool. Loud failure on any data problem; never touches the v0.2 cohort."""
    import universe
    today = trading_date_et()   # market time, not the CI runner's clock
    now_iso = datetime.now(timezone.utc).isoformat()
    if today in NYSE_HOLIDAYS:
        print(f"Market holiday ({today}) — NYSE closed. No v0.3 scan; nothing logged.")
        return

    # HARD PRE-OPEN GATE (added 2026-08-04 after the late-cohort correction).
    # GitHub Actions cron is best-effort and drifted past the opening bell on 7
    # occasions before anyone noticed. The entire record rests on picks being
    # written down before the outcome could be known, so a late run must produce
    # NOTHING rather than a cohort that quietly contaminates the headline.
    # NOT A TRADING DAY (added 2026-09-02). NYSE_HOLIDAYS above catches weekday
    # closures, but weekends were excluded only by the cron's `1-5` day field. An
    # EXTERNAL trigger can now dispatch this workflow on any day, so the scanner
    # enforces the calendar itself instead of trusting whoever called it.
    if not is_session(today):
        print(f"{today} is not a trading day — no scan; nothing logged.")
        return
    
    # SCAN-WINDOW FLOOR (added 2026-09-02). The cron ladder can dispatch at 03:00 ET
    # on the days GitHub is punctual, and pre-market quotes do not exist that early.
    # This is a clean no-op, NOT a refusal: nothing is lost and a later rung will run
    # the scan, so it must never write a skipped-session row. See market_time.SCAN_FLOOR.
    early, why_early = before_scan_floor(today)
    if early:
        print(f"Too early — {why_early}. Nothing logged; a later dispatch will scan.")
        return
    
    blocked, why = pre_open_guard(today)
    if blocked:
        record_skipped_session(today, why)
        sys.exit(f"ERROR: refusing to scan — {why}. A pick logged at or after the "
             f"opening auction cannot be graded against that session's open, so "
             f"no rows were written. Re-run before the bell, or skip the session.")


    yf = _yf()  # regime read stays identical to v0.2 (same SPY rule, same source)
    regime = market_regime(yf)
    candidates, src_tag = universe.discover(score_inputs)
    model_version = f"{MODEL_VERSION_V3_PREFIX}-{src_tag}"

    eligible = sorted((c for c in candidates if c["eligible"] == ""),
                      key=lambda c: c.get("score", 0), reverse=True)
    to_publish = eligible[:universe.GATES["max_published"]]

    # Stale-feed backstop, v0.3-scoped: if today's would-be picks are byte-identical
    # in price to the last v0.3 session (closed market / frozen feed), log nothing.
    prior_v3 = [r for r in read_rows(PICKS_CSV)
                if (r.get("model_version") or "").startswith("v0.3")]
    dates = [r["trading_date"] for r in prior_v3 if r["trading_date"] < today]
    if dates:
        last_date = max(dates)
        last_px = {r["ticker"]: r["price_at_screen"] for r in prior_v3
                   if r["trading_date"] == last_date}
        overlap = [c for c in to_publish if c["ticker"] in last_px]
        same = [c for c in overlap
                if abs(float(c["price_at_screen"]) - float(last_px[c["ticker"]])) < 1e-9]
        if len(overlap) >= 3 and len(same) / len(overlap) >= 0.8:
            sys.exit(f"ERROR: stale/duplicate v0.3 feed — {len(same)}/{len(overlap)} "
                     f"quotes identical to {last_date}. Nothing logged; run flagged failed.")

    # Dedupe within the v0.3 cohort only (see the v0.2 guard note above).
    already = {(r["ticker"], r["trading_date"]) for r in prior_v3}
    to_publish = [c for c in to_publish if (c["ticker"], today) not in already]

    # PER-TICKER FROZEN-QUOTE GUARD, v0.3 PATH (2026-12-08). The cohort-level check
    # above only catches a WHOLE feed that froze. It can't see one dead ticker inside a
    # live cohort, and that is exactly how PBK got through: tier A five sessions running
    # (2026-11-30 -> 12-04) at price 1.926, gap +2240.22%, float 3,006,793, all
    # byte-identical, with only RVOL drifting (the HKIT shape, rule B). Alpaca rejected
    # the paper entry with "asset PBK is not active". The v0.2 path has run
    # is_stale_candidate since 2026-08-29 (on 12-01 it dropped HKIT and BNZI); this path
    # never did. The read-time seal still caught all five rows, so no figure moved, but
    # four of them should never have been published.
    #
    # Compared against EVERY earlier session in picks.csv, any model version, like
    # v0.2, but NOT against today's rows. The v0.2 path has just logged today's cohort
    # off the same quotes, and the same stock-day in both cohorts is by design
    # (H-UNIV1), so matching today would wrongly drop live names. Applied after the
    # top-N cut with no backfill, the same as v0.2: a frozen name is removed, never
    # replaced by the next one down. Its candidates.csv row records why. Non-fatal for
    # the same reason as the v0.2 guard: a hygiene filter must never cost a session.
    try:
        _prior_sessions = [r for r in read_rows(PICKS_CSV)
                           if (r.get("trading_date") or "") < today]
        frozen_v3 = [c for c in to_publish
                     if is_stale_candidate(c["ticker"], c, _prior_sessions)]
    except Exception as e:
        frozen_v3 = []
        print(f"WARNING: v0.3 frozen-quote guard failed ({type(e).__name__}: {e}) — "
              f"cohort logged UNFILTERED; the read-time exclusion still applies.")
    if frozen_v3:
        for c in frozen_v3:
            c["eligible"] = "frozen-quote"
        to_publish = [c for c in to_publish if c not in frozen_v3]
        print(f"Frozen-quote guard (v0.3): dropped {len(frozen_v3)} candidate(s) whose quote "
              f"has not moved since an earlier screen: {', '.join(c['ticker'] for c in frozen_v3)}")
    cand_logged = {(r["ticker"], r["trading_date"]) for r in read_rows(CANDIDATES_CSV)}

    edgar_mod = None
    if CONFIG.get("CAPTURE_EDGAR", True):
        try:
            import edgar_lens as edgar_mod
        except Exception as e:
            print(f"  edgar_lens unavailable — Group-B capture skipped: {type(e).__name__} {str(e)[:60]}")

    published_ids = {}
    for c in to_publish:
        pid = str(uuid.uuid4())
        published_ids[c["ticker"]] = pid
        snap = {}
        if edgar_mod:
            try:
                snap = edgar_mod.snapshot(c["ticker"], today)
            except Exception as e:
                snap = {"snapshot_note": f"{type(e).__name__}:{str(e)[:40]}"}
        append_row(PICKS_CSV, PICK_FIELDS, {
            "pick_id": pid, "published_at": now_iso, "trading_date": today,
            "model_version": model_version,
            **{k: c[k] for k in ("price_at_screen","float_shares","rvol","gap_pct",
                                  "float_score","rvol_score","gap_score","price_score",
                                  "score","tier","watch_level")},
            "ticker": c["ticker"],
            "catalyst_type": snap.get("catalyst_type", ""),
            "dilution_flag": snap.get("dilution_flag", ""),
            "short_interest_pct": c.get("short_interest_pct", ""), "market_regime": regime,
        })
        if snap and edgar_mod:
            row = {k: snap.get(k, "") for k in edgar_mod.SNAPSHOT_FIELDS}
            row.update({"pick_id": pid, "ticker": c["ticker"], "trading_date": today,
                        "captured_at": now_iso})
            append_row(EDGAR_SNAPSHOT_CSV, edgar_mod.SNAPSHOT_FIELDS, row)

    n_cand = 0
    for c in candidates:
        if (c["ticker"], today) in cand_logged:
            continue
        append_row(CANDIDATES_CSV, CANDIDATE_FIELDS, {
            "candidate_id": str(uuid.uuid4()), "captured_at": now_iso,
            "trading_date": today, "model_version": model_version,
            "ticker": c["ticker"], "price_at_screen": c.get("price_at_screen") or c.get("price"),
            "prev_close": c.get("prev"), "day_volume": c.get("vol"),
            "gap_pct": c.get("gap_pct"), "rvol": c.get("rvol"),
            "float_shares": c.get("float_shares"),
            "score": c.get("score", ""), "tier": c.get("tier", ""),
            "eligible": c["eligible"] or "yes",
            "published": "1" if c["ticker"] in published_ids else "0",
            "pick_id": published_ids.get(c["ticker"], ""),
        })
        n_cand += 1

    print(f"\n{today} {model_version} | {len(candidates)} screened | "
          f"{len(eligible)} eligible | {len(to_publish)} published | regime: {regime}")
    for c in to_publish:
        print(f"  {c['ticker']:<7}{c['tier']:<3}{c['score']:>6.1f}  px {c['price_at_screen']}"
              f"  gap {c['gap_pct']}%  rvol {c['rvol']}  float {c['float_shares']/1e6:.1f}M")
    print(f"Logged {len(to_publish)} picks -> {PICKS_CSV}; {n_cand} candidates -> {CANDIDATES_CSV}")
    record_scale_preflight(yf, [(published_ids[c["ticker"]], c) for c in to_publish],
                           today, model_version)   # shadow: after the write


# ------------------------------------------------------------------ skipped sessions
# SESSION LEDGER (added 2026-08-29). When the pre-open gate refuses, the session is
# gone: a pick written after the bell was never a forecast, so it can never be
# backfilled. Until now the only trace was a red run in the Actions tab, which is
# not public and not permanent — the site could say "49 trading days" while a
# stranger had no way to learn that two more sessions were attempted and refused.
# The gap now lives in the data, on the same terms as everything else: append-only,
# public, and disclosed on the Track record.
SKIPPED_CSV = os.path.join(HERE, "skipped_sessions.csv")
SKIPPED_FIELDS = ["trading_date", "attempted_at", "reason", "detail"]

# ------------------------------------------------------------ scale pre-flight (SHADOW)
# See quote_integrity.py "scale pre-flight". Runs AFTER the cohort is written, so it
# can never delay, drop or alter a pick; it only appends one public row per published
# pick to scale_preflight.csv. Time-boxed and non-fatal end to end.
SCALE_PREFLIGHT_CSV = os.path.join(HERE, "scale_preflight.csv")
PREFLIGHT_BUDGET_S = 120


def _ref_close(yf, symbol, today):
    """(date, close) of the last daily bar BEFORE `today`, from the same .history()
    series the grader reads (auto_adjust=False). (None, None) if unavailable."""
    df = yf.Ticker(symbol).history(period="10d", auto_adjust=False)
    last = (None, None)
    for idx, row in df.iterrows():
        d = idx.strftime("%Y-%m-%d")
        c = row.get("Close")
        if d < today and c is not None and c == c and c > 0:
            last = (d, float(c))
    return last


def record_scale_preflight(yf, published, today, model_version):
    """published: list of (pick_id, row-with-ticker-and-price_at_screen). Drops nothing."""
    if not published:
        return
    try:
        t0 = time.time()
        now_iso = datetime.now(timezone.utc).isoformat()
        flagged = 0
        for pid, s in published:
            ref_d, ref_c, note = None, None, ""
            if time.time() - t0 > PREFLIGHT_BUDGET_S:
                note = "time budget exhausted"
            else:
                try:
                    ref_d, ref_c = _ref_close(yf, s["ticker"], today)
                    if ref_c is None:
                        note = "no prior daily bar"
                except Exception as e:
                    note = f"{type(e).__name__}: {str(e)[:60]}"
                time.sleep(0.3)
            refuse, ratio = scale_preflight(s.get("price_at_screen"), ref_c)
            flagged += bool(refuse)
            append_row(SCALE_PREFLIGHT_CSV, PREFLIGHT_FIELDS, {
                "pick_id": pid, "ticker": s["ticker"], "trading_date": today,
                "model_version": model_version, "checked_at": now_iso,
                "price_at_screen": s.get("price_at_screen"),
                "ref_close": "" if ref_c is None else round(ref_c, 4), "ref_date": ref_d or "",
                "ratio": "" if ratio is None else round(ratio, 4),
                "would_refuse": "1" if refuse else "0", "note": note,
            })
            if refuse:
                print(f"NOTE (shadow, nothing dropped): scale pre-flight would refuse "
                      f"{s['ticker']} — screen {s.get('price_at_screen')} vs {ref_d} close "
                      f"{ref_c:.4f} ({ratio:.2f}x)")
        print(f"Scale pre-flight (shadow): {len(published)} checked, {flagged} would-refuse "
              f"-> {os.path.basename(SCALE_PREFLIGHT_CSV)}")
    except Exception as e:
        print(f"WARNING: scale pre-flight failed ({type(e).__name__}: {e}) — picks are "
              f"unaffected; the read-time scale exclusion still applies.")


def record_skipped_session(trading_date, why, reason="pre-open gate"):
    """Append one row recording a session the scanner refused to log.

    Idempotent per date: a session skipped twice (both crons dispatched late) gets
    one row, not two, so the public count is sessions-missed and not runs-failed.
    Never raises — a bookkeeping failure must not mask the refusal itself, which is
    the thing the caller is about to exit loudly on.
    """
    try:
        existing = {r.get("trading_date") for r in read_rows(SKIPPED_CSV)}
        if trading_date in existing:
            return
        append_row(SKIPPED_CSV, SKIPPED_FIELDS, {
            "trading_date": trading_date,
            "attempted_at": datetime.now(timezone.utc).isoformat(),
            "reason": reason,
            "detail": why,
        })
        print(f"Recorded skipped session {trading_date} -> {SKIPPED_CSV}")
    except Exception as e:
        print(f"  WARNING: could not record skipped session: {type(e).__name__} {e}")


def _trading_days_since(date_str):
    """Trading SESSIONS elapsed since date_str, exclusive of it.

    Counted weekdays until 2026-08-29, which silently treated market holidays as
    sessions. That made every threshold expressed in this unit run fast across a
    holiday week — the grade window, and more importantly the retry cap, which is
    what decides when a name is declared dead. The downstream window check meant
    no pick was ever graded off a short window, so no published return was wrong;
    the unit was just not the one the comments claimed. Now shares one calendar
    with the scanner and the watchdog via market_time.
    """
    d1 = datetime.now().date().strftime("%Y-%m-%d")
    if d1 <= date_str:
        return 0
    return max(0, len(sessions_between(date_str, d1)) - 1)

def _expected_sessions(start, n):
    """The entry session plus the next n-1 real NYSE sessions, as YYYY-MM-DD strings."""
    out = [start]
    d = datetime.strptime(start, "%Y-%m-%d").date()
    while len(out) < n:
        d += timedelta(days=1)
        if is_session(d.isoformat()):
            out.append(d.isoformat())
    return out


def _split_note(window, p):
    """Mark a 5-day window that mixes pre-split and post-split prices (NCT 2026-11-16, 1-for-8).

    Yahoo can list a split and still serve the bars before it unadjusted. price_at_screen was
    recorded before the split, so it says which scale the entry bar is on: near 1x means Yahoo
    has not adjusted it, near 1/ratio means it has. Only writes a note and a log line; changes
    no number, because rescaling belongs in a reviewed corrections/ file. Never raises.
    """
    try:
        ratio, days = 1.0, []
        for i in range(1, len(window)):
            s = float(window.iloc[i].get("Stock Splits") or 0)
            if math.isfinite(s) and s > 0 and s != 1:
                ratio *= s; days.append(str(window.iloc[i]["d"]))
        if not days:
            return ""
        x = float(window.iloc[0]["Open"]) / float(p["price_at_screen"])
        what = "" if abs(math.log(x)) >= abs(math.log(x * ratio)) else "earlier bars look"
        # Yahoo can also adjust every bar but one (AMTD 2026-10-16, 1-for-60): the entry bar is
        # then on the right scale and a single bar inside the window is not. Look for an
        # overnight jump more than halfway (in logs) to the split; 3x+ splits only, because
        # these names really do move 40% overnight.
        if not what and abs(math.log(ratio)) >= math.log(3):
            for i in range(1, len(window)):
                j = float(window.iloc[i]["Open"]) / float(window.iloc[i - 1]["Close"])
                if math.isfinite(j) and j > 0 and abs(math.log(j)) > abs(math.log(ratio)) / 2:
                    what = f"the bars either side of {window.iloc[i]['d']} look"
                    break
        if not what:
            return ""
        note = (f"SPLIT INSIDE WINDOW: {','.join(days)} (x{ratio:g}) and {what} unadjusted; "
                f"5-day net/MFE/MAE may mix price scales, headline open->close unaffected")
        print(f"  WARNING {p['ticker']} {p['trading_date']}: {note}")
        return note
    except Exception:
        return ""


def cmd_grade():
    yf = _yf()
    picks = read_rows(PICKS_CSV)
    done = {o["pick_id"] for o in read_rows(OUTCOMES_CSV)}
    haircut = CONFIG["COST_HAIRCUT_PCT"]; graded = 0
    GRADE = CONFIG["GRADE_AFTER_DAYS"]
    failed_by_ticker = defaultdict(list)
    # Stale-quote echoes are not forecasts and are excluded from every published
    # figure, so grading them would be inventing a result for a screen that never
    # happened. Skip them here and in check-grading; the exclusion is derived from
    # the public CSV, so it stays reproducible. See quote_integrity.py.
    echoes = stale_quote_ids(picks)
    if echoes:
        print(f"Skipping {len(echoes)} stale-quote echo pick(s) — excluded from the record.")
    for p in picks:
        if p["pick_id"] in done: continue
        if p["pick_id"] in echoes: continue
        tds = _trading_days_since(p["trading_date"])
        if tds < GRADE: continue
        # Past ~4 weeks of sessions with still-no-gradeable-data, treat the symbol as
        # genuinely dead (delisted/halted) and record a terminal note. Before that, a
        # missing fetch is treated as TRANSIENT: skip and retry next run rather than
        # permanently dropping a real win/loss from the record (survivorship bias). [H1]
        # The per-ticker rule after the loop is the faster path when the evidence is
        # about the SYMBOL rather than about one fetch.
        stale = tds > 20
        try:
            start = p["trading_date"]
            end = (datetime.strptime(start,"%Y-%m-%d")+timedelta(days=16)).strftime("%Y-%m-%d")
            df = yf.Ticker(p["ticker"]).history(start=start, end=end, auto_adjust=False)
            if df is None or len(df)==0:
                if stale: append_outcome(p, "no history (gave up after retries)"); graded += 1
                else: failed_by_ticker[p["ticker"]].append((p, tds))
                continue  # transient: leave ungraded so the next run retries
            df = df.reset_index()
            df["d"] = df["Date"].astype(str).str[:10]
            idx = df.index[df["d"]==start]
            if len(idx)==0:
                if stale: append_outcome(p, "no entry bar"); graded += 1
                else: failed_by_ticker[p["ticker"]].append((p, tds))
                continue
            i0 = idx[0]
            window = df.iloc[i0:i0+GRADE+1]
            # Grade on ACTUAL trading sessions, not wall-clock weekdays: if the 5th
            # session hasn't closed yet (e.g., a market-holiday week), defer rather than
            # grade off a short window — which would mis-state the return. [H2]
            if len(window) < GRADE+1:
                # PERMANENT HOLE, closed 2026-08-09. A name that halts or delists
                # mid-window keeps an entry bar but never accumulates GRADE+1
                # sessions, so this branch used to `continue` forever and the pick
                # vanished from the record with no row and no note. Ungradeable
                # names concentrate in the hottest tier, so silently dropping them
                # flatters the A-tier mean by survivorship. Write a terminal row.
                if stale:
                    append_outcome(p, f"UNGRADEABLE: only {len(window)} of {GRADE+1} sessions "
                                      f"ever printed — halted or delisted mid-window")
                    graded += 1
                else:
                    failed_by_ticker[p["ticker"]].append((p, tds))
                continue
            # INCIDENT 2026-10-07 (NaN 5-day grades, see AUDIT_LOG). Yahoo can serve the last
            # session's bar before it is final: open/high/low present, Close = NaN. 125 picks
            # were graded off such bars 09-29..10-07 and the NaN went into the permanent log.
            # Two guards: (1) never grade on the same ET date as the window's last session —
            # that bar is not final yet; the next run grades it. (2) never write a non-finite
            # number; treat it like a missing fetch (transient, retried next run).
            if str(window.iloc[GRADE]["d"]) >= trading_date_et():
                continue
            # WINDOW-ALIGNMENT GUARD (2026-10-25). Yahoo's daily history has dropped whole
            # sessions for a while after they closed (08-11, 08-28 and 09-22 all went missing
            # for some names), and the grader took the next bar it was given, so 40 windows
            # measured "5 sessions" as 6. The headline (entry bar) was never affected; the
            # 5-day net / MFE / MAE were. The window must be exactly the entry session plus
            # the next GRADE real NYSE sessions. If it is not, the data is incomplete: defer
            # and retry on the next run. Past the stale horizon, grade the headline anyway
            # (the entry bar is sound) but say plainly that the 5-day window is not.
            got_days = [str(x) for x in window["d"]]
            want_days = _expected_sessions(start, GRADE + 1)
            window_note = ""
            if got_days != want_days:
                missing = ",".join(sorted(set(want_days) - set(got_days)))
                if not stale:
                    # NOT added to failed_by_ticker: one missing session sits inside up to six
                    # consecutive cohorts' windows for the same ticker, which would trip the
                    # dead-ticker rule below and wrongly bury live picks as UNGRADEABLE.
                    print(f"  {p['ticker']} {start}: Yahoo history skips session(s) {missing} — deferring")
                    continue
                window_note = (f"5-DAY WINDOW DEFECT: Yahoo history skips real session(s) {missing}; "
                               f"5-day net/MFE/MAE span the wrong window, headline open->close unaffected")
            window_note = "; ".join(n for n in (window_note, _split_note(window, p)) if n)
            o = float(window.iloc[0]["Open"]); c = float(window.iloc[0]["Close"])
            close_5d = float(window.iloc[GRADE]["Close"])
            hi = float(window["High"].max()); lo = float(window["Low"].min())
            if not all(math.isfinite(v) for v in (o, c, close_5d, hi, lo)):
                # END STATE (2026-11-23). A bar that is still non-finite past the stale
                # horizon is not an unfinished bar any more; it is a session the feed will
                # never fill (NCT 2026-11-16: all-NaN, volume 0). Deferring it forever is a
                # slow silent gap, so write a terminal row with the reason, exactly like the
                # "only n of 6 sessions" rows. Before the horizon, keep deferring.
                if stale:
                    bad = ",".join(str(window.iloc[i]["d"]) for i in range(len(window))
                                   if not all(math.isfinite(float(window.iloc[i][k]))
                                              for k in ("Open", "High", "Low", "Close")))
                    append_outcome(p, f"UNGRADEABLE: the price feed never filled session(s) {bad} "
                                      f"(non-finite bar after {tds} trading days)")
                    graded += 1
                    continue
                print(f"  non-finite bar for {p['ticker']} {start} — deferring (INCIDENT 2026-10-07 guard)")
                failed_by_ticker[p["ticker"]].append((p, tds))
                continue
            # Round once, then use the rounded net for both columns: an exact +2.00% day nets
            # 0.00, but its unrounded float residue (+1.8e-15) once wrote win=1 (audit 12-19).
            roc = round((c-o)/o*100 - haircut, 2)
            r5d = (close_5d-o)/o*100 - haircut
            append_row(OUTCOMES_CSV, OUTCOME_FIELDS, {
                "pick_id":p["pick_id"], "ticker":p["ticker"], "trading_date":start,
                "graded_at":datetime.now(timezone.utc).isoformat(),
                "entry_open":round(o,4), "same_day_close":round(c,4),
                "ret_open_close_net":roc, "ret_open_5dclose_net":round(r5d,2),
                "mfe_5d":round((hi-o)/o*100,2), "mae_5d":round((lo-o)/o*100,2),
                "win": "1" if roc>0 else "0", "note":window_note,
            })
            persist_path(p, window)   # immutable daily path for reproducible exit study
            graded += 1
        except Exception as e:
            print(f"  grade error {p['ticker']} {p['trading_date']}: {type(e).__name__} {str(e)[:80]}")
            # Same hole as above: a symbol that throws on every run (common for
            # delisted tickers) would otherwise retry silently forever.
            if stale:
                append_outcome(p, f"UNGRADEABLE: repeated fetch failure after "
                                  f"{tds} trading days ({type(e).__name__})")
                graded += 1
            else:
                failed_by_ticker[p["ticker"]].append((p, tds))

    # PER-TICKER DEATH RULE (added 2026-08-29). The per-pick cap above waits
    # ~20 sessions before declaring a name dead, which is right for ONE pick
    # whose fetch might be transient. But it is the wrong evidence to weigh when
    # the SAME ticker has failed across many consecutive cohorts: six separate
    # picks failing on six separate sessions is not six transient outages, it is
    # one dead ticker. Waiting the full per-pick timer on each of them parks a
    # dozen picks in the publicly-disclosed "awaiting outcome" bucket for twelve
    # sessions longer than the evidence warrants — which is what BNZI did.
    #
    # Conservative by construction: the ticker must have failed on at least
    # DEAD_TICKER_COHORTS distinct past-due sessions IN THIS RUN, so a single bad
    # fetch day can never trigger it, and only past-due picks are written.
    DEAD_TICKER_COHORTS = 6
    for tkr, items in failed_by_ticker.items():
        sessions = {p["trading_date"] for p, _ in items}
        if len(sessions) < DEAD_TICKER_COHORTS:
            continue
        oldest = max(t for _, t in items)
        print(f"  {tkr}: {len(sessions)} past-due cohorts all unpriceable this run "
              f"(oldest {oldest} sessions) — declaring the symbol dead")
        for p, t in items:
            append_outcome(p, f"UNGRADEABLE: {tkr} unpriceable across {len(sessions)} "
                              f"consecutive past-due cohorts — halted or delisted")
            graded += 1
    print(f"Graded {graded} picks -> {OUTCOMES_CSV}")

def cmd_check_grading():
    """Fail loudly if the grader has silently dropped anything.

    Added 2026-08-09 after the weekly audit found five picks weeks past their
    grade date with no outcomes row and no note — four of them A-tier. The
    grader is allowed to defer a pick while a fetch is transient, but it is
    never allowed to defer one forever: past the staleness threshold every pick
    must carry either a real outcome or an explicit UNGRADEABLE row.

    Exit 1 on anything overdue past the terminal threshold, so CI goes red
    instead of the record quietly losing rows.
    """
    GRADE = CONFIG["GRADE_AFTER_DAYS"]
    TERMINAL = 22          # a couple of sessions of slack past the stale>20 cutoff
    SLACK    = 3           # normal grader lag: daily cadence + weekends/holidays
    picks = read_rows(PICKS_CSV)
    done = {o["pick_id"] for o in read_rows(OUTCOMES_CSV)}
    # Excluded from the record entirely, so they are not "lost" rows — demanding a
    # terminal note for a screen that never happened would make this gate cry wolf
    # forever. See quote_integrity.py.
    echoes = stale_quote_ids(picks)

    overdue, lost = [], []
    for p in picks:
        if p["pick_id"] in done or p["pick_id"] in echoes:
            continue
        tds = _trading_days_since(p["trading_date"])
        # Three sessions of slack past the window before a pick counts as overdue.
        # The grader runs once a day after the close, so without slack every
        # afternoon's ungraded cohort shows up here as if something were wrong.
        if tds <= GRADE + SLACK:
            continue
        (lost if tds > TERMINAL else overdue).append((p, tds))

    def by_tier(rows):
        out = {}
        for p, _ in rows:
            t = (p.get("tier") or "?").upper()
            out[t] = out.get(t, 0) + 1
        return dict(sorted(out.items()))

    if overdue:
        print(f"NOTE: {len(overdue)} pick(s) more than {SLACK} sessions past the "
              f"{GRADE}-session mark still awaiting an outcome (transient-retry window). "
              f"By tier: {by_tier(overdue)}")
        for p, t in sorted(overdue, key=lambda r: r[0]["trading_date"]):
            print(f"    {p['trading_date']}  {p['ticker']:<6} tier {p.get('tier','?')}  {t} trading days")

    if lost:
        print(f"\nERROR: {len(lost)} pick(s) are more than {TERMINAL} trading days old with "
              f"NO outcomes row and no UNGRADEABLE note. By tier: {by_tier(lost)}")
        for p, t in sorted(lost, key=lambda r: r[0]["trading_date"]):
            print(f"    {p['trading_date']}  {p['ticker']:<6} tier {p.get('tier','?')}  {t} trading days")
        print("\nThe grader must write a terminal row for every pick it cannot price. "
              "Silently dropping ungradeable names biases the record: halts and delistings "
              "concentrate in the hottest tier, so their absence flatters it.")
        sys.exit(1)

    print(f"Grading integrity OK — no pick is more than {TERMINAL} trading days old "
          f"without an outcome row ({len(overdue)} in the transient-retry window).")


def persist_path(p, window):
    """Append the daily-OHLC path of a graded pick to paths.csv. Purely additive and
    NON-FATAL: any failure here must never block grading or alter the outcome record.
    `window` is the entry session + GRADE sessions slice already fetched by the grader."""
    try:
        if os.path.exists(PATHS_CSV):
            have = {r["pick_id"] for r in read_rows(PATHS_CSV)}
            if p["pick_id"] in have:
                return  # already captured — keep it immutable, never rewrite
        for idx in range(len(window)):
            bar = window.iloc[idx]
            append_row(PATHS_CSV, PATH_FIELDS, {
                "pick_id": p["pick_id"], "ticker": p["ticker"],
                "trading_date": p["trading_date"], "session_idx": idx,
                "bar_date": str(bar["Date"])[:10],
                "open": round(float(bar["Open"]), 4), "high": round(float(bar["High"]), 4),
                "low": round(float(bar["Low"]), 4), "close": round(float(bar["Close"]), 4),
                "volume": int(bar["Volume"]) if bar["Volume"] == bar["Volume"] else "",
            })
    except Exception as e:
        print(f"  path-persist warn {p['ticker']} {p['trading_date']}: {type(e).__name__} {str(e)[:60]}")


def append_outcome(p, note):
    append_row(OUTCOMES_CSV, OUTCOME_FIELDS, {
        "pick_id":p["pick_id"],"ticker":p["ticker"],"trading_date":p["trading_date"],
        "graded_at":datetime.now(timezone.utc).isoformat(),"entry_open":"","same_day_close":"",
        "ret_open_close_net":"","ret_open_5dclose_net":"","mfe_5d":"","mae_5d":"","win":"","note":note})

def _f(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def cmd_report():
    picks = {p["pick_id"]: p for p in read_rows(PICKS_CSV)}
    outs  = [o for o in read_rows(OUTCOMES_CSV) if o.get("ret_open_close_net") not in ("", None)]
    if not outs:
        print("No graded outcomes yet. Run scan daily, then grade after 5 trading days."); return

    # ---- Tier table: return AND downside (MAE) per momentum tier --------------
    by_ret = {"A":[], "B":[], "C":[], "D":[]}
    by_mae = {"A":[], "B":[], "C":[], "D":[]}
    for o in outs:
        p = picks.get(o["pick_id"]);  r = _f(o.get("ret_open_close_net"))
        if not p or r is None: continue
        by_ret[p["tier"]].append(r)
        m = _f(o.get("mae_5d"))
        if m is not None: by_mae[p["tier"]].append(m)
    print(f"\nTier table — net same-day open->close return (after {CONFIG['COST_HAIRCUT_PCT']}% haircut)")
    print(f"  graded picks: {len(outs)}\n")
    print(f"{'TIER':<6}{'N':>5}{'MEAN%':>9}{'MEDIAN%':>10}{'WIN%':>8}{'MEAN_MAE%':>11}")
    for t in ["A","B","C","D"]:
        v = by_ret[t]
        if not v: print(f"{t:<6}{0:>5}{'-':>9}{'-':>10}{'-':>8}{'-':>11}"); continue
        win = 100*sum(1 for x in v if x>0)/len(v)
        mae = statistics.mean(by_mae[t]) if by_mae[t] else float('nan')
        print(f"{t:<6}{len(v):>5}{statistics.mean(v):>9.2f}{statistics.median(v):>10.2f}{win:>8.1f}{mae:>11.2f}")

    # ---- Calibration: does a higher raw score => higher % positive? -----------
    # Finer than tiers; this is the curve that's hardest to fake (SYNTHESIS 1.3).
    bands = [(0,45),(45,55),(55,65),(65,75),(75,85),(85,101)]
    buck = {b: [] for b in bands}
    for o in outs:
        p = picks.get(o["pick_id"]);  r = _f(o.get("ret_open_close_net"))
        if not p or r is None: continue
        sc = _f(p.get("score"))
        if sc is None: continue
        for b in bands:
            if b[0] <= sc < b[1]: buck[b].append(r); break
    print("\nCalibration — % positive by score band (the validity curve)")
    print(f"{'BAND':<9}{'N':>5}{'%POS':>8}{'MEAN%':>9}")
    for b in bands:
        v = buck[b]; lbl = f"{b[0]}-{b[1]-1}"
        if not v: print(f"{lbl:<9}{0:>5}{'-':>8}{'-':>9}"); continue
        pos = 100*sum(1 for x in v if x>0)/len(v)
        print(f"{lbl:<9}{len(v):>5}{pos:>8.1f}{statistics.mean(v):>9.2f}")

    print("\nPASS BAR (VALIDATION-PLAN.md): A>B>C>D monotonic on mean AND median,")
    print("A-tier mean > 0 after costs, >=200 picks, ordering holds out-of-sample.")
    print("Downside read (SYNTHESIS 1.1): is MEAN_MAE shallower for higher tiers / score bands?")
    print("Note: the Quality-Lens downside test (Green vs Red MAE) needs quality grades")
    print("logged into picks.csv first — that's a Group-B instrumentation item (IMPROVEMENTS C2).")

BRIEF_MD = os.path.join(HERE, "brief.md")

def finding_a_stats():
    """Live-log drawdown by momentum tier — the Finding A signal (hotter A/B = deeper
    drawdown / higher rug rate). Computed from the immutable forward log, so the brief's
    risk flag is grounded in real graded outcomes, not assertion. Returns None if too few
    graded picks across tiers to be worth showing."""
    picks = read_rows(PICKS_CSV); outs = read_rows(OUTCOMES_CSV)
    if not outs: return None
    tier_by_id = {p.get("pick_id"): p.get("tier") for p in picks if p.get("pick_id")}
    hi, lo = [], []
    for o in outs:
        mae = _f(o.get("mae_5d"))
        if mae is None: continue
        t = tier_by_id.get(o.get("pick_id"))
        if t in ("A", "B"): hi.append(mae)
        elif t in ("C", "D"): lo.append(mae)
    if len(hi) < 3 or len(lo) < 3: return None
    rug = lambda xs: 100.0 * sum(1 for m in xs if m < -30) / len(xs)
    return {"n_hi": len(hi), "mae_hi": statistics.median(hi), "rug_hi": rug(hi),
            "n_lo": len(lo), "mae_lo": statistics.median(lo), "rug_lo": rug(lo),
            "holds": statistics.median(hi) < statistics.median(lo)}

def cmd_brief():
    """Generate an IMPERSONAL, educational morning brief from the latest logged screen.
    Same content for everyone, objective observations only, no buy/sell language — this
    keeps it inside the publisher's exclusion (REQUIREMENTS.md §7). NOTE: wiring this to
    the public site / charging for it still needs securities-counsel review (gate G4,
    IMPROVEMENTS-v0.3 B4). For now it just writes brief.md for review."""
    picks = read_rows(PICKS_CSV)
    if not picks:
        print("No picks logged yet — run `scan` first."); return
    latest = max(p["trading_date"] for p in picks)
    todays = [p for p in picks if p["trading_date"] == latest]
    todays.sort(key=lambda p: _f(p.get("score")) or 0, reverse=True)
    regime = todays[0].get("market_regime", "unknown") if todays else "unknown"

    def obs(p):
        notes = []
        rvol = _f(p.get("rvol")); fl = _f(p.get("float_shares")); gap = _f(p.get("gap_pct"))
        si = _f(p.get("short_interest_pct"))
        if rvol and rvol >= 10: notes.append(f"very high relative volume ({rvol:.0f}×)")
        elif rvol and rvol >= 5: notes.append(f"elevated relative volume ({rvol:.1f}×)")
        if fl and fl < 3e6: notes.append(f"thin float ({fl/1e6:.1f}M)")
        if gap and abs(gap) >= 15: notes.append(f"large {'up' if gap>0 else 'down'}-gap ({gap:+.0f}%)")
        return "; ".join(notes) or "screened on the published criteria"

    def caution(p):
        c = []
        si = _f(p.get("short_interest_pct")); price = _f(p.get("price_at_screen"))
        gap = _f(p.get("gap_pct")); fl = _f(p.get("float_shares"))
        if si and si >= 20: c.append(f"high short interest ({si:.0f}% of float) — squeeze-prone and violent both ways")
        if gap and gap >= 20: c.append("already extended pre-market — chasing buys the top")
        if fl and fl < 1e6: c.append("ultra-thin float — spreads and slippage can be severe")
        if price and price < 1: c.append("sub-$1 — heightened manipulation / delisting risk")
        return c

    L = []
    L.append(f"# ThePickLog — Morning Brief · {latest}")
    L.append("")
    L.append(f"_Impersonal, educational watchlist — identical for all readers. Market regime: **{regime}**. "
             f"Nothing here is a recommendation to buy, sell, or hold; it describes how names rank on objective, "
             f"published criteria. Low-float / low-priced stocks are highly volatile._")
    L.append("")
    fa = finding_a_stats()
    top = todays[:5]
    L.append("## What stands out today")
    for p in top:
        flag = ""
        if fa and fa["holds"] and p["tier"] in ("A", "B"):
            flag = "  ⚠️ **Finding A — runs hot:** highest-momentum tier; historically the *deepest* drawdowns. Hardest to hold."
        L.append(f"- **{p['ticker']}** (tier {p['tier']}, score {p['score']}) — {obs(p)}. "
                 f"Watch level (reference only, +{int(CONFIG['WATCH_LEVEL_PCT']*100)}%): ${p['watch_level']}.{flag}")
    L.append("")
    cautions = [(p["ticker"], caution(p)) for p in todays if caution(p)]
    L.append("## Risk area — read before anything")
    if cautions:
        for tk, cs in cautions:
            for c in cs: L.append(f"- **{tk}**: {c}.")
    else:
        L.append("- Standard low-float risks apply to every name: wide spreads, fast reversals, and gap-fills. "
                 "A high score measures activity, not safety.")
    L.append("")
    if fa and fa["holds"]:
        L.append("## Finding A — the one edge that holds (from your own log)")
        L.append(f"- Across **{fa['n_hi']+fa['n_lo']}** graded picks, the **hottest momentum tier (A/B) "
                 f"draws down deeper**: median worst-dip **{fa['mae_hi']:+.0f}%** (rug rate {fa['rug_hi']:.0f}%) "
                 f"vs **{fa['mae_lo']:+.0f}%** (rug {fa['rug_lo']:.0f}%) for C/D.")
        L.append("- **Actionable read:** a top-of-leaderboard A/B name is the part most likely to gut you. "
                 "Treat a high score as a *warning label on the downside*, not a green light.")
        L.append("")
    L.append("## How to read this")
    L.append("- The score answers *“is this moving?”* — not *“is this worth buying?”* Pair it with the Quality "
             "Lens and the primary filings before doing anything.")
    L.append("- Every pick above is logged immutably and graded honestly after 5 trading days on the public "
             "track record — winners and losers.")
    L.append("")
    L.append("_Educational / informational only. Not investment advice. The operators may hold positions in "
             "screened securities. Past performance does not predict future results._")
    md = "\n".join(L) + "\n"
    with open(BRIEF_MD, "w") as f: f.write(md)
    # Also write a committed copy so the daily Action can publish it to the repo
    # for phone viewing (reports/ is tracked; brief.md stays gitignored).
    reports_dir = os.path.join(HERE, "reports")
    os.makedirs(reports_dir, exist_ok=True)
    with open(os.path.join(reports_dir, "brief-LATEST.md"), "w") as f: f.write(md)
    print(md)
    print(f"\n(Wrote {BRIEF_MD} and reports/brief-LATEST.md — personal use; not wired to the public site.)")

# sample data (price, prev, vol, avg, float_shares) for offline demo
SAMPLE_QUOTES = [
    {"symbol":"BJDX","price":2.18,"prev":1.81,"vol":41200000,"avg":2900000,"float_shares":3100000},
    {"symbol":"SUGP","price":1.12,"prev":0.95,"vol":18600000,"avg":1500000,"float_shares":468000},
    {"symbol":"MASK","price":4.21,"prev":3.55,"vol":9800000,"avg":1200000,"float_shares":5600000},
    {"symbol":"HKIT","price":0.68,"prev":0.60,"vol":5400000,"avg":520000,"float_shares":7400000},
    {"symbol":"PW","price":8.47,"prev":7.10,"vol":6600000,"avg":880000,"float_shares":11200000},
]

def main():
    ap = argparse.ArgumentParser(description="ThePickLog logger/grader (v0.2, Yahoo Finance)")
    ap.add_argument("command", choices=["scan","scan-market","grade","report","brief","demo",
                                        "check-grading","record-failure","gate-check"])
    args = ap.parse_args()
    if   args.command=="scan":   cmd_scan()
    elif args.command=="scan-market": cmd_scan_market()
    elif args.command=="demo":   cmd_scan(sample=True)
    elif args.command=="grade":  cmd_grade()
    elif args.command=="report": cmd_report()
    elif args.command=="brief":  cmd_brief()
    elif args.command=="check-grading": cmd_check_grading()
    elif args.command=="record-failure": cmd_record_failure()
    elif args.command=="gate-check": cmd_gate_check()

if __name__ == "__main__":
    main()
