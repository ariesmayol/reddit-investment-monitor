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
