# Reddit Investment Monitor

**English** · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

[![Offline demo](https://github.com/ariesmayol/reddit-investment-monitor/actions/workflows/demo.yml/badge.svg)](https://github.com/ariesmayol/reddit-investment-monitor/actions/workflows/demo.yml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB)](pyproject.toml)
[![License MIT](https://img.shields.io/badge/license-MIT-08776b)](LICENSE)

Reddit Investment Monitor helps investors decide which stocks and themes to follow up on this week and which Reddit posts to read first.

Seeing the same story in several subreddits can make a stock look suddenly popular. Even a genuine rise in mentions might just reflect a busier week across the forums you follow. The dashboard groups duplicate posts it can identify, then compares the last seven days with the previous seven. You can see whether the stock gained a larger share of the discussion and which communities started mentioning it.

To find out what people disagree about, look at the themes associated with the ticker and the shortlist of longer posts. The private dashboard flags references to filings, valuation and risk, then links to the original posts so you can check the arguments yourself. Mention counts alone can't tell you whether readers are bullish or bearish.

Python generates static dashboards and reports without requiring an LLM, database or web server. Private runs can generate an [optional LLM brief](#optional-llm-brief) from aggregate data to summarize weekly changes, identify rising themes and suggest questions to investigate. This feature is off by default and supports local models or a cloud API.

**[Open the dashboard](https://ariesmayol.github.io/reddit-investment-monitor/)** · [中文看板](https://ariesmayol.github.io/reddit-investment-monitor/zh.html) · [日本語](https://ariesmayol.github.io/reddit-investment-monitor/ja.html) · [Offline sandbox](https://ariesmayol.github.io/reddit-investment-monitor/sandbox.html) · [Sample report](docs/demo.md) · [Create a private copy](https://github.com/ariesmayol/reddit-investment-monitor/generate)

[![Simulated Reddit dashboard showing unusual attention, cross-community reach, emerging narratives and the research shortlist](docs/images/dashboard-en.png)](https://ariesmayol.github.io/reddit-investment-monitor/)

[Quick start](#quick-start) · [Install the skill](#install-the-skill) · [Method](#how-to-read-the-dashboard) · [Private setup](#private-setup) · [LLM settings](#optional-llm-brief) · [Troubleshooting](#troubleshooting) · [Contributing](#contributing) · [License](#license)

## Choose a mode

| Mode | Reddit discussions | Market data | Requirements |
| --- | --- | --- | --- |
| Public dashboard | Fixed simulations | TradingView charts, possibly delayed | Browser and internet |
| Offline sandbox | Fixed simulations | Fictional tickers, prices and options | Browser and the downloaded HTML file |
| Private collection | Your authorized Reddit sample | Third-party snapshots | Python, internet and approved access |

> [!NOTE]
> **Why simulate Reddit activity?** Everyone can reproduce the example without an API key or republishing anyone’s posts. The public scores and themes do not describe current Reddit sentiment. Selecting NVDA, TSLA, AMD, MSFT, SPY or QQQ loads a [TradingView chart](https://www.tradingview.com/widget-docs/widgets/charts/advanced-chart/) in your browser.

## Quick start

For a first look, open the [public dashboard](https://ariesmayol.github.io/reddit-investment-monitor/). In the simulated example, NVDA appears in 16 of 79 stories in week one and 27 of 99 in week two. Its share rises from 20.25% to 27.27%, a gain of **7.02 percentage points**. Over the same period, the number of communities mentioning NVDA rises from two to five.

Suppose you want to check the assumptions behind an NVDA valuation. The research shortlist points to a simulated 350-word post in r/ValueInvesting that mentions filings, valuation and risk. In a private run, click the ticker in that row to read the original post.

To build all three language versions locally, use Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```sh
git clone https://github.com/ariesmayol/reddit-investment-monitor.git
cd reddit-investment-monitor
uv run --frozen python -m insights demo
```

With pip, activate a fresh virtual environment, run `python -m pip install --require-hashes -r requirements.txt`, then `python -m insights demo`. Run commands from the repository root.

Open files directly from `build/demo/`. The first dependency installation needs internet access. The demo build itself makes no API calls.

| Output | English | Simplified Chinese | Japanese |
| --- | --- | --- | --- |
| Dashboard with online charts | `index.html` | `zh.html` | `ja.html` |
| Self-contained sandbox | `sandbox.html` | `sandbox-zh.html` | `sandbox-ja.html` |
| Sample report and ticker counts | `report.md`, `tickers.csv` | Same files, English labels | Same files, English labels |

In the sandbox, filter for `ZETAQ`, switch between candles and a line chart, or toggle the 20-session moving average. Change the assumed decline in the put calculator to see the cash requirement and potential loss. Reloading or switching languages resets the inputs.

## Install the skill

[reddit-insights](skills/reddit-insights/SKILL.md) runs independently in Claude Code, Codex and other [Agent Skills](https://agentskills.io/specification) clients. Scan approved subreddits directly or analyze a saved report without deploying the dashboard, creating a GitHub copy or scheduling a workflow.

Install with Node.js and npx. Offline examples and saved reports need only Python 3.11+. Direct scans also need [uv](https://docs.astral.sh/uv/) and approved Reddit API access for your use case.

```sh
npx skills add ariesmayol/reddit-investment-monitor --skill reddit-insights -a claude-code codex
```

For one client, keep only its name after `-a`. For other clients, run `npx skills add ariesmayol/reddit-investment-monitor --skill reddit-insights` to choose an agent, or copy the entire [skill directory](skills/reddit-insights/) to your client's skills folder.

| Client | First prompt |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `/reddit-insights Show how attention to ZETAQ changed in the demo.` |
| [Codex](https://developers.openai.com/codex/skills/) | `$reddit-insights Summarize AI bubble mentions in the demo.` |

**On-demand collection**. With [approved access](https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy), set `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` and `REDDIT_USER_AGENT` in your environment or `~/.config/reddit-insights/.env`. Keep credentials out of chat and Git. Try `$reddit-insights Compare NVDA discussions in r/stocks and r/ValueInvesting this week versus last week and include reading links.`

Run these commands from the installed skill directory. The first runs offline. The second uses uv to install script dependencies and reads Reddit.

```sh
python3 scripts/scan.py --demo --ticker NVDA
uv run --no-project --script scripts/scan.py --live --subs stocks ValueInvesting --ticker NVDA --links
```

Add `--lang zh`, `--lang ja`, `--topic "AI bubble"` or `--html review.html` as needed. Each scan compares consecutive seven-day windows using up to 500 recent posts per community by default. The agent receives counts, screening cues and optional links. No separate LLM API is called. Single-community scans support rankings and themes. Reach comparisons need multiple communities.

For saved reports, supply the generated `report.md` path or name your private template copy as `OWNER/REPO`. GitHub access requires an authenticated `gh` CLI with repository access. The reader uses the latest successful run's `private-report` artifact. Use a saved report if the artifact has expired. Request `--links` only for original reading links. Check how your agent handles private data before sharing a report.

You can also try the offline example from this repository's root.

```sh
python3 skills/reddit-insights/scripts/report.py --demo --ticker ZETAQ
```

## How to read the dashboard

| Panel | What qualifies | How to interpret it |
| --- | --- | --- |
| Unusual attention | At least three recent stories, with both count and share rising | Ranked by gain in share of all distinct stories |
| Cross-community reach | At least two current communities, including one absent last week | Ordered by first observation this week. A plus sign marks a new community |
| Emerging narratives | Same growth test applied to macro and industry keywords | Co-mentions show related tickers. The vocabulary limits what can surface |
| Research shortlist | A ticker, at least 250 words and two or more cues from filings, valuation, figures and risks | Up to ten reading candidates, at most two per community |

Each discovery window credits a repeated story to its first observed community. Explicit crossposts use the parent ID when available. Identical normalized bodies of at least 120 characters are grouped by hash. Short copies and paraphrases can slip through. Incomplete coverage can exaggerate changes. Timing alone cannot establish influence.

The shortlist awards 25 points per cue category. Word count divided by 60 and reply count divided by two each add up to 20 points. The score cannot verify the author’s claims.

<details>
<summary>Watchlist, market comparisons and options assumptions</summary>

- **Watchlist** requires three distinct stories and two communities. Add one point per story, one per distinct headline hit and up to four for additional communities. Up to eight stocks and two funds qualify. The watchlist uses body hashes for long duplicates and counts community appearances separately.
- **Discussion sources** compares ValueInvesting and SecurityAnalysis with wallstreetbets. Community membership does not identify investor type. English keyword rules can miss irony, negation or new themes.
- **Charts** show up to six months of daily bars in windows of 21, 63 or 126 sessions. Check the close date and exchange before comparing symbols.
- **Put screen** prefers 30 days to expiry and 95% of spot. It accepts 21–45 days, strikes from 90% of spot to below spot, positive uncrossed bids and spreads at most 20% of midpoint. Estimated European IV assumes 4% interest and zero dividends. RV20 annualizes the sample standard deviation of 20 adjusted daily log returns by √252.
- **Stress test** assumes full assignment at 100 shares per contract, even above strike. Enter existing shares once per ticker. P/L includes changes in existing holdings and excludes fees, taxes and early exercise.

</details>

## Private setup

Review the [Reddit Data API Wiki](https://support.reddithelp.com/hc/en-us/articles/16160319875092-Reddit-Data-API-Wiki) and [Responsible Builder Policy](https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy). Use live mode only with approval covering your use case. The optional adapter depends on continued PRAW and API availability.

1. Edit [config.yaml](config.yaml). Defaults cover ten communities and up to 500 posts each. Use at least two unique communities, a `post_limit` of 1–1000 and uppercase `equities` and `funds` of 1–5 letters. Quote YAML values such as `"ON"`. These settings affect live mode only.
2. Copy [.env.example](.env.example) to `.env` if you do not already have one. Set `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` and a descriptive `REDDIT_USER_AGENT`. Keep credentials private.
3. Run `uv run --frozen python -m insights live`. Check the timestamp and coverage table in `build/live/index.html`, `build/live/zh.html` or `build/live/ja.html`. The same folder contains `report.md` and `tickers.csv`.

> [!IMPORTANT]
> The read-only collector processes titles and bodies in memory and uses reply counts without fetching comment text. Reports omit post text and usernames. **Private HTML can contain links to shortlisted Reddit posts.** The Markdown and CSV omit those links. Keep live files, credentials and the fundamentals cache out of public commits, Pages and issue reports.

### Schedule a private run

1. [Use the template](https://github.com/ariesmayol/reddit-investment-monitor/generate), choose **Private**, keep `main` as the default branch and enable Actions.
2. Under **Settings → Secrets and variables → Actions**, add the three Reddit settings as repository **secrets**. Create the **variable** `ENABLE_LIVE` with value `true`.
3. Run **Actions → Private monitor → Run workflow**. Download `private-report` from a successful run. The one-day artifact contains `index.html`, `zh.html`, `ja.html`, `report.md` and `tickers.csv`.

The [workflow](.github/workflows/live.yml) is scheduled for 23:30 UTC daily (07:30 the next day in Beijing). It has read-only repository access and never commits reports. Disable `ENABLE_LIVE` to stop collection. Check your data permissions and Actions costs before enabling remote runs.

## Optional LLM brief

The four discovery panels and market calculations run without a model. Expand **LLM API settings** on the dashboard to generate non-secret settings. The browser never calls a model. Never paste credentials into the page.

- **Private GitHub Actions**. In your private copy, open **Settings → Secrets and variables → Actions**. Create three individual repository secrets named `LLM_API_KEY`, `LLM_BASE_URL` and `LLM_MODEL`. Under **Variables**, set `LLM_ENABLED=true` to opt in. Other settings are optional variables. Secrets take precedence over legacy URL and model variables. Remove those variables after migration. A remote model provider still receives the selected aggregates.
- **Local inference**. Start a local inference server and run Python on the same computer. In `.env`, set `LLM_ENABLED=true`, `LLM_LOCAL_ONLY=true`, `LLM_BASE_URL=http://127.0.0.1:11434/v1` and `LLM_MODEL` to your installed model. No API key is sent. Confirm your inference server runs locally without forwarding requests. Reddit and quote collection still require internet access.

| Setting | Value |
| --- | --- |
| `LLM_ENABLED` | Defaults to `false`. Set to `true` only with permission to process the aggregates |
| `LLM_LOCAL_ONLY` | When true, only loopback inference is allowed. The client ignores proxy environment settings and refuses redirects |
| `LLM_BASE_URL` | HTTPS [Chat Completions](https://platform.openai.com/docs/api-reference/chat/create) base URL, without `/chat/completions`. A local server can use `http://localhost:11434/v1` without a key |
| `LLM_MODEL` | Model ID supplied by your provider |
| `LLM_LANGUAGE` | `zh`, `en` or `ja`. All HTML files share the same generated text |
| `LLM_MAX_TOKENS` | Output limit, 128–2000, default 600. Input tokens are separate |
| `LLM_MODULES` | Comma-separated `brief` for attention and reach, `themes` for narrative changes, `questions` for verification prompts using all three tables |

Regenerate the private report to apply. The live build makes at most one model request, using selected aggregate tables, window totals and coverage warnings. It excludes individual posts, comments, usernames, links, the shortlist and private holdings. The result appears only in private HTML. A failed request leaves Python output available. The demo never uses credentials. Provider charges may apply. On hosted Actions runners, localhost refers to the runner.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Blank market chart | Try **Reload chart** or **Open on TradingView**. The sandbox works offline |
| Missing ticker | Check the symbol lists, ambiguity filters and minimum story and community counts |
| Unexpected spike | Check coverage. A busy community may hit the post limit before reaching 14 days |
| Old report or missing prices | Check the timestamp and workflow logs. Failed runs may leave old files. Dashes indicate unavailable values |
| Skipped workflow | Confirm the repository is private, the branch is `main` and `ENABLE_LIVE` is a variable set to `true` |

## Contributing

[Open an issue](https://github.com/ariesmayol/reddit-investment-monitor/issues) with a minimal synthetic example, expected behavior and actual output. For pull requests, include a regression test and keep all fixtures fictional.

| Files | Responsibility |
| --- | --- |
| [market.py](insights/market.py) · [ticker_extractor.py](insights/ticker_extractor.py) | Collection and symbol matching |
| [discovery.py](insights/discovery.py) · [radar.py](insights/radar.py) | Deduplication, topics and ranking |
| [quotes.py](insights/quotes.py) · [trading.py](insights/trading.py) | Market snapshots and scenarios |
| [digest.py](insights/digest.py) · [locale_zh.py](insights/locale_zh.py) · [locale_ja.py](insights/locale_ja.py) | Reports, templates and localization |
| [tests](tests/) · [docs](docs/) | Offline tests and published demo |

Run the tests. If you change generated output, also rebuild and copy the demo files and skill fixture checked by [CI](.github/workflows/demo.yml).

```sh
uv run --frozen python -m unittest discover -s tests
uv run --frozen python -m insights demo
cp build/demo/index.html build/demo/zh.html build/demo/ja.html build/demo/sandbox.html build/demo/sandbox-zh.html build/demo/sandbox-ja.html docs/
cp build/demo/report.md docs/demo.md
cp build/demo/report.md skills/reddit-insights/references/demo.md
```

## License

The project code uses the [MIT license](LICENSE). [TradingView Lightweight Charts™](https://www.tradingview.com/) 5.4.0 is bundled under [Apache 2.0](insights/vendor/LICENSE) with its [notice](insights/vendor/NOTICE). Data rights remain with the providers. Review [Yahoo Finance redistribution restrictions](https://help.yahoo.com/kb/account/SLN2310.html) and applicable Nasdaq and Finviz terms. Provider availability, delays and coverage vary.

Independent educational project, unaffiliated with Reddit or market data providers. Attention does not predict returns. The software does not place orders or provide investment advice.
