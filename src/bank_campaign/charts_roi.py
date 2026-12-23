"""Cumulative gains and net profit ROI optimization chart."""
from __future__ import annotations

from pathlib import Path
from typing import Any
import matplotlib.pyplot as plt
import numpy as np

from .charts_theme import apply_editorial_theme, finalize_and_save
from .config import PALETTE


def render_lift_gain_roi(
    deciles: list[dict[str, Any]],
    roi_data: dict[str, Any],
    champion_name: str,
    out_path: Path,
) -> Path:
    """Plot cumulative subscription capture curve and profit-by-budget curve."""
    apply_editorial_theme()
    pcts = [0.0] + [d["cum_contact_pct"] for d in deciles]
    capture = [0.0] + [d["cum_capture_pct"] for d in deciles]

    curve = roi_data["curve"]
    budgets = [r["budget_pct"] for r in curve]
    profits = [r["net_profit"] / 1000.0 for r in curve]
    opt = roi_data["optimal"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 5.2))
    fig.subplots_adjust(left=0.07, right=0.96, top=0.80, bottom=0.15, wspace=0.28)

    ax1.plot(pcts, capture, marker="o", linewidth=2.4, color=PALETTE["primary"], label=f"{champion_name}")
    ax1.plot([0, 100], [0, 100], linestyle="--", linewidth=1.2, color="#94a3b8", label="Random outreach")
    ax1.fill_between(pcts, pcts, capture, color=PALETTE["primary"], alpha=0.12)
    top30 = next((d for d in deciles if d["decile"] == 3), None)
    if top30:
        ax1.annotate(
            f"Top 30% captures\n{top30['cum_capture_pct']:.0f}% of subs",
            xy=(top30["cum_contact_pct"], top30["cum_capture_pct"]),
            xytext=(42, max(20, top30["cum_capture_pct"] - 22)),
            arrowprops={"arrowstyle": "->", "color": PALETTE["slate_700"]},
            fontsize=8.5,
            fontweight="bold",
            color=PALETTE["slate_900"],
        )
    ax1.set_xlabel("% of Clients Contacted (Ranked by Score)")
    ax1.set_ylabel("% of All Subscriptions Captured")
    ax1.set_title("Cumulative Gains Curve", loc="left", fontsize=11, pad=8)
    ax1.legend(loc="lower right")

    bar_colors = [PALETTE["primary"] if r["decile"] == opt["decile"] else "#94a3b8" for r in curve]
    ax2.bar([str(int(b)) + "%" for b in budgets], profits, color=bar_colors, width=0.65)
    ax2.axhline(0, color=PALETTE["slate_700"], linewidth=0.9)
    max_p = max(profits)
    min_p = min(0.0, min(profits))
    ax2.set_ylim(min_p * 1.15 if min_p < 0 else 0, max_p * 1.24)
    opt_idx = next(i for i, r in enumerate(curve) if r["decile"] == opt["decile"])
    text_x = opt_idx + 1.0 if opt_idx < 6 else opt_idx - 2.6
    ax2.annotate(
        f"Peak: ${opt['net_profit']:,.0f}\n({opt['budget_pct']:.0f}% budget)",
        xy=(opt_idx, profits[opt_idx]),
        xytext=(text_x, max_p * 1.09),
        arrowprops={"arrowstyle": "->", "color": PALETTE["primary"], "lw": 1.2},
        fontsize=8.3,
        fontweight="bold",
        color=PALETTE["primary"],
        parse_math=False,
    )
    ax2.set_xlabel("Share of Audience Called")
    ax2.set_ylabel("Projected Net Profit ($k)")
    ax2.set_title("Profit by Targeting Budget", loc="left", fontsize=11, pad=8)
    ax2.grid(axis="x", visible=False)

    assump = roi_data["assumptions"]
    subtitle = (
        f"Assumes ${assump['cost_per_call']:.2f}/call & ${assump['revenue_per_subscription']:.0f}/subscription "
        f"(break-even {assump['cost_per_call'] / assump['revenue_per_subscription'] * 100:.1f}%). "
        f"Optimal targeting cuts call volume by {roi_data['calls_saved_pct']:.0f}% vs calling everyone."
    )
    return finalize_and_save(
        fig,
        out_path,
        "Targeting Lift & Campaign Profit Optimization",
        subtitle,
    )
