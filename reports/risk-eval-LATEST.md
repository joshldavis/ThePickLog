# ThePickLog — H-RISK1 / H-RISK2 forward evaluation · 2027-01-02

Pre-registered **2026-07-29** (HYPOTHESES.md batch #6). Only picks with `trading_date` strictly after that date are counted. Snapshot week: **2026-W53**.

**H-RISK1** — the composite score ranks *magnitude* (drawdown depth, total range), not *direction*. The claim has two halves and BOTH must hold: the magnitude correlations are positive and clear the ticker-clustered 95% CI, **and** the signed-return correlation stays non-significant — at **both** horizons, same-day and 5-day (enforced in code since the 2026-09-25 amendment; before that only same-day was checked, though both were always labelled *must stay ns*).

### v0.2-yf — n_post = 1044

- score -> |MAE| (drawdown depth): rho=+0.177 CI[+0.058,+0.277] n=1044 tickers=16 SIG
- score -> range (MFE-MAE): rho=+0.312 CI[+0.191,+0.400] n=1044 tickers=16 SIG
- score -> same-day return *(must stay ns)*: rho=-0.043 CI[-0.150,+0.053] n=1044 tickers=16 ns
- score -> 5-day return *(must stay ns)*: rho=-0.058 CI[-0.161,+0.038] n=1044 tickers=16 ns
- consecutive weekly snapshots with positive |MAE| rho: **21** (need >= 3)

**v0.2-yf verdict: PASSES all H-RISK1 criteria**

### v0.3-yf — n_post = 921

- score -> |MAE| (drawdown depth): rho=+0.260 CI[+0.199,+0.322] n=921 tickers=581 SIG
- score -> range (MFE-MAE): rho=+0.338 CI[+0.278,+0.398] n=921 tickers=581 SIG
- score -> same-day return *(must stay ns)*: rho=+0.022 CI[-0.044,+0.087] n=921 tickers=581 ns
- score -> 5-day return *(must stay ns)*: rho=-0.209 CI[-0.273,-0.141] n=921 tickers=581 SIG
- consecutive weekly snapshots with positive |MAE| rho: **21** (need >= 3)

**v0.3-yf verdict: not yet established** — score -> 5-day return is significant (rho -0.209), so the score also carries DIRECTION information; that fails H-RISK1 as registered

---

**H-RISK2** — is the gauge *calibrated*, not merely correlated? v0.2 cohort only; the frozen probabilities are explicitly NOT transferable to v0.3 (different score distributions — see H-STR3).

- Brier (frozen model) **0.2058** vs no-skill baseline **0.2099** -> BEATS baseline
- realised P(MAE <= -20%): Q1 23.9% vs Q5 51.6%
- Q5-Q1 gap: 27.7% (need >= 15%) -> OK
- per-quintile realised / predicted / n:

  - Q1: realised 23.9% · predicted 20.2% · n=201
  - Q2: realised 20.3% · predicted 39.6% · n=177
  - Q3: realised 24.2% · predicted 34.9% · n=215
  - Q4: realised 24.9% · predicted 38.2% · n=265
  - Q5: realised 51.6% · predicted 48.3% · n=186

**H-RISK2 verdict: PASSES**

---

**Registered framing — do not drop it.** A confirmation here demonstrates *volatility persistence*, a long-documented market regularity, and is **not evidence of alpha**. It does not reopen Gate 1 (failed 2026-07-29). Knowing how far a name will move says nothing about which way it will move — which is precisely what the signed-return rows above keep testing.

_Not investment advice. Frozen constants live at the top of `risk_eval.py`; changing them voids the pre-registration._
