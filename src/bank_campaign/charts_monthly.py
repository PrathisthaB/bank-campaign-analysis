"""Chronological monthly trend chart combining volume, conversion rate, and Euribor."""
from __future__ import annotations

from pathlib import Path
from typing import Any
import matplotlib.pyplot as plt
import numpy as np

from .charts_theme import apply_editorial_theme, finalize_and_save
from .config import PALETTE


def render_monthly_macro_trend(monthly_rows: list[dict[str, Any]], out_path: Path) -> Path:
    """Plot monthly conversion rate and mean Euribor rate with volume context."""
    apply_editorial_theme()
    months = [r["month"].upper() for r in monthly_rows]
    rates = np.array([r["rate_pct"] for r in monthly_rows])
    euribor = np.array([r["mean_euribor"] for r in monthly_rows])
    volumes = np.array([r["count"] for r in monthly_rows])
    x = np.arange(len(months))

    fig, (ax_top, ax_bot) = plt.subplots(
        2, 1, figsize=(11.6, 6.4), gridspec_kw={"height_ratios": [2.2, 1]}, sharex=True
    )
    fig.subplots_adjust(left=0.07, right=0.92, top=0.83, bottom=0.11, hspace=0.16)

    l1 = ax_top.plot(x, rates, marker="o", linewidth=2.4, markersize=7, color=PALETTE["primary"], label="Conversion rate (%)")
    ax_top.fill_between(x, [r["ci_low_pct"] for r in monthly_rows], [r["ci_high_pct"] for r in monthly_rows], color=PALETTE["primary"], alpha=0.14)
    ax_top.set_ylabel("Conversion rate (%)", color=PALETTE["primary"], fontweight="bold")
    ax_top.tick_params(axis="y", labelcolor=PALETTE["primary"])
    ax_top.grid(axis="x", visible=False)

    ax_right = ax_top.twinx()
    ax_right.spines["top"].set_visible(False)
    ax_right.spines["right"].set_visible(True)
    ax_right.spines["right"].set_color(PALETTE["coral"])
    l2 = ax_right.plot(x, euribor, marker="s", linestyle="--", linewidth=2.0, markersize=6, color=PALETTE["coral"], label="Mean Euribor 3m (%)")
    ax_right.set_ylabel("Mean Euribor 3m (%)", color=PALETTE["coral"], fontweight="bold")
    ax_right.tick_params(axis="y", labelcolor=PALETTE["coral"])
    ax_right.grid(False)

    lines = l1 + l2
    labels = [ln.get_label() for ln in lines]
    ax_top.legend(lines, labels, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.12))

    ax_bot.bar(x, volumes, color="#cbd5e1", width=0.58)
    for i, v in enumerate(volumes):
        ax_bot.text(i, v + max(volumes) * 0.03, f"{v:,}", ha="center", fontsize=7.6, color=PALETTE["slate_700"])
    ax_bot.set_xticks(x)
    ax_bot.set_xticklabels(months, fontweight="bold")
    ax_bot.set_ylabel("Contacts (n)")
    ax_bot.set_ylim(0, max(volumes) * 1.2)
    ax_bot.grid(axis="x", visible=False)

    return finalize_and_save(
        fig,
        out_path,
        "Monthly Conversion Rate Moves Opposite to Interest Rates",
        "High-converting months (Mar, Sep, Oct, Dec) coincide with low Euribor rates and smaller, targeted call volumes.",
    )
