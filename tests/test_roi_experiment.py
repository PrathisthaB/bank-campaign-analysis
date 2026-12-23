"""Unit tests for ROI optimizer, call-cap analyzer, and A/B power calculator."""
from __future__ import annotations

import unittest
import pandas as pd

from bank_campaign.call_cap import analyze_call_caps
from bank_campaign.experiment import build_experiment_scenarios, sample_size_two_proportions
from bank_campaign.roi import simulate_budget_curve


class TestRoiAndExperiment(unittest.TestCase):
    def test_simulate_budget_curve_finds_optimal_decile(self) -> None:
        deciles = [
            {"decile": 1, "cum_contacts": 100, "cum_contact_pct": 50.0, "cum_subscriptions": 40, "cum_capture_pct": 80.0},
            {"decile": 2, "cum_contacts": 200, "cum_contact_pct": 100.0, "cum_subscriptions": 50, "cum_capture_pct": 100.0},
        ]
        res = simulate_budget_curve(deciles, total_contacts=1000, cost_per_call=10.0, revenue_per_subscription=50.0)
        # Decile 1: 500 calls ($5000), 200 subs ($10000) -> +$5000
        # Decile 2: 1000 calls ($10000), 250 subs ($12500) -> +$2500
        self.assertEqual(res["optimal"]["decile"], 1)
        self.assertEqual(res["incremental_profit_vs_all"], 2500.0)
        self.assertEqual(res["calls_saved_pct"], 50.0)

    def test_analyze_call_caps_reduces_total_calls(self) -> None:
        df = pd.DataFrame({"campaign": [1, 1, 2, 5, 10], "won": [1, 0, 1, 0, 0]})
        rows = analyze_call_caps(df, max_cap=5)
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[0]["cap"], 1)
        self.assertGreater(rows[0]["calls_saved"], rows[-1]["calls_saved"])
        self.assertEqual(rows[1]["subs_retained_pct"], 100.0)

    def test_sample_size_power_decreases_with_larger_mde(self) -> None:
        small = sample_size_two_proportions(0.11, mde_pp=1.5)
        large = sample_size_two_proportions(0.11, mde_pp=4.0)
        self.assertGreater(small["n_per_arm"], large["n_per_arm"])
        scenarios = build_experiment_scenarios(0.11)
        self.assertEqual(len(scenarios), 3)

    def test_zero_mde_raises(self) -> None:
        with self.assertRaises(ValueError):
            sample_size_two_proportions(0.11, mde_pp=0.0)


if __name__ == "__main__":
    unittest.main()
