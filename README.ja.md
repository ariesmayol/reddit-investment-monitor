# Reddit Investment Monitor · Reddit 投資モニター

[English](README.md) · [简体中文](README.zh-CN.md) · **日本語**

[![オフラインデモ検証](https://github.com/ariesmayol/reddit-investment-monitor/actions/workflows/demo.yml/badge.svg)](https://github.com/ariesmayol/reddit-investment-monitor/actions/workflows/demo.yml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB)](pyproject.toml)
[![MIT ライセンス](https://img.shields.io/badge/license-MIT-08776b)](LICENSE)

Reddit 投資モニターは、複数の投資コミュニティの投稿から今週追うべき銘柄やテーマを見つけ、最初に読むべき投稿を選ぶためのツールです。

同じ話題がいくつものサブレディットに転載されると、ある銘柄が急に盛り上がったように見えがちです。実際に言及が増えていても、コミュニティ全体の投稿数が増えただけということもあります。このダッシュボードは識別できる重複投稿をまとめたうえで、直近7日間と前の7日間を比較し、全投稿に占める割合が本当に伸びた銘柄や、新たに言及が始まったコミュニティを可視化します。

何が議論されているかを確認したいときは、関連テーマと長文投稿の候補一覧から入れます。非公開ダッシュボードでは開示資料、企業価値評価、リスクに触れた投稿に印をつけ、Reddit の元投稿へのリンクから論拠を直接確かめられます。投稿数の増減だけでは強気か弱気かは判断できません。

Python でそのまま開ける静的ダッシュボードとレポートを生成します。中心となる分析に LLM、データベース、Web サーバーは不要です。非公開実行では、集計データから今週の変化や注目テーマ、調査すべき問いをまとめる [任意の LLM 調査メモ](#llm-api-設定) を有効にできます。既定ではオフになっており、ローカルモデルとクラウド API の両方に対応します。

**[日本語ダッシュボードを開く](https://ariesmayol.github.io/reddit-investment-monitor/ja.html)** · [オフラインデモ](https://ariesmayol.github.io/reddit-investment-monitor/sandbox-ja.html) · [サンプルレポート（英語）](docs/demo.md) · [非公開コピーを作成](https://github.com/ariesmayol/reddit-investment-monitor/generate)

[![注目度が急上昇した銘柄、コミュニティ間の広がり、話題が増えたテーマ、じっくり読みたい投稿を表示する模擬ダッシュボード](docs/images/dashboard-ja.png)](https://ariesmayol.github.io/reddit-investment-monitor/ja.html)

[クイックスタート](#クイックスタート) · [Skill のインストール](#skill-のインストール) · [ダッシュボードの見方](#ダッシュボードの見方) · [非公開での運用](#非公開での運用) · [LLM API 設定](#llm-api-設定) · [トラブルシューティング](#トラブルシューティング) · [コントリビューション](#コントリビューション) · [ライセンス](#ライセンス)

## モードの選び方

| モード | Reddit の投稿 | 市場データ | 必要な環境 |
| --- | --- | --- | --- |
| 公開ダッシュボード | 固定の模擬サンプル | TradingView チャート（遅延の可能性あり） | ブラウザとインターネット |
| オフラインデモ | 固定の模擬サンプル | 架空の銘柄・株価・オプション | ブラウザと保存済み HTML ファイル |
| 非公開での収集 | 許可を得た Reddit サンプル | サードパーティの相場スナップショット | Python、インターネット、適切な利用許可 |

> [!NOTE]
> **なぜ模擬データを使うのか？** 固定サンプルなら API キーなしで誰でも同じ結果を再現でき、実ユーザーの投稿を転載せずに済みます。公開版の注目度やテーマは現在の Reddit 世論を示すものではありません。NVDA、TSLA、AMD、MSFT、SPY、QQQ を選ぶと、ブラウザ上で [TradingView チャート](https://www.tradingview.com/widget-docs/widgets/charts/advanced-chart/) が読み込まれます。

## クイックスタート

まずは [日本語ダッシュボード](https://ariesmayol.github.io/reddit-investment-monitor/ja.html) を開いてみてください。模擬サンプルでは、NVDA は第1週の重複除外後79件中16件、第2週は99件中27件に登場します。全体に占める割合は 20.25% から 27.27% へ **7.02 ポイント**上昇し、言及コミュニティ数も2から5に増えています。

その背景にあるバリュエーションの前提を確かめたい場合は「じっくり読みたい投稿」を見ます。サンプルでは、r/ValueInvesting の350語の模擬投稿が開示資料・企業価値評価・リスクの3要素を満たしています。非公開ダッシュボードでは、その行の銘柄名をクリックして Reddit の元投稿を開けます。

手元で英語・中国語・日本語の3言語版を生成するには、Python 3.11 以上と [uv](https://docs.astral.sh/uv/) を使って以下を実行します。

```sh
git clone https://github.com/ariesmayol/reddit-investment-monitor.git
cd reddit-investment-monitor
uv run --frozen python -m insights demo
```

pip を使う場合は、新しい仮想環境を有効にしてリポジトリのルートで `python -m pip install --require-hashes -r requirements.txt` を実行し、続けて `python -m insights demo` を実行してください。

初回の依存関係インストールのみインターネット接続が必要です。デモ生成自体は外部 API を呼び出しません。結果は `build/demo/` からそのまま開けます。

| 出力 | 日本語 | 英語 | 簡体字中国語 |
| --- | --- | --- | --- |
| オンラインチャート付きダッシュボード | `ja.html` | `index.html` | `zh.html` |
| 単体で開けるオフラインデモ | `sandbox-ja.html` | `sandbox.html` | `sandbox-zh.html` |
| サンプルレポートと銘柄集計 | 英語ラベルの共通ファイル | `report.md`, `tickers.csv` | 英語ラベルの共通ファイル |

オフラインデモでは架空銘柄 `ZETAQ` で絞り込み、ローソク足と折れ線の切り替えや 20 日移動平均線の表示を試せます。ストレステスト計算機で想定下落率を変えると必要資金と想定損益が即座に更新されます。再読み込みや言語切り替えで入力値はリセットされます。

## Skill のインストール

[reddit-insights](skills/reddit-insights/SKILL.md) は Claude Code、Codex、その他 [Agent Skills](https://agentskills.io/specification) 対応クライアントで単体動作します。ダッシュボードの構築や GitHub コピーの作成、定期ワークフローの設定なしに、許可されたサブレディットの直接スキャンや保存済みレポートの分析ができます。

インストールには Node.js と npx が必要です。オフラインデモと保存済みレポートの分析は Python 3.11 以上だけで動きます。直接スキャンには [uv](https://docs.astral.sh/uv/) と用途に合致した Reddit API の利用許可が必要です。

```sh
npx skills add ariesmayol/reddit-investment-monitor --skill reddit-insights -a claude-code codex
```

1つのクライアントだけに入れる場合は `-a` の後ろをその名前だけにしてください。他の対応ツールでは `npx skills add ariesmayol/reddit-investment-monitor --skill reddit-insights` で対象を選ぶか、[skills/reddit-insights](skills/reddit-insights/) ディレクトリごとクライアントのスキルフォルダにコピーします。

| クライアント | 最初のプロンプト例 |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `/reddit-insights デモデータで ZETAQ の注目度変化をまとめて` |
| [Codex](https://developers.openai.com/codex/skills/) | `$reddit-insights デモデータの AI バブルの話題を要約して` |

**オンデマンド収集**。[Reddit の利用ポリシー](https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy) に沿った許可を得たうえで、`REDDIT_CLIENT_ID`、`REDDIT_CLIENT_SECRET`、`REDDIT_USER_AGENT` を環境変数または `~/.config/reddit-insights/.env` に設定してください。認証情報をチャットに貼ったり Git にコミットしたりしないでください。設定後は `$reddit-insights r/stocks と r/ValueInvesting で今週と先週の NVDA の議論を比較し、読むべき投稿リンクを出して` のように使えます。

以下のコマンドはインストール先の Skill ディレクトリから実行します。1行目は完全オフライン、2行目は uv で依存関係を導入し Reddit を読み取り専用で取得します。

```sh
python3 scripts/scan.py --demo --ticker NVDA --lang ja
uv run --no-project --script scripts/scan.py --live --subs stocks ValueInvesting --ticker NVDA --lang ja --links
```

必要に応じて `--lang en` / `--lang zh`、`--topic "AI bubble"`、`--html review.html` を追加できます。既定では各コミュニティ最大 500 件の新着投稿から連続する7日間を比較します。エージェントに渡されるのは集計値・選定の手がかり・任意のリンクだけで、別の LLM API は呼び出しません。単一コミュニティでも注目度とテーマは分析できますが、コミュニティ間の広がりを見るには複数指定が必要です。

保存済みレポートを読む場合は生成された `report.md` のパスを渡すか、非公開コピーのリポジトリを `OWNER/REPO` 形式で指定します。GitHub からの取得にはログイン済みかつアクセス権のある `gh` CLI が必要で、最新の成功実行の `private-report` アーティファクトを参照します。期限切れの場合は手元に保存したレポートを指定してください。元投稿リンクが必要なときだけ `--links` を付け、非公開レポートを渡す前にクライアントのデータ取り扱い方針を確認してください。

このリポジトリのルートからもオフライン例を試せます。

```sh
python3 skills/reddit-insights/scripts/report.py --demo --ticker ZETAQ
```

## ダッシュボードの見方

| パネル | 抽出条件 | 読み方 |
| --- | --- | --- |
| 注目度が急上昇した銘柄 | 直近7日間で重複除外後3件以上、投稿数と割合がともに増加 | 全投稿に占める割合の増加幅（pt）順 |
| コミュニティ間の広がり | 今週2つ以上のコミュニティで言及され、うち1つ以上が先週未言及 | 今週の初出順。`+` は先週言及がなかったコミュニティ |
| 話題が増えたテーマ | マクロ・産業キーワードに同じ増加条件を適用 | 関連銘柄は同時言及の多いもの。定義語彙外のテーマは拾いません |
| じっくり読みたい投稿 | 銘柄を含み、250語以上かつ開示資料・企業価値評価・数値・リスクのうち2種類以上を含む | 最大10件、各コミュニティ上限2件 |

各7日間ウィンドウでは重複投稿を最初に観測したコミュニティに1回だけ計上します。クロスポストは親投稿 ID でまとめ、正規化後120文字以上の同一本文はハッシュで集約します。短い転載や言い換えは重複が残ることがあります。収集範囲が不完全だと変化幅が過大に出ることがあり、初出の順番だけで影響関係は証明できません。

候補一覧のスコアは手がかり1種類につき25点、語数÷60と返信数÷2をそれぞれ最大20点加算して並べ替えます。スコアは投稿内容の正しさを保証しません。

<details>
<summary>ウォッチリスト、市場動向、オプション計算の前提</summary>

- **ウォッチリスト**は重複除外後3件以上かつ2コミュニティ以上を条件とします。重複除外後の投稿数とタイトル言及数に各1点、追加コミュニティ数に最大4点を加え、個別株は最大8銘柄、ファンドは最大2銘柄を表示します。長文重複は本文ハッシュでまとめ、コミュニティ数は個別に集計します。
- **話題の出所**は ValueInvesting・SecurityAnalysis と wallstreetbets を対比します。投稿先は投資家属性そのものではありません。英語キーワード判定は皮肉・否定・新語を取りこぼす場合があります。
- **価格チャート**は最大6か月分の日足を 21・63・126 営業日で表示します。比較時は終値の日付と取引所を確認してください。
- **プットのボラティリティ**は満期約30日・権利行使価格が現値の約95%に近い契約を優先します。対象は満期21〜45日、権利行使価格は現値の90%以上かつ現値未満、買値が正で売値以下、スプレッドが中値の20%以内です。推定 IV は金利 4%・無配当の欧州型モデルによる概算、RV20 は20営業日の調整済み日次対数収益率の標本標準偏差を √252 で年率化しています。
- **ストレステスト**は下落後の株価が権利行使価格を上回っていても1枚100株すべて割り当てられる前提で計算します。同一銘柄の保有株数は1回だけ入力してください。損益には保有株の価格変動を含み、手数料・税金・早期行使は除きます。

</details>

## 非公開での運用

事前に [Reddit Data API Wiki](https://support.reddithelp.com/hc/en-us/articles/16160319875092-Reddit-Data-API-Wiki) と [Responsible Builder Policy](https://support.reddithelp.com/hc/en-us/articles/42728983564564-Responsible-Builder-Policy) を確認し、用途に適した許可を得てからライブ収集を使ってください。ライブ収集は PRAW と Reddit API の継続的な提供に依存します。

1. [config.yaml](config.yaml) を編集します。既定は10コミュニティ・各500件です。重複しない2つ以上のコミュニティ、`post_limit` は 1〜1000、`equities` と `funds` は1〜5文字の英大文字で指定します。`"ON"` のように YAML で誤解釈されやすい銘柄は引用符で囲んでください。設定はライブ収集にのみ効きます。
2. `.env` がなければ [.env.example](.env.example) を `.env` にコピーし、`REDDIT_CLIENT_ID`、`REDDIT_CLIENT_SECRET`、用途が分かる `REDDIT_USER_AGENT` を記入します。認証情報は非公開のまま管理してください。
3. リポジトリのルートで `uv run --frozen python -m insights live` を実行します。`build/live/ja.html`、`build/live/index.html`、`build/live/zh.html` を開いてタイムスタンプと収集範囲を確認してください。同じフォルダに `report.md` と `tickers.csv` も出力されます。

> [!IMPORTANT]
> 読み取り専用コレクターはタイトルと本文をメモリ上だけで処理し、コメントは件数のみを使って本文は取得しません。レポートに投稿本文やユーザー名は書き出しません。**非公開 HTML には候補投稿への Reddit リンクが含まれる場合があります。** Markdown と CSV にはリンクを含めません。ライブ出力、認証情報、ファンダメンタルズのキャッシュを公開コミット、GitHub Pages、Issue に含めないでください。

### GitHub Actions で定期実行する

1. [テンプレートからリポジトリを作成](https://github.com/ariesmayol/reddit-investment-monitor/generate) し、公開設定で **Private** を選択します。既定ブランチ `main` を維持し、Actions を有効にします。
2. **Settings → Secrets and variables → Actions** を開き、上記の Reddit 設定3項目を **Secrets** に追加します。**Variables** に `ENABLE_LIVE` を値 `true` で作成します。
3. **Actions → Private monitor → Run workflow** で手動実行します。成功したら1日間保持される `private-report` アーティファクトをダウンロードします。`index.html`、`zh.html`、`ja.html`、`report.md`、`tickers.csv` が入っています。

[定期ワークフロー](.github/workflows/live.yml) は毎日 UTC 23:30（日本時間 翌朝 08:30）に実行されます。リポジトリ権限は読み取り専用で、レポートはコミットしません。収集を止めるには `ENABLE_LIVE` を無効にしてください。有効化前にデータ利用権限と Actions の利用枠を確認してください。

## LLM API 設定

既定ではオフです。4つの発見パネルと市場計算は LLM なしで動きます。ダッシュボードの **LLM API設定** を開くと、認証情報を含まない設定テキストを作成できます。ブラウザからモデルを呼び出したりキーを保存したりすることはありません。ページ上に API キーを貼り付けないでください。

- **非公開 GitHub Actions**。非公開コピーの **Settings → Secrets and variables → Actions** で、`LLM_API_KEY`、`LLM_BASE_URL`、`LLM_MODEL` を個別の **Secrets** として登録します。**Variables** で `LLM_ENABLED=true` を設定すると有効になります。その他の項目は任意の Variables です。URL とモデル名は従来の Variables より Secrets が優先されるため、移行後は古い Variables を削除できます。外部プロバイダーには選択した集計データのみが送信されます。
- **ローカル推論**。手元の PC でローカル推論サーバーを起動し、同じ PC で Python を実行します。`.env` に `LLM_ENABLED=true`、`LLM_LOCAL_ONLY=true`、`LLM_BASE_URL=http://127.0.0.1:11434/v1`、インストール済みの `LLM_MODEL` を設定します。API キーは送信されず、プロキシ環境変数を無視しリダイレクトも拒否します。推論サーバー自体が外部へ転送しないことを事前に確認してください。Reddit と相場の取得にはインターネット接続が必要です。

| 設定 | 内容 |
| --- | --- |
| `LLM_ENABLED` | 既定は `false`。集計データの処理許可がある場合のみ `true` に設定 |
| `LLM_LOCAL_ONLY` | `true` のときループバック接続のみ許可。プロキシ設定を無視しリダイレクトを拒否 |
| `LLM_BASE_URL` | [Chat Completions](https://platform.openai.com/docs/api-reference/chat/create) 互換の HTTPS ベース URL（末尾の `/chat/completions` は不要）。ローカルは `http://localhost:11434/v1` をキーなしで利用可 |
| `LLM_MODEL` | プロバイダーのモデル ID |
| `LLM_LANGUAGE` | `ja`、`zh`、`en` のいずれか。1回の実行で生成されたメモを全言語の HTML で共有 |
| `LLM_MAX_TOKENS` | 出力上限 128〜2000（既定 600）。入力トークンは別計算 |
| `LLM_MODULES` | カンマ区切り。`brief` は注目度と広がり、`themes` はテーマ変化、`questions` は3表全体の検証ポイントを出力 |

設定変更後は非公開レポートを再生成して反映します。ライブ実行でのリクエストは最大1回で、送信対象は選択した集計表・各期の総件数・収集範囲の警告に限られます。個別投稿、コメント、ユーザー名、リンク、候補一覧、保有株数は送りません。結果は非公開 HTML にだけ表示され、通信に失敗しても Python の分析結果はそのまま残ります。公開デモは認証情報を読まず、モデルも呼び出しません。プロバイダーの利用料がかかる場合があります。GitHub のホストランナー上では localhost はランナー自身を指します。

## トラブルシューティング

| 症状 | 確認ポイント |
| --- | --- |
| チャートが表示されない | **再読み込み** または **TradingView で開く** を試してください。オフラインデモはネット接続なしで動きます |
| 銘柄が出てこない | 銘柄リスト、曖昧語フィルタ、最低投稿数・コミュニティ数の条件を確認してください |
| 急増が不自然に見える | 収集範囲の表を確認してください。投稿の多いコミュニティは14日前に届く前に件数上限へ達することがあります |
| レポートが古い・価格が欠けている | タイムスタンプと実行ログを確認してください。失敗時は古いファイルが残る場合があります。横線はデータ未取得を示します |
| ワークフローがスキップされる | リポジトリが Private、`main` ブランチ、Variables の `ENABLE_LIVE` が `true` か確認してください |

## コントリビューション

不具合や提案は最小限の架空サンプル、期待する挙動、実際の出力を添えて [Issue を作成](https://github.com/ariesmayol/reddit-investment-monitor/issues) してください。Pull Request には回帰テストを含め、テストデータはすべて架空のままにしてください。

| ファイル | 役割 |
| --- | --- |
| [market.py](insights/market.py) · [ticker_extractor.py](insights/ticker_extractor.py) | 収集と銘柄抽出 |
| [discovery.py](insights/discovery.py) · [radar.py](insights/radar.py) | 重複除外、テーマ判定、ランキング |
| [quotes.py](insights/quotes.py) · [trading.py](insights/trading.py) | 相場スナップショットとシナリオ計算 |
| [digest.py](insights/digest.py) · [locale_zh.py](insights/locale_zh.py) · [locale_ja.py](insights/locale_ja.py) | レポート生成、テンプレート、多言語化 |
| [tests](tests/) · [docs](docs/) | オフラインテストと公開デモ |

テストを実行し、出力が変わる変更では [CI](.github/workflows/demo.yml) が検証するデモファイルと Skill 用サンプルも再生成してコピーしてください。

```sh
uv run --frozen python -m unittest discover -s tests
uv run --frozen python -m insights demo
cp build/demo/index.html build/demo/zh.html build/demo/ja.html build/demo/sandbox.html build/demo/sandbox-zh.html build/demo/sandbox-ja.html docs/
cp build/demo/report.md docs/demo.md
cp build/demo/report.md skills/reddit-insights/references/demo.md
```

## ライセンス

本プロジェクトのコードは [MIT ライセンス](LICENSE) で公開しています。同梱の [TradingView Lightweight Charts™](https://www.tradingview.com/) 5.4.0 は [Apache 2.0](insights/vendor/LICENSE)（[著作権表示](insights/vendor/NOTICE) 参照）に基づきます。データの権利は各提供元に帰属します。[Yahoo Finance の再配布制限](https://help.yahoo.com/kb/account/SLN2310.html) や Nasdaq・Finviz の利用規約を確認してください。データの提供状況・遅延・カバレッジは提供元によって異なります。

本プロジェクトは独立した学習・調査目的のツールであり、Reddit および市場データ提供元とは無関係です。話題の多さは将来のリターンを予測しません。注文の発注や投資助言は行いません。
