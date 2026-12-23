"""Monthly macroeconomic trend and channel-by-prior-outcome analyzers."""
from __future__ import annotations

from typing import Any
import pandas as pd

from .config import NATURAL_ORDERS
from .stats_intervals import wilson_ci


def monthly_macro_series(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Return chronologically ordered monthly conversion rate, volume, and macro indicators."""
    months = NATURAL_ORDERS["month"]
    rows: list[dict[str, Any]] = []
    for m in months:
        sub = df[df["month"] == m]
        if sub.empty:
            continue
        n = int(len(sub))
        k = int(sub["won"].sum())
        rate = k / n
        ci_low, ci_high = wilson_ci(k, n)
        cell_share = float((sub["contact"] == "cellular").mean() * 100)
        rows.append(
            {
                "month": m,
                "count": n,
                "subscriptions": k,
                "rate_pct": round(rate * 100, 2),
                "ci_low_pct": round(ci_low * 100, 2),
                "ci_high_pct": round(ci_high * 100, 2),
                "mean_euribor": round(float(sub["euribor3m"].mean()), 2),
                "mean_emp_var_rate": round(float(sub["emp.var.rate"].mean()), 2),
                "mean_cons_conf": round(float(sub["cons.conf.idx"].mean()), 2),
                "mean_nr_employed": round(float(sub["nr.employed"].mean()), 1),
                "cellular_share_pct": round(cell_share, 1),
            }
        )
    return rows


def channel_by_poutcome(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Compare cellular vs telephone conversion stratified by previous campaign outcome."""
    outcomes = NATURAL_ORDERS["poutcome"]
    rows: list[dict[str, Any]] = []
    for outcome in outcomes:
        sub = df[df["poutcome"] == outcome]
        if sub.empty:
            continue
        cell = sub[sub["contact"] == "cellular"]
        tel = sub[sub["contact"] == "telephone"]
        c_n, c_k = int(len(cell)), int(cell["won"].sum())
        t_n, t_k = int(len(tel)), int(tel["won"].sum())
        c_rate = c_k / c_n * 100 if c_n else 0.0
        t_rate = t_k / t_n * 100 if t_n else 0.0
        rows.append(
            {
                "poutcome": outcome,
                "cellular_n": c_n,
                "cellular_rate_pct": round(c_rate, 2),
                "telephone_n": t_n,
                "telephone_rate_pct": round(t_rate, 2),
                "gap_pp": round(c_rate - t_rate, 2),
            }
        )
    return rows
