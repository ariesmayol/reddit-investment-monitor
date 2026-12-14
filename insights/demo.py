"""Deterministic fictional records. No external files, API calls or clock dependencies."""

from datetime import date, timedelta

from .quotes import BENCHMARKS, implied
from .radar import classify, ranked


def fixture():
    subs = ["ValueInvesting", "stocks", "wallstreetbets", "ETFs", "SecurityAnalysis"]
    funds = {"XMKT", "XBND"}
    names = ["ZETAQ", "MINTX", "LUMQ", "WAVEQ", "XMKT", "XBND"]
    texts = [
        "AI capex expanded",
        "The AI bubble will pop next year",
        "Interest rates and CPI",
        "Credit spreads",
        "The risk of recession",
        "Is AI a bubble?",
        "Allocation discussion",
    ]
    rows = []
    for period, counts in enumerate([[27, 19, 13, 9, 20, 11], [16, 22, 7, 2, 15, 17]]):
        for i, n in enumerate(counts):
            for j in range(n):
                key = f"fixture-{period}-{i}-{j}"
                topics, flags = classify(
                    "", texts[(i + j * 3 + period) % len(texts)], 2030
                )
                rows.append(
                    dict(
                        id=key,
                        story=key,
                        sub=subs[(i + j) % len(subs)],
                        tickers=[names[i]],
                        headline=[names[i]] if j % 3 == 0 else [],
                        topics=topics,
                        flags=flags,
                        age=period * 7 + j % 7 + 0.25,
                        wheel=j % 4 == 0,
                    )
                )
    watch = ranked([r for r in rows if r["age"] < 7], funds)
    close = date(2030, 1, 31)
    quotes = []
    for i, (t, *_) in enumerate(watch):
        price = 100 + 20 * i
        k = price * 0.95
        mid = 2 + i * 0.25
        quotes.append(
            dict(
                ticker=t,
                price=price,
                change=(-1) ** (i + 1) * (0.065 - i * 0.01),
                close=str(close),
                rv=0.21 + i * 0.043,
                iv=implied(price, k, 29, mid),
                strike=k,
                exp=str(close + timedelta(days=29)),
                bid=mid - 0.1,
                ask=mid + 0.1,
                mid=mid,
                margin=21 - i * 4,
                pe=17 + 12 * i,
                debt=0.2 * i,
                pfcf=14 + 6 * i,
                asof=str(close),
            )
        )
    indices = {
        t: dict(close=str(close), price=v, delta=d, change=d / (v - d))
        for t, v, d in zip(BENCHMARKS, [500, 400, 200, 20, 4], [3, -4, -7, 2, 0.05])
    }
    return (
        "2030-01-31 · simulated",
        dict.fromkeys(subs, True),
        rows,
        quotes,
        indices,
        funds,
    )
