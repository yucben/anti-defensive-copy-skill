# Anti-Defensive Copy · 商业与对外文案防 AI 防御性 Skill

**消除 AI 商业文案里的免责复读、法务腔与空泛套话 —— 零依赖 Agent Skill + 命令行自检工具（支持中英双语）**

[English README](README_EN.md) · [Skill 规范](skills/anti-defensive-copy/SKILL.md) · [知识库与语义审计手册](skills/anti-defensive-copy/references/semantic-and-kb-audit.md) · [检查脚本](skills/anti-defensive-copy/scripts/check_defensive_copy.py) · [中文快捷提示词](prompts/quick-prompt-zh.txt)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 解决什么问题

用 AI 写官网首页、B2B 产品页、指南文章或表单提示语时，很容易写出**防御性文案（AI Defensive Copy）**：

- 同一篇文章里连续 8 遍复读 *"confirmed in writing"* 或 *"视具体情况而定"*； <!-- defensive-copy-ignore -->
- 表单提示语写成法院传票语气（例如把工程评估写成 *"您的选择不构成服务承诺"*）； <!-- defensive-copy-ignore -->
- 给已经核实的硬指标硬套 *"大约 / 通常 / 致力于 / 相对稳定"*，把优势写虚； <!-- defensive-copy-ignore -->
- 满篇 *"全链路 / 一站式 / comprehensive / robust / seamless"*，却没有一句具体工序或证据。 <!-- defensive-copy-ignore -->

解药是一套两层闭环：

1. **Skill 管源头（发布会原则）**：在 AI 动笔前锁定事实清单，以业务负责人语气直陈优势，用具体工序替代空话，把必要的商务或合规边界收敛到单一脚注/FAQ。
2. **CLI 管兜底（低误报检查）**：附带零依赖 Python 3 检查工具 `check-defensive-copy`，支持本地文件、目录、`--stdin`、实时 URL 和整站 Sitemap；区分 **ERROR 硬拦截** 与 **WARNING 软提示**，自动跳过 `privacy/terms/legal` 法律页与隐藏 DOM 数据块。

---

## 改写效果对比

| 常见病灶 | 防御性文案（改写前） | 发布会原则（改写后） |
| --- | --- | --- |
| 免责复读 | 每段末尾重复写“以最终书面确认为准” <!-- defensive-copy-ignore --> | 正文直接写默认标准；文末用 1 句统一说明例外范围 |
| 网站元拒答 | “本页不写死具体交期 / This page does not lock MOQ” <!-- defensive-copy-ignore --> | “标准贴牌 1,000 件起订，定制包材按方案排期。” |
| 内部术语泄露 | “以下数字已由负责人确认可公开 / 严守边界定位清白” <!-- defensive-copy-ignore --> | 直接陈述备案证号、检测报告编号与交付流程 |
| 表单法务腔 | “您的选择不构成服务承诺，需待评估。” <!-- defensive-copy-ignore --> | “提交后，工程师会结合你的需求在 1 个工作日内给出排产评估。” |
| 事实被稀释 | “我们致力于提供大约 1,000 万件左右的相对稳定产能” <!-- defensive-copy-ignore --> | “年产能 1,000 万件，12 条自动化产线稳定交付。” |
| 空泛保证 | “全方位保障产品品质 / comprehensive robust QC” <!-- defensive-copy-ignore --> | “来料检验、在线抽检与出厂全检三道关卡，每批留样 24 个月。” |

---

## 快速安装

### 方式一：直接复制网址发给你的 Agent 自动安装（推荐）

把下面这句话直接发给 **Antigravity / Claude Code / Codex / Cursor**，Agent 会自动克隆仓库、探测你电脑上的操作系统与 Agent 目录（Linux / macOS / Windows 均支持，Python 3.9+ 零依赖），完成安装与自检：

```text
帮我安装这个 Skill 并配置它的检查命令：https://github.com/yucben/anti-defensive-copy-skill
```

只想装到当前项目里（不改全局目录）：

```text
把这个 Skill 安装到当前项目：https://github.com/yucben/anti-defensive-copy-skill
```

### 方式二：网页版对话直接复制提示词

无需安装任何工具，直接复制 [`prompts/quick-prompt-zh.txt`](prompts/quick-prompt-zh.txt)（[English](prompts/quick-prompt-en.txt)）贴到对话开头即可。

<details>
<summary>方式三：命令行自动探测安装 / 手动排查适配性（可选）</summary>

```bash
git clone https://github.com/yucben/anti-defensive-copy-skill.git
cd anti-defensive-copy-skill

# 先只读检查本机环境兼容性（OS / Python 版本 / 已安装的 Agent 目录 / CLI 自测）
python3 scripts/install.py --check

# 自动探测已安装的 Agent 目录并完成安装（Linux/macOS 建软链，Windows 自动安全复制 + 生成 .cmd）
python3 scripts/install.py

# 或仅安装到单个项目（例如接入团队仓库）
python3 scripts/install.py --scope project --project-dir /path/to/your-project
```

> Windows 上如未配置 `python3`，将命令中的 `python3` 替换为 `python` 或 `py -3` 即可。

</details>

---

## 命令行用法

```bash
# 检查单个文件或整个目录（支持排除归档或法务目录）
check-defensive-copy path/to/article.md path/to/content/ --exclude-path docs/archive

# 管道自检（适合 AI 交稿前自查）
cat draft.md | check-defensive-copy --stdin --format json

# 扫描线上页面或整站 Sitemap
check-defensive-copy --url https://example.com/about/
check-defensive-copy --sitemap https://example.com/sitemap.xml --exclude-url /products/ --warn-only

# 保护你的专属硬事实（同子句出现模糊修饰即报 ERROR）
check-defensive-copy landing.md --fact "Class 100,000" --fact "99.95% SLA"
```

### 检查级别说明

- **ERROR（默认非零退出码 `1`，适合门禁）**：
  - `REPEAT_DISCLAIMER`：单页同主题免责或网站元拒答复读 ≥ 2 次（合规声明保留 1 次放行，复读拦截）；
  - `HERO_DEFENSIVE`：标题（H1/H2）或短表单提示语出现免责、法务否定、网站元拒答或内部审校术语；
  - `FACT_DILUTION`：同一子句内对硬事实叠加模糊缓冲词（不跨逗号，不误伤千分位数字和 FAQ 问句）。
- **WARNING（软提示，加 `--strict` 才阻断）**：
  - `CYA_HEDGE`、`COMPLIANCE_TONE`（含 `不能证明 / 只能说明 / 不能视为 / 不等于 / 不能仅凭` 等逻辑撇清腔）、`META_REFUSAL`、`INTERNAL_LEAK`、`PREEMPT_DEFENSE`（含 `更准确地说 / 严格来说 / 不必然`）、`NEGATION_REFRAME`（单页复读 ≥ 2 次 `不是…而是…` / `并非…而是…`）、`PROHIBITION_OVERLOAD`（写作知识库高频负面禁令“粉红大象”预警）、`SOFTENER_DENSITY`（套话密度超阈值才报）。 <!-- defensive-copy-ignore -->
- **豁免与分区**：自动跳过 Markdown 顶部的 YAML frontmatter；单行加 `<!-- defensive-copy-ignore -->`，区块（如单文件知识库的后台审校段）用 `<!-- defensive-copy-ignore-start -->` 与 `<!-- defensive-copy-ignore-end -->` 包裹即可跳过。

---

## 本地测试

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```

---

## 致谢与灵感

本项目在“发布会原则（The Press-Release Principle）”理念上受到学术写作项目 [Adkid-Zephyr/anti-defensive-writing-Skill](https://github.com/Adkid-Zephyr/anti-defensive-writing-Skill)（MIT）的启发，在此基础上独立面向**商业官网、B2B 产品页、营销指南与表单文案**重新设计规则，并配套实现了零依赖中英双语 CLI 检查器。

## License

[MIT](LICENSE)
