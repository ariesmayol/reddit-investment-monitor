"""Delayed US market snapshots. No order entry or account access."""

import json
import math
import statistics
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from .series import candles
import requests
from bs4 import BeautifulSoup

from .market import FUNDS, OUT
from .radar import ranked

NY = ZoneInfo("America/New_York")
BENCHMARKS = ("SPY", "QQQ", "SMH", "^VIX", "^TNX")
RATE = 0.04


def get(url, **params):
    r = requests.get(
        url, params=params, headers={"User-Agent": "Mozilla/5.0"}, timeout=15
    )
    r.raise_for_status()
    return r


def history(t, today):
    data = get(
        "https://query1.finance.yahoo.com/v8/finance/chart/" + t,
        interval="1d",
        range="6mo",
    ).json()["chart"]["result"][0]
    raw = data["indicators"]["quote"][0]["close"]
    adj = data["indicators"]["adjclose"][0]["adjclose"]
    dates = [datetime.fromtimestamp(x, NY).date() for x in data["timestamp"]]
    valid = [(d, p, a) for d, p, a in zip(dates, raw, adj) if p and a and d < today]
    d, spot, _ = valid[-1]
    if (today - d).days > 5 or len(valid) < 21:
        raise ValueError("missing history")
    prices = [v[2] for v in valid[-21:]]
    rv = statistics.stdev(
        math.log(b / a) for a, b in zip(prices, prices[1:])
    ) * math.sqrt(252)
    bars = candles(dates, data["indicators"]["quote"][0], today)
    return dict(
        bars=bars,
        close=d.isoformat(),
        price=spot,
        delta=prices[-1] - prices[-6],
        change=prices[-1] / prices[-6] - 1,
        rv=rv,
    )


def fundamentals(t):
    soup = BeautifulSoup(
        get("https://finviz.com/quote.ashx", t=t).content, "html.parser"
    )
    values = {}
    for tr in soup.select(".snapshot-table2 tr"):
        cells = [td.get_text(strip=True) for td in tr.find_all("td")]
        values.update(zip(cells[::2], cells[1::2]))

    def number(k):
        try:
            x = float(values[k].rstrip("%"))
            return x if math.isfinite(x) else None
        except (KeyError, ValueError):
            return None

    return dict(
        margin=number("Profit Margin"),
        pe=number("P/E"),
        debt=number("Debt/Eq"),
        pfcf=number("P/FCF"),
    )


def put_value(s, k, years, vol):
    norm = statistics.NormalDist().cdf
    v = vol * math.sqrt(years)
    d = (math.log(s / k) + RATE * years) / v + v / 2
    return k * math.exp(-RATE * years) * norm(v - d) - s * norm(-d)


def implied(s, k, days, mid):
    lo, hi = 0.0001, 5.0
    y = days / 365
    if not put_value(s, k, y, lo) < mid < put_value(s, k, y, hi):
        return None
    for _ in range(48):
        v = (lo + hi) / 2
        if put_value(s, k, y, v) < mid:
            lo = v
        else:
            hi = v
    return (lo + hi) / 2


def contract(rows, spot, today, asof):
    exp = None
    quotes = []
    for r in rows:
        if r.get("expirygroup"):
            exp = datetime.strptime(r["expirygroup"], "%B %d, %Y").date()
            continue
        if not exp or not 21 <= (exp - today).days <= 45:
            continue
        try:
            k, b, a = (
                float(str(r[x]).replace(",", "")) for x in ("strike", "p_Bid", "p_Ask")
            )
        except (KeyError, ValueError):
            continue
        if 0.90 * spot <= k < spot and 0 < b <= a and (a - b) / ((a + b) / 2) <= 0.20:
            quotes.append(
                (abs((exp - today).days - 30), abs(k / spot - 0.95), exp, k, b, a)
            )
    if not quotes:
        return {}
    _, _, exp, k, b, a = min(quotes)
    mid = (a + b) / 2
    iv = implied(spot, k, (exp - asof).days, mid)
    if iv is None:
        return {}
    return dict(exp=exp.isoformat(), strike=k, bid=b, ask=a, mid=mid, iv=iv)


def snapshot(t):
    now = datetime.now(NY)
    # Ignore the current daily bar until after the US close.
    today = now.date()
    result = dict(ticker=t, observed=now.isoformat())
    try:
        result.update(history(t, today + timedelta(days=int(now.hour >= 17))))
    except Exception as exc:
        print(t, "history", type(exc).__name__)
    if "price" in result:
        try:
            data = get(
                f"https://api.nasdaq.com/api/quote/{t}/option-chain",
                assetclass="etf" if t in FUNDS else "stocks",
                limit=1000,
                money="all",
                fromdate=today + timedelta(days=21),
                todate=today + timedelta(days=45),
            ).json()
            result.update(
                contract(
                    data["data"]["table"]["rows"],
                    result["price"],
                    today,
                    date.fromisoformat(result["close"]),
                )
            )
        except Exception as exc:
            print(t, "chain", type(exc).__name__)
    print(t, sorted(result), flush=True)
    return result


FIELDS = ("margin", "pfcf", "debt", "pe")


def apply_fundamentals(quotes, cache, today, fetch):
    for q in quotes:
        t = q["ticker"]
        if t in FUNDS:
            continue
        old = cache.get(t, {})
        try:
            data = fetch(t)
        except Exception as exc:
            print(t, "fundamentals", type(exc).__name__)
            data = {}
        if all(data.get(k) is not None for k in FIELDS):
            cache[t] = {**{k: data[k] for k in FIELDS}, "asof": today.isoformat()}
            q.update(cache[t])
        elif old and 0 <= (today - date.fromisoformat(old["asof"])).days <= 7:
            q.update(old, cached=True)
        else:
            q.update(data)
            cache.pop(t, None)


def paced_fetch(t):
    time.sleep(5)
    return fundamentals(t)


def benchmark(t):
    now = datetime.now(NY)
    try:
        return history(t, now.date() + timedelta(days=int(now.hour >= 17)))
    except Exception as exc:
        print(t, "benchmark", type(exc).__name__)
        return {}


def collect_quotes(rows):
    OUT.mkdir(parents=True, exist_ok=True)
    watch = [item[0] for item in ranked([p for p in rows if p["age"] < 7], FUNDS)]
    with ThreadPoolExecutor(3) as pool:
        quotes = list(pool.map(snapshot, watch))
        indices = dict(zip(BENCHMARKS, pool.map(benchmark, BENCHMARKS)))
    (OUT / "indices.json").write_text(json.dumps(indices, allow_nan=False))
    file = OUT / "fundamentals.json"
    cache = json.loads(file.read_text()) if file.exists() else {}
    apply_fundamentals(quotes, cache, datetime.now(NY).date(), paced_fetch)
    file.write_text(json.dumps(cache, indent=2, sort_keys=True, allow_nan=False) + "\n")
    return quotes, indices
