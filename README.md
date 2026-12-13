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
2. **CLI 管兜底（低误报检查）**：附带零依赖 Python 3 检查工具 `check-defensive-copy`，支持本地文件、目录、`--stdin`、实时 URL 和整站 Sitemap；区分 **ERROR 硬拦截** 与 **WARNING 软提示**，自动跳过 `privacy/terms/legal` 法律页与隐藏 DOM 数据块。 <!-- defensive-copy-ignore -->

---

## 改写效果对比

| 常见病灶 | 防御性文案（改写前） | 发布会原则（改写后） |
| --- | --- | --- |
| 免责复读 | 价格页每栏都写“具体以最终书面确认为准” <!-- defensive-copy-ignore --> | 正文直接写标准套餐价；页底用 1 句说明企业定制另行报价 |
| 页面元拒答 | “本页不写死具体上线周期 / This page does not lock pricing” <!-- defensive-copy-ignore --> | “标准版注册即用；企业私有化部署 5 个工作日完成上线。” |
| 表单法务腔 | “您提交预约不构成服务承诺，需待评估。” <!-- defensive-copy-ignore --> | “提交后，产品顾问会在 1 个工作日内联系你安排 15 分钟演示。” |
| 事实被稀释 | “我们致力于提供大约 99.9% 左右的相对稳定可用性” <!-- defensive-copy-ignore --> | “过去 12 个月在线率 99.95%，实时状态页公开可查。” |
| 逻辑撇清 + 纠偏 | “该基准只能说明测试表现，不能证明实际速度；更准确地说，它不是最快工具，而是更稳的选择” <!-- defensive-copy-ignore --> | “10 万行 CSV 导入实测 1.8 秒，断网自动断点续传。” |
| 空泛保证 | “全方位保障数据安全 / comprehensive robust security” <!-- defensive-copy-ignore --> | “传输与存储双端 AES-256 加密、每日异地备份，通过 SOC 2 Type II 审计。” |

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
  - `REPEAT_DISCLAIMER`：单页同主题免责或网站元拒答复读 ≥ 2 次；
  - `HERO_DEFENSIVE`：标题（H1/H2）或短表单提示语出现免责、法务否定、网站元拒答或内部审校术语；
  - `HARD_DISCLAIMER`：非法律页正文出现硬性非批准/非背书/非承诺免责腔（如 `不构成…批准/认证/背书/承诺`、`does not constitute/imply ... approval/endorsement/warranty`，法律页 `privacy/terms/legal` 自动豁免）； <!-- defensive-copy-ignore -->
  - `FACT_DILUTION`：同一子句内对硬事实叠加模糊缓冲词（不跨逗号，不误伤千分位数字和 FAQ 问句）。
- **WARNING（软提示，加 `--strict` 才阻断）**：
  - `CYA_HEDGE`、`COMPLIANCE_TONE`（含 `不能证明 / 只能说明 / 不能视为 / 不等于 / 不能仅凭` 等逻辑撇清腔）、`META_REFUSAL`、`INTERNAL_LEAK`（含未填写的 `【待补充】` / `TODO:` 占位符与内部审校工具名泄露）、`PREEMPT_DEFENSE`（含 `更准确地说 / 严格来说 / 不必然`）、`NEGATION_REFRAME`（单页复读 ≥ 2 次 `不是…而是…` / `并非…而是…`）、`PROHIBITION_OVERLOAD`（写作知识库高频负面禁令“粉红大象”预警）、`SOFTENER_DENSITY`（套话密度超阈值才报）。 <!-- defensive-copy-ignore -->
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

---

## Star 趋势与发布更新

[![GitHub Stars](https://img.shields.io/github/stars/yucben/anti-defensive-copy-skill?style=flat-square&logo=github)](https://github.com/yucben/anti-defensive-copy-skill/stargazers)
[![CI Status](https://img.shields.io/github/actions/workflow/status/yucben/anti-defensive-copy-skill/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/yucben/anti-defensive-copy-skill/actions/workflows/ci.yml)
[![Last Commit](https://img.shields.io/github/last-commit/yucben/anti-defensive-copy-skill?style=flat-square)](https://github.com/yucben/anti-defensive-copy-skill/commits/main)
[![Commit Activity](https://img.shields.io/github/commit-activity/m/yucben/anti-defensive-copy-skill?style=flat-square)](https://github.com/yucben/anti-defensive-copy-skill/commits/main)
[![Releases](https://img.shields.io/github/v/release/yucben/anti-defensive-copy-skill?include_prereleases&style=flat-square)](https://github.com/yucben/anti-defensive-copy-skill/releases)

| 日期 | 版本 / 节点 | 更新要点 |
| --- | --- | --- |
| 2026-12-13 | `v1.3` | 新增非法律页硬性免责声明 `ERROR` 拦截（`HARD_DISCLAIMER`，覆盖中英非批准/非背书/非承诺腔，法律页自动豁免），并扩展 `INTERNAL_LEAK` 拦截未填占位符（`【待补充】` / `TODO:` / `TBD:`）与内部审校工具名泄露 | <!-- defensive-copy-ignore -->
| 2026-12-03 | `v1.2` | 新增页面元拒答（`META_REFUSAL`）、内部审校术语泄露（`INTERNAL_LEAK`）、写作知识库负面禁令过载（`PROHIBITION_OVERLOAD`）、逻辑撇清词族与高频立靶纠偏（`NEGATION_REFRAME`）、YAML frontmatter 跳过、区块豁免标记与知识库/语义审计手册 |
| 2026-12-03 | `v1.1` | 新增跨平台自动探测安装器（Linux / macOS / Windows）、UTF-8 控制台兼容、`--exclude-path` 与 5 平台 GitHub Actions 矩阵 CI |
| 2026-12-03 | `v1.0` | 首次开源发布 `anti-defensive-copy` Skill、零依赖中英双语 `check-defensive-copy` CLI 与网页版快捷提示词 | <!-- defensive-copy-ignore -->

[![Star History Chart](https://api.star-history.com/svg?repos=yucben/anti-defensive-copy-skill&type=Date)](https://www.star-history.com/#yucben/anti-defensive-copy-skill&Date)
