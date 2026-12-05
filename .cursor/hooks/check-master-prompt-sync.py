#!/usr/bin/env python3
"""
SKIMO Master Specification Synchronization Hook for Cursor.

Supports official Cursor project hooks configured in `.cursor/hooks.json`:
- `afterFileEdit`: Records repo-relative file paths edited during the active
  conversation into an ephemeral per-repository temp directory (never touches
  tracked repository files and never records file contents or secrets).
- `stop`: Inspects changed files (combining active-session edits and current
  uncommitted git status), filters out self-edits and cosmetic/unrelated
  changes, and emits a single `followup_message` asking the Agent to review
  and synchronize `SKIMO_MASTER_PROMPT.txt` when relevant changes are detected.

Manual CLI inspection mode:
    python3 .cursor/hooks/check-master-prompt-sync.py --check

Safety and loop-prevention guarantees:
- Read-only with respect to repository files (zero silent file modifications).
- Zero network requests; uses Python standard library and local `git` only.
- Always fails open (exit code 0, `{}`) on errors or non-completed runs so it
  never blocks unrelated development work.
- Prevents infinite loops via `.cursor/hooks.json` `loop_limit: 2`, script-side
  `loop_count >= 1` guard, skipping when `SKIMO_MASTER_PROMPT.txt` was already
  modified, and per-conversation change-fingerprint deduplication.

Known limitations:
- Requires trusted workspace with Cursor command hooks enabled, `python3`, and
  `git`.
- Path and diff-size heuristics cannot determine whether a change was formally
  authorized; human and Agent editorial judgment remains authoritative.
- Commits created outside Cursor (or solely via shell commands before stopping
  with a clean working tree) are not tracked by `afterFileEdit`; run `--check`
  or review `SKIMO_MASTER_PROMPT.txt` manually during PR review.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

MASTER_PROMPT_FILE = "SKIMO_MASTER_PROMPT.txt"
CHANGELOG_FILE = "docs/MASTER_PROMPT_CHANGELOG.md"
SMALL_EDIT_LINE_THRESHOLD = 10
STATE_TTL_SECONDS = 7 * 24 * 3600

IGNORED_EXACT_PATHS = {
    MASTER_PROMPT_FILE,
    CHANGELOG_FILE,
    "Gemfile.lock",
    ".gitignore",
    "_config_dev.yml",
    "README.md",
}

IGNORED_PREFIXES = (
    ".cursor/",
    "assets/fonts/",
    "vendor/",
    "_site/",
    ".sass-cache/",
    ".jekyll-cache/",
)

ALWAYS_RELEVANT_EXACT: dict[str, str] = {
    "_config.yml": "Jekyll & site configuration",
    "Gemfile": "Ruby / GitHub Pages dependencies",
    "CNAME": "Domain & deployment configuration",
    "robots.txt": "SEO & crawler rules",
    "llms.txt": "AI discoverability",
    "404.html": "Error handling & multilingual 404",
    "search.json": "Multilingual search index",
    "index.md": "Root multilingual landing page",
}

HUB_PAGES = {
    "index.md",
    "about.md",
    "editorial-policy.md",
    "privacy.md",
    "terms.md",
    "contact.md",
    "discover.md",
    "destinations.md",
    "routes.md",
    "search.md",
    "search.json",
    "learn.md",
    "safety.md",
    "equipment.md",
    "training.md",
    "research.md",
    "competitions.md",
    "travel.md",
    "media.md",
    "photo-credits.md",
    "glossary.md",
}

KNOWN_COLLECTIONS = {
    "_posts",
    "_guides",
    "_destinations",
    "_routes",
    "_equipment",
    "_research",
    "_trip_reports",
    "_events",
    "_glossary",
}

TRACKED_DB_COLLECTIONS = {
    "_destinations",
    "_routes",
    "_equipment",
    "_research",
    "_events",
    "_guides",
}

RE_LANG_CODE = re.compile(r"^[a-z]{2}(?:-[a-z]{2})?$")
RE_SITEMAP = re.compile(r"^sitemap(?:-[a-z0-9-]+)?\.xml$")


def emit(payload: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def run_git(repo_root: Path, args: list[str]) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            ["git", *args],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        return proc.returncode, proc.stdout
    except Exception:
        return 1, ""


def resolve_repo_root(payload: dict[str, Any]) -> Path | None:
    candidates: list[str] = []
    env_dir = os.environ.get("CURSOR_PROJECT_DIR")
    if env_dir:
        candidates.append(env_dir)
    roots = payload.get("workspace_roots")
    if isinstance(roots, list):
        for item in roots:
            if isinstance(item, str) and item:
                candidates.append(item)
    candidates.append(os.getcwd())

    for raw in candidates:
        path = Path(raw).resolve()
        if not path.exists():
            continue
        code, top = run_git(path, ["rev-parse", "--show-toplevel"])
        if code == 0 and top.strip():
            return Path(top.strip()).resolve()
        if (path / MASTER_PROMPT_FILE).is_file():
            return path
    return None


def normalize_rel_path(repo_root: Path, raw_path: str) -> str | None:
    if not raw_path:
        return None
    p = Path(raw_path)
    try:
        resolved = p.resolve() if p.is_absolute() else (repo_root / p).resolve()
        rel = resolved.relative_to(repo_root)
    except Exception:
        return None
    return rel.as_posix()


def get_state_dir(repo_root: Path) -> Path:
    repo_hash = hashlib.sha256(str(repo_root).encode("utf-8")).hexdigest()[:16]
    state_dir = Path(tempfile.gettempdir()) / "skimo-cursor-sync" / repo_hash
    state_dir.mkdir(parents=True, exist_ok=True)
    return state_dir


def prune_old_state(state_dir: Path) -> None:
    now = time.time()
    try:
        for entry in state_dir.iterdir():
            if not entry.is_file():
                continue
            if now - entry.stat().st_mtime > STATE_TTL_SECONDS:
                entry.unlink(missing_ok=True)
    except Exception:
        pass


def get_session_file(state_dir: Path, conversation_id: str) -> Path:
    safe_id = hashlib.sha256(conversation_id.encode("utf-8")).hexdigest()[:24]
    return state_dir / f"conv-{safe_id}.json"


def load_json_file(path: Path) -> dict[str, Any]:
    try:
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
    except Exception:
        pass
    return {}


def save_json_file(path: Path, data: dict[str, Any]) -> None:
    try:
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(path)
    except Exception:
        pass


def get_git_status_files(repo_root: Path) -> dict[str, str]:
    """Return mapping of repo-relative path -> two-char porcelain status code."""
    code, out = run_git(repo_root, ["status", "--porcelain=v1", "-z"])
    if code != 0 or not out:
        return {}
    result: dict[str, str] = {}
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
            # In `-z` mode, renamed/copied entries are followed by original path.
            if i < len(entries):
                i += 1
        rel = rel.strip("/")
        if rel:
            result[rel] = status
    return result


def get_changed_line_count(repo_root: Path, rel_path: str) -> int | None:
    """Estimate total added+deleted lines for an existing modified file."""
    total = 0
    found = False
    for extra in ([], ["--cached"]):
        code, out = run_git(repo_root, ["diff", *extra, "--numstat", "--", rel_path])
        if code != 0 or not out.strip():
            continue
        for line in out.strip().splitlines():
            parts = line.split("\t")
            if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
                total += int(parts[0]) + int(parts[1])
                found = True
    return total if found else None


def is_ignored_path(rel_path: str) -> bool:
    if rel_path in IGNORED_EXACT_PATHS:
        return True
    for prefix in IGNORED_PREFIXES:
        if rel_path.startswith(prefix):
            return True
    if rel_path.startswith("assets/images/") and not rel_path.startswith("assets/images/hero/"):
        return True
    return False


def classify_change(
    repo_root: Path,
    rel_path: str,
    status_code: str,
) -> str | None:
    """
    Return a human-readable specification domain if the change warrants a
    `SKIMO_MASTER_PROMPT.txt` review, or `None` if cosmetic / unrelated.
    """
    if is_ignored_path(rel_path):
        return None

    is_added_or_deleted = any(ch in status_code for ch in ("?", "A", "D", "R"))

    if rel_path in ALWAYS_RELEVANT_EXACT:
        return ALWAYS_RELEVANT_EXACT[rel_path]

    if RE_SITEMAP.match(rel_path):
        return "International SEO & XML sitemaps"

    if rel_path.startswith(".github/workflows/"):
        return "Build & deployment automation"

    if rel_path.startswith("_layouts/") or rel_path.startswith("_includes/"):
        return "Layouts, templates & UI components"

    if rel_path.startswith("_data/"):
        return "Data models, taxonomy & localization"

    if rel_path in {"_sass/_tokens.scss", "_sass/_layout.scss"} or rel_path.startswith("assets/css/"):
        return "Visual design system & layout tokens"

    if rel_path.startswith("_sass/"):
        if is_added_or_deleted:
            return "Visual design system stylesheets"
        lines = get_changed_line_count(repo_root, rel_path)
        if lines is None or lines > SMALL_EDIT_LINE_THRESHOLD:
            return "Visual design system stylesheets"
        return None

    if rel_path.startswith("assets/js/"):
        return "Client-side search & interactive capabilities"

    if rel_path.startswith("assets/images/hero/"):
        return "Global hero photography policy"

    parts = rel_path.split("/")
    top = parts[0]

    # Language edition pages & hubs (en/, de/, fr/, or any new language folder)
    if top in {"en", "de", "fr"}:
        sub = "/".join(parts[1:])
        if sub in HUB_PAGES or sub.endswith("/feed.xml"):
            return "Language edition hubs, governance & feeds"
        if is_added_or_deleted:
            return "Language edition structure"
        return None

    if len(parts) > 1 and RE_LANG_CODE.match(top):
        return "New language edition"

    # New top-level Jekyll collection (underscore-prefixed directory)
    if top.startswith("_") and top not in KNOWN_COLLECTIONS and top not in {"_layouts", "_includes", "_data", "_sass"}:
        return "New Jekyll content collection"

    # Routine blog posts: only relevant if adding a new language subdirectory
    if top == "_posts":
        if len(parts) >= 2 and parts[1] not in {"en", "de", "fr"}:
            return "New blog language edition"
        return None

    # Core structured collections (destinations, routes, equipment, research, events, guides)
    if top in TRACKED_DB_COLLECTIONS:
        if is_added_or_deleted:
            return f"Structured collection coverage ({top})"
        lines = get_changed_line_count(repo_root, rel_path)
        if lines is not None and lines > SMALL_EDIT_LINE_THRESHOLD:
            return f"Structured collection update ({top})"
        return None

    # Glossary & trip reports: flag structural additions/removals only
    if top in {"_glossary", "_trip_reports"}:
        if is_added_or_deleted:
            return f"Reference collection coverage ({top})"
        return None

    # Local validation / safety automation
    if rel_path.startswith("scripts/"):
        if is_added_or_deleted or rel_path.endswith(
            ("validate_project.py", "validate-editorial.py", "git_safety_check.py")
        ):
            return "Local validation & git safety automation"
        lines = get_changed_line_count(repo_root, rel_path)
        if lines is None or lines > SMALL_EDIT_LINE_THRESHOLD:
            return "Local validation & automation scripts"
        return None

    # Documentation affecting authoring, deployment, or local development
    if rel_path in {
        "docs/DEPLOYMENT.md",
        "docs/CONTENT-AUTHORING.md",
        "docs/LOCAL-DEVELOPMENT.md",
        "docs/EDITORIAL-WORKFLOW.md",
    }:
        lines = get_changed_line_count(repo_root, rel_path)
        if is_added_or_deleted or lines is None or lines > SMALL_EDIT_LINE_THRESHOLD:
            return "Deployment, local development, or editorial documentation"
        return None

    return None


def handle_after_file_edit(repo_root: Path, payload: dict[str, Any]) -> None:
    conversation_id = str(payload.get("conversation_id") or "default")
    raw_file = str(payload.get("file_path") or "")
    rel = normalize_rel_path(repo_root, raw_file)
    if not rel:
        emit({})
        return

    state_dir = get_state_dir(repo_root)
    prune_old_state(state_dir)
    session_file = get_session_file(state_dir, conversation_id)
    state = load_json_file(session_file)
    edited = set(state.get("edited_files", []))
    edited.add(rel)
    state["edited_files"] = sorted(edited)
    state["updated_at"] = int(time.time())
    save_json_file(session_file, state)
    emit({})


def collect_relevant_changes(
    repo_root: Path,
    session_edited: set[str],
    git_status: dict[str, str],
) -> tuple[bool, list[tuple[str, str]]]:
    all_paths = session_edited | set(git_status.keys())
    master_prompt_touched = MASTER_PROMPT_FILE in all_paths

    relevant: list[tuple[str, str]] = []
    for rel in sorted(all_paths):
        status_code = git_status.get(rel, "M ")
        category = classify_change(repo_root, rel, status_code)
        if category:
            relevant.append((rel, category))
    return master_prompt_touched, relevant


def build_followup_message(relevant: list[tuple[str, str]]) -> str:
    categories = sorted({cat for _, cat in relevant})
    shown_files = [path for path, _ in relevant[:12]]
    extra_count = max(0, len(relevant) - len(shown_files))
    files_str = ", ".join(f"`{p}`" for p in shown_files)
    if extra_count > 0:
        files_str += f" (+{extra_count} more)"
    cats_str = "; ".join(categories)

    return (
        "SKIMO master specification synchronization check: "
        f"Specification-relevant project changes were detected ({cats_str}): {files_str}. "
        f"Before concluding this task, inspect the relevant sections of `{MASTER_PROMPT_FILE}` "
        "against the actual changes:\n"
        "1. Keep Part A (Strategic Specification) strictly separate from Part B (Implementation Status).\n"
        "2. Update Part A only for approved requirement changes; never record unapproved proposals as approved requirements.\n"
        "3. Update Part B statuses and paths accurately without marking incomplete or unverified work as fully implemented.\n"
        f"4. If `{MASTER_PROMPT_FILE}` receives a significant update, prepend an entry to `{CHANGELOG_FILE}`.\n"
        f"5. If `{MASTER_PROMPT_FILE}` requires no change after review, leave it untouched and state that it was reviewed and left unchanged."
    )


def handle_stop(repo_root: Path, payload: dict[str, Any]) -> None:
    if payload.get("status") != "completed":
        emit({})
        return

    try:
        loop_count = int(payload.get("loop_count", 0))
    except Exception:
        loop_count = 0
    if loop_count >= 1:
        emit({})
        return

    if not (repo_root / MASTER_PROMPT_FILE).is_file():
        emit({})
        return

    conversation_id = str(payload.get("conversation_id") or "default")
    state_dir = get_state_dir(repo_root)
    session_file = get_session_file(state_dir, conversation_id)
    state = load_json_file(session_file)
    session_edited = set(state.get("edited_files", []))
    git_status = get_git_status_files(repo_root)

    master_prompt_touched, relevant = collect_relevant_changes(
        repo_root, session_edited, git_status
    )

    if master_prompt_touched or not relevant:
        emit({})
        return

    fingerprint_src = json.dumps(
        [(p, c, git_status.get(p, "committed")) for p, c in relevant],
        sort_keys=True,
    )
    fingerprint = hashlib.sha256(fingerprint_src.encode("utf-8")).hexdigest()
    prompted = set(state.get("prompted_fingerprints", []))
    if fingerprint in prompted:
        emit({})
        return

    prompted.add(fingerprint)
    state["prompted_fingerprints"] = sorted(prompted)
    state["updated_at"] = int(time.time())
    save_json_file(session_file, state)

    pending_notice = {
        "updated_at": int(time.time()),
        "fingerprint": fingerprint,
        "relevant_files": [{"path": p, "category": c} for p, c in relevant],
        "master_prompt": MASTER_PROMPT_FILE,
        "changelog": CHANGELOG_FILE,
    }
    save_json_file(state_dir / "pending-sync.json", pending_notice)

    emit({"followup_message": build_followup_message(relevant)})


def handle_manual_check() -> int:
    repo_root = resolve_repo_root({})
    if repo_root is None:
        sys.stderr.write("Unable to locate SKIMO repository root.\n")
        return 1

    git_status = get_git_status_files(repo_root)
    master_prompt_touched, relevant = collect_relevant_changes(
        repo_root, set(), git_status
    )

    report = {
        "repository": str(repo_root),
        "master_prompt_present": (repo_root / MASTER_PROMPT_FILE).is_file(),
        "master_prompt_modified": master_prompt_touched,
        "sync_review_recommended": bool(relevant) and not master_prompt_touched,
        "relevant_changes": [{"path": p, "category": c} for p, c in relevant],
    }
    emit(report)
    return 0


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "--check":
        return handle_manual_check()

    raw_stdin = sys.stdin.read().strip()
    if not raw_stdin:
        emit({})
        return 0

    try:
        payload = json.loads(raw_stdin)
    except Exception:
        emit({})
        return 0

    if not isinstance(payload, dict):
        emit({})
        return 0

    repo_root = resolve_repo_root(payload)
    if repo_root is None:
        emit({})
        return 0

    event = payload.get("hook_event_name")
    if event == "afterFileEdit":
        handle_after_file_edit(repo_root, payload)
    elif event == "stop":
        handle_stop(repo_root, payload)
    else:
        emit({})
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        emit({})
        raise SystemExit(0)
