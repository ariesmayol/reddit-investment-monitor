"""Aggregate recent public discussions locally, without storing post text."""

import hashlib
from .discovery import features
import re
from datetime import datetime, timezone
from pathlib import Path

import yaml

from .jargon import JARGON_BLOCKLIST
from .radar import classify
from .source import client
from .ticker_extractor import extract_tickers

config = yaml.safe_load(Path("config.yaml").read_text())
SUBS = config["communities"]
FUNDS = set(config["funds"])
SYMS = set(config["equities"]) | FUNDS
LIMIT = config["post_limit"]
if (
    not isinstance(LIMIT, int)
    or not 1 <= LIMIT <= 1000
    or not all(isinstance(t, str) and re.fullmatch("[A-Z]{1,5}", t) for t in SYMS)
    or not all(re.fullmatch("[A-Za-z0-9_]{2,21}", sub) for sub in SUBS)
    or len({sub.lower() for sub in SUBS}) != len(SUBS)
    or len(SUBS) < 2
):
    raise ValueError("Invalid symbol, post limit, or community list in config.yaml")
STOP = (
    set(
        "HYSA IPO EDIT EU MSCI ROE EXUS OCC ETF ETFS IRA ATH YTD TTM CEO SEC DD CAGR TAX DCF NAV FI APY HFT ESPP ESP LTI RSI RSU UK FIRE FIRE REIT TLDR AUM CEO AI HSA NFA FAQ APR EPS".split()
    )
    | JARGON_BLOCKLIST
    | set(
        "I TO IF IT ALL NOW THE ONE NEW AND NOT HARD GOOD NEXT ANY TOO YOU SO IS ITA AM IN MS MAX LOW HIGH LIFE JUST WELL REAL SAFE BEST CASH GOLD ROTH IRA HSA FIRE ESG USA EPS CAGR YOY DCA DRIP WHY BUY SELL HOLD CALL PUT HIGH FCF CAP OPEN NAV USD INTL TAX WITH FULL LONG MAIN MORE ALL WELL APR MAY DEC SEP JAN MAR NOV OCT CEO CFO SEC GDP EPS CAD EUR DO MY NO CAN ON AS IT ME NET ALL TIME EARN FREE HOME UP DOWN COST LOVE POST ONLY TOP FAST BIG VERY RISK HAS DAY USA FOR RATE BOND".split()
    )
    | set("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
)
OUT = Path("build/live")


def symbols(text):
    return extract_tickers(re.sub(r"https?://\S+", " ", text), SYMS, STOP)


def scan(api, name, now):
    seen = set()
    records = []
    complete = False
    for post in api.subreddit(name).new(limit=LIMIT):
        age = (now - post.created_utc) / 86400
        if post.stickied or age < 0:
            continue
        if age >= 14:
            complete = True
            break
        if post.id in seen or post.selftext in ("[removed]", "[deleted]"):
            continue
        seen.add(post.id)
        text = post.title + " " + post.selftext
        # Identify identical long cross-posts without persisting source text.
        normalized = " ".join(post.selftext.casefold().split())
        story = (
            hashlib.sha256(normalized.encode()).hexdigest()
            if len(normalized) >= 120
            else post.id
        )
        topics, flags = classify(
            post.title,
            post.selftext,
            datetime.fromtimestamp(post.created_utc, timezone.utc).year,
        )
        records.append(
            dict(
                parent=(getattr(post, "crosspost_parent", None) or "").removeprefix("t3_"),
                **features(text), topics=topics,
                flags=flags,
                id=post.id,
                story=story,
                headline=sorted(symbols(post.title)),
                sub=name,
                age=age,
                tickers=sorted(symbols(text)),
                score=post.score,
                replies=post.num_comments,
                words=len(text.split()),
                wheel=bool(
                    re.search(
                        r"\b(wheel|CSP|cash.secured puts?|covered calls?)\b", text, re.I
                    )
                ),
            )
        )
    if not records and not complete:
        raise RuntimeError("No listing returned")
    return records, complete


def collect_market():
    api = client()
    now = datetime.now(timezone.utc)
    rows = []
    scope = {}
    for name in SUBS:
        try:
            batch, full = scan(api, name, now.timestamp())
            rows.extend(batch)
            scope[name] = full
            print(name, len(batch), full, flush=True)
        except Exception as exc:
            print(name, type(exc).__name__, flush=True)
    if len(scope) != len(SUBS) or not rows:
        raise SystemExit("Incomplete collection. Keeping previous report.")
    return now.isoformat(), scope, rows
