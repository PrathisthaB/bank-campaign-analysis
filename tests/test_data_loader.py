"""Unit tests for data loading, feature engineering, and quality auditing."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from bank_campaign.config import LEAKAGE_COLUMNS
from bank_campaign.data_loader import load_raw_campaign_data
from bank_campaign.data_quality import run_data_quality_audit
from bank_campaign.features import add_engineered_features, get_modeling_columns


def _sample_csv(path: Path) -> None:
    rows = [
        '28;"student";"single";"high.school";"no";"no";"no";"cellular";"mar";"mon";120;1;999;0;"nonexistent";-1.8;93.075;-47.1;1.405;5099.1;"yes"',
        '28;"student";"single";"high.school";"no";"no";"no";"cellular";"mar";"mon";120;1;999;0;"nonexistent";-1.8;93.075;-47.1;1.405;5099.1;"yes"',
        '62;"retired";"married";"unknown";"unknown";"yes";"no";"telephone";"may";"thu";200;12;6;2;"success";1.1;93.994;-36.4;4.857;5191.0;"no"',
        '40;"blue-collar";"married";"basic.9y";"no";"yes";"yes";"telephone";"jul";"fri";95;4;999;0;"nonexistent";1.4;93.918;-42.7;4.962;5228.1;"no"',
    ]
    header = (
        '"age";"job";"marital";"education";"default";"housing";"loan";"contact";'
        '"month";"day_of_week";"duration";"campaign";"pdays";"previous";"poutcome";'
        '"emp.var.rate";"cons.price.idx";"cons.conf.idx";"euribor3m";"nr.employed";"y"'
    )
    path.write_text("\n".join([header, *rows]), encoding="utf-8")


class TestDataPipeline(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.csv_path = Path(self.tmp.name) / "sample.csv"
        _sample_csv(self.csv_path)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_loader_deduplicates_exact_rows(self) -> None:
        df, summary = load_raw_campaign_data(self.csv_path)
        self.assertEqual(summary.raw_rows, 4)
        self.assertEqual(summary.duplicates_removed, 1)
        self.assertEqual(summary.clean_rows, 3)
        self.assertEqual(len(df), 3)

    def test_feature_engineering_creates_expected_columns(self) -> None:
        raw, _ = load_raw_campaign_data(self.csv_path)
        df = add_engineered_features(raw)
        self.assertEqual(df["won"].tolist(), [1, 0, 0])
        self.assertIn("macro_regime", df.columns)
        self.assertEqual(df["was_previously_contacted"].tolist(), [0, 1, 0])
        self.assertEqual(df["campaign_capped"].max(), 10)
        self.assertEqual(df["age_group"].tolist(), ["Under 30", "60+", "30-44"])

    def test_modeling_columns_exclude_leakage(self) -> None:
        raw, _ = load_raw_campaign_data(self.csv_path)
        df = add_engineered_features(raw)
        num_cols, cat_cols = get_modeling_columns(df)
        all_cols = set(num_cols + cat_cols)
        for leak in LEAKAGE_COLUMNS:
            self.assertNotIn(leak, all_cols)
        self.assertNotIn("y", all_cols)
        self.assertNotIn("won", all_cols)

    def test_data_quality_audit_flags_unknowns_and_sentinels(self) -> None:
        raw, summary = load_raw_campaign_data(self.csv_path)
        df = add_engineered_features(raw)
        audit = run_data_quality_audit(df, summary)
        self.assertEqual(audit["duplicates_removed"], 1)
        self.assertEqual(audit["pdays_sentinel_count"], 2)
        self.assertEqual(audit["campaign_over_10_count"], 1)
        unknown_cols = {row["column"] for row in audit["unknown_categories"]}
        self.assertIn("education", unknown_cols)
        self.assertIn("default", unknown_cols)
        self.assertIn("duration", audit["leakage_columns_excluded"])

    def test_missing_file_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            load_raw_campaign_data(Path(self.tmp.name) / "nope.csv")


if __name__ == "__main__":
    unittest.main()
