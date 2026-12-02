# ThePickLog — calendar experiments (EXP04, EXP05) · 2026-12-02

Both experiments are forward-only from **2026-08-06** and scored against **time-matched controls** (see the `calendar_eval.py` header for why the harness's cross-sectional control does not apply to timing claims). Mean, median and a clustered 95% CI are reported together. **Win rate is reported but is never a pass criterion.** SPY is a replication read only — QQQ decides.

> **Pass bar amended 2026-08-07**, before any row had ever been graded, after an adversarial review found the confidence interval was too narrow and the verdict was being re-tested at every look. Both experiments now require a minimum number of **clusters** (12 complete turn-of-month cycles for EXP04, 20 ISO weeks for EXP05) on top of the registered n>=30 sessions, and **no verdict of any kind is computed or displayed until those floors are met.** The registration date is unchanged. Full detail in HYPOTHESES.md and in the evaluator's header.

> **One experiment, one look.** Each experiment has a single pre-declared verdict date — **EXP05 2027-01-04, EXP04 2027-09-01**. The verdict is computed at the first run on or after that date at which the floors are met, written once to an append-only verdicts file, and thereafter displayed from that file and **never recomputed**. Re-running this script, on any later data, cannot turn a null into a pass. Before that date this report shows the running numbers and nothing else — a verdict re-tested at every weekly snapshot is a verdict with no alpha left to spend.

> **Known residual, measured not assumed.** Simulated under the null, the one-sided false-positive rate of this interval is **4.2% (+/-0.5) at the 12-cycle floor** against a nominal 2.5% — down from 12.1% as the code was originally written. A percentile cluster bootstrap stays modestly anti-conservative at any cluster count reachable in a sane window, and raising the floor further buys nothing measurable. So: read a bare "clears the bar" on EXP04 as about a 1-in-24 false-positive risk, not 1-in-40.

## QQQ  (PRIMARY — this decides)

### EXP04 — turn-of-month
- turn-of-month sessions graded: **26** (need 30); non-TOM control sessions: 55; complete cycles: **4** (need 12)
- TOM mean **+0.123%**/session, median +0.277% vs rest mean -0.151%, median -0.137%
- cycle-clustered 95% CI of the TOM-minus-rest difference: [+0.031, +0.731] over 4 cycles
- TOM win rate 69% *(reported only)*
- **read: accruing — 26/30 turn-of-month sessions and 4/12 complete cycles. **No verdict is computed before the single pre-declared verdict date of 2027-09-01**, and none is computed then unless the floors are met.**

### EXP05 — overnight vs intraday (attribution claim)
- sessions graded: **81** (need 30); ISO weeks: **18** (need 20)
- overnight-minus-intraday: mean **+0.214%**/session, median +0.227%, week-clustered 95% CI [-0.137, +0.622] over 18 weeks
- overnight leg wins 57% of sessions *(reported only)*
- tradeability footnote: capturing the overnight leg costs one round trip per session; at 0.02%/RT the mean must exceed 0.02% just to break even. EXP05 passing does NOT make it tradeable — that is the registered scope.
- **read: accruing — 81/30 sessions and 18/20 ISO weeks. **No verdict is computed before the single pre-declared verdict date of 2027-01-04**, and none is computed then unless the floors are met.**

## SPY  (replication read only)

### EXP04 — turn-of-month
- turn-of-month sessions graded: **26** (need 30); non-TOM control sessions: 55; complete cycles: **4** (need 12)
- TOM mean **+0.173%**/session, median +0.239% vs rest mean -0.139%, median -0.240%
- cycle-clustered 95% CI of the TOM-minus-rest difference: [+0.129, +0.689] over 4 cycles
- TOM win rate 58% *(reported only)*
- **read: accruing — 26/30 turn-of-month sessions and 4/12 complete cycles. **No verdict is computed before the single pre-declared verdict date of 2027-09-01**, and none is computed then unless the floors are met.**

### EXP05 — overnight vs intraday (attribution claim)
- sessions graded: **81** (need 30); ISO weeks: **18** (need 20)
- overnight-minus-intraday: mean **+0.229%**/session, median +0.049%, week-clustered 95% CI [-0.003, +0.513] over 18 weeks
- overnight leg wins 56% of sessions *(reported only)*
- tradeability footnote: capturing the overnight leg costs one round trip per session; at 0.02%/RT the mean must exceed 0.02% just to break even. EXP05 passing does NOT make it tradeable — that is the registered scope.
- **read: accruing — 81/30 sessions and 18/20 ISO weeks. **No verdict is computed before the single pre-declared verdict date of 2027-01-04**, and none is computed then unless the floors are met.**

---

Constants are frozen in `calendar_eval.py`; changing any voids the affected experiment and requires a new registration with a new window. Outcomes are append-only under `experiments/`. Not investment advice.
