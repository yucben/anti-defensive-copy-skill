#!/usr/bin/env python3
"""Cross-platform installer & compatibility checker for anti-defensive-copy.

Supports Linux, macOS, and Windows (Python 3.9+, stdlib only):
  - Auto-detects installed agent skill directories (~/.agents, ~/.claude,
    ~/.codex, ~/.cursor) or installs into a single project (--scope project).
  - Uses symlinks on Linux/macOS and safe directory copies + .cmd shim on
    Windows (no admin rights or Developer Mode required).
  - Runs a built-in compatibility self-check (--check or post-install).
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import platform
import shutil
import stat
import subprocess
import sys
from typing import Literal

MIN_PYTHON = (3, 9)
SKILL_NAME = "anti-defensive-copy"
REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_SOURCE = REPO_ROOT / "skills" / SKILL_NAME
CLI_SOURCE = SKILL_SOURCE / "scripts" / "check_defensive_copy.py"

AGENT_TARGETS: dict[str, tuple[str, str]] = {
    "agents": (".agents", ".agents/skills"),
    "claude": (".claude", ".claude/skills"),
    "codex": (".codex", ".codex/skills"),
    "cursor": (".cursor", ".cursor/skills"),
}

InstallMode = Literal["symlink", "copy"]


@dataclass(frozen=True)
class InstallResult:
    target: str
    path: str
    mode: str
    status: str


def _configure_stdio() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def detect_user_targets(home_dir: Path) -> list[str]:
    found = [name for name, (probe_rel, _) in AGENT_TARGETS.items() if (home_dir / probe_rel).exists()]
    return found if found else ["agents"]


def _is_windows(os_name: str | None = None) -> bool:
    name = (os_name or platform.system()).lower()
    return name.startswith("win")


def _path_contains(bin_dir: Path, path_env: str | None = None) -> bool:
    raw = os.environ.get("PATH", "") if path_env is None else path_env
    target = str(bin_dir.resolve(strict=False)).lower()
    for entry in raw.split(os.pathsep):
        if not entry.strip():
            continue
        try:
            if str(Path(entry).expanduser().resolve(strict=False)).lower() == target:
                return True
        except OSError:
            continue
    return False


def _install_skill_dir(source: Path, dest: Path, mode: InstallMode) -> str:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if mode == "symlink":
        if dest.is_symlink():
            if dest.resolve(strict=False) == source.resolve(strict=False):
                return "unchanged"
            dest.unlink()
            os.symlink(source, dest, target_is_directory=True)
            return "updated_symlink"
        if dest.exists():
            # Only replace if it looks like a previous copy of this skill
            if dest.is_dir() and (dest / "SKILL.md").is_file():
                shutil.rmtree(dest)
                os.symlink(source, dest, target_is_directory=True)
                return "replaced_copy_with_symlink"
            raise FileExistsError(f"Refusing to overwrite unrelated path: {dest}")
        os.symlink(source, dest, target_is_directory=True)
        return "linked"

    # Copy mode (default on Windows or --copy)
    if dest.is_symlink():
        dest.unlink()
    elif dest.exists():
        if dest.is_dir() and (dest / "SKILL.md").is_file():
            shutil.rmtree(dest)
        else:
            raise FileExistsError(f"Refusing to overwrite unrelated path: {dest}")
    shutil.copytree(source, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return "copied"


def _install_cli(
    cli_source: Path,
    bin_dir: Path,
    *,
    is_windows: bool,
    mode: InstallMode,
) -> InstallResult:
    bin_dir.mkdir(parents=True, exist_ok=True)
    if is_windows:
        shim = bin_dir / "check-defensive-copy.cmd"
        py_cmd = "py -3" if shutil.which("py") else "python"
        content = f'@echo off\r\n{py_cmd} "{cli_source.resolve()}" %*\r\n'
        shim.write_text(content, encoding="utf-8")
        return InstallResult(target="cli", path=str(shim), mode="cmd_shim", status="installed")

    # Ensure executable bit on POSIX
    try:
        current_mode = cli_source.stat().st_mode
        cli_source.chmod(current_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    except OSError:
        pass

    dest = bin_dir / "check-defensive-copy"
    if mode == "symlink":
        if dest.is_symlink():
            if dest.resolve(strict=False) == cli_source.resolve(strict=False):
                return InstallResult(target="cli", path=str(dest), mode="symlink", status="unchanged")
            dest.unlink()
        elif dest.exists():
            dest.unlink()
        os.symlink(cli_source.resolve(), dest)
        return InstallResult(target="cli", path=str(dest), mode="symlink", status="linked")

    shutil.copy2(cli_source, dest)
    dest.chmod(dest.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return InstallResult(target="cli", path=str(dest), mode="copy", status="copied")


def run_compatibility_check(
    *,
    home_dir: Path,
    os_name: str | None = None,
    cli_source: Path = CLI_SOURCE,
) -> dict[str, object]:
    detected_os = os_name or platform.system()
    win = _is_windows(detected_os)
    py_ok = sys.version_info >= MIN_PYTHON
    targets = detect_user_targets(home_dir)
    bin_dir = home_dir / ".local" / "bin"
    in_path = _path_contains(bin_dir)

    cli_ok = False
    cli_error = ""
    if cli_source.is_file():
        proc = subprocess.run(
            [sys.executable, str(cli_source), "--stdin", "--format", "json"],
            input="Annual capacity of 10 million units across 12 lines.\n",
            text=True,
            encoding="utf-8",
            capture_output=True,
            check=False,
        )
        if proc.returncode == 0:
            try:
                data = json.loads(proc.stdout)
                cli_ok = bool(data.get("ok"))
            except json.JSONDecodeError as exc:
                cli_error = f"invalid json: {exc}"
        else:
            cli_error = (proc.stderr or proc.stdout).strip()
    else:
        cli_error = f"missing CLI source: {cli_source}"

    return {
        "ok": py_ok and cli_ok,
        "os": detected_os,
        "python": platform.python_version(),
        "python_ok": py_ok,
        "recommended_mode": "copy" if win else "symlink",
        "detected_agent_targets": targets,
        "local_bin_dir": str(bin_dir),
        "local_bin_in_path": in_path,
        "cli_self_check_ok": cli_ok,
        "cli_self_check_error": cli_error,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="install.py",
        description="Install anti-defensive-copy skill & CLI across Linux, macOS, and Windows.",
    )
    p.add_argument("--check", action="store_true", help="Run read-only environment compatibility check.")
    p.add_argument(
        "--scope",
        choices=("user", "project"),
        default="user",
        help="Install into user home agent directories (default) or a single project directory.",
    )
    p.add_argument("--project-dir", default=".", help="Target project directory when --scope project.")
    p.add_argument(
        "--targets",
        help="Comma-separated user targets from: agents,claude,codex,cursor (default: auto-detect).",
    )
    p.add_argument("--home", help="Override user home directory (mainly for testing).")
    p.add_argument("--copy", action="store_true", help="Copy files instead of creating symlinks.")
    p.add_argument("--no-cli", action="store_true", help="Skip installing check-defensive-copy into ~/.local/bin.")
    p.add_argument("--json", action="store_true", help="Output machine-readable JSON.")
    return p


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)

    home_dir = Path(args.home).expanduser().resolve() if args.home else Path.home()
    compat = run_compatibility_check(home_dir=home_dir)

    if args.check:
        if args.json:
            print(json.dumps(compat, ensure_ascii=False, indent=2))
        else:
            print(f"OS: {compat['os']} (recommended mode: {compat['recommended_mode']})")
            print(f"Python: {compat['python']} ({'OK' if compat['python_ok'] else 'TOO OLD, need >= 3.9'})")
            print(f"Detected agent skill targets: {', '.join(compat['detected_agent_targets'])}")
            print(f"~/.local/bin in PATH: {'yes' if compat['local_bin_in_path'] else 'no'}")
            print(f"CLI self-check: {'OK' if compat['cli_self_check_ok'] else 'FAIL: ' + str(compat['cli_self_check_error'])}")
        return 0 if compat["ok"] else 1

    if not compat["ok"]:
        msg = f"Environment check failed: python_ok={compat['python_ok']}, cli_error={compat['cli_self_check_error']}"
        print(msg, file=sys.stderr)
        return 1

    win = _is_windows()
    mode: InstallMode = "copy" if (win or args.copy) else "symlink"
    results: list[InstallResult] = []
    installed_cli_source = CLI_SOURCE

    if args.scope == "project":
        project_root = Path(args.project_dir).expanduser().resolve()
        dest = project_root / ".agents" / "skills" / SKILL_NAME
        status = _install_skill_dir(SKILL_SOURCE, dest, mode)
        results.append(InstallResult(target="project", path=str(dest), mode=mode, status=status))
        installed_cli_source = dest / "scripts" / "check_defensive_copy.py"
    else:
        if args.targets:
            selected = [t.strip().lower() for t in args.targets.split(",") if t.strip()]
            unknown = [t for t in selected if t not in AGENT_TARGETS]
            if unknown:
                print(f"Unknown target(s): {', '.join(unknown)}", file=sys.stderr)
                return 2
        else:
            selected = detect_user_targets(home_dir)

        for name in selected:
            _, skills_rel = AGENT_TARGETS[name]
            dest = home_dir / skills_rel / SKILL_NAME
            status = _install_skill_dir(SKILL_SOURCE, dest, mode)
            results.append(InstallResult(target=name, path=str(dest), mode=mode, status=status))
            if mode == "copy":
                installed_cli_source = dest / "scripts" / "check_defensive_copy.py"

        if not args.no_cli:
            cli_res = _install_cli(
                installed_cli_source,
                home_dir / ".local" / "bin",
                is_windows=win,
                mode=mode,
            )
            results.append(cli_res)

    payload = {
        "ok": True,
        "os": compat["os"],
        "mode": mode,
        "local_bin_in_path": compat["local_bin_in_path"],
        "results": [asdict(r) for r in results],
    }

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for r in results:
            print(f"[{r.status}] {r.target} ({r.mode}) -> {r.path}")
        if args.scope == "user" and not args.no_cli and not compat["local_bin_in_path"]:
            print(f"\nNote: {home_dir / '.local' / 'bin'} is not on PATH.")
            print(f"You can always run directly: {sys.executable} \"{installed_cli_source}\" --help")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
