"""Two-dimensional cross-tab matrix builder for interaction heatmaps."""
from __future__ import annotations

from typing import Any
import pandas as pd

from .config import CROSSTAB_SPECS, NATURAL_ORDERS


def _ordered_labels(values: pd.Series, column: str) -> list[str]:
    unique = list(dict.fromkeys(values.astype(str).tolist()))
    order = NATURAL_ORDERS.get(column)
    if order:
        ordered = [v for v in order if v in unique]
        extras = sorted([v for v in unique if v not in order])
        return ordered + extras
    return sorted(unique)


def build_crosstab(
    df: pd.DataFrame,
    row_col: str,
    col_col: str,
    meta: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Return conversion rate and volume matrix for row_col x col_col."""
    row_labels = _ordered_labels(df[row_col], row_col)
    col_labels = _ordered_labels(df[col_col], col_col)

    grouped = (
        df.groupby([row_col, col_col], observed=True)["won"]
        .agg(rate="mean", count="count", subscriptions="sum")
        .reset_index()
    )
    lookup = {
        (str(r[row_col]), str(r[col_col])): (float(r["rate"]), int(r["count"]), int(r["subscriptions"]))
        for _, r in grouped.iterrows()
    }

    cells: list[list[dict[str, Any] | None]] = []
    for r_lbl in row_labels:
        row_cells: list[dict[str, Any] | None] = []
        for c_lbl in col_labels:
            item = lookup.get((r_lbl, c_lbl))
            if item is None:
                row_cells.append(None)
            else:
                rate, count, subs = item
                row_cells.append(
                    {
                        "row": r_lbl,
                        "col": c_lbl,
                        "rate": round(rate, 4),
                        "rate_pct": round(rate * 100, 2),
                        "count": count,
                        "subscriptions": subs,
                    }
                )
        cells.append(row_cells)

    return {
        "id": (meta or {}).get("id", f"{row_col}_x_{col_col}"),
        "title": (meta or {}).get("title", f"{row_col} x {col_col}"),
        "row_col": row_col,
        "col_col": col_col,
        "insight": (meta or {}).get("insight", ""),
        "row_labels": row_labels,
        "col_labels": col_labels,
        "cells": cells,
    }


def build_all_crosstabs(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Build all configured cross-tab interaction matrices."""
    return [
        build_crosstab(df, spec["row"], spec["col"], spec)
        for spec in CROSSTAB_SPECS
        if spec["row"] in df.columns and spec["col"] in df.columns
    ]
