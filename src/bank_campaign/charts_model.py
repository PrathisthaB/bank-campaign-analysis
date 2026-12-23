"""Model evaluation charts: permutation feature importance and ROC/PR curves."""
from __future__ import annotations

from pathlib import Path
from typing import Any
import matplotlib.pyplot as plt
import numpy as np

from .charts_theme import apply_editorial_theme, finalize_and_save
from .config import PALETTE


def render_feature_importance(
    importance_rows: list[dict[str, Any]], champion_name: str, out_path: Path
) -> Path:
    """Plot top permutation feature importances on the holdout set."""
    apply_editorial_theme()
    rows = importance_rows[::-1]
    labels = [r["feature"] for r in rows]
    vals = np.array([r["importance"] for r in rows])
    errs = np.array([r["std"] for r in rows])

    fig, ax = plt.subplots(figsize=(10.2, 5.8))
    fig.subplots_adjust(left=0.22, right=0.95, top=0.82, bottom=0.13)

    y = np.arange(len(labels))
    colors = [PALETTE["primary"] if i >= len(labels) - 3 else "#64748b" for i in range(len(labels))]
    ax.barh(y, vals, xerr=errs, color=colors, height=0.64, ecolor=PALETTE["slate_900"], capsize=2.5)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.5, fontweight="bold")
    ax.set_xlabel("Mean decrease in holdout ROC-AUC (permutation)")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, max(vals.max() * 1.24, 0.01))

    for idx, v in enumerate(vals):
        ax.text(v + errs[idx] + vals.max() * 0.018, idx, f"{v:.4f}", va="center", fontsize=8.2, color=PALETTE["slate_700"])

    return finalize_and_save(
        fig,
        out_path,
        f"Top Pre-Call Drivers of Subscription ({champion_name})",
        "Permutation importance measured on holdout data with call 'duration' strictly excluded to prevent target leakage.",
    )


def render_roc_pr_curves(
    curves: dict[str, Any], metrics: list[dict[str, Any]], out_path: Path
) -> Path:
    """Plot side-by-side ROC and Precision-Recall curves for all benchmarked models."""
    apply_editorial_theme()
    metric_map = {m["name"]: m for m in metrics}
    model_colors = {
        "HistGradientBoosting": PALETTE["primary"],
        "Random Forest": PALETTE["indigo"],
        "Logistic Regression": PALETTE["amber"],
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 5.3))
    fig.subplots_adjust(left=0.07, right=0.96, top=0.80, bottom=0.15, wspace=0.25)

    for name, pts in curves["roc"].items():
        m = metric_map.get(name, {})
        ax1.plot(
            [p["x"] for p in pts],
            [p["y"] for p in pts],
            linewidth=2.2,
            color=model_colors.get(name, PALETTE["sky"]),
            label=f"{name} (AUC {m.get('test_roc_auc', 0):.3f})",
        )
    ax1.plot([0, 1], [0, 1], linestyle="--", linewidth=1.1, color="#94a3b8", label="Random baseline")
    ax1.set_xlabel("False Positive Rate")
    ax1.set_ylabel("True Positive Rate")
    ax1.set_title("ROC Curve (Holdout Set)", loc="left", fontsize=11, pad=8)
    ax1.legend(loc="lower right", fontsize=8.5)

    base = curves["baseline_positive_rate"]
    for name, pts in curves["pr"].items():
        m = metric_map.get(name, {})
        ax2.plot(
            [p["x"] for p in pts],
            [p["y"] for p in pts],
            linewidth=2.2,
            color=model_colors.get(name, PALETTE["sky"]),
            label=f"{name} (AP {m.get('test_pr_auc', 0):.3f})",
        )
    ax2.axhline(base, linestyle="--", linewidth=1.1, color="#94a3b8", label=f"No-skill ({base:.1%})")
    ax2.set_xlabel("Recall")
    ax2.set_ylabel("Precision")
    ax2.set_title("Precision-Recall Curve (Holdout Set)", loc="left", fontsize=11, pad=8)
    ax2.legend(loc="upper right", fontsize=8.5)

    return finalize_and_save(
        fig,
        out_path,
        "Leakage-Free Propensity Model Benchmark",
        "All models trained without post-call duration; evaluated on a stratified 25% holdout split.",
    )
