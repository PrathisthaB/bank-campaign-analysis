"""Overview conversion-rate panel with Wilson 95% confidence intervals."""
from __future__ import annotations

from pathlib import Path
from typing import Any
import matplotlib.pyplot as plt
import numpy as np

from .charts_theme import apply_editorial_theme, finalize_and_save
from .config import PALETTE


def render_conversion_overview(
    segments: dict[str, dict[str, Any]],
    baseline_rate_pct: float,
    out_path: Path,
) -> Path:
    """Render 2x2 executive conversion chart for top drivers with 95% CI whiskers."""
    apply_editorial_theme()
    panels = [
        ("poutcome", "Previous Campaign Outcome"),
        ("contact", "Contact Channel (Unadjusted)"),
        ("age_group", "Client Age Group"),
        ("job", "Occupation (Top & Bottom)"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(12.2, 7.6))
    fig.subplots_adjust(left=0.11, right=0.96, top=0.84, bottom=0.09, wspace=0.32, hspace=0.38)

    for ax, (key, title) in zip(axes.flat, panels):
        rows = segments[key]["rows"]
        if key == "job":
            rows = sorted(rows, key=lambda r: r["rate_pct"], reverse=True)
        labels = [r["label"] for r in rows][::-1]
        rates = np.array([r["rate_pct"] for r in rows][::-1])
        lo = np.array([r["ci_low_pct"] for r in rows][::-1])
        hi = np.array([r["ci_high_pct"] for r in rows][::-1])
        colors = [
            PALETTE["primary"] if val >= baseline_rate_pct else "#94a3b8"
            for val in rates
        ]

        y = np.arange(len(labels))
        ax.barh(y, rates, color=colors, height=0.62, edgecolor="none")
        ax.errorbar(
            rates,
            y,
            xerr=[rates - lo, hi - rates],
            fmt="none",
            ecolor=PALETTE["slate_900"],
            elinewidth=1.1,
            capsize=2.5,
        )
        ax.axvline(baseline_rate_pct, color=PALETTE["amber"], linestyle="--", linewidth=1.2)
        ax.set_yticks(y)
        ax.set_yticklabels(labels, fontsize=8.5)
        ax.set_title(title, loc="left", fontsize=11, pad=8)
        ax.set_xlabel("Conversion rate (%)")
        ax.set_xlim(0, max(rates.max() * 1.24, baseline_rate_pct * 2.0))
        ax.grid(axis="y", visible=False)

        for idx, val in enumerate(rates):
            ax.text(
                hi[idx] + max(rates.max() * 0.02, 0.4),
                idx,
                f"{val:.1f}%",
                va="center",
                fontsize=8,
                fontweight="bold",
                color=PALETTE["slate_700"],
            )

    return finalize_and_save(
        fig,
        out_path,
        "Term-Deposit Conversion Rates Across Key Segments",
        f"Bars show conversion rate with 95% Wilson CI whiskers. Dashed amber line marks overall baseline ({baseline_rate_pct:.1f}%).",
    )
