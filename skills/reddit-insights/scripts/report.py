"""Read an Investment Monitor snapshot without refreshing it or contacting Reddit."""
import argparse
import csv
import io
import json
import os
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = [
    ("异常热度", "Unusual attention"), ("跨社区扩散", "Cross-community reach"),
    ("升温中的叙事", "Emerging narratives"), ("深度原帖候选", "Research shortlist"),
    ("宏观讨论", "Macro themes"), ("动态观察名单", "Watchlist"),
    ("讨论来源", "Discussion sources"), ("价格与关注度", "Price and attention"),
    ("社区覆盖", "Coverage"), ("Ticker mentions",),
]
ALIASES = [("AI 泡沫", "AI bubble"), ("AI 资本开支", "AI spending", "AI capex"),
           ("利率与联储", "Interest rates"), ("信用与流动性", "Credit & liquidity"),
           ("通胀与能源", "Inflation & energy"), ("衰退与就业", "Jobs & recession")]


def run(*cmd):
    return subprocess.run(cmd, check=True, capture_output=True, timeout=45,
                          env={**os.environ, "GH_PROMPT_DISABLED": "1"}).stdout.decode("utf-8")


def artifact(repo, workflow, name, files):
    endpoint = f"repos/{repo}/actions/workflows/{workflow}/runs?status=success&branch=main&per_page=1"
    job = run("gh", "api", endpoint, "--jq", ".workflow_runs[0].id").strip()
    if not job.isdigit():
        raise OSError("No successful run")
    with tempfile.TemporaryDirectory() as folder:
        run("gh", "run", "download", job, "-R", repo, "-n", name, "-D", folder)
        return job, {file: (Path(folder) / file).read_text(encoding="utf-8")
                     for file in files if (Path(folder) / file).is_file()}


class Shortlist(HTMLParser):
    """Read Reddit anchors from the generated table without executing HTML."""
    def __init__(self):
        super().__init__()
        self.rows = {}
        self.cells = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.cells, self.url = [], ""
        if self.cells is not None:
            if tag == "td":
                self.cell = []
            elif tag == "a":
                url = dict(attrs).get("href") or ""
                if re.fullmatch(r"https://www[.]reddit[.]com/comments/[a-z0-9]+", url):
                    self.url = url

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag == "td" and self.cell is not None and self.cells is not None:
            self.cells.append("".join(self.cell).strip().removesuffix(" ↗"))
            self.cell = None
        if tag == "tr" and self.cells is not None:
            if self.url:
                self.rows[" | ".join(self.cells)] = self.url
            self.cells = None


def latest(repo, links, ticker, committed):
    if not repo or not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*/[A-Za-z0-9_-][A-Za-z0-9_.-]*", repo):
        raise SystemExit("Supply --repo OWNER/REPO or set REDDIT_INSIGHTS_REPO.")
    if not committed:
        files = ["report.md", "index.html"] if links else ["report.md"]
        job, data = artifact(repo, "live.yml", "private-report", files)
        if "report.md" not in data:
            raise SystemExit("Missing report.md in private-report.")
        return data["report.md"], "", data.get("index.html", ""), f"https://github.com/{repo}/actions/runs/{job}"
    api = "repos/" + repo
    sha = run("gh", "api", api + "/commits/main", "--jq", ".sha").strip()
    def read(name):
        return run("gh", "api", api + "/contents/" + name + "?ref=" + sha,
                   "-H", "Accept: application/vnd.github.raw+json")
    report = read("README.md")
    counts = read("tickers.csv") if ticker else ""
    context = ""
    if links:
        try:
            _, data = artifact(repo, "monitor.yml", "investment-monitor", ["context.md"])
            context = data.get("context.md", "")
        except (OSError, subprocess.SubprocessError, UnicodeError):
            pass
    return report, counts, context, f"https://github.com/{repo}/blob/{sha}/README.md"


def extract(md, ticker, topic, limit):
    demo = md.startswith("# Synthetic demo")
    if not (demo or md.startswith("# Private snapshot") or md.startswith(("# Reddit Investment Monitor", "# Investment Weekly"))):
        raise SystemExit("Expected an Investment Monitor report, not a project README.")
    blocks = re.split(r"^#{2,3} (.+)$", md, flags=re.M)
    sections = dict(zip(blocks[1::2], blocks[2::2]))
    if not any(x in sections for x in SECTIONS[0]):
        raise SystemExit("No discovery tables in this report.")
    intro = blocks[0] + sections.get("Reddit 讨论变化", "")
    lines = [s for s in intro.splitlines() if s and not s.startswith("[")]
    result = {"simulated": demo, "snapshot": lines, "tables": {}}
    token = re.compile(r"(?<![A-Z0-9])" + re.escape(ticker) + r"(?![A-Z0-9])") if ticker else None
    terms = next((pair for pair in ALIASES if topic.casefold() in [v.casefold() for v in pair]), (topic,))
    for i, names in enumerate(SECTIONS):
        if not ticker and i in (5, 6, 7, 9):
            continue
        if topic and i not in (2, 4, 8):
            continue
        name = next((n for n in names if n in sections), None)
        if not name:
            continue
        body = sections[name].strip()
        rows = [line for line in body.splitlines() if " | " in line]
        if len(rows) < 2:
            continue
        items = rows[2:]
        if i != 8 and token:
            items = [line for line in items if token.search(line.split(" | ")[-1 if i in (2, 4) else 0])]
        if i != 8 and topic:
            items = [line for line in items if any(t.casefold() in line.split(" | ")[0].casefold() for t in terms)]
        if items:
            result["tables"][name] = [rows[0]] + (items if i == 8 else items[:limit])
            if i == 4 and not ticker and (not topic or any("bubble" in t.lower() or "泡沫" in t for t in terms)):
                result["macro_note"] = body.splitlines()[0]
    return result


def main():
    p = argparse.ArgumentParser()
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--demo", action="store_true")
    source.add_argument("--report", type=Path)
    source.add_argument("--latest", action="store_true")
    p.add_argument("--committed", action="store_true")
    p.add_argument("--repo", default=os.getenv("REDDIT_INSIGHTS_REPO"))
    p.add_argument("--links", action="store_true")
    p.add_argument("--context", type=Path)
    p.add_argument("--ticker", default="", type=str.upper)
    p.add_argument("--topic", default="")
    p.add_argument("--limit", default=10, type=int, choices=range(1, 11))
    a = p.parse_args()
    if a.committed and not a.latest:
        p.error("--committed requires --latest")
    if a.context and not a.report:
        p.error("--context requires --report")
    counts = context = ""
    if a.latest:
        md, counts, context, src = latest(a.repo, a.links, a.ticker, a.committed)
    else:
        path = ROOT / "references/demo.md" if a.demo else a.report.expanduser()
        src = str(path.resolve())
        md = path.read_text()
        if a.report and a.ticker and path.name == "README.md" and path.with_name("tickers.csv").exists():
            counts = path.with_name("tickers.csv").read_text()
        if a.report and a.context:
            context = a.context.expanduser().read_text()
    out = extract(md, a.ticker, a.topic, a.limit)
    out["source"] = src
    if counts and a.ticker:
        out["community_post_counts"] = [r for r in csv.DictReader(io.StringIO(counts)) if r.get("代码") == a.ticker]
    if (a.links or a.context) and not out["simulated"]:
        picks = out["tables"].get("深度原帖候选", [])[1:]
        links = []
        if context and a.latest and not a.committed:
            parser = Shortlist()
            parser.feed(context)
            for row in out["tables"].get("Research shortlist", [])[1:]:
                if row in parser.rows:
                    links.append(dict(row=row, url=parser.rows[row]))
        elif context and context.splitlines()[0] in out["snapshot"]:
            for line in context.split("## AI 泡沫")[0].splitlines():
                m = re.fullmatch(r"- \[(.+?)\]\((https://www\.reddit\.com/comments/[a-z0-9]+)\) · (.+)", line)
                if m and any(row.replace(" | ", " · ") == m[1] + " · " + m[3] for row in picks):
                    links.append(line)
        out["shortlist_links"] = links or "Unavailable or no exact snapshot and row match"
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.SubprocessError, UnicodeError):
        raise SystemExit("Cannot read snapshot. Check paths, gh access and artifact expiry. Use --report for a saved copy.")
