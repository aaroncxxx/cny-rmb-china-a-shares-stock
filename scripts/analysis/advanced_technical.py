#!/usr/bin/env python3
"""
A股分析 v3.1 — 高级技术指标模块
- STC 趋势加速器
- CHOP 震荡探测器
- VZO 量能透视仪
- CMF 资金扫描仪
- OBV 能量潮
- 布林带 (Bollinger Bands)
- ATR 平均真实波幅
- 多指标组合信号
- 趋势质量评估
- 筹码分布分析
"""

import math
import logging
from datetime import datetime
from data_pipeline import ak_call_with_cache
from utils.common import log

logger = logging.getLogger("astock.technical")


class AdvancedTechnicalAnalyzer:
    """高级技术指标分析器"""

    def __init__(self):
        pass

    # ============================================================
    # 基础数据获取
    # ============================================================
    def _get_daily_data(self, code, days=120):
        """获取股票日线数据"""
        try:
            df = ak_call_with_cache("stock_zh_a_hist", symbol=code, period="daily", adjust="qfq")
            if df is not None and not df.empty:
                df = df.tail(days).reset_index(drop=True)
                return df
        except Exception as e:
            logger.warning(f"Failed to get daily data for {code}: {e}")
        return None

    # ============================================================
    # 1. STC 趋势加速器 (Schaff Trend Cycle)
    # ============================================================
    def calc_stc(self, code, cycle1=23, cycle2=50, cycle3=10):
        """
        STC 趋势加速器
        原理：MACD + 随机指标的组合，识别趋势的加速和减速
        返回：0-100，>75 超买，<25 超卖
        """
        df = self._get_daily_data(code, days=max(cycle1, cycle2) * 3)
        if df is None or len(df) < cycle2 * 2:
            return None

        close = df["收盘"].astype(float).tolist()

        # Step 1: 计算 MACD
        ema_fast = self._ema(close, cycle1)
        ema_slow = self._ema(close, cycle2)
        macd = [f - s for f, s in zip(ema_fast, ema_slow)]

        # Step 2: 第一次随机化
        stoch1 = self._stochastic(macd, cycle3)

        # Step 3: 第二次随机化（STC 值）
        stc = self._stochastic(stoch1, cycle3)

        # 归一化到 0-100
        min_val = min(stc[-50:]) if len(stc) >= 50 else min(stc)
        max_val = max(stc[-50:]) if len(stc) >= 50 else max(stc)
        if max_val != min_val:
            stc_norm = [(v - min_val) / (max_val - min_val) * 100 for v in stc]
        else:
            stc_norm = [50] * len(stc)

        current = stc_norm[-1] if stc_norm else 50
        prev = stc_norm[-2] if len(stc_norm) >= 1 else 50

        signal = "看多" if current > 75 and current > prev else \
                 "看空" if current < 25 and current < prev else \
                 "中性"

        return {
            "name": "STC 趋势加速器",
            "value": round(current, 2),
            "prev": round(prev, 2),
            "signal": signal,
            "description": f"STC={current:.1f}，{'超买区' if current>75 else '超卖区' if current<25 else '中性区'}",
            "history": [round(v, 2) for v in stc_norm[-20:]],
        }

    # ============================================================
    # 2. CHOP 震荡探测器 (Choppiness Index)
    # ============================================================
    def calc_chop(self, code, period=14):
        """
        CHOP 震荡探测器
        原理：测量市场是趋势还是震荡
        返回：0-100，>61.8 震荡市，<38.2 趋势市
        """
        df = self._get_daily_data(code, days=period * 3)
        if df is None or len(df) < period:
            return None

        high = df["最高"].astype(float).tolist()
        low = df["最低"].astype(float).tolist()
        close = df["收盘"].astype(float).tolist()

        # ATR 求和
        atr_sum = []
        for i in range(period, len(close)):
            tr_list = []
            for j in range(i - period, i):
                tr = max(
                    high[j] - low[j],
                    abs(high[j] - close[j - 1]) if j > 0 else 0,
                    abs(low[j] - close[j - 1]) if j > 0 else 0,
                )
                tr_list.append(tr)
            atr_sum.append(sum(tr_list))

        # CHOP = 100 * log10(ATR_sum / (Highest High - Lowest Low)) / log10(period)
        chop_values = []
        for i, a_sum in enumerate(atr_sum):
            idx = i + period
            hh = max(high[idx - period:idx])
            ll = min(low[idx - period:idx])
            if hh != ll and a_sum > 0:
                chop = 100 * math.log10(a_sum / (hh - ll)) / math.log10(period)
                chop_values.append(chop)
            else:
                chop_values.append(50)

        current = chop_values[-1] if chop_values else 50

        if current > 61.8:
            signal = "震荡市（适合高抛低吸）"
        elif current < 38.2:
            signal = "趋势市（适合趋势跟踪）"
        else:
            signal = "过渡期"

        return {
            "name": "CHOP 震荡探测器",
            "value": round(current, 2),
            "signal": signal,
            "description": f"CHOP={current:.1f}，{signal}",
            "history": [round(v, 2) for v in chop_values[-20:]],
        }

    # ============================================================
    # 3. VZO 量能透视仪 (Volume Zone Oscillator)
    # ============================================================
    def calc_vzo(self, code, period=14):
        """
        VZO 量能透视仪
        原理：基于成交量的方向性分析
        返回：-100 到 +100，>40 量能充沛，<-40 量能萎缩
        """
        df = self._get_daily_data(code, days=period * 4)
        if df is None or len(df) < period * 2:
            return None

        close = df["收盘"].astype(float).tolist()
        volume = df["成交量"].astype(float).tolist()

        # 计算方向性成交量
        dv = []
        for i in range(1, len(close)):
            if close[i] > close[i - 1]:
                dv.append(volume[i])
            elif close[i] < close[i - 1]:
                dv.append(-volume[i])
            else:
                dv.append(0)
        dv.insert(0, 0)

        # EMA 平滑
        ema_dv = self._ema(dv, period)
        ema_vol = self._ema(volume, period)

        # VZO = 100 * EMA(DV) / EMA(Volume)
        vzo_values = []
        for i in range(len(ema_dv)):
            if ema_vol[i] > 0:
                vzo = 100 * ema_dv[i] / ema_vol[i]
                vzo_values.append(max(-100, min(100, vzo)))
            else:
                vzo_values.append(0)

        current = vzo_values[-1] if vzo_values else 0
        prev = vzo_values[-2] if len(vzo_values) >= 1 else 0

        if current > 40:
            signal = "量能充沛（多头强势）"
        elif current > 0:
            signal = "量能正常"
        elif current > -40:
            signal = "量能偏弱"
        else:
            signal = "量能枯竭（空头主导）"

        return {
            "name": "VZO 量能透视仪",
            "value": round(current, 2),
            "prev": round(prev, 2),
            "signal": signal,
            "description": f"VZO={current:.1f}，{signal}",
            "history": [round(v, 2) for v in vzo_values[-20:]],
        }

    # ============================================================
    # 4. CMF 资金扫描仪 (Chaikin Money Flow)
    # ============================================================
    def calc_cmf(self, code, period=20):
        """
        CMF 资金扫描仪
        原理：衡量资金流入/流出强度
        返回：-1 到 +1，>0.05 资金流入，<-0.05 资金流出
        """
        df = self._get_daily_data(code, days=period * 3)
        if df is None or len(df) < period:
            return None

        high = df["最高"].astype(float).tolist()
        low = df["最低"].astype(float).tolist()
        close = df["收盘"].astype(float).tolist()
        volume = df["成交量"].astype(float).tolist()

        # Money Flow Multiplier = [(C-L) - (H-C)] / (H-L)
        mfm = []
        for i in range(len(close)):
            hl = high[i] - low[i]
            if hl > 0:
                mfm.append(((close[i] - low[i]) - (high[i] - close[i])) / hl)
            else:
                mfm.append(0)

        # Money Flow Volume = MFM * Volume
        mfv = [m * v for m, v in zip(mfm, volume)]

        # CMF = sum(MFV, period) / sum(Volume, period)
        cmf_values = []
        for i in range(period - 1, len(close)):
            vol_sum = sum(volume[i - period + 1:i + 1])
            if vol_sum > 0:
                cmf = sum(mfv[i - period + 1:i + 1]) / vol_sum
                cmf_values.append(cmf)
            else:
                cmf_values.append(0)

        current = cmf_values[-1] if cmf_values else 0

        if current > 0.05:
            signal = "资金持续流入"
        elif current > 0:
            signal = "资金小幅流入"
        elif current > -0.05:
            signal = "资金小幅流出"
        else:
            signal = "资金持续流出"

        return {
            "name": "CMF 资金扫描仪",
            "value": round(current, 4),
            "signal": signal,
            "description": f"CMF={current:.4f}，{signal}",
            "history": [round(v, 4) for v in cmf_values[-20:]],
        }

    # ============================================================
    # 5. OBV 能量潮 (On-Balance Volume)
    # ============================================================
    def calc_obv(self, code):
        """
        OBV 能量潮
        原理：累积成交量方向，判断量价配合
        """
        df = self._get_daily_data(code, days=60)
        if df is None or len(df) < 10:
            return None

        close = df["收盘"].astype(float).tolist()
        volume = df["成交量"].astype(float).tolist()

        obv = [0]
        for i in range(1, len(close)):
            if close[i] > close[i - 1]:
                obv.append(obv[-1] + volume[i])
            elif close[i] < close[i - 1]:
                obv.append(obv[-1] - volume[i])
            else:
                obv.append(obv[-1])

        # OBV 趋势（5日斜率）
        recent = obv[-5:]
        slope = (recent[-1] - recent[0]) / len(recent) if len(recent) >= 2 else 0

        # 价格趋势
        price_slope = (close[-1] - close[-5]) / 5 if len(close) >= 5 else 0

        # 量价背离检测
        divergence = None
        if slope > 0 and price_slope < 0:
            divergence = "底背离（价跌量升，可能见底）"
        elif slope < 0 and price_slope > 0:
            divergence = "顶背离（价升量降，可能见顶）"

        signal = divergence if divergence else \
                 "量价齐升（健康上涨）" if slope > 0 and price_slope > 0 else \
                 "量价齐跌（弱势）" if slope < 0 and price_slope < 0 else \
                 "量价中性"

        return {
            "name": "OBV 能量潮",
            "value": round(obv[-1]),
            "slope": round(slope, 2),
            "price_slope": round(price_slope, 2),
            "divergence": divergence,
            "signal": signal,
            "description": f"OBV={obv[-1]:.0f}，{signal}",
            "history": [round(v) for v in obv[-20:]],
        }

    # ============================================================
    # 6. 布林带 (Bollinger Bands)
    # ============================================================
    def calc_bollinger(self, code, period=20, std_dev=2):
        """
        布林带
        返回：上轨、中轨、下轨、带宽、%B
        """
        df = self._get_daily_data(code, days=period * 3)
        if df is None or len(df) < period:
            return None

        close = df["收盘"].astype(float).tolist()

        # 中轨 = SMA(period)
        sma = []
        for i in range(period - 1, len(close)):
            sma.append(sum(close[i - period + 1:i + 1]) / period)

        # 标准差
        std = []
        for i in range(period - 1, len(close)):
            window = close[i - period + 1:i + 1]
            mean = sum(window) / period
            variance = sum((x - mean) ** 2 for x in window) / period
            std.append(math.sqrt(variance))

        # 上下轨
        upper = [m + std_dev * s for m, s in zip(sma, std)]
        lower = [m - std_dev * s for m, s in zip(sma, std)]

        # 带宽
        bandwidth = [(u - l) / m * 100 for u, l, m in zip(upper, lower, sma)]

        # %B = (Price - Lower) / (Upper - Lower)
        pct_b = []
        for i in range(len(sma)):
            if upper[i] != lower[i]:
                pct_b.append((close[period - 1 + i] - lower[i]) / (upper[i] - lower[i]))
            else:
                pct_b.append(0.5)

        current_close = close[-1]
        current_upper = upper[-1]
        current_middle = sma[-1]
        current_lower = lower[-1]
        current_bw = bandwidth[-1]
        current_pctb = pct_b[-1]

        if current_close > current_upper:
            signal = "突破上轨（超买/强势突破）"
        elif current_close < current_lower:
            signal = "跌破下轨（超卖/弱势破位）"
        elif current_pctb > 0.8:
            signal = "接近上轨（注意压力）"
        elif current_pctb < 0.2:
            signal = "接近下轨（注意支撑）"
        else:
            signal = "带内运行"

        # 带宽收窄检测
        if current_bw < min(bandwidth[-20:]) * 1.1:
            signal += " | 带宽极窄（变盘在即）"

        return {
            "name": "布林带",
            "upper": round(current_upper, 2),
            "middle": round(current_middle, 2),
            "lower": round(current_lower, 2),
            "bandwidth": round(current_bw, 2),
            "pct_b": round(current_pctb, 4),
            "close": round(current_close, 2),
            "signal": signal,
            "description": f"上轨{current_upper:.2f} | 中轨{current_middle:.2f} | 下轨{current_lower:.2f} | 带宽{current_bw:.1f}% | %B={current_pctb:.2f}",
        }

    # ============================================================
    # 7. ATR 平均真实波幅
    # ============================================================
    def calc_atr(self, code, period=14):
        """
        ATR 平均真实波幅
        返回：ATR 值、ATR%（相对价格）
        """
        df = self._get_daily_data(code, days=period * 3)
        if df is None or len(df) < period:
            return None

        high = df["最高"].astype(float).tolist()
        low = df["最低"].astype(float).tolist()
        close = df["收盘"].astype(float).tolist()

        # True Range
        tr_list = []
        for i in range(1, len(close)):
            tr = max(
                high[i] - low[i],
                abs(high[i] - close[i - 1]),
                abs(low[i] - close[i - 1]),
            )
            tr_list.append(tr)

        # ATR = EMA(TR, period)
        atr_values = self._ema(tr_list, period)

        current_atr = atr_values[-1] if atr_values else 0
        current_price = close[-1]
        atr_pct = (current_atr / current_price * 100) if current_price > 0 else 0

        # 波动率等级
        if atr_pct > 5:
            level = "极高波动"
        elif atr_pct > 3:
            level = "高波动"
        elif atr_pct > 1.5:
            level = "中等波动"
        else:
            level = "低波动"

        # 止损参考
        stop_loss_1x = round(current_price - current_atr, 2)
        stop_loss_2x = round(current_price - current_atr * 2, 2)

        return {
            "name": "ATR 平均真实波幅",
            "atr": round(current_atr, 2),
            "atr_pct": round(atr_pct, 2),
            "level": level,
            "stop_loss_1x": stop_loss_1x,
            "stop_loss_2x": stop_loss_2x,
            "signal": level,
            "description": f"ATR={current_atr:.2f}（{atr_pct:.1f}%），{level} | 1倍止损{stop_loss_1x} | 2倍止损{stop_loss_2x}",
        }

    # ============================================================
    # 8. 多指标组合信号
    # ============================================================
    def generate_combo_signal(self, code):
        """
        多指标综合分析，生成组合信号
        """
        results = {}

        # 获取所有指标
        results["stc"] = self.calc_stc(code)
        results["chop"] = self.calc_chop(code)
        results["vzo"] = self.calc_vzo(code)
        results["cmf"] = self.calc_cmf(code)
        results["obv"] = self.calc_obv(code)
        results["bollinger"] = self.calc_bollinger(code)
        results["atr"] = self.calc_atr(code)

        # 计算综合信号
        bullish = 0
        bearish = 0
        signals = []

        # STC
        if results["stc"]:
            if results["stc"]["value"] > 75:
                bullish += 2
                signals.append("STC 超买区（趋势加速）")
            elif results["stc"]["value"] < 25:
                bearish += 2
                signals.append("STC 超卖区（趋势减速）")

        # CHOP
        if results["chop"]:
            if results["chop"]["value"] < 38.2:
                signals.append("CHOP 趋势市（适合趋势跟踪）")
            elif results["chop"]["value"] > 61.8:
                signals.append("CHOP 震荡市（适合高抛低吸）")

        # VZO
        if results["vzo"]:
            if results["vzo"]["value"] > 40:
                bullish += 1
                signals.append("VZO 量能充沛")
            elif results["vzo"]["value"] < -40:
                bearish += 1
                signals.append("VZO 量能枯竭")

        # CMF
        if results["cmf"]:
            if results["cmf"]["value"] > 0.05:
                bullish += 2
                signals.append("CMF 资金持续流入")
            elif results["cmf"]["value"] < -0.05:
                bearish += 2
                signals.append("CMF 资金持续流出")

        # OBV
        if results["obv"]:
            if results["obv"]["divergence"]:
                if "底背离" in results["obv"]["divergence"]:
                    bullish += 2
                    signals.append("OBV 底背离")
                elif "顶背离" in results["obv"]["divergence"]:
                    bearish += 2
                    signals.append("OBV 顶背离")

        # 布林带
        if results["bollinger"]:
            if results["bollinger"]["close"] > results["bollinger"]["upper"]:
                bullish += 1
                signals.append("突破布林上轨")
            elif results["bollinger"]["close"] < results["bollinger"]["lower"]:
                bearish += 1
                signals.append("跌破布林下轨")
            if "带宽极窄" in results["bollinger"]["signal"]:
                signals.append("布林带收窄（变盘信号）")

        # 综合判定
        total = bullish + bearish
        if total == 0:
            verdict = "中性"
            confidence = 50
        elif bullish > bearish * 2:
            verdict = "强烈看多"
            confidence = min(95, 60 + bullish * 5)
        elif bullish > bearish:
            verdict = "偏多"
            confidence = min(80, 55 + bullish * 3)
        elif bearish > bullish * 2:
            verdict = "强烈看空"
            confidence = min(95, 60 + bearish * 5)
        elif bearish > bullish:
            verdict = "偏空"
            confidence = min(80, 55 + bearish * 3)
        else:
            verdict = "中性"
            confidence = 50

        return {
            "code": code,
            "verdict": verdict,
            "confidence": confidence,
            "bullish_score": bullish,
            "bearish_score": bearish,
            "key_signals": signals,
            "indicators": {k: v for k, v in results.items() if v is not None},
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

    # ============================================================
    # 9. 趋势质量评估
    # ============================================================
    def assess_trend_quality(self, code):
        """
        评估趋势的质量和可持续性
        """
        df = self._get_daily_data(code, days=60)
        if df is None or len(df) < 20:
            return None

        close = df["收盘"].astype(float).tolist()
        volume = df["成交量"].astype(float).tolist()

        # MACD 趋势
        macd_result = self._calc_macd(close)

        # 趋势斜率（20日线性回归）
        recent_20 = close[-20:]
        slope = self._linear_slope(recent_20)

        # 趋势一致性（上涨天数比例）
        up_days = sum(1 for i in range(-20, 0) if close[i] > close[i - 1])
        consistency = up_days / 20 * 100

        # 量价配合度
        vol_trend = self._linear_slope(volume[-20:])
        vol_price_corr = "配合" if (slope > 0 and vol_trend > 0) or (slope < 0 and vol_trend < 0) else "背离"

        # MACD 柱状图扩展速度
        if macd_result and len(macd_result["histogram"]) >= 5:
            hist = macd_result["histogram"][-5:]
            hist_accel = (hist[-1] - hist[0]) / 5
        else:
            hist_accel = 0

        # 趋势质量评分（0-100）
        score = 50
        if slope > 0:
            score += min(20, slope / 10)
        else:
            score += max(-20, slope / 10)
        score += (consistency - 50) * 0.3
        if vol_price_corr == "配合":
            score += 10
        if hist_accel > 0:
            score += 10
        score = max(0, min(100, score))

        if score >= 80:
            quality = "高质量上涨趋势"
        elif score >= 60:
            quality = "中等质量趋势"
        elif score >= 40:
            quality = "弱势趋势/整理"
        else:
            quality = "下跌趋势或无趋势"

        return {
            "code": code,
            "trend_quality_score": round(score),
            "quality_label": quality,
            "slope": round(slope, 2),
            "consistency": round(consistency, 1),
            "vol_price_correlation": vol_price_corr,
            "macd_histogram_acceleration": round(hist_accel, 2),
            "description": f"趋势质量{score:.0f}分，{quality}，上涨天数占比{consistency:.0f}%，量价{vol_price_corr}",
        }

    # ============================================================
    # 10. 筹码分布分析（简化版）
    # ============================================================
    def analyze_chip_distribution(self, code, days=60):
        """
        筹码分布分析（简化版）
        基于成交量加权价格分布估算主力成本
        """
        df = self._get_daily_data(code, days=days)
        if df is None or len(df) < 20:
            return None

        close = df["收盘"].astype(float).tolist()
        volume = df["成交量"].astype(float).tolist()
        high = df["最高"].astype(float).tolist()
        low = df["最低"].astype(float).tolist()

        # 成交量加权平均价（VWAP）
        total_vol = sum(volume)
        if total_vol == 0:
            return None
        vwap = sum(c * v for c, v in zip(close, volume)) / total_vol

        # 成本集中度
        # 计算价格标准差（相对于 VWAP）
        variance = sum(v * (c - vwap) ** 2 for c, v in zip(close, volume)) / total_vol
        cost_std = math.sqrt(variance)
        concentration = max(0, 100 - (cost_std / vwap * 100 * 5))  # 集中度百分比

        # 价格区间分布（5 档）
        price_min = min(low)
        price_max = max(high)
        price_range = price_max - price_min
        if price_range == 0:
            return None

        buckets = [0] * 5
        bucket_labels = []
        for i in range(5):
            lo = price_min + price_range * i / 5
            hi = price_min + price_range * (i + 1) / 5
            bucket_labels.append(f"{lo:.2f}-{hi:.2f}")

        for c, v in zip(close, volume):
            idx = min(4, int((c - price_min) / price_range * 5))
            buckets[idx] += v

        # 归一化
        total_bucket = sum(buckets)
        bucket_pcts = [round(b / total_bucket * 100, 1) for b in buckets] if total_bucket > 0 else [20] * 5

        # 主力成本估算（近 20 天 VWAP）
        recent_vol = volume[-20:]
        recent_close = close[-20:]
        recent_total = sum(recent_vol)
        main_cost = sum(c * v for c, v in zip(recent_close, recent_vol)) / recent_total if recent_total > 0 else close[-1]

        # 当前价格 vs 主力成本
        current = close[-1]
        cost_diff_pct = (current - main_cost) / main_cost * 100 if main_cost > 0 else 0

        if cost_diff_pct > 10:
            signal = "股价高于主力成本 10%+（获利盘较多，注意回调风险）"
        elif cost_diff_pct > 0:
            signal = "股价略高于主力成本（安全区间）"
        elif cost_diff_pct > -10:
            signal = "股价略低于主力成本（主力被套，可能护盘）"
        else:
            signal = "股价低于主力成本 10%+（深度被套，注意止损）"

        return {
            "code": code,
            "vwap": round(vwap, 2),
            "main_cost": round(main_cost, 2),
            "current_price": round(current, 2),
            "cost_diff_pct": round(cost_diff_pct, 2),
            "concentration": round(concentration, 1),
            "distribution": {
                "labels": bucket_labels,
                "pcts": bucket_pcts,
            },
            "signal": signal,
            "description": f"主力成本{main_cost:.2f}，集中度{concentration:.0f}%，当前{cost_diff_pct:+.1f}%，{signal}",
        }

    # ============================================================
    # 辅助函数
    # ============================================================
    def _ema(self, data, period):
        """指数移动平均"""
        if not data:
            return []
        multiplier = 2 / (period + 1)
        ema = [data[0]]
        for i in range(1, len(data)):
            ema.append(data[i] * multiplier + ema[-1] * (1 - multiplier))
        return ema

    def _stochastic(self, data, period):
        """随机指标（归一化到 0-100）"""
        result = []
        for i in range(len(data)):
            if i < period - 1:
                result.append(50)
                continue
            window = data[i - period + 1:i + 1]
            min_val = min(window)
            max_val = max(window)
            if max_val != min_val:
                result.append((data[i] - min_val) / (max_val - min_val) * 100)
            else:
                result.append(50)
        return result

    def _linear_slope(self, data):
        """线性回归斜率"""
        n = len(data)
        if n < 2:
            return 0
        x_mean = (n - 1) / 2
        y_mean = sum(data) / n
        numerator = sum((i - x_mean) * (y - y_mean) for i, y in enumerate(data))
        denominator = sum((i - x_mean) ** 2 for i in range(n))
        return numerator / denominator if denominator != 0 else 0

    def _calc_macd(self, close, fast=12, slow=26, signal=9):
        """计算 MACD"""
        ema_fast = self._ema(close, fast)
        ema_slow = self._ema(close, slow)
        macd_line = [f - s for f, s in zip(ema_fast, ema_slow)]
        signal_line = self._ema(macd_line, signal)
        histogram = [m - s for m, s in zip(macd_line, signal_line)]
        return {
            "macd": macd_line,
            "signal": signal_line,
            "histogram": histogram,
        }
