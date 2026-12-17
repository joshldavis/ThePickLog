# Pre-registered hypotheses — ThePickLog

**Registered:** 2026-06-22 · **Why this file exists:** these filters were spotted in an
*in-sample* cut of the first 52 graded picks. In-sample patterns overfit. To be honest,
the rules are frozen here **with a date**, and only picks logged **after** the registration
date count as the real (out-of-sample) test. `weekly_report.py` tracks both all-time and
post-registration performance automatically, so the forward log is the judge — not me.

## Baseline at registration (N=52 graded)
- Win rate (same-day open→close, net of 2% haircut): **44%**
- Avg net/trade: **−2.4%** · median **−2.8%**
- 5-day hold: 31% win, **+0.3%** mean (a few big winners carry it → expectancy, not win
  rate, is the real target).

## Selection-filter hypotheses
Each says "**skip** these picks." A filter passes only if, on **post-registration** picks,
the kept subset beats the unfiltered baseline on **avg net/trade** (the expectancy metric),
without shrinking the sample to uselessness.

| id | rule (skip if…) | rationale | in-sample signal at registration |
|----|------------------|-----------|-----------------------------------|
| **H-F1** | price < $1.00 | sub-$1 = manipulation / delisting risk | sub-$1 win 22% vs ≥$1 49% |
| **H-F2** | float ≥ 3M shares | the screen's edge is the *thinnest* floats | ≥3M win 25% vs <3M 48% |
| **H-F3** | gap ≥ +20% at screen | chasing an extended gap buys the top | ≥+20% was 0/2 |
| **H-F4** | tier A or B (hot) | Finding A: hottest momentum = deepest drawdown | already holds out-of-sample |
| **H-CLEAN** | any of F1–F4 | combined "only the clean setups" filter | — |

## Open question (no pre-set direction)
| id | question | why two-sided | data status |
|----|----------|---------------|-------------|
| **H-SI** | does short interest ≥20% separate winners from losers? | high SI is squeeze-prone — violent *both* ways, so neither direction is assumed | short-interest capture began 2026-06-16; **no graded pick carries it yet** (all 65 graded predate capture). Tracked in the weekly report; evaluate once enough SI-bearing picks have graded. |
| **H-DIL** | does an active offering/shelf (`dilution_flag` = offering/shelf) separate winners from losers? | dilution caps a squeeze (new supply at the top) → plausibly *worse* forward returns, **but** an offering is also the very catalyst that ignites these names, so direction is not assumed | `dilution_flag` + `catalyst_type` capture began **2026-06-28** via free SEC EDGAR (`edgar_lens.py`); **no graded pick carries it yet**. Forward-only. Evaluate once enough dilution-bearing picks have graded. |
| **H-INS** | does net open-market insider buying (`insider_net` = +1) separate winners from losers? | insiders buying their own money in is a classic conviction tell → plausibly *better* forward returns, **but** in spike-prone microcaps a filed buy can also be a pump signal, so direction is not assumed | net open-market insider buy/sell (Form 4 codes P/S only, 90-day window) capture began **2026-07-08** via free SEC EDGAR (`edgar_lens.py`) → `edgar_snapshot.csv`; **no graded pick carries it yet**. Forward-only. Most microcap picks show *no* open-market activity in-window (`insider_net` blank), so expect this to accumulate slowly like H-DIL. Evaluate once enough insider-bearing picks have graded. |

**Data note — `catalyst_type` is a filing proxy, not a news classifier.** It is derived only from
SEC filings (`offering` = 424B* in 7d · `8K` = recent 8-K · `filing` = other recent filing · `none`),
because a true news/PR catalyst is not reliably in EDGAR. Per the roadmap guardrail "don't half-build
a lever off an unreliable source," only the EDGAR-truthful part is captured, and it is labelled as such.

**Data note — `insider_net` is open-market ONLY, and insider *ownership %* is deliberately not
synthesized.** `insider_net` nets only Form 4 discretionary trades (code `P` buy / `S` sell); grants,
option exercises, tax-withholding and gifts (`A`/`M`/`F`/`G`…) are excluded so a "+1" means an insider
chose to put their own money in, not comp mechanics. Insider *ownership %* stays "not checked" because
an honest figure needs an all-insiders aggregate against shares outstanding that Form 4 alone can't
give — same guardrail as above. `insider_net` also feeds the point-in-time Quality-Lens grade (the
`management` category) via the `insiderNet` input, so the snapshot grade reflects it going forward.

**Finding B (quality → shallower drawdown) is now testable forward.** Phase-1 (in-sample, as-of
grader) was a **NULL** after removing look-ahead. The blocker to a forward test was that quality was
never logged at screen time. As of **2026-06-28** the Quality-Lens grade (overall/label/classification
+ 7 category scores) is snapshotted per pick into the forward-only sidecar `edgar_snapshot.csv`
(point-in-time via `asof_grader.grade_asof`, so no Yahoo-style revision drift). This does **not**
re-open Finding B as a claim — it merely preserves the *option* to test it OOS later. Still
recommended-skip unless a real reason to sharpen the score emerges.

## Exit-rule hypothesis

**H-EX1 — registered 2026-06-23.** *The screen's edge is in the exit, not the selection.*

The in-sample evidence (first 65 graded picks) is that these names **spike then fade**:
82% touch +5% intraday within the 5-day window, 63% touch +10%, 54% touch +15%; the
typical pick reaches **+16.4%** max-favorable (median MFE) while the current same-day-close
exit realizes **−2.8%** avg. The hypothesis is that a disciplined profit target monetizes
the spike the screen is genuinely good at finding.

- **Rule (frozen):** rest a **+10% limit** over the 5-trading-day hold. If the 5-day high
  (`mfe_5d`) reaches +10%, the order fills → realized **+8% net** (target −2% cost haircut).
  Otherwise exit at the 5-day close (`ret_open_5dclose_net`). Deterministic from the forward
  log; no discretion.
- **Baseline to beat:** the **current** exit = same-day open→close, net (avg **−2.8%**,
  median −3.6%, win 40% at registration).
- **Pass criterion:** on **post-2026-06-23** graded picks, the H-EX1 arm's **avg net/trade
  (expectancy)** must exceed the same-day-close baseline, with the direction stable across
  weekly snapshots. Median and win% are secondary readouts.
- **In-sample signal at registration (not the test):** +10% target → 63% win, **+8.0%
  median**, −1.6% avg vs −2.8% same-day-close — i.e. **+1.2pp expectancy, +11.6pp median.**
- **Slippage caveat (must stay attached to every report):** fills are assumed exactly at
  +10%. On thin low-float names, limits gap through and fill quality is poor, so **real-world
  results will be worse than the proxy.** The 2% haircut does not capture gap-through. This
  is why H-EX1 is a *hypothesis to be falsified forward*, not a result.
- **Tracked by:** `weekly_report.py` §4d (all-time + post-registration), alongside the
  exit study (`exit_sim.py` → `reports/exit-study-LATEST.md`) which walks the daily path
  as the rigorous cross-check.
- **Bayesian read-out (added 2026-07-02, priors frozen that date):** `bayes_h_ex1.py`
  maintains a Beta-Binomial posterior on the +10% touch rate (headline flat Beta(1,1);
  Jeffreys(0.5,0.5) and skeptical Beta(10,10) as sensitivity), reporting P(touch rate >
  breakeven) for both the beat-baseline and absolute-profit lines →
  `reports/bayes-h-ex1-LATEST.md` + a live dashboard panel (browser recomputes
  independently from the CSVs; parity-tested). This is a *read-out* of how much the log
  has learned, not a new pass/fail criterion — §4d expectancy vs baseline stays the
  registered judge, and the breakeven lines are plug-in translations whose own noise is
  not propagated (see BAYESIAN-ROADMAP.md R3).

## Exit-rule hypothesis #2 — does a stop add value?

**H-EX2 — registered 2026-06-24.** *A profit target without a stop ignores the fat left
tail.* H-EX1 monetizes the spike but says nothing about the downside; the live log shows a
brutal left tail (median 5-day MAE ≈ −16%, worst −50%, **17% catastrophic-rug rate** with
MAE < −30%). H-EX2 asks whether pairing H-EX1's target with a disaster stop **improves
expectancy** versus the target alone.

- **Rule (frozen):** over the 5-trading-day hold, rest a **+10% limit AND a −20% stop**.
  Whichever level the daily path touches first exits the trade; if neither is touched, exit
  at the 5-day close. **Conservative same-day-collision convention: if a single session's
  range spans BOTH levels, assume the STOP filled first** (results can't be optimistically
  inflated). Fills assumed exactly at the level; same 2% cost haircut. Deterministic from
  the committed daily path (`paths.csv`); no discretion.
- **Why −20% (and not tighter):** the median pick already dips ≈ −16%, so a stop inside that
  would book a loss on the *typical* wobble and shred the spike H-EX1 is trying to catch.
  −20% sits **beyond** the median drawdown — it is a *disaster* stop aimed only at the
  −30%-and-worse rug tail, not a tight trade-management stop. (Frozen, not tuned; OOS judges.)
- **Baselines to beat (two):** primary = **H-EX1 (+10% target alone)** — does adding the stop
  raise avg net/trade? secondary = the current same-day-close exit. All three arms are
  computed on the **same path-bearing subset** so the comparison is apples-to-apples.
- **Pass criterion:** on **post-2026-06-24** graded, path-bearing picks, H-EX2's **avg
  net/trade (expectancy)** must exceed H-EX1's, with the direction stable across weekly
  snapshots. A null (the stop costs more in booked losses than it saves in avoided rugs) is a
  fully valid, expected outcome and would *keep H-EX1 stop-less*.
- **Data dependency / honesty note:** unlike H-EX1 (evaluable from `mfe_5d`), a target+stop
  rule needs the **order** of touches, which only the daily path resolves. `paths.csv` is
  **forward-only** (capture began ~2026-06-22), so the post-registration, path-bearing sample
  starts near zero and accumulates — exactly like H-SI. Until it does, §4e reports *pending*,
  not a result.
- **Slippage caveat (must stay attached):** thin low-float names **gap through stops** — a
  −20% stop can fill far below −20% on a halt-and-reopen. The 2% haircut does **not** capture
  gap-through, so realized H-EX2 results will be **worse** than this proxy, and worse for the
  stop arm specifically. This is why H-EX2 is a hypothesis to be **falsified forward**.
- **Tracked by:** `weekly_report.py` §4e (all-time context + post-registration test), with
  `exit_sim.py` (rule *"H-EX2 +10% target / −20% stop"*) walking the full daily path as the
  in-sample cross-check.

## Exit-rule batch #2 — registered 2026-07-02

Seven further exit hypotheses, frozen together on this date. All follow the H-EX1/H-EX2
conventions unless stated: 2% cost haircut, fills assumed exactly at the level, conservative
same-day-collision rules (ambiguity resolves against the strategy), deterministic from
outcomes.csv / paths.csv, no discretion. **Judged on post-2026-07-02 graded picks only.**

**⚠️ Family-wise honesty note (must stay attached):** registering seven rules at once means
one may beat baseline **by luck**. No single arm from this batch is "validated" merely by
winning its own comparison — the batch is a *ranked screen*. Any winner must (a) beat its
baseline on avg net/trade, (b) hold direction across ≥3 consecutive weekly snapshots, and
(c) remain the winner while the sample keeps growing. Prefer the simplest rule among
statistical ties.

| id | rule (frozen) | baseline to beat | data needed |
|----|---------------|------------------|-------------|
| **H-EX3** | **Target sweep:** as H-EX1 but at **+5%** (net +3%), **+15%** (net +13%), **+20%** (net +18%); unfilled → 5-day close | H-EX1 (+10%) and same-day close | outcomes.csv (`mfe_5d`) |
| **H-EX4** | **Time stop:** +10% limit; if unfilled by the **day-2 close**, exit at day-2 close (don't wait out days 3–5) | H-EX1 | paths.csv (touch day + day-2 close) |
| **H-EX5** | **Hold-length baselines:** no target — exit at **day-1 close** (arm a) or **day-2 close** (arm b) | same-day close AND 5-day close | paths.csv |
| **H-EX6** | **Partial exit:** sell **half** at +10% (net +8%), half rides to the 5-day close | H-EX1 (does keeping half the tail beat full exit?) | outcomes.csv |
| **H-EX7** | **Trail after target:** once a daily high touches +10%, arm a trailing stop **15% below the running max daily high** (trail level computed from *prior* days' highs only — no same-day ratchet); exit when a day's low touches it; never armed → 5-day close | H-EX1 | paths.csv |
| **H-EX8** | **Tier-conditioned target:** tier A/B → **+20%** target, tier C/D → **+10%**; unfilled → 5-day close | H-EX1 (uniform +10%) | outcomes.csv + picks.csv tier |
| **H-EX9** | **Stop sweep:** as H-EX2 but with **−10%** and **−30%** stops (same stop-first collision convention) | H-EX2 (−20%) and H-EX1 (no stop) | paths.csv |

Registration rationale (in-sample context, not the test): most picks touch +5% (82%) and
+10% (63%) but finish negative (median 5-day −7.9%); MFE clusters early in the window;
the return distribution is fat-tailed right (a few +100%+ runs) and fat-tailed left
(≈16% rug rate) — so target level, exit timing, tail participation, and disaster stops
are the four levers worth sweeping. Prior expectations, stated for honesty: H-EX9 tighter
stops likely **hurt** (gap-through), H-EX5 short holds likely **beat** 5-day hold, H-EX7
trailing is the most slippage-fragile arm in the batch.

- **Slippage caveat (inherited from H-EX1/H-EX2, applies to every arm):** thin floats gap
  through limits and stops; real fills are worse than the proxy. Any edge under ~+1%/trade
  is treated as noise.
- **Tracked by:** wiring into `exit_sim.py` / `weekly_report.py` is a follow-up; **the
  registration date above governs the out-of-sample window, not the code date.** Until
  wired, arms are computable by hand from the committed CSVs.

## Success / kill criteria
- **Evaluate** once there are **≥ 30 post-registration graded picks** per arm (directional
  before that).
- **Keep** a filter only if post-registration kept-subset avg net/trade **> baseline** and
  the direction is stable across the weekly snapshots.
- **Kill** any filter that doesn't separate winners from losers out-of-sample. A null is a
  valid, honest result — most patterns in 52 picks will not survive.
- Win rate is a **secondary** readout; the objective is positive expectancy with bounded
  drawdown. Never optimize win rate at the expense of expectancy.

---

## Validity-study registrations (frozen 2026-07-07)

Emerged from the empirical validity studies (`ThePickLog-Empirical-Validity-Studies-2026-07-07.md`).
In-sample findings are diagnostics only; these are frozen here so only picks logged **after
2026-07-07** count, and none changes the live model (P5).

| id | test | direction / rationale |
|----|------|-----------------------|
| **H-SUB1** | does 5-day MFE (spike size) scale monotonically with rvol at screen time? | the unique prediction of the fade thesis; absence means the "spike" label is mis-specified |
| **H-STR1** | does a **float-only** score reproduce the 4-factor tier ordering? | rvol sub-score is <10 for 81% of picks → the .35 rvol weight may add no ordering info |
| **H-STR2** | re-derive weights + cutpoints from post-reg data, register, judge OOS vs v0.2 | cutpoints/weights are currently unjustified; never promote an in-sample fit |
| **H-REG** | skip picks tagged `market_regime = risk-on`; does the kept subset beat baseline OOS? | in-sample risk-on was −5.49% vs −1.7% otherwise (regime-fragile) |
| **H-CTRL** | capture matched random in-universe microcaps the screen did **not** pick (forward-only) | enables a proper screened-vs-unscreened discriminant test |
| **H-REFLEX** | does publishing a pick move the name? (post-publication drift/volume vs audience size) | reflexivity is CIV; ~nil now (no traffic), monitor as reach grows |

---

## Batch #3 — exit rule + methods registrations (frozen 2026-07-08)

Registered together on this date. Only picks logged **after 2026-07-08** count toward any
verdict below. Conventions inherited from H-EX1/H-EX2 (2% haircut, fills at level,
conservative collisions, deterministic from committed CSVs).

### H-EX10 — tier-gated, amplitude-matched exit

**Rule (frozen):** tier **A/B** picks → **+20% target** (net +18%), unfilled → 5-day close.
Tier **C/D** picks → **same-day close** (no overnight hold, no target).

**Baselines to beat:** same-day close on all picks (primary) and H-EX8 (secondary — does
gating C/D out of the target beat giving them a +10% target?). Judged on avg net/trade.

**Registration rationale (in-sample context, NOT the test):** tiers rank spike *intensity*
(A/B median 5-day MFE 23–28%, P(touch +10%) 75–81%; C/D ≈ 10–13% and ~50%), so the target
should be scaled to the tier's amplitude and withheld where the amplitude isn't there. In
the daily-path replay, A/B + 20% target returned +2.8% avg vs −0.6% same-day baseline
(n=15), while every C/D target variant lost to same-day close.

**⚠️ Concentration caveat (must stay attached):** 7 of 28 in-sample A/B picks are CUPR —
the single best ticker in the log (median MFE +61.7%). The in-sample signal may be one
name's pump. **Robustness clause:** a post-registration win only counts if it (a) survives
a leave-one-ticker-out check (drop the largest-contributing ticker; direction must hold)
and (b) survives the H-IND1 cluster bootstrap. Slippage caveat applies with extra force:
A/B names are the thinnest in the log.

### H-IND1 — effective sample size / independence correction (methods, not a trading rule)

**Registered acknowledgment:** the scan universe is a **fixed 16-ticker list**
(`CONFIG["UNIVERSE"]`), and 13–16 of the 16 pass the screen on every scan day. Outcomes on
the same ticker across consecutive days share overlapping 5-day price paths and are
mechanically correlated. Headline stats quoted as "n=165 picks" therefore carry the
precision of roughly **n≈16 name-level bets** (fewer, counting episodes: the 31 rug rows
collapse to ~10 tickers / a handful of collapse events). Per-ticker avg net spans −13.3%
(HKIT) to +1.9% (CUPR) — ticker fixed effects plausibly dominate every subgroup table.

**Rule (frozen):** from this date, every hypothesis verdict (including the Gate-1 verdict
scheduled 2026-07-27) must report, alongside the pooled stat: (a) a **cluster bootstrap by
ticker** (resample tickers with replacement, recompute the arm-vs-baseline delta; report
the bootstrap interval), and (b) the **per-ticker sign count** (how many of the 16 names
individually favor the arm). A pooled win that fails both is reported as **not
established**, not as a win. This applies retroactively as a re-read of prior tables, and
prospectively to all OOS windows. The R1 Beta-Binomial tracker's iid assumption is flagged
as violated; its posterior is directional only until re-specified with clustering.

### H-DEDUP — one-entry-per-episode re-read

**Rule (frozen):** re-evaluate the headline stats and every registered filter/exit arm on a
**deduplicated pick set**: keep only the *first* pick of each ticker per episode, where an
episode ends after 5 consecutive trading days without that ticker being re-picked (i.e., no
overlapping holds of the same name). In the current log this collapses ~300 picks to
roughly one row per ticker-episode.

**Question:** does *any* in-sample or OOS finding (Finding A, H-F1..F4, H-EX1..EX9, tier
tables) survive dedup? A finding that exists only in the duplicated view is an artifact of
repeated sampling, not a property of the picks.

### H-UNIV1 — universe expansion (structural, forward-only)

**Registered intent:** nothing in this log generalizes beyond the 16 hardcoded names. The
external-validity claim ("this screen finds low-float spike-fade names") requires a
market-wide candidate pool. Plan: replace or augment `CONFIG["UNIVERSE"]` with a true
market-wide low-float gap scan (or, minimally, a rotating universe), version-bump the model
(v0.3), and treat the fixed-16 record as its own closed cohort. Complements H-CTRL: the
matched-control test is uninterpretable while the "screen" admits ~100% of its universe
daily — there is no unscreened in-universe control to match against.

**Execution (frozen 2026-07-08; free-feed amendment 2026-07-09):** implemented as
`universe.py` + `ignitionscan.py scan-market`. **Operating source = free Yahoo
screeners** (`UNIV_SOURCE=yahoo`), cohort tag `model_version = v0.3-yf` — zero data
cost, same feed lineage as the v0.2 record. An optional later upgrade to Alpaca SIP
(`UNIV_SOURCE=alpaca`) would start a NEW sub-cohort tag (`v0.3-alpaca`); tags are
never mixed, so provenance stays attributable per row.

- **Candidate pool (yahoo):** custom market-wide criteria query (percent change ≥
  the +10% gap gate, price inside the frozen 0.50–10 band, US-listed; paged) ∪
  predefined lists (day gainers, small-cap gainers, aggressive small caps, most
  actives). OTC / pink sheets excluded; symbol hygiene drops
  units/warrants/rights/share-classes. Per-name quotes are premarket-aware
  (preMarketPrice preferred at scan time); float = Yahoo floatShares (fallback
  sharesOutstanding), same as v0.2.
  **Documented limitation:** before the open Yahoo's list rankings lag, so a name
  moving ONLY in today's premarket may not surface until the open; yesterday's
  movers gapping again are caught (the premarket gap gate does the real selection).
  This biases v0.3-yf toward continuation gappers — acceptable and disclosed; the
  Alpaca upgrade closes it.
- **Candidate pool (alpaca, dormant):** Alpaca screener, top-50 pre-market gainers ∪
  top-100 most-actives (by volume), same hygiene; float = free SEC EDGAR
  shares-outstanding proxy.
- **Eligibility gates (frozen):** price 0.50–10.00 (the v0.2 band) · gap ≥ **+10%**
  (up-gaps only) · rvol ≥ **2.0** · EDGAR shares-outstanding float proxy
  **0 < shares ≤ 50M** (missing share data EXCLUDES — never a free float score).
- **Scoring:** the UNCHANGED v0.2 formula/weights/tier cutpoints (PRINCIPLES P5).
  Selection = **top 10 by score** per day.
- **Control pool:** every screened candidate — eligible or not, published or not — is
  logged to `candidates.csv` with a reject reason / published flag. The
  eligible-but-unpublished names are H-CTRL's forward-only unscreened control group.
- **Cohort separation:** the v0.2 fixed-16 record is CLOSED. `weekly_report.py`,
  `hypo_eval.py` (leaderboard/gate), `bayes_h_ex1.py`, and `exit_sim.py` all read the
  v0.2 cohort only; v0.3 appears as its own report section. No existing hypothesis
  verdict (incl. Gate-1 on 2026-07-27) reads a v0.3 row. New v0.3 rules require new
  registrations with their own baselines.
- **Changing any gate or the top-N cap requires a new registration** — they are part
  of the frozen definition, not tunables.

---

## Batch #4 — v0.3-yf cohort exit-rule family (frozen 2026-07-13)

Every exit rule registered above (H-EX1…EX10) reads the **closed v0.2 fixed-16 cohort
only** (H-UNIV1 cohort seal). This batch registers the exit-rule question fresh against
the **v0.3-yf market-wide cohort**, where independent N actually accumulates. Registered
**before any v0.3 pick has graded** (0 graded at freeze; first grades expected ~2026-07-16),
so the entire v0.3 outcome stream is out-of-sample by construction. Only v0.3-yf picks
with `trading_date` **after 2026-07-13** count toward any verdict (the 14 pre-existing
ungraded picks from 07-09/07-10 are excluded by the standard convention).

Conventions inherited from H-EX1/H-EX2: 2% cost haircut, fills assumed exactly at the
level, conservative same-day-collision rules (stop assumed first), deterministic from
committed CSVs, no discretion. H-IND1 applies: every verdict must report the cluster
bootstrap by ticker and the per-ticker sign count (the evaluator emits both). Baseline
for every arm = **same-day open→close, net, on v0.3 picks** (paired, same subset).

| id | rule (frozen) | evaluator exit id |
|----|---------------|-------------------|
| **H-V3-EX1** | +10% limit over the 5-day hold; unfilled → 5-day close | `target_10` |
| **H-V3-EX2** | +5% limit, same structure | `target_5` |
| **H-V3-EX3** | +15% limit, same structure | `target_15` |
| **H-V3-EX4** | +20% limit, same structure | `target_20` |
| **H-V3-EX5** | +10% limit AND −20% disaster stop (stop-first collisions) | `target_10_stop_20` |

**Honest prior, stated at registration (in-sample v0.2 context, NOT the test):** on the
v0.2 cohort, net of the 2% haircut, **every** target arm *loses* to same-day close in the
full daily-path replay (−3.6% to −4.9% pooled vs −2.6%), per-ticker sign counts are coin
flips (best arm 8/15 tickers), and the H-DEDUP re-read collapses to a single path-bearing
episode (uninterpretable). So the registered expectation is **skeptical**: this family is
registered because v0.3-yf selects *different* names (market-wide continuation gappers,
top-10-by-score, real ticker diversity) where the v0.2 null may not transfer — not because
the v0.2 evidence supports it. A null here is a valid, expected outcome.

**⚠️ Family-wise honesty note (must stay attached):** five arms registered at once = a
ranked screen, not five independent claims. Any winner must (a) beat baseline on avg
net/trade, (b) hold direction across ≥3 consecutive weekly snapshots, (c) survive the
H-IND1 cluster bootstrap + per-ticker majority, and (d) remain the winner as the sample
grows. Prefer the simplest rule among statistical ties. Slippage caveat inherited: fills
at level are optimistic on thin names; any edge under ~+1%/trade is noise.

**Wiring (code date = registration date, for once):** `hypo_eval.py` now supports a
per-hypothesis `"cohort"` field; these five arms are live in `hypotheses/registry.json`
with `"cohort": "v0.3"` and appear on the Test board scored strictly against v0.3 rows.
The board's headline baseline remains the v0.2 cohort; each v0.3 card carries its own
paired baseline.

### H-V3-PAPER — paper-execution instrumentation (measurement, not a trading claim)

**Registered intent:** every exit verdict above rides on the *fills-at-level* proxy. To
measure the proxy's optimism directly, an **Alpaca paper account** (`paper_trader.py`,
hardcoded to `paper-api.alpaca.markets` — it cannot touch a live account) trades the
H-V3-EX1 rule mechanically on published v0.3 picks: fixed small notional per pick, buy at
the open (OPG market order), +10% GTC limit armed from the actual fill price shortly after
the open, time-exit near the close of the 5th session. Every order and fill is committed
to `paper_trades.csv` (forward-only, verifiable).

- **Readout:** realized paper return per pick vs the `paths.csv` proxy return for the same
  pick under H-V3-EX1. The gap estimates real slippage/fill quality — the number every
  slippage caveat above currently guesses at.
- **Known gaps (disclosed):** the TP limit is armed a few minutes after the open, so a
  touch inside that gap is missed (conservative — can only understate the paper arm);
  Alpaca paper fills are themselves idealized vs real routes, so the measured gap is a
  *lower bound* on true slippage; OPG orders may be rejected on some venues/names —
  rejects are logged, not silently skipped.
- **This is instrumentation.** It produces no pass/fail of its own and changes no verdict;
  it calibrates the haircut assumption for every exit hypothesis. NOT INVESTMENT ADVICE —
  paper money only, and nothing here authorizes a live-money deployment (that remains
  gated behind MONETIZATION-GATE / Gate-1 and an explicit human decision).

---
*Pre-registration, not investment advice. The forward log (picks.csv/outcomes.csv) is the
only judge; everything here is a hypothesis until post-registration data says otherwise.*

---

## Registration batch #5 — frozen 2026-07-29

Three registrations arising from the **2026-07-29 full audit**, which evaluated six previously
registered-but-never-computed hypotheses (H-REG, H-SI, H-DIL, H-SUB1, H-STR1, H-CTRL) and audited
the exit study. **Provenance, stated plainly: the motivating patterns below were found by looking
at the existing log.** Under P2 that makes them *variable selection*, not evidence — which is
exactly why they are frozen here with a date before any of them is allowed to mean anything. Only
picks with `trading_date` **after 2026-07-29** count. In-sample numbers are quoted solely to record
what motivated the guess and how large an effect would have to be to matter.

The audit's headline context: **Gate 1 has already failed** (H-EX1 significantly negative). These
are not an attempt to rescue it. Two are genuinely open questions with a mechanism; one is a
structural question about the scoring model.

### H-DIL2 — skip names carrying an active offering or shelf (SELECTION)

**Rule (frozen).** Keep only picks whose point-in-time EDGAR `dilution_flag` is `none`; skip
`offering` and `shelf`. Judged on **avg net/trade vs the unfiltered baseline**, same-day-close
exit, on the **v0.3-yf cohort only** (the v0.2 fixed-16 record is a closed cohort per H-UNIV1).
Machine-registered in `hypotheses/registry.json` so the leaderboard scores it automatically.

**Mechanism (why this is not pure data-mining).** A live offering or shelf is dilution overhang: an
issuer with an effective registration can and does sell into exactly the retail volume spike this
screen selects for. That caps the pop and supplies persistent offer-side pressure. This is a
directional prediction from a stated mechanism, not a pattern with a story bolted on afterwards.

**Motivating in-sample split (H-DIL, evaluated for the first time 2026-07-29, all graded picks
carrying the flag, n=343, ticker-clustered CIs).** `offering` mean **−3.02%** (CI [−5.43, −0.81]) ·
`shelf` **−4.31%** (CI [−6.17, −2.71]) · `none` **+1.79%** (CI [−3.66, +21.79], n=54 across 13
tickers). Keeping `none` only: Δ **+4.56pp** vs all, CI [−0.44, +23.96] — **not significant**, and the
interval is so wide it is nearly uninformative. `catalyst_type` points the same way (`none`
−1.38% ns vs `8K` −4.69%, `filing` −3.80%, `offering` −4.44%, all significantly negative).

**Registered prior: skeptical-but-curious.** The point estimate is the largest in the dataset and
the mechanism is real, but (a) the CI is enormous, (b) `none` is the smallest bucket and is
plausibly just "names EDGAR had nothing recent on," which correlates with being less promoted, and
(c) five of five previously registered selection filters came back flat. **Pass requires** ≥ 30
post-registration graded v0.3 picks in the kept subset, Δ > 0 vs baseline, direction stable across
≥ 3 consecutive weekly snapshots, **and** survival of the H-IND1 cluster bootstrap plus a
per-ticker majority. The ~+1pp/trade noise floor applies: a Δ under ~+1pp is treated as noise even
if nominally positive.

**Not registered (deliberately):** the "clean EDGAR" conjunction (`dilution_flag == none` **and**
`catalyst_type == none`) showed the largest in-sample effect of all (n=28, mean +6.39%, Δ +9.16pp,
CI [−0.91, +62.36]) and is **left unregistered** because n=28 across 8 tickers with a 63-point-wide
interval is not a testable claim, and registering both it and H-DIL2 would be two shots at the same
mechanism. If H-DIL2 survives, the conjunction can be registered separately afterwards.

### H-SHORT1 — is the 5-session fade tradeable from the short side? (EXIT / DIRECTION)

**Rule (frozen).** On **v0.3-yf** picks after 2026-07-29: hypothetical short at the entry session's
open, cover at the close of the 5th session, with a hard **−25% adverse stop** (i.e. cover if the
price rises 25% above entry; conservative same-session convention — if a session's range spans both
the stop and the target, **the stop is assumed to fill first**, as everywhere else in this file).
Costs: the standard 2% round-trip haircut **plus an explicit borrow accrual** at a disclosed
annualized rate applied per session held. Position sizing for any reported equity curve is capped
at **2% of notional per trade**.

**Why this is registered at all.** The 2026-07-29 audit found that the single most robust fact in
the entire dataset is not an edge but a **decline**: over a 5-session hold these names fall about
6–7% on average, and it survives everything — on v0.2, **15 of 16 tickers** have a negative mean,
**7 of 7 weeks** are negative, and leave-one-ticker-out moves the mean only within
[−3.10, −2.63]; on v0.3, **54 of 67 tickers** are negative with a median of −13.2%. The honest
question that raises is whether the fade is monetizable from the other side. Registering it is the
only legitimate way to find out.

**Registered prior: strongly skeptical — expected to fail, for four stated reasons.**
1. **It already failed to generalize.** The positive expectancy exists only on the closed v0.2
   cohort (5-day short ≈ **+5.21%/trade** net of 2%, cluster CI ≈ [**+0.85, +9.58**] — note the lower
   bound sits *below* the Gate-2 floor of +1.0%). Pooled across both cohorts the CI is
   ≈ [**−1.19, +8.57**] and **no longer excludes zero**, and on v0.3 alone the mean is
   **negative (−2.67%)** despite a **+11.20%** median, because the right tail eats it. H-UNIV1
   exists to catch exactly this, and it caught it.
2. **The tail is ruinous.** Skew −2.3 (v0.2) to −6.3 (v0.3). Worst single 5-session short outcomes
   in the log: **DFNS −665%, STAK −195%, CUPR −175%, JLHL −124%, CJMB −106%**; six v0.2 trades worse
   than −50%. A sequential-compounding sketch grows at 2/5/10% of equity per trade and goes to
   **zero at 25%**. The −25% stop above is what makes the rule testable at all; it will also be
   gapped through on exactly the names that matter.
3. **Borrow and locate are probably decisive, and are not modelled by the 2% haircut.** At the point
   estimate the v0.2 5-day short survives borrow up to ~200%/yr (+0.04%/trade at 200%). But sub-$5
   low-float names are routinely hard-to-borrow *when locatable at all*, short-sale restriction
   binds after −10% from the prior close, and halts are common. **Availability, not cost, is the
   binding constraint** — which is why locate feasibility is a disclosed field of this test, not an
   afterthought.
4. **It is post-hoc.** It was found by inspecting the same log it would be judged on, which is why
   only post-2026-07-29 picks count.

**Pass requires all of:** ≥ 30 post-registration graded v0.3 picks; **both the mean and the
trimmed mean (10% each tail) and the median** positive net of the 2% haircut *and* a disclosed
borrow accrual — the mean alone is explicitly **not** sufficient, because the right tail controls it;
direction stable ≥ 3 consecutive weekly snapshots; survival of the H-IND1 cluster bootstrap **and**
a per-ticker majority; and a stated locate-feasibility rate. **Explicit measurement caveat:** this
is a *hypothetical* short computed from committed daily bars. It is a research measurement, **not a
strategy, not a recommendation, and not authorization for any live or short position** — no
short is executed anywhere in this project, in paper or in live money.

### H-STR3 — does the four-factor composite add anything over gap alone? (STRUCTURAL)

**Rule (frozen).** Compare the ranking produced by the live composite score against a **gap-only**
ranking, on post-2026-07-29 picks, per cohort. The composite "adds information" only if it
separates outcomes better than gap alone by a pre-stated margin: the composite's
top-vs-bottom-half spread in avg net/trade must exceed the gap-only spread by **≥ 1pp**, with the
direction holding on the H-IND1 cluster bootstrap. Reported per cohort and **never pooled**.

**Motivation (2026-07-29 audit).** The composite is a four-factor label over what is, in practice,
one or two live factors — and *which* factors are live depends on the universe. On v0.2:
`float_score` sd **0.26**, `price_score` sd **0.00** ⇒ 40% of nominal weight contributes **0.0%** of
variance; live variance rvol **54.8%** / gap **45.2%**; rank correlation ρ(score, gap) **+0.925** vs
rvol **+0.576** vs float **+0.081**. On v0.3: variance rvol **66.0%** / float **26.4%** / gap
**7.6%**; ρ rvol **+0.738** / float **+0.529** / gap **+0.395**. **The same formula is a different
ranking construct in each cohort**, and ~83% of v0.3 picks are tier A.

**Registered prior: the composite adds nothing over gap alone on v0.2, and the cohorts are not
comparable.** If that is confirmed, the honest response is to simplify the published model
description — not to re-fit weights (P2 forbids promoting an in-sample fit; any re-derivation is
H-STR2's job, with its own forward window). **Two-sided and diagnostic:** this is a structural
claim about what the score measures, not a performance claim, and it cannot produce a
buy/sell rule either way.

### Amendment to H-CTRL (control capture) — 2026-07-29

H-CTRL has been unanswerable because no forward outcome was ever captured for the control pool.
`candidates.csv` holds 3,867 rows, but `eligible` is a **reason code, not a boolean**: only **165
rows are eligible**, of which **133 were published (an 81% publish rate)**, leaving **32
eligible-but-unpublished controls across 9 trading days, none graded.** `grade_controls.py`
(added 2026-07-29) now grades the unpublished eligibles forward into `control_outcomes.csv`
(append-only, forward-only, graded from the same fetch that establishes the entry — so entry and
outcome are internally consistent, exactly as `outcomes.csv` is produced for picks).

**Two limitations registered now, before any control comparison is read:**
1. **The publish rate is ~81%, so the control pool is small and not a random sample** — controls are
   by construction the *lowest-scoring* eligible names each day (the screen publishes the top 10 by
   score). Any screened-vs-unscreened comparison is therefore confounded with score rank and must
   be read as "top-10 vs the eligible remainder," never as "screened vs comparable unscreened."
2. **Quote-budget truncation.** **707 candidate rows (18%) were never priced at all**, rejection
   reason `quote_budget` — the scan exhausts its quote allowance before evaluating them. This is a
   silent, previously undocumented selection effect on the v0.3 cohort. It is **disclosed rather
   than fixed** for now: raising the budget changes the universe definition, and H-UNIV1 freezes
   that definition, so a change requires a new registration rather than a quiet tweak.

---

## Registration batch #6 — frozen 2026-07-29 (second registration of the day)

Everything in this registry until now asked one question: **does the model predict profit?**
The answer is no, and Gate 1 published that today. A follow-up analysis asked a question nobody
had tested: **does it predict anything else?** It does — and these two registrations put that
claim on the same forward-only footing as every failed one.

**Provenance, stated plainly.** Both were found by inspecting the existing log on 2026-07-29.
Under P2 that is variable selection, not evidence. Only picks with `trading_date` **strictly
after 2026-07-29** count. The in-sample numbers below are recorded so the motivation is auditable
and so a later reader can see whether the forward result matched the guess.

**An evaluator ships with this registration** (`risk_eval.py`, wired into the daily workflow,
writing `reports/risk-eval-LATEST.md` + `risk_snapshots.csv`). The 2026-07-29 audit found six
hypotheses that were registered and then never computed; registering these without an evaluator
would repeat that failure.

### H-RISK1 — the score ranks MAGNITUDE, not DIRECTION

**Rule (frozen).** Per cohort, on post-2026-07-29 graded picks, compute Spearman rho between
`score` and (a) `|mae_5d|` (drawdown depth) and (b) `range = mfe_5d − mae_5d`, with a
ticker-clustered 95% bootstrap CI (H-IND1: the unit is the name, not the row).

**Pass requires ALL of:** n ≥ 30 post-registration picks; rho > 0 with the clustered CI excluding
zero for **both** magnitude measures; the sign holding across ≥ 3 consecutive weekly snapshots;
**and — the discriminant half — the rho between `score` and signed return REMAINING
NON-SIGNIFICANT.** A result where the score predicts magnitude *and* direction fails this
hypothesis as stated; the claim is specifically that it separates the two.

> **Amended 2026-09-25:** "signed return" is enforced at BOTH horizons the evaluator reports, same-day and 5-day. See *Amendment to batch #6* at the end of this file.

**In-sample motivation (2026-07-29, ticker-clustered).** v0.2 (n=444, 16 tickers):
score→|MAE| rho **+0.206**, score→range **+0.277**, score→same-day return **+0.004 (ns)**.
v0.3 (n=80, 67 tickers): **+0.320**, **+0.440**, **−0.054 (ns)**. Mean |rho| across the family
was **0.258 for magnitude vs 0.072 for direction**. It survived: replication across two
disjoint universes; a within-day test that differences out the market (v0.2 score→range mean
rho +0.255, positive on 77% of 30 days, p=0.0001); Benjamini–Hochberg correction across 26 tests
(10 survived, the top 8 all magnitude, the 4 worst p-values all direction); an out-of-time split
(score→|MAE| +0.149 early → **+0.328 late**, both significant); and a partial correlation
controlling for price level (+0.206 → +0.196, +0.440 → +0.443).

**Registered prior: this is EXPECTED TO PASS** — and it is registered *because* it is expected to
pass. The record currently contains only refutations, which leaves an honest reader unable to
distinguish a rigorous instrument from a broken one that returns "no" to everything. A
pre-registered confirmation is the missing evidence that this apparatus can detect a real effect,
not merely reject false ones.

**Registered framing — binding, and not to be dropped if it passes.** A confirmation
demonstrates **volatility persistence**, one of the most documented regularities in markets and
the basis of GARCH modelling. The score is built from gap and relative volume, both volatility
measures, so predicting future volatility from current volatility *should* work. This is the
instrument correctly detecting a known effect — **it is NOT alpha, must never be presented as
alpha, and does not reopen Gate 1** (failed 2026-07-29). Magnitude without direction is not
tradeable here: it would require options, and options on floats this thin are typically absent or
spread far wider than the effect.

### H-RISK2 — the risk gauge is CALIBRATED, not merely correlated

**Rule (frozen).** **v0.2 cohort only.** Assign each post-registration pick to a quintile using
these **frozen absolute score cutpoints** — `≤42.12 | ≤43.90 | ≤46.98 | ≤54.02 | >54.02` — and
score the **frozen predicted probabilities** of a deep drawdown (`mae_5d ≤ −20%`):

| quintile | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|
| predicted P(drawdown ≥ 20%) | 20.22% | 39.56% | 34.88% | 38.20% | 48.31% |

**Pass requires both:** a **Brier score beating the no-skill baseline** (the registration-date
pooled base rate, **0.3626**), and a realised **Q5 − Q1 gap ≥ 15pp**.

**Explicitly NOT applied to v0.3.** The two cohorts have different score distributions (v0.2
median 45.2, v0.3 median 92.5), so these probabilities are declared **non-transferable** here
rather than silently reused — the direct consequence of today's H-STR3 cohort-incomparability
finding. A v0.3 calibration would need its own registration and its own cutpoints.

**In-sample motivation.** Realised P(drawdown ≥ 20%) ran **20.2% (Q1) → 48.3% (Q5)**, a 2.4×
spread, with P(≥35%) running 4.5% → 18.0% (4×). A back-dated dry run of the shipped evaluator
over post-2026-06-30 data returned Brier **0.2214 vs baseline 0.2379** (beats) with a realised
**Q1 15.0% vs Q5 56.4%, gap 41.4pp**.

**Registered prior: partial pass expected.** The ordering will very likely hold; the exact
probabilities will drift, and the Q2–Q4 plateau (39.6 / 34.9 / 38.2 — non-monotone) is likely to
persist, because the gauge is genuinely coarse in the middle. This is a materially stronger claim
than H-RISK1 and the one worth publishing if it lands.

### Drafted and deliberately NOT registered today

Recorded so they cannot be quietly registered later once more data has been seen:
**H-A2** (Finding A re-specified as a continuous within-day rank test rather than the
underpowered binary tier filter H-F4 used — A/B is only 11.7% of v0.2 picks but 97.5% of v0.3),
**H-STR3-B** (does the composite beat its own best single input for risk while failing to for
return?), and **H-SIZE1** (inverse-predicted-range position sizing — the one practical use the
evidence supports, and risk management rather than alpha). All three were written out on
2026-07-29; none is registered. Registering any of them later requires a new dated entry and a
fresh out-of-sample window that starts then, not today.

---

## Registration batch #7 — EXPERIMENT 02, frozen 2026-07-29

The first test of **somebody else's** published method rather than our own. Experiment 01 (this
project's low-float momentum screen, Gate-1 verdict 2026-07-29) is closed and failed; this opens
the series proper. Evaluator ships with the registration: `rsi2_scanner.py`, wired into the daily
workflow, writing `rsi2_signals.csv` (append-only, logged before the entry session) and
`rsi2_outcomes.csv`.

### H-EXP02 — the 2-period RSI mean-reversion trade ("high win rate")

**The claim under test.** Buy a large-cap when its 2-period RSI collapses while the stock is still
above its 200-day moving average; exit on a short bounce. One of the most widely published retail
setups of the last two decades, and almost always marketed on its **win rate**.

**Why this claim.** Experiment 01 produced the cleanest possible demonstration that a win rate and
an expectancy are different animals: a +5% target returned a **67% win rate at −4.4%/trade**. This
strategy is maximally exposed to that confusion. Second reason: Experiment 01's microcap universe
had raw drift under 1%/session against a ~2% round-trip cost, so **nothing could have worked there
in either direction** — the friction exceeded any available signal. Liquid large caps invert that
(≈0.10% round trip), so a real effect is *detectable* and a failure is a failure on the merits.

**Rule (frozen — every constant lives at the top of `rsi2_scanner.py`; changing any of them voids
the test and requires a new registration with a new window):**
- **Universe:** 40 liquid US large caps across sectors, fixed at registration.
- **Entry condition** (evaluated after the close): `close > SMA(200)` **and** Wilder `RSI(2) < 5`.
  If more than five names qualify, take the five most oversold (`MAX_PER_DAY = 5`) so no single
  day can dominate the sample.
- **Entry price:** the next session's open. Signals are logged before that open.
- **Exits graded (all three, every trade):** same-day close; 5th-session close; and the published
  exit — first close with `RSI(2) > 70`, else the 5-session time exit.
- **Costs:** 0.10% round trip, applied to every trade, stated in advance.
- **Benchmark — the design fix Experiment 01 lacked:** a **day-matched control**, the equal-weight
  return of the *entire* frozen universe over the identical window, computed from the same fetch.
  The scored quantity is the **excess** over that control, so market moves difference out. This is
  the discriminant comparison H-CTRL was meant to supply and never could.
- **Window:** only signals with `signal_date` strictly after 2026-07-29 count.

**Pass requires ALL of:** n ≥ 30 post-registration graded signals; **both the mean and the median**
day-matched excess return positive net of costs (not either — both; Experiment 01 established that
means on financial data can be a single lucky trade); a ticker-clustered 95% CI on the excess
excluding zero; and the direction holding across ≥ 3 consecutive weekly snapshots.

**Amended 2026-08-28 — see the amendment at the end of this file.** This bar now also requires
**≥ 20 distinct tickers**, and the verdict is read once, on **2026-11-02**. The original text above is
left exactly as registered.

**WIN RATE IS REPORTED BUT IS EXPLICITLY NOT A PASS CRITERION.** Frozen here so it cannot later be
substituted for the result if expectancy disappoints. That substitution is the exact failure mode
the experiment exists to expose.

**Registered prior (stated before any data).** Short-horizon mean reversion in liquid equities is a
**real, documented effect** — this is not expected to be nonsense. But this formulation has been
public and heavily traded since roughly 2008–09, and published effects tend to get arbitraged.
Prediction: **the high win rate replicates (~65–75%) and the day-matched excess is small or zero
after costs.** Estimated probability it clears the full bar: **~1 in 3.** A high win rate with no
excess return is the *most useful* outcome available, because it is precisely what the strategy is
sold on.

**Scope limits registered in advance.** A verdict here describes *this rule*, on *these 40 names*,
over *this window*. It is **not** evidence about mean reversion in general, and it is **not** a
claim about any author, book or service — this tests a **published technique, not a person**. No
trade is executed anywhere in this project, in paper or in live money.

---

## Registration batch #8 — EXPERIMENT 03, frozen 2026-07-31

First experiment declared through the new **`experiment_harness.py`** rather than a bespoke
scanner. The harness applies the same guarantees to every experiment automatically:
forward-only, append-only, a **day-matched control always**, declared costs, and mean + median +
ticker-clustered CI reported together, with win rate reported but never a pass criterion.

### H-EXP03 — the MACD bullish crossover

**The claim under test.** Buy when the MACD(12,26,9) histogram crosses from at-or-below zero to
above zero while the close is above its 200-day simple moving average. Long-only trend
following. This is arguably **the most widely taught indicator signal in retail trading** — it
ships on every charting platform and appears in essentially every beginner course.

**Rule (frozen; constants live in `experiment_harness.py`, and changing any of them voids the
test and requires a new registration with a new window):**
- **Universe:** the same 40 liquid US large caps as Experiment 02, fixed.
- **Entry condition** (evaluated after the close): MACD histogram crosses `<=0` → `>0` **and**
  `close > SMA(200)`. Max 5 per day, strongest crossover first.
- **Entry price:** the next session's open; signals logged before it.
- **Exits graded:** same-day close and the 5th-session close.
- **Costs:** 0.10% round trip.
- **Benchmark:** day-matched — the equal-weight return of the entire frozen universe over the
  identical window, from the same fetch. The scored quantity is the **excess**.
- **Window:** only signals dated strictly after 2026-07-31 count.

**Pass requires ALL of:** n ≥ 30 post-registration graded signals; **both mean and median**
day-matched excess positive net of costs; a ticker-clustered 95% CI excluding zero; direction
holding across ≥ 3 consecutive weekly snapshots. **Win rate is reported but is explicitly not a
pass criterion.**

**Registered prior.** Published, universally known, and taught to every beginner — which makes
it the *least* likely thing in the world to still contain an edge, since anything this widely
followed has had eighteen years of arbitrage. Registered expectation: **the day-matched excess
is indistinguishable from zero.** Estimated probability it clears the bar: **~1 in 6.** Being
widely believed is not evidence, which is precisely why it is worth testing in public.

**Scope limits.** A verdict describes *this rule*, on *these 40 names*, over *this window*. It
is not a claim about MACD in general, about any author or platform, and it is not advice. No
trade is executed anywhere in this project.

---

## Registration batch #9 — EXPERIMENTS 04 + 05 (calendar/timing), frozen 2026-08-06

Two claims surfaced by the 2026-08-06 exploratory calendar sweep (25 declared tests on QQQ,
1999–2026, BH-FDR(25), split-sample, SPY replication — **0 of 25 survived FDR in-sample**,
which is exactly why these are registered forward rather than believed backward). Both are
TIMING claims on a single asset, so they run on **`calendar_eval.py`**, not
`experiment_harness.py`: the harness's day-matched control is cross-sectional (a signal vs its
universe), and for a timing claim on one ticker the universe IS the position — the correct
control is **time-matched** (other sessions, or the same session's other leg). All other
harness guarantees carry over unchanged: forward-only, append-only, declared costs, mean AND
median AND clustered 95% CI together, win rate reported but never a pass criterion, constants
frozen — changing one voids the test.

Calendar claims have a property worth recording: **there is no signal-capture race.** Whether a
future session is a turn-of-month session is fixed by the exchange calendar; every session has
an overnight and an intraday leg. The Experiment-01 pre-open failure mode cannot occur here by
construction. Grading is derived, idempotent, and can lag without bias.

### H-EXP04 — the turn-of-month effect

**The claim under test.** QQQ's mean close→close return on turn-of-month sessions — the **last
4 plus first 3 trading days of each month** — exceeds its mean on all other sessions.
Documented in the academic literature since the late 1980s (Ariel; Lakonishok & Smidt) and
still sold today in seasonality newsletters and "smart timing" content — a publicly documented
TECHNIQUE, not a named person.

**Rule (frozen; constants live in `calendar_eval.py`):**
- **Asset:** QQQ decides. SPY graded in parallel as a replication read — reported, never a
  pass criterion.
- **Window definition:** last 4 + first 3 trading days, derived from the exchange calendar
  itself. The final (incomplete) month of any fetch grades only its first-3 sessions, since
  its last-4 flags are not yet determined and outcomes are append-only.
- **Scored quantity:** per-TOM-session excess over the contemporaneous non-TOM mean, forward
  window only.
- **Costs:** the claim is scored gross at day level; the strategy expression (~12 round
  trips/yr) is reported with a 0.02%/RT footnote — at that frequency costs cannot decide the
  verdict either way, which is one reason this claim was chosen (selection rule #2).
- **Window:** only sessions strictly after **2026-08-06** count. n ≥ **30 TOM sessions**
  (~4½ months, expected verdict window around **2026-12**).

**Pass requires ALL of:** n ≥ 30 post-registration TOM sessions; TOM mean AND median both
above the non-TOM mean and median; a **month-clustered** 95% CI of the TOM excess excluding
zero (sessions inside one month are not independent evidence); direction holding across ≥ 3
consecutive weekly snapshots. Win rate reported only.

**Registered prior.** In the 1999–2026 backtest the effect is directionally stable in all
three decades and replicates in SPY (t = 2.43 there), but the QQQ t is only 1.41 and the
family-wide FDR pass rate was zero. Forty years of publication is forty years of arbitrage
opportunity. Registered expectation: **more likely than not, no edge** — estimated probability
it clears the bar: **~1 in 3** (the highest prior yet registered, and deliberately so: this is
the strongest surviving candidate from a 25-test sweep, and the register-then-watch discipline
is the point).

**Scope limits.** A verdict describes this window definition on QQQ over this period. It is
not a claim about seasonality in general and not advice. No trade is executed.

### H-EXP05 — overnight vs intraday (an ATTRIBUTION claim, explicitly not a trading claim)

**The claim under test.** QQQ's overnight leg (previous close → open) exceeds its intraday leg
(open → close), per session. In the 1999–2026 backtest this is the strongest structure in the
data: $1 compounded overnight-only grew to ~$35 while intraday-only fell to ~$0.47; the paired
difference is +5.6 bp/session (t = 2.71) and positive in every 5-year block. The claim was
literally productised — the NightShares "night effect" ETFs — and those funds **closed in July
2023**, which is precisely why the registered scope stops at attribution.

**Rule (frozen; constants live in `calendar_eval.py`):**
- **Asset:** QQQ decides; SPY replication read only.
- **Scored quantity:** the per-session **paired difference** overnight − intraday — the same
  day is its own control, the cleanest control in the project.
- **Costs:** none apply to an attribution claim; the report carries a permanent tradeability
  footnote (capturing the overnight leg costs one round trip per session; at 0.02%/RT the mean
  must exceed 2 bp/session net just to break even, before slippage and taxes).
- **Window:** only sessions strictly after **2026-08-06** count. n ≥ **30 sessions**
  (~6 weeks, expected first verdict window around **2026-09**).

**Pass requires ALL of:** n ≥ 30; mean AND median paired difference positive; a
**week-clustered** 95% CI excluding zero; direction holding across ≥ 3 consecutive weekly
snapshots. Win rate reported only.

**Registered prior.** Backed by a large academic literature and 27 years of in-sample
structure, but the gap has been narrowing (intraday positive since 2010) and six weeks is a
short window for a ~5 bp/day effect against ~100 bp/day noise — power is the risk, not
direction. Registered expectation: **direction positive but quite possibly not resolvable at
n = 30; ~1 in 3 it clears at the first snapshot**, higher if allowed to accrue. **BINDING
SCOPE NOTE (mirrors H-RISK):** a pass means the attribution is real over the window. It does
NOT mean the effect is tradeable at retail, and it must never be presented as a tradeable
edge — the NightShares closure is the cited evidence for why.

**Scope limits.** Attribution on QQQ over this window; not advice; no trade executed.

---

## Registration batch #10 — EXPERIMENTS 06–09 (the Tier-A retail-technique family), frozen 2026-08-06

Four techniques currently sold to retail traders, selected from a 2026-08-06 survey of what is
being discussed and sold (Supertrend/"one indicator" video content; swing-trading course
pullback entries; the high-win-rate mean-reversion pitch; breakout-course volatility
contraction). All four are **cross-sectional signal claims on the frozen 40-name large-cap
universe**, so they run on `experiment_harness.py` with every harness guarantee: forward-only,
append-only, day-matched control (the scored quantity is the EXCESS), 0.10% round trip
declared, mean AND median AND ticker-clustered 95% CI together, win rate reported but never a
pass criterion, constants frozen — changing one voids the test. Shared mechanics: entry next
open, exits at the same-day close AND the 5th-session close, max 5 signals/day per experiment
with a declared tie-break. n ≥ 30 per experiment before any verdict.

**Numbering note.** These were drafted as EXP04/05/06/08 and renumbered to **EXP06–EXP09**
before any signal was logged or scored, because batch #9 (registered ~4 minutes earlier the
same evening) took EXP04/EXP05 for the calendar experiments. An ID is a label, not a frozen
constant; no data existed under the old labels.

**FAMILY POLICY, declared before any result exists.** With EXP02–EXP09 running concurrently
(~8 experiments at ~1-in-6 priors), **approximately one chance pass is EXPECTED across the
family**. The published family verdict applies Benjamini–Hochberg FDR across all concurrently
registered experiments; a single pass is reported as *consistent with chance* until it
survives that correction and a fresh forward window. EXP06–EXP09 share one universe, so they
are **correlated tests, not independent replications** — same-day signal overlap across
experiments is reported alongside the verdicts.

### H-EXP06 — the Supertrend flip
Supertrend(10, 3), Wilder ATR, trend flips −1 → +1 at the close. Deliberately **no trend
filter** — the claim as sold has none; adding one would test our idea, not theirs. Tie-break:
largest distance of the close above the flip line. Registered prior: the most heavily
marketed single indicator in current retail video content, at exactly these default settings,
on forty of the most liquid names on earth — expectation **excess indistinguishable from
zero; ~1 in 6 it clears**.

### H-EXP07 — the moving-average pullback
Close above SMA(200); today's low touches or pierces SMA(20); close back above SMA(20).
Tie-break: deepest touch first. Registered prior: the most widely taught swing entry in
existence; the mechanism (short-term reversion inside medium-term momentum) is at least
coherent, which earns the highest prior in this batch: **~1 in 5**. Expectation is still zero
excess — textbook status is what arbitrages an edge away.

### H-EXP08 — Bollinger Band mean reversion
Close below the lower Bollinger Band (20, 2.0) with the close above SMA(200) — the taught,
Connors-style long-only version. Tie-break: most negative z-score first. Registered prior:
the same high-win-rate sales pitch as EXP02's RSI(2) through a different mechanism;
win-rate-flattering by construction (many small reverts, occasional large losses) — exactly
the shape the mean/median/clustered-CI reporting exists to expose. **~1 in 6.**

### H-EXP09 — volatility contraction (NR7) in an uptrend
Today's high–low range strictly the narrowest of the last 7 sessions, close above SMA(200).
Tie-break: narrowest relative range first. **Disclosed deviation:** the sold version buys an
intraday break of the range; ours enters at the next open because the pre-open logging gate
forbids acting on the open print. What is tested is "contraction precedes upward expansion in
uptrends," and every publication of this experiment must say so. Registered prior: contraction
preceding expansion is documented (Crabel); the **direction** is the sold part and the part
with no documented edge. **~1 in 6.**

**Deferred from the same survey** (with reasons, so they are not re-litigated casually):
gap-and-go continuation (frequency on a large-cap universe needs a dry-scan check first;
microcap version fails on costs per EXP01), TTM Squeeze (needs a Keltner built-in), opening
range breakout and ICT/fair-value-gaps (intraday data the project does not ingest), 0DTE and
wheel strategies (options cost model), congress-trade copying (needs a disclosure feed),
AI-picker services (named operators — WEDGE gate, counsel required).

**Scope limits.** Each verdict describes its frozen rule on this universe over its window.
Not advice; no trades executed.

---

## Amendment to H-EXP04 / H-EXP05 (calendar experiments) — 2026-08-07

**Registration dates are UNCHANGED (2026-08-06). Zero outcome rows had been graded when this
amendment was made** — the first grade run had not yet occurred, so no observed data informed
any part of it. This is recorded in full because the standard this project holds others to is
that the *apparatus* gets audited, not just the measurements. An adversarial review one day
after registration found six defects in `calendar_eval.py`. Four were bugs in the measurement
apparatus and were simply fixed. Two changed the pass bar, and those are amended here.

### Fixed without changing the registered rule (apparatus bugs)
- **Partial-bar bias, asymmetric.** The incomplete-month guard deferred every non-TOM session
  of the current month, so the only sessions gradeable on the day they occurred were positions
  0/1/2 of a month — which are *always* turn-of-month. A grade run before the closing bell
  would have frozen a live intraday snapshot into the treatment arm and never into the control
  arm. The CI cron is 21:00 UTC, which is 4:00pm ET in winter — the bell itself, in the months
  EXP04's verdict lands. The evaluator now never grades the final fetched session.
- **Truncated leading month.** TOM position was derived from the fetched session list, so the
  first (partial) month of the ~400-day window had its first three *fetched* sessions flagged
  turn-of-month. The evaluator now never grades sessions in the window's first month.
- **Zero-byte outcomes file.** An interrupted first run left an empty CSV with no header; the
  first data row then became the header and grading raised `KeyError` forever, swallowed by
  the catch-all so CI stayed green while nothing was collected. Fixed here and in
  `experiment_harness.py`, which carried the identical bug and therefore exposed EXP03.
- **Wrong clustering unit.** The last 4 sessions of month M and the first 3 of month M+1 are
  one contiguous 7-session run of market time — the most correlated observations in the
  sample — but were keyed to two different calendar months, understating that correlation.
  The cluster is now the turn-of-month **cycle**, which also puts each cycle's control
  sessions in the same cluster as its treatment sessions, making the comparison
  contemporaneous by construction.

### Amended pass bar (this is the part that changes what the experiments must clear)
- **The confidence interval was the CI of the wrong quantity.** The control mean was computed
  once and subtracted as a *constant* before bootstrapping, so none of the control arm's
  sampling uncertainty reached the interval. Both arms are now resampled and recomputed inside
  every bootstrap draw.
- **Too few clusters, and a verdict republished at every look.** n>=30 sessions is only about
  five clusters, and the verdict line was recomputed on every run with no alpha spending — so
  across a year of looks a no-effect claim had roughly a 1-in-5 chance of printing a pass at
  least once. **Both experiments now additionally require a minimum cluster count, and no
  verdict of any kind is computed or displayed until it is met:**

| | registered 2026-08-06 | amended 2026-08-07 | single verdict date |
|---|---|---|---|
| H-EXP04 | n>=30 TOM sessions | n>=30 **and >=12 complete turn-of-month cycles** | **2027-09-01** (was ~2026-12) |
| H-EXP05 | n>=30 sessions | n>=30 **and >=20 ISO weeks** | **2027-01-04** (was ~2026-09) |

**A floor alone was not enough.** It delays the first look, but after it the verdict would
still have been recomputed on every run, and the alpha leak returns. So each experiment now
also has **ONE pre-declared verdict date**, above. The verdict is computed at the first run on
or after that date at which the floors are met, written once to an append-only
`experiments/EXP0405-CAL-verdicts.csv`, and thereafter **displayed from that file and never
recomputed**. Re-running the evaluator on any later data cannot change a locked verdict, and
that is verified by a test: lock a pass, flip the underlying data to strongly negative, re-run
across four later dates, and the output is byte-identical. One experiment, one look, fixed in
advance.

All other pass criteria are unchanged: mean **and** median both in the claimed direction, a
clustered 95% CI excluding zero, direction holding across >=3 consecutive weekly snapshots,
and win rate reported but never a pass criterion.

### The residual, measured and published rather than assumed away
Simulating the shipped estimator under the null (no effect), the one-sided false-positive rate
of the `CI low > 0` test is:

| clusters | false-positive rate (nominal 2.5%) |
|---|---|
| ~5 (the original bar) | 7.6% — and **12.1%** before the frozen-control-mean fix |
| 8 | 5.1% |
| **12 (the amended EXP04 floor)** | **4.2% ± 0.5%** |
| 20 | ~4.5% (within noise of 12) |

A percentile cluster bootstrap stays modestly anti-conservative at any cluster count reachable
in a sane window, and pushing the floor past 12 buys nothing measurable while costing years.
So the floor is 12 and the residual is disclosed on the live report: a bare "clears the bar" on
EXP04 should be read as roughly a **1-in-24** false-positive risk, not 1-in-40.

**Why amend rather than void.** Voiding and re-registering would reset the window for no gain:
the claims, the universe, the window definitions, the control design and the registration date
are all untouched, and not one row of data had been observed. Amending a pass bar *after*
seeing results would be indefensible; amending it before any result exists, and publishing the
diff, is the honest version. Recorded here so the change is checkable against git history.

**Known and NOT fixed here:** `experiment_harness.py` republishes its verdict at every look
with no alpha spending, exactly as `calendar_eval.py` did. That affects **EXP02 and EXP03**,
which already have graded data, so amending their bar mid-flight is a separate decision with
its own disclosure requirement. Logged, not silently carried.

---

## Amendment to the EXPERIMENT HARNESS (H-EXP03, H-EXP06 … H-EXP09) — 2026-08-07

The same adversarial review that produced the calendar-experiment amendment above found that
`experiment_harness.py` had the identical unlimited-looks property, and it was live for every
experiment the harness runs. Fixed the same day, with the same disclosure standard.

**What was wrong.** From `n >= 30` graded signals onward the verdict line was recomputed on
**every run** — daily in CI — with no alpha spending. A claim with no real effect therefore
had roughly a **1-in-5 chance of printing "clears the bar" at least once** across a year of
snapshots. The registered "direction holding across >=3 consecutive weekly snapshots" rule is
a partial mitigation, but it does not control the error rate.

**What changed — reporting logic only.**
1. **A cluster floor: >= 20 distinct names.** `n` counts trades, but the clustered CI's
   precision is governed by the number of distinct tickers, since repeated bets on one name
   are not independent evidence. Thirty trades spread over four names is not thirty pieces of
   evidence. (This is the H-IND1 effective-sample-size finding applied to the pass bar.)
2. **One pre-declared verdict date per experiment: 2026-11-02.** A floor alone only delays
   the first look. The verdict is now computed at the first run on or after that date at which
   both floors are met, written once to an append-only `experiments/HARNESS-verdicts.csv`, and
   thereafter displayed from that file and **never recomputed**. Verified by test: lock a pass,
   flip the underlying data to strongly negative, re-run across three later dates — the output
   is identical and the verdicts file still holds exactly one row.
3. Any future declaration that omits an explicit `verdict_on` gets one automatically
   (registration + 90 days), so a new experiment cannot ship with unbounded looks by oversight.

**Why this is not the thing we criticise other people for.** Three reasons, and all three have
to hold:
- **No result had been observed.** At the moment of the change, **zero graded outcome rows
  existed for any harness experiment** — signals had been logged since 2026-07-31, but none had
  matured, so there was nothing to see and nothing informed the change. The outcomes files did
  not exist yet.
- **The dates were not chosen from the data.** 2026-11-02 is the batch's already-planned
  continue/kill read date, recorded before this review, and was carried over deliberately
  rather than picked now.
- **The amendment can only make a pass HARDER.** It adds a floor and removes looks; there is
  no configuration of the data under which it makes "clears the bar" easier to print. A
  mid-flight change that can only reduce the chance of declaring your own success is safe in a
  way that a loosening change never is. If we ever propose one that runs the other way, it
  should be refused.

**Not affected: H-EXP02.** Experiment 02 runs on its own `rsi2_scanner.py`, which prints a
maturity flag only and declares no automated verdict, so it never had the republishing
problem. The same one-look discipline applies when its verdict is written up by hand: fix the
evaluation date before looking.

**Unchanged:** every registered rule, universe, entry condition, exit, cost assumption and
registration date. No stored signal or outcome row was altered by this amendment.

---

## Registration batch #11 — H-TSFM1 (foundation-model exit-path forecast), frozen 2026-08-13

**This is not an experiment and gets no EXP number.** Every EXP row in the harness asks
"does this rule make money" — it has an entry, an exit, a cost model and a P&L. H-TSFM1 asks
whether the *path* is forecastable at all. There is no rule, nothing is traded, and nothing
reaches the site. Filing it as EXP10 would be a category error and would also collide with the
gap experiment already earmarked for that slot. **EXP10 (gap) and EXP11 (squeeze) remain free.**

**Why it is worth running.** Selection is closed (Gate 1 FAIL). The exit family is closed
(H-EX1 REFUTED — no rule beat the same-day close). The one durable, repeatedly-measured
feature of the record is spike-then-fade: median MFE **+16.4%** against **−2.8%** at the close.
The remaining question in that family is not "can we trade the fade" but "is the fade
forecastable at all". If a 200M-parameter time-series foundation model cannot beat a random
walk at it, that closes the question cheaply and permanently. **A null is the expected outcome
and is the point** — this is a cheap way to lose, not a search for a win.

| id | hypothesis | direction assumed | data |
|---|---|---|---|
| **H-TSFM1** | does zero-shot **TimesFM 2.5 (200M)** produce a better-calibrated 5-session forward path for a graded pick than a random walk with trailing-volatility quantiles? | **none.** The prior is that it does not: microcap returns are near-efficient and unlike the model's training distribution (Google Trends / Wikipedia pageviews). Stated so the null is not read as a surprise. | `paths.csv` (immutable, hash-chained) as validator; daily closes re-downloaded per ticker as the forecast input |

**Decision point.** The position is already held and session 0 (entry day) has closed. Context
is daily closes through the session-0 close; the target is `log(C_h / C_0)` for h = 1…5. No
look-ahead is possible by construction — the context ends at a session that is fully realised
before the forecast is scored.

**Pre-declared, frozen before any result was computed:**

- **Primary metric:** mean pinball loss over q ∈ {.1, .25, .5, .75, .9} and h ∈ 1…5.
- **Baseline:** `naive_rw` — random walk, quantiles from trailing 60-day volatility scaled by
  √h. *Not* "tomorrow = today": a point forecast has no dispersion and cannot be scored on
  pinball loss, so beating it would be meaningless. `naive_flat` is retained as a
  point-accuracy reference only.
- **Pass bar — all three must hold:** (i) ≥ **5%** lower mean pinball loss than `naive_rw`;
  (ii) a 95% bootstrap CI on the paired difference that excludes zero, **resampled by ticker,
  not by row**; (iii) ≥ **20 distinct tickers**. (ii) and (iii) are the H-IND1 effective-N
  lesson applied directly: 681 paths carry only **144 distinct tickers**, and BJDX alone
  appears 36 times. Repeated bets on one name are not independent evidence.
- **Report-only secondaries, declared here so they cannot be promoted after the fact:** point
  accuracy vs `naive_flat`; MFE-timing hit rate implied by the q90 path. **A pass on a
  secondary with a fail on the primary is a FAIL.**
- **One configuration, one look.** Context 512 bars (min 60), TimesFM 2.5 zero-shot, quantiles
  as above. Any other configuration — different context length, a fine-tune, a different
  quantile set — is a **new hypothesis with its own row**, not a re-read of this one. The
  verdict is written once to `experiments/H-TSFM1-verdict.json` and never recomputed.

**The split-adjustment defence** (the trap from the field note — the one whose error *flips
sign by universe*). `paths.csv` holds prices as of grade time; a vendor restates the whole
history on every split. This harness therefore **never mixes the two sources**. Context and
forward window come from a single call per ticker in a single adjustment basis, so they are
self-consistent whatever has happened since; `paths.csv` is then used **only as a validator**,
by comparing the fresh bars against the immutable stored bars on the six known session dates.
Disagreement beyond 1% means the history was restated → the pick is excluded and counted.
**`paths.csv` is the split detector, not a data source.** Scoring is in log-return space
relative to C₀, which is invariant to a uniform rescaling of a self-consistent series.

**Survivorship is measured, not assumed.** Microcaps halt and delist, and a name that cannot be
downloaded today is not missing at random — it is disproportionately a name that died, which is
exactly where the fade is most violent. Silently dropping those names would flatter any
forecaster, the same defect the 2026-08-09 grading-gap fix closed in `cmd_grade`. Every
exclusion is counted and classified, and the realised outcome of the excluded set (which
survives in `paths.csv` regardless) is compared against the included set on every run.

**The evaluation set is PINNED to `trading_date <= 2026-08-05`.** `paths.csv` is append-only and
grows every time the grader runs — it went from 681 to 731 picks within hours of this
registration being written. An unpinned harness would score a different population on every
invocation, and a later re-run on a larger set is a second look wearing a disguise. **Moving
the pin is a new hypothesis with its own row, not a re-read of H-TSFM1.**

**Measured at registration, before any model was run** (pinned set, reproducible):
690 complete 6-session paths / 147 tickers; **579 scoreable**; exclusions = 74 missing session
dates, **29 restated (the split detector firing)**, 7 non-consecutive sessions, 1 context too
short. **The survivorship check fired: included names average −2.03% over 5 sessions against
−9.43% for the excluded 111.** Any H-TSFM1 result is therefore measured on a survivor-biased
subset that understates the fade by roughly 7 points, and every statement of the result must
carry that sentence.

*Honesty note on these counts.* An earlier draft of this section said 681 paths / 144 tickers
and 27 restatements, from a snapshot taken hours before. The grader back-filled picks dated on
or before the pin, so the totals moved. The **scored set is identical either way — 579 cases,
`naive_rw` mean pinball 0.052670 to six figures** — because every back-filled pick landed in the
exclusions. The counts are restated here rather than quietly overwritten, on the same principle
as the 2026-08-04 late-cohort correction: the record moves, and the movement is disclosed.

**The evaluator was tested before it was trusted** — the calendar_eval lesson, applied on the
day of registration rather than the day after. Running the decision rule 200× on synthetic data
carrying **this record's actual cluster structure** (144 tickers, 681 rows, BJDX 36×):

| decision rule | false "TimesFM is better" rate under a true null |
|---|---|
| bootstrap clustered **by ticker** (registered) | **3.5%** |
| bootstrap resampling **rows** (rejected) | **29.0%** |

A row-resampling bootstrap would have called a coin-flip a win nearly a third of the time. This
is the H-IND1 finding reappearing as a property of the *evaluator* rather than the data.

**Power — and the limit on what a null here can claim.** Against the full pre-declared bar:

| true improvement | pass bar fires |
|---|---|
| 5% | 30.5% |
| 8% | 64.0% |
| 12% | 93.5% |
| 20% | 100% |

So H-TSFM1 reliably detects a **≥12%** improvement and is underpowered at its own 5% threshold.
**A FAIL therefore means "no large effect", not "no effect."** Any write-up that states the null
must state that sentence with it; claiming H-TSFM1 rules out a modest real edge would be an
overclaim of exactly the kind this project exists to catch.

**Disclosure rule if anything is ever shown publicly:** a TimesFM output is a **model
forecast**, not a track-record claim, and must be labelled as such. Nothing from H-TSFM1 goes
near a receipt page, the leaderboard, or the track record.

---

### H-TSFM1 RESULT — run 2026-08-19, verdict sealed, one look taken

**The pre-declared bar was cleared.** Against the registered configuration and the pinned set:

| backend | mean pinball | mean MAE (median forecast) |
|---|---|---|
| `naive_flat` | 0.061618 | 0.123237 |
| **`naive_rw`** (registered baseline) | **0.052670** | 0.123237 |
| **`timesfm`** | **0.047580** | 0.121215 |

Relative improvement **+9.66%** against a **≥5%** bar; clustered 95% CI **[+0.00033, +0.00969]**
excluding zero; **133 distinct tickers** against a floor of 20; n = 579 paired. Sealed to
`experiments/H-TSFM1-verdict.json` and not recomputed.

**What the pass is NOT.** This is a calibration result, not a directional one, and the
decomposition is not ambiguous:

- Pinball loss improved **+9.66%**. Point accuracy of the median forecast improved **+1.64%**.
  The pinball gain is **5.9× the median gain**.
- The internal control settles it. `naive_flat` and `naive_rw` have **identical medians and
  identical MAE to six figures** — they differ only in dispersion — and their pinball loss
  differs by **14.5%**. On this data pinball loss is dominated by the width and shape of the
  bands, not by where the middle of the forecast sits.
- TimesFM's median is barely distinguishable from "no change from the session-0 close." **The
  model cannot tell you which way the fade goes.** What it does better than a constant-σ
  Gaussian random walk is say *how far* the name is likely to travel — and post-spike
  volatility decaying in a predictable way is a known property of volatility, not an edge.

**This is H-RISK1/H-RISK2 arriving a second time by a different road:** the record carries
information about **magnitude, not direction**. That finding is binding here in exactly the same
way. H-TSFM1 **does not** reopen Gate 1, **does not** imply anything is tradeable, **does not**
disturb H-EX1 (REFUTED — no exit rule beat the same-day close), and is **not** alpha. A
better-calibrated volatility band on an instrument with no forecastable direction has no
monetisable use here.

**Four caveats that travel with the number, and must travel with it anywhere it is repeated:**

1. **Survivor-biased subset.** 111 of 690 pinned picks are unscoreable; the excluded names
   average **−9.43%** over five sessions against **−2.03%** for the included. The result is
   measured on the names that survived to be downloadable.
2. **The CI lower bound is not stable.** The sealed run gave `lo = +0.00022`; an independent
   re-run of the same configuration gave `lo = +0.00033`. TimesFM inference is not
   bit-deterministic. The point estimate reproduces to two decimals; the bound nearest zero
   moves by ~50% of itself between runs. **The pass is real but it is not comfortable.**
3. **Possible training contamination, unverified.** The picks are dated June–August 2026. The
   training cutoff of TimesFM 2.5 has **not** been established here, so leakage of 2026 equity
   history into the model cannot presently be ruled out. Until someone checks the model card
   this stays an open hole in the claim, not a footnote.
4. **Underpowered at its own threshold**, as registered: the bar fires 30.5% of the time at a
   true 5% effect. The observed +9.66% sits in a region where the test has roughly 64–93%
   power, so the estimate should be treated as noisy in magnitude even though the sign is clear.

**What this closes.** The remaining open question in the exit family was whether the fade path
is forecastable at all. The answer is: **its width is, its direction is not.** That is the same
answer the risk work gave, and the exit family can now be treated as closed on both counts.

**No follow-on configuration is authorised under this row.** A fine-tune, a longer context, or a
different quantile set is a new hypothesis with its own registration — and given the result
above, the burden on any such proposal is to explain what a better volatility band would be
*used for* before it is run.

---

## Amendment to batch #7 — H-EXP02 gets one pre-declared evaluation date, frozen 2026-08-28

**Written before looking.** No H-EXP02 outcome file was opened in the course of writing this
amendment. The only H-EXP02 artefacts read were its registration text above and the declaration
block of `rsi2_scanner.py` — neither contains a result.

**What was missing.** Batch #10's amendment gave every harness experiment (EXP03, EXP06–09) one
pre-declared `verdict_on`, computed once, written to an append-only file and never recomputed. It
deliberately exempted H-EXP02, on the grounds that `rsi2_scanner.py` "prints a maturity flag only
and declares no automated verdict, so it never had the republishing problem" — and noted that the
same one-look discipline applies "when its verdict is written up by hand: fix the evaluation date
before looking."

That was right about the mechanism and incomplete as a control. Removing the *automated*
republishing problem does not remove the *human* one, and the date it told us to fix was never
actually fixed. H-EXP02's pass bar requires "the direction holding across ≥ 3 consecutive weekly
snapshots" — a criterion checked repeatedly by construction. With no date declared, nothing stood
between us and writing the verdict on whichever week the bar first happened to be met. That is the
multiple-looks problem in a hand-written coat, and it is the specific failure this project exists
to point at in other people's records.

**The amendment — two changes, both tightening.**

1. **H-EXP02's evaluation date is 2026-11-02.** The verdict is written once, from the state of
   `rsi2_outcomes.csv` at the first read on or after that date at which the floors are met, and is
   not revised afterwards. Weekly snapshots keep being recorded — the ≥ 3-consecutive-snapshot
   condition remains part of the bar — but observing one is not an occasion to declare a verdict.

2. **A cluster floor of ≥ 20 distinct tickers is added to the pass bar**, matching the floor batch
   #10 applied to the harness experiments. `n` counts trades, but the clustered CI's precision is
   governed by the number of distinct names, since repeated bets on one ticker are not independent
   evidence. Thirty trades spread over four names is not thirty pieces of evidence. This is the
   H-IND1 effective-sample-size finding, applied here as it already is everywhere else.

**Why 2026-11-02, and why that is not a choice made from the data.** It is the date already
recorded for EXP03 and EXP06–09, fixed in batch #10 at a moment when *zero* graded harness outcome
rows existed. It is carried over here rather than picked now. It also makes the family policy
computable: that policy names **EXP02–EXP09** as one concurrently-registered family and applies
Benjamini–Hochberg FDR across it. A family correction across experiments read on different dates is
not a correction at all — aligning EXP02's read to the family's is what lets the declared FDR
actually be applied. Registration was 2026-07-29, so this is registration + 96 days, comfortably
past the registration + 90 fallback batch #10 declared for any future entry that omits a date.

**Why this is safe by this project's own test.** Both changes can only make a pass *harder*: one
removes looks, the other adds a floor. There is no configuration of the data under which either
makes "clears the bar" easier to print. A mid-flight amendment that can only reduce the chance of
declaring your own success is safe in a way a loosening one never is — and if we ever propose one
that runs the other way, it should be refused.

**Unchanged:** every registered rule, universe, entry condition, exit, cost assumption and
registration date. The win rate remains reported and remains explicitly not a pass criterion. No
stored signal or outcome row was altered by this amendment.

---

## Amendment to batch #6 — H-RISK1's direction test covers BOTH horizons, frozen 2026-09-25

**What was wrong.** H-RISK1's pass bar has two halves. The second half, the discriminant, reads:
*"the rho between `score` and signed return REMAINING NON-SIGNIFICANT. A result where the score
predicts magnitude* and *direction fails this hypothesis as stated."* `risk_eval.py` computes the
signed-return rho at two horizons, same-day and 5-day, and its public report has labelled **both**
lines *"(must stay ns)"* since the day it shipped. The verdict code checked only the same-day one.

On 2026-09-23 that gap started to matter. The v0.3 cohort's report printed **"PASSES all H-RISK1
criteria"** directly under its own line reading *"score -> 5-day return (must stay ns): rho=−0.199
CI[−0.331, −0.060] n=245 tickers=203 **SIG**"*. The page contradicted itself, and the
contradiction flattered us.

**The amendment — one change, tightening.** The discriminant now requires the signed-return rho to
be non-significant at **both** horizons, same-day **and** 5-day. A missing horizon now counts as a
failure where it previously did not count at all. `risk_eval.py` does this in one function,
`h_risk1_verdict()`, which also prints *why* a cohort is not established. Its selftest now includes
the exact case above: magnitude passes, 5-day direction is significant, and the verdict must refuse.

**Consequence, stated before anyone reads it as a loss.** v0.3 goes from "PASSES" to **"not yet
established"**. The magnitude half still holds there (|MAE| rho +0.265, range rho +0.339, both
significant across 203 tickers). What fails is the claim that the score is *direction-free*. On the
market-wide universe, higher-scored names have gone on to do **worse** over five days. That is
Finding A (hot names fade) showing up again in a second universe. It is **not** registered as a
finding by this amendment. Registering it would require a new dated entry and a fresh out-of-sample
window starting on that date. v0.2 is unaffected: its 5-day rho is non-significant, and it was
already "not yet established" on the |MAE| half.

**Why this is not a post-hoc rule change.** The 2026-09-23 audit refused to re-tune an exclusion
after seeing its effect on the figures, and that precedent is right. This amendment is different
in kind. It does not choose a new rule. It makes the code enforce the rule the registration wrote
and the report has always displayed. The auditor's job, per that same entry, *"is to check that the
page says what the code does"*. Here the page and the code disagreed, and the page was the
stricter one. Relaxing the page to match the code would have been the post-hoc move: it would
loosen a displayed criterion after seeing that the looser one passes. By this project's standing
test (see the H-EXP02 amendment, 2026-08-28), a mid-flight change that can only make a pass harder
is safe, and this one can only make a pass harder.

**Unchanged:** the registration date (2026-07-29), cohorts, the ticker-clustered bootstrap, the
magnitude criteria, the ≥ 3 consecutive-snapshot rule, H-RISK2 in full, the binding
"volatility persistence, not alpha" framing, and every stored row. `risk_snapshots.csv` keeps its
schema. No outcome, pick or snapshot row was altered.

## H-JEV1 — Jev-flagged filings and drawdown depth, registered 2026-09-30

Full registration: `REGISTRATION-H-JEV1.md` (analysis frozen in `jev_backfill.py`, same commit).
Claim: picks with a filing that Jev reads as a risk event (any `auto`/`review` route) have a deeper
`mae_5d` than unflagged picks in the same cohort × score tercile. PASS = D ≤ −3.0pp, clustered CI
upper < 0, ≥ 25 tickers per arm, on the **forward** window 2026-10-01 → 2026-12-31 only (one look
on/after 2027-01-11). Part A (2026-06-01 → 2026-09-30) is retrospective and cannot pass.
Binding framing: a risk label, not alpha; selection unchanged.

## H-JEV2 — 8-K risk events and drawdown depth, registered 2026-10-01

Full registration: `REGISTRATION-H-JEV2.md`. Forward window 2026-10-02 → 2026-12-31 (one look on/after
2027-01-11). Chosen after seeing H-JEV1 Part A's S2 result, which is disclosed in the registration and
is not evidence. Same bar as H-JEV1; the two are judged together under Holm (H-JEV1 amendment 2).

## Implementation note — the 2026-11-02 family read is now code (`family_verdict.py`), frozen 2026-10-23

**Written before the read. No outcome value from any EXP02–EXP09 file was opened.** Only row
counts and last dates were checked, to confirm the pipelines are logging. Two gaps would otherwise
have been improvised on verdict day: the batch #10 FAMILY POLICY (BH-FDR across EXP02–EXP09) had no
code, and H-EXP02 had no automatic lock (`rsi2_scanner.py` prints "write it ONCE, today"). Every
choice below is either already registered or the stricter of the readings available.

1. **H-EXP02 primary exit = `excess_1d`** (same-session). This is the headline `rsi2_scanner.py` has
   printed since registration and what the harness scores for EXP03/06–09. The 5-session and
   RSI(2) > 70 exits are reported as secondary and **cannot rescue a fail**.
2. **H-EXP02 weekly snapshots were never stored**, although the 2026-08-28 amendment says they "keep
   being recorded". They are rebuilt exactly: `rsi2_outcomes.csv` is append-only and stamps
   `graded_at` on every row, so the state on any Saturday is the rows graded on or before it, and git
   history shows the file was never rewritten. "Direction holding across ≥ 3 consecutive weekly
   snapshots" = **the last three Saturdays up to the read** each show mean AND median on the same side
   of zero as the read. That is stricter than "any three": the run has to end at the read.
3. **H-EXP02 interval** uses the harness's own cluster bootstrap (BOOT 3000, seed 7), so it is computed
   the same way as EXP03/06–09. It locks once to `experiments/EXP02-verdict.csv` at the first run on or
   after 2026-11-02 where n ≥ 30 and ≥ 20 tickers. If the floors are not met it says UNDERPOWERED and
   locks later, as the harness does.
4. **Family correction:** two-sided p from the same bootstrap that produced each interval;
   Benjamini–Hochberg at **q = 0.05**; **m = 8 always** (the declared family). EXP04/EXP05 (read in
   2027) and any experiment not yet locked count as **p = 1**. A larger m and p = 1 placeholders can
   only make survival harder.
5. **One look per experiment:** an experiment's corrected status is computed at the run where its own
   verdict first locks, from the p-values locked by then, and is appended to `experiments/FAMILY-fdr.csv`.
   It is never recomputed, and a later lock cannot revise an earlier row. A pass that does not survive
   is published as *consistent with chance*, as the family policy already says.

None of this changes a rule, universe, entry, exit, cost, floor, date or stored row. It makes the
registered read mechanical so it cannot be steered on the day.


## Amendment — registration standard and three harness fixes, 2026-11-25

**Written after the 2026-11-02 verdicts were locked and published, as a post-hoc review of H-EXP03.**
Nothing here re-decides any verdict, changes a registered rule, or alters a stored row. Every
harness verdict locked so far (EXP03, EXP06, EXP07, EXP08, EXP09) reads NO EDGE DETECTED, and none
of the changes below can move one.

**Why.** H-EXP03 locked at n = 58 over 30 names with a ticker-clustered 95% CI of [−0.31, +0.31]
percentage points. The 30-trade floor was a convention, not derived from an effect size, and no
registration in the harness family named the effect it was looking for. With a bootstrap standard
error of about 0.155 points, the test's minimum detectable effect at 80% power was about 0.44 points
per trade; a true 0.10-point edge had about a 10% chance of showing. The five-outcome legend on
`experiments.html` defines UNDERPOWERED against "the effect the registration said we were looking
for", so without a named effect that label could never apply and INCONCLUSIVE was the default.
`null_bounds.py` re-derives these figures from the locked rows.

**1. Registration standard, for every registration dated 2026-11-25 or later.** Before the window
opens, a registration states:
- a **smallest effect size of interest** (SESOI) on the primary metric, in its units;
- a **power calculation** for that SESOI at the declared α, with the variance it assumes and where
  that variance came from, and the sample size (or date) it implies. Floors are set from it, not by
  convention;
- the **primary horizon**, named once, and which exits are secondary (secondaries cannot rescue a
  fail);
- the **unit of dependence** the interval clusters on (ticker, date, or both), with a reason;
- which legs pay the declared cost (`cost_on` below);
- the **decision rule** in four parts: an edge (interval excludes zero on the positive side), harmful
  (excludes zero on the negative side), equivalent to zero (two one-sided tests at ±SESOI), or
  undetermined, which is published as UNDERPOWERED.

**2. Criterion 4 is now code.** Every harness registration (H-EXP03, H-EXP06…09) requires the
direction to hold across ≥ 3 consecutive weekly snapshots, but `experiment_harness.py` never checked
it; only `family_verdict.py` did, for H-EXP02. The harness now applies the same rule
(`snapshots_hold`, with a selftest): a pass also needs the last three Saturdays up to the read to show
mean AND median on the same side of zero. No locked verdict was a pass, so none is affected.

**3. Cost leg is declared.** In the harness the 0.10% round trip is charged to the trade AND to the
day-matched control, so it cancels in `excess_1d`: the excess measures selection against a random
same-moment entry, not profit against a passive holder. That stays the frozen rule for every
experiment registered before today (`cost_on` defaults to `"both"`, and the selftest refuses an
existing declaration that sets it). A new registration may declare `cost_on="strategy"`.

**4. A date-clustered interval is reported beside the registered one.** In H-EXP03's locked sample
the within-date correlation is +0.38 and the within-ticker correlation is −0.17, so the
ticker-clustered bootstrap runs narrow (date-clustered 95% CI [−0.34, +0.39]). The report now prints a
date-clustered interval next to each registered interval. No verdict reads it.

**Also disclosed.** H-EXP03 is labelled "registered 2026-07-31"; the rule's first commit to the public
repository is dated 2026-08-01, and the first counted signal is dated 2026-08-03. No scored data
predates either date. A post-hoc review also looked at the 7 EXP03 rows graded after the lock, so any
confirmatory follow-up must open its own window after its own registration date.

## Registration batch #12 — EXPERIMENT 13, the relaunch on the S&P 500, frozen 2026-11-27

**The claim under test, six times.** The six cross-sectional rules that ended INCONCLUSIVE on the
frozen 40-name universe (H-EXP02 RSI(2), H-EXP03 MACD, H-EXP06 Supertrend, H-EXP07 SMA pullback,
H-EXP08 Bollinger reversion, H-EXP09 NR7) are re-run as six arms of one new experiment, **13A–13F**,
on a universe 12.6 times larger, under the 2026-11-25 registration standard. Each entry rule is the
registered one, unchanged (constants in `experiment_harness.py`, `EXPERIMENTS_V2`). This is a new
experiment with a new window. It does not reopen, extend or re-decide any locked verdict.

**Why a relaunch, and why the first run used 40 names.** The 40-name list was chosen at H-EXP02's
registration for liquidity (a 0.10% round trip, so cost could not explain a null) and stability
(a fixed list that could not drift). A short list also kept the daily download small on the free
data feed the project runs on. It was never sized for power: no registration named the effect it
was looking for, and the locked results could only rule out large edges (H-EXP03: minimum
detectable effect ≈ 0.44 pp per same-session trade at 80% power). The 2026-11-25 amendment is the
fix; this batch applies it.

**What the 40-name data teach about sample size, stated before any EXP13 signal exists.** In the
six locked 40-name samples the 5-session excess has a standard deviation of about 4.0 pp (median
of 4.12, 6.02, 3.93, 3.32, 3.27, 4.17) and a same-date correlation of about 0.35 (median of 0.63,
0.53, 0.10, 0.57, −0.06, 0.18). Same-day signals move together, so **the number of trading
sessions, not the number of names, is the binding unit**: ten trades on one day carry about 2.4
trades' worth of independent evidence. A bigger universe fills every session and allows a larger
daily cap; it cannot replace time.

**Rule (frozen; every arm):**
- **Universe:** the S&P 500 constituent list as published in the open dataset
  github.com/datasets/s-and-p-500-companies (`data/constituents.csv`, fetched 2026-11-26, SHA-256
  `5307d7ebfe868913b59c53463993b4ce4544a9bd031cf9d4fe4f093d743c4995`), 503 share classes across
  all 11 GICS sectors, committed as `universes/sp500-2026-11-26.csv` with Yahoo symbols (BRK.B →
  BRK-B). Fixed: adding or removing a name voids the experiment. It is the list as published that
  day, not a claim about the index's true membership; a name that stops trading drops out.
  Large caps only, on purpose: the 0.10% cost stays credible across the whole list.
- **Entry:** each arm's registered rule, evaluated after the close; at most **10** signals per
  arm per day, the registered tie-break first. Next session's open; signals logged before it.
- **Primary metric:** the **5-session excess** over the day-matched control (closer to how the
  trend rules are taught than a same-session exit, and the published exit horizon of the
  mean-reversion rules). The same-session excess is reported as secondary and cannot rescue a fail.
- **Control:** the equal-weight return of the rest of the universe over the identical window,
  **leaving the traded name out**.
- **Costs:** 0.10% round trip, charged to the trade only (`cost_on="strategy"`), so the excess is
  the edge over holding the universe, not over a costless same-moment entry.
- **Window:** signals dated strictly after 2026-11-27.

**Planning (the power calculation the standard requires).** SESOI **±0.50 pp per 5-session trade**.
Two-sided α = 0.05/6, so a lone arm can survive the family correction; 80% power. With SD 4.0 and
same-date correlation 0.35 at 10 signals a day: ≈ 775 effective trades ÷ ≈ 2.41 per session ≈
**322 sessions**. `planned_sessions()` in the harness reproduces this, and a selftest pins it.
**Floors: ≥ 330 distinct signal sessions, ≥ 1,000 graded trades and ≥ 100 distinct names.** At the
signal rates seen on 40 names, scaled to 503, every arm should signal on nearly every session, so
the floors should be met in roughly 16 months (about March 2028). An arm that averages fewer than
10 signals a day carries less evidence per session and is somewhat underpowered at its floor;
that is disclosed now rather than fixed later.

**Inference.** Mean of the primary metric with a **two-way cluster-robust standard error** (ticker
and signal date; Cameron, Gelbach & Miller 2011). 95% and 90% intervals from that standard error.

**Decision rule (four outcomes, frozen):**
1. **CLEARS THE BAR**: the 95% CI is above zero, mean AND median are positive, and the direction
   held across the last 3 weekly snapshots.
2. **SIGNIFICANTLY NEGATIVE**: the 95% CI is below zero.
3. **EQUIVALENT TO ZERO**: the 90% CI lies inside (−0.50, +0.50) pp (two one-sided tests at the
   SESOI).
4. **UNDERPOWERED**: none of the above.

**One look.** Before the floors: the report shows counts only (trades, names, sessions), with no
mean, interval or verdict language, so no running number is watched. At the first run where all
three floors are met, each arm's verdict is computed once and appended to
`experiments/EXP13-verdicts.csv`, never recomputed.

**Family.** The six arms are one family, **m = 6**, Benjamini–Hochberg at q = 0.05, unlocked arms
counted as p = 1, appended to `experiments/EXP13-fdr.csv` at each arm's lock. The arms share a
universe and many sessions, so they are correlated tests, not independent replications. This
family is separate from the EXP02–EXP09 family, whose reads are final.

**Registered prior.** Every arm is expected to be **equivalent to zero** at ±0.50 pp. These rules
are published, taught and widely followed, and none showed anything on 40 names. A pass would be
surprising, and would be reported with the same scope limits as every verdict here.

**Scope limits.** A verdict describes these rules, on this list, over this window. It is not a
claim about any author, platform or educator, and it is not advice. No trade is executed.

**Runs.** On the existing daily GitHub Actions workflow, through the harness steps already there
(one chunked free fetch of the 503 names per run). Nothing runs on Vercel.

## Amendment to batch #12 (Experiment 13) — SESOI ±0.75 pp, floor 150 sessions, 2026-11-26

**Made before any Experiment 13 data existed.** At the time of this change no file under
`experiments/` held a single EXP13 signal or outcome: the batch was merged to `main` on 2026-11-26 at
05:50 UTC, the daily workflow had not run since, and only signals dated strictly after 2026-11-27
count. Nothing was observed, so nothing could have informed the change. The owner chose it to get a
read in months rather than years.

**What changed.**
- **SESOI: ±0.50 → ±0.75 pp per 5-session trade.** This sets both the effect the power calculation
  targets and the equivalence bound in outcome 3 (the 90% CI must now lie inside (−0.75, +0.75)).
- **Floor: 330 → 150 distinct signal sessions.** Same inputs as registered (SD 4.0, same-date
  correlation 0.35, 10 signals a day, α = 0.05/6, 80% power): ≈ 344 effective trades ÷ ≈ 2.41 per
  session ≈ 143 sessions, rounded up to 150. `planned_sessions()` now defaults to 0.75 and its
  selftest pins both the amended and the registered arithmetic. Expected read: about July 2027.
- The registered prior now reads "equivalent to zero at ±0.75 pp".

**What this costs, said plainly.** The test is now sized to find an edge of 0.75 pp per 5-session trade
or larger, and an EQUIVALENT TO ZERO verdict now rules out only edges of that size. A smaller real edge
would more likely come back UNDERPOWERED. That is the trade for an answer in about seven months
instead of about sixteen.

**Unchanged:** universe, entries, exit, control, costs, clustering, the other two floors (1,000 trades,
100 names), the four outcomes, the one-look rule and the family correction (m = 6).

## Exploratory backtest for Experiment 13 — plan fixed 2026-11-26 (not a registration, no verdict)

**What this is.** An early, retrospective read on the six Experiment 13 rules: the same entries, exit,
control and cost replayed on past prices. It is **exploratory**. It does not count toward, change, or
stand in for Experiment 13, which is judged only by its forward test and its one look (batch #12 and
its 2026-11-26 amendment). Per `ROADMAP.md`, the forward log is the only judge and a backtest selects
variables. The owner asked for it ("Add historical run").

**Fixed before any result existed.** This text, `backtest_exp13.py` and its workflow are committed
before the script has ever run on real prices (the commit order on the branch is the proof). Nothing
below may change after the first run; any change is a new dated entry, and the first run's outputs
stay as published.

**Window.** Signal dates 2005-01-03 to 2025-12-31 inclusive. Prices fetched 2003-01-01 to 2026-01-31
for indicator warm-up and exits.

**Data.** Yahoo daily bars through `yfinance` 1.7.0 with `auto_adjust=False`, as the forward harness
uses: split-adjusted, dividends not included. Free, fetched in GitHub Actions; nothing on Vercel.

**Two universes, both reported.**
- **A, the frozen list:** the 503 names of `universes/sp500-2026-11-26.csv` on every date. Today's
  members looked back on: survivorship bias by construction.
- **B, point-in-time (the headline read):** on each date, the S&P 500 members in the latest snapshot
  dated on or before it, from `universes/sp500-pit-fja05680-2026-08-18.csv` (a copy of "S&P 500
  Historical Components & Changes" from github.com/fja05680/sp500, MIT licence, Farrell J. Aultman;
  2,720 snapshots 1996-01-02 to 2026-08-18; SHA-256 36326709d46d6cd25834de5df457b16f5f96fad3a06b9beac28f7b88aa0b0d54).
  Symbols map "." to "-". Only names Yahoo still serves can be used; most delisted members are
  missing. The share of member-days with data is measured by year and published (`coverage.csv`).

**Rules, unchanged from batch #12.** The six entry functions of `experiment_harness.py` (MACD cross,
RSI(2) < 5, Supertrend flip, SMA(20) pullback, Bollinger reversion, NR7), each computed over the name's
whole history; `backtest_exp13.py selftest` checks them bar for bar against the harness functions. A
name is eligible on a date if it is in the universe, has a bar that day and has more than 210 bars to
that date. At most 10 signals a day per arm, lowest `rank_metric` first (ties: list order for A,
alphabetical for B). Entry at the next session's open; exit at the close 5 sessions after the entry
day; 0.10 pp charged on the trade only. Control: the equal-weight mean of the same window's return,
uncharged, over every other eligible name that day (at least 10 names). A signal whose name has no
exit bar (delisted) is counted as not graded, as the harness would leave it. Indicators in the forward
test run on a trailing ~500-calendar-day window; here they run on full history, so moving-average seeds
differ slightly before they converge.

**Statistics, per universe and arm.** Primary: the 5-session excess. Mean, median, two-way cluster-robust
standard error (CR1, ticker × signal date, as `twoway_se`), 95% and 90% intervals, two-sided normal p;
Benjamini–Hochberg across the six arms at q = 0.05, within each universe. Robustness: the same SE with
dates coarsened to calendar months (overlapping 5-session windows correlate across adjacent dates).
Same-session excess is secondary. Split halves 2005-01-03 to 2014-12-31 and 2015-01-01 to 2025-12-31.
Excess by calendar year is published but not tested.

**Labels (exploratory, never verdict language).**
- *positive in both halves:* 95% CI above zero, mean and median above zero, and both halves' means above zero;
- *negative:* 95% CI below zero;
- *inside ±0.75 pp:* 90% CI inside (−0.75, +0.75), the Experiment 13 bound;
- *unclear:* none of these.

**Known limits, stated now.** Survivorship (A by construction; B where delisted names are missing,
which removes many losers); a symbol Yahoo now uses for a different company could be misread in B;
no dividends (the control lacks them too, so they mostly net out of the excess); Yahoo data errors;
in-sample by definition, and a 21-year average need not hold in 2027. With tens of thousands of trades
the intervals will be narrow, so a statistically clear difference may still be economically small.

**Outputs** (written once by the workflow to `backtests/exp13-history/`): `summary.csv`, `by_year.csv`,
`coverage.csv`, `run.csv` (run metadata and a SHA-256 fingerprint of the price data used) and
`trades.csv.gz` (every graded trade), so every published number can be re-derived.

## Exploratory backtest for Experiment 13 — second run with filled coverage, plan fixed 2026-11-27

**Why.** The first run (2026-11-26, `backtests/exp13-history/`) had prices for only 53% of
point-in-time member-days in 2005, rising to 97% in 2025. The owner asked to fill that gap and
rerun. A diagnostic (`coverage_probe_exp13.py`, report in `backtests/exp13-history/coverage-probe/`)
found 318 point-in-time members with no usable Yahoo history. Alpaca's free SIP history (since
2016, the project's existing keys) has in-membership bars for 146 of them. Stooq was unreachable
from GitHub Actions. No free, licensed source was found for members that left before 2016. A
public GitHub dataset claiming full coverage carries no licence and states that it rests on CRSP
and Tiingo data, which their terms do not let others republish, so it is not used.

**Fixed before the second run, which has not run yet.** Everything in the first plan stands
(window, rules, exit, control, cost, statistics, labels, halves, robustness SE). Only universe
B's price data changes, filled in this order for each member with no usable Yahoo history:
1. **Renamed companies.** If Alpaca's split-adjusted SIP close for the old symbol matches the
   Yahoo close of a current symbol within 1% on at least 95% of at least 60 common dates, the
   member is treated as that security, and the Yahoo history is used for the member's dates in
   every year. On a date when both symbols are listed as members, the old symbol is skipped.
2. **Otherwise, Alpaca.** The member's Alpaca SIP daily bars (split-adjusted, no dividends, like
   Yahoo's) are used on its own dates from 2016.
3. Members still without data stay missing, and coverage is reported by year as before.

Universe A is unchanged. Outputs go to `backtests/exp13-history/run2-filled/`. The first run's
outputs stay as published. Both runs are reported. The headline becomes run 2's universe B.
Known limits: members that left before 2016 remain mostly missing; Alpaca's and Yahoo's opens
and closes come from different vendors; label rules are the same.

## Registration batch #13 — EXPERIMENT 14, income funds vs QQQ at matched risk, frozen on merge

**Freeze date.** Written 2026-12-10. The rule is frozen on the date this entry is merged to `main`:
the merge commit's date is the freeze date, and every date below that says "freeze date" means it.
Nothing below may change after the merge; any change is a new dated entry. When this was written,
no Experiment 14 price had been fetched, no week had been scored and no tracking error had been
computed. The owner chose the 12-month design on 2026-12-10 ("Yes agreed. As long as we have
historical record."), so the history run below is part of this registration's record, not an
optional extra.

**The claim under test, three times.** Nasdaq-100 "income" ETFs are sold as a way to keep most of
the Nasdaq's return while paying a large monthly distribution with less volatility. Each fund's
stated aim, from its issuer's page:

| Arm | Fund | Stated aim | Started | Expense ratio |
|---|---|---|---|---|
| 14A | JEPQ (JPMorgan Nasdaq Equity Premium Income ETF) | monthly income and Nasdaq-100 exposure with less volatility, by writing calls on the Nasdaq-100 | 2022-05-03 | 0.35% |
| 14B | QQQI (NEOS Nasdaq-100 High Income ETF) | "high monthly income in a tax efficient manner with the potential for equity appreciation" | 2024-01-29 | 0.68% |
| 14C | QYLD (Global X Nasdaq 100 Covered Call ETF) | results that "correspond generally to the price and yield performance" of the Cboe Nasdaq-100 BuyWrite V2 Index | 2013-12-11 | 0.60% |

Start dates and expense ratios were read on 2026-12-10 from the Global X and NEOS fund pages and,
for JEPQ, a market-data profile page (the JPMorgan page did not load). They describe the funds;
none of them enters the rule.

A distribution rate is not a return: each payment comes out of the fund's own value, and its price
drops by the payment on the ex-date. The question this experiment answers is the one an investor
faces: **with every distribution reinvested, did the fund beat a plain QQQ position carrying the same
market risk?**

**Why "the same market risk".** These funds swing less than QQQ, so comparing them with 100% QQQ
mostly measures how much less of the Nasdaq they own. The fair control holds QQQ in proportion to the
fund's measured sensitivity to QQQ (its beta) and the rest in Treasury bills. A fund can trail 100% QQQ
in a rally and still beat that control; a fund that trails the control gave up return its lower risk
does not explain. The raw comparison with 100% QQQ is reported, because it is what most people ask,
and it never decides the verdict.

**Rule (frozen; every arm).**
- **Assets:** JEPQ, QQQI, QYLD. Fixed list: adding or removing a fund voids the experiment. A fund
  that closes or merges stops counting on its last trading day, and its scored weeks stand.
- **Unit:** one week, from the last session of one calendar week to the last session of the next
  (normally Friday close to Friday close). Weeks do not overlap.
- **Return:** total return with every distribution reinvested at that day's close on its ex-date,
  computed from unadjusted closes plus the distribution history, for the fund, QQQ and BIL alike.
- **Control:** `beta × QQQ + (1 − beta) × BIL`, where BIL (the SPDR Bloomberg 1-3 Month T-Bill ETF)
  stands in for cash and comes from the same data feed. **Beta** is the least-squares slope of the
  fund's weekly total return on QQQ's over the **104 weeks ending with the week before** the week
  being scored, re-estimated every week and clipped to [0, 1]. It uses past weeks only.
- **Primary metric:** weekly **excess** = fund total return − control total return, reported weekly
  and as an annual rate (mean weekly excess × 52).
- **Secondary, reported and never deciding:** excess over 100% QQQ; beta over time; volatility of fund
  vs QQQ; up- and down-capture against QQQ; distributions paid vs total return. A secondary cannot
  rescue a fail.
- **Costs:** none charged. Each fund's expenses are already in its price, as are QQQ's and BIL's. The
  control's weekly rebalancing is treated as free, which flatters the control slightly; that is
  disclosed, not modelled. Taxes are ignored, so QQQI's tax-efficiency claim is **not** tested.
- **Window:** only weeks that **start after the freeze date** count.
- **Data:** Yahoo daily bars and distributions through `yfinance` (as `data_provider.py` uses),
  fetched in GitHub Actions. Nothing runs on Vercel. Weeks are derived from prices after the fact,
  as in `calendar_eval.py`, so there is no signal to capture and a late first run loses nothing.

**Planning (the power calculation the 2026-11-25 standard requires).** The precision of a mean return
depends on how much calendar time it covers, not on how often it is sampled. With tracking error TE
(the standard deviation of the weekly excess, × √52), the standard error of the annual excess after
Y years is TE ÷ √Y. At 80% power and two-sided α = 0.05/3 (so a lone arm can survive the family
correction), the smallest detectable gap is (2.394 + 0.842) × TE ÷ √Y ≈ **3.24 × TE ÷ √Y**.

**SESOI, set by a formula fixed now, from data dated before the freeze.** For each arm,
`TE_pre` = the standard deviation, × √52, of the weekly excess over the **104 weeks ending with the
last week completed on or before the freeze date**, using a single beta fitted over those same 104
weeks (clipped to [0, 1]). Then **SESOI = 3.24 × TE_pre, rounded up to the next whole percentage
point a year**. It uses only prices dated on or before the freeze date, so computing it after the
merge cannot see any scored week. It is written once to `experiments/EXP14-sesoi.csv` (with the
weeks used and a SHA-256 of the prices) before the first forward week is graded, and never
recomputed. TE_pre is an in-sample residual, so it may run a little below the forward TE; that would
make the test slightly weaker than planned, and the realised TE is reported beside it at the verdict.

**Choice made, said plainly.** The verdict comes after about one year, so the test is built to find
only a large gap, about 3.24 times each fund's tracking error. An EQUIVALENT TO ZERO verdict would rule
out only gaps that large, and a modest real gap would most likely come back UNDERPOWERED. The
alternative considered was a fixed SESOI of ±4 pp a year, which at a TE near 5 pp would need about 16
years of forward weeks. The history run below is the owner's condition for this choice and covers the
smaller-gap question in the open, labelled as exploratory.

**Verdict date and floor.** Each arm's verdict is read on the first weekly run after the window's
**52nd week** ends (with a merge in December 2026, about 2027-12-10), provided that arm has at least
**50 scored weeks**; a week with missing data for the fund, QQQ or BIL is not scored. An arm below the
floor on that date reads on the first run where it reaches 50. A fund that closes before then reads
UNDERPOWERED.

**Interval.** Mean weekly excess with a **moving-block bootstrap, 4-week blocks, 10,000 draws, fixed
seed**; 95% and 90% intervals, annualised × 52. Within an arm, weekly excesses are close to
independent, but beta drift and volatility clustering carry over a few weeks, hence the blocks. Across
arms the three funds share the same weeks and move together: they are correlated tests, not
replications, and there is no pooled read.

**Decision rule (four outcomes, frozen; per arm):**
1. **CLEARS THE BAR:** the 95% interval of the annual excess is above zero, mean AND median weekly
   excess are positive, and the direction held across the last 3 weekly snapshots.
2. **SIGNIFICANTLY NEGATIVE:** the 95% interval is below zero.
3. **EQUIVALENT TO ZERO:** the 90% interval lies inside (−SESOI, +SESOI).
4. **UNDERPOWERED:** none of the above.

Win rate (share of weeks the fund beat its control) is reported and never a criterion.

**Family.** Three arms, **m = 3**, Benjamini–Hochberg at q = 0.05, unlocked arms counted as p = 1,
appended to `experiments/EXP14-fdr.csv` at each lock. Separate from the EXP02–EXP09 and EXP13
families.

**One look.** Before the verdict date the page shows each fund's and QQQ's plain cumulative total
return (public information anyone can look up) and the count of scored weeks, with no excess interval
and no verdict language. On the verdict run each arm's verdict is computed once, appended to
`experiments/EXP14-verdicts.csv`, and never recomputed.

**Registered prior.** Covered-call returns are the equity return plus a volatility premium, minus an
exposure to market reversals that research finds is not paid for (Israelov and Nielsen, "Covered
Calls Uncovered", Financial Analysts Journal, 2015). Expected: **14C QYLD** (tracks a buy-write index
that writes calls close to the money) below zero; **14A JEPQ** and **14B QQQI** near zero. Estimated
chance that any arm CLEARS THE BAR: about 1 in 8. Most likely published outcome for 14A and 14B:
UNDERPOWERED.

**Scope limits.** A verdict describes these three funds against this control over this window. It is
not a claim about JPMorgan, NEOS or Global X, about covered-call investing in general, or about taxes,
and it is not advice. No trade is executed.

**Runs.** Weekly, on the existing GitHub Actions workflow, after the week's last close. The evaluator
(`income_eval.py`, modelled on `calendar_eval.py`, with a `--selftest`) ships in its own later PR,
must implement this text exactly, and must exist before the first forward week is graded.

## History run for Experiment 14 — plan fixed with batch #13 (exploratory, not a verdict)

**What this is.** The same metric, control, beta rule and interval, replayed on each fund's past. The
owner made it a condition of the 12-month design ("As long as we have historical record"), so it is
part of this experiment's public record. It is **exploratory**: it does not count toward, change or
stand in for the forward verdict, and per `ROADMAP.md` the forward log is the only judge.

**Fixed now, before it has ever run.** This plan is frozen with batch #13. The script and its outputs
come later; any change to the plan is a new dated entry, and the first run's outputs stay as published.

**Window.** Each fund from its first trading day to the last week completed on or before the freeze
date; a week is scored once 104 weeks of beta history exist. Roughly: QYLD from late 2015, JEPQ from
mid-2024, QQQI from early 2026 (so QQQI's history is short and its interval will be wide).

**Labels (never verdict language).** *above zero:* 95% interval above zero, mean and median above
zero; *below zero:* 95% interval below zero; *inside ±SESOI:* 90% interval inside the arm's SESOI;
*unclear:* none of these. For QYLD only, the same labels for the halves before and after
2020-12-31, and against a fixed **±4 pp a year** bound, so the smaller-gap question gets an open,
labelled answer.

**When.** Published before the first forward week is graded, in `backtests/exp14-history/`:
`summary.csv`, `by_year.csv`, `weeks.csv.gz` (every scored week) and `run.csv` (run metadata and a
SHA-256 of the prices used), so every published number can be re-derived.

**Known limits, stated now.** In-sample by definition; only three funds, all of which survived to
today; the 2022 drawdown and the 2023–2026 rally weigh heavily in a short history; Yahoo data errors;
the rebalancing and tax simplifications above.

## Amendment to batch #5 — H-SHORT1 gets its evaluator, a borrow rate and one look, 2026-12-16

**What was wrong.** H-SHORT1 was registered on 2026-07-29 with a frozen rule and a pass bar, and
`ROADMAP.md` lists it as accruing, but no code in this repository ever scored it. Nothing was
reported, so no short-side number has ever been published or, to our knowledge, computed. The
owner chose on 2026-12-16 to have it scored.

**Written before any short-side number existed.** `short_eval.py` was written and selftested on
synthetic rows only. When this amendment was committed it had never been run on `picks.csv`,
`outcomes.csv` or `paths.csv`; the commit order on the branch is the proof. One fact was already
public and is disclosed rather than hidden: the long-side record shows these names falling over
five sessions (median 5-day net about −7% in `reports/LATEST.md`). That is the motivation the
registration itself states. What was never seen is the short-side result after the stop, the
gap-throughs, the haircut and borrow, which is what the test is about.

**The frozen rule is unchanged.** Cohort, entry, exit, the −25% adverse stop, the 2% haircut,
the pass criteria and the "research measurement only, no short placed anywhere" scope stand as
registered. This amendment fixes only what the registration left open:

- **Borrow rate.** The registration says "a disclosed annualized rate" and never named one.
  Primary: **100% per year**, accrued per session held at 100/252 pp a session (entry session
  through cover session, 1 to 6 sessions; about 2.4 pp on a full hold). It is a round planning
  figure, not an estimate of what these names cost to borrow, which is not observable on the
  project's free data. Sensitivity rows at 25%, 200% and 500% are reported beside the verdict
  and cannot change it.
- **Window.** Bar 0 open to bar 5 close, the same 6-bar window as the long-side
  `ret_open_5dclose_net`, so the two read on the same sessions.
- **Stop fills.** On bar 0 the stop fills at the level. On bars 1–5 a bar that opens at or
  above the level fills at its open, so a gap through the stop is charged in full. Otherwise a
  bar whose high reaches the level fills at the level. The rule has no target, so the "stop
  fills first" convention has nothing to rank against.
- **Which picks.** v0.3-yf, trading date after 2026-07-29, logged before their own session's
  open (`market_time.split_timely`), not VOID. A pick missing any of its six bars, or holding a
  non-finite bar, is not graded and is counted on the report, because a halt or delisting can
  cut either way for a short.
- **Direction stability.** On each of the last 3 Saturdays up to the read, rows graded by that
  date must show mean, trimmed mean and median all positive (the same three statistics as the
  pass bar).
- **Locate feasibility.** The registration requires a stated rate and nothing recorded one.
  `locate_capture.py` now logs, once per v0.3 pick on its trading date, Alpaca's own
  `tradable`, `shortable` and `easy_to_borrow` flags, read-only from the paper endpoint during
  the paper-trader arm run (13:40 UTC). These are one broker's flags, not a street-wide locate,
  and they carry no fee. The log is forward-only from merge, so the rate describes later picks
  than most of the return sample; that mismatch is disclosed on the report. The rule asks only
  that the rate be stated, so it is reported, not thresholded. A read with no locate rows is
  INSUFFICIENT DATA.
- **One look.** Before **2027-03-31** the report (`reports/short-fade-LATEST.md`) shows counts
  only. At the first weekly run on or after that date, the verdict is computed once, appended to
  `experiments/H-SHORT1-verdict.csv`, and only ever read back from there. Outcomes: CLEARS THE
  BAR (every registered criterion met), SIGNIFICANTLY NEGATIVE (the ticker-clustered 95% CI of
  the mean is below zero), NOT ESTABLISHED (neither), INSUFFICIENT DATA (fewer than 30 graded
  trades, or no locate rows).

**Planning note.** By the look there should be well over a thousand graded trades, so sample
size is not the constraint. The right tail is: the registration's own worst case is a short that
lost 665% over five sessions, and one such name can move a mean by points. That is why the bar
requires the trimmed mean and median as well as the mean, and why the stop and the gap-through
fill matter more than n.

**Also found, not fixed here.** H-STR3 (registered the same day) has no evaluator either. It is
a structural diagnostic, not a trading claim, and is left for a separate change.

## Power note on Experiments 04 and 05, 2026-12-16 (reporting only; nothing changes)

Written so the 2027 reads are not taken for more than they are. Using the registrations' own
1999–2026 figures: Experiment 04's turn-of-month effect has t = 1.41 on QQQ over about 330
monthly cycles, so at its 12-cycle floor the expected test statistic is about 0.27 and the
chance of detecting an effect of that size is about 5%. Reaching 80% power would take about
1,300 cycles (over a century), or about 440 cycles (about 36 years) at SPY's t = 2.43.
Experiment 05's overnight gap has t = 2.71 over about 27 years; at its 20-week floor the
chance of detecting it is also about 5%, and 80% power would take about 29 years. Both forward
tests stay as registered and will report their one look on their dates. A null at either date
means the test could not see an effect of the historical size, not that the effect is absent.
Experiment 15 below is the test that can answer.

## Registration batch #14 — EXPERIMENT 15, the two calendar claims on markets never looked at, frozen on merge

**What this is.** A one-run test of the two calendar claims behind Experiments 04 and 05 on
national markets this project has never fetched or inspected. It uses past prices, so it is a
**replication on untouched data**, not a forward test: the labels are REPLICATES, DOES NOT
REPLICATE and REVERSES, never the forward-test verdict words. It does not change, extend or stand
in for Experiments 04 and 05. The owner chose it on 2026-12-16.

**Why it can count for something.** The 25-test calendar sweep that produced Experiments 04 and
05 used QQQ and SPY only. No file in this repository has ever held a price for any market
below. This text, `backtest_exp15.py`, `universes/exp15-markets.csv` and the workflow were
committed before the script had ever fetched a price, and the workflow runs only by hand, so the
plan is merged before the one run (the commit order is the proof). **Untouched by this project
is not untouched by the literature:** turn-of-month returns outside the US were studied by
McConnell and Xu (2008, Financial Analysts Journal) on data through 2005. The window here starts
in 2006 so that it does not overlap that sample. No published per-country result was consulted
in choosing the markets, which are simply the main index of each of 15 developed and large
emerging markets.

**Claims.**
- **15A, turn-of-month.** On each market's own trading calendar, the mean close-to-close return
  on the last 4 plus first 3 trading days of each month exceeds the mean on that cycle's other
  sessions. Per market and cycle, d = mean(turn-of-month returns) − mean(other returns), where a
  cycle runs from the session after one turn-of-month window through the end of the next.
  Only complete windows count; each series' first and last months are dropped. 15 national
  indices (index closes are reliable; dividends are excluded from both arms).
- **15B, overnight beats intraday.** Per session, (open ÷ previous close − 1) − (close ÷ open − 1).
  11 home-listed index ETFs, not the indices: an index's own opening level is often built from
  stale previous closes of stocks that have not traded yet, which would bias the overnight leg
  toward zero. Quality gate, fixed now: a session is dropped if any price is missing or not
  positive, the open lies outside the day's range, volume is zero, or the open equals the
  previous close exactly; a market-year with more than 5% of sessions dropped is removed whole.
- **Universe.** `universes/exp15-markets.csv`, frozen. A symbol Yahoo does not serve, or that
  leaves no sessions after the gate, is dropped and listed in `markets.csv`, never replaced.

**Window and data.** Sessions 2006-01-03 to 2025-12-31. Yahoo daily bars via yfinance 1.7.0,
`auto_adjust=False`, fetched once in GitHub Actions. Free; nothing on Vercel.

**Statistics, per claim.** Primary: the pooled mean over all market-cycles (15A) or
market-sessions (15B), with a cluster-robust standard error (CR1) clustered on the calendar
unit that all markets share: the cycle's month for 15A, the ISO week for 15B, because a global
shock hits every market in the same week. Two claims, Bonferroni: each is judged on its
**97.5%** interval. Also reported, never deciding: each market's own mean, the two halves
(2006–2015, 2016–2025), and the same mean with the standard error clustered by market.

**Labels (fixed now).**
1. **REPLICATES:** the 97.5% interval is above zero, more than half of markets have a positive
   own mean, and both halves' pooled means are positive.
2. **REVERSES:** the 97.5% interval is below zero.
3. **DOES NOT REPLICATE:** neither.

**Power (assumptions stated; the run reports what it finds).** Taking the US effect sizes as the
benchmark (per-cycle signal-to-noise 1.41/√330 for QQQ, 2.43/√330 for SPY; per-week 2.71/√1,400
for overnight) and assuming a same-period correlation between markets of 0.3 to 0.6:
- 15A at a QQQ-sized effect: power about 23% to 42%. At an SPY-sized effect: about 64% to 90%.
- 15B at the US overnight effect: about 75% to 95%.
So 15B should give a clear answer if the effect is real at anything like US size. 15A gives a
clear answer only if the effect is SPY-sized or larger; a DOES NOT REPLICATE on 15A rules out
only large effects, and that is said now rather than after.

**Scope limits.** A label describes these markets over 2006–2025. A REPLICATES on 15B is an
attribution finding, as Experiment 05's is: it is not a tradeable strategy (capturing the
overnight leg costs a round trip every session, and the NightShares funds that tried closed in
2023). Nothing here is advice and no trade is executed.

**Outputs** (written once to `backtests/exp15-history/`): `summary.csv`, `by_market.csv`,
`markets.csv` (what was used, dropped, and which years the gate removed). The workflow refuses a
second run once `summary.csv` exists.

### EXPERIMENT 15 RESULT — one run 2026-12-17, labels computed once

15A turn-of-month: **DOES NOT REPLICATE** (+0.057 pp, 97.5% interval [−0.016, +0.130], 15/15 markets
positive, nothing in 2016–2025). 15B overnight: **REPLICATES** (+0.152 pp, [+0.122, +0.183], 10/10
markets positive). India's ETF shows +1.40 pp a session, very likely bad data the gate missed; it
carries about 69% of the pooled 15B figure, and the other nine markets average about +0.05 pp. The
labels stand; nothing was re-run. Full write-up: `RESULT-EXP15.md`.
