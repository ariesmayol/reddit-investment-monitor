from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from insights.__main__ import main
from insights.digest import render
from insights.market import scan


class PrivateRun(TestCase):
    def test_public_guard(self):
        with (
            patch.dict(
                "os.environ", {"GITHUB_ACTIONS": "true", "PRIVATE_RUN": "false"}
            ),
            patch("sys.argv", ["insights", "live"]),
            patch("sys.stderr"),
        ):
            with self.assertRaises(SystemExit):
                main()

    def test_live_adapter_without_network(self):
        post = SimpleNamespace(
            id="privateid",
            title="NVDA AI bubble",
            selftext="PRIVATE BODY",
            score=1,
            num_comments=0,
            created_utc=100,
            stickied=False,
        )
        api = SimpleNamespace(
            subreddit=lambda name: SimpleNamespace(new=lambda limit: [post])
        )
        rows, complete = scan(api, "stocks", 110)
        self.assertFalse(complete)
        self.assertNotIn(post.selftext, str(rows))
        with TemporaryDirectory() as d:
            render(
                ("2030-01-01", {"stocks": False}, rows, [], {}, set()), Path(d), False
            )
            names = {f.name for f in Path(d).iterdir()}
            self.assertTrue({"index.html", "zh.html", "ja.html", "report.md", "tickers.csv"} <= names)
            for f in Path(d).iterdir():
                self.assertNotIn(post.id, f.read_text())
                self.assertNotIn(post.selftext, f.read_text())
