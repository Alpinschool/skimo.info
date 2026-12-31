#!/usr/bin/env python3
"""
SKIMO Built-Site SEO, JSON-LD & Hreflang Reciprocity Validator.

Audits the generated `_site/` directory for:
1. JSON-LD syntax and Schema.org structural validity across every HTML page.
2. Strict canonical + reciprocal hreflang consistency across indexable HTML pages
   and XML sitemaps (including x-default and non-broken targets).
3. Built JSON (search/map indexes) and XML (sitemaps/Atom feeds) well-formedness.
4. Commit-SHA asset versioning (no Unix timestamp `?v=`) and lazy Leaflet loading
   on destination and route pages.
5. Language editions from `_data/site/languages.yml`: switched-off editions leave no
   pages or references, editions without a journal have no blog or feed links, and
   `dir` matches the edition's text direction.
6. Editions that publish page by page: the build contains exactly the pages marked
   `published: true`, and no built file mentions a page that is not live.
7. Editions with `page_review_notice`: every built page flagged
   `expert_review_status: pending_external_review` says so visibly.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import time
from urllib.parse import urlparse
import xml.etree.ElementTree as ET

from editions import (
    COMPANION_LINK_EXEMPT_PREFIX,
    codes,
    edition_sources,
    is_companion_article,
    is_live,
    is_scheduled,
    load_editions,
    load_strings,
    published,
)

SITE_ORIGIN = "https://skimo.info"
KAVEHRS_ORIGIN = "https://www.kavehrs.com"
PERSIAN_NOTE_RE = re.compile(r"^https://www\.kavehrs\.com/blog/[a-z0-9][a-z0-9\-]+/$")
UNIX_TS_ASSET_RE = re.compile(r"\?v=\d{10}(?:[\"'\s&]|$)")
REQUIRED_FIELDS_BY_TYPE: dict[str, tuple[str, ...]] = {
    "Organization": ("name", "url"),
    "WebSite": ("name", "url"),
    "BreadcrumbList": ("itemListElement",),
    "Article": ("headline", "url", "author", "publisher"),
    "BlogPosting": ("headline", "url", "author", "publisher"),
    "TechArticle": ("headline", "url"),
    "ScholarlyArticle": ("headline", "url"),
    "TouristDestination": ("name", "url"),
    "Place": ("name", "url"),
    "DefinedTerm": ("name", "description", "inDefinedTermSet", "url"),
    "DefinedTermSet": ("name", "url"),
    "CollectionPage": ("name", "url"),
    "ItemList": ("itemListElement",),
    "WebPage": ("name", "url"),
    "SportsEvent": ("name", "startDate"),
    "Event": ("name", "startDate"),
    "Person": ("name",),
    "Dataset": ("name", "description"),
}


class PageMetadataParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.html_lang: str | None = None
        self.html_dir = ""
        self.links: list[tuple[str, str]] = []
        self.canonical: str | None = None
        self.robots: list[str] = []
        self.alternate_locales: list[str] = []
        self.is_redirect = False
        self.hreflangs: list[tuple[str, str]] = []
        self.jsonld_blocks: list[str] = []
        self.stylesheets: list[str] = []
        self.scripts: list[str] = []
        self.has_minimap = False
        self._in_jsonld = False
        self._jsonld_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        t = tag.lower()
        if t in ("a", "link") and attr_map.get("href"):
            self.links.append((t, attr_map["href"].strip()))

        if t == "html" and "lang" in attr_map:
            self.html_lang = attr_map["lang"].strip().lower()
            self.html_dir = attr_map.get("dir", "").strip().lower()
        elif t == "meta":
            name = attr_map.get("name", "").strip().lower()
            http_equiv = attr_map.get("http-equiv", "").strip().lower()
            content = attr_map.get("content", "").strip()
            if name == "robots" and content:
                self.robots.append(content.lower())
            if attr_map.get("property") == "og:locale:alternate":
                self.alternate_locales.append(content)
            if http_equiv == "refresh":
                self.is_redirect = True
        elif t == "link":
            rels = {r.lower() for r in attr_map.get("rel", "").split() if r}
            href = attr_map.get("href", "").strip()
            if "canonical" in rels and href:
                self.canonical = href
            if "alternate" in rels and "hreflang" in attr_map and href:
                self.hreflangs.append((attr_map["hreflang"].lower(), href))
            if "stylesheet" in rels and href:
                self.stylesheets.append(href)
        elif t == "script":
            stype = attr_map.get("type", "").strip().lower()
            src = attr_map.get("src", "").strip()
            if src:
                self.scripts.append(src)
            if stype == "application/ld+json":
                self._in_jsonld = True
                self._jsonld_buf = []
        if "data-skimo-minimap" in attr_map:
            self.has_minimap = True

    def handle_data(self, data: str) -> None:
        if self._in_jsonld:
            self._jsonld_buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "script" and self._in_jsonld:
            self.jsonld_blocks.append("".join(self._jsonld_buf).strip())
            self._in_jsonld = False
            self._jsonld_buf = []


def file_to_expected_url(site_dir: Path, html_path: Path) -> str:
    rel = html_path.relative_to(site_dir).as_posix()
    if rel == "index.html":
        return f"{SITE_ORIGIN}/"
    if rel.endswith("/index.html"):
        return f"{SITE_ORIGIN}/{rel[:-len('index.html')]}"
    return f"{SITE_ORIGIN}/{rel}"


def is_published_persian_alternate(hreflang: str, href: str) -> bool:
    """Persian companions live on kavehrs.com and are outside this _site tree."""
    return hreflang == "fa" and bool(PERSIAN_NOTE_RE.match(href))


def url_to_site_file(site_dir: Path, url: str) -> Path | None:
    parsed = urlparse(url)
    if f"{parsed.scheme}://{parsed.netloc}" != SITE_ORIGIN:
        return None
    path = parsed.path
    if not path or path == "/":
        cand = site_dir / "index.html"
        return cand if cand.is_file() else None
    rel = path.lstrip("/")
    if rel.endswith("/"):
        cand = site_dir / rel / "index.html"
    else:
        cand = site_dir / rel
        if cand.is_dir():
            cand = cand / "index.html"
    return cand if cand.is_file() else None


def validate_jsonld_node(node: object, rel: str, idx: int, errors: list[str]) -> None:
    if not isinstance(node, dict):
        errors.append(f"{rel}: JSON-LD block #{idx} node must be a JSON object")
        return

    raw_type = node.get("@type")
    if isinstance(raw_type, list):
        types = [t for t in raw_type if isinstance(t, str) and t.strip()]
    elif isinstance(raw_type, str) and raw_type.strip():
        types = [raw_type.strip()]
    else:
        types = []

    if not types:
        errors.append(f"{rel}: JSON-LD block #{idx} missing @type")
        return

    for tname in types:
        required = REQUIRED_FIELDS_BY_TYPE.get(tname, ())
        for field in required:
            val = node.get(field)
            if val is None or val == "" or val == []:
                errors.append(f"{rel}: JSON-LD block #{idx} ({tname}) missing required field '{field}'")

        if tname == "BreadcrumbList":
            items = node.get("itemListElement")
            if isinstance(items, list):
                for pos, item in enumerate(items, start=1):
                    if not isinstance(item, dict):
                        errors.append(f"{rel}: JSON-LD BreadcrumbList item #{pos} is not an object")
                        continue
                    for f in ("position", "name", "item"):
                        if not item.get(f):
                            errors.append(f"{rel}: JSON-LD BreadcrumbList item #{pos} missing '{f}'")


def validate_jsonld_block(raw: str, rel: str, idx: int, errors: list[str]) -> None:
    if not raw:
        errors.append(f"{rel}: JSON-LD block #{idx} is empty")
        return
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        errors.append(f"{rel}: JSON-LD block #{idx} invalid JSON: {exc}")
        return

    roots = data if isinstance(data, list) else [data]
    if not roots:
        errors.append(f"{rel}: JSON-LD block #{idx} is an empty array")
        return

    for root in roots:
        if not isinstance(root, dict):
            errors.append(f"{rel}: JSON-LD block #{idx} root entry must be an object")
            continue
        ctx = root.get("@context")
        ctx_str = json.dumps(ctx) if ctx is not None else ""
        if "schema.org" not in ctx_str:
            errors.append(f"{rel}: JSON-LD block #{idx} missing schema.org @context")
        if "@graph" in root:
            graph = root["@graph"]
            if not isinstance(graph, list) or not graph:
                errors.append(f"{rel}: JSON-LD block #{idx} @graph must be a non-empty list")
            else:
                for node in graph:
                    validate_jsonld_node(node, rel, idx, errors)
        else:
            validate_jsonld_node(root, rel, idx, errors)


def edition_of_path(path: str, edition_codes: list[str]) -> str | None:
    first = path.lstrip("/").split("/", 1)[0]
    return first if first in edition_codes else None


def validate_edition_page(
    rel: str,
    hp: PageMetadataParser,
    editions: list[dict],
    active_codes: list[str],
    errors: list[str],
) -> None:
    all_codes = codes(editions)
    by_code = {entry["code"]: entry for entry in editions}
    page_lang = by_code.get(hp.html_lang or "")
    if page_lang and hp.html_dir != page_lang.get("direction", "ltr"):
        errors.append(f"{rel}: <html dir='{hp.html_dir}'> does not match edition '{hp.html_lang}'")

    for tag, href in hp.links:
        exempt = f"/{rel}".startswith(COMPANION_LINK_EXEMPT_PREFIX)
        if hp.html_lang == "fa" and not exempt and is_companion_article(href):
            errors.append(f"{rel}: Persian page links to a kavehrs.com article: {href}")
        parsed = urlparse(href)
        if parsed.netloc and f"{parsed.scheme}://{parsed.netloc}" != SITE_ORIGIN:
            continue
        target = edition_of_path(parsed.path, all_codes) if parsed.path.startswith("/") else None
        if target is None:
            continue
        if target not in active_codes:
            errors.append(f"{rel}: <{tag}> points to switched-off edition '{target}': {href}")
        elif not by_code[target].get("has_journal") and parsed.path.startswith(f"/{target}/blog/"):
            errors.append(f"{rel}: <{tag}> points to a blog that edition '{target}' does not have: {href}")
    if page_lang and not page_lang.get("has_journal"):
        for tag, href in hp.links:
            path = urlparse(href).path
            if path.startswith("/blog/") or path.endswith("/blog/feed.xml"):
                errors.append(f"{rel}: edition '{hp.html_lang}' has no journal but <{tag}> links to {href}")


def validate_live_pages(site_dir: Path, editions: list[dict], active_codes: list[str], preview: bool, build_time: datetime, errors: list[str]) -> None:
    gated = [entry["code"] for entry in editions if entry.get("page_by_page")]
    if not gated:
        return
    for code in gated:
        if code not in active_codes:
            continue
        allowed = {
            url
            for _, url, data in edition_sources(code)
            if (preview or is_live(data)) and not is_scheduled(data, build_time)
        }
        built = set()
        for path in (site_dir / code).rglob("*"):
            if path.is_file():
                built.add("/" + path.relative_to(site_dir).as_posix().removesuffix("index.html"))
        for url in sorted(built - allowed):
            errors.append(f"{url}: built, but its source is not marked 'published: true' or is scheduled for later")
        for url in sorted(allowed - built):
            errors.append(f"{url}: marked 'published: true' but missing from the build")

    mention = re.compile(
        rf"(?:{re.escape(SITE_ORIGIN)}|(?<![\w.:/-]))(/(?:{'|'.join(gated)})/[^\s\"'<>()\\?#&,;|]*)"
    )
    for path in sorted(site_dir.rglob("*")):
        if path.suffix not in (".html", ".xml", ".json", ".txt"):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for url in sorted(set(mention.findall(text))):
            if url_to_site_file(site_dir, SITE_ORIGIN + url) is None:
                errors.append(f"{path.relative_to(site_dir).as_posix()}: mentions {url}, which is not live")


def validate_review_notices(site_dir: Path, editions: list[dict], active_codes: list[str], errors: list[str]) -> None:
    for entry in editions:
        code = entry["code"]
        if code not in active_codes or not entry.get("page_review_notice"):
            continue
        label = load_strings(code)["glossary_expert_review_pending"]
        for _, url, data in edition_sources(code):
            if data.get("expert_review_status") != "pending_external_review":
                continue
            built = url_to_site_file(site_dir, SITE_ORIGIN + url)
            if built and label not in built.read_text(encoding="utf-8"):
                errors.append(f"{url}: pending external review, but the page does not say so")


def validate_xml_and_json_files(
    site_dir: Path, editions: list[dict], preview: bool, errors: list[str]
) -> tuple[int, int]:
    active = published(editions, preview)
    enabled_codes = codes(published(editions))
    json_checked = 0
    json_files = {"search.json": True, "map-data.json": True}
    for code in codes(active):
        entry = next(item for item in editions if item["code"] == code)
        live = {url for _, url, data in edition_sources(code) if is_live(data)} if entry.get("page_by_page") else None
        for name in ("search.json", "map-data.json"):
            if live is None:
                json_files[f"{code}/{name}"] = code in enabled_codes
            elif f"/{code}/{name}" in live:
                json_files[f"{code}/{name}"] = False
    for jrel, must_have_items in json_files.items():
        jpath = site_dir / jrel
        if not jpath.is_file():
            errors.append(f"{jrel}: expected built JSON file is missing")
            continue
        try:
            parsed = json.loads(jpath.read_text(encoding="utf-8"))
            if not isinstance(parsed, list) or (must_have_items and len(parsed) == 0):
                errors.append(f"{jrel}: expected non-empty JSON array")
        except Exception as exc:
            errors.append(f"{jrel}: invalid JSON: {exc}")
        json_checked += 1

    xml_checked = 0
    xml_files = sorted(
        list(site_dir.glob("sitemap*.xml"))
        + [site_dir / "blog" / "feed.xml"]
        + [
            site_dir / entry["code"] / "blog" / "feed.xml"
            for entry in active
            if entry.get("has_journal")
        ]
    )
    ns = {
        "sm": "http://www.sitemaps.org/schemas/sitemap/0.9",
        "xhtml": "http://www.w3.org/1999/xhtml",
    }

    sitemap_hreflangs: dict[str, dict[str, str]] = {}
    for xpath in xml_files:
        rel = xpath.relative_to(site_dir).as_posix()
        if not xpath.is_file():
            errors.append(f"{rel}: expected XML file is missing")
            continue
        try:
            tree = ET.parse(xpath)
            root = tree.getroot()
        except Exception as exc:
            errors.append(f"{rel}: invalid XML: {exc}")
            continue
        xml_checked += 1

        if rel.startswith("sitemap-") and rel.endswith(".xml"):
            for url_el in root.findall("sm:url", ns):
                loc_el = url_el.find("sm:loc", ns)
                if loc_el is None or not (loc_el.text or "").strip():
                    errors.append(f"{rel}: <url> missing <loc>")
                    continue
                loc = loc_el.text.strip()
                if url_to_site_file(site_dir, loc) is None:
                    errors.append(f"{rel}: sitemap <loc> does not resolve in _site: {loc}")
                links: dict[str, str] = {}
                for xel in url_el.findall("xhtml:link", ns):
                    if xel.attrib.get("rel") == "alternate" and "hreflang" in xel.attrib:
                        hl = xel.attrib["hreflang"].lower()
                        href = xel.attrib.get("href", "").strip()
                        if hl in links:
                            errors.append(f"{rel}: duplicate xhtml:link hreflang='{hl}' on {loc}")
                        links[hl] = href
                        if is_published_persian_alternate(hl, href):
                            continue
                        if hl == "fa" and "fa" not in codes(active):
                            errors.append(
                                f"{rel}: xhtml:link hreflang='fa' must point to a published "
                                f"{KAVEHRS_ORIGIN}/blog/... companion note, got {href}"
                            )
                            continue
                        if url_to_site_file(site_dir, href) is None:
                            errors.append(f"{rel}: xhtml:link hreflang='{hl}' target missing in _site: {href}")
                if links:
                    sitemap_hreflangs[loc] = links

    # Verify XML sitemap hreflang reciprocity
    for loc, links in sitemap_hreflangs.items():
        if "x-default" not in links:
            errors.append(f"sitemap XML: {loc} missing x-default xhtml:link")
        for hl, target in links.items():
            if is_published_persian_alternate(hl, target):
                continue
            target_links = sitemap_hreflangs.get(target)
            if target_links is None:
                errors.append(f"sitemap XML: {loc} hreflang='{hl}' points to {target} which is not in any child sitemap")
                continue
            if target_links != links:
                errors.append(
                    f"sitemap XML: non-reciprocal hreflang cluster between {loc} and {target}"
                )

    return json_checked, xml_checked


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate SKIMO built _site SEO, JSON-LD, and hreflang reciprocity.")
    parser.add_argument("--site-dir", default="_site", help="Path to built Jekyll _site directory")
    parser.add_argument(
        "--preview-editions",
        action="store_true",
        help="The site was built with _config_preview.yml, so switched-off editions are expected",
    )
    parser.add_argument("--build-time", help="ISO time the site was built at (default: from the built files)")
    args = parser.parse_args()

    site_dir = Path(args.site_dir).resolve()
    if not site_dir.is_dir():
        print(f"ERROR: Site directory not found: {site_dir}", file=sys.stderr)
        return 1

    if args.build_time:
        build_time = datetime.fromisoformat(args.build_time)
    else:
        built_file = site_dir / "index.html"
        build_time = datetime.fromtimestamp(built_file.stat().st_mtime if built_file.is_file() else time.time(), timezone.utc)
    if build_time.tzinfo is None:
        build_time = build_time.replace(tzinfo=timezone.utc)

    errors: list[str] = []
    editions = load_editions()
    active_codes = codes(published(editions, args.preview_editions))
    for code in codes(editions):
        if code not in active_codes and (site_dir / code).exists():
            errors.append(f"{code}/: edition is switched off in languages.yml but was built")
    validate_live_pages(site_dir, editions, active_codes, args.preview_editions, build_time, errors)
    validate_review_notices(site_dir, editions, active_codes, errors)

    html_files = sorted(site_dir.rglob("*.html"))
    if not html_files:
        print(f"ERROR: No HTML files found under {site_dir}", file=sys.stderr)
        return 1

    indexable_hreflangs: dict[str, dict[str, str]] = {}
    indexable_files: dict[str, str] = {}
    jsonld_count = 0
    redirect_count = 0
    noindex_count = 0
    lazy_map_pages = 0

    for html_path in html_files:
        rel = html_path.relative_to(site_dir).as_posix()
        raw_html = html_path.read_text(encoding="utf-8", errors="replace")

        if UNIX_TS_ASSET_RE.search(raw_html):
            errors.append(f"{rel}: found 10-digit Unix timestamp cache-buster (?v=...) instead of commit SHA")

        hp = PageMetadataParser()
        hp.feed(raw_html)
        hp.close()

        if hp.is_redirect:
            redirect_count += 1
            continue

        validate_edition_page(rel, hp, editions, active_codes, errors)

        # Validate every JSON-LD block even on noindex pages
        for idx, block in enumerate(hp.jsonld_blocks, start=1):
            validate_jsonld_block(block, rel, idx, errors)
            jsonld_count += 1

        # Lazy Leaflet verification on destination & route detail pages with minimaps
        if hp.has_minimap:
            lazy_map_pages += 1
            if any("leaflet.css" in s for s in hp.stylesheets):
                errors.append(f"{rel}: minimap page eagerly loads leaflet.css in <head> (should be lazy-loaded)")
            if any("leaflet.js" in s for s in hp.scripts):
                errors.append(f"{rel}: minimap page eagerly loads leaflet.js (should be lazy-loaded)")
            if not any("map-lazy.js" in s for s in hp.scripts):
                errors.append(f"{rel}: minimap page missing map-lazy.js loader")

        is_noindex = any("noindex" in r for r in hp.robots) or rel == "404.html"
        if is_noindex:
            noindex_count += 1
            continue

        expected_url = file_to_expected_url(site_dir, html_path)
        if not hp.canonical:
            errors.append(f"{rel}: missing <link rel='canonical'>")
        elif hp.canonical != expected_url:
            errors.append(f"{rel}: canonical '{hp.canonical}' != expected '{expected_url}'")

        if not hp.jsonld_blocks:
            errors.append(f"{rel}: indexable page emits 0 JSON-LD blocks")

        hreflang_map: dict[str, str] = {}
        for hl, href in hp.hreflangs:
            if hl in hreflang_map:
                errors.append(f"{rel}: duplicate hreflang='{hl}'")
            hreflang_map[hl] = href
            if is_published_persian_alternate(hl, href):
                continue
            if hl == "fa" and "fa" not in active_codes:
                errors.append(
                    f"{rel}: hreflang='fa' must point to a published {KAVEHRS_ORIGIN}/blog/... "
                    f"companion note, got {href}"
                )
                continue
            if url_to_site_file(site_dir, href) is None:
                errors.append(f"{rel}: hreflang='{hl}' target does not exist in _site: {href}")

        if not all(hp.alternate_locales):
            errors.append(f"{rel}: empty og:locale:alternate")

        if not hreflang_map:
            errors.append(f"{rel}: indexable page missing hreflang annotations")
        else:
            if "x-default" not in hreflang_map:
                errors.append(f"{rel}: missing hreflang='x-default'")
            if expected_url == f"{SITE_ORIGIN}/":
                if hreflang_map.get("x-default") != expected_url:
                    errors.append(f"{rel}: root landing x-default must point to {expected_url}")
            else:
                if hp.html_lang and hreflang_map.get(hp.html_lang) != expected_url:
                    errors.append(
                        f"{rel}: missing or mismatched self-referencing hreflang='{hp.html_lang}' "
                        f"(got '{hreflang_map.get(hp.html_lang)}', expected '{expected_url}')"
                    )

        indexable_hreflangs[expected_url] = hreflang_map
        indexable_files[expected_url] = rel

    # Strict HTML hreflang reciprocity across all indexable pages
    for url, hl_map in indexable_hreflangs.items():
        rel = indexable_files[url]
        for hl, target in hl_map.items():
            if is_published_persian_alternate(hl, target):
                continue
            target_map = indexable_hreflangs.get(target)
            if target_map is None:
                errors.append(
                    f"{rel}: hreflang='{hl}' points to {target} which is not an indexable page "
                    f"(missing, redirect, or noindex)"
                )
                continue
            if target_map != hl_map:
                errors.append(
                    f"{rel}: non-reciprocal hreflang cluster with {target} "
                    f"({sorted(hl_map.items())} != {sorted(target_map.items())})"
                )

    json_checked, xml_checked = validate_xml_and_json_files(site_dir, editions, args.preview_editions, errors)

    print(
        f"Audited {len(html_files)} HTML files "
        f"({len(indexable_hreflangs)} indexable, {noindex_count} noindex, {redirect_count} redirects), "
        f"{jsonld_count} JSON-LD blocks, {lazy_map_pages} lazy-minimap pages, "
        f"{json_checked} JSON indexes, and {xml_checked} XML files."
    )

    if errors:
        print(f"SEO/JSON-LD/Hreflang validation failed with {len(errors)} error(s):", file=sys.stderr)
        for err in errors[:100]:
            print(f"  ERROR: {err}", file=sys.stderr)
        if len(errors) > 100:
            print(f"  ... and {len(errors) - 100} more error(s).", file=sys.stderr)
        return 1

    print("SEO, JSON-LD, hreflang reciprocity, and lazy-map validation passed with 0 errors.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
