"""Shared table model for GitHub and the private HTML dashboard."""

from .market import FUNDS


def attention(rows, t):
    hits = [r for r in rows if t in r["tickers"]]
    research = sum(p["sub"] in ("ValueInvesting", "SecurityAnalysis") for p in hits)
    wsb = sum(p["sub"] == "wallstreetbets" for p in hits)
    return (
        len(hits),
        research,
        wsb,
        len({p.get("story", p["id"]) for p in hits}),
        sum(t in p.get("headline", []) for p in hits),
    )


def quality(q):
    checks = {
        "margin": lambda x: x > 0,
        "pfcf": lambda x: x > 0,
        "debt": lambda x: 0 <= x < 2,
        "pe": lambda x: 0 < x < 50,
    }
    if any(q.get(k) is None for k in checks):
        return "Incomplete"
    return str(sum(test(q[k]) for k, test in checks.items())) + "/4"


def assignment(q, count=1):
    gross = 100 * count * q["strike"]
    net = gross - 100 * count * q["mid"]
    return gross, net, 100 * count * q["price"] * 0.8 - net


def tables(recent, prior, quotes, funds=FUNDS):
    social, prices, vol, risk, quality_rows = [], [], [], [], []
    gross = loss = 0
    market = {q["ticker"]: q for q in quotes}
    for t in market:
        q = market.get(t, {})
        a, r, w, u, h = attention(recent, t)
        b, ro, wo, _, _ = attention(prior, t)
        social.append([t, f"{ro} → {r}", f"{wo} → {w}", f"{u}/{a}", h])
        signal = "—"
        if "change" in q:
            if a > b and q["change"] < 0:
                signal = "Down, more posts"
            elif a > b and q["change"] > 0:
                signal = "Up, more posts"
            else:
                signal = "Flat attention" if a == b else "Fewer posts"

        def fmt(k, spec=".2f"):
            return format(q[k], spec) if q.get(k) is not None else "—"

        prices.append(
            [
                t,
                q.get("close", "—"),
                fmt("price"),
                fmt("change", "+.1%"),
                f"{b} → {a}",
                signal,
            ]
        )
        if "iv" in q:
            vol.append(
                [
                    t,
                    q["exp"],
                    fmt("strike"),
                    fmt("bid") + " / " + fmt("ask"),
                    fmt("iv", ".1%"),
                    fmt("rv", ".1%"),
                    f"{100 * (q['iv'] - q['rv']):+.1f}",
                ]
            )
            g, n, pnl = assignment(q)
            risk.append([t, f"{g:,.0f}", f"{n / 100:.2f}", f"{pnl:+,.0f}"])
            gross += g
            loss += pnl
        else:
            vol.append([t, "—", "—", "—", "—", fmt("rv", ".1%"), "—"])
        if t not in funds:
            quality_rows.append(
                [
                    t,
                    q.get("asof", "—") + (" cached" if q.get("cached") else ""),
                    fmt("margin", ".1f"),
                    fmt("pfcf"),
                    fmt("debt"),
                    fmt("pe"),
                    quality(q),
                ]
            )
    scenario = (
        f"One contract per quote requires ${gross:,.0f} if all puts are assigned. A 20% decline implies P/L of ${loss:+,.0f}."
        if risk
        else "No valid put quotes."
    )
    return [
        (
            "Discussion sources",
            "Research covers ValueInvesting and SecurityAnalysis. WSB covers wallstreetbets. Arrows compare consecutive seven-day windows. These groups describe forums, not investor identity.",
            ["Ticker", "Research", "WSB", "Unique / posts", "Title hits"],
            social,
        ),
        (
            "Price and attention",
            "Five trading sessions versus seven calendar days of discussion.",
            ["Ticker", "US close date", "Close", "5 days", "Posts", "Pattern"],
            prices,
        ),
        (
            "Put volatility",
            "Closest to 30 days and 95% of spot. European model approximation from delayed quotes. IV minus realized volatility is in percentage points.",
            ["Ticker", "Expiry", "Strike", "Bid / ask", "Est. IV", "RV20", "Gap"],
            vol,
        ),
        (
            "Assignment scenario",
            scenario + " Assumes 100 shares per contract, midpoint fills and no fees.",
            ["Ticker", "Cash needed", "Break-even", "P/L at −20%"],
            risk,
        ),
        (
            "Fundamentals",
            "One point each for positive margin, positive P/FCF, debt/equity in [0, 2) and P/E in (0, 50). Cached values expire after seven days.",
            ["Ticker", "Observed", "Margin %", "P/FCF", "D/E", "P/E", "Checks"],
            quality_rows,
        ),
    ]
