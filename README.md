# Bank Campaign Analysis

Analysis of real telephone marketing campaigns by a Portuguese bank: which contact channels, audiences and contact patterns convert to term-deposit subscriptions.

## Run
    pip install -r requirements.txt
    python analyze.py

Outputs: `docs/index.html` (dashboard), `reports/campaign_review.pptx`, `reports/findings.md`.

## Publish
Settings > Pages > Deploy from a branch > `main` / `docs`.

## Data and limits
UCI Bank Marketing dataset (S. Moro, P. Cortez, P. Rita, 2014), CC BY 4.0, included in `data/bank.csv`.
Call duration is left out because it is only known after a call. Results are associations, not proof of cause.
