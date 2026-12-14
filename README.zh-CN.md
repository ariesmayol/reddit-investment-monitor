# Reddit Investment Monitor · Reddit 投资观察

[English](README.md) · **简体中文** · [日本語](README.ja.md)

[![离线演示测试](https://github.com/ariesmayol/reddit-investment-monitor/actions/workflows/demo.yml/badge.svg)](https://github.com/ariesmayol/reddit-investment-monitor/actions/workflows/demo.yml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB)](pyproject.toml)
[![MIT 许可证](https://img.shields.io/badge/license-MIT-08776b)](LICENSE)

Reddit 投资观察帮你从多个投资社区的帖子里挑出本周值得跟进的股票和话题，决定先读哪几篇原帖。

同一条消息在几个社区反复出现，很容易让人觉得某只股票突然火了。即使提到它的帖子确实多了，也可能只是这周整个社区发帖更多。看板会先合并能识别的重复帖子，再对比最近 7 天和此前 7 天，看看这只股票在全部讨论中所占的比例有没有上升，哪些社区开始提到它。

如果你想弄清大家在争论什么，可以从相关主题和长帖清单入手。私有看板会标出哪些帖子提到了财报、估值或风险，点开链接就能回到 Reddit 核查作者的论据。讨论量上升本身无法说明大家看多还是看空。

Python 生成的静态看板和报告可以直接打开。核心分析无需大语言模型、数据库或 Web 服务器。私有版可选启用[大模型简报](#大模型设置)，根据汇总数据概括本周变化、归纳升温主题并提出核查问题。该功能默认关闭，支持本地模型和云端 API。

**[打开中文看板](https://ariesmayol.github.io/reddit-investment-monitor/zh.html)** · [日文看板](https://ariesmayol.github.io/reddit-investment-monitor/ja.html) · [中文离线模拟](https://ariesmayol.github.io/reddit-investment-monitor/sandbox-zh.html) · [英文示例报告](docs/demo.md) · [创建私有副本](https://github.com/ariesmayol/reddit-investment-monitor/generate)

[![Reddit 模拟看板，展示异常热度、跨社区扩散、升温中的叙事和深度原帖候选](docs/images/dashboard-zh.png)](https://ariesmayol.github.io/reddit-investment-monitor/zh.html)

[快速开始](#快速开始) · [安装 Skill](#安装-skill) · [看板解读](#看板解读) · [私有部署](#私有部署) · [大模型设置](#大模型设置) · [常见问题](#常见问题) · [参与贡献](#参与贡献) · [许可证](#许可证)

## 选择使用方式

| 使用方式 | Reddit 讨论 | 行情 | 所需条件 |
| --- | --- | --- | --- |
| 公开看板 | 固定模拟样本 | TradingView 真实行情，可能延迟 | 浏览器和网络 |
| 离线模拟 | 固定模拟样本 | 虚构的代码、股价和期权合约 | 浏览器和下载好的 HTML 文件 |
| 私有采集 | 获得授权的 Reddit 样本 | 第三方行情快照 | Python、网络和适用的访问许可 |

> [!NOTE]
> **为什么使用模拟数据？** 固定样本让任何人都能复现分析，无需申请 API 密钥，也避免公开转载用户原帖。公开版热度分数和主题变化不代表当前 Reddit 舆情。选择 NVDA、TSLA、AMD、MSFT、SPY 或 QQQ 后，浏览器会直接加载 [TradingView 行情图](https://www.tradingview.com/widget-docs/widgets/charts/advanced-chart/)。

## 快速开始

可以先打开[中文看板](https://ariesmayol.github.io/reddit-investment-monitor/zh.html)。以模拟数据中的 NVDA 为例，第一周 79 篇去重帖中有 16 篇提及它，第二周 99 篇中有 27 篇提及。讨论占比从 20.25% 升至 27.27%，增加 **7.02 个百分点**。同期，提及 NVDA 的社区从 2 个增至 5 个。

如果你想了解这些讨论里有哪些估值依据，可以先看「深度原帖候选」。示例中，r/ValueInvesting 有一篇 350 词的模拟长帖，同时提到了财报、估值和风险。在私有看板中，点击入选帖的股票代码就能阅读原文。

如需在本地生成中英日三个语言版本，安装 Python 3.11 或更高版本及 [uv](https://docs.astral.sh/uv/)，然后运行以下命令。

```sh
git clone https://github.com/ariesmayol/reddit-investment-monitor.git
cd reddit-investment-monitor
uv run --frozen python -m insights demo
```

使用 pip 时，先激活新的虚拟环境，在仓库根目录运行 `python -m pip install --require-hashes -r requirements.txt`，然后执行 `python -m insights demo`。

首次安装依赖需要联网。生成演示文件的过程不调用外部 API。打开 `build/demo/` 目录即可查看结果。

| 输出 | 简体中文 | 日文 | 英文 |
| --- | --- | --- | --- |
| 带在线行情的看板 | `zh.html` | `ja.html` | `index.html` |
| 可独立打开的离线模拟 | `sandbox-zh.html` | `sandbox-ja.html` | `sandbox.html` |
| 示例报告和代码统计 | 与英文版共用，字段为英文 | 与英文版共用，字段为英文 | `report.md`、`tickers.csv` |

在离线模拟页筛选虚构代码 `ZETAQ`，切换日 K 和折线，或显示 20 日均线。也可以在压力测试计算器里修改假设跌幅，观察资金需求和潜在盈亏。刷新页面或切换语言会重置输入。

## 安装 Skill

[reddit-insights](skills/reddit-insights/SKILL.md) 可独立安装到 Claude Code、Codex 或其他支持 [Agent Skills](https://agentskills.io/specification) 的客户端。无需部署本仓库、创建 GitHub 副本或设置定时任务。可以直接扫描获准访问的社区，也可以读取已有报告。

安装需要 Node.js 和 npx。离线示例和报告读取只需 Python 3.11 或更新版本。直接采集另需 [uv](https://docs.astral.sh/uv/) 和覆盖该用途的 Reddit API 授权。

```sh
npx skills add ariesmayol/reddit-investment-monitor --skill reddit-insights -a claude-code codex
```

只用一个客户端时，保留对应的名称即可。其他兼容工具可以运行 `npx skills add ariesmayol/reddit-investment-monitor --skill reddit-insights` 选择客户端，或将整个 [reddit-insights 目录](skills/reddit-insights/)复制到客户端的技能目录。

| 客户端 | 第一次试用 |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `/reddit-insights 用模拟报告分析 ZETAQ 的讨论变化` |
| [Codex](https://developers.openai.com/codex/skills/) | `$reddit-insights 用模拟报告分析 AI 泡沫讨论` |

**按需采集**。确认 [Reddit 授权](https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy) 后，在环境变量或本机 `~/.config/reddit-insights/.env` 中设置 `REDDIT_CLIENT_ID`、`REDDIT_CLIENT_SECRET` 和 `REDDIT_USER_AGENT`。不要把密钥发到对话或提交到 GitHub。可以直接问 `$reddit-insights 对比 r/stocks 和 r/ValueInvesting 最近两周的 NVDA 讨论，列出值得核查的原帖`。

以下命令从安装后的 Skill 目录运行。第一条完全离线，第二条由 uv 安装脚本依赖并只读访问 Reddit。

```sh
python3 scripts/scan.py --demo --ticker NVDA
uv run --no-project --script scripts/scan.py --live --subs stocks ValueInvesting --ticker NVDA --links
```

可加 `--lang zh`、`--lang ja`、`--topic "AI bubble"` 或 `--html review.html`。默认每个社区最多读取 500 个新帖，比较相邻两个 7 天窗口。只返回统计、筛选线索和按需提供的链接。不会单独调用大模型 API，当前 Agent 可读取输出。单社区可查看热度和主题，跨社区观察需要至少两个社区。

读取已有报告时，提供生成的 `report.md` 路径，或指定私有副本 `OWNER/REPO`。读取 GitHub 需要已登录且有访问权限的 `gh`，默认使用最近一次成功运行的 `private-report` 附件。附件过期后可改用之前保存的报告。仅在需要原帖链接时加 `--links`。允许客户端读取私有报告前，请确认其数据处理方式。

在本仓库根目录也能直接测试离线示例。

```sh
python3 skills/reddit-insights/scripts/report.py --demo --ticker ZETAQ
```

## 看板解读

| 模块 | 入选条件 | 如何阅读 |
| --- | --- | --- |
| 异常热度 | 近 7 天至少 3 篇去重帖，篇数和占比同时上升 | 按讨论占比增加的百分点排序 |
| 跨社区扩散 | 本周至少两个社区提及，且至少一个社区上周未提及 | 按本周首次观察的顺序展示，加号标记新增社区 |
| 升温中的叙事 | 对宏观和行业关键词采用相同的增长筛选规则 | 同帖代码反映关联，词表之外的主题可能漏掉 |
| 深度原帖候选 | 提及股票代码，至少 250 个英文单词，命中财报、估值、数字、风险中的至少两类 | 最多选出 10 篇，每个社区最多 2 篇 |

四个模块在每个 7 天窗口内分别去重。同一讨论归入最早观察到它的社区。有父帖标识时按父帖归并转帖，规范化后至少 120 个字符的相同正文按哈希归并。短帖和改写内容仍可能重复。样本覆盖不足会放大增幅，出现顺序也不能证明社区之间的影响关系。

原帖筛选中，每命中一类线索加 25 分，词数除以 60 和评论数除以 2 各自最多加 20 分。分数用于安排阅读顺序，论据仍需回到原帖核查。

<details>
<summary>观察名单、行情对照和期权模型的计算假设</summary>

- **观察名单**要求至少 3 篇去重帖、覆盖至少 2 个社区。每篇去重帖和每次去重后的标题提及各计 1 分，每多一个社区加 1 分，社区加分最多 4 分。股票最多 8 只，基金最多 2 只。长帖按正文哈希去重，社区覆盖单独计算。
- **讨论来源**对照 ValueInvesting、SecurityAnalysis 与 wallstreetbets。所在社区不能直接代表用户身份。英文关键词规则可能漏掉反讽、否定和新主题。
- **价格图表**最多展示 6 个月的日线，可选 21、63 或 126 个交易日。比较时请核对收盘日期和交易所。
- **看跌期权筛选**优先选择距到期 30 天、行权价接近现价 95% 的合约。候选范围为 21 至 45 天，行权价不低于现价 90% 且低于现价。买价须大于零且不超过卖价，价差最多为中间价的 20%。隐含波动率用欧式期权模型估算，假设利率 4%、股息率为零。历史波动率 RV20 取 20 个复权日对数收益率的样本标准差乘以 √252。
- **压力测试**假设每张合约对应 100 股，即使压力情景下的股价仍高于行权价，也按全部被行权计算。每个代码的已有股数只填一次。盈亏包含已有持股的价格变化，忽略手续费、税费和提前行权。

</details>

## 私有部署

先阅读 [Reddit Data API 说明](https://support.reddithelp.com/hc/en-us/articles/16160319875092-Reddit-Data-API-Wiki)和[开发者使用政策](https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy)，确认授权覆盖你的实际用途。私有采集依赖 PRAW 和 Reddit API 的可用性。

1. 编辑 [config.yaml](config.yaml)。默认监测 10 个社区，每个社区最多读取 500 帖。至少配置两个不同的社区，`post_limit` 取值为 1 至 1000，`equities` 和 `funds` 中的代码使用 1 至 5 个大写英文字母。容易被 YAML 误读的值请加引号，例如 `"ON"`。这些配置仅影响真实采集。
2. 如果还没有 `.env`，将 [.env.example](.env.example) 复制为 `.env`。填写 `REDDIT_CLIENT_ID`、`REDDIT_CLIENT_SECRET` 和能说明应用用途的 `REDDIT_USER_AGENT`。请妥善保管凭据。
3. 在仓库根目录运行 `uv run --frozen python -m insights live`。打开中文看板 `build/live/zh.html`、日文看板 `build/live/ja.html` 或英文看板 `build/live/index.html`，核对时间戳和社区覆盖表。同一目录还有 `report.md` 和 `tickers.csv`。

> [!IMPORTANT]
> 只读采集器在内存中处理标题和正文，使用评论数量，不下载评论正文。报告不写入帖子正文或用户名。**私有 HTML 可能包含入选原帖的 Reddit 链接**，Markdown 和 CSV 不包含这些链接。请勿把私有输出、凭据或基本面缓存提交到公开仓库、GitHub Pages 或问题反馈中。

### 使用 GitHub Actions 定时运行

1. [使用模板创建仓库](https://github.com/ariesmayol/reddit-investment-monitor/generate)，选择 **Private**，保留默认分支 `main` 并启用 Actions。
2. 打开 **Settings → Secrets and variables → Actions**。将上述三个 Reddit 配置分别添加为仓库 **Secrets**。在 **Variables** 中创建 `ENABLE_LIVE`，值设为 `true`。
3. 打开 **Actions → Private monitor → Run workflow** 手动试跑。成功后下载 `private-report`，附件保留一天，包含 `index.html`、`zh.html`、`ja.html`、`report.md` 和 `tickers.csv`。

[定时工作流](.github/workflows/live.yml)计划每天 UTC 23:30 运行，即北京时间次日 07:30。工作流只有仓库读取权限，不会提交报告。将 `ENABLE_LIVE` 改为 `false` 即可停止采集。启用前请确认远程处理权限和 Actions 用量费用。

## 大模型设置

默认关闭，四个发现模块和市场计算均可独立运行。在看板的「大模型 API 设置」中填写非敏感参数，勾选任务并复制到本地 `.env`。密钥仅在本地文件或 GitHub Actions Secrets 中填写。页面本身不保存配置，不发模型请求。

| 设置 | 含义 |
| --- | --- |
| LLM_ENABLED | 设为 true 才启用 |
| LLM_BASE_URL | 兼容 Chat Completions 的 HTTPS 根地址，通常以 /v1 结尾。不要附带 /chat/completions 或密钥 |
| LLM_MODEL | 服务商提供的模型 ID |
| LLM_API_KEY | 远程接口必填。仅本机服务可留空，如 http://localhost:11434/v1 |
| LLM_LANGUAGE | zh、en 或 ja，一次运行只生成一种语言 |
| LLM_MAX_TOKENS | 输出上限 128–2000，默认 600，不限制输入用量 |
| LLM_MODULES | 逗号分隔。brief 根据热度与社区变化写摘要，themes 归纳主题，questions 基于前三张表提出核查问题 |

在私有副本的 **Settings → Secrets and variables → Actions** 中，将 `LLM_API_KEY`、`LLM_BASE_URL`、`LLM_MODEL` 分别保存为三个 Secrets。再到 Variables 中设置 `LLM_ENABLED=true`，其余选项可留空。地址和模型名优先读取 Secrets，兼容旧版本的 Variables，迁移后可删除同名旧变量。远程模型提供方仍会收到选定的汇总数据。

如需本机推理，在自己的电脑启动本地推理服务，在 `.env` 中设置 `LLM_ENABLED=true`、`LLM_LOCAL_ONLY=true`、`LLM_BASE_URL=http://127.0.0.1:11434/v1`，并将 `LLM_MODEL` 设为本地已安装的模型名。模型请求仅允许使用回环地址，不发送密钥，忽略环境代理，不跟随重定向。请确认推理服务自身不会转发请求。Reddit 与行情采集仍需联网。

托管运行器上的 localhost 指向运行器自身。配置后手动运行 Private monitor 或等待定时刷新。本地执行 `uv run --frozen python -m insights live` 生成报告。简报仅出现在私有 HTML 中，各语言版本共享同一份模型输出。公开演示不会读取模型密钥或调用模型。

每次最多发一次请求，只提供选中任务需要的汇总表、两期总数和覆盖提示，不发送原文、评论、作者、链接或深度原帖清单。只在授权允许第三方处理时启用。服务商可能计费，失败时保留统计结果。模型无法仅凭计数判断多空或总结原帖，请核对原始证据。

## 常见问题

| 现象 | 排查方法 |
| --- | --- |
| 行情图空白 | 点击「重新加载」或「在 TradingView 打开」。离线模拟页无需联网 |
| 找不到某个代码 | 检查代码名单、歧义词过滤和最低帖子数、社区数要求 |
| 讨论量突然暴增 | 查看社区覆盖表。活跃社区可能在回溯满 14 天前就达到帖子上限 |
| 报告过旧或价格缺失 | 查看时间戳和运行日志。采集失败可能留下旧文件，横线表示数据不可用 |
| 工作流被跳过 | 确认仓库为私有、分支为 `main`，且 `ENABLE_LIVE` 是值为 `true` 的变量 |

## 参与贡献

欢迎[提交 Issue](https://github.com/ariesmayol/reddit-investment-monitor/issues)。请提供可复现的最小模拟示例、预期行为和实际结果。提交拉取请求时请附上回归测试，测试数据只使用虚构样本。

| 文件 | 用途 |
| --- | --- |
| [market.py](insights/market.py) · [ticker_extractor.py](insights/ticker_extractor.py) | 采集和代码识别 |
| [discovery.py](insights/discovery.py) · [radar.py](insights/radar.py) | 去重、主题识别和排名 |
| [quotes.py](insights/quotes.py) · [trading.py](insights/trading.py) | 行情快照和情景计算 |
| [digest.py](insights/digest.py) · [locale_zh.py](insights/locale_zh.py) · [locale_ja.py](insights/locale_ja.py) | 报告生成、模板和多语言翻译 |
| [tests](tests/) · [docs](docs/) | 离线测试和公开演示 |

先运行测试。如果改动影响页面或报告，请继续执行后面的命令，同步更新[持续集成检查](.github/workflows/demo.yml)会比对的演示文件和 Skill 样本。

```sh
uv run --frozen python -m unittest discover -s tests
uv run --frozen python -m insights demo
cp build/demo/index.html build/demo/zh.html build/demo/ja.html build/demo/sandbox.html build/demo/sandbox-zh.html build/demo/sandbox-ja.html docs/
cp build/demo/report.md docs/demo.md
cp build/demo/report.md skills/reddit-insights/references/demo.md
```

## 许可证

项目代码采用 [MIT 许可证](LICENSE)。内置的 [TradingView Lightweight Charts™](https://www.tradingview.com/) 5.4.0 采用 [Apache 2.0 许可证](insights/vendor/LICENSE)，详见[版权声明](insights/vendor/NOTICE)。第三方数据权利归各提供方所有。使用前请查阅 [Yahoo Finance 数据再分发限制](https://help.yahoo.com/kb/account/SLN2310.html)以及 Nasdaq 和 Finviz 的适用条款。各数据源的可用性、延迟和覆盖范围可能不同。

本项目独立开发，与 Reddit 及行情提供方无隶属关系。仅供学习和研究，讨论热度不能预测收益。软件不执行交易，也不提供投资建议。
