# ThePickLog — Experiment 14, income funds vs QQQ at matched risk · 2026-12-24

Registered in HYPOTHESES.md (batch #13), frozen 2026-12-10 by the merge of PR #40. Each week a fund's total return (distributions reinvested) is compared with `beta × QQQ + (1 − beta) × BIL`, beta measured from the previous 104 weeks. Only weeks that start after the freeze count. **Win rate is reported only at the verdict and is never a criterion.**

> **One look.** Until the window's 52nd week (ending about 2027-12-10) has been scored, this page shows only each fund's and QQQ's plain cumulative total return and the count of scored weeks: no excess, no interval and no verdict language. Then each arm's verdict is computed once, written to `experiments/EXP14-verdicts.csv`, and never recomputed.

## 14A — JEPQ

- SESOI (locked before any forward week): **±17 pp a year** = 3.24 × TE_pre 5.03 pp, from 104 weeks ending 2026-12-04
- scored weeks: **1** (floor 50)
- cumulative total return over the scored weeks (2026-12-11 to 2026-12-18): JEPQ +4.22%, QQQ +5.83%
- accruing — no excess, interval or verdict is computed before the window's 52nd week is scored

## 14B — QQQI

- SESOI (locked before any forward week): **±9 pp a year** = 3.24 × TE_pre 2.56 pp, from 104 weeks ending 2026-12-04
- scored weeks: **1** (floor 50)
- cumulative total return over the scored weeks (2026-12-11 to 2026-12-18): QQQI +4.05%, QQQ +5.83%
- accruing — no excess, interval or verdict is computed before the window's 52nd week is scored

## 14C — QYLD

- SESOI (locked before any forward week): **±24 pp a year** = 3.24 × TE_pre 7.12 pp, from 104 weeks ending 2026-12-04
- scored weeks: **1** (floor 50)
- cumulative total return over the scored weeks (2026-12-11 to 2026-12-18): QYLD +2.76%, QQQ +5.83%
- accruing — no excess, interval or verdict is computed before the window's 52nd week is scored

---

Rules are frozen in HYPOTHESES.md and implemented in `income_eval.py`. Weekly rows are append-only in `experiments/EXP14-weeks.csv`. Taxes are ignored, so QQQI's tax-efficiency claim is not tested. Not investment advice; no trade is executed.
