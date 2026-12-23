"""Leakage-free scikit-learn preprocessing and model factory."""
from __future__ import annotations

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .config import LEAKAGE_COLUMNS, RANDOM_STATE


def assert_no_leakage(columns: list[str]) -> None:
    """Raise ValueError if any post-call leakage column enters the modeling matrix."""
    found = [col for col in LEAKAGE_COLUMNS if col in columns]
    if found:
        raise ValueError(f"Leakage column(s) detected in feature set: {found}")


def build_preprocessor(numeric_cols: list[str], categorical_cols: list[str]) -> ColumnTransformer:
    """Create column transformer with scaling for numeric and one-hot encoding for categoricals."""
    assert_no_leakage(numeric_cols + categorical_cols)

    num_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    cat_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", num_pipe, numeric_cols),
            ("cat", cat_pipe, categorical_cols),
        ],
        remainder="drop",
    )


def build_model_candidates(random_state: int = RANDOM_STATE) -> dict[str, object]:
    """Return diverse, reproducible binary classifiers for propensity benchmarking."""
    return {
        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            C=0.5,
            random_state=random_state,
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=160,
            max_depth=10,
            min_samples_leaf=20,
            class_weight="balanced_subsample",
            n_jobs=-1,
            random_state=random_state,
        ),
        "HistGradientBoosting": HistGradientBoostingClassifier(
            max_iter=160,
            max_depth=5,
            learning_rate=0.05,
            min_samples_leaf=40,
            random_state=random_state,
        ),
    }
