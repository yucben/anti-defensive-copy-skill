#!/usr/bin/env python3
from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_SCRIPTS = str(REPO_ROOT / "skills" / "anti-defensive-copy" / "scripts")
if SKILL_SCRIPTS not in sys.path:
    sys.path.insert(0, SKILL_SCRIPTS)

import check_defensive_copy as checker


class DefensiveCopyCheckerTests(unittest.TestCase):
    def test_clean_press_release_copy_passes_with_zero_findings(self) -> None:
        doc = """
# Industrial Manufacturing Partner

Annual capacity of 10 million units across 12 automated lines.
Standard sampling ships in 7-10 days with 3-stage inspection and 24-month batch retention.
"""
        rep = checker.analyze_text(doc, "guide.md")
        self.assertEqual(rep.errors, 0)
        self.assertEqual(rep.warnings, 0)

    def test_repeated_disclaimer_same_theme_triggers_error(self) -> None:
        doc = """
# Cooperation Guide

Lead time is confirmed in writing for each order.
MOQs are confirmed in writing for each project.
Inspection scope is confirmed in writing.
"""
        rep = checker.analyze_text(doc, "cooperation.md")
        codes = [f.code for f in rep.findings]
        self.assertIn("REPEAT_DISCLAIMER", codes)
        self.assertGreaterEqual(rep.errors, 1)

    def test_hollow_timeline_project_specific_written_confirmation_triggers_repeat_error(self) -> None:
        doc = """
# Evaluation Timeline

Stage 1: Confirm a project-specific timeline in writing.
Stage 2: 逐项目书面确认排期。
Stage 3: 逐项目书面确认打样节点。
"""
        rep = checker.analyze_text(doc, "timeline.md")
        codes = [f.code for f in rep.findings]
        self.assertIn("REPEAT_DISCLAIMER", codes)
        self.assertIn("CYA_HEDGE", codes)
        self.assertGreaterEqual(rep.errors, 1)

    def test_single_fda_non_endorsement_disclaimer_is_error_on_commercial_page_and_exempt_on_legal_page(self) -> None:
        doc = """
# 出口合规说明

工厂已完成 MoCRA 设施注册。注册与产品列名不构成 FDA 的批准、认证或背书。
"""
        rep = checker.analyze_text(doc, "compliance.md")
        codes = [f.code for f in rep.findings]
        self.assertIn("HARD_DISCLAIMER", codes)
        self.assertEqual(rep.errors, 1)
        self.assertNotIn("REPEAT_DISCLAIMER", codes)

        en_doc = "# US Export\n\nFacility registration does not constitute an FDA approval or endorsement.\n"
        rep_en = checker.analyze_text(en_doc, "export-guide.md")
        self.assertIn("HARD_DISCLAIMER", [f.code for f in rep_en.findings])
        self.assertEqual(rep_en.errors, 1)

        rep_legal = checker.analyze_text(doc, "https://example.com/legal/compliance/")
        self.assertEqual(rep_legal.zone, "EXEMPT_LEGAL")
        self.assertEqual(rep_legal.errors, 0)

    def test_hard_disclaimer_boundaries_plurals_possessives_and_subordinate_clauses(self) -> None:
        # Must not cross ASCII comma into a positive certification claim
        rep_comma = checker.analyze_text("# 材质说明\n\n本材料不构成危险, 产品已经通过认证。\n", "material.md")
        self.assertEqual(rep_comma.errors, 0)
        self.assertNotIn("HARD_DISCLAIMER", [f.code for f in rep_comma.findings])

        # Must catch English plurals ('any warranties') and possessives ("FDA's approval")
        for sample in (
            "# Compliance\n\nThis registration does not constitute any warranties or guarantees.\n",
            "# Compliance\n\nThis registration does not constitute FDA's approval.\n",
        ):
            rep_en = checker.analyze_text(sample, "export.md")
            self.assertIn("HARD_DISCLAIMER", [f.code for f in rep_en.findings], sample)
            self.assertEqual(rep_en.errors, 1, sample)

        # Must keep ordinary subordinate reasoning as soft COMPLIANCE_TONE warning, not HARD_DISCLAIMER
        rep_sub = checker.analyze_text(
            "# Notes\n\nRegistration does not imply that certification is unnecessary.\n",
            "notes.md",
        )
        self.assertEqual(rep_sub.errors, 0)
        self.assertIn("COMPLIANCE_TONE", [f.code for f in rep_sub.findings])
        self.assertNotIn("HARD_DISCLAIMER", [f.code for f in rep_sub.findings])

    def test_triple_fda_disclosure_triggers_repeat_error(self) -> None:
        doc = """
# 工厂能力

注册与产品列名不构成 FDA 的批准。
第二段再次强调：注册与产品列名不构成 FDA 的批准。
第三段再次强调：注册与产品列名不构成 FDA 的批准。
"""
        rep = checker.analyze_text(doc, "capabilities.md")
        self.assertIn("REPEAT_DISCLAIMER", [f.code for f in rep.findings])
        self.assertGreaterEqual(rep.errors, 1)

    def test_english_repeated_fda_disclaimer_triggers_repeat_error(self) -> None:
        doc = """
# US Market Export

Facility registration does not constitute an FDA approval.
Product listing proceeds without implying an FDA approval.
"""
        rep = checker.analyze_text(doc, "export.md")
        self.assertIn("REPEAT_DISCLAIMER", [f.code for f in rep.findings])
        self.assertGreaterEqual(rep.errors, 1)

    def test_markdown_with_inline_html_tag_stays_in_markdown_parser(self) -> None:
        doc = """
# HTML Examples

Use `<p>` tags cleanly and avoid `<!-- defensive-copy-ignore-start -->` inline.

```html
<p>Lead time is confirmed in writing. MOQ is confirmed in writing.</p>
```

Lead time is confirmed in writing.
MOQ is confirmed in writing.
"""
        rep = checker.analyze_text(doc, "html-guide.md")
        codes = [f.code for f in rep.findings]
        self.assertIn("REPEAT_DISCLAIMER", codes)
        self.assertNotIn("UNTERMINATED_IGNORE_BLOCK", codes)

    def test_inline_and_fenced_ignore_markers_do_not_silence_doc_and_unterminated_warns(self) -> None:
        inline_doc = """
# Docs

Wrap backend rules in `<!-- defensive-copy-ignore-start -->` and `<!-- defensive-copy-ignore-end -->`.

```markdown
<!-- defensive-copy-ignore-start -->
```

Lead time is confirmed in writing.
MOQ is confirmed in writing.
"""
        rep_inline = checker.analyze_text(inline_doc, "docs.md")
        self.assertIn("REPEAT_DISCLAIMER", [f.code for f in rep_inline.findings])
        self.assertNotIn("UNTERMINATED_IGNORE_BLOCK", [f.code for f in rep_inline.findings])

        unterminated_md = """
# Guide

<!-- defensive-copy-ignore-start -->
Lead time is confirmed in writing.
"""
        rep_unterm = checker.analyze_text(unterminated_md, "unterm.md")
        self.assertIn("UNTERMINATED_IGNORE_BLOCK", [f.code for f in rep_unterm.findings])

        unterminated_html = "<main><!-- defensive-copy-ignore-start --><p>Confirmed in writing.</p></main>"
        rep_html = checker.analyze_text(unterminated_html, "unterm.html")
        self.assertIn("UNTERMINATED_IGNORE_BLOCK", [f.code for f in rep_html.findings])

    def test_market_estimates_and_chinese_idioms_and_hr_rules_do_not_false_positive(self) -> None:
        safe_estimates = """
The global skincare market is estimated at 50 billion dollars, serving around 2 million users.
通常 5 万次访问中约有稳定转化，面向约 300 万个用户和大约 10 万份调研样本。
"""
        rep_est = checker.analyze_text(safe_estimates, "market.md")
        self.assertEqual(rep_est.errors, 0)

        safe_idioms = """
客户舍不得换供应商，怪不得复购率高，不得不说工艺稳定，恨不得立刻下单，巴不得马上发货，
令人哭笑不得的旧方案迫不得已换掉，结果不得而知但动弹不得，大家求之不得，我们对品质绝不妥协，重金属不得超过 10 ppm。
"""
        rep_idiom = checker.analyze_text(safe_idioms, "idiom.md")
        self.assertNotIn("PROHIBITION_OVERLOAD", [f.code for f in rep_idiom.findings])

        hr_not_frontmatter = """---
Lead time: 7 days, confirmed in writing.
MOQ: 1000 units, confirm in writing.
---
"""
        rep_hr = checker.analyze_text(hr_not_frontmatter, "hr.md")
        self.assertIn("REPEAT_DISCLAIMER", [f.code for f in rep_hr.findings])
        self.assertGreaterEqual(rep_hr.errors, 1)

    def test_hero_or_short_form_prompt_legalistic_text_triggers_error(self) -> None:
        html_doc = """
<main>
  <h1>OEM Skincare Factory</h1>
  <div hidden id="cv3-data">{"feasibilityNote":"您的选择不构成生产承诺。"}</div>
  <astro-island props="{&quot;arrow&quot;:&quot;a>b&quot;,&quot;feasibilityNote&quot;:&quot;您的选择不构成生产承诺。&quot;}"></astro-island>
  <p>您的选择不构成生产承诺。我们会在处理询盘时评估配方与产线可行性。</p>
</main>
"""
        rep = checker.analyze_text(html_doc, "contact.html")
        codes = [f.code for f in rep.findings]
        self.assertIn("HERO_DEFENSIVE", codes)
        self.assertNotIn("REPEAT_DISCLAIMER", codes)
        self.assertEqual(rep.errors, 1)

    def test_meta_refusal_warns_once_and_errors_when_repeated_or_in_heading(self) -> None:
        single = "# Quote Process\n\nThis page does not lock custom tooling lead times.\n"
        rep_single = checker.analyze_text(single, "pdp.md")
        self.assertEqual(rep_single.errors, 0)
        self.assertIn("META_REFUSAL", [f.code for f in rep_single.findings])

        repeated = """
# Buyer FAQ

This page does not lock lead times.
Exact MOQ is not fixed on this page.
本页不写死具体交期，不在网站写统一报价。
"""
        rep_rep = checker.analyze_text(repeated, "faq.md")
        codes = [f.code for f in rep_rep.findings]
        self.assertIn("META_REFUSAL", codes)
        self.assertIn("REPEAT_DISCLAIMER", codes)
        self.assertGreaterEqual(rep_rep.errors, 1)

        in_heading = "# 本页不写死报价标准\n\n我们按配方与包材核算报价。\n"
        rep_head = checker.analyze_text(in_heading, "hero.md")
        self.assertIn("HERO_DEFENSIVE", [f.code for f in rep_head.findings])
        self.assertGreaterEqual(rep_head.errors, 1)

    def test_internal_review_and_self_justification_leaks_are_detected(self) -> None:
        doc = """
# Capabilities

The owner-confirmed wording for our QC checkpoints is shown below.
以下质量控制数字已由负责人确认可公开。
对外引用专利时同步标注专利号与专利种类。
本品普通备案定位清白，严守普通备案边界，远离违规隐患。
"""
        rep = checker.analyze_text(doc, "guide.md")
        leaks = [f for f in rep.findings if f.code == "INTERNAL_LEAK"]
        self.assertGreaterEqual(len(leaks), 4)
        self.assertEqual(rep.errors, 0)

    def test_unresolved_placeholders_and_internal_review_tooling_leaks(self) -> None:
        leaky = """
# 发布说明

本次更新修改了脚本（【待按实际 git diff 填入具体规则】），具体改动条目（需在发布前依据实际 diff 补齐）。
所有说明已通过 check-defensive-copy 与跨厂商只读审查，待实测完成后将据实补充性能数据。
TODO: fill final launch metrics.
"""
        rep = checker.analyze_text(leaky, "release.md")
        leaks = [f for f in rep.findings if f.code == "INTERNAL_LEAK"]
        self.assertGreaterEqual(len(leaks), 5, leaks)
        self.assertEqual(rep.errors, 0)

        clean = """
# 【待机时间】与【待客之道】

设备满电待机 72 小时，下单后等待发货通知，期待与你的团队合作。
"""
        rep_clean = checker.analyze_text(clean, "product.md")
        self.assertEqual(rep_clean.errors, 0, rep_clean.findings)
        self.assertNotIn("INTERNAL_LEAK", [f.code for f in rep_clean.findings])

    def test_prohibition_overload_flags_pink_elephant_kb(self) -> None:
        doc = """
# 写作知识库

严禁宣称医疗功效。
严禁提及生发。
不得使用最高级广告词。
不得承诺速效。
绝不虚构检测数据。
禁止宣称根治头皮问题。
"""
        rep = checker.analyze_text(doc, "kb.md")
        self.assertIn("PROHIBITION_OVERLOAD", [f.code for f in rep.findings])
        self.assertEqual(rep.errors, 0)

    def test_logical_distancing_and_negation_reframing_detection(self) -> None:
        distancing = """
# 实测说明

该报告只能说明实验室表现，不能证明实际交付能力，也不能仅凭单一指标下结论，备案不等于批准，更准确地说只是参考。
"""
        rep_dist = checker.analyze_text(distancing, "distancing.md")
        codes = [f.code for f in rep_dist.findings]
        self.assertIn("COMPLIANCE_TONE", codes)
        self.assertIn("PREEMPT_DEFENSE", codes)
        self.assertEqual(rep_dist.errors, 0)

        single_reframe = "# 产品定位\n\n这款设备不是拼低价，而是专注长期稳定运行。\n"
        rep_one = checker.analyze_text(single_reframe, "one.md")
        self.assertNotIn("NEGATION_REFRAME", [f.code for f in rep_one.findings])
        self.assertEqual(rep_one.errors, 0)

        repeated_reframe = """
# 产品定位

这款方案不是拼低价，而是专注长期稳定运行。
它并非单一组件，而是模块化交付体系。
"""
        rep_two = checker.analyze_text(repeated_reframe, "two.md")
        self.assertIn("NEGATION_REFRAME", [f.code for f in rep_two.findings])
        self.assertEqual(rep_two.errors, 0)

        en_reframe = """
# Positioning

It's not a cheap shortcut, but a repeatable workflow.
It is not a generic kit, but a calibrated system.
"""
        rep_en = checker.analyze_text(en_reframe, "en.md")
        self.assertIn("NEGATION_REFRAME", [f.code for f in rep_en.findings])
        self.assertEqual(rep_en.errors, 0)

    def test_yaml_frontmatter_and_block_ignore_markers_are_skipped(self) -> None:
        doc = """---
title: B2B Knowledge Base
rag_index: part1
backend_only_sections: [9, 10]
note: "This page does not lock metadata; owner-confirmed"
---

# B2B Knowledge Base

年产能 1,000 万件，12 条自动化产线稳定交付。

<!-- defensive-copy-ignore-start -->
## Backend Audit Checklist (Pass 2 Only)

严禁宣称医疗功效。严禁提及生发。不得承诺速效。绝不虚构数据。禁止宣称根治。严禁套用特证。
This page does not lock prices. Exact MOQ is not fixed on this page.
<!-- defensive-copy-ignore-end -->
"""
        rep = checker.analyze_text(doc, "kb.md")
        self.assertEqual(rep.errors, 0)
        self.assertEqual(rep.warnings, 0)

    def test_html_block_ignore_markers_skip_backend_or_example_section(self) -> None:
        html_doc = """
<main>
  <h1>Clean Factory Overview</h1>
  <p>ISO 22716 certified with 16 automated lines.</p>
  <!-- defensive-copy-ignore-start -->
  <p>This page does not lock lead times. Confirmed in writing. Confirmed in writing.</p>
  <!-- defensive-copy-ignore-end -->
</main>
"""
        rep = checker.analyze_text(html_doc, "page.html")
        self.assertEqual(rep.errors, 0)
        self.assertEqual(rep.warnings, 0)

    def test_fact_dilution_does_not_cross_comma_or_flag_faq_questions(self) -> None:
        safe_doc = """
日产能可达 50 吨，年产能达 1,000 万件。
Q3：首次下单起订量（MOQ）一般是多少？
"""
        rep_safe = checker.analyze_text(safe_doc, "home.md")
        self.assertNotIn("FACT_DILUTION", [f.code for f in rep_safe.findings])
        self.assertEqual(rep_safe.errors, 0)

        diluted_doc = "我们年产能大约 1,000 万件左右，欢迎咨询。"
        rep_bad = checker.analyze_text(diluted_doc, "bad.md")
        self.assertIn("FACT_DILUTION", [f.code for f in rep_bad.findings])
        self.assertGreaterEqual(rep_bad.errors, 1)

    def test_legal_pages_are_exempt_by_default(self) -> None:
        doc = "All terms are subject to confirmation. Subject to review. Does not constitute a guarantee."
        rep = checker.analyze_text(doc, "https://example.com/privacy/")
        self.assertEqual(rep.zone, "EXEMPT_LEGAL")
        self.assertEqual(rep.errors, 0)
        self.assertEqual(rep.warnings, 0)

        rep_inc = checker.analyze_text(doc, "https://example.com/privacy/", include_legal=True)
        self.assertEqual(rep_inc.zone, "BODY")
        self.assertGreaterEqual(rep_inc.errors, 1)

    def test_inline_ignore_marker_skips_line(self) -> None:
        doc = "<!-- defensive-copy-ignore --> 您的选择不构成生产承诺。"
        rep = checker.analyze_text(doc, "ignored.md")
        self.assertEqual(rep.errors, 0)
        self.assertEqual(rep.warnings, 0)

    def test_cli_json_and_warn_only_and_custom_fact(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fp = Path(tmp) / "draft.md"
            fp.write_text("Our cleanroom is typically Class 100,000.\n", encoding="utf-8")

            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = checker.main([str(fp), "--fact", "Class 100,000", "--format", "json"])
            self.assertEqual(rc, 1)
            payload = json.loads(out.getvalue())
            self.assertFalse(payload["ok"])
            self.assertEqual(payload["errors"], 1)

            out2 = io.StringIO()
            with contextlib.redirect_stdout(out2):
                rc2 = checker.main([str(fp), "--fact", "Class 100,000", "--warn-only", "--format", "json"])
            self.assertEqual(rc2, 0)

    def test_exclude_path_skips_matching_directories_and_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "docs" / "archive"
            archive.mkdir(parents=True)
            (archive / "old.md").write_text(
                "Lead time is confirmed in writing. MOQ is confirmed in writing.\n",
                encoding="utf-8",
            )
            (root / "docs" / "clean.md").write_text(
                "Annual capacity of 10 million units across 12 lines.\n",
                encoding="utf-8",
            )

            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = checker.main([str(root), "--exclude-path", "docs/archive", "--format", "json"])
            self.assertEqual(rc, 0)
            payload = json.loads(out.getvalue())
            self.assertEqual(len(payload["documents"]), 1)
            self.assertTrue(payload["documents"][0]["source"].endswith("clean.md"))


if __name__ == "__main__":
    unittest.main()
