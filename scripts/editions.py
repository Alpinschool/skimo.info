"""Language editions from _data/site/languages.yml, shared by the validators."""

from __future__ import annotations

from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - PyYAML is installed in CI
    yaml = None

ROOT = Path(__file__).resolve().parent.parent
LANGUAGES_FILE = "_data/site/languages.yml"
# Kaveh's rule: the Persian edition does not link to the articles on kavehrs.com.
# The Persian companions stay hreflang alternates of the EN/DE/FR posts only.
COMPANION_ARTICLE_PREFIXES = ("kavehrs.com/blog", "kavehrs.com/notes")


def load_editions(root: Path = ROOT) -> list[dict]:
    if yaml is None:
        raise RuntimeError("PyYAML is required: python3 -m pip install pyyaml")
    data = yaml.safe_load((root / LANGUAGES_FILE).read_text(encoding="utf-8"))
    return [entry for entry in data if isinstance(entry, dict) and entry.get("code")]


def codes(editions: list[dict]) -> list[str]:
    return [entry["code"] for entry in editions]


def published(editions: list[dict], preview: bool = False) -> list[dict]:
    """Editions a build contains: the enabled ones, or all of them in a preview build."""
    return [entry for entry in editions if preview or entry.get("enabled") is True]


def is_companion_article(url: str) -> bool:
    bare = url.split("://", 1)[-1].removeprefix("www.")
    return bare.startswith(COMPANION_ARTICLE_PREFIXES)
