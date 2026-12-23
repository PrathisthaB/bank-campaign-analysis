"""Data quality audit: duplicates, unknown categories, sentinels, outliers, and leakage."""
from __future__ import annotations

from typing import Any
import pandas as pd

from .config import LEAKAGE_COLUMNS, SENTINEL_PDAYS
from .data_loader import LoadSummary


def run_data_quality_audit(df: pd.DataFrame, load_summary: LoadSummary) -> dict[str, Any]:
    """Produce a structured quality summary suitable for JSON export and reports."""
    unknown_profile: list[dict[str, Any]] = []
    for col in df.select_dtypes(include=["object", "string", "category"]).columns:
        if col in {"y", "contact_attempts", "age_group", "macro_regime", "prev_contacted"}:
            continue
        unknown_count = int((df[col] == "unknown").sum())
        if unknown_count > 0:
            unknown_profile.append(
                {
                    "column": col,
                    "unknown_count": unknown_count,
                    "unknown_pct": round(unknown_count / len(df) * 100, 2),
                }
            )
    unknown_profile.sort(key=lambda r: r["unknown_count"], reverse=True)

    pdays_sentinel_count = int(df["pdays"].eq(SENTINEL_PDAYS).sum())
    campaign_p99 = float(df["campaign"].quantile(0.99))
    campaign_max = int(df["campaign"].max())
    campaign_over_10 = int(df["campaign"].gt(10).sum())

    age_min, age_max = int(df["age"].min()), int(df["age"].max())
    null_total = int(df.isna().sum().sum())

    leakage_present = [col for col in LEAKAGE_COLUMNS if col in df.columns]
    positive_rate = float(df["won"].mean()) if "won" in df.columns else float(df["y"].eq("yes").mean())

    return {
        "raw_rows": load_summary.raw_rows,
        "raw_columns": load_summary.raw_columns,
        "duplicates_removed": load_summary.duplicates_removed,
        "clean_rows": load_summary.clean_rows,
        "missing_null_cells": null_total,
        "positive_class_rate": round(positive_rate * 100, 2),
        "imbalance_ratio": round((1 - positive_rate) / positive_rate, 2) if positive_rate > 0 else None,
        "pdays_sentinel_value": SENTINEL_PDAYS,
        "pdays_sentinel_count": pdays_sentinel_count,
        "pdays_sentinel_pct": round(pdays_sentinel_count / len(df) * 100, 2),
        "campaign_max": campaign_max,
        "campaign_p99": round(campaign_p99, 1),
        "campaign_over_10_count": campaign_over_10,
        "age_range": [age_min, age_max],
        "unknown_categories": unknown_profile,
        "leakage_columns_excluded": leakage_present,
        "leakage_rationale": (
            "Call 'duration' is excluded from all targeting models because it is unknown before placing a call "
            "and correlates mechanically with subscriptions."
        ),
    }
