from .llm import commentary
from .discovery import discovery
from .locale_zh import translate
from .locale_ja import translate as japanese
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
    signals = discovery(recent, prior, scope, demo=demo)
    if signals["warning"]:
        md += [signals["warning"], ""]
    md += ["Previous 7 days → latest 7 days · Distinct stories %s → %s" % signals["sizes"], ""]
    for card in signals["cards"]:
        cols = card["columns"]
        md += ["## " + card["title"], "", card["note"], ""]
        if not card["rows"]:
            md += ["No qualifying observations.", ""]
            continue
        md += [" | ".join(cols), " | ".join(["---"] * len(cols))]
        md.extend(" | ".join(map(str, cells)) for cells, _ in card["rows"])
        md.append("")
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
    context = dict(
        briefing=commentary(signals, demo=demo),
        chart_library=env.loader.get_source(env, "vendor/chart.js")[0],
        chart_notice=env.loader.get_source(env, "vendor/NOTICE")[0],
        chart_license=env.loader.get_source(env, "vendor/LICENSE")[0],
        signals=signals,
        panels=panels,
        quotes=quotes,
        stamp=stamp,
        current=len(recent),
        previous=len(prior),
        subs=len(scope),
        label=label,
        demo=demo,
    )
    for zh, ja in ((False, False), (True, False), (False, True)):
        context["signals"] = discovery(recent, prior, scope, zh=zh, demo=demo, translate=japanese) if zh or ja else signals
        alternate = ("sandbox.html" if demo else "index.html") if zh or ja else ("sandbox-zh.html" if demo else "zh.html")
        html = env.get_template("dashboard.html").render(
            **context, ja=ja, zh=zh, alternate=alternate, t=translate if zh else japanese if ja else str
        )
        suffix = "zh" if zh else "ja"
        filename = (f"sandbox-{suffix}.html" if demo else f"{suffix}.html") if zh or ja else "index.html"
        (output / filename).write_text(html, encoding="utf-8")


def public_page(zh=False, ja=False):
    """Public data boundary: only synthetic discussion rows and a fixed symbol list."""
    from .demo import discussions

    symbols = {
        "NVDA": ("NASDAQ", "NVIDIA"),
        "TSLA": ("NASDAQ", "Tesla"),
        "AMD": ("NASDAQ", "AMD"),
        "MSFT": ("NASDAQ", "Microsoft"),
        "SPY": ("AMEX", "SPDR S&P 500 ETF"),
        "QQQ": ("NASDAQ", "Invesco QQQ"),
    }
    subs, rows = discussions(list(symbols))
    recent, prior, _, _ = summarize(rows, dict.fromkeys(subs, True))
    watch, macro = radar_tables(recent, prior, {}, {"SPY", "QQQ"}, 2030)[:2]
    env = Environment(
        loader=FileSystemLoader(Path(__file__).parent),
        autoescape=True,
        undefined=StrictUndefined,
    )
    return env.get_template("public.html").render(
        signals=discovery(recent, prior, dict.fromkeys(subs, True), zh=zh, demo=True, translate=japanese if ja else str),
        alternate="index.html" if zh or ja else "zh.html", t=translate if zh else japanese if ja else str,
        ja=ja, zh=zh, demo=True, symbols=symbols, watch=watch[3], themes=macro[3],
        current=len(recent), previous=len(prior), subs=len(subs),
    )
