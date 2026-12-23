"""Unit tests for leakage prevention, model benchmarking, curves, and deciles."""
from __future__ import annotations

import unittest
import numpy as np
import pandas as pd

from bank_campaign.deciles import build_decile_table
from bank_campaign.features import add_engineered_features
from bank_campaign.model_benchmark import run_model_benchmark
from bank_campaign.model_curves import build_curve_payloads
from bank_campaign.model_explain import extract_logistic_coefficients
from bank_campaign.model_pipeline import assert_no_leakage


def _synthetic_campaign_df(n: int = 360) -> pd.DataFrame:
    rng = np.random.default_rng(7)
    poutcome = rng.choice(["success", "failure", "nonexistent"], size=n, p=[0.2, 0.25, 0.55])
    contact = rng.choice(["cellular", "telephone"], size=n, p=[0.6, 0.4])
    euribor = rng.uniform(0.8, 4.9, size=n)
    logit = -1.6 + 2.2 * (poutcome == "success") + 0.6 * (contact == "cellular") - 0.5 * euribor
    prob = 1.0 / (1.0 + np.exp(-logit))
    y = np.where(rng.uniform(size=n) < prob, "yes", "no")

    raw = pd.DataFrame(
        {
            "age": rng.integers(20, 72, size=n),
            "job": rng.choice(["student", "retired", "admin.", "blue-collar"], size=n),
            "marital": rng.choice(["single", "married"], size=n),
            "education": rng.choice(["high.school", "university.degree"], size=n),
            "default": rng.choice(["no", "unknown"], size=n),
            "housing": rng.choice(["yes", "no"], size=n),
            "loan": rng.choice(["yes", "no"], size=n),
            "contact": contact,
            "month": rng.choice(["mar", "may", "sep", "nov"], size=n),
            "day_of_week": rng.choice(["mon", "tue", "wed", "thu", "fri"], size=n),
            "duration": rng.integers(30, 900, size=n),
            "campaign": rng.integers(1, 8, size=n),
            "pdays": np.where(poutcome == "success", rng.integers(1, 15, size=n), 999),
            "previous": np.where(poutcome == "nonexistent", 0, rng.integers(1, 3, size=n)),
            "poutcome": poutcome,
            "emp.var.rate": rng.uniform(-3.0, 1.4, size=n),
            "cons.price.idx": rng.uniform(92.0, 94.5, size=n),
            "cons.conf.idx": rng.uniform(-50.0, -30.0, size=n),
            "euribor3m": euribor,
            "nr.employed": rng.uniform(4960.0, 5228.0, size=n),
            "y": y,
        }
    )
    return add_engineered_features(raw)


class TestModeling(unittest.TestCase):
    def test_assert_no_leakage_blocks_duration(self) -> None:
        with self.assertRaises(ValueError):
            assert_no_leakage(["age", "job", "duration"])

    def test_benchmark_curves_explain_and_deciles(self) -> None:
        df = _synthetic_campaign_df()
        bench = run_model_benchmark(df, cv_folds=2, test_size=0.3, random_state=42)
        self.assertNotIn("duration", bench["numeric_features"])
        self.assertEqual(len(bench["metrics"]), 3)
        self.assertGreater(bench["metrics"][0]["test_roc_auc"], 0.65)

        art = bench["artifacts"]
        curves = build_curve_payloads(art["y_test"], art["test_probs"], bench["champion_name"])
        self.assertIn(bench["champion_name"], curves["roc"])
        self.assertGreater(len(curves["calibration"]), 2)

        coefs = extract_logistic_coefficients(art["fitted_pipelines"]["Logistic Regression"], top_k=5)
        self.assertGreater(len(coefs["positive"]), 0)

        deciles = build_decile_table(art["y_test"], art["test_probs"][bench["champion_name"]], n_deciles=10)
        self.assertEqual(len(deciles), 10)
        self.assertEqual(deciles[-1]["cum_capture_pct"], 100.0)
        self.assertGreaterEqual(deciles[0]["lift"], 1.0)


if __name__ == "__main__":
    unittest.main()
