#!/usr/bin/env python3
"""
A股热搜分析 v3.0 — 主入口（向后兼容）
实际逻辑已拆分到 cli.py / engine.py / renderers/

保留此文件以兼容旧调用方式：
  python3 scripts/analyzer.py --brief
新推荐入口：
  python3 scripts/cli.py --brief
  python3 scripts/cli.py --web       # Web Dashboard
  python3 scripts/cli.py --watch 30  # 实时监控
"""

import sys
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

if __name__ == "__main__":
    from cli import main
    main()
