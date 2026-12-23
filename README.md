# Bank Campaign Analysis — End-to-End Marketing Analytics & Propensity Suite

[![CI](https://github.com/PrathisthaB/bank-campaign-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/PrathisthaB/bank-campaign-analysis/actions/workflows/ci.yml)
[![Pages](https://github.com/PrathisthaB/bank-campaign-analysis/actions/workflows/pages.yml/badge.svg)](https://prathisthab.github.io/bank-campaign-analysis/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-0f766e.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-334155.svg)](LICENSE)
[![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-d97706.svg)](https://archive.ics.uci.edu/dataset/222/bank+marketing)

An end-to-end **data analytics, statistical inference, macroeconomic confounding audit, leakage-free propensity modeling, ROI optimization, and interactive executive dashboard** built on the real Portuguese bank telemarketing dataset (UCI Bank Marketing, **41,176 unique contacts**, **4,639 subscriptions**, **11.27% baseline conversion**).

> **Explore the Live Interactive Dashboard:** **[prathisthab.github.io/bank-campaign-analysis](https://prathisthab.github.io/bank-campaign-analysis/)**
> *(Zero external CDN dependencies · Light/Dark theme · Live ROI & A/B Power Simulators · Cross-tab Heatmaps · Wilson 95% CI Whiskers)*

---

## Headline Business Findings

| Metric | Result | Analytical Significance |
|---|---|---|
| **Dataset Hygiene** | `41,176` unique contacts (`12` duplicates removed) | Prevents train/test duplicate leakage; `pdays=999` sentinel handled explicitly |
| **Strongest Pre-Call Signal** | `poutcome = success`: **65.1%** `[62.5–67.6%]` | **5.8× lift** over baseline; Cramér's V = **0.320** (strong) |
| **Macro Confounding Audit** | Cellular vs Telephone OR: **3.13× → 1.47×** | **78.0%** of excess channel odds vanish after stratifying by Euribor 3m regime |
| **Champion Propensity Model** | **Random Forest**: ROC-AUC **0.8138**, PR-AUC **0.4848** | **Strictly leakage-free** (`duration` excluded); **4.54× Lift@10%** |
| **Targeting Capture** | Top **30%** captures **74%** of subscriptions | Eliminates low-yield dialing across mass outreach lists |
| **Profit-Optimal Budget** | **50% budget** → **$343,032** net profit (**278% ROI**) | At \$6.00/call & \$120/subscription (break-even 5.0%); **50% calls saved** |
| **Repeat-Call Cap (3 calls)** | Saves **26.5%** of calls, retains **88.0%** of subs | Steep diminishing returns after attempt 3 |

---

## Key Analytical Deep Dives

### 1. Why Naive Channel Comparisons Mislead (Macroeconomic Confounding)
Unadjusted cellular outreach appears nearly 3× stronger than telephone (**14.7%** vs **5.2%**). However, cellular calls ran during significantly lower interest-rate periods (mean Euribor 3m **3.10%** vs **4.54%**). Stratifying by **Euribor regime** attenuates **78.0%** of excess odds (Mantel-Haenszel adjusted OR = **1.47×**). Among prior campaign responders (`poutcome = success`), cellular (**65.2%**) and telephone (**64.1%**) convert nearly identically.

![Channel vs Macro Confounding](assets/charts/02_channel_vs_macro.png)

### 2. Seasonality Mirrors Macroeconomic Cycles
Peak-converting months (`mar`, `sep`, `oct`, `dec`: **43.9%–50.5%**) coincide with low Euribor 3-month rates (**0.83%–1.20%**) and small, targeted call volumes — whereas high-volume summer campaigns (`may`–`aug`: **6.4%–10.6%**) occurred when Euribor rates exceeded **3.29%–4.69%**.

![Monthly Conversion vs Euribor](assets/charts/03_monthly_macro_trend.png)

### 3. Leakage-Free Propensity Modeling (`duration` Excluded)
Call `duration` is strictly forbidden from all models (`assert_no_leakage()` raises a `ValueError` if introduced). On a stratified 75/25 split (30,882 train / 10,294 test) with **22 pre-call features**:

| Model | CV ROC-AUC (3-fold) | Test ROC-AUC | Test PR-AUC | Brier Score | Lift @ Top 10% |
|---|---:|---:|---:|---:|---:|
| **Random Forest** *(Champion)* | 0.7960 ± 0.0035 | **0.8138** | **0.4848** | 0.1496 | 4.54× |
| HistGradientBoosting | **0.7973** ± 0.0035 | 0.8130 | 0.4833 | **0.0756** | **4.57×** |
| Logistic Regression | 0.7886 ± 0.0020 | 0.8021 | 0.4440 | 0.1619 | 4.40× |

![ROC and Precision-Recall Curves](assets/charts/07_roc_pr_curves.png)

### 4. Targeting Lift, Profit Optimization & Repeat-Call Cap
Ranking prospects by holdout propensity score concentrates **74%** of all subscriptions inside the top **30%** of calls. Under unit economics of \$6.00/call and \$120/subscription, targeting the **top 50%** maximizes net profit while halving call volume.

![Cumulative Gains and ROI Optimization](assets/charts/08_lift_gain_roi.png)

---

## More Visuals
- [Segment Conversion Overview (with 95% Wilson CIs)](assets/charts/01_conversion_overview.png)
- [Repeat Contact Attempts & Diminishing Returns](assets/charts/04_contact_attempts_curve.png)
- [Job × Age Group Interaction Heatmap](assets/charts/05_segment_heatmap.png)
- [Permutation Feature Importance](assets/charts/06_feature_importance.png)

---

## Interactive Dashboard Features (`docs/`)

The GitHub Pages dashboard provides 7 executive views built with modular CSS/JS and zero external dependencies:
1. **Executive Overview** — Headline KPIs, macro-confounding callout, and actionable next steps.
2. **Segment Explorer** — 14 dimensions with **95% Wilson CI whiskers**, dashed baseline line, sort/search filters, odds ratios, and small-sample badges (`n < 600`).
3. **Confounding Lab** — Interactive dual-axis monthly trend, Euribor regime table, Mantel-Haenszel summary, and **4 switchable cross-tab heatmaps**.
4. **Propensity Model** — Multi-model benchmark cards, interactive **ROC, PR, Cumulative Gains & Calibration SVG plots**, permutation importance, and decile table.
5. **ROI Simulator** — Real-time sliders for cost per call, revenue per subscription, audience budget %, and repeat-call cap.
6. **A/B Test Planner** — Interactive two-proportion statistical power & sample-size calculator with preset macro-stratified scenarios.
7. **Data Audit** — Exact duplicate audit, `unknown` category profile, `pdays = 999` sentinel note, and leakage governance log.

---

## Deliverables & Documentation

- **[Executive Findings Memo](reports/findings.md)** — Statistical summary with CIs, Cramér's V, confounding check, and ROI recommendations.
- **[Macro-Stratified A/B Test Plan](reports/campaign_plan.md)** — Power-calculated sample sizes, block randomization protocol, guardrails & roadmap.
- **[Statistical Methodology](reports/methodology.md)** — Mathematical rationale for Wilson CIs, Mantel-Haenszel OR, leakage prevention, and calibration.
- **[Data Dictionary](reports/data_dictionary.md)** — Complete schema, sentinel values, and missingness policy.
- **[Executive Slide Deck (11 slides, PPTX)](reports/campaign_review.pptx)** — Designed 16:9 widescreen deck with KPI cards and embedded charts.

---

## Quickstart

```bash
git clone https://github.com/PrathisthaB/bank-campaign-analysis.git
cd bank-campaign-analysis
pip install -r requirements.txt

# Run full pipeline (default: $6.00/call, $120/subscription)
python analyze.py

# Or customize economics & cross-validation folds
python analyze.py --cost-per-call 4.0 --revenue-per-sub 150 --cv-folds 5

# Run unit tests (21 tests, zero external test runner required)
PYTHONPATH=src python -m unittest discover -s tests -v
```

---

## Repository Structure

```text
bank-campaign-analysis/
├── .github/
│   ├── workflows/           # CI verification + automatic GitHub Pages deployment
│   └── ISSUE_TEMPLATE/      # Structured analysis request template
├── assets/charts/           # 8 high-DPI publication-grade PNG charts
├── data/bank.csv            # UCI Bank Marketing dataset (CC BY 4.0)
├── docs/                    # Self-contained GitHub Pages interactive dashboard
│   ├── index.html
│   ├── data/analytics.json
│   └── assets/              # Modular design system CSS + interactive SVG JS modules
├── reports/                 # Findings memo, A/B plan, methodology, data dictionary & PPTX deck
├── src/bank_campaign/       # Modular Python analytics, stats, confounding, ML, ROI & chart package
├── tests/                   # 21 unit tests covering data, stats, confounding, ML, ROI & dashboard
├── analyze.py               # Thin CLI entrypoint
├── pyproject.toml           # Modern Python packaging metadata
├── requirements.txt         # Pinned core dependencies
├── CONTRIBUTING.md          # Reproducibility & analytical guardrails guide
└── LICENSE                  # MIT (code) · CC BY 4.0 attribution (data)
```

---

## Attribution & Disclaimer
- **Dataset:** S. Moro, P. Cortez, and P. Rita (2014), *A Data-Driven Approach to Predict the Success of Bank Telemarketing*, Decision Support Systems, UCI Machine Learning Repository (CC BY 4.0).
- **Limitations:** Historical observations reflect a specific Portuguese macroeconomic window (2008–2010). All findings are observational associations and should be validated through stratified randomized experiments before scaling production budgets.
