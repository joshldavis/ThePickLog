# ThePickLog — H-RISK1 / H-RISK2 forward evaluation · 2026-12-16

Pre-registered **2026-07-29** (HYPOTHESES.md batch #6). Only picks with `trading_date` strictly after that date are counted. Snapshot week: **2026-W51**.

**H-RISK1** — the composite score ranks *magnitude* (drawdown depth, total range), not *direction*. The claim has two halves and BOTH must hold: the magnitude correlations are positive and clear the ticker-clustered 95% CI, **and** the signed-return correlation stays non-significant — at **both** horizons, same-day and 5-day (enforced in code since the 2026-09-25 amendment; before that only same-day was checked, though both were always labelled *must stay ns*).

### v0.2-yf — n_post = 912

- score -> |MAE| (drawdown depth): rho=+0.202 CI[+0.083,+0.298] n=912 tickers=16 SIG
- score -> range (MFE-MAE): rho=+0.319 CI[+0.199,+0.419] n=912 tickers=16 SIG
- score -> same-day return *(must stay ns)*: rho=-0.048 CI[-0.157,+0.052] n=912 tickers=16 ns
- score -> 5-day return *(must stay ns)*: rho=-0.067 CI[-0.168,+0.028] n=912 tickers=16 ns
- consecutive weekly snapshots with positive |MAE| rho: **19** (need >= 3)

**v0.2-yf verdict: PASSES all H-RISK1 criteria**

### v0.3-yf — n_post = 801

- score -> |MAE| (drawdown depth): rho=+0.245 CI[+0.178,+0.313] n=801 tickers=518 SIG
- score -> range (MFE-MAE): rho=+0.322 CI[+0.256,+0.386] n=801 tickers=518 SIG
- score -> same-day return *(must stay ns)*: rho=+0.042 CI[-0.031,+0.114] n=801 tickers=518 ns
- score -> 5-day return *(must stay ns)*: rho=-0.210 CI[-0.278,-0.138] n=801 tickers=518 SIG
- consecutive weekly snapshots with positive |MAE| rho: **19** (need >= 3)

**v0.3-yf verdict: not yet established** — score -> 5-day return is significant (rho -0.210), so the score also carries DIRECTION information; that fails H-RISK1 as registered

---

**H-RISK2** — is the gauge *calibrated*, not merely correlated? v0.2 cohort only; the frozen probabilities are explicitly NOT transferable to v0.3 (different score distributions — see H-STR3).

- Brier (frozen model) **0.2053** vs no-skill baseline **0.2104** -> BEATS baseline
- realised P(MAE <= -20%): Q1 22.9% vs Q5 52.7%
- Q5-Q1 gap: 29.8% (need >= 15%) -> OK
- per-quintile realised / predicted / n:

  - Q1: realised 22.9% · predicted 20.2% · n=179
  - Q2: realised 19.8% · predicted 39.6% · n=162
  - Q3: realised 24.2% · predicted 34.9% · n=198
  - Q4: realised 27.8% · predicted 38.2% · n=223
  - Q5: realised 52.7% · predicted 48.3% · n=150

**H-RISK2 verdict: PASSES**

---

**Registered framing — do not drop it.** A confirmation here demonstrates *volatility persistence*, a long-documented market regularity, and is **not evidence of alpha**. It does not reopen Gate 1 (failed 2026-07-29). Knowing how far a name will move says nothing about which way it will move — which is precisely what the signed-return rows above keep testing.

_Not investment advice. Frozen constants live at the top of `risk_eval.py`; changing them voids the pre-registration._
