# ThePickLog — H-RISK1 / H-RISK2 forward evaluation · 2026-12-22

Pre-registered **2026-07-29** (HYPOTHESES.md batch #6). Only picks with `trading_date` strictly after that date are counted. Snapshot week: **2026-W52**.

**H-RISK1** — the composite score ranks *magnitude* (drawdown depth, total range), not *direction*. The claim has two halves and BOTH must hold: the magnitude correlations are positive and clear the ticker-clustered 95% CI, **and** the signed-return correlation stays non-significant — at **both** horizons, same-day and 5-day (enforced in code since the 2026-09-25 amendment; before that only same-day was checked, though both were always labelled *must stay ns*).

### v0.2-yf — n_post = 956

- score -> |MAE| (drawdown depth): rho=+0.192 CI[+0.075,+0.290] n=956 tickers=16 SIG
- score -> range (MFE-MAE): rho=+0.331 CI[+0.209,+0.427] n=956 tickers=16 SIG
- score -> same-day return *(must stay ns)*: rho=-0.047 CI[-0.153,+0.049] n=956 tickers=16 ns
- score -> 5-day return *(must stay ns)*: rho=-0.059 CI[-0.164,+0.040] n=956 tickers=16 ns
- consecutive weekly snapshots with positive |MAE| rho: **20** (need >= 3)

**v0.2-yf verdict: PASSES all H-RISK1 criteria**

### v0.3-yf — n_post = 841

- score -> |MAE| (drawdown depth): rho=+0.254 CI[+0.189,+0.319] n=841 tickers=538 SIG
- score -> range (MFE-MAE): rho=+0.323 CI[+0.259,+0.384] n=841 tickers=538 SIG
- score -> same-day return *(must stay ns)*: rho=+0.033 CI[-0.038,+0.104] n=841 tickers=538 ns
- score -> 5-day return *(must stay ns)*: rho=-0.215 CI[-0.284,-0.145] n=841 tickers=538 SIG
- consecutive weekly snapshots with positive |MAE| rho: **20** (need >= 3)

**v0.3-yf verdict: not yet established** — score -> 5-day return is significant (rho -0.215), so the score also carries DIRECTION information; that fails H-RISK1 as registered

---

**H-RISK2** — is the gauge *calibrated*, not merely correlated? v0.2 cohort only; the frozen probabilities are explicitly NOT transferable to v0.3 (different score distributions — see H-STR3).

- Brier (frozen model) **0.2043** vs no-skill baseline **0.2094** -> BEATS baseline
- realised P(MAE <= -20%): Q1 22.5% vs Q5 51.8%
- Q5-Q1 gap: 29.3% (need >= 15%) -> OK
- per-quintile realised / predicted / n:

  - Q1: realised 22.5% · predicted 20.2% · n=182
  - Q2: realised 20.5% · predicted 39.6% · n=166
  - Q3: realised 23.9% · predicted 34.9% · n=205
  - Q4: realised 25.9% · predicted 38.2% · n=239
  - Q5: realised 51.8% · predicted 48.3% · n=164

**H-RISK2 verdict: PASSES**

---

**Registered framing — do not drop it.** A confirmation here demonstrates *volatility persistence*, a long-documented market regularity, and is **not evidence of alpha**. It does not reopen Gate 1 (failed 2026-07-29). Knowing how far a name will move says nothing about which way it will move — which is precisely what the signed-return rows above keep testing.

_Not investment advice. Frozen constants live at the top of `risk_eval.py`; changing them voids the pre-registration._
