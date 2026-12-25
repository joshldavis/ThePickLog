# ThePickLog — H-RISK1 / H-RISK2 forward evaluation · 2026-12-25

Pre-registered **2026-07-29** (HYPOTHESES.md batch #6). Only picks with `trading_date` strictly after that date are counted. Snapshot week: **2026-W52**.

**H-RISK1** — the composite score ranks *magnitude* (drawdown depth, total range), not *direction*. The claim has two halves and BOTH must hold: the magnitude correlations are positive and clear the ticker-clustered 95% CI, **and** the signed-return correlation stays non-significant — at **both** horizons, same-day and 5-day (enforced in code since the 2026-09-25 amendment; before that only same-day was checked, though both were always labelled *must stay ns*).

### v0.2-yf — n_post = 989

- score -> |MAE| (drawdown depth): rho=+0.180 CI[+0.060,+0.279] n=989 tickers=16 SIG
- score -> range (MFE-MAE): rho=+0.320 CI[+0.198,+0.414] n=989 tickers=16 SIG
- score -> same-day return *(must stay ns)*: rho=-0.040 CI[-0.145,+0.057] n=989 tickers=16 ns
- score -> 5-day return *(must stay ns)*: rho=-0.055 CI[-0.166,+0.046] n=989 tickers=16 ns
- consecutive weekly snapshots with positive |MAE| rho: **20** (need >= 3)

**v0.2-yf verdict: PASSES all H-RISK1 criteria**

### v0.3-yf — n_post = 872

- score -> |MAE| (drawdown depth): rho=+0.266 CI[+0.201,+0.327] n=872 tickers=559 SIG
- score -> range (MFE-MAE): rho=+0.334 CI[+0.273,+0.397] n=872 tickers=559 SIG
- score -> same-day return *(must stay ns)*: rho=+0.026 CI[-0.041,+0.095] n=872 tickers=559 ns
- score -> 5-day return *(must stay ns)*: rho=-0.221 CI[-0.288,-0.150] n=872 tickers=559 SIG
- consecutive weekly snapshots with positive |MAE| rho: **20** (need >= 3)

**v0.3-yf verdict: not yet established** — score -> 5-day return is significant (rho -0.221), so the score also carries DIRECTION information; that fails H-RISK1 as registered

---

**H-RISK2** — is the gauge *calibrated*, not merely correlated? v0.2 cohort only; the frozen probabilities are explicitly NOT transferable to v0.3 (different score distributions — see H-STR3).

- Brier (frozen model) **0.2051** vs no-skill baseline **0.2096** -> BEATS baseline
- realised P(MAE <= -20%): Q1 23.4% vs Q5 51.7%
- Q5-Q1 gap: 28.3% (need >= 15%) -> OK
- per-quintile realised / predicted / n:

  - Q1: realised 23.4% · predicted 20.2% · n=192
  - Q2: realised 20.2% · predicted 39.6% · n=168
  - Q3: realised 24.3% · predicted 34.9% · n=210
  - Q4: realised 25.1% · predicted 38.2% · n=247
  - Q5: realised 51.7% · predicted 48.3% · n=172

**H-RISK2 verdict: PASSES**

---

**Registered framing — do not drop it.** A confirmation here demonstrates *volatility persistence*, a long-documented market regularity, and is **not evidence of alpha**. It does not reopen Gate 1 (failed 2026-07-29). Knowing how far a name will move says nothing about which way it will move — which is precisely what the signed-return rows above keep testing.

_Not investment advice. Frozen constants live at the top of `risk_eval.py`; changing them voids the pre-registration._
