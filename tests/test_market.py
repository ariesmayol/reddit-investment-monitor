import unittest
from unittest.mock import patch

from insights.digest import summarize
from insights.market import symbols


class Monitor(unittest.TestCase):
    @patch("insights.market.SYMS", {"VOO", "NVDA", "IPO", "HYSA", "MU"})
    def test_jargon(self):
        self.assertEqual(
            symbols("HYSA IPO VOO NVDA NVDA https://example.com/MU"), {"VOO", "NVDA"}
        )

    def test_periods(self):
        rows = [
            dict(sub="stocks", tickers=["NVDA", "NVDA"], age=d, wheel=True)
            for d in [1, 7, 14]
        ]
        recent, prior, sections, _ = summarize(rows, {"stocks": True})
        self.assertEqual(sections[0][1], [("NVDA", 1, 1, 1, 1)])
