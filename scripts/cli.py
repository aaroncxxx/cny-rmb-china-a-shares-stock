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


if __name__ == "__main__":
    main()
