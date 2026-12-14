# Reddit Investment Monitor

[![Offline demo](https://github.com/ariesmayol/reddit-investment-monitor/actions/workflows/demo.yml/badge.svg)](https://github.com/ariesmayol/reddit-investment-monitor/actions/workflows/demo.yml)
[![License MIT](https://img.shields.io/badge/license-MIT-08776b)](LICENSE)

Explore stock and ETF charts, compare simulated community activity, and stress-test cash-secured puts. The public market chart requires internet access. Python builds the offline sandbox and private snapshots without an LLM, database or web server.

**[简体中文版](https://ariesmayol.github.io/reddit-investment-monitor/zh.html)** · [中文离线模拟](https://ariesmayol.github.io/reddit-investment-monitor/sandbox-zh.html) · **[Open the interactive demo](https://ariesmayol.github.io/reddit-investment-monitor/)** · [Read the sample report](docs/demo.md) · [Create a private copy](https://github.com/ariesmayol/reddit-investment-monitor/generate)

Select NVDA, TSLA, AMD, MSFT, SPY or QQQ to load a [TradingView market chart](https://www.tradingview.com/widget-docs/widgets/charts/advanced-chart/) directly in your browser.

> [!NOTE]
> **Why do we use simulated Reddit data?**
>
> Fixed examples let anyone explore how the scores and themes are calculated without a Reddit API key or the need to republish anyone’s posts. They also make the results easy to reproduce. Only the TradingView chart uses real market data, which may be delayed. The scores and themes don’t reflect current Reddit sentiment.
>
> In the offline sandbox, prices and options contracts are fictional too.

## Reddit discovery

Start with the two most recent seven-day windows. Each window counts an identical long post once, assigning it to its first observed community. Explicit crossposts use the parent ID when available. Rewrites and short copies may still count twice.

- **Unusual attention** ranks tickers by the increase in their share of all distinct stories. Both count and share must rise, with at least three recent stories. A move from 2% to 5% adds three percentage points.
- **Cross-community reach** shows where each ticker appeared first this week. A plus sign marks communities absent last week. At least two communities and one new appearance are required. The order cannot establish influence.
- **Emerging narratives** applies the same share test to a fixed vocabulary of macro and industry themes. Co-mentions identify related symbols. Themes outside the vocabulary will be missed.
- **Research shortlist** requires a ticker, 250 words and at least two cues from filings, valuation, figures and risk. Each cue earns 25 points. Word count divided by 60 and replies divided by two each contribute up to 20 points. The top ten include at most two posts per community. Open the private HTML report to review original posts. Public examples are fictional.

All four modules run in Python without LLM calls. Partial coverage can exaggerate changes. A high score does not verify a claim.

## Run the demo

With Python 3.11+ and [uv](https://docs.astral.sh/uv/), run from the project root.

```sh
git clone https://github.com/ariesmayol/reddit-investment-monitor.git
cd reddit-investment-monitor
uv run --frozen python -m insights demo
```

Open `build/demo/index.html` with internet access for market charts or use [the offline sandbox](https://ariesmayol.github.io/reddit-investment-monitor/sandbox.html) locally at `build/demo/sandbox.html`. The sandbox uses fictional symbols, quotes and contracts. Try ZETAQ in the filter and change the decline assumption in the stress calculator. The Markdown report and CSV also use fictional assets.

For pip, use a fresh virtual environment and run `python -m pip install --require-hashes -r requirements.txt`, followed by `python -m insights demo`.

## What to look for

| Question | Dashboard panel |
| --- | --- |
| Is a topic spreading beyond one community? | Ranked watchlist, distinct stories, headline counts and community coverage |
| What changed this week? | Consecutive seven-day windows, five-session returns and macro themes |
| Is discussion concentrated in speculative forums? | ValueInvesting and SecurityAnalysis versus wallstreetbets |
| What assumptions drive a put quote? | Bid, ask, estimated IV, realized volatility and spread |
| How much cash would full assignment require? | Editable positions, break-even prices, cash shortfall and stressed P/L |
| Which fundamentals are missing? | Margin, P/FCF, debt/equity and P/E screens |

## Optional private data collection

Live mode requires your own approved access. Review the [Reddit Data API policy](https://support.reddithelp.com/hc/en-us/articles/16160319875092-Reddit-Data-API-Wiki) and [migration guidance](https://developers.reddit.com/docs/guides/migrate/public-api). The PRAW adapter depends on continued API availability. The simulator works independently.

1. Edit [config.yaml](config.yaml) to choose communities, the maximum number of posts per community and the ticker universe. The starter list is intentionally small. Quote ambiguous YAML values such as `"ON"`.
2. Copy `.env.example` to `.env` locally. Supply your Reddit client ID, client secret and a descriptive user agent. Keep the file private.
3. Run `uv run --frozen python -m insights live`. Results go to `build/live/`. The program processes post titles and bodies in memory. It does not collect comments or write post text, usernames or Reddit links to reports.
4. Check the timestamp and coverage table. A failed collection can leave an earlier report on disk. Missing quotes appear as dashes.

### Schedule in GitHub Actions

Use **Use this template → Create a new repository** and choose **Private**. Keep the default branch named `main`. In the private copy, open **Settings → Secrets and variables → Actions**.

* Add repository secrets named `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` and `REDDIT_USER_AGENT`.
* Set the repository **variable** `ENABLE_LIVE` to `true`. Enable Actions and run **Private monitor** manually for the first check.
* The workflow schedules a daily run at 23:30 UTC. Open a successful run and download the one-day `private-report` artifact. Disable the variable to stop collection.

The public repository runs offline tests. The private workflow has read-only repository permissions and never commits reports. Keep live output out of Pages, commits and public artifacts. Only enable remote processing if your permissions cover it. GitHub Actions usage may incur charges.

## Method and limitations

- A ticker needs at least three distinct stories in two communities. The score adds one per story, one per distinct title hit and up to four points for additional communities. The board selects up to eight equity candidates and two funds. Long identical bodies are counted once for scoring. Short posts and individual community counts can include duplicates.
- English keyword rules flag six macro themes. A prediction cue requires bubble, AI, a burst term and next-year language in the same sentence, with some exclusions. Irony, quotations and alternate phrasing can defeat the rules.
- The optional data adapters use Yahoo Finance, Nasdaq and Finviz. They may change, throttle or stop responding. The displayed prices may be stale or asynchronous. Review each provider’s terms before using them. [Yahoo Finance restricts redistribution](https://help.yahoo.com/kb/account/SLN2310.html).
- The put screen prefers 30 days to expiry and a strike at 95% of spot within 21–45 days and 90–100% of spot. It rejects crossed quotes, zero bids and spreads over 20% of midpoint. The model estimates European IV at 4% interest and zero dividends. RV20 annualizes the sample standard deviation of 20 adjusted daily log returns by √252.
- The calculator assumes full assignment at 100 shares per contract, even above strike. Existing shares are marked from the reference close. It excludes fees, taxes and early exercise. Browser inputs stay on the page.

Educational software only. The tool does not place orders. A high rank measures attention and cannot establish expected returns.

## Development

Run `uv run --frozen python -m unittest discover -s tests`. After changing the renderer, regenerate the fixtures with `uv run --frozen python -m insights demo`, then copy `index.html`, `zh.html`, `sandbox.html` and `sandbox-zh.html` from `build/demo/` to `docs/` and `report.md` to `docs/demo.md`. CI verifies all five files.

[MIT license](LICENSE) for the software. Third-party data rights remain with their providers. This is an independent project with no affiliation with Reddit or any market data provider.

## Chart controls

In the offline sandbox or a private snapshot, select a watchlist symbol to inspect its daily candles and volume. Switch to a line chart, toggle the 20-session moving average or choose 21, 63 or 126 sessions. Prices and indicators are snapshots. The live adapter obtains up to six months of daily bars from Yahoo Finance. The sandbox generates deterministic fictional bars, and its external link opens a blank TradingView workspace. In private mode the link passes the selected symbol to TradingView. Verify the exchange when symbols overlap.

[TradingView Lightweight Charts™](https://www.tradingview.com/) 5.4.0 is bundled unmodified from the npm standalone production build under its own [Apache 2.0 license](insights/vendor/LICENSE) and [notice](insights/vendor/NOTICE). Chart rendering works locally. No brokerage account is connected.
