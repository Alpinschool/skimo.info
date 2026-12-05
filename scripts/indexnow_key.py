#!/usr/bin/env python3
"""
Shared IndexNow key resolution for SKIMO.

IndexNow keys are public by design (the verification file is served at the
site root as https://skimo.info/<key>.txt). SKIMO commits that file in the
repository root; Jekyll copies it into _site/ like robots.txt / llms.txt.

Resolution order:
  1. INDEXNOW_KEY environment variable (optional override / rotation aid)
  2. Committed repo-root `<key>.txt` whose contents equal the filename stem
"""

from __future__ import annotations

import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY_RE = re.compile(r"^[A-Za-z0-9-]{8,128}$")

# Non-key .txt files that may live at the repository root.
NON_KEY_ROOT_TXT = frozenset(
    {
        "robots",
        "llms",
        "SKIMO_MASTER_PROMPT",
        "CNAME",  # not .txt, listed for clarity if ever renamed
    }
)


def validate_key(key: str) -> bool:
    return bool(KEY_RE.fullmatch(key))


def find_committed_indexnow_key(root: Path | None = None) -> str:
    """Return the committed IndexNow key, or '' if none is present."""
    base = root if root is not None else ROOT
    matches: list[str] = []
    for path in sorted(base.glob("*.txt")):
        stem = path.stem
        if stem in NON_KEY_ROOT_TXT:
            continue
        if not validate_key(stem):
            continue
        try:
            body = path.read_text(encoding="utf-8").strip()
        except OSError:
            continue
        if body == stem:
            matches.append(stem)
    if len(matches) > 1:
        # Deterministic: prefer lexicographically first, but warn callers via
        # empty string only when zero; multiple is unusual — take the first.
        return matches[0]
    return matches[0] if matches else ""


def committed_key_path(root: Path | None = None) -> Path | None:
    key = find_committed_indexnow_key(root)
    if not key:
        return None
    base = root if root is not None else ROOT
    return base / f"{key}.txt"


def get_indexnow_key(root: Path | None = None) -> str:
    """Optional env override, else committed public key file."""
    env = os.environ.get("INDEXNOW_KEY", "").strip()
    if env:
        return env
    return find_committed_indexnow_key(root)


def ensure_key_file_in_site(site_dir: Path, key: str) -> Path:
    """Write <key>.txt into the built site directory (content = key)."""
    site_dir.mkdir(parents=True, exist_ok=True)
    dest = site_dir / f"{key}.txt"
    dest.write_text(key + "\n", encoding="utf-8")
    return dest
