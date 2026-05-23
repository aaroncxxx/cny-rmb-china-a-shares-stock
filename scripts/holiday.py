#!/usr/bin/env python3
"""
A股分析 v3.0 — 交易日历
内置 2024-2027 年 A 股休市日，精确判断交易日
"""

from datetime import date, datetime, timedelta

# A股休市日（不含周末，仅法定节假日调休）
# 数据来源：中国证监会公告
HOLIDAYS = {
    # 2024 年
    2024: [
        (1, 1),    # 元旦
        (2, 9), (2, 10), (2, 11), (2, 12), (2, 13), (2, 14), (2, 15), (2, 16), (2, 17),  # 春节
        (4, 4), (4, 5), (4, 6),    # 清明
        (5, 1), (5, 2), (5, 3), (5, 4), (5, 5),  # 五一
        (6, 8), (6, 9), (6, 10),   # 端午
        (9, 15), (9, 16), (9, 17), # 中秋
        (10, 1), (10, 2), (10, 3), (10, 4), (10, 5), (10, 6), (10, 7),  # 国庆
    ],
    # 2025 年
    2025: [
        (1, 1),    # 元旦
        (1, 28), (1, 29), (1, 30), (1, 31), (2, 1), (2, 2), (2, 3), (2, 4),  # 春节
        (4, 4), (4, 5), (4, 6),    # 清明
        (5, 1), (5, 2), (5, 3), (5, 4), (5, 5),  # 五一
        (5, 31), (6, 1), (6, 2),   # 端午
        (10, 1), (10, 2), (10, 3), (10, 4), (10, 5), (10, 6), (10, 7),  # 国庆
    ],
    # 2026 年
    2026: [
        (1, 1), (1, 2), (1, 3),    # 元旦
        (2, 17), (2, 18), (2, 19), (2, 20), (2, 21), (2, 22), (2, 23),  # 春节
        (4, 5), (4, 6), (4, 7),    # 清明
        (5, 1), (5, 2), (5, 3), (5, 4), (5, 5),  # 五一
        (6, 19), (6, 20), (6, 21), # 端午
        (9, 25), (9, 26), (9, 27), # 中秋
        (10, 1), (10, 2), (10, 3), (10, 4), (10, 5), (10, 6), (10, 7),  # 国庆
    ],
    # 2027 年
    2027: [
        (1, 1), (1, 2), (1, 3),    # 元旦
        (2, 6), (2, 7), (2, 8), (2, 9), (2, 10), (2, 11), (2, 12),  # 春节
        (4, 5), (4, 6), (4, 7),    # 清明
        (5, 1), (5, 2), (5, 3),    # 五一
        (6, 9), (6, 10), (6, 11),  # 端午
        (9, 15), (9, 16), (9, 17), # 中秋
        (10, 1), (10, 2), (10, 3), (10, 4), (10, 5), (10, 6), (10, 7),  # 国庆
    ],
}


def _build_holiday_set():
    """构建假日集合（快速查找）"""
    holidays = set()
    for year, days in HOLIDAYS.items():
        for month, day in days:
            holidays.add(date(year, month, day))
    return holidays


_HOLIDAY_SET = _build_holiday_set()


def is_trading_day(d=None):
    """
    判断指定日期是否为交易日
    d: date 对象，默认今天
    """
    if d is None:
        d = date.today()
    elif isinstance(d, datetime):
        d = d.date()

    # 周末不交易
    if d.weekday() >= 5:
        return False

    # 法定假日不交易
    if d in _HOLIDAY_SET:
        return False

    return True


def get_last_trading_day(d=None):
    """获取最近的交易日（含当天）"""
    if d is None:
        d = date.today()
    elif isinstance(d, datetime):
        d = d.date()

    for i in range(30):
        check = d - timedelta(days=i)
        if is_trading_day(check):
            return check

    return d  # fallback


def get_next_trading_day(d=None):
    """获取下一个交易日"""
    if d is None:
        d = date.today()
    elif isinstance(d, datetime):
        d = d.date()

    for i in range(1, 30):
        check = d + timedelta(days=i)
        if is_trading_day(check):
            return check

    return d + timedelta(days=1)


def get_trading_days(start, end):
    """获取区间内所有交易日"""
    if isinstance(start, datetime):
        start = start.date()
    if isinstance(end, datetime):
        end = end.date()

    days = []
    current = start
    while current <= end:
        if is_trading_day(current):
            days.append(current)
        current += timedelta(days=1)
    return days


def market_is_open():
    """
    判断当前是否在交易时间内
    交易时间：工作日 9:30-11:30, 13:00-15:00
    """
    now = datetime.now()
    if not is_trading_day(now.date()):
        return False

    t = now.time()
    from datetime import time as dt_time
    morning_open = dt_time(9, 30)
    morning_close = dt_time(11, 30)
    afternoon_open = dt_time(13, 0)
    afternoon_close = dt_time(15, 0)

    return (morning_open <= t <= morning_close) or (afternoon_open <= t <= afternoon_close)


def get_market_phase():
    """
    获取当前市场阶段
    返回: "pre_market" | "morning" | "lunch_break" | "afternoon" | "post_market" | "closed"
    """
    now = datetime.now()
    if not is_trading_day(now.date()):
        return "closed"

    t = now.time()
    from datetime import time as dt_time

    if t < dt_time(9, 30):
        return "pre_market"
    elif t <= dt_time(11, 30):
        return "morning"
    elif t < dt_time(13, 0):
        return "lunch_break"
    elif t <= dt_time(15, 0):
        return "afternoon"
    else:
        return "post_market"


def format_trading_status():
    """返回可读的交易状态字符串"""
    phase = get_market_phase()
    phase_map = {
        "pre_market": "⏳ 盘前",
        "morning": "🟢 上午盘",
        "lunch_break": "⏸️ 午间休市",
        "afternoon": "🟢 下午盘",
        "post_market": "🔔 已收盘",
        "closed": "🏖️ 非交易日",
    }
    return phase_map.get(phase, "❓ 未知")
