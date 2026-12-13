# ThePickLog — forward-log report · 2026-12-13

Auto-generated weekly from the immutable pick log (picks.csv / outcomes.csv). No predictions; this is the public record summarized. Not investment advice.

> **Excluded from every figure below: 105 picks across 7 cohorts that were logged at or after their own session's open** and therefore scored against a price that had already printed (`2026-06-15 (13), 2026-07-06 (16), 2026-07-07 (16), 2026-07-09 (16), 2026-07-13 (16), 2026-07-27 (14), 2026-08-03 (14)`). The rows stay in picks.csv; the exclusion re-derives from `published_at`. See AUDIT_LOG.md 2026-08-04.

## 1. Maturation

- **1426 picks** logged across **116 scan days** (2026-06-09 → 2026-12-11); ~26.4 weeks live.
- **1326 graded**, **74 pending**, **14 voided** (phantom/holiday rows — excluded from every stat below) (grading runs at 5 trading days).
- Toward the pre-billing gate (~8 wks of graded record): **~8.0 / 8 weeks**.

## ⚠️ One-stock sensitivity

Some averages below are carried by a single pick. The pick is real and stays in every figure; each such mean is marked with a numbered † and the figure without it is given here. Read the median, which one pick cannot move, as the headline.

- †1 **JAGX 2026-09-22** (+1116%) carries 20 averages marked †1, including all picks, open→close: **-2.0%** with it, **-2.9%** without. Across all 20, the figure without it runs -3.0% to -2.5%.
- †2 **NCT 2026-11-12** (+687%) carries the Only A/B (the hot names) average: **-5.7%** with it, **-10.6%** without.
- †3 **one pick** (+1116%) carries 2 averages marked †3, including exit batch #2 arm: **-2.0%** with it, **-2.9%** without. Across all 2, the figure without it runs -2.9% to -2.9%.
- †4 **one pick** (+1145%) carries 2 averages marked †4, including exit batch #2 arm: **-2.8%** with it, **-3.7%** without. Across all 2, the figure without it runs -3.7% to -3.7%.

## 2. Realized performance (graded picks)

- **Win rate:** 31%  (413/1326 positive net, open→close).
- **Open→close net:** median -2.5%, mean -2.0% †1.
- **5-day net:** median -7.1%, mean -6.9%.
- **Drawdown (MAE 5d):** median -12.4%, worst -84.9%.
- **Catastrophic-rug rate (MAE < -30%):** 15%.

## 3. By momentum tier (forward, out-of-sample)

| tier | n | win% | median net | median MAE |
|---|---|---|---|---|
| A | 56 | 44% | -2.0% | -26.1% |
| B | 91 | 27% | -6.0% | -19.8% |
| C | 588 | 35% | -2.3% | -12.3% |
| D | 617 | 27% | -2.4% | -10.5% |

## 4. Finding A check — does hotter momentum = deeper drawdown? (live log)

- High tier (A+B): n=143, median MAE -23.3%, rug 33%.
- Low tier (C+D): n=1183, median MAE -11.5%, rug 13%.
- Backtest said A/B draw down deeper. Live log so far: **HOLDS (A+B deeper)** (small N — directional only).

## 4b. Would following the screen have paid? (personal reality check)

Equal-weight, every graded pick held to the 5-day close, net of the 2% cost haircut (an honest 'if I'd taken them all' proxy — not advice):

| strategy | n | avg net/trade | median | win% |
|---|---|---|---|---|
| Take every pick | 1326 | -6.9% | -7.1% | 27% |
| Skip A/B (Finding-A rule) | 1183 | -7.0% | -6.5% | 27% |
| Only A/B (the hot names) | 143 | -5.7% †2 | -15.7% | 24% |

Skipping the hot A/B names changes avg net/trade by **-0.1pp** vs taking everything — no edge from the filter yet (small N, directional).

## 4c. Pre-registered filters (tracking vs HYPOTHESES.md)

Each filter **skips** some picks; we want the kept subset to beat baseline on avg net/trade. Registered 2026-06-22 from an in-sample cut — only **post-2026-06-22** picks are the honest test. Both windows shown; judge on the post-registration column as it grows.

| filter | all-time | | | post-reg (out-of-sample) | | |
|---|---|---|---|---|---|---|
| | n | win% | avg net | n | win% | avg net |
| Baseline (all picks) | n=1326 | 31% | -2.0% †1 | n=1219 | 31% | -2.0% †1 |
| H-F1 skip <$1 | n=1070 | 31% | -1.8% †1 | n=981 | 30% | -1.8% †1 |
| H-F2 skip float≥3M | n=1153 | 32% | -1.7% †1 | n=1062 | 32% | -1.7% †1 |
| H-F3 skip gap≥+20% | n=1298 | 31% | -2.0% †1 | n=1197 | 30% | -2.0% †1 |
| H-F4 skip A/B (Finding A) | n=1183 | 31% | -1.7% †1 | n=1097 | 31% | -1.7% †1 |
| H-CLEAN (all filters) | n=888 | 32% | -1.3% †1 | n=823 | 31% | -1.2% †1 |

**H-SI — short-interest cut (open question, two-sided):**
- SI ≥ 20%: n=110, win 35%, avg -2.3%   ·   SI < 20%: n=1164, win 30%, avg -2.0% †1  (graded picks carrying short interest: 1274)

_Exit-rule study: see reports/exit-study-LATEST.md (in-sample, exploratory)._

## 4d. Pre-registered exit rule — H-EX1 (the candidate edge)

Registered 2026-06-23. The screen finds names that **spike then fade**; H-EX1 tests whether a disciplined target monetizes the spike. Rule: rest a **+10% limit** over the 5-day hold — if the 5-day high reaches it, realize **+8% net**, else exit at the 5-day close. Judged on **avg net/trade** vs the current same-day-close exit, on **post-2026-06-23** picks. Median/win% secondary.

| arm | n | win% | avg net | median |
|---|---|---|---|---|
| _all-time (in-sample context, NOT the test)_ |  |  |  |  |
| Same-day close (baseline) | n=1326 | 31% | -2.0% †1 | -2.5% |
| H-EX1 +10% target | n=1326 | 50% | -4.6% | -0.3% |
| _post-registration (the honest test)_ |  |  |  |  |
| Same-day close (baseline) | n=1204 | 31% | -2.0% †1 | -2.5% |
| H-EX1 +10% target | n=1204 | 49% | -4.6% | -1.0% |

- Post-registration expectancy delta (H-EX1 − baseline): **-2.7pp** on n=1204. ⚠️ **One stock drives this:** without JAGX 2026-09-22 (+1116%) the delta is **-1.7pp**.
- ⚠️ Fills assumed exactly at +10%; thin-float gap-through means real fills are worse (see HYPOTHESES.md H-EX1 slippage caveat). `exit_sim.py` walks the daily path as the rigorous cross-check.

## 4e. Pre-registered exit rule — H-EX2 (does a stop add value?)

Registered 2026-06-24. H-EX1 monetizes the spike but ignores the fat left tail (median MAE ≈ −16%, 17% rug rate). H-EX2 pairs the **+10% target with a −20% disaster stop** (first level the daily path touches wins; conservative same-day tie → stop first). Judged on **avg net/trade vs H-EX1 (target alone)** on **post-2026-06-24** path-bearing picks; same-day-close is the secondary baseline.

| arm | n | win% | avg net | median |
|---|---|---|---|---|
| _all-time, path-bearing (in-sample context, NOT the test)_ |  |  |  |  |
| Same-day close (baseline) | n=1274 | 31% | -2.0% †1 | -2.5% |
| H-EX1 +10% target | n=1274 | 49% | -4.8% | -1.1% |
| H-EX2 +10% target / −20% stop | n=1274 | 46% | -4.3% | -3.0% |
| _post-registration, path-bearing (the honest test)_ |  |  |  |  |
| Same-day close (baseline) | n=1189 | 31% | -1.9% †1 | -2.5% |
| H-EX1 +10% target | n=1189 | 49% | -4.6% | -1.1% |
| H-EX2 +10% target / −20% stop | n=1189 | 46% | -4.2% | -2.9% |

- Post-registration expectancy delta (H-EX2 − H-EX1): **+0.4pp** on n=1189 path-bearing picks. Positive ⇒ the stop earns its keep; a null/negative keeps H-EX1 stop-less.
- ⚠️ Thin-float names **gap through stops**; the 2% haircut doesn't model gap-through, so realized H-EX2 (esp. the stop arm) would be **worse** than shown (HYPOTHESES.md H-EX2 caveat).

## 4f. Pre-registered exit batch #2 — H-EX3..H-EX9

Registered 2026-07-02 (HYPOTHESES.md, seven hypotheses frozen together). **Family-wise honesty note: with this many arms, one can beat baseline by luck.** The batch is a *ranked screen*, not seven independent claims — a winner must beat its baseline on avg net/trade, hold direction across ≥3 consecutive weekly snapshots, and survive as n grows; prefer the simplest rule among ties. Only **post-2026-07-02** picks are the test; directional until n≥30 per arm. Slippage caveat as H-EX1/H-EX2 (fills assumed at level; thin floats gap through — any edge <~+1pp is noise).

**(i) Arms evaluable from the graded log (target fills read off `mfe_5d`):**

| arm | all-time | | | post-reg (the test) | | |
|---|---|---|---|---|---|---|
| | n | win% | avg net | n | win% | avg net |
| Same-day close (baseline) | n=1326 | 31% | -2.0% †1 | n=1100 | 30% | -1.9% †1 |
| 5-day close (baseline) | n=1326 | 27% | -6.9% | n=1100 | 26% | -7.0% |
| H-EX1 +10% target (reference) | n=1326 | 50% | -4.6% | n=1100 | 48% | -4.9% |
| H-EX3 +5% target | n=1326 | 68% | -3.9% | n=1100 | 67% | -4.2% |
| H-EX3 +15% target | n=1326 | 39% | -5.6% | n=1100 | 37% | -6.0% |
| H-EX3 +20% target | n=1326 | 35% | -5.8% | n=1100 | 33% | -6.3% |
| H-EX6 half at +10%, half to 5d close | n=1326 | 37% | -5.7% | n=1100 | 36% | -5.9% |
| H-EX8 tier target (A/B +20%, C/D +10%) | n=1326 | 48% | -4.7% | n=1100 | 46% | -5.1% |

**(ii) Arms needing touch order (scored from the committed daily path, `paths.csv`):**

| arm | all-time path-bearing | | | post-reg (the test) | | |
|---|---|---|---|---|---|---|
| | n | win% | avg net | n | win% | avg net |
| Same-day close (baseline) | n=1274 | 31% | -2.0% †3 | n=1100 | 30% | -1.9% †3 |
| H-EX1 +10% target (reference) | n=1274 | 49% | -4.8% | n=1100 | 48% | -4.9% |
| H-EX2 +10% / −20% stop (reference) | n=1274 | 46% | -4.3% | n=1100 | 45% | -4.4% |
| H-EX4 +10% target, day-2 time stop | n=1274 | 42% | -3.5% | n=1100 | 41% | -3.6% |
| H-EX5a day-1 close | n=1274 | 29% | +nan% | n=1100 | 29% | +nan% |
| H-EX5b day-2 close | n=1274 | 29% | +nan% | n=1100 | 29% | +nan% |
| H-EX7 trail 15% after +10% touch | n=1274 | 30% | -2.8% †4 | n=1100 | 30% | -2.7% †4 |
| H-EX9a +10% / −10% stop | n=1274 | 39% | -3.3% | n=1100 | 39% | -3.4% |
| H-EX9b +10% / −30% stop | n=1274 | 48% | -4.4% | n=1100 | 47% | -4.5% |

_All-time columns are in-sample context, NOT the test. Post-reg columns fill as picks logged after 2026-07-02 reach the 5-day grade (first land ~2026-07-10)._

## 5. Integrity checks (verifiability standard)

- ⚠️ 7 weekday(s) with no VALID scan because the cohort was logged after the open and excluded: 2026-06-15, 2026-07-06, 2026-07-07, 2026-07-09, 2026-07-13, 2026-07-27, 2026-08-03 (see AUDIT_LOG.md 2026-08-04)
- ⚠️ 11 weekday(s) with no scan (may be US market holidays): 2026-07-03, 2026-08-27, 2026-08-28, 2026-08-31, 2026-09-01, 2026-09-02, 2026-09-03, 2026-09-07…

## 6. v0.3 market-wide cohort (H-UNIV1 — registered 2026-07-08)

- **991 picks** across **102 scan days** (2026-07-09 → 2026-12-11); **602 unique tickers** (the H-IND1 effective-N readout the v0.2 cohort lacked).
- Graded: n=924, win 38%, median net -3.0%, mean -1.3%.
- Candidate pool + non-published eligibles: `candidates.csv` (forward-only control pool for H-CTRL).
- Young cohort — directional only; no v0.3 rule is registered yet, so nothing here feeds any verdict.

---
*Generated by weekly_report.py on 2026-12-13T05:30:33.751299Z. Forward log is the canonical record; backtest CSVs are gitignored and exploratory.*
