# 词库与评分常数

以下词表供识别参考；运行数据为 scripts/jargon.json。词项命中仅供线索，必须结合语境审阅。

## 评分常数

- DENSITY_BASE = 0.5 — 密度基线。低于这个密度的文本黑话分记 0，避免正常公文被误伤
- DENSITY_SCALE = 20 — 密度放大系数，把 0–5 的密度映射到 0–100
- AI_EXTRA_WEIGHT = 1.5 — 模型额外发现的库外黑话，每个按这个权重计入加权和
- LOGIC_WEIGHT = 0.6 — 语义荒谬度在复合分里的占比
- JARGON_WEIGHT = 0.4 — 黑话密度分在复合分里的占比

---

## 中文黑话

### L1 轻度 · 权重 1.1

迭代、响应、同步、复盘、落地、产出、路径、势能、场景、维度、复用、沉淀、心智、调性

### L2 中度 · 权重 1.5

赋能、闭环、抓手、颗粒度、对齐、打法、盘活、渗透、聚合、借力、痛点、蓝海、红海、存量、增量

### L3 重度 · 权重 2.0

底层逻辑、顶层设计、方法论、降维打击、认知升维、护城河、全链路、组合拳、闭环驱动、颗粒化对齐、生态闭环、垂直领域、深耕、赋能转型

---

## English jargon

### L1 Mild · 权重 1.1

iterate, pivot, leverage, deep dive, circle back, touch base, loop in, bandwidth, takeaway, deliverable, streamline, optimize, double-click, ping

### L2 Moderate · 权重 1.5

synergy, alignment, ecosystem, scalable, disruptive, move the needle, low-hanging fruit, boil the ocean, ideate, uplevel, net-net, value-add, buy-in, pain point, table stakes

### L3 Severe · 权重 2.0

paradigm shift, thought leadership, north star metric, cross-pollinate, blue-sky thinking, growth hacking mindset, game-changer, hyper-scale, mission-critical, bleeding edge, holistic approach, full-stack synergy, future-proof

---

## 行为惩罚 · 中文

命中一个类别，最终分 +10。同一类别内命中多个词不叠加 —— 惩罚的是"这类行为存在"，不是"提到了几次"。

### ⏰ 时间侵占 · +10 · timeInvasion

节假日、过年、周末、加班、通宵、值班、凌晨

### ⚖️ 惩罚机制 · +10 · punitiveControl

绩效、考核、惩罚、末位淘汰、扣分、通报批评

### 📋 形式主义 · +10 · bureaucraticBusywork

汇总、表格、填报、台账、打卡、截图

---

## 行为惩罚 · English

### ⏰ Time Invasion · +10 · timeInvasion

weekend, overtime, after hours, on-call, crunch time, late night, 24/7, always-on

### ⚖️ Punitive Control · +10 · punitiveControl

PIP, performance review, stack ranking, KPI, written warning, probation, termination

### 📋 Bureaucratic Busywork · +10 · bureaucraticBusywork

status update, standup notes, fill out form, timesheet, screenshot, OKR review, retro doc

---

## 安全白名单

命中这些词的片段一律不计分、不出现在黑话解码表里。理由见 `safety.md`。

### 党组织与党务

党建、党务、党委、党支部、党组织、党办、党工团、党员、党费、入党、党章、党性、党龄、党员发展、入党积极分子、预备党员、组织关系、三会一课、主题党日、民主生活会、组织生活

### 思想政治

为人民服务、组织建设、思想建设、政治站位、核心价值观、指导思想、纲领、政治理论、思想政治、路线方针政策、作风建设、政治学习、意识形态、理论武装、政治觉悟、思想觉悟

### 纪检监察

纪检、监察、纪律检查、廉政、廉洁、巡视、巡察、述职述廉、反腐

### 政工与行政

政工、上传下达、领导干部、干部管理、审计、合规、内控、安全生产、保密、保密协议、保密工作、文电、公文

### 机构关键词

组织部、宣传部、统战部、纪委

---

## 敏感岗位标题

岗位名称命中任一即整体退出分析，不再看正文。

党建、纪检、政工、党委、党务、组织部、宣传部、统战部、纪委、监察、政治指导、党支部、党办、廉政、巡察
