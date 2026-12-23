"""Domain feature engineering without post-call target leakage."""
from __future__ import annotations

import pandas as pd

from .config import LEAKAGE_COLUMNS, SENTINEL_PDAYS


def add_engineered_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create analytical segments and binary target while preserving raw columns."""
    out = df.copy()
    out["won"] = out["y"].eq("yes").astype(int)

    out["contact_attempts"] = pd.cut(
        out["campaign"],
        bins=[0, 1, 2, 3, 5, 10_000],
        labels=["1", "2", "3", "4-5", "6+"],
    ).astype(str)

    out["age_group"] = pd.cut(
        out["age"],
        bins=[0, 29, 44, 59, 150],
        labels=["Under 30", "30-44", "45-59", "60+"],
    ).astype(str)

    out["macro_regime"] = pd.cut(
        out["euribor3m"],
        bins=[-1.0, 1.5, 3.5, 4.8, 10.0],
        labels=[
            "Low rate (<1.5%)",
            "Moderate (1.5-3.5%)",
            "High rate (3.5-4.8%)",
            "Peak rate (4.8%+)",
        ],
    ).astype(str)

    out["was_previously_contacted"] = out["pdays"].ne(SENTINEL_PDAYS).astype(int)
    out["prev_contacted"] = out["was_previously_contacted"].map(
        {1: "Previously contacted", 0: "Never contacted"}
    )
    out["has_previous_attempts"] = out["previous"].gt(0).astype(int)
    out["has_any_loan"] = (out["housing"].eq("yes") | out["loan"].eq("yes")).astype(int)
    out["campaign_capped"] = out["campaign"].clip(upper=10)
    out["pdays_clean"] = out["pdays"].replace(SENTINEL_PDAYS, -1)

    return out


def get_modeling_columns(df: pd.DataFrame) -> tuple[list[str], list[str]]:
    """Return numeric and categorical feature columns strictly excluding leakage & derived target."""
    excluded = {
        *LEAKAGE_COLUMNS,
        "y",
        "won",
        "contact_attempts",
        "age_group",
        "macro_regime",
        "prev_contacted",
        "pdays_clean",
        "campaign_capped",
    }
    feature_cols = [c for c in df.columns if c not in excluded]
    numeric_cols = [c for c in feature_cols if pd.api.types.is_numeric_dtype(df[c])]
    categorical_cols = [c for c in feature_cols if c not in numeric_cols]
    return numeric_cols, categorical_cols
