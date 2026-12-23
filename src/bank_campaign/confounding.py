"""Euribor macro-regime stratification for evaluating channel confounding."""
from __future__ import annotations

from typing import Any
import pandas as pd

from .config import NATURAL_ORDERS
from .stats_intervals import wilson_ci
from .stats_tests import two_proportion_z_test


def channel_by_macro_regime(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Compare cellular vs telephone conversion inside each Euribor interest-rate regime."""
    regimes = NATURAL_ORDERS["macro_regime"]
    results: list[dict[str, Any]] = []
    for regime in regimes:
        sub = df[df["macro_regime"] == regime]
        if sub.empty:
            continue
        cell = sub[sub["contact"] == "cellular"]
        tel = sub[sub["contact"] == "telephone"]

        cell_n, cell_k = int(len(cell)), int(cell["won"].sum())
        tel_n, tel_k = int(len(tel)), int(tel["won"].sum())
        cell_rate = cell_k / cell_n if cell_n else 0.0
        tel_rate = tel_k / tel_n if tel_n else 0.0
        cell_ci = wilson_ci(cell_k, cell_n)
        tel_ci = wilson_ci(tel_k, tel_n)
        ztest = two_proportion_z_test(cell_k, cell_n, tel_k, tel_n)

        results.append(
            {
                "regime": regime,
                "total_n": int(len(sub)),
                "mean_euribor": round(float(sub["euribor3m"].mean()), 2),
                "cellular_n": cell_n,
                "cellular_k": cell_k,
                "cellular_rate_pct": round(cell_rate * 100, 2),
                "cellular_ci_pct": [round(cell_ci[0] * 100, 2), round(cell_ci[1] * 100, 2)],
                "telephone_n": tel_n,
                "telephone_k": tel_k,
                "telephone_rate_pct": round(tel_rate * 100, 2),
                "telephone_ci_pct": [round(tel_ci[0] * 100, 2), round(tel_ci[1] * 100, 2)],
                "gap_pp": round((cell_rate - tel_rate) * 100, 2),
                "p_value": ztest["p_value"],
            }
        )
    return results


def overall_channel_summary(df: pd.DataFrame) -> dict[str, Any]:
    """Compute crude unadjusted cellular vs telephone comparison and mean Euribor exposure."""
    cell = df[df["contact"] == "cellular"]
    tel = df[df["contact"] == "telephone"]
    cell_n, cell_k = int(len(cell)), int(cell["won"].sum())
    tel_n, tel_k = int(len(tel)), int(tel["won"].sum())
    ztest = two_proportion_z_test(cell_k, cell_n, tel_k, tel_n)
    return {
        "cellular_rate_pct": round(ztest["p1"] * 100, 2),
        "cellular_n": cell_n,
        "cellular_mean_euribor": round(float(cell["euribor3m"].mean()), 2),
        "telephone_rate_pct": round(ztest["p2"] * 100, 2),
        "telephone_n": tel_n,
        "telephone_mean_euribor": round(float(tel["euribor3m"].mean()), 2),
        "crude_gap_pp": round(ztest["diff_pp"], 2),
        "p_value": ztest["p_value"],
    }
