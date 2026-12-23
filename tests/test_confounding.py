"""Unit tests for macroeconomic confounding and Mantel-Haenszel calculations."""
from __future__ import annotations

import unittest
import pandas as pd

from bank_campaign.confounding import channel_by_macro_regime, overall_channel_summary
from bank_campaign.macro_trends import channel_by_poutcome, monthly_macro_series
from bank_campaign.mantel_haenszel import mantel_haenszel_channel_or


def _synthetic_confounded_df() -> pd.DataFrame:
    rows = []
    # Low-rate month: mostly cellular, high conversion for BOTH channels
    for _ in range(90):
        rows.append(("cellular", "mar", "Low rate (<1.5%)", "success", 1.1, -1.8, -46.0, 5099.0, 1))
    for _ in range(90):
        rows.append(("cellular", "mar", "Low rate (<1.5%)", "success", 1.1, -1.8, -46.0, 5099.0, 0))
    for _ in range(10):
        rows.append(("telephone", "mar", "Low rate (<1.5%)", "success", 1.1, -1.8, -46.0, 5099.0, 1))
    for _ in range(10):
        rows.append(("telephone", "mar", "Low rate (<1.5%)", "success", 1.1, -1.8, -46.0, 5099.0, 0))
    # Peak-rate month: mostly telephone, low conversion for BOTH channels
    for _ in range(1):
        rows.append(("cellular", "may", "Peak rate (4.8%+)", "nonexistent", 4.9, 1.1, -36.4, 5191.0, 1))
    for _ in range(9):
        rows.append(("cellular", "may", "Peak rate (4.8%+)", "nonexistent", 4.9, 1.1, -36.4, 5191.0, 0))
    for _ in range(9):
        rows.append(("telephone", "may", "Peak rate (4.8%+)", "nonexistent", 4.9, 1.1, -36.4, 5191.0, 1))
    for _ in range(81):
        rows.append(("telephone", "may", "Peak rate (4.8%+)", "nonexistent", 4.9, 1.1, -36.4, 5191.0, 0))
    return pd.DataFrame(
        rows,
        columns=[
            "contact", "month", "macro_regime", "poutcome",
            "euribor3m", "emp.var.rate", "cons.conf.idx", "nr.employed", "won",
        ],
    )


class TestConfounding(unittest.TestCase):
    def setUp(self) -> None:
        self.df = _synthetic_confounded_df()

    def test_mantel_haenszel_exposes_pure_confounding(self) -> None:
        res = mantel_haenszel_channel_or(self.df)
        self.assertGreater(res["crude_or"], 4.0)
        self.assertAlmostEqual(res["adjusted_or"], 1.0, places=2)
        self.assertGreater(res["excess_odds_attenuated_pct"], 99.0)

    def test_channel_by_macro_regime_zero_gap_inside_strata(self) -> None:
        strata = channel_by_macro_regime(self.df)
        self.assertEqual(len(strata), 2)
        for row in strata:
            self.assertAlmostEqual(row["gap_pp"], 0.0, places=2)

    def test_overall_summary_and_monthly_series(self) -> None:
        summary = overall_channel_summary(self.df)
        self.assertGreater(summary["crude_gap_pp"], 30.0)
        monthly = monthly_macro_series(self.df)
        self.assertEqual([m["month"] for m in monthly], ["mar", "may"])
        pout = channel_by_poutcome(self.df)
        self.assertEqual(pout[0]["poutcome"], "success")
        self.assertAlmostEqual(pout[0]["gap_pp"], 0.0, places=2)


if __name__ == "__main__":
    unittest.main()
