"""Model explainability: permutation importance and logistic directionality."""
from __future__ import annotations

from typing import Any
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.pipeline import Pipeline

from .config import RANDOM_STATE


def compute_permutation_importance(
    pipeline: Pipeline,
    X_test: pd.DataFrame,
    y_test: np.ndarray,
    top_k: int = 12,
    sample_size: int = 4000,
    random_state: int = RANDOM_STATE,
) -> list[dict[str, Any]]:
    """Compute raw-feature permutation importance on a deterministic holdout sample."""
    if len(X_test) > sample_size:
        rng = np.random.default_rng(random_state)
        idx = np.sort(rng.choice(len(X_test), size=sample_size, replace=False))
        X_eval = X_test.iloc[idx]
        y_eval = y_test[idx]
    else:
        X_eval = X_test
        y_eval = y_test

    perm = permutation_importance(
        pipeline,
        X_eval,
        y_eval,
        scoring="roc_auc",
        n_repeats=5,
        random_state=random_state,
        n_jobs=1,
    )

    items = [
        {
            "feature": col,
            "importance": round(float(max(0.0, mean)), 5),
            "std": round(float(std), 5),
        }
        for col, mean, std in zip(X_eval.columns, perm.importances_mean, perm.importances_std)
    ]
    items.sort(key=lambda r: r["importance"], reverse=True)
    return items[:top_k]


def extract_logistic_coefficients(
    logistic_pipeline: Pipeline, top_k: int = 12
) -> dict[str, list[dict[str, Any]]]:
    """Extract strongest positive and negative standardized logistic regression weights."""
    prep = logistic_pipeline.named_steps["prep"]
    clf = logistic_pipeline.named_steps["model"]
    feature_names = prep.get_feature_names_out()
    coefs = clf.coef_[0]

    pairs = [
        {
            "feature": str(name).replace("num__", "").replace("cat__", ""),
            "coef": round(float(w), 4),
            "odds_multiplier": round(float(np.exp(np.clip(w, -5, 5))), 2),
        }
        for name, w in zip(feature_names, coefs)
    ]
    positives = sorted([p for p in pairs if p["coef"] > 0], key=lambda r: r["coef"], reverse=True)[:top_k]
    negatives = sorted([p for p in pairs if p["coef"] < 0], key=lambda r: r["coef"])[:top_k]
    return {"positive": positives, "negative": negatives}
