# /// script
# requires-python = ">=3.11"
# dependencies = ["praw==7.7.1", "python-dotenv>=1.0,<2"]
# ///
"""Standalone, read-only Reddit discussion scan. No project checkout needed."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
from html import escape
import json
import os
from pathlib import Path
import re

from monitor.discovery import discovery, features, reading, unique, CN
from monitor.locale_ja import translate as ja_translate
from monitor.radar import classify
from monitor.ticker_extractor import extract_tickers

CONFIG = json.loads(Path(__file__).with_name("symbols.json").read_text())
DEFAULT_ENV = Path.home() / ".config/reddit-insights/.env"


def client(path):
    import praw
    from dotenv import dotenv_values
    env = {**dotenv_values(path, interpolate=False), **os.environ}
    config = {k: env.get("REDDIT_" + k.upper()) for k in ("client_id", "client_secret", "user_agent")}
    if not all(config.values()):
        raise SystemExit("Set REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET and REDDIT_USER_AGENT in your environment or ~/.config/reddit-insights/.env.")
    api = praw.Reddit(**config, check_for_updates=False)
    if not api.read_only:
        raise SystemExit("A read-only Reddit client is required.")
    return api


def collect(posts, sub, now, symbols, phrase):
    rows, seen = [], set()
    for post in posts:
        age = (now - post.created_utc) / 86400
        if age >= 14:
            return rows, True
        if age < 0 or post.stickied or post.id in seen or post.selftext in ("[removed]", "[deleted]"):
            continue
        seen.add(post.id)
        text = re.sub(r"https?://\S+", " ", post.title + " " + post.selftext)
        topics, flags = classify(post.title, post.selftext, datetime.fromtimestamp(post.created_utc, timezone.utc).year)
        signals = features(text)
        normalized = " ".join(post.selftext.casefold().split())
        rows.append(dict(
            id=post.id, sub=sub, age=age,
            parent=(vars(post).get("crosspost_parent") or "").removeprefix("t3_"),
            story=hashlib.sha256(normalized.encode()).hexdigest() if len(normalized) >= 120 else post.id,
            tickers=sorted(extract_tickers(text, symbols, CONFIG["ambiguous"])),
            topics=topics, flags=flags, **signals, words=len(text.split()), replies=post.num_comments,
            match=not phrase or phrase.casefold() in text.casefold()
            or any(phrase.casefold() in tag.casefold() for tag in topics + signals["emerging"]),
        ))
    return rows, False


def analyze(rows, scope, ticker, topic, links, lang, limit, demo):
    zh, ja = lang == "zh", lang == "ja"
    recent, prior = ([p for p in rows if start <= p["age"] < start + 7] for start in (0, 7))
    now, old = list(unique(recent)), list(unique(prior))
    result = discovery(
        recent, prior, scope, zh=zh, demo=demo or not links,
        translate=ja_translate if ja else (lambda value: value),
    )
    def matches(p):
        return p["match"] and (not ticker or ticker in p["tickers"])
    def counts(items):
        return Counter(p["sub"] for p in items if matches(p))
    a, b = counts(old), counts(now)
    result["coverage_14d"] = scope
    result["focus"] = dict(ticker=ticker, topic=topic, previous=sum(a.values()), current=sum(b.values()),
                           by_community={s: [a[s], b[s]] for s in scope})
    focus = [p for p in now if matches(p)]
    result["top_mentions"] = Counter(t for p in focus for t in p["tickers"]).most_common(limit)
    result["topic_counts"] = Counter(t for p in focus for t in p["topics"] + p["emerging"]).most_common(limit)
    result["bubble_cues"] = dict(Counter(t for p in focus for t in p["flags"]))
    # Keep all-sample denominators for the discovery tables, even with a focus filter.
    for card in result["cards"][:3]:
        card["rows"] = card["rows"][:limit]
    candidates = reading(focus)[:limit]
    result["cards"][3]["rows"] = [
        ([", ".join(p["tickers"]), p["sub"], f'{p["words"]} / {p["replies"]}',
          " · ".join(CN.get(c, c) if zh else ja_translate(c) if ja else c for c in p["evidence"])],
         "https://www.reddit.com/comments/" + p["id"] if links and not demo else "")
        for p in candidates]
    return result


def html_report(data):
    def safe(value):
        return escape(str(value))
    lang = data["lang"]
    title = "Reddit 投資モニター" if lang == "ja" else "Reddit 投资观察" if lang == "zh" else "Reddit Investment Monitor"
    parts = [f'<!doctype html><html lang="{"ja" if lang == "ja" else "zh-CN" if lang == "zh" else "en"}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
             f'<title>{title}</title><style>body{{max-width:1050px;margin:auto;padding:22px;background:#0a111b;color:#ecf3fa;font:15px/1.6 system-ui}}section{{background:#132131;padding:18px;border-radius:14px;margin:14px 0;overflow:auto}}a,h2{{color:#62e4bf}}table{{width:100%;text-align:left}}th,td{{padding:8px;border-bottom:1px solid #324357}}small{{color:#b8cadb}}</style>',
             f'<h1>{title}</h1>', safe(data["source"]), ' · ', safe(data["timestamp"]), '<p>', safe(data["warning"]), '</p>']
    f = data["focus"]
    parts.append('<section><h2>'+safe(f["ticker"] or "")+' '+safe(f["topic"] or "")+'</h2>')
    parts.append('前の7日間 → 直近7日間' if lang == "ja" else '前 7 天 → 近 7 天' if lang == "zh" else 'Previous 7 days → latest 7 days')
    for sub, (a, b) in f["by_community"].items():
        parts.append(f'<p>r/{safe(sub)} · {a} → {b}</p>')
    for name, field in [("関連銘柄" if lang == "ja" else "相关代码" if lang == "zh" else "Ticker mentions", "top_mentions"),
                        ("関連テーマ" if lang == "ja" else "相关主题" if lang == "zh" else "Themes", "topic_counts")]:
        parts.append("<p>" + name + " · " + ", ".join(safe(k) + " (" + str(v) + ")" for k,v in data[field]) + "</p>")
    parts.append('</section>')
    parts.append("最初の3つの表は全サンプルの比較、候補一覧は絞り込み条件を適用しています。" if lang == "ja" else "前三张表为全样本对照，原帖按筛选条件列出。" if lang == "zh" else "First three tables cover the full sample. The shortlist uses your filters.")
    for card in data["cards"]:
        parts.append('<section><h2>'+safe(card["title"])+'</h2><small>'+safe(card["note"])+'</small><table><tr>')
        parts.extend('<th>'+safe(c)+'</th>' for c in card["columns"])
        parts.append('</tr>')
        for cells, url in card["rows"]:
            parts.append('<tr>')
            for i, cell in enumerate(cells):
                value = safe(cell)
                if i == 0 and url:
                    value = '<a rel="noreferrer" href="'+safe(url)+'">'+value+' ↗</a>'
                parts.append('<td>'+value+'</td>')
            parts.append('</tr>')
        parts.append('</table></section>')
    return ''.join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--live", action="store_true")
    mode.add_argument("--demo", action="store_true")
    parser.add_argument("--subs", nargs="+")
    parser.add_argument("--ticker", type=str.upper, default="")
    parser.add_argument("--topic", default="")
    parser.add_argument("--post-limit", type=int, default=500)
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--lang", choices=["en", "zh", "ja"], default="en")
    parser.add_argument("--links", action="store_true")
    parser.add_argument("--env-file", type=Path, default=DEFAULT_ENV)
    parser.add_argument("--html", type=Path)
    a = parser.parse_args()
    subs = [s.removeprefix("r/") for s in (a.subs or ["stocks", "ValueInvesting", "wallstreetbets"])]
    if len(set(s.lower() for s in subs)) != len(subs) or not all(re.fullmatch(r"[A-Za-z0-9_]{2,21}", s) for s in subs):
        parser.error("Use distinct subreddit names.")
    if not 1 <= a.post_limit <= 1000 or not 1 <= a.limit <= 10:
        parser.error("Choose 1–1000 posts per community and 1–10 results.")
    if a.ticker and not re.fullmatch("[A-Z]{1,5}", a.ticker):
        parser.error("Use a US ticker of 1–5 letters.")
    symbols = set(CONFIG["symbols"]) | ({a.ticker} if a.ticker else set())
    stamp = datetime.now(timezone.utc)
    rows, scope = [], {}
    if a.demo:
        from types import SimpleNamespace
        stamp = datetime(2030, 1, 31, tzinfo=timezone.utc)
    else:
        api = client(a.env_file.expanduser())
    for i, sub in enumerate(subs):
        try:
            if a.demo:
                posts = [SimpleNamespace(id=f"demo{i}x{j}", created_utc=stamp.timestamp()-j*86400,
                    stickied=False, title=("NVDA AI bubble" if j < 5 or j == 9 else "AMD valuation"),
                    selftext="10-K downside " + (f"example{i}x{j} " * 260), num_comments=j)
                    for j in range(min(15, a.post_limit))]
            else:
                posts = api.subreddit(sub).new(limit=a.post_limit)
            batch, complete = collect(posts, sub, stamp.timestamp(), symbols, a.topic)
        except Exception as exc:
            raise SystemExit(f"Scan failed for r/{sub} ({type(exc).__name__}). No report generated.") from None
        rows.extend(batch)
        scope[sub] = complete
    if not rows:
        raise SystemExit("No eligible posts returned. Check access, coverage and the date window.")
    result = analyze(rows, scope, a.ticker, a.topic, a.links, a.lang, a.limit, a.demo)
    result.update(source="SIMULATED" if a.demo else "Reddit API", timestamp=stamp.isoformat(), lang=a.lang)
    if a.html:
        os.umask(0o077)
        with a.html.expanduser().open("x", encoding="utf-8") as out:
            out.write(html_report(result))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
