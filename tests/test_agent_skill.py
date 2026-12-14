import importlib.util
import io
import json
from contextlib import redirect_stdout
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from insights.demo import fixture
from insights.digest import render

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/reddit-insights"
SCRIPT = SKILL / "scripts/report.py"
spec = importlib.util.spec_from_file_location("snapshot_reader", SCRIPT)
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


class AgentSkill(TestCase):
    def test_portable_demo(self):
        self.assertEqual((SKILL / "references/demo.md").read_bytes(), (ROOT / "docs/demo.md").read_bytes())
        with TemporaryDirectory() as cwd:
            data = json.loads(subprocess.check_output(
                [sys.executable, "-I", "-S", str(SCRIPT), "--demo", "--topic", "AI 泡沫"], cwd=cwd))
        self.assertTrue(data["simulated"])
        self.assertIn("AI bubble", data["tables"]["Macro themes"][1])
        self.assertNotIn("shortlist_links", data)

    def test_distinguish_project_readme(self):
        with self.assertRaises(SystemExit):
            reader.extract((ROOT / "README.md").read_text(), "", "", 3)

    def test_live_artifact_from_synthetic_inputs(self):
        _, scope, rows, quotes, indices, funds = fixture()
        for i, row in enumerate(rows):
            row["id"] = f"mock{i}"
        with TemporaryDirectory() as directory, patch("insights.digest.commentary", return_value={"state":"off"}):
            folder = Path(directory)
            render(("2030-01-31", scope, rows, quotes, indices, funds), folder, False)
            data = {key: (folder / key).read_text() for key in ("report.md", "index.html")}
        output = io.StringIO()
        with patch.object(reader, "artifact", return_value=("123", data)), redirect_stdout(output), patch.object(
            sys, "argv", ["report.py", "--latest", "--repo", "example/demo", "--links", "--ticker", "ZETAQ"]
        ):
            reader.main()
        result = json.loads(output.getvalue())
        self.assertFalse(result["simulated"])
        self.assertEqual(len(result["shortlist_links"]), 1)
        self.assertTrue(result["shortlist_links"][0]["url"].startswith("https://www.reddit.com/comments/mock"))
        self.assertIn("ZETAQ", result["shortlist_links"][0]["row"])


class StandaloneScan(TestCase):
    def test_scanner_uses_current_rules(self):
        for name in ("ticker_extractor.py", "discovery.py", "radar.py", "locale_ja.py"):
            self.assertEqual((SKILL / "scripts/monitor" / name).read_bytes(),
                             (ROOT / "insights" / name).read_bytes())

    def test_portable_direct_scan(self):
        import shutil
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            shutil.copytree(SKILL, folder / "standalone")
            script = folder / "standalone/scripts/scan.py"
            cmd = [sys.executable, "-S", str(script), "--demo", "--subs", "r/stocks",
                   "--ticker", "nvda", "--topic", "AI bubble", "--links", "--html", "demo.html"]
            data = json.loads(subprocess.check_output(cmd, cwd=folder))
            self.assertEqual(data["focus"]["by_community"], {"stocks": [1, 5]})
            self.assertEqual(data["cards"][1]["rows"], [])
            html = (folder / "demo.html").read_text()
            self.assertIn("SIMULATED", html)
            self.assertNotIn("reddit.com/comments/", html)
            self.assertNotIn("example0x", html)
            short = json.loads(subprocess.check_output(
                [sys.executable, "-S", str(script), "--demo", "--post-limit", "3"], cwd=folder))
            self.assertTrue(short["warning"])
            self.assertFalse(short["cards"][0]["rows"])
            ja_data = json.loads(subprocess.check_output(
                [sys.executable, "-S", str(script), "--demo", "--lang", "ja", "--html", "demo-ja.html"], cwd=folder))
            self.assertEqual(ja_data["cards"][0]["title"], "注目度が急上昇した銘柄")
            ja_html = (folder / "demo-ja.html").read_text()
            self.assertIn('lang="ja"', ja_html)
            self.assertIn("Reddit 投資モニター", ja_html)

    def test_read_only_listing(self):
        from types import SimpleNamespace
        from unittest.mock import Mock
        with patch.object(sys, "path", [str(SKILL / "scripts"), *sys.path]):
            import scan
        api = Mock()
        now = scan.datetime.now(scan.timezone.utc).timestamp()
        api.subreddit.return_value.new.return_value = [
            SimpleNamespace(id="mockpost", created_utc=now-80, stickied=False,
                            title="NVDA AI bubble", selftext="10-K risk " + "privateword " * 300,
                            num_comments=42)]
        output = io.StringIO()
        with patch.object(scan, "client", return_value=api), redirect_stdout(output), patch.object(
            sys, "argv", ["scan.py", "--live", "--subs", "stocks", "--ticker", "NVDA", "--links"]
        ):
            scan.main()
        api.subreddit.assert_called_once_with("stocks")
        api.subreddit.return_value.new.assert_called_once_with(limit=500)
        self.assertNotIn("privateword", output.getvalue())
        self.assertIn("https://www.reddit.com/comments/mockpost", output.getvalue())
