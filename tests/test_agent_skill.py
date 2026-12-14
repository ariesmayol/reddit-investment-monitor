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
