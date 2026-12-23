# Bank Marketing Campaign — Executive Findings Memo

**Dataset:** 41,176 unique contacts (12 exact duplicates removed from 41,188 raw rows), **4,639 term-deposit subscriptions**, **11.27% baseline conversion**.

> **Key Takeaway:** Naive univariate rankings mislead. Unadjusted cellular outreach appears nearly 3× stronger than telephone (14.7% vs 5.2%), yet cellular ran during substantially lower Euribor regimes (mean 3.1% vs 4.54%). Stratifying by interest-rate regime reduces the channel odds ratio from **3.13× to 1.47×** (78.0% of excess odds explained by macroeconomic confounding).

## 1. Segment Performance (with 95% Wilson CIs & Effect Size)

| Dimension | Highest Converting | Lowest Converting | Cramér's V |
|---|---|---|---|
| Contact channel | **cellular**: 14.7% [14.3–15.2%], n=26,135 | **telephone**: 5.2% [4.9–5.6%], n=15,041 | 0.145 (weak) |
| Previous campaign outcome | **success**: 65.1% [62.5–67.6%], n=1,373 | **nonexistent**: 8.8% [8.5–9.1%], n=35,551 | 0.320 (strong) |
| Contact attempts | **1**: 13.0% [12.6–13.5%], n=17,634 | **6+**: 5.5% [4.8–6.3%], n=3,385 | 0.069 (weak) |
| Age group | **60+**: 39.6% [36.9–42.4%], n=1,192 | **45-59**: 9.2% [8.7–9.7%], n=11,738 | 0.171 (moderate) |
| Job | **student**: 31.4% [28.4–34.6%], n=875 | **blue-collar**: 6.9% [6.4–7.4%], n=9,253 | 0.152 (moderate) |
| Month | **mar**: 50.5% [46.4–54.7%], n=546 | **may**: 6.4% [6.0–6.9%], n=13,767 | 0.274 (strong) |

## 2. Macroeconomic Confounding Check

- **Crude channel gap:** Cellular 14.7% (n=26,135) vs Telephone 5.2% (n=15,041), gap = +9.5 pp.
- **Mantel-Haenszel adjustment:** Crude cellular-vs-telephone odds ratio is 3.13x, dropping to 1.47x after stratifying by macro_regime (78.0% of excess odds explained by confounding).
- **Prior responders converge:** Among clients with `poutcome = success`, cellular and telephone convert at nearly identical rates — confirming that audience responsiveness dominates channel choice.

## 3. Leakage-Free Propensity Modeling (`duration` excluded)

Trained on 30,882 rows and evaluated on a stratified holdout of 10,294 rows using **22 pre-call features**.

| Model | CV ROC-AUC | Test ROC-AUC | Test PR-AUC | Brier | Lift @ Top 10% |
|---|---|---|---|---|---|
| Random Forest | 0.7960 ± 0.0035 | 0.8138 | 0.4848 | 0.1496 | 4.54× |
| HistGradientBoosting | 0.7973 ± 0.0035 | 0.8130 | 0.4833 | 0.0756 | 4.57× |
| Logistic Regression | 0.7886 ± 0.0020 | 0.8021 | 0.4440 | 0.1619 | 4.40× |

**Champion model:** `Random Forest` (ROC-AUC **0.8138**, Lift@20% **3.27×**).

## 4. Campaign Economics & Repeat-Call Cap

- **Optimal targeting budget:** Dialing the top **50%** of scored leads maximizes projected net profit at **$343,032** (278% ROI), assuming $6.00/call and $120/subscription.
- **Calls saved vs contacting everyone:** **50.0%** fewer calls.
- **Repeat-call cap at 3 attempts:** Saves **26.5%** of historical dialing volume while retaining **88.0%** of subscriptions (marginal conversion decays steeply after attempt 3).

## 5. Data Quality & Limitations

- `duration` is strictly excluded from targeting models (unknown before a call is placed).
- `pdays = 999` encodes "never previously contacted" (96.3% of rows) and is modeled via an explicit indicator.
- All findings are **observational associations**, not proof of causality. Run stratified A/B experiments (see `reports/campaign_plan.md`) before reallocating full budgets.

---
*Source: UCI Bank Marketing Dataset (S. Moro, P. Cortez & P. Rita, 2014), CC BY 4.0*
