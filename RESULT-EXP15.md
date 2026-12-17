# Result — Experiment 15, the two calendar claims on markets never looked at

**Labels (registered, computed once):** 15A turn-of-month **DOES NOT REPLICATE** · 15B overnight beats intraday **REPLICATES**.
**Plan:** `HYPOTHESES.md`, "Registration batch #14 — EXPERIMENT 15", merged in #44 before any price was fetched.
**Run:** the one allowed run, GitHub Actions run 50173349207, 2026-12-17; outputs committed in 9d63c05 to `backtests/exp15-history/` (`summary.csv`, `by_market.csv`, `markets.csv`).
**What it is:** a replication on 2006–2025 history from markets this project had never fetched. It is not a forward test and does not change Experiments 04 or 05.

## 15A — turn-of-month (15 national indices)

| | |
| --- | --- |
| Pooled turn-of-month minus other sessions | **+0.057 pp per session** |
| 97.5% interval (clustered on the cycle month, 239 cycles) | **[−0.016, +0.130]**, includes zero |
| Markets with a positive own mean | 15 of 15 |
| 2006–2015 / 2016–2025 | +0.118 / −0.005 pp |

Every market leans positive, but the pooled interval includes zero and the second decade shows nothing, so the registered label is DOES NOT REPLICATE. As the registration said in advance, this rules out only a large effect; it fits a turn-of-month premium that was real in 2006–2015 and has since faded.

## 15B — overnight beats intraday (10 of 11 home-listed index ETFs usable)

| | |
| --- | --- |
| Pooled overnight minus intraday | **+0.152 pp per session** |
| 97.5% interval (clustered on the ISO week, 1,044 weeks) | **[+0.122, +0.183]** |
| Markets with a positive own mean | 10 of 10 |
| 2006–2015 / 2016–2025 | +0.073 / +0.196 pp |

Every criterion was met, so the registered label is REPLICATES, and it stands.

### Data problem found after the run: India (`NIFTYBEES.NS`)

India's own mean is **+1.40 pp per session**, about 25 times the other nine markets (+0.018 to +0.073 pp). An overnight-minus-intraday gap that size every day is not plausible, so these bars most likely carry bad opening prices that the registered quality gate did not catch (the gate checks for stale opens and opens outside the day's range, not for a wrong scale). The raw bars were not saved by the run and could not be re-fetched from where this note was written, so the cause is **not verified**.

What it means for the number: India supplies 2,410 of 31,911 sessions but about **69%** of the pooled sum. Weighting the other nine markets' own means by their sessions gives about **+0.050 pp per session**, all nine positive. That figure is arithmetic from `by_market.csv` and `markets.csv`, not a re-run, and it has no interval. **Read 15B as a modest overnight premium of roughly 0.05 pp a session in nine markets, not 0.15.**

Nothing is re-run or re-labelled because of this: the plan allowed one run, and changing the market list after seeing results would be the kind of fitting this project exists to avoid. The label stays as computed; this note sits beside it.

### Other coverage notes

- Hong Kong (`2800.HK`) failed the gate in every year and was dropped whole.
- Taiwan (`0050.TW`) kept only 234 sessions; Japan, Australia, Canada, South Korea and India each lost several years to the gate. Years dropped are listed in `markets.csv`.

## Scope

A replication label describes these markets over 2006–2025. 15B is an attribution finding, as Experiment 05's is: capturing the overnight leg costs a round trip every session, so it is not a tradeable strategy. Not advice; no trade executed.
