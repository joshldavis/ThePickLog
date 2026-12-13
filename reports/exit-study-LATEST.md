# ThePickLog — exit-rule study · 2026-12-13

Daily-resolution replay of **1274** graded picks (of 1326). Conservative same-day tie (stop fills first); 2% cost haircut; fills at level. **In-sample / exploratory** — a chosen rule must be pre-registered and validated forward.

_Bar provenance: every bar comes from the append-only grade-time record (paths.csv); 52 excluded for having no grade-time path (predate path capture). **No bar is ever re-fetched live.** A re-fetch returns split-adjusted prices while `entry_open` was recorded unadjusted at grade time, so one reverse split can inject a four-figure return and inflate the mean of every rule that exits at a bar price. Fixed 2026-07-29; the previous revision of this file reported the same-day-close baseline as +8.0% for that reason. Every pick below is additionally reconciled: `bars[0]` must reproduce the stored `ret_open_close_net` to within 0.05pp, so the same-day-close row equals outcomes.csv by construction and a stranger can check it._

| exit rule | n | win% | avg net/trade | median |
|---|---|---|---|---|
| Same-day close (current) | 1274 | 31% | -2.0% | -2.5% |
| Hold to 5d close | 1274 | 27% | -7.2% | -7.1% |
| Target +10% | 1274 | 49% | -4.8% | -1.1% |
| Target +15% | 1274 | 38% | -5.8% | -4.7% |
| Target +20% | 1274 | 34% | -6.1% | -5.6% |
| Target +30% | 1274 | 31% | -6.0% | -6.1% |
| Stop -10% | 1274 | 21% | -5.8% | -12.0% |
| Stop -15% | 1274 | 24% | -6.7% | -9.3% |
| H-EX2 +10% target / -20% stop [registered 2026-06-24] | 1274 | 46% | -4.3% | -3.0% |
| Target +20% / Stop -10% | 1274 | 26% | -4.3% | -12.0% |
| Target +15% / Stop -10% | 1274 | 30% | -4.0% | -12.0% |
| Target +20% / Stop -15% | 1274 | 29% | -5.1% | -8.0% |
| Trailing 15% | 1274 | 26% | -2.7% | -7.1% |
| Trailing 20% | 1274 | 27% | -3.9% | -7.5% |
| H-EX3 Target +5% [registered 2026-07-02] | 1274 | 67% | -4.1% | +3.0% |
| H-EX4 +10% target / day-2 time stop [registered 2026-07-02] | 1274 | 42% | -3.5% | -2.0% |
| H-EX5a Day-1 close [registered 2026-07-02] | 1274 | 29% | +nan% | -3.4% |
| H-EX5b Day-2 close [registered 2026-07-02] | 1274 | 29% | +nan% | -4.1% |
| H-EX6 half at +10%, half to 5d close [registered 2026-07-02] | 1274 | 37% | -6.0% | -4.7% |
| H-EX7 trail 15% after +10% touch [registered 2026-07-02] | 1274 | 30% | -2.8% | -5.3% |
| H-EX8 tier target A/B +20%, C/D +10% [registered 2026-07-02] | 1274 | 47% | -5.0% | -2.0% |
| H-EX9a +10% target / -10% stop [registered 2026-07-02] | 1274 | 39% | -3.3% | -7.4% |
| H-EX9b +10% target / -30% stop [registered 2026-07-02] | 1274 | 48% | -4.4% | -1.9% |

⭐ = avg net/trade at least +2pp better than the current same-day-close exit.

**Read the median, not just the mean.** When a rule's avg net is far above its median (e.g. trailing stops), the average is carried by a few outlier runners — the *typical* trade is the median, which may still be negative. Such rules are high-variance and unreliable at this N.

**Slippage caveat:** target/stop/trailing fills are assumed exactly at the level. On thin low-float names, gaps blow through stops and you rarely fill a target cleanly, so real-world results for stop/trailing rules would be **worse** than shown here. The 2% haircut does not capture gap-through slippage.

_Not investment advice. In-sample/exploratory; a rule must be pre-registered (HYPOTHESES.md) and validated on post-registration picks before it means anything._
