# Contributing & Reproducibility Guide

Contributions that sharpen analytical rigor, improve interpretability, or strengthen dashboard accessibility are welcome.

## Local Setup

```bash
git clone https://github.com/PrathisthaB/bank-campaign-analysis.git
cd bank-campaign-analysis
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Running the Pipeline

```bash
# Default assumptions ($6.00/call, $120/subscription, 3-fold stratified CV)
python analyze.py

# Custom campaign economics
python analyze.py --cost-per-call 3.5 --revenue-per-sub 180 --cv-folds 5
```

Outputs regenerated:
- `docs/data/analytics.json` & `docs/index.html` (interactive dashboard)
- `assets/charts/*.png` (8 high-DPI publication charts)
- `reports/findings.md` & `reports/campaign_plan.md`
- `reports/campaign_review.pptx` (11-slide widescreen executive deck)

## Quality Checks

Run these checks before opening a pull request:

```bash
# Python unit tests
PYTHONPATH=src python -m unittest discover -s tests -v

# Syntax compilation
python -m compileall -q src tests analyze.py

# Dashboard JS syntax verification (Node 18+)
for f in docs/assets/*.js; do node --check "$f"; done
```

## Analytical Guardrails
- **No target leakage:** Never add post-call variables (`duration`) to propensity models. `assert_no_leakage()` enforces this automatically.
- **Show uncertainty:** Pair conversion rates with Wilson 95% confidence intervals and flag small samples (`n < 600`).
- **Flag confounding:** Stratify comparisons across macroeconomic regimes (`euribor3m`) before making causal-sounding recommendations.
- **Commit hygiene:** Follow Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `ci:`, `build:`).
