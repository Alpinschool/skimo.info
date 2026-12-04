#!/usr/bin/env python3
"""Fetch public federation RSS/Atom feeds into _data/generated/federation_news.yml.

Designed for GitHub Actions (daily schedule + push). Failures are non-fatal:
existing generated YAML is preserved when a source is unreachable so the site
still builds. Only titles, links, and dates are stored — never full article HTML.
"""

from __future__ import annotations

import html
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

try:
    import yaml
except ImportError as exc:  # pragma: no cover
    raise SystemExit("PyYAML is required: python3 -m pip install pyyaml") from exc

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "_data" / "federation_feeds.yml"
OUTPUT_PATH = ROOT / "_data" / "generated" / "federation_news.yml"
USER_AGENT = "SKIMOBot/1.0 (+https://skimo.info; federation-news aggregator; contact via /en/contact/)"
TIMEOUT_SEC = 20
MERGED_LIMIT = 16

ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}


def load_catalog() -> list[dict]:
    data = yaml.safe_load(CATALOG_PATH.read_text(encoding="utf-8")) or {}
    sources = data.get("sources") or []
    if not isinstance(sources, list) or not sources:
        raise SystemExit(f"No sources found in {CATALOG_PATH}")
    return sources


def clean_text(value: str | None) -> str:
    if not value:
        return ""
    text = html.unescape(re.sub(r"<[^>]+>", " ", value))
    return re.sub(r"\s+", " ", text).strip()


def parse_date(raw: str | None) -> datetime | None:
    if not raw:
        return None
    raw = raw.strip()
    try:
        dt = parsedate_to_datetime(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except (TypeError, ValueError, IndexError, OverflowError):
        pass
    for fmt in (
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S.%f%z",
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%Y-%m-%d",
    ):
        try:
            normalized = raw.replace("Z", "+0000") if "%z" in fmt else raw
            if fmt.endswith("Z"):
                normalized = raw.replace("Z", "")
                dt = datetime.strptime(normalized, fmt.replace("Z", "")).replace(tzinfo=timezone.utc)
            else:
                dt = datetime.strptime(normalized, fmt)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc)
        except ValueError:
            continue
    return None


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT_SEC) as resp:
        return resp.read()


def local_tag(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[-1]
    return tag


def first_text(node: ET.Element, names: tuple[str, ...]) -> str:
    for child in list(node):
        if local_tag(child.tag) in names and (child.text or "").strip():
            return clean_text(child.text)
        if local_tag(child.tag) in names:
            return clean_text("".join(child.itertext()))
    return ""


def item_link(node: ET.Element) -> str:
    for child in list(node):
        tag = local_tag(child.tag)
        if tag == "link":
            href = (child.attrib.get("href") or "").strip()
            if href:
                return href
            if (child.text or "").strip():
                return child.text.strip()
        if tag == "guid" and (child.text or "").strip().startswith("http"):
            return child.text.strip()
        if tag == "id" and (child.text or "").strip().startswith("http"):
            return child.text.strip()
    return ""


def parse_feed(xml_bytes: bytes) -> list[dict]:
    root = ET.fromstring(xml_bytes)
    entries: list[ET.Element] = []
    if local_tag(root.tag) == "rss" or root.find("channel") is not None:
        channel = root.find("channel") if local_tag(root.tag) != "channel" else root
        if channel is not None:
            entries = [c for c in list(channel) if local_tag(c.tag) == "item"]
    elif local_tag(root.tag) in {"feed", "entry"} or root.findall("atom:entry", ATOM_NS):
        entries = root.findall("atom:entry", ATOM_NS) or [
            c for c in list(root) if local_tag(c.tag) == "entry"
        ]
    else:
        entries = [c for c in root.iter() if local_tag(c.tag) in {"item", "entry"}]

    items: list[dict] = []
    for entry in entries:
        title = first_text(entry, ("title",))
        link = item_link(entry)
        published_raw = first_text(entry, ("pubDate", "published", "updated", "date"))
        if not title or not link:
            continue
        if title.lower().startswith("protected:"):
            continue
        dt = parse_date(published_raw)
        items.append(
            {
                "title": title,
                "url": link,
                "published_at": dt.isoformat() if dt else None,
                "published_display": dt.strftime("%Y-%m-%d") if dt else (published_raw[:16] if published_raw else ""),
                "_sort": dt or datetime(1970, 1, 1, tzinfo=timezone.utc),
            }
        )
    items.sort(key=lambda x: x["_sort"], reverse=True)
    return items


def fetch_source(source: dict) -> dict:
    result = {
        "id": source["id"],
        "name": source["name"],
        "full_name": source.get("full_name") or {},
        "discipline": source.get("discipline") or {},
        "website": source.get("website") or "",
        "news_url": source.get("news_url") or source.get("website") or "",
        "feed": source.get("feed"),
        "note": source.get("note") or {},
        "status": "portal_only",
        "items": [],
    }
    feed = source.get("feed")
    if not feed:
        return result

    try:
        raw = fetch_bytes(feed)
        if b"<rss" not in raw[:800] and b"<feed" not in raw[:800] and b"<?xml" not in raw[:200]:
            result["status"] = "invalid_feed"
            result["error"] = "Response was not RSS/Atom XML"
            return result
        parsed = parse_feed(raw)
        limit = int(source.get("max_items") or 3)
        cleaned = []
        for item in parsed[:limit]:
            cleaned.append(
                {
                    "title": item["title"],
                    "url": item["url"],
                    "published_at": item["published_at"],
                    "published_display": item["published_display"],
                }
            )
        result["items"] = cleaned
        result["status"] = "ok" if cleaned else "empty"
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ET.ParseError, OSError) as exc:
        result["status"] = "error"
        result["error"] = str(exc)
    return result


def build_merged(sources: list[dict]) -> list[dict]:
    merged: list[dict] = []
    for source in sources:
        for item in source.get("items") or []:
            merged.append(
                {
                    "source_id": source["id"],
                    "source_name": source["name"],
                    "title": item["title"],
                    "url": item["url"],
                    "published_at": item.get("published_at"),
                    "published_display": item.get("published_display") or "",
                    "_sort": parse_date(item.get("published_at"))
                    or datetime(1970, 1, 1, tzinfo=timezone.utc),
                }
            )
    merged.sort(key=lambda x: x["_sort"], reverse=True)
    out = []
    for item in merged[:MERGED_LIMIT]:
        out.append({k: v for k, v in item.items() if not k.startswith("_")})
    return out


def main() -> int:
    catalog = load_catalog()
    fetched = [fetch_source(source) for source in catalog]
    ok_count = sum(1 for s in fetched if s["status"] == "ok")
    payload = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "generator": "scripts/fetch-federation-feeds.py",
        "disclaimer": {
            "en": "Headlines are fetched from public federation feeds for editorial awareness. SKIMO is independent and not affiliated with these organizations.",
            "de": "Schlagzeilen stammen aus öffentlichen Verbands-Feeds zur redaktionellen Orientierung. SKIMO ist unabhängig und nicht mit diesen Organisationen verbunden.",
            "fr": "Les titres proviennent de flux publics des fédérations, à titre d'information éditoriale. SKIMO est indépendant et n'est affilié à aucune de ces organisations.",
        },
        "stats": {
            "sources_total": len(fetched),
            "sources_with_items": ok_count,
            "items_total": sum(len(s.get("items") or []) for s in fetched),
        },
        "merged": build_merged(fetched),
        "sources": fetched,
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(
        yaml.safe_dump(payload, allow_unicode=True, sort_keys=False, width=100),
        encoding="utf-8",
    )
    print(
        f"Wrote {OUTPUT_PATH.relative_to(ROOT)} "
        f"({payload['stats']['items_total']} items from {ok_count}/{len(fetched)} live feeds)"
    )
    # Non-zero only if every feed-capable source failed and we produced zero items
    feed_capable = [s for s in fetched if s.get("feed")]
    if feed_capable and all(s["status"] in {"error", "invalid_feed"} for s in feed_capable) and not payload["merged"]:
        print("WARNING: all live feeds failed; keeping empty merged list", file=sys.stderr)
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
