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
SCRIPTS_DIR = str(REPO_ROOT / "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import install


class InstallerTests(unittest.TestCase):
    def test_compatibility_check_returns_ok_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            (home / ".claude").mkdir()
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = install.main(["--check", "--home", str(home), "--json"])
            self.assertEqual(rc, 0)
            payload = json.loads(out.getvalue())
            self.assertTrue(payload["ok"])
            self.assertTrue(payload["cli_self_check_ok"])
            self.assertEqual(payload["detected_agent_targets"], ["claude"])

    def test_user_scope_auto_detects_existing_agent_dirs_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            (home / ".agents").mkdir()
            (home / ".codex").mkdir()

            out1 = io.StringIO()
            with contextlib.redirect_stdout(out1):
                rc1 = install.main(["--home", str(home), "--json"])
            self.assertEqual(rc1, 0)
            data1 = json.loads(out1.getvalue())
            targets = [r["target"] for r in data1["results"]]
            self.assertEqual(targets, ["agents", "codex", "cli"])
            self.assertTrue((home / ".agents/skills/anti-defensive-copy/SKILL.md").is_file())
            self.assertTrue((home / ".codex/skills/anti-defensive-copy/SKILL.md").is_file())

            # Re-run should succeed cleanly
            out2 = io.StringIO()
            with contextlib.redirect_stdout(out2):
                rc2 = install.main(["--home", str(home), "--json"])
            self.assertEqual(rc2, 0)

    def test_project_scope_install_copy_mode_does_not_touch_home(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            home = base / "home"
            project = base / "my-app"
            home.mkdir()
            project.mkdir()

            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = install.main(
                    [
                        "--scope",
                        "project",
                        "--project-dir",
                        str(project),
                        "--home",
                        str(home),
                        "--copy",
                        "--json",
                    ]
                )
            self.assertEqual(rc, 0)
            self.assertTrue((project / ".agents/skills/anti-defensive-copy/SKILL.md").is_file())
            self.assertFalse((home / ".agents").exists())
            self.assertFalse((home / ".local").exists())

    def test_windows_cmd_shim_generation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bin_dir = Path(tmp) / "bin"
            res = install._install_cli(
                install.CLI_SOURCE,
                bin_dir,
                is_windows=True,
                mode="copy",
            )
            shim = Path(res.path)
            self.assertEqual(shim.name, "check-defensive-copy.cmd")
            self.assertTrue(shim.is_file())
            content = shim.read_text(encoding="utf-8")
            self.assertIn("check_defensive_copy.py", content)
            self.assertIn("%*", content)


if __name__ == "__main__":
    unittest.main()
