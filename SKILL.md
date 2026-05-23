---
name: cny-rmb-china-a-shares-stock
description: V3.1 A股多平台热搜分析 — AI舆情深度解读 + 高级技术指标(10种) + 自选股增强 + 实时监控 + Web Dashboard + 缓存加速 + 多平台热搜 + 资金深度分析
metadata:
  openclaw:
    version: 3.1.0
    author: aaroncxxx
    tags: [stock, a-shares, china, finance, hotsearch, dashboard, realtime, ai-sentiment, technical-analysis]
---

# A股热搜分析 v3.1

> AI舆情深度解读 + 高级技术指标(10种) + 自选股增强 + 实时监控 + Web Dashboard + 缓存加速 + 多平台热搜 + 资金深度分析 + 情绪指标

## When to Use

| 场景 | 使用此 Skill？ |
|------|---------------|
| 用户说"A股分析" / "股市热搜" / "今天行情" | ✅ Yes |
| 用户问"北向资金" / "主力资金" / "龙虎榜" | ✅ Yes |
| 用户问"恐慌贪婪指数" / "市场情绪" | ✅ Yes |
| 用户想看技术指标 / MACD / 布林带 / 筹码 | ✅ Yes |
| 用户问"某事件对A股影响" / 舆情分析 | ✅ Yes |
| 用户想对比多只股票 / 评估持仓风险 | ✅ Yes |
| 用户想看 Web 实时行情大屏 | ✅ Yes |
| 盘后复盘 / 盘中监控 | ✅ Yes |
| 用户问美股/港股 | ❌ No |

## Usage

### 基础分析

```bash
# 完整分析
python3 "{baseDir}/scripts/cli.py"

# 精简模式
python3 "{baseDir}/scripts/cli.py" --brief

# Markdown 输出
python3 "{baseDir}/scripts/cli.py" --md

# 个股查询
python3 "{baseDir}/scripts/cli.py" --stock 688256

# 个股画像
python3 "{baseDir}/scripts/cli.py" --profile 688256

# 自选股模式
python3 "{baseDir}/scripts/cli.py" --watchlist "寒武纪,中芯国际"
```

### AI 舆情分析（v3.1）

```bash
# 舆情全景（水军过滤+事件解读+板块影响）
python3 "{baseDir}/scripts/cli.py" --ai-sentiment

# 热搜热度预测
python3 "{baseDir}/scripts/cli.py" --ai-predict 寒武纪

# 视频字幕分析
python3 "{baseDir}/scripts/cli.py" --ai-video "字幕文本"
```

### 高级技术指标（v3.1）

```bash
# 全套分析
python3 "{baseDir}/scripts/cli.py" --technical 688256

# 多指标组合信号
python3 "{baseDir}/scripts/cli.py" --combo-signal 688256

# 单个指标
python3 "{baseDir}/scripts/cli.py" --stc 688256
python3 "{baseDir}/scripts/cli.py" --bollinger 688256
python3 "{baseDir}/scripts/cli.py" --chips 688256
```

### 自选股增强（v3.1）

```bash
python3 "{baseDir}/scripts/cli.py" --compare 688256,300750,600519
python3 "{baseDir}/scripts/cli.py" --risk 688256,300750
python3 "{baseDir}/scripts/cli.py" --group-returns
python3 "{baseDir}/scripts/cli.py" --advanced-alerts
```

### 实时监控 & Web Dashboard（v3.0）

```bash
python3 "{baseDir}/scripts/cli.py" --watch 30
python3 "{baseDir}/scripts/cli.py" --web
python3 "{baseDir}/scripts/cli.py" --status
```

### 向后兼容

```bash
python3 "{baseDir}/scripts/analyzer.py" --brief
```

## 依赖

```bash
pip3 install akshare        # 必需
pip3 install flask           # Web Dashboard 可选
```

## 架构

```
scripts/
├── cli.py                      # CLI 入口
├── engine.py                   # 数据编排引擎
├── config.py                   # 全局配置
├── data_pipeline.py            # 缓存 + 速率限制
├── holiday.py                  # 交易日历
├── renderers/                  # 文本/Markdown 渲染
├── web/                        # Flask Dashboard + API
├── analysis/
│   ├── ai_sentiment.py         # AI舆情（事件解读/热度预测/水军识别）
│   ├── advanced_technical.py   # 高级技术指标（STC/CHOP/VZO/CMF/OBV/BB/ATR）
│   ├── watchlist_pro.py        # 自选股增强（收益/风险/预警/对比）
│   ├── hotsearch.py            # 热搜深度分析
│   ├── capital.py              # 资金分析
│   ├── sentiment.py            # 市场情绪
│   ├── watchlist.py            # 自选股管理
│   ├── sector.py               # 板块分析
│   └── stock_profile.py        # 个股画像
├── sources/                    # 5个数据源
├── output/                     # HTML报告 + 自动化
└── utils/                      # 工具
```

## API 端点（Web Dashboard）

| 端点 | 说明 |
|------|------|
| `GET /` | Dashboard 主页 |
| `GET /api/data` | 全量数据 |
| `GET /api/stock/<code>` | 个股查询 |
| `GET /api/hotsearch` | 热搜数据 |
| `GET /api/capital` | 资金流向 |
| `GET /api/market` | 大盘数据 |
| `GET /api/sentiment` | 情绪指标 |
| `GET /api/status` | 系统状态 |
| `GET /api/watchlist` | 自选股列表 |
| `POST /api/watchlist` | 添加自选股 |
| `GET /api/history` | 历史快照 |

## 版本历史

| 版本 | 日期 | 说明 |
|------|------|------|
| v3.1.0 | 2026-05-23 | AI舆情深度分析 + 高级技术指标(10种) + 自选股增强 |
| v3.0.0 | 2026-05-23 | 实时监控 + Web Dashboard + 缓存加速 + 交易日历 + 架构重构 |
| v2.5.0 | 2026-05-19 | 多平台热搜 + 资金深度 + 个股画像 + HTML报告 + 自动化 |
| v2.0.0 | 2026-05-12 | --stock + --watchlist + --md + 市场情绪 |
| v1.0.0 | 2026-05-01 | 首发 |
