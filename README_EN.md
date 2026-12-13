# Anti-Defensive Copy · Press-Release Copywriting Skill & Linter

**Eliminate AI defensive hedging, repeated disclaimers, and legalistic fluff from customer-facing copy — zero-dependency Agent Skill + CLI linter (EN + ZH).**

[中文 README](README.md) · [SKILL.md](skills/anti-defensive-copy/SKILL.md) · [KB & Semantic Audit Guide](skills/anti-defensive-copy/references/semantic-and-kb-audit.md) · [CLI Linter](skills/anti-defensive-copy/scripts/check_defensive_copy.py) · [English Quick Prompt](prompts/quick-prompt-en.txt)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## The Problem

AI-drafted websites, B2B product pages, buyer guides, and form prompts routinely suffer from **AI Defensive Copy**:

- Repeating *"confirmed in writing"* or *"subject to confirmation"* eight times in a single article; <!-- defensive-copy-ignore -->
- Turning helpful form helper text into courtroom disclaimers;
- Diluting verified numbers and certifications with *"approximately"*, *"typically"*, or *"committed to"*; <!-- defensive-copy-ignore -->
- Piling up hollow adjectives (*"robust"*, *"seamless"*, *"comprehensive"*, *"end-to-end"*) instead of naming real steps and specs. <!-- defensive-copy-ignore -->

This repository pairs two layers:

1. **Agent Skill (upstream writing discipline)**: locks verified facts first, writes in direct operator voice, replaces vague promises with concrete checkpoints, and consolidates required boundaries into one footnote or FAQ entry.
2. **Zero-Dependency Python 3 CLI (`check-defensive-copy`)**: scans local files, directories, `--stdin`, live URLs, and XML sitemaps. High-confidence **ERROR** gates block repeated disclaimers, legalistic headings/prompts, hard non-endorsement disclaimers, and same-clause fact dilution, while automatically exempting `privacy`/`terms`/`legal` pages and hidden DOM blobs. <!-- defensive-copy-ignore -->

---

## Before & After

| Failure Mode | Defensive Copy | Press-Release Copy |
| --- | --- | --- |
| Repeated caveats | Repeating "subject to written confirmation" under every pricing tier <!-- defensive-copy-ignore --> | State standard pricing in the table; place one custom-plan note at the bottom |
| Page meta-refusal | "This page does not lock onboarding timelines." <!-- defensive-copy-ignore --> | "Self-serve accounts start immediately; enterprise SSO deploys within 5 business days." |
| Legalistic prompt | "Submitting this form is not a binding service commitment." <!-- defensive-copy-ignore --> | "Submit your details and a specialist replies within 1 business day to book a 15-minute demo." |
| Diluted hard fact | "We strive to offer approximately 99.9% relatively stable uptime." <!-- defensive-copy-ignore --> | "99.95% measured uptime over the past 12 months on our public status page." |
| Logical distancing & reframing | "Benchmarks only show lab speed and cannot prove real-world gains; it's not a shortcut, but a steadier workflow." <!-- defensive-copy-ignore --> | "Imports 100k CSV rows in 1.8 seconds with automatic resume on reconnect." |
| Hollow fluff | "Comprehensive, robust, seamless data security" <!-- defensive-copy-ignore --> | "AES-256 encryption at rest, daily off-site backups, and annual SOC 2 Type II audits." |

---

## Quick Start

### Option 1: Send the Repo URL Directly to Your Agent (Recommended)

Paste this message into **Antigravity / Claude Code / Codex / Cursor**. Your agent will clone the repo, run `scripts/install.py` to auto-detect your OS (Linux / macOS / Windows, Python 3.9+, stdlib only) and installed agent directories, and verify the CLI:

```text
Install this Skill and its CLI linter for me: https://github.com/yucben/anti-defensive-copy-skill
```

Or install into a single project only:

```text
Install this Skill into the current project only: https://github.com/yucben/anti-defensive-copy-skill
```

### Option 2: Copy-Paste Prompt (No Agent Tool Required)

Paste [`prompts/quick-prompt-en.txt`](prompts/quick-prompt-en.txt) ([中文](prompts/quick-prompt-zh.txt)) at the start of any web chat session.

<details>
<summary>Option 3: Cross-Platform CLI Installer & Compatibility Check (Optional)</summary>

```bash
git clone https://github.com/yucben/anti-defensive-copy-skill.git
cd anti-defensive-copy-skill

# Read-only compatibility check (OS, Python >= 3.9, detected agent dirs, CLI self-test)
python3 scripts/install.py --check

# Auto-detect agent dirs and install (symlinks on Linux/macOS; safe copy + .cmd shim on Windows)
python3 scripts/install.py

# Or install into one project only
python3 scripts/install.py --scope project --project-dir /path/to/your-project
```

> On Windows, replace `python3` with `python` or `py -3`.

</details>

---

## CLI Usage

```bash
# Scan files or directories (exclude archive or legacy paths as needed)
check-defensive-copy path/to/article.md docs/ --exclude-path docs/archive

# Pipe drafted copy from stdin (JSON output for AI self-repair loops)
cat draft.md | check-defensive-copy --stdin --format json

# Audit live pages or a full sitemap
check-defensive-copy --url https://example.com/about/
check-defensive-copy --sitemap https://example.com/sitemap.xml --exclude-url /products/ --warn-only

# Protect domain-specific verified facts from same-clause hedging
check-defensive-copy landing.md --fact "Class 100,000" --fact "99.95% SLA"
```

### Rule Tiers

- **ERROR (exits `1` by default)**:
  - `REPEAT_DISCLAIMER`: same disclaimer or page meta-refusal theme repeated ≥ 2 times on one page.
  - `HERO_DEFENSIVE`: disclaimer, legalistic negation, page meta-refusal, or internal review leak inside `<h1>`/`<h2>`, Markdown `#`/`##`, or short UI/form prompt.
  - `HARD_DISCLAIMER`: legalistic non-endorsement / non-commitment disclaimers on non-legal commercial pages (e.g. `does not constitute/imply ... approval/endorsement/warranty`, `不构成…批准/认证/背书/承诺`; `privacy/terms/legal` pages remain exempt). <!-- defensive-copy-ignore -->
  - `FACT_DILUTION`: hedging modifier in the same clause as a verified fact (never crosses commas, respects thousands separators, skips FAQ questions).
- **WARNING (advisory; fail with `--strict`)**:
  - `CYA_HEDGE`, `COMPLIANCE_TONE` (including logical-distancing & evidence-downgrading disclaimers), `META_REFUSAL`, `INTERNAL_LEAK` (including unresolved `TODO:`/`TBD:`/CN placeholders and internal review tool mentions), `PREEMPT_DEFENSE`, `NEGATION_REFRAME` (repeated "not X, but Y" / `不是…而是…` ≥ 2x per page), `PROHIBITION_OVERLOAD` (flags Pink Elephant prohibition overload in writing KBs), and `SOFTENER_DENSITY`. <!-- defensive-copy-ignore -->
- **Opt-outs & zones**: leading Markdown YAML frontmatter is skipped automatically; use `<!-- defensive-copy-ignore -->` for single lines, or `<!-- defensive-copy-ignore-start -->` / `<!-- defensive-copy-ignore-end -->` around backend audit sections or documented examples.

---

## Tests

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```

---

## Credits

Inspired by the academic "Press-Release Principle" in [Adkid-Zephyr/anti-defensive-writing-Skill](https://github.com/Adkid-Zephyr/anti-defensive-writing-Skill) (MIT), independently redesigned for customer-facing websites, B2B/product copy, and forms with a deterministic EN/ZH CLI linter.

## License

[MIT](LICENSE)

---

## Star History & Release Updates

[![GitHub Stars](https://img.shields.io/github/stars/yucben/anti-defensive-copy-skill?style=flat-square&logo=github)](https://github.com/yucben/anti-defensive-copy-skill/stargazers)
[![CI Status](https://img.shields.io/github/actions/workflow/status/yucben/anti-defensive-copy-skill/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/yucben/anti-defensive-copy-skill/actions/workflows/ci.yml)
[![Last Commit](https://img.shields.io/github/last-commit/yucben/anti-defensive-copy-skill?style=flat-square)](https://github.com/yucben/anti-defensive-copy-skill/commits/main)
[![Commit Activity](https://img.shields.io/github/commit-activity/m/yucben/anti-defensive-copy-skill?style=flat-square)](https://github.com/yucben/anti-defensive-copy-skill/commits/main)
[![Releases](https://img.shields.io/github/v/release/yucben/anti-defensive-copy-skill?include_prereleases&style=flat-square)](https://github.com/yucben/anti-defensive-copy-skill/releases)

| Date | Milestone | Highlights |
| --- | --- | --- |
| 2026-12-13 | `v1.3` | Added `HARD_DISCLAIMER` (`ERROR` on non-legal pages for EN/ZH non-endorsement & non-commitment disclaimers while keeping legal pages exempt) and expanded `INTERNAL_LEAK` to catch unresolved `TODO:`/`TBD:`/CN placeholders and internal review tool leaks | <!-- defensive-copy-ignore -->
| 2026-12-03 | `v1.2` | Added `META_REFUSAL`, `INTERNAL_LEAK`, `PROHIBITION_OVERLOAD`, logical-distancing phrases, `NEGATION_REFRAME`, YAML frontmatter skipping, block ignore markers, and the KB & semantic audit guide |
| 2026-12-03 | `v1.1` | Added cross-OS auto-detecting installer (Linux / macOS / Windows), UTF-8 stdio handling, `--exclude-path`, and 5-target GitHub Actions CI matrix |
| 2026-12-03 | `v1.0` | Initial MIT release of the `anti-defensive-copy` Skill, zero-dependency EN/ZH `check-defensive-copy` CLI, and quick copy-paste prompts | <!-- defensive-copy-ignore -->

[![Star History Chart](https://api.star-history.com/svg?repos=yucben/anti-defensive-copy-skill&type=Date)](https://www.star-history.com/#yucben/anti-defensive-copy-skill&Date)
