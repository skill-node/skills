# SkillNode Skills

**SkillNode 官方开源 Agent Skills 集合** —— 面向职场决策、招聘面试、年度复盘、晋升答辩与专业教练对话的高质量开放技能库。

所有 Skill 均为纯 Markdown / 标准脚本封装，**无需任何第三方 API Key**，支持一键远程安装，也欢迎 Fork 按需定制。

---

## 快速安装（远程一键使用）

### 方式一：跨宿主通用安装（推荐 · Claude Code / Codex / Cursor / Antigravity / OpenCode 等）

```bash
# 安装全部 Skill
npx skills add skill-node/skills

# 或按需安装单个 Skill
npx skills add skill-node/skills --skill job-scanner  # 工作扫描仪 · 职场荒谬度诊断
npx skills add skill-node/skills --skill resume-compare  # 岗位简历对比助手
npx skills add skill-node/skills --skill structured-interview  # 结构化面试助手
npx skills add skill-node/skills --skill skillnode-annual-plan  # 个人年度计划与目标制定
npx skills add skill-node/skills --skill skillnode-annual-review  # 个人年度总结 · 工作总结与复盘报告
npx skills add skill-node/skills --skill skillnode-promotion-defense  # 晋升答辩与述职准备
npx skills add skill-node/skills --skill coach-k  # Coach K · 专业教练对话
```

### 方式二：Claude Code 插件市场

在 Claude Code 对话框中执行：

```text
/plugin marketplace add skill-node/skills
/plugin install skillnode-all@skill-node
```

也可以只安装单个技能，例如：`/plugin install job-scanner@skill-node`。

### 方式三：Fork / 手动安装

1. 点击右上角 **Fork** 或直接克隆仓库：
   ```bash
   git clone https://github.com/skill-node/skills.git
   ```
2. 将 `skills/<skill-name>` 复制或软链接到你的宿主技能目录（例如 `~/.claude/skills/`、`~/.agents/skills/` 或项目内的 `.claude/skills/`）。

---

## 技能目录（7 款）

| 技能 | 分类 | 简介 | 版本 | 源码 |
| --- | --- | --- | --- | --- |
| **工作扫描仪 · 职场荒谬度诊断**<br>`job-scanner` | 职场洞察 | 基于《Bullshit Jobs》理论分析 JD、周报与会议纪要中的无效流程与黑话，输出离线 HTML 诊断报告。 | `v0.4.3` | [SKILL.md](skills/job-scanner/SKILL.md) |
| **岗位简历对比助手**<br>`resume-compare` | 招聘与人才 | 按同一岗位要求对比多位候选人简历，给出可追溯证据、关键差异与面试核实清单（离线 HTML 报告）。 | `v0.2.7` | [SKILL.md](skills/resume-compare/SKILL.md) |
| **结构化面试助手**<br>`structured-interview` | 招聘与人才 | 围绕岗位胜任力生成结构化面试题纲、追问链、评分锚点与候选人评估报告（离线 HTML 报告）。 | `v0.3.13` | [SKILL.md](skills/structured-interview/SKILL.md) |
| **个人年度计划与目标制定**<br>`skillnode-annual-plan` | 个人成长 | 将零散想法转化为可落地年度目标、关键战役、季度节奏与反脆弱执行系统（离线 HTML 报告）。 | `v1.0.0` | [SKILL.md](skills/skillnode-annual-plan/SKILL.md) |
| **个人年度总结 · 工作总结与复盘报告**<br>`skillnode-annual-review` | 个人成长 | 对周报/OKR 做 A/B/C/D 四级证据分级，隔离个人主导与团队总量，生成年报风离线 HTML 与自评底稿。 | `v1.0.0` | [SKILL.md](skills/skillnode-annual-review/SKILL.md) |
| **晋升答辩与述职准备**<br>`skillnode-promotion-defense` | 个人成长 | 对齐职级标准与企业文化导向，提炼贡献证明矩阵、漏洞排查与评委 3 层压力追问演练卡（离线 HTML）。 | `v1.0.0` | [SKILL.md](skills/skillnode-promotion-defense/SKILL.md) |
| **Coach K · 专业教练对话**<br>`coach-k` | 教练与沟通 | 融合 ICF / GROW / 盖洛普优势 / NLP 的专业教练系统，支持「被教练」「18 场景演练场」「对话复盘」三种模式。 | `v1.0.0` | [SKILL.md](skills/coach-k/SKILL.md) |

---

## 相关独立开源项目

以下项目为独立 CLI 工具包或完整工程，保留独立仓库维护：

| 项目 | 简介 | 仓库 |
| --- | --- | --- |
| **NextCourse** | 课程设计与交付工具包（需求定位、学习目标、Reveal.js 课件与讲师手册生成） | [skill-node/nextcourse](https://github.com/skill-node/nextcourse) |

---

## 贡献与反馈

- 发现 Bug 或有改进建议，欢迎直接提交 [Issue](https://github.com/skill-node/skills/issues) 或 Pull Request。
- 欢迎 **Fork** 本仓库并根据你的个人工作流或企业规范二次定制。

## License

本项目采用 [MIT License](LICENSE) 开源。
