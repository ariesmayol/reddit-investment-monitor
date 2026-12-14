"""Rule-based signals. Topic matches describe discussion, not market direction."""

import re
from collections import Counter, defaultdict

TOPICS = {
    "AI bubble": r"\b(?:ai|artificial intelligence|gpu|nvidia|nvda|openai|data cent(?:er|re)s?)\b.{0,80}\bbubbles?\b",
    "AI spending": r"\b(?:ai|gpu|data cent(?:er|re)s?|hyperscalers?|nvidia|openai)\b.{0,90}\b(?:capex|capital spending|capital expenditures?|spending|financing|debt|overbuild\w*)\b",
    "Interest rates": r"\b(?:fomc|fed(?:eral reserve)?|rate (?:hikes?|cuts?)|interest rates?|treasury yields?|bond yields?)\b",
    "Inflation & energy": r"\b(?:inflation|stagflation|cpi|pce|oil prices?|crude oil)\b",
    "Jobs & recession": r"\b(?:recession\w*|hard landing|unemployment|nonfarm payrolls?|jobless claims|layoffs?)\b",
    "Credit & liquidity": r"\b(?:credit spreads?|private credit|credit crunch|liquidity (?:crisis|shock|crunch)|debt crisis|defaults?)\b",
}
AI = r"\b(?:ai|artificial intelligence|openai|nvidia|nvda|gpu|data centers?)\b"
BURST = (
    r"\b(?:burst\w*|pop(?:s|ping|ped)?|crash\w*|bust|collaps\w*|implod\w*|unwind\w*)\b"
)


def classify(title, body, year):
    text = re.sub(r"https?://\S+", " ", title + "\n" + body).casefold()
    tags = set()
    flags = set()
    for s in re.split(r"(?<=[.!?])\s+|\n+", text):
        for name, rx in TOPICS.items():
            if re.search(rx, s):
                tags.add(name)
        if not re.search(AI, s):
            continue
        if re.search(r"\b(capex|capital expenditures?|capital spending)\b", s):
            tags.add("AI spending")
        if not re.search(r"\bbubbles?\b", s):
            continue
        tags.add("AI bubble")
        if re.search(r"\b(no|not|never|won.t|isn.t|don.t|doesn.t|unlikely)\b", s):
            flags.add("Negation")
        elif "?" in s or re.search(r"\b(if|whether|what if)\b", s):
            flags.add("Question or scenario")
        elif re.search(BURST, s) and re.search(rf"\b(next year|{year + 1})\b", s):
            flags.add(f"{year + 1} burst cue")
        elif re.search(BURST, s):
            flags.add("Burst discussion")
        else:
            flags.add("Bubble discussion")
    return sorted(tags), sorted(flags)


def ranked(posts, funds):
    groups = defaultdict(list)
    for p in posts:
        for t in p["tickers"]:
            groups[t].append(p)
    result = []
    for t, hits in groups.items():
        stories = {p.get("story", p["id"]) for p in hits}
        subs = {p["sub"] for p in hits}
        headlines = {
            p.get("story", p["id"]) for p in hits if t in p.get("headline", [])
        }
        if len(stories) < 3 or len(subs) < 2:
            continue
        score = len(stories) + len(headlines) + min(4, len(subs) - 1)
        result.append((t, score, len(stories), len(subs), len(headlines)))
    chosen = []
    for isfund, n in [(False, 8), (True, 2)]:
        entries = sorted(
            [r for r in result if (r[0] in funds) == isfund],
            key=lambda r: (-r[1], -r[2], r[0]),
        )
        for r in entries:
            if r[0] in ("GOOG", "GOOGL") and any(
                k[0] in ("GOOG", "GOOGL") for k in chosen
            ):
                continue
            chosen.append(r)
            n -= 1
            if not n:
                break
    return chosen


def radar_tables(recent, older, indices, funds, year):
    current = ranked(recent, funds)
    previous = {r[0]: r[1] for r in ranked(older, funds)}
    symbols = {r[0] for r in current}
    watch = [
        [
            t,
            "Fund" if t in funds else "Equity",
            score,
            n,
            s,
            h,
            f"{score - previous[t]:+d}" if t in previous else "New",
        ]
        for t, score, n, s, h in current
    ]
    left = ", ".join(sorted(previous.keys() - symbols)) or "None"
    themes = []
    for name in TOPICS:

        def tagged(group):
            return [p for p in group if name in p.get("topics", [])]

        before = tagged(older)
        after = tagged(recent)
        tickers = Counter()
        seen = set()
        for p in after:
            if p["story"] not in seen:
                tickers.update(set(p["tickers"]) & symbols)
                seen.add(p["story"])
        linked = " · ".join(
            f"{t}({n})"
            for t, n in sorted(tickers.items(), key=lambda x: (-x[1], x[0]))[:3]
        )
        themes.append([name, len(before), len(after), len(seen), linked or "—"])

    def flags(group):
        return sum(f"{year + 1} burst cue" in p.get("flags", []) for p in group)

    benchmarks = []
    for code, name in [
        ("SPY", "Broad market · SPY"),
        ("QQQ", "Nasdaq 100 · QQQ"),
        ("SMH", "Chips · SMH"),
        ("^VIX", "VIX"),
        ("^TNX", "US 10-year"),
    ]:
        q = indices.get(code)
        if not q:
            benchmarks.append([name, "—", "—", "—"])
            continue
        move = f"{q['change']:+.2%}"
        value = f"{q['price']:.2f}"
        if code == "^TNX":
            move = f"{q['delta'] * 100:+.1f} bp"
            value = f"{q['price']:.3f}%"
        if code == "^VIX":
            move = f"{q['delta']:+.2f} pts"
        benchmarks.append([name, q["close"], value, move])
    return [
        (
            "Watchlist",
            f"Ranked by distinct stories, headline mentions and up to four extra communities. Dropped since the previous window: {left}.",
            ["Ticker", "Type", "Score", "Stories", "Subs", "Titles", "Change"],
            watch,
        ),
        (
            "Macro themes",
            f"AI bubble burst cues for {year + 1} went from {flags(older)} to {flags(recent)}. Keyword matches can include disagreement. Counts do not measure crash probabilities.",
            ["Theme", "Prior 7d", "Last 7d", "Unique", "Co-mentions"],
            themes,
        ),
        (
            "Market context",
            "Five trading sessions. VIX changes in points, yields in basis points.",
            ["Series", "Date", "Close", "Change"],
            benchmarks,
        ),
    ]
