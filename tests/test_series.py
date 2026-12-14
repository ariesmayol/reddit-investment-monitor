import unittest
from datetime import date
from insights.series import candles


class Bars(unittest.TestCase):
    def test_rejects_incomplete_bad_or_future_candles(self):
        dates = [date(2026, 1, i) for i in range(1, 6)]
        source = dict(
            open=[2] * 5, close=[2, None, 5, float("nan"), 2], high=[3] * 5, low=[1] * 5
        )
        result = candles(dates, source, dates[-1])
        self.assertEqual([row["time"] for row in result], ["2026-01-01"])
        self.assertEqual(result[0]["volume"], 0)
