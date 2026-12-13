#!/usr/bin/env python3
"""Low-false-positive checker for AI defensive copy (EN + ZH).

Designed for websites, B2B/product pages, guides, landing pages, forms,
public announcements, and GEO/RAG writing knowledge bases. Separates
high-confidence ERROR gates (repeated disclaimers on the same page,
defensive/legalistic wording in headings or short UI prompts, same-clause
dilution of hard facts) from softer WARNING signals (single hedges, page
meta-refusals, leaked internal review instructions, prohibition overload, and
softener density).
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import sys
from typing import Iterable, Literal
import urllib.error
import urllib.request

Severity = Literal["ERROR", "WARNING"]
Zone = Literal["BODY", "HERO_OR_HEADING", "EXEMPT_LEGAL"]

SKIP_DIRS = {
    ".git",
    "node_modules",
    "dist",
    "build",
    ".next",
    ".astro",
    "__pycache__",
    ".venv",
    "venv",
    "coverage",
}
SCAN_EXTS = {".md", ".mdx", ".txt", ".html", ".htm", ".astro", ".tsx", ".jsx", ".json"}
LEGAL_PATH_RE = re.compile(
    r"(?:^|[/\\._-])(privacy|terms|legal|cookie|cookies|license|disclaimer)(?:[/\\._-]|$)",
    re.IGNORECASE,
)
IGNORE_MARKER = "defensive-copy-ignore"
IGNORE_START_LINE_RE = re.compile(r"^<!--\s*defensive-copy-ignore-start\s*-->$")
IGNORE_END_LINE_RE = re.compile(r"^<!--\s*defensive-copy-ignore-end\s*-->$")
IGNORE_COMMENT_BLOCK_RE = re.compile(r"^\s*defensive-copy-ignore-(start|end)\s*$")
YAML_KEY_RE = re.compile(r"^[A-Za-z_][\w-]*\s*:")

META_REFUSAL_RE = re.compile(
    r"(?:本页不(?:写死?|锁定|承诺|公布|提供|公开)"
    r"|不在(?:网站|网页|本页|页面|FAQ|此处)(?:写死?|承诺|公布|公开|列出)"
    r"|此处不(?:公开|公布|列出)|暂不对外公开"
    r"|\b(?:this\s+page\s+does\s+not\s+(?:lock|fix|hardcode|publish|promise|guarantee)"
    r"|(?:is|are)\s+not\s+(?:fixed|locked|hardcoded|published)\s+on\s+this\s+page"
    r"|not\s+(?:as\s+)?a\s+blanket\s+(?:website\s+)?(?:promise|guarantee|quote)"
    r"|we\s+do\s+not\s+publish\s+(?:blanket|general|fixed|client)"
    r"|no\s+general\s+[^.,;\n]{1,32}\s+is\s+approved"
    r"|names?\s+are\s+not\s+published\s+here)\b)",
    re.IGNORECASE,
)

INTERNAL_LEAK_RE = re.compile(
    r"(?:(?:已由|经)负责人确认可公开"
    r"|(?:严禁|不得)对外(?:表述|宣称|使用|宣传)"
    r"|对外(?:引用|宣称|宣传)[^，。；\n]{0,8}?(?:须|必须|应|同步)(?:标注|限定|使用)"
    r"|(?:（|\()注[:：]\s*(?:严禁|不得|对外)"
    r"|下文不再逐条重复声明"
    r"|(?:定位清白|严守[^，。；\n]{0,12}边界|严分[^，。；\n]{0,12}边界|远离(?:违规)?(?:隐患|处罚)|避罚单|不怕查验)"
    r"|在本完整源文档之外"
    r"|【\s*[^】\n]{0,16}待(?:补充|填入|补齐|实测|核实|确认|完善|更新|填写|按实际|结合实际)[^】\n]{0,32}】"
    r"|(?:（|\()\s*[^）)\n]{0,24}(?:待(?:补充|填入|补齐|实测|核实)|需在发布前[^）)\n]{0,24}(?:补充|填入|补齐))[^）)\n]{0,30}(?:）|\))"
    r"|待(?:实测|验证|核实)(?:完成)?后(?:将)?(?:据实)?(?:补充|填入|补齐|更新)"
    r"|跨厂商(?:独立|只读)?审查"
    r"|\b(?:owner-confirmed|approved\s+for\s+public\s+(?:use|release)"
    r"|do\s+not\s+(?:claim|state|publish)\s+externally|for\s+internal\s+review\s+only"
    r"|check-defensive-copy)\b"
    r"|\b(?:TODO|TBD)\s*[:：])",
    re.IGNORECASE,
)

# Disclaimer themes: 1 mention in a page may be a legitimate compliance note;
# >= repeat_limit mentions of the same theme on one page => ERROR.
DISCLAIMER_THEMES: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "written_confirmation",
        re.compile(
            r"(?:\bconfirmed\s+(?:only\s+)?in\s+writing"
            r"|\bconfirm(?:ed)?(?:\s+(?:a\s+|each\s+|your\s+)?(?:project-specific\s+|order-specific\s+)?[^.,;\n]{0,36})?\s+in\s+writing"
            r"|\bwritten\s+(?:confirmation|agreement|project\s+agreement|quote\s+boundaries?)"
            r"|以最终(?:书面)?(?:确认|报价|合同|协议)?为准|以书面(?:项目)?(?:协议|确认|报价)?为准"
            r"|(?:逐(?:项目|单|项)|按项目)?书面(?:逐项)?确认|逐(?:项目|单|项)锁定"
            r"|具体以[^，。；]{0,12}合同为准)",
            re.IGNORECASE,
        ),
    ),
    (
        "regulatory_non_endorsement",
        re.compile(
            r"(?:(?:不构成|不代表|不等同于)\s*(?:FDA|CE|NMPA|监管机构)\s*的?(?:批准|认证|背书)"
            r"|\b(?:does\s+not\s+(?:constitute|imply)\s+(?:an?\s+)?|without\s+implying\s+(?:an?\s+)?|not\s+(?:an?\s+)?)(?:FDA|regulatory)\s+(?:approval|endorsement|certification)\b"
            r"|\bnot\s+FDA\s+approved\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "no_guarantee",
        re.compile(
            r"(?:不构成[^，。；]{0,16}(?:承诺|保证|要约)|does\s+not\s+(?:constitute|imply|guarantee)|not\s+a\s+guarantee|cannot\s+(?:be\s+)?guarantee[d]?)",
            re.IGNORECASE,
        ),
    ),
    (
        "scope_varies",
        re.compile(
            r"(?:视具体情况而定|视项目(?:需求|复杂度|规模|情况)?而定|因(?:项目|方案|市场|场景|客户)而异|具体(?:取决于|视)[^，。；]{1,16}"
            r"|subject\s+to\s+(?:final\s+|written\s+)?(?:confirmation|review|approval|change|availability|evaluation)"
            r"|depending\s+on\s+(?:specific\s+|project\s+|your\s+|the\s+)?(?:requirements|scope|complexity|needs)"
            r"|may\s+vary|case-by-case\s+basis)",
            re.IGNORECASE,
        ),
    ),
    ("meta_refusal", META_REFUSAL_RE),
)

CYA_HEDGE_RE = re.compile(
    r"(?:视具体情况而定|视项目(?:需求|复杂度|规模|情况)?而定|具体(?:取决于|以)[^，。；]{1,14}"
    r"|以最终(?:书面)?(?:确认|报价|合同|协议)?为准|以实际(?:情况|报价|生产|审核)?为准"
    r"|以(?:现行证书原件|药监局公开记录|官方公开记录)为准|仅供参考|因(?:项目|方案|市场|场景|客户)而异"
    r"|(?:逐(?:项目|单|项)|按项目)书面确认|逐(?:项目|单|项)锁定"
    r"|需根据[^，。；]{1,18}(?:确定|评估|确认|核定)"
    r"|\b(?:subject\s+to\s+(?:final\s+|written\s+)?(?:confirmation|review|approval|change|availability|evaluation)"
    r"|depending\s+on\s+(?:specific\s+|project\s+|your\s+|the\s+)?(?:requirements|scope|complexity|needs)"
    r"|may\s+vary|for\s+reference\s+only|where\s+applicable|as\s+applicable|case-by-case\s+basis"
    r"|confirmed\s+(?:only\s+)?in\s+writing"
    r"|confirm(?:ed)?(?:\s+(?:a\s+|each\s+|your\s+)?(?:project-specific\s+|order-specific\s+)?[^.,;\n]{0,36})?\s+in\s+writing)\b)",
    re.IGNORECASE,
)

HARD_LEGAL_DISCLAIMER_RE = re.compile(
    r"(?:不构成[^，。；！？,.;!?\n]{0,20}(?:承诺|保证|要约|批准|认证|背书)"
    r"|\bdoes\s+not\s+(?:constitute|imply)\s+(?!that\b|whether\b|if\b)"
    r"(?:(?:an?|any|official|formal|written|binding)\s+)?"
    r"(?:(?!that\b|whether\b|if\b)[A-Za-z0-9-]+(?:'s|’s)?\s+){0,3}"
    r"(?:approvals?|certifications?|endorsements?|warrant(?:y|ies)|guarantees?|commitments?)\b)",
    re.IGNORECASE,
)

COMPLIANCE_TONE_RE = re.compile(
    r"(?:不构成[^，。；！？,.;!?\n]{0,20}(?:承诺|保证|要约|批准|认证|背书)|不应(?:被)?视为|仅在(?:书面|正式)确认后"
    r"|不能(?:视为|当作|认定|断言|断定|推出|据此|证明|承诺)"
    r"|无法(?:证明|说明)|不足以(?:证明|说明)|只能(?:说明|证明)"
    r"|不能(?:仅凭|只凭|仅靠|只看|仅看|简单(?:地)?(?:把|将|认定|视为|归结|判断|划等号))"
    r"|(?:并)?(?:不代表|不等于|不等同于|不意味着|不保证)"
    r"|\b(?:does\s+not\s+(?:constitute|imply|guarantee|replace)|should\s+not\s+be\s+(?:treated|construed|taken|viewed)\s+as"
    r"|not\s+intended\s+to\s+(?:replace|substitute|guarantee)|is\s+not\s+a\s+binding|non-binding|cannot\s+(?:be\s+)?guarantee[d]?|not\s+a\s+guarantee)\b)",
    re.IGNORECASE,
)

PREEMPT_DEFENSE_RE = re.compile(
    r"(?:值得注意的是|需要说明的是|需要注意的是|更准确地说|严格来说|不必然|不可否认|众所周知|不仅[^，。；]{2,24}而且|一方面[^，。；]{2,24}另一方面|虽然[^，。；]{2,30}但(?:是)?"
    r"|\b(?:it\s+is\s+worth\s+noting|it\s+should\s+be\s+noted|more\s+accurately|having\s+said\s+that|not\s+only\s+.{3,60}?\s+but\s+also)\b)",
    re.IGNORECASE,
)

NEGATION_REFRAME_RE = re.compile(
    r"(?:(?:并)?不是[^，。；！？\n]{2,24}[，,]?\s*而是"
    r"|并非[^，。；！？\n]{2,24}[，,]?\s*而是"
    r"|\bit(?:'s|\s+is)\s+not\s+[^.,;!?\n]{2,40},?\s+but\s+(?:rather\s+)?)",
    re.IGNORECASE,
)

SOFTENER_RE = re.compile(
    r"(?:致力于|旨在|在一定程度上|相对稳定|努力提供|力求|有助于|有望|通常情况下|一般而言|大致|全链路|全方位|一站式(?!采购)"
    r"|\b(?:committed\s+to|strive(?:s)?\s+to|aim(?:s|ed)?\s+to|designed\s+to\s+help|to\s+a\s+certain\s+extent"
    r"|relatively\s+stable|generally\s+speaking|seamless(?:ly)?|comprehensive|robust|end-to-end|tailored\s+solutions?)\b)",
    re.IGNORECASE,
)

PROHIBITION_RE = re.compile(
    r"(?:严禁|绝不(?=宣称|承诺|使用|虚构|提及|宣传|夸大|保证)"
    r"|(?<![舍恨巴怪免顾要记由笑迫弹之])不得(?![不了超已而])"
    r"|禁止(?:使用|宣称|宣传|提及|表述|出现)"
    r"|\b(?:strictly\s+prohibited|must\s+not\s+(?:claim|state|use|mention)|never\s+(?:claim|state|promise))\b)",
    re.IGNORECASE,
)

# Universal hard-fact patterns; pass --fact for domain-specific claims.
DEFAULT_FACT_PATTERNS: tuple[str, ...] = (
    r"\bISO\s*\d{4,5}\b",
    r"\bSOC\s*2\b",
    r"\bGMPC\b",
    r"\bMOQ\b",
    r"\bSLA\b",
    r"\d+(?:,\d{3})*\s*(?:万[支台件套]|million\s+units)",
    r"\d+\s*[-–]\s*\d+\s*(?:天|工作日|小时|days?|weeks?|hours?)",
)

CLAUSE_SPLIT_RE = re.compile(r"(?:[，。；！？;!?\n]|(?<!\d)[,.](?!\d))+")
DILUTER_RE = re.compile(
    r"(?:大约|左右|(?<![一-龥])约(?=\s*\d)|通常|一般(?:为|是|在)?|视情况"
    r"|\b(?:approximately|around|about(?=\s+\d)|subject\s+to|typically|usually|estimated)\b)",
    re.IGNORECASE,
)
SHORT_UI_KEY_RE = re.compile(
    r'"(?:note|helper|hint|subtitle|tagline|hero|headline|title|cta|feasibilityNote|disclaimer|description)"\s*:\s*"([^"]{6,180})"',
    re.IGNORECASE,
)

_SKIP_HTML_TAGS = {"script", "style", "svg", "noscript", "template"}
_BLOCK_HTML_TAGS = {
    "p",
    "li",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "dt",
    "dd",
    "blockquote",
    "figcaption",
    "td",
    "th",
    "summary",
    "div",
    "section",
    "article",
    "button",
    "label",
}


@dataclass(frozen=True)
class Block:
    text: str
    is_hero: bool = False
    line: int | None = None


@dataclass(frozen=True)
class Finding:
    severity: Severity
    code: str
    match: str
    snippet: str
    line: int | None = None
    theme: str | None = None
    suggestion: str = ""


@dataclass(frozen=True)
class DocumentReport:
    source: str
    zone: Zone
    unit_count: int
    errors: int
    warnings: int
    findings: list[Finding]


def _snippet(text: str, start: int, end: int) -> str:
    left = max(0, start - 32)
    right = min(len(text), end + 40)
    prefix = "…" if left > 0 else ""
    suffix = "…" if right < len(text) else ""
    return f"{prefix}{text[left:right].strip()}{suffix}"


def _count_units(text: str) -> int:
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    latin_words = len(re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)?", text))
    return cjk + latin_words


class _VisibleBlockParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.skip_stack: list[str] = []
        self.in_main = False
        self.has_main = False
        self.hero_depth = 0
        self.main_blocks: list[Block] = []
        self.all_blocks: list[Block] = []
        self._buf: list[str] = []
        self._buf_is_hero = False
        self._ignored_comment = False
        self._in_ignore_block = False

    def _flush(self) -> None:
        if not self._buf:
            return
        text = re.sub(r"\s+", " ", "".join(self._buf)).strip()
        is_hero = self._buf_is_hero
        self._buf = []
        self._buf_is_hero = False
        if self._in_ignore_block:
            return
        if self._ignored_comment:
            self._ignored_comment = False
            return
        if len(text) < 6 or IGNORE_MARKER in text:
            return
        is_short_ui = is_hero or (len(text) <= 85 and ("不构成" in text or "not a guarantee" in text.lower()))
        blk = Block(text=text, is_hero=is_short_ui)
        self.all_blocks.append(blk)
        if self.in_main:
            self.main_blocks.append(blk)

    def handle_comment(self, data: str) -> None:
        m = IGNORE_COMMENT_BLOCK_RE.match(data)
        if m:
            self._flush()
            self._in_ignore_block = m.group(1) == "start"
        elif IGNORE_MARKER in data and not self._in_ignore_block:
            self._ignored_comment = True

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_names = {k.lower() for k, _ in attrs}
        if self.skip_stack:
            if t == self.skip_stack[-1]:
                self.skip_stack.append(t)
            return
        if t in _SKIP_HTML_TAGS or "hidden" in attr_names:
            self.skip_stack.append(t)
            return
        if t == "main":
            self._flush()
            self.in_main = True
            self.has_main = True
            return
        if t in _BLOCK_HTML_TAGS:
            self._flush()
        if t in ("h1", "h2"):
            self.hero_depth += 1

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if self.skip_stack:
            if t == self.skip_stack[-1]:
                self.skip_stack.pop()
            return
        if t in _BLOCK_HTML_TAGS:
            self._flush()
        if t in ("h1", "h2"):
            self.hero_depth = max(0, self.hero_depth - 1)
        if t == "main":
            self._flush()
            self.in_main = False

    def handle_data(self, data: str) -> None:
        if self.skip_stack or self._in_ignore_block or not data:
            return
        if not self._buf and self.hero_depth > 0:
            self._buf_is_hero = True
        self._buf.append(data)


def _extract_html_blocks(raw_html: str) -> tuple[list[Block], bool]:
    parser = _VisibleBlockParser()
    parser.feed(raw_html)
    parser.close()
    parser._flush()
    blocks = parser.main_blocks if parser.has_main else parser.all_blocks
    return blocks, parser._in_ignore_block


def _frontmatter_end_index(lines: list[str]) -> int:
    """Return the 0-based line index after leading YAML frontmatter, or 0 if none."""
    if not lines:
        return 0
    first = lines[0].lstrip("\ufeff").strip()
    if first != "---":
        return 0
    max_scan = min(len(lines), 200)
    saw_kv = False
    for idx in range(1, max_scan):
        stripped = lines[idx].strip()
        if stripped in ("---", "..."):
            return idx + 1 if saw_kv else 0
        if not stripped or stripped.startswith(("#", "- ")):
            continue
        if YAML_KEY_RE.match(stripped):
            saw_kv = True
            continue
        if lines[idx].startswith((" ", "\t")):
            continue
        return 0
    return 0


def _extract_markdown_blocks(raw_text: str) -> tuple[list[Block], bool]:
    lines = raw_text.splitlines()
    start_idx = _frontmatter_end_index(lines)
    blocks: list[Block] = []
    in_fence = False
    in_ignore_block = False
    for lineno, raw_line in enumerate(lines[start_idx:], start=start_idx + 1):
        stripped = raw_line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if IGNORE_START_LINE_RE.match(stripped):
            in_ignore_block = True
            continue
        if IGNORE_END_LINE_RE.match(stripped):
            in_ignore_block = False
            continue
        if in_ignore_block or not stripped or IGNORE_MARKER in stripped:
            continue
        heading_match = re.match(r"^(#{1,2})\s+(.+)$", stripped)
        if heading_match:
            blocks.append(Block(text=heading_match.group(2).strip(), is_hero=True, line=lineno))
            continue
        cleaned = re.sub(r"^[#>*\-+]+\s+", "", stripped)
        cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cleaned)
        if len(cleaned) >= 6:
            blocks.append(Block(text=cleaned, is_hero=False, line=lineno))
    return blocks, in_ignore_block


def _extract_json_blocks(raw_text: str) -> list[Block]:
    blocks: list[Block] = []
    for lineno, raw_line in enumerate(raw_text.splitlines(), start=1):
        if IGNORE_MARKER in raw_line:
            continue
        for m in SHORT_UI_KEY_RE.finditer(raw_line):
            val = m.group(1).strip()
            if len(val) >= 6:
                blocks.append(Block(text=val, is_hero=True, line=lineno))
    if blocks:
        return blocks
    try:
        parsed = json.loads(raw_text)
    except json.JSONDecodeError:
        md_blocks, _ = _extract_markdown_blocks(raw_text)
        return md_blocks

    def _walk(node: object) -> None:
        if isinstance(node, str) and len(node.strip()) >= 8 and IGNORE_MARKER not in node:
            blocks.append(Block(text=node.strip(), is_hero=False))
        elif isinstance(node, dict):
            for k, v in node.items():
                if isinstance(v, str) and len(v.strip()) >= 6 and IGNORE_MARKER not in v:
                    is_hero = bool(re.search(r"title|hero|headline|cta|note|helper|subtitle", str(k), re.IGNORECASE))
                    blocks.append(Block(text=v.strip(), is_hero=is_hero))
                else:
                    _walk(v)
        elif isinstance(node, list):
            for item in node:
                _walk(item)

    _walk(parsed)
    return blocks


def _extract_blocks_with_state(raw_text: str, source: str) -> tuple[list[Block], bool]:
    lower = source.lower()
    if lower.endswith((".md", ".mdx", ".txt")):
        return _extract_markdown_blocks(raw_text)
    if lower.endswith(".json"):
        return _extract_json_blocks(raw_text), False
    if (
        lower.endswith((".html", ".htm"))
        or lower.startswith(("http://", "https://"))
        or "<main" in raw_text.lower()
        or "<p>" in raw_text.lower()
    ):
        return _extract_html_blocks(raw_text)
    return _extract_markdown_blocks(raw_text)


def extract_blocks(raw_text: str, source: str) -> list[Block]:
    blocks, _ = _extract_blocks_with_state(raw_text, source)
    return blocks


def is_legal_source(source: str) -> bool:
    return bool(LEGAL_PATH_RE.search(source))


def analyze_text(
    raw_text: str,
    source: str,
    *,
    include_legal: bool = False,
    repeat_limit: int = 2,
    softener_min_hits: int = 4,
    softener_density_limit: float = 3.0,
    prohibition_min_hits: int = 6,
    reframe_min_hits: int = 2,
    extra_facts: Iterable[str] = (),
) -> DocumentReport:
    if not include_legal and is_legal_source(source):
        return DocumentReport(
            source=source,
            zone="EXEMPT_LEGAL",
            unit_count=0,
            errors=0,
            warnings=0,
            findings=[],
        )

    blocks, unterminated_ignore = _extract_blocks_with_state(raw_text, source)
    full_text = "\n".join(b.text for b in blocks)
    unit_count = _count_units(full_text)

    fact_patterns = list(DEFAULT_FACT_PATTERNS) + [re.escape(f) for f in extra_facts if f.strip()]
    fact_re = re.compile("|".join(f"(?:{p})" for p in fact_patterns), re.IGNORECASE)

    findings: list[Finding] = []
    seen_keys: set[tuple[str, str, str]] = set()
    theme_hits: dict[str, list[tuple[str, str, int | None]]] = defaultdict(list)
    softener_counts: Counter[str] = Counter()
    prohibition_counts: Counter[str] = Counter()
    reframe_hits: list[tuple[str, str, int | None]] = []

    def _add(f: Finding) -> None:
        key = (f.code, f.match.lower(), f.snippet)
        if key not in seen_keys:
            seen_keys.add(key)
            findings.append(f)

    for block in blocks:
        text = block.text
        for theme, pat in DISCLAIMER_THEMES:
            for m in pat.finditer(text):
                theme_hits[theme].append((m.group(0), _snippet(text, m.start(), m.end()), block.line))

        for m in CYA_HEDGE_RE.finditer(text):
            snip = _snippet(text, m.start(), m.end())
            if block.is_hero:
                _add(
                    Finding(
                        severity="ERROR",
                        code="HERO_DEFENSIVE",
                        match=m.group(0),
                        snippet=snip,
                        line=block.line,
                        suggestion="Remove disclaimer from heading/Hero/short prompt; move scope conditions to footnote or FAQ.",
                    )
                )
            else:
                _add(
                    Finding(
                        severity="WARNING",
                        code="CYA_HEDGE",
                        match=m.group(0),
                        snippet=snip,
                        line=block.line,
                        suggestion="State default terms directly in body; consolidate exceptions into one closing note.",
                    )
                )

        for m in COMPLIANCE_TONE_RE.finditer(text):
            snip = _snippet(text, m.start(), m.end())
            if block.is_hero:
                _add(
                    Finding(
                        severity="ERROR",
                        code="HERO_DEFENSIVE",
                        match=m.group(0),
                        snippet=snip,
                        line=block.line,
                        suggestion="Rewrite legalistic negative prompt into helpful operator language.",
                    )
                )
            elif HARD_LEGAL_DISCLAIMER_RE.match(text, m.start()):
                _add(
                    Finding(
                        severity="ERROR",
                        code="HARD_DISCLAIMER",
                        match=m.group(0),
                        snippet=snip,
                        line=block.line,
                        suggestion="Remove legalistic non-endorsement/non-commitment disclaimer from commercial copy; state concrete registration/process facts directly or move legal disclaimers to an exempt legal page.",
                    )
                )
            else:
                _add(
                    Finding(
                        severity="WARNING",
                        code="COMPLIANCE_TONE",
                        match=m.group(0),
                        snippet=snip,
                        line=block.line,
                        suggestion="Replace legalistic negation with concrete process or single compliance footnote.",
                    )
                )

        for m in META_REFUSAL_RE.finditer(text):
            snip = _snippet(text, m.start(), m.end())
            if block.is_hero:
                _add(
                    Finding(
                        severity="ERROR",
                        code="HERO_DEFENSIVE",
                        match=m.group(0),
                        snippet=snip,
                        line=block.line,
                        suggestion="Remove page meta-refusal from heading/Hero; state what you provide and how to request project terms.",
                    )
                )
            else:
                _add(
                    Finding(
                        severity="WARNING",
                        code="META_REFUSAL",
                        match=m.group(0),
                        snippet=snip,
                        line=block.line,
                        suggestion="Replace 'this page does not lock/publish' with positive scope ('provided with your project quote' / 'available on request').",
                    )
                )

        for m in INTERNAL_LEAK_RE.finditer(text):
            snip = _snippet(text, m.start(), m.end())
            if block.is_hero:
                _add(
                    Finding(
                        severity="ERROR",
                        code="HERO_DEFENSIVE",
                        match=m.group(0),
                        snippet=snip,
                        line=block.line,
                        suggestion="Remove internal compliance/review phrasing from customer-facing heading.",
                    )
                )
            else:
                _add(
                    Finding(
                        severity="WARNING",
                        code="INTERNAL_LEAK",
                        match=m.group(0),
                        snippet=snip,
                        line=block.line,
                        suggestion="Remove leaked internal review/editorial instruction or self-justification phrasing; state objective facts directly.",
                    )
                )

        for m in PREEMPT_DEFENSE_RE.finditer(text):
            _add(
                Finding(
                    severity="WARNING",
                    code="PREEMPT_DEFENSE",
                    match=m.group(0),
                    snippet=_snippet(text, m.start(), m.end()),
                    line=block.line,
                    suggestion="Cut AI meta-discourse or pre-emptive concession; lead directly with the claim.",
                )
            )

        for raw_clause in CLAUSE_SPLIT_RE.split(text):
            clause = raw_clause.strip()
            if not clause:
                continue
            pos = text.find(clause)
            trailing = text[pos + len(clause) : pos + len(clause) + 2] if pos >= 0 else ""
            if "?" in trailing or "？" in trailing or re.match(r"^(?:Q\d+|FAQ)[:：]", clause, re.IGNORECASE):
                continue
            fm = fact_re.search(clause)
            if not fm:
                continue
            dm = DILUTER_RE.search(clause)
            if dm:
                _add(
                    Finding(
                        severity="ERROR",
                        code="FACT_DILUTION",
                        match=f"{dm.group(0)} + {fm.group(0)}",
                        snippet=clause[:110],
                        line=block.line,
                        suggestion="State verified fact directly without hedging modifier in the same clause.",
                    )
                )

        for m in SOFTENER_RE.finditer(text):
            softener_counts[m.group(0).lower()] += 1

        for m in PROHIBITION_RE.finditer(text):
            prohibition_counts[m.group(0).lower()] += 1

        for m in NEGATION_REFRAME_RE.finditer(text):
            reframe_hits.append((m.group(0), _snippet(text, m.start(), m.end()), block.line))

    for theme, occurrences in theme_hits.items():
        unique_occ = []
        seen_occ: set[tuple[str, str]] = set()
        for match_text, snip, line in occurrences:
            if (match_text.lower(), snip) not in seen_occ:
                seen_occ.add((match_text.lower(), snip))
                unique_occ.append((match_text, snip, line))
        if len(unique_occ) >= repeat_limit:
            sample_match, sample_snip, sample_line = unique_occ[0]
            _add(
                Finding(
                    severity="ERROR",
                    code="REPEAT_DISCLAIMER",
                    theme=theme,
                    match=f"{theme} ({len(unique_occ)}x, e.g. '{sample_match}')",
                    snippet=sample_snip,
                    line=sample_line,
                    suggestion=f"Consolidate {len(unique_occ)} repeated '{theme}' disclaimers into at most 1 closing footnote or compliance note.",
                )
            )

    total_softeners = sum(softener_counts.values())
    density = (total_softeners / unit_count * 1000.0) if unit_count > 0 else 0.0
    if total_softeners >= softener_min_hits or (total_softeners >= 2 and density >= softener_density_limit):
        top_str = ", ".join(f"{k}({v}x)" for k, v in softener_counts.most_common(5))
        _add(
            Finding(
                severity="WARNING",
                code="SOFTENER_DENSITY",
                match=f"{total_softeners} softeners ({density:.2f}/1k)",
                snippet=top_str,
                suggestion="Replace generic fluff/softeners with concrete specs, numbers, or inspection steps.",
            )
        )

    total_prohibitions = sum(prohibition_counts.values())
    if total_prohibitions >= prohibition_min_hits:
        top_prohib = ", ".join(f"{k}({v}x)" for k, v in prohibition_counts.most_common(5))
        _add(
            Finding(
                severity="WARNING",
                code="PROHIBITION_OVERLOAD",
                match=f"{total_prohibitions} negative prohibitions",
                snippet=top_prohib,
                suggestion="High concentration of negative prohibitions triggers Pink Elephant defensiveness; move redlines out of drafting/RAG context into a separate post-draft checklist.",
            )
        )

    if len(reframe_hits) >= reframe_min_hits:
        sample_match, sample_snip, sample_line = reframe_hits[0]
        _add(
            Finding(
                severity="WARNING",
                code="NEGATION_REFRAME",
                match=f"{len(reframe_hits)}x negation reframing (e.g. '{sample_match}')",
                snippet=sample_snip,
                line=sample_line,
                suggestion="Repeated '不是…而是…' / 'not X, but Y' phrasing reads like defensive AI reframing; state what it IS directly.",
            )
        )

    if unterminated_ignore:
        _add(
            Finding(
                severity="WARNING",
                code="UNTERMINATED_IGNORE_BLOCK",
                match="defensive-copy-ignore-start without matching end",
                snippet="<!-- defensive-copy-ignore-start -->",
                suggestion="Close the block with a standalone <!-- defensive-copy-ignore-end --> line so trailing content is not silently skipped.",
            )
        )

    errors = sum(1 for f in findings if f.severity == "ERROR")
    warnings = sum(1 for f in findings if f.severity == "WARNING")
    return DocumentReport(
        source=source,
        zone="BODY",
        unit_count=unit_count,
        errors=errors,
        warnings=warnings,
        findings=findings,
    )


def _configure_stdio() -> None:
    """Force UTF-8 on Windows/non-UTF-8 consoles so CJK output never crashes."""
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def _matches_excluded_path(path: Path, patterns: Iterable[str]) -> bool:
    norm = path.as_posix().lower()
    for pat in patterns:
        needle = pat.replace("\\", "/").strip().lower()
        if needle and needle in norm:
            return True
    return False


def _iter_files(paths: Iterable[str], exclude_paths: Iterable[str] = ()) -> list[Path]:
    collected: list[Path] = []
    excludes = [p for p in exclude_paths if p.strip()]
    for raw in paths:
        p = Path(raw)
        if not p.exists():
            raise FileNotFoundError(f"Path not found: {raw}")
        if p.is_file():
            if not _matches_excluded_path(p, excludes):
                collected.append(p)
            continue
        for root, dirs, files in os.walk(p):
            dirs[:] = [
                d
                for d in dirs
                if d not in SKIP_DIRS and not _matches_excluded_path(Path(root) / d, excludes)
            ]
            for name in sorted(files):
                fp = Path(root) / name
                if (
                    fp.suffix.lower() in SCAN_EXTS
                    and ".min." not in name.lower()
                    and not _matches_excluded_path(fp, excludes)
                ):
                    collected.append(fp)
    return collected


def _fetch_url(url: str, timeout: float = 15.0) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "check-defensive-copy/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        charset = resp.headers.get_content_charset() or "utf-8"
        return resp.read().decode(charset, errors="replace")


def _parse_sitemap_urls(xml_text: str) -> list[str]:
    return re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml_text)


def _format_text(reports: list[DocumentReport]) -> str:
    lines: list[str] = []
    total_err = sum(r.errors for r in reports)
    total_warn = sum(r.warnings for r in reports)
    scanned = [r for r in reports if r.zone != "EXEMPT_LEGAL"]
    exempt = len(reports) - len(scanned)
    lines.append(
        f"Checked {len(scanned)} document(s) ({exempt} legal exempt): "
        f"{total_err} ERROR(s), {total_warn} WARNING(s)"
    )

    for rep in sorted(scanned, key=lambda r: (r.errors, r.warnings), reverse=True):
        if not rep.findings:
            continue
        lines.append(f"\n[{rep.errors}E/{rep.warnings}W] {rep.source} ({rep.unit_count} units)")
        for f in rep.findings:
            loc = f":{f.line}" if f.line is not None else ""
            lines.append(f"  {f.severity:7s} {f.code}{loc}  ({f.match})")
            lines.append(f"          {f.snippet}")
            if f.suggestion:
                lines.append(f"          -> {f.suggestion}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="check-defensive-copy",
        description="Detect AI defensive copy (repeated disclaimers, legalistic Hero/form prompts, meta-refusals, internal leaks, diluted facts, prohibition overload, and corporate fluff).",
    )
    p.add_argument("paths", nargs="*", help="Local files or directories to scan.")
    p.add_argument(
        "--exclude-path",
        action="append",
        default=[],
        help="Exclude local files or directories whose path contains this substring (repeatable).",
    )
    p.add_argument("--stdin", action="store_true", help="Read copy from stdin.")
    p.add_argument("--name", default="<stdin>", help="Label for --stdin input.")
    p.add_argument("--url", action="append", default=[], help="Live URL to fetch and scan (repeatable).")
    p.add_argument("--sitemap", help="Sitemap XML URL to scan.")
    p.add_argument(
        "--exclude-url",
        action="append",
        default=[],
        help="Exclude sitemap URLs containing this substring (repeatable).",
    )
    p.add_argument("--max-pages", type=int, default=60, help="Max pages to fetch from --sitemap (default: 60).")
    p.add_argument("--fact", action="append", default=[], help="Extra verified fact string to protect from dilution (repeatable).")
    p.add_argument("--repeat-limit", type=int, default=2, help="Same-theme disclaimers per page triggering ERROR (default: 2).")
    p.add_argument("--softener-min-hits", type=int, default=4, help="Softener hits per page triggering WARNING (default: 4).")
    p.add_argument("--prohibition-min-hits", type=int, default=6, help="Strong prohibition hits per page triggering WARNING (default: 6).")
    p.add_argument("--reframe-min-hits", type=int, default=2, help="Repeated '不是…而是…' / 'not X, but Y' hits triggering WARNING (default: 2).")
    p.add_argument("--include-legal", action="store_true", help="Do not skip privacy/terms/legal pages.")
    p.add_argument("--strict", action="store_true", help="Fail (exit 1) on WARNINGs as well as ERRORs.")
    p.add_argument("--warn-only", action="store_true", help="Always exit 0 (report-only mode).")
    p.add_argument("--format", choices=("text", "json"), default="text", help="Output format (default: text).")
    return p


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.paths and not args.stdin and not args.url and not args.sitemap:
        parser.print_help(sys.stderr)
        return 2

    reports: list[DocumentReport] = []
    common_kwargs = {
        "include_legal": args.include_legal,
        "repeat_limit": args.repeat_limit,
        "softener_min_hits": args.softener_min_hits,
        "prohibition_min_hits": args.prohibition_min_hits,
        "reframe_min_hits": args.reframe_min_hits,
        "extra_facts": args.fact,
    }

    if args.stdin:
        raw = sys.stdin.read()
        reports.append(analyze_text(raw, args.name, **common_kwargs))

    if args.paths:
        try:
            files = _iter_files(args.paths, exclude_paths=args.exclude_path)
        except FileNotFoundError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        for fp in files:
            raw = fp.read_text(encoding="utf-8", errors="replace")
            reports.append(analyze_text(raw, str(fp), **common_kwargs))

    urls: list[str] = list(args.url)
    if args.sitemap:
        try:
            xml_text = _fetch_url(args.sitemap)
        except (urllib.error.URLError, TimeoutError) as exc:
            print(f"Failed to fetch sitemap {args.sitemap}: {exc}", file=sys.stderr)
            return 2
        sitemap_urls = _parse_sitemap_urls(xml_text)
        for ex in args.exclude_url:
            sitemap_urls = [u for u in sitemap_urls if ex not in u]
        urls.extend(sitemap_urls[: args.max_pages])

    if urls:
        dedup_urls = list(dict.fromkeys(urls))

        def _scan_one(u: str) -> DocumentReport:
            if not args.include_legal and is_legal_source(u):
                return DocumentReport(source=u, zone="EXEMPT_LEGAL", unit_count=0, errors=0, warnings=0, findings=[])
            body = _fetch_url(u)
            return analyze_text(body, u, **common_kwargs)

        with ThreadPoolExecutor(max_workers=6) as pool:
            for rep in pool.map(_scan_one, dedup_urls):
                reports.append(rep)

    total_errors = sum(r.errors for r in reports)
    total_warnings = sum(r.warnings for r in reports)
    ok = (total_errors == 0) and (not args.strict or total_warnings == 0)

    if args.format == "json":
        payload = {
            "ok": ok,
            "errors": total_errors,
            "warnings": total_warnings,
            "documents": [
                {
                    "source": r.source,
                    "zone": r.zone,
                    "unit_count": r.unit_count,
                    "errors": r.errors,
                    "warnings": r.warnings,
                    "findings": [asdict(f) for f in r.findings],
                }
                for r in reports
            ],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(_format_text(reports))

    if args.warn_only:
        return 0
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
