"""Experiment 15 — the two calendar claims, on markets this project has never looked at.

Plan: HYPOTHESES.md, "Registration batch #14 — EXPERIMENT 15". This script and that text were
committed before this script had ever fetched a price (the commit order on the branch is the
proof). It runs only by hand (workflow_dispatch), never on a pull request, so opening or
updating the PR cannot run it.

  15A  turn-of-month: close-to-close returns on the last 4 + first 3 trading days of each month
       beat the other sessions. 15 national indices.
  15B  overnight beats intraday: (open / previous close - 1) - (close / open - 1) per session.
       11 home-listed index ETFs, because an index's own "open" is often a stale level built
       from the previous close of stocks that have not yet traded.

Window: sessions 2006-01-03 to 2025-12-31, each market on its own exchange calendar (the
sessions Yahoo serves). Prices: Yahoo daily bars, yfinance 1.7.0, auto_adjust=False.

    python backtest_exp15.py selftest
    python backtest_exp15.py run        # writes backtests/exp15-history/
"""
import csv
import math
import os
import sys
from collections import defaultdict
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
START, END = "2006-01-03", "2025-12-31"
HALF = "2015-12-31"                       # halves: 2006-2015 and 2016-2025
TOM_LAST, TOM_FIRST = 4, 3
GATE_SHARE = 0.05                         # a market-year with >5% bad sessions is dropped
Z975 = 2.241403                           # two-sided 97.5% (alpha 0.025 per claim, Bonferroni m=2)
OUT = os.path.join(HERE, "backtests", "exp15-history")
UNIVERSE = os.path.join(HERE, "universes", "exp15-markets.csv")


# ------------------------------------------------------------------ turn-of-month
def tom_cycles(sessions):
    """sessions: sorted list of (date_str, close). Returns list of (key, d) where key is the
    calendar month of the window's first-3 part ("YYYY-MM") and d = mean(TOM returns) -
    mean(other returns) within that cycle. A cycle runs from the session after the previous
    TOM window through the end of this one. The first and last (incomplete) months are
    never used."""
    rets = []
    for i in range(1, len(sessions)):
        p0, p1 = sessions[i - 1][1], sessions[i][1]
        rets.append((sessions[i][0], p1 / p0 - 1.0))
    months = defaultdict(list)
    for d, r in rets:
        months[d[:7]].append((d, r))
    keys = sorted(months)
    part = {}                                  # d -> "last" | "first" | None
    for k in keys[1:-1]:                       # drop the truncated first and last months
        days = months[k]
        for j, (d, _) in enumerate(days):
            part[d] = ("last" if j >= len(days) - TOM_LAST else
                       "first" if j < TOM_FIRST else None)
    res, tom, rest, start = [], [], [], None
    for d, r in rets:
        if d not in part:
            continue
        if part[d]:
            if not tom:
                start = (part[d], d[:7])
            tom.append(r)
            continue
        if tom:                                # a TOM run just ended: close its cycle
            # keep only complete windows (begun in a month's last 4) with control sessions
            if start[0] == "last" and len(tom) == TOM_LAST + TOM_FIRST and rest:
                res.append((first3_key(start[1]), sum(tom) / len(tom) - sum(rest) / len(rest)))
            tom, rest = [], []
        rest.append(r)
    return res


def first3_key(month_of_first_tom_day):
    """The window starts in month M (its last 4 days), so its first-3 part is month M+1."""
    y, m = int(month_of_first_tom_day[:4]), int(month_of_first_tom_day[5:])
    y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return f"{y:04d}-{m:02d}"


# ------------------------------------------------------------------ overnight vs intraday
def overnight_rows(bars):
    """bars: sorted list of (date_str, open, high, low, close, volume). Returns
    (rows, bad) where rows = [(date, overnight - intraday)] and bad = sessions failing the
    quality gate: missing or non-positive price, open outside [low, high], zero volume, or an
    open exactly equal to the previous close (a stale open)."""
    rows, bad = [], []
    for i in range(1, len(bars)):
        d, o, h, l, c, v = bars[i]
        pc = bars[i - 1][4]
        vals = (o, h, l, c, pc)
        if any(x is None or not math.isfinite(x) or x <= 0 for x in vals) \
                or not (l <= o <= h) or not v or o == pc:
            bad.append(d)
            continue
        rows.append((d, (o / pc - 1.0) - (c / o - 1.0)))
    return rows, bad


def gate_years(rows, bad):
    """Drop every market-year where more than GATE_SHARE of sessions failed the gate."""
    n, b = defaultdict(int), defaultdict(int)
    for d, _ in rows:
        n[d[:4]] += 1
    for d in bad:
        n[d[:4]] += 1
        b[d[:4]] += 1
    dropped = {y for y in n if b[y] > GATE_SHARE * n[y]}
    return [(d, x) for d, x in rows if d[:4] not in dropped], sorted(dropped)


def iso_week(d):
    y, w, _ = date.fromisoformat(d).isocalendar()
    return f"{y}-W{w:02d}"


# ------------------------------------------------------------------ inference
def clustered(vals, keys):
    """Mean and one-way cluster-robust SE (CR1)."""
    n = len(vals)
    if n < 2:
        return None, None
    mu = sum(vals) / n
    by = defaultdict(float)
    for v, k in zip(vals, keys):
        by[k] += v - mu
    G = len(by)
    if G < 2:
        return mu, None
    var = sum(s * s for s in by.values()) / (n * n) * G / (G - 1)
    return mu, math.sqrt(var)


def label(rows_by_market, key_fn):
    """rows_by_market: {market: [(date_or_key, value)]}. Primary: pooled mean, SE clustered
    on the calendar key (cycle month for 15A, ISO week for 15B). REPLICATES needs the 97.5%
    CI above zero, more than half of markets with a positive own mean, and both halves'
    pooled means positive. REVERSES: the 97.5% CI below zero. Otherwise DOES NOT REPLICATE."""
    vals, keys, mkts = [], [], []
    for m, rs in rows_by_market.items():
        for k, v in rs:
            vals.append(v)
            keys.append(key_fn(k))
            mkts.append(m)
    mu, se = clustered(vals, keys)
    if mu is None or se is None:
        return {"label": "INSUFFICIENT DATA"}
    lo, hi = mu - Z975 * se, mu + Z975 * se
    own = {m: sum(v for _, v in rs) / len(rs) for m, rs in rows_by_market.items() if rs}
    pos = sum(1 for v in own.values() if v > 0)
    halves = []
    for first in (True, False):
        hv = [v for m, rs in rows_by_market.items() for k, v in rs if (k <= HALF[:len(k)]) == first]
        halves.append(sum(hv) / len(hv) if hv else None)
    _, se_m = clustered(vals, mkts)
    if lo > 0 and pos * 2 > len(own) and all(h is not None and h > 0 for h in halves):
        lab = "REPLICATES"
    elif hi < 0:
        lab = "REVERSES"
    else:
        lab = "DOES NOT REPLICATE"
    return {"label": lab, "n": len(vals), "markets": len(own), "clusters": len(set(keys)),
            "mean_pp": mu * 100, "se_pp": se * 100, "ci975_lo_pp": lo * 100,
            "ci975_hi_pp": hi * 100, "markets_positive": pos, "half1_pp": (halves[0] or 0) * 100,
            "half2_pp": (halves[1] or 0) * 100, "se_market_clustered_pp": (se_m or 0) * 100,
            "own_means_pp": {m: round(v * 100, 4) for m, v in own.items()}}


# ------------------------------------------------------------------ run
def fetch(symbol):
    import yfinance as yf
    df = yf.download(symbol, start="2005-11-01", end="2026-01-15", auto_adjust=False,
                     progress=False, actions=False, multi_level_index=False)
    out = []
    for ts, r in df.iterrows():
        d = ts.strftime("%Y-%m-%d")
        f = lambda k: float(r[k]) if k in r and r[k] == r[k] else None  # noqa: E731
        out.append((d, f("Open"), f("High"), f("Low"), f("Close"), f("Volume")))
    return out


def run():
    os.makedirs(OUT, exist_ok=True)
    uni = list(csv.DictReader(open(UNIVERSE)))
    tom, ovn, log = {}, {}, []
    for u in uni:
        bars = [b for b in fetch(u["symbol"]) if b[0] <= END]
        if not bars:
            log.append({"claim": u["claim"], "market": u["market"], "symbol": u["symbol"],
                        "status": "dropped: no data", "sessions": 0, "years_dropped": ""})
            continue
        if u["claim"] == "15A":
            s = [(d, c) for d, _o, _h, _l, c, _v in bars if c and c > 0 and math.isfinite(c)]
            cyc = [(k, v) for k, v in tom_cycles(s) if START[:7] <= k <= END[:7]]
            tom[u["market"]] = cyc
            log.append({"claim": "15A", "market": u["market"], "symbol": u["symbol"],
                        "status": "used" if cyc else "dropped: no cycles", "sessions": len(s),
                        "years_dropped": ""})
        else:
            rows, bad = overnight_rows(bars)
            rows = [(d, x) for d, x in rows if START <= d <= END]
            bad = [d for d in bad if START <= d <= END]
            kept, dropped = gate_years(rows, bad)
            ovn[u["market"]] = kept
            log.append({"claim": "15B", "market": u["market"], "symbol": u["symbol"],
                        "status": "used" if kept else "dropped: failed gate", "sessions": len(kept),
                        "years_dropped": " ".join(dropped)})
    a = label({m: v for m, v in tom.items() if v}, lambda k: k)
    b = label({m: v for m, v in ovn.items() if v}, iso_week)
    with open(os.path.join(OUT, "markets.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(log[0]))
        w.writeheader()
        w.writerows(log)
    cols = ["claim", "label", "n", "markets", "clusters", "mean_pp", "se_pp", "ci975_lo_pp",
            "ci975_hi_pp", "markets_positive", "half1_pp", "half2_pp", "se_market_clustered_pp"]
    with open(os.path.join(OUT, "summary.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for name, r in (("15A-TOM", a), ("15B-OVERNIGHT", b)):
            w.writerow([name] + [r.get(c, "") for c in cols[1:]])
    with open(os.path.join(OUT, "by_market.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["claim", "market", "own_mean_pp"])
        for name, r in (("15A-TOM", a), ("15B-OVERNIGHT", b)):
            for m, v in (r.get("own_means_pp") or {}).items():
                w.writerow([name, m, v])
    print(open(os.path.join(OUT, "summary.csv")).read())


# ------------------------------------------------------------------ selftest
def selftest():
    import random
    from datetime import timedelta
    # trading days Mon-Fri across 2006-2009
    d, days = date(2006, 1, 2), []
    while d <= date(2009, 12, 31):
        if d.weekday() < 5:
            days.append(d.isoformat())
        d += timedelta(days=1)
    # 1. TOM: a series that rises 1% only on TOM days gives d = +1% in every complete cycle
    by_m = defaultdict(list)
    for x in days:
        by_m[x[:7]].append(x)
    is_tom = {}
    for m, ds in by_m.items():
        for j, x in enumerate(ds):
            is_tom[x] = j < TOM_FIRST or j >= len(ds) - TOM_LAST
    px, s = 100.0, [(days[0], 100.0)]
    for x in days[1:]:
        px *= 1.01 if is_tom[x] else 1.0
        s.append((x, px))
    cyc = tom_cycles(s)
    assert len(cyc) >= 40 and all(abs(v - 0.01) < 1e-12 for _, v in cyc), cyc[:3]
    assert cyc[0][0] == "2006-03"            # first complete window: end of Feb + start of Mar
    # 2. overnight: open 1% above prior close, close back at prior close
    bars, c = [], 100.0
    for x in days:
        o = c * 1.01
        bars.append((x, o, o * 1.001, c * 0.999, c, 1000.0))
    rows, bad = overnight_rows(bars)
    assert not bad and all(abs(v - (0.01 - (1 / 1.01 - 1))) < 1e-12 for _, v in rows)
    # 3. gate: stale opens on >5% of 2007's sessions drop 2007 only
    stale = [(x, (bars[i - 1][4] if (x[:4] == "2007" and i % 10 == 0 and i) else o), h, l, cc, v)
             for i, (x, o, h, l, cc, v) in enumerate(bars)]
    rows, bad = overnight_rows(stale)
    kept, dropped = gate_years(rows, bad)
    assert dropped == ["2007"] and all(x[:4] != "2007" for x, _ in kept)
    # 4. labels: a clear positive effect across 10 markets replicates; noise does not
    rnd = random.Random(1)
    days = [x for x in (date(2006, 1, 2) + timedelta(days=i) for i in range(0, 5100, 3))
            if x.weekday() < 5 and x.year <= 2019]
    days = [x.isoformat() for x in days]
    pos = {f"M{i}": [(x, 0.002 + rnd.gauss(0, 0.002)) for x in days] for i in range(10)}
    assert label(pos, iso_week)["label"] == "REPLICATES"
    noise = {f"M{i}": [(x, rnd.gauss(0, 0.01)) for x in days] for i in range(10)}
    assert label(noise, iso_week)["label"] in ("DOES NOT REPLICATE", "REVERSES")
    neg = {m: [(x, -v) for x, v in rs] for m, rs in pos.items()}
    assert label(neg, iso_week)["label"] == "REVERSES"
    # one market carrying the pooled mean while the rest are negative does not replicate
    lop = {f"M{i}": [(x, -0.0005) for x in days] for i in range(9)}
    lop["BIG"] = [(x, 0.02) for x in days]
    assert label(lop, iso_week)["label"] != "REPLICATES"
    # 5. clustered SE: perfectly correlated duplicates do not shrink the SE
    v = [rnd.gauss(0, 1) for _ in range(200)]
    k = list(range(200))
    _, se1 = clustered(v, k)
    _, se2 = clustered(v + v, k + k)
    assert abs(se1 - se2) / se1 < 0.02
    print("backtest_exp15 selftest: all checks passed")


if __name__ == "__main__":
    {"selftest": selftest, "run": run}.get((sys.argv[1:] or ["selftest"])[0], selftest)()
