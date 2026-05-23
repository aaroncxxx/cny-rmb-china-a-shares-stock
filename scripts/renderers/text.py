#!/usr/bin/env python3
"""
A股分析 v3.0 — 文本渲染器
从原 analyzer.py 提取，优化结构
"""

from datetime import datetime
from utils.common import format_hot, format_yi, load_recent_snapshots
from config import VERSION


def render_text(data, brief=False):
    """渲染纯文本报告"""
    lines = []
    lines.append(f"📊 A股热搜分析报告 v{VERSION}")
    lines.append(f"⏰ {data.get('timestamp', datetime.now().strftime('%Y-%m-%d %H:%M'))}")

    trading_status = data.get("trading_status", "")
    if trading_status:
        lines.append(f"  {trading_status}")

    if not data.get("is_trading_day", True):
        lines.append(f"🏖️  今日非交易日，数据为最近交易日")

    lines.append("=" * 50)

    if brief:
        return _render_brief(data, lines)

    # 数据源状态
    _render_platform_status(data, lines)

    # 恐慌贪婪指数
    _render_fear_greed(data, lines)

    # 市场情绪
    _render_market_stats(data, lines)

    # 大盘
    _render_market(data, lines)

    # 北向资金
    _render_northbound(data, lines)

    # 主力资金
    _render_main_force(data, lines)

    # 龙虎榜
    _render_dragon_tiger(data, lines)

    # 两融
    _render_margin(data, lines)

    # 板块强度
    _render_sector_strength(data, lines)

    # 多周期轮动
    _render_multi_rotation(data, lines)

    # 行业估值
    _render_fundamentals(data, lines)

    # 趋势
    _render_trend(data, lines)

    # 板块轮动
    _render_rotation(data, lines)

    # 热搜
    _render_hotsearch(data, lines)

    # 涨跌停
    _render_zt_dt(data, lines)

    # 板块
    _render_sectors(data, lines)

    # 自选股预警
    _render_alerts(data, lines)

    # 关联分析
    _render_correlation(data, lines)

    # 历史对比
    _render_history(data, lines)

    lines.append("")
    return "\n".join(lines)


def _render_brief(data, lines):
    """精简模式"""
    _render_fear_greed(data, lines)
    _render_market_stats(data, lines)
    _render_market(data, lines)
    _render_hotsearch(data, lines)
    _render_zt_dt(data, lines)
    lines.append("")
    return "\n".join(lines)


def _render_platform_status(data, lines):
    ps = data.get("platform_status", {})
    if ps:
        lines.append(f"\n📡 【数据源状态】")
        lines.append("-" * 40)
        for pf, count in ps.items():
            status = f"✓ {count}条" if count > 0 else "✗ 失败"
            lines.append(f"  {pf}: {status}")


def _render_fear_greed(data, lines):
    fg = data.get("fear_greed", {})
    if fg:
        lines.append(f"\n{fg.get('emoji', '⚪')} 【恐慌贪婪指数】")
        lines.append("-" * 40)
        lines.append(f"  指数: {fg.get('index', 50)} — {fg.get('level', '中性')}")
        for detail_name, detail_val in fg.get("details", {}).items():
            lines.append(f"  · {detail_name}: {detail_val['value']} (得分 {detail_val['score']})")


def _render_market_stats(data, lines):
    stats = data.get("stats", {})
    if stats:
        total = stats.get("total", 0)
        up = stats.get("up", 0)
        down = stats.get("down", 0)
        flat = stats.get("flat", 0)
        emoji = "🟢" if up > down else "🔴" if down > up else "⚪"
        lines.append(f"\n{emoji} 【市场情绪】")
        lines.append("-" * 40)
        lines.append(f"  上涨 {up} 家 / 下跌 {down} 家 / 平盘 {flat} 家（共 {total} 家）")
        lines.append(f"  涨跌比 {up}:{down}  上涨占比 {stats.get('up_ratio', 0)}%")
        zt_count = len(data.get("zt_dt", {}).get("涨停", []))
        dt_count = len(data.get("zt_dt", {}).get("跌停", []))
        if zt_count or dt_count:
            lines.append(f"  涨停 {zt_count} 家 / 跌停 {dt_count} 家")

    lp = data.get("limit_percentile")
    if lp:
        lines.append(f"  涨跌停家数 {lp['days']}日分位: {lp['percentile']}%（均值 {lp['avg']}，区间 {lp['min']}-{lp['max']}）")


def _render_market(data, lines):
    if data.get("market"):
        lines.append(f"\n📈 【大盘概览】")
        lines.append("-" * 40)
        for idx in data["market"]:
            emoji = idx.get("emoji", "🟢" if idx["change_pct"] > 0 else "🔴")
            lines.append(f"  {emoji} {idx['name']}: {idx['close']} ({idx['change_pct']:+.2f}%)")


def _render_northbound(data, lines):
    nb = data.get("northbound", {})
    if nb:
        lines.append(f"\n🌊 【北向资金】")
        lines.append("-" * 40)
        net = nb.get("合计", {}).get("net", 0)
        emoji = "🟢" if net > 0 else "🔴"
        lines.append(f"  {emoji} 净流入: {format_yi(net)}")
        if nb.get("沪股通", {}).get("net"):
            lines.append(f"  沪股通净买入: {format_yi(nb['沪股通']['net'])}")
        if nb.get("深股通", {}).get("net"):
            lines.append(f"  深股通净买入: {format_yi(nb['深股通']['net'])}")

    nb_top10 = data.get("northbound_top10", [])
    if nb_top10:
        lines.append(f"\n🏆 【北向十大成交股】")
        lines.append("-" * 40)
        for s in nb_top10[:10]:
            emoji = "🟢" if s["net_buy"] > 0 else "🔴"
            lines.append(f"  {emoji} {s['name']}({s['code']}) 净买入 {format_yi(s['net_buy'])}")

    nb_industry = data.get("northbound_industry", [])
    if nb_industry:
        lines.append(f"\n🏭 【北向行业流向 TOP10】")
        lines.append("-" * 40)
        for ind in nb_industry[:10]:
            emoji = "🟢" if ind["net_buy"] > 0 else "🔴"
            lines.append(f"  {emoji} {ind['industry']}: {format_yi(ind['net_buy'])}")


def _render_main_force(data, lines):
    mf = data.get("main_force", {})
    if mf:
        lines.append(f"\n💰 【主力资金】")
        lines.append("-" * 40)
        if "主力净流入" in mf:
            emoji = "🟢" if mf["主力净流入"] > 0 else "🔴"
            lines.append(f"  {emoji} 主力净流入: {format_yi(mf['主力净流入'])}")
        for key in ["超大单", "大单", "中单", "小单"]:
            if key in mf:
                emoji = "🟢" if mf[key] > 0 else "🔴"
                lines.append(f"  {emoji} {key}: {format_yi(mf[key])}")


def _render_dragon_tiger(data, lines):
    dt_list = data.get("dragon_tiger", [])
    if dt_list:
        lines.append(f"\n🐉 【龙虎榜】")
        lines.append("-" * 40)
        for item in dt_list[:10]:
            emoji = "🟢" if item["net_buy"] > 0 else "🔴"
            lines.append(f"  {emoji} {item['name']}({item['code']}) 净买 {format_yi(item['net_buy'])}  {item.get('reason', '')}")


def _render_margin(data, lines):
    margin = data.get("margin", {})
    if margin:
        lines.append(f"\n📊 【两融余额】")
        lines.append("-" * 40)
        lines.append(f"  融资余额: {format_yi(margin.get('融资余额', 0))}")
        chg = margin.get("融资余额变化", 0)
        emoji = "🟢" if chg > 0 else "🔴" if chg < 0 else "⚪"
        lines.append(f"  {emoji} 变化: {format_yi(chg)}")


def _render_sector_strength(data, lines):
    sector_strength = data.get("sector_strength", [])
    if sector_strength:
        lines.append(f"\n💪 【板块强度评分 TOP10】")
        lines.append("-" * 40)
        for s in sector_strength[:10]:
            bar = "█" * (s["strength"] // 10) + "░" * (10 - s["strength"] // 10)
            emoji = "🟢" if s["change_pct"] > 0 else "🔴"
            lines.append(f"  {emoji} {s['name']}: {bar} {s['strength']}分  {s['change_pct']:+.2f}%")


def _render_multi_rotation(data, lines):
    multi_rot = data.get("multi_rotation", {})
    if multi_rot:
        lines.append(f"\n🔄 【多周期板块轮动】")
        lines.append("-" * 40)
        for period, rot in multi_rot.items():
            if rot:
                lines.append(f"  📅 {rot['period']}轮动:")
                if rot.get("rising"):
                    top3 = ", ".join(f"{r['name']}({r['diff']:+.1f}%)" for r in rot["rising"][:3])
                    lines.append(f"    🔺 上升: {top3}")
                if rot.get("falling"):
                    bot3 = ", ".join(f"{r['name']}({r['diff']:+.1f}%)" for r in rot["falling"][:3])
                    lines.append(f"    🔻 下降: {bot3}")


def _render_fundamentals(data, lines):
    fundamentals = data.get("sector_fundamentals", [])
    if fundamentals:
        lines.append(f"\n📐 【行业估值 TOP10】")
        lines.append("-" * 40)
        for f in fundamentals[:10]:
            pe_str = f"PE {f['pe']:.1f}" if f.get("pe") else "PE N/A"
            pb_str = f"PB {f['pb']:.1f}" if f.get("pb") else "PB N/A"
            emoji = "🟢" if f["change_pct"] > 0 else "🔴"
            lines.append(f"  {emoji} {f['name']}: {f['change_pct']:+.2f}%  {pe_str}  {pb_str}")


def _render_trend(data, lines):
    if data.get("trend"):
        lines.append(f"\n📉 【近5日趋势】")
        lines.append("-" * 40)
        for name, info in data["trend"].items():
            lines.append(f"  {info['direction']} {name}: {info['total_change_pct']:+.2f}% (5日)")
            if info.get("trend"):
                prices = " → ".join(str(t["close"]) for t in info["trend"])
                lines.append(f"    {prices}")


def _render_rotation(data, lines):
    rotation = data.get("rotation")
    if rotation:
        lines.append(f"\n🔄 【板块轮动】")
        lines.append("-" * 40)
        if rotation.get("new"):
            lines.append(f"  🆕 新入热门: {', '.join(rotation['new'])}")
        if rotation.get("gone"):
            lines.append(f"  📤 退出热门: {', '.join(rotation['gone'])}")
        if rotation.get("hot"):
            for h in rotation["hot"]:
                arrow = "🔺" if h["change"] > 0 else "🔻"
                lines.append(f"  {arrow} {h['name']}: 今日 {h['today']:+.2f}% (变化 {h['change']:+.2f}%)")


def _render_hotsearch(data, lines):
    if data.get("stock_hot"):
        lines.append(f"\n🔥 【A股热搜（多平台）】")
        lines.append("-" * 40)
        for item in data["stock_hot"][:15]:
            hot_str = format_hot(item.get("hot", 0))
            reason = item.get("match_reason", "")
            platform = item.get("platform_cn", item.get("source_platform", ""))
            sentiment = item.get("sentiment_emoji", "")
            multi = " 📡" if item.get("multi_platform") else ""
            lines.append(f"  {sentiment}#{item['keyword']}#  🔥{hot_str}  ({reason}) [{platform}]{multi}")


def _render_zt_dt(data, lines):
    zt_dt = data.get("zt_dt", {})
    if zt_dt.get("涨停"):
        lines.append(f"\n🟢 【涨停板 TOP10】")
        lines.append("-" * 40)
        for item in zt_dt["涨停"][:10]:
            lines.append(f"  {item['name']}({item['code']}) {item['change_pct']:+.1f}%  {item.get('reason', '')}")

    if zt_dt.get("跌停"):
        lines.append(f"\n🔴 【跌停板 TOP5】")
        lines.append("-" * 40)
        for item in zt_dt["跌停"][:5]:
            lines.append(f"  {item['name']}({item['code']}) {item['change_pct']:+.1f}%")


def _render_sectors(data, lines):
    if data.get("sectors"):
        lines.append(f"\n📊 【热门板块 TOP10】")
        lines.append("-" * 40)
        for s in data["sectors"][:10]:
            emoji = "🟢" if s["change_pct"] > 0 else "🔴"
            lines.append(f"  {emoji} {s['name']}: {s['change_pct']:+.2f}%  领涨: {s.get('leader', '')}")


def _render_alerts(data, lines):
    alerts = data.get("triggered_alerts", [])
    if alerts:
        lines.append(f"\n🚨 【自选股预警】")
        lines.append("-" * 40)
        for a in alerts:
            lines.append(f"  ⚠️  {a['code']} {a['type']} 触发阈值 {a['threshold']}")


def _render_correlation(data, lines):
    corr = data.get("correlation", {})
    if corr.get("insights"):
        lines.append(f"\n🔗 【热搜 vs 行情 关联分析】")
        lines.append("-" * 40)
        for insight in corr["insights"]:
            lines.append(f"  {insight}")


def _render_history(data, lines):
    snapshots = load_recent_snapshots(5)
    if len(snapshots) > 1:
        lines.append(f"\n📅 【历史数据对比】")
        lines.append("-" * 40)
        for snap in reversed(snapshots):
            zt_c = len(snap.get("zt_dt", {}).get("涨停", []))
            dt_c = len(snap.get("zt_dt", {}).get("跌停", []))
            sec_c = len(snap.get("sectors", []))
            nb_net = snap.get("northbound", {}).get("合计", {}).get("net", 0)
            nb_str = format_yi(nb_net) if nb_net else "N/A"
            lines.append(f"  📌 {snap['date']}: 涨停{zt_c}家 / 跌停{dt_c}家 / 板块{sec_c}个  北向: {nb_str}")
