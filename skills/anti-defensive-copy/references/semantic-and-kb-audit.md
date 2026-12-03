# Knowledge-Base Decoupling & Layer 2 Semantic Audit

Read this reference when designing or refactoring an **AI/GEO/RAG writing knowledge base**, or when running a **Layer 2 semantic audit** on multi-FAQ sets, B2B catalogs, and high-stakes pages after `check-defensive-copy` exits `0`.

## 1. Knowledge-Base & GEO Architecture (Prevent Upstream Poisoning)

A writing knowledge base that mixes buyer-facing facts with compliance warnings poisons every downstream article—even when the drafting prompt asks for confident copy.

- **Two-file decoupling (preferred)**:
  - **File 1 — Positive Writing KB** (the *only* file fed into Pass 1 drafting and RAG retrieval): verified facts, specs, certifications, lab metrics with exact report IDs, and direct buyer Q&As. Zero redline tables, zero banned-word lists, zero internal editorial notes.
  - **File 2 — Post-Draft Compliance Checklist** (loaded *only* in Pass 2 review or automated linting): statutory redlines, jurisdiction boundaries (e.g., cosmetics vs OTC drugs), and deterministic linter rules.
- **Single-file fallback** (when downstream tooling accepts only one file):
  - Add machine-readable YAML frontmatter (`rag_index: part1`, `backend_only_sections: [...]`) so retrieval pipelines index only the buyer-facing zone.
  - Wrap the backend Pass 2 audit section between standalone `<!-- defensive-copy-ignore-start -->` and `<!-- defensive-copy-ignore-end -->` lines so `check-defensive-copy` enforces strict standards on the public zone without false alarms on the checklist.
  - Explicitly split Pass 1 (style & fact rules) from Pass 2 (post-draft compliance checks) so prohibitions never enter drafting context.
- **Prevent Pink Elephant & Anti-Example Poisoning**:
  - Replace long banned-word enumerations (especially exotic terms absent from the product line) with positive replacement mappings and principle-level audit categories.
  - Never quote defensive counter-examples verbatim inside drafting rules (e.g., quoting `"confirmed in writing"` or `"我们不做……"` activates those exact templates via primacy/recency weight).
- **Prevent "No-Rice-Cooking" Rules**:
  - Every citation requirement in your rules must be backed by fields present in the fact sheet. Requiring "include sample size, test period, and lab conditions" when the fact sheet only stores a report ID forces models to hallucinate metrics or emit `"以原报告为准"` hedges.

## 2. Layer 2 Semantic Audit Rubric (What Regex Cannot See)

Deterministic scripts catch structural repeats and known phrases (`0 ERROR, 0 WARNING`), but subtle defensive writing still slips through. For high-stakes pages, multi-FAQ libraries, or writing KBs, run an **independent read-only semantic audit** (separate context/subagent) and tier every finding by real buyer impact:

### P0 — Always Fix (Hurts Buyer Trust, Conversion, or RAG Quality)

1. **Unsolicited non-claim spam**: volunteering a boundary the buyer never asked about across unrelated Q&As (e.g., repeating "does not replace medical treatment" in 7/7 product-spec answers when nobody asked about medical claims). Keep the boundary once in the exact FAQ where a buyer asks it.
2. **Refusal-first Q&A openings**: opening an answer by stating what you *do not* share or *cannot* promise before giving the actionable answer. Lead with what the buyer gets and what inputs move the project forward.
3. **Self-justification & compliance-anxiety slogans**: selling "we follow the rules / won't get fined / clean positioning / safe from inspection" instead of concrete verifiable proof (certifications, filing IDs, batch records, lab data).
4. **Leaked internal artifacts**: editorial notes inside tables (`对外引用时标注…`), internal review stamps (`owner-confirmed`), internal account handles, or compliance-glossary jargon (`internal product ledger / 产品台账`) leaked into buyer copy.
5. **Hollow tables and sections**: a section titled "Evaluation Timeline", "Pricing Structure", or "MOQ Guide" whose rows repeat "confirmed per project in writing" instead of listing real stage deliverables, cost drivers, or standard starting tiers.
6. **Mechanical compliance keyword stuffing**: stuffing generic `"正规 / 合规 / compliant"` into headings and opening clauses instead of specific searchable proof (`ISO 22716`, filing numbers, audit access, lab reports).

### P1 / P2 — Optional Polish (Propose Clearly, Never Force)

- **Double-hedged math or ranges**: adding `约` / `approximately` before a number that is already a range (`约 20–30 次`) or exact arithmetic (`80 ml ÷ 4 ml = 20 days`).
- **Academic distancing & reframing crutches**: repeatedly downgrading real evidence (`只能说明 / 不能证明 / 不能仅凭 / 不等同于`) or leaning on `"不是……而是……"` / `"更准确地说"` instead of direct affirmative statements.
- **Self-doubting qualifiers**: phrasing like `含公开的……证书` that subtly hints something is hidden; prefer `代表性持证含……`.
- **Promotional over-reassurance**: repeating the same reassurance phrase (e.g., `zero deposit / 零风险`) 2–3 times inside a single short answer.

## 3. Calibration: Anti-Over-Policing & Reviewer Bias

- **Protect genuine statutory disclosures**: never delete a legally required disclosure sitting cleanly in its single proper home, nor strip necessary regulatory distinctions (such as cosmetics vs medical/OTC pathways) when those topics are directly discussed.
- **Filter reviewer conservatism bias**: when using an external or cross-vendor LLM to audit copy, distinguish **actual statutory violations** from **model conservatism bias** (an LLM flagging fully cited clinical/lab metrics or assertive B2B positioning as "too aggressive" and pushing you back toward timid hedges). Keep verified facts intact.
- **Respect real domain terminology**: do not over-police accepted industry terms or honest operational ranges; present P1/P2 polish items separately so the author decides what to trim.
