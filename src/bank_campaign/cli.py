"""Configurable CLI orchestrating the full Bank Campaign Analytics pipeline."""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from .call_cap import analyze_call_caps
from .charts_attempts import render_contact_attempts_curve
from .charts_confounding import render_channel_confounding
from .charts_heatmap import render_segment_heatmap
from .charts_model import render_feature_importance, render_roc_pr_curves
from .charts_monthly import render_monthly_macro_trend
from .charts_overview import render_conversion_overview
from .charts_roi import render_lift_gain_roi
from .config import BusinessAssumptions, DATA_CREDIT, LOW_SAMPLE_THRESHOLD, ProjectPaths
from .confounding import channel_by_macro_regime, overall_channel_summary
from .crosstabs import build_all_crosstabs
from .dashboard_data import write_analytics_json
from .dashboard_html import build_dashboard_html
from .data_loader import load_raw_campaign_data
from .data_quality import run_data_quality_audit
from .deciles import build_decile_table
from .deck_builder import build_executive_deck
from .experiment import build_experiment_scenarios
from .features import add_engineered_features
from .macro_trends import channel_by_poutcome, monthly_macro_series
from .mantel_haenszel import mantel_haenszel_channel_or
from .model_benchmark import run_model_benchmark
from .model_curves import build_curve_payloads
from .model_explain import compute_permutation_importance, extract_logistic_coefficients
from .report_findings import generate_findings_report
from .report_plan import generate_campaign_plan
from .roi import simulate_budget_curve
from .segmentation import build_all_segments


def run_pipeline(
    root: Path,
    cost_per_call: float = BusinessAssumptions.cost_per_call,
    revenue_per_subscription: float = BusinessAssumptions.revenue_per_subscription,
    cv_folds: int = 3,
) -> dict[str, Any]:
    """Execute end-to-end analysis, modeling, chart generation, dashboard & reports."""
    paths = ProjectPaths(root.resolve())

    # 1. Load, deduplicate, engineer features, audit quality
    raw_df, load_summary = load_raw_campaign_data(paths.data_csv)
    df = add_engineered_features(raw_df)
    quality = run_data_quality_audit(df, load_summary)

    baseline_rate = float(df["won"].mean())
    subs = int(df["won"].sum())

    # 2. Segmentation & cross-tabs
    segments = build_all_segments(df)
    crosstabs = build_all_crosstabs(df)

    # 3. Macroeconomic confounding analysis
    confounding = {
        "overall_channel": overall_channel_summary(df),
        "by_macro_regime": channel_by_macro_regime(df),
        "by_poutcome": channel_by_poutcome(df),
        "monthly_macro": monthly_macro_series(df),
        "mantel_haenszel": mantel_haenszel_channel_or(df, strata_col="macro_regime"),
    }

    # 4. Leakage-free propensity modeling
    bench = run_model_benchmark(df, cv_folds=cv_folds)
    art = bench["artifacts"]
    champ_name = bench["champion_name"]
    champ_pipe = art["fitted_pipelines"][champ_name]
    curves = build_curve_payloads(art["y_test"], art["test_probs"], champ_name)
    importance = compute_permutation_importance(champ_pipe, art["X_test"], art["y_test"])
    logistic_coefs = extract_logistic_coefficients(art["fitted_pipelines"]["Logistic Regression"])
    deciles = build_decile_table(art["y_test"], art["test_probs"][champ_name])

    modeling = {
        "champion_name": champ_name,
        "feature_count": bench["feature_count"],
        "numeric_features": bench["numeric_features"],
        "categorical_features": bench["categorical_features"],
        "train_rows": bench["train_rows"],
        "test_rows": bench["test_rows"],
        "cv_folds": bench["cv_folds"],
        "metrics": bench["metrics"],
        "curves": curves,
        "feature_importance": importance,
        "logistic_coefficients": logistic_coefs,
        "deciles": deciles,
    }

    # 5. ROI simulation, repeat-call caps, and A/B test power sizing
    roi_data = simulate_budget_curve(
        deciles,
        total_contacts=len(df),
        cost_per_call=cost_per_call,
        revenue_per_subscription=revenue_per_subscription,
    )
    call_caps = analyze_call_caps(df, max_cap=8)
    experiments = build_experiment_scenarios(baseline_rate)

    payload: dict[str, Any] = {
        "meta": {
            "title": "Bank Campaign Analysis",
            "credit": DATA_CREDIT,
            "low_sample_threshold": LOW_SAMPLE_THRESHOLD,
            "clean_rows": len(df),
            "subscriptions": subs,
            "baseline_rate_pct": round(baseline_rate * 100, 2),
        },
        "quality": quality,
        "segments": segments,
        "crosstabs": crosstabs,
        "confounding": confounding,
        "modeling": modeling,
        "roi": roi_data,
        "call_caps": call_caps,
        "experiments": experiments,
    }

    # 6. Render publication-grade static PNG charts
    c_dir = paths.charts_dir
    chart_paths = {
        "overview": render_conversion_overview(segments, payload["meta"]["baseline_rate_pct"], c_dir / "01_conversion_overview.png"),
        "confounding": render_channel_confounding(confounding["by_macro_regime"], confounding["by_poutcome"], confounding["mantel_haenszel"], c_dir / "02_channel_vs_macro.png"),
        "monthly": render_monthly_macro_trend(confounding["monthly_macro"], c_dir / "03_monthly_macro_trend.png"),
        "attempts": render_contact_attempts_curve(call_caps, c_dir / "04_contact_attempts_curve.png"),
        "heatmap": render_segment_heatmap(crosstabs[2], c_dir / "05_segment_heatmap.png"),
        "importance": render_feature_importance(importance, champ_name, c_dir / "06_feature_importance.png"),
        "roc_pr": render_roc_pr_curves(curves, bench["metrics"], c_dir / "07_roc_pr_curves.png"),
        "roi": render_lift_gain_roi(deciles, roi_data, champ_name, c_dir / "08_lift_gain_roi.png"),
    }

    # 7. Write dashboard data, HTML, markdown reports, and PPTX deck
    write_analytics_json(payload, paths.docs_data_json)
    build_dashboard_html(payload, paths.docs_index)
    generate_findings_report(payload, paths.findings_md)
    generate_campaign_plan(payload, paths.campaign_plan_md)
    build_executive_deck(payload, chart_paths, paths.deck_pptx)

    print(
        f"Done: {len(df):,} clean contacts | {subs:,} subs ({baseline_rate:.2%}) | "
        f"Champion: {champ_name} (AUC {bench['metrics'][0]['test_roc_auc']:.4f}) | "
        f"MH adjusted OR: {confounding['mantel_haenszel']['adjusted_or']:.2f}x | "
        f"Optimal ROI profit: ${roi_data['optimal']['net_profit']:,.0f}"
    )
    return payload


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Bank Campaign Analytics pipeline.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2], help="Repository root directory")
    parser.add_argument("--cost-per-call", type=float, default=BusinessAssumptions.cost_per_call, help="Cost per outbound call (USD)")
    parser.add_argument("--revenue-per-sub", type=float, default=BusinessAssumptions.revenue_per_subscription, help="Revenue per subscription (USD)")
    parser.add_argument("--cv-folds", type=int, default=3, help="Stratified cross-validation folds")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    run_pipeline(
        root=args.root,
        cost_per_call=args.cost_per_call,
        revenue_per_subscription=args.revenue_per_sub,
        cv_folds=args.cv_folds,
    )


if __name__ == "__main__":
    main()
