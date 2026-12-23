"""Unit tests for dashboard JSON export and HTML escaping safety."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from bank_campaign.dashboard_data import write_analytics_json
from bank_campaign.dashboard_html import build_dashboard_html


class TestDashboardBuilders(unittest.TestCase):
    def test_write_json_and_build_escaped_html(self) -> None:
        payload = {
            "meta": {
                "title": "Test <Campaign> & Analysis",
                "clean_rows": 1000,
                "subscriptions": 120,
                "baseline_rate_pct": 12.0,
            },
            "note": "</script><script>alert(1)</script>",
        }
        with tempfile.TemporaryDirectory() as tmp:
            json_path = Path(tmp) / "data" / "analytics.json"
            html_path = Path(tmp) / "index.html"
            write_analytics_json(payload, json_path)
            loaded = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(loaded["meta"]["clean_rows"], 1000)

            build_dashboard_html(loaded, html_path)
            content = html_path.read_text(encoding="utf-8")
            self.assertIn("Test &lt;Campaign&gt; &amp; Analysis", content)
            self.assertNotIn("</script><script>alert(1)", content)
            self.assertIn("<\\/script>", content)
            self.assertIn('id="tab-confounding"', content)
            self.assertIn('id="tab-roi"', content)


if __name__ == "__main__":
    unittest.main()
