---
name: cny-rmb-china-a-shares-stock
description: V3.1 A股多平台热搜分析 — AI舆情深度解读 + 高级技术指标 + 自选股增强 + 实时监控 + Web Dashboard + 缓存加速
metadata:
  openclaw:
    version: 3.0.0
    author: aaroncxxx
    tags: [stock, a-shares, china, finance, hotsearch, dashboard, realtime]
---

# A股热搜分析 v3.1

> AI舆情深度解读 + 高级技术指标 + 自选股增强 + 多平台热搜 + 北向资金增强 + 主力/游资/散户拆分 + 龙虎榜 + 恐慌贪婪指数 + 自选股管理 + 个股画像 + HTML报告 + **Web Dashboard** + **实时监控** + **缓存加速**

## ✨ v3.1 新功能

### 🤖 AI 舆情深度分析
- 🆕 **大模型事件解读** — 自动分析事件对板块和个股的影响程度、持续时间、潜在风险
- 🆕 **热搜热度预测** — 基于 EWMA + 趋势外推预测热度走势和扩散路径
- 🆕 **水军识别与脱水** — 过滤异常账号和刷量数据，提高舆情准确性
- 🆕 **多模态舆情** — 支持抖音视频字幕提取和情绪分析
- 🆕 **影响链分析** — 事件→板块→个股 影响链自动映射
- 🆕 **板块影响汇总** — 受益/受损板块自动排名

### 📐 高级技术指标体系
- 🆕 **STC 趋势加速器** — MACD+随机指标组合，识别趋势加速/减速
- 🆕 **CHOP 震荡探测器** — 测量市场是趋势还是震荡
- 🆕 **VZO 量能透视仪** — 基于成交量的方向性分析
- 🆕 **CMF 资金扫描仪** — 衡量资金流入/流出强度
- 🆕 **OBV 能量潮** — 累积成交量方向，量价配合分析
- 🆕 **布林带** — 上中下轨 + 带宽 + %B + 收窄检测
- 🆕 **ATR 平均真实波幅** — 波动率等级 + 止损参考
- 🆕 **多指标组合信号** — 综合多空评分 + 置信度
- 🆕 **趋势质量评估** — 斜率/一致性/量价配合/MACD加速度
- 🆕 **筹码分布分析** — 主力成本/集中度/获利盘比例

### 📊 自选股功能增强
- 🆕 **分组收益计算** — 总收益/年化收益/最大回撤/夏普比率
- 🆕 **持仓风险评估** — 行业集中度HHI/相关性/风险敞口/风险评分
- 🆕 **智能预警升级** — 价格突破/量能异常/换手率异常/涨跌停临近
- 🆕 **多股对比分析** — 收益/波动率/回撤/量能横向对比排名

## When to Use

| 场景 | 使用此 Skill？ |
|------|---------------|
| 用户说"A股分析" / "股市热搜" / "今天行情" | ✅ Yes |
| 用户问"北向资金" / "主力资金" / "龙虎榜" | ✅ Yes |
| 用户问"恐慌贪婪指数" / "市场情绪" | ✅ Yes |
| 用户想看 Web 实时行情大屏 | ✅ Yes |
| 盘后复盘 / 盘中监控 | ✅ Yes |
| 用户问美股/港股 | ❌ No |

## Usage

### CLI 模式

```bash
# 完整分析
python3 "{baseDir}/scripts/cli.py"

# 精简模式
python3 "{baseDir}/scripts/cli.py" --brief

# 趋势 + Markdown
python3 "{baseDir}/scripts/cli.py" --trend --md

# JSON 输出
python3 "{baseDir}/scripts/cli.py" --json

# 个股查询
python3 "{baseDir}/scripts/cli.py" --stock 688256

# 个股画像
python3 "{baseDir}/scripts/cli.py" --profile 688256

# 自选股模式
python3 "{baseDir}/scripts/cli.py" --watchlist "寒武纪,中芯国际"

# 指定热搜平台
python3 "{baseDir}/scripts/cli.py" --platforms weibo,xueqiu

# HTML 交互式报告
python3 "{baseDir}/scripts/cli.py" --html
```

### 🆕 实时监控

```bash
# 每 30 秒自动刷新
python3 "{baseDir}/scripts/cli.py" --watch 30

# 每 60 秒精简模式
python3 "{baseDir}/scripts/cli.py" --watch 60 --brief
```

### 🆕 Web Dashboard

```bash
# 启动 Web 大屏（默认端口 8502）
python3 "{baseDir}/scripts/cli.py" --web

# 自定义端口
python3 "{baseDir}/scripts/cli.py" --web --web-port 9000
```

浏览器访问 `http://localhost:8502` 查看实时行情大屏。

### 🆕 系统状态

```bash
python3 "{baseDir}/scripts/cli.py" --status
```

### 向后兼容

```bash
# 旧入口仍然可用
python3 "{baseDir}/scripts/analyzer.py" --brief
```

## 依赖

- Python 3.8+
- akshare (必需)
- flask (Web Dashboard 可选)

```bash
pip3 install akshare flask
```

## 架构

```
scripts/
├── cli.py               # CLI 入口（v3.0 新）
├── analyzer.py          # 向后兼容入口
├── engine.py            # 数据编排引擎（v3.0 新）
├── config.py            # 全局配置（v3.0 新）
├── data_pipeline.py     # 缓存 + 速率限制（v3.0 新）
├── holiday.py           # 交易日历（v3.0 新）
├── renderers/           # 渲染器（v3.0 新）
│   ├── text.py          # 文本渲染
│   └── markdown.py      # Markdown 渲染
├── web/                 # Web Dashboard（v3.0 新）
│   ├── app.py           # Flask API + 路由
│   └── templates/
│       └── dashboard.html
├── sources/             # 数据源
├── analysis/            # 分析模块
├── output/              # 输出（HTML报告/自动化）
└── utils/               # 工具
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

| 版本 | 说明 |
|------|------|
| v3.0.0 | 实时监控 + Web Dashboard + 缓存加速 + 交易日历 + 架构重构 |
| v2.5.0 | 多平台热搜 + 资金深度 + 个股画像 + HTML报告 + 自动化 |
| v2.0.0 | --stock + --watchlist + --md + 市场情绪 |
| v1.0.0 | 首发 |
