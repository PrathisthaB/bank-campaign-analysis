"""Safe CSV ingestion, schema validation, and duplicate removal."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import pandas as pd

REQUIRED_COLUMNS: tuple[str, ...] = (
    "age",
    "job",
    "marital",
    "education",
    "default",
    "housing",
    "loan",
    "contact",
    "month",
    "day_of_week",
    "campaign",
    "pdays",
    "previous",
    "poutcome",
    "emp.var.rate",
    "cons.price.idx",
    "cons.conf.idx",
    "euribor3m",
    "nr.employed",
    "y",
)


@dataclass(frozen=True)
class LoadSummary:
    """Metadata captured during dataset ingestion."""

    raw_rows: int
    raw_columns: int
    duplicates_removed: int
    clean_rows: int


def load_raw_campaign_data(csv_path: Path | str) -> tuple[pd.DataFrame, LoadSummary]:
    """Load the semicolon-delimited bank campaign CSV, validate schema, and deduplicate."""
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Campaign dataset not found: {path}")

    df = pd.read_csv(path, sep=";")
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    raw_rows, raw_cols = df.shape
    deduped = df.drop_duplicates().reset_index(drop=True)
    duplicates_removed = raw_rows - len(deduped)

    valid_targets = {"yes", "no"}
    observed_targets = set(deduped["y"].dropna().unique())
    if not observed_targets.issubset(valid_targets):
        raise ValueError(f"Unexpected target values in 'y': {observed_targets}")

    summary = LoadSummary(
        raw_rows=raw_rows,
        raw_columns=raw_cols,
        duplicates_removed=duplicates_removed,
        clean_rows=len(deduped),
    )
    return deduped, summary
