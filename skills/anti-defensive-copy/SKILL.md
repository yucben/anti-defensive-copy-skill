---
name: anti-defensive-copy
description: >-
  Write, rewrite, or audit customer-facing copy (websites, B2B/product pages,
  guides, FAQs, landing pages, forms) and AI/GEO writing knowledge bases with
  press-release clarity instead of AI defensive hedging. Use when drafting
  public copy, cleaning repeated disclaimers, page meta-refusals, or leaked
  review jargon, or decoupling a writing knowledge base from compliance rules.
---

# Anti-Defensive Copy (The Press-Release Principle)

Customer-facing copy is a **product launch**, not a legal defense brief or an internal audit log. Lead with the strongest verified advantage, state confirmed facts directly, and keep real commercial or regulatory boundaries in one clean home.

When designing or auditing **GEO/RAG writing knowledge bases**, **multi-FAQ libraries**, or running a **deep semantic audit** beyond regex rules, read [`references/semantic-and-kb-audit.md`](references/semantic-and-kb-audit.md).

## Workflow (Two-Pass Edit + Two-Layer Gate)

1. **Lock the fact sheet before writing**: list verified figures, certifications, lead times, workflows, and real constraints from the source of truth. State every verified item as a **direct claim** in plain subject-verb-object form. Require only proof fields that actually exist in the fact sheet so drafting never invents metrics or falls back to vague placeholders.
2. **Draft in operator voice (Pass 1 — isolated from redline lists)**: write as an experienced founder, factory director, or product lead speaking directly to a serious buyer. Keep long negative prohibition tables and banned-word lists **out** of Pass 1 drafting context to prevent Pink Elephant hedging.
   - Open with the buyer's problem, concrete edge, and verifiable proof; answer the question asked before noting scope.
   - Replace vague promises with concrete steps, specs, SLAs, or verification proof (e.g., replace "committed to reliability" with "99.95% measured uptime over 12 months and daily off-site backups").
   - Frame non-default conditions as clear scope ("Standard accounts start immediately; enterprise SSO deploys within 5 business days.") and availability ("Custom enterprise pricing provided on brief") rather than page meta-refusals.
   - End on the buyer's strongest takeaway and concrete next step.
3. **Apply minimal compliance trim (Pass 2 — separate from drafting)**: inspect for genuine statutory or factual overreach (e.g., "100% guaranteed approval", "zero defects").
   - Fix overreach by naming the real test, standard, or workflow—never by adding hedging adverbs ("typically", "relatively") or inline parenthetical disclaimers mid-sentence.
   - Separate **statutory redlines** from **reviewer conservatism bias**: when another model flags a verified, properly cited fact as "too bold", keep the fact and discard the unnecessary hedge.
4. **Consolidate boundaries (`single-home boundary`)**:
   - Place each necessary commercial or regulatory disclosure **once** in its proper home: a footnote, spec table note, dedicated FAQ entry, or legal page.
   - State a non-claim only where the buyer asks that question—never volunteer unasked disclaimers across unrelated Q&As.
   - Keep Hero headlines, H1/H2 headings, opening paragraphs, form helper text, and CTA buttons free of disclaimers, page meta-refusals, and internal review language.
5. **Run two-layer verification**:
   - **Layer 1 (Deterministic CLI gate)**: run `check-defensive-copy` (or `python3 <skill-dir>/scripts/check_defensive_copy.py`; run `--help` for flags) on every drafted or edited file, `--stdin`, or target URL. Fix **every `ERROR`** (`REPEAT_DISCLAIMER` — including ≥ 2 `META_REFUSAL` hits on one page — `HERO_DEFENSIVE`, `HARD_DISCLAIMER`, `FACT_DILUTION`) until exit code is `0`, and audit every `WARNING` (`CYA_HEDGE`, `COMPLIANCE_TONE`, `META_REFUSAL`, `INTERNAL_LEAK`, `PREEMPT_DEFENSE`, `NEGATION_REFRAME`, `PROHIBITION_OVERLOAD`, `SOFTENER_DENSITY`, `UNTERMINATED_IGNORE_BLOCK`).
   - **Layer 2 (Semantic audit for high-stakes copy, FAQ sets, or KBs)**: scripts cannot catch unsolicited self-defense, refusal-first openings, hollow tables, or subtle compliance anxiety. Follow [`references/semantic-and-kb-audit.md`](references/semantic-and-kb-audit.md) to run a tiered read-only review (`P0` vs `P1/P2`).

## Core Rewrite Patterns

| Pattern | Defensive Copy (Rewrite This) | Press-Release Copy (Write This) |
| --- | --- | --- |
| Inline caveat repeat | Repeating "confirmed in writing" or "以最终书面确认为准" in every pricing tier | State standard terms in the body; put one custom-scope note at the end |
| Page meta-refusal | "This page does not lock timelines" / "本页不写死具体上线周期" | "Standard plans start immediately; enterprise onboarding finishes in 5 business days." |
| Internal review leak | "The owner-confirmed wording..." / "以下数字已由负责人确认可公开" | State the verified metric, audit report, or workflow directly |
| Refusal-first Q&A | Opening a pricing FAQ with "We cannot disclose past client names" | Open with the inputs needed for a custom quote; keep NDA terms in the NDA FAQ |
| Logical distancing & reframing | "该基准只能说明测试表现，不能证明实际速度；更准确地说，它不是最快，而是更稳" | "10 万行 CSV 导入实测 1.8 秒，断网自动断点续传。" |
| Legalistic form prompt | "您提交预约不构成服务承诺，需待评估。" | "提交后，产品顾问会在 1 个工作日内联系你安排 15 分钟演示。" |
| Softened hard fact | "我们致力于提供大约 99.9% 左右的相对稳定可用性" | "过去 12 个月在线率 99.95%，实时状态页公开可查。" |
| Vague guarantee | "全方位保障数据安全 / comprehensive robust security" | "传输与存储双端 AES-256 加密、每日异地备份，通过 SOC 2 Type II 审计。" |

## Self-Check Before Delivery

Every drafted or edited artifact is done only when all of the following hold:

- Every opening answers the buyer's actual question with concrete proof before stating scope or exceptions.
- Every verified fact is stated directly without same-clause softening modifiers or mid-sentence parenthetical disclaimers.
- Each necessary legal or commercial disclosure or non-claim lives in one proper home—zero repetition across body sections, zero unprompted volunteering across unrelated FAQs, and zero Hero/CTA/form legal framing.
- Zero leaked internal review instructions, self-justification slogans, or page meta-refusals remain in customer-facing text.
- `check-defensive-copy` exits `0` (**0 `ERROR`s**) on the final text, every remaining `WARNING` has been audited, and high-stakes FAQ sets or writing KBs have passed a Layer 2 semantic audit.
