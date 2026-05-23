# 📊 A股多平台热搜分析 v3.1

> AI舆情深度解读 + 高级技术指标(10种) + 自选股增强 + 实时监控 + Web Dashboard + 缓存加速 + 多平台热搜 + 资金深度分析

> **关于作者** — 米粉，A股老韭菜，美股老韭菜，期货老韭菜，币圈老韭菜，被割多了，现在只看不玩，用MIMO做个Skill大家娱乐围观A股行情，好用记得回来点星星。⭐
>
> Mi Fan 🍚 | Rekt veteran: A-shares, US stocks, futures, crypto 📉 | Now just watching 👀 | Built with MIMO for fun | Star if you like it ⭐

---

## ✨ 核心特性

### 🤖 AI 舆情深度分析（v3.1 新增）
- 大模型事件解读 — 集成 DeepSeek 金融版，自动分析事件本质与市场影响路径
- 事件→板块→个股影响链 — 7种事件类型自动映射（AI芯片/新能源/政策/制裁/降息/地缘/业绩）
- 热搜热度预测 — EWMA 指数加权移动平均 + 趋势外推 + 扩散路径分析（上升期/高峰期/衰退期）
- 水军识别与脱水 — 5种检测维度过滤刷量数据（关键词模式/热度异常/多平台一致性/长度/广告词）
- 多模态舆情 — 抖音财经视频字幕提取 + 情绪分析 + 股票/板块实体识别
- 板块影响汇总 — 受益/受损板块自动排名 + 整体市场情绪评分

### 📐 高级技术指标体系（v3.1 新增）
- **STC 趋势加速器** — MACD + 随机指标组合，0-100，>75 超买 / <25 超卖
- **CHOP 震荡探测器** — 趋势 vs 震荡判断，>61.8 震荡市 / <38.2 趋势市
- **VZO 量能透视仪** — 方向性成交量分析，>40 充沛 / <-40 枯竭
- **CMF 资金扫描仪** — Chaikin Money Flow，>0.05 流入 / <-0.05 流出
- **OBV 能量潮** — 累积成交量方向 + 顶底背离检测
- **布林带** — 上中下轨 + 带宽 + %B + 收窄变盘信号
- **ATR 平均真实波幅** — 波动率等级 + 1倍/2倍止损参考价
- **多指标组合信号** — 10指标综合多空评分 + 置信度
- **趋势质量评估** — 斜率/一致性/量价配合/MACD加速度 0-100分
- **筹码分布分析** — VWAP/主力成本/集中度/获利盘比例

### 📊 自选股功能增强（v3.1 新增）
- 分组收益计算 — 总收益/年化收益/最大回撤/夏普比率
- 持仓风险评估 — 行业集中度HHI/风险评分/风险摘要
- 智能预警升级 — 价格突破/放量异常/缩量异常/涨跌停临近
- 多股对比分析 — 收益/波动率/回撤/量能横向对比排名

### 🔄 实时监控 & Web Dashboard（v3.0 新增）
- `--watch N` 终端实时监控，每 N 秒自动刷新
- `--web` 启动 Flask Web 大屏（暗色主题 + Chart.js 图表）
- 会话级 LRU 缓存 + HTTP 连接复用 + AKShare 速率限制
- 内置 2024-2027 年 A 股交易日历

### 🔍 多平台热搜
- 微博 / 东方财富股吧 / 雪球 / 抖音 / 知乎 — 5大平台并行抓取
- A股关键词智能筛选（精确 + 模糊 + 黑名单）
- 热搜情绪分析（🟢正面 / 🔴负面 / ⚪中性）
- 热搜关联事件提取
- 多平台热度合并排序，跨平台标注 📡

### 💰 资金深度分析
- 北向资金：总净流入 + 十大成交股 + 行业流向 + 持仓变动 Top10
- 主力拆分：主力 / 游资 / 散户资金流向
- 成交拆分：超大单 / 大单 / 中单 / 小单占比
- 龙虎榜：涨停板自动标注上榜股票

### 📈 市场情绪
- 恐慌贪婪指数（多维度综合，0-100）
- 两融余额变化
- 涨跌停家数历史分位
- 涨跌家数统计 + 涨跌比

### 📊 板块分析
- 板块强度评分（涨幅+资金+热度，满分100）
- 多周期轮动（7/14/30天）
- 板块内部分化（龙头/跟风/掉队）
- 概念细分赛道（9大概念 50+ 细分）
- 行业基本面（PE/PB）

### 🏷️ 个股画像
- 多维画像：基本面 + 技术面 + 资金面 + 消息面
- 技术指标：MACD / KDJ / RSI / MA5/10/20/60
- 异常检测：成交量/换手率/振幅/连涨连跌

### 📋 自选股管理
- 批量导入导出（TXT/CSV）
- 分组管理（短线/中线/行业）
- 实时预警（涨跌幅/换手率/热搜/资金异动）
- 每日简报自动生成

### 📤 输出与自动化
- 交互式 HTML 报告（Chart.js，深色主题）
- Markdown / JSON / 纯文本输出
- Webhook 推送（钉钉/企微/飞书）
- 定时任务管理 + 本地归档

---

## 🚀 快速使用

### 基础分析

```bash
# 完整分析
python3 scripts/cli.py

# 精简模式
python3 scripts/cli.py --brief

# 趋势 + Markdown
python3 scripts/cli.py --trend --md

# JSON 输出
python3 scripts/cli.py --json

# HTML 交互报告
python3 scripts/cli.py --html
```

### 个股 & 自选股

```bash
# 个股查询 + 资金流向
python3 scripts/cli.py --stock 688256

# 个股多维画像
python3 scripts/cli.py --profile 688256

# 自选股模式
python3 scripts/cli.py --watchlist "寒武纪,中芯国际,贵州茅台"

# 从文件导入
python3 scripts/cli.py --watchlist-file my_stocks.txt
```

### 🤖 AI 舆情分析（v3.1）

```bash
# 舆情全景分析（水军过滤+事件解读+板块影响）
python3 scripts/cli.py --ai-sentiment

# 热搜热度预测
python3 scripts/cli.py --ai-predict 寒武纪

# 视频字幕舆情分析
python3 scripts/cli.py --ai-video "寒武纪今天涨停了，AI芯片板块全线爆发"
```

### 📐 高级技术指标（v3.1）

```bash
# 全套分析（10个指标一次出完）
python3 scripts/cli.py --technical 688256

# 多指标组合信号
python3 scripts/cli.py --combo-signal 688256

# 单个指标
python3 scripts/cli.py --stc 688256          # STC 趋势加速器
python3 scripts/cli.py --chop 688256         # CHOP 震荡探测器
python3 scripts/cli.py --vzo 688256          # VZO 量能透视仪
python3 scripts/cli.py --cmf 688256          # CMF 资金扫描仪
python3 scripts/cli.py --obv 688256          # OBV 能量潮
python3 scripts/cli.py --bollinger 688256    # 布林带
python3 scripts/cli.py --atr 688256          # ATR 波幅
python3 scripts/cli.py --trend-quality 688256 # 趋势质量
python3 scripts/cli.py --chips 688256        # 筹码分布
```

### 📊 自选股增强（v3.1）

```bash
# 多股对比
python3 scripts/cli.py --compare 688256,300750,600519

# 持仓风险评估
python3 scripts/cli.py --risk 688256,300750,600519

# 分组收益计算
python3 scripts/cli.py --group-returns

# 智能预警检查
python3 scripts/cli.py --advanced-alerts
```

### 🔄 实时监控 & Web（v3.0）

```bash
# 实时监控（每30秒刷新）
python3 scripts/cli.py --watch 30

# Web Dashboard
python3 scripts/cli.py --web

# 系统状态
python3 scripts/cli.py --status
```

### 板块分析

```bash
python3 scripts/cli.py --sector-detail "半导体"
python3 scripts/cli.py --subdivisions AI
python3 scripts/cli.py --platforms weibo,xueqiu
```

---

## 📋 全部参数

### 输出格式
| 参数 | 说明 |
|------|------|
| `--json` | JSON 格式输出 |
| `--brief` | 精简模式 |
| `--trend` | 趋势模式（含大盘5日走势） |
| `--md` | Markdown 格式输出 |
| `--html` | 交互式 HTML 报告 |

### 数据控制
| 参数 | 说明 |
|------|------|
| `--no-weibo` | 跳过热搜数据 |
| `--no-market` | 跳过行情数据 |
| `--platforms <平台>` | 指定热搜平台 |
| `--proxy <地址>` | 代理地址 |

### 个股 & 自选股
| 参数 | 说明 |
|------|------|
| `--stock <代码>` | 查询单只股票 |
| `--profile <代码>` | 个股多维画像 |
| `--watchlist <股票>` | 自选股过滤（逗号分隔） |
| `--watchlist-file <路径>` | 从文件导入自选股 |
| `--export-watchlist <路径>` | 导出自选股 |

### AI 舆情（v3.1）
| 参数 | 说明 |
|------|------|
| `--ai-sentiment` | AI 舆情全景分析 |
| `--ai-predict <关键词>` | 热搜热度预测 |
| `--ai-video <文本>` | 视频字幕舆情分析 |

### 高级技术指标（v3.1）
| 参数 | 说明 |
|------|------|
| `--technical <代码>` | 全套技术指标分析 |
| `--stc <代码>` | STC 趋势加速器 |
| `--chop <代码>` | CHOP 震荡探测器 |
| `--vzo <代码>` | VZO 量能透视仪 |
| `--cmf <代码>` | CMF 资金扫描仪 |
| `--obv <代码>` | OBV 能量潮 |
| `--bollinger <代码>` | 布林带 |
| `--atr <代码>` | ATR 平均真实波幅 |
| `--trend-quality <代码>` | 趋势质量评估 |
| `--chips <代码>` | 筹码分布分析 |
| `--combo-signal <代码>` | 多指标组合信号 |

### 自选股增强（v3.1）
| 参数 | 说明 |
|------|------|
| `--compare <代码>` | 多股对比（逗号分隔） |
| `--risk <代码>` | 持仓风险评估（逗号分隔） |
| `--group-returns` | 自选股分组收益计算 |
| `--advanced-alerts` | 智能预警检查 |

### 板块分析
| 参数 | 说明 |
|------|------|
| `--sector-detail <板块>` | 板块内部分析 |
| `--subdivisions <概念>` | 概念细分查询 |

### 实时 & Web（v3.0）
| 参数 | 说明 |
|------|------|
| `--web` | 启动 Web Dashboard |
| `--web-port <端口>` | Web 端口（默认 8502） |
| `--watch <秒>` | 实时监控模式 |
| `--status` | 系统状态 |

### 自动化
| 参数 | 说明 |
|------|------|
| `--archive` | 归档本次报告 |
| `--push` | 推送到 Webhook |
| `--schedule <配置>` | 添加定时任务 |
| `--webhook <配置>` | 添加 Webhook |
| `--list-schedules` | 列出定时任务 |
| `--list-archives` | 列出归档文件 |

---

## 📦 依赖

```bash
pip3 install akshare        # 行情数据（必需）
pip3 install flask           # Web Dashboard（可选）
```

## 📁 文件结构

```
scripts/
├── cli.py                      # CLI 入口（v3.0）
├── analyzer.py                 # 向后兼容入口
├── engine.py                   # 数据编排引擎（v3.0）
├── config.py                   # 全局配置（v3.0）
├── data_pipeline.py            # 缓存 + 速率限制（v3.0）
├── holiday.py                  # 交易日历（v3.0）
├── renderers/                  # 渲染器（v3.0）
│   ├── text.py                 # 文本渲染
│   └── markdown.py             # Markdown 渲染
├── web/                        # Web Dashboard（v3.0）
│   ├── app.py                  # Flask API
│   └── templates/dashboard.html
├── sources/                    # 数据源（5个平台）
│   ├── weibo.py / eastmoney_guba.py / xueqiu.py / douyin.py / zhihu.py
│   └── multi_platform.py       # 聚合 + 筛选
├── analysis/                   # 分析模块
│   ├── ai_sentiment.py         # AI舆情分析（v3.1 新增）
│   ├── advanced_technical.py   # 高级技术指标（v3.1 新增）
│   ├── watchlist_pro.py        # 自选股增强（v3.1 新增）
│   ├── hotsearch.py            # 热搜深度分析
│   ├── capital.py              # 资金分析
│   ├── sentiment.py            # 市场情绪
│   ├── watchlist.py            # 自选股管理
│   ├── sector.py               # 板块分析
│   └── stock_profile.py        # 个股画像
├── output/                     # 输出模块
│   ├── html_report.py          # HTML 报告
│   └── automation.py           # 自动化
└── utils/                      # 工具
    ├── common.py               # 通用函数
    └── akshare_adapter.py      # AKShare 适配层
```

## 📚 数据源

| 源 | 说明 | API Key |
|----|------|---------|
| 微博热搜 | 公开 API | ❌ |
| 东方财富股吧 | 公开 API | ❌ |
| 雪球 | 公开 API | ❌ |
| 抖音热搜 | 公开 API | ❌ |
| 知乎热榜 | 公开 API | ❌ |
| AKShare | A股行情 + 资金 | ❌ |
| DeepSeek API | AI 事件解读 | 可选 |

## 📝 版本历史

| 版本 | 日期 | 说明 |
|------|------|------|
| v3.1.0 | 2026-05-23 | AI舆情深度分析 + 高级技术指标(10种) + 自选股增强 |
| v3.0.0 | 2026-05-23 | 实时监控 + Web Dashboard + 缓存加速 + 交易日历 + 架构重构 |
| v2.5.0 | 2026-05-19 | 多平台热搜 + 资金深度 + 个股画像 + HTML报告 + 自动化 |
| v2.0.0 | 2026-05-12 | --stock + --watchlist + --md + 市场情绪 |
| v1.1.0 | 2026-05-01 | 北向资金 + 5日趋势 + 关键词增强 |
| v1.0.0 | 2026-05-01 | 首发 |
