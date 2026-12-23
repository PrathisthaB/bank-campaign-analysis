"""Multi-model stratified cross-validation benchmark and holdout evaluation."""
from __future__ import annotations

from typing import Any
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline

from .config import RANDOM_STATE
from .features import get_modeling_columns
from .model_pipeline import build_model_candidates, build_preprocessor


def _top_k_lift(y_true: np.ndarray, y_prob: np.ndarray, fraction: float) -> float:
    base = float(np.mean(y_true))
    if base <= 0:
        return 0.0
    k = max(1, int(len(y_true) * fraction))
    idx = np.argsort(-y_prob)[:k]
    return float(np.mean(y_true[idx]) / base)


def run_model_benchmark(
    df: pd.DataFrame,
    cv_folds: int = 3,
    test_size: float = 0.25,
    random_state: int = RANDOM_STATE,
) -> dict[str, Any]:
    """Train, cross-validate, and evaluate propensity models without call duration."""
    numeric_cols, categorical_cols = get_modeling_columns(df)
    all_cols = numeric_cols + categorical_cols
    X = df[all_cols].copy()
    y = df["won"].to_numpy(dtype=int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, stratify=y, random_state=random_state
    )

    candidates = build_model_candidates(random_state=random_state)
    cv = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=random_state)

    results: list[dict[str, Any]] = []
    fitted_pipelines: dict[str, Pipeline] = {}
    test_probs: dict[str, np.ndarray] = {}

    for name, estimator in candidates.items():
        pipe = Pipeline(
            steps=[
                ("prep", build_preprocessor(numeric_cols, categorical_cols)),
                ("model", estimator),
            ]
        )
        cv_scores = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="roc_auc", n_jobs=1)
        pipe.fit(X_train, y_train)
        probs = pipe.predict_proba(X_test)[:, 1]

        fitted_pipelines[name] = pipe
        test_probs[name] = probs

        results.append(
            {
                "name": name,
                "cv_roc_auc_mean": round(float(np.mean(cv_scores)), 4),
                "cv_roc_auc_std": round(float(np.std(cv_scores)), 4),
                "test_roc_auc": round(float(roc_auc_score(y_test, probs)), 4),
                "test_pr_auc": round(float(average_precision_score(y_test, probs)), 4),
                "brier_score": round(float(brier_score_loss(y_test, probs)), 4),
                "lift_top_10": round(_top_k_lift(y_test, probs, 0.10), 2),
                "lift_top_20": round(_top_k_lift(y_test, probs, 0.20), 2),
            }
        )

    # Prefer highest test ROC-AUC
    results.sort(key=lambda r: r["test_roc_auc"], reverse=True)
    champion_name = results[0]["name"]

    return {
        "champion_name": champion_name,
        "feature_count": len(all_cols),
        "numeric_features": numeric_cols,
        "categorical_features": categorical_cols,
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "cv_folds": cv_folds,
        "metrics": results,
        "artifacts": {
            "X_test": X_test,
            "y_test": y_test,
            "test_probs": test_probs,
            "fitted_pipelines": fitted_pipelines,
        },
    }
