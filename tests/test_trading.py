import unittest
from datetime import date

from insights.quotes import contract, implied, put_value
from insights.trading import assignment, attention, quality, tables


class Trading(unittest.TestCase):
    def test_implied(self):
        price = put_value(100, 95, 30 / 365, 0.35)
        self.assertAlmostEqual(implied(100, 95, 30, price), 0.35)
        self.assertIsNone(implied(100, 95, 30, 100))

    def test_select(self):
        dates = (date(2026, 12, 14), date(2026, 12, 11))
        rows = [
            dict(expirygroup="January 15, 2027"),
            dict(strike=95, p_Bid=0, p_Ask=1),
            dict(strike=94, p_Bid=1, p_Ask=3),
        ]
        self.assertFalse(contract(rows, 100, *dates))
        rows.append(dict(strike=93, p_Bid=2, p_Ask=2.1))
        self.assertEqual(contract(rows, 100, *dates)["strike"], 93)

    def test_stress(self):
        self.assertEqual(
            assignment(dict(price=100, strike=95, mid=3), 2), (19000, 18400, -2400)
        )

    def test_duplicate(self):
        rows = [
            dict(id=i, sub=s, story="same", tickers=["GOOG"])
            for i, s in enumerate(["ValueInvesting", "stocks"])
        ]
        self.assertEqual(attention(rows, "GOOG"), (2, 1, 0, 1, 0))

    def test_empty(self):
        self.assertEqual(quality({}), "Incomplete")
        self.assertEqual(len(tables([], [], [])), 5)
        self.assertEqual(quality(dict(pe=51, debt=0, margin=9, pfcf=24)), "3/4")

    def test_cache(self):
        from insights.quotes import apply_fundamentals

        cache = {}
        q = {"ticker": "NVDA"}
        apply_fundamentals(
            [q],
            cache,
            date(2026, 12, 1),
            lambda t: dict(margin=50, pe=10, debt=0.2, pfcf=21),
        )
        next_q = {"ticker": "NVDA"}
        apply_fundamentals([next_q], cache, date(2026, 12, 8), lambda t: {})
        self.assertTrue(next_q["cached"])
        stale = {"ticker": "NVDA"}
        apply_fundamentals([stale], cache, date(2026, 12, 9), lambda t: {})
        self.assertNotIn("pe", stale)
