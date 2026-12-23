"""Export compact ROC, Precision-Recall, and calibration curves for charts and UI."""
from __future__ import annotations

from typing import Any
import numpy as np
from sklearn.calibration import calibration_curve
from sklearn.metrics import precision_recall_curve, roc_curve


def _downsample_xy(x: np.ndarray, y: np.ndarray, max_points: int = 80) -> list[dict[str, float]]:
    if len(x) <= max_points:
        idx = np.arange(len(x))
    else:
        idx = np.unique(np.linspace(0, len(x) - 1, max_points).round().astype(int))
    return [{"x": round(float(x[i]), 4), "y": round(float(y[i]), 4)} for i in idx]


def build_curve_payloads(
    y_test: np.ndarray,
    test_probs: dict[str, np.ndarray],
    champion_name: str,
) -> dict[str, Any]:
    """Compute ROC, PR, and champion calibration curve points."""
    roc_curves: dict[str, list[dict[str, float]]] = {}
    pr_curves: dict[str, list[dict[str, float]]] = {}

    for name, probs in test_probs.items():
        fpr, tpr, _ = roc_curve(y_test, probs)
        roc_curves[name] = _downsample_xy(fpr, tpr, max_points=70)

        precision, recall, _ = precision_recall_curve(y_test, probs)
        pr_curves[name] = _downsample_xy(recall[::-1], precision[::-1], max_points=70)

    champ_probs = test_probs[champion_name]
    prob_true, prob_pred = calibration_curve(y_test, champ_probs, n_bins=8, strategy="quantile")
    calibration = [
        {"predicted": round(float(p), 4), "observed": round(float(t), 4)}
        for p, t in zip(prob_pred, prob_true)
    ]

    return {
        "roc": roc_curves,
        "pr": pr_curves,
        "calibration": calibration,
        "baseline_positive_rate": round(float(np.mean(y_test)), 4),
    }
