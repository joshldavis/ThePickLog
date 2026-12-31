#!/usr/bin/env python3
"""
One-off, reproducible correction for the AMTD bar in the 2026-12-26 weekly audit (#47).
One outcome row and one path bar change.

    AMTD changed its ADS ratio from 6 to 360 Class A shares effective 2026-10-19 (company 6-K),
    which acts as a 1-for-60 reverse split. When the 10-15 pick was graded on 10-23, Yahoo had
    put every bar in the window on the new scale except one: 2026-10-16, the last session
    before the change. That bar's low (0.455) was read against a post-split entry (34.8), so
    mae_5d said the stock fell 98.69%.

    Checkable from our own files: candidates.csv holds AMTD's price on the morning of 10-16 as
    0.54, the scale of the stored 10-16 bar (open 0.458). The bars either side of it close at
    34.08 and open at 26.21.

    The 10-16 bar is put on the entry bar's scale (price x 60, volume / 60; exact, so dividing
    by 60 gives the stored bar back). mae_5d is then recomputed with the grader's own formula:
    the window's low is now 23.71 on 10-20, so -98.69 becomes -31.87. mfe_5d (10-15 high),
    ret_open_5dclose_net (10-22 close), ret_open_close_net, entry_open and win do not change.
    No price is re-downloaded.

    python fix_amtd_split_2026_12_31.py            apply corrections/amtd-split-2026-12-31.csv
    python fix_amtd_split_2026_12_31.py --check    every row recomputes; win == (net > 0)

    Same engine and guarantees as fix_nct_split_2026_12_28.py: every cell is checked against its
    expected OLD value first, every other line stays byte-identical, re-running is a no-op.
"""
import sys

import fix_nct_split_2026_12_28 as engine

engine.CORR = "corrections/amtd-split-2026-12-31.csv"

if __name__ == "__main__":
    sys.exit(engine.main())
