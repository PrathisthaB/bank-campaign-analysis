"""Repeat-contact diminishing returns and call-cap trade-off chart."""
from __future__ import annotations

from pathlib import Path
from typing import Any
import matplotlib.pyplot as plt
import numpy as np

from .charts_theme import apply_editorial_theme, finalize_and_save
from .config import PALETTE


def render_contact_attempts_curve(cap_rows: list[dict[str, Any]], out_path: Path) -> Path:
    """Visualize calls saved vs subscriptions retained as repeat-call cap varies."""
    apply_editorial_theme()
    caps = [r["cap"] for r in cap_rows]
    retained = [r["subs_retained_pct"] for r in cap_rows]
    saved = [r["calls_saved_pct"] for r in cap_rows]
    marginal = [r["marginal_conv_rate_pct"] for r in cap_rows]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 5.1))
    fig.subplots_adjust(left=0.07, right=0.96, top=0.80, bottom=0.14, wspace=0.28)

    ax1.plot(caps, retained, marker="o", linewidth=2.3, color=PALETTE["primary"], label="Subscriptions retained (%)")
    ax1.plot(caps, saved, marker="s", linewidth=2.3, color=PALETTE["amber"], label="Calls saved (%)")
    ax1.axvline(3, color=PALETTE["slate_500"], linestyle=":", linewidth=1.2)
    ax1.text(3.1, 14, "Suggested\ntest cap = 3", fontsize=8, color=PALETTE["slate_700"])
    ax1.set_xticks(caps)
    ax1.set_xlabel("Maximum contact attempts per client")
    ax1.set_ylabel("Share of total (%)")
    ax1.set_ylim(0, 108)
    ax1.set_title("Call Savings vs Retained Subscriptions", loc="left", fontsize=11, pad=8)
    ax1.legend(loc="center right")

    colors = [PALETTE["primary"] if c <= 3 else "#94a3b8" for c in caps]
    ax2.bar(caps, marginal, color=colors, width=0.62)
    for c, m in zip(caps, marginal):
        ax2.text(c, m + 0.35, f"{m:.1f}%", ha="center", fontsize=8, color=PALETTE["slate_700"], fontweight="bold")
    ax2.set_xticks(caps)
    ax2.set_xlabel("Contact attempt number (exact)")
    ax2.set_ylabel("Conversion rate at attempt (%)")
    ax2.set_title("Marginal Conversion by Attempt", loc="left", fontsize=11, pad=8)
    ax2.grid(axis="x", visible=False)
    ax2.set_ylim(0, max(marginal) * 1.2)

    return finalize_and_save(
        fig,
        out_path,
        "Diminishing Returns from Repeat Telemarketing Attempts",
        "Conversion decays steeply after 3 calls; capping repeat outreach saves substantial dialing effort with minimal lost volume.",
    )
