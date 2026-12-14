import unittest

from insights.discovery import discovery, features, unique


def post(i, sub="stocks", age=1, ticker="AMD", **kwargs):
    return dict(id=str(i), sub=sub, age=age, tickers=[ticker], words=400, replies=8,
                **features("10-K, risks, valuation, power demand"), **kwargs)


class Discovery(unittest.TestCase):
    def test_duplicate_and_crosspost_do_not_inflate_breadth(self):
        rows = [post(2, "a", story="same"), post(1, "b", 3, story="same"),
                post(3, "c", parent="1")]
        self.assertEqual([p["id"] for p in unique(rows)], ["1"])
        self.assertFalse(discovery(rows, [post(4)], {})["cards"][1]["rows"])

    def test_comparable_share_and_order(self):
        old = [post(0, ticker="XYZ"), post(1, "a")]
        rows = [post(2, "b"), post(3, "a", 3), post(4, "c", 2)]
        cards = discovery(rows, old, {"a": True})["cards"]
        self.assertEqual(cards[0]["rows"][0][0], ["AMD", "1 → 3", "+50.00", 3])
        self.assertEqual(cards[1]["rows"][0][0][2], "a → +c → +b")
        self.assertTrue(cards[3]["rows"][0][1].startswith("https://www.reddit.com/comments/"))
        rows += [post(5 + i, ticker="XYZ") for i in range(5)]
        card = discovery(rows, old, {})["cards"][0]
        self.assertNotIn("AMD", [cells[0] for cells, _ in card["rows"]])

    def test_no_baseline_or_weak_evidence(self):
        rows = [post(i) for i in range(5)]
        for p in rows:
            p["evidence"] = ["figures"]
        result = discovery(rows, [], {"stocks": False})
        self.assertTrue(result["warning"])
        self.assertFalse(any(c["rows"] for c in result["cards"]))

    def test_topic_and_shortlist(self):
        rows = [post(i) for i in range(6)]
        cards = discovery(rows, [dict(post(9), emerging=[])], {}, demo=True)["cards"]
        self.assertEqual(cards[2]["rows"][0][0][0], "Power demand")
        self.assertEqual(len(cards[3]["rows"]), 2)
        self.assertFalse(any(url for _, url in cards[3]["rows"]))

    def test_scan_uses_listing_fields_only(self):
        from types import SimpleNamespace
        from unittest.mock import Mock
        from insights.market import scan

        class Listing(SimpleNamespace):
            def __getattr__(self, name):
                raise AssertionError(f"unexpected lazy fetch for {name}")

        api = Mock()
        item = Listing(id="abc", title="NVDA", selftext="valuation and risk",
                       stickied=False, created_utc=1, score=2, num_comments=3)
        api.subreddit.return_value.new.return_value = [item]
        rows, _ = scan(api, "stocks", 2)
        self.assertEqual(rows[0]["parent"], "")
        self.assertEqual(rows[0]["evidence"], ["valuation", "risks"])
