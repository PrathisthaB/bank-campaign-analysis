"""Parametric and categorical hypothesis tests for conversion analysis."""
from __future__ import annotations

import math
from typing import Any
import numpy as np
import pandas as pd
from scipy import stats


def two_proportion_z_test(k1: int, n1: int, k2: int, n2: int) -> dict[str, float]:
    """Perform a two-sided pooled z-test comparing two conversion proportions."""
    if n1 <= 0 or n2 <= 0:
        return {"p1": 0.0, "p2": 0.0, "diff_pp": 0.0, "z_stat": 0.0, "p_value": 1.0}
    p1 = k1 / n1
    p2 = k2 / n2
    pooled = (k1 + k2) / (n1 + n2)
    se = math.sqrt(pooled * (1.0 - pooled) * (1.0 / n1 + 1.0 / n2))
    if se == 0.0:
        return {"p1": p1, "p2": p2, "diff_pp": (p1 - p2) * 100.0, "z_stat": 0.0, "p_value": 1.0}
    z_stat = (p1 - p2) / se
    p_val = float(2.0 * stats.norm.sf(abs(z_stat)))
    return {
        "p1": float(p1),
        "p2": float(p2),
        "diff_pp": float((p1 - p2) * 100.0),
        "z_stat": float(z_stat),
        "p_value": p_val,
    }


def chi_square_association(series: pd.Series, target: pd.Series) -> dict[str, Any]:
    """Compute Pearson chi-square test of independence and bias-corrected Cramer's V."""
    table = pd.crosstab(series, target)
    if table.shape[0] < 2 or table.shape[1] < 2:
        return {"chi2": 0.0, "dof": 0, "p_value": 1.0, "cramers_v": 0.0, "strength": "none"}

    chi2, p_val, dof, _ = stats.chi2_contingency(table)
    n = float(table.to_numpy().sum())
    phi2 = chi2 / n
    r, k = table.shape
    phi2_corr = max(0.0, phi2 - ((k - 1) * (r - 1)) / max(1.0, n - 1.0))
    r_corr = r - ((r - 1) ** 2) / max(1.0, n - 1.0)
    k_corr = k - ((k - 1) ** 2) / max(1.0, n - 1.0)
    denom = min(k_corr - 1.0, r_corr - 1.0)
    cramers_v = float(np.sqrt(phi2_corr / denom)) if denom > 0 else 0.0

    if cramers_v >= 0.25:
        strength = "strong"
    elif cramers_v >= 0.15:
        strength = "moderate"
    elif cramers_v >= 0.05:
        strength = "weak"
    else:
        strength = "negligible"

    return {
        "chi2": round(float(chi2), 2),
        "dof": int(dof),
        "p_value": float(p_val),
        "cramers_v": round(cramers_v, 4),
        "strength": strength,
    }
