"""Language editions from _data/site/languages.yml, shared by the validators."""

from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path
import re

try:
    import yaml
except ImportError:  # pragma: no cover - PyYAML is installed in CI
    yaml = None

ROOT = Path(__file__).resolve().parent.parent
LANGUAGES_FILE = "_data/site/languages.yml"
# Kaveh's rule: the Persian edition does not link to the articles on kavehrs.com.
# The exception is the Persian journal (his decision of 2026-12-27): its articles moved
# here from kavehrs.com and keep their links to the notes that stayed there.
COMPANION_LINK_EXEMPT_PREFIX = "/fa/blog/"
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


def load_strings(code: str, root: Path = ROOT) -> dict:
    return yaml.safe_load((root / f"_data/translations/{code}.yml").read_text(encoding="utf-8"))


def is_companion_article(url: str) -> bool:
    bare = url.split("://", 1)[-1].removeprefix("www.")
    return bare.startswith(COMPANION_ARTICLE_PREFIXES)


def front_matter(path: Path) -> dict:
    match = re.match(r"---\n(.*?)\n---", path.read_text(encoding="utf-8"), re.S)
    data = yaml.safe_load(match.group(1)) if match else None
    return data if isinstance(data, dict) else {}


def edition_sources(lang: str, root: Path = ROOT) -> list[tuple[Path, str, dict]]:
    """(file, URL path, front matter) of every page and collection item of one edition."""
    found = []
    for path in sorted((root / lang).rglob("*")):
        if not path.is_file():
            continue
        data = front_matter(path)
        rel = path.relative_to(root).as_posix()
        if path.suffix in (".md", ".html"):
            rel = rel.removesuffix(path.suffix).removesuffix("index").rstrip("/") + "/"
        found.append((path, data.get("permalink") or f"/{rel}", data))
    for folder in sorted(root.glob(f"_*/{lang}")):
        collection = folder.parent.name.lstrip("_").replace("_", "-")
        for path in sorted(folder.glob("*.md")):
            data = front_matter(path)
            url = f"/{lang}/blog/{path.stem[11:]}/" if collection == "posts" else f"/{lang}/{collection}/{path.stem}/"
            found.append((path, data.get("permalink") or url, data))
    return found


def _as_utc(value: object) -> datetime | None:
    if isinstance(value, str):
        # YAML reads "2026-12-28 06:00:00 +0000" as text
        try:
            value = datetime.strptime(value.strip(), "%Y-%m-%d %H:%M:%S %z")
        except ValueError:
            return None
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if isinstance(value, date):
        return datetime(value.year, value.month, value.day, tzinfo=timezone.utc)
    return None


def is_scheduled(data: dict, build_time: datetime) -> bool:
    """Jekyll leaves out documents dated after the build (future: false)."""
    published_at = _as_utc(data.get("date"))
    return published_at is not None and published_at > build_time


def is_live(data: dict) -> bool:
    """Whether a page of a page-by-page edition may be public."""
    return data.get("published") is True
