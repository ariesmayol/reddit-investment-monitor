"""Reddit-only discovery. Keep labels and counts, never source text."""
import re
from collections import Counter, defaultdict

THEMES = {
    "Power demand": r"power demand|electricity demand|grid capacity|power shortage",
    "AI inference": r"inference costs?|inference chips?|inference pricing",
    "Chip supply": r"chip shortages?|gpu supply|hbm|advanced packaging",
    "Trade barriers": r"tariffs?|export controls?|trade war",
    "Weight loss drugs": r"glp[- ]?1|semaglutide|tirzepatide",
    "Nuclear energy": r"uranium|nuclear power|small modular reactors?",
    "Space economy": r"satellite broadband|launch costs?|space economy|starlink",
    "Buybacks": r"buybacks?|share repurchases?",
    "Index concentration": r"index concentration|concentration risk|market concentration",
    "Currency risk": r"currency risk|dollar weakness|dollar debasement",
    "Housing costs": r"mortgage rates?|housing affordability|housing costs?",
    "Digital assets": r"bitcoin|stablecoins?|crypto assets?",
}
EVIDENCE = {
    "filing": r"\b(?:10-[kq]|8-k|sec\.gov|annual report)\b",
    "valuation": r"\b(?:dcf|intrinsic value|valuation|discount rate|discounted cash flow)\b",
    "figures": r"\d(?:\.\d+)?%|\$\d[\d,.]*\s*(?:million|billion|bn|[mb])\b",
    "risks": r"\b(?:bear case|downside|counterargument|risks?|sensitivity)\b",
}
CN = dict(zip(THEMES, "用电需求 AI推理 芯片供应 贸易壁垒 减重药 核能 商业航天 股份回购 指数集中度 汇率风险 住房成本 数字资产".split()))
CN.update(filing="财报", valuation="估值", figures="数字", risks="风险")


def features(text):
    return dict(
        emerging=[k for k, v in THEMES.items() if re.search(r"\b(?:" + v + r")\b", text, re.I)],
        evidence=[k for k, v in EVIDENCE.items() if re.search(v, text, re.I)],
    )


def unique(rows):
    by_id = {p["id"]: p.get("story") or p["id"] for p in rows}
    seen = set()
    for p in sorted(rows, key=lambda p: (-p["age"], p["id"])):
        key = p.get("story") or p["id"]
        parent = p.get("parent")
        if parent:
            key = by_id.get(parent, parent)
        if key not in seen:
            seen.add(key)
            yield p


def group(rows, field):
    groups = defaultdict(list)
    for p in rows:
        keys = p["tickers"] if field == "ticker" else p.get("topics", []) + p.get("emerging", [])
        for key in sorted(set(keys)):
            groups[key].append(p)
    return groups


def reading(rows):
    ranked = []
    for p in rows:
        clues = set(p.get("evidence", []))
        if p.get("words", 0) < 250 or len(clues) < 2 or not p["tickers"]:
            continue
        score = 25 * len(clues) + min(p["words"], 1200) / 60 + min(p["replies"], 40) / 2
        ranked.append((-score, p["id"], p))
    counts = Counter()
    result = []
    for _, _, p in sorted(ranked):
        if counts[p["sub"]] < 2:
            result.append(p)
            counts[p["sub"]] += 1
        if len(result) == 10:
            break
    return result


def discovery(recent, prior, scope, zh=False, demo=False, translate=lambda value: value):
    def tr(en, cn):
        return cn if zh else translate(en)

    def label(value):
        return CN.get(value, value) if zh else translate(value)

    # Within each window credit identical stories to their first observed community.
    now, old = list(unique(recent)), list(unique(prior))
    current, previous = group(now, "ticker"), group(old, "ticker")
    cards = []

    def add(title, description, columns, rows):
        cards.append(dict(title=title, note=description, columns=columns.split("|"), rows=rows))

    def rising(groups, baseline, topic=False):
        ranked = []
        if not old or not now:
            return []
        for key, hits in groups.items():
            n, before = len(hits), len(baseline.get(key, []))
            lift = 100 * (n / len(now) - before / len(old))
            if n < 3 or n <= before or lift <= 0:
                continue
            peers = Counter(t for p in hits for t in set(p["tickers"]))
            context = ", ".join(sorted(peers, key=lambda t: (-peers[t], t))[:3]) or "—"
            row = [label(key), f"{before} → {n}", f"+{lift:.2f}", context if topic else len({p["sub"] for p in hits})]
            ranked.append((-lift, -n, key, row))
        return [(r[-1], "") for r in sorted(ranked)[:6]]

    add(tr("Unusual attention", "异常热度"),
        tr("At least 3 stories, rising count and share. Ranked by share gain in percentage points.",
           "至少 3 篇，篇数和占比同时上升。按占比增幅排序。"),
        tr("Symbol|Stories|Δ pp|Subs", "代码|篇数|增加百分点|社区数"), rising(current, previous))
    spread = []
    for ticker, hits in current.items():
        first = {}
        for p in hits:
            first.setdefault(p["sub"], p["age"])
        before = {p["sub"] for p in previous.get(ticker, [])}
        new = [s for s in first if s not in before]
        if len(first) < 2 or not new or not old:
            continue
        path = " → ".join(("+" if s in new else "") + s for s in first)
        spread.append((-len(new), -len(first), ticker, [ticker, f"{len(before)} → {len(first)}", path]))
    add(tr("Cross-community reach", "跨社区扩散"),
        tr("First observed this week, in order. + marks communities absent last week. Sequence alone cannot prove influence.",
           "按本周首次观察排序，+ 表示上周未见。先后顺序不能证明传播关系。"),
        tr("Symbol|Subs|Observed order", "代码|社区数|首次观察顺序"),
        [(s[-1], "") for s in sorted(spread)[:6]])
    add(tr("Emerging narratives", "升温中的叙事"),
        tr("Growing keyword clusters and their most frequent co-mentions. No sentiment inference.",
           "统计关键词主题的占比增幅及常见同帖代码，不判断多空。"),
        tr("Theme|Stories|Δ pp|Symbols", "主题|篇数|增加百分点|同帖代码"),
        rising(group(now, "topics"), group(old, "topics"), True))
    picks = reading(now)
    add(tr("Research shortlist", "深度原帖候选"),
        tr("250+ words, at least two evidence cues. Read critically. Quality is unverified.",
           "至少 250 词且命中两类研究线索，每社区最多两篇，需自行核实。"),
        tr("Symbol|Community|Words / replies|Evidence cues", "代码|社区|词数 / 评论|入选线索"),
        [([", ".join(p["tickers"][:3]), p["sub"], f'{p["words"]} / {p["replies"]}',
           " · ".join(map(label, p["evidence"]))],
          "" if demo else "https://www.reddit.com/comments/" + p["id"]) for p in picks])
    warning = ""
    if not all(scope.values()) or not old:
        warning = tr("Incomplete baseline or coverage. Changes may be overstated.",
                     "基期不足或社区覆盖不完整，变化可能被高估。")
    return dict(cards=cards, warning=warning, sizes=(len(old), len(now)))
