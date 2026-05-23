# CHANGELOG

## v3.1.0 (2026-05-23)

### AI舆情深度分析 + 高级技术指标 + 自选股增强

#### 1. AI 舆情深度分析（最高优先级）
- 🆕 `analysis/ai_sentiment.py` — AI舆情分析模块（750+ 行）
- 🆕 大模型事件解读（DeepSeek/Qwen 金融版集成）
- 🆕 事件→板块→个股影响链自动映射（7种事件类型）
- 🆕 热搜热度预测（EWMA + 趋势外推 + 扩散路径分析）
- 🆕 水军识别与数据脱水（5种检测维度：关键词模式/热度异常/多平台一致性/长度异常/广告词）
- 🆕 多模态舆情分析（视频字幕情绪分析 + 股票/板块提取）
- 🆕 综合舆情报告（脱水→事件分析→板块影响→整体情绪）
- 🆕 增强情绪词典（强度修饰词乘数效应）
- 🆕 `--ai-sentiment` 舆情全景分析
- 🆕 `--ai-predict KEYWORD` 热搜热度预测
- 🆕 `--ai-video TEXT` 视频字幕分析

#### 2. 高级技术指标体系（高优先级）
- 🆕 `analysis/advanced_technical.py` — 高级技术指标模块（700+ 行）
- 🆕 STC 趋势加速器（MACD + 随机指标组合）
- 🆕 CHOP 震荡探测器（趋势 vs 震荡判断）
- 🆕 VZO 量能透视仪（方向性成交量分析）
- 🆕 CMF 资金扫描仪（Chaikin Money Flow）
- 🆕 OBV 能量潮（量价配合 + 背离检测）
- 🆕 布林带（上中下轨 + 带宽 + %B + 收窄检测）
- 🆕 ATR 平均真实波幅（波动率等级 + 止损参考）
- 🆕 多指标组合信号（综合多空评分 + 置信度）
- 🆕 趋势质量评估（斜率/一致性/量价/MACD加速度）
- 🆕 筹码分布分析（VWAP/主力成本/集中度/获利盘）
- 🆕 `--technical CODE` 全套分析
- 🆕 `--stc/--chop/--vzo/--cmf/--obv/--bollinger/--atr CODE` 单指标
- 🆕 `--trend-quality CODE` 趋势质量
- 🆕 `--chips CODE` 筹码分布
- 🆕 `--combo-signal CODE` 组合信号

#### 3. 自选股功能增强（高优先级）
- 🆕 `analysis/watchlist_pro.py` — 自选股增强模块（550+ 行）
- 🆕 分组收益计算（总收益/年化/最大回撤/夏普比率）
- 🆕 持仓风险评估（行业集中度HHI/风险评分/风险摘要）
- 🆕 智能预警升级（价格突破/量能异常/缩量异常/涨跌停临近）
- 🆕 多股对比分析（收益/波动率/回撤/量能/排名）
- 🆕 `--compare CODES` 多股对比
- 🆕 `--risk CODES` 持仓风险
- 🆕 `--group-returns` 分组收益
- 🆕 `--advanced-alerts` 智能预警

#### 4. CLI 增强
- 🆕 新增 16 个 CLI 参数
- 🔧 版本升级至 v3.1.0

---

## v3.0.0 (2026-05-23)

### 重大架构重构：实时监控 + Web Dashboard + 缓存加速 + 交易日历

#### 1. 实时监控
- 🆕 `--watch N` 实时监控模式，每 N 秒自动刷新终端
- 🆕 终端清屏重绘，支持 Ctrl+C 退出
- 🆕 最小 5 秒间隔保护

#### 2. Web Dashboard
- 🆕 `--web` 启动 Flask Web 大屏（端口 8502）
- 🆕 `--web-port` 自定义端口
- 🆕 暗色主题 Dashboard，Chart.js 图表
- 🆕 股票搜索框，实时查询个股
- 🆕 API 端点：/api/data, /api/stock, /api/hotsearch, /api/capital, /api/market, /api/sentiment, /api/status, /api/watchlist, /api/history
- 🆕 自动刷新交易状态

#### 3. 数据管道（缓存 + 速率限制）
- 🆕 会话级 LRU 缓存（TTL 5分钟，最大 128 条）
- 🆕 `@cached` 装饰器自动缓存函数返回值
- 🆕 `ak_call_with_cache()` 包装 AKShare 调用，全市场数据只拉一次
- 🆕 滑动窗口速率限制器（10次/秒），防止 AKShare 被封
- 🆕 `@rate_limited` 装饰器
- 🆕 HTTP 客户端：连接复用 + 指数退避重试 + 429 限流处理

#### 4. 交易日历
- 🆕 内置 2024-2027 年 A 股休市日（含法定节假日调休）
- 🆕 `is_trading_day()` 精确判断（不再只看周末）
- 🆕 `get_last_trading_day()` / `get_next_trading_day()`
- 🆕 `market_is_open()` 判断当前是否在交易时间
- 🆕 `get_market_phase()` 返回 pre_market/morning/lunch_break/afternoon/post_market/closed
- 🆕 `format_trading_status()` 可读交易状态

#### 5. 架构重构
- 🆕 `config.py` — 全局配置单一源（版本号/权重/阈值/端口）
- 🆕 `engine.py` — 数据编排引擎（并行采集 + 缓存去重）
- 🆕 `cli.py` — CLI 入口（从 analyzer.py 900 行拆出）
- 🆕 `renderers/text.py` — 文本渲染器
- 🆕 `renderers/markdown.py` — Markdown 渲染器
- 🆕 `data_pipeline.py` — 缓存 + HTTP + 速率限制
- 🆕 `holiday.py` — 交易日历
- 🆕 `web/` — Flask Dashboard
- 🔧 `analyzer.py` 改为薄包装，向后兼容
- 🔧 `utils/common.py` 精简，缓存逻辑迁移到 data_pipeline

#### 6. 系统状态
- 🆕 `--status` 显示交易状态 + 缓存统计 + 速率限制状态

#### 7. 格式化工具增强
- 🆕 `format_pct()` 百分比格式化
- 🆕 `format_mv()` 市值格式化

---

## v2.5.0 (2026-05-19)

### 重大升级：多平台热搜 + 资金深度分析 + 情绪指标 + 自选股管理 + 个股画像 + HTML报告

**V2.1 高优先级（已完成）**

#### 1. 数据源与热搜能力升级
- 🆕 多平台热搜覆盖：微博/东方财富股吧/雪球/抖音/知乎
- 🆕 按平台筛选：`--platforms weibo,xueqiu`
- 🆕 热搜情绪倾向分析（正面/负面/中性，基于关键词分词）
- 🆕 热搜关联事件提取（AI芯片/新能源/政策利好/业绩公告等）
- 🆕 黑名单过滤（过滤泛关键词如单独的"A股"）
- 🆕 模糊匹配 + 精确匹配组合
- 🆕 多平台数据源状态显示
- 🆕 代理池支持：`--proxy http://127.0.0.1:7890`

#### 2. 资金与行情分析深化
- 🆕 北向资金十大成交股
- 🆕 北向资金行业流向分布
- 🆕 北向资金持仓变动 Top10
- 🆕 主力/游资/散户资金流向统计
- 🆕 大单/中单/小单成交占比
- 🆕 龙虎榜集成（涨停板自动标注上榜股票）
- 🆕 恐慌贪婪指数（多维度：涨跌比/涨跌停/北向/大盘）
- 🆕 两融余额变化
- 🆕 涨跌停家数历史分位

#### 3. 自选股功能体验优化
- 🆕 自选股批量导入导出（TXT/CSV）
- 🆕 自选股分组管理（短线/中线/行业分组）
- 🆕 自选股实时预警（涨跌幅/换手率/热搜/资金异动）
- 🆕 自选股每日简报生成

#### 4. 稳定性与错误处理优化
- 🆕 AKShare 适配层（版本兼容 + 降级机制）
- 🆕 代理池支持（解决微博限流）
- 🆕 友好错误提示（限流/超时/版本过低）
- 🆕 代码重构为模块化结构

**V2.2 中优先级（已完成）**

#### 1. 板块轮动与行业分析升级
- 🆕 多周期轮动对比（7/14/30天）
- 🆕 板块强度评分（涨幅+资金+热度综合，满分100）
- 🆕 板块内部分化分析（龙头/跟风/掉队）
- 🆕 行业基本面关联（PE/PB）
- 🆕 概念板块细分（AI→AI芯片/大模型/算力租赁/AI应用等）

#### 2. 个股分析能力增强
- 🆕 个股多维画像（`--profile`）
- 🆕 基本面（PE/PB/总市值/流通市值）
- 🆕 技术面（MACD/KDJ/RSI/MA5/10/20/60）
- 🆕 资金面（主力/超大单/大单/中单/小单）
- 🆕 消息面（最新公告/新闻）
- 🆕 异常检测（成交量/换手率/振幅/连涨连跌）
- 🆕 热搜-涨跌关联分析

#### 3. 输出与可视化升级
- 🆕 交互式 HTML 报告（Chart.js 图表，`--html`）
- 🆕 本地数据归档（`--archive`，按日期）
- 🆕 Webhook 自动推送（钉钉/企微/飞书，`--push`）
- 🆕 定时任务管理（`--schedule`/`--webhook`）

#### 4. 板块深度分析
- 🆕 板块内部分析（`--sector-detail`）
- 🆕 概念细分查询（`--subdivisions`）

### 架构变更
```
scripts/
├── analyzer.py              # 主入口（V2.4）
├── sources/                 # 5个数据源
│   ├── weibo.py             # 微博热搜
│   ├── eastmoney_guba.py    # 东方财富股吧
│   ├── xueqiu.py            # 雪球热帖/热股
│   ├── douyin.py            # 抖音热搜
│   ├── zhihu.py             # 知乎热榜
│   └── multi_platform.py    # 聚合 + 关键词筛选 + 黑名单
├── analysis/                # 6个分析模块
│   ├── hotsearch.py         # 情绪/事件/趋势/历史回溯
│   ├── capital.py           # 北向增强/主力拆分/龙虎榜
│   ├── sentiment.py         # 恐慌贪婪/两融/涨跌停分位
│   ├── watchlist.py         # 分组/预警/导入导出
│   ├── sector.py            # 板块轮动/强度评分/内部分化/概念细分
│   └── stock_profile.py     # 个股画像/技术指标/异常检测
├── output/                  # 输出模块
│   ├── html_report.py       # 交互式HTML报告（Chart.js）
│   └── automation.py        # 定时任务/Webhook推送/归档
├── utils/                   # 工具模块
│   ├── common.py            # 通用工具函数
│   └── akshare_adapter.py   # AKShare 适配层
└── demo.py                  # 旧版演示（保留）
```

---

## v2.0.0 (2026-05-12)

- 🆕 `--stock` 单只股票查询
- 🆕 `--watchlist` 自选股模式
- 🆕 `--md` Markdown 格式导出
- 🆕 `--version` 版本号显示
- 🆕 市场情绪指标（涨跌比、涨跌家数）
- 🆕 板块轮动分析（近3天对比）
- 🆕 非交易日/盘前自动提示
- 🆕 ThreadPoolExecutor 并行数据抓取
- 🆕 argparse 命令行参数（支持 --help）
- 🔧 北向资金列名兼容容错
- 🔧 板块领涨数据容错
- 🔧 模糊匹配收窄（只匹配 <=6 字符）
- 🔧 akshare import 提到顶部

## v1.1.0 (2026-05-01)

- 🌊 新增北向资金数据（沪股通/深股通净买入）
- 📉 新增 `--trend` 大盘5日趋势 + 迷你趋势图
- 🔍 关键词匹配增强：50+行业/板块关键词库
- 📅 本地快照缓存 + 历史数据对比
- 🔧 修复关键词模糊匹配过于宽泛的问题

## v1.0.0 (2026-05-01)

- 🚀 首发：微博热搜抓取 + A股行情 + 关联分析
