#!/usr/bin/env python3
"""
A股分析 v3.1 — 自选股增强模块
- 分组收益计算（总收益/年化/最大回撤）
- 持仓风险评估（行业集中度/相关性/风险敞口）
- 智能预警升级（价格突破/量能异常/技术信号）
- 自选股对比分析（多股横向对比）
"""

import json
import os
import math
import logging
from datetime import datetime, timedelta
from collections import defaultdict

from data_pipeline import ak_call_with_cache
from utils.common import log, CACHE_DIR

logger = logging.getLogger("astock.watchlist_pro")


class WatchlistProAnalyzer:
    """自选股增强分析器"""

    def __init__(self):
        pass

    # ============================================================
    # 1. 分组收益计算
    # ============================================================
    def calc_group_returns(self, watchlist_data, days=30):
        """
        计算每个分组的收益指标
        watchlist_data: {group_name: [{code, name, ...}, ...]}
        """
        results = {}

        for group_name, stocks in watchlist_data.items():
            group_returns = []
            stock_details = []

            for stock in stocks:
                code = stock.get("code", "")
                name = stock.get("name", code)
                entry_price = stock.get("entry_price")  # 可选：买入价

                # 获取历史数据
                returns = self._calc_stock_return(code, days, entry_price)
                if returns:
                    group_returns.append(returns["total_return_pct"])
                    stock_details.append({
                        "code": code,
                        "name": name,
                        **returns,
                    })

            if not group_returns:
                results[group_name] = {"status": "no_data", "stocks": []}
                continue

            # 组合指标
            avg_return = sum(group_returns) / len(group_returns)
            max_return = max(group_returns)
            min_return = min(group_returns)

            # 组合最大回撤（简化：用平均收益率序列计算）
            cumulative = [0]
            for r in group_returns:
                cumulative.append(cumulative[-1] + r)
            max_drawdown = self._calc_max_drawdown_from_series(cumulative)

            # 年化收益（假设 days 天的收益）
            annualized = ((1 + avg_return / 100) ** (365 / max(days, 1)) - 1) * 100 if days > 0 else 0

            results[group_name] = {
                "stock_count": len(stock_details),
                "avg_return_pct": round(avg_return, 2),
                "max_return_pct": round(max_return, 2),
                "min_return_pct": round(min_return, 2),
                "annualized_return_pct": round(annualized, 2),
                "max_drawdown_pct": round(max_drawdown, 2),
                "sharpe_ratio": self._calc_sharpe(group_returns),
                "stocks": sorted(stock_details, key=lambda x: -x["total_return_pct"]),
            }

        return results

    def _calc_stock_return(self, code, days, entry_price=None):
        """计算单只股票收益"""
        try:
            df = ak_call_with_cache("stock_zh_a_hist", symbol=code, period="daily", adjust="qfq")
            if df is None or len(df) < 2:
                return None

            df = df.tail(days + 1).reset_index(drop=True)
            close = df["收盘"].astype(float).tolist()

            if len(close) < 2:
                return None

            first = entry_price if entry_price else close[0]
            last = close[-1]
            total_return = (last - first) / first * 100

            # 最大回撤
            max_dd = self._calc_max_drawdown_from_series(close)

            # 波动率（日收益率标准差 * sqrt(252)）
            daily_returns = [(close[i] - close[i-1]) / close[i-1] for i in range(1, len(close)) if close[i-1] > 0]
            if daily_returns:
                mean_ret = sum(daily_returns) / len(daily_returns)
                variance = sum((r - mean_ret) ** 2 for r in daily_returns) / len(daily_returns)
                volatility = math.sqrt(variance) * math.sqrt(252) * 100
            else:
                volatility = 0

            return {
                "first_price": round(first, 2),
                "last_price": round(last, 2),
                "total_return_pct": round(total_return, 2),
                "max_drawdown_pct": round(max_dd, 2),
                "volatility_pct": round(volatility, 2),
                "data_days": len(close),
            }
        except Exception as e:
            logger.warning(f"Failed to calc return for {code}: {e}")
            return None

    def _calc_max_drawdown_from_series(self, series):
        """计算最大回撤"""
        if not series or len(series) < 2:
            return 0
        peak = series[0]
        max_dd = 0
        for val in series:
            if val > peak:
                peak = val
            dd = (peak - val) / abs(peak) * 100 if peak != 0 else 0
            if dd > max_dd:
                max_dd = dd
        return max_dd

    def _calc_sharpe(self, returns, risk_free_rate=3.0):
        """计算简化版夏普比率"""
        if not returns or len(returns) < 2:
            return 0
        mean_ret = sum(returns) / len(returns)
        variance = sum((r - mean_ret) ** 2 for r in returns) / len(returns)
        std = math.sqrt(variance) if variance > 0 else 1
        return round((mean_ret - risk_free_rate / 12) / std, 2) if std > 0 else 0

    # ============================================================
    # 2. 持仓风险评估
    # ============================================================
    def assess_portfolio_risk(self, stocks):
        """
        评估自选股组合风险
        stocks: [{code, name, weight?}, ...]
        """
        if not stocks:
            return {"status": "empty"}

        # 获取行业分类
        sector_map = self._get_sector_mapping()
        sector_exposure = defaultdict(lambda: {"count": 0, "stocks": []})
        stock_risks = []

        for stock in stocks:
            code = stock.get("code", "")
            name = stock.get("name", code)

            # 行业归属
            sector = sector_map.get(code, "未知")
            sector_exposure[sector]["count"] += 1
            sector_exposure[sector]["stocks"].append(name)

            # 个股风险
            risk = self._assess_single_stock_risk(code)
            if risk:
                stock_risks.append(risk)

        # 行业集中度（HHI 指数）
        total = len(stocks)
        hhi = sum((v["count"] / total) ** 2 for v in sector_exposure.values())

        # 集中度评级
        if hhi > 0.35:
            concentration = "高度集中（风险较大）"
        elif hhi > 0.2:
            concentration = "中等集中"
        else:
            concentration = "分散（风险较低）"

        # 风险汇总
        risk_scores = [r.get("risk_score", 50) for r in stock_risks if r]
        avg_risk = sum(risk_scores) / len(risk_scores) if risk_scores else 50

        return {
            "stock_count": len(stocks),
            "sector_exposure": {
                k: {"count": v["count"], "pct": round(v["count"] / total * 100, 1), "stocks": v["stocks"]}
                for k, v in sorted(sector_exposure.items(), key=lambda x: -x[1]["count"])
            },
            "concentration_hhi": round(hhi, 4),
            "concentration_label": concentration,
            "avg_risk_score": round(avg_risk),
            "stock_risks": stock_risks,
            "risk_summary": self._generate_risk_summary(sector_exposure, hhi, avg_risk, total),
        }

    def _get_sector_mapping(self):
        """获取股票→行业映射"""
        try:
            df = ak_call_with_cache("stock_board_industry_name_em")
            if df is None:
                return {}

            mapping = {}
            for _, row in df.iterrows():
                sector = str(row.get("板块名称", ""))
                try:
                    cons_df = ak_call_with_cache("stock_board_industry_cons_em", symbol=sector)
                    if cons_df is not None:
                        for _, c_row in cons_df.iterrows():
                            code = str(c_row.get("代码", ""))
                            if code:
                                mapping[code] = sector
                except Exception:
                    continue

            return mapping
        except Exception:
            return {}

    def _assess_single_stock_risk(self, code):
        """评估单只股票风险"""
        try:
            df = ak_call_with_cache("stock_zh_a_hist", symbol=code, period="daily", adjust="qfq")
            if df is None or len(df) < 20:
                return None

            close = df["收盘"].astype(float).tolist()
            volume = df["成交量"].astype(float).tolist()

            # 波动率
            daily_returns = [(close[i] - close[i-1]) / close[i-1] for i in range(1, len(close)) if close[i-1] > 0]
            if daily_returns:
                mean_ret = sum(daily_returns) / len(daily_returns)
                variance = sum((r - mean_ret) ** 2 for r in daily_returns) / len(daily_returns)
                volatility = math.sqrt(variance) * math.sqrt(252) * 100
            else:
                volatility = 0

            # 最大回撤
            max_dd = self._calc_max_drawdown_from_series(close[-60:])

            # 成交量异常（近5日 vs 20日均量）
            recent_vol = sum(volume[-5:]) / 5 if len(volume) >= 5 else 0
            avg_vol = sum(volume[-20:]) / 20 if len(volume) >= 20 else 1
            vol_ratio = recent_vol / avg_vol if avg_vol > 0 else 1

            # 风险评分（0-100，越高越危险）
            risk_score = 30  # 基础分
            if volatility > 50:
                risk_score += 25
            elif volatility > 30:
                risk_score += 15
            if max_dd > 30:
                risk_score += 20
            elif max_dd > 15:
                risk_score += 10
            if vol_ratio > 3:
                risk_score += 15  # 放量异常
            elif vol_ratio < 0.3:
                risk_score += 10  # 缩量异常

            risk_score = min(100, max(0, risk_score))

            if risk_score >= 70:
                risk_level = "高风险"
            elif risk_score >= 40:
                risk_level = "中等风险"
            else:
                risk_level = "低风险"

            return {
                "code": code,
                "volatility_pct": round(volatility, 2),
                "max_drawdown_pct": round(max_dd, 2),
                "volume_ratio": round(vol_ratio, 2),
                "risk_score": risk_score,
                "risk_level": risk_level,
            }
        except Exception as e:
            logger.warning(f"Risk assessment failed for {code}: {e}")
            return None

    def _generate_risk_summary(self, sector_exposure, hhi, avg_risk, total):
        """生成风险摘要"""
        top_sector = max(sector_exposure.items(), key=lambda x: x[1]["count"]) if sector_exposure else None

        summary = f"共{total}只股票，"
        if top_sector:
            summary += f"重仓行业「{top_sector[0]}」占比{top_sector[1]['count']/total*100:.0f}%，"
        summary += f"行业集中度{hhi:.2f}，"
        summary += f"平均风险评分{avg_risk:.0f}/100。"

        if hhi > 0.35:
            summary += "⚠️ 行业过于集中，建议适当分散。"
        if avg_risk > 60:
            summary += "⚠️ 整体风险偏高，建议降低仓位或增加防御性配置。"

        return summary

    # ============================================================
    # 3. 智能预警升级
    # ============================================================
    def check_advanced_alerts(self, stocks, alert_rules=None):
        """
        高级预警检查
        stocks: [{code, name}, ...]
        alert_rules: 自定义规则，None 则用默认规则
        """
        if alert_rules is None:
            alert_rules = {
                "price_breakout": True,     # 价格突破
                "volume_anomaly": True,     # 成交量异常
                "turnover_anomaly": True,   # 换手率异常
                "technical_signals": True,  # 技术指标信号
                "limit_approach": True,     # 涨跌停临近
            }

        triggered = []

        for stock in stocks:
            code = stock.get("code", "")
            name = stock.get("name", code)

            try:
                df = ak_call_with_cache("stock_zh_a_hist", symbol=code, period="daily", adjust="qfq")
                if df is None or len(df) < 20:
                    continue

                close = df["收盘"].astype(float).tolist()
                volume = df["成交量"].astype(float).tolist()
                high = df["最高"].astype(float).tolist()
                low = df["最低"].astype(float).tolist()

                current = close[-1]

                # 价格突破（20日新高/新低）
                if alert_rules.get("price_breakout"):
                    high_20d = max(high[-20:])
                    low_20d = min(low[-20:])
                    if current >= high_20d:
                        triggered.append({
                            "code": code, "name": name,
                            "type": "价格突破",
                            "detail": f"突破20日新高 {high_20d:.2f}",
                            "severity": "info",
                        })
                    elif current <= low_20d:
                        triggered.append({
                            "code": code, "name": name,
                            "type": "价格破位",
                            "detail": f"跌破20日新低 {low_20d:.2f}",
                            "severity": "warning",
                        })

                # 成交量异常（5日均量 vs 20日均量）
                if alert_rules.get("volume_anomaly"):
                    vol_5 = sum(volume[-5:]) / 5 if len(volume) >= 5 else 0
                    vol_20 = sum(volume[-20:]) / 20 if len(volume) >= 20 else 1
                    if vol_20 > 0:
                        vol_ratio = vol_5 / vol_20
                        if vol_ratio > 3:
                            triggered.append({
                                "code": code, "name": name,
                                "type": "放量异常",
                                "detail": f"近5日均量是20日均量的{vol_ratio:.1f}倍",
                                "severity": "warning",
                            })
                        elif vol_ratio < 0.3:
                            triggered.append({
                                "code": code, "name": name,
                                "type": "缩量异常",
                                "detail": f"近5日均量仅为20日均量的{vol_ratio:.1f}倍",
                                "severity": "info",
                            })

                # 涨跌停临近
                if alert_rules.get("limit_approach"):
                    prev_close = close[-2] if len(close) >= 2 else current
                    change_pct = (current - prev_close) / prev_close * 100 if prev_close > 0 else 0
                    if abs(change_pct) >= 8:
                        direction = "涨停" if change_pct > 0 else "跌停"
                        triggered.append({
                            "code": code, "name": name,
                            "type": f"临近{direction}",
                            "detail": f"涨跌幅 {change_pct:+.2f}%，距离{direction}板仅 {10-abs(change_pct):.1f}%",
                            "severity": "critical",
                        })

            except Exception as e:
                logger.warning(f"Alert check failed for {code}: {e}")

        return {
            "checked": len(stocks),
            "triggered_count": len(triggered),
            "alerts": sorted(triggered, key=lambda x: {"critical": 0, "warning": 1, "info": 2}.get(x["severity"], 3)),
        }

    # ============================================================
    # 4. 自选股对比分析
    # ============================================================
    def compare_stocks(self, codes, days=30):
        """
        多只股票横向对比
        """
        comparisons = []

        for code in codes:
            try:
                df = ak_call_with_cache("stock_zh_a_hist", symbol=code, period="daily", adjust="qfq")
                if df is None or len(df) < 5:
                    continue

                df = df.tail(days + 1).reset_index(drop=True)
                close = df["收盘"].astype(float).tolist()
                volume = df["成交量"].astype(float).tolist()
                high = df["最高"].astype(float).tolist()
                low = df["最低"].astype(float).tolist()

                # 基础数据
                first = close[0]
                last = close[-1]
                total_return = (last - first) / first * 100

                # 波动率
                daily_returns = [(close[i] - close[i-1]) / close[i-1] for i in range(1, len(close)) if close[i-1] > 0]
                if daily_returns:
                    mean_ret = sum(daily_returns) / len(daily_returns)
                    variance = sum((r - mean_ret) ** 2 for r in daily_returns) / len(daily_returns)
                    volatility = math.sqrt(variance) * math.sqrt(252) * 100
                else:
                    volatility = 0

                # 最大回撤
                max_dd = self._calc_max_drawdown_from_series(close)

                # 量能变化
                vol_recent = sum(volume[-5:]) / 5 if len(volume) >= 5 else 0
                vol_avg = sum(volume) / len(volume) if volume else 1
                vol_change = vol_recent / vol_avg if vol_avg > 0 else 1

                # 名称
                name = code
                try:
                    spot_df = ak_call_with_cache("stock_zh_a_spot_em")
                    if spot_df is not None:
                        row = spot_df[spot_df["代码"] == code]
                        if not row.empty:
                            name = str(row.iloc[0].get("名称", code))
                except Exception:
                    pass

                comparisons.append({
                    "code": code,
                    "name": name,
                    "total_return_pct": round(total_return, 2),
                    "volatility_pct": round(volatility, 2),
                    "max_drawdown_pct": round(max_dd, 2),
                    "volume_change": round(vol_change, 2),
                    "current_price": round(last, 2),
                    "period_high": round(max(high), 2),
                    "period_low": round(min(low), 2),
                })

            except Exception as e:
                logger.warning(f"Compare failed for {code}: {e}")

        # 排名
        if comparisons:
            comparisons.sort(key=lambda x: -x["total_return_pct"])
            for i, c in enumerate(comparisons):
                c["rank"] = i + 1

        return {
            "count": len(comparisons),
            "period_days": days,
            "stocks": comparisons,
            "best": comparisons[0] if comparisons else None,
            "worst": comparisons[-1] if comparisons else None,
        }
