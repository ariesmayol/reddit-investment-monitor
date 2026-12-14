# Reddit Investment Monitor

[![Offline demo](https://github.com/ariesmayol/reddit-investment-monitor/actions/workflows/demo.yml/badge.svg)](https://github.com/ariesmayol/reddit-investment-monitor/actions/workflows/demo.yml)
[![License MIT](https://img.shields.io/badge/license-MIT-08776b)](LICENSE)

Track which tickers are getting attention across investing communities, compare the discussion with market moves, and stress-test cash-secured puts. Python builds one self-contained HTML file. No LLM, database or web server required.

**[Open the interactive demo](https://ariesmayol.github.io/reddit-investment-monitor/)** · [Read the sample report](docs/demo.md) · [Create a private copy](https://github.com/ariesmayol/reddit-investment-monitor/generate)

The public demo uses **synthetic data**. Start by filtering for `ZETAQ`. Then change the decline assumption or add a second put in the stress calculator. The filter affects research tables only. The calculator keeps all positions in the scenario.

## Run the demo

With Python 3.11+ and [uv](https://docs.astral.sh/uv/), run from the project root.

```sh
git clone https://github.com/ariesmayol/reddit-investment-monitor.git
cd reddit-investment-monitor
uv run --frozen python -m insights demo
```

Open `build/demo/index.html`. The same directory includes a Markdown report and a ticker CSV. After installing dependencies, the demo runs offline. You can also open [the bundled HTML](docs/index.html) locally without installing Python.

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

Run `uv run --frozen python -m unittest discover -s tests`. After changing the renderer, regenerate the fixtures with `uv run --frozen python -m insights demo`, then copy only `build/demo/index.html` and `build/demo/report.md` to `docs/index.html` and `docs/demo.md`. CI verifies both.

[MIT license](LICENSE) for the software. Third-party data rights remain with their providers. This is an independent project with no affiliation with Reddit or any market data provider.

## Chart controls

Select a watchlist symbol to inspect its daily candles and volume. Switch to a line chart, toggle the 20-session moving average or choose 21, 63 or 126 sessions. Prices and indicators are snapshots. The live adapter obtains up to six months of daily bars from Yahoo Finance. The public demo generates deterministic fictional bars, and its external link opens a blank TradingView workspace. In private mode the link passes the selected symbol to TradingView. Verify the exchange when symbols overlap.

[TradingView Lightweight Charts™](https://www.tradingview.com/) 5.4.0 is bundled unmodified from the npm standalone production build under its own [Apache 2.0 license](insights/vendor/LICENSE) and [notice](insights/vendor/NOTICE). Chart rendering works locally. No brokerage account is connected.
