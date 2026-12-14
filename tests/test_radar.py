import unittest

from insights.radar import classify, radar_tables, ranked


class Radar(unittest.TestCase):
    def test_filter(self):
        rows = [
            dict(
                id=i,
                story=i,
                sub=str(i % 2),
                tickers=["NVDA", "GOOG", "GOOGL", "VOO", "VTI", "QQQ"],
                headline=["NVDA"],
            )
            for i in range(3)
        ]
        self.assertFalse(ranked(rows[:2] + rows[:1], set()))
        self.assertFalse(ranked([dict(p, sub="one") for p in rows], set()))
        ranking = ranked(rows, {"VOO", "VTI", "QQQ"})
        self.assertEqual(ranking[0], ("NVDA", 7, 3, 2, 3))
        self.assertEqual(len(ranking), 4)

    def test_forecast(self):
        for text in ["AI bubble will burst in 2027", "The AI bubble pops next year"]:
            self.assertIn("2027 burst cue", classify(text, "", 2026)[1])
        for text in [
            "Will the AI bubble burst next year?",
            "The AI bubble will not burst next year",
            "If the AI bubble pops in 2027",
            "AI bubble. Housing will crash in 2027.",
            "AI stocks will crash in 2027",
        ]:
            self.assertNotIn("2027 burst cue", classify(text, "", 2026)[1])
        self.assertIn("AI spending", classify("Capex and AI", "", 2026)[0])

    def test_missing(self):
        self.assertEqual(len(radar_tables([], [], {}, set(), 2026)[2][-1]), 5)
