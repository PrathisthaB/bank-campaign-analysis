# Data Dictionary & Quality Notes

Source: **UCI Bank Marketing Dataset** (S. Moro, P. Cortez, & P. Rita, 2014), CC BY 4.0.
File: `data/bank.csv` (semicolon-delimited, 41,188 raw rows, **41,176 unique rows** after removing 12 exact duplicates).

## Client Attributes
| Column | Type | Description | Handling Notes |
|---|---|---|---|
| `age` | integer | Client age in years (17–98) | Binned into `Under 30`, `30-44`, `45-59`, `60+` for segmentation |
| `job` | categorical | Occupation category | Retains `unknown` explicitly (not dropped) |
| `marital` | categorical | Marital status | Retains `unknown` explicitly |
| `education` | categorical | Highest education level | Ordered naturally in dashboard (`illiterate` → `university.degree`) |
| `default` | categorical | Has credit in default? | High `unknown` prevalence (~20.9%); retained as informative signal |
| `housing` | categorical | Has housing loan? | Combined into `has_any_loan` indicator |
| `loan` | categorical | Has personal loan? | Combined into `has_any_loan` indicator |

## Campaign & Contact Attributes
| Column | Type | Description | Handling Notes |
|---|---|---|---|
| `contact` | categorical | `cellular` or `telephone` | Heavily confounded by `euribor3m` rate regime |
| `month` | categorical | Last contact month (`mar`–`dec`) | Ordered chronologically in analysis |
| `day_of_week` | categorical | Last contact weekday (`mon`–`fri`) | Ordered Mon–Fri |
| `duration` | integer | Last call duration in seconds | **EXCLUDED** from targeting models (post-call target leakage) |
| `campaign` | integer | Number of contacts during current campaign (1–56) | Binned into `1`, `2`, `3`, `4-5`, `6+`; `campaign_capped` clips at 10 |
| `pdays` | integer | Days since last contact from prior campaign | `999` is a sentinel meaning "never previously contacted" (39,661 clean rows) |
| `previous` | integer | Contacts performed before current campaign | Engineered into `has_previous_attempts` |
| `poutcome` | categorical | Outcome of previous campaign (`success`, `failure`, `nonexistent`) | Strongest single pre-call predictor |

## Macroeconomic Context (Monthly / Daily Indicators)
| Column | Type | Description | Handling Notes |
|---|---|---|---|
| `emp.var.rate` | float | Employment variation rate (quarterly) | Economic cycle proxy |
| `cons.price.idx` | float | Consumer price index (monthly) | Inflation indicator |
| `cons.conf.idx` | float | Consumer confidence index (monthly) | Sentiment indicator |
| `euribor3m` | float | Euribor 3-month rate (daily) | Stratified into `macro_regime` to test confounding |
| `nr.employed` | float | Number of employees (quarterly) | Labor market indicator |

## Target Variable
| Column | Type | Description |
|---|---|---|
| `y` | binary (`yes`/`no`) | Subscribed to a term deposit (`won = 1` if `yes`, else `0`; ~11.27% positive rate) |

## Leakage Policy
`duration` is strictly forbidden from all propensity models, feature importance rankings, and ROI targeting curves. At call-scheduling time, a campaign manager cannot know how long a conversation will last; including `duration` creates unrealistic offline accuracy (~0.94 AUC) that collapses in production.
