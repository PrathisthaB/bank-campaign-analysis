"""Decile scoring table with lift, conversion rate, and cumulative gains."""
from __future__ import annotations

from typing import Any
import numpy as np
import pandas as pd


def build_decile_table(
    y_true: np.ndarray, y_prob: np.ndarray, n_deciles: int = 10
) -> list[dict[str, Any]]:
    """Rank contacts by propensity score into deciles (1 = highest propensity)."""
    frame = pd.DataFrame({"y": y_true.astype(int), "p": y_prob.astype(float)})
    frame = frame.sort_values("p", ascending=False).reset_index(drop=True)
    frame["decile"] = pd.qcut(
        np.arange(len(frame)), q=n_deciles, labels=list(range(1, n_deciles + 1))
    ).astype(int)

    total_n = len(frame)
    total_pos = int(frame["y"].sum())
    base_rate = total_pos / total_n if total_n else 0.0

    rows: list[dict[str, Any]] = []
    cum_contacts = 0
    cum_pos = 0
    for dec in range(1, n_deciles + 1):
        grp = frame[frame["decile"] == dec]
        cnt = int(len(grp))
        pos = int(grp["y"].sum())
        cum_contacts += cnt
        cum_pos += pos
        rate = pos / cnt if cnt else 0.0
        cum_rate = cum_pos / cum_contacts if cum_contacts else 0.0
        capture = cum_pos / total_pos if total_pos else 0.0
        rows.append(
            {
                "decile": dec,
                "count": cnt,
                "subscriptions": pos,
                "min_score": round(float(grp["p"].min()), 4),
                "mean_score": round(float(grp["p"].mean()), 4),
                "rate_pct": round(rate * 100, 2),
                "lift": round(rate / base_rate, 2) if base_rate > 0 else 0.0,
                "cum_contacts": cum_contacts,
                "cum_contact_pct": round(cum_contacts / total_n * 100, 1) if total_n else 0.0,
                "cum_subscriptions": cum_pos,
                "cum_rate_pct": round(cum_rate * 100, 2),
                "cum_capture_pct": round(capture * 100, 1),
            }
        )
    return rows
