"""H-SHORT1 evaluator: is the 5-session fade of the v0.3 screen tradeable from the short side?

Registered 2026-07-29 (HYPOTHESES.md, batch #5). The rule was frozen then, but no code ever
scored it. This file is that code, added by the amendment "H-SHORT1 gets its evaluator, a
borrow rate and one look" (HYPOTHESES.md). It was written and selftested on SYNTHETIC rows
only; it had never been run on the real log when it was committed (the commit order is the
proof). Nothing here changes picks.csv, outcomes.csv or paths.csv.

The rule, as registered, made concrete where the registration left a choice open (each
choice is disclosed in the amendment, and was made before any short-side number existed):
- Cohort: v0.3-yf picks with trading_date AFTER 2026-07-29, logged before their own
  session's open (market_time.split_timely), not VOID.
- Hypothetical short at the entry session's open (bar 0 open), cover at the close of bar 5,
  the same 6-bar window as the long-side ret_open_5dclose_net.
- Hard -25% adverse stop: cover once price reaches 1.25 x entry. On bar 0 the stop fills at
  the level. On bars 1-5 a bar that OPENS at or above the level fills at its open (the gap
  through the stop is charged, not forgiven); otherwise a bar whose high reaches the level
  fills at the level. No target exists, so the "stop fills first" convention has nothing to
  rank against.
- Cost: the standard 2% round-trip haircut plus borrow at BORROW_APR, accrued per session
  held (entry session through cover session, 1 to 6 sessions) at BORROW_APR / 252.
- A pick missing any of its 6 bars, or holding a non-finite bar, is not graded and is counted.

Pass requires ALL of (registered): n >= 30; mean, 10%-each-tail trimmed mean and median all
positive; the H-IND1 ticker-cluster bootstrap 95% CI of the mean above zero; a per-ticker
majority (more than half of tickers with a positive mean); direction holding on each of the
last 3 Saturdays up to the read; and a stated locate-feasibility rate (from locate_log.csv).

One look: before VERDICT_ON this prints counts only. At the first run on or after it, the
verdict is computed once, appended to experiments/H-SHORT1-verdict.csv, and only ever read
back from there. Research measurement only: no short is placed anywhere, paper or live.

    python short_eval.py            # writes reports/short-fade-LATEST.md
    python short_eval.py selftest   # synthetic checks, touches no real file
"""
import csv
import os
import random
import sys
from datetime import date, datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

REGISTERED = "2026-07-29"          # picks strictly after this date count
VERDICT_ON = "2027-03-31"          # the one look (amendment 2026-12-16)
COHORT = "v0.3"
HAIRCUT = 2.0                      # pp, the standard round-trip haircut
BORROW_APR = 100.0                 # % per year, primary (amendment 2026-12-16)
BORROW_GRID = (25.0, 100.0, 200.0, 500.0)   # reported, never decides
STOP = 0.25                        # cover at +25% adverse
SESSIONS_PER_YEAR = 252
MIN_N = 30
SNAPSHOTS = 3
TRIM = 0.10
BOOT, SEED = 3000, 7               # the harness's constants
VERDICT_CSV = os.path.join(HERE, "experiments", "H-SHORT1-verdict.csv")
LOCATE_CSV = os.path.join(HERE, "locate_log.csv")
REPORT = os.path.join(HERE, "reports", "short-fade-LATEST.md")


# ------------------------------------------------------------------ the trade
def short_trade(bars, apr=BORROW_APR):
    """bars: list of 6 dicts with float open/high/low/close, bar 0 = entry session.
    Returns (net_pp, gross_pp, sessions_held, stopped) or None if ungradeable."""
    if len(bars) != 6:
        return None
    try:
        vals = [[float(b[k]) for k in ("open", "high", "low", "close")] for b in bars]
    except (TypeError, ValueError, KeyError):
        return None
    if any(v != v or v in (float("inf"), float("-inf")) or v <= 0 for row in vals for v in row):
        return None
    entry = vals[0][0]
    level = entry * (1 + STOP)
    exit_px, held, stopped = vals[5][3], 6, False
    for i, (o, h, _l, _c) in enumerate(vals):
        if i > 0 and o >= level:
            exit_px, held, stopped = o, i + 1, True
            break
        if h >= level:
            exit_px, held, stopped = level, i + 1, True
            break
    gross = (entry - exit_px) / entry * 100.0
    net = gross - HAIRCUT - apr / SESSIONS_PER_YEAR * held
    return net, gross, held, stopped


# ------------------------------------------------------------------ statistics
def median(xs):
    s = sorted(xs)
    n = len(s)
    return None if not n else (s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0)


def trimmed_mean(xs, p=TRIM):
    s = sorted(xs)
    k = int(len(s) * p)
    core = s[k:len(s) - k] if len(s) - 2 * k > 0 else s
    return sum(core) / len(core) if core else None


def cluster_ci(vals, keys, B=BOOT, seed=SEED):
    """H-IND1: resample tickers with replacement, recompute the mean."""
    by = {}
    for v, k in zip(vals, keys):
        by.setdefault(k, []).append(v)
    ks = list(by)
    if len(ks) < 2:
        return None
    rnd = random.Random(seed)
    out = []
    for _ in range(B):
        s = []
        for _ in range(len(ks)):
            s.extend(by[ks[rnd.randrange(len(ks))]])
        out.append(sum(s) / len(s))
    out.sort()
    return out[int(0.025 * B)], out[min(B - 1, int(0.975 * B))], len(ks)


def ticker_majority(vals, keys):
    by = {}
    for v, k in zip(vals, keys):
        by.setdefault(k, []).append(v)
    pos = sum(1 for k in by if sum(by[k]) / len(by[k]) > 0)
    return pos, len(by)


def saturdays_upto(asof, after, k=SNAPSHOTS):
    d = datetime.strptime(asof, "%Y-%m-%d").date()
    d -= timedelta(days=(d.weekday() - 5) % 7)
    start = datetime.strptime(after, "%Y-%m-%d").date()
    out = []
    while d > start:
        out.append(d.isoformat())
        d -= timedelta(days=7)
    return sorted(out)[-k:]


def all_positive(xs):
    return bool(xs) and sum(xs) / len(xs) > 0 and trimmed_mean(xs) > 0 and median(xs) > 0


# ------------------------------------------------------------------ data
def _read(path):
    return list(csv.DictReader(open(path))) if os.path.exists(path) else []


def build_rows(picks, outcomes, paths, apr=BORROW_APR):
    """Returns (graded rows, counts). Each row: pick_id, ticker, graded_at, net, gross,
    held, stopped."""
    from market_time import split_timely
    cohort = [p for p in picks if (p.get("model_version") or "").startswith(COHORT)
              and (p.get("trading_date") or "") > REGISTERED]
    timely, late = split_timely(cohort)
    outs = {o["pick_id"]: o for o in outcomes}
    bars = {}
    for b in paths:
        bars.setdefault(b["pick_id"], {})[int(b["session_idx"])] = b
    rows, c = [], {"cohort": len(cohort), "late": len(late), "void": 0,
                   "pending": 0, "ungradeable": 0}
    for p in timely:
        o = outs.get(p["pick_id"])
        if o is None or not (o.get("graded_at") or ""):
            c["pending"] += 1
            continue
        if (o.get("note") or "").startswith("VOID"):
            c["void"] += 1
            continue
        b = bars.get(p["pick_id"], {})
        t = short_trade([b[i] for i in range(6)] if sorted(b) == list(range(6)) else [], apr)
        if t is None:
            c["ungradeable"] += 1
            continue
        rows.append({"pick_id": p["pick_id"], "ticker": p["ticker"],
                     "graded_at": o["graded_at"][:10], "net": t[0], "gross": t[1],
                     "held": t[2], "stopped": t[3]})
    return rows, c


def locate_rate(log, ids):
    seen = [r for r in log if r.get("pick_id") in ids and r.get("shortable") in ("True", "False")]
    if not seen:
        return None
    sh = sum(1 for r in seen if r["shortable"] == "True")
    etb = sum(1 for r in seen if r.get("easy_to_borrow") == "True")
    return {"n": len(seen), "shortable": sh, "easy_to_borrow": etb}


def decide(rows, locate, today):
    nets = [r["net"] for r in rows]
    keys = [r["ticker"] for r in rows]
    if len(nets) < MIN_N or locate is None:
        return "INSUFFICIENT DATA", {}
    ci = cluster_ci(nets, keys)
    pos, nt = ticker_majority(nets, keys)
    snaps = saturdays_upto(today, REGISTERED)
    snap_ok = len(snaps) == SNAPSHOTS and all(
        all_positive([r["net"] for r in rows if r["graded_at"] <= d]) for d in snaps)
    s = {"n": len(nets), "mean": sum(nets) / len(nets), "trimmed": trimmed_mean(nets),
         "median": median(nets), "ci": ci, "tickers_positive": pos, "tickers": nt,
         "snapshots_hold": snap_ok}
    if ci and ci[1] < 0:
        return "SIGNIFICANTLY NEGATIVE", s
    if (all_positive(nets) and ci and ci[0] > 0 and pos * 2 > nt and snap_ok):
        return "CLEARS THE BAR", s
    return "NOT ESTABLISHED", s


# ------------------------------------------------------------------ report
def main(today=None):
    today = today or date.today().isoformat()
    picks, outcomes = _read(os.path.join(HERE, "picks.csv")), _read(os.path.join(HERE, "outcomes.csv"))
    paths, log = _read(os.path.join(HERE, "paths.csv")), _read(LOCATE_CSV)
    rows, c = build_rows(picks, outcomes, paths)
    loc = locate_rate(log, {p["pick_id"] for p in picks})
    L = [f"# ThePickLog — H-SHORT1 (short-side fade) · {today}", "",
         "Hypothetical short of v0.3 picks after 2026-07-29: short at the entry open, cover at the "
         "5th-session close or at a +25% adverse stop, net of the 2% haircut and borrow at "
         f"{BORROW_APR:.0f}%/yr. A research measurement, not a strategy and not advice. "
         "No short is placed anywhere.", ""]
    L.append(f"- cohort picks: {c['cohort']} · logged late (excluded): {c['late']} · VOID: {c['void']} "
             f"· not yet graded: {c['pending']} · ungradeable (missing or bad bars): {c['ungradeable']}")
    L.append(f"- graded short trades: **{len(rows)}** (need {MIN_N}) over "
             f"**{len({r['ticker'] for r in rows})}** tickers")
    L.append(f"- locate checks logged: **{loc['n'] if loc else 0}**")
    locked = _read(VERDICT_CSV)
    if locked:
        v = locked[0]
        L += ["", f"**Verdict (locked {v['locked_at']}, computed once and never recomputed): "
              f"{v['verdict']}**", "",
              f"- n {v['n']} · mean {v['mean']} · trimmed mean {v['trimmed']} · median {v['median']} "
              f"· ticker-clustered 95% CI [{v['ci_lo']}, {v['ci_hi']}] · tickers with a positive mean "
              f"{v['tickers_positive']}/{v['tickers']} · last 3 Saturdays held: {v['snapshots_hold']}",
              f"- locate (Alpaca's own flags, read once around the entry open): {v['locate_shortable']} of "
              f"{v['locate_n']} shortable, {v['locate_etb']} easy to borrow",
              f"- borrow sensitivity (mean / median, pp): {v['borrow_grid']}"]
    elif today >= VERDICT_ON:
        verdict, s = decide(rows, loc, today)
        grid = []
        for apr in BORROW_GRID:
            g, _ = build_rows(picks, outcomes, paths, apr)
            xs = [r["net"] for r in g]
            grid.append(f"{apr:.0f}%: {sum(xs)/len(xs):+.2f}/{median(xs):+.2f}" if xs else f"{apr:.0f}%: n/a")
        rec = {"locked_at": today, "verdict": verdict, "n": s.get("n", len(rows)),
               "mean": f"{s['mean']:+.3f}" if s else "", "trimmed": f"{s['trimmed']:+.3f}" if s else "",
               "median": f"{s['median']:+.3f}" if s else "",
               "ci_lo": f"{s['ci'][0]:+.3f}" if s and s["ci"] else "",
               "ci_hi": f"{s['ci'][1]:+.3f}" if s and s["ci"] else "",
               "tickers_positive": s.get("tickers_positive", ""), "tickers": s.get("tickers", ""),
               "snapshots_hold": s.get("snapshots_hold", ""),
               "locate_n": loc["n"] if loc else 0, "locate_shortable": loc["shortable"] if loc else 0,
               "locate_etb": loc["easy_to_borrow"] if loc else 0, "borrow_grid": "; ".join(grid)}
        os.makedirs(os.path.dirname(VERDICT_CSV), exist_ok=True)
        with open(VERDICT_CSV, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rec))
            w.writeheader()
            w.writerow(rec)
        return main(today)
    else:
        L += ["", f"**read: accruing — counts only. No mean, median or interval is shown, and no "
              f"verdict is computed, before the single pre-declared look on {VERDICT_ON}.**"]
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    open(REPORT, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


# ------------------------------------------------------------------ selftest
def selftest():
    def bar(o, h, l, c):
        return {"open": o, "high": h, "low": l, "close": c}
    flat = [bar(10, 10.5, 9.5, 10)] * 5
    # 1. no stop: falls to 9 -> gross +10, net 10 - 2 - 100/252*6
    t = short_trade([bar(10, 10.5, 9.5, 10)] + flat[:4] + [bar(9.5, 9.6, 8.9, 9)])
    assert abs(t[1] - 10.0) < 1e-9 and t[2] == 6 and not t[3]
    assert abs(t[0] - (10 - 2 - 100 / 252 * 6)) < 1e-9
    # 2. stop on day 0 at the level
    t = short_trade([bar(10, 13, 9, 12)] + flat)
    assert abs(t[1] + 25) < 1e-9 and t[2] == 1 and t[3]
    # 3. gap through the stop on bar 2 fills at the open, not the level
    t = short_trade([bar(10, 11, 9, 10), bar(10, 11, 9, 10), bar(15, 16, 14, 15)] + flat[:3])
    assert abs(t[1] + 50) < 1e-9 and t[2] == 3
    # 4. ungradeable
    assert short_trade(flat) is None
    assert short_trade([bar(10, float("nan"), 9, 10)] + flat) is None
    # 5. statistics
    assert median([1, 2, 3, 4]) == 2.5 and abs(trimmed_mean(list(range(10))) - 4.5) < 1e-9
    # 6. decision: a clear positive sample over 40 tickers and three Saturdays clears
    rows = [{"ticker": f"T{i % 40}", "net": 3.0 + (i % 5), "graded_at": "2026-12-01"} for i in range(200)]
    loc = {"n": 10, "shortable": 5, "easy_to_borrow": 2}
    assert decide(rows, loc, "2027-03-31")[0] == "CLEARS THE BAR"
    assert decide(rows, None, "2027-03-31")[0] == "INSUFFICIENT DATA"
    assert decide(rows[:20], loc, "2027-03-31")[0] == "INSUFFICIENT DATA"
    neg = [dict(r, net=-r["net"]) for r in rows]
    assert decide(neg, loc, "2027-03-31")[0] == "SIGNIFICANTLY NEGATIVE"
    # a positive mean carried by one ticker while the median is negative does not clear
    tail = [dict(r, net=-1.0) for r in rows] + [{"ticker": "BIG", "net": 5000.0, "graded_at": "2026-12-01"}]
    assert decide(tail, loc, "2027-03-31")[0] != "CLEARS THE BAR"
    # rows graded after the last Saturdays cannot satisfy the snapshot rule
    late = [dict(r, graded_at="2027-03-30") for r in rows]
    assert decide(late, loc, "2027-03-31")[0] == "NOT ESTABLISHED"
    # 7. one look: the verdict, once written, is read back unchanged
    import tempfile
    global VERDICT_CSV, REPORT, LOCATE_CSV, HERE
    old = (VERDICT_CSV, REPORT, LOCATE_CSV, HERE)
    with tempfile.TemporaryDirectory() as d:
        VERDICT_CSV, REPORT, LOCATE_CSV = (os.path.join(d, "v.csv"), os.path.join(d, "r.md"),
                                           os.path.join(d, "l.csv"))
        HERE = d
        main("2027-01-15")
        assert not os.path.exists(VERDICT_CSV) and "counts only" in open(REPORT).read()
        main("2027-03-31")
        first = open(VERDICT_CSV).read()
        main("2027-06-30")
        assert open(VERDICT_CSV).read() == first
    VERDICT_CSV, REPORT, LOCATE_CSV, HERE = old
    print("short_eval selftest: all checks passed")


if __name__ == "__main__":
    if sys.argv[1:] == ["selftest"]:
        selftest()
    else:
        main()
