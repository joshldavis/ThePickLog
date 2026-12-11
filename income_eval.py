#!/usr/bin/env python3
"""ThePickLog — EXPERIMENT 14 EVALUATOR: income funds vs QQQ at matched risk.

Implements HYPOTHESES.md "Registration batch #13 — EXPERIMENT 14" and "History run for
Experiment 14", frozen by the merge of PR #40 (commit c1aa184, 2026-12-10). This file must
implement that text exactly; where the text leaves an implementation detail open, the choice
is named below under IMPLEMENTATION CHOICES so it can be reviewed in the open.

THE CLAIM, THREE TIMES (arms 14A JEPQ, 14B QQQI, 14C QYLD)
    With every distribution reinvested, did the fund beat a plain QQQ position carrying the same
    market risk? Control = beta x QQQ + (1 - beta) x BIL, beta = least-squares slope of the
    fund's weekly total return on QQQ's over the 104 weeks ending with the week before the
    scored week, clipped to [0, 1]. Primary metric = weekly excess = fund TR - control TR.

WHY A SEPARATE EVALUATOR
    Like EXP04/05 (calendar_eval.py), this is not a cross-sectional selection claim, so the
    harness's day-matched control does not apply. There is no signal: weeks are derived from
    prices after the fact, so a late run loses nothing and grading is idempotent.

IMPLEMENTATION CHOICES (not spelled out in the registration; stated here for review)
    1. Calendar week = ISO week (Monday to Sunday). A week's return runs from the last session
       of the previous ISO week to the last session of this one; the previous ISO week must be
       the immediately preceding one, and no two consecutive bars may be more than 5 calendar
       days apart (a larger gap is a data hole, not a weekend).
    2. "Missing data" (registration: such a week is not scored) = the fund, QQQ and BIL do not
       share the same start session, end session and number of sessions for that week.
    3. A week is graded only once QQQ has a bar in a LATER week, so a live Friday bar can never
       be frozen into the record (the calendar_eval amendment-A lesson).
    4. A week is scored only once 104 weeks of fund and QQQ history exist before it (the
       history-run plan's words), and at least 100 of those 104 weeks must have a valid fund
       and QQQ return; otherwise that week is not scored. (Requiring all 104 to be valid would
       let one Yahoo data hole stop an arm for two years.)
    5. Total return uses Yahoo's Close with auto_adjust=False (split-adjusted, NOT adjusted for
       distributions) plus the Dividends column: each day's gross return is
       (close + distribution) / previous close, which is reinvestment at that day's close on
       the ex-date. A distribution dated on a non-session day is credited to the next session.
    6. The window opens with the first week whose START session (the previous week's last
       close) is after the freeze date: the week ending 2026-12-18 (ISO week of 2026-12-14).
       The week ending 2026-12-11 started at the 2026-12-04 close, before the freeze, so it is
       in neither the history run nor the forward window.
    7. The window's 52nd week is the ISO week of 2027-12-06 (ending 2027-12-10). The verdict
       sample is the scored weeks up to and including it when that gives >= 50; otherwise the
       first run with >= 50 scored weeks locks on everything scored so far.
    8. "Direction held across the last 3 weekly snapshots" = mean AND median weekly excess are
       positive in the verdict sample and in the same sample with its last one and last two
       weeks removed (the snapshots the weekly runs would have shown).
    9. The p-value fed to Benjamini-Hochberg is the house bootstrap p (family_verdict.py):
       2 x min(share of bootstrap means <= 0, share >= 0), floored at 1/BOOT.
   10. Moving-block bootstrap: ceil(n/4) blocks of 4 consecutive weeks, start positions drawn
       uniformly from [0, n-4], concatenated and cut to n; percentile intervals.

USAGE
    python3 income_eval.py sesoi       # lock each arm's SESOI once (pre-freeze data only)
    python3 income_eval.py grade       # sesoi (if missing) + append forward weeks + report
    python3 income_eval.py report      # rewrite reports/income-experiment-LATEST.md
    python3 income_eval.py history     # exploratory history run -> backtests/exp14-history/
    python3 income_eval.py --selftest  # offline logic check, no network
"""
import argparse
import csv
import gzip
import hashlib
import io
import math
import os
import sys
from datetime import date, datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "experiments")
HIST = os.path.join(HERE, "backtests", "exp14-history")
REPORT = os.path.join(HERE, "reports", "income-experiment-LATEST.md")

# ---- frozen by the merge of PR #40 (HYPOTHESES.md batch #13). Changing any voids EXP14. ----
FREEZE_DATE = "2026-12-10"
FREEZE_COMMIT = "c1aa184835467edc064401062a95215f9675ba92"
ARMS = [("14A", "JEPQ"), ("14B", "QQQI"), ("14C", "QYLD")]
BENCH, CASH = "QQQ", "BIL"
BETA_WEEKS = 104
SESOI_MULT = 3.24                # (2.394 + 0.842): 80% power, two-sided alpha 0.05/3
MIN_WEEKS = 50                   # floor per arm
WINDOW_WEEKS = 52
BLOCK = 4
BOOT = 10000
FAMILY_M = 3
FDR_Q = 0.05
# ---- implementation choices (see header) ----
BETA_MIN_VALID = 100
MAX_GAP_DAYS = 5
SEED = 14
FIRST_FORWARD_WEEK = "2026-12-14"    # ISO Monday; week ends 2026-12-18
CUTOFF_WEEK = "2027-12-06"           # ISO Monday of the window's 52nd week (ends 2027-12-10)
LAST_PRE_WEEK = "2026-11-30"         # last ISO week completed on or before the freeze (ends 12-04)
# ---- history run (exploratory) ----
FIXED_BOUND_PP = 4.0                 # QYLD's smaller-gap question, labelled, never a verdict
QYLD_SPLIT = "2020-12-31"            # halves: weeks ending on/before vs after this date
HISTORY_START = "2013-01-01"

WEEK_FIELDS = ["arm", "ticker", "week", "week_start", "week_end", "graded_at", "r_fund",
               "r_qqq", "r_bil", "beta", "beta_weeks", "r_control", "excess",
               "excess_vs_qqq", "dist_pct"]
SESOI_FIELDS = ["arm", "ticker", "computed_at", "freeze_date", "first_week_end",
                "last_week_end", "n_weeks", "beta", "te_pre_pp", "sesoi_pp", "prices_sha256"]
VERDICT_FIELDS = ["arm", "ticker", "locked_at", "n_weeks", "first_week_end", "last_week_end",
                  "mean_ann_pp", "median_weekly_pp", "ci95_lo", "ci95_hi", "ci90_lo",
                  "ci90_hi", "p_two", "sesoi_pp", "te_pre_pp", "te_realised_pp", "win_rate",
                  "verdict"]
FDR_FIELDS = ["arm", "decided_at", "m", "p_values_used", "bh_adjusted_p", "q", "family_status"]


# --------------------------------------------------------------- small helpers
def _d(s):
    return datetime.strptime(s, "%Y-%m-%d").date()


def monday(s):
    d = _d(s)
    return (d - timedelta(days=d.weekday())).isoformat()


def week_shift(mon, k):
    return (_d(mon) + timedelta(days=7 * k)).isoformat()


def median(xs):
    if not xs:
        return None
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


def mean(xs):
    return sum(xs) / float(len(xs)) if xs else None


def stdev(xs):
    n = len(xs)
    if n < 2:
        return None
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))


def _f(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v == v else None


def _read(p):
    if not os.path.exists(p) or os.path.getsize(p) == 0:
        return []
    with io.open(p, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _append(p, fields, rows):
    if not rows:
        return
    os.makedirs(os.path.dirname(p), exist_ok=True)
    first = (not os.path.exists(p)) or os.path.getsize(p) == 0   # empty file still gets a header
    with io.open(p, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        if first:
            w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def _write(p, fields, rows, gz=False):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    fh = gzip.open(p, "wt", newline="", encoding="utf-8") if gz else \
        io.open(p, "w", newline="", encoding="utf-8")
    with fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def r6(x):
    return "" if x is None else round(x, 6)


# --------------------------------------------------------------- weeks and returns
def weekly(rows):
    """rows: [(date, close, dist)] sorted by date. Returns {iso_monday: week} where week has
    start/end session dates, n sessions, total return in % (distributions reinvested at the
    ex-date close), distributions paid in the week as % of the starting close."""
    by = {}
    order = []
    for d, c, dv in rows:
        m = monday(d)
        if m not in by:
            by[m] = []
            order.append(m)
        by[m].append((d, c, dv))
    out = {}
    for i in range(1, len(order)):
        m, pm = order[i], order[i - 1]
        if pm != week_shift(m, -1):
            continue                                   # a whole calendar week missing
        prev_d, prev_c, _ = by[pm][-1]
        if not prev_c or prev_c <= 0:
            continue
        g, ok, last_d, last_c, dist = 1.0, True, prev_d, prev_c, 0.0
        for d, c, dv in by[m]:
            if (_d(d) - _d(last_d)).days > MAX_GAP_DAYS or not c or c <= 0:
                ok = False
                break
            g *= (c + dv) / last_c
            dist += dv
            last_d, last_c = d, c
        if not ok:
            continue
        out[m] = {"start": prev_d, "end": by[m][-1][0], "n": len(by[m]),
                  "tr": (g - 1.0) * 100.0, "dist_pct": dist / prev_c * 100.0}
    return out


def clean_rows(raw):
    """raw: [(date, close, dist)] possibly with dividends on non-session dates (close None).
    Credits such a distribution to the next session."""
    raw = sorted(raw)
    out, carry = [], 0.0
    for d, c, dv in raw:
        dv = dv or 0.0
        if c is None:
            carry += dv
            continue
        out.append((d, float(c), float(dv) + carry))
        carry = 0.0
    return out


def aligned(wk, m):
    """True when the fund, QQQ and BIL all have week m with the same sessions."""
    ws = [w.get(m) for w in wk]
    if any(w is None for w in ws):
        return False
    a = ws[0]
    return all(w["start"] == a["start"] and w["end"] == a["end"] and w["n"] == a["n"]
               for w in ws[1:])


def ols_slope(ys, xs):
    mx, my = mean(xs), mean(ys)
    vx = sum((x - mx) ** 2 for x in xs)
    if vx <= 0:
        return None
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / vx


def clip01(b):
    return min(1.0, max(0.0, b))


def rolling_beta(fw, qw, m):
    """Slope of fund on QQQ over the 104 ISO weeks ending with the week BEFORE m. Past weeks
    only: week m itself can never enter its own beta."""
    first = week_shift(m, -BETA_WEEKS)
    if not fw or not qw or min(fw) > first or min(qw) > first:
        return None, 0                    # 104 weeks of history must exist before week m
    ys, xs = [], []
    for k in range(1, BETA_WEEKS + 1):
        p = week_shift(m, -k)
        f, q = fw.get(p), qw.get(p)
        if f and q and f["start"] == q["start"] and f["end"] == q["end"]:
            ys.append(f["tr"])
            xs.append(q["tr"])
    if len(ys) < BETA_MIN_VALID:
        return None, len(ys)
    b = ols_slope(ys, xs)
    return (None if b is None else clip01(b)), len(ys)


def score_week(arm, tic, m, fw, qw, bw, now):
    if not aligned([fw, qw, bw], m):
        return None
    beta, nb = rolling_beta(fw, qw, m)
    if beta is None:
        return None
    f, q, b = fw[m], qw[m], bw[m]
    ctrl = beta * q["tr"] + (1.0 - beta) * b["tr"]
    return {"arm": arm, "ticker": tic, "week": m, "week_start": f["start"],
            "week_end": f["end"], "graded_at": now, "r_fund": r6(f["tr"]),
            "r_qqq": r6(q["tr"]), "r_bil": r6(b["tr"]), "beta": r6(beta), "beta_weeks": nb,
            "r_control": r6(ctrl), "excess": r6(f["tr"] - ctrl),
            "excess_vs_qqq": r6(f["tr"] - q["tr"]), "dist_pct": r6(f["dist_pct"])}


def in_window(week_row):
    """Forward window: only weeks that START after the freeze date."""
    return week_row["start"] > FREEZE_DATE


# --------------------------------------------------------------- statistics
def mbb_means(x, B=BOOT, block=BLOCK, seed=SEED):
    """Moving-block bootstrap of the mean (implementation choice 10)."""
    import numpy as np
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < 2 * block:
        return None
    nb = -(-n // block)
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, n - block + 1, size=(B, nb))
    idx = (starts[:, :, None] + np.arange(block)).reshape(B, -1)[:, :n]
    return np.sort(x[idx].mean(axis=1))


def interval(means, level):
    a = (1.0 - level) / 2.0
    B = len(means)
    return float(means[int(a * B)]), float(means[min(B - 1, int((1.0 - a) * B))])


def p_two(means):
    n = float(len(means))
    le = float((means <= 0).sum()) / n
    ge = float((means >= 0).sum()) / n
    return max(min(1.0, 2.0 * min(le, ge)), 1.0 / n)


def bh_adjust(ps):
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    adj, running = [0.0] * m, 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        running = min(running, ps[i] * m / rank)
        adj[i] = min(1.0, running)
    return adj


def summarise(ex):
    """ex: weekly excesses in %. Annualised x 52; intervals from the block bootstrap."""
    if len(ex) < 2 * BLOCK:
        return None
    means = mbb_means(ex)
    lo95, hi95 = interval(means, 0.95)
    lo90, hi90 = interval(means, 0.90)
    sd = stdev(ex)
    return {"n": len(ex), "mean_ann": mean(ex) * 52.0, "median_w": median(ex),
            "mean_w": mean(ex), "ci95": (lo95 * 52.0, hi95 * 52.0),
            "ci90": (lo90 * 52.0, hi90 * 52.0), "p": p_two(means),
            "te": sd * math.sqrt(52.0) if sd is not None else None,
            "win": 100.0 * sum(1 for v in ex if v > 0) / len(ex)}


def snapshots_hold(ex):
    """Implementation choice 8: mean AND median positive now and one and two weeks ago."""
    for j in range(3):
        s = ex[:len(ex) - j] if j else ex
        if not s or not (mean(s) > 0 and median(s) > 0):
            return False
    return True


def decide(ex, s, sesoi):
    """The four frozen outcomes, in the registered order."""
    lo95, hi95 = s["ci95"]
    lo90, hi90 = s["ci90"]
    if lo95 > 0 and s["mean_w"] > 0 and s["median_w"] > 0:
        if snapshots_hold(ex):
            return "CLEARS THE BAR"
        return "UNDERPOWERED — interval above zero but the direction did not hold 3 snapshots"
    if hi95 < 0:
        return "SIGNIFICANTLY NEGATIVE"
    if -sesoi < lo90 and hi90 < sesoi:
        return "EQUIVALENT TO ZERO"
    return "UNDERPOWERED"


def label(ex, s, bound):
    """History-run labels (never verdict language)."""
    lo95, hi95 = s["ci95"]
    lo90, hi90 = s["ci90"]
    if lo95 > 0 and s["mean_w"] > 0 and s["median_w"] > 0:
        return "above zero"
    if hi95 < 0:
        return "below zero"
    if -bound < lo90 and hi90 < bound:
        return "inside ±%g" % bound
    return "unclear"


# --------------------------------------------------------------- data
def fetch(start):
    """Unadjusted (split-only) closes plus distributions, one fresh download per ticker."""
    import yfinance as yf
    out = {}
    for t in [BENCH, CASH] + [tic for _, tic in ARMS]:
        df = yf.Ticker(t).history(start=start, interval="1d", auto_adjust=False,
                                  actions=True)
        raw = []
        for idx, r in df.iterrows():
            c = _f(r.get("Close"))
            dv = _f(r.get("Dividends")) or 0.0
            raw.append((str(idx)[:10], c, dv))
        out[t] = clean_rows(raw)
    return out


def prices_sha(data, lo, hi):
    h = hashlib.sha256()
    for t in sorted(data):
        for d, c, dv in data[t]:
            if lo <= d <= hi:
                h.update(("%s,%s,%.6f,%.6f\n" % (t, d, c, dv)).encode())
    return h.hexdigest()


def _paths():
    return {"weeks": os.path.join(DATA, "EXP14-weeks.csv"),
            "sesoi": os.path.join(DATA, "EXP14-sesoi.csv"),
            "verdicts": os.path.join(DATA, "EXP14-verdicts.csv"),
            "fdr": os.path.join(DATA, "EXP14-fdr.csv")}


# --------------------------------------------------------------- SESOI (locked once)
def compute_sesoi(data):
    """Per arm: TE_pre over the 104 ISO weeks ending with LAST_PRE_WEEK, one beta fitted over
    those same weeks (clipped), SESOI = 3.24 x TE_pre rounded UP to a whole pp a year. Uses
    only prices dated on or before the freeze date."""
    qw, bw = weekly(data[BENCH]), weekly(data[CASH])
    weeks = [week_shift(LAST_PRE_WEEK, -k) for k in range(BETA_WEEKS - 1, -1, -1)]
    rows = []
    for arm, tic in ARMS:
        fw = weekly(data[tic])
        use = [m for m in weeks if aligned([fw, qw, bw], m)]
        if len(use) < BETA_MIN_VALID or any(fw[m]["end"] > FREEZE_DATE for m in use):
            continue
        b = ols_slope([fw[m]["tr"] for m in use], [qw[m]["tr"] for m in use])
        if b is None:
            continue
        b = clip01(b)
        ex = [fw[m]["tr"] - (b * qw[m]["tr"] + (1 - b) * bw[m]["tr"]) for m in use]
        te = stdev(ex) * math.sqrt(52.0)
        rows.append({"arm": arm, "ticker": tic, "freeze_date": FREEZE_DATE,
                     "first_week_end": fw[use[0]]["end"], "last_week_end": fw[use[-1]]["end"],
                     "n_weeks": len(use), "beta": r6(b), "te_pre_pp": r6(te),
                     "sesoi_pp": int(math.ceil(SESOI_MULT * te - 1e-12)),
                     "prices_sha256": prices_sha(
                         {k: data[k] for k in (tic, BENCH, CASH)},
                         fw[use[0]]["start"], fw[use[-1]]["end"])})
    return rows


def sesoi(data=None):
    p = _paths()["sesoi"]
    have = {r["arm"] for r in _read(p)}
    if len(have) == len(ARMS):
        return {r["arm"]: r for r in _read(p)}
    data = data or fetch(HISTORY_START)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    new = [dict(r, computed_at=now) for r in compute_sesoi(data) if r["arm"] not in have]
    _append(p, SESOI_FIELDS, new)
    for r in new:
        print("income_eval: LOCKED SESOI %s %s: TE_pre %.3f pp -> SESOI %s pp a year"
              % (r["arm"], r["ticker"], float(r["te_pre_pp"]), r["sesoi_pp"]))
    return {r["arm"]: r for r in _read(p)}


# --------------------------------------------------------------- forward grading
def grade(data=None):
    data = data or fetch((_d(FREEZE_DATE) - timedelta(days=7 * (BETA_WEEKS + 30))).isoformat())
    if not data.get(BENCH) or not data.get(CASH):
        print("income_eval: no data (non-fatal)")
        return {}
    last = {t: v[-1][0] for t, v in data.items() if v}
    if len(sesoi(data)) < len(ARMS):
        print("income_eval: SESOI not locked for every arm; nothing graded (non-fatal)")
        return last
    p = _paths()["weeks"]
    done = {(r["arm"], r["week"]) for r in _read(p)}
    qw, bw = weekly(data[BENCH]), weekly(data[CASH])
    last_q_week = monday(data[BENCH][-1][0])
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    new = []
    for arm, tic in ARMS:
        fw = weekly(data.get(tic, []))
        for m in sorted(fw):
            if (arm, m) in done or m >= last_q_week:      # choice 3: only complete weeks
                continue
            if not in_window(fw[m]):
                continue
            row = score_week(arm, tic, m, fw, qw, bw, now)
            if row:
                new.append(row)
    _append(p, WEEK_FIELDS, new)
    print("income_eval grade: +%d week-rows appended" % len(new))
    return last


# --------------------------------------------------------------- verdict (one look)
def verdict_sample(rows):
    rows = sorted(rows, key=lambda r: r["week"])
    upto = [r for r in rows if r["week"] <= CUTOFF_WEEK]
    if len(upto) >= MIN_WEEKS:
        return upto
    return rows if len(rows) >= MIN_WEEKS else None


def resolve(arm, tic, rows, ses, today, cutoff_done, fund_gone):
    """Before the 52nd window week is graded: progress only. After: lock once, never
    recompute. Returns (state, text)."""
    p = _paths()
    lk = {r["arm"]: r for r in _read(p["verdicts"])}.get(arm)
    if lk:
        return "locked", lk
    if not cutoff_done:
        return "accruing", None
    samp = verdict_sample(rows)
    if samp is None and not fund_gone:
        return "floor", None
    sesoi_pp = float(ses["sesoi_pp"])
    if samp is None:
        ex = [float(r["excess"]) for r in rows]
        s = summarise(ex) if len(ex) >= 2 * BLOCK else None
        v = "UNDERPOWERED — the fund stopped trading before reaching %d scored weeks" % MIN_WEEKS
        samp = rows
    else:
        ex = [float(r["excess"]) for r in samp]
        s = summarise(ex)
        v = decide(ex, s, sesoi_pp)
    row = {"arm": arm, "ticker": tic, "locked_at": today, "n_weeks": len(samp),
           "first_week_end": samp[0]["week_end"] if samp else "",
           "last_week_end": samp[-1]["week_end"] if samp else "",
           "sesoi_pp": ses["sesoi_pp"], "te_pre_pp": ses["te_pre_pp"], "verdict": v}
    if s:
        row.update({"mean_ann_pp": r6(s["mean_ann"]), "median_weekly_pp": r6(s["median_w"]),
                    "ci95_lo": r6(s["ci95"][0]), "ci95_hi": r6(s["ci95"][1]),
                    "ci90_lo": r6(s["ci90"][0]), "ci90_hi": r6(s["ci90"][1]),
                    "p_two": r6(s["p"]), "te_realised_pp": r6(s["te"]),
                    "win_rate": round(s["win"], 2)})
    _append(p["verdicts"], VERDICT_FIELDS, [row])
    now = {r["arm"]: r for r in _read(p["verdicts"])}
    ps = [(_f(now[a]["p_two"]) or 1.0) if a in now else 1.0 for a, _ in ARMS]
    adj = bh_adjust(ps)
    me = [a for a, _ in ARMS].index(arm)
    real = v.startswith("CLEARS") or v.startswith("SIGNIFICANTLY")
    _append(p["fdr"], FDR_FIELDS, [{
        "arm": arm, "decided_at": today, "m": FAMILY_M,
        "p_values_used": ";".join("%s=%.4g" % (a, q) for (a, _), q in zip(ARMS, ps)),
        "bh_adjusted_p": round(adj[me], 5), "q": FDR_Q,
        "family_status": ("survives the family correction" if real and adj[me] <= FDR_Q else
                          "consistent with chance after the family correction" if real else
                          "no discovery to correct")}])
    print("income_eval: LOCKED verdict %s %s — %s" % (arm, tic, v))
    return "locked", row


def report(today=None, data_last=None):
    today = today or datetime.now(timezone.utc).date().isoformat()
    p = _paths()
    weeks = _read(p["weeks"])
    ses = {r["arm"]: r for r in _read(p["sesoi"])}
    last_graded = max([r["week"] for r in weeks] or [""])
    cutoff_done = last_graded >= CUTOFF_WEEK
    L = ["# ThePickLog — Experiment 14, income funds vs QQQ at matched risk · %s" % today, "",
         "Registered in HYPOTHESES.md (batch #13), frozen %s by the merge of PR #40. Each week a "
         "fund's total return (distributions reinvested) is compared with `beta × QQQ + (1 − beta) "
         "× BIL`, beta measured from the previous 104 weeks. Only weeks that start after the "
         "freeze count. **Win rate is reported only at the verdict and is never a criterion.**"
         % FREEZE_DATE, "",
         "> **One look.** Until the window's 52nd week (ending about 2027-12-10) has been scored, "
         "this page shows only each fund's and QQQ's plain cumulative total return and the count "
         "of scored weeks: no excess, no interval and no verdict language. Then each arm's verdict "
         "is computed once, written to `experiments/EXP14-verdicts.csv`, and never recomputed.",
         ""]
    for arm, tic in ARMS:
        rows = sorted([r for r in weeks if r["arm"] == arm], key=lambda r: r["week"])
        s = ses.get(arm)
        L += ["## %s — %s" % (arm, tic), ""]
        if s:
            L.append("- SESOI (locked before any forward week): **±%s pp a year** = 3.24 × TE_pre "
                     "%.2f pp, from %s weeks ending %s" % (s["sesoi_pp"], float(s["te_pre_pp"]),
                                                           s["n_weeks"], s["last_week_end"]))
        else:
            L.append("- SESOI not locked yet")
        L.append("- scored weeks: **%d** (floor %d)" % (len(rows), MIN_WEEKS))
        if rows:
            cf = cq = 1.0
            for r in rows:
                cf *= 1 + float(r["r_fund"]) / 100.0
                cq *= 1 + float(r["r_qqq"]) / 100.0
            L.append("- cumulative total return over the scored weeks (%s to %s): %s %+.2f%%, "
                     "QQQ %+.2f%%" % (rows[0]["week_start"], rows[-1]["week_end"], tic,
                                      (cf - 1) * 100, (cq - 1) * 100))
        gone = bool(data_last and data_last.get(tic) and data_last.get(BENCH)
                    and (_d(data_last[BENCH]) - _d(data_last[tic])).days > 14)
        state, lk = ("accruing", None) if not s else resolve(arm, tic, rows, s, today,
                                                             cutoff_done, gone)
        if state == "locked":
            L.append("- **read: %s** *(locked %s on %s weeks — computed once, never "
                     "recomputed)*" % (lk["verdict"], lk["locked_at"], lk["n_weeks"]))
            if lk.get("ci95_lo") not in (None, ""):
                vals = tuple(float(lk[k]) for k in ("mean_ann_pp", "ci95_lo", "ci95_hi",
                                                    "ci90_lo", "ci90_hi", "median_weekly_pp",
                                                    "te_realised_pp"))
                L.append(("- annual excess %+.2f pp, 95%% CI [%+.2f, %+.2f], 90%% CI [%+.2f, "
                          "%+.2f]; median weekly %+.3f pp; realised TE %.2f pp; win rate "
                          "%s%% *(reported only)*") % (vals + (lk["win_rate"],)))
        elif state == "floor":
            L.append("- the 52nd window week is scored but this arm has fewer than %d scored "
                     "weeks; it locks at the first run where it reaches %d" % (MIN_WEEKS,
                                                                               MIN_WEEKS))
        else:
            L.append("- accruing — no excess, interval or verdict is computed before the window's "
                     "52nd week is scored")
        L.append("")
    L += ["---", "", "Rules are frozen in HYPOTHESES.md and implemented in `income_eval.py`. "
          "Weekly rows are append-only in `experiments/EXP14-weeks.csv`. Taxes are ignored, so "
          "QQQI's tax-efficiency claim is not tested. Not investment advice; no trade is "
          "executed."]
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with io.open(REPORT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("wrote %s" % REPORT)
    return 0


# --------------------------------------------------------------- history run (exploratory)
def capture(fr, qr, up=True):
    sel = [(f, q) for f, q in zip(fr, qr) if (q > 0 if up else q < 0)]
    if not sel:
        return None
    return mean([f for f, _ in sel]) / mean([q for _, q in sel]) * 100.0


def history_rows(data):
    qw, bw = weekly(data[BENCH]), weekly(data[CASH])
    out = []
    for arm, tic in ARMS:
        fw = weekly(data[tic])
        for m in sorted(fw):
            if m > LAST_PRE_WEEK or fw[m]["end"] > FREEZE_DATE:
                continue
            r = score_week(arm, tic, m, fw, qw, bw, "")
            if r:
                out.append(r)
    return out


def _block(arm, tic, scope, rows, bound_name, bound):
    ex = [float(r["excess"]) for r in rows]
    s = summarise(ex)
    if not s:
        return None
    fr = [float(r["r_fund"]) for r in rows]
    qr = [float(r["r_qqq"]) for r in rows]
    cf = cq = 1.0
    for f, q in zip(fr, qr):
        cf *= 1 + f / 100.0
        cq *= 1 + q / 100.0
    return {"arm": arm, "ticker": tic, "scope": scope, "bound": bound_name,
            "bound_pp": bound, "first_week_end": rows[0]["week_end"],
            "last_week_end": rows[-1]["week_end"], "n_weeks": s["n"],
            "mean_ann_pp": r6(s["mean_ann"]), "median_weekly_pp": r6(s["median_w"]),
            "ci95_lo": r6(s["ci95"][0]), "ci95_hi": r6(s["ci95"][1]),
            "ci90_lo": r6(s["ci90"][0]), "ci90_hi": r6(s["ci90"][1]), "p_two": r6(s["p"]),
            "te_pp": r6(s["te"]), "win_rate": round(s["win"], 2),
            "label": label(ex, s, bound),
            "excess_vs_qqq_ann_pp": r6(mean([f - q for f, q in zip(fr, qr)]) * 52.0),
            "beta_mean": r6(mean([float(r["beta"]) for r in rows])),
            "vol_ratio": r6(stdev(fr) / stdev(qr)) if stdev(qr) else "",
            "up_capture_pct": r6(capture(fr, qr, True)),
            "down_capture_pct": r6(capture(fr, qr, False)),
            "fund_cum_tr_pct": r6((cf - 1) * 100), "qqq_cum_tr_pct": r6((cq - 1) * 100),
            "dist_total_pct": r6(sum(float(r["dist_pct"]) for r in rows))}


SUMMARY_FIELDS = ["arm", "ticker", "scope", "bound", "bound_pp", "first_week_end",
                  "last_week_end", "n_weeks", "mean_ann_pp", "median_weekly_pp", "ci95_lo",
                  "ci95_hi", "ci90_lo", "ci90_hi", "p_two", "te_pp", "win_rate", "label",
                  "excess_vs_qqq_ann_pp", "beta_mean", "vol_ratio", "up_capture_pct",
                  "down_capture_pct", "fund_cum_tr_pct", "qqq_cum_tr_pct", "dist_total_pct"]
YEAR_FIELDS = ["arm", "ticker", "year", "n_weeks", "excess_ann_pp", "excess_vs_qqq_ann_pp",
               "fund_tr_pct", "qqq_tr_pct", "dist_pct"]


def build_history(rows, ses):
    summary, years = [], []
    for arm, tic in ARMS:
        rs = sorted([r for r in rows if r["arm"] == arm], key=lambda r: r["week"])
        if not rs or arm not in ses:
            continue
        sp = float(ses[arm]["sesoi_pp"])
        scopes = [("full", rs)]
        bounds = [("SESOI", sp)]
        if tic == "QYLD":
            scopes += [("to %s" % QYLD_SPLIT, [r for r in rs if r["week_end"] <= QYLD_SPLIT]),
                       ("after %s" % QYLD_SPLIT, [r for r in rs if r["week_end"] > QYLD_SPLIT])]
            bounds.append(("fixed ±4 pp", FIXED_BOUND_PP))
        for scope, sub in scopes:
            for bn, bv in bounds:
                b = _block(arm, tic, scope, sub, bn, bv) if sub else None
                if b:
                    summary.append(b)
        by = {}
        for r in rs:
            by.setdefault(r["week_end"][:4], []).append(r)
        for y in sorted(by):
            g = by[y]
            cf = cq = 1.0
            for r in g:
                cf *= 1 + float(r["r_fund"]) / 100.0
                cq *= 1 + float(r["r_qqq"]) / 100.0
            years.append({"arm": arm, "ticker": tic, "year": y, "n_weeks": len(g),
                          "excess_ann_pp": r6(mean([float(r["excess"]) for r in g]) * 52.0),
                          "excess_vs_qqq_ann_pp": r6(
                              mean([float(r["excess_vs_qqq"]) for r in g]) * 52.0),
                          "fund_tr_pct": r6((cf - 1) * 100), "qqq_tr_pct": r6((cq - 1) * 100),
                          "dist_pct": r6(sum(float(r["dist_pct"]) for r in g))})
    return summary, years


def history(data=None):
    data = data or fetch(HISTORY_START)
    ses = sesoi(data)
    rows = history_rows(data)
    summary, years = build_history(rows, ses)
    hist_fields = [f for f in WEEK_FIELDS if f != "graded_at"]
    _write(os.path.join(HIST, "weeks.csv.gz"), hist_fields, rows, gz=True)
    _write(os.path.join(HIST, "summary.csv"), SUMMARY_FIELDS, summary)
    _write(os.path.join(HIST, "by_year.csv"), YEAR_FIELDS, years)
    try:
        import yfinance
        yfv = yfinance.__version__
    except Exception:
        yfv = ""
    lo = min(v[0][0] for v in data.values() if v)
    run = [{"key": k, "value": v} for k, v in [
        ("label", "EXPLORATORY history run, not a verdict (HYPOTHESES.md, History run for "
                  "Experiment 14)"),
        ("run_at", datetime.now(timezone.utc).isoformat(timespec="seconds")),
        ("git_sha", os.environ.get("GITHUB_SHA", "")),
        ("freeze_date", FREEZE_DATE), ("freeze_commit", FREEZE_COMMIT),
        ("last_week_monday", LAST_PRE_WEEK), ("data_source", "Yahoo via yfinance, "
                                                             "auto_adjust=False + Dividends"),
        ("yfinance_version", yfv), ("boot", BOOT), ("block_weeks", BLOCK), ("seed", SEED),
        ("beta_weeks", BETA_WEEKS), ("beta_min_valid", BETA_MIN_VALID),
        ("prices_sha256", prices_sha(data, lo, FREEZE_DATE))] +
        [("%s_bars" % t, "%s..%s (%d)" % (v[0][0], v[-1][0], len(v)) if v else "none")
         for t, v in sorted(data.items())]]
    _write(os.path.join(HIST, "run.csv"), ["key", "value"], run)
    print("income_eval history: %d scored weeks, %d summary rows -> %s"
          % (len(rows), len(summary), HIST))
    return 0


# --------------------------------------------------------------- selftest
def _synth(start, n_days, drift, beta=1.0, base=None, div_every=0, div_amt=0.0, seed=1):
    import random
    rnd = random.Random(seed)
    d, px, out, k, i = _d(start), 100.0, [], 0, 0
    while k < n_days:
        if d.weekday() < 5:
            r = drift + (beta * base[k] if base else rnd.gauss(0, 0.01))
            px *= 1 + r
            dv = div_amt if (div_every and k and k % div_every == 0) else 0.0
            if dv:
                px -= dv                       # price drops by the payment on the ex-date
            out.append((d.isoformat(), px, dv))
            k += 1
        d += timedelta(days=1)
    return out


def _selftest():
    global DATA, REPORT
    import random
    import tempfile

    # ---- frozen constants and calendar arithmetic
    assert FREEZE_DATE == "2026-12-10" and BETA_WEEKS == 104 and MIN_WEEKS == 50
    assert abs(SESOI_MULT - 3.24) < 1e-12 and BOOT == 10000 and BLOCK == 4
    assert [t for _, t in ARMS] == ["JEPQ", "QQQI", "QYLD"]
    assert monday("2026-12-10") == "2026-12-07" and monday("2026-12-14") == "2026-12-14"
    assert week_shift(FIRST_FORWARD_WEEK, WINDOW_WEEKS - 1) == CUTOFF_WEEK
    assert (_d(CUTOFF_WEEK) + timedelta(days=4)).isoformat() == "2027-12-10"
    assert (_d(LAST_PRE_WEEK) + timedelta(days=4)).isoformat() == "2026-12-04"
    assert week_shift(LAST_PRE_WEEK, 2) == FIRST_FORWARD_WEEK

    # ---- weekly total return with a distribution, and a holiday Friday
    rows = [("2026-11-20", 100.0, 0.0), ("2026-11-23", 101.0, 0.0),
            ("2026-11-24", 99.0, 1.0), ("2026-11-25", 100.0, 0.0),
            ("2026-11-27", 102.0, 0.0)]            # Thanksgiving Thursday closed
    w = weekly(rows)
    assert list(w) == ["2026-11-23"]
    wk = w["2026-11-23"]
    assert wk["start"] == "2026-11-20" and wk["end"] == "2026-11-27" and wk["n"] == 4
    g = (101 / 100.0) * ((99 + 1) / 101.0) * (100 / 99.0) * (102 / 100.0)
    assert abs(wk["tr"] - (g - 1) * 100) < 1e-9 and abs(wk["dist_pct"] - 1.0) < 1e-12
    # a missing calendar week and a data hole are not scored; a holiday Monday is fine
    assert "2026-11-23" not in weekly([("2026-11-06", 100.0, 0), ("2026-11-23", 101.0, 0)])
    assert "2026-11-16" in weekly([("2026-11-13", 100.0, 0), ("2026-11-17", 101.0, 0)])
    assert "2026-11-16" not in weekly([("2026-11-13", 100.0, 0), ("2026-11-16", 100.0, 0),
                                       ("2026-11-22", 101.0, 0)])   # 6-day hole inside
    # a distribution on a non-session day is credited to the next session
    assert clean_rows([("2026-11-20", 100.0, 0.0), ("2026-11-21", None, 0.5),
                       ("2026-11-23", 99.0, 0.0)])[-1] == ("2026-11-23", 99.0, 0.5)

    # ---- beta: OLS, clipped, past weeks only
    assert abs(ols_slope([2 * x for x in [1, 2, 3, 4]], [1, 2, 3, 4]) - 2.0) < 1e-12
    assert clip01(1.7) == 1.0 and clip01(-0.2) == 0.0 and clip01(0.6) == 0.6
    rnd = random.Random(5)
    n_days = 5 * 140
    base = [rnd.gauss(0.0004, 0.012) for _ in range(n_days)]
    q = _synth("2024-01-01", n_days, 0.0, 1.0, base)
    f = _synth("2024-01-01", n_days, 0.0, 0.6, base)
    b = _synth("2024-01-01", n_days, 0.00015, 0.0, [0.0] * n_days)
    qw, fw, bw = weekly(q), weekly(f), weekly(b)
    ms = sorted(fw)
    m = ms[110]
    beta, nb = rolling_beta(fw, qw, m)
    assert nb == 104 and abs(beta - 0.6) < 0.02, (beta, nb)
    fw2 = dict(fw)
    fw2[m] = dict(fw[m], tr=fw[m]["tr"] + 50.0)              # shock the scored week itself
    assert rolling_beta(fw2, qw, m)[0] == beta               # no look-ahead
    assert rolling_beta(fw, qw, ms[50])[0] is None           # too little history
    # 104 weeks of history must EXIST: a series starting 103 weeks back is too short even
    # though it has more than BETA_MIN_VALID valid weeks
    m104 = week_shift(min(fw), BETA_WEEKS)
    assert rolling_beta(fw, qw, week_shift(m104, -1))[0] is None
    assert rolling_beta(fw, qw, m104)[0] is not None
    row = score_week("14A", "TEST", m, fw, qw, bw, "")
    ctrl = beta * qw[m]["tr"] + (1 - beta) * bw[m]["tr"]
    assert abs(float(row["excess"]) - (fw[m]["tr"] - ctrl)) < 1e-5
    bw_bad = dict(bw)
    bw_bad[m] = dict(bw[m], n=bw[m]["n"] - 1)
    assert score_week("14A", "TEST", m, fw, qw, bw_bad, "") is None     # misaligned week

    # ---- window boundary (choice 6)
    assert not in_window({"start": "2026-12-04"}) and not in_window({"start": "2026-12-10"})
    assert in_window({"start": "2026-12-11"})

    # ---- bootstrap, p, decision rule, labels
    import numpy as np
    x = [0.1] * 60
    mm = mbb_means(x)
    assert len(mm) == BOOT and abs(float(mm.mean()) - 0.1) < 1e-12
    assert np.array_equal(mbb_means([1.0, -1.0, 0.5] * 20), mbb_means([1.0, -1.0, 0.5] * 20))
    assert mbb_means([1.0] * 7) is None
    nul = [rnd.gauss(0, 1) for _ in range(300)]
    s0 = summarise(nul)
    assert s0["ci95"][0] < 0 < s0["ci95"][1] and s0["p"] > 0.05
    assert s0["ci90"][0] >= s0["ci95"][0] and s0["ci90"][1] <= s0["ci95"][1]
    pos = [v + 1.0 for v in nul]
    sp = summarise(pos)
    assert decide(pos, sp, 5.0) == "CLEARS THE BAR" and sp["p"] < 0.01
    neg = [v - 1.0 for v in nul]
    assert decide(neg, summarise(neg), 5.0) == "SIGNIFICANTLY NEGATIVE"
    tiny = [rnd.gauss(0, 0.01) for _ in range(300)]
    assert decide(tiny, summarise(tiny), 5.0) == "EQUIVALENT TO ZERO"
    assert decide(nul, s0, 1.0).startswith("UNDERPOWERED")
    # CI above zero but the direction failed one of the last 3 snapshots
    late = [0.3] * 100 + [-40.0]
    sl = {"ci95": (1.0, 2.0), "ci90": (1.1, 1.9), "mean_w": 0.1, "median_w": 0.3}
    assert decide(late, sl, 5.0).startswith("UNDERPOWERED — interval above zero")
    assert snapshots_hold([0.3] * 100) and not snapshots_hold(late)
    assert label(pos, sp, 4.0) == "above zero" and label(tiny, summarise(tiny), 4.0) == \
        "inside ±4"
    assert abs(bh_adjust([0.01, 1.0, 1.0])[0] - 0.03) < 1e-12

    # ---- SESOI formula: ceil(3.24 x TE_pre), pre-freeze weeks only (data runs past the freeze)
    n_days = 5 * 170
    base = [rnd.gauss(0.0004, 0.012) for _ in range(n_days)]
    noise = [rnd.gauss(0, 0.004) for _ in range(n_days)]
    q = _synth("2023-11-06", n_days, 0.0, 1.0, base)
    f = _synth("2023-11-06", n_days, 0.0, 0.7, [bb + nn / 0.7 for bb, nn in zip(base, noise)],
               div_every=21, div_amt=0.8)
    b = _synth("2023-11-06", n_days, 0.00015, 0.0, [0.0] * n_days)
    data = {BENCH: q, CASH: b, "JEPQ": f, "QQQI": f, "QYLD": f}
    srows = compute_sesoi(data)
    assert len(srows) == 3
    r0 = srows[0]
    assert r0["last_week_end"] == "2026-12-04" and r0["n_weeks"] == 104
    assert r0["sesoi_pp"] == int(math.ceil(SESOI_MULT * float(r0["te_pre_pp"]) - 1e-12))
    assert 0.5 < float(r0["beta"]) < 0.9 and len(r0["prices_sha256"]) == 64

    # ---- end to end on synthetic data: sesoi lock, grade, idempotency, one look, history
    with tempfile.TemporaryDirectory() as td:
        keep = (DATA, REPORT)
        DATA, REPORT = os.path.join(td, "experiments"), os.path.join(td, "r.md")
        try:
            # data that runs to 2027-12-20 so the cutoff week is complete
            n_days = 5 * 220
            base = [rnd.gauss(0.0004, 0.012) for _ in range(n_days)]
            nz = [rnd.gauss(0, 0.004) for _ in range(n_days)]
            q = _synth("2023-11-06", n_days, 0.0, 1.0, base)
            f = _synth("2023-11-06", n_days, 0.0, 0.7, [bb + nn / 0.7 for bb, nn in
                                                        zip(base, nz)])
            b = _synth("2023-11-06", n_days, 0.00015, 0.0, [0.0] * n_days)
            assert q[-1][0] > "2027-12-13", q[-1][0]
            full = {BENCH: q, CASH: b, "JEPQ": f, "QQQI": f, "QYLD": f}
            # a run before the window: SESOI locks, nothing forward is graded
            pre = {k: [r for r in v if r[0] <= "2026-12-16"] for k, v in full.items()}
            sesoi(pre)
            grade(pre)
            assert len(_read(_paths()["sesoi"])) == 3 and not _read(_paths()["weeks"])
            # later run: forward weeks only, first one ends 2026-12-18
            mid = {k: [r for r in v if r[0] <= "2027-06-01"] for k, v in full.items()}
            grade(mid)
            got = _read(_paths()["weeks"])
            assert got and min(r["week_end"] for r in got) == "2026-12-18"
            assert all(r["week_start"] > FREEZE_DATE for r in got)
            n1 = len(got)
            grade(mid)
            assert len(_read(_paths()["weeks"])) == n1             # idempotent
            report(today="2027-06-02")
            txt = io.open(REPORT, encoding="utf-8").read()
            assert "accruing" in txt and "CI [" not in txt and "UNDERPOWERED" not in txt
            assert not _read(_paths()["verdicts"])
            # SESOI is not recomputed by later data
            s_before = _read(_paths()["sesoi"])
            sesoi(full)
            assert _read(_paths()["sesoi"]) == s_before
            # after the 52nd week: lock once, never recompute
            grade(full)
            report(today="2027-12-21")
            v1 = _read(_paths()["verdicts"])
            assert len(v1) == 3 and all(int(r["n_weeks"]) == 52 for r in v1)
            assert all(r["last_week_end"] == "2027-12-10" for r in v1)
            assert len(_read(_paths()["fdr"])) == 3
            report(today="2028-01-05")
            assert _read(_paths()["verdicts"]) == v1                # displayed, not redone
            # history run labels and files
            hr = history_rows(full)
            assert hr and max(r["week_end"] for r in hr) == "2026-12-04"
            assert all(r["week_end"] <= FREEZE_DATE for r in hr)
            summ, yrs = build_history(hr, {r["arm"]: r for r in _read(_paths()["sesoi"])})
            scopes = {(r["ticker"], r["scope"], r["bound"]) for r in summ}
            assert ("QYLD", "full", "fixed ±4 pp") in scopes
            assert ("JEPQ", "full", "fixed ±4 pp") not in scopes
            assert all(r["label"] in ("above zero", "below zero", "unclear")
                       or r["label"].startswith("inside ±") for r in summ)
            assert yrs
            # an empty file still gets a header
            pth = os.path.join(td, "e", "x.csv")
            os.makedirs(os.path.dirname(pth))
            io.open(pth, "w").close()
            _append(pth, ["a"], [{"a": 1}])
            assert io.open(pth).read().startswith("a\n")
        finally:
            DATA, REPORT = keep
    print("income_eval selftest PASS — calendar, weekly total return, distributions, beta "
          "(OLS, clip, no look-ahead), alignment, window boundary, block bootstrap, decision "
          "rule, snapshots, SESOI formula and lock, idempotent grading, one look, history labels")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", nargs="?", default="report",
                    choices=["sesoi", "grade", "report", "history"])
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return _selftest()
    if a.command == "sesoi":
        sesoi()
        return 0
    if a.command == "history":
        return history()
    if a.command == "grade":
        return report(data_last=grade())
    return report()


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(main())                       # a failing selftest must fail loudly
    try:
        sys.exit(main())
    except Exception as e:
        print("income_eval: non-fatal error %s: %s" % (type(e).__name__, e))
        sys.exit(0)
