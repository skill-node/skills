# 报告数据契约 · 3

scan_status 必填：complete 表示输入足以完成材料扫描；insufficient 表示整体信息不足，显示 missing_information 的简短补问，不输出指数或五维分数。不得用五个零分掩盖缺失信息。

complete 时 score、logic、jargon、penalty 均为 0–100 数字，来自同一次评分结果；estimated 为布尔值。types 必须完整包含随从、打手、补丁工、复选框员、任务大师五个键，各为 0–10 数字。0 表示当前输入未检出该特征，不代表整个岗位不存在。不接受缺失、null、字符串或越界值作为正常扫描分数。

title、scope、band、summary、calculation、question、limitations 为纯文本。value、conditions、evidence 是纯文本数组。decoding 是含 term、meaning、context 的对象数组。findings 是对象数组，每项包含 type（flunkies/goons/duct_tapers/box_tickers/taskmasters）、evidence（原材料证据）、interpretation（原创情境解读）；只展开主要检出的非零成分，不要求逐一点评五类。不额外生成或重算 intensity：展示分数取同一 types 对象。

固定名称、释义和 SVG 路径只取 assets/types.json，不交给模型重写。通俗标签不能改变五类定义，不将所有竞争、管理、合规、排障自动视为 BS。calculation 完整保留原脚本计算、惩罚和语义地板；类型展示不计入 BS 指数。

share_confirmed 表示用户已确认脱敏后的最小分享数据；它不授权公开发布。分享数据应另建对象移除姓名、公司、客户及独特业务事件。不接受 HTML 片段，全部字段作文本转义。渲染器只格式化，不推断缺失分数或代替语义分析。

## 报告表达增量
保留原字段，不引入新的评分来源：`types` 同源驱动固定顺序雷达、五维卡片和发现分值；`question` 保留为结尾灵魂拷问。雷达顺时针固定为任务大师、复选框员、补丁工、随从、打手，刻度始终0–10。

- `headline_quote`：可选纯文本，正常完整扫描应生成1–2句对应材料的原创金句；不加作者署名或冒充原著引语。旧数据缺少时直接用 summary，不编造金句。
- `closing_commentary`：可选纯文本，正常完整扫描应生成约80–150字短评，保留价值与流程条件的区分、证据边界，不复述金句，不提供行动建议。
- `subtext_decoder`：可选数组，每项 `expression`（材料中的表达）和 `interpretation`（原创玩味解读），均为非空纯文本。没有合适表达则省略或传空数组。不推断说话者隐秘动机，不新增任何计分。
- `jargon_scoring_details`：可选纯文本数组，保留原词库命中等级、次数、库外发现、确认与不计分原因；作为兼容分析字段保留；新报告只展示 score_breakdown 的紧凑摘要。
- `decoding[].confirmed`：可选布尔值；false 表示正常术语或未确认词，仅在计算明细解释。旧数据缺少时沿用原有展示，不从自由文本 context 猜测确认状态。新数据须按语境明确填写。

同一短语可合并展示（如“拉通赋能”），但必须将拆分前的命中、确认和计分记录留在 jargon_scoring_details，不因合并而重新算分。正常术语不进入正文黑话表格。summary 移到工作价值模块，原 calculation 全文保留。渲染器不会替分析者筛词、生成金句或补齐证据。
信息不足时只显示缺失信息，不显示金句、潜台词、指数或雷达；避免对缺少材料强行讽刺。所有用户字段为文本，HTML 转义；拒绝非数值、布尔冒充数值、非有限数和越界值。

## 紧凑计算摘要
`score_breakdown` 为可选对象，新增报告应提供三项非空纯文本：`penalty_summary`（惩罚类别、证据与去重说明）、`formula`（简短算式、取整与语义地板结论）、`jargon_summary`（字数、确认命中等级与次数、库外词、未计分原因）。这些是同次评分结果的展示摘要，不是新的计分输入；不得凭摘要修改分数。`calculation` 和全部原始命中备注仅作为兼容分析数据保留，不在新报告中追加详细记录。HTML、Markdown及打印都只呈现三项紧凑摘要，不生成“完整评分依据”区块。旧数据无摘要时照常显示原记录，不凭自由文本重新解析或猜测分值。示例59分只属于示例输入，每次扫描必须按实际材料分析并运行评分器。
