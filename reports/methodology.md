# Statistical Methodology & Modeling Rationale

This document explains the analytical decisions behind `bank-campaign-analysis`, focusing on rigor, interpretability, and avoiding common data-science pitfalls.

## 1. Data Hygiene & Deduplication
- **Exact duplicates:** 12 identical rows are removed during ingestion (`data_loader.py`) before splitting or aggregation so test metrics are never leaked into training.
- **Sentinel handling:** `pdays = 999` denotes "never previously contacted." Leaving `999` as a continuous number distorts linear models; we engineer a binary `was_previously_contacted` indicator alongside `pdays_clean`.
- **Missingness as signal:** Categories marked `"unknown"` (e.g., `default` ~20.9%) are preserved rather than imputed away, because non-disclosure can correlate with subscription propensity.

## 2. Uncertainty & Statistical Testing
- **Wilson score 95% confidence intervals** replace naive normal approximations because they remain bounded in `[0, 1]` and behave well for small segments (`mar`, `dec`, `student`, `illiterate`).
- **Bias-corrected Cramér's V** (Bergsma, 2013) quantifies categorical association strength separately from sample size — avoiding the trap where huge `n = 41,176` makes tiny differences look "highly significant" on p-values alone.
- **Two-proportion pooled z-tests** and **Wald odds ratios** (with Haldane-Anscombe 0.5 correction for zero cells) compare channels and reference cohorts cleanly.

## 3. Macroeconomic Confounding & Simpson's Check
- **Problem:** Bank telemarketing ran across changing macroeconomic environments (2008–2010 Portuguese recession & rate cuts). Early high-volume landline campaigns occurred when `euribor3m` was ~4.5%; later cellular campaigns occurred when rates fell sharply.
- **Control:** We stratify channel performance by `macro_regime` (`euribor3m` brackets) and by `poutcome`, then compute the **Mantel-Haenszel pooled odds ratio** to measure how much of the crude channel odds disappears after stratification.

## 4. Leakage-Free Propensity Modeling
- **Strict exclusion:** Call `duration` is dropped before preprocessing (`assert_no_leakage()` raises `ValueError` if it ever enters the feature matrix).
- **Evaluation:** Stratified 75/25 train/test split with 3-fold stratified cross-validation on the training fold.
- **Why ROC-AUC + PR-AUC + Brier + Lift@10%:** Because positive conversion is imbalanced (~11.3%), accuracy is misleading. PR-AUC tracks minority-class precision, Brier tracks probability calibration for ROI math, and Lift@K% maps directly to call-center budgets.
- **Explainability:** Holdout permutation importance identifies true pre-call predictors without tree split-bias toward high-cardinality features.

## 5. Economics & Power Calculations
- **ROI simulation:** Scales holdout propensity deciles back to total campaign volume under configurable cost-per-call and revenue-per-subscription assumptions to locate the profit-maximizing contact budget.
- **Repeat-call caps:** Measures exact historical dialing savings vs retained subscriptions if outreach stops after `k` attempts.
- **Experiment sizing:** Two-sided two-proportion z-test power formula computes required sample size per arm for a given baseline rate, minimum detectable effect (MDE), α, and power (1 - β).
