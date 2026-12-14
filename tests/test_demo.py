from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from bs4 import BeautifulSoup

from insights.demo import fixture
from insights.digest import render


class OfflineDemo(TestCase):
    @patch("socket.socket.connect", side_effect=AssertionError("network access"))
    def test_offline(self, _):
        with TemporaryDirectory() as d:
            folder = Path(d)
            render(fixture(), folder, True)
            html = (folder / "index.html").read_text()
            self.assertIn("Synthetic demo", html)
            self.assertNotIn("reddit.com/comments", html)
            soup = BeautifulSoup(html, "html.parser")
            self.assertEqual(len(soup.select("#lots tr")), 6)
            self.assertEqual(len(soup.select("#p8 tbody tr")), 4)
            self.assertEqual(len(soup.select("#p1 tbody tr")), 6)
            self.assertIn("ZETAQ", (folder / "tickers.csv").read_text())

    @patch("socket.socket.connect", side_effect=AssertionError("network access"))
    def test_public_market_page(self, _):
        from insights.digest import public_page

        html = public_page()
        soup = BeautifulSoup(html, "html.parser")
        self.assertEqual(
            [b["data-symbol"] for b in soup.select(".company")],
            ["NASDAQ:NVDA", "NASDAQ:TSLA", "NASDAQ:AMD", "NASDAQ:MSFT",
             "AMEX:SPY", "NASDAQ:QQQ"],
        )
        self.assertIn("All Reddit activity is simulated", soup.get_text())
        self.assertIn("May be delayed", soup.get_text())
        self.assertIn("embed-widget-advanced-chart.js", html)
        self.assertIsNotNone(soup.select_one('a[href="sandbox.html"]'))
        self.assertIsNotNone(soup.select_one('a[href="zh.html"]'))
        self.assertIsNotNone(soup.select_one('a[href="ja.html"]'))
        self.assertEqual(len(soup.select("main > article tbody tr")), 6)
        cards = soup.select(".discover article")
        self.assertEqual(len(cards), 4)
        self.assertTrue(all(c.select("tbody tr td:nth-child(2)") for c in cards))
        self.assertFalse(soup.select(".discover a"))
        for private_or_fictional in ("ZETAQ", "2030", "reddit.com/", "yahoo.com", '"bars":', '"strike":'):
            self.assertNotIn(private_or_fictional, html)

    def test_chinese_pages(self):
        from insights.digest import public_page

        page = BeautifulSoup(public_page(zh=True), "html.parser")
        self.assertEqual(page.html["lang"], "zh-CN")
        self.assertEqual(page.select_one("#language")["href"], "index.html")
        self.assertIn("模拟数据", page.get_text())
        self.assertEqual(len(page.select(".discover article")), 4)
        self.assertIn("异常热度", page.get_text())
        self.assertIn("AI 泡沫", page.get_text())
        self.assertIsNotNone(page.select_one('a[href="sandbox-zh.html"]'))
        self.assertIsNotNone(page.select_one('a[href="ja.html"]'))
        self.assertNotIn("reddit.com/comments", str(page))
        with TemporaryDirectory() as d:
            folder = Path(d)
            render(fixture(), folder, True)
            sandbox = BeautifulSoup((folder / "sandbox-zh.html").read_text(), "html.parser")
            self.assertEqual(sandbox.select_one("#language")["href"], "sandbox.html")
            self.assertIsNotNone(sandbox.select_one('a[href="sandbox-ja.html"]'))
            self.assertEqual(len(sandbox.select("#lots tr")), 6)
            self.assertIn("压力测试计算器", sandbox.get_text())
            self.assertIn("盈亏平衡价", sandbox.get_text())
            self.assertIn("折线", sandbox.get_text())

    def test_japanese_pages(self):
        from insights.digest import public_page

        page = BeautifulSoup(public_page(ja=True), "html.parser")
        self.assertEqual(page.html["lang"], "ja")
        self.assertEqual(page.select_one("#language")["href"], "index.html")
        self.assertIsNotNone(page.select_one('a[href="zh.html"]'))
        self.assertIn("模擬データ", page.get_text())
        self.assertEqual(len(page.select(".discover article")), 4)
        self.assertIn("注目度が急上昇した銘柄", page.get_text())
        self.assertIn("AIバブル", page.get_text())
        self.assertIsNotNone(page.select_one('a[href="sandbox-ja.html"]'))
        self.assertNotIn("reddit.com/comments", str(page))
        with TemporaryDirectory() as d:
            folder = Path(d)
            render(fixture(), folder, True)
            sandbox = BeautifulSoup((folder / "sandbox-ja.html").read_text(), "html.parser")
            self.assertEqual(sandbox.html["lang"], "ja")
            self.assertEqual(sandbox.select_one("#language")["href"], "sandbox.html")
            self.assertIsNotNone(sandbox.select_one('a[href="sandbox-zh.html"]'))
            self.assertEqual(len(sandbox.select("#lots tr")), 6)
            self.assertIn("ストレステスト計算機", sandbox.get_text())
            self.assertIn("損益分岐点", sandbox.get_text())
            self.assertIn("折れ線", sandbox.get_text())
