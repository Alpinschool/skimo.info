#!/usr/bin/env python3
"""
SKIMO IndexNow key-file generator, changed-URL collector, and post-deploy submitter.

Key resolution (IndexNow keys are public by design):
  1. Optional INDEXNOW_KEY environment override
  2. Committed repo-root <key>.txt (copied into _site/ by Jekyll)

See scripts/indexnow_key.py.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Iterable

try:
    import yaml
except ImportError:  # pragma: no cover - PyYAML is installed in CI
    yaml = None

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editions import load_editions  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
POST_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-(.+)$")
ZERO_SHA = "0" * 40
DEFAULT_HOST = "skimo.info"
DEFAULT_ENDPOINT = "https://api.indexnow.org/indexnow"
MAX_URLS_PER_BATCH = 10_000

COLLECTION_URL_PREFIX = {
    "_posts": "blog",
    "_guides": "guides",
    "_destinations": "destinations",
    "_routes": "routes",
    "_equipment": "equipment",
    "_research": "research",
    "_trip_reports": "trip-reports",
    "_events": "events",
    "_glossary": "glossary",
}

SKIP_PAGE_EXTS = {".xml", ".json", ".css", ".js", ".txt", ".yml", ".yaml", ".scss"}


def _load_indexnow_key_mod():
    path = Path(__file__).resolve().parent / "indexnow_key.py"
    spec = importlib.util.spec_from_file_location("skimo_indexnow_key", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


_ikey = _load_indexnow_key_mod()
get_indexnow_key = _ikey.get_indexnow_key
validate_key = _ikey.validate_key
ensure_key_file_in_site = _ikey.ensure_key_file_in_site


def switched_off_editions() -> list[str]:
    if yaml is None:
        return []
    editions = load_editions(ROOT)
    return [entry["code"] for entry in editions if entry.get("enabled") is not True]


def parse_front_matter(text: str) -> dict | None:
    m = re.match(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.S)
    if not m:
        return None
    raw_yaml = m.group(1)
    if yaml is not None:
        try:
            data = yaml.safe_load(raw_yaml)
            return data if isinstance(data, dict) else {}
        except Exception:
            return None
    # Minimal fallback parser when PyYAML is unavailable
    parsed: dict[str, object] = {}
    for line in raw_yaml.splitlines():
        if ":" not in line or line.startswith((" ", "\t", "#")):
            continue
        k, v = line.split(":", 1)
        val = v.strip().strip('"').strip("'")
        if val.lower() == "true":
            parsed[k.strip()] = True
        elif val.lower() == "false":
            parsed[k.strip()] = False
        else:
            parsed[k.strip()] = val
    return parsed


def normalize_url_path(path: str) -> str:
    if not path.startswith("/"):
        path = "/" + path
    if path.endswith("/index.html"):
        path = path[: -len("index.html")]
    if not path.endswith("/") and "." not in Path(path).name:
        path = path + "/"
    return path


def load_sitemap_urls(site_dir: Path) -> set[str]:
    urls: set[str] = set()
    if not site_dir.is_dir():
        return urls
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    for xml_path in sorted(site_dir.glob("sitemap-*.xml")):
        try:
            tree = ET.parse(xml_path)
            for loc in tree.getroot().findall("sm:url/sm:loc", ns):
                if loc.text and loc.text.strip():
                    urls.add(loc.text.strip())
        except Exception:
            continue
    return urls


def map_repo_path_to_url(rel_path: str, text: str | None, host: str) -> str | None:
    p = Path(rel_path)
    parts = p.parts
    if not parts:
        return None
    top = parts[0]

    # Ignore internal/non-content files and drafts
    if top in {"_drafts", "_includes", "_layouts", "_data", "_sass", "assets", "docs", "scripts", ".github", ".cursor"}:
        return None
    if rel_path in {"404.html", "README.md", "SKIMO_MASTER_PROMPT.txt"}:
        return None
    if p.suffix.lower() not in {".md", ".html"}:
        return None
    if text is None:
        return None

    fm = parse_front_matter(text)
    if fm is None:
        return None

    if fm.get("noindex") is True or fm.get("sitemap") is False:
        return None
    if str(fm.get("status", "")).strip().lower() == "draft":
        return None
    if fm.get("layout") in {None, "null", "redirect"}:
        # Collections inherit default layout from _config.yml even when layout is omitted
        if top not in COLLECTION_URL_PREFIX and fm.get("layout") is not None:
            return None
        if fm.get("layout") in {"null", "redirect"}:
            return None

    blog_page = fm.get("blog_page")
    if isinstance(blog_page, int) and blog_page > 1:
        return None
    if isinstance(blog_page, str) and blog_page.isdigit() and int(blog_page) > 1:
        return None

    permalink = fm.get("permalink")
    if isinstance(permalink, str) and permalink.strip():
        url_path = normalize_url_path(permalink.strip())
        if any(url_path.endswith(ext) for ext in SKIP_PAGE_EXTS):
            return None
        return f"https://{host}{url_path}"

    if top in COLLECTION_URL_PREFIX:
        if len(parts) < 3:
            return None
        lang = str(fm.get("lang") or parts[1]).strip()
        section = COLLECTION_URL_PREFIX[top]
        stem = p.stem
        if top == "_posts":
            slug = str(fm.get("slug") or "").strip()
            if not slug:
                m = POST_DATE_RE.match(stem)
                slug = m.group(1) if m else stem
            url_path = normalize_url_path(f"/{lang}/{section}/{slug}/")
        else:
            url_path = normalize_url_path(f"/{lang}/{section}/{stem}/")
        return f"https://{host}{url_path}"

    # Regular site page without explicit permalink (Jekyll permalink: pretty)
    if p.name == "index.md" or p.name == "index.html":
        parent = p.parent.as_posix()
        url_path = "/" if parent in {"", "."} else normalize_url_path(f"/{parent}/")
    else:
        url_path = normalize_url_path(f"/{p.with_suffix('').as_posix()}/")
    return f"https://{host}{url_path}"


def git_show(commit: str, rel_path: str) -> str | None:
    try:
        proc = subprocess.run(
            ["git", "show", f"{commit}:{rel_path}"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        return proc.stdout if proc.returncode == 0 else None
    except Exception:
        return None


def get_changed_entries(before: str | None, after: str) -> list[tuple[str, str, str | None]]:
    """Return list of (status, path, old_path_or_none)."""
    if before and before != ZERO_SHA:
        cmd = ["git", "diff", "--name-status", "--find-renames", before, after]
    else:
        cmd = ["git", "diff-tree", "--no-commit-id", "--name-status", "-r", "--find-renames", after]
    proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        return []
    entries: list[tuple[str, str, str | None]] = []
    for line in proc.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        status = parts[0]
        if status.startswith("R") and len(parts) >= 3:
            entries.append(("R", parts[2], parts[1]))
        else:
            entries.append((status[0], parts[1], None))
    return entries


def cmd_write_key(args: argparse.Namespace) -> int:
    key = get_indexnow_key()
    if not key:
        print(
            "No IndexNow key found (no committed <key>.txt and INDEXNOW_KEY unset); "
            "skipping key file generation."
        )
        return 0
    if not validate_key(key):
        print(
            "ERROR: IndexNow key format is invalid (expected 8-128 alphanumeric or hyphen characters).",
            file=sys.stderr,
        )
        return 1

    site_dir = Path(args.site_dir)
    if not site_dir.is_dir():
        print(f"ERROR: site directory '{site_dir}' does not exist.", file=sys.stderr)
        return 1

    key_path = ensure_key_file_in_site(site_dir, key)
    source = (
        "INDEXNOW_KEY env override"
        if os.environ.get("INDEXNOW_KEY", "").strip()
        else "committed public key file"
    )
    # Jekyll may already have copied the committed file; report presence either way.
    print(f"IndexNow key file present at {key_path.name} ({source}).")
    return 0


def cmd_collect_urls(args: argparse.Namespace) -> int:
    site_dir = Path(args.site_dir)
    host = args.host
    sitemap_urls = load_sitemap_urls(site_dir)

    urls: set[str] = set()
    if args.all:
        urls = set(sitemap_urls)
    else:
        entries = get_changed_entries(args.before, args.after)
        for status, path, old_path in entries:
            if status == "D":
                if args.before and args.before != ZERO_SHA:
                    old_text = git_show(args.before, path)
                    old_url = map_repo_path_to_url(path, old_text, host)
                    if old_url:
                        urls.add(old_url)
                continue

            if status == "R" and old_path and args.before and args.before != ZERO_SHA:
                old_text = git_show(args.before, old_path)
                old_url = map_repo_path_to_url(old_path, old_text, host)
                if old_url:
                    urls.add(old_url)

            full_path = ROOT / path
            if not full_path.is_file():
                continue
            try:
                text = full_path.read_text(encoding="utf-8")
            except Exception:
                continue
            url = map_repo_path_to_url(path, text, host)
            if not url:
                continue
            if sitemap_urls and url not in sitemap_urls:
                continue
            urls.add(url)

    prefix = f"https://{host}/"
    # Deleted and renamed sources skip the sitemap check above, so drop editions
    # that were never public.
    hidden = tuple(f"{prefix}{code}/" for code in switched_off_editions())
    sorted_urls = sorted(u for u in urls if u.startswith(prefix) and not u.startswith(hidden))
    payload = {"host": host, "urls": sorted_urls}

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"Collected {len(sorted_urls)} IndexNow URL(s) -> {out_path}")
    for u in sorted_urls[:20]:
        print(f"  - {u}")
    if len(sorted_urls) > 20:
        print(f"  ... (+{len(sorted_urls) - 20} more)")
    return 0


def verify_key_live(host: str, key: str, attempts: int = 3, delay_s: float = 5.0) -> bool:
    url = f"https://{host}/{key}.txt"
    for attempt in range(1, attempts + 1):
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "SKIMO-IndexNow-Verifier/1.0"},
            method="GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                body = resp.read().decode("utf-8", errors="replace").strip()
                if resp.status == 200 and body == key:
                    print(f"Verified live IndexNow key file on https://{host}/ (attempt {attempt}, key redacted).")
                    return True
                print(f"Live key file verification attempt {attempt}: unexpected HTTP {resp.status} or content mismatch.")
        except urllib.error.HTTPError as exc:
            print(f"Live key file verification attempt {attempt}: HTTP {exc.code}.")
        except Exception:
            print(f"Live key file verification attempt {attempt}: network/request error.")
        if attempt < attempts:
            time.sleep(delay_s)
    return False


def iter_batches(items: list[str], size: int) -> Iterable[list[str]]:
    for i in range(0, len(items), size):
        yield items[i : i + size]


def cmd_submit(args: argparse.Namespace) -> int:
    key = get_indexnow_key()
    if not key:
        print(
            "No IndexNow key found (no committed <key>.txt and INDEXNOW_KEY unset); "
            "skipping IndexNow submission."
        )
        return 0
    if not validate_key(key):
        print(
            "ERROR: IndexNow key format is invalid (expected 8-128 alphanumeric or hyphen characters).",
            file=sys.stderr,
        )
        return 1

    urls_path = Path(args.urls_file)
    if not urls_path.is_file():
        print(f"IndexNow URL file '{urls_path}' not found; nothing to submit.")
        return 0

    data = json.loads(urls_path.read_text(encoding="utf-8"))
    host = args.host or data.get("host") or DEFAULT_HOST
    prefix = f"https://{host}/"
    urls = [u for u in data.get("urls", []) if isinstance(u, str) and u.startswith(prefix)]

    if not urls:
        print("No changed indexable URLs to submit to IndexNow.")
        return 0

    if args.dry_run:
        print(f"[dry-run] Would submit {len(urls)} URL(s) for host {host} to {args.endpoint}.")
        return 0

    if args.verify_key_live:
        if not verify_key_live(host, key):
            print("WARNING: Live IndexNow key file could not be verified yet; skipping submission.", file=sys.stderr)
            return 1

    key_location = f"https://{host}/{key}.txt"
    total_submitted = 0
    for idx, batch in enumerate(iter_batches(urls, MAX_URLS_PER_BATCH), start=1):
        body = json.dumps(
            {
                "host": host,
                "key": key,
                "keyLocation": key_location,
                "urlList": batch,
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            args.endpoint,
            data=body,
            headers={
                "Content-Type": "application/json; charset=utf-8",
                "User-Agent": "SKIMO-IndexNow-Submitter/1.0",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                status = resp.status
                if status in (200, 202):
                    total_submitted += len(batch)
                    print(f"IndexNow batch {idx}: submitted {len(batch)} URL(s) (HTTP {status}).")
                else:
                    print(f"ERROR: IndexNow batch {idx} returned unexpected HTTP {status}.", file=sys.stderr)
                    return 1
        except urllib.error.HTTPError as exc:
            print(f"ERROR: IndexNow batch {idx} failed with HTTP {exc.code}.", file=sys.stderr)
            return 1
        except Exception:
            print(f"ERROR: IndexNow batch {idx} failed due to a network error.", file=sys.stderr)
            return 1

    print(f"IndexNow submission complete: {total_submitted} URL(s) accepted.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SKIMO IndexNow helper")
    sub = parser.add_subparsers(dest="command", required=True)

    p_write = sub.add_parser("write-key", help="Write <INDEXNOW_KEY>.txt into built _site directory")
    p_write.add_argument("--site-dir", default="_site", help="Path to built Jekyll _site directory")
    p_write.set_defaults(func=cmd_write_key)

    p_collect = sub.add_parser("collect-urls", help="Collect changed (or all) indexable URLs")
    p_collect.add_argument("--site-dir", default="_site", help="Path to built Jekyll _site directory")
    p_collect.add_argument("--output", required=True, help="Output JSON file path")
    p_collect.add_argument("--before", default="", help="Git base commit SHA")
    p_collect.add_argument("--after", default="HEAD", help="Git head commit SHA")
    p_collect.add_argument("--all", action="store_true", help="Collect all URLs from built sitemaps")
    p_collect.add_argument("--host", default=DEFAULT_HOST, help="Canonical host name")
    p_collect.set_defaults(func=cmd_collect_urls)

    p_submit = sub.add_parser("submit", help="Submit collected URLs to IndexNow")
    p_submit.add_argument("--urls-file", required=True, help="JSON file created by collect-urls")
    p_submit.add_argument("--host", default="", help="Override host name")
    p_submit.add_argument("--endpoint", default=DEFAULT_ENDPOINT, help="IndexNow API endpoint")
    p_submit.add_argument("--verify-key-live", action="store_true", help="Verify key file is live before submitting")
    p_submit.add_argument("--dry-run", action="store_true", help="Validate without sending network requests")
    p_submit.set_defaults(func=cmd_submit)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
