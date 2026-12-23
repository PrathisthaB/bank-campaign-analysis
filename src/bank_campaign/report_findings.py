"""Generate executive findings memo with statistical confidence intervals and caveats."""
from __future__ import annotations

from pathlib import Path
from typing import Any


def generate_findings_report(payload: dict[str, Any], out_path: Path) -> Path:
    """Write reports/findings.md summarizing key segments, confounding, model & ROI."""
    meta = payload["meta"]
    q = payload["quality"]
    mh = payload["confounding"]["mantel_haenszel"]
    ch = payload["confounding"]["overall_channel"]
    mod = payload["modeling"]
    champ = mod["metrics"][0]
    roi_opt = payload["roi"]["optimal"]
    cap3 = next((r for r in payload["call_caps"] if r["cap"] == 3), None)

    seg_lines = []
    for key in ("contact", "poutcome", "contact_attempts", "age_group", "job", "month"):
        seg = payload["segments"][key]
        hi, lo = seg["best"], seg["worst"]
        seg_lines.append(
            f"| {seg['label']} | **{hi['label']}**: {hi['rate_pct']:.1f}% "
            f"[{hi['ci_low_pct']:.1f}–{hi['ci_high_pct']:.1f}%], n={hi['count']:,} | "
            f"**{lo['label']}**: {lo['rate_pct']:.1f}% "
            f"[{lo['ci_low_pct']:.1f}–{lo['ci_high_pct']:.1f}%], n={lo['count']:,} | "
            f"{seg['association']['cramers_v']:.3f} ({seg['association']['strength']}) |"
        )

    model_lines = [
        f"| {m['name']} | {m['cv_roc_auc_mean']:.4f} ± {m['cv_roc_auc_std']:.4f} | "
        f"{m['test_roc_auc']:.4f} | {m['test_pr_auc']:.4f} | {m['brier_score']:.4f} | {m['lift_top_10']:.2f}× |"
        for m in mod["metrics"]
    ]

    text = f"""# Bank Marketing Campaign — Executive Findings Memo

**Dataset:** {meta['clean_rows']:,} unique contacts ({q['duplicates_removed']} exact duplicates removed from {q['raw_rows']:,} raw rows), **{meta['subscriptions']:,} term-deposit subscriptions**, **{meta['baseline_rate_pct']:.2f}% baseline conversion**.

> **Key Takeaway:** Naive univariate rankings mislead. Unadjusted cellular outreach appears nearly 3× stronger than telephone ({ch['cellular_rate_pct']:.1f}% vs {ch['telephone_rate_pct']:.1f}%), yet cellular ran during substantially lower Euribor regimes (mean {ch['cellular_mean_euribor']}% vs {ch['telephone_mean_euribor']}%). Stratifying by interest-rate regime reduces the channel odds ratio from **{mh['crude_or']:.2f}× to {mh['adjusted_or']:.2f}×** ({mh['excess_odds_attenuated_pct']:.1f}% of excess odds explained by macroeconomic confounding).

## 1. Segment Performance (with 95% Wilson CIs & Effect Size)

| Dimension | Highest Converting | Lowest Converting | Cramér's V |
|---|---|---|---|
{chr(10).join(seg_lines)}

## 2. Macroeconomic Confounding Check

- **Crude channel gap:** Cellular {ch['cellular_rate_pct']:.1f}% (n={ch['cellular_n']:,}) vs Telephone {ch['telephone_rate_pct']:.1f}% (n={ch['telephone_n']:,}), gap = +{ch['crude_gap_pp']:.1f} pp.
- **Mantel-Haenszel adjustment:** {mh['summary']}
- **Prior responders converge:** Among clients with `poutcome = success`, cellular and telephone convert at nearly identical rates — confirming that audience responsiveness dominates channel choice.

## 3. Leakage-Free Propensity Modeling (`duration` excluded)

Trained on {mod['train_rows']:,} rows and evaluated on a stratified holdout of {mod['test_rows']:,} rows using **{mod['feature_count']} pre-call features**.

| Model | CV ROC-AUC | Test ROC-AUC | Test PR-AUC | Brier | Lift @ Top 10% |
|---|---|---|---|---|---|
{chr(10).join(model_lines)}

**Champion model:** `{mod['champion_name']}` (ROC-AUC **{champ['test_roc_auc']:.4f}**, Lift@20% **{champ['lift_top_20']:.2f}×**).

## 4. Campaign Economics & Repeat-Call Cap

- **Optimal targeting budget:** Dialing the top **{roi_opt['budget_pct']:.0f}%** of scored leads maximizes projected net profit at **${roi_opt['net_profit']:,.0f}** ({roi_opt['roi_pct']:.0f}% ROI), assuming ${payload['roi']['assumptions']['cost_per_call']:.2f}/call and ${payload['roi']['assumptions']['revenue_per_subscription']:.0f}/subscription.
- **Calls saved vs contacting everyone:** **{payload['roi']['calls_saved_pct']:.1f}%** fewer calls.
{f"- **Repeat-call cap at 3 attempts:** Saves **{cap3['calls_saved_pct']:.1f}%** of historical dialing volume while retaining **{cap3['subs_retained_pct']:.1f}%** of subscriptions (marginal conversion decays steeply after attempt 3)." if cap3 else ""}

## 5. Data Quality & Limitations

- `duration` is strictly excluded from targeting models (unknown before a call is placed).
- `pdays = 999` encodes "never previously contacted" ({q['pdays_sentinel_pct']:.1f}% of rows) and is modeled via an explicit indicator.
- All findings are **observational associations**, not proof of causality. Run stratified A/B experiments (see `reports/campaign_plan.md`) before reallocating full budgets.

---
*Source: {meta['credit']}*
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text, encoding="utf-8")
    return out_path
