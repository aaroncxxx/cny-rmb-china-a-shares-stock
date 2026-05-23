#!/usr/bin/env python3
"""
A股分析 v3.0 — 通用工具函数
精简版：核心格式化 + 日志，缓存/HTTP 已迁移到 data_pipeline
"""

import sys
import os
import json
import logging
from datetime import datetime, timedelta

from config import VERSION

SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE_DIR = os.path.join(SCRIPT_DIR, ".cache")

# 结构化日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
    stream=sys.stderr,
)
logger = logging.getLogger("astock")


def log(msg):
    """兼容旧接口"""
    logger.info(msg)


def format_hot(num):
    """格式化热度数字"""
    try:
        num = int(num)
    except (ValueError, TypeError):
        return str(num)
    if num >= 10000:
        return f"{num / 10000:.1f}万"
    elif num >= 1000:
        return f"{num / 1000:.1f}千"
    return str(num)


def format_yi(num):
    """格式化金额（亿）"""
    try:
        num = float(num)
    except (ValueError, TypeError):
        return "N/A"
    if abs(num) >= 10000:
        return f"{num / 10000:.2f}万亿"
    return f"{num:.2f}亿"


def format_pct(num, with_sign=True):
    """格式化百分比"""
    try:
        num = float(num)
    except (ValueError, TypeError):
        return "N/A"
    if with_sign:
        return f"{num:+.2f}%"
    return f"{num:.2f}%"


def format_mv(num):
    """格式化市值"""
    try:
        num = float(num)
    except (ValueError, TypeError):
        return "N/A"
    if num >= 1e12:
        return f"{num / 1e12:.2f}万亿"
    elif num >= 1e8:
        return f"{num / 1e8:.2f}亿"
    elif num >= 1e4:
        return f"{num / 1e4:.2f}万"
    return f"{num:.0f}"


# ============================================================
# 快照缓存（保留用于历史对比）
# ============================================================
def save_snapshot(data):
    """保存当日数据快照"""
    os.makedirs(CACHE_DIR, exist_ok=True)
    today = datetime.now().strftime("%Y-%m-%d")
    snapshot = {
        "date": today,
        "market": data.get("market", []),
        "zt_dt": data.get("zt_dt", {}),
        "sectors": data.get("sectors", []),
        "northbound": data.get("northbound", {}),
        "hotsearch": data.get("stock_hot", []),
        "stats": data.get("stats", {}),
        "fear_greed": data.get("fear_greed", {}),
    }
    path = os.path.join(CACHE_DIR, f"{today}.json")
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(snapshot, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.warning(f"Failed to save snapshot: {e}")


def load_recent_snapshots(days=5):
    """加载最近 N 天的快照"""
    snapshots = []
    today = datetime.now()
    for i in range(days):
        date_str = (today - timedelta(days=i)).strftime("%Y-%m-%d")
        path = os.path.join(CACHE_DIR, f"{date_str}.json")
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    snapshots.append(json.load(f))
            except Exception:
                pass
    return sorted(snapshots, key=lambda x: x["date"])


def get_data_dir():
    """获取数据目录"""
    data_dir = os.path.join(SCRIPT_DIR, "data")
    os.makedirs(data_dir, exist_ok=True)
    return data_dir
