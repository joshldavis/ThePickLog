#!/usr/bin/env python3
"""
One-off, reproducible correction for the two issues in the 2026-12-26 weekly audit.
Both are on NCT rows. Five outcome rows change in total.

1. A REVERSE SPLIT INSIDE FOUR 5-DAY WINDOWS
    NCT did a 1-for-8 reverse split effective 2026-11-16 (Nasdaq alert ECA2026-820). Yahoo
    served the bars before it on the old scale and the bars after it on the new one, so the
    grader compared a post-split close with a pre-split entry and read an 8x price change
    that never happened. Rows: 11-10, 11-12 (v0.2 and v0.3) and 11-13.

    Checkable from our own files: scale_preflight.csv holds the same 2026-11-13 close twice,
    6.2248 (checked 11-16) and 0.778 (checked 11-17). 6.2248 / 0.778 = 8.0.

    The post-split bars are put on the entry day's scale (price / 8, volume x 8, kept exact,
    so multiplying by 8 gives the stored bar back). ret_open_5dclose_net and mfe_5d are then
    recomputed with the grader's own formula. mae_5d does not change: every low is pre-split.
    The entry bar is untouched, so entry_open, same_day_close, ret_open_close_net and win do
    not change on these four rows. No price is re-downloaded.

2. A WIN FLAG ON A ZERO RETURN
    NCT 2026-12-08 opened at 5.50 and closed at 5.61, exactly +2%, so the net after the 2%
    haircut is 0.00. A win needs more than 0. The grader tested the unrounded value, which
    carried a floating-point residue of +1.8e-15, and wrote win = 1. It becomes 0.

    python fix_nct_split_2026_12_28.py            apply corrections/nct-split-2026-12-28.csv
    python fix_nct_split_2026_12_28.py --check    every row recomputes; win == (net > 0)

    Every cell is checked against its expected OLD value before it is changed; every other
    line stays byte-identical; re-running is a no-op. No separate ledger event: the first
    scheduled CI scan or grade after merge seals the corrected files (as on 2026-11-23).
"""
import csv, sys
from collections import defaultdict

from fix_paths5d_2026_11_23 import check as check_paths, rewrite, same

CORR = "corrections/nct-split-2026-12-28.csv"


def check():
    rc = check_paths()
    bad = [o for o in csv.DictReader(open("outcomes.csv")) if o["ret_open_close_net"]
           and (float(o["ret_open_close_net"]) > 0) != (o["win"] == "1")]
    print(f"{len(bad)} graded row(s) where the win flag disagrees with the stored net")
    for o in bad:
        print(f"  {o['ticker']:<6} {o['trading_date']}  net {o['ret_open_close_net']}  win {o['win']}")
    return 1 if bad else rc


def main():
    if "--check" in sys.argv:
        return check()
    oc, pc = defaultdict(list), defaultdict(list)
    for c in csv.DictReader(open(CORR)):
        if c["file"] == "outcomes.csv":
            oc[c["pick_id"]].append(c)
        else:
            idx, fld = c["field"].split(".", 1)
            pc[(c["pick_id"], idx.replace("session", ""))].append(dict(c, field=fld))
    errors, seen = [], set()

    def apply(cells, label):
        def fn(key, row):
            seen.add(key)
            out = dict(row)
            for c in cells[key]:
                f, cur = c["field"], row.get(c["field"], "")
                if same(cur, c["new"]):
                    continue                                   # already applied
                if not same(cur, c["old"]):
                    errors.append(f"{label} {key} {f}: expected {c['old']!r}, found {cur!r}")
                    return None
                out[f] = c["new"]
            return out
        return fn

    o_bytes, n_o = rewrite("outcomes.csv", lambda r: r["pick_id"] if r["pick_id"] in oc else None,
                           apply(oc, "outcomes"))
    p_bytes, n_p = rewrite("paths.csv",
                           lambda r: (r["pick_id"], r["session_idx"]) if (r["pick_id"], r["session_idx"]) in pc else None,
                           apply(pc, "paths"))
    errors += [f"no such row: {k}" for k in (set(oc) | set(pc)) - seen]
    if errors:
        print("REFUSED — nothing written. First mismatches:")
        print("\n".join(errors[:20]))
        return 1
    open("outcomes.csv", "wb").write(o_bytes)
    open("paths.csv", "wb").write(p_bytes)
    print(f"outcomes.csv: {n_o} rows changed · paths.csv: {n_p} rows changed")
    return check()


if __name__ == "__main__":
    sys.exit(main())
