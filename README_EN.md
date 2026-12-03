# Anti-Defensive Copy · Press-Release Copywriting Skill & Linter

**Eliminate AI defensive hedging, repeated disclaimers, and legalistic fluff from customer-facing copy — zero-dependency Agent Skill + CLI linter (EN + ZH).**

[中文 README](README.md) · [SKILL.md](skills/anti-defensive-copy/SKILL.md) · [CLI Linter](skills/anti-defensive-copy/scripts/check_defensive_copy.py) · [English Quick Prompt](prompts/quick-prompt-en.txt)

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
2. **Zero-Dependency Python 3 CLI (`check-defensive-copy`)**: scans local files, directories, `--stdin`, live URLs, and XML sitemaps. High-confidence **ERROR** gates block repeated disclaimers, legalistic headings/prompts, and same-clause fact dilution, while automatically exempting `privacy`/`terms`/`legal` pages and hidden DOM blobs.

---

## Before & After

| Failure Mode | Defensive Copy | Press-Release Copy |
| --- | --- | --- |
| Repeated caveats | Repeating "confirmed in writing" in every section <!-- defensive-copy-ignore --> | State default terms in body; place one commercial note at the end |
| Legalistic prompt | "Your selection is not a binding commitment." <!-- defensive-copy-ignore --> | "Submit your brief and an engineer responds with a production plan within 1 business day." |
| Diluted hard fact | "We strive to offer approximately 10 million units of relatively stable capacity." <!-- defensive-copy-ignore --> | "10 million units annual capacity across 12 automated lines." |
| Hollow fluff | "Comprehensive, robust, seamless quality control" <!-- defensive-copy-ignore --> | "Incoming material checks, in-line sampling, 3-stage leak tests, and 24-month batch retention." |

---

## Quick Start

### Option 1: Send the Repo URL Directly to Your Agent (Recommended)

Paste this message into **Antigravity / Claude Code / Codex / Cursor** to install both the Skill and the global `check-defensive-copy` CLI automatically:

```text
Install this Skill and its global CLI linter for me: https://github.com/yucben/anti-defensive-copy-skill
```

Or install the Skill only:

```text
Install this Skill: https://github.com/yucben/anti-defensive-copy-skill
```

### Option 2: Copy-Paste Prompt (No Agent Tool Required)

Paste [`prompts/quick-prompt-en.txt`](prompts/quick-prompt-en.txt) ([中文](prompts/quick-prompt-zh.txt)) at the start of any web chat session.

<details>
<summary>Option 3: Manual Clone & Symlink (Optional)</summary>

```bash
git clone https://github.com/yucben/anti-defensive-copy-skill.git
cd anti-defensive-copy-skill

ln -s "$(pwd)/skills/anti-defensive-copy" ~/.agents/skills/anti-defensive-copy
ln -s "$(pwd)/skills/anti-defensive-copy" ~/.claude/skills/anti-defensive-copy
ln -s "$(pwd)/skills/anti-defensive-copy" ~/.codex/skills/anti-defensive-copy

# Global CLI (Python 3.10+, stdlib only)
chmod +x skills/anti-defensive-copy/scripts/check_defensive_copy.py
ln -s "$(pwd)/skills/anti-defensive-copy/scripts/check_defensive_copy.py" ~/.local/bin/check-defensive-copy
```

</details>

---

## CLI Usage

```bash
# Scan files or directories
check-defensive-copy path/to/article.md docs/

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
  - `REPEAT_DISCLAIMER`: same disclaimer theme repeated ≥ 2 times on one page (1 legal/commercial note passes; repetition fails).
  - `HERO_DEFENSIVE`: disclaimer or legalistic negation inside `<h1>`/`<h2>`, Markdown `#`/`##`, or short UI/form prompt.
  - `FACT_DILUTION`: hedging modifier in the same clause as a verified fact (never crosses commas, respects thousands separators, skips FAQ questions).
- **WARNING (advisory; fail with `--strict`)**:
  - `CYA_HEDGE`, `COMPLIANCE_TONE`, `PREEMPT_DEFENSE`, and `SOFTENER_DENSITY`.
- **Inline opt-out**: add `<!-- defensive-copy-ignore -->` on any line containing required verbatim legal text or negative examples.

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
