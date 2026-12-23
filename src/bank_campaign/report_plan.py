"""Generate statistically powered A/B campaign experimentation plan."""
from __future__ import annotations

from pathlib import Path
from typing import Any


def generate_campaign_plan(payload: dict[str, Any], out_path: Path) -> Path:
    """Write reports/campaign_plan.md with power-calculated sample sizes & guardrails."""
    meta = payload["meta"]
    scenarios = payload["experiments"]

    rows = [
        f"| {s['name']} | +{s['mde_pp']:.1f} pp | {int(s['power']*100)}% | "
        f"{s['n_per_arm']:,} | {s['total_sample_size']:,} | {s['estimated_days']} days ({s['estimated_weeks']} wks) |"
        for s in scenarios
    ]

    text = f"""# Next Campaign Experiment Plan (Macro-Stratified A/B Design)

**Baseline conversion rate:** {meta['baseline_rate_pct']:.2f}% (from {meta['clean_rows']:,} historical unique contacts).

## Objective
Validate whether **channel choice**, **repeat-call caps**, and **propensity lead scoring** deliver causal conversion lift once macroeconomic conditions and client segments are held constant via randomization.

## Power-Calculated Sample Sizes (Two-Sided α = 0.05)

| Experiment Scenario | MDE | Power | Per Arm (n) | Total Sample (n) | Est. Run Time |
|---|---|---|---|---|---|
{chr(10).join(rows)}

> Adjust MDE, baseline, power, and daily calling capacity interactively in the **A/B Test Planner** tab of the live dashboard.

## Stratification & Randomization Protocol
1. **Block randomize by:** `(macro_regime / contact week, poutcome, age_group)` so both arms face identical interest-rate conditions and prior-response mix.
2. **Primary metric:** Term-deposit subscription conversion rate (`y == 'yes'`).
3. **Secondary efficiency metrics:** Calls per subscription, cost per acquired deposit, and net profit per 1,000 contacts.
4. **Guardrail metrics:** Do-not-call / complaint rate, agent handle time, and answer rate (stop early if opt-outs spike >0.5 pp).

## Execution Roadmap
| Week | Milestone | Owner | Exit Criteria |
|---|---|---|---|
| 1 | Finalize holdout universe, strata, and tracking IDs | Analytics & Campaign Lead | Randomization balance check passes (SMD < 0.05) |
| 2 | Score leads (leakage-free pipeline) & QA dialer scripts | Data Science & Ops | Zero `duration` dependency; dry-run logged |
| 3–6 | Execute parallel A/B arms at matched daily capacity | Channel Operations | Sample-size target reached; no peeking decisions |
| 7 | Two-proportion z-test, bootstrap CI & rollout memo | Analytics Lead | Decision logged: Ship / Iterate / Abandon |

## Analytical Risks & Mitigations
- **Novelty or seasonality bias:** Run both arms concurrently inside the same calendar weeks.
- **Underpowered short pilot:** Do not stop after 1 week; stopping early inflates false positives.
- **Selection spillover:** Exclude clients already contacted in the past 30 days from re-randomization.
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text, encoding="utf-8")
    return out_path
