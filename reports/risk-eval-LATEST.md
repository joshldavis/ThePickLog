# ThePickLog — H-RISK1 / H-RISK2 forward evaluation · 2026-12-23

Pre-registered **2026-07-29** (HYPOTHESES.md batch #6). Only picks with `trading_date` strictly after that date are counted. Snapshot week: **2026-W52**.

**H-RISK1** — the composite score ranks *magnitude* (drawdown depth, total range), not *direction*. The claim has two halves and BOTH must hold: the magnitude correlations are positive and clear the ticker-clustered 95% CI, **and** the signed-return correlation stays non-significant — at **both** horizons, same-day and 5-day (enforced in code since the 2026-09-25 amendment; before that only same-day was checked, though both were always labelled *must stay ns*).

### v0.2-yf — n_post = 967

- score -> |MAE| (drawdown depth): rho=+0.187 CI[+0.071,+0.285] n=967 tickers=16 SIG
- score -> range (MFE-MAE): rho=+0.328 CI[+0.206,+0.421] n=967 tickers=16 SIG
- score -> same-day return *(must stay ns)*: rho=-0.044 CI[-0.151,+0.051] n=967 tickers=16 ns
- score -> 5-day return *(must stay ns)*: rho=-0.057 CI[-0.165,+0.043] n=967 tickers=16 ns
- consecutive weekly snapshots with positive |MAE| rho: **20** (need >= 3)

**v0.2-yf verdict: PASSES all H-RISK1 criteria**

### v0.3-yf — n_post = 851

- score -> |MAE| (drawdown depth): rho=+0.255 CI[+0.192,+0.318] n=851 tickers=546 SIG
- score -> range (MFE-MAE): rho=+0.325 CI[+0.261,+0.387] n=851 tickers=546 SIG
- score -> same-day return *(must stay ns)*: rho=+0.033 CI[-0.038,+0.104] n=851 tickers=546 ns
- score -> 5-day return *(must stay ns)*: rho=-0.213 CI[-0.282,-0.142] n=851 tickers=546 SIG
- consecutive weekly snapshots with positive |MAE| rho: **20** (need >= 3)

**v0.3-yf verdict: not yet established** — score -> 5-day return is significant (rho -0.213), so the score also carries DIRECTION information; that fails H-RISK1 as registered

---

**H-RISK2** — is the gauge *calibrated*, not merely correlated? v0.2 cohort only; the frozen probabilities are explicitly NOT transferable to v0.3 (different score distributions — see H-STR3).

- Brier (frozen model) **0.2042** vs no-skill baseline **0.2091** -> BEATS baseline
- realised P(MAE <= -20%): Q1 22.7% vs Q5 51.5%
- Q5-Q1 gap: 28.8% (need >= 15%) -> OK
- per-quintile realised / predicted / n:

  - Q1: realised 22.7% · predicted 20.2% · n=185
  - Q2: realised 20.4% · predicted 39.6% · n=167
  - Q3: realised 23.7% · predicted 34.9% · n=207
  - Q4: realised 25.7% · predicted 38.2% · n=241
  - Q5: realised 51.5% · predicted 48.3% · n=167

**H-RISK2 verdict: PASSES**

---

**Registered framing — do not drop it.** A confirmation here demonstrates *volatility persistence*, a long-documented market regularity, and is **not evidence of alpha**. It does not reopen Gate 1 (failed 2026-07-29). Knowing how far a name will move says nothing about which way it will move — which is precisely what the signed-return rows above keep testing.

_Not investment advice. Frozen constants live at the top of `risk_eval.py`; changing them voids the pre-registration._
