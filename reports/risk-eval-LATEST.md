# ThePickLog — H-RISK1 / H-RISK2 forward evaluation · 2026-12-11

Pre-registered **2026-07-29** (HYPOTHESES.md batch #6). Only picks with `trading_date` strictly after that date are counted. Snapshot week: **2026-W50**.

**H-RISK1** — the composite score ranks *magnitude* (drawdown depth, total range), not *direction*. The claim has two halves and BOTH must hold: the magnitude correlations are positive and clear the ticker-clustered 95% CI, **and** the signed-return correlation stays non-significant — at **both** horizons, same-day and 5-day (enforced in code since the 2026-09-25 amendment; before that only same-day was checked, though both were always labelled *must stay ns*).

### v0.2-yf — n_post = 890

- score -> |MAE| (drawdown depth): rho=+0.203 CI[+0.083,+0.304] n=890 tickers=16 SIG
- score -> range (MFE-MAE): rho=+0.314 CI[+0.195,+0.414] n=890 tickers=16 SIG
- score -> same-day return *(must stay ns)*: rho=-0.048 CI[-0.165,+0.057] n=890 tickers=16 ns
- score -> 5-day return *(must stay ns)*: rho=-0.072 CI[-0.174,+0.021] n=890 tickers=16 ns
- consecutive weekly snapshots with positive |MAE| rho: **18** (need >= 3)

**v0.2-yf verdict: PASSES all H-RISK1 criteria**

### v0.3-yf — n_post = 782

- score -> |MAE| (drawdown depth): rho=+0.250 CI[+0.186,+0.318] n=782 tickers=509 SIG
- score -> range (MFE-MAE): rho=+0.319 CI[+0.250,+0.383] n=782 tickers=509 SIG
- score -> same-day return *(must stay ns)*: rho=+0.037 CI[-0.037,+0.107] n=782 tickers=509 ns
- score -> 5-day return *(must stay ns)*: rho=-0.214 CI[-0.288,-0.145] n=782 tickers=509 SIG
- consecutive weekly snapshots with positive |MAE| rho: **18** (need >= 3)

**v0.3-yf verdict: not yet established** — score -> 5-day return is significant (rho -0.214), so the score also carries DIRECTION information; that fails H-RISK1 as registered

---

**H-RISK2** — is the gauge *calibrated*, not merely correlated? v0.2 cohort only; the frozen probabilities are explicitly NOT transferable to v0.3 (different score distributions — see H-STR3).

- Brier (frozen model) **0.2060** vs no-skill baseline **0.2108** -> BEATS baseline
- realised P(MAE <= -20%): Q1 23.4% vs Q5 53.1%
- Q5-Q1 gap: 29.7% (need >= 15%) -> OK
- per-quintile realised / predicted / n:

  - Q1: realised 23.4% · predicted 20.2% · n=175
  - Q2: realised 19.3% · predicted 39.6% · n=161
  - Q3: realised 24.6% · predicted 34.9% · n=195
  - Q4: realised 28.0% · predicted 38.2% · n=214
  - Q5: realised 53.1% · predicted 48.3% · n=145

**H-RISK2 verdict: PASSES**

---

**Registered framing — do not drop it.** A confirmation here demonstrates *volatility persistence*, a long-documented market regularity, and is **not evidence of alpha**. It does not reopen Gate 1 (failed 2026-07-29). Knowing how far a name will move says nothing about which way it will move — which is precisely what the signed-return rows above keep testing.

_Not investment advice. Frozen constants live at the top of `risk_eval.py`; changing them voids the pre-registration._
