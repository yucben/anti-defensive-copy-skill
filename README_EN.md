# Anti-Defensive Copy · Stop AI From Writing Copy Like a Legal Brief

**Make every piece of AI-assisted public copy—articles, social posts, product pages, websites, proposals, emails, and FAQs—read like a clear product launch instead of a wall of disclaimers.**

[中文 README](README.md) · [Web Chat Quick Prompt](prompts/quick-prompt-en.txt) · [SKILL.md](skills/anti-defensive-copy/SKILL.md) · [CLI Linter](skills/anti-defensive-copy/scripts/check_defensive_copy.py)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/yucben/anti-defensive-copy-skill?style=flat-square&logo=github)](https://github.com/yucben/anti-defensive-copy-skill/stargazers)
[![CI Status](https://img.shields.io/github/actions/workflow/status/yucben/anti-defensive-copy-skill/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/yucben/anti-defensive-copy-skill/actions/workflows/ci.yml)

---

## What It Fixes (In 5 Seconds)

LLMs love hedging—repeating legal disclaimers, diluting verified metrics, and turning simple CTAs into courtroom warnings. This repo fixes it in two layers: **the Press-Release Principle** upstream + a **zero-dependency EN/ZH CLI linter** downstream.

| Common AI Habit | Before (Defensive Copy) | After (Press-Release Copy) |
| --- | --- | --- |
| Diluted hard fact | "We strive to offer approximately 99.9% relatively stable uptime." <!-- defensive-copy-ignore --> | "99.95% measured uptime over the past 12 months on our public status page." |
| Legalistic CTA / form | "Submitting this form is not a binding service commitment." <!-- defensive-copy-ignore --> | "Submit your details and a specialist replies within 1 business day to book a 15-minute demo." |
| Repeated caveats | Repeating "subject to written confirmation" under every pricing tier <!-- defensive-copy-ignore --> | State standard pricing in the table; place one custom-plan note at the bottom |
| Logical distancing | "Benchmarks only show lab speed and cannot prove real-world gains; it's not a shortcut, but a steadier workflow." <!-- defensive-copy-ignore --> | "Imports 100k CSV rows in 1.8 seconds with automatic resume on reconnect." |
| Hollow buzzwords | "Comprehensive, robust, seamless data security" <!-- defensive-copy-ignore --> | "AES-256 encryption at rest, daily off-site backups, and annual SOC 2 Type II audits." |

---

## Quick Start (10 Seconds)

### Option 1: Send One Sentence to Your Coding Agent (Recommended)

Paste this into **Claude Code / Codex / Cursor / Antigravity**. Your agent clones the repo, detects your OS (Linux / macOS / Windows, Python 3.9+, zero dependencies), and sets up both the Skill and CLI:

```text
Install this Skill and its CLI linter for me: https://github.com/yucben/anti-defensive-copy-skill
```

> Want it in one project only? Say: `Install this Skill into the current project only: https://github.com/yucben/anti-defensive-copy-skill`.

### Option 2: Web Chat Copy-Paste (No Install Needed)

Open [`prompts/quick-prompt-en.txt`](prompts/quick-prompt-en.txt) ([中文](prompts/quick-prompt-zh.txt)) and paste it at the start of any ChatGPT, Claude, Gemini, or DeepSeek conversation.

<details>
<summary>Option 3: Manual CLI Install (Optional)</summary>

```bash
git clone https://github.com/yucben/anti-defensive-copy-skill.git
cd anti-defensive-copy-skill

# Read-only compatibility check (touches nothing)
python3 scripts/install.py --check

# Auto-detect agent directories and install
python3 scripts/install.py

# Or install into one project only
python3 scripts/install.py --scope project --project-dir /path/to/your-project
```

> On Windows, replace `python3` with `python` or `py -3`.

</details>

---

## One-Line CLI Audit

Prompting alone drifts in long conversations, so the repo ships a zero-dependency EN/ZH CLI that scans local drafts, folders, stdin pipes, and live URLs:

```bash
# 1. Scan a draft or an entire folder
check-defensive-copy draft.md docs/

# 2. Audit a live webpage or full XML sitemap
check-defensive-copy --url https://example.com/about/
check-defensive-copy --sitemap https://example.com/sitemap.xml --warn-only

# 3. Pipe drafted copy in automated self-check loops
cat draft.md | check-defensive-copy --stdin --format json

# 4. Protect specific verified metrics from same-clause hedging
check-defensive-copy landing.md --fact "99.95% SLA"
```

- **`ERROR` (blocks by default, exit `1`)**: hard legalistic disclaimers on non-legal pages, repeated caveats, defensive headings/form prompts, and diluted hard facts.
- **`WARNING` (advisory; blocks with `--strict`)**: logical distancing, leftover placeholders, leaked review jargon, and high buzzword density.
- **Zero false positives on legal pages**: `privacy` / `terms` / `legal` pages and Markdown YAML frontmatter are skipped automatically; add `<!-- defensive-copy-ignore -->` to skip any documented example line.

<details>
<summary>Full Rule Codes, Block Ignores & Local Tests</summary>

- **ERROR codes**: `HARD_DISCLAIMER` (non-endorsement / non-commitment legalisms like `does not constitute/imply ... approval/endorsement/warranty`), `REPEAT_DISCLAIMER` (same disclaimer or meta-refusal theme ≥ 2x), `HERO_DEFENSIVE` (headings or short UI prompts), and `FACT_DILUTION` (same-clause hedging on verified facts). <!-- defensive-copy-ignore -->
- **WARNING codes**: `CYA_HEDGE`, `COMPLIANCE_TONE`, `META_REFUSAL`, `INTERNAL_LEAK` (leftover `TODO:`/`TBD:`/CN placeholders and internal review tool mentions), `PREEMPT_DEFENSE`, `NEGATION_REFRAME`, `PROHIBITION_OVERLOAD` (Pink Elephant prohibition overload in writing KBs), and `SOFTENER_DENSITY`. <!-- defensive-copy-ignore -->
- **Block opt-outs**: wrap example sections with `<!-- defensive-copy-ignore-start -->` and `<!-- defensive-copy-ignore-end -->`.
- **Deep KB & FAQ audits**: see [`semantic-and-kb-audit.md`](skills/anti-defensive-copy/references/semantic-and-kb-audit.md).
- **Run unit tests**:

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```

</details>

---

## Credits

Inspired by the academic "Press-Release Principle" in [Adkid-Zephyr/anti-defensive-writing-Skill](https://github.com/Adkid-Zephyr/anti-defensive-writing-Skill) (MIT), independently redesigned for **all public & customer-facing copy** (articles, social posts, product pages, websites, proposals, and FAQs) with a deterministic EN/ZH CLI linter, automatic legal-page exemption, and cross-platform installer.

## License

[MIT](LICENSE)

---

## Release Updates & Star History

| Date | Version | Highlights |
| --- | --- | --- |
| 2026-12-13 | `v1.3` | Added `HARD_DISCLAIMER` (`ERROR` on non-legal pages while keeping legal pages exempt) and expanded `INTERNAL_LEAK` to catch unresolved placeholders and internal review tool leaks |
| 2026-12-03 | `v1.2` | Added `META_REFUSAL`, `INTERNAL_LEAK`, `PROHIBITION_OVERLOAD`, logical-distancing checks, `NEGATION_REFRAME`, YAML frontmatter skipping, and block ignore markers |
| 2026-12-03 | `v1.1` | Added cross-OS auto-detecting installer (Linux / macOS / Windows), `--exclude-path`, and 5-target GitHub Actions CI matrix |
| 2026-12-03 | `v1.0` | Initial MIT release of the `anti-defensive-copy` Skill, zero-dependency EN/ZH CLI, and web chat quick prompts |

[![Star History Chart](https://api.star-history.com/svg?repos=yucben/anti-defensive-copy-skill&type=Date)](https://www.star-history.com/#yucben/anti-defensive-copy-skill&Date)
