#!/usr/bin/env python3
"""
SKIMO optional Git working-tree safety check (local-first).

Inspects the current working tree for accidental generated paths, deploy/CI
config edits, secret-like patterns, and large unrelated change sets.

This script does NOT detect or block destructive Git commands such as
`git reset --hard`, `git push --force`, or history rewrites. Use Git itself
and hosting-provider protections for those operations.

Run manually before committing:
    python scripts/git_safety_check.py

Optional pre-commit hook (does NOT auto-install; never auto-commits):
    python scripts/git_safety_check.py --install-hook
    python scripts/git_safety_check.py --uninstall-hook

Disable a installed hook for one commit:
    SKIP_SKIMO_GIT_SAFETY=1 git commit ...
    # or
    git commit --no-verify ...

This script never modifies tracked source files (except --install-hook /
--uninstall-hook which only touch .git/hooks/pre-commit).
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

GENERATED_HINTS = (
    "_site/",
    "vendor/",
    ".jekyll-cache/",
    ".sass-cache/",
    ".jekyll-metadata",
    ".bundle/",
    "__pycache__/",
    "node_modules/",
    ".lighthouseci/",
    "_data/generated/asset_version.yml",
)

DEPLOY_SENSITIVE = (
    ".github/workflows/",
    "CNAME",
    "_config.yml",
    "Gemfile",
    "Gemfile.lock",
)

SECRET_PATTERNS = (
    re.compile(r"(?i)(api[_-]?key|secret[_-]?key|access[_-]?token|password)\s*[:=]\s*['\"][^'\"]{10,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
)

HOOK_MARKER = "# SKIMO git_safety_check"


def run_git(args: list[str]) -> tuple[int, str, str]:
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=False,
            shell=False,
        )
        return proc.returncode, proc.stdout, proc.stderr
    except FileNotFoundError:
        return 127, "", "git executable not found"


def porcelain_files() -> list[tuple[str, str]]:
    code, out, err = run_git(["status", "--porcelain=v1", "-z"])
    if code != 0:
        raise RuntimeError(err or "git status failed")
    results: list[tuple[str, str]] = []
    entries = out.split("\0")
    i = 0
    while i < len(entries):
        entry = entries[i]
        i += 1
        if len(entry) < 4:
            continue
        status = entry[:2]
        rel = entry[3:]
        if "R" in status or "C" in status:
            if i < len(entries):
                i += 1
        rel = rel.strip("/")
        if rel:
            results.append((status, rel))
    return results


def scan_for_secrets(paths: list[str]) -> list[str]:
    findings: list[str] = []
    for rel in paths:
        path = ROOT / rel
        if not path.is_file():
            continue
        if path.suffix.lower() in {".webp", ".jpg", ".jpeg", ".png", ".gif", ".ico", ".woff2", ".pdf", ".zip"}:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                findings.append(f"{rel}: matches secret-like pattern {pattern.pattern[:40]}…")
                break
    return findings


def install_hook() -> int:
    git_dir_code, git_dir, err = run_git(["rev-parse", "--git-dir"])
    if git_dir_code != 0:
        print(err or "Not a git repository", file=sys.stderr)
        return 1
    hooks = Path(git_dir.strip())
    if not hooks.is_absolute():
        hooks = ROOT / hooks
    hooks = hooks / "hooks"
    hooks.mkdir(parents=True, exist_ok=True)
    hook_path = hooks / "pre-commit"
    script = ROOT / "scripts" / "git_safety_check.py"
    # Portable hook: invoke the same Python used to install, via env python3/python.
    body = f"""#!/bin/sh
{HOOK_MARKER}
# Optional SKIMO safety check. Skip with SKIP_SKIMO_GIT_SAFETY=1 or --no-verify.
if [ "${{SKIP_SKIMO_GIT_SAFETY:-}}" = "1" ]; then
  exit 0
fi
if command -v python3 >/dev/null 2>&1; then
  PY=python3
elif command -v python >/dev/null 2>&1; then
  PY=python
else
  echo "SKIMO git safety: Python not found; skipping." >&2
  exit 0
fi
"$PY" "{script.as_posix()}" --hook-mode
exit $?
"""
    if hook_path.exists():
        existing = hook_path.read_text(encoding="utf-8", errors="replace")
        if HOOK_MARKER not in existing:
            print(
                f"Refusing to overwrite existing pre-commit hook at {hook_path}.\n"
                "Remove or rename it first, then re-run --install-hook.",
                file=sys.stderr,
            )
            return 1
    hook_path.write_text(body, encoding="utf-8")
    try:
        hook_path.chmod(hook_path.stat().st_mode | 0o111)
    except OSError:
        pass
    print(f"Installed optional pre-commit hook: {hook_path}")
    print("Disable anytime: SKIP_SKIMO_GIT_SAFETY=1 or git commit --no-verify")
    return 0


def uninstall_hook() -> int:
    git_dir_code, git_dir, err = run_git(["rev-parse", "--git-dir"])
    if git_dir_code != 0:
        print(err or "Not a git repository", file=sys.stderr)
        return 1
    hooks = Path(git_dir.strip())
    if not hooks.is_absolute():
        hooks = ROOT / hooks
    hook_path = hooks / "hooks" / "pre-commit"
    if not hook_path.exists():
        print("No pre-commit hook present.")
        return 0
    text = hook_path.read_text(encoding="utf-8", errors="replace")
    if HOOK_MARKER not in text:
        print("Existing pre-commit hook was not installed by SKIMO; leaving it untouched.")
        return 1
    hook_path.unlink()
    print(f"Removed SKIMO pre-commit hook: {hook_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="SKIMO optional Git safety check")
    parser.add_argument("--install-hook", action="store_true", help="Install optional pre-commit hook")
    parser.add_argument("--uninstall-hook", action="store_true", help="Remove SKIMO pre-commit hook")
    parser.add_argument(
        "--hook-mode",
        action="store_true",
        help="Used by the optional hook: warn on issues; block only on high-risk findings",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings as failures (manual runs / CI-style)",
    )
    args = parser.parse_args(argv)

    if args.install_hook:
        return install_hook()
    if args.uninstall_hook:
        return uninstall_hook()

    print("SKIMO Git safety check")
    print(f"Repository: {ROOT}")

    code, _, err = run_git(["rev-parse", "--is-inside-work-tree"])
    if code != 0:
        print(err or "Not inside a git work tree", file=sys.stderr)
        return 1

    try:
        files = porcelain_files()
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    if not files:
        print("Working tree clean — nothing to review.")
        return 0

    print("\nChanged files:")
    for status, rel in files:
        print(f"  {status} {rel}")

    warnings: list[str] = []
    blockers: list[str] = []

    def _is_generated(rel: str) -> bool:
        for hint in GENERATED_HINTS:
            if hint.endswith("/"):
                if rel == hint.rstrip("/") or rel.startswith(hint):
                    return True
            elif rel == hint or rel.startswith(hint + "/"):
                return True
        return False

    generated = [rel for _, rel in files if _is_generated(rel)]
    if generated:
        warnings.append("Unexpected generated/cache paths in working tree:")
        warnings.extend(f"  - {p}" for p in generated)

    deploy_hits = [
        rel
        for _, rel in files
        if any(rel == p or rel.startswith(p) for p in DEPLOY_SENSITIVE)
    ]
    if deploy_hits:
        warnings.append("Deployment / CI configuration changed — review carefully:")
        warnings.extend(f"  - {p}" for p in deploy_hits)

    # Unrelated modification heuristic: very large change sets
    if len(files) > 40:
        warnings.append(
            f"Large change set ({len(files)} paths). Confirm unrelated files were not modified accidentally."
        )

    secret_hits = scan_for_secrets([rel for _, rel in files])
    if secret_hits:
        blockers.append("Possible secrets/credentials detected:")
        blockers.extend(f"  - {h}" for h in secret_hits)

    # Suggest local validation (do not run automatically — keep hook fast/optional)
    warnings.append(
        "Before committing substantive changes, run: python scripts/validate_project.py"
    )

    print()
    if warnings:
        print("Warnings:")
        for w in warnings:
            print(w if w.startswith("  ") else f"  {w}")
    if blockers:
        print("Blockers:")
        for b in blockers:
            print(b if b.startswith("  ") else f"  {b}")

    if blockers:
        print("\nRESULT: BLOCKED — remove secrets before committing.")
        return 1

    if warnings and (args.strict or (args.hook_mode and deploy_hits and os.environ.get("SKIMO_GIT_SAFETY_STRICT") == "1")):
        print("\nRESULT: FAILED (strict warnings)")
        return 1

    # Hook mode: never block ordinary commits on warnings alone
    if args.hook_mode:
        print("\nRESULT: OK (hook advisory — commit allowed). Review warnings above.")
        return 0

    if warnings:
        print("\nRESULT: OK WITH WARNINGS")
    else:
        print("\nRESULT: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
