#!/usr/bin/env python3
"""
SKIMO scheduled search-engine pings (WebSub + IndexNow).

Modes:
  feeds   — WebSub publish for each language Atom feed (Google/subscribers)
            and IndexNow submit of the same feed URLs (Bing / IndexNow network).
  article — IndexNow submit of exactly one blog article URL, chosen
            deterministically from whole hours since SEARCH_PING_START.

Facts encoded here (do not invent retired endpoints):
  - Google retired its sitemap/RSS ping endpoint in 2023. Google is notified
    about feed updates via WebSub (PubSubHubbub), not a general URL ping API.
  - Bing retired its sitemap ping; IndexNow (api.indexnow.org) is the working
    path for Bing and other IndexNow participants.
  - Google has no general URL-ping API (Indexing API is JobPosting/livestream
    only), so the :30 article slot is IndexNow-only and is not delivered to Google.

Key resolution: committed public <key>.txt at repo root, with optional
INDEXNOW_KEY env override (see scripts/indexnow_key.py).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Iterable

ROOT = Path(__file__).resolve().parent.parent


def _load_indexnow_key_mod():
    path = Path(__file__).resolve().parent / "indexnow_key.py"
    spec = importlib.util.spec_from_file_location("skimo_indexnow_key", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


_ikey = _load_indexnow_key_mod()

# Fixed epoch for the deterministic article-slot cursor. Slot n = whole hours
# since this instant (UTC). Index = min(n, N-1) into the ascending article list.
# Chosen as 2026-12-06T00:00:00Z so the first :30 run on/after that date starts
# at the oldest article (owner-approved search-ping schedule: 2026-12-05).
SEARCH_PING_START = datetime(2026, 12, 6, 0, 0, 0, tzinfo=timezone.utc)

DEFAULT_HOST = "skimo.info"
DEFAULT_BASE_URL = f"https://{DEFAULT_HOST}"
WEBSUB_HUB = "https://pubsubhubbub.appspot.com/"
INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"
USER_AGENT = "SKIMO-SearchPings/1.0 (+https://skimo.info)"
ATOM_NS = {"a": "http://www.w3.org/2005/Atom"}
POST_DATE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-(.+)$")

FEED_PATHS = (
    "/en/blog/feed.xml",
    "/de/blog/feed.xml",
    "/fr/blog/feed.xml",
)

HttpPoster = Callable[[str, bytes | None, dict[str, str], str], tuple[int, str]]


@dataclass(frozen=True)
class Article:
    url: str
    published: datetime
    path: str


@dataclass(frozen=True)
class PingResult:
    action: str
    target: str
    status: str
    http_status: int | None = None
    detail: str = ""


def get_indexnow_key() -> str:
    return _ikey.get_indexnow_key()


def validate_key(key: str) -> bool:
    return _ikey.validate_key(key)


def default_http(
    url: str,
    data: bytes | None,
    headers: dict[str, str],
    method: str,
) -> tuple[int, str]:
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return int(resp.status), body
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace") if exc.fp else ""
        return int(exc.code), body


def feed_urls(base_url: str = DEFAULT_BASE_URL) -> list[str]:
    base = base_url.rstrip("/")
    return [f"{base}{path}" for path in FEED_PATHS]


def parse_front_matter_date(text: str) -> datetime | None:
    m = re.match(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.S)
    if not m:
        return None
    for line in m.group(1).splitlines():
        if not line.startswith("date:"):
            continue
        raw = line.split(":", 1)[1].strip().strip('"').strip("'")
        if not raw:
            return None
        # Accept YYYY-MM-DD or ISO datetime
        try:
            if len(raw) == 10:
                return datetime.strptime(raw, "%Y-%m-%d").replace(tzinfo=timezone.utc)
            return datetime.fromisoformat(raw.replace("Z", "+00:00")).astimezone(timezone.utc)
        except ValueError:
            return None
    return None


def article_url_from_post(rel_path: Path, text: str, host: str = DEFAULT_HOST) -> str | None:
    """Map `_posts/<lang>/<YYYY-MM-DD-slug>.md` to its public URL."""
    parts = rel_path.parts
    if len(parts) < 3 or parts[0] != "_posts":
        return None
    lang = parts[1]
    stem = rel_path.stem
    m = POST_DATE_RE.match(stem)
    if not m:
        return None
    slug = m.group(2)

    # Respect explicit slug / permalink / draft / noindex when present
    fm_date = None
    status = "published"
    noindex = False
    sitemap = True
    permalink = ""
    explicit_slug = ""
    for line in (re.match(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.S) or [None, ""])[1].splitlines():
        if line.startswith("status:"):
            status = line.split(":", 1)[1].strip().strip('"').strip("'").lower()
        elif line.startswith("noindex:"):
            noindex = line.split(":", 1)[1].strip().lower() == "true"
        elif line.startswith("sitemap:"):
            sitemap = line.split(":", 1)[1].strip().lower() != "false"
        elif line.startswith("permalink:"):
            permalink = line.split(":", 1)[1].strip().strip('"').strip("'")
        elif line.startswith("slug:"):
            explicit_slug = line.split(":", 1)[1].strip().strip('"').strip("'")
        elif line.startswith("date:"):
            fm_date = line  # parsed separately

    if status == "draft" or noindex or not sitemap:
        return None
    if permalink:
        path = permalink if permalink.startswith("/") else f"/{permalink}"
        if not path.endswith("/"):
            path += "/"
        return f"https://{host}{path}"
    if explicit_slug:
        slug = explicit_slug
    return f"https://{host}/{lang}/blog/{slug}/"


def list_articles_from_posts(
    posts_dir: Path | None = None,
    host: str = DEFAULT_HOST,
) -> list[Article]:
    """Published blog articles sorted by publish date ascending, then URL."""
    base = posts_dir if posts_dir is not None else ROOT / "_posts"
    articles: list[Article] = []
    if not base.is_dir():
        return articles

    for path in sorted(base.rglob("*.md")):
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        rel = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
        # Prefer date from filename; fall back to front matter
        stem_m = POST_DATE_RE.match(path.stem)
        if stem_m:
            published = datetime.strptime(stem_m.group(1), "%Y-%m-%d").replace(tzinfo=timezone.utc)
        else:
            published = parse_front_matter_date(text)
            if published is None:
                continue
        url = article_url_from_post(rel if isinstance(rel, Path) else Path(rel), text, host=host)
        if not url:
            # When posts_dir is a temp fixture, rel may not start with _posts —
            # rebuild using path relative to posts_dir parent.
            try:
                fake_rel = Path("_posts") / path.relative_to(base)
            except ValueError:
                continue
            url = article_url_from_post(fake_rel, text, host=host)
        if not url:
            continue
        articles.append(Article(url=url, published=published, path=str(path)))

    articles.sort(key=lambda a: (a.published, a.url))
    return articles


def whole_hours_since(start: datetime, now: datetime) -> int:
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    if start.tzinfo is None:
        start = start.replace(tzinfo=timezone.utc)
    delta = now.astimezone(timezone.utc) - start.astimezone(timezone.utc)
    hours = int(delta.total_seconds() // 3600)
    return max(0, hours)


def article_slot_index(n_articles: int, now: datetime, start: datetime = SEARCH_PING_START) -> int:
    if n_articles <= 0:
        raise ValueError("article list is empty")
    n = whole_hours_since(start, now)
    return min(n, n_articles - 1)


def select_article(
    articles: list[Article],
    now: datetime | None = None,
    start: datetime = SEARCH_PING_START,
) -> tuple[Article, int, int]:
    """Return (article, index, whole_hours_n)."""
    if not articles:
        raise ValueError("no published articles found under _posts/")
    moment = now or datetime.now(timezone.utc)
    n = whole_hours_since(start, moment)
    idx = min(n, len(articles) - 1)
    return articles[idx], idx, n


def _atom_links(root: ET.Element, rel: str) -> list[str]:
    hrefs = [
        el.get("href", "").strip()
        for el in root.findall("a:link", ATOM_NS)
        if el.get("rel") == rel
    ]
    if hrefs:
        return hrefs
    return [
        el.get("href", "").strip()
        for el in root.findall("{http://www.w3.org/2005/Atom}link")
        if el.get("rel") == rel
    ]


def validate_atom_feed(
    feed_url: str,
    *,
    http: HttpPoster = default_http,
    body: bytes | None = None,
    require_hub: bool = False,
) -> tuple[str, str]:
    """Fetch (unless body given) and validate Atom feed structure + self/hub links.

    Returns (status, detail) where status is 'ok', 'warning', or 'error'.
    Missing hub is a warning by default so the first post-merge ping can still
    WebSub-publish while Pages finishes deploying the hub declaration; set
    require_hub=True for strict checks (unit tests).
    """
    if body is None:
        status, text = http(
            feed_url,
            None,
            {"User-Agent": USER_AGENT, "Accept": "application/atom+xml, application/xml, text/xml"},
            "GET",
        )
        if status != 200:
            return "error", f"HTTP {status} fetching feed"
        body = text.encode("utf-8")

    try:
        root = ET.fromstring(body)
    except ET.ParseError as exc:
        return "error", f"XML parse error: {exc}"

    tag = root.tag.rsplit("}", 1)[-1]
    if tag != "feed":
        return "error", f"expected Atom <feed>, got <{tag}>"

    self_hrefs = _atom_links(root, "self")
    hub_hrefs = _atom_links(root, "hub")

    if not self_hrefs:
        return "error", "missing Atom link rel=self"
    if feed_url.rstrip("/") not in {h.rstrip("/") for h in self_hrefs}:
        return "error", f"rel=self href {self_hrefs!r} does not match feed URL"

    if not hub_hrefs:
        msg = "missing Atom link rel=hub (WebSub discovery incomplete until next Pages deploy)"
        return ("error" if require_hub else "warning"), msg
    if WEBSUB_HUB.rstrip("/") not in {h.rstrip("/") for h in hub_hrefs}:
        msg = f"rel=hub href {hub_hrefs!r} does not include {WEBSUB_HUB}"
        return ("error" if require_hub else "warning"), msg

    return "ok", "valid Atom feed with self + hub"


def websub_publish(
    feed_url: str,
    *,
    hub: str = WEBSUB_HUB,
    dry_run: bool = False,
    http: HttpPoster = default_http,
) -> PingResult:
    if dry_run:
        return PingResult("websub", feed_url, "dry-run", detail=f"would POST hub.mode=publish to {hub}")

    form = urllib.parse.urlencode({"hub.mode": "publish", "hub.url": feed_url}).encode("utf-8")
    status, body = http(
        hub,
        form,
        {
            "Content-Type": "application/x-www-form-urlencoded; charset=utf-8",
            "User-Agent": USER_AGENT,
        },
        "POST",
    )
    # Google's hub historically returns 204 No Content on success; 2xx is fine.
    ok = 200 <= status < 300
    return PingResult(
        action="websub",
        target=feed_url,
        status="ok" if ok else "error",
        http_status=status,
        detail=(body[:200] if body else "").strip(),
    )


def indexnow_submit(
    urls: Iterable[str],
    *,
    host: str = DEFAULT_HOST,
    dry_run: bool = False,
    http: HttpPoster = default_http,
    endpoint: str = INDEXNOW_ENDPOINT,
) -> list[PingResult]:
    key = get_indexnow_key()
    url_list = [u for u in urls if isinstance(u, str) and u.startswith(f"https://{host}/")]
    results: list[PingResult] = []

    if not key:
        for u in url_list or ["(none)"]:
            results.append(
                PingResult(
                    action="indexnow",
                    target=u if url_list else "(no urls)",
                    status="skipped",
                    detail=(
                        "No IndexNow key found (commit repo-root <key>.txt or set "
                        "optional INDEXNOW_KEY override); skipping IndexNow."
                    ),
                )
            )
        return results

    if not validate_key(key):
        results.append(
            PingResult(
                action="indexnow",
                target=host,
                status="error",
                detail="IndexNow key format invalid (expected 8-128 alphanumeric or hyphen characters).",
            )
        )
        return results

    if not url_list:
        results.append(PingResult("indexnow", host, "skipped", detail="no URLs to submit"))
        return results

    if dry_run:
        for u in url_list:
            results.append(
                PingResult(
                    action="indexnow",
                    target=u,
                    status="dry-run",
                    detail=f"would POST to {endpoint}",
                )
            )
        return results

    key_location = f"https://{host}/{key}.txt"
    payload = json.dumps(
        {
            "host": host,
            "key": key,
            "keyLocation": key_location,
            "urlList": url_list,
        }
    ).encode("utf-8")
    status, body = http(
        endpoint,
        payload,
        {
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": USER_AGENT,
        },
        "POST",
    )
    ok = status in (200, 202)
    for u in url_list:
        results.append(
            PingResult(
                action="indexnow",
                target=u,
                status="ok" if ok else "error",
                http_status=status,
                detail=(body[:200] if body else "").strip(),
            )
        )
    return results


def run_feed_pings(
    *,
    base_url: str = DEFAULT_BASE_URL,
    dry_run: bool = False,
    skip_validate: bool = False,
    require_hub: bool = False,
    http: HttpPoster = default_http,
    feed_bodies: dict[str, bytes] | None = None,
) -> list[PingResult]:
    results: list[PingResult] = []
    urls = feed_urls(base_url)
    publishable: list[str] = []
    for feed_url in urls:
        body = feed_bodies.get(feed_url) if feed_bodies else None
        if not skip_validate:
            status, detail = validate_atom_feed(
                feed_url, http=http, body=body, require_hub=require_hub
            )
            results.append(
                PingResult(
                    action="validate-feed",
                    target=feed_url,
                    status=status,
                    detail=detail,
                )
            )
            if status == "error":
                continue
        publishable.append(feed_url)
        results.append(websub_publish(feed_url, dry_run=dry_run, http=http))

    if publishable:
        results.extend(indexnow_submit(publishable, dry_run=dry_run, http=http))
    return results


def run_article_ping(
    *,
    now: datetime | None = None,
    start: datetime = SEARCH_PING_START,
    posts_dir: Path | None = None,
    dry_run: bool = False,
    http: HttpPoster = default_http,
) -> list[PingResult]:
    articles = list_articles_from_posts(posts_dir=posts_dir)
    if not articles:
        return [
            PingResult(
                action="article-select",
                target="(none)",
                status="error",
                detail="no published articles found under _posts/",
            )
        ]
    article, idx, n = select_article(articles, now=now, start=start)
    results = [
        PingResult(
            action="article-select",
            target=article.url,
            status="ok",
            detail=(
                f"index={idx}/{len(articles) - 1} whole_hours_n={n} "
                f"published={article.published.date().isoformat()} "
                f"start={start.isoformat()}"
            ),
        )
    ]
    results.extend(indexnow_submit([article.url], dry_run=dry_run, http=http))
    return results


def log_results(results: list[PingResult]) -> None:
    for r in results:
        http_bit = f" HTTP {r.http_status}" if r.http_status is not None else ""
        detail = f" — {r.detail}" if r.detail else ""
        print(f"[{r.status}] {r.action}: {r.target}{http_bit}{detail}")


def exit_code_for(results: list[PingResult]) -> int:
    """Hard-fail only on hard errors; soft-skips and dry-runs are success."""
    for r in results:
        if r.status == "error":
            return 1
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="SKIMO search-engine pings (WebSub + IndexNow)")
    p.add_argument(
        "mode",
        choices=("feeds", "article", "auto"),
        help=(
            "feeds = hourly WebSub+IndexNow feed ping; "
            "article = :30 IndexNow article ping; "
            "auto = feeds at minute 0, article at minute 30 (UTC)"
        ),
    )
    p.add_argument("--dry-run", action="store_true", help="Validate/select without network POSTs")
    p.add_argument("--base-url", default=DEFAULT_BASE_URL, help="Canonical site base URL")
    p.add_argument("--posts-dir", default="", help="Override _posts directory (tests)")
    p.add_argument(
        "--now",
        default="",
        help="Override current UTC time ISO-8601 (tests / deterministic dry runs)",
    )
    p.add_argument(
        "--start",
        default="",
        help="Override SEARCH_PING_START ISO-8601 (tests only)",
    )
    p.add_argument(
        "--skip-validate",
        action="store_true",
        help="Skip live feed fetch/validation (tests / offline)",
    )
    p.add_argument(
        "--write-urls-json",
        default="",
        help="Optional path to also write IndexNow-compatible URLs JSON for submit-indexnow.py",
    )
    return p


def parse_now(raw: str) -> datetime:
    if not raw:
        return datetime.now(timezone.utc)
    return datetime.fromisoformat(raw.replace("Z", "+00:00")).astimezone(timezone.utc)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    now = parse_now(args.now)
    start = parse_now(args.start) if args.start else SEARCH_PING_START
    posts_dir = Path(args.posts_dir) if args.posts_dir else None

    mode = args.mode
    if mode == "auto":
        minute = now.minute
        if minute < 15:
            mode = "feeds"
        elif 15 <= minute < 45:
            mode = "article"
        else:
            # Near the hour boundary: prefer feeds if closer to :00
            mode = "feeds" if minute >= 45 else "article"
        print(f"auto mode resolved to '{mode}' at {now.isoformat()}")

    if mode == "feeds":
        results = run_feed_pings(
            base_url=args.base_url,
            dry_run=args.dry_run,
            skip_validate=args.skip_validate,
        )
        if args.write_urls_json:
            payload = {"host": DEFAULT_HOST, "urls": feed_urls(args.base_url)}
            Path(args.write_urls_json).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    else:
        results = run_article_ping(
            now=now,
            start=start,
            posts_dir=posts_dir,
            dry_run=args.dry_run,
        )
        if args.write_urls_json:
            arts = list_articles_from_posts(posts_dir=posts_dir)
            art, _, _ = select_article(arts, now=now, start=start)
            payload = {"host": DEFAULT_HOST, "urls": [art.url]}
            Path(args.write_urls_json).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    log_results(results)

    skipped_indexnow = any(r.action == "indexnow" and r.status == "skipped" for r in results)
    if skipped_indexnow and not get_indexnow_key():
        print(
            "NOTE: IndexNow delivery skipped — no committed key file and no INDEXNOW_KEY override. "
            "WebSub feed publishes (Google/subscribers) still run when mode=feeds."
        )

    return exit_code_for(results)


if __name__ == "__main__":
    sys.exit(main())
