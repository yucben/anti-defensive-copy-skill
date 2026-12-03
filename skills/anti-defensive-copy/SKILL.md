---
name: anti-defensive-copy
description: >-
  Write, rewrite, or audit customer-facing copy (websites, B2B/product pages,
  guides, landing pages, forms, and public announcements) with press-release
  clarity instead of AI defensive hedging. Use when drafting public copy,
  removing repeated disclaimers, legalistic tone, or corporate fluff, or
  auditing existing pages and articles for AI defensive phrasing.
---

# Anti-Defensive Copy (The Press-Release Principle)

Customer-facing copy is a **product launch**, not a legal defense brief or an internal status log. Lead with the strongest verified advantage, state confirmed facts directly, and keep real commercial or regulatory boundaries in one clean home.

## Workflow (Two-Pass Edit)

1. **Lock the fact sheet before writing**: list verified figures, certifications, lead times, processes, and real constraints from the source of truth. Treat every verified item as a **direct claim**—state it in plain subject-verb-object form with zero softening adjectives.
2. **Draft in operator voice (Pass 1)**: write as an experienced founder, factory director, or product lead speaking directly to a serious buyer.
   - Open with the buyer's problem, your concrete edge, and verifiable proof.
   - Replace vague promises with concrete steps, specs, SLAs, or inspection checkpoints (e.g., replace "committed to quality" with "3-stage inspection and 24-month batch retention").
   - Frame non-default conditions as clear scope, never as apologies or self-doubt ("Standard sampling ships in 7–10 days. Custom tooling schedules separately.").
   - End on the buyer's strongest takeaway and next step; keep closings assertive rather than retreating into caveats.
3. **Apply minimal compliance trim (Pass 2)**: inspect for genuinely overreaching claims (e.g., "100% guaranteed approval", "zero defects"). Fix an overreach by naming the actual test, standard, or workflow—not by injecting hedging adverbs ("typically", "relatively", "subject to").
4. **Consolidate boundaries (`single-home boundary`)**:
   - Place each necessary commercial or regulatory disclosure **once** in its proper home: a footnote, spec table note, FAQ entry, or dedicated legal/compliance section.
   - Keep Hero headlines, H1/H2 headings, opening paragraphs, form helper text, and CTA buttons free of disclaimers and negative legal framing.
5. **Run the automated gate and resolve findings**:
   - Run `check-defensive-copy` (or `python3 <skill-dir>/scripts/check_defensive_copy.py` / `python <skill-dir>\scripts\check_defensive_copy.py` on Windows or when not on `PATH`; run `--help` for all flags) on every drafted or edited file, `--stdin`, or target URL.
   - Fix **every `ERROR`** (repeated disclaimer across the same page, defensive/legalistic copy in Hero/heading/short UI prompt, or same-clause dilution of a hard fact) until the script exits `0`.
   - Review every `WARNING` (single inline hedge, legalistic negation, pre-emptive meta-discourse, softener density): rewrite any instance that weakens conviction, and explicitly keep only disclosures required by law or buyer clarity.

## Core Rewrite Patterns

| Pattern | Defensive Copy (Rewrite This) | Press-Release Copy (Write This) |
| --- | --- | --- |
| Inline caveat repeat | Repeating "confirmed in writing" or "视具体情况而定" in every section | State default terms in the body; put one commercial note at the end |
| Legalistic form prompt | "您的选择不构成服务承诺，需待评估。" | "提交后，工程师会结合你的需求在 1 个工作日内给出评估方案。" |
| Softened hard fact | "我们致力于提供大约 1,000 万件左右的相对稳定年产能" | "年产能 1,000 万件，12 条自动化产线稳定交付。" |
| Pre-emptive apology | "虽然我们不打价格战，但致力于提供综合服务" | "专注合规出口与长期复购客户，全流程批次可追溯。" |
| Vague guarantee | "全面保障产品品质 / comprehensive robust QC" | "来料检验、在线抽检与出厂全检三道关卡，留样可追溯。" |

## Self-Check Before Delivery

Every drafted or edited artifact is done only when all of the following hold:

- The opening establishes buyer value and concrete proof before mentioning scope or exceptions.
- Every verified fact is stated directly without softening modifiers in the same clause.
- Each necessary legal or commercial disclaimer appears at most once per page, placed in a footnote, FAQ, or dedicated compliance block—never repeated across body sections or placed in Hero/CTA/form prompts.
- Every adjective and framing phrase earns its place; cutting it would lose concrete meaning.
- `check-defensive-copy` passes with **0 `ERROR`s** on the final text, and every remaining `WARNING` (if any) has been deliberately audited.
