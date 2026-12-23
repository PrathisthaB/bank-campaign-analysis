"""Unit tests for Wilson CIs, hypothesis tests, and odds ratios."""
from __future__ import annotations

import unittest
import pandas as pd

from bank_campaign.odds import odds_ratio_ci, segment_odds_ratios
from bank_campaign.stats_intervals import compute_lift, wilson_ci
from bank_campaign.stats_tests import chi_square_association, two_proportion_z_test


class TestStatsModules(unittest.TestCase):
    def test_wilson_ci_bounds(self) -> None:
        lo, hi = wilson_ci(113, 1000)
        self.assertLess(lo, 0.113)
        self.assertGreater(hi, 0.113)
        self.assertGreaterEqual(lo, 0.0)
        self.assertLessEqual(hi, 1.0)
        self.assertEqual(wilson_ci(0, 0), (0.0, 0.0))

    def test_compute_lift(self) -> None:
        self.assertAlmostEqual(compute_lift(0.22, 0.11), 2.0, places=4)
        self.assertEqual(compute_lift(0.22, 0.0), 0.0)

    def test_two_proportion_z_test_detects_clear_difference(self) -> None:
        res = two_proportion_z_test(650, 1000, 100, 1000)
        self.assertGreater(res["diff_pp"], 50.0)
        self.assertLess(res["p_value"], 1e-10)

    def test_two_proportion_z_test_equal_rates(self) -> None:
        res = two_proportion_z_test(50, 500, 50, 500)
        self.assertAlmostEqual(res["z_stat"], 0.0, places=6)
        self.assertAlmostEqual(res["p_value"], 1.0, places=6)

    def test_chi_square_association_strength(self) -> None:
        s = pd.Series(["a"] * 100 + ["b"] * 100)
        y = pd.Series([1] * 80 + [0] * 20 + [1] * 10 + [0] * 90)
        res = chi_square_association(s, y)
        self.assertGreater(res["cramers_v"], 0.5)
        self.assertEqual(res["strength"], "strong")
        self.assertLess(res["p_value"], 1e-10)

    def test_odds_ratio_and_haldane_correction(self) -> None:
        res = odds_ratio_ci(20, 80, 10, 90)
        self.assertGreater(res["odds_ratio"], 2.0)
        self.assertLess(res["ci_low"], res["odds_ratio"])
        self.assertGreater(res["ci_high"], res["odds_ratio"])

        zero_res = odds_ratio_ci(0, 10, 5, 5)
        self.assertGreater(zero_res["odds_ratio"], 0.0)

        rows = segment_odds_ratios(
            [
                {"label": "A", "count": 100, "subscriptions": 30},
                {"label": "B", "count": 200, "subscriptions": 20},
            ]
        )
        self.assertEqual(rows[1]["odds_ratio"], 1.0)
        self.assertGreater(rows[0]["odds_ratio"], 3.0)


if __name__ == "__main__":
    unittest.main()
