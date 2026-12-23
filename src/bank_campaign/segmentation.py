"""Univariate segmentation tables with Wilson CIs, lift, odds ratios, and effect size."""
from __future__ import annotations

from typing import Any
import pandas as pd

from .config import LOW_SAMPLE_THRESHOLD, NATURAL_ORDERS, SEGMENT_SPECS
from .odds import segment_odds_ratios
from .stats_intervals import compute_lift, percentage_point_delta, wilson_ci
from .stats_tests import chi_square_association


def build_segment_table(
    df: pd.DataFrame,
    column: str,
    label: str,
    baseline_rate: float,
) -> dict[str, Any]:
    """Summarize conversion rate, volume, Wilson 95% CI, lift, and association test."""
    grouped = (
        df.groupby(column, observed=True)["won"]
        .agg(subscriptions="sum", count="count", rate="mean")
        .reset_index()
    )
    total_contacts = len(df)
    total_subs = int(df["won"].sum())

    natural_order = NATURAL_ORDERS.get(column)
    if natural_order:
        order_map = {k: i for i, k in enumerate(natural_order)}
        grouped["_order"] = grouped[column].astype(str).map(order_map).fillna(999)
        grouped = grouped.sort_values("_order").drop(columns=["_order"])
    else:
        grouped = grouped.sort_values("rate", ascending=False)

    rows: list[dict[str, Any]] = []
    for _, rec in grouped.iterrows():
        key = str(rec[column])
        count = int(rec["count"])
        subs = int(rec["subscriptions"])
        rate = float(rec["rate"])
        ci_low, ci_high = wilson_ci(subs, count)
        rows.append(
            {
                "label": key,
                "count": count,
                "share_pct": round(count / total_contacts * 100, 2) if total_contacts else 0.0,
                "subscriptions": subs,
                "sub_share_pct": round(subs / total_subs * 100, 2) if total_subs else 0.0,
                "rate": round(rate, 4),
                "rate_pct": round(rate * 100, 2),
                "ci_low": round(ci_low, 4),
                "ci_high": round(ci_high, 4),
                "ci_low_pct": round(ci_low * 100, 2),
                "ci_high_pct": round(ci_high * 100, 2),
                "lift": round(compute_lift(rate, baseline_rate), 2),
                "delta_pp": round(percentage_point_delta(rate, baseline_rate), 2),
                "low_sample": count < LOW_SAMPLE_THRESHOLD,
            }
        )

    rows = segment_odds_ratios(rows)
    assoc = chi_square_association(df[column].astype(str), df["won"])

    best = max(rows, key=lambda r: r["rate"]) if rows else None
    worst = min(rows, key=lambda r: r["rate"]) if rows else None

    return {
        "id": column,
        "label": label,
        "has_natural_order": bool(natural_order),
        "association": assoc,
        "best": best,
        "worst": worst,
        "rows": rows,
    }


def build_all_segments(df: pd.DataFrame) -> dict[str, dict[str, Any]]:
    """Build segmentation tables for every configured dimension."""
    baseline = float(df["won"].mean())
    return {
        col: build_segment_table(df, col, label, baseline)
        for col, label in SEGMENT_SPECS
        if col in df.columns
    }
