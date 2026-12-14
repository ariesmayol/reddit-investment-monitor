"""Simplified Chinese display labels. Keep source keys intact for filtering."""
import re

from .discovery import CN

LABELS = {
    **CN,
    "Synthetic demo": "离线模拟", "Private snapshot": "私有快照",
    "Watchlist": "观察名单", "Macro": "宏观", "Price": "股价", "Volatility": "波动率",
    "Stress test": "压力测试", "Fundamentals": "基本面", "All symbols": "全部代码",
    "Ticker": "代码", "Type": "类别", "Score": "热度分", "Stories": "去重帖",
    "Subs": "社区数", "Titles": "标题提及", "Change": "变化", "Equity": "股票",
    "Fund": "基金", "New": "新增", "Macro themes": "宏观主题",
    "Theme": "主题", "Prior 7d": "前 7 天", "Last 7d": "近 7 天", "Unique": "去重帖",
    "Co-mentions": "同帖代码", "AI bubble": "AI 泡沫", "AI spending": "AI 资本开支",
    "Interest rates": "利率与联储", "Inflation & energy": "通胀与能源",
    "Jobs & recession": "就业与衰退", "Credit & liquidity": "信用与流动性",
    "Market context": "市场对照", "Series": "指标", "Date": "日期", "Close": "收盘",
    "Broad market · SPY": "美股大盘 · SPY", "Nasdaq 100 · QQQ": "纳斯达克 100 · QQQ",
    "Chips · SMH": "半导体 · SMH", "US 10-year": "美国十年期国债收益率",
    "Discussion sources": "讨论来源", "Research": "研究社区", "Unique / posts": "去重 / 总帖数",
    "Title hits": "标题提及", "Price and attention": "股价与关注度", "US close date": "美股收盘日",
    "5 days": "5 日", "Posts": "帖数", "Pattern": "变化组合",
    "Down, more posts": "下跌，讨论增加", "Up, more posts": "上涨，讨论增加",
    "Flat attention": "讨论持平", "Fewer posts": "讨论减少", "Put volatility": "看跌期权波动率",
    "Expiry": "到期日", "Strike": "行权价", "Bid / ask": "买价 / 卖价",
    "Est. IV": "估算隐含波动率", "RV20": "20 日历史波动率", "Gap": "差值",
    "Assignment scenario": "被行权情景", "Cash needed": "所需现金", "Break-even": "盈亏平衡价",
    "P/L at −20%": "下跌 20% 时的盈亏", "Observed": "数据日期", "Margin %": "利润率 %",
    "Checks": "达标项", "Coverage": "社区覆盖", "Community": "社区", "Boundary reached": "回溯满 14 天",
    "Yes": "是", "Unconfirmed": "未确认", "Ticker mentions": "代码提及次数",
    "Communities": "社区数", "Wheel posts": "轮动期权策略帖",
    "Held": "现有股数", "Puts": "看跌期权合约数", "Premium": "每股权利金",
    "Shares after": "行权后股数", "Action": "操作",
    "Five trading sessions. VIX changes in points, yields in basis points.": "比较近 5 个交易日。VIX 变化以点计，收益率变化以基点计。",
    "Research covers ValueInvesting and SecurityAnalysis. WSB covers wallstreetbets. Arrows compare consecutive seven-day windows. These groups describe forums, not investor identity.": "研究社区包括 ValueInvesting 和 SecurityAnalysis，WSB 指 wallstreetbets。箭头比较相邻两个 7 天窗口，社区分类不能代表发帖者身份。",
    "Five trading sessions versus seven calendar days of discussion.": "对照 5 个交易日的价格变化与 7 个自然日的讨论量。",
    "Closest to 30 days and 95% of spot. European model approximation from delayed quotes. IV minus realized volatility is in percentage points.": "选取到期日接近 30 天、行权价接近现价 95% 的合约。用延迟报价和欧式模型估算隐含波动率，与历史波动率的差值按百分点计。",
    "One point each for positive margin, positive P/FCF, debt/equity in [0, 2) and P/E in (0, 50). Cached values expire after seven days.": "利润率为正、市现率为正、债务权益比在 [0, 2)、市盈率在 (0, 50)，每项计 1 分。缓存有效期 7 天。",
    "The last column shows whether collection reached the 14-day boundary.": "最后一列显示采集是否已回溯满 14 天。",
    "One count per post per ticker. Wheel counts use keyword matching.": "每帖每个代码只计一次。轮动期权策略帖通过关键词识别。",
}


def translate(value):
    if not isinstance(value, str):
        return value
    if value.startswith("Ranked by distinct stories"):
        dropped = value.rsplit(": ", 1)[-1].rstrip(".")
        return "按去重帖数、标题提及次数和额外社区数（最多 4 个）排名。" + ("本期无落榜代码。" if dropped == "None" else f"本期落榜代码为 {dropped}。")
    if value.startswith("AI bubble burst cues"):
        year, old, new = re.findall(r"\d+", value)
        return f"提及 {year} 年 AI 泡沫破裂的帖子从 {old} 篇变为 {new} 篇。关键词也可能匹配反对意见，不能据此推算破裂概率。"
    if value.startswith("One contract per quote"):
        cash, loss = re.findall(r"\$[+\-,\d]+", value)
        return f"每项卖出一张看跌期权，若全部被行权需 {cash}。标的下跌 20% 时预计盈亏为 {loss}。每张合约按 100 股、中间价成交计算，忽略费用。"
    if value.startswith("No valid put quotes."):
        return "暂无有效看跌期权报价。"
    return LABELS.get(value, value)
