"""Repeat-call cap sensitivity analyzer for contact fatigue modeling."""
from __future__ import annotations

from typing import Any
import pandas as pd


def analyze_call_caps(df: pd.DataFrame, max_cap: int = 8) -> list[dict[str, Any]]:
    """Measure calls saved and subscriptions retained if campaigns stopped after N attempts."""
    total_calls = int(df["campaign"].sum())
    total_subs = int(df["won"].sum())
    total_contacts = int(len(df))

    rows: list[dict[str, Any]] = []
    for cap in range(1, max_cap + 1):
        # Calls incurred if each contact receives at most `cap` attempts
        capped_calls = int(df["campaign"].clip(upper=cap).sum())
        retained_subs = int(df.loc[df["campaign"] <= cap, "won"].sum())
        marginal_df = df[df["campaign"] == cap]
        marginal_rate = float(marginal_df["won"].mean()) if not marginal_df.empty else 0.0

        rows.append(
            {
                "cap": cap,
                "label": f"Cap at {cap} call{'s' if cap > 1 else ''}",
                "calls_made": capped_calls,
                "calls_saved": total_calls - capped_calls,
                "calls_saved_pct": round((total_calls - capped_calls) / total_calls * 100, 1) if total_calls else 0.0,
                "subs_retained": retained_subs,
                "subs_retained_pct": round(retained_subs / total_subs * 100, 1) if total_subs else 0.0,
                "contacts_within_cap_pct": round(int((df["campaign"] <= cap).sum()) / total_contacts * 100, 1) if total_contacts else 0.0,
                "marginal_conv_rate_pct": round(marginal_rate * 100, 2),
                "calls_per_sub": round(capped_calls / retained_subs, 1) if retained_subs else 0.0,
            }
        )
    return rows
