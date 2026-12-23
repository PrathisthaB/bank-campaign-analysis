"""Annotated cross-tab heatmap chart for segment interactions."""
from __future__ import annotations

from pathlib import Path
from typing import Any
import matplotlib.pyplot as plt
import numpy as np

from .charts_theme import apply_editorial_theme, finalize_and_save
from .config import PALETTE


def render_segment_heatmap(crosstab: dict[str, Any], out_path: Path) -> Path:
    """Render an annotated teal heatmap of conversion rates for a cross-tab matrix."""
    apply_editorial_theme()
    rows = crosstab["row_labels"]
    cols = crosstab["col_labels"]
    data = np.full((len(rows), len(cols)), np.nan)
    counts = np.zeros((len(rows), len(cols)), dtype=int)

    for i, row_cells in enumerate(crosstab["cells"]):
        for j, cell in enumerate(row_cells):
            if cell is not None:
                data[i, j] = cell["rate_pct"]
                counts[i, j] = cell["count"]

    fig, ax = plt.subplots(figsize=(9.8, max(5.6, len(rows) * 0.48 + 2.0)))
    fig.subplots_adjust(left=0.18, right=0.92, top=0.83, bottom=0.11)

    cmap = plt.cm.YlGnBu.copy()
    cmap.set_bad("#f1f5f9")
    im = ax.imshow(data, cmap=cmap, aspect="auto", vmin=0, vmax=np.nanpercentile(data, 98))
    cbar = fig.colorbar(im, ax=ax, shrink=0.85, pad=0.02)
    cbar.set_label("Conversion rate (%)", fontsize=9, color=PALETTE["slate_700"])

    ax.set_xticks(np.arange(len(cols)))
    ax.set_xticklabels(cols, fontsize=9.5, fontweight="bold")
    ax.set_yticks(np.arange(len(rows)))
    ax.set_yticklabels(rows, fontsize=9)
    ax.grid(False)
    for spine in ax.spines.values():
        spine.set_visible(False)

    threshold = float(np.nanmedian(data)) * 1.45
    for i in range(len(rows)):
        for j in range(len(cols)):
            if np.isnan(data[i, j]):
                ax.text(j, i, "—", ha="center", va="center", color="#94a3b8", fontsize=8)
            else:
                txt_color = "#ffffff" if data[i, j] > threshold else PALETTE["slate_900"]
                ax.text(
                    j,
                    i,
                    f"{data[i, j]:.1f}%\n(n={counts[i, j]:,})",
                    ha="center",
                    va="center",
                    color=txt_color,
                    fontsize=7.3,
                    fontweight="bold" if data[i, j] > threshold else "normal",
                )

    return finalize_and_save(
        fig,
        out_path,
        f"Segment Interaction Heatmap: {crosstab['title']}",
        crosstab.get("insight") or "Conversion rate and contact volume across intersecting client dimensions.",
    )
