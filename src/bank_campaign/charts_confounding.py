"""Macro confounding chart comparing cellular vs telephone across Euribor regimes."""
from __future__ import annotations

from pathlib import Path
from typing import Any
import matplotlib.pyplot as plt
import numpy as np

from .charts_theme import apply_editorial_theme, finalize_and_save
from .config import PALETTE


def render_channel_confounding(
    regime_rows: list[dict[str, Any]],
    poutcome_rows: list[dict[str, Any]],
    mh_summary: dict[str, Any],
    out_path: Path,
) -> Path:
    """Render side-by-side grouped bars exposing Euribor and prior-outcome confounding."""
    apply_editorial_theme()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 5.4))
    fig.subplots_adjust(left=0.07, right=0.96, top=0.79, bottom=0.17, wspace=0.26)

    # Panel 1: By Euribor macro regime
    x1 = np.arange(len(regime_rows))
    w = 0.36
    cell1 = [r["cellular_rate_pct"] for r in regime_rows]
    tel1 = [r["telephone_rate_pct"] for r in regime_rows]
    ax1.bar(x1 - w / 2, cell1, width=w, color=PALETTE["primary"], label="Cellular")
    ax1.bar(x1 + w / 2, tel1, width=w, color=PALETTE["slate_500"], label="Telephone")
    ax1.set_xticks(x1)
    ax1.set_xticklabels([r["regime"].replace(" (", "\n(") for r in regime_rows], fontsize=8.3)
    ax1.set_ylabel("Conversion rate (%)")
    ax1.set_title("Channel Rate Within Euribor Regimes", loc="left", fontsize=11, pad=8)
    ax1.grid(axis="x", visible=False)
    ax1.legend(loc="upper right")
    for i, (c, t) in enumerate(zip(cell1, tel1)):
        ax1.text(i - w / 2, c + 0.8, f"{c:.1f}%", ha="center", fontsize=7.6, color=PALETTE["primary"], fontweight="bold")
        ax1.text(i + w / 2, t + 0.8, f"{t:.1f}%", ha="center", fontsize=7.6, color=PALETTE["slate_700"])

    # Panel 2: By previous campaign outcome
    x2 = np.arange(len(poutcome_rows))
    cell2 = [r["cellular_rate_pct"] for r in poutcome_rows]
    tel2 = [r["telephone_rate_pct"] for r in poutcome_rows]
    ax2.bar(x2 - w / 2, cell2, width=w, color=PALETTE["primary"], label="Cellular")
    ax2.bar(x2 + w / 2, tel2, width=w, color=PALETTE["slate_500"], label="Telephone")
    ax2.set_xticks(x2)
    ax2.set_xticklabels([r["poutcome"].title() for r in poutcome_rows], fontsize=9)
    ax2.set_ylabel("Conversion rate (%)")
    ax2.set_title("Channel Rate by Previous Campaign Outcome", loc="left", fontsize=11, pad=8)
    ax2.grid(axis="x", visible=False)
    ax2.set_ylim(0, max(cell2 + tel2) * 1.18)
    for i, (c, t) in enumerate(zip(cell2, tel2)):
        ax2.text(i - w / 2, c + 1.2, f"{c:.1f}%", ha="center", fontsize=7.8, color=PALETTE["primary"], fontweight="bold")
        ax2.text(i + w / 2, t + 1.2, f"{t:.1f}%", ha="center", fontsize=7.8, color=PALETTE["slate_700"])

    subtitle = (
        f"Crude cellular-vs-telephone OR = {mh_summary['crude_or']}x, dropping to {mh_summary['adjusted_or']}x "
        f"after stratifying by Euribor regime ({mh_summary['excess_odds_attenuated_pct']}% excess odds attenuated)."
    )
    return finalize_and_save(
        fig,
        out_path,
        "Why Channel Comparisons Mislead Without Macro Controls",
        subtitle,
    )
