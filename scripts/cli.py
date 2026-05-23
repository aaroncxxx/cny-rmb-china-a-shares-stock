#!/usr/bin/env python3
"""
A股分析 v3.0 — CLI 入口
从原 analyzer.py 拆分，只保留 argparse + 调度逻辑
"""

import sys
import os
import json
import argparse
import logging
from datetime import datetime

# 确保能 import 子模块
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

from config import VERSION
from utils.common import log, format_yi, format_hot
from holiday import is_trading_day, format_trading_status


def main():
    parser = argparse.ArgumentParser(
        description=f"A股热搜分析 v{VERSION} — 多平台热搜 + 资金分析 + 情绪指标 + Web UI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    # 输出格式
    parser.add_argument("--json", action="store_true", help="JSON 格式输出")
    parser.add_argument("--brief", action="store_true", help="精简模式：仅热搜 + 涨停")
    parser.add_argument("--trend", action="store_true", help="趋势模式：含大盘5日走势")
    parser.add_argument("--md", action="store_true", help="Markdown 格式输出")
    parser.add_argument("--html", action="store_true", help="交互式 HTML 报告")

    # 数据控制
    parser.add_argument("--no-weibo", action="store_true", help="跳过热搜数据")
    parser.add_argument("--no-market", action="store_true", help="跳过行情数据")
    parser.add_argument("--platforms", type=str, help="指定热搜平台（逗号分隔）")
    parser.add_argument("--proxy", type=str, help="代理地址")

    # 个股 & 自选股
    parser.add_argument("--stock", type=str, help="查询单只股票（代码）")
    parser.add_argument("--profile", type=str, help="个股多维画像（代码）")
    parser.add_argument("--watchlist", type=str, help="自选股过滤（逗号分隔）")
    parser.add_argument("--watchlist-file", type=str, help="从文件导入自选股")
    parser.add_argument("--export-watchlist", type=str, help="导出自选股到文件")

    # V2.2: 板块分析
    parser.add_argument("--sector-detail", type=str, help="板块内部分析")
    parser.add_argument("--subdivisions", type=str, help="概念细分查询")

    # V2.2: 自动化
    parser.add_argument("--archive", action="store_true", help="归档本次报告")
    parser.add_argument("--push", action="store_true", help="推送到已配置的 Webhook")
    parser.add_argument("--schedule", type=str, help="添加定时任务")
    parser.add_argument("--list-schedules", action="store_true", help="列出自定义定时任务")
    parser.add_argument("--webhook", type=str, help="添加 Webhook")
    parser.add_argument("--list-archives", type=str, nargs="?", const="all", help="列出归档文件")

    # V3.0: Web UI & 实时监控
    parser.add_argument("--web", action="store_true", help="启动 Web Dashboard")
    parser.add_argument("--web-port", type=int, default=8502, help="Web 端口（默认 8502）")
    parser.add_argument("--watch", type=int, metavar="SEC", help="实时监控模式（每 N 秒刷新）")
    parser.add_argument("--status", action="store_true", help="显示交易状态和缓存统计")

    # V3.1: AI 舆情 + 高级技术指标 + 自选股增强
    parser.add_argument("--ai-sentiment", action="store_true", help="AI 舆情深度分析（事件解读+水军过滤+板块影响）")
    parser.add_argument("--ai-predict", type=str, metavar="KEYWORD", help="热搜热度预测（关键词）")
    parser.add_argument("--ai-video", type=str, metavar="TEXT", help="视频字幕舆情分析")
    parser.add_argument("--technical", type=str, metavar="CODE", help="高级技术指标全套分析")
    parser.add_argument("--stc", type=str, metavar="CODE", help="STC 趋势加速器")
    parser.add_argument("--chop", type=str, metavar="CODE", help="CHOP 震荡探测器")
    parser.add_argument("--vzo", type=str, metavar="CODE", help="VZO 量能透视仪")
    parser.add_argument("--cmf", type=str, metavar="CODE", help="CMF 资金扫描仪")
    parser.add_argument("--obv", type=str, metavar="CODE", help="OBV 能量潮")
    parser.add_argument("--bollinger", type=str, metavar="CODE", help="布林带分析")
    parser.add_argument("--atr", type=str, metavar="CODE", help="ATR 平均真实波幅")
    parser.add_argument("--trend-quality", type=str, metavar="CODE", help="趋势质量评估")
    parser.add_argument("--chips", type=str, metavar="CODE", help="筹码分布分析")
    parser.add_argument("--combo-signal", type=str, metavar="CODE", help="多指标组合信号")
    parser.add_argument("--compare", type=str, metavar="CODES", help="多股对比（逗号分隔）")
    parser.add_argument("--risk", type=str, metavar="CODES", help="持仓风险评估（逗号分隔）")
    parser.add_argument("--group-returns", action="store_true", help="自选股分组收益计算")
    parser.add_argument("--advanced-alerts", action="store_true", help="智能预警检查")

    # 版本
    parser.add_argument("--version", action="version", version=f"A股分析 v{VERSION}")

    args = parser.parse_args()

    # ---- 版本/状态 ----
    if args.status:
        from data_pipeline import get_cache, get_rate_limiter
        cache = get_cache()
        rl = get_rate_limiter()
        print(f"📊 A股分析 v{VERSION}")
        print(f"  交易状态: {format_trading_status()}")
        print(f"  交易日: {'是' if is_trading_day() else '否'}")
        cs = cache.stats()
        print(f"  缓存: {cs['size']}/{cs['max_size']} 条 (TTL {cs['ttl']}s)")
        rs = rl.stats()
        print(f"  速率限制: {rs['active_calls']}/{rs['max_calls']} 调用/窗口")
        return

    # ---- Web UI ----
    if args.web:
        from web.app import create_app
        app = create_app()
        print(f"🌐 启动 Web Dashboard: http://0.0.0.0:{args.web_port}")
        app.run(host="0.0.0.0", port=args.web_port, debug=False)
        return

    # ---- 实时监控 ----
    if args.watch:
        _run_watch_mode(args)
        return

    # ---- 单股查询 ----
    if args.stock:
        _handle_stock_query(args)
        return

    # ---- 自选股文件操作 ----
    _handle_watchlist_ops(args)

    # ---- 个股画像 ----
    if args.profile:
        _handle_profile(args)
        return

    # ---- 板块分析 ----
    if args.sector_detail:
        _handle_sector_detail(args)
        return

    if args.subdivisions:
        _handle_subdivisions(args)
        return

    # ---- 定时任务 ----
    if args.schedule or args.list_schedules or args.webhook or args.list_archives is not None:
        _handle_automation(args)
        return

    # ---- V3.1: AI 舆情分析 ----
    if args.ai_sentiment:
        _handle_ai_sentiment(args)
        return

    if args.ai_predict:
        _handle_ai_predict(args)
        return

    if args.ai_video:
        _handle_ai_video(args)
        return

    # ---- V3.1: 高级技术指标 ----
    if args.technical:
        _handle_technical_full(args)
        return

    if args.stc:
        _handle_single_indicator("stc", args.stc)
        return
    if args.chop:
        _handle_single_indicator("chop", args.chop)
        return
    if args.vzo:
        _handle_single_indicator("vzo", args.vzo)
        return
    if args.cmf:
        _handle_single_indicator("cmf", args.cmf)
        return
    if args.obv:
        _handle_single_indicator("obv", args.obv)
        return
    if args.bollinger:
        _handle_single_indicator("bollinger", args.bollinger)
        return
    if args.atr:
        _handle_single_indicator("atr", args.atr)
        return
    if args.trend_quality:
        _handle_single_indicator("trend_quality", args.trend_quality)
        return
    if args.chips:
        _handle_single_indicator("chips", args.chips)
        return
    if args.combo_signal:
        _handle_combo_signal(args.combo_signal)
        return

    # ---- V3.1: 自选股增强 ----
    if args.compare:
        _handle_compare(args)
        return

    if args.risk:
        _handle_risk(args)
        return

    if args.group_returns:
        _handle_group_returns()
        return

    if args.advanced_alerts:
        _handle_advanced_alerts()
        return

    # ---- 主报告 ----
    from engine import collect_all_data
    from renderers.text import render_text
    from renderers.markdown import render_markdown
    from output.html_report import generate_html_report

    data = collect_all_data(args)

    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2, default=str))
    elif args.html:
        html = generate_html_report(data)
        from utils.common import CACHE_DIR
        html_path = os.path.join(CACHE_DIR, f"report_{datetime.now().strftime('%Y%m%d_%H%M')}.html")
        os.makedirs(os.path.dirname(html_path), exist_ok=True)
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"✅ HTML 报告已生成: {html_path}")
    elif args.md:
        print(render_markdown(data))
    else:
        print(render_text(data, brief=args.brief))

    # 归档
    if args.archive:
        from output.automation import AutomationManager
        from renderers.text import render_text as rt
        am = AutomationManager()
        path = am.archive_report(rt(data), data)
        print(f"📁 报告已归档: {path}")

    # 推送
    if args.push:
        from output.automation import AutomationManager
        from renderers.text import render_text as rt
        am = AutomationManager()
        results = am.push_report(rt(data))
        for r in results:
            status = "✅" if r["success"] else "❌"
            print(f"  {status} 推送到 {r['name']}")


def _handle_stock_query(args):
    """单股查询"""
    from engine import fetch_single_stock
    from analysis.capital import CapitalAnalyzer

    info = fetch_single_stock(args.stock)
    if not info:
        print(f"❌ 未找到股票 {args.stock}")
        return

    if args.json:
        cap = CapitalAnalyzer()
        fund = cap.fetch_single_stock_fund_flow(args.stock)
        info["fund_flow"] = fund
        print(json.dumps(info, ensure_ascii=False, indent=2))
    else:
        emoji = info.get("emoji", "🟢" if info["change_pct"] > 0 else "🔴")
        print(f"\n{emoji} {info['name']} ({info['code']})")
        print(f"  最新价: {info['price']}  涨跌: {info['change_pct']:+.2f}% ({info['change_amt']:+.2f})")
        print(f"  今开: {info['open']}  最高: {info['high']}  最低: {info['low']}  昨收: {info['prev_close']}")
        print(f"  成交量: {info['volume']:.0f}  成交额: {info['turnover']:.0f}  换手率: {info.get('turnover_rate', 'N/A')}")
        if info.get("pe"):
            print(f"  市盈率: {info['pe']}")
        fund = CapitalAnalyzer().fetch_single_stock_fund_flow(args.stock)
        if fund:
            print(f"  💰 主力净流入: {format_yi(fund.get('主力净流入', 0))}")
            print(f"     超大单: {format_yi(fund.get('超大单净流入', 0))}  大单: {format_yi(fund.get('大单净流入', 0))}")


def _handle_watchlist_ops(args):
    """自选股操作"""
    from analysis.watchlist import WatchlistManager
    wm = WatchlistManager()

    if args.watchlist_file:
        if args.watchlist_file.endswith(".csv"):
            count = wm.import_from_csv(args.watchlist_file)
        else:
            count = wm.import_from_txt(args.watchlist_file)
        print(f"✅ 导入 {count} 只自选股")
        sys.exit(0)

    if args.export_watchlist:
        count = wm.export_to_txt(args.export_watchlist)
        print(f"✅ 导出 {count} 只自选股到 {args.export_watchlist}")
        sys.exit(0)


def _handle_profile(args):
    """个股画像"""
    from analysis.stock_profile import StockProfiler
    from utils.common import format_yi

    profiler = StockProfiler()
    profile = profiler.get_full_profile(args.profile)

    if args.json:
        print(json.dumps(profile, ensure_ascii=False, indent=2, default=str))
    else:
        b = profile.get("basic", {})
        emoji = "🟢" if b.get("change_pct", 0) > 0 else "🔴" if b.get("change_pct", 0) < 0 else "⚪"
        print(f"\n{emoji} 【{b.get('name', '')} ({args.profile}) 个股画像】")
        print("-" * 50)
        print(f"  最新价: {b.get('price', 0)}  涨跌: {b.get('change_pct', 0):+.2f}%  PE: {b.get('pe', 'N/A')}  PB: {b.get('pb', 'N/A')}")
        print(f"  总市值: {b.get('total_mv', 'N/A')}  流通市值: {b.get('circ_mv', 'N/A')}  换手率: {b.get('turnover_rate', 'N/A')}")
        tech = profile.get("technical", {})
        if tech:
            print(f"\n  📐 技术指标:")
            for k, v in tech.items():
                print(f"    {k}: {v}")
        cap = profile.get("capital", {})
        if cap:
            print(f"\n  💰 资金面:")
            for k, v in cap.items():
                print(f"    {k}: {format_yi(v)}")
        anomaly = profile.get("anomaly")
        if anomaly:
            print(f"\n  ⚠️  异常检测:")
            for a in anomaly:
                print(f"    [{a['severity']}] {a['type']}: {a['detail']}")


def _handle_sector_detail(args):
    """板块内部分析"""
    from analysis.sector import SectorAnalyzer
    sec = SectorAnalyzer()
    result = sec.analyze_sector_internal(args.sector_detail)
    if result:
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"\n📊 【{args.sector_detail} 板块内部分析】")
            print("-" * 50)
            print(f"  总股票数: {result['total_stocks']}  平均涨跌: {result['avg_change']:+.2f}%")
            dist = result.get("distribution", {})
            print(f"  上涨: {dist.get('上涨', 0)}  下跌: {dist.get('下跌', 0)}  平盘: {dist.get('平盘', 0)}")
            if result.get("leaders"):
                print(f"\n  🏆 龙头股:")
                for s in result["leaders"]:
                    print(f"    {s['name']}({s['code']}) {s['change_pct']:+.2f}%")
    else:
        print(f"❌ 未找到板块 {args.sector_detail}")


def _handle_subdivisions(args):
    """概念细分"""
    from analysis.sector import SectorAnalyzer
    sec = SectorAnalyzer()
    if args.subdivisions == "all":
        subs = sec.list_all_subdivisions()
        for concept, tracks in subs.items():
            print(f"  {concept}: {', '.join(tracks)}")
    else:
        tracks = sec.get_concept_subdivision(args.subdivisions)
        if tracks:
            print(f"  {args.subdivisions} 细分赛道: {', '.join(tracks)}")
        else:
            print(f"  未找到 {args.subdivisions} 的细分数据")


def _handle_automation(args):
    """定时任务管理"""
    from output.automation import AutomationManager
    am = AutomationManager()

    if args.schedule:
        parts = args.schedule.split(",")
        if len(parts) >= 2:
            sch = am.add_schedule(parts[0].strip(), parts[1].strip(), parts[2].strip() if len(parts) > 2 else "")
            print(f"✅ 定时任务已添加: {sch['name']} @ {sch['time']}")
        else:
            print("❌ 格式: 名称,时间,参数")
        return

    if args.list_schedules:
        schedules = am.list_schedules()
        if schedules:
            print("📋 定时任务:")
            for s in schedules:
                status = "✅" if s.get("enabled") else "⏸️"
                print(f"  {status} {s['name']} @ {s['time']}  参数: {s.get('args', '')}")
        else:
            print("  暂无定时任务")
        return

    if args.webhook:
        parts = args.webhook.split(",")
        if len(parts) >= 2:
            wh = am.add_webhook(parts[0].strip(), parts[1].strip(), parts[2].strip() if len(parts) > 2 else "custom")
            print(f"✅ Webhook 已添加: {wh['name']} ({wh['type']})")
        else:
            print("❌ 格式: 名称,URL,类型")
        return

    if args.list_archives is not None:
        archives = am.list_archives(None if args.list_archives == "all" else args.list_archives)
        if archives:
            print("📁 归档文件:")
            for f in archives[:20]:
                print(f"  {f}")
        else:
            print("  暂无归档")


def _run_watch_mode(args):
    """实时监控模式"""
    import time
    from engine import collect_all_data
    from renderers.text import render_text

    interval = max(5, args.watch)
    print(f"🔄 实时监控模式 — 每 {interval} 秒刷新 (Ctrl+C 退出)")
    print("=" * 60)

    try:
        while True:
            try:
                # 清屏
                os.system("clear" if os.name != "nt" else "cls")
                data = collect_all_data(args)
                print(render_text(data, brief=True))
                print(f"\n⏱️  下次刷新: {interval}秒后 | Ctrl+C 退出")
                time.sleep(interval)
            except KeyboardInterrupt:
                raise
            except Exception as e:
                print(f"⚠️  数据获取失败: {e}")
                time.sleep(interval)
    except KeyboardInterrupt:
        print("\n👋 监控已停止")


# ============================================================
# V3.1: AI 舆情分析处理器
# ============================================================
def _handle_ai_sentiment(args):
    """AI 舆情深度分析"""
    from engine import collect_all_data
    from analysis.ai_sentiment import AISentimentAnalyzer

    print("🤖 AI 舆情深度分析...")
    data = collect_all_data(args)
    analyzer = AISentimentAnalyzer()

    hot_list = data.get("stock_hot", [])
    if not hot_list:
        print("❌ 无热搜数据")
        return

    # 水军过滤
    water_result = analyzer.detect_water_army(hot_list)
    print(f"\n🛡️ 【水军检测】")
    print(f"  原始: {water_result['original_count']} 条 → 脱水后: {water_result['cleaned_count']} 条（过滤 {water_result['filtered_count']} 条，{water_result['filter_rate']}）")

    if water_result["alerts"]:
        print(f"\n  ⚠️ 疑似水军/营销:")
        for a in water_result["alerts"][:5]:
            print(f"    #{a['keyword']}# 热度{a.get('hot',0)} 原因: {', '.join(a.get('water_army_reasons', []))}")

    # 事件深度分析
    print(f"\n📊 【事件深度解读 TOP10】")
    print("-" * 60)
    analyses = analyzer.batch_analyze_events(water_result["cleaned"], top_n=10)
    for ea in analyses:
        emoji = "🟢" if ea["sentiment"] == "positive" else "🔴" if ea["sentiment"] == "negative" else "⚪"
        print(f"\n  {emoji} #{ea['keyword']}# [{ea['event_type']}] 热度:{ea['heat_level']}")
        print(f"    影响: {ea['impact']['direction']} | 板块: {', '.join(ea['impact']['sectors'][:3]) or '无'}")
        print(f"    持续: {ea['impact']['duration']} | 置信度: {ea['confidence']}%")
        print(f"    📝 {ea['summary']}")
        if ea.get("llm_insight"):
            print(f"    🧠 AI: {ea['llm_insight']}")

    # 板块影响汇总
    print(f"\n🏭 【板块影响汇总】")
    report = analyzer.generate_comprehensive_report(hot_list, data)
    si = report["sector_impact"]
    if si["benefiting"]:
        print(f"  🟢 受益板块:")
        for b in si["benefiting"]:
            print(f"    {b['sector']}: +{b['score']} 分 (事件: {', '.join(b['events'][:3])})")
    if si["at_risk"]:
        print(f"  🔴 风险板块:")
        for r in si["at_risk"]:
            print(f"    {r['sector']}: -{r['score']} 分 (事件: {', '.join(r['events'][:3])})")

    # 整体情绪
    os = report["overall_sentiment"]
    print(f"\n📈 整体市场情绪: {os['level']}（得分 {os['score']}）")
    print(f"  正面 {os['positive_count']} | 负面 {os['negative_count']} | 中性 {os['neutral_count']}")


def _handle_ai_predict(args):
    """热搜热度预测"""
    from analysis.ai_sentiment import AISentimentAnalyzer
    analyzer = AISentimentAnalyzer()

    print(f"📈 热搜热度预测: {args.ai_predict}")
    result = analyzer.predict_heat_trend(args.ai_predict, days_ahead=3)

    if result["status"] == "insufficient_data":
        print(f"  ⚠️ {result['message']}")
        return

    print(f"\n  当前 EWMA: {result['current_ewma']}")
    print(f"  趋势方向: {result['trend_direction']}（斜率 {result['trend_slope']}）")

    diff = result.get("diffusion", {})
    if diff.get("phase"):
        print(f"  扩散阶段: {diff['phase']} — {diff['description']}")
        if diff.get("peak_date"):
            print(f"  峰值日期: {diff['peak_date']}（热度 {diff['peak_hot']}）")

    print(f"\n  📅 未来预测:")
    for pred in result.get("predictions", []):
        print(f"    {pred['date']}: 预测热度 {pred['predicted_hot']}（置信度 {pred['confidence']}%）")


def _handle_ai_video(args):
    """视频字幕舆情分析"""
    from analysis.ai_sentiment import AISentimentAnalyzer
    analyzer = AISentimentAnalyzer()

    result = analyzer.analyze_video_subtitle(args.ai_video)
    print(f"🎬 视频字幕舆情分析")
    print(f"  总结: {result['summary']}")
    if result.get("stock_mentions"):
        print(f"  提到股票: {', '.join(result['stock_mentions'])}")
    if result.get("sector_mentions"):
        print(f"  提到板块: {', '.join(result['sector_mentions'])}")
    if result.get("key_points"):
        print(f"  关键要点:")
        for kp in result["key_points"][:5]:
            emoji = "🟢" if kp["type"] == "positive" else "🔴"
            print(f"    {emoji} [{kp['keyword']}] {kp['text'][:60]}")


# ============================================================
# V3.1: 高级技术指标处理器
# ============================================================
def _handle_technical_full(code):
    """全套技术指标分析"""
    from analysis.advanced_technical import AdvancedTechnicalAnalyzer
    analyzer = AdvancedTechnicalAnalyzer()

    print(f"📐 高级技术指标分析: {code}")
    print("=" * 60)

    result = analyzer.generate_combo_signal(code)
    if not result:
        print("❌ 数据不足或股票不存在")
        return

    print(f"\n🎯 综合判定: {result['verdict']}（置信度 {result['confidence']}%）")
    print(f"  多头得分: {result['bullish_score']} | 空头得分: {result['bearish_score']}")
    if result["key_signals"]:
        print(f"  关键信号:")
        for s in result["key_signals"]:
            print(f"    • {s}")

    print(f"\n📊 各指标详情:")
    for name, indicator in result["indicators"].items():
        if indicator:
            print(f"\n  【{indicator['name']}】")
            print(f"    {indicator['description']}")

    # 趋势质量
    trend = analyzer.assess_trend_quality(code)
    if trend:
        print(f"\n  【趋势质量】")
        print(f"    {trend['description']}")

    # 筹码分布
    chips = analyzer.analyze_chip_distribution(code)
    if chips:
        print(f"\n  【筹码分布】")
        print(f"    {chips['description']}")


def _handle_single_indicator(indicator_type, code):
    """单个指标分析"""
    from analysis.advanced_technical import AdvancedTechnicalAnalyzer
    analyzer = AdvancedTechnicalAnalyzer()

    func_map = {
        "stc": analyzer.calc_stc,
        "chop": analyzer.calc_chop,
        "vzo": analyzer.calc_vzo,
        "cmf": analyzer.calc_cmf,
        "obv": analyzer.calc_obv,
        "bollinger": analyzer.calc_bollinger,
        "atr": analyzer.calc_atr,
        "trend_quality": analyzer.assess_trend_quality,
        "chips": analyzer.analyze_chip_distribution,
    }

    func = func_map.get(indicator_type)
    if not func:
        print(f"❌ 未知指标: {indicator_type}")
        return

    result = func(code)
    if not result:
        print(f"❌ 数据不足或股票不存在: {code}")
        return

    name = result.get("name", indicator_type)
    print(f"\n📊 {name}: {code}")
    print(f"  {result['description']}")
    if result.get("signal"):
        print(f"  信号: {result['signal']}")
    if result.get("history"):
        print(f"  近期走势: {result['history'][-10:]}")


def _handle_combo_signal(code):
    """多指标组合信号"""
    from analysis.advanced_technical import AdvancedTechnicalAnalyzer
    analyzer = AdvancedTechnicalAnalyzer()

    result = analyzer.generate_combo_signal(code)
    if not result:
        print("❌ 数据不足")
        return

    print(f"\n🎯 多指标组合信号: {code}")
    print(f"  判定: {result['verdict']}（置信度 {result['confidence']}%）")
    print(f"  多头: {result['bullish_score']} | 空头: {result['bearish_score']}")
    for s in result["key_signals"]:
        print(f"  • {s}")


# ============================================================
# V3.1: 自选股增强处理器
# ============================================================
def _handle_compare(args):
    """多股对比"""
    from analysis.watchlist_pro import WatchlistProAnalyzer
    analyzer = WatchlistProAnalyzer()

    codes = [c.strip() for c in args.compare.split(",")]
    print(f"📊 多股对比: {', '.join(codes)}")
    print("=" * 60)

    result = analyzer.compare_stocks(codes)
    if not result["stocks"]:
        print("❌ 无有效数据")
        return

    print(f"\n{'排名':<4} {'股票':<12} {'代码':<8} {'现价':>8} {'收益':>8} {'波动率':>8} {'回撤':>8} {'量变':>6}")
    print("-" * 70)
    for s in result["stocks"]:
        emoji = "🟢" if s["total_return_pct"] > 0 else "🔴"
        print(f" {s['rank']:<3} {emoji}{s['name']:<10} {s['code']:<8} {s['current_price']:>8.2f} {s['total_return_pct']:>+7.2f}% {s['volatility_pct']:>7.1f}% {s['max_drawdown_pct']:>7.1f}% {s['volume_change']:>5.1f}x")

    if result["best"]:
        print(f"\n  🏆 最佳: {result['best']['name']} ({result['best']['total_return_pct']:+.2f}%)")
    if result["worst"]:
        print(f"  📉 最差: {result['worst']['name']} ({result['worst']['total_return_pct']:+.2f}%)")


def _handle_risk(args):
    """持仓风险评估"""
    from analysis.watchlist_pro import WatchlistProAnalyzer
    analyzer = WatchlistProAnalyzer()

    codes = [c.strip() for c in args.risk.split(",")]
    stocks = [{"code": c} for c in codes]

    print(f"🛡️ 持仓风险评估: {', '.join(codes)}")
    print("=" * 60)

    result = analyzer.assess_portfolio_risk(stocks)

    print(f"\n  总结: {result['risk_summary']}")
    print(f"  行业集中度 HHI: {result['concentration_hhi']} ({result['concentration_label']})")
    print(f"  平均风险评分: {result['avg_risk_score']}/100")

    print(f"\n  📊 行业分布:")
    for sector, info in result["sector_exposure"].items():
        print(f"    {sector}: {info['count']}只 ({info['pct']}%) — {', '.join(info['stocks'][:3])}")

    if result.get("stock_risks"):
        print(f"\n  ⚠️ 个股风险:")
        for sr in sorted(result["stock_risks"], key=lambda x: -x.get("risk_score", 0)):
            emoji = "🔴" if sr["risk_score"] >= 70 else "🟡" if sr["risk_score"] >= 40 else "🟢"
            print(f"    {emoji} {sr['code']}: {sr['risk_level']}（{sr['risk_score']}分）波动{sr['volatility_pct']:.1f}% 回撤{sr['max_drawdown_pct']:.1f}%")


def _handle_group_returns():
    """自选股分组收益"""
    from analysis.watchlist import WatchlistManager
    from analysis.watchlist_pro import WatchlistProAnalyzer

    wm = WatchlistManager()
    all_stocks = wm.list()

    if not all_stocks:
        print("❌ 自选股为空")
        return

    # 按分组组织
    groups = defaultdict(list)
    for s in all_stocks:
        groups[s.get("group", "默认")].append(s)

    analyzer = WatchlistProAnalyzer()
    results = analyzer.calc_group_returns(groups)

    print(f"📊 自选股分组收益报告")
    print("=" * 60)

    for group_name, data in results.items():
        if data.get("status") == "no_data":
            print(f"\n  [{group_name}] 无数据")
            continue

        print(f"\n  [{group_name}] {data['stock_count']}只")
        print(f"    平均收益: {data['avg_return_pct']:+.2f}% | 年化: {data['annualized_return_pct']:+.2f}%")
        print(f"    最大回撤: {data['max_drawdown_pct']:.2f}% | 夏普: {data['sharpe_ratio']:.2f}")
        print(f"    最佳: {data['stocks'][0]['name']} ({data['stocks'][0]['total_return_pct']:+.2f}%)" if data['stocks'] else "")


def _handle_advanced_alerts():
    """智能预警检查"""
    from analysis.watchlist import WatchlistManager
    from analysis.watchlist_pro import WatchlistProAnalyzer

    wm = WatchlistManager()
    all_stocks = wm.list()

    if not all_stocks:
        print("❌ 自选股为空，请先添加自选股")
        return

    analyzer = WatchlistProAnalyzer()
    result = analyzer.check_advanced_alerts(all_stocks)

    print(f"🚨 智能预警检查（检查 {result['checked']} 只）")
    print("=" * 60)

    if not result["alerts"]:
        print("  ✅ 无预警触发")
        return

    print(f"\n  触发 {result['triggered_count']} 条预警:")
    for alert in result["alerts"]:
        severity_emoji = {"critical": "🔴", "warning": "🟡", "info": "🔵"}.get(alert["severity"], "⚪")
        print(f"  {severity_emoji} [{alert['type']}] {alert['name']}({alert['code']}): {alert['detail']}")


if __name__ == "__main__":
    main()
