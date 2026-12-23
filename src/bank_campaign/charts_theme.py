"""Shared publication-grade matplotlib editorial styling."""
from __future__ import annotations

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .config import DATA_CREDIT, PALETTE


def apply_editorial_theme() -> None:
    """Apply clean, high-contrast executive chart styling."""
    plt.rcParams.update(
        {
            "figure.facecolor": PALETTE["surface"],
            "axes.facecolor": PALETTE["surface"],
            "axes.edgecolor": PALETTE["slate_200"],
            "axes.linewidth": 0.9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.color": PALETTE["slate_200"],
            "grid.linestyle": "--",
            "grid.linewidth": 0.6,
            "grid.alpha": 0.8,
            "axes.axisbelow": True,
            "font.family": "sans-serif",
            "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.titlecolor": PALETTE["slate_900"],
            "axes.labelsize": 10,
            "axes.labelcolor": PALETTE["slate_700"],
            "xtick.color": PALETTE["slate_500"],
            "ytick.color": PALETTE["slate_700"],
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "legend.frameon": False,
            "legend.fontsize": 9,
            "figure.dpi": 160,
        }
    )


def finalize_and_save(
    fig: plt.Figure,
    out_path: Path,
    title: str,
    subtitle: str,
    source_note: str = DATA_CREDIT,
) -> Path:
    """Stamp executive title, subtitle, and source footer, then save PNG."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.text(0.04, 0.965, title, fontsize=14, fontweight="bold", color=PALETTE["slate_900"], va="top", parse_math=False)
    fig.text(0.04, 0.922, subtitle, fontsize=9.8, color=PALETTE["slate_500"], va="top", parse_math=False)
    fig.text(0.04, 0.015, f"Source: {source_note} | Associations do not imply causation.", fontsize=7.6, color=PALETTE["slate_500"], parse_math=False)
    fig.savefig(out_path, dpi=180, facecolor=PALETTE["surface"])
    plt.close(fig)
    return out_path
