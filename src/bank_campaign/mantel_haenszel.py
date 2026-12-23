"""Mantel-Haenszel pooled odds ratio to quantify macroeconomic confounding."""
from __future__ import annotations

from typing import Any
import pandas as pd

from .odds import odds_ratio_ci


def mantel_haenszel_channel_or(
    df: pd.DataFrame, strata_col: str = "macro_regime"
) -> dict[str, Any]:
    """Compare crude cellular-vs-telephone odds ratio against Mantel-Haenszel adjusted OR."""
    c_yes = int(((df["contact"] == "cellular") & (df["won"] == 1)).sum())
    c_no = int(((df["contact"] == "cellular") & (df["won"] == 0)).sum())
    t_yes = int(((df["contact"] == "telephone") & (df["won"] == 1)).sum())
    t_no = int(((df["contact"] == "telephone") & (df["won"] == 0)).sum())
    crude = odds_ratio_ci(c_yes, c_no, t_yes, t_no)

    num = 0.0
    den = 0.0
    strata_used = 0
    for _, grp in df.groupby(strata_col, observed=True):
        a = int(((grp["contact"] == "cellular") & (grp["won"] == 1)).sum())
        b = int(((grp["contact"] == "cellular") & (grp["won"] == 0)).sum())
        c = int(((grp["contact"] == "telephone") & (grp["won"] == 1)).sum())
        d = int(((grp["contact"] == "telephone") & (grp["won"] == 0)).sum())
        n_i = a + b + c + d
        if n_i == 0 or (a + b) == 0 or (c + d) == 0:
            continue
        num += (a * d) / n_i
        den += (b * c) / n_i
        strata_used += 1

    adjusted_or = num / den if den > 0 else 1.0
    attenuation_pct = (
        (crude["odds_ratio"] - adjusted_or) / (crude["odds_ratio"] - 1.0) * 100.0
        if crude["odds_ratio"] > 1.0
        else 0.0
    )

    return {
        "strata_col": strata_col,
        "strata_used": strata_used,
        "crude_or": round(crude["odds_ratio"], 2),
        "crude_ci": [round(crude["ci_low"], 2), round(crude["ci_high"], 2)],
        "adjusted_or": round(adjusted_or, 2),
        "excess_odds_attenuated_pct": round(max(0.0, min(100.0, attenuation_pct)), 1),
        "summary": (
            f"Crude cellular-vs-telephone odds ratio is {crude['odds_ratio']:.2f}x, "
            f"dropping to {adjusted_or:.2f}x after stratifying by {strata_col} "
            f"({max(0.0, min(100.0, attenuation_pct)):.1f}% of excess odds explained by confounding)."
        ),
    }
