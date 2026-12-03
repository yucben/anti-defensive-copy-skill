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
        self.assertIn("REPEAT_DISCLAIMER", [f.code for f in rep.findings])
        self.assertGreaterEqual(rep.errors, 1)

    def test_single_regulatory_disclosure_is_allowed_while_triple_fails(self) -> None:
        once = "# Export Compliance\n\nFacility registration does not constitute FDA approval.\n"
        rep_once = checker.analyze_text(once, "compliance.md")
        self.assertEqual(rep_once.errors, 0)
        self.assertNotIn("REPEAT_DISCLAIMER", [f.code for f in rep_once.findings])

        triple = """
# Capabilities

注册与产品列名不构成 FDA 的批准。
第二段再次强调：注册与产品列名不构成 FDA 的批准。
第三段再次强调：注册与产品列名不构成 FDA 的批准。
"""
        rep_triple = checker.analyze_text(triple, "capabilities.md")
        self.assertIn("REPEAT_DISCLAIMER", [f.code for f in rep_triple.findings])
        self.assertGreaterEqual(rep_triple.errors, 1)

    def test_hidden_dom_and_astro_attrs_do_not_leak_while_visible_prompt_fails(self) -> None:
        html_doc = """
<main>
  <h1>Contact Engineering</h1>
  <div hidden id="hydration-data">{"note":"您的选择不构成服务承诺。"}</div>
  <astro-island props="{&quot;arrow&quot;:&quot;a>b&quot;,&quot;note&quot;:&quot;您的选择不构成服务承诺。&quot;}"></astro-island>
  <p>您的选择不构成服务承诺。我们会在处理询盘时评估可行性。</p>
</main>
"""
        rep = checker.analyze_text(html_doc, "contact.html")
        codes = [f.code for f in rep.findings]
        self.assertIn("HERO_DEFENSIVE", codes)
        self.assertNotIn("REPEAT_DISCLAIMER", codes)
        self.assertEqual(rep.errors, 1)

    def test_fact_dilution_respects_clauses_thousands_commas_and_faq_questions(self) -> None:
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
        doc = "<!-- defensive-copy-ignore --> 您的选择不构成服务承诺。"
        rep = checker.analyze_text(doc, "ignored.md")
        self.assertEqual(rep.errors, 0)
        self.assertEqual(rep.warnings, 0)

    def test_cli_json_warn_only_and_custom_fact(self) -> None:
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
