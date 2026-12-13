# Anti-Defensive Copy · 专治 AI 文案“防御腔”

**让 AI 写的每一篇对外文案（公众号、小红书、产品页、官网、商业方案、邮件、FAQ）都像发布会一样利落，不再满篇免责声明和空话。**

[English README](README_EN.md) · [网页版快捷提示词](prompts/quick-prompt-zh.txt) · [Skill 规范](skills/anti-defensive-copy/SKILL.md) · [检查脚本](skills/anti-defensive-copy/scripts/check_defensive_copy.py)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/yucben/anti-defensive-copy-skill?style=flat-square&logo=github)](https://github.com/yucben/anti-defensive-copy-skill/stargazers)
[![CI Status](https://img.shields.io/github/actions/workflow/status/yucben/anti-defensive-copy-skill/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/yucben/anti-defensive-copy-skill/actions/workflows/ci.yml)

---

## 一眼看懂：解决什么问题？

用 AI 写文案时，模型很爱“律师附体”——满篇免责复读、把硬数字写虚、把行动引导写成法院传票。本项目用**「发布会原则」+「零依赖自动检查」**两步搞定：

| 常见 AI 病灶 | 改写前（防御腔） | 改写后（发布会语气） |
| --- | --- | --- |
| 稀释硬数字 | “我们致力于提供大约 99.9% 左右的相对稳定可用性” <!-- defensive-copy-ignore --> | “过去 12 个月在线率 99.95%，实时状态页公开可查。” |
| 法务免责腔 | “您提交预约不构成服务承诺，需待评估。” <!-- defensive-copy-ignore --> | “提交后 1 个工作日内，产品顾问联系你安排 15 分钟演示。” |
| 反复免责复读 | 每一栏都写“具体以最终书面确认为准” <!-- defensive-copy-ignore --> | 正文直陈标准价与周期；文末只用 1 句说明定制另行报价 |
| 自我撇清 + 纠偏 | “该基准只能说明测试表现，不能证明实际速度；更准确地说，它不是最快而是更稳” <!-- defensive-copy-ignore --> | “10 万行 CSV 导入实测 1.8 秒，断网自动断点续传。” |
| 空泛大词 | “全方位保障数据安全 / comprehensive robust security” <!-- defensive-copy-ignore --> | “传输与存储双端 AES-256 加密、每日异地备份，通过 SOC 2 Type II 审计。” |

---

## 10 秒上手（两种方式任选）

### 方式一：给 Coding Agent 发一句话自动装好（推荐）

把下面这句话发给 **Claude Code / Codex / Cursor / Antigravity**，Agent 会自动下载、识别你的系统（Linux / macOS / Windows 通用，Python 3.9+ 零依赖）并配好命令：

```text
帮我安装这个 Skill 并配置它的检查命令：https://github.com/yucben/anti-defensive-copy-skill
```

> 只想装在当前项目里（不改全局）：把“这个 Skill”改成“这个 Skill 到当前项目”即可。

### 方式二：网页版 AI 零门槛直接用（免安装）

不用装任何工具，直接打开 [`prompts/quick-prompt-zh.txt`](prompts/quick-prompt-zh.txt)（[English](prompts/quick-prompt-en.txt)），整段复制贴到 ChatGPT / Claude / Gemini / DeepSeek 等任意对话开头即可生效。

<details>
<summary>方式三：手动命令行安装（可选）</summary>

```bash
git clone https://github.com/yucben/anti-defensive-copy-skill.git
cd anti-defensive-copy-skill

# 检查环境兼容性（只读，不改动任何文件）
python3 scripts/install.py --check

# 自动识别已安装的 Agent 目录并完成安装
python3 scripts/install.py

# 或仅安装到单个项目目录
python3 scripts/install.py --scope project --project-dir /path/to/your-project
```

> Windows 若未配置 `python3`，替换为 `python` 或 `py -3` 即可。

</details>

---

## 命令行一键体检

只靠提示词在长对话里容易回退，所以配套了零依赖中英双语 CLI 检查器，支持本地文稿、目录、剪贴板管道和线上网页：

```bash
# 1. 检查单篇文稿或整个文件夹
check-defensive-copy draft.md docs/

# 2. 直接扫描线上网页或整站 Sitemap
check-defensive-copy --url https://example.com/about/
check-defensive-copy --sitemap https://example.com/sitemap.xml --warn-only

# 3. 管道自检（适合 AI 交稿前自动复查）
cat draft.md | check-defensive-copy --stdin --format json

# 4. 重点保护你的核心数字/认证（同句出现模糊词直接报错）
check-defensive-copy landing.md --fact "99.95% SLA"
```

- **红字 `ERROR`（默认阻断，退出码 `1`）**：硬性法务免责腔、同页免责复读、标题/表单防御腔、稀释硬数字。
- **黄字 `WARNING`（提醒，加 `--strict` 才阻断）**：自我撇清腔、未填占位符、内部审校词泄露、高频空泛套话。
- **自动豁免不误伤**：`privacy / terms / legal` 法律页与 Markdown 顶部 YAML frontmatter 自动跳过；想跳过单行例句只需在行尾加 `<!-- defensive-copy-ignore -->`。

<details>
<summary>查看完整规则码、区块豁免标记与本地测试命令</summary>

- **ERROR 规则码**：`HARD_DISCLAIMER`（非法律页出现 `不构成…批准/认证/背书/承诺`、`does not constitute/imply ... approval/endorsement/warranty`）、`REPEAT_DISCLAIMER`（同主题免责或页面元拒答复读 ≥ 2 次）、`HERO_DEFENSIVE`（标题或短表单提示语出现防御腔）、`FACT_DILUTION`（同子句稀释硬事实）。 <!-- defensive-copy-ignore -->
- **WARNING 规则码**：`CYA_HEDGE`、`COMPLIANCE_TONE`（逻辑撇清腔）、`META_REFUSAL`、`INTERNAL_LEAK`（未填 `【待补充】` / `TODO:` 占位符与审校工具名泄露）、`PREEMPT_DEFENSE`、`NEGATION_REFRAME`（高频 `不是…而是…`）、`PROHIBITION_OVERLOAD`（写作知识库负面禁令过载）、`SOFTENER_DENSITY`。 <!-- defensive-copy-ignore -->
- **区块豁免**：用 `<!-- defensive-copy-ignore-start -->` 和 `<!-- defensive-copy-ignore-end -->` 包裹整段示例或后台审校区即可跳过。
- **进阶手册**：多 FAQ 或 AI/GEO 写作知识库深度审计见 [`semantic-and-kb-audit.md`](skills/anti-defensive-copy/references/semantic-and-kb-audit.md)。
- **运行全部单测**：

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```

</details>

---

## 致谢与差异化

本项目在“发布会原则（The Press-Release Principle）”理念上受到学术写作项目 [Adkid-Zephyr/anti-defensive-writing-Skill](https://github.com/Adkid-Zephyr/anti-defensive-writing-Skill)（MIT）的启发，在此基础上独立面向**所有对外文案**（文章、社媒、产品页、官网、方案与 FAQ）重新设计，并补齐了零依赖中英双语 CLI 门禁、法律页自动豁免与跨平台自动安装器。

## License

[MIT](LICENSE)

---

## 更新记录与 Star 趋势

| 日期 | 版本 | 更新要点 |
| --- | --- | --- |
| 2026-12-13 | `v1.3` | 新增非法律页硬性免责声明 `ERROR` 拦截（`HARD_DISCLAIMER`，法律页自动豁免），并扩展 `INTERNAL_LEAK` 拦截未填占位符与内部审校工具名泄露 |
| 2026-12-03 | `v1.2` | 新增页面元拒答、内部术语泄露、知识库禁令过载、逻辑撇清与立靶纠偏检测，支持 YAML frontmatter 跳过与区块豁免 |
| 2026-12-03 | `v1.1` | 新增跨平台自动探测安装器（Linux / macOS / Windows）、`--exclude-path` 与 5 平台 CI |
| 2026-12-03 | `v1.0` | 首次开源发布 `anti-defensive-copy` Skill、零依赖中英双语 CLI 与网页版快捷提示词 |

[![Star History Chart](https://api.star-history.com/svg?repos=yucben/anti-defensive-copy-skill&type=Date)](https://www.star-history.com/#yucben/anti-defensive-copy-skill&Date)
