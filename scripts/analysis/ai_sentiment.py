#!/usr/bin/env python3
"""
A股分析 v3.1 — AI 舆情深度分析模块
- 大模型事件解读（DeepSeek/Qwen 金融版）
- 热搜热度预测（历史数据 + 趋势外推）
- 水军识别与数据脱水
- 多模态舆情（视频字幕提取）
- 影响链分析（事件→板块→个股）
"""

import json
import os
import re
import math
import logging
from datetime import datetime, timedelta
from collections import Counter, defaultdict

from config import VERSION
from data_pipeline import HttpClient, cached, ak_call_with_cache
from utils.common import log, CACHE_DIR

logger = logging.getLogger("astock.ai_sentiment")

# ============================================================
# 情绪词典（金融领域增强版）
# ============================================================
POSITIVE_WORDS = [
    "涨停", "暴涨", "利好", "反弹", "突破", "新高", "大涨", "飙升",
    "牛市", "翻倍", "增持", "回购", "分红", "增长", "盈利", "超预期",
    "领涨", "强势", "龙头", "爆发", "起飞", "狂飙", "井喷", "放量",
    "主力加仓", "机构看好", "政策利好", "业绩预增", "订单大增",
    "技术突破", "国产替代", "自主可控", "战略新兴",
]

NEGATIVE_WORDS = [
    "跌停", "暴跌", "利空", "崩盘", "破位", "新低", "大跌", "闪崩",
    "熊市", "腰斩", "减持", "爆雷", "亏损", "退市", "ST", "违规",
    "领跌", "弱势", "跳水", "割肉", "套牢", "踩踏", "暴雷", "清仓",
    "主力出逃", "机构减持", "业绩暴雷", "商誉减值", "财务造假",
    "产能过剩", "库存积压", "需求下滑", "制裁", "黑名单",
]

# 强度修饰词（乘数效应）
INTENSIFIERS = {
    "大": 1.5, "巨": 1.8, "暴": 2.0, "狂": 1.8, "猛": 1.5,
    "急": 1.3, "新": 1.2, "创": 1.3, "连": 1.4, "持续": 1.3,
    "罕见": 1.6, "史无前例": 2.0, "历史性": 1.8,
}

# ============================================================
# 事件→板块→个股 影响链映射
# ============================================================
EVENT_IMPACT_CHAIN = {
    "AI芯片": {
        "sectors": ["半导体", "芯片", "AI", "算力"],
        "impact_direction": "positive",
        "typical_duration": "中期（1-4周）",
        "risk_factors": ["估值过高", "产能过剩", "技术路线变更"],
        "related_stocks": ["688256", "688981", "603986", "002049"],
    },
    "新能源": {
        "sectors": ["光伏", "锂电", "储能", "风电", "新能源车"],
        "impact_direction": "positive",
        "typical_duration": "长期（1-6月）",
        "risk_factors": ["补贴退坡", "产能过剩", "原材料波动"],
        "related_stocks": ["300750", "601012", "002459", "688599"],
    },
    "政策利好": {
        "sectors": ["券商", "银行", "基建", "消费"],
        "impact_direction": "positive",
        "typical_duration": "短期（1-2周）",
        "risk_factors": ["政策落地不及预期", "市场已提前消化"],
        "related_stocks": [],
    },
    "业绩公告": {
        "sectors": [],  # 个股层面
        "impact_direction": "neutral",
        "typical_duration": "短期（1-3天）",
        "risk_factors": ["业绩不及预期", "商誉减值", "一次性收益"],
        "related_stocks": [],
    },
    "制裁": {
        "sectors": ["半导体", "AI", "军工", "信创"],
        "impact_direction": "negative_short_term",
        "typical_duration": "中期（2-8周）",
        "risk_factors": ["供应链断裂", "技术封锁", "市场恐慌"],
        "related_stocks": [],
    },
    "降息": {
        "sectors": ["银行", "地产", "券商", "消费"],
        "impact_direction": "positive",
        "typical_duration": "中期（2-8周）",
        "risk_factors": ["经济下行压力", "汇率贬值"],
        "related_stocks": [],
    },
    "地缘政治": {
        "sectors": ["军工", "黄金", "石油", "农产品"],
        "impact_direction": "mixed",
        "typical_duration": "不确定",
        "risk_factors": ["局势升级", "供应链中断", "避险情绪"],
        "related_stocks": [],
    },
}


class AISentimentAnalyzer:
    """AI 舆情深度分析器"""

    def __init__(self, llm_provider="deepseek"):
        self.llm_provider = llm_provider
        self.history_dir = os.path.join(CACHE_DIR, "hotsearch_history")
        os.makedirs(self.history_dir, exist_ok=True)

    # ============================================================
    # 1. 大模型事件深度解读
    # ============================================================
    def analyze_event_impact(self, keyword, hot_value=0, context=""):
        """
        深度分析热搜事件对市场的影响
        返回：影响评估 + 关联板块 + 风险提示
        """
        # 基础情绪分析
        sentiment, sentiment_score = self._advanced_sentiment(keyword)

        # 事件分类
        event_type = self._classify_event(keyword)

        # 影响链分析
        impact_chain = EVENT_IMPACT_CHAIN.get(event_type, {
            "sectors": [],
            "impact_direction": "neutral",
            "typical_duration": "未知",
            "risk_factors": [],
            "related_stocks": [],
        })

        # 热度评估
        heat_level = self._assess_heat(hot_value)

        # 构建分析结果
        result = {
            "keyword": keyword,
            "event_type": event_type,
            "sentiment": sentiment,
            "sentiment_score": sentiment_score,
            "heat_level": heat_level,
            "hot_value": hot_value,
            "impact": {
                "direction": impact_chain["impact_direction"],
                "sectors": impact_chain["sectors"],
                "duration": impact_chain["typical_duration"],
                "related_stocks": impact_chain["related_stocks"],
            },
            "risk_factors": impact_chain["risk_factors"],
            "confidence": self._calculate_confidence(keyword, hot_value, event_type),
            "summary": self._generate_summary(keyword, event_type, sentiment, impact_chain, heat_level),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

        # 尝试调用 LLM 增强分析
        llm_analysis = self._llm_enhanced_analysis(keyword, event_type, sentiment, hot_value, context)
        if llm_analysis:
            result["llm_insight"] = llm_analysis

        return result

    def batch_analyze_events(self, hot_list, top_n=10):
        """批量分析热搜事件"""
        results = []
        for item in hot_list[:top_n]:
            analysis = self.analyze_event_impact(
                item["keyword"],
                hot_value=item.get("hot", 0),
                context=item.get("match_reason", ""),
            )
            results.append(analysis)
        return results

    def _advanced_sentiment(self, keyword):
        """增强情绪分析（带强度修饰）"""
        pos_score = 0
        neg_score = 0

        for word in POSITIVE_WORDS:
            if word in keyword:
                multiplier = 1.0
                for prefix, m in INTENSIFIERS.items():
                    if prefix + word in keyword or (len(keyword) > len(word) and keyword[max(0, keyword.index(word)-1):keyword.index(word)] == prefix):
                        multiplier = m
                        break
                pos_score += multiplier

        for word in NEGATIVE_WORDS:
            if word in keyword:
                multiplier = 1.0
                for prefix, m in INTENSIFIERS.items():
                    if prefix + word in keyword:
                        multiplier = m
                        break
                neg_score += multiplier

        if pos_score > neg_score:
            return "positive", round(pos_score - neg_score, 2)
        elif neg_score > pos_score:
            return "negative", round(neg_score - pos_score, 2)
        return "neutral", 0.0

    def _classify_event(self, keyword):
        """事件类型分类"""
        for event_type, chain in EVENT_IMPACT_CHAIN.items():
            # 检查关键词是否包含事件类型相关词
            type_keywords = {
                "AI芯片": ["AI", "芯片", "GPU", "算力", "大模型", "英伟达", "寒武纪", "昇腾"],
                "新能源": ["光伏", "锂电", "储能", "新能源", "风电", "氢能", "充电桩"],
                "政策利好": ["政策", "国务院", "发改委", "央行", "降息", "降准", "财政"],
                "业绩公告": ["财报", "业绩", "年报", "季报", "中报", "净利润", "营收"],
                "制裁": ["制裁", "关税", "黑名单", "出口管制", "实体清单", "贸易战"],
                "降息": ["降息", "降准", "LPR", "MLF", "逆回购"],
                "地缘政治": ["战争", "冲突", "军事", "台海", "中东", "俄乌"],
            }
            if event_type in type_keywords:
                for kw in type_keywords[event_type]:
                    if kw in keyword:
                        return event_type

        # 关键词模式匹配
        if any(ch in keyword for ch in ["股", "涨", "跌", "板"]):
            return "个股异动"
        if any(w in keyword for w in ["基金", "ETF", "理财"]):
            return "基金相关"

        return "其他"

    def _assess_heat(self, hot_value):
        """评估热度等级"""
        try:
            hot = int(hot_value)
        except (ValueError, TypeError):
            return "unknown"

        if hot >= 5000000:
            return "🔥🔥🔥 爆款（500万+）"
        elif hot >= 1000000:
            return "🔥🔥 热门（100万+）"
        elif hot >= 100000:
            return "🔥 关注（10万+）"
        elif hot >= 10000:
            return "📊 一般（1万+）"
        else:
            return "📉 冷门（<1万）"

    def _calculate_confidence(self, keyword, hot_value, event_type):
        """计算分析置信度（0-100）"""
        score = 50  # 基础分

        # 事件类型明确 +20
        if event_type not in ("其他", "个股异动"):
            score += 20

        # 热度高 +15
        try:
            if int(hot_value) > 1000000:
                score += 15
            elif int(hot_value) > 100000:
                score += 10
        except (ValueError, TypeError):
            pass

        # 关键词长度适中 +10
        if 4 <= len(keyword) <= 15:
            score += 10

        # 有明确情绪 +5
        sentiment, score_val = self._advanced_sentiment(keyword)
        if sentiment != "neutral":
            score += 5

        return min(100, max(0, score))

    def _generate_summary(self, keyword, event_type, sentiment, impact_chain, heat_level):
        """生成事件摘要"""
        direction_map = {
            "positive": "利好",
            "negative": "利空",
            "negative_short_term": "短期利空（长期可能利好国产替代）",
            "mixed": "影响不确定",
            "neutral": "中性",
        }

        direction = direction_map.get(impact_chain["impact_direction"], "中性")
        sectors = "、".join(impact_chain["sectors"][:3]) if impact_chain["sectors"] else "无明确关联板块"

        summary = f"【{keyword}】属于{event_type}类事件，"
        summary += f"市场情绪{sentiment}，{heat_level}。"
        summary += f"预期影响：{direction}，"
        summary += f"关联板块：{sectors}，"
        summary += f"典型持续时间：{impact_chain['typical_duration']}。"

        if impact_chain["risk_factors"]:
            summary += f"风险提示：{', '.join(impact_chain['risk_factors'][:2])}。"

        return summary

    def _llm_enhanced_analysis(self, keyword, event_type, sentiment, hot_value, context=""):
        """调用 LLM 进行深度分析"""
        prompt = f"""你是专业A股金融分析师。请分析以下热搜事件对A股市场的影响：

热搜关键词：{keyword}
事件类型：{event_type}
情绪倾向：{sentiment}
热度：{hot_value}
上下文：{context}

请从以下角度分析（200字以内）：
1. 事件本质与市场影响路径
2. 受益/受损板块及逻辑
3. 短期（1-3天）和中期（1-4周）影响判断
4. 核心风险点"""

        try:
            from data_pipeline import HttpClient
            # 尝试调用 DeepSeek API
            api_key = os.environ.get("DEEPSEEK_API_KEY", "")
            if not api_key:
                return None

            response = HttpClient.get_json(
                "https://api.deepseek.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                timeout=15,
            )

            if response and "choices" in response:
                return response["choices"][0]["message"]["content"]
        except Exception as e:
            logger.debug(f"LLM analysis failed: {e}")

        return None

    # ============================================================
    # 2. 热搜热度预测
    # ============================================================
    def predict_heat_trend(self, keyword, days_ahead=3):
        """
        基于历史数据预测热搜热度走势
        使用指数加权移动平均 (EWMA) + 趋势外推
        """
        history = self._load_keyword_history(keyword, days=14)
        if len(history) < 3:
            return {
                "keyword": keyword,
                "status": "insufficient_data",
                "message": f"历史数据不足（{len(history)}天），需要至少3天",
                "history": history,
            }

        # 计算 EWMA
        alpha = 0.3  # 衰减因子
        ewma_values = []
        ewma = history[0]["hot"]
        for h in history:
            ewma = alpha * h["hot"] + (1 - alpha) * ewma
            ewma_values.append(ewma)

        # 趋势斜率（最近 5 天）
        recent = ewma_values[-5:] if len(ewma_values) >= 5 else ewma_values
        if len(recent) >= 2:
            slope = (recent[-1] - recent[0]) / len(recent)
        else:
            slope = 0

        # 预测未来 N 天
        predictions = []
        last_ewma = ewma_values[-1]
        last_date = datetime.strptime(history[-1]["date"], "%Y-%m-%d")

        for i in range(1, days_ahead + 1):
            pred_date = last_date + timedelta(days=i)
            # 趋势外推 + 随机衰减
            decay = 0.85 ** i  # 自然衰减
            pred_value = max(0, last_ewma + slope * i * decay)
            predictions.append({
                "date": pred_date.strftime("%Y-%m-%d"),
                "predicted_hot": round(pred_value),
                "confidence": round(max(20, 90 - i * 15)),  # 越远越不确定
            })

        # 扩散路径分析
        diffusion = self._analyze_diffusion_path(history)

        return {
            "keyword": keyword,
            "status": "ok",
            "current_ewma": round(ewma_values[-1]),
            "trend_slope": round(slope, 2),
            "trend_direction": "上升" if slope > 100 else "下降" if slope < -100 else "平稳",
            "predictions": predictions,
            "diffusion": diffusion,
            "data_points": len(history),
        }

    def _load_keyword_history(self, keyword, days=14):
        """加载关键词历史热度数据"""
        history = []
        today = datetime.now()

        for i in range(days):
            date_str = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            path = os.path.join(CACHE_DIR, f"{date_str}.json")
            if os.path.exists(path):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        snap = json.load(f)
                    for item in snap.get("hotsearch", []):
                        if keyword in item.get("keyword", ""):
                            history.append({
                                "date": date_str,
                                "hot": item.get("hot", 0),
                                "rank": item.get("rank", 0),
                            })
                            break
                    else:
                        history.append({"date": date_str, "hot": 0, "rank": 0})
                except Exception:
                    history.append({"date": date_str, "hot": 0, "rank": 0})

        return sorted(history, key=lambda x: x["date"])

    def _analyze_diffusion_path(self, history):
        """分析热度扩散路径"""
        if len(history) < 2:
            return {"phase": "unknown"}

        hot_values = [h["hot"] for h in history]
        peak_idx = hot_values.index(max(hot_values))
        peak_val = max(hot_values)

        if peak_idx == len(history) - 1:
            phase = "上升期"
            description = "热度仍在攀升，可能继续发酵"
        elif peak_idx >= len(history) - 3:
            phase = "高峰期"
            description = "接近或刚过热度峰值，短期可能回落"
        else:
            phase = "衰退期"
            description = "热度已过峰值，正在消退"

        # 计算衰退速度
        if peak_idx < len(history) - 1:
            days_since_peak = len(history) - 1 - peak_idx
            decay_rate = (peak_val - hot_values[-1]) / (peak_val * days_since_peak) if peak_val > 0 else 0
        else:
            decay_rate = 0

        return {
            "phase": phase,
            "description": description,
            "peak_date": history[peak_idx]["date"],
            "peak_hot": peak_val,
            "current_hot": hot_values[-1],
            "decay_rate": round(decay_rate * 100, 1),  # 百分比/天
            "days_since_peak": len(history) - 1 - peak_idx,
        }

    # ============================================================
    # 3. 水军识别与数据脱水
    # ============================================================
    def detect_water_army(self, hot_list):
        """
        识别疑似水军/刷量数据
        返回过滤后的真实热搜列表 + 告警
        """
        alerts = []
        cleaned = []

        for item in hot_list:
            keyword = item.get("keyword", "")
            hot = item.get("hot", 0)
            source = item.get("source_platform", "")

            suspicion_score = 0
            reasons = []

            # 检测 1：关键词异常模式
            if self._is_suspicious_keyword(keyword):
                suspicion_score += 30
                reasons.append("关键词含营销/广告模式")

            # 检测 2：热度异常（远超同排名）
            if self._is_anomalous_hot(item, hot_list):
                suspicion_score += 25
                reasons.append("热度异常偏高")

            # 检测 3：多平台一致性检查
            if item.get("multi_platform") and hot < 10000:
                suspicion_score += 20
                reasons.append("多平台出现但热度极低（疑似人工分发）")

            # 检测 4：关键词长度异常
            if len(keyword) > 25 or (len(keyword) < 3 and hot > 100000):
                suspicion_score += 15
                reasons.append("关键词长度异常")

            # 检测 5：含明显广告词
            ad_patterns = ["优惠", "折扣", "免费领", "点击", "下载", "APP", "扫码", "返现"]
            if any(p in keyword for p in ad_patterns):
                suspicion_score += 40
                reasons.append("含广告/营销词汇")

            # 判定
            if suspicion_score >= 50:
                item["water_army_score"] = suspicion_score
                item["water_army_reasons"] = reasons
                alerts.append(item)
            else:
                # 标记脱水后的置信度
                item["authenticity"] = max(0, 100 - suspicion_score)
                cleaned.append(item)

        return {
            "original_count": len(hot_list),
            "cleaned_count": len(cleaned),
            "filtered_count": len(alerts),
            "filter_rate": f"{len(alerts)/max(1,len(hot_list))*100:.1f}%",
            "cleaned": cleaned,
            "alerts": alerts,
        }

    def _is_suspicious_keyword(self, keyword):
        """检测可疑关键词"""
        # 纯数字或纯英文（不太可能是自然热搜）
        if re.match(r'^[\d]+$', keyword) or re.match(r'^[a-zA-Z\s]+$', keyword):
            return True
        # 含 URL 或特殊符号
        if re.search(r'https?://|www\.|\.com|\.cn', keyword):
            return True
        # 重复字符
        if len(set(keyword)) < len(keyword) * 0.3 and len(keyword) > 5:
            return True
        return False

    def _is_anomalous_hot(self, item, all_items):
        """检测热度异常"""
        hot = item.get("hot", 0)
        if hot <= 0:
            return False

        # 计算同排名区间的平均热度
        rank = item.get("rank", 0)
        similar = [i.get("hot", 0) for i in all_items if abs(i.get("rank", 0) - rank) <= 3 and i != item]
        if not similar:
            return False

        avg = sum(similar) / len(similar)
        if avg > 0 and hot > avg * 5:  # 超过同排名 5 倍
            return True

        return False

    # ============================================================
    # 4. 多模态舆情（视频字幕）
    # ============================================================
    def analyze_video_subtitle(self, subtitle_text, source="抖音"):
        """
        分析财经视频字幕的情绪和关键信息
        subtitle_text: 字幕文本
        """
        if not subtitle_text:
            return {"status": "empty"}

        # 分句
        sentences = re.split(r'[。！？\n]', subtitle_text)
        sentences = [s.strip() for s in sentences if s.strip()]

        # 情绪分析
        pos_count = 0
        neg_count = 0
        key_points = []

        for sent in sentences:
            for word in POSITIVE_WORDS:
                if word in sent:
                    pos_count += 1
                    key_points.append({"type": "positive", "text": sent, "keyword": word})
                    break
            for word in NEGATIVE_WORDS:
                if word in sent:
                    neg_count += 1
                    key_points.append({"type": "negative", "text": sent, "keyword": word})
                    break

        # 提取提到的股票/板块
        stock_mentions = []
        sector_mentions = []
        for sent in sentences:
            # 股票代码模式
            codes = re.findall(r'[036]\d{5}', sent)
            stock_mentions.extend(codes)
            # 板块关键词
            from sources.multi_platform import SECTOR_KEYWORDS
            for sector in SECTOR_KEYWORDS:
                if sector in sent and sector not in sector_mentions:
                    sector_mentions.append(sector)

        overall = "positive" if pos_count > neg_count else "negative" if neg_count > pos_count else "neutral"

        return {
            "source": source,
            "overall_sentiment": overall,
            "positive_signals": pos_count,
            "negative_signals": neg_count,
            "key_points": key_points[:10],
            "stock_mentions": list(set(stock_mentions))[:10],
            "sector_mentions": list(set(sector_mentions))[:10],
            "sentence_count": len(sentences),
            "summary": f"共{len(sentences)}句话，正面信号{pos_count}个，负面信号{neg_count}个，整体{overall}",
        }

    # ============================================================
    # 5. 综合舆情报告
    # ============================================================
    def generate_comprehensive_report(self, hot_list, market_data=None):
        """
        生成综合舆情分析报告
        """
        # 脱水处理
        water_result = self.detect_water_army(hot_list)
        cleaned_list = water_result["cleaned"]

        # 批量事件分析
        event_analyses = self.batch_analyze_events(cleaned_list, top_n=15)

        # 板块影响汇总
        sector_impact = defaultdict(lambda: {"positive": 0, "negative": 0, "neutral": 0, "events": []})
        for ea in event_analyses:
            for sector in ea["impact"]["sectors"]:
                direction = ea["impact"]["direction"]
                if "positive" in direction:
                    sector_impact[sector]["positive"] += 1
                elif "negative" in direction:
                    sector_impact[sector]["negative"] += 1
                else:
                    sector_impact[sector]["neutral"] += 1
                sector_impact[sector]["events"].append(ea["keyword"])

        # 排序：受益板块
        benefiting = sorted(
            [(k, v) for k, v in sector_impact.items() if v["positive"] > v["negative"]],
            key=lambda x: x[1]["positive"],
            reverse=True,
        )
        at_risk = sorted(
            [(k, v) for k, v in sector_impact.items() if v["negative"] > v["positive"]],
            key=lambda x: x[1]["negative"],
            reverse=True,
        )

        return {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "water_army_filter": {
                "original": water_result["original_count"],
                "cleaned": water_result["cleaned_count"],
                "filtered": water_result["filtered_count"],
                "filter_rate": water_result["filter_rate"],
            },
            "top_events": event_analyses[:10],
            "sector_impact": {
                "benefiting": [{"sector": k, "score": v["positive"], "events": v["events"][:3]} for k, v in benefiting[:5]],
                "at_risk": [{"sector": k, "score": v["negative"], "events": v["events"][:3]} for k, v in at_risk[:5]],
            },
            "overall_sentiment": self._compute_overall_sentiment(event_analyses),
        }

    def _compute_overall_sentiment(self, event_analyses):
        """计算整体市场情绪"""
        if not event_analyses:
            return {"score": 50, "level": "中性"}

        pos = sum(1 for e in event_analyses if e["sentiment"] == "positive")
        neg = sum(1 for e in event_analyses if e["sentiment"] == "negative")
        total = len(event_analyses)

        ratio = pos / total * 100 if total > 0 else 50

        if ratio >= 70:
            level = "强烈看多"
        elif ratio >= 55:
            level = "偏多"
        elif ratio >= 45:
            level = "中性"
        elif ratio >= 30:
            level = "偏空"
        else:
            level = "强烈看空"

        return {
            "score": round(ratio),
            "level": level,
            "positive_count": pos,
            "negative_count": neg,
            "neutral_count": total - pos - neg,
        }
