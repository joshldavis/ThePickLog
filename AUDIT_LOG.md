# ThePickLog — Audit Log

## 2027-01-02 — Weekly verifiability audit — **⚠️ Issues found (1)**

*Snapshot: live build `1f17a0b` ("data: scan 2027-01-02"; build stamp `2027-01-02 06:03 ET · 1f17a0b`). All five served CSVs match `origin/main@1f17a0b` (byte counts, plus the first 6 bytes of each SHA-256 compared in-page: `8e79726b…` picks, 494,682 B; `e77b4c48…` outcomes, 344,752 B; `5ebc6e6d…` paths; `2f5bd364…` skipped_sessions; `0184f23a…` scale_preflight). Latest cohort is 12-31.*

Every Track-record figure re-derives from the CSVs: an independent Python recompute, the page's own `aggregateReal()` and the rendered page agree. **The failure is in hardcoded prose:** the note on the 39 scale-mismatch exclusions says removing them makes the record look worse. It makes it look slightly better. Last week's two failures (#46, #47) are fixed.

- **⚠️ Claims == data, scale-mismatch exclusion note: FAIL (new finding; two sentences in one paragraph, `index.html` L2626).**
  - **1. The direction is wrong.** The page says: "Note the direction: removing them makes our record very slightly *worse*, not better." Every headline figure moves the other way:

    | figure | with the 39 rows | without (published) |
    |---|---|---|
    | mean net | −1.840 | **−1.748** |
    | median net | −2.65 | **−2.62** |
    | win rate | 34.40% | **34.54%** |
    | avg worst dip | −19.96 | **−19.70** |
    | 5-day swing | −8.05 | **−7.77** |

    - The 39 rows average −7.69% net. At the page's precision the mean shows −1.7% instead of −1.8%. Tier A goes −1.68 → −1.57, C −0.98 → −0.78, D −2.37 → −2.35; B has no such rows. The page's own parsed record gives the same means.
    - **It was not true of the mean when it shipped either** (`af791b8`, 2026-09-12). Rebuilt from today's files, the 10 rows excluded then moved the mean from −2.37 to −2.30. The sentence holds for the 7 VMAR rows alone, not for the 10. The 2026-09-12 entry below makes the same claim and this entry supersedes that line.
    - Earlier audits checked this note's count and per-ticker tally, not its direction. The exclusion itself is sound: the rule is fixed, public and reproduces exactly. Only the statement about who it favours is false, and it errs in our favour.
  - **2. The "worst case" is out of date.** The page says: "in the worst case we screened a $0.72 price against a stock that actually opened at $7.56, a factor of ten". That is VMAR 08-26 (10.5×). Two excluded rows are now further off: AMTD 10-15, $0.5279 vs $34.80 (**65.9×**), and NCT 09-15, $0.50 vs $7.725 (**15.5×**).
  - **Fix:**
    - Compute both sentences from the same data as the table, as `tierOrderingSentence()` does. For the direction, take the mean net with and without `tr.rescaled` and print both values and whichever way it runs. For the worst case, pick the excluded row with the largest `max(ratio, 1/ratio)`.
    - Say plainly that the exclusion is currently in our favour, as the rule B note beside it already does.
    - Add the direction of each exclusion to this audit's check 4.
- **Primary trigger health.** One successful `workflow_dispatch` run every day from 12-27 through 01-02, all at 11:00 UTC. No weekday missed. There is no open "Primary scan trigger did not fire" or "token expires soon" issue. The only open issue before this audit was #42.
- **Data served.** `/picks.csv` 200 (2,788 rows), `/outcomes.csv` 200 (2,665 rows). All 28 sitemap pages return 200. All 68 distinct same-site link targets in the static HTML return 200. The receipt for the latest pick returns 200.
- **Real data shown.** `getTrackRecord().real === true`. The page reads "2590 picks across 128 trading days (2026-06-09 → 2026-12-31)". No sample badge.
- **No silent gaps.** 136 distinct `trading_date`s. 12-28 → 12-31 are complete at 21, 17, 19 and 20 picks, published 06:00–06:01 ET. 01-01 was a market holiday and nothing was logged. The missing sessions are exactly the 8 in `skipped_sessions.csv`, all named on the page. 06-19 is still the only non-session cohort. The integrity ledger verifies: 336 sealed rows, unbroken, and the current files match the last seal.
- **Figures == data.**
  - Logged **2,590** (2,788 − 128 late − 31 frozen − 39 scale). Graded **2,455**. Win rate **35%** (34.54: 848 W). Median **−2.6%** (−2.62). Mean **−1.7%** (−1.748). Avg worst dip **−19.7%** (−19.696). 5-day swing **−7.8%** (−7.775, n 2,454).
  - Tier table (n / tickers / mean / median / CI):
    - A 1,000 / 602 / −1.57 / −2.71 / [−2.7, −0.4]
    - B 182 / 89 / −3.96 / −4.64 / [−5.2, −2.5]
    - C 633 / 21 / −0.78† ("−2.5% without JAGX 2026-09-22") / −2.13 / [−2.8, +3.0] ns
    - D 640 / 16 / −2.35 / −2.42 / [−2.8, −1.9]
  - Win rate by tier: A 40 / B 26 / C 36 / D 28%.
  - The one-stock ranking note (C > A > D > B → A > D > C > B) and all 6 calibration bands match, including the † marks on 45–54 and 75–84.
  - No "best pick" figure is published, which is correct.
- **Exclusions reproduce from scratch.** Late **128** across 7 cohorts. Frozen-quote **31** (rule A 14 + rule B only 17), equal to `quote_integrity.py report`. Scale-mismatch **39** across 17 tickers. All unchanged this week, and every per-ticker tally matches the page.
- **Honest grading.**
  - All **2,627** rows carrying data reproduce (close/open − 1) − 2%. 0 duplicates, 0 orphans, 0 non-finite 5-day values, 0 `win` flags that disagree with the net. All 38 ungradeable rows carry a note.
  - `fix_window5d_2026_10_25.py --find`: exactly the 2 known windows. 2,562 stored windows recompute for 5-day net, MFE and MAE, 0 failing.
  - **The NCT and AMTD corrections hold.** All 83 rows graded since the last audit were scanned for an overnight jump of 3× or more, up or down, inside the window: none. Yahoo's split history was not re-checked this week. VRME 09-22 is still unconfirmed, as noted on 12-26.
  - **One pick is overdue:** XPON 12-18 (`66ab73cd…`, v0.3, tier A). The other 20 in its cohort graded on 12-29. The grader has skipped it on every run since without logging why. It is disclosed: the page counts it as "1 pick is more than three sessions past the grading window with no outcome (A: 1)". If Yahoo never fills it, it gets a terminal note around 01-21.
- **Chips reconcile.** Graded 2,455 + Pending 99 + Void 36 = All 2,590 ✓. Wins 848 + Misses 1,607 = Graded ✓.
- **Validity backing.**
  - (a) §9's wording is unchanged and its claims hold. Mean MAE is monotone: A −25.26, B −21.62, C −15.79, D −14.32. Mean MFE: A 38.46 and B 35.00 vs C 20.72 and D 14.82. Every pair of tier CIs overlaps, but **A–B by only 0.22 pp** (0.41 last week, 0.73 the week before). That sentence is still hardcoded and could turn false again within weeks, so #42 stays open. Tiers are framed as a heat scale.
  - (b) The "unvalidated" label is present on index (on each watchlist pick) and method.
  - (c) The three validity docs return 200 and are linked from method.html.
- **Disclaimers.** Present on index, method and disclaimer.
- **Scale pre-flight (shadow).** 930 checks, 824 scored, 106 ungraded, 0 with no reference close. TP 0 / FP 7 (NUWE 10-28, VCIG 11-02, PLCE 11-12, NCT 11-17, and CYAB, SRTM and RIME 11-23) / FN 15 (BJDX ×6, MASK ×5, ONCO 10-29, SVRE 11-19, WFF 12-08, CODX 12-09) / TN 802. All 930 picks since 10-26 have exactly one row, and all 7 would-refuse picks are still in picks.csv. Promotion rule **not met**.
- **Grading in the coming week.**
  - 12-24 (21) → Tue 01-05
  - 12-28 (21) → Wed 01-06
  - 12-29 (17) → Thu 01-07
  - 12-30 (19) → Fri 01-08
  - 12-31 (20) → Mon 01-11
  - Overdue: XPON 12-18 (1), whenever Yahoo serves a full window.
  - Any cohort can slip a day if Yahoo's history is missing a session.
- **Run notes.** The task file still points at the old clone path; the clone is at `~/Documents/10 AMD Ventures/AMD Ventures/ThePickLog/thepicklog-LIVE`. No site code was changed by this audit. The untracked `gemini_filing_bench.py` was left alone.

## 2026-12-31 — Correction: one AMTD bar was left on its pre-split scale (closes #47)

The last open item in the 2026-12-26 audit is real. It is one bar on one pick, AMTD 2026-10-15 (`8a5827db`, v0.3, tier A). Figures below were recomputed on `5a58d33`, which holds the 2026-12-31 grade run.

- **Cause.** AMTD changed its ADS ratio from 6 to 360 Class A shares effective 2026-10-19 (company 6-K), which acts as a 1-for-60 reverse split. When the pick was graded on 10-23, Yahoo had put every bar in the window on the new scale except 10-16, the last session before the change. Its low (0.455) was read against a post-split entry (34.8), so `mae_5d` said the stock fell 98.69%.
  - **Checkable from our own files:** `candidates.csv` holds AMTD at 0.54 on the morning of 10-16, the scale of the stored bar (open 0.458). The bars either side of it close at 34.08 and open at 26.21. A second public price history (Quiver Quantitative) shows the same unadjusted 10-16 bar.
- **The correction** (`corrections/amtd-split-2026-12-31.csv`, applied by `fix_amtd_split_2026_12_31.py`): the 10-16 bar goes on the entry bar's scale, price × 60 and volume ÷ 60, exact. MAE −98.69 → **−31.87** (the low is now 23.71 on 10-20). The same-day net (−4.07), 5-day net (−16.94), MFE (6.9), `entry_open` and `win` don't change. One outcome line and one path line change; every other line is byte-identical, and re-running is a no-op. Nothing was re-downloaded.
  - `python fix_amtd_split_2026_12_31.py --check`: 2,520 graded rows with 6 bars, 0 that don't recompute; 0 rows where `win` disagrees with the net.
- **Effect on published figures.** The error ran against us.
  - **Track record:** none. The pick was already excluded as a scale mismatch, because its screen price (0.5279) is pre-split. It stays excluded.
  - **Receipt:** the pick's own page and share image showed a worst dip of −98.7%; they now show −31.9%.
  - **Risk evaluation, v0.3 section:** score → drawdown rho +0.257 → +0.259; score → range +0.340 → +0.343. Both were significant and still are. The v0.3 verdict (not yet established) and the v0.2 verdicts don't change.
  - **Weekly report, dashboard medians and rug rate, exit study, hypothesis rules and leaderboard:** re-run on the corrected files, no change.
- **Recurrence guard** (`ignitionscan.py` grade). The note added on 2026-12-28 compares only the entry bar with the screen price, so it would have missed this: the entry bar was right and a later bar was wrong. It now also flags an overnight jump of more than half the split (in logs) inside a window that holds a 3x or larger split. It still changes no number. Tested on the stored AMTD and NCT bars with the split supplied by hand: both are flagged, and the corrected AMTD window is not.
- **Seal.** As on 2026-12-28, the first scheduled scan or grade after merge seals the corrected files. #42 stays open.

## 2026-12-28 — Correction: a reverse split inflated four NCT five-day returns, and one zero return was flagged a win (closes #46)

Both issues in the 2026-12-26 audit are real. All five rows are NCT. Figures below were recomputed on `6699a08`, the 2026-12-29 grade run; the last cohort graded is 12-17.

- **1. The split.** NCT did a 1-for-8 reverse split effective 2026-11-16 (Nasdaq alert ECA2026-820). Yahoo served the bars before it on the old scale and the bars after it on the new one, so the grader compared a post-split close with a pre-split entry and read an 8x price change that never happened.
  - **Checkable from our own files:** `scale_preflight.csv` holds NCT's 2026-11-13 close twice, 6.2248 (checked 11-16) and 0.778 (checked 11-17). 6.2248 ÷ 0.778 = 8.0.
  - The 2026-11-23 entry looked at three of these rows for the empty 11-16 bar and said they don't change. It missed the scale. This entry supersedes that line; the empty bar still counts as a no-trade session.
- **2. The win flag.** NCT 2026-12-08 opened at 5.50 and closed at 5.61, exactly +2%, so its net after the 2% haircut is 0.00. A win needs more than 0. The grader tested the unrounded value, which carried a rounding residue of +1.8e-15, and wrote `win` = 1.
- **The correction** (`corrections/nct-split-2026-12-28.csv`, applied by `fix_nct_split_2026_12_28.py`):

  | pick | tier | 5-day net | MFE |
  |---|---|---|---|
  | 11-10 `64516751` | C | +1126.05 → **+51.51** | 1209.76 → **63.72** |
  | 11-12 `7fd95150` (v0.2) | A | +686.67 → **−3.42** | 1383.43 → **85.43** |
  | 11-12 `a9ad8871` (v0.3) | A | +686.67 → **−3.42** | 1383.43 → **85.43** |
  | 11-13 `a4be780f` | B | +532.36 → **−22.71** | 1217.79 → **64.72** |
  | 12-08 `3bda1858` | B | unchanged; `win` 1 → **0** | unchanged |

  - Post-split bars in `paths.csv` are put on the entry day's scale: price ÷ 8, volume × 8, kept exact. Nothing was re-downloaded. MAE doesn't change, because every window's low is before the split.
  - The entry bar is untouched, so `entry_open`, `same_day_close` and `ret_open_close_net` don't change on any row.
  - Every cell is checked against its old value; 5 outcome lines and 11 path lines change, every other line is byte-identical, and re-running is a no-op. Each corrected row carries a `note`.
  - `python fix_nct_split_2026_12_28.py --check`: 2,479 graded rows with 6 bars, 0 that don't recompute; 0 rows where `win` disagrees with the net.
- **Effect on published figures.** The error ran in our favour.
  - **Track record:** 5-day swing −6.72 → −7.99 (shown −6.7% → **−8.0%**). Picks, graded count, win rate, median, mean, worst dip, the tier table and its intervals, and the calibration bands don't change: the page derives a win from the net and never read the wrong flag.
  - **Receipts:** the four split rows showed the inflated peak and 5-day figures. The 12-08 receipt reads the `win` column, so it showed WIN on a 0.0% return; it now shows MISS. The 12-26 audit called the site unaffected by the flag, which was wrong here and on the dashboard's "WIN flag matches return sign" check.
  - **Weekly report (v0.2, 1,425 graded):** 5-day mean −6.4% → **−8.0%**, median −6.8% → −6.9%. Wins 450 → 449 (32%, unchanged); tier B 27% → 26%. "Only A/B" held 5 days −6.1% → **−13.9%**, so the "Skip A/B" line moves from −0.0pp to **+0.7pp** and its wording changes from "no edge from the filter yet" to "pays as a filter here". It is a small-n, directional line, not a registered verdict.
  - **Exit study:** hold to 5-day close −6.7% → **−8.4%**; H-EX6 −5.5% → −6.4%; H-EX7 −2.4% → −3.1%. All were already worse than the same-day close, and still are.
  - **Verdicts:** none change. H-RISK1, H-RISK2, H-EX1 and its Bayesian read-out, and every leaderboard rule were re-run on the corrected files. H-JEV2 reads MAE, which doesn't move.
  - The weekly reports from 2026-11-21 to 2026-12-26 were published with the inflated 5-day figures. They stay as published; the next one uses the corrected rows.
- **Recurrence guard** (`ignitionscan.py` grade).
  - The net is rounded once and the rounded value sets both columns, so the flag can't disagree with the net again.
  - If a window contains a split and the entry bar still sits on the scale the screen saw, the grader writes `SPLIT INSIDE WINDOW` into the row's `note` and the run log. It changes no number: rescaling belongs in a reviewed corrections file. Tested on a mocked feed: unadjusted split → noted; adjusted split and no split → no note. Not replayed over the whole log, which needs Yahoo's split history. It can only fire when Yahoo lists the split by grading time.
- **Not changed here:** AMTD 2026-10-15 has one bar about 60x too low (stored MAE −98.69). It is already excluded from the Track record as a scale mismatch, and it needs its own check, so #47 stays open for it. #42 stays open too.
- **Seal.** No separate ledger event: the first scheduled scan or grade after merge seals the corrected files. Until then `log_integrity.py --verify-head` reports a head mismatch for `outcomes.csv` and `paths.csv`; this entry is the record of why.

## 2026-12-26 — Weekly verifiability audit — **⚠️ Issues found (2)**

*Snapshot: live build `d83e512` ("data: scan 2026-12-26"; build stamp `2026-12-26 06:02 ET · d83e512`). All five served CSVs match `origin/main@d83e512` (byte counts, plus the first 5 bytes of each SHA-256 compared in-page: `2680ef43…` picks, 480,929 B; `c71acc7c…` outcomes, 333,881 B; `97dac2ff…` paths; `2f5bd364…` skipped_sessions; `32116dc5…` scale_preflight). Latest cohort is 12-24.*

Every Track-record figure re-derives from the CSVs: an independent Python recompute, the page's own `aggregateReal()` and the rendered page agree. The headline (open→close) figures are sound. **One published figure is right arithmetic on wrong prices:** four NCT rows were graded across a reverse split, which makes the 5-day swing look about 1.3 pp better than it was. **Last week's `win`-flag defect (#46) is still unfixed.**

- **⚠️ Honest grading, 5-day window graded across an unadjusted reverse split: FAIL (4 rows, new finding).**
  - NCT did a **1-for-8 reverse split on 2026-11-16**. The stored windows hold pre-split bars (11-13 close 0.778) next to post-split bars (11-17 open 8.82), so the entry and the 5-day close are on different scales.
  - **Checkable from our own files:** `scale_preflight.csv` recorded NCT's 11-13 close as **6.2248** on 11-16, and as 0.778 on 11-17. 6.2248 ÷ 0.778 = 8.0. Yahoo's split record also lists 11-16 at 0.125, yet its daily history still serves the earlier bars unadjusted.
  - Published → corrected (pre-split prices × 8):

    | pick | tier | 5-day net | MFE | MAE |
    |---|---|---|---|---|
    | 11-10 `64516751` | C | +1126.05 → **+51.51** | 1209.76 → 63.72 | unchanged |
    | 11-12 `7fd95150` (v0.2) | A | +686.67 → **−3.42** | 1383.43 → 85.43 | unchanged |
    | 11-12 `a9ad8871` (v0.3) | A | +686.67 → **−3.42** | 1383.43 → 85.43 | unchanged |
    | 11-13 `a4be780f` | B | +532.36 → **−22.71** | 1217.79 → 64.72 | unchanged |

  - **Impact, in our favour:** the page says the 5-day-swing return averaged **−6.7%**. Corrected, it is **−8.0%** (−7.992). The 5-day-close baselines on the dashboard and in the reports read the same column and are affected too; they were not re-run here.
  - **Not affected:** picks logged, win rate, median, mean, worst dip, the tier table, its CIs and the calibration bands. All use the entry session only, or MAE, which doesn't change.
  - Earlier audits looked at these rows only for the empty 11-16 bar. They recompute from `paths.csv`, so the formula check passed them.
  - **Scope:** Yahoo's split history was checked for all 627 tickers in `paths.csv` (4 returned no data: BNRG, GLMD, HKIT, UUU). Only NCT 11-16 and AMTD 10-19 break a stored window. AMTD 10-15 has one bar about 60× too low (stored MAE −98.69), but it is already excluded as a scale mismatch. The other 21 pick windows that span a split are consistent.
  - **Unconfirmed:** VRME 09-22 jumps 0.99 → 8.36 on about 1/12 of the volume (stored MFE 740%, 5-day net already blank). Yahoo lists no split, so it isn't counted here.
  - **Fix:**
    - Correct the 4 NCT rows in `outcomes.csv` and `paths.csv` with a dated script and a `note`, as `fix_window5d_2026_10_25.py` did. Fix the AMTD bar in the same pass.
    - Add a grader guard: if a split's ex-date falls inside the window, check that the prices on each side are on one scale. If they aren't, adjust or defer.
    - Add the same check to this audit.
- **⚠️ Honest grading, `win` flag vs net sign: FAIL (1 row, carried from 12-19, #46).** NCT 2026-12-08 (`3bda1858…`) still has `ret_open_close_net` 0.0 with `win` 1. `ignitionscan.py` L880 still tests the unrounded `roc`. The site is unaffected because it derives WIN from the net. **Fix:** as in #46: round `roc` once and use it for both columns, correct the row, and add a self-check.
- **Primary trigger health.** One successful `workflow_dispatch` run every day from 12-19 through 12-26, all at 11:00:25 UTC. No weekday missed. There is no "Primary scan trigger did not fire" or "token expires soon" issue. Open issues: #42 and #46, both from earlier audits.
- **Data served.** `/picks.csv` 200 (2,711 rows), `/outcomes.csv` 200 (2,582 rows). All 28 sitemap pages return 200. All 67 distinct same-site link targets in the static HTML return 200. The receipt for the latest pick returns 200.
- **Real data shown.** `getTrackRecord().real === true`. The page reads "2513 picks across 124 trading days (2026-06-09 → 2026-12-24)". No sample badge.
- **No silent gaps.** 132 distinct `trading_date`s. 12-21 → 12-24 are complete at 21 picks a day, published 06:00–06:01 ET. 12-25 was a market holiday: the scanner ran and correctly logged nothing. The missing sessions are exactly the 8 in `skipped_sessions.csv`, all named on the page. 06-19 is still the only non-session cohort. The integrity ledger verifies: 318 sealed rows, unbroken.
- **Claims == data.**
  - Logged **2,513** (2,711 − 128 late − 31 frozen − 39 scale). Graded **2,372**. Win rate **34%** (34.36: 815 W). Median **−2.65** (page: −2.6%). Mean **−1.8%** (−1.835). Avg worst dip **−19.8%** (−19.764). 5-day swing **−6.7%** (−6.723, n 2,371): this matches the CSV, but see the first failure.
  - Tier table (n / tickers / mean / median / CI):
    - A 958 / 583 / −1.70 / −2.72 / [−2.9, −1.0]
    - B 177 / 89 / −4.03 / −5.11 / [−5.4, −2.5]
    - C 614 / 21 / −0.84† ("−2.7% without JAGX 2026-09-22") / −2.26 / [−2.9, +3.1] ns
    - D 623 / 16 / −2.40 / −2.44 / [−2.9, −2.0]
  - Win rate by tier: A 40 / B 27 / C 36 / D 27%.
  - The one-stock ranking note (C > A > D > B → A > D > C > B) and all 6 calibration bands match, including the † marks on 45–54 and 75–84.
  - No "best pick" figure is published, which is correct.
- **Exclusions reproduce from scratch.** Late **128** across 7 cohorts. Frozen-quote **31** (rule A 14 + rule B only 17), equal to `quote_integrity.py report`. Scale-mismatch **39** across 17 tickers. All unchanged this week, and every per-ticker tally matches the page.
- **Honest grading, apart from the failures above.**
  - All **2,544** rows carrying data reproduce (close/open − 1) − 2%. 0 duplicates, 0 orphans, 0 non-finite 5-day values. All 38 ungradeable rows carry a note.
  - `fix_window5d_2026_10_25.py --find`: exactly the 2 known windows. `fix_paths5d_2026_11_23.py --check`: 2,479 rows, 0 failing to recompute.
  - **YFOR 11-25 has graded** (−14.48%). Nothing is overdue.
- **Chips reconcile.** Graded 2,372 + Pending 105 + Void 36 = All 2,513 ✓. Wins 815 + Misses 1,557 = Graded ✓.
- **Validity backing.**
  - (a) §9's wording is unchanged and its claims hold. Mean MAE is monotone: A −25.42, B −21.86, C −15.86, D −14.32. Mean MFE: A 41.29 and B 41.70 vs C 22.57 and D 14.63. With NCT corrected it is A 38.58 / B 35.18 / C 20.70 / D 14.63, so the claim still holds. Every pair of tier CIs overlaps; A–B by 0.41 pp (0.73 last week). That sentence is still hardcoded, so #42 stays open as a watch item. Tiers are framed as a heat scale.
  - (b) The "unvalidated" label is present on index and method.
  - (c) The three validity docs return 200 and are linked from method.html.
- **Disclaimers.** Present on index, method and disclaimer.
- **Scale pre-flight (shadow).** 853 checks, 741 scored, 112 ungraded, 0 with no reference close. TP 0 / FP 7 (NUWE 10-28, VCIG 11-02, PLCE 11-12, NCT 11-17, and CYAB, SRTM and RIME 11-23) / FN 15 (BJDX ×6, MASK ×5, ONCO 10-29, SVRE 11-19, WFF 12-08, CODX 12-09) / TN 719. All 853 picks since 10-26 have exactly one row, and all 7 would-refuse picks are still in picks.csv. Promotion rule **not met**.
- **Grading in the coming week.** A cohort grades on the first evening run dated after its 5th session following the pick. That run also fires on holidays: 12-17 graded on 12-25, not 12-28 as last week's list said.
  - 12-18 (21) → Tue 12-29
  - 12-21 (21) → Wed 12-30
  - 12-22 (21) → Thu 12-31
  - 12-23 (21) → Fri 01-01
  - 12-24 (21) → Tue 01-05
  - Any cohort can slip a day if Yahoo's history is missing a session.
- **Run notes.** The task file still points at the old clone path; the clone is at `~/Documents/10 AMD Ventures/AMD Ventures/ThePickLog/thepicklog-LIVE`. The clone's `picks.csv` had an uncommitted change that blocked the fast-forward. It was byte-identical to the version committed in `6561a88`, so it was restored and the clone fast-forwarded with nothing lost. The untracked `gemini_filing_bench.py` was left alone.

## 2026-12-19 — Weekly verifiability audit — **⚠️ Issues found (1)**

*Snapshot: live build `9202c7f` ("data: scan 2026-12-19"; build stamp `2026-12-19 06:03 ET · 9202c7f`). The served CSVs match `origin/main@9202c7f` byte for byte (SHA-256 `153c179a…` picks, 465,917 B; `28c3980b…` outcomes, 320,734 B; `57952739…` scale_preflight, 95,907 B; `skipped_sessions.csv` matches locally at `2f5bd364…`, and the in-page hash read was blocked by the tool's content guard). Latest cohort is 12-18. The Saturday 12-19 scan added no picks, which is correct.*

Every Track-record number, chip, tier row, CI, calibration band and exclusion note re-derives from the CSVs. An independent Python recompute, the page's own `aggregateReal()` run in the live page, and the rendered page all agree. **Last week's failure has cleared on the data alone.** The §9 sentence "the tiers' confidence intervals overlap one another" is true again, but nothing was fixed, so it stays a watch item. **The one failure this week is a grading-honesty defect:** one outcome row has a `win` flag that contradicts its own net. **Run note:** the task file still points at `~/Documents/AMD Ventures/...`. The clone is at `~/Documents/10 AMD Ventures/AMD Ventures/ThePickLog/thepicklog-LIVE`. Update the task file.

- **⚠️ Honest grading, win flag vs net sign: FAIL (1 row).**
  - NCT 2026-12-08 (`3bda1858…`): entry_open 5.50, same_day_close 5.61, `ret_open_close_net` **0.0**, `win` **1**.
  - Cause: `ignitionscan.py` L880 sets `"win": "1" if roc>0`, using the *unrounded* `roc`. Here (5.61/5.5 − 1)·100 − 2 = **+1.78e-15**, a floating-point residue, so it was flagged a win. The stored net then rounds to 0.0.
  - Site figures are **not** affected. `aggregateReal()` derives WIN from the net (QA M3), so the page counts this row as a miss (772 W / 1,494 M). But a stranger who reads the `win` column against the `ret_open_close_net` column finds a contradiction in the raw file.
  - **Fix:**
    - Derive `win` from the value that is actually stored, e.g. `"1" if round(roc,2)>0 else "0"`. Or round `roc` once and use the rounded value for both columns.
    - Correct the NCT 12-08 row to `win=0`, with a dated note in the commit.
    - Add a grader self-check that `win == (net>0)` on every row before writing.
- **Validity-claim backing, structural (8a): PASS (watch item).** §9's wording is unchanged since 7dc71d4.
  - (i) Mean MAE is monotone and deepest at A: A −25.31, B −22.06, C −16.07, D −14.29 ✓.
  - (ii) Mean MFE: A 41.14 and B 42.56 vs C 22.23 and D 14.19, so min(A, B) > max(C, D) ✓.
  - (iii) Clustered CIs (double-emulated LCG, 1,200 iterations): A [−3.141, −0.705], B [−5.751, −2.411], C [−3.153, +3.281], D [−2.896, −1.976]. **Every pair overlaps** ✓. A–B now overlaps by 0.73 pp, against last week's 0.03 pp gap.
  - The sentence is still hardcoded. Issue #42 is still open, and its fix (compute the sentence from `tierStats`, or reword it) is still the right one: this sentence passed by luck of the data, not by design.
  - Tiers are still framed as a heat scale, not a quality grade.
- **Validity backing (b, c).** The "unvalidated" label is present on index and method (the Gate-1 verdict is left to its own task). The Messick Framework, Domain-Coverage Spec and Structural Justification docs return 200 and are linked from method.html.
- **Primary trigger health.** One successful `workflow_dispatch` run every day from 12-08 through 12-19, all at 11:00:25–11:00:26 UTC. No weekday missed. The only open issue is **#42** (last week's audit). There is no "Primary scan trigger did not fire" or "token expires soon" issue.
- **Data served.**
  - `/picks.csv` 200 (2,627 rows), `/outcomes.csv` 200 (2,476 rows), `skipped_sessions.csv` (8 rows), `scale_preflight.csv` 200 (769 rows).
  - All 28 sitemap pages return 200. 74 same-origin link targets were checked. The only non-200s are JS template and concatenation fragments (`/r/'+…`, `/u/'+…`, `/${co}` and similar), not links.
  - The receipt `/r/p-<latest pick_id>` returns 200.
- **Real data shown.** `getTrackRecord().real === true`. The page reads "2429 picks across 120 trading days (2026-06-09 → 2026-12-18)": 121 dates, minus the void 06-19. There is no sample badge; the only hit is "out-of-sample".
- **No silent gaps.** 128 distinct `trading_date`s, 06-09 → 12-18. Both weeks since the last audit (12-14 → 12-18) are complete at 21 picks a day.
  - Missing sessions are only the closed history: 08-27 → 09-03, 09-14 and 10-19. All 8 are in `skipped_sessions.csv` and named in the Track-record sentence.
  - 06-19 is still the only non-session cohort.
  - Every cohort from 12-11 through 12-18 published at 06:00–06:01 ET.
- **Claims == data** (independent Python = in-page `aggregateReal()` = rendered page).
  - Logged **2,429** (2,627 − 128 late − 31 frozen − 39 scale).
  - Graded **2,266**. Win rate **34%** (34.07: 772 W). Median **−2.7%** (−2.655). Mean **−1.9%** (−1.862), with no † at the headline level. Avg worst dip **−19.7%** (−19.742). 5-day swing **−7.0%** (−6.967, n 2,265).
  - Tier table (n / tickers / mean / median / CI):
    - A 906 / 554 / −1.69 / −2.72 / [−3.1, −0.7]
    - B 170 / 87 / −4.06 / −4.91 / [−5.8, −2.4]
    - C 587 / 21 / −0.92† ("−2.8% without JAGX 2026-09-22") / −2.37 / [−3.2, +3.3] ns
    - D 603 / 16 / −2.42 / −2.40 / [−2.9, −2.0]
  - Win rate by tier: A 39 / B 27 / C 35 / D 27%.
  - Tier A's CI now **excludes zero (negative)**. The computed sentence correctly reads "Only A and B and D separate from zero at all, and all are significantly negative". The one-stock ranking note (C > A > D > B → A > D > C > B without JAGX) also matches.
  - All 6 calibration bands match (n / %pos / mean), including their † notes: 45–55 JAGX and 75–85 VCIG 11-02.
  - No "best pick" figure is published, which is correct.
- **Exclusions reproduce from scratch.**
  - Late: **128 across 7 cohorts**, unchanged.
  - Frozen-quote: **31** = rule A 14 + rule B only 17 (BNZI 12, HKIT 7, PBK 5, MASK 2, PHGE 2, and ATPC, GLMD and HWH 1 each). It equals `quote_integrity.py report` (31 across 8). No new frozen ticker for the second week running.
  - Scale-mismatch: **39** across 17 tickers (was 37 across 15). There are **two new rows**, both found once they were graded:
    - **WFF 12-08**
    - **CODX 12-09**: screened at $1.15, opened at $2.68 (×2.33); its net would have been −51.25%.
  - The on-site note names both, and every per-ticker tally matches.
- **Honest grading, apart from the failure above.**
  - All **2,438** rows carrying data reproduce (close/open − 1) − 2% within 0.01 pp.
  - 0 duplicate `pick_id`s, 0 orphans, 0 non-finite 5-day values.
  - All 38 ungradeable rows carry a note: 14 VOID Juneteenth, 13 no entry bar, 6 HKIT unpriceable, 4 "only n of 6 sessions", and 1 "price feed never filled".
  - **NCT 11-16 has now reached its terminal state** ("no entry bar", graded 12-16).
  - `fix_window5d_2026_10_25.py --find` reports exactly the 2 known windows (HKIT and IPW 2026-09-16).
  - `fix_paths5d_2026_11_23.py --check`: 2,373 graded rows with 6 bars, 0 failing to recompute. It notes the same 4 NCT rows (11-10, 11-12 ×2, 11-13) holding NCT's all-NaN 11-16 bar.
  - **Overdue:** 1 A-tier pick, **YFOR 11-25**. Yahoo says "possibly delisted". It is in Pending and disclosed on-page.
- **Chips reconcile.** Graded 2,266 + Pending 127 + Void 36 = All 2,429 ✓. Wins 772 + Misses 1,494 = Graded ✓. Pending is YFOR plus six cohorts of 21.
- **Disclaimers.** Educational / not investment advice / not a registered investment adviser / not a broker-dealer: present on index, method and disclaimer.
- **Scale pre-flight (shadow).** 769 checks, 635 scored, 134 ungraded, 0 with no reference close.
  - TP 0 / FP 7 (unchanged: NUWE 10-28, VCIG 11-02, PLCE 11-12, NCT 11-17, and CYAB, SRTM and RIME 11-23) / FN 15 / TN 613.
  - The FN count grew by 2. **WFF 12-08** (ratio 1.172) and **CODX 12-09** (ratio 1.000) were both priced in line with the prior close, then opened far off it. A prior-close reference can't see that shape.
  - Coverage: all 769 picks since 10-26 have exactly one row; none missing, none duplicated. All 7 would-refuse picks are still in picks.csv.
  - Promotion rule **not met** (FP 7 > 0, TP 0 < 10, TP < FN).
- **Grading in the coming week.** A cohort grades on the evening of the 6th session after its trading date; the commit lands about 00:05 UTC the next day. That has held exactly for 12-02 → 12-10 (last week's list was one session early). Christmas falls in this window:
  - 12-11 (21) → Mon 12-21
  - 12-14 (21) → Tue 12-22
  - 12-15 (21) → Wed 12-23
  - 12-16 (21) → Thu 12-24 (half-day session)
  - 12-17 (21) → Mon 12-28 (12-25 is a holiday)
  - 12-18 (21) → Tue 12-29
  - Any cohort can slip a day if Yahoo's history is missing a session.
  - YFOR 11-25 reaches its 20-session terminal state about 12-24.
- **Housekeeping.** The untracked `gemini_filing_bench.py` from another session is still in the clone. It was left alone and not staged.

## 2026-12-12 — Weekly verifiability audit — **⚠️ Issues found (1)**

*Snapshot: live build `72f49ec` ("data: scan 2026-12-12"; build stamp `2026-12-12 06:02 ET · 72f49ec`). All four served CSVs match `origin/main@72f49ec` byte for byte (SHA-256 `95a13206…` picks, 447,210 B; `7ed1dcf9…` outcomes, 310,216 B; `2f5bd364…` skipped_sessions; `45fc8719…` scale_preflight). Latest cohort is 12-11.*

Every Track-record number, chip, tier row, CI, calibration band and exclusion note re-derives from the CSVs. An independent Python recompute, the page's own `aggregateReal()` run in Node, and the rendered page all agree. **The one failure is a prose claim: the watch item from last week has tripped.** Method §9 says "the tiers' confidence intervals overlap one another". That is now false. Tier A's lower bound (−2.500) sits above tier B's upper bound (−2.533), so the two don't overlap, by 0.03 pp. Both bounds display as "−2.5%", so a reader can't see the gap in the table, but anyone who recomputes from the CSVs will find it. **Run note:** the local clone has moved. It is now at `~/Documents/10 AMD Ventures/AMD Ventures/ThePickLog/thepicklog-LIVE`, and the `~/Documents/AMD Ventures/...` path in the task file no longer exists. Update the task file.

- **⚠️ Validity-claim backing, structural (8a-iii): FAIL.**
  - Method §9 (method.html L234) is hardcoded: "the tiers' confidence intervals overlap one another, so no tier is demonstrably better or worse than the next in either direction."
  - The clustered CIs reproduce exactly (double-emulated LCG, 1,200 iterations): A [−2.5003, +0.1280], B [−6.1747, −2.5334], C [−3.3096, +3.4512], D [−2.9144, −1.9547].
  - The adjacent pair A–B no longer overlaps. The gap is +0.033 pp, and A has the higher mean net. B–C, C–D and the other pairs still overlap.
  - The separation is marginal and could flip back next week. But a hardcoded sentence that a stranger can falsify from the CSVs is the failure the North Star test exists to catch (the 08-29 tier-ordering-sentence lesson again).
  - **Fix:**
    - Compute this sentence from `tierStats`, as `tierOrderingSentence()` already does on the Track record.
    - Or reword it so it holds whatever the margin, e.g. "the intervals overlap or separate by a hair, so no ordering is established".
    - If it is computed, also print bounds to 2 dp whenever two adjacent bounds round to the same 1-dp value, so the table shows the separation directly.
  - The other §9 claims hold:
    - Mean MAE is monotone and deepest at A: A −25.00, B −22.36, C −16.35, D −14.33.
    - Mean MFE: A 41.46 and B 42.70 vs C 22.04 and D 14.12, so min(A, B) > max(C, D).
    - Tiers are still framed as a heat scale, not a quality grade.
- **Validity backing (b, c).** The "unvalidated" label is present on index and method (the Gate-1 verdict is left to its own task). The Messick Framework, Domain-Coverage Spec and Structural Justification docs return 200 and are linked from method.html.
- **Primary trigger health.** One successful `workflow_dispatch` run every day from 12-01 through 12-12, all at 11:00:25–11:00:26 UTC (06:00 ET). No weekday missed. There are **no open issues** on the repo: #39 and #29 were closed on 12-08, and there is no "Primary scan trigger did not fire" or "token expires soon" issue.
- **Data served.**
  - `/picks.csv` 200 (2,522 rows), `/outcomes.csv` 200 (2,391 rows), `skipped_sessions.csv` 200 (8 rows), `scale_preflight.csv` 200 (664 rows).
  - All 28 sitemap pages return 200. 75 same-origin link targets were checked. The only non-200s are JS template and concatenation fragments (`/r/'+…`, `/u/'+…`, `/${co}` and similar), not links.
  - The receipt `/r/p-<latest pick_id>` returns 200.
- **Real data shown.** `getTrackRecord().real === true`. The page reads "2326 picks across 115 trading days (2026-06-09 → 2026-12-11)": 116 distinct logged dates, minus the void 06-19. There is no "sample" badge; the only hits are "out-of-sample" and "the real sample is closer to…".
- **No silent gaps.** 123 distinct `trading_date`s, 06-09 → 12-11. Both weeks since the last audit (12-07 → 12-11) are complete at 21 picks each.
  - Missing sessions are only the closed history: 08-27 → 09-03, 09-14 and 10-19. All 8 are in `skipped_sessions.csv` and named in the Track-record sentence.
  - 06-19 is still the only non-session cohort (VOID).
  - Every cohort from 11-30 through 12-11 published at 06:00–06:01 ET.
- **Claims == data** (independent Python = in-page `aggregateReal()` = rendered page).
  - Logged **2,326** (2,522 − 128 late − 31 frozen − 37 scale).
  - Graded **2,184**. Win rate **34%** (34.20: 747 W / 1,437 M). Median **−2.6%** (−2.625). Mean **−1.8%** (−1.781) †. Avg worst dip **−19.7%** (−19.675). 5-day swing −7.06 (n 2,183).
  - † JAGX 2026-09-22 (+1116%): "Without it: −2.3%" (−2.293).
  - Tier table (n / tickers / mean / median / CI):
    - A 866 / 536 / −1.40 / −2.63 / [−2.5, +0.1] ns
    - B 161 / 84 / −4.33 / −5.11 / [−6.2, −2.5]
    - C 565 / 21 / −0.97† ("−2.9% without JAGX") / −2.39 / [−3.3, +3.5] ns
    - D 592 / 16 / −2.43 / −2.40 / [−2.9, −2.0]
  - Win rate by tier: A 40 / B 27 / C 35 / D 27%.
  - All 6 calibration bands match (n / %pos / mean), including their † notes: 45–55 JAGX −2.9% and 75–85 VCIG 11-02 −2.9%.
  - Tier A's CI now spans zero again (it excluded zero last week). The computed sentence correctly updated to "Only B and D separate from zero".
  - No "best pick" figure is published, which is correct.
- **Exclusions reproduce from scratch.**
  - Late: **128 across 7 cohorts**, unchanged.
  - Frozen-quote: **31** = rule A 14 + rule B only 17. That is BNZI 12, HKIT 7, PBK 5, MASK 2, PHGE 2, and ATPC, GLMD and HWH 1 each. It equals `quote_integrity.py report` (31 across 8). **No new frozen ticker this week**, the first week since the v0.3 guard (58310fd) went in.
  - Scale-mismatch: **37** across 15 tickers, unchanged. The on-site notes match every per-ticker tally.
- **Honest grading.**
  - All **2,354** rows carrying data reproduce (close/open − 1) − 2% within 0.01 pp. `win` agrees with the sign on every one.
  - 0 duplicate `pick_id`s, 0 orphans, 0 non-finite 5-day values.
  - All 37 ungradeable rows carry a note: 14 VOID Juneteenth, 12 no entry bar, 6 HKIT unpriceable, 4 "only n of 6 sessions", and 1 "price feed never filled".
  - `fix_window5d_2026_10_25.py --find` reports exactly the 2 known windows (HKIT and IPW 2026-09-16).
  - Paths: `fix_paths5d_2026_11_23.py` reports 2,289 graded rows with 6 bars, 0 failing to recompute, and 0 rows changed. It notes the same 4 NCT rows holding NCT's all-NaN 11-16 bar.
  - **Overdue:** 2 A-tier picks, NCT 11-16 and **YFOR 11-25** (new; the rest of its cohort graded on 12-04). Both are in Pending and disclosed on-page ("2 picks… (A: 2)").
- **Chips reconcile.** Graded 2,184 + Pending 107 + Void 35 = All 2,326 ✓. Wins 747 + Misses 1,437 = Graded ✓.
- **Disclaimers.** Educational / not investment advice / not a registered investment adviser / not a broker-dealer: present on index, method and disclaimer.
- **Scale pre-flight (shadow).** 664 checks, 551 scored, 113 ungraded, 0 with no reference close.
  - TP 0 / FP 7 (NUWE 10-28, VCIG 11-02, PLCE 11-12, NCT 11-17, and CYAB, SRTM and RIME 11-23) / FN 13 (BJDX ×6, MASK ×5, ONCO 10-29, SVRE 11-19) / TN 531.
  - Coverage: all 664 picks since 10-26 have exactly one row; none missing, none duplicated.
  - All 7 would-refuse picks are still in picks.csv.
  - Promotion rule **not met** (FP 7 > 0, TP 0 < 10).
- **Grading in the coming week** (evening after the 5th session following the trading date; the grade commit often lands overnight UTC, and it can slip a day if Yahoo is missing a session):
  - 12-07 (21) → Mon 12-14
  - 12-08 (21) → Tue 12-15
  - 12-09 (21) → Wed 12-16
  - 12-10 (21) → Thu 12-17
  - 12-11 (21) → Fri 12-18
  - The 12-14 cohort grades Mon 12-21.
  - The overdue NCT 11-16 reaches the 20-session terminal state about 12-15, and YFOR 11-25 about 12-24.
- **Housekeeping.** An untracked `gemini_filing_bench.py` from another session is in the clone. It was left alone and not staged.

## 2026-12-08 — Change: follow-ups to the 2026-12-05 audit (58310fd)

- **Trigger alarm (issue #39, closed as a false alarm).** Two workflow bugs caused it:
  - Pre-floor rungs (`gate=early`) kept `cmd=scan`, so the Primary-trigger alarm fired on them. It now skips early rungs. CMD is unchanged, so the side steps still run.
  - A queued schedule run checked out its event-time SHA. It didn't see the cohort the dispatch had just pushed, so on 12-03 it rescanned the session and alarmed. Its duplicate cohort only failed to land because the rebase conflicted. The workflow now resets to the branch tip after checkout, so the same-day idempotency guard reads the current `picks.csv`.
- **v0.3 frozen-quote guard.** The v0.3 publish path now runs `is_stale_candidate` per ticker against earlier sessions (not today's rows, because of H-UNIV1). It is non-fatal, doesn't backfill a dropped name, and writes `frozen-quote` into candidates.csv.
  - Replayed over all 951 v0.3 picks, it drops exactly 8 rows: GLMD 09-11, PHGE 09-15 and 09-16, HWH 09-29, and PBK 12-01 to 12-04. All 8 are already excluded at read time, so there are zero false drops.
  - A selftest for a v0.3-shaped candidate was added to `quote_integrity.py`.
- **CI display.** Bounds within 0.05 of zero now print at 2 dp. Tier A shows `[-2.6%, -0.04%]` on the live build `58310fd`, so the table shows directly that A excludes zero.
- **Issue #29 closed.** Its paths defect was fixed on 11-23 and has passed two audits since.
- **Housekeeping.** The stray `.git/refs/heads/main 2` was moved to `.git/stray-refs-backup/` on 12-05.
- **Open, not a defect.** The 12-07 grade never ran. All five scheduled runs that evening (20:30–00:05 UTC) were morning scan rungs delivered about 13 hours late, and the `0 21` grade cron didn't arrive. The 11-27 cohort (20) will grade together with 11-30 on the next grade run. No data is lost.

## 2026-12-05 — Weekly verifiability audit — **✅ All claims verify**

*Snapshot: live build `c4a255b` ("data: scan 2026-12-05"; build stamp `2026-12-05 06:03 ET · c4a255b`). Both served CSVs match `origin/main@c4a255b` byte for byte (SHA-256 `00c7844a…` picks, 428,384 B; `2960f9bf…` outcomes, 296,136 B). Latest cohort is 12-04.*

Every Track-record number, chip, tier row, CI, calibration band and exclusion note re-derives from the CSVs. The new item this week is a new (eighth) frozen-quote ticker, **PBK** (5 rows, 11-30 → 12-04). The read-time seal catches all five and the site names them, so no figure is contaminated. But PBK got in through the v0.3 publish path, which has no per-ticker frozen-quote guard (see the observation below). **Owner actions:** (1) issue #39 "Primary scan trigger did not fire" looks like a **false alarm**: the primary dispatch ran and logged every cohort at 06:00–06:01 ET (details under trigger health). Its detector fires on the overnight backup rung, which runs before the 06:00 floor; fix the detector, then close the issue. (2) Issue #29 (the 11-21 audit) is still open. Its defect was fixed on 11-23 and has passed two audits since, so it can be closed.

- **Primary trigger health.** One successful `workflow_dispatch` run every day from 11-29 through 12-05, all at 11:00:25–11:00:26 UTC (06:00 ET). No weekday missed.
  - Issue #39 is open. It has 6 auto-comments from 12-02 and 12-03, each saying a "late GitHub backup rung had to log the cohort" at 01:40–06:05 ET.
  - That claim is wrong. Run 46826405715 (schedule, 06:39 UTC) printed the warning and then "Too early — scan started 01:40:21 EST, before the 06:00 ET pre-market floor… Nothing logged."
  - The 12-02 and 12-03 cohorts were both logged by the primary dispatch at 06:00–06:01 ET. The extra "data: scan 2026-12-03" commits (4462acf, 5941a53) only touch side files (`integrity_ledger.csv`, `paper_trades.csv`, experiment signal logs and reports), never `picks.csv`.
  - So the trigger-health step fires whenever a backup rung runs before the floor, whether or not the primary already fired. **Fix:** run that check only after the floor, and only when today's cohort is absent from picks.csv. Then close #39.
  - There is no open "Scan-trigger token expires soon" issue.
- **Data served.**
  - `/picks.csv` 200 (2,417 rows), `/outcomes.csv` 200 (2,278 rows), `skipped_sessions.csv` 200 (8 rows), `scale_preflight.csv` 200.
  - All 28 sitemap pages return 200. 70 same-origin link targets were checked.
  - The only non-200s aren't site links: the JS concatenation prefixes `/r/` and `/u/`, and an absolute web.archive.org "history" link in method.html that the crawler picked up because its target URL contains our domain.
  - The receipt `/r/p-<latest pick_id>` returns 200.
- **Real data shown.** `getTrackRecord().real === true`. The page reads "2221 picks across 110 trading days (2026-06-09 → 2026-12-04)": 111 distinct logged dates, minus the void 06-19. No "sample" badge.
- **No silent gaps.** 118 distinct `trading_date`s, 06-09 → 12-04. This week (11-30 → 12-04) is complete.
  - Missing sessions are only the closed history: 08-27 → 09-03, 09-14 and 10-19. All 8 are in `skipped_sessions.csv` and named in the Track-record sentence.
  - 06-19 is still the only holiday cohort (VOID).
  - Every cohort from 11-27 through 12-04 published at 06:00–06:01 ET, inside the 06:00–09:20 window.
  - 12-01 is a short cohort (15). The run log shows the v0.2 path logged 11 after its frozen-quote guard dropped HKIT and BNZI, and the v0.3 path logged 4. It's a real session, not a gap.
- **Claims == data** (independent Python recompute = `aggregateReal()` in-page = rendered page).
  - Logged **2,221** (2,417 − 128 late − 31 frozen − 37 scale).
  - Graded **2,072**. Win rate **34%** (33.83: 701 W / 1,371 M). Median **−2.6%** (−2.65). Mean **−1.9%** (−1.861) †. Avg worst dip **−19.5%** (−19.46). 5-day swing −6.67 (n 2,071).
  - † JAGX 2026-09-22 (+1116%): "Without it: −2.4%" reproduces (−2.401; it was −2.5% last week).
  - Tier table (n / tickers / mean / median / clustered CI), with CIs reproduced exactly under the double-emulated LCG:
    - A 814 / 515 / −1.60 / −2.72 / [−2.57, −0.04]
    - B 154 / 84 / −4.31 / −5.19 / [−6.20, −2.44]
    - C 535 / 21 / −0.96† (−3.05 → "−3.1%" without JAGX) / −2.49 / [−3.42, +3.54]
    - D 569 / 16 / −2.42 / −2.40 / [−2.91, −1.93]
  - Win rate by tier: A 40 / B 28 / C 34 / D 27%.
  - All 6 calibration bands match (n / %pos / mean), including their † notes: 45–55 JAGX "−2.9%" and 75–85 VCIG 11-02 "−2.5%" (−2.461).
  - The computed sentence "Only A and B and D separate from zero" is right: A's upper bound is −0.04.
  - **Observation:** that bound displays as "−0.0%". At display precision a reader can't confirm from the table that A excludes zero. Consider printing CIs to 2 dp when a bound is within 0.05 of zero.
  - No "best pick" figure is published, which is correct.
- **Exclusions reproduce from scratch.**
  - Late: **128 across 7 cohorts**, unchanged.
  - Frozen-quote: **31** = rule A 14 (BNZI 12, plus PBK 11-30/12-01 at an identical 4-tuple) + rule B only 17 (HKIT 7, PBK 12-02/03/04, MASK 2, PHGE 2, ATPC/GLMD/HWH 1 each). This equals `python quote_integrity.py report` (31 across 8 tickers). The on-site note lists PBK (5).
  - Scale-mismatch: **37** (+1: SVRE 11-19, entry 2.6058 vs screen 0.879 = 2.96×). The on-site note's 15 tickers and counts match.
- **Observation (not a FAIL): the v0.3 publish path has no per-ticker frozen-quote guard.**
  - PBK screened tier A five sessions running at price 1.926, gap +2240.22% and float 3,006,793, byte-identical. Only RVOL drifted (35.27 → 38.74), which is the HKIT shape. Alpaca rejected the paper entry with "asset PBK is not active".
  - The v0.2 path runs `is_stale_candidate` (on 12-01 it dropped HKIT and BNZI). The v0.3 path (`ignitionscan.py` ~L520–602) only has the cohort-level "stale/duplicate v0.3 feed" check, so a single dead ticker in a live cohort goes through.
  - The read-time seal did its job. But four of the five rows would never have been published if the guard covered both paths.
  - **Fix:** apply `is_stale_candidate(c["ticker"], c, read_rows(PICKS_CSV))` to `to_publish` in the v0.3 path, non-fatal and with the same log line as v0.2. Add a selftest with a v0.3-shaped candidate.
- **Honest grading.**
  - All **2,242** rows carrying data reproduce (close/open − 1) − 2% within 0.01pp. `win` agrees with the sign on every one.
  - 0 duplicate `pick_id`s in either file, 0 orphans, 0 non-finite 5-day values.
  - All 36 ungradeable rows carry a note: 14 Juneteenth VOID, 12 no entry bar, 6 HKIT unpriceable, 4 "only n of 6 sessions".
  - `fix_window5d_2026_10_25.py --find` reports exactly the 2 known windows (HKIT and IPW 2026-09-16).
  - Paths: `fix_paths5d_2026_11_23.py` reports 2,177 graded rows with 6 bars, 0 failing to recompute net, MFE or MAE, and 0 rows changed. It notes the same 4 NCT rows holding NCT's all-NaN 11-16 bar.
  - **Overdue:** 2 picks, down from 4. TGL and KALA 11-16 graded on 12-02 (−16.71 and −0.94). NCT 11-09 (B) and NCT 11-16 (A) are still ungraded. They are in Pending and disclosed on-page ("2 picks… A: 1, B: 1").
- **Chips reconcile.** Graded 2,072 + Pending 115 + Void 34 = All 2,221 ✓. Wins 701 + Misses 1,371 = Graded ✓.
- **Disclaimers.** Educational / not investment advice / not a registered investment adviser / not a broker-dealer: present on index, method and disclaimer.
- **Validity backing.**
  - (a) Method §9 is unchanged (no HTML or code changed since 58bfa84). Its claims hold:
    - Mean MAE A −24.60 / B −22.10 / C −16.29 / D −14.38: monotone, deepest at A.
    - Mean MFE A 42.36 / B 43.81 vs C 21.44 / D 14.20, so min(A, B) > max(C, D). "Tier A still has the larger median run" holds (14.18 vs 12.47).
    - All six tier CI pairs overlap, as stated. Tiers are framed as a heat scale, not a quality grade.
    - **Watch:** the A–B overlap is down to **0.13 pp** (A lower −2.57 vs B upper −2.44; it was 0.97 pp last week). If it closes, §9's "the tiers' confidence intervals overlap one another" becomes false and needs rewording that week.
  - (b) The "unvalidated" label is present on index and method (Gate-1 verdict is left to its own task).
  - (c) The Messick Framework, Domain-Coverage Spec and Structural Justification docs return 200 and are linked from method.html.
- **Scale pre-flight (shadow).** 559 checks, 439 scored, 120 ungraded, 0 with no reference close.
  - TP 0 / FP 7 (NUWE 10-28, VCIG 11-02, PLCE 11-12, NCT 11-17, CYAB, SRTM and RIME 11-23; the last three are newly graded and scale-fine) / FN 13 (BJDX ×6, MASK ×5, ONCO ×1, plus SVRE 11-19 new at 0.984) / TN 419.
  - Coverage: every one of the 559 picks since 10-26 has exactly one row; none missing, none duplicated.
  - All 7 would-refuse picks are still in picks.csv.
  - Promotion rule **not met** (FP 7 > 0, TP 0 < 10). Nothing was dropped.
- **Grading in the coming week** (6th session after the trading date, evening ET; could slip a day if Yahoo is missing a session). Counts are picks.csv rows; PBK's 11-30 and 12-01 to 12-03 rows will grade but stay excluded.
  - 11-27 (20) → Mon 12-07
  - 11-30 (20) → Tue 12-08
  - 12-01 (15) → Wed 12-09
  - 12-02 (20) → Thu 12-10
  - 12-03 (21) → Fri 12-11
  - 12-04 (21) grades Mon 12-14.
  - The 2 overdue NCT picks reach the 20-session terminal state from about 12-09 (11-09) and 12-16 (11-16).
- **Housekeeping.** A stray iCloud duplicate ref `.git/refs/heads/main 2` (dated 11-28) made the clone's second `git fetch` fail with "bad object". This run moved it, not deleted it, to `.git/stray-refs-backup/`. It isn't a repo or site defect.

## 2026-11-28 — Weekly verifiability audit — **✅ All claims verify**

*Snapshot: live build `4a8b5fe` ("data: scan 2026-11-28"; build stamp `2026-11-28 06:02 ET · 4a8b5fe`). Both served CSVs match `origin/main@4a8b5fe` byte for byte (SHA-256 `1b2cafd8…` picks, 411,055 B; `7b840f95…` outcomes, 284,132 B). Latest cohort is 11-27.*

Every Track-record number, chip, tier row, CI and exclusion note re-derives from the CSVs. The paths.csv defect carried since #22 is fixed: the 2026-11-23 correction makes every graded row recompute from its own bars, so this is the first clean pass since 10-24. Thanksgiving (11-26) produced no cohort, so the holiday guard worked. **Owner action:** issue #29 (the 11-21 audit) is still open. Its defect is the one the 11-23 correction fixed, so it can be closed.

- **Primary trigger health.** One successful `workflow_dispatch` run every day from 11-17 through 11-28. No weekday missed. No open "Primary scan trigger did not fire" or "token expires soon" issue. The dispatch time moved from 11:56:15 to 11:00:25 UTC from 11-26 on. `vercel.json` is unchanged (`0 11 * * *`), so this is Vercel's within-the-hour timing, not a config change. It is still after the 06:00 ET floor (11:00 UTC in winter), since that cron can't fire before 11:00. The scheduled backup runs are landing at about 17:00–20:00 and 03:00 UTC, so the primary trigger is carrying every scan.
- **Data served.** `/picks.csv` 200 (2,320 rows), `/outcomes.csv` 200 (2,181 rows), `skipped_sessions.csv` 200 (8 rows), `scale_preflight.csv` 200. All 28 sitemap pages return 200 (24 last week; the new pages include `experiment-13.html`). All 75 same-origin link targets resolve. The only non-200s are JS template and concatenation strings (`/r/'+…`, `/u/'+…`, `/${co}`, …), which aren't links. The receipt `/r/p-<latest pick_id>` returns 200.
- **Real data shown.** `getTrackRecord().real === true`. "2130 picks across 105 trading days (2026-06-09 → 2026-11-27)". The only "sample" wording is prose ("out-of-sample", "the real sample is closer to…"), not a fallback badge.
- **No silent gaps.** 113 distinct `trading_date`s, 06-09 → 11-27. This week (11-23, 24, 25, 27) is complete, with 19–20 picks per cohort.
  - Missing sessions are only the closed history: 08-27 → 09-03, 09-14 and 10-19. All 8 are in `skipped_sessions.csv` and named in the Track-record sentence.
  - 06-19 is still the only holiday cohort (VOID). Thanksgiving 11-26 was correctly not logged.
  - Publish times were 06:56–06:57 ET for 11-17 → 11-25 and 06:00–06:01 ET for 11-27 (the earlier dispatch). All are inside the 06:00–09:20 window.
- **Claims == data** (independent Python recompute = `aggregateReal()` in-page = rendered page).
  - Logged **2,130** (2,320 − 128 late − 26 frozen − 36 scale).
  - Graded **1,976**. Win rate **34%** (33.91: 670 W / 1,306 M). Median **−2.6%** (−2.65; JS `toFixed` rounds the stored double down). Mean **−1.9%** (−1.880) †. Avg worst dip **−19.3%** (−19.35). 5-day swing **−7.2%** (−7.17, n 1,975).
  - † JAGX 2026-09-22 (+1116%): "Without it: −2.5%" reproduces (−2.45).
  - Tier table (n / tickers / mean / median / clustered CI), with CIs reproduced exactly under the double-emulated LCG:
    - A 763 / 492 / −1.72 / −2.71 / [−3.26, −0.45]
    - B 147 / 84 / −4.17 / −5.26 / [−6.07, −2.29]
    - C 510 / 21 / −0.88† (−3.08 without JAGX) / −2.50 / [−3.50, +3.74]
    - D 556 / 16 / −2.41 / −2.40 / [−2.89, −1.97]
  - Win rate by tier: A 40 / B 28 / C 34 / D 27%. No "best pick" figure is published, which is correct.
- **Exclusions reproduce from scratch.**
  - Late: **128 across 7 cohorts**, unchanged.
  - Frozen-quote: **26** = rule A 12 (BNZI) + rule B 14 (HKIT 7, MASK 2, PHGE 2, ATPC/GLMD/HWH 1 each). Unchanged and equal to `python quote_integrity.py report`.
  - Scale-mismatch: **36**, unchanged. The on-site note's 14 tickers and counts match.
- **Honest grading.**
  - All **2,145** rows carrying data reproduce (close/open − 1) − 2% within 0.01pp. `win` agrees with the sign on every one.
  - 0 duplicate `pick_id`s in either file, 0 orphans, 0 non-finite 5-day values.
  - All 36 ungradeable rows carry a note: 14 Juneteenth VOID, 12 no entry bar, 6 HKIT unpriceable, 4 "only n of 6 sessions".
  - `fix_window5d_2026_10_25.py --find` reports exactly the 2 known windows (HKIT and IPW 2026-09-16).
  - **Paths spot-check now passes (closes the #22 / #26 / #28 / #29 carry-over).** 2,079 graded rows have 6 bars, and **0** fail to recompute net, MFE or MAE from their bars with the grader's formula. `fix_paths5d_2026_11_23.py` agrees (2,080, 0 failing; re-running it is a no-op).
  - It notes that 4 rows (NCT 11-10, 11-12 ×2 and 11-13) recompute but hold NCT's all-NaN 11-16 bar inside the window. The grader's `max`/`min` skip it, which is right for a session with no prints.
  - **Observation (not a FAIL).** 4 picks are past their grade date: NCT 11-09 (B), plus NCT, TGL and KALA 11-16 (all A). All 4 are in the Pending chip, and the page discloses them ("4 picks are more than three sessions past the grading window… A: 3, B: 1"). Since 11-23 the grader writes a terminal UNGRADEABLE row after 20 sessions, so these will close out around 12-09 and 12-16 rather than sit Pending forever.
  - The TGL, KALA and NCT 11-16 deferrals print nothing in the grade log. They take the quiet `failed_by_ticker` path (no history or no entry bar), while NCT 11-09 logs "non-finite bar — deferring". Suggestion: print a one-line reason on those quiet paths too.
- **Chips reconcile.** Graded 1,976 + Pending 120 + Void 34 = All 2,130 ✓. Wins 670 + Misses 1,306 = Graded ✓.
- **Disclaimers.** Educational / not investment advice / not a registered investment adviser / not a broker-dealer: present on index, method and disclaimer.
- **Validity backing.**
  - (a) Method §9 wording is unchanged since 7dc71d4; the only method.html edits this week are to §1 and the record-integrity section (disclosing the in-place outcome corrections). Its claims hold:
    - Mean MAE A −24.62 / B −22.07 / C −16.01 / D −14.45: monotone, deepest at A. The median MAE is monotone too (−21.94 / −18.60 / −11.99 / −10.37).
    - Mean MFE A 42.08 / B 44.59 vs C 21.78 / D 14.08, so min(A, B) > max(C, D). B's mean run is above A's again, which §9 already says.
    - "Tier A still has the larger median run" holds (14.35 vs 11.49).
    - All six tier CI pairs overlap, so no ordering is claimed, as stated. A–B is still the thinnest (A's lower bound −3.26 vs B's upper −2.29). Tiers are framed as a heat scale, not a quality grade.
  - (b) The "unvalidated" label is present on index and method (Gate-1 verdict is left to its own task).
  - (c) The Messick Framework, Domain-Coverage Spec and Structural Justification docs return 200 and are linked from method.html.
- **Scale pre-flight (shadow).** 462 checks, 342 scored, 120 ungraded, 0 with no reference close.
  - TP 0 / FP 4 (NUWE 10-28, VCIG 11-02, PLCE 11-12, NCT 11-17; NCT is newly graded and scale-fine) / FN 12 (BJDX ×6, MASK ×5, ONCO ×1, unchanged) / TN 326.
  - Coverage: every one of the 462 picks since 10-26 has exactly one row; none missing, none duplicated.
  - All 7 would-refuse picks are still in picks.csv: the 4 above plus CYAB, SRTM and RIME 11-23, which are still ungraded.
  - Promotion rule **not met** (FP 4 > 0, TP 0 < 10). Nothing was dropped.
- **Grading in the coming week** (6th session after the trading date, evening ET; could slip a day if Yahoo is missing a session): 11-19 (19) → Mon 11-30 · 11-20 (19) → Tue 12-01 · 11-23 (19) → Wed 12-02 · 11-24 (19) → Thu 12-03 · 11-25 (20) → Fri 12-04. 11-27 (20) grades Mon 12-07. The 4 overdue picks reach the 20-session terminal state from about 12-09 (NCT 11-09) and 12-16 (the three 11-16 picks).

## 2026-11-27 — Change: second, coverage-filled run of the exploratory Experiment 13 backtest

- **Why:** the first run priced only 53% of point-in-time S&P 500 member-days in 2005; the owner asked to fill the gap with free sources.
- **Order:** a diagnostic (`coverage_probe_exp13.py`) listed 318 members with no usable Yahoo history. The fill rules were then fixed in `HYPOTHESES.md` ("second run with filled coverage, plan fixed 2026-11-27") before `backtest_exp13_filled.py` ran: renamed companies matched by price (Alpaca vs Yahoo, 1% on 95% of dates) use their current symbol's Yahoo history; others use Alpaca's free SIP history from 2016. Outputs in `backtests/exp13-history/run2-filled/`, with `fill_log.csv`. The first run's outputs are untouched.
- **Result:** 25 renames and 162 Alpaca-filled companies; coverage 56% in 2005, 77% in 2015, at least 96% from 2016, 83% overall (first run 76%). Every estimate moved by less than 0.02 pp and every label is unchanged. `experiment-13.html` now shows the second run.
- **Not used:** a public GitHub dataset claiming complete coverage, because it has no licence and states it rests on CRSP and Tiingo data. Stooq did not respond from GitHub Actions.

## 2026-11-26 — Change: exploratory historical backtest of the six Experiment 13 rules (plan fixed first)

- **What:** `backtest_exp13.py` replays the six Experiment 13 entries, exit, control and cost on 2005–2025 Yahoo prices, on the frozen 503-name list (A) and on point-in-time S&P 500 members (B, from `universes/sp500-pit-fja05680-2026-08-18.csv`, source and SHA-256 in `HYPOTHESES.md`). Runs only in GitHub Actions (`.github/workflows/backtest-exp13.yml`) and writes to `backtests/exp13-history/` on its branch.
- **Order:** the plan (`HYPOTHESES.md`, "Exploratory backtest for Experiment 13 — plan fixed 2026-11-26"), the script and the workflow were committed together before the script first ran on real prices. Later runs never overwrite the first run's outputs.
- **Status:** exploratory, labelled so wherever shown. It does not count toward Experiment 13, which is judged only by its forward test.
- **Result (first run, 2026-11-26, outputs in `backtests/exp13-history/`):** no rule beat the control. MACD, Supertrend, moving-average pullback and NR7 were negative by about 0.10–0.20 pp per trade net of cost in both universes and both halves; RSI(2) and Bollinger reversion showed no difference. Point-in-time coverage 53% of member-days in 2005, 97% in 2025. Shown on `experiment-13.html` as exploratory.
- **Unchanged:** every registration, rule, locked verdict and stored row, including all of batch #12.

## 2026-11-26 — Change: Experiment 13 amended to SESOI ±0.75 pp and a 150-session floor (before any signal)

- **When, and why it is clean:** batch #12 merged 2026-11-26 05:50 UTC; no EXP13 signal or outcome file existed when this change was made (the daily workflow had not run since, and only signals dated after 2026-11-27 count). The owner chose a faster read: about July 2027 instead of about March 2028.
- **What:** `experiment_harness.py` (`sesoi` 0.75, `min_sessions` 150, `planned_sessions()` default and selftest), dated amendment in `HYPOTHESES.md`, numbers and an amendment note on `experiment-13.html`, the `experiments.html` card and the `feed.xml` item.
- **Cost, disclosed:** an EQUIVALENT TO ZERO verdict now bounds edges at ±0.75 pp; smaller edges would more likely read UNDERPOWERED.
- **Unchanged:** everything else in batch #12, and every earlier registration, verdict and stored row.

## 2026-11-27 — Change: Experiment 13 registered (six inconclusive rules relaunched on the S&P 500)

- **Registration** (`HYPOTHESES.md`, batch #12, its own commit): arms 13A–13F re-run the registered entry rules of H-EXP02/03/06/07/08/09 on a frozen 503-name S&P 500 list (`universes/sp500-2026-11-26.csv`, source and SHA-256 in the registration). Primary = 5-session excess; control leaves the traded name out; 0.10% cost on the trade only; ≤ 10 signals a day; SESOI ±0.50 pp; α = 0.05/6, 80% power; floors 330 sessions, 1,000 trades, 100 names; two-way clustered SE; four-outcome decision rule; one look; BH across the six arms. Window opens after 2026-11-27.
- **Code** (`experiment_harness.py`): a design-v2 path that publishes counts only until the floors are met, then locks each arm once to `experiments/EXP13-verdicts.csv` and the family read to `experiments/EXP13-fdr.csv`; chunked fetch for universes over 100 names (the 40-name fetch is unchanged); RSI(2) entry for 13B; selftests. Runs in the existing daily GitHub workflow, nothing on Vercel.
- **Pages:** new `experiment-13.html`; card on `experiments.html`; `sitemap.xml` and `feed.xml` entries; `experiment-03.html` gains one paragraph on why the first run used 40 names and a link to Experiment 13.
- **Unchanged:** every earlier registration, rule, locked verdict and stored row.

## 2026-11-25 — Change: Experiment 03 verdict box states what the null rules out; harness checks criterion 4

A post-hoc review of the locked H-EXP03 verdict. **No locked number, verdict, rule or stored row changed.**

- **Page (`experiment-03.html`).** The verdict box keeps every locked figure and adds: what the interval rules out (a same-day edge beyond about ±0.3 points per trade) and what it cannot (anything smaller); the test's minimum detectable effect (about 0.44 points at 80% power) and its power at a true 0.10-point edge (about 10%); the five-session secondary; that the 0.10% cost is charged to both legs and so cancels in the excess (about −0.08 points against a passive holder); and the date-clustered interval [−0.34, +0.39]. "Net of costs" is dropped from the headline line because the excess is cost-neutral by construction. The Window entry notes the rule's first commit (2026-08-01) and first counted signal (2026-08-03).
- **Source of every new number:** `null_bounds.py`, read-only, from the first 58 rows of `experiments/EXP03-MACD-outcomes.csv` (the rows the locked verdict saw; the script refuses if they don't match `HARNESS-verdicts.csv`).
- **Harness (`experiment_harness.py`).** Registered pass criterion 4 (direction across ≥ 3 weekly snapshots) is now checked, with a selftest; it had been coded only for EXP02. A `cost_on` declaration key (default `"both"`, the frozen rule). A date-clustered interval in the report beside the registered one. All five locked harness verdicts are NO EDGE DETECTED, which none of this can change.
- **Registration standard (`HYPOTHESES.md`, amendment 2026-11-25).** From today every registration names a smallest effect size of interest, a power calculation, the primary horizon, the clustering unit, the cost legs and a four-part decision rule.

## 2026-11-23 — Correction: 11 graded rows didn't recompute from their own bars (closes #22, #26, #28; headline unaffected)

The paths spot-check carried in the 10-31, 11-07, 11-14 and 11-21 audits is fixed at the cause. Every row it flagged was touched by the 2026-10-07 NaN correction, and that correction had two gaps.

- **The defect.**
  - **7 MFE/MAE cells kept a value from the unfinished bar.** The 10-07 fix swapped each unfinished 5th-session bar in `paths.csv` for Yahoo's final bar, but only rewrote `mfe_5d` / `mae_5d` on the 7 rows where the swap moved them visibly. On 7 more rows the unfinished bar carried one extra decimal in its high or low, so the stored value no longer matched the stored bar, by 0.01–0.05pp: AVX 09-22 and CUPR 09-22 MFE; ATPC 09-23, QNME 09-23, ONCO 09-24, IFBD 09-25 and EZGO 09-25 MAE. The audit's tolerance counted 5 of these; AVX and ATPC are the same defect at 0.01pp.
  - **4 GCDT rows had no final bar.** For GCDT 09-24 (v0.2 and v0.3 rows), 09-25 and 09-28, the 10-07 fix computed the 5-day net from a re-fetched, split-adjusted series and left the unfinished bar (`close = nan`) in `paths.csv`. Nobody could rebuild those nets from the public file, and the re-fetched series disagrees with the bars the grader itself captured.
- **The correction** (`corrections/paths5d-2026-11-23.csv`, applied by `fix_paths5d_2026_11_23.py`):
  - **No new price feed.** Each GCDT gap is filled with the final bar for the same session that the grader already stored in a neighbouring GCDT window: 10-01 from the 09-25 window, 10-02 from the 09-28 window, and 10-05 from the 09-30 window. The 09-30 window is on the post-split scale, so that bar is divided by 6 (volume ×6), as in window5d-2026-10-25. The 10-01 bar appears identically in three separate windows.
  - The 5-day net (and, for 09-24, the MAE) is then recomputed with the grader's own formula. The 7 MFE/MAE cells are recomputed from the bars already stored.
  - Every cell is checked against its old value; 11 outcome lines and 4 path lines change, every other line is byte-identical, and re-running is a no-op.
  - The entry bar is untouched, so `entry_open`, `same_day_close`, `ret_open_close_net` and `win` do not change.
  - `python fix_paths5d_2026_11_23.py --check` now reports **2,009 graded rows with 6 bars, 0 that don't recompute**.
- **What moved** (old → new):
  - GCDT 09-24 ×2: 5-day net −12.70 → **−12.60**; MAE −19.96 → **−20.00**. GCDT 09-25: −34.54 → **−34.55**. GCDT 09-28: −37.96 → **−37.97**.
  - MFE: AVX 71.69 → 71.70, CUPR 13.72 → 13.70. MAE: ATPC −8.53 → −8.52, QNME −35.39 → −35.40, ONCO −15.13 → −15.18, IFBD −38.43 → −38.46, EZGO −20.52 → −20.56.
- **Effect on published figures** (kept set, 1,905 graded):
  - avg worst dip −19.1654 → −19.1655 (shown **−19.2%**, unchanged); 5-day swing −7.3908 → −7.3907 (shown **−7.4%**, unchanged).
  - graded count, win rate, median and mean net: unchanged (the entry bar is untouched).
  - **H-RISK2** (v0.2, deep drawdown = MAE ≤ −20%): the v0.2 GCDT 09-24 row now crosses −20%. Q5 realised 51.8% → **52.6%**, no-skill Brier 0.2086 → **0.2090** (model 0.2047). Verdict **PASSES**, unchanged.
  - **H-RISK1**: one CI bound moves in the third decimal (v0.3 5-day, −0.304 → −0.303). Verdicts unchanged.
  - **H-V3-EX5** (leaderboard, +10% limit with −20% stop, stop-first): the v0.3 GCDT 09-24 row now hits the stop. avg −9.9 → **−10.0**, delta −7.8 → **−7.9**; still significant and still worse than the baseline.
  - **Exit study** (`reports/exit-study-LATEST.md`): the four GCDT NaN bars are why "Hold to 5d close", "Target +20%", "Target +30%" and "H-EX6" print `+nan%`. They get real averages on the next weekly run. "H-EX5b Day-2 close" stays `nan` because of NCT (below).
  - H-EX1, H-JEV1/2 and the EXP02–09 family are not affected: their inputs for these rows don't change, or the rows are outside their windows.
- **NCT's no-trade day (owner's call, 2026-11-23).** 3 graded NCT rows (11-10, 11-12 ×2) hold an all-NaN 2026-11-16 bar inside the window (volume 0). They recompute, because the grader's max/min skip a NaN bar the way pandas does, so 11-16 stays counted as a session with no trades and **those rows don't change**. The same bar is the 5th session of NCT 11-09, which the grader had deferred every night with no end state. `ignitionscan.py` grade now writes such a pick as `UNGRADEABLE` with the unfilled session named once it passes the existing stale horizon (more than 20 sessions; around 2026-12-09 for NCT 11-09), like the "only n of 6 sessions" rows. Before that it keeps deferring. Tested on a mocked feed: 10 sessions old → deferred; 21 → terminal row. `--check` still lists the three NCT rows by name.
- **Seal.** No separate ledger event: the first scheduled scan or grade after merge seals the corrected files in `integrity_ledger.csv`, and the chain stays unbroken. Between the merge and that run, `log_integrity.py --verify-head` reports a head mismatch for `outcomes.csv` and `paths.csv`; this entry is the record of why.

## 2026-11-21 — Weekly verifiability audit — **⚠️ Issues found (1)**

*Snapshot: live build `3c9e05d` ("data: scan 2026-11-21"; build stamp `2026-11-21 06:57 ET · 3c9e05d`). Both served CSVs match `origin/main@3c9e05d` byte for byte (SHA-256 `6bf96eab…` picks, 397,136 B; `980b0b54…` outcomes, 275,324 B). Latest cohort is 11-20.*

Every Track-record number, chip, tier row, CI and exclusion note re-derives from the CSVs again this week. The one issue is still the paths.csv carry-over from #22 / #26 / #28: the same 9 corrected rows, none new. Headline figures are unaffected. One new observation: NCT 11-09 is held in Pending by the non-finite-bar guard (working as designed, but see below). The weekend "scan" commits (11-15, 11-21) wrote no picks.

- **Primary trigger health.** One successful `workflow_dispatch` run every day at 11:56:15 UTC from 11-10 through 11-21. No weekday missed. No open "Primary scan trigger did not fire" or "token expires soon" issue. The only open issues are #22, #26 and #28 (prior audits, same defect).
- **Data served.** `/picks.csv` 200 (2,242 rows), `/outcomes.csv` 200 (2,110 rows), `skipped_sessions.csv` 200 (8 rows), `scale_preflight.csv` 200. All 24 sitemap pages return 200. All 60 same-origin link targets resolve except the `r/` and `u/` JS-concatenation artifacts, which aren't links. The receipt `/r/p-<latest pick_id>` returns 200.
- **Real data shown.** `getTrackRecord().real === true`. "2052 picks across 101 trading days" (102 distinct logged dates minus the 06-19 VOID). The only "sample" wording in the view is prose ("out-of-sample", "the real sample is closer to…"), not a fallback badge.
- **No silent gaps.** 109 distinct `trading_date`s, 06-09 → 11-20. This week (11-16 → 11-20) is complete, with 17–19 picks per cohort. Missing sessions are only the closed history: 08-27 → 09-03, 09-14 and 10-19. All 8 are in `skipped_sessions.csv` and named in the Track-record sentence. 06-19 is still the only holiday cohort (VOID). No weekend cohort. Every cohort 11-11 → 11-20 published at 06:56–06:57 ET, inside the 06:00–09:20 window. *Watch next week:* Thanksgiving, Thu 11-26, is the next holiday the guard has to refuse.
- **Claims == data** (independent Python recompute = `aggregateReal()` in-page = rendered page).
  - Logged **2,052** (2,242 − 128 late − 26 frozen − 36 scale).
  - Graded **1,905**. Win rate **34%** (33.81: 644 W / 1,261 M). Median **−2.7%** (−2.67). Mean **−1.9%** (−1.869) †. Avg worst dip **−19.2%** (−19.17). 5-day swing **−7.4%** (−7.39, n 1,904).
  - † "Without it: −2.5%" (JAGX 2026-09-22, +1116%) reproduces (−2.46).
  - Tier table (n / tickers / mean / median / clustered CI), with CIs reproduced exactly under the double-emulated LCG:
    - A 725 / 469 / −1.76 / −2.80 / [−2.91, −0.40]
    - B 143 / 84 / −4.27 / −5.26 / [−6.38, −2.32]
    - C 495 / 21 / −0.76† (−3.0 without JAGX; computed −3.02) / −2.39 / [−3.45, +3.96]
    - D 542 / 16 / −2.39 / −2.40 / [−2.88, −1.92]
  - Win rate by tier: A 40 / B 28 / C 35 / D 27%. No "best pick" figure is published, which is correct.
- **Exclusions reproduce from scratch.**
  - Late: **128 across 7 cohorts**, unchanged.
  - Frozen-quote: **26** = rule A 12 (BNZI) + rule B 14 (HKIT 7, MASK 2, PHGE 2, ATPC/GLMD/HWH 1 each). Unchanged and equal to `python quote_integrity.py report`.
  - Scale-mismatch: **36**, unchanged. The on-site note's 14 tickers and counts match.
- **Honest grading.**
  - All **2,074** rows carrying data reproduce (close/open − 1) − 2% within 0.01pp. `win` agrees with the sign on every one.
  - 0 duplicate `pick_id`s in either file, 0 orphans, 0 non-finite 5-day values.
  - All 36 ungradeable rows carry a note: 14 Juneteenth VOID, 12 no entry bar, 6 HKIT unpriceable, 4 "only n of 6 sessions".
  - `fix_window5d_2026_10_25.py --find` reports exactly the 2 known windows (HKIT and IPW 2026-09-16). No new misalignment.
  - **⚠️ Paths spot-check (carried, #22 / #26 / #28).** 2,008 graded rows have 6 bars. **9 still don't recompute**, all noted "5d values corrected 2026-10-07", and all are the rows already listed:
    - CUPR 09-22 MFE; QNME 09-23, ONCO 09-24, IFBD 09-25 and EZGO 09-25 MAE.
    - GCDT 09-24 ×2, 09-25 and 09-28 net: the 2026-10-01 bar has `close = nan`.
    - No row graded since 10-07 fails. **Fix unchanged** (see #22): re-fetch and rewrite those bars through a `corrections/` CSV plus a ledger seal, and make the grader self-test fail on any non-finite stored bar under a graded row.
  - **Observation (not a FAIL): NCT 2026-11-09 (tier B) is still ungraded**, 9 sessions after its trading date. The grader logs "non-finite bar for NCT 2026-11-09 — deferring (INCIDENT 2026-10-07 guard)" every night. The row is visible: it's counted in the Pending chip, not dropped. But the guard has no end state. If Yahoo never fills the bar, the row stays Pending forever, which is a slow silent gap. Suggested: after N deferrals, grade it UNGRADEABLE with an explicit note, like the "only n of 6 sessions" rows.
- **Chips reconcile.** Graded 1,905 + Pending 113 + Void 34 = All 2,052 ✓. Wins 644 + Misses 1,261 = Graded ✓.
- **Disclaimers.** Educational / not investment advice / not a registered investment adviser / not a broker-dealer: present on index (top disclaimer: "not a broker-dealer or registered investment adviser", plus the footer), method and disclaimer.
- **Validity backing.**
  - (a) Method §9 wording is unchanged since 7dc71d4. Its claims hold:
    - Mean MAE A −24.50 / B −22.08 / C −15.77 / D −14.36: monotone, deepest at A.
    - Mean MFE A 42.03 / B 36.84 vs C 22.06 / D 14.30, so min(A, B) > max(C, D).
    - "Tier A still has the larger median run" holds (14.11 vs 10.30).
    - All six tier CI pairs overlap, so no ordering is claimed, as stated. The A–B overlap is now thin (A's lower bound −2.91 vs B's upper −2.32). Tiers are framed as a heat scale, not a quality grade.
  - (b) The "unvalidated" label is still present on index and method (Gate-1 verdict is left to its own task).
  - (c) The Messick Framework, Domain-Coverage Spec and Structural Justification docs return 200 and are linked from method.html.
- **Scale pre-flight (shadow).** 384 checks, 271 scored, 113 ungraded, 0 with no reference close. TP 0 / FP 3 (NUWE 10-28, VCIG 11-02, PLCE 11-12) / FN 12 (BJDX ×6, MASK ×5, ONCO ×1, all 10-26 → 11-02, unchanged) / TN 256. Coverage: every one of the 384 picks since 10-26 has exactly one row; none missing, none duplicated. All 4 would-refuse picks (NUWE 10-28, VCIG 11-02, PLCE 11-12, NCT 11-17) are still in picks.csv. Promotion rule **not met** (FP 3 > 0, TP 0 < 10). Nothing was dropped.
- **Grading in the coming week** (6th session after the trading date, evening ET; could slip a day if Yahoo is missing a session; Thanksgiving 11-26 is not a session): 11-13 (19) → Mon 11-23 · 11-16 (19) → Tue 11-24 · 11-17 (19) → Wed 11-25 · 11-18 (17) → Fri 11-27 (half-day session) · plus NCT 11-09 (1) if its bar fills. 11-19 (19) grades Mon 11-30 and 11-20 (19) Tue 12-01.

## 2026-11-14 — Weekly verifiability audit — **⚠️ Issues found (1)**

*Snapshot: live build `88f397c` ("data: scan 2026-11-14"; build stamp `2026-11-14 06:58 ET · 88f397c`). Both served CSVs match `origin/main@88f397c` byte for byte (SHA-256 `90946cce…` picks, 380,563 B; `ec4a693a…` outcomes, 264,056 B). Latest cohort is 11-13.*

Every Track-record number, chip, tier row, CI and exclusion note re-derives from the CSVs this week. The one issue is still the paths.csv carry-over from #22 / #26: the same 9 corrected rows, none new. Headline figures are unaffected. (The 11-14 "scan" commit is Saturday experiment/ledger housekeeping and wrote no picks.)

- **Primary trigger health.** One successful `workflow_dispatch` run every day at 11:56:15 UTC from 11-03 through 11-14. No weekday missed. No open "Primary scan trigger did not fire" or "token expires soon" issue. The only open issues are #22 and #26 (both prior audits, same defect).
- **Data served.** `/picks.csv` 200 (2,149 rows), `/outcomes.csv` 200 (2,019 rows). All 24 sitemap pages, `PRINCIPLES.md`, `skipped_sessions.csv`, `scale_preflight.csv` and all 10 `.md` docs linked from method.html return 200. All 67 same-origin link targets resolve. The only non-200s are the `r/` and `u/` JS-concatenation artifacts plus a web.archive.org wildcard URL (external, not a site link). A receipt `/r/p-<latest pick_id>` returns 200.
- **Real data shown.** `getTrackRecord().real === true`. "1959 picks across 96 trading days" (97 distinct logged dates minus the 06-19 VOID). The only "sample" in the view is "out-of-sample" prose, not a fallback badge.
- **No silent gaps.** 104 distinct `trading_date`s, 06-09 → 11-13. This week (11-09 → 11-13, incl. Veterans Day, a trading day) is complete, with 18–19 picks per cohort. Missing sessions are only the closed history: 08-27 → 09-03, 09-14 and 10-19. All 8 are in `skipped_sessions.csv` and named in the Track-record sentence. 06-19 is still the only holiday cohort (VOID). No weekend cohort. Publish times 11-09 → 11-13 at 06:56 ET, inside the 06:00–09:20 window.
- **Claims == data** (independent Python recompute = `aggregateReal()` in-page = rendered page).
  - Logged **1,959** (2,149 − 128 late − 26 frozen − 36 scale).
  - Graded **1,814**. Win rate **33%** (33.35: 605 W / 1,209 M). Median **−2.7%** (−2.71). Mean **−1.8%** (−1.836) †. Avg worst dip **−18.9%** (−18.88). 5-day swing **−8.2%** (−8.22, n 1,813).
  - † "without JAGX 2026-09-22 (+1115.7%)" reproduces (−2.45).
  - Tier table (n / tickers / mean / median / clustered CI), with CIs reproduced exactly under the double-emulated LCG:
    - A 677 / 440 / −1.79 / −3.03 / [−3.49, −0.37]
    - B 139 / 80 / −4.32 / −5.46 / [−5.98, −2.26]
    - C 475 / 21 / −0.61† (−2.96 without JAGX) / −2.39 / [−3.45, +4.28]
    - D 523 / 16 / −2.35 / −2.40 / [−2.89, −1.82]
  - Win rate by tier: A 39 / B 27 / C 34 / D 27%. No "best pick" figure is published, which is correct.
- **Exclusions reproduce from scratch.**
  - Late: **128 across 7 cohorts**, unchanged.
  - Frozen-quote: **26** = rule A 12 (BNZI) + rule B 14 (HKIT 7, MASK 2, PHGE 2, ATPC/GLMD/HWH 1 each). Unchanged and equal to `python quote_integrity.py report`.
  - Scale-mismatch: **36, up from 33.** The new rows are BJDX ×2 and MASK ×1 from the 10-30 / 11-02 cohorts, checkable now that they have graded. The on-site note lists all 14 tickers with matching counts.
- **Honest grading.**
  - All **1,983** rows carrying data reproduce (close/open − 1) − 2% within 0.01pp. `win` agrees with the sign on every one.
  - 0 duplicate `pick_id`s in either file, 0 orphans, 0 non-finite 5-day values.
  - All 36 ungradeable rows carry a note: 14 Juneteenth VOID, 12 no entry bar, 6 HKIT unpriceable, 4 "only n of 6 sessions".
  - `fix_window5d_2026_10_25.py --find` reports exactly the 2 known windows (HKIT and IPW 2026-09-16). No new misalignment, so the d6e7fbf guard holds.
  - **⚠️ Paths spot-check (carried, #22 / #26).** 1,918 graded rows have 6 bars. **9 still don't recompute**, all noted "5d values corrected 2026-10-07", and all are the rows already listed:
    - CUPR 09-22 MFE; ONCO 09-24, IFBD 09-25 and EZGO 09-25 MAE; QNME 09-23 MAE (off by 0.01).
    - GCDT 09-24 ×2, 09-25 and 09-28: the 5-day net can't be rebuilt because the 2026-10-01 bar has `close = nan`.
    - No row graded since 10-07 fails, so the live grader is sound. **Fix unchanged** (see #22): re-fetch and rewrite those bars through a `corrections/` CSV plus a ledger seal, and make the grader self-test fail on any non-finite stored bar under a graded row.
- **Chips reconcile.** Graded 1,814 + Pending 111 + Void 34 = All 1,959 ✓. Wins 605 + Misses 1,209 = Graded ✓.
- **Disclaimers.** Educational / not investment advice / not a registered investment adviser / not a broker-dealer: present on index, method and disclaimer.
- **Validity backing.**
  - (a) Method §9 wording is unchanged since 7dc71d4. Its claims hold:
    - Mean MAE A −24.26 / B −22.05 / C −15.64 / D −14.02: monotone, deepest at A.
    - Mean MFE A 39.32 / B 37.72 vs C 20.05 / D 14.56, so min(A, B) > max(C, D).
    - "Tier A still has the larger median run" holds (14.35 vs 11.49).
    - All six tier CI pairs overlap, so no ordering is claimed, as stated. Tiers are framed as a heat scale, not a quality grade.
  - (b) The "unvalidated" label is still present (Gate-1 verdict is left to its own task).
  - (c) The Messick Framework, Domain-Coverage Spec and Structural Justification docs return 200 and are linked from method.html.
- **Scale pre-flight (shadow).** 291 checks, 180 scored, 111 ungraded, 0 with no reference close. TP 0 / FP 2 (NUWE 10-28, VCIG 11-02) / FN 12 (BJDX ×6, MASK ×5, ONCO ×1, all 10-26 → 11-02, ratio ≈1.0, i.e. the prior close was stale on the same scale) / TN 166. Coverage: every one of the 291 picks since 10-26 has exactly one row; none missing, none duplicated. All 3 would-refuse picks (NUWE 10-28, VCIG 11-02, PLCE 11-12) are still in picks.csv. Promotion rule **not met** (FP > 0, TP 0 < 10). Nothing was dropped.
- **Grading in the coming week** (6th session after the trading date, evening ET; could slip a day if Yahoo is missing a session): 11-06 (19) → Mon 11-16 · 11-09 (18) → Tue 11-17 · 11-10 (18) → Wed 11-18 · 11-11 (18) → Thu 11-19 · 11-12 (19) → Fri 11-20. 11-13 (19) grades Mon 11-23.

## 2026-11-07 — Weekly verifiability audit — **⚠️ Issues found (1)**

*Snapshot: live build `37de3ef` ("data: scan 2026-11-07"; build stamp in the served HTML). Both served CSVs match `origin/main@37de3ef` byte for byte (SHA-256 `50a79619…` picks, `c4507621…` outcomes). Latest cohort is 11-06.*

Every Track-record number, chip, tier row, CI and exclusion note re-derives from the CSVs, including this week's jump in scale-mismatch exclusions (22 → 33). The one issue is carried from last week (#22), still open and unfixed: graded rows whose 5-day values don't recompute from their own `paths.csv` bars. This week's stricter re-run puts the count at **9 rows, not 5**. Headline figures are unaffected.

- **Primary trigger health.** One `workflow_dispatch` run every day at 11:56 UTC from 10-27 through 11-07, all successful. No weekday missed. No open "Primary scan trigger did not fire" or "token expires soon" issue. The only open issue is #22, last week's audit.
- **Data served.**
  - `/picks.csv` 200, 364,190 B, 2,057 rows. `/outcomes.csv` 200, 251,931 B, 1,921 rows.
  - All 24 sitemap pages, the three validity docs, `PRINCIPLES.md`, `skipped_sessions.csv` and `scale_preflight.csv` return 200.
  - All 66 same-origin link targets resolve. The only 404s are JS-concatenation artifacts (`r/'+…`, `u/'+…`, `'+vurl+'`), not links. A sample receipt `/r/p-…` returns 200.
- **Real data shown.** `getTrackRecord().real === true`. "1870 picks across 91 trading days" comes from the real log (92 distinct dates minus the 06-19 VOID holiday). The only "sample" in the view is prose ("the real sample is closer to…"), not a fallback badge.
- **No silent gaps.**
  - 99 distinct `trading_date`s, 06-09 → 11-06. This week (11-02 → 11-06) is complete, with 19–20 picks per cohort.
  - Missing sessions are only the closed history: 08-27 → 09-03, 09-14 and 10-19. All 8 are in `skipped_sessions.csv` and named in the Track-record sentence.
  - 06-19 is still the only holiday cohort (VOID). No new one.
  - Publish times: 10-26 → 10-30 at 07:56 ET; 11-02 → 11-06 at 06:56 ET. The one-hour shift is the 11-01 DST change, since the cron is fixed at 11:56 UTC. All inside the 06:00–09:20 window.
- **Claims == data.**
  - Logged **1,870** (2,057 − 128 late − 26 frozen − 33 scale; holiday rows stay in as VOID).
  - Graded **1,719**. Win rate **33%** (33.22: 571 W / 1,148 M). Median **−2.7%** (−2.72). Mean **−1.9%** (−1.879) †. Avg worst dip **−18.6%** (−18.60). 5-day swing **−8.1%** (−8.08, n 1,718).
  - † "−2.5% without JAGX 2026-09-22 (+1115.7%)" reproduces (−2.53).
  - Tier table (n / tickers / mean / median / clustered CI). All match the page, with CIs reproduced exactly under the double-emulated LCG:
    - A 638 / 413 / −1.95 / −3.04 / [−3.43, −0.70]
    - B 122 / 70 / −4.36 / −5.36 / [−6.37, −2.24]
    - C 458 / 21 / −0.55† (−3.0 without JAGX; computed −2.99) / −2.50 / [−3.51, +4.34]
    - D 501 / 16 / −2.40 / −2.42 / [−2.89, −1.90]
  - Win rate by tier (computed): A 38.9 / B 27.0 / C 34.5 / D 26.3%.
  - No "best pick" figure is published, which is correct.
- **Exclusions reproduce from scratch.** All three sets match `quote_integrity.py` exactly.
  - Late: **128 across 7 cohorts**, unchanged.
  - Frozen-quote: **26** = rule A 12 (BNZI) + rule B 14 (HKIT 7, MASK 2, PHGE 2, ATPC/GLMD/HWH 1 each). Unchanged and equal to `python quote_integrity.py report`.
  - Scale-mismatch: **33, up from 22.**
    - The 11 new rows are BJDX ×5 and MASK ×5 (10-23, 10-26 → 10-29) and ONCO ×1 (10-29, v0.3).
    - Each screened about 4× (BJDX, MASK) or about 10× (ONCO) below its `entry_open`. That is the reverse-split stale-scale pattern, e.g. BJDX screened at 0.585 and opened at 2.364.
    - The rows became checkable as their cohorts graded this week. The on-site note lists all 14 tickers with the right counts.
- **Honest grading.**
  - All **1,885** rows carrying data reproduce (close/open − 1) − 2% within 0.01pp. `win` agrees with the sign on all of them.
  - 0 duplicate `pick_id`s in either file, 0 orphans, 0 non-finite 5-day values.
  - All 36 ungradeable rows carry a note: 14 Juneteenth VOID, 12 no entry bar, 6 HKIT unpriceable, 4 "only n of 6 sessions".
  - `fix_window5d_2026_10_25.py --find` reports exactly the 2 known windows (HKIT and IPW 2026-09-16). No new misalignment, so the d6e7fbf guard holds.
  - **⚠️ Paths spot-check (carried, #22).** 1,820 graded rows have 6 bars; 1,811 recompute exactly at 2dp. The 65 June rows predate `paths.csv`. **9 do not recompute**, all noted "5d values corrected 2026-10-07":
    - The 5 already listed in #22: CUPR 09-22 MFE, plus QNME 09-23, ONCO 09-24, IFBD 09-25 and EZGO 09-25 MAE.
      - QNME computes to −35.404 from the bars, so stored −35.39 is off by 0.01. That is the smallest of the five.
    - **4 GCDT rows the 10-31 run missed:** 09-24 (both v0.2 and v0.3 rows), 09-25 and 09-28.
      - Their stored session-5 bar (2026-10-01) has `close = nan`, yet `outcomes.csv` carries a corrected 5-day net (−12.70 / −34.54 / −37.96).
      - A stranger cannot rebuild those 5-day nets from `paths.csv` at all.
      - Their MFE/MAE do recompute.
    - VRME 09-22 is consistent: it has a NaN bar and a blank 5-day value with an explicit note.

    **Fix (updates #22):** when the 10-07 correction set is reconciled, also re-fetch the final 2026-10-01 bar for the GCDT windows and rewrite those `paths.csv` rows. Apply it through a `corrections/` CSV and a ledger seal, as for window5d-2026-10-25. The grader self-test/CI check should fail on any graded row whose stored bars hold a non-finite value, as well as on any value mismatch.
- **Chips reconcile.** Graded 1,719 + Pending 117 + Void 34 (14 holiday + 20 ungradeable) = All 1,870 ✓. Wins 571 + Misses 1,148 = Graded ✓.
- **Disclaimers.** Educational / not investment advice / not a registered investment adviser / not a broker-dealer: present on index, method and disclaimer.
- **Validity backing.**
  - (a) Method §9 wording is unchanged from 10-23. Both of its claims hold:
    - Mean MAE A −24.01 / B −22.03 / C −15.77 / D −13.46: monotone, deepest at A.
    - Mean MFE A 39.88 / B 39.11 ≫ C 20.21 / D 14.86, so min(A, B) > max(C, D).
    - "Tier A still has the larger median run" ✓ (14.44 vs 10.89).
    - All six tier CI pairs overlap, so no ordering is established, as stated. Tiers are framed as a heat scale. Nothing implies higher tier = better.
    - *Observation, not a FAIL:* §9 still says the JAGX pick "lifted tier B's *average* run above tier A's". Since at least 10-31 that is no longer true: A's mean MFE is back above B's. The sentence is framed as history ("From 2026-10-03…"), so nothing currently claimed is false, but a reader could take it as the present state. Consider "…lifted tier B's average run above tier A's for several weeks…".
  - (b) The "Unvalidated" label is present (13× in the index DOM, plus method). Gate-1 is not rendered here.
  - (c) The Messick Framework, Domain-Coverage Spec and Structural Justification all return 200 and are linked from method.html §9.
- **Scale pre-flight (shadow).**
  - `quote_integrity.py preflight`: **199 checks** | scored 82 | ungraded 117 | no reference close 0.
  - **TP 0 · FP 1** (NUWE 10-28, ratio 0.067) **· FN 9** (BJDX 10-26/27/28/29, MASK 10-26/27/28/29, ONCO 10-29, all ratios ≈ 1.0) **· TN 72**.
  - Coverage: every one of the 199 picks published since 10-26 has exactly one row. No missing or duplicate rows. Both `would_refuse=1` picks are still in `picks.csv`, so nothing was dropped.
  - **Promotion rule NOT met**, and as pre-registered it cannot be met any more: "ZERO FP across all graded checks" is already broken by NUWE.
  - **Decision note for Josh (not acted on):** this week was the first live test of the shadow check, and it missed all 9 real scale mismatches. The reference close from `.history()` was on the same stale pre-split scale as the screen price, so the ratio read ≈ 1.0. The check is structurally blind to the case where both feeds lag a split. The read-time `entry_open` exclusion caught all 9.
- **Grading in the coming week** (117 pending; the grader runs weekday evenings ET, and a cohort grades the evening after its 5th session, or a day late if Yahoo's history is missing a session):
  - 10-30 ×20 → Mon 11-09
  - 11-02 ×20 → Tue 11-10
  - 11-03 ×19 → Wed 11-11
  - 11-04 ×20 → Thu 11-12
  - 11-05 ×19 → Fri 11-13
  - 11-06 ×19 → Mon 11-16 (next week)

## 2026-11-06 — Change: 2026-11-02 verdicts published (EXP03, EXP07, EXP09 — INCONCLUSIVE)

The single pre-declared verdict read for the EXP02–09 family ran on 2026-11-02. Three experiments met both floors and locked; this change publishes them. **Nothing was recomputed.**

- **Source of every number:** the locked rows in `experiments/HARNESS-verdicts.csv` and `experiments/FAMILY-fdr.csv` as committed in `fa59375` (2026-11-02). No signal or outcome file was opened to write the pages; the values were copied by script from those two files.
- **Locked results** (same-day excess over the day-matched control, net of 0.1% cost; company-clustered 95% CI; BH across m = 8, unlocked experiments counted as p = 1):
  - EXP03-MACD — n = 58 over 30 names; mean +0.023%, median +0.117%; CI [−0.307, +0.313]; p = 0.887, BH-adjusted 1.0.
  - EXP07-SMAPULL — n = 138 over 31 names; mean +0.042%, median +0.173%; CI [−0.189, +0.277]; p = 0.733, BH-adjusted 1.0.
  - EXP09-NR7 — n = 140 over 33 names; mean −0.057%, median −0.011%; CI [−0.295, +0.153]; p = 0.651, BH-adjusted 1.0.
- **Verdict word:** harness "NO EDGE DETECTED" (CI includes zero) maps to **INCONCLUSIVE** under the five-outcome legend on `experiments.html`. Not described as a failure anywhere.
- **Not locked:** EXP02, EXP06 and EXP08 had not met both floors (≥ 30 graded, ≥ 20 names) on 2026-11-02. Their pages now say the date has passed and the verdict locks automatically, once, at the first run where the floors are met. No running number was added to any page for them.
- **Changed:** `experiment-03/07/09.html` (verdict box replaces the status box; og/twitter descriptions), `experiment-02/06/08.html` (status wording), `experiments.html` (pills, meta lines, verdict-calendar row), `index.html` (headline count, Exp 03 card, Exp 02 meta), `guide.html` (one sentence: the BH read happened), share images `og/experiment-03/07/09.png`, one `feed.xml` item, `sitemap.xml` lastmod.
- **Knock-on:** the counsel brief should now say verdicts for 03/07/09 are published.

## 2026-10-31 — Weekly verifiability audit — **⚠️ Issues found (1)**

*Snapshot: live build `4221356` ("data: scan 2026-10-31"). Both served CSVs match `origin/main@4221356` byte for byte (SHA-256 `ab9ab6f3…` picks, `f8d6cabd…` outcomes). Latest cohort is 10-30.*

Every Track-record number, chip, tier row, CI and exclusion note re-derives from the CSVs. The one issue is small and historical: 5 graded rows' 5-day MFE/MAE don't recompute from their own `paths.csv` bars (off by 0.02–0.05pp). This is the first weekly run of the paths spot-check added 10-25. Headline figures are unaffected.

- **Primary trigger health.** One `workflow_dispatch` run every day at 11:56 UTC from 10-25 through 10-31, all successful. No weekday missed. No open issues on the repo (including no "Primary scan trigger did not fire" or "token expires soon"). The 10-31 (Saturday) dispatch correctly logged no picks.
- **Data served.**
  - `/picks.csv` 200, 346,888 B, 1,960 rows. `/outcomes.csv` 200, 239,204 B, 1,818 rows.
  - All 24 sitemap/HTML pages return 200, including the new `experiment-12.html`.
  - All 58 same-origin link targets resolve. The only 404s are JS-concatenation artifacts (`r/`, `u/`, an unexpanded `${…}` template), not links. A sample receipt `/r/p-…` returns 200.
- **Real data shown.** `getTrackRecord().real === true`. "1784 picks across 86 trading days" comes from the real log. The only "sample" in the view is prose ("the real sample is closer to…"), not a fallback badge.
- **No silent gaps.**
  - 87 distinct `trading_date`s, 06-09 → 10-30. This week (10-26 → 10-30) is complete.
  - Missing sessions are only the closed history: 08-27 → 09-03, 09-14 and 10-19. All are in `skipped_sessions.csv` and named in the Track-record sentence.
  - 06-19 is still the only holiday cohort (VOID). No new one.
  - Publish times: 10-26 → 10-30 all at 07:56–07:57 ET, back on the primary trigger and inside the 06:00–09:20 window. Last week's drift to 08:26–08:48 is gone.
- **Claims == data.**
  - Logged **1,784** (1,960 − 128 late − 26 frozen − 22 scale; holiday rows stay in as VOID).
  - Graded **1,627**. Win rate **33%** (32.94: 536 W / 1,091 M). Median **−2.7%** (−2.72). Mean **−1.9%** (−1.867) †. Avg worst dip **−18.4%** (−18.36). 5-day swing **−7.7%** (−7.68, n 1,626).
  - † "−2.6% without JAGX 2026-09-22 (+1115.7%)" reproduces (−2.55).
  - Tier table (n / tickers / mean / median / clustered CI). All match, with CIs reproduced exactly under the double-emulated LCG:
    - A 591 / 388 / −1.9 / −3.0 / [−3.3, −0.8]
    - B 118 / 68 / −4.3 / −5.4 / [−6.3, −2.2]
    - C 432 / 21 / −0.6† (−3.2 without JAGX) / −2.6 / [−3.6, +4.7]
    - D 486 / 16 / −2.4 / −2.4 / [−2.9, −1.9]
  - Win rate by tier (computed; not shown on the page): A 38.8 / B 28.0 / C 33.8 / D 26.3%.
  - No "best pick" figure is published, which is correct.
- **Exclusions reproduce from scratch.**
  - Late: **128 across 7 cohorts**. Per-date counts match the note.
  - Frozen-quote: **26** = rule A 12 (BNZI) + rule B 14 (HKIT 7, MASK 2, PHGE 2, ATPC 1, GLMD 1, HWH 1). Equal to `quote_integrity.stale_quote_ids` and to the on-site note.
  - Scale-mismatch: **22**, unchanged (SUGP 5, VMAR 7, GCDT 2, CPHI/SLE/NCT/IMCC/SXTC/DKI/SBFM/AMTD 1 each). Matches the note.
  - The three sets don't overlap.
- **Honest grading.**
  - All **1,782** rows carrying data reproduce (close/open − 1) − 2% within 0.01pp. `win` agrees with the sign on all of them.
  - 0 duplicate `pick_id`s in either file, 0 orphans, 0 non-finite 5-day values.
  - All 36 ungradeable rows carry a note: 14 Juneteenth VOID, 12 no entry bar, 6 HKIT unpriceable, 4 "only n of 6 sessions".
  - `fix_window5d_2026_10_25.py --find` reports exactly the 2 known windows (HKIT and IPW 2026-09-16). No new misalignment, so the d6e7fbf guard holds.
  - **⚠️ Paths spot-check.** 1,716 graded rows have 6 bars, and 1,711 recompute exactly (5-day net, MFE and MAE). The 65 June rows predate `paths.csv` (0 bars). **5 do not recompute:**
    - CUPR 09-22 MFE 13.72 vs 13.70 from bars
    - QNME 09-23 MAE −35.39 vs −35.40
    - ONCO 09-24 MAE −15.13 vs −15.18
    - IFBD 09-25 MAE −38.43 vs −38.46
    - EZGO 09-25 MAE −20.52 vs −20.56

    All five carry the note "5d values corrected 2026-10-07". The 10-07 correction rewrote these outcome cells, but the stored bars don't support them. A stranger recomputing MAE from `paths.csv` gets a different number. Aggregate impact is about 0.0001pp, below display precision.

    **Fix:** decide which side is right for each row (re-fetch final bars, or treat `paths.csv` as truth), then bring the other file into agreement through a `corrections/` CSV and a ledger seal, the same way as window5d-2026-10-25. Add a check to the grader self-test/CI that fails when any graded row stops recomputing from its bars.
- **Chips reconcile.** Graded 1,627 + Pending 123 + Void 34 (14 holiday + 20 ungradeable) = All 1,784 ✓. Wins 536 + Misses 1,091 = Graded ✓.
- **Disclaimers.** Educational / not investment advice / not a registered investment adviser / not a broker-dealer: present on index, method and disclaimer.
- **Validity backing.**
  - (a) Method §9 wording is unchanged from 10-23. Both of its claims hold:
    - Mean MAE A −23.73 / B −21.79 / C −15.48 / D −13.55: monotone, deepest at A.
    - Mean MFE A 41.03 / B 40.11 ≫ C 20.87 / D 14.97, so min(A, B) > max(C, D).
    - "Tier A still has the larger median run" ✓ (14.44 vs 11.65).
    - All six tier CI pairs overlap, so no ordering is established, as stated. Tiers are framed as a heat scale, not a quality grade. Nothing implies higher tier = better.
  - (b) The "Unvalidated — screen shows no proven edge" label is present (15× in the index DOM, plus method). Gate-1 is not rendered here.
  - (c) The Messick Framework, Domain-Coverage Spec and Structural Justification all return 200 and are linked from method.html §9.
- **Scale pre-flight (shadow).**
  - `quote_integrity.py preflight`: 102 checks recorded, 0 scored, 102 ungraded, 0 with no reference close. TP / FP / FN / TN = 0 / 0 / 0 / 0.
  - Coverage is exact: all 102 picks from 10-26 → 10-30 have exactly one row (0 missing, 0 duplicates, 0 extra).
  - One would-refuse: **NUWE 10-28** (ratio 0.067, which looks like a reverse split). It is still in `picks.csv`, so nothing was dropped. It grades 11-05 and will be the first scored check.
  - Promotion rule (0 FP, TP ≥ 10, TP > FN) is not met.
- **Grading in the coming week** (each cohort grades the evening of its 6th session; Yahoo gaps can push a cohort a day late):
  - 10-23 (21) → 11-02
  - 10-26 (21) → 11-03
  - 10-27 (21) → 11-04
  - 10-28 (20, incl. NUWE) → 11-05
  - 10-29 (20) → 11-06
  - 10-30 (20) → 11-09

## 2026-10-25 — Correction: 40 five-day windows skipped a real session (re-graded; headline unaffected)

Following up item 3 of the entry below. That entry's diagnosis was "partial bars", and it was wrong. The real mechanism is narrower, and anyone can prove it from public data alone.

- **The defect.** 40 stored windows in `paths.csv` skip a real NYSE session:
  - 2026-08-11 (19 windows)
  - 2026-08-28 (9)
  - 2026-09-22 (12)

  Yahoo's history was missing that session when the grader ran, so the "5th session after entry" was really the 6th. That covers all of the material drift in the 08-13, 08-14, 09-02 and 09-24 runs. Find them yourself with `python fix_window5d_2026_10_25.py --find`; it needs only `paths.csv` and the NYSE calendar.
- **The correction** (`corrections/window5d-2026-10-25.csv`, applied by `fix_window5d_2026_10_25.py`):
  - **38 windows** re-graded on the true 6-session window from Yahoo's final bars, with the grader's own formula. Bars from a later split are shown on the grade-time scale.
  - The entry bar (entry_open / same_day_close) is kept byte-for-byte, so **win rate, median and mean net are unchanged**.
  - Every corrected row recomputes exactly from its new `paths.csv` bars.
  - **2 windows (HKIT, IPW 2026-09-16)** are no longer priceable. They get an explicit `5-DAY WINDOW DEFECT` note rather than a guessed number.
  - Every cell is checked against its old value. 40 outcome lines and 100 path lines change; every other line is byte-identical; re-running is a no-op.
  - Sealed in the ledger as `correction-window5d-2026-10-25`; `--verify-head` OK.
- **Effect on published figures** (kept set):
  - 5-day swing −7.72 → **−7.78**
  - avg worst dip −18.45 → **−18.43**
  - graded 1,543, win rate 33.18, median −2.72, mean −1.782: all unchanged
- **Deliberately not changed.** Two re-fetched values look like Yahoo artifacts, not finals: GMEX 07-27 MFE (+22.8 → +665.8) and FRGT 09-17 5-day (−60.3 → −97.8). Neither window is misaligned. The other sub-point drifts (MFE/MAE revisions on correctly-dated bars) can't be shown to be errors, so the logged values stand. The broader candidate list stays out of the repo.
- **Recurrence guard** (`ignitionscan.py`): the grader now requires the window to be exactly the entry session plus the next 5 NYSE sessions.
  - If a session is missing, it defers and retries.
  - The deferral deliberately doesn't count toward the dead-ticker rule: one gap spans up to six cohorts of the same ticker.
  - Past the stale horizon, it grades the headline and writes the defect into `note`.
  - Tested on a mocked feed: aligned → graded; fresh gap → deferred; stale gap → graded with note.

## 2026-10-25 — Investigations: the 10-19 lost session, cross-cohort duplicates, 5-day re-grade

**1. Why 10-19 was lost — root cause found and alarmed (commit `da58573`).**
- The primary trigger is Vercel Cron → `workflow_dispatch`, at 11:56 UTC.
- It fired every day from 09-16 to 10-15, stopped completely from 10-16 to 10-24, and resumed on 10-25.
- 09-16 + 30 days = 10-16, the pattern of a 30-day fine-grained PAT expiring. Vercel's own logs aren't retained on Hobby, so this is inferred from GitHub's event history.
- For that week, every cohort was logged by the late GitHub backup rungs: 10-16 at 08:06, 10-20 at 08:33, 10-21 at 08:44, 10-22 at 08:47 ET. On 10-19 all of them missed the 09:20 cutoff.
- Nothing alarmed, because cohorts kept landing.
- **Alarm added:** a scheduled run that has to scan, or is refused, on a real session means the primary trigger didn't log the cohort. It now opens or comments on a GitHub issue that first morning.
- **Early warning added:** `cron-scan.js` reads GitHub's `github-authentication-token-expiration` header and passes it to the workflow, which opens an issue 14 days before expiry. If GitHub rejects the new input, the dispatch retries without it.
- **Owner action:** check the current token's expiry at github.com/settings/personal-access-tokens.

**2. Same ticker twice in a cohort — not a bug; impact below display precision. No change made.**
- All 11 cases are cross-cohort: the same stock-day picked by both v0.2 (watchlist) and v0.3 (market-wide). The dedupe guard is deliberately per-cohort (H-UNIV1).
- 10 of the 11 survive the exclusions. Every one has identical returns in both cohorts (same entry bar).
- Pooled vs deduplicated (keeping the v0.2 row):
  - logged 1,682 → 1,672; graded 1,543 → 1,533
  - win rate 33.18 → 33.14
  - median −2.72 → −2.72
  - mean −1.782 → −1.770
  - tier A mean −1.85 → −1.81; B/C/D unchanged
- Every displayed figure is unchanged at one decimal. The clustered CIs already resample by ticker, so the dependence is accounted for there.

**3. 5-day partial-bar re-grade — headline clean; 5-day fields drift on four grade runs. No correction applied yet.**
- 1,306 graded rows were graded on the same ET date as their window's last session. All 1,306 were re-fetched with the grader's exact formula (1,206 still priceable; 100 delisted).
- **Open→close (the headline): 0 rows off by more than 0.08pp.**
- 5-day fields: 45 rows off by more than 1pp on at least one of 5-day net / MFE / MAE (196 cells off by more than 0.05pp).
- The drift clusters in four grade runs: 08-13, 08-14, 09-02 and 09-24 UTC, where 25–40% of rows moved. Elsewhere it is at most 1 row per run.
- Effect on published aggregates:
  - 5-day swing −7.72 → −7.78 to −7.80
  - avg worst dip −18.45 → −18.45 to −18.48
- Two re-fetched values look like Yahoo artifacts rather than finals: GMEX 07-27 MFE +22.8 → +665.8, and FRGT 09-17 5-day net −60.3 → −97.8. A blind overwrite would import new errors.
- The candidate cells are in `regrade-5day-candidates-2026-10-25.csv`, beside the repo, not committed. Decision pending on whether to apply a correction under the 10-07 precedent (corrections CSV, old/new per cell, sealed in the ledger).

## 2026-10-25 — Change: Experiments 06–09 published (registration only); Experiment 03 page brought in line with its amended bar

EXP06–09 have been registered since 2026-08-06 (HYPOTHESES.md batch #10) and running in the harness, but their pages 404'd. Their verdicts are read on 2026-11-02 alongside EXP02/03, so the pages now exist before that date, carrying the frozen rule only.

- **New:** `experiment-06.html` … `experiment-09.html`, share images `og/experiment-06…09.png`, four cards on `experiments.html`, sitemap entries, one feed item. Built from the experiment-03 template, so nav, footer and type-scale contracts are byte-identical.
- **Content is the registration, nothing else.** Entry rules, tie-breaks, costs, control, priors and the EXP09 next-open deviation are taken from HYPOTHESES.md batch #10 and the `EXPERIMENTS` declarations in `experiment_harness.py`. **No signal or outcome file was opened to write them;** no count, mean or interim number appears.
- **Pass bar as amended 2026-08-07:** n ≥ 30 over ≥ 20 distinct names; mean and median excess > 0; ticker-clustered CI excludes 0; one look on 2026-11-02, locked; BH-FDR across EXP02–09.
- **experiment-03.html corrected.** Its status box and bar still described the pre-amendment rule (verdict "needs 30 trades", repeated weekly looks). It now states the ≥ 20-name floor, the single 2026-11-02 look and the family correction, as a dated addition under the original bar rather than a rewrite. This brings the page up to what the code already does; it loosens nothing.
- **Navigation:** 03 → 04 and 05 → 06 forward links added; 06–09 chain prev/next.
- **Checked:** 7 changed pages at 390px and 1280px — zero horizontal overflow, one `<h1>` each, zero page/console errors, every experiment/og/report link resolves.
- **Knock-on:** the counsel brief states EXP06–09 are "registered but NOT published". That sentence is now out of date and must be updated before the brief is sent.

## 2026-10-25 — Change: scale pre-flight added in SHADOW mode (drops nothing)

The read-time scale exclusion is exact but late: a stock still quoted on its pre-split scale gets logged and published, and is only excluded once it grades (22 rows so far). The ask was a pre-log check that refuses these names. I've shipped it **in shadow mode**, not as a filter, because the evidence for a filter isn't there yet:

- **Yahoo's `.info` previous close can't be the reference.** More than 80 logged picks gapped +100% to +2,600% against it, then opened at the screened price (NXGL, UZX, CTSO and others). A gap-keyed rule would refuse real screens in the hottest tier.
- **The `.history()` close can't be backtested honestly.** It's the independent series the grader uses, but today's history is retro-adjusted for every later split. It doesn't show what the scanner would have seen that morning. A check that can't prove it removes only bad rows must not remove any (the 09-03 lesson).

**What it does.** After each cohort is written, it appends one public row per published pick to `scale_preflight.csv`: screen price, prior-session `.history()` close, ratio and would-refuse at the same 0.5–2.0 band. It covers both v0.2 and v0.3 cohorts, has a 120 s time box, and is non-fatal. It runs after the write, so it can't delay or alter a pick.

**Score it yourself.** `python quote_integrity.py preflight` reports the confusion matrix against `scale_mismatch_ids` once picks grade.

**Pre-registered promotion rule.** It becomes a filter only with zero false refusals across all graded checks, at least 10 true catches, and more true catches than misses. Expected limitation: on a split's first session, Yahoo's history may not be adjusted yet, so day 1 likely stays a read-time catch either way.

## 2026-10-24 — Weekly verifiability audit — **✅ All claims verify**

*Snapshot: live build `360f248` ("data: grade 2026-10-23"). Both served CSVs match `origin/main@360f248` byte for byte (SHA-256 `30141303…` picks, `a8199c6b…` outcomes). Latest cohort 10-23.*

Every Track-record number re-derives from the CSVs. The 10-23 fixes hold: rule B catches HKIT, and the narrowed method §9 sentence is true on today's data. #8, #11 and #12 stay closed.

- **Data served.** `/picks.csv` 200, 328,763 B, 1,858 rows. `/outcomes.csv` 200, 228,270 B, 1,734 rows. All 23 HTML pages return 200. All 48 same-origin link and asset targets resolve. A sample receipt (`/r/p-…`) returns 200.
- **Real data shown.** 1,682 picks logged from the real log, with no sample fallback.
- **No silent gaps.**
  - 89 distinct `trading_date`s, 06-09 → 10-23. Missing sessions: 08-27 → 09-03 and 09-14 (closed history), plus **10-19 (new this week, declared)**. On 10-19 the scheduler fired at 10:22 ET, the pre-open gate refused it, and the refusal is recorded in `skipped_sessions.csv`. The Track record names it in its skipped-sessions sentence. There are no 10-19 rows. That makes it a disclosed gap, not a silent one.
  - 06-19 is still the only holiday cohort (VOID, excluded). No new holiday cohort.
  - Publish times: 10-16 08:06–08:07 ET; 10-20 08:33; 10-21 08:44; 10-22 08:47–08:48; 10-23 08:26. All are inside the 06:00 floor and 09:20 cutoff.
  - "1682 picks across 81 trading days" = 82 kept dates minus 06-19 ✓.
- **Claims == data.**
  - Logged **1,682**, graded **1,543**, win rate **33%** (33.18: 512 W / 1,031 M).
  - Median net **−2.7%** (−2.72). Mean net **−1.8%** (−1.78) †. Avg worst dip **−18.4%** (−18.45). 5-day swing **−7.7%** (−7.72, n 1,542).
  - † "−2.5% without JAGX 2026-09-22 (+1115.7%)" reproduces (−2.51).
  - Tier table (n / tickers / mean / median), all matching:
    - A 556 / 371 / −1.8 / −3.0
    - B 111 / 63 / −4.1 / −4.4
    - C 413 / 20 / −0.4† (−3.1 without JAGX) / −2.4
    - D 463 / 16 / −2.4 / −2.5
  - Ordering sentence "C > A > D > B → A > D > C > B without JAGX" ✓.
  - Win rate by tier (computed; not shown on the page): A 38.7 / B 28.8 / C 34.1 / D 26.8%.
- **Exclusions reproduce from scratch.**
  - Late: **128 across 7 cohorts**, same per-date counts as the note.
  - Frozen-quote: **26** = rule A 12 (BNZI) + rule B 14 (HKIT 7, MASK 2, PHGE 2, ATPC 1, GLMD 1, HWH 1). The on-site note matches ticker for ticker.
  - Scale-mismatch: **22** = SUGP 5, CPHI 1, VMAR 7, SLE 1, NCT 1, IMCC 1, GCDT 2, SXTC 1, DKI 1, SBFM 1, **AMTD 1 (new this week)**. The on-site note matches.
  - 1,858 − 176 = 1,682 ✓.
- **Honest grading.**
  - All **1,698** rows carrying data reproduce (close/open − 1) − 2%, within 0.01pp.
  - 0 duplicate `pick_id`s in either file, 0 orphans, and `win` agrees with the sign on all 1,698. 0 non-finite values.
  - All 36 ungradeable rows carry a note: 14 phantom-holiday VOID, 12 no entry bar, 6 HKIT unpriceable, and 4 "only n of 6 sessions". Last week's 3 overdue rows (HWH ×2, BTLN) resolved to explicit UNGRADEABLE rows, as predicted.
- **Chips reconcile.** Graded 1,543 + Pending 105 + Void 34 = All 1,682 ✓. Wins 512 + Misses 1,031 = Graded.
- **Disclaimers.** Educational / not investment advice / not an RIA / not a broker-dealer: present on index, method and disclaimer.
- **Validity backing.**
  - (a) §9 now claims only that the downside widens with heat and that A and B run bigger than C and D. Both hold:
    - Mean MAE −24.05 / −21.78 / −15.37 / −13.68; median MAE −22.05 / −17.87 / −11.55 / −10.00. Monotone.
    - Median MFE 14.44 / 12.66 / 9.56 / 8.44; mean MFE 41.83 / 42.10 / 21.42 / 15.19. A and B ≫ C and D.
    - "Tier A still has the larger median run" ✓. B > A on mean MFE, which the sentence discloses.
    - All six tier CI pairs on mean net overlap (A [−3.5, −0.4], B [−6.2, −2.0], C [−3.7, +5.3], D [−2.9, −1.9]), so no ordering is established, as §9 says. Tiers are framed as "heat scale, not a quality grade", and nothing implies higher tier = better.
  - (b) The "unvalidated" label is present (16× in the index DOM, plus method). Gate-1 is not rendered here.
  - (c) The Messick Framework, Domain-Coverage Spec and Structural Justification all return 200 and are linked from method.html §9.

**Observations (not fails).** Publish times have drifted from 07:56 ET (10-07 → 10-15) to 08:26–08:48 ET this week, and the 10-19 run fired at 10:22. Everything that did log is well inside the cutoff. But the scheduler's lateness is now costing whole sessions again (one this week), so it's worth a look before it stacks up the way 08-27 → 09-03 did.

**Alarm.** None. Clean pass. No issue opened, no front-end changes, no deploy.

**Grading in the coming week.** 105 pending. A cohort grades the session after its 6-session window closes.
- **10-16 (21) → Mon 10-26**
- **10-20 (21) → Wed 10-28**
- **10-21 (21) → Thu 10-29**
- **10-22 (21) → Fri 10-30**
- 10-23 (21) → Mon 11-02.

## 2026-10-23 — The 11-02 family read made mechanical before the read — **🔒 frozen**

Two gaps in the 2026-11-02 read were found before it happened. (1) The batch #10 family policy (Benjamini–Hochberg across EXP02–EXP09) existed only as text, and guide.html said so publicly. (2) H-EXP02 had no automatic lock. On top of that, the weekly snapshots its bar requires had never been stored, although the 08-28 amendment says they "keep being recorded". `family_verdict.py` closes all three, and the choices are recorded in the HYPOTHESES.md implementation note of the same date: excess_1d primary, snapshots rebuilt from the append-only `graded_at` stamps, harness-identical bootstrap, q = 0.05, m = 8 with unread tests at p = 1, one look per experiment. **No outcome value was opened to write it;** only row counts and last-logged dates were checked. The script refuses to compute before 2026-11-02, and its selftest proves bootstrap parity with the harness. It runs in the daily workflow after the harness.

## 2026-10-23 — Frozen-quote rule B (HKIT) + method §9 narrowed — **✏️ corrected** (closes #8, #11, #12)

**1. HKIT was a frozen quote that the guard could not see.** From 2026-10-09 to 2026-10-20 HKIT was logged as **tier A on seven consecutive sessions** at price **2.53**, gap **exactly +4.98%**, float **726,315**: byte-identical every session. Only RVOL moved (42.41 → 31.81), because the volume average behind it kept updating. The 2026-08-29 rule keys on all four fields including RVOL, so it never matched. Raised in the 2026-10-17 audit (#12).

**Fix, `quote_integrity.py` + its browser mirror in `index.html`.** Added **rule B**: a pick is a stale-quote echo if the same ticker repeats an *earlier* session's exact `price_at_screen`, **non-zero** `gap_pct` and `float_shares`. Reasoning: gap is premarket price vs the prior close, so the same non-zero gap at the same price needs both the prior close and the premarket print to repeat to the cent, which a trading stock does not do.
- **0.00% gaps are excluded from rule B on purpose.** On an illiquid name with no premarket print the screen price *is* the prior close, and two identical flat closes are ordinary. Dropping RVOL from the key outright (one of #12's suggestions) was replayed and rejected: it would have flagged 31 rows, including ATPC 09-25/09-28, CODX 09-04/09-08, JAGX 08-04/08-05 and PW 10-21/10-22, all of which look like real flat closes.
- **Only the later rows are flagged; the first session is kept**, because it was a fresh screen when taken (HKIT 10-09 is the day RVOL spiked to 42). This also keeps losing first-days in the record: PHGE 09-11 (−29%) stays.
- **Rule A is unchanged**: the same 12 BNZI rows, byte-identical.
- **Adds 14 rows**: HKIT 07-28 and 10-12→10-20 (7), MASK 06-16 and 07-14, PHGE 09-15 and 09-16, ATPC 08-17, GLMD 09-11, HWH 09-29. **Six were already graded** (returns +2.13, −6.00, −10.77, +1.93, −3.69, −9.90); the rest were pending or ungradeable.
- **Direction, stated because it flatters us:** on the Track record's set, all-picks mean open→close net moves by about **+0.01pp** and tier A by about **+0.03pp**. Medians are unchanged to 0.1pp. Small, but in our favour, so it is disclosed rather than applied quietly.
- Applied at scan time (`is_stale_candidate`), grade time (echoes are not graded) and read time (Track record). Python and browser sets verified identical on the live log (26 = 26). Selftests cover the HKIT shape, the flat-close exemption and the holiday filter.
- Not changed: `weekly_report.py` and `hypo_eval.py` never applied read-time exclusions (stale-quote or scale). They rely on echoes going ungraded. The six already-graded rows therefore still count there. This is a pre-existing gap between the weekly report and the Track record; it is noted here and left for a separate change rather than altering registered-hypothesis inputs as a side effect of this one.

**2. Method §9 claimed more than the data supports.** It said *both* tails widen monotonically with heat, the hottest tier making the biggest run. Since 2026-10-03 the upside half has been false on the mean: one tier-B pick (JAGX 2026-09-21, 5-day MFE above +1,300%) put tier B's mean MFE above tier A's (#8, #11, #12). Downside ordering still holds on both mean and median (median MAE A −22.1 / B −18.3 / C −11.3 / D −10.0), and A and B both run far bigger than C and D (median MFE 14.3 / 12.6 vs 9.7 / 8.3). The sentence now claims exactly that, says what it used to claim, and names the stock that broke it. No number was restated by hand beyond the history.

## 2026-10-17 — Weekly verifiability audit — **⚠️ Issues found (1)**

*Snapshot: live build `12b33f8` ("data: grade 2026-10-16"). Both served CSVs match `origin/main@12b33f8` byte for byte (SHA-256 `f0d8188e…` picks, `9925e678…` outcomes). Latest cohort 10-16. The week brought data-only commits; index.html and method.html are unchanged since 10-10.*

Every number on the Track record re-derives from the CSVs, including the clustered CIs, which reproduce exactly. The one failure is the 10-03 finding, now in its third week: method.html §9 still says both tails widen monotonically, and tier B's mean MFE still beats tier A's. New this week, as a heads-up rather than a fail: HKIT's frozen quote gets past the stale-quote guard (see Observations).

- **⚠️ FAIL (carried from 10-03; #8 and #11 still open, new issue [#12](https://github.com/joshldavis/ThePickLog/issues/12)). Method §9 MFE monotonicity (check 8a / claims == data).**
  - Mean MFE A **+41.94** / B **+46.36** / C +21.99 / D +14.98. Median MFE A 14.01 / B 14.35. Both inverted.
  - Without each tier's top MFE: A +38.55 / B +32.96 / C +18.50 / D +13.86. Monotone again, so one stock is still the cause.
  - MAE is still monotone: −24.07 / −21.59 / −15.10 / −13.69.
  - **Fix (unchanged):** scope the sentence to what holds, or replace it with a live-computed line that reuses `_oneStock`. Do not hard-code a new ordering.
- **Data served.**
  - `/picks.csv` 200, 313,662 B, 1,773 rows. `/outcomes.csv` 200, 214,701 B, 1,625 rows.
  - All 22 crawled HTML pages 200. All 48 same-origin link/asset targets resolve.
  - The only "404s" are the JS concatenation prefixes `r/` and `u/`. Real receipts (`/r/p-<pick_id>`, 1,442 rendered) return 200.
- **Real data shown.** 1,612 picks logged, real log, no sample fallback.
- **No silent gaps.**
  - 85 distinct `trading_date`s, 06-09 → 10-16.
  - The only missing sessions are the seven already declared (08-27 → 09-03 outage and 09-14), both closed history.
  - 06-19 is still the only holiday cohort (VOID, excluded). No new gap, no new holiday cohort.
  - 10-07 → 10-15 cohorts published at 07:56 ET; 10-16 at 08:06–08:07 ET. All inside the 06:00 floor and 09:20 cutoff.
  - "1612 picks across 77 trading days" = 78 kept dates minus 06-19 ✓.
- **Claims == data.**
  - Logged **1,612**, graded **1,442**, win rate **33%** (32.73: 472 W / 970 M).
  - Median net **−2.8%** (−2.75), mean net **−1.9%** (−1.89) †, avg worst dip **−18.3%** (−18.30), 5-day swing −7.5% (−7.52, n 1,441).
  - † "without JAGX 2026-09-22 (+1115.7%)" reproduces (−2.66, Δ 0.78pp).
  - Tier table (n / tickers / mean / median / CI), all matching:
    - A 514 / 349 / −2.2 / −3.2 / [−3.8, −0.4]
    - B 98 / 55 / −3.9 / −4.5 / [−6.2, −1.7]
    - C 386 / 20 / −0.2† (−3.1 without JAGX) / −2.4 / [−3.7, +5.8] ns
    - D 444 / 16 / −2.5 / −2.5 / [−3.1, −2.0]
  - Ordering sentence "C > A > D > B → A > D > C > B without JAGX" ✓.
  - Win rate by tier (computed; not shown on the page): A 38.3 / B 29.6 / C 33.4 / D 26.4%.
  - Overdue note "3 picks … (A: 1, B: 2)" = HWH 09-23 (B), BTLN 09-28 (A), HWH 09-29 (B) ✓. PHGE 09-16 resolved.
- **Exclusions reproduce from scratch.**
  - Late: **128 across 7 cohorts**, same per-date counts.
  - Frozen-quote: **12 (BNZI 12)**.
  - Scale-mismatch: **21** = SUGP 5, CPHI 1, VMAR 7, SLE 1, NCT 1, IMCC 1, GCDT 2, SXTC 1, DKI 1, SBFM 1. That is **+4 this week**: SUGP 10-02, SXTC 10-08, DKI 10-08, SBFM 10-08. The on-site note matches exactly.
  - 1,773 − 161 = 1,612 ✓.
- **Honest grading.**
  - All **1,590** rows carrying data reproduce (close/open − 1) − 2% (max deviation 0.005pp).
  - 0 duplicate `pick_id`s, 0 orphans, `win` consistent on all 1,590. 0 non-finite 5-day values.
  - All 35 ungradeable rows carry a note: 14 phantom-holiday VOID, 12 no entry bar, 9 UNGRADEABLE. The 9 include **6 new HKIT rows** (10-01 → 10-08), marked on 10-15.
- **Chips reconcile.** Graded 1,442 + Pending 136 + Void 34 = All 1,612 ✓. Wins 472 + Misses 970 = Graded.
- **Disclaimers.** The text educational / not investment advice / not an RIA / not a broker-dealer is present on index, method and disclaimer.
- **Validity backing.**
  - (a) Tiers render as heat; §9 says "heat scale, not a quality grade". Nothing implies higher tier = better.
    - MAE is monotone; MFE is not (see FAIL).
    - All six tier CI pairs on mean net overlap, so no ordering is established, as the page says.
  - (b) The "unvalidated" label is present (16× in the index DOM, plus method). Gate-1 is not rendered here.
  - (c) Messick Framework, Domain-Coverage Spec and Structural Justification all return 200 and are linked from method.html §9.

**Observations (no action taken, not fails).**
- **HKIT frozen quote gets past the stale-quote guard. This is the BNZI failure again; detail in #12.**
  - HKIT is logged as **tier A** in every cohort from 10-09 to 10-16 (6 pending picks).
  - Price 2.53, gap 4.98% and float 726,315 are identical each session; only `rvol` drifts (42.41 → 31.78). That defeats the 4-field key.
  - The grader already calls HKIT unpriceable.
  - No published figure is wrong yet, because pending rows aren't averaged. Expect these to resolve to UNGRADEABLE and the Void chip to grow by ~6.
  - Fix: drop `rvol` from the frozen-quote key, or treat a repeated exact price+gap as frozen. Apply it at scan time too.
- **GCDT 10-08 graded inside the scale band.** The entry was $0.87 vs a screen price of $0.73, so last week's predicted GCDT exclusions did not happen. The scale exclusion is still catching new split names only after they grade (4 this week). A pre-log scale check would stop them being logged at all.
- **HKIT 10-08 was marked UNGRADEABLE on 10-15, one session before that cohort's window closed.** It's harmless here (no bars since 10-01), but the "6 consecutive past-due cohorts" note is slightly inaccurate for that row.
- Carried: the pre-guard 5-day partial-bar exposure, and same-ticker-twice-in-a-cohort (11 cases; none new since 10-07).

**Alarm.** GitHub issue [#12](https://github.com/joshldavis/ThePickLog/issues/12) opened; #8 and #11 stay open. No front-end changes, no deploy.

**Grading in the coming week.** 136 pending. A cohort grades the evening after its 5th session.
- Main cohorts:
  - **10-09 (23) → Mon 10-19**
  - **10-12 (23) → 10-20**
  - **10-13 (22) → 10-21**
  - **10-14 (22) → 10-22**
  - **10-15 (21) → 10-23**
- 10-16 (22) grades → Mon 10-26.
- The 3 overdue rows (HWH ×2, BTLN) should resolve to explicit UNGRADEABLE rows.
- The 6 HKIT tier-A rows, one in each cohort from 10-09 to 10-16, will likely be UNGRADEABLE.

## 2026-10-10 — Weekly verifiability audit — **⚠️ Issues found (1)**

*Snapshot: live build `cdcf364` (stamp "2026-10-10 07:57 ET"). Both served CSVs match `origin/main@cdcf364` byte for byte (SHA-256 `d1e4809a…` picks, `915152c6…` outcomes). Latest cohort 10-09.*

Every number on the Track record re-derives from the CSVs, and the 10-07 NaN correction holds (0 non-finite 5-day values). The one failure is the 10-03 finding, still unfixed: method.html §9 still says "both tails widen monotonically … the hottest tier … makes the biggest run", and tier B's mean MFE still beats tier A's.

- **⚠️ FAIL (carried from 10-03, issue #8 still open). Method §9 MFE monotonicity (check 8a / claims == data).**
  - Mean MFE A **+42.85** / B **+47.26** / C +22.18 / D +15.00. Not monotone.
  - Median MFE A 14.01 / B 14.61. Also inverted.
  - Without each tier's top MFE: A +39.09 (CPHI 07-16) / B +33.58 (JAGX 09-21) / C +18.43 / D +13.82. That is monotone again, so the cause is still one stock. But the sentence is hard-coded, and a stranger can falsify it from the CSVs today.
  - MAE is still monotone: −23.55 / −21.13 / −15.19 / −13.89.
  - The unmerged branch `site/credibility-fixes-2026-10-07` does not touch method.html, so nothing in flight fixes this.
  - **Fix (unchanged from 10-03):**
    - Either scope the sentence to what holds, e.g. "the hottest tier digs the deepest hole; the upside tail also widens toward the hot end, but one stock (JAGX 09-21, tier B) currently reorders A and B on mean".
    - Or replace it with a live-computed line on the Track record that reuses `_oneStock`.
    - Do not hard-code a new ordering.
- **Data served.**
  - `/picks.csv` 200, 294,056 B, 1,663 rows. `/outcomes.csv` 200, 200,716 B, 1,515 rows.
  - All 23 HTML pages 200. All 50 same-origin link/asset targets resolve.
  - The 4 regex hits that 404'd are JS concatenation fragments (`/r/'+…`, `/u/'+…`, `'+vurl+'`). Real receipt links (`/r/p-<pick_id>`, 1,343 rendered) return 200.
- **Real data shown.** 1,506 picks logged, real log, no sample fallback. The only "sample" strings are "out-of-sample" and "the real sample is closer to that number".
- **No silent gaps.**
  - 80 distinct `trading_date`s, 06-09 → 10-09.
  - The only missing sessions are the seven already declared (08-27 → 09-03 outage and 09-14), both closed history.
  - 06-19 is still the only holiday cohort (VOID, excluded). No new gaps and no new holiday cohort. The Saturday `data: scan 2026-10-10` commit added no 10-10 cohort.
  - All cohorts 09-24 → 10-09 published at 07:56 ET, inside the 06:00 floor and 09:20 cutoff.
  - "1506 picks across 72 trading days" = 73 dates in the kept set minus 06-19 ✓.
- **Claims == data.**
  - Logged **1,506**, graded **1,343**, win rate **33%** (32.91: 442 W / 901 M).
  - Median net **−2.7%** (−2.72), mean net **−1.9%** (−1.86) **†**, avg worst dip **−18.1%** (−18.09), 5-day swing −7.2% (−7.17, n 1,342).
  - † "−2.7% without JAGX 2026-09-22 (+1115.7%)" reproduces (Δ 0.83pp).
  - Tier table (n / tickers / mean / median):
    - A 464 / 326 / −2.2 / −3.1
    - B 96 / 55 / −3.9 / −4.5
    - C 360 / 20 / −0.1† (−3.2 without JAGX) / −2.4
    - D 423 / 16 / −2.5 / −2.6
    - All match. Only C carries a †. A is a near-miss (Δ 0.457 vs 0.5pp floor).
  - Ordering sentence "C > A > D > B → A > D > C > B without JAGX" ✓.
  - Win rate by tier (computed; the page shows no by-tier figure): A 38.6 / B 30.2 / C 33.1 / D 27.2%.
  - Overdue note "3 picks … (A: 2, B: 1)" = PHGE 09-16 (A), HWH 09-23 (B), BTLN 09-28 (A) ✓. AREN / GTBP / LRHC resolved to explicit UNGRADEABLE rows, as predicted.
- **Exclusions reproduce from scratch.**
  - Late: **128 across 7 cohorts**, same per-date counts.
  - Frozen-quote: **12 (BNZI 12)**.
  - Scale-mismatch: **17** = SUGP 4, CPHI 1, VMAR 7, SLE 1, NCT 1, IMCC 1, GCDT 2. That is **+5 this week**: SUGP 09-29 / 09-30 / 10-01 and GCDT 09-30 / 10-01. The on-site note matches exactly.
  - 1,663 − 157 = 1,506 ✓.
- **Honest grading.**
  - All **1,487** rows carrying data reproduce (close/open − 1) − 2% (max deviation 0.005pp).
  - 0 duplicate `pick_id`s, 0 orphans, `win` consistent on all 1,487.
  - All 28 ungradeable rows carry a note: 14 phantom-holiday VOID, 11 no entry bar, 3 UNGRADEABLE.
  - 0 NaN 5-day values. The 10-07 guard is working: the 09-30 and 10-01 cohorts graded the evening *after* their last session.
- **Chips reconcile.** Graded 1,343 + Pending 136 + Void 27 = All 1,506 ✓. Wins 442 + Misses 901 = Graded.
- **Disclaimers.** The text educational / not investment advice / not an RIA / not a broker-dealer is present on index, method and disclaimer.
- **Validity backing.**
  - (a) Tiers render as heat; §9 says "heat scale, not a quality grade".
    - MAE is monotone; MFE is not (see FAIL).
    - Clustered CIs on mean net: A [−3.8, −0.3], B [−6.2, −1.7], C [−3.8, +6.5], D [−3.0, −2.0]. All six pairs overlap, so no ordering is established, as the page says.
    - The page now says A, B and D separate from zero, all negative.
  - (b) The "unvalidated" label is present (15× rendered on the index, plus method). Gate-1 is not rendered here.
  - (c) Messick Framework, Domain-Coverage Spec and Structural Justification all return 200 and are linked from method.html §9.

**Observations (no action taken, not fails).**
- **The scanner is still screening split names on the old scale.** GCDT 10-08 ($0.73) and 10-09 ($0.57), and SUGP 10-02 ($0.51), are pending. GCDT's 1:6 reverse split means it trades around $3. Expect the scale-mismatch exclusion to grow to about 20 once these grade. The derived exclusion catches them, but only after grading. A pre-log check of `price_at_screen` against the prior close's scale would stop them from being logged at all.
- **Partial-bar exposure on the 5-day column, following up the 10-07 note.**
  - 1,304 of the 1,487 graded rows were 5-day-graded on the same ET date as their window's last session, all before the 10-07 guard. Almost every pre-guard row has the exposure that produced the NaNs.
  - The headline (same-day) figures are unaffected.
  - The 5-day swing (−7.2%) and MAE/MFE could carry drift like PMI 08-25.
  - Suggest a control re-grade of a random ~100 pre-guard rows to size it before deciding anything.
- **Same ticker twice in one cohort.** This has happened 11 times; the latest are JAGX 10-06, JAGX 10-07 and NCT 10-05. The pick_ids are distinct, so it is not a check failure. It does double-weight one bet, which matters for the one-stock and tier means.

**Alarm.** GitHub issue [#11](https://github.com/joshldavis/ThePickLog/issues/11) opened. It references #8, which stays open. No front-end changes, no deploy.

**Grading in the coming week.** 136 pending. Under the 10-07 guard, a cohort grades the evening *after* its 5th session.
- Main cohorts:
  - **10-02 (22) → Mon 10-12**
  - **10-05 (21) → 10-13**
  - **10-06 (21) → 10-14**
  - **10-07 (21) → 10-15**
  - **10-08 (23) → 10-16**
  - **10-09 (23) → Mon 10-19**
- Stragglers:
  - HWH 09-29 (B) and HKIT 10-01 (D) are inside the slack window and go overdue around 10-12 / 10-13.
  - PHGE 09-16, HWH 09-23 and BTLN 09-28 are already overdue and should resolve to explicit UNGRADEABLE rows.
- The 12 pending BNZI rows are frozen-quote exclusions and never grade.
## 2026-10-07 — Site copy: Experiment 02's verdict date was stale — **✏️ corrected**

**What was wrong.** The homepage card, `experiment-02.html`, `experiments.html` and `feed.xml` still said Experiment 02's verdict was due "Sep 2026" / "around September". The 2026-08-28 amendment in `HYPOTHESES.md` had already fixed a single evaluation date of **2026-11-02** (and added a ≥ 20-distinct-ticker floor); the site copy was never updated, so on 2026-10-07 the public pages showed a verdict as overdue that was not due.

**Correction.** All four places now give 2026-11-02 as the earliest verdict date (the verdict is written at the first read on or after it at which every floor is met) and say the date was fixed before looking. `experiment-02.html` explains the change in plain words and lists the ticker floor as pass condition 5, marked as a 2026-08-28 tightening. **No outcome file was opened to make this correction**, and no rule, threshold, date or data row changed — this is copy catching up with the registered record.

## 2026-10-07 — INCIDENT: 125 five-day grades written as NaN — **❌ found, corrected, guarded**

**What happened.** From the 09-29 grade run through 10-07, every pick reaching its 5th session was graded off a bar Yahoo had not finished: open/high/low present, **Close = NaN**. The grader wrote `ret_open_5dclose_net = nan` into `outcomes.csv` for **125 picks (cohorts 09-21 → 09-29)** and the same unfinished bar into `paths.csv`. Nothing checked for a non-finite number, so it went into the permanent record. `entry_open`, `same_day_close` and `ret_open_close_net` were never affected (they come from the entry bar). On 7 rows the partial bar also understated the window's extreme (6 MAE, 1 MFE).

**How it surfaced.** The 10-03 weekly report failed: `PARITY FAIL H-EX1: (715, 49, nan, nan) vs (715, 49, nan, nan)`. The self-test was right to stop — it refused to publish a NaN — but the message hid the cause, since `nan != nan`.

**What was NOT affected.** Every published same-day figure. The H-JEV1/H-JEV2 forward window (picks from 10-02) — none of its picks had been graded yet; the guard lands before the first one is. H-RISK1/2 and H-JEV use `mae_5d`; 6 of the 125 MAE values moved by 0.2–2.2pp and are corrected below.

**Correction (append-only evidence, not a silent rewrite).** `corrections/nan5d-2026-10-07.csv` lists every changed cell with old value, new value and reason; `fix_nan5d_2026_10_07.py` applies it, refusing any cell whose current value is not the expected old one, and touches no other line. New values are Yahoo's final daily bars under the grader's own formula — a stranger can reproduce each one.
- **120 rows:** 5-day return filled; final 5th-session bar replaces the unfinished one in `paths.csv`; MAE/MFE corrected on the 7 rows where the partial bar moved them.
- **4 GCDT rows:** 1:6 reverse split after grading; return computed on the consistently split-adjusted window (returns are split-invariant; stored MFE/MAE reproduce to <0.1pp). `paths.csv` bar left as captured (unadjusted units).
- **1 VRME row:** no history on re-fetch; 5-day horizon left blank (ungraded), disclosed in `note`.
- Every corrected row's `note` says so. Ledger sealed with event `correction-nan5d-2026-10-07`.

**Guard (so it can't recur).** `ignitionscan.py` grade and `grade_controls.py`: (1) never grade on the same ET date as the window's last session — that bar isn't final; the next run grades it (adds ≤1 day of lag); (2) never write a non-finite number — treat it as a transient missing fetch. `hypo_eval.py` now fails first with `DATA: n non-finite value(s) in outcomes.csv` instead of a parity riddle.

**Observation for the next weekly audit (no action taken).** A control re-grade of 40 older rows (graded 08-15 → 09-28): 5 differ by reverse splits (known split-adjustment trap), and 4 non-split rows now differ from what Yahoo serves today — e.g. **PMI 08-25: stored 5d −23.98 vs −36.24 today**; RKDA, HUIZ, PW small MAE/MFE shifts. By design the log keeps what was seen at grade time; worth checking whether those were also graded off partial bars.

## 2026-10-03 — Weekly verifiability audit — **⚠️ Issues found (1)**

*Snapshot: live build `67f7793` (stamp "2026-10-03 07:57 ET"). Both served CSVs match `origin/main@67f7793` byte for byte (SHA-256 `6eebe567…` picks, `6bd45900…` outcomes). Latest cohort 10-02.*

Every number on the Track record re-derives from the CSVs, and the JAGX one-stock † now renders where 09-26 predicted. One prose claim no longer holds: method.html §9 says "both tails widen monotonically with heat … the hottest tier … makes the biggest run". Tier B's mean MFE now exceeds tier A's.

- **⚠️ FAIL — method §9 MFE monotonicity (check 8a / claims == data).**
  - Mean MFE A **+44.53** / B **+48.95** / C +22.59 / D +15.44. That is not monotone.
  - Median MFE is also inverted, barely: A 14.18 / B 14.47.
  - Cause: JAGX 2026-09-21 (tier B) graded this week with MFE **+1,347%**. Without each tier's top MFE: A +40.44 / B +33.86 / C +18.70 / D +14.21, which is monotone again. So it is one stock, as the 09-26 entry warned. But the sentence is hard-coded prose that a stranger can falsify from the CSVs today.
  - MAE is still monotone: −23.69 / −19.97 / −15.37 / −14.03.
  - **Fix (prescribed, not applied):** do not swap in a new hard-coded claim. That is the 08-29 lesson arriving a third time. Do one of these:
    - (i) Scope the sentence to what holds robustly, e.g. "the hottest tier digs the deepest hole; the upside tail is also widest at the hot end, but one stock (JAGX 09-21, tier B) currently reorders A and B on mean", or
    - (ii) Move the tail claim into a live-computed line on the Track record, reusing `_oneStock`.
  - Either way, keep "no established ordering on forward return", which still holds.
- **Data served.** `/picks.csv` 200, 274,651 B, 1,554 rows. `/outcomes.csv` 200, 177,848 B, 1,424 rows. All 23 HTML pages 200. All 46 real same-origin link/asset targets 200. The 5 regex hits that 404'd were JS string-concatenation fragments and one web.archive.org URL, not links.
- **Real data shown.** 1,402 picks logged, no sample fallback.
- **No silent gaps.** 75 distinct `trading_date`s, 06-09 → 10-02.
  - The only missing sessions are the seven already declared: 08-27 → 09-03 outage and 09-14, both closed history.
  - 06-19 is still the only holiday cohort (VOID, excluded). No new gaps and no new holiday cohort.
  - The Saturday `data: scan 2026-10-03` commit added no 10-03 cohort.
  - All cohorts 09-17 → 10-02 published at 07:56 ET, inside the 06:00 floor and 09:20 cutoff.
- **Claims == data** (all except §9 above match):
  - Logged **1,402**, graded **1,260**, win rate **33%** (33.33: 420 W / 840 M).
  - Median net **−2.7%** (−2.71), mean net **−1.7%** (−1.67) **†**, avg worst dip **−18.1%** (−18.07), 5-day mean −6.44 (n 1,157).
  - † text "−2.6% without JAGX 2026-09-22 (+1115.7%)" reproduces: removing it moves the mean 0.89pp, against a threshold of 0.51.
  - Tier table, n / tickers / mean / median: A 426 / 307 / −2.2 / −3.4; B 87 / 52 / −2.7 / −4.0; C 346 / 20 / +0.0† (−3.2 without JAGX) / −2.4; D 401 / 16 / −2.4 / −2.4. All match.
  - Only C carries a †. A is a near-miss again: PFSA moves it 0.498pp against a 0.5pp floor.
  - Win rate by tier (computed; the page shows no by-tier win-rate figure): A 38.0 / B 33.3 / C 33.5 / D 28.2%.
  - Overdue note "4 picks … (A: 4)" = AREN 09-04, GTBP 09-08, LRHC 09-08, PHGE 09-16. ✓ CTSO resolved.
  - Tier-ordering sentence (C > A > D > B, and A > D > B > C without JAGX) is consistent with the table.
- **Exclusions reproduce from scratch.**
  - Late: **128 across 7 cohorts**, same per-date counts.
  - Frozen-quote: **12 (BNZI 12)**.
  - Scale-mismatch: **12**: VMAR 7, SUGP 1, CPHI 1, SLE 1, NCT 1, and **IMCC 1, new this week**. The on-site note already lists IMCC.
  - 1,554 − 152 = 1,402 ✓.
- **Honest grading.**
  - All **1,399** rows carrying data reproduce (close/open − 1) − 2% (max deviation 0.005pp).
  - 0 duplicate `pick_id`s, 0 orphans, `win` consistent on all 1,399.
  - All 25 ungradeable rows carry a note: 14 phantom-holiday VOID, 9 no entry bar, 2 UNGRADEABLE.
- **Chips reconcile.** Graded 1,260 + Pending 118 + Void 24 = All 1,402 ✓. Wins 420 + Misses 840 = Graded.
- **Disclaimers.** The text educational / not investment advice / not an RIA / not a broker-dealer is present on index, method and disclaimer.
- **Validity backing.**
  - (a) Tiers render as heat ("⚠ hot / ○ cool"; §9 says "heat scale, not a quality grade"). MAE is monotone; MFE is not (see FAIL). Clustered CIs on mean net all overlap: A [−3.9, −0.1], B [−5.0, −0.6], C [−3.8, +7.0], D [−3.0, −1.8]. No ordering is established, as the page says.
  - (b) The "unvalidated" label is present (15× on the rendered index, plus method). Gate-1 is not rendered here.
  - (c) All three validity docs, plus Empirical / Dossier / Generalizability, return 200 and are linked from method.html §9.

**Alarm.** GitHub issue [#8](https://github.com/joshldavis/ThePickLog/issues/8) opened. No front-end changes made, no deploy.

**Grading in the coming week.** 118 pending.
- Main cohorts: **09-28 (23) → ~10-05**, **09-29 (22) → ~10-06**, **09-30 (23) → ~10-07**, **10-01 (23) → ~10-08**, **10-02 (22) → ~10-09**.
- Stragglers:
  - HWH 09-23 (B), inside the slack window, goes overdue after ~10-05 if it is still ungraded.
  - AREN / GTBP / LRHC / PHGE are already overdue and should resolve to explicit UNGRADEABLE rows.

## 2026-09-26 — Weekly verifiability audit — **✅ All claims verify**

*Snapshot: live build `9ddb917` (stamp "2026-09-26 07:57 ET"), CSVs fetched same-origin at ~13:10 UTC. Latest cohort 09-25, latest grade 09-25 23:45Z.*

Every published figure re-derives from the two CSVs. No failures, no new gaps, no new holiday cohort. One new scale-mismatch exclusion (NCT) appeared this week, and the on-site note already names it.

- **Data served.** `/picks.csv` 200, 254,517 bytes, 1,441 rows. `/outcomes.csv` 200, 164,923 bytes, 1,318 rows. All 23 static pages 200; all 44 distinct same-origin link/asset targets across them 200 (0 broken).
- **Real data shown.** Track record renders the real log: 1,290 picks, 2026-06-09 → 2026-09-25. No sample fallback. "sample" appears twice: "out-of-sample" and a sentence about effective sample size.
- **No silent gaps.** 70 distinct `trading_date`s. The only missing weekdays are the seven already declared: the 08-27 → 09-03 outage (closed history) and 09-14 (closed 09-23). 06-19 is still the only holiday cohort, still VOID and excluded. No weekend or holiday cohort this week. The Saturday 09-26 `data: scan` commit touched no `picks.csv` (only EOD experiment signals dated 09-25 + ledger). All nine cohorts since 09-15 publish between 07:56 and 08:29 ET. Since 09-16 every cohort lands at 07:56 ET (Vercel dispatch), inside the 06:00 floor and 09:20 cutoff.
- **Claims == data.** Independent recompute matches the site exactly:
  - Picks logged **1,290**, graded **1,155**, win rate **32%** (32.38: 374 W / 781 M).
  - Median net **−2.9%** (−2.85), mean net **−2.7%** (−2.66), avg worst dip **−18.0%** (−17.99), 5-day swing **−6.4%** (−6.44).
  - "62 trading days" = 63 dates in the shown set minus 06-19. ✓
  - Tier table: n A 373 / B 83 / C 322 / D 377, tickers 274 / 51 / 20 / 16, mean −2.3 / −2.5 / −3.2 / −2.6, median −3.9 / −4.0 / −2.5 / −2.7. All match.
  - Win rate by tier (computed; the page shows no by-tier win-rate figure): A 37.5 / B 34.9 / C 32.3 / D 26.8%.
  - Overdue note "4 picks … (A: 4)" = AREN 09-04, GTBP/CTSO/LRHC 09-08. ✓
- **One-stock sensitivity (new in `8ac1e8d`).** Re-ran the rule (≥0.5pp AND ≥20% of the remaining mean, or a sign flip). No tier mean or the all-picks mean is flagged, and none carries a †. Tier A is the near-miss: PFSA 08-18 (+210%) moves it 0.57pp against a 0.578 threshold. It will likely tip into a flag as the log moves. JAGX 09-22 (C) is still pending, so its expected effect on C has not happened yet.
- **Exclusions reproduce.** All three were re-derived from scratch.
  - Late: **128 across 7 cohorts**, same per-date counts as the note.
  - Frozen-quote: **12 (BNZI 12)**.
  - Scale-mismatch: **11** (VMAR 7, SUGP 1, CPHI 1, SLE 1, **NCT 1 — new this week**). The on-site note already lists NCT.
  - Union 151; 1,441 − 151 = 1,290. ✓
- **Honest grading.** All **1,293** rows carrying data reproduce (close/open − 1) − 2% (max deviation 0.005pp). 0 duplicate `pick_id`s in either file, 0 orphan outcomes, `win` consistent with the sign of the net on all 1,293. All 25 ungradeable rows carry a note: 14 phantom-holiday VOID, 9 no entry bar, 2 UNGRADEABLE partial-session. 0 empty notes.
- **Chips reconcile.** Graded 1,155 + Pending 111 + Void 24 = All 1,290 ✓ (Wins 374 + Misses 781 = Graded).
- **Disclaimers.** Present on index and method: educational, not advice, not an RIA or broker-dealer. disclaimer.html states not investment advice and not an RIA or broker-dealer. *Observation (not a fail, unchanged since before 09-19):* on disclaimer.html the word "educational" appears only in the `<meta name="description">`. The visible body says "research project, not investment advice". If "educational" is meant to be a reader-facing claim there, add it to the body copy. **Closed 09-27:** the lead panel now reads "published for educational and informational purposes only — not investment advice."
- **Validity backing.**
  - (a) Structural: tiers render as heat ("⚠ hot / ○ cool"; method §9 says "heat scale, not a quality grade"). Both tails widen monotonically A→D: mean MAE −23.54 / −18.84 / −15.33 / −14.60, mean MFE +45.32 / +34.85 / +19.28 / +15.66. All six pairwise clustered 95% CIs on mean net overlap (A [−4.3, −0.4], B [−4.8, 0.0], C [−4.2, −2.4], D [−3.2, −1.9]). The derived ordering sentence correctly says no ranking holds. A, C and D now separate from zero, all negative.
  - (b) The "unvalidated" label is still present (15× on the index watchlist view, plus method §9). The Gate-1 verdict is not rendered here.
  - (c) Messick framework, Domain-Coverage Spec and Structural Justification all return 200 and are linked from method.html. So are Empirical-Validity-Studies, Validity-Dossier-UG15 and Generalizability-and-Consequential. All six aspects are named on method.html.

**Housekeeping (not a site defect).** The local clone is 12 commits behind `origin/main`. It also has another session's uncommitted work: this file's 09-25 H-RISK1 entry, `HYPOTHESES.md`, `experiment-01.html`, `risk_eval.py`, and untracked `calibration*` / `judge/` / `filing_lens.py`. This run only prepended this entry. It did not commit, pull or stage, so the other session's edits did not ship. Committing this file will carry the 09-25 entry with it, and that entry describes `experiment-01.html` changes that are not yet live. Ship them together or split them deliberately. No front-end changes, so nothing was deployed; no issue opened. **Follow-up 09-27:** the clone was fast-forwarded to `65a4508`; the incoming commits touched none of the dirty files. This entry and the disclaimer fix were committed on their own. The index copy of AUDIT_LOG.md was built from HEAD plus this entry only, so the 09-25 H-RISK1 entry and its sibling files stay uncommitted in the working tree for their session to ship.

**Grading in the coming week.** 111 pending.
- **09-21 (21) → ~09-28**, **09-22 (21) → ~09-29**, **09-23 (20) → ~09-30**, **09-24 (22) → ~10-01**, **09-25 (22) → ~10-02**.
- Stragglers: PHGE 09-16 (A, one session inside the slack window) should clear or go overdue by ~09-29. AREN 09-04 and GTBP / CTSO / LRHC 09-08 are already overdue and will most likely resolve with an explicit UNGRADEABLE note.
- Watch **JAGX 09-22 (C)**: the ~12× open→close day `8ac1e8d` was built for. Its grade should trigger the one-stock † on tier C and possibly on the all-picks mean. Next week's audit should confirm the flag renders.

## 2026-09-25 — H-RISK1 printed a pass its own page ruled out; code now enforces the stated rule

**Finding.** `reports/risk-eval-LATEST.md` (09-23) printed **"v0.3-yf verdict: PASSES all H-RISK1 criteria"** four lines below *"score -> 5-day return (must stay ns): rho=−0.199 CI[−0.331,−0.060] n=245 tickers=203 **SIG**"*. The registration (HYPOTHESES.md batch #6) says a score that predicts magnitude *and* direction "fails this hypothesis as stated". The report labelled both signed-return horizons *must stay ns*. `risk_eval.py` enforced only the same-day one. The pass was never published on the site; `grep H-RISK1 *.html` returns nothing. It lived only in the report.

**Fix (tightening only).** `h_risk1_verdict()` now requires both horizons to be non-significant, treats a missing horizon as a failure, and prints the reason a cohort is not established. The selftest covers the 09-23 case. The amendment is appended to HYPOTHESES.md, with a pointer under the original pass bar: 0 lines deleted. Re-run on a copy of the tree: v0.3 → *not yet established — score -> 5-day return is significant (rho −0.199)*. v0.2 → unchanged, *not yet established* on the |MAE| half. `risk_snapshots.csv`: 0 rows appended, schema unchanged.

**Why this is not the post-hoc move the 09-23 entry refused.** That entry refused to re-tune an exclusion after seeing its effect. Here the rule was already written and displayed, and the code under-enforced it. Matching the page to the code would have been the loosening. Matching the code to the page cannot make any pass easier.

**Site.** `experiment-01.html` §"What we found instead": "carrying essentially no information about which way" is now scoped to the original universe. The 48%/20% figures are dated to the discovery. A *Forward update* paragraph gives the forward figures: 45% vs 27% realised on 326 v0.2 picks, H-RISK2 Brier not beating no-skill, and the v0.3 5-day direction result. It admits the report printed a pass until today.

## 2026-09-23 — Both 09-19 observations closed; the seal stays as designed

Both observations from the 09-19 audit are shipped, and one of them closed the opposite way from what the audit prescribed.

**Observation 1 — the frozen-quote note now states its rule.** The audit found that re-deriving the seal from the note's own description ("repeated price / gap / RVOL / float tuples") gives 22 rows, not the published 12, because the implementation compares only across trading *sessions* and the note never said so. The note now states the rule in full, names the five 06-22 rows it deliberately leaves alone, and says why. That closes the reproducibility gap: a stranger following the page now gets 12.

**The audit's prescribed fix — seal the five 06-22 rows — was wrong, and is not shipped.** `quote_integrity.py` addressed exactly these rows when the seal was written on 08-29: *"The session filter is what keeps it off the 06-19 pairs' innocent twins… only the real 06-22 row survives into the comparison and is correctly left alone."* On re-reading, that reasoning holds and the audit's did not. BNZI was sealed on a tuple that repeated across twelve real sessions with a 0.00% gap — a dead feed. The five 06-22 rows share a tuple with a *market-closed* day, which is what any illiquid microcap looks like on a Monday when nothing has printed between Thursday's last trade and a 07:00 scan. One repeat against a holiday is thin evidence, and the rule is documented as under-flagging on thin evidence. The audit also framed the direction (all five are losses; sealing helps us) as a reason it was safe to change — but PRINCIPLES.md does not carve out an exception for rule changes that run against our interest. A pre-registered exclusion re-tuned after seeing what it does to the figures is post-hoc either way. ⭐ **The auditor's job is to check that the page says what the code does, not to re-litigate the code's judgment calls from a one-line summary of them.** No published figure moves; stale count stays 12.

**Observation 2 — "fired hours late" is fixed.** Now "fired late — by minutes on some of these days, by hours on others", which is true of all seven sessions in `skipped_sessions.csv` including 09-14 (+11 min).

**Verification.** The two edited template literals were extracted from `index.html` by line and evaluated in Node with a stub `tr`; both render and both new phrases are present. `git diff --stat` before staging: `index.html | 4 ++--`, nothing inherited from another session.

**The 09-14 skipped session — explained, and already fixed by the time it was flagged.** The Actions history for 09-14 shows twelve runs, every one `Scheduled`: the GitHub cron ladder was the only trigger that day, and its first rung (`0 07 UTC`) arrived at **13:40Z — 6h40m of drift against a ladder that tolerates ~6h20m**. The 09-12 cron-drift note predicted this failure in those exact terms ("luck-adjacent") and named the remedy: the Vercel Cron → `workflow_dispatch` trigger, which was inert for want of two env vars. The timeline in the Actions log settles when that changed: 09-11, 09-14 and 09-15 have only `Scheduled` runs (first rungs at 12:02Z, 13:40Z, 12:28Z — inside, missed, inside); from **09-16** the first run of every session is **"Manually run by joshldavis" at 11:56Z (07:56 ET)** — Vercel's cron calling GitHub with the fine-grained PAT — and `/api/cron-scan` now answers 401 rather than the old 500 `missing: [GITHUB_DISPATCH_TOKEN, CRON_SECRET]`. The GitHub rungs behind it have been landing 4–5.5h late all week; without the Vercel dispatch, 09-22 would have been logged at 08:22 ET by the one rung that squeaked in, and any morning with 09-14's drift would be lost. So 09-14 was the last session exposed to the ladder alone, and no session since has depended on it. Two residual checks, both clear: `SCAN_FLOOR` is inclusive (`now < floor` refuses), so a Vercel fire at exactly 11:00Z in winter (06:00 EST) still logs; and 11:56Z sits at 07:56 EDT / 06:56 EST, inside the window under both clocks. Vercel's own invocation logs are not retrievable on this plan (`ExceedsBillingLimitError`), so the evidence is the GitHub event type, which is sufficient.

## 2026-09-19 — Weekly verifiability audit — **✅ All claims verify**

*Snapshot: audited against the log as served at 13:10 UTC on 2026-09-19, whose latest cohort is 09-18. The 09-19 scan and the 09-18 grades (`199121c`, `3f88845`) landed in the repo while this run was in progress and are not in the figures below; this entry was rebased onto them.*

Every published figure re-derives from the two CSVs, and the chip reconciliation added on 09-15 holds. No failures; two observations, neither of which moves a number. **One new skipped session (2026-09-14) — the gate refused it, the ledger recorded it, and the page names it. That is the system working, but it is the same scheduler-lateness failure mode as the 08-27 → 09-03 outage, recurring after ten clean sessions.**

- **Data served.** `/picks.csv` 200, 235,620 bytes, 1,335 rows. `/outcomes.csv` 200, 154,760 bytes, 1,236 rows. Every static page 200, and every *rendered* anchor on the homepage resolves — 1,097 hrefs, including the 1,074 `/r/p-<pick_id>` receipt routes, all 200. (Checking rendered anchors rather than `href="..."` in the source matters: the source-level scan surfaces five template-literal fragments like `${co}` that are not links at all.)
- **Real data shown.** Track record renders 1,185 real rows through **2026-09-18**. No sample fallback — the only occurrence of "sample" on the page is "out-of-sample" in the pricing block.
- **No silent gaps.** 65 distinct `trading_date`s, 06-09 → 09-18, 64 of them sessions. Seven weekdays are missing and **all seven are declared on the page and in `skipped_sessions.csv` with a timestamp and reason** — the six known outage sessions (08-27, 08-28, 08-31, 09-01, 09-02, 09-03) plus the new **09-14**. The 06-19 Juneteenth cohort remains the sole holiday cohort, still `VOID` and still excluded from every figure; 07-03 and 09-07 are correctly absent. Recent cohorts publish at **07:17–08:29 ET** — above the 06:00 `SCAN_FLOOR`, clear of the 09:20 cutoff. 09-15 at 08:29 is the latest of the ten and still 51 minutes inside it.
- **Claims == data.** Recomputed independently; every displayed figure matches to the precision shown. Picks logged **1,185**, graded **1,074**, win rate **33%** (33.05 — 355 W / 719 M), median net **−2.7%** (−2.70), mean net **−2.4%** (−2.38), avg worst dip **−17.8%** (−17.84). Chips reconcile exactly: **1,074 + 87 + 24 = 1,185**. Tier row counts A 330 / B 79 / C 306 / D 359 = 1,074. The overdue-pick note — "1 pick is more than three sessions past the grading window (A: 1)" — reproduces from its own `>5 + AWAIT_SLACK` rule: the 09-04 A-tier row, ten sessions on.
- **Exclusions reproduce.** All three re-derived from scratch: **128 late picks across 7 cohorts**, per-date counts identical to the on-site note (06-15 13, 07-06 16, 07-07 16, 07-09 21, 07-13 21, 07-27 22, 08-03 19); **12 frozen-quote (BNZI)**; **10 scale-mismatch** with the same ticker tally (VMAR 7, SUGP 1, CPHI 1, SLE 1). Union 150; 1,335 − 150 = 1,185. See observation 1 — the frozen-quote *count* is right, but the published *description* of the rule does not reproduce it.
- **Honest grading.** All **1,211** rows carrying data reproduce open→close minus the 2% haircut to within 0.06pp (0 exceptions). Zero duplicate `pick_id`s in either file, zero outcomes without a parent pick, `win` consistent with the sign of the net on all 1,211. The 25 ungradeable rows all carry an explicit note — 14 `VOID: phantom scan — NYSE closed`, 9 `no entry bar`, 2 `UNGRADEABLE: only N of 6 sessions ever printed`. Zero empty notes.
- **Disclaimers.** Educational / not advice / not a registered investment adviser or broker-dealer present on **all three** of index, method and disclaimer. (index carries it at line 790, "broker-dealer or registered investment adviser" — the 09-15 method.html fix is still in place.)

**Six-aspect validity check — all honest.** All six Messick aspects are stated on method.html §9; the three validity docs return 200 and are linked from it (plus two more: `-Empirical-Validity-Studies-` and `-Validity-Dossier-UG15-`). The model carries the **unvalidated** label — 15 rendered instances on index, now generated from a single `cvconf` template rather than hardcoded, plus method.html §9. Gate-1's external-validity verdict is not rendered here; it belongs to `thepicklog-gate1-external-validity-verdict`.

**Structural — re-checked from the CSVs, not from memory.** Tiers render as intensity ("heat scale, not a quality grade"; "the hottest tiers show the deepest drawdowns"), and §9 still quotes no tier return figures. Its two standing assertions both verify: **both tails widen monotonically A→D** — mean MAE **−22.97 / −19.31 / −15.55 / −14.76**, mean MFE **+41.20 / +35.88 / +19.65 / +15.88** — and **all six pairwise 95% CIs on mean net overlap** (A −1.56, B −2.42, C −3.12, D −2.48), so no ordering is established. A is again best of the four on mean net this week; that is exactly why §9 asserts no ordering instead of naming one.

**Observation 1 — the frozen-quote exclusion is correct but not reproducible from what the page says it does.** The on-site note invites the reader to re-derive the set from repeated `price_at_screen` / `gap_pct` / `rvol` / `float_shares` tuples. Do that literally and you get **22 rows, not 12**. The implementation additionally drops non-session dates (`_isSession`) *before* grouping, and the note never says so. The 10 extra rows are five tickers screened twice — **BJDX, CUPR, GCDT, IOTR, PW, each on 06-19 and again on 06-22, byte-identical quote both times** (e.g. CUPR $4.37 / gap −16.92% on both). Because one twin sits on Juneteenth, each group drops to a single session and the guard sees nothing. So the five **06-22** rows — screened on a quote that had not moved since before a market holiday, which is precisely the defect the seal exists to catch — remain in every published figure. Impact is sub-rounding and runs *against* us: all five are losses, and removing them would move mean net −2.38 → −2.36, median −2.70 → −2.69, win rate 33.05% → 33.21%. Nothing published is wrong. What is wrong is that a stranger following the site's own instructions gets a different answer than the site does. **Fix:** state the session filter in the note (one clause: "…on any two *sessions*; rows dated to a market holiday are void already and are not grouped"), and decide explicitly whether a live-session row whose twin is a void holiday row should be sealed — the honest answer is probably yes, since the evidence of a frozen feed is the same evidence.

**Observation 2 — "Our scheduler fired hours late" is false for one of the seven sessions it covers.** The missing-sessions sentence generalises across all seven, and for six of them it is accurate (08-27 was +439 minutes). But **09-14's scan started 09:40:51 EDT — 20 minutes past the 09:20 cutoff, +11 minutes relative to the open**, per the `detail` column of the very file the sentence points the reader at. This is the "55 trading days" defect again in miniature: a falsifiable sentence sitting inside the invitation to check our arithmetic. **Fix:** drop "hours" ("Our scheduler fired late, so the pre-open gate refused to log anything"), or better, derive the lateness per session from `skipped_sessions.csv` the way the counts already are.

**Verification.** Site logic was not retyped — `staleQuoteIds` and `scaleMismatchIds` were **extracted from the served `index.html` and executed against the live CSVs**, so the exclusion sets were reproduced by the code that actually ships; the from-scratch re-derivations were run separately and the 22-vs-12 divergence above is the difference between the two. No front-end changes were made this run, so nothing was deployed. Repo clean at `e104219` before and after; `gh` is installed and authed as `joshldavis` (no issue opened — no check failed).

**Grading in the coming week.** 87 picks pending. **09-15 (21) grades ~09-22, 09-16 (20) ~09-23, 09-17 (19) ~09-24, 09-18 (21) ~09-25**, each once its five-session window closes. Six older stragglers remain — 09-04 (1), 09-08 (3), 09-11 (2); the 09-11 pair should clear this week, and the 09-04 and 09-08 rows are past the window and will most likely resolve as halts or delistings with an explicit `UNGRADEABLE` note rather than a return.

## 2026-09-15 — All four 09-12 observations closed

The 09-12 audit found no failures and four observations. All four are now shipped (`0b5f459`, `55bb5ce`). None of them moved a published figure — they were about what the page *fails to say*, which is the class of defect this log exists to catch.

**1. The Track record chips did not sum.** Graded 1013 + Pending 88 = 1101 against All 1125. The missing 24 are rows that can never grade — the 06-19 phantom-holiday cohort, plus halts and delistings that never printed an entry bar. They already rendered `VOID` under All, so nothing was hidden, but a stranger reconciling the chip counts came up 24 short and had no control that would show them. There is now a **Void (24)** chip, and Graded + Pending + Void = All exactly. ⭐ **A breakdown that does not add up to its own total is a verifiability defect even when every individual number is right** — the reader cannot tell the difference between "accounted for elsewhere" and "quietly dropped", and on this site that distinction is the entire product.

**2. "55 trading days" counted a day the market was shut.** One of the 55 dates, 2026-06-19, is Juneteenth; the scanner ran before that guard existed. The note now counts **sessions (54)** and states outright that the extra date is a holiday whose rows are void. Small, but it was a false claim of exactly the kind the audit exists to find, sitting in the sentence that invites the reader to check our arithmetic.

**3. method.html never stated our regulatory status.** It carried "educational / not investment advice" but not "not a registered investment adviser or broker-dealer" — index and disclaimer both do, and `git log -S` confirms method never has. Someone arriving on method.html from search saw a methodology page with no statement of what we are. Now added.

**4. `/terms` returned 404.** `privacy` and `disclaimer` had extensionless rewrites and nothing else did, so the URL the counsel brief refers to did not resolve. Added rewrites for `terms`, `method`, `trust` and `scorecard`; a concurrent session then added `guide` and `about`. All now 200.

**Verification.** Playwright is not installed in this session's container — the 09-12 note that it is was specific to that sandbox and should not be trusted again. Instead the edited `counts` and `_pfMatch` blocks were **extracted from `index.html` itself** and executed in Node against the live CSVs, which is stronger than retyping the logic: it tests what ships. Result before deploy: 1013 + 88 + 24 = 1125, every filter returning its expected row count, 55 distinct dates resolving to 54 sessions with `2026-06-19` the sole non-session. Confirmed again on the live site after deploy.

**The 09-12 footer incident nearly repeated, and the pre-commit check caught it.** `git add index.html method.html` swept in footer links to `scorecard.html` and `terms.html` that a concurrent session had left uncommitted — the identical mechanism that shipped two live 404s on 09-12. This time `git diff --cached` was read before committing, the links were found, **and they were shipped deliberately**: both targets are committed and live, and these two pages were the only ones still missing the links after `3d15864` (they are precisely the two reverted in `a2e569a`). The commit message names them as inherited rather than letting them ride silently. `guide.html`, which the same session was actively editing, was left untouched and that session shipped it itself in `caf59d1`.

⭐ **The rule that saved it is the cheap one: read `git diff --cached`, every time, before every commit.** The expensive rule — never let another session's edits into your commit — turned out to be the wrong rule anyway. The right one is: *know* what is in your commit, then decide. On 09-12 the same edits were wrong because their targets did not exist; today they were right for the same reason inverted.

**Housekeeping:** the clone moved to `stock screener/thepicklog-LIVE/` on 09-14 (symlink left at the old archive path, which does not resolve inside the Linux container — use the real path). The git remote was repointed to the repo's canonical `joshldavis/ThePickLog` casing, so pushes no longer emit a "repository moved" redirect. Note for future runs: `git` through `osascript` fails whenever it writes to stderr, including that redirect notice — redirect to a log file and `cat` it.

## 2026-09-12 — Weekly verifiability audit — **✅ All claims verify**

Every published figure re-derives from the two CSVs, and **the scan is producing sessions again** — five consecutive clean cohorts since the 08-27 → 09-03 outage, all logged inside the window. No issues; four observations, none of which touches a number.

**The headline: the scheduler and guard fixes hold.** `picks.csv` now runs to **2026-09-11**. The five post-recovery cohorts — 09-04 (22), 09-08 (22), 09-09 (21), 09-10 (21), 09-11 (21) — published at **07:59, 07:59, 08:10, 08:04 and 08:02 ET**: above the 06:00 ET `SCAN_FLOOR`, and 70+ minutes clear of the 09:20 cutoff. 09-07 (Labor Day) is correctly absent. That is the green scan the 09-03 entry was waiting on, and it closes both failure modes: the delayed dispatcher and the `_tuple` crash that was destroying cohorts.

- **Data served.** `/picks.csv` 200, 221,135 bytes, 1,254 rows. `/outcomes.csv` 200, 1,135 rows. All 19 HTML pages 200.
- **Real data shown.** Track record renders 1,104 real rows through 09-11. No sample fallback.
- **No silent gaps.** 61 distinct `trading_date`s, 06-09 → 09-11. The six missing sessions (08-27, 08-28, 08-31, 09-01, 09-02, 09-03) are the **known, loudly-failed, unfillable** outage — not silent, and now closed. One cohort sits on a market holiday (**06-19 Juneteenth, 14 picks**); it is voided, rendered `VOID`, excluded from every statistic, and the `_NYSE_HOLIDAYS` guard prevents recurrence — 07-03 and 09-07 are both correctly absent.
- **Claims == data.** Recomputed independently from the CSVs; every displayed figure matches to the precision shown. Picks logged **1,104**, graded **973**, win rate **33%** (321 W / 652 M), median net **−2.7%** (−2.68), mean net **−2.3%** (−2.30), avg worst dip **−17.6%** (−17.56). Tier row counts **A 291 / B 69 / C 289 / D 324** = 973. Filter chips reconcile exactly: 321 + 652 + 107 pending + 24 `VOID` = 1,104.
- **Exclusions reproduce byte-for-byte.** Re-derived all three rules from scratch: **128 late picks across 7 cohorts** with per-date counts identical to the on-site note (06-15 13, 07-06 16, 07-07 16, 07-09 21, 07-13 21, 07-27 22, 08-03 19); **12 stale-quote (BNZI)**; **10 scale-mismatch** — the same ten rows and the same ticker tally the site publishes (VMAR 7, SUGP 1, CPHI 1, SLE 1). Union 150; 1,254 − 150 = 1,104.
- **Honest grading.** All **1,110** rows carrying data reproduce open→close minus the 2% haircut to within rounding (0 exceptions). Zero duplicate `pick_id`s in either file, zero outcomes without a parent pick, `win` flag consistent on all 1,110. The 24 ungradeable rows carry explicit notes (`no entry bar`, `UNGRADEABLE: only N of 6 sessions ever printed — halted or delisted`) — the grader records its own failures rather than dropping them, which is the 08-09 survivorship fix still doing its job.
- **Disclaimers.** Educational / not advice / not a broker-dealer all present on index and disclaimer. method.html carries "Educational / informational only — not investment advice" plus the disclaimer link (see observation 2).

**Six-aspect validity check — all honest.**

- **Content, substantive, generalizability, external, consequential** — all six aspects are stated on method.html §9 and the three validity docs return 200 and are linked from it: `-Validity-Framework-Messick-`, `-Domain-Coverage-Spec-`, `-Structural-Justification-`. The model carries the **unvalidated** label (index ×14, method ×2), with Gate-1 still published as FAIL.
- **Structural — the tier claim is now un-driftable, and I re-checked the two facts §9 does assert.** Tiers render as a heat scale on both surfaces (`A ⚠ hot`, `C ○ cool`; §9: "a heat scale, not a quality grade"). §9 quotes **no** tier return figures and points at the live table. Its two standing assertions verify from the CSVs: both tails widen monotonically A→D — mean MAE **−23.11 / −19.16 / −15.32 / −14.22**, mean MFE **+43.33 / +36.79 / +19.92 / +16.05** — and **all six pairwise 95% CIs on mean net overlap**, so "no established ordering" holds. A is now *best* of the four on mean net (−1.43 vs B −1.88, C −3.12, D −2.44), which confirms the retired "top tier has the worst mean net" claim would indeed read false today. Removing it rather than refreshing it was the right call; this is the first week in five that the claim did not need correcting.

**Observations — no action forced, none affects a published number.**

1. **No `VOID` chip in the Track record filter row.** The chips read Graded 973 + Pending 107 = 1,080 against All 1,104; the 24 voided rows are reachable only by clicking All and reading the state column. The data is fully accounted for and the state is rendered honestly — this is a one-line addition (`VOID (24)`), not a defect.
2. **method.html has no broker-dealer / not-an-RIA line** and never has (`git log -S` on that file returns nothing). It carries the educational and not-advice language and links to the full disclaimer. Worth one sentence for the reader who lands there from search.
3. **`/terms` still 404s.** `terms.html` and `scorecard.html` are built but uncommitted, so the 404 stands — the counsel-brief item is unchanged. The working tree still holds **17 modified + 2 untracked** HTML files from the 09-12 build session; nothing was staged this run but `AUDIT_LOG.md`, verified via `git diff --cached`.
4. **`perfNote` says "1,104 picks across 54 trading days".** 53 of those 54 dates are sessions; 06-19 is the voided holiday. Cosmetic.

**Live deployment matches the repo:** build stamp `2026-09-12 02:23 ET · efb666d`, equal to HEAD. Footer 404 regression fully clean — all 19 pages checked, none links to `terms.html` or `scorecard.html`.

**Grading in the coming week:** 09-04 (22 picks) → **09-14**; 09-08 (22) → **09-15**; 09-09 (21) → **09-16**; 09-10 (21) → **09-17**; 09-11 (21) → **09-18**. All 107 pending rows should clear by 09-18, taking the graded count to ~1,080. The 12 BNZI stale-quote rows and the 24 `VOID` rows will never grade and are excluded by design.

## 2026-09-12 (addendum) — Two footer links shipped pointing at 404s

**Self-inflicted, live for about four hours, now fixed.** Commit `af791b8` above staged `index.html`
and `method.html` for its own edits. Both files also carried *uncommitted* footer edits from a
separate, concurrent session — links to `scorecard.html` and `terms.html`, two pages that were
deliberately built-but-not-committed. `git add <file>` takes the whole file, so those links shipped
while their targets did not. The live homepage and method page pointed at two 404s until `a2e569a`
removed the links.

Nothing about the record, the exclusions or any published figure is affected; this was navigation
markup only. It is logged because the standing rule on this project is that the apparatus gets
audited in public too, including when the apparatus is us.

**Two checks failed together, and either alone would have caught it.** The pre-commit `git status`
was run through the container's mount, where it reported a **clean tree against 19 dirty files** —
so the concurrent writer was invisible. And the commit staged whole files rather than reviewing
`git diff --cached`.

⭐ **`git add <file>` is not a scoped action: it commits every edit in that file, including ones you
did not make.** ⭐ **A link is shippable only in the same commit as its target.**

## 2026-09-12 — Split contamination sealed; the tier claim stops being restated

Closes both open findings from the 09-04 and 09-05 audits, and the last item from the 08-29 audit.

**1. Scale-reconciliation exclusion (09-05 Issue 1).** `quote_integrity.scale_mismatch_ids(picks, outcomes)` flags any pick whose `entry_open ÷ price_at_screen` falls outside **[0.5, 2.0]**. On the live log it selects **exactly the ten rows the audit named** — the seven VMAR sessions at 9.19–10.53×, plus `SUGP 06-16` (2.73×), `CPHI 07-22` (0.40×) and `SLE 08-18` (2.30×). Derived from two public columns, so a stranger reproduces the identical set; nothing is deleted.

**The JS mirror in `index.html` was verified byte-identical to the Python on the live log** (both 10, same `pick_id`s) — the standing requirement whenever an exclusion exists on both surfaces.

**Applied at READ time, never at grade time, and that ordering is forced:** the rule needs `entry_open`, which only exists once a pick is graded. The grader cannot consult it without a circular dependency. Grade everything; exclude when reporting.

**Stated in the direction it actually runs:** removing these rows moves the record very slightly **against** us. The returns on them were always sound — entry and exit come from the same post-split series and reconcile to the 2% haircut like every other row. What was damaged is **selection**: `gap_pct` was measured against a prior close on a dead scale, and gap is the dominant score input, so the tier on those rows describes a stock that did not trade.

**2. Scan-time detector (09-05 Issue 1, prescription 2) — shipped as a WARNING, not a filter, and the prescription is respectfully narrowed.** `is_corporate_action()` reports when a name's float re-scales while its price stays essentially flat: a real corporate action big enough to move float by >2× necessarily moves price too, so a flat price beside a re-scaled float means the two feeds are not describing the same instant. VMAR 08-26 is detected (`float moved 0.100x … price barely moved (1.014x)`); VMAR 08-17 is not.

**It does not drop the candidate, because the data says it must not.** The prescription was to *refuse* such a candidate. Replaying the rule over the whole live log before shipping it showed it would have removed **11 picks** (16 under a `float × price` variant) against exactly **one** genuine defect — NCT 3.49×, BJDX 3.36×, JAGX 8.57× and the rest are simply names whose *reported* float was revised between sessions, because `float_shares` is approximated from shares outstanding and is a noisy series. **Dropping those would be a selection distortion: the same harm class as the contamination it was meant to catch, and the same mistake the frozen-quote guard made on 09-03 when it destroyed a valid cohort.** The precise instrument is the read-time exclusion above, which reconciles against a genuinely independent observation (`entry_open`) and selects the ten contaminated rows with no false positives. The detector's job is to make the condition visible in the run log on the morning it happens instead of a week later in an audit — it now emits ~12 notes across the entire log and removes nothing.

⭐ **Generalisable lesson: replay a proposed filter over the existing record before you let it remove anything.** The measurement takes minutes and is the difference between a guard and a leak. Both defects this month came from filters that were never replayed.

**3. method.html §9 (09-04 Issue 1 / 09-05 Issue 2 / 08-29 Issue 3 — the fifth appearance).** The claim *"the top tier historically has the worst mean net and the deepest drawdowns"* was half true: drawdowns are monotone A→D and so is upside excursion; "worst mean net" became false when A rose to **best** of the four.

**Fixed by removing the invertible claim, not by refreshing it.** The standing rule is that prose asserting a statistical fact must be computed from the data *under it* — but on method.html there is no table under it; the table lives on the Track record. So the correct application here is not to duplicate the grading pipeline onto a second page (two implementations of grading is precisely how surfaces drift) but to stop restating a number that has a live home. §9 now states the structural finding in terms that cannot inflect — both tails widen monotonically with heat, forward return has no established ordering because the intervals overlap — explicitly says it quotes no tier return figures and points at the live table, **and discloses the old claim and why it drifted.**

⭐ **Generalisable lesson: a statistic restated on a page that cannot contradict it will always eventually drift.** The remedy is either to compute it from a table on the same page, or not to restate it at all. Refreshing the number just resets the clock — this claim had already been corrected once, on 08-29, and came back.

**4. Concurrency groups** added to `paper_trader.yml` and `quotes.yml`, completing the set started on 09-02. `watchdog.yml` and `report.yml` are deliberately left without: a single daily/weekly cron cannot race itself.

**Left open deliberately:** the Python analysis surfaces (`weekly_report.py`, `hypo_eval.py`, `risk_eval.py`, `exit_sim.py`, `bayes_h_ex1.py`) apply only the late-cohort exclusion via `split_timely`, not the frozen-quote or scale exclusions, so they can disagree with the site. **That gap pre-dates this work** — it arrived with the frozen-quote seal on 08-29 — and closing it means one shared exclusion pipeline rather than five call sites, which is a change worth making deliberately rather than inside a fix for something else.


## 2026-09-05 — Weekly verifiability audit — **⚠️ Issues found (2)**

Every arithmetic check passes — all 983 graded rows reproduce the 2% haircut exactly, no duplicates, no silent gaps, no sample fallback. Both issues are about **inputs and prose, not arithmetic**. The new one is the more serious: a reverse split walked through the screener undetected for seven sessions, and the track record currently displays a pre-split screen price next to a post-split return. The second is last week's Issue 1, still unfixed.

**Issue 1 — a 1:10 reverse split contaminated seven graded picks, and the frozen-quote guard cannot see it.** `VMAR` reverse-split roughly 1:10 around 2026-08-18. The market moved to the new scale immediately; the scanner's quote feed did not. For **seven consecutive graded sessions — 08-18, 08-19, 08-20, 08-21, 08-24, 08-25, 08-26** — `price_at_screen` sat at $0.67–$0.72 while the stock's actual regular-session open was $6.48–$7.56.

**The float column dates the split precisely, and proves the two feeds disagreed with each other:**

| session | price_at_screen | entry_open | ratio | float_shares | tier |
|---|---|---|---|---|---|
| 08-17 | $0.665 | $0.66 | 0.99 | 2,270,087 | D |
| **08-18** | **$0.714** | **$7.20** | **10.08** | 2,270,087 | C |
| 08-19 | $0.703 | $7.095 | 10.09 | 2,270,087 | D |
| 08-20 | $0.668 | $6.48 | 9.70 | 2,270,087 | C |
| 08-21 | $0.7035 | $7.00 | 9.95 | 2,270,087 | C |
| 08-24 | $0.671 | $6.70 | 9.99 | 2,270,087 | C |
| 08-25 | $0.7082 | $6.51 | 9.19 | 2,270,087 | C |
| **08-26** | **$0.7182** | **$7.56** | **10.53** | **227,009** | C |
| 09-04 | $8.56 | *(ungraded)* | — | 227,006 | D |

The float divides by ten on **08-26** while the price does not, so that row screened a **227K float against a $0.72 price at the same instant** — two mutually contradictory scales inside one record, and precisely the combination the score rewards most. By 09-04 both fields agree again ($8.56 / 227,006): the feed self-healed, which is why nothing downstream ever complained.

**What is and isn't damaged.** The *returns* are sound — `entry_open` and `same_day_close` come from the same post-split series, and all seven reconcile to `(close/open − 1) × 100 − 2` within 0.005pp like every other row. What is damaged is **selection**: `gap_pct` for these sessions (7.37%, −1.54%, −4.98%, 5.31%, −4.62%, 5.54%, 1.41%) was computed against a stale prior close, and gap is the *dominant* score input on the corrected structural finding. So the score and tier on these seven rows do not describe the stock that actually traded. They are not evidence about the screen — the same standing as BNZI's twelve.

**Excluding them moves no published number, and moves the record *against* us** — state it that way, as with the late cohorts:

| | n | win | mean net | median net | avg MAE |
|---|---|---|---|---|---|
| as published | 983 | 33.06% | −2.37% | −2.69% | −17.65% |
| excl. 7 split rows | 976 | 32.89% | **−2.41%** | −2.69% | −17.67% |
| excl. all 10 rows >2× | 973 | 32.99% | −2.30% | −2.68% | −17.56% |

Every displayed figure survives at published precision (33%, −2.7%, −2.4%, −17.7%). Tier C is the only visible move: n 296 → 290, mean −3.14% → −3.30%. **Do not report this as a defect that flattered the record.**

**But one row is wrong on the page right now.** The track record renders VMAR 08-26 as `SCREEN PX $0.72 · WATCH $0.86 · NET +21.0% · WIN`. The watch level is a +20% target on a price that no longer existed, and the +21.0% was earned from a $7.56 open. A stranger reading that row cannot reconcile its own columns — which is the North Star test failing in the most visible place on the site.

**Three more rows fail the same test** and want the same treatment: `SUGP 2026-06-16` (2.73×), `CPHI 2026-07-22` (0.40×), `SLE 2026-08-18` (2.30×) — single sessions, same class of corporate action.

Prescribed fix, in order:

1. **Add a derived scale-reconciliation exclusion**, exactly like the late-cohort and frozen-quote seals: flag any pick whose `entry_open / price_at_screen` falls outside `[0.5, 2.0]`. Both inputs are already public, so a stranger recomputes the identical set and nothing is deleted. The threshold is not delicate — the whole log runs **p1 = 0.84 to p99 = 1.78**, and only **10 of 983 rows** exceed 2×, of which the 7 VMAR rows sit at 9.19–10.53×.
2. **Catch it at scan time, not grade time:** refuse a candidate whose `float_shares` moves by a factor >2 from the prior session without a matching inverse move in price. That is the corporate-action signature, and it was sitting in our own CSV.
3. **Until (1) ships, the table must not print a pre-split screen price and watch level beside a post-split return.**

⭐ **Generalisable lesson: the frozen-quote guard tests whether a quote *changed*; it cannot test whether the quote is on the *right scale*.** A stale scale moves every session and passes every staleness test ever written — VMAR's price ticked $0.714 → $0.703 → $0.668 → $0.7035 like a living stock. The only thing that catches it is **reconciling the screen-time observation against an independent later observation of the same quantity**, and `entry_open` had been sitting in `outcomes.csv` the whole time. ⭐ Second lesson, and it is the *same* one as Issue 2 below: **this exact defect class was already found and fixed on 2026-07-29 — in `exit_sim.py`, where a split injected a four-figure return and inflated every bar-priced exit rule.** It was fixed in the study and never in the log. Fixing the instance is not fixing the class; the remedy is a repo-wide sweep for *every* place two price observations are compared.

**Issue 2 — last week's Issue 1 is still live on method.html, unchanged.** §9 still reads: *"the top tier historically has the worst mean net and the deepest drawdowns."* Recomputed today from the live CSVs, half of that is exactly right and half is false:

| tier | n | mean net | median net | avg MAE | avg MFE |
|---|---|---|---|---|---|
| A | 293 | **−1.61%** | −3.24% | **−23.30%** | +43.10% |
| B | 69 | −1.88% | −3.57% | −19.16% | +36.79% |
| C | 296 | **−3.14%** | −2.35% | −15.45% | +20.99% |
| D | 325 | −2.46% | −2.66% | −14.24% | +16.26% |

"Deepest drawdowns" is **perfectly monotone A→D**, and so is MFE — the H-RISK finding rendering cleanly: the score predicts magnitude, not direction. "Worst mean net" is **false**: A is the best of the four, C the worst. index.html's derived caption reads correctly (it computes from `tierStats`); method.html restates it by hand. Fix as prescribed on 09-04 — replace with the two claims that *are* backed (deepest drawdowns, monotone; worst *median* net, −3.24% vs −2.66%), noting A's mean is lifted by a right tail and its clustered interval `[−3.7%, −0.0%]` overlaps every other tier, so no mean-net ordering is established in either direction. Better: make §9 read the computed values rather than restating them. **This is the fifth appearance of the standing rule that prose asserting a statistical fact must be COMPUTED from the data under it.**

Data checks (recomputed in-browser from the live `/picks.csv` + `/outcomes.csv` with an independent parser, not by calling the page's own functions):

- **Data served:** picks.csv **200, 1,169 rows**; outcomes.csv **200, 1,134 rows**; skipped_sessions.csv **200, 6 rows**. ✅
- **Real data shown:** Track record renders **983 real graded rows** through 2026-08-26 with real tickers and prices. No sample-fallback badge anywhere — the only three "sample" strings on the page are *"out-of-sample"*, *"the real sample is close…"* and *"the interval resamples companies"*, all legitimate. ✅
- **No silent gaps:** **57 distinct trading dates, 2026-06-09 → 2026-09-04.** Six market weekdays absent — **08-27, 08-28, 08-31, 09-01, 09-02, 09-03** — and **all six are declared, not silent**: each has a `skipped_sessions.csv` row with reason and minutes-past-cutoff, and index.html states the six-session hole verbatim. Every other weekday since 06-09 is present (Juneteenth 06-19 and observed 07-03 excepted). One cohort sits on a holiday — 06-19 — and **all 14 rows carry the VOID note**, so none sit orphaned in the ungraded pool. **No session was expected today: 2026-09-05 is a Saturday**, and 09-07 is Labor Day. Late-cohort derivation reproduces exactly from `published_at`: **7 cohorts / 128 picks**, unchanged for a sixth week. ✅
- **Claims == data:** picks logged **1,029** ✅ (1,169 − 128 late − 12 frozen-quote) · graded **983** ✅ · blended win rate 33.06% → **"33%"** ✅ · median net −2.69 → **"−2.7%"** ✅ · mean net −2.37 → **"−2.4%"** ✅ · avg worst dip −17.65 → **"−17.7%"** ✅ · mean 5-day swing −5.93 → **"−5.9%"** ✅. Best single open→close net **+209.56%**; best 5d-swing net **+661.22%**. Tier table exact on every column: **A 293/224/39%/−1.6%/−3.2% · B 69/43/39%/−1.9%/−3.6% · C 296/18/33%/−3.1%/−2.4% · D 325/16/27%/−2.5%/−2.7%** ✅ (sums to 983, reconciles exactly). The frozen-quote exclusion still derives to **12 rows, BNZI only**, byte-identical to the set published on 08-29. ✅
- **Honest grading:** **all 983 graded rows** reproduce `(same_day_close / entry_open − 1) × 100 − 2` — worst absolute deviation across the whole log **0.005pp**, zero violations above 0.05pp. Entry is the regular-session open, never the screen price. **Zero** rows where the stored `win` column disagrees with the return-derived win. **Zero** duplicate `pick_id`s in either CSV, so no regrades. Spot-checked SUGP/VMAR/CUPR 08-26 by hand against the raw rows. ✅
- **Disclaimers:** educational / not investment advice / not a broker-dealer all present on index.html and disclaimer.html. method.html carries *"Educational / informational only — not investment advice"* plus the unvalidated label and links to disclaimer.html, but does not itself contain the broker-dealer clause — noted as the standing structure, not a new issue. ✅
- **Validity claims (Messick, six aspects):** content (domain/coverage spec), substantive (empirical studies), generalizability + consequential (regime-dependence and misuse write-up) all published and 200. External: Gate-1 remains a published FAIL and the model carries **"unvalidated"** everywhere it matters — method.html §validity gates and the index.html conviction tag render *"Unvalidated — screen shows no proven edge."* ✅ All three required docs return 200 (**Framework 22,455B · Domain-Coverage 7,190B · Structural-Justification 7,071B**) and all three are linked from method.html §9. ✅ **Structural is the one aspect that fails:** tiers are correctly framed as an intensity/heat scale, never a quality ranking, on index.html — but the method.html sentence justifying that framing is half-false (Issue 2). No page anywhere implies higher tier = better. ⚠️

**Grading in the coming week.** Lag runs 8–9 calendar days (5 sessions + weekend). The **2026-09-04 cohort — 22 picks, the only cohort awaiting a first grade** — clears 5 sessions on 09-14 (09-08, 09-09, 09-10, 09-11, 09-14; 09-07 is Labor Day) and should grade **2026-09-14/15**. Ten older picks remain permanently ungradeable and are disclosed as such (`no entry bar` on halted names — WAI, PRPL, GREE ×2, BNZI ×5 — plus SLAI `UNGRADEABLE: only 1 of 6 sessions ever printed`); one of them, BNZI 08-10, has no `outcomes.csv` row at all and should be given an explicit ungradeable row so the pool is fully accounted for. Next expected scan session: **Tuesday 2026-09-08**.

## 2026-09-04 — Weekly verifiability audit — **⚠️ Issues found (1)**

Every number on the site reproduces exactly, and the scan is alive again — the 09-04 cohort is the first logged session since 08-26, and it landed timely. The one issue is a sentence: last week's Issue 3 fix was applied to the instance the audit sampled and not to the class, leaving an identical hardcoded claim on method.html.

**Issue 1 — the Issue-3 fix was applied to one page, not to the claim.** On 2026-08-29 the tier caption on index.html was correctly rebuilt to *derive* its ranking claim from the same `tierStats` that renders the table, and it reads correctly today: *"If the score ranked edge, mean net would fall in tier order here — it doesn't."* True — A −1.6% > B −1.9% > C −3.1% < D −2.5% is not monotone. But **method.html §9 still hardcodes the sentence the fix was written to eliminate**: *"the top tier historically has the worst mean net and the deepest drawdowns."* Recomputed from the live CSVs, the two halves now disagree:

| tier | n | mean net | median net | avg worst dip (MAE) | avg best excursion (MFE) |
|---|---|---|---|---|---|
| A | 293 | **−1.61%** | −3.24% | **−23.30%** | +43.10% |
| B | 69 | −1.88% | −3.57% | −19.16% | +36.79% |
| C | 296 | −3.14% | −2.35% | −15.45% | +20.99% |
| D | 325 | −2.46% | −2.66% | −14.24% | +16.26% |

**"Deepest drawdowns" is not merely still true — it is perfectly monotone A→D, and so is MFE.** That is the H-RISK finding rendered cleanly: the score predicts *magnitude*, not direction. **"Worst mean net" is false**: A is now the *best* of the four on mean net, and C is the worst. As on 08-29, the error runs self-critically — the site is harder on itself than its data supports, so no reader is pushed toward the product — but it is a sentence a stranger recomputing from `picks.csv` + `outcomes.csv` can falsify, which is exactly the North Star test.

Prescribed fix — and it must not flip into "A is better", which the data does not support either. Replace the §9 clause with the two claims that *are* backed: **the top tier has the deepest drawdowns (mean MAE −23.3% vs −14.2% for D, monotone across all four tiers) and the worst median net (−3.2% vs −2.7% for D)** — A's mean is lifted by a right tail (MFE +43.1%), and its clustered interval `[−3.7%, −0.0%]` overlaps every other tier, so no tier ordering on mean net is established in either direction. Better still, make §9 read the same computed values index.html already has rather than restating them by hand.

⭐ **Generalisable lesson: fixing the instance an audit sampled is not fixing the defect.** The 08-29 entry named the failure mode precisely — *"a hardcoded ranking claim under a live table will always eventually invert"* — and the fix that shipped derived exactly one such claim. The remedy for a class of stale prose is a repo-wide grep for the class, not a patch at the coordinates the auditor happened to quote. This is the fourth appearance of the standing rule that **prose asserting a statistical fact must be COMPUTED from the data under it** (08-19 UI audit, 08-29 Issue 3, and now its own incomplete remediation).

*Cosmetic, not an issue:* the derived caption says *"Only A and C and D separate from zero at all, and both are significantly negative"* — "both" for three tiers. The generator pluralises for n=2 only.

Data checks (recomputed in-browser from the live /picks.csv + /outcomes.csv, independently of the page's own functions):

- **Data served:** picks.csv **200, 1,169 rows**; outcomes.csv **200, 1,134 rows**. ✅
- **Real data shown:** Track record renders **983 real graded rows** through 2026-08-26 with real tickers and prices. Zero sample-fallback badges anywhere on the page (the only "sample" string is the pricing block's "out-of-sample", as expected). ✅
- **No silent gaps:** **57 distinct trading dates, 2026-06-09 → 2026-09-04.** Six US market weekdays are absent — **08-27, 08-28, 08-31, 09-01, 09-02, 09-03** — and **all six are declared, not silent**: each carries a row in `skipped_sessions.csv` with its reason and minutes-past-cutoff, and index.html states verbatim *"6 sessions missing from the log entirely… Those sessions are simply gone. We count them here because a record that quietly skips the days it failed on is not a record."* This is the loud-failure design behaving exactly as intended. Every other market weekday since 06-09 is present (Juneteenth 06-19 and observed 07-03 excepted). One cohort sits on a holiday — 06-19, the known phantom scan — and **all 14 rows carry the VOID note**, so none sit orphaned in the ungraded pool. Late-cohort derivation reproduces exactly from `published_at`: **7 cohorts / 128 picks**, unchanged for a fifth week. ✅
- **The scan is alive.** **2026-09-04 logged 22 picks, timely** — the first successful cohort since 08-26 and the first evidence that `7452e64` (Vercel Cron trigger + laddered backup) and `3d8dc27` (the frozen-quote guard fixed and made non-fatal) both hold in production. The six-session outage is closed.
- **Claims == data (timely, non-stale, non-VOID):** picks logged **1,029** ✅ (1,169 − 128 late − 12 frozen-quote) · graded **983** ✅ · blended win rate 33.06% → **"33%"** ✅ · median net −2.69 → **"−2.7%"** ✅ · mean net −2.37 → **"−2.4%"** ✅ · avg worst dip −17.65 → **"−17.7%"** ✅. Best single open→close net **+209.56%**; best 5d-swing net **+661.22%**; mean 5d-swing net −5.93%. Tier table exact on every column: **A 293/224/−1.6%/−3.2%/[−3.7%,−0.0%] · B 69/43/−1.9%/−3.6%/[−4.7%,+0.7%] ns · C 296/18/−3.1%/−2.4%/[−4.1%,−2.4%] · D 325/16/−2.5%/−2.7%/[−3.2%,−1.7%]** ✅ (tiers sum to 983, reconciles exactly). The frozen-quote exclusion still derives to **12 rows**, byte-identical to the set published on 08-29 — `3d8dc27` moved no published number, as that commit claimed. ✅
- **Honest grading:** **400 of 400** graded rows recompute to their stored `ret_open_close_net` to within 0.02pp under `(close − open)/open × 100 − 2` — entry = open, 2% cost haircut, no exceptions. Spot-checks: TNMG 08-26 (+4.81), AMIX 08-26 (−8.59), EXOD 08-26 (−12.19), all exact. **Zero duplicate pick_ids in either CSV, zero regrades, zero orphan outcome rows, and zero rows where the stored `win` flag disagrees with the sign of the net return** across all 1,134 outcomes. ✅
- **Disclaimers:** educational + not-advice + no-broker-dealer on index; educational + not-advice on method; not-advice + broker-dealer on disclaimer. ✅
- **Validity (six aspects):** (a) **structural — tiers still framed as intensity, PASS.** Every tier reference on the site reads as heat, never quality — *"an intensity ranking, not a quality grade"*, *"how hot the setup is, not how good"*, *"treat a high tier as a downside warning, not a buy"* — and **nothing anywhere implies higher tier = better**. The drawdown evidence behind that framing is not just intact but has strengthened to perfect monotonicity (MAE −23.3 / −19.2 / −15.5 / −14.2; MFE +43.1 / +36.8 / +21.0 / +16.3). The stale *supporting* sentence on method.html is Issue 1 — a disclosure defect, not a reversal of the finding. (b) **external — labelling honest:** the page still leads with "FAILED" on Experiment 01, and "unvalidated" is carried **15× on index and 2× on method** for the model itself ✅. (c) all three Messick docs return **200** and all three are **linked from method.html §9** ✅. Content, substantive, generalizability and consequential claims unchanged from the standing rubric and still either evidence-backed or labelled. ✅

**Grading forward.** The ungraded pool is **59 rows**, of which **37 are permanently excluded and correctly disclosed** — 14 VOID (06-19 phantom holiday), 12 frozen-quote BNZI rows, and 11 further single rows from halted names between 07-16 and 08-06 that carry VOID or are covered by the derived exclusion. That leaves **22 live rows: the 2026-09-04 cohort**, which needs five sessions (09-08, 09-09, 09-10, 09-11, 09-14 — **Labor Day 09-07 is closed**) and should grade **Mon 2026-09-14 or Tue 2026-09-15** on the observed six-session lag. **No cohort grades between now and then**, because 08-27 → 09-03 produced nothing to grade — the outage propagates forward one more week before the record resumes.


## 2026-09-03 (later) — CAUSE FOUND: the frozen-quote guard was destroying valid cohorts

The run log, readable once signed in, ends the guesswork. **The scan worked.** Run 131, dispatched 07:56 ET and inside the window, printed a complete screen — *"2026-09-03 | 14 names screened | regime: risk-on"*, NCT/VMAR/SUGP/PW/CUPR/ATPC/JAGX/BNZI/HKIT/CODX/IOTR/RKDA and the rest, fully scored and tiered. The feed was fine. Yahoo was fine. The clock was fine.

Then it died:

```
File "ignitionscan.py", line 319, in cmd_scan
  frozen = [s for s in rows if is_stale_candidate(s["ticker"], s, _prior_all)]
File "quote_integrity.py", line 95, in is_stale_candidate
  want = _tuple(quote)
File "quote_integrity.py", line 66, in _tuple
AttributeError: 'float' object has no attribute 'strip'
```

**A valid, timely, 14-name cohort was thrown away by a bug in the thing checking it.**

**Root cause: `_tuple()` was written for one row shape and called with another.** `picks.csv` read through `csv.DictReader` gives every field as a **string**, so `(row.get(k) or "").strip()` is fine. But `is_stale_candidate` is called from `cmd_scan` with a **live screen row** from `score_inputs()`, where price/gap/rvol are floats and float_shares is an int. It therefore raised on the *first* candidate of *every* scan from the day it shipped (**08-29**) — invisible until **09-03** because the pre-open gate refused every scan in between, so the scan body never executed. **Its selftest fed only strings, and never called `is_stale_candidate` at all.**

There was a second, quieter bug in the same line: even without the crash, string-comparing a live `4.9` against a stored `"4.90"` could never match, so the guard would have silently **never fired**. Both are the same mistake — a function that mixes two row shapes and worked for neither across the boundary.

**Fixed:**
- `_tuple` now normalises via `_num()` to canonical floats, so both shapes compare correctly. `score_inputs()` already rounds to the precision picks.csv stores (price 4dp, rvol/gap 2dp, float int), so values are exact on both sides. **Verified against the live log: the derived exclusion set is byte-identical under the old and new comparison — 12 rows either way — so no published number moves and index.html's JS mirror stays correct.**
- `is_stale_candidate` fails **open** on an unreadable quote: a quote we cannot parse is not evidence of staleness, and the cost of wrongly dropping a live pick is a hole in the record.
- **The call site is now non-fatal.** A hygiene filter must never be able to destroy a valid cohort — if it raises, the cohort is logged unfiltered with a loud warning, and the cohort-level phantom detector plus the read-time derived exclusion remain the backstops.
- **Regression test added for the shape production actually passes** — a live typed row through `is_stale_candidate`, the case the original selftest never exercised.

**⭐ Generalisable lesson: a guard that ADDS integrity must never be able to SUBTRACT availability.** `quote_integrity.py` was written to stop bad data entering the record and instead stopped *all* data entering it — strictly worse than the problem it solved, because a phantom pick is visible and correctable while a missing session is gone forever. Any filter on the write path needs a failure mode that degrades to *"log it and complain"*, not *"log nothing."*

**Second lesson, on testing: a selftest that only feeds the shape the author had in hand tests the author, not the caller.** `_selftest()` exercised `stale_quote_ids` (CSV strings) thoroughly and never once called `is_stale_candidate`, which is the only function production uses.


## 2026-09-03 — The scheduler fix worked, and uncovered a second failure underneath

**The trigger ladder did its job.** All five scan rungs dispatched, ~43 minutes apart (the concurrency group serialising them exactly as intended), and **the first two landed inside the pre-open window**:

| cron | fired (UTC) | ET | inside window? |
|---|---|---|---|
| `0 07` | 11:56:55 | **07:56** | ✅ yes |
| `0 08` | 12:39:54 | **08:39** | ✅ yes |
| `0 09` | 13:23:36 | 09:23 | ✗ (+3m51s past the cutoff) |
| `0 10` | 14:06:45 | 10:06 | ✗ |
| `0 11` | 14:44:45 | 10:44 | ✗ |

Replaying the guards against those exact timestamps returns `early=False, late=False` for the first two: they were cleared to scan.

**They failed anyway.** Run 131's step list: *Verify pre-open timing rules* — success. ***Run scan* — failure.** Whole job 28 seconds, of which ~15 is `pip install`. The scan body died in roughly five seconds, at 07:57 ET, with nothing wrong with the clock.

So a **second, independent failure has been sitting underneath the scheduler problem**, invisible for a week because the pre-open gate refused before the scan body ever executed. `quote_integrity.py` shipped 08-29; the last successful scan was 08-26; **it has therefore never once run in a successful scan** — today was its first real execution. That is suggestive, not proven.

**The diagnosis is INCOMPLETE and this entry says so rather than guessing.** Two hypotheses were raised and both were killed by evidence: a throttled universe fetch cannot be it (16 symbols failing all their retries burns ~144 s in backoff alone, against a 28 s job), and `market_regime()` cannot be it (it catches `Exception` and returns `"unknown"`). What remains needs the run log, and **the run log is unreadable**: GitHub gates Actions logs behind a login, `GET /actions/jobs/{id}/logs` returns 403 unauthenticated, and the browser session available here is signed out.

**⭐ Generalisable lesson, and the reason for the fix below: an apparatus that can explain only ONE failure mode will quietly mislead you about every other one.** The session ledger was built for late dispatches and does that well — five sessions are disclosed in public because of it. But a session lost to a *broken scanner* is exactly as absent from the record as one lost to a late cron, and until today only the second kind left a trace. The record could say *"we were late"* and could not say *"we were broken"*, which reads from outside as though lateness were the only thing that ever goes wrong.

**Shipped:** the scan step now tees its output (`set -o pipefail` is load-bearing — without it `tee`'s exit code wins and a failed scan reports success), and a new `ignitionscan.py record-failure` step writes a `reason=scan error` row into `skipped_sessions.csv` carrying the last error line, for any scan failure the pre-open gate did not already explain. It is idempotent per session, never raises (it runs on the failure path and must not mask the failure it describes), and runs before the existing `if: failure()` committer that pushes the row. **Tomorrow's failure, if there is one, explains itself in public data instead of behind a login.**

**Still open:** the actual cause of the 09-03 scan failure. Six sessions now missing — 08-27, 08-28, 08-31, 09-01, 09-02, 09-03.


## 2026-09-02 — Scheduler correction — **⚠️ the 08-29 fix did not work, and its diagnosis was wrong**

Three more sessions are gone: **08-31, 09-01, 09-02**, on top of 08-27 and 08-28. `picks.csv` still ends 2026-08-26. Five sessions, all permanently unfillable, one lost per trading day for a week.

**The 08-29 diagnosis was wrong, and this entry exists to correct it on the record.** That audit concluded GitHub had *dropped* the `0 11` dispatch, and reasoned from there: *"margin cannot fix a dropped dispatch, only a second independent one can"* → ship a redundant `0 10` cron. The post-fix data refutes the premise. Every dispatch fires. They are all delayed by roughly the same amount:

| session | `0 10` fired | `0 11` fired | delay | outcome |
|---|---|---|---|---|
| 08-31 | 17:22:48Z (+7h23m) | 17:43:21Z (+6h43m) | ~7h | both refused |
| 09-01 | 14:30:03Z (+4h30m) | 15:14:36Z (+4h15m) | ~4.5h | both refused |
| 09-02 | 14:03:35Z (+4h03m) | 14:44:56Z (+3h45m) | ~4h | both refused |

**Redundancy was the wrong axis; margin was the right one — the exact opposite of what was concluded.** A second trigger reading the same delayed clock inherits the delay. Note how narrow it is: on 09-02 the first dispatch landed 14:03Z against a 13:20Z cutoff, **missing by 43 minutes**. Each additional hour of margin genuinely buys back a session. This is a documented GitHub-wide problem, and community reports specifically note that changing the cron minute does not help.

**⭐ Generalisable lesson: a fix inherits the failure mode of the diagnosis it was built on.** "Dropped" and "delayed" produce identical symptoms in the Actions tab — a red run and a missing cohort — and are distinguished only by the *dispatch timestamps*, which nobody looked at until after the fix had shipped and failed. Before designing around a failure mode, confirm which one it is from data that can tell them apart.

**What shipped now**

- **Primary trigger moved off GitHub's scheduler.** `api/cron-scan.js` + a `crons` entry in `vercel.json` fire `workflow_dispatch` from Vercel Cron — a different scheduler on a different clock, which is the only change that actually addresses the cause. Hobby precision is per-hour (±59 min); scheduled at 11:00 UTC it lands 07:00–07:59 ET, inside a 3h20m window. The schedule is deliberately daily rather than Mon–Fri because Hobby rejects expressions it judges to run more than once a day and a rejected cron fails the whole deployment; weekend dispatches are harmless now (see below).
- **The GitHub crons stay as a backup, laddered** to `0 07`/`0 08`/`0 09`/`0 10`/`0 11`. Whichever trigger arrives first logs the cohort; the same-day idempotency guard makes every later arrival a clean no-op, so the ladder is free.
- **The scan window now has a FLOOR as well as a ceiling** (`market_time.SCAN_FLOOR`, 06:00 ET). An early rung — or a punctual Vercel dispatch — can now arrive before pre-market quotes exist, and scanning then would log a cohort priced off the prior session: the 2026-06-19 phantom bug with a new cause. **Too-early is a clean no-op (exit 0, no ledger row); too-late remains a refusal (exit 1, ledger row).** The asymmetry is deliberate — nothing is lost by being early, so it must not consume a session in the public count. A selftest asserts the two guards are disjoint at every hour.
- **The scanner enforces the trading calendar itself** (`is_session`), instead of relying on the cron's `1-5` day field. An external trigger can dispatch any day; the calendar check belongs with the scanner, not the caller.

**Still owner-only:** the Vercel trigger is inert until two env vars exist — `GITHUB_DISPATCH_TOKEN` (fine-grained PAT, this repo only, Actions: Read and write) and `CRON_SECRET`. The endpoint fails loudly with HTTP 500 and names the missing variable rather than silently doing nothing, because a trigger that quietly stops firing is the failure mode this whole exercise exists to eliminate. **Until those are set, the laddered GitHub crons are the only trigger.**

**Not touched:** the grade cron still runs on GitHub's scheduler. Grading has no deadline — a late grade is simply a late grade — and the grader is delicate enough that it should not be changed in the same pass as the thing that is actually broken.


## 2026-08-29 — Weekly verifiability audit — **⚠️ Issues found (3)**

Every published number still re-derives exactly from the raw CSVs — no displayed claim is false. The issues are all in the apparatus and its disclosure: **two trading sessions are simply absent from the log and the site never says so, the watchdog built to catch exactly that could not see it, and one prose sentence now contradicts the table printed directly beneath it.**

**Issue 1 — two market sessions missing from picks.csv, undisclosed. 2026-08-27 (Thu) and 2026-08-28 (Fri) have no cohort.** The log runs 06-09 → 08-26 and stops. Root cause traced end to end: GitHub's best-effort cron dropped the `0 11 * * 1-5` (07:00 ET) scan trigger on both days and dispatched it roughly **ten hours late** — 20:49 UTC on 08-27, 21:16 UTC on 08-28. `market_time.py` did its job and refused: *"refusing to scan — scan started 17:16:43 EDT, at or past the 09:20 ET cutoff … no rows were written."* Exit code 1, red in Actions. **This is the pre-open gate working, not failing** — the exact drift documented in the workflow comment from 2026-08-04, except that this time nothing bad was logged. The 21:00 UTC grade cron drifted too (firing 00:23 / 05:03 / 03:01 UTC the following days) but succeeded, which is why outcomes kept flowing and the gap is easy to miss. **What is wrong is the silence.** The site truthfully says "1019 picks across 49 trading days (2026-06-09 → 2026-08-26)" — it does not claim coverage it lacks — but a stranger cannot tell from the site whether those two sessions were attempted and refused, or never attempted, or produced no candidates. The record discloses late cohorts and ungradeable picks; it has no vocabulary for a *skipped session*. Prescribed fix, in order of value: **(a)** add a redundant early cron (`0 10` alongside `0 11`) with a same-day idempotency guard, so one dropped dispatch still lands pre-open; **(b)** have the refusal write a `SKIPPED` row to a session ledger with the reason and the attempted timestamp, so the gap lives in the public data rather than only in the Actions tab; **(c)** surface a skipped-session count on the Track record beside the late-cohort exclusion.

**Issue 2 — the dead-man's switch is watching the wrong signal, and stayed green through the whole thing.** `watchdog.yml` alerts when `picks.csv OR outcomes.csv OR paths.csv` has gone `STALE_DAYS: 4` without a commit. The grade runs committed outcomes.csv and paths.csv on 08-27, 08-28 and 08-29, so the watched signal never went stale and no issue was filed — while the scan had not run for two sessions. **A watchdog whose freshness test is satisfied by a different job than the one that failed cannot detect that job failing.** It would have taken a full four-day scan outage plus a simultaneous grader outage to trip. Prescribed fix: watch **picks.csv alone**, and assert the *content*, not the commit — the maximum `trading_date` in picks.csv must equal the most recent completed US market session (holiday calendar excepted), alerting at one session of drift rather than four days. This is the standing lesson arriving a third time: the 08-08 audit caught the grader failing silently, the 08-19 UI audit caught prose diverging from its own data, and this one catches **the alarm itself failing silently**. Audit the apparatus, not just the measurements.

**Issue 3 — prose contradicts the table beneath it. "If the score ranked edge, A would beat B would beat C here — it doesn't."** On the Mean net column of that very table, it now does: **A −1.7% > B −1.8% > C −3.3%**, monotone across the first three tiers. The neighbouring sentence in the score explainer — "the hottest tiers (A/B) have shown the deepest drawdowns — **not better returns**" — is half true: the drawdown claim holds cleanly and is still monotonic (avg worst dip A −23.1%, B −18.7%, C −15.5%, D −14.8%), but "not better returns" is false on mean net and true only on median net (A/B −3.4% vs C −2.5% / D −2.7%). **This was predicted in last week's entry** — A-tier stopped being the worst on mean net on 08-22 and has now crossed all the way to best. Direction matters for severity: the site is being *harder on itself* than its data supports, so no reader is pushed toward the product. It is still a sentence a stranger can falsify from the table above it, which is precisely the North Star test. Prescribed fix is the 08-19 contract, not a rewrite: **derive the sentence from the same rows that build the table** — compute whether the ordering is monotone on the displayed metric and say so, and state that no interval separates the tiers (A `[-4.2%, +1.2%] ns` and B `[-4.8%, +1.1%] ns` both include zero, so no tier ordering is established either way). A hardcoded ranking claim under a live table will always eventually invert.

Data checks (recomputed in-browser from the live /picks.csv + /outcomes.csv):

- **Data served:** picks.csv 200 (1,147 rows / 197 KB), outcomes.csv 200 (1,060 rows / 130 KB). ✅
- **Real data shown:** Track record renders **914 real graded rows** with real tickers and dates — no sample fallback, zero occurrences of a sample badge anywhere on the page. ✅
- **No silent gaps (calendar):** ⚠️ **56 distinct trading dates 06-09 → 08-26; 2026-08-27 and 2026-08-28 missing — see Issue 1.** Every other US market weekday since 06-09 is present (Juneteenth 06-19 and the observed 07-03 excepted). One cohort sits on a holiday — 06-19, the known phantom scan — and all 14 rows carry the VOID note; disclosed, not orphaned. Late-cohort derivation reproduces exactly from `published_at`: **7 cohorts / 128 picks** (06-15 (13), 07-06 (16), 07-07 (16), 07-09 (21), 07-13 (21), 07-27 (22), 08-03 (19)), unchanged for a fourth week — **the pre-open gate has now held for 17 consecutive logged sessions since 08-03**, and on 08-27/08-28 it held by refusing outright, with the 08-26 cohort logging at 11:17 UTC (≈07:17 ET).
- **Claims == data (timely, non-VOID):** picks 1,019 ✅ (1,147 − 128 late) · "49 trading days (2026-06-09 → 2026-08-26)" ✅ · graded 914 ✅ · win 32.71% → "33%" ✅ · median net −2.72 → "−2.7%" ✅ · avg worst dip −17.685 → "−17.7%" ✅ · mean net −2.46 · avg 5d-swing net −5.83 · wins 299 / misses 615 ✅. Tier table exact on all five columns: **A 262/201/−1.7%/−3.4%/[−4.2%,+1.2%] ns · B 68/42/−1.8%/−3.4%/[−4.8%,+1.1%] ns · C 283/18/−3.3%/−2.5%/[−4.2%,−2.5%] · D 301/16/−2.5%/−2.7%/[−3.3%,−1.7%]** ✅ (tiers sum to 914, reconciles exactly). The *numbers* are all correct; only the sentence under them is stale — Issue 3.
- **Awaiting-outcome disclosure verified as stated.** The page says "10 picks are more than three sessions past the grading window with no outcome (C: 3, D: 7)". Reproduced exactly, and reproducing it required using a **real** trading calendar including 08-27 and 08-28 — an index-of-logged-cohorts count gives 8 and misses two, which is itself a small confirmation that the site counts sessions correctly even though it did not scan them. **All ten are BNZI.** ✅
- **Honest grading:** SUGP 08-20 (+3.11 = (2.775 − 2.64)/2.64·100 − 2), CODX 08-20 (−0.23), JAGX 08-20 (−1.54) and HKIT 08-20 (+6.80) recompute to the stored value exactly; entry = open, 2% cost haircut, win flag consistent with the sign of net. **Zero duplicate pick_ids** in either CSV, zero regrades, zero rows graded on or before their own trading date. ✅
- **Disclaimers:** educational + not-advice + no-broker-dealer on index; educational + not-advice on method; all three on disclaimer. ✅
- **Validity (six aspects):** (a) **structural — tiers still framed as intensity, not quality.** The site states "Tiers A–D rank that intensity, not quality… read a high tier as a downside flag, not a green light" and nothing anywhere implies higher tier = better, so this aspect **passes on its own terms**; the drawdown evidence behind it is intact and monotonic. The supporting prose has nonetheless drifted from the mean-net column — logged as Issue 3, a disclosure defect, not a reversal of the finding. (b) **external — labelling honest:** the page still leads with "EXPERIMENT 01 FAILED", and "unvalidated" is carried **17×** on index and **2×** on method for the model itself ✅. (c) all three Messick docs return 200 (Validity-Framework 21.9 KB, Domain-Coverage-Spec 7.0 KB, Structural-Justification 6.9 KB) and all three are linked from method.html §9 ✅. Content, substantive, generalizability and consequential claims unchanged from the standing rubric and still either evidence-backed or labelled. ✅

**Chronic item, now escalated — BNZI, 14 consecutive cohorts pending (07-31 → 08-21), 10 of them past the disclosure threshold, up from 5 two weeks ago.** Every other name grades; BNZI never has. The retry loop still does not terminate, so its `UNGRADEABLE` row never gets written and it accrues one new silent pending per session. No published number is wrong — all ten are counted in public — but the count now climbs by one per session indefinitely. The prescribed hard retry cap (10 sessions, then write the `UNGRADEABLE` row with a reason and stop) has been outstanding since 08-15 and would now fire on all ten at once. **Separately: GitHub Issue #2 from the 2026-08-08 audit is still open although the 08-15 audit confirmed its fix landed.** A resolved alarm left open erodes the channel this design depends on; it should be closed.

Grading forward this week: 08-24 (24) → grades 08-31; 08-25 (24) → 09-01; 08-26 (24) → 09-02. **Then nothing — the grader has no cohort to grade on 09-03 or 09-04, because the 08-27 and 08-28 scans never happened. The gap propagates forward a week.** Plus the 14 BNZI stragglers, which only clear if the grader retries successfully or writes their UNGRADEABLE rows.

### ❌ CORRECTION, same day — the BNZI diagnosis above (and in the 08-15 and 08-22 entries) was WRONG

**What I claimed, three weeks running:** *"The retry loop is not terminating, so its `UNGRADEABLE` row never gets written."* **That is false.** The retry cap exists and works. `cmd_grade` declares a symbol dead at `tds > 20` sessions, and BNZI's oldest pending pick (07-31) sits at exactly 20 — it goes terminal on Monday 08-31. Nothing was stuck; it was one session short of the cap I said didn't exist. I asserted a mechanism failure across three published entries without ever reading the mechanism.

**This is the Swing Terminal lesson arriving from the other direction.** That teardown recorded: *before publishing a finding about someone else's record, first reproduce the part of their data that is known-good — if your method can't reproduce their correct rows, your method is the defect.* The same discipline applies to our own apparatus, and I skipped it: BNZI had graded normally 38 times before 07-31, which I never checked, and which immediately rules out "chronically unpriceable ticker."

**What is actually wrong — and it is worse, and it is on the scan side.** BNZI's pick rows are **byte-identical every session from 2026-08-11 to 2026-08-26**: price `1.91`, gap **exactly `0.00%`**, RVOL `0.59`, float `1352833`. Twelve consecutive sessions. A live stock does not gap exactly 0.00% twelve times running. The stock halted around 07-31, our price source kept returning its last quote forever, and the scanner logged a fresh "pick" every session against a price that no longer existed. **Those twelve were never forecasts.** The five picks from 07-31 → 08-10 are different and legitimate: real, varying screens that became ungradeable when the stock halted. The 08-07 pick was real and graded normally.

This is the **same defect as the phantom 2026-06-19 cohort, one level down.** `_is_stale_duplicate_scan` compares a *whole cohort* to the prior session, so it catches a dead feed — but it is blind to a single dead ticker inside a live cohort, because the other 23 names moved normally.

**Restatement.** A derived stale-quote exclusion now removes those 12 rows from published counts, on the same terms as the late-cohort exclusion: computed in-browser from public `picks.csv`, nothing deleted, reproducible by a stranger. Effects, in full:

- **Picks logged 1,019 → 1,007.**
- **Awaiting-outcome 10 → 5** (07-31, 08-04, 08-05, 08-06, 08-10 — all genuine halt casualties).
- **Zero graded picks are affected, so no return, win rate, median, tier or calibration figure on the site moves at all.** The 12 were all ungraded; that is why this went unnoticed — it inflated a count, not a performance number.

**The rule earns its right to remove public rows three ways:** it is *derived* rather than stored; it is *not threshold-tuned* (requiring the quote tuple to repeat 2 or 3 times gives the identical 12 rows); and it *validates on known-good data* — run without the session filter it independently rediscovers the already-confirmed 06-19 phantom cohort (CUPR, GCDT, PW, IOTR, BJDX) without being told it exists. The Python and the in-browser JS were checked for byte-identical output on the live log before shipping.

**Generalisable lesson, and the reason this entry exists:** *a chronic anomaly is evidence about the apparatus, not a fact about the world.* BNZI failing every day for a month was never "a stubborn ticker" — it was the system telling me something was broken upstream, and I spent three weeks writing down the symptom as though it were the diagnosis. When the same name fails the same way every day, stop describing it and go read the code that produces it.

**Update, same day — Issues 1 and 2 are fixed (commit `9fc9e3d`).** Issue 3 and the BNZI item are addressed in commit `d498de9`.

- **Redundant scan cron.** A second trigger at `0 10 * * 1-5` now runs alongside `0 11`. Margin cannot fix a *dropped* dispatch — only a second independent one can — so both must now be missed to lose a session. A same-day idempotency guard in the workflow's `Decide command` step makes whichever cron lands second a clean no-op. That guard is load-bearing rather than tidiness: the scanner dedupes on `(ticker, trading_date)`, so a second scan an hour later screens a moved market and would append *different* tickers to the same cohort, inflating it with names chosen after the first look.
- **Watchdog rewritten to assert content instead of commit recency.** It now runs `watchdog_check.py`, which requires the newest `trading_date` in **picks.csv alone** to be the session the scanner already owed — evaluated against the 09:20 pre-open cutoff, not the 09:30 bell, because the scanner logs *before* the open. Threshold is one session, not four days: a missed cohort is unrecoverable, so the alarm has to fire while the next morning's run can still be dispatched by hand. **Regression-tested against this very outage: it reports `GAP=2, MISSING=2026-08-27,2026-08-28`** — the failure the previous version slept through. `NYSE_HOLIDAYS` moved into `market_time.py` so the scanner and the watchdog share one calendar; the new session helpers are covered by that module's selftest, which the watchdog job runs before the check.
- **Deliberately not done:** the `SKIPPED` session ledger and the Track record disclosure (Issue 1's items b and c). Those want a derived data contract rather than a hand-written note that goes stale — the same reasoning that made the late-cohort exclusion derived from `published_at` instead of a stored flag.
- **Expect one redundant alarm.** The new watchdog will file a correctly-reasoned issue about 08-27/08-28 until the next successful scan. The gap is real and permanently unfillable, so the alarm is right, merely duplicative of Issue #3; it self-clears on the first good Monday scan because the check measures forward from the newest logged cohort.

**Second update — Issue 3, the BNZI correction above, and the two remaining Issue-1 items all shipped.**

- **Frozen-quote guard (scan side, the root cause).** `quote_integrity.py` refuses to publish a candidate whose `(price, gap, RVOL, float)` has not moved since the last time we screened it. This stops the source; the derived exclusion cleans the existing rows.
- **Per-ticker death rule (grade side).** The per-pick cap waits ~20 sessions before declaring a name dead, which is right for *one* pick whose fetch might be transient — but it is the wrong evidence when the *same ticker* has failed across six or more past-due cohorts in a single run. That is one dead symbol, not six transient outages. All six remaining BNZI stragglers now clear on the next grade run instead of trickling out one per session for three more weeks.
- **`_trading_days_since` now counts real sessions, not weekdays.** It treated market holidays as trading days, so every threshold expressed in that unit — including the retry cap that decides when a name is declared dead — ran fast across a holiday week. No published return was ever wrong (the window check caught it downstream), but the unit was not the one the comments claimed. It now shares one calendar with the scanner and the watchdog.
- **Skipped-session ledger (Issue 1b/1c).** The pre-open refusal writes `skipped_sessions.csv` (date, attempted timestamp, reason), idempotent per session, and the Track record discloses the count and links the file. Because a refused scan exits 1 and skips every later step — which is exactly why 08-27 and 08-28 left no public trace — the ledger gets its own committer that runs `if: failure()`. The two known sessions are backfilled and **explicitly marked RECONSTRUCTED** in the `detail` column, since the ledger did not exist when they were refused.
- **Tier caption derived (Issue 3).** The sentence is computed from the same `tierStats` that renders the table, reports whether the ordering is monotone on the displayed metric, and names which intervals separate from zero. It reads correctly today and will invert itself automatically rather than going stale again.
- **Healthchecks ping narrowed to the scan.** It was `if: success()`, so the nightly grade run pinged the monitor and kept it green straight through the scan outage — the same blind spot as the old watchdog, in a second place. The scan is the unrecoverable half, so it now owns the ping alone.
- **GitHub Issue #2 closed**, ~3 weeks after the 08-15 audit confirmed its fix.
- **Workflow serialised (`concurrency` group).** The same-day idempotency guard above is only sound once the first run has *pushed*. GitHub runs concurrent dispatches in PARALLEL, so under the very drift the second cron exists to survive, the 10:00 and 11:00 scans can arrive a minute apart: both check out a `picks.csv` with no cohort for today, both therefore PASS the guard (it reads the file and cannot see another runner mid-scan), and the second appends a *different* set of tickers to the same session, screened against a market that has moved. That is the exact cohort inflation the guard was written to prevent, surviving the guard. A `concurrency` group with `cancel-in-progress: false` queues the second dispatch behind the first, so it starts after the push, sees the cohort and no-ops. **The guard and the group are load-bearing only together** — found while reviewing `9fc9e3d` and `d498de9`, neither of which is wrong, but both of which assume a serialisation the workflow did not have.

Still open and deliberately not done: nothing from this audit. The next verifiability audit should confirm picks-logged reads 1,007, awaiting-outcome reads 5 (then 0 once the death rule fires), the skipped-session note renders, and BNZI stops appearing in new cohorts.

## 2026-08-22 — Weekly verifiability audit — **✅ All claims verify**

Every published number re-derived in-browser from the raw CSVs and matched to the site, to the displayed decimal. **Both of last week's open items closed themselves:** the partial 08-14 grader run recovered (all 7 stragglers from the 08-07 cohort are graded), and the 5 previously-disclosed overdue picks now carry explicit outcomes rows instead of sitting silent. One chronic item remains and is correctly disclosed, not hidden.

- **Data served:** picks.csv 200 (1,075 rows / 185 KB), outcomes.csv 200 (944 rows / 116 KB). ✅
- **Real data shown:** Track record renders 798 real graded rows with real tickers and dates — no sample fallback. ✅
- **No silent gaps (calendar):** 53 distinct trading dates 06-09 → 08-21; **zero missing US market weekdays** (Juneteenth 06-19 and the observed 07-03 excepted). One cohort sits on a holiday — 06-19, the known phantom scan — and all 14 rows carry the VOID note; disclosed, not orphaned. Late-cohort derivation reproduces exactly from `published_at`: **7 cohorts / 128 picks** (06-15 (13), 07-06 (16), 07-07 (16), 07-09 (21), 07-13 (21), 07-27 (22), 08-03 (19)), unchanged for a third week — **the pre-open gate has now held for 14 consecutive sessions since 08-03**, with the 08-21 cohort logging at 11:14 UTC (≈07:14 ET). ✅
- **Claims == data (timely, non-VOID):** picks 947 ✅ (1,075 − 128 late) · 46 timely trading days ✅ · graded 798 ✅ · win 32.46% → "32%" ✅ · median net −2.655 → "−2.7%" ✅ · mean net −2.858 → "−2.9%" ✅ · avg worst dip −17.55 → "−17.6%" ✅ · avg 5d-swing net −5.47 → "−5.5%" ✅ · wins 259 / misses 539 / pending 130 / all 947 — reconciles exactly ✅. Tier table exact on all four columns: A 211/165/−3.1/−2.7, B 66/42/−2.0/−3.4, C 255/18/−3.2/−2.6, D 266/16/−2.6/−2.6 ✅. Calibration bands exact on both n and win rate: 264/27%, 225/31%, 53/36%, 44/41%, 48/27%, 164/42% (sums to 798) ✅.
- **Awaiting-outcome disclosure verified as stated.** The page says "5 picks are more than three sessions past the grading window with no outcome (C: 3, D: 2)". Reproduced exactly — and the threshold is exactly as worded: a pick counts once **more than** 8 sessions have elapsed (5-day window + 3), which admits 07-31 (C), 08-04 (C), 08-05 (D), 08-06 (C), 08-10 (D) and correctly excludes 08-11 onward at 8 sessions. **All five are BNZI.** ✅
- **Last week's two open items, both resolved:** (1) the 08-14 partial grader run — all 7 names that missed (BNZI, CUPR, NCT, SVRN, RKDA, IOTR, BYAH) have graded; it was a transient batch failure, not per-ticker unpriceability, as suspected. (2) The prescribed UNGRADEABLE fix has landed on the backlog: WAI 07-16, PRPL 07-20, GREE 07-21 and GREE 07-22 now carry `no entry bar` rows and SLAI 07-17 carries `UNGRADEABLE: only 1 of 6 sessions ever printed — halted or delisted mid-window`. They no longer inflate the awaiting count. ✅
- **Honest grading:** GCDT 08-13 (+20.14 = (0.513 − 0.42)/0.42·100 − 2), IOTR 08-13 (−0.71), JAGX 08-13 (−2.13) and SUGP 08-13 (−2.50) recompute to the stored value exactly; entry = open, 2% cost haircut, win flag consistent with the sign of net. **Zero duplicate pick_ids** in either CSV, zero regrades, zero rows graded on or before their own trading date. ✅
- **Disclaimers:** educational + not-advice + no-broker-dealer on index; educational + not-advice on method; all three on disclaimer. ✅
- **Validity (six aspects):** (a) **structural — tiers still framed as intensity, not quality.** The site states "Tiers A–D rank that intensity, not quality… read a high tier as a downside flag, not a green light" and the glossary repeats "how hot the setup is, not how good"; the tier-table commentary says outright "If the score ranked edge, A would beat B would beat C here — it doesn't." The data backs both: A beats B on nothing (A −3.1% vs B −2.0% mean net), and **drawdown is still monotonically deeper by heat** — avg worst dip A −22.7%, B −18.1%, C −15.6%, D −15.2%. Nothing on the site implies higher tier = better ✅. (b) **external — labelling honest:** the page leads with "EXPERIMENT 01 FAILED", and "unvalidated" is still carried on both index (×2) and method (×2) for the model itself ✅. (c) all three Messick docs (Validity-Framework 22.5 KB, Domain-Coverage-Spec 7.2 KB, Structural-Justification 7.1 KB) return 200 and all three are linked from method.html §9 ✅. Content, substantive, generalizability and consequential claims unchanged from the standing rubric and still either evidence-backed or labelled. ✅

**Note for the standing rubric, not a failure: A-tier is no longer the single worst mean net.** It was −3.98% on 08-15; it is −3.10% today, and C-tier (−3.19%) is now marginally worse. The *drawdown* half of the structural finding is untouched and still cleanly monotonic, and the site never asserts "A is worst on mean" — it asserts the tiers don't rank edge, which holds. But if a future page starts leaning on "A-tier has the worst return" as the headline, that specific sentence would now need re-deriving before it ships. This is the general lesson from the 08-19 UI audit arriving again: a prose sentence asserting a ranking must be computed from the table beneath it, not from the week it was written.

**Chronic item still open — BNZI, now 10 consecutive cohorts (07-31 → 08-14, including the late 08-03).** Every other name grades; BNZI never has. The retry loop is not terminating, so its `UNGRADEABLE` row never gets written and it accumulates one new silent pending per session. Five of the ten have crossed the disclosure threshold and are being counted in public, so no published number is wrong — but the count will keep climbing by one per week until the grader gives up. Prescribed fix, unchanged from 08-15: hard retry cap (e.g. 10 sessions), after which the grader writes the `UNGRADEABLE` row with the reason and stops retrying. That cap would fire on BNZI this week.

Grading forward this week: 08-17 (25) → grades 08-24; 08-18 (24) → 08-25; 08-19 (24) → 08-26; 08-20 (24) → 08-27; 08-21 (24) → 08-28. Plus the 10 BNZI stragglers, which only clear if the grader retries successfully or writes their UNGRADEABLE rows.

## 2026-08-15 — Weekly verifiability audit — **✅ All claims verify**

Every published number re-derived in-browser from the raw CSVs and matched to the site, to the displayed decimal. Last week's grading gap is **closed as a disclosure defect**: the Track record now states the awaiting-outcome count and tier split in plain language, and the number it prints is exactly reproducible. One watch item recorded below (a partial 08-14 grader run), not a failed claim.

- **Data served:** picks.csv 200 (954 rows / 164 KB), outcomes.csv 200 (811 rows / 100 KB). ✅
- **Real data shown:** Track record renders 669 real graded rows with real tickers and dates — no sample fallback. The only "sample" string on the page is the owner-only live-quote note on today's screen (data-vendor licensing), which is not a fallback badge. ✅
- **No silent gaps (calendar):** 48 distinct trading dates 06-09 → 08-14; **zero missing US market weekdays** (Juneteenth 06-19 and the observed 07-03 excepted). One cohort sits on a holiday — 06-19, the known phantom scan — and all 14 of its rows carry the VOID note; it is disclosed, not orphaned. Late-cohort derivation reproduces exactly from `published_at`: **7 cohorts / 128 picks** (06-15, 07-06, 07-07, 07-09, 07-13, 07-27, 08-03), unchanged from last week — **the pre-open gate has held for 9 consecutive sessions since 08-03**, with the last five cohorts logging at 11:34–11:38 UTC (≈07:35 ET), comfortably pre-open. ✅
- **Claims == data (timely, non-VOID):** picks 826 ✅ (954 − 128 late) · 41 timely cohorts ✅ · graded 669 ✅ · win 32.0% → "32%" ✅ · median net −2.78 → "−2.8%" ✅ · mean net −3.20 → "−3.2%" ✅ · avg worst dip −18.12 → "−18.1%" ✅ · avg 5d-swing net −5.90 → "−5.9%" ✅ · wins 214 / misses 455 / pending 142 ✅ (669 graded + 142 pending + 14 VOID + 1 ungradeable = 826, reconciles exactly). Tier table exact on all four columns: A 161/123 tickers/−3.98/−3.24, B 62/40/−2.60/−3.64, C 219/18/−3.36/−2.62, D 227/16/−2.64/−2.66 ✅. Score-bucket counts and win rates exact (n=225/190/51/41/40/122; 28/32/37/37/30/37%) ✅.
- **Awaiting-outcome disclosure verified as stated.** The page says "5 picks are more than three sessions past the grading window with no outcome (A: 3, B: 1, C: 1)". Reproduced exactly: SLAI 07-17 (A), PRPL 07-20 (A), GREE 07-21 (B), GREE 07-22 (A), BNZI 07-31 (C). The sixth candidate a naive count would add — BNZI 08-03 — is correctly absent because 08-03 is itself a late cohort and excluded from every number on that page. The prescribed fix from 08-08 is working in the direction that matters: WAI 07-16 now carries an explicit `no entry bar` outcomes row instead of vanishing, and the remaining five are counted in public rather than dropped. ✅
- **Honest grading:** KRO 08-07 (+1.49 = (8.59 − 8.30)/8.30·100 − 2) and WLDS 08-07 (−2.95) recompute to the stored value exactly; entry = open, 2% cost haircut, win flag consistent with sign of net. **Zero duplicate pick_ids** in either CSV, zero regrades. ✅
- **Disclaimers:** educational + not-advice + no-broker-dealer on index; educational + not-advice on method; not-advice + broker-dealer on disclaimer. ✅
- **Validity (six aspects):** (a) **structural — tiers still framed as intensity, not quality.** The site states "Tiers A–D rank that intensity, not quality… read a high tier as a downside flag, not a green light" and the glossary repeats "how hot the setup is, not how good". The data still backs it: A-tier has the **worst mean net (−4.0%)** and drawdown is **monotonically deeper by heat** — avg worst dip A −24.2%, B −18.4%, C −16.4%, D −15.4%. Nothing on the site implies higher tier = better ✅. (b) **external — labelling honest:** the page leads with "EXPERIMENT 01 FAILED · verdict 2026-07-29 · n=309 · −3.0pp vs baseline" (the published Gate-1 FAIL supersedes "unvalidated"), and "unvalidated" is still carried on both index and method for the model itself ✅. (c) all three Messick docs (Validity-Framework, Domain-Coverage-Spec, Structural-Justification) return 200 and are all three linked from method.html §9 ✅. Content, substantive, generalizability and consequential claims unchanged from the standing rubric and still either evidence-backed or labelled. ✅

**Watch item (not a failed claim): the 08-14 grader run was partial.** The 08-07 cohort came due on 08-14 and **7 of its 25 picks got no outcomes row** — BNZI (C), CUPR (C), NCT (C), SVRN (D), RKDA (D), IOTR (D), BYAH (B). Every prior cohort has missed at most **one** name (always the chronic unpriceable ticker), so 7 is a 7× spike, and six of the seven graded normally on other dates — which argues batch failure, not per-ticker unpriceability. They are still inside the retry window so no published number is wrong today. If they are still missing at the next audit they will cross the disclosure threshold and the awaiting-outcome count will jump from 5 to ~11. Worth a look at the 08-14 grader logs before then. Separately, **BNZI has now failed to grade on 8 consecutive cohorts** (07-31 → 08-11) — that is the retry loop never terminating, so its `UNGRADEABLE` row never gets written; consider a hard retry cap (e.g. 10 sessions) after which the grader writes the row and stops.

Grading forward this week: 08-10 (25) → grades 08-17; 08-11 (25) → 08-18; 08-12 (25) → 08-19; 08-13 (26) → 08-20; 08-14 (26) → 08-21. Plus the 7 stragglers from the 08-07 cohort and the 5 disclosed overdue picks, which only clear if the grader retries successfully or writes their UNGRADEABLE rows.

## 2026-08-08 — Weekly verifiability audit — **⚠️ Issues found (1)**

Live site fetched and every published number re-derived from the raw CSVs — all displayed claims verify. One integrity gap found in the grading apparatus: six picks past their 5-trading-day grading mark have silently never been graded.

**The issue — silent grading gap, skewed toward A-tier.** These picks have no outcomes row and no VOID note, weeks past their grade date: WAI 07-16 (A), SLAI 07-17 (A), PRPL 07-20 (A), GREE 07-21 (B), GREE 07-22 (A), BNZI 07-31 (C). Cohort-mates on the same dates graded normally (e.g. the rest of the 07-31 cohort graded 08-07), so this is per-ticker — most likely halts/delistings where the grader can't fetch prices and skips without writing anything. Two problems: (1) the grader fails silently, the exact failure mode the pre-open gate was built to eliminate on the scan side; (2) **4 of the 6 are A-tier** — if ungradeable names (halts, delistings) concentrate in the hottest tier and drop out of the record, the published A-tier mean is flattered by survivorship. Prescribed fix: grader writes an explicit outcomes row (note=UNGRADEABLE, reason) for any pick it cannot price at grade time; CI check that fails loudly if any pick older than its grade window has no outcomes row; Track record page discloses the count.

Data checks (recomputed in-browser from /picks.csv + /outcomes.csv):

- **Data served:** picks.csv 200 (827 rows / 145 KB), outcomes.csv 200 (705 rows / 89 KB). ✅
- **Real data shown:** srcBanner = "Live data"; Track record renders 582 real graded rows (real tickers/dates), no sample fallback. ✅
- **No silent gaps (calendar):** 43 distinct trading dates 06-09 → 08-07, zero missing market weekdays (Juneteenth + observed 7/4 excepted). The 06-19 holiday cohort = the known phantom cohort, all 14 rows VOID — disclosed, not orphaned. Late-cohort derivation reproduces exactly: 699 timely / 128 late / 7 cohorts, matching the site's exclusion list to the pick. ✅
- **Claims == data (timely, non-VOID):** picks logged 699 ✅ · graded 582 ✅ · win 30.6% → "31%" ✅ · median net −2.96 → "−3.0%" ✅ · mean net −3.58 → "−3.6%" ✅ · avg worst dip −18.96 → "−19.0%" ✅ · avg 5d-swing −6.85 → "−6.8%" ✅ · tier table exact match (A 125/−5.3, B 53/−3.1, C 195/−3.3, D 209/−3.0) ✅. Note: the tier table now leads with MEAN NET + clustered CIs, not win rate — the old P1 win-rate/mean-net mismatch is resolved.
- **Honest grading:** spot checks PW 06-09 (+5.0 = (10.40−9.72)/9.72·100−2) and GCDT 06-09 (−5.32) recompute exactly; win flags consistent; zero duplicate pick_ids in either CSV, zero regrades. ✅
- **Disclaimers:** educational + not-advice + no-broker-dealer present on index; educational/not-advice on method; not-advice/broker-dealer on disclaimer. ✅
- **Validity (six aspects):** (a) tiers presented as heat ("⚠ hot"/"○ cool") and the tier table explicitly states A does NOT beat B/C — no quality-ranking implication ✅; (b) model labelling honest: index leads with "EXPERIMENT 01 FAILED" (published Gate-1 FAIL supersedes "unvalidated"); method.html still carries "unvalidated" ✅; (c) all three Messick docs return 200 and are linked from method.html §9 ✅.

Grading forward this week: 08-03 (19, late cohort — grades for the record, excluded from headline) → grades 08-10; 08-04 (24) → 08-11; 08-05 (24) → 08-12; 08-06 (24) → 08-13; 08-07 (25) → 08-14. Plus the 6 stragglers above, which need the fix before they'll ever grade.

## 2026-08-04 — **❌ CORRECTION: 128 picks were logged after the opening bell**

**Severity: HIGH — this contradicted the site's central claim.** Found by an outside review of the public `picks.csv`, not by us. Full public write-up: `/late-cohorts.html`.

**The defect.** The daily scan is scheduled on GitHub Actions for 07:30 ET. Actions cron is documented as *best-effort*; under load it drifts. On **7 sessions** it drifted past the 09:30 ET opening auction and logged anyway: **128 picks**, 2 to 72 minutes late.

| session | picks | scan ran (ET) | vs open |
|---|---|---|---|
| 2026-06-15 | 13 | 09:32 | +2 min |
| 2026-07-06 | 16 | 10:42 | +72 min |
| 2026-07-07 | 16 | 09:33 | +3 min |
| 2026-07-09 | 21 | 10:04 | +34 min |
| 2026-07-13 | 21 | 09:34 | +4 min |
| 2026-07-27 | 22 | 09:53 | +23 min |
| 2026-08-03 | 19 | 09:57 | +27 min |

Every affected cohort is late **in its entirety** — the whole morning scan, not stragglers. The headline metric is the same-day open→close return, so a pick logged at 09:32 was scored against an opening price that had already printed. That is not a forecast.

**Root cause.** `cmd_scan` guarded against NYSE holidays and against a stale/duplicate quote feed (added after the 2026-06-19 phantom cohort) but **never checked the wall clock**. We guarded the market and the data and forgot to guard the deadline.

**Impact on published numbers.** Graded rows, excluding VOID:

| group | n | mean net | median net | win |
|---|---|---|---|---|
| as published | 596 | −2.68% | −2.72% | 30.9% |
| **timely only (corrected)** | 487 | **−3.40%** | −2.76% | 31.2% |
| late cohorts | 109 | +0.55% | −2.48% | 29.4% |

**We do NOT claim the violation flattered the record.** The mean gap is +3.95pp but the **median gap is +0.28pp**, and the entire mean difference is one position — JLHL +240.9% on 07-09. Drop it: late mean −1.67%. Drop the top three: −2.99%, indistinguishable from timely. Late-cohort medians are −4.07/−2.88/−1.10/−1.65/−2.83/−2.26, all negative and ordinary. Per Experiment 01's own lesson (delete your best trade and look again), the protocol failure is real and the contamination is not measurable. Both halves are stated publicly.

**Impact on Experiment 01 — verdict UNCHANGED.** Five of the seven cohorts fall in its window: in-window 461 graded mean −2.64%; timely-only 365 mean **−3.65%**. The published FAIL stands, by a slightly wider margin. No verdict anywhere reverses.

**Remediation (all shipped this commit):**
1. **Hard pre-open gate** — new `market_time.py`; `cmd_scan` and `cmd_scan_market` resolve now in `America/New_York` and `sys.exit` non-zero at or after **09:20 ET** for the target session. A late run writes nothing. 10-minute margin so a near miss fails loudly rather than landing by luck.
2. **Scan cron moved 07:30 → 07:00 ET** for margin. The gate is the guarantee; the cron is convenience.
3. **`today` is now derived in market time**, not the CI runner's UTC clock.
4. **Exclusion is DERIVED, not stored** — no hand-set flag. `market_time.is_timely()` (Python) and `isTimelyPick()` (index.html, dashboard.html) compute it from `published_at` × `trading_date`, so anyone can reproduce our exact exclusion set from the public CSV. Three independent implementations agree: 602 timely / 128 late / 7 cohorts.
5. **DST handled** via `zoneinfo` / `Intl` with an explicit zone — 09:30 ET is 13:30Z in summer, 14:30Z in winter; hard-coding either breaks the check for half the year. Selftest covers both directions and **gates the CI job**.
6. **Rows are NOT voided.** They stay in `picks.csv` with their outcomes. Unlike the 06-19 phantom cohort (a session that never happened), these were real scans logged late — the honest remedy is exclude-and-disclose, not delete.
7. **Every surface excludes them and says what it dropped**: landing KPI strip, Track record, `dashboard.html`, `weekly_report.py`, `hypo_eval.py`. No silent truncation.
8. **Weekly audit now checks timeliness**, so a recurrence surfaces in days rather than six weeks.

**Also corrected:** the Track record page described the headline as a 5-day grading without stating that the headline number is the **same-day open→close** and that the 5-day wait exists to measure MFE/MAE/path. Reworded.

**Process note.** This was in a file we have published for weeks. We never ran the check on our own data; a reader did. The lesson recorded for future audits: *audit the measurement apparatus, not just the measurements.*

## 2026-08-01 — Weekly verifiability audit — **✅ All claims verify**

Live site fetched same-origin from https://thepicklog.vercel.app (build `2026-07-31 18:13 ET · 0cd0ff2`); every displayed number recomputed independently from the raw CSVs. All six data checks pass and the six-aspect validity labelling is honest. One **new** data-hygiene issue found — five picks are stuck permanently ungraded by a transient-retry path that never terminates. No displayed claim is affected.

**Six data checks:**
- **1. Data served — PASS.** `/picks.csv` HTTP 200 (124,508 B, **711** rows), `/outcomes.csv` HTTP 200 (74,699 B, 588 rows = **574 graded** + 14 VOID Juneteenth placeholders). `/candidates.csv`, `/control_outcomes.csv`, `/leaderboard.json` (generated_at `2026-07-31`) all 200.
- **2. Real data shown — PASS.** Track record renders the live log — "711 picks logged" and "574 graded" match the CSVs exactly. No sample-fallback badge; the only "sample" string on-site is "out-of-sample" in the pricing block.
- **3. No silent gaps — PASS.** **38** trading dates, 2026-06-09 → 2026-07-31. Every US market weekday present; the only absence is the observed July 4 holiday (07-03), which correctly has no cohort. New sessions 07-27 → 07-31 all logged (22/24/24/24/24), so the daily scan is running loudly. No **new** holiday cohort since the 06-28 phantom fix — the 06-19 Juneteenth rows are the known, explicitly VOID-noted set.
- **4. Claims == data — PASS, exact on every figure.** Recompute vs site: picks **711**=711; graded **574**=574; win rate 30.31% → site **30%**; median net −2.72% → **−2.7%**; mean net −2.91% → **−2.9%**; avg worst dip −19.21% → **−19.2%**. Win-by-tier: A 31% (n=110), B 33% (n=42), C 34% (n=189), D 26% (n=233) — all four match. All six calibration buckets match exactly (0–44 n=231/26%/−2.6%; 45–54 n=161/34%/−3.3%; 55–64 n=41/34%/−1.6%; 65–74 n=30/33%/−4.6%; 75–84 n=24/38%/−0.6%; 85–100 n=87/29%/−3.8%). Best 5d-net **+661.2%** (DFNS, 07-22). Ledger reconciles: 574 graded + 123 pending + 14 void = 711.
- **5. Honest grading — PASS.** 0 duplicate `pick_id` in picks.csv, 0 duplicate outcome rows (no regrades), 0 orphan outcomes, **0** rows where the `win` flag disagrees with the sign of the net return. Entry = session open with a flat 2pp haircut, verified on spot checks: PW 06-09 open 9.72 → close 10.40 = +6.99% gross → **+5.0% net**; GCDT 06-09 0.693 → 0.67 = −3.32% gross → **−5.32% net**.
- **6. Disclaimers — PASS.** index: "Educational / informational use only", "Nothing here is investment advice", "We are not a broker-dealer or registered investment adviser". method.html: "Educational / informational only — not investment advice". disclaimer.html: "We are not a registered investment adviser or broker-dealer". *(Minor wording note: disclaimer.html carries the adviser/broker-dealer and not-advice language but not the literal word "educational" — it lives on index and method. Cosmetic only.)*

**Six-aspect validity (Messick):**
- **Structural — honest.** method.html states it explicitly: *"the top tier historically has the worst mean net and the deepest drawdowns — which is exactly why tiers are labelled as a heat scale, not a quality grade."* On-site tier chips read `A ⚠ hot` / `D ○ cool` — intensity, not rank. **Nowhere does the site imply higher tier = better.** Data confirms the drawdown half of the standing finding cleanly and monotonically: mean MAE by tier A **−27.3%** > B −19.7% > C −18.3% > D −16.0%.
- **Precision note on that sentence.** "Worst mean net" is not literally true on current data — A-tier mean net is −3.1% while **B-tier is −4.1%** (C −2.9%, D −2.6%). The claim errs *against* the model (self-critical, non-promotional) so it is not a validity failure, but on a site whose entire pitch is that its numbers survive checking, accuracy should cut both ways. **Suggested fix:** reword to "the top tier has the deepest drawdowns and no better net return than the bottom tier" — which the data supports exactly.
- **Content / substantive / generalizability / external / consequential — all six aspects named and addressed** in method.html, with Messick cited by name.
- **Unvalidated label — present.** method.html 2×: *"Until the data clears the bar the model is treated as unvalidated"* and *"The model is unvalidated until the sample and out-of-sample bars above are cleared."* Index carries the PROTOTYPE banner, the "we tested our own screener, it lost" framing, and the explicit "our picks as a group have lost money so far". Gate-1's external verdict (published FAIL, 2026-07-29) is rendered on `gate.html` and `experiment-01.html`, both 200.
- **Validity docs — reachable + linked.** All three return HTTP 200 and are linked from method.html §9: Messick Framework (22,455 B), Domain-Coverage Spec (7,190 B), Structural-Justification (7,071 B). `experiments.html`, `experiment-01.html`, `experiment-02.html`, `trust.html` all 200.

**⚠️ New data-hygiene issue — five picks stuck permanently ungraded (no claim affected).**
Last week's audit predicted ~123 grades landing 07-23 → 07-29 from the 07-16…07-22 cohorts. **118 landed; five did not:** `WAI` (07-16), `SLAI` (07-17), `PRPL` (07-20), `GREE` (07-21), `GREE` (07-22) — all v0.3-yf, all now well past their 5-session mark. Cause is `ignitionscan.py:433-442`: a missing price fetch is classified **transient** and the row is left ungraded "so the next run retries." For a delisted/halted/renamed ticker that fetch never succeeds, so the retry loop never terminates and the pick sits pending forever. This is honest as displayed (they show as Pending, nothing is fabricated or deleted) but it is a slow leak: the pending pool accretes un-gradeable rows that quietly dilute the "Pending (123)" figure. **Prescribed fix:** add a terminal-state guard — if a pick is still ungraded more than ~10 trading days past its `trading_date`, write an outcome row with empty metrics and a `note` (e.g. `NO DATA: price fetch unavailable N sessions past grade date`), exactly as the Juneteenth VOID rows already do, and surface those separately from genuinely-pending picks.

**Standing note (unchanged):** the 14 Juneteenth (2026-06-19) picks remain permanently ungraded with an explicit `VOID: phantom scan — NYSE closed` note and empty metrics. Correctly excluded from the 574 graded count and from every displayed statistic. The 06-28 holiday-skip fix continues to hold — no new holiday cohort has been logged since.

**Grading in the coming week:** 123 ungraded, of which **118 are gradeable** and 5 are the stuck rows above. Cohorts reach their 5-trading-day mark: 07-27 (22) ~08-03, 07-28 (24) ~08-04, 07-29 (24) ~08-05, 07-30 (24) ~08-06, 07-31 (24) ~08-07 — ~118 fresh grades landing 08-03 → 08-07. (The 5 stuck picks and the 14 Juneteenth picks will not grade.)

## 2026-07-29 — Selection and timing: both searches closed, with structural reasons

Two exhaustive negative results, logged so neither has to be re-run. Both were prompted by asking
whether anything in the log supports a *directional* claim after Gate 1 failed. Neither does — and
in both cases the reason is structural rather than "we tried and missed."

### Selection — 58 tests, nothing survives, and every apparent positive is one stock

Swept every available variable across both cohorts with ticker-clustered CIs: `price_at_screen`,
`float_shares`, `rvol`, `gap_pct`, `short_interest_pct`, `score`, plus five never previously
tested — `appearance_idx` (how many times a name had been picked before), `is_fresh` (new or
returning after a >7-day gap), `breadth` (picks that day), day-of-week, and `watch_level` — against
same-day and 5-day return, plus categorical and interaction keeps (dilution, catalyst, regime
splits, SI>=20, low breadth, dilution x regime, SI x dilution).

- **0 of 36 correlation tests survive Benjamini-Hochberg at q=0.05.** Eleven of 58 look
  significant uncorrected against **~2.9 expected by chance** — mildly elevated, with none of the
  coherent structure the H-RISK1 magnitude family showed.
- **Every apparently-positive subset collapses to a single stock (DFNS, +663% over 5 sessions).**
  Removing that one name: score top-third 5-day **+18.96% -> -5.82%** (median -20.29%); gap
  top-third **+23.98% -> -0.60%**; rvol top-third **+22.95% -> -1.68%**.
- The one candidate that briefly looked real — **"freshness"**, fresh names beating stale ones,
  negative `appearance_idx` correlation in *both* cohorts and a v0.3 spread of +5.90pp with
  CI [+1.69, +12.12] — **died on inspection.** Its positive mean is DFNS again (**+6.57% ->
  -3.86%** without it; **median -8.49%**, win rate 36%), and across v0.3's 10-day window
  `appearance_idx` largely encodes *picked early vs late in the window* — a time effect, not a
  property of the name. The v0.2 version (fresh -5.67% vs stale -10.77%) is "loses less," not
  "makes money," and is not significant.
- **Decisive criterion applied throughout:** a selection rule is only useful if what it *keeps*
  makes money in absolute terms, not merely loses less than what it drops. Only **2 of 24** tercile
  subsets beat the ~2% round-trip cost, and both are the DFNS artifact. Medians are negative
  essentially everywhere.

**Two structural reasons this is not a testing failure.** (1) **v0.2 has no choice set** — it
admits **13-16 of its 16 names every single day** (median 15/day across 30 days). You cannot select
from a set you always take in full. v0.3 does choose (top 10 of eligible) but holds only 80 graded
picks over 10 days, and the eligible-but-unpublished control pool is 32 rows, none graded until
`grade_controls.py` accrues. (2) **Every variable in `picks.csv` is a magnitude descriptor** — gap,
relative volume, float, price are all volatility/liquidity measures. **There is no directional
information in the inputs at all**, which is precisely why the model predicts range and not return
(H-RISK1). Direction in these names lives in things the log never captures: news content, order
flow, retail attention velocity, float rotation, halt dynamics, offering terms.

**Methodological rule adopted from this:** means on this data are dominated by single names, so any
future evaluation here must pre-commit to **median and trimmed statistics** — as H-SHORT1's pass bar
already requires. A mean-based screen on this dataset will find DFNS and call it an edge.

### Timing — closed at daily resolution, and for a reason that makes further search pointless

Timing was already the most-tested area (23 exit variants in `exit-study-LATEST.md`, five registered
families), and after the 2026-07-29 `exit_sim.py` fix **every one loses to simply closing same-day**.
Three timing dimensions had never been tested; all three now have been.

- **Entry timing — the decisive result, never previously examined.** Every rule to date assumes
  entry at the pick-day open. Raw one-session drift entered at successively later points (v0.2,
  n=379): d0 open->close **-0.86%**, d0 close->d1 close **-1.46%**, d1 open->close **-0.61%**,
  d1 close->d2 close **-1.46%**, d2 **-0.79%**, d3 **-0.94%**, d4 **-0.90%**, overnight-only
  **-0.79%**. **There is no entry point anywhere in the window with positive drift** — it is roughly
  **-0.9% per session, everywhere**, several individually significant. The entry is not mistimed;
  the drift is persistent across the whole window.
- **Therefore exit rules cannot fix this, as a matter of arithmetic.** An exit rule does not change
  drift; it only decides how much of it is absorbed. With negative drift at every horizon the
  optimal exit is the **shortest possible hold**, which is exactly what the corrected study reports
  (same-day close **-2.86%** net beats hold-to-5-days **-10.49%** and beats all 23 variants).
  Extended to its conclusion, the optimal timing rule is *not to enter*. No further exit rule needs
  testing at this resolution — none can exist that manufactures positive expectancy from negative
  drift.
- **Risk-normalised exits — tested and refuted.** Because a -10% stop is breached by 85% of
  top-quintile names but 56% of bottom-quintile ones, scaling stops to predicted range (per H-RISK1)
  looked promising. It is not: scaled stop at 0.4x predicted range gives **-7.37%** vs fixed -10% at
  **-7.51%** — indistinguishable, both far worse than same-day close. Scaled targets and
  target+stop combinations all land between -6.16% and -9.38%. **The risk gauge does not rescue exit
  rules**; it describes how violently the position will move while losing.
- **State-dependent exit — tested and refuted.** Exiting when a name drops off the screen returns
  **-10.29%** (v0.2) and **-3.62%** (v0.3), both worse than doing nothing.

**Why "if it's up 20%, sell" feels like it should work.** The median pick touches **+9.1%** at some
point within five sessions, so most of them *do* rise. Capping fails anyway because reaching a
target is not random — the names that get there are disproportionately the ones that would have run
further, so the rule caps winners while retaining full downside. Observed exactly: target +10% gives
a 44% win rate at -6.2% net, and target +5% gives a **67% win rate at -4.4% net**. **A rule that
raises the win rate while lowering expectancy is the signature of this trap** (PRINCIPLES P4).

**The one frontier left open, honestly labelled: intraday.** All of the above is daily-bar
resolution, so when a pick touches +9.1% we cannot tell whether that happened in the first thirty
minutes or on day four. If the spike is concentrated near the open, an intraday rule would be a
different object from anything tested here. That is a **data gap, not an analysis gap** — it needs
minute-level capture the project does not collect, and intraday microcap execution costs run well
above the 2% haircut used throughout, so the bar is higher than it appears. Not registered; recorded
as the only surviving timing question.

**Net: selection and timing are both closed at current data and resolution.** The project's one
established predictive relationship remains H-RISK1 (magnitude, not direction), registered forward
the same day.

## 2026-07-29 — Follow-up: the model predicts MAGNITUDE, not direction — **H-RISK1/H-RISK2 registered**

Same-day follow-up to the Gate-1 verdict. Every one of the 33 registrations to date asked whether
the model predicts **profit**; none asked whether it predicts anything else. It does.

**Finding.** The composite score is a replicated predictor of how violently a name moves, while
carrying essentially no information about which way. Mean |rho| across the tested family:
**0.258 for magnitude** (drawdown depth, total range, upside excursion) vs **0.072 for direction**
(same-day and 5-day signed return). Ticker-clustered: v0.2 (n=444) score→|MAE| **+0.206**,
score→range **+0.277**, score→same-day return **+0.004 (ns)**; v0.3 (n=80, a disjoint 67-ticker
universe) **+0.320**, **+0.440**, **−0.054 (ns)**.

**Stress tests it survived.** (1) Replication across two universes built differently. (2) A
within-day test that differences out the market — ranking picks against each other on the same
morning: score→range mean rho **+0.255**, positive on **77% of 30 days**, p=0.0001, while
score→same-day return is rho +0.010, p=0.78. (3) Benjamini–Hochberg across **26 tests** — 10
survive at q=0.05, the top 8 all magnitude, and the four worst p-values in the whole family
(0.63/0.70/0.78/0.94) are all score→direction. (4) An out-of-time split: score→|MAE| **+0.149
early → +0.328 late**, both significant — it strengthened. (5) A partial correlation controlling
for price level, the obvious confound: +0.206→+0.196 and +0.440→+0.443, essentially unmoved.
Also: for risk the four-factor composite **beats every one of its own inputs** on v0.2 (score
+0.206 vs rvol +0.123, float +0.127, price −0.136, gap −0.029) — the opposite of its behaviour
for return, where H-STR3 finds it adds nothing over gap alone.

**Usable as a gauge.** v0.2 score quintiles: P(drawdown ≥20%) runs **20.2% → 48.3%** (2.4×) and
P(≥35%) runs 4.5% → 18.0% (4×). Honest caveat: Q2–Q4 are a plateau, so it is a usable gauge, not
a precision instrument.

**Why H-F4 ("skip hot tiers") missed this.** Tiers A+B are only **11.7%** of v0.2 picks, so
removing them barely moves a mean — the filter had almost no power by construction, which is
exactly the Δ +0.1pp null it returned. The signal is **continuous**; the filter was **binary and
applied to a rare category**. In v0.3 the same labels cover **97.5%** of picks, so the identical
filter is meaningless in the opposite direction — the cohort-incomparability problem registered
today as H-STR3.

**What this is NOT — registered in advance so a confirmation cannot be oversold.** This is
substantially **volatility persistence**, a long-documented regularity; the score is built from
gap and relative volume, both volatility measures, so it *should* work. It is **not alpha**, it is
**not tradeable** (magnitude without direction needs options, and options on floats this thin are
absent or unusably wide), and it **does not reopen Gate 1**, which remains failed. It is also
post-hoc, which is why it now has a forward window.

**Registered as H-RISK1 (magnitude-not-direction) and H-RISK2 (calibration), batch #6, frozen
2026-07-29, with `risk_eval.py` shipped alongside** so they cannot become orphans like the six
registered-but-never-computed hypotheses this week's audit turned up. H-A2, H-STR3-B and H-SIZE1
were drafted and deliberately left unregistered; that decision is recorded in HYPOTHESES.md so
they cannot be quietly registered later after more data has been seen.

**Why register something expected to pass.** A record containing only refutations is externally
indistinguishable from a broken instrument that returns "no" to everything. A pre-registered
confirmation, run through the same clustering and multiplicity discipline as the failures, is what
demonstrates the apparatus **discriminates** rather than merely rejects.

## 2026-07-29 — Gate-1 external-validity verdict — **❌ FAIL (pre-registered null confirmed)**

The pre-registered external-validity gate reaches its verdict. Evaluated on `leaderboard.json`
(generated 2026-07-29), recomputed by `hypo_eval.py` and cross-checked against the raw CSVs.
Publication was due 2026-07-27 and is recorded here on 07-29; the data pipeline was continuous
and unaffected throughout.

**Verdict: the exit edge did NOT survive out-of-sample. Gate 1 FAILS.**

- **H-EX1 (+10% limit exit) — refuted, and refuted in the negative direction.** n_post = 309;
  avg net/trade **−5.9%** vs same-day-close baseline **−2.9%**; **Δ −3.0pp**; pooled 95% CI
  **[−4.4, −1.5]**; cluster CI **[−6.0, −0.6]** (both exclude zero); effective N = **16 names**,
  **5/16** favor the rule (no name-majority); stability **stable**, 5.1 weeks live. The rule does
  not merely fail to beat the same-day close — it loses to it significantly, and the loss survives
  the H-IND1 ticker-clustering correction.
- **Sign history — why pre-registration was the whole point:** **+1.7pp (n=30) → −2.1pp (n=200) →
  −3.0pp (n=309)**. The in-sample read was +8% median. The forward sign inverted and then
  stabilised as n grew. An unregistered version of this project would have shipped the +1.7pp.
- **Selection filters (H-F1–F4, H-CLEAN) — no edge.** All mature (n 214–317, 5.3 weeks) and all
  Δ between −0.1 and +0.1pp with every pooled and cluster CI straddling zero.
- **v0.3 exit family — no better.** H-V3-EX5 (+10% target / −20% stop) is significantly negative
  (n_post 61, Δ **−6.5pp**, CI [−10.8, −2.3], cluster CI [−10.0, −2.8], 15/54 names favor).
  H-V3-EX1/EX2/EX3/EX4 remain **immature** (`stability: building`, 2.3 weeks) — their third
  consecutive weekly snapshot lands with the **2026-08-01** report.
- **Multiplicity, stated plainly:** across 11 live rules there are 6 positive point estimates
  against **5.5 expected by chance**, and the only 2 results clearing significance are both
  **negative**. That is the signature of no effect.

**Decision (MONETIZATION-GATE.md): Gate 1 FAILED → No-Go.** Gates 2–4 are not opened. ThePickLog
remains a personal, transparent research instrument. The verifiable record — including this
published null — is the artifact. This is the process working exactly as designed: it stopped us
selling noise.

**Scope of the verdict (do not over-read it either).** This refutes *this screen's* exit rule and
current selection filters on the graded record to date. The whole live log spans 2026-06-09 →
2026-07-29, so per PRINCIPLES P5 the honest statement is *no edge in this screen, at this N, in
this regime* — not that no edge could ever exist.

**Two corrections shipped alongside this verdict (both found while auditing it):**

1. **`exit_sim.py` was inflating every bar-priced exit rule — fixed.** The exit study reported the
   same-day-close baseline as **+8.0%** avg net when the true value is **−2.9%**. Cause: for the 65
   graded picks predating grade-time path capture, the study **re-fetched daily bars live**. A
   re-fetch returns *split-adjusted* prices while `entry_open` was recorded *unadjusted* at grade
   time, so a single reverse split injects a four-figure return — which inflated the mean of every
   rule that exits at a bar price (same-day close, hold-to-5d, day-N close, both trailing rules,
   H-EX5a/b, H-EX7) while leaving target/stop rules (whose exit price is capped at the level)
   untouched. That is why the defect looked selective. The re-fetch fallback contradicted
   PRINCIPLES P1 (`paths.csv` is captured once and never re-pulled) and has been removed: the study
   now replays **only** the append-only grade-time record, and every pick must additionally
   reconcile — `bars[0]` must reproduce the stored `ret_open_close_net` to within 0.05pp or the pick
   is dropped and counted. **Effect: n 399 → 379 (65 excluded, 0 unreconciled), same-day close now
   reads −2.9% and equals `outcomes.csv` by construction, and every ⭐ marker disappears — with
   correct data, no exit rule in the study beats the same-day close.** This matters beyond the
   report: MONETIZATION-GATE **Gate 2 is defined on the `exit_sim.py` path-walked number**, so the
   gate's own reference metric had been untrustworthy, and three arms were spuriously starred.
2. **The "float-dominated" structural claim was wrong — corrected.** The validity write-ups stated
   that because the .35 rvol sub-score is near-inert (81% of picks below 10), the composite is
   "effectively float-dominated." The premise holds (84% below 10 on current data) but the
   conclusion inverts the truth. On the v0.2 cohort `float_score` is **almost perfectly constant
   (mean 99.92, sd 0.26)** and `price_score` is **exactly constant (sd 0.00)**, because a fixed
   16-name ultra-low-float universe maxes both out — so **40% of the nominal weight (float .30 +
   price .10) cannot affect the ranking at all**, contributing **0.0%** of score variance. The live
   inputs are rvol (54.8% of variance) and gap (45.2%), and by rank correlation the score is
   **gap-dominated**: ρ(score, gap) **+0.925** vs ρ(score, rvol) **+0.576** vs ρ(score, float)
   **+0.081**. Rvol is not inert so much as *rarely activated but decisive when it fires*; **float
   is the dead input.** Corrected in the empirical-studies and §15 dossier docs.
   **New structural finding from the same check:** the composite measures *different things in the
   two cohorts*. On v0.3 (market-wide) float becomes live and rvol takes over — variance shares
   rvol **66.0%** / float **26.4%** / gap **7.6%**, rank correlations rvol **+0.738** / float
   **+0.529** / gap **+0.395**. So the A–D tier scale is **not comparable across cohorts**, which
   also explains why v0.3 is ~83% tier A. Registered forward as **H-STR3**.

## 2026-07-22 — Weekly verifiability audit — **✅ All claims verify**

Manual functional-test run of the rewritten audit workflow (log-primary delivery + commit/push + issue-on-failure), executed off the Saturday cadence. Live site fetched same-origin from https://thepicklog.vercel.app; every value recomputed from the raw CSVs. All six data checks pass and the six-aspect validity labelling is honest.

**Six data checks:**
- **1. Data served — PASS.** `/picks.csv` HTTP 200, `/outcomes.csv` HTTP 200, both non-empty (543 picks / 406 graded).
- **2. Real data shown — PASS.** Track record renders the live log; "543 picks logged" matches the CSV exactly. Only "sample" string on-site is "out-of-sample" (pricing), not a data fallback.
- **3. No silent gaps — PASS.** 31 trading dates, 2026-06-09 → 2026-07-22; new sessions 07-20/07-21/07-22 all present, so the daily scan is running loudly. Only absent weekdays are Juneteenth (06-19) and observed July 4 (07-03) — both holidays.
- **4. Claims == data — PASS.** Recompute vs site: picks 543=543; blended win rate 31.5% → site **32%**; median net −2.47% → **−2.5%**; avg worst dip −18.4% = **−18.4%**; best 5d-net **+170.5%**. Win-by-tier: A 29.8% (n=57), B 44.4% (n=27), C 35.0% (n=143), D 27.4% (n=179).
- **5. Honest grading — PASS.** Spot-checked PW/GCDT/NCT: 2% haircut applied exactly, win = sign of same-day net on every row, 0 duplicate pick_ids (no regrades).
- **6. Disclaimers — PASS.** Educational, "not investment advice," and "not a broker-dealer" all present.

**Six-aspect validity (Messick):**
- **Structural — honest.** Tiers presented as intensity/heat, not quality; no "higher tier = better" wording. Data confirms the standing finding more strongly than ever: A-tier has the **worst** mean 5d-net (−15.3%) of all four tiers (B −6.0%, C −7.5%, D −8.1%).
- **Unvalidated label — present** on index and method (2× each). Gate-1 external verdict correctly deferred to the 2026-07-27 task; not rendered here.
- **Validity docs — reachable + linked.** All three return HTTP 200 and are linked from method.html §9: Messick Framework, Domain-Coverage Spec, Structural-Justification.

**Minor note (no claim affected):** the 14 Juneteenth (2026-06-19) picks remain permanently ungraded (market closed, empty entry). Correctly excluded from the 406 graded count. The 07-03 holiday correctly has no cohort, so the phantom-cohort fix is holding for new dates.

**Grading in the coming week:** 137 ungraded. Recent cohorts reach their 5-trading-day mark — 07-16 (26) ~07-23, 07-17 (24) ~07-24, 07-20 (25) ~07-27, 07-21 (22) ~07-28, 07-22 (26) ~07-29 — ~123 fresh grades landing 07-23→07-29. (The 14 Juneteenth picks will not grade.)

## 2026-07-18 — Weekly verifiability audit — **✅ All claims verify**

Live site checked directly (fetched same-origin from https://thepicklog.vercel.app). All six data checks pass and the six-aspect validity labelling is honest. One minor data-hygiene note (holiday-orphaned picks), no claim is affected.

**Six data checks:**
- **1. Data served — PASS.** `/picks.csv` HTTP 200 (81.6 KB, 470 rows), `/outcomes.csv` HTTP 200 (44.8 KB, 347 rows). Both non-empty.
- **2. Real data shown — PASS.** Track record renders the live log ("this page re-derives from them"; "Live data — quotes pulled from Financial Modeling Prep"). The only "sample" string on the page is "out-of-sample," not a sample-fallback badge.
- **3. No silent gaps — PASS.** 28 distinct trading dates, 2026-06-09 → 2026-07-17. Every US market weekday present; the only absences are Juneteenth (06-19) and the observed July 4 holiday (07-03). No weekday silently missing.
- **4. Claims == data — PASS.** Recomputed from the raw CSVs: 470 logged / 333 graded / win rate 33.9% → site shows 470 / 333 / **34%** (match). Best 5d-net = **+170.5% (CUPR)**. Win-rate-by-tier: A 30.3% (n=33), B 55.0% (n=20), C 36.2% (n=127), D 30.1% (n=153) — reconciles to the graded set.
- **5. Honest grading — PASS.** Spot-checked 4 rows across the file (PW, NCT, MASK, PTLE): entry = pick-day open; 2% cost haircut applied exactly (`ret_open_close_net == (close−open)/open×100 − 2.0` within rounding); win column = sign of net return on every checked row; no duplicate pick_ids (no regrades).
- **6. Disclaimers — PASS.** Educational, "not advice," and "not a broker-dealer" all present.

**Six-aspect validity (Messick):**
- **Structural — honest.** method.html states plainly: "the momentum tiers rank intensity (and drawdown), not forward return — the top tier historically has the worst mean net and the deepest drawdown." This week's data confirms it: A-tier has the **worst** mean 5d-net (−10.8%). No "higher tier = better" claim anywhere.
- **Unvalidated label — present.** "Until the data clears the bar the model is treated as unvalidated." Gate-1 external verdict correctly deferred (owned by the 2026-07-27 task; not rendered here).
- **Validity docs — reachable + linked.** All three referenced from method.html §9 and return HTTP 200: Messick Framework, Domain-Coverage Spec, Structural-Justification (plus Empirical-Validity-Studies and Validity-Dossier-UG15 also linked).

**Minor note (no claim affected):** 14 picks carry `trading_date 2026-06-19` (Juneteenth — market closed), so they can never grade and sit permanently in the ungraded pool. They're correctly excluded from the 333 graded count and don't touch any published number, but worth checking why the scan logged a holiday cohort.

**Grading in the coming week:** 137 picks currently ungraded. The recent cohorts reach their 5-trading-day mark next week — 07-13 (21 picks) ~07-20, 07-14 (26) ~07-21, 07-15 (26) ~07-22, 07-16 (26) ~07-23, 07-17 (24) ~07-24 — ~123 fresh grades landing 07-20→07-24. (The 14 06-19 holiday picks will not grade.)

## 2026-07-06 — First six-aspect validity audit (Messick) — **⚠️ 1 fail, 5 partial/absent (all labeled)**

New audit dimension per `PRINCIPLES.md §3 item 5`: each of Messick's six aspects of construct
validity is either backed by stranger-reproducible evidence or explicitly labeled *unvalidated*.
Standing rubric: `ThePickLog-Validity-Framework-Messick-2026-07-06.md`. This first run establishes the
baseline verdicts; nothing here contradicts the North Star — every verdict below is reproducible from
the committed CSVs and code.

- **Content — Partial.** Domain now written down (`ThePickLog-Domain-Coverage-Spec-2026-07-06.md`):
  the score samples 4 of ~15 domain drivers, all from 2 of 7 families. Momentum-only
  **underrepresentation** is labeled, not hidden. Technical quality (point-in-time capture) solid.
- **Substantive — Partial.** Process model (spike→fade) + `exit_sim.py` fills-fidelity check exist;
  rival mechanisms not yet discriminated. No unvalidated claim on the site.
- **Structural — FAIL for the quality interpretation (backed & reproducible).** Monotonicity check on
  165 graded rows (`ThePickLog-Structural-Justification-2026-07-06.md`): tier ordering is
  non-monotonic on return (top tier A worst mean net −4.59%; B best) and monotonic on drawdown the
  wrong way (A −24.7% MAE deepest → C −16.2% shallowest — Finding A confirmed). **Action:** re-label
  A–D as an intensity/heat scale, not a quality ranking. Also corrected: true tier cutpoints are
  **75/60/45** (not the 90/75/50 an earlier inventory recorded) — verified against `tier_of()`.
- **Generalizability — Partial.** Machinery Established (pre-registration, OOS windows, `paths.csv`,
  haircut, min-n gates); evidence thin — single ~18-day regime. `market_regime` captured but not yet
  a promotion gate. Model labeled *unvalidated* everywhere, so no over-claim.
- **External — Absent-to-date (honestly labeled).** 0/6 hypotheses significant; H-EX1 Δ +1.7pp
  (CI [−3.2,+5.8], n=30), Bayesian P(beat)≈4%. Criterion validity unsupported so far. Gate-1 verdict
  fires **2026-07-27** and will be published either way.
- **Consequential — Partial.** Safeguards active (unvalidated labels, no monetization pre-gate, null
  publishing, haircut, gap-through warning, North Star). Pending: written intended-use/misuse +
  cost-of-error note, and a **reflexivity monitor** (does publishing move the thin-float name?).

**Net:** no aspect makes an unbacked on-site claim; the one hard **FAIL** (structural) is a labeling
defect with a concrete, shippable fix. External validity remains the open question the whole project
is gated on. Re-audit these six alongside the weekly verifiability run.

---

## 2026-06-28 — Resolution of the 06-27 finding (Juneteenth phantom cohort) — **✅ Fixed**

The market-holiday issue flagged below is resolved before the affected rows could grade (~06-29).

**Verified phantom:** all **14** picks dated **2026-06-19** (Friday, Juneteenth, NYSE closed) carry
`price_at_screen` **byte-identical to the 2026-06-22 session** (and *not* to the true prior session
06-18). Confirmed stale/duplicate quotes — not a real screen. None had graded yet (0/14).

**Fix 1 — voided the cohort (immutability-respecting).** Rather than delete the immutable picks
rows (they stay as evidence the scanner misfired), appended a terminal **VOID** outcome for each of
the 14: blank returns/win + an explanatory `note`. Effect: they are now "resolved" (the grader skips
them — 0 of the 06-19 cohort remain pending, so the ~06-29 run cannot grade them off a bogus open),
and every performance stat already filters on non-empty return, so they are **excluded from all
metrics**. `weekly_report.py` §1 now reports them as a separate **voided** count (106 graded / 74
pending / 14 voided). Integrity checks still pass.

**Fix 2 — scanner guard (so it can't recur).** `ignitionscan.py` `cmd_scan` now (a) skips known
**NYSE_HOLIDAYS** as a clean no-op (logs nothing, exit 0), and (b) has a source-agnostic
**stale/duplicate-quote backstop**: if ≥80% of the day's quotes are byte-identical to the most
recent logged session (the closed-market/frozen-feed signature), it fails loudly and logs nothing.
The backstop is what catches anything the calendar misses (future years, half-days, feed outages).
Both tested offline.

---

## 2026-06-27 — Weekly verifiability audit — **⚠️ Issues found (1)**

Every claim the live site *displays* verifies exactly against the raw CSVs. One data-hygiene issue: a scan ran on a market holiday. Audit ran clean via Chrome (last week's tooling block is resolved).

**✅ What verified**
- **Data served:** `/picks.csv` and `/outcomes.csv` both HTTP 200, non-empty — 194 picks, 106 graded rows.
- **Real log, not sample:** Track record renders "Pulled live from the public pick log — 194 picks across 14 trading days (2026-06-09 → 2026-06-26)" with real WIN/MISS/pending rows. No sample fallback.
- **Claims == data (all match):** picks 194 ✓ · graded 106 ✓ · win rate 37% (recomputed 36.8%) ✓ · median net −3.0% (−2.96) ✓ · mean net −2.8% (−2.81) ✓ · avg worst dip −18.0% (−17.96) ✓ · avg 5d swing −5.4% (−5.35) ✓ · Best Net +20% (best same-day 19.9%) ✓.
- **Win-rate by tier — exact:** A 33% (n=9) · B 56% (n=9) · C 41% (n=41) · D 30% (n=47).
- **Honest grading:** 106/106 graded rows reproduce from entry=pick-day open, (close−open)/open − 2% cost; win = positive net. 0 sign mismatches, 0 duplicate pick_ids, 0 missing entry_open.
- **Disclaimers present:** educational/informational, not advice, not a broker-dealer, not affiliated with Buffett — all on Overview and Track record.

**⚠️ Issue — scan ran on a market holiday (2026-06-19, Juneteenth, NYSE closed)**
No trading weekday is *missing* (all 14 in 06-09→06-26 present). But 2026-06-19 is Juneteenth — NYSE was closed — yet 14 picks are logged that day, and their `price_at_screen` values are **byte-identical to the 06-22 session** (stale/duplicate quotes). The scan did not fail loudly on a closed market; it produced a phantom screen. These rows are still **pending** (ungraded), so no displayed performance stat is corrupted *yet* — but they will hit the 5-day grading mark ~06-29 and would grade off a bogus 06-19 "open." **Fix before then:** void/remove the 06-19 cohort, and add a US-market-holiday skip (or a "fail loudly on stale/duplicate quote" guard) to the scanner so a closed day produces no log rather than a copy of the next session.

**Grading in the coming week:** graded through the 06-18 cohort. Reaching the 5-trading-day mark next: **06-19 cohort ~06-29** (the anomalous rows — void first), **06-22 ~06-30**, **06-23 ~07-01**.

## 2026-06-22 — Weekly verifiability audit — **⚠️ COULD NOT RUN (tooling, not site)**

The audit could not be completed this week because the live site was unreachable from the audit environment. This is an environment/tooling failure — **it is NOT evidence that the site is broken.** No live check (CSV fetch, Track-record render, claims==data, grading) could be performed, so nothing is certified this week.

**What blocked it:**
- Chrome browser tool offline — 8+ retries, "Claude in Chrome is not connected." This is the path prior audits used to reach the live site.
- `web_fetch` is provenance-gated: it only fetches URLs that appeared in an actual user chat message; the scheduled-task URLs don't qualify, so `/picks.csv` and `/outcomes.csv` returned "URL not in provenance set."
- WebSearch doesn't return the site or raw CSVs.
- curl/wget intentionally not used (prohibited as a web_fetch workaround).

**Why the local clone can't substitute:** `~/Documents/AMD Ventures/stock screener/ignitionscan` is 1 unpushed local commit ahead of origin/main (HEAD b5be38a vs origin d4aa3ac), has **no outcomes.csv** at all, and its picks.csv only runs through 2026-06-15. It can't verify what a stranger sees on the live site today.

**To unblock next run (any one works):** open Chrome with the Claude extension signed in before the scheduled time; or run the audit interactively so the live URLs enter the chat provenance; or add a permitted server-side fetch path for the two static CSVs.

**Upcoming grades (UNVERIFIED — from last week's 06-16 snapshot, not today's live data):** as of 06-16 only the 06-09 cohort (13 picks) was graded. On a 5-trading-day mark the 06-10 cohort grades ~06-17, 06-11→~06-18, 06-12→~06-19, 06-15→~06-23, 06-16→~06-24 — so several cohorts should have graded by now; confirm on the next successful run.

## 2026-06-16 — First-grades integrity check — **PASS**

Scan resumed, grades landed, and the live Track record matches the data. Claims == data.

**1. picks.csv — 200, scan resumed, no weekday gap.**
HTTP 200. 78 picks across 6 trading days (2026-06-09 → 2026-06-16). 6-15 (Mon) and 6-16 (Tue) both present, so the scan resumed cleanly. Every US market weekday in the window is present (6-09 Tue, 6-10 Wed, 6-11 Thu, 6-12 Fri, 6-15 Mon, 6-16 Tue). Note: 2026-06-13 is a **Saturday** (6-14 Sunday) — correctly no scan; the flagged "6-13 miss" doesn't apply because 6-13 was never a trading day. No gaps.

**2. outcomes.csv — exists, grader ran.**
HTTP 200. 13 graded rows = the full 2026-06-09 cohort, which reached the 5-trading-day grading mark. Grader confirmed running.

**3. Live Track record — REAL log, not the sample fallback.**
"Pulled live from the public pick log — 78 picks across 6 trading days." The only "sample" string on the page is a prototype disclaimer ("Educational sample for development hand-off"), not a fallback badge. Headline: 78 logged / 13 graded / **Win rate 38%** / median net -2.5% / mean net -2.2% / avg worst dip -18.3%. Win-rate-by-tier populates: A 50% (n=2), B 33% (n=3), C 40% (n=5), D 33% (n=3).

**4. Recomputed win rate matches.**
Independently from outcomes.csv: 5 wins / 13 graded = **38.5%** → site rounds to 38%. MATCH. Tier counts reconcile exactly to the 6-09 cohort (A 2, B 3, C 5, D 3 = 13).

**5. Methodology spot-check — clean.**
- Entry = pick-day open: grader uses the trading_date bar's Open; all 13 entry_open > 0.
- 2% cost haircut applied: verified all 13 rows satisfy ret_open_close_net == (close − open)/open × 100 − 2.0 within rounding (max diff < 0.005).
- Win = positive net return: win column matches sign of ret_open_close_net on all 13 rows (0 mismatches) — not an "ever touched +20%" definition.
- No regrades: 0 duplicate pick_ids.

**Most important fix:** None blocking. Minor housekeeping — the local git clone is stale (no outcomes.csv locally; local picks.csv only to 6-15), but the live/remote is correct, so this is a working-copy nit, not a product issue. `git pull` to resync the local clone when convenient.
