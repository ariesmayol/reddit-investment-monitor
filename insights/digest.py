import csv
from collections import Counter
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from .radar import radar_tables
from .trading import tables


def summarize(rows, scope):
    current = [p for p in rows if 0 <= p["age"] < 7]
    prior = [p for p in rows if 7 <= p["age"] < 14]

    def counts(posts):
        return Counter(t for p in posts for t in set(p["tickers"]))

    a, b = counts(current), counts(prior)
    wheel = counts([p for p in current if p["wheel"]])
    rank = [
        (t, a[t], b[t], len({p["sub"] for p in current if t in p["tickers"]}), wheel[t])
        for t in sorted(a.keys() | b.keys(), key=lambda t: (-a[t], t))
    ]
    volume = [
        (
            s,
            sum(p["sub"] == s for p in current),
            sum(p["sub"] == s for p in prior),
            "Yes" if scope[s] else "Unconfirmed",
        )
        for s in scope
    ]
    return current, prior, [("Ticker mentions", rank)], volume


def render(payload, output, demo):
    stamp, scope, rows, quotes, indices, funds = payload
    recent, prior, sections, volume = summarize(rows, scope)
    panels = radar_tables(recent, prior, indices, funds, int(stamp[:4])) + tables(
        recent, prior, quotes, funds
    )
    headers = ["Ticker", "Last 7d", "Prior 7d", "Communities", "Wheel posts"]
    panels.extend(
        [
            (
                "Coverage",
                "The last column shows whether collection reached the 14-day boundary.",
                ["Community", "Last 7d", "Prior 7d", "Boundary reached"],
                volume,
            ),
            (
                "Ticker mentions",
                "One count per post per ticker. Wheel counts use keyword matching.",
                headers,
                sections[0][1],
            ),
        ]
    )
    output.mkdir(parents=True, exist_ok=True)
    with (output / "tickers.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(sections[0][1])
    label = "Synthetic demo" if demo else "Private snapshot"
    md = [
        f"# {label} · {stamp}",
        "",
        "Attention counts measure mentions. The estimates are for research only.",
        "",
    ]
    for name, note, cols, data in panels:
        md += [
            "## " + name,
            "",
            note,
            "",
            " | ".join(cols),
            " | ".join(["---"] * len(cols)),
        ]
        md.extend(" | ".join(map(str, row)) for row in data)
        md.append("")
    (output / "report.md").write_text("\n".join(md), encoding="utf-8")
    env = Environment(
        loader=FileSystemLoader(Path(__file__).parent),
        autoescape=True,
        undefined=StrictUndefined,
    )
    html = env.get_template("dashboard.html").render(
        chart_library=env.loader.get_source(env, "vendor/chart.js")[0],
        chart_notice=env.loader.get_source(env, "vendor/NOTICE")[0],
        chart_license=env.loader.get_source(env, "vendor/LICENSE")[0],
        panels=panels,
        quotes=quotes,
        stamp=stamp,
        current=len(recent),
        previous=len(prior),
        subs=len(scope),
        label=label,
        demo=demo,
    )
    (output / "index.html").write_text(html, encoding="utf-8")
