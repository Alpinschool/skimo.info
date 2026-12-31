#!/usr/bin/env python3
"""Unit tests for scripts/search_pings.py.

Run from repository root:
    python3 scripts/test_search_pings.py
"""

from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

# Ensure importlib helpers available for IndexNowKeyModuleTests

ROOT = Path(__file__).resolve().parent.parent


def _load():
    path = ROOT / "scripts" / "search_pings.py"
    spec = importlib.util.spec_from_file_location("skimo_search_pings", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules["skimo_search_pings"] = mod
    spec.loader.exec_module(mod)
    return mod


sp = _load()

SAMPLE_ATOM = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="en">
  <title>SKIMO — Test</title>
  <link href="https://skimo.info/blog/feed.xml" rel="self" type="application/atom+xml" />
  <link href="https://pubsubhubbub.appspot.com/" rel="hub" />
  <link href="https://skimo.info/blog/" rel="alternate" type="text/html" />
  <id>https://skimo.info/blog/</id>
  <updated>2026-03-10T00:00:00+00:00</updated>
  <entry>
    <title>Example</title>
    <link href="https://skimo.info/blog/example/" rel="alternate" />
    <id>https://skimo.info/blog/example/</id>
    <published>2026-03-10T00:00:00+00:00</published>
    <updated>2026-03-10T00:00:00+00:00</updated>
  </entry>
</feed>
"""


class FeedUrlTests(unittest.TestCase):
    def test_journal_feeds(self):
        urls = sp.feed_urls()
        self.assertEqual(
            urls,
            [
                "https://skimo.info/blog/feed.xml",
                "https://skimo.info/de/blog/feed.xml",
                "https://skimo.info/fr/blog/feed.xml",
                "https://skimo.info/fa/blog/feed.xml",
            ],
        )


class AtomValidationTests(unittest.TestCase):
    def test_valid_feed_with_hub(self):
        status, detail = sp.validate_atom_feed(
            "https://skimo.info/blog/feed.xml",
            body=SAMPLE_ATOM.encode("utf-8"),
            require_hub=True,
        )
        self.assertEqual(status, "ok", detail)

    def test_missing_hub_warns_by_default(self):
        body = SAMPLE_ATOM.replace(
            '<link href="https://pubsubhubbub.appspot.com/" rel="hub" />',
            "",
        ).encode("utf-8")
        status, detail = sp.validate_atom_feed(
            "https://skimo.info/blog/feed.xml",
            body=body,
        )
        self.assertEqual(status, "warning")
        self.assertIn("hub", detail.lower())

    def test_missing_hub_strict_errors(self):
        body = SAMPLE_ATOM.replace(
            '<link href="https://pubsubhubbub.appspot.com/" rel="hub" />',
            "",
        ).encode("utf-8")
        status, detail = sp.validate_atom_feed(
            "https://skimo.info/blog/feed.xml",
            body=body,
            require_hub=True,
        )
        self.assertEqual(status, "error")
        self.assertIn("hub", detail.lower())

    def test_self_mismatch_fails(self):
        status, detail = sp.validate_atom_feed(
            "https://skimo.info/de/blog/feed.xml",
            body=SAMPLE_ATOM.encode("utf-8"),
        )
        self.assertEqual(status, "error")
        self.assertIn("self", detail.lower())


class ArticleSlotTests(unittest.TestCase):
    def test_whole_hours_and_clamp(self):
        start = datetime(2026, 12, 6, 0, 0, 0, tzinfo=timezone.utc)
        now = datetime(2026, 12, 6, 5, 30, 0, tzinfo=timezone.utc)
        self.assertEqual(sp.whole_hours_since(start, now), 5)
        self.assertEqual(sp.article_slot_index(3, now, start=start), 2)  # clamp
        self.assertEqual(sp.article_slot_index(10, now, start=start), 5)

    def test_list_articles_sorted_ascending(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            posts = base / "_posts" / "en"
            posts.mkdir(parents=True)
            # Create out of order on disk
            (posts / "2026-02-10-newer.md").write_text(
                "---\nstatus: published\ndate: 2026-02-10\n---\nbody\n",
                encoding="utf-8",
            )
            (posts / "2026-01-15-older.md").write_text(
                "---\nstatus: published\ndate: 2026-01-15\n---\nbody\n",
                encoding="utf-8",
            )
            (posts / "2026-01-20-draft.md").write_text(
                "---\nstatus: draft\ndate: 2026-01-20\n---\nbody\n",
                encoding="utf-8",
            )
            # Point ROOT-relative helper: call with posts_dir = posts.parent.parent / wait
            # list_articles_from_posts expects posts_dir to be the _posts directory
            arts = sp.list_articles_from_posts(posts_dir=base / "_posts")
            self.assertEqual(len(arts), 2)
            self.assertTrue(arts[0].url.endswith("/blog/older/"))
            self.assertTrue(arts[1].url.endswith("/blog/newer/"))
            self.assertLess(arts[0].published, arts[1].published)

    def test_select_advances_then_stays_on_newest(self):
        with tempfile.TemporaryDirectory() as tmp:
            posts = Path(tmp) / "_posts" / "en"
            posts.mkdir(parents=True)
            for day, slug in ((15, "a"), (16, "b"), (17, "c")):
                (posts / f"2026-01-{day:02d}-{slug}.md").write_text(
                    f"---\nstatus: published\ndate: 2026-01-{day:02d}\n---\nx\n",
                    encoding="utf-8",
                )
            arts = sp.list_articles_from_posts(posts_dir=Path(tmp) / "_posts")
            start = datetime(2026, 12, 6, 0, 0, 0, tzinfo=timezone.utc)
            a0, i0, n0 = sp.select_article(
                arts, now=datetime(2026, 12, 6, 0, 30, tzinfo=timezone.utc), start=start
            )
            a2, i2, n2 = sp.select_article(
                arts, now=datetime(2026, 12, 6, 2, 30, tzinfo=timezone.utc), start=start
            )
            a9, i9, n9 = sp.select_article(
                arts, now=datetime(2026, 12, 6, 9, 30, tzinfo=timezone.utc), start=start
            )
            self.assertEqual((i0, n0, a0.url.rsplit("/", 2)[-2]), (0, 0, "a"))
            self.assertEqual((i2, n2, a2.url.rsplit("/", 2)[-2]), (2, 2, "c"))
            self.assertEqual((i9, n9, a9.url.rsplit("/", 2)[-2]), (2, 9, "c"))

    def test_repo_posts_are_loadable(self):
        arts = sp.list_articles_from_posts()
        self.assertGreaterEqual(len(arts), 20)
        dates = [a.published for a in arts]
        self.assertEqual(dates, sorted(dates))
        # All language editions included
        langs = {u.split("/")[3] for u in (a.url for a in arts)}
        self.assertTrue({"en", "de", "fr"}.issubset(langs))


class PingActionTests(unittest.TestCase):
    def test_websub_dry_run(self):
        r = sp.websub_publish("https://skimo.info/blog/feed.xml", dry_run=True)
        self.assertEqual(r.status, "dry-run")
        self.assertEqual(r.action, "websub")

    def test_websub_posts_form(self):
        seen = {}

        def fake_http(url, data, headers, method):
            seen["url"] = url
            seen["data"] = data
            seen["method"] = method
            return 204, ""

        r = sp.websub_publish("https://skimo.info/blog/feed.xml", http=fake_http)
        self.assertEqual(r.status, "ok")
        self.assertEqual(r.http_status, 204)
        self.assertEqual(seen["method"], "POST")
        self.assertIn(b"hub.mode=publish", seen["data"])
        self.assertIn(b"hub.url=https%3A%2F%2Fskimo.info%2Fblog%2Ffeed.xml", seen["data"])

    def test_indexnow_uses_committed_key_without_env(self):
        env = {k: v for k, v in os.environ.items() if k != "INDEXNOW_KEY"}
        with mock.patch.dict(os.environ, env, clear=True):
            key = sp.get_indexnow_key()
            self.assertTrue(key, "expected committed IndexNow key file in repo root")
            results = sp.indexnow_submit(
                ["https://skimo.info/blog/a/"],
                dry_run=True,
            )
        self.assertEqual(results[0].status, "dry-run")

    def test_indexnow_soft_skip_without_any_key(self):
        env = {k: v for k, v in os.environ.items() if k != "INDEXNOW_KEY"}
        with mock.patch.dict(os.environ, env, clear=True):
            with mock.patch.object(sp, "get_indexnow_key", return_value=""):
                results = sp.indexnow_submit(["https://skimo.info/blog/a/"], dry_run=False)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].status, "skipped")
        self.assertIn("No IndexNow key", results[0].detail)

    def test_indexnow_env_overrides_committed(self):
        with mock.patch.dict(os.environ, {"INDEXNOW_KEY": "abcd1234efgh5678"}):
            self.assertEqual(sp.get_indexnow_key(), "abcd1234efgh5678")
            results = sp.indexnow_submit(
                ["https://skimo.info/blog/a/"],
                dry_run=True,
            )
        self.assertEqual(results[0].status, "dry-run")

    def test_indexnow_posts_json(self):
        seen = {}

        def fake_http(url, data, headers, method):
            seen["url"] = url
            seen["data"] = data
            seen["headers"] = headers
            return 200, "ok"

        with mock.patch.dict(os.environ, {"INDEXNOW_KEY": "abcd1234efgh5678"}):
            results = sp.indexnow_submit(
                ["https://skimo.info/blog/a/"],
                http=fake_http,
            )
        self.assertEqual(results[0].status, "ok")
        self.assertEqual(seen["url"], sp.INDEXNOW_ENDPOINT)
        payload = seen["data"].decode("utf-8")
        self.assertIn('"urlList"', payload)
        self.assertNotIn("INDEXNOW_KEY", payload)  # key value is in JSON under "key", not env name
        self.assertIn("abcd1234efgh5678", payload)

    def test_run_feed_pings_dry_run_with_bodies(self):
        bodies = {
            "https://skimo.info/blog/feed.xml": SAMPLE_ATOM.encode(),
            "https://skimo.info/de/blog/feed.xml": SAMPLE_ATOM.replace(
                "https://skimo.info/blog/", "https://skimo.info/de/blog/"
            ).replace('xml:lang="en"', 'xml:lang="de"').encode(),
            "https://skimo.info/fr/blog/feed.xml": SAMPLE_ATOM.replace(
                "https://skimo.info/blog/", "https://skimo.info/fr/blog/"
            ).replace('xml:lang="en"', 'xml:lang="fr"').encode(),
            "https://skimo.info/fa/blog/feed.xml": SAMPLE_ATOM.replace(
                "https://skimo.info/blog/", "https://skimo.info/fa/blog/"
            ).replace('xml:lang="en"', 'xml:lang="fa"').encode(),
        }
        env = {k: v for k, v in os.environ.items() if k != "INDEXNOW_KEY"}
        with mock.patch.dict(os.environ, env, clear=True):
            results = sp.run_feed_pings(dry_run=True, feed_bodies=bodies)
        actions = [r.action for r in results]
        self.assertIn("validate-feed", actions)
        self.assertIn("websub", actions)
        self.assertIn("indexnow", actions)
        # Committed public key → IndexNow dry-run, not skipped
        indexnow = [r for r in results if r.action == "indexnow"]
        self.assertTrue(indexnow)
        self.assertTrue(all(r.status == "dry-run" for r in indexnow))
        self.assertTrue(all(r.status in {"ok", "dry-run", "skipped", "warning"} for r in results))
        self.assertEqual(sp.exit_code_for(results), 0)

    def test_main_article_dry_run(self):
        env = {k: v for k, v in os.environ.items() if k != "INDEXNOW_KEY"}
        with mock.patch.dict(os.environ, env, clear=True):
            code = sp.main(
                [
                    "article",
                    "--dry-run",
                    "--now",
                    "2026-12-06T00:30:00+00:00",
                ]
            )
        self.assertEqual(code, 0)


class IndexNowKeyModuleTests(unittest.TestCase):
    def _ikey(self):
        path = ROOT / "scripts" / "indexnow_key.py"
        spec = importlib.util.spec_from_file_location("skimo_indexnow_key_test", path)
        mod = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(mod)
        return mod

    def test_finds_committed_key(self):
        mod = self._ikey()
        key = mod.find_committed_indexnow_key()
        self.assertTrue(mod.validate_key(key))
        self.assertNotEqual(key, "c8e4f0a1b2d39567e8f1a0c4b7d6e529")  # sister-repo key must not be reused
        self.assertEqual((ROOT / f"{key}.txt").read_text(encoding="utf-8").strip(), key)

    def test_ensure_key_skips_rewrite_when_present(self):
        mod = self._ikey()
        key = mod.find_committed_indexnow_key()
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            dest = site / f"{key}.txt"
            dest.write_text(key + "\n", encoding="utf-8")
            dest.chmod(0o444)  # simulate docker read-only _site file
            out = mod.ensure_key_file_in_site(site, key)
            self.assertEqual(out, dest)
            self.assertEqual(dest.read_text(encoding="utf-8").strip(), key)


class HubDeclarationTests(unittest.TestCase):
    def test_atom_include_declares_hub(self):
        text = (ROOT / "_includes" / "atom-feed.xml").read_text(encoding="utf-8")
        self.assertIn('rel="hub"', text)
        self.assertIn("https://pubsubhubbub.appspot.com/", text)
        self.assertIn('rel="self"', text)


SAMPLE_KAVEHRS_SITEMAP = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://www.kavehrs.com/</loc>
    <lastmod>2026-12-06T00:00:00+00:00</lastmod>
  </url>
  <url>
    <loc>https://www.kavehrs.com/blog/2026-12-06-five-eaws-avalanche-problems-explained/</loc>
    <lastmod>2026-12-06T00:00:00+03:30</lastmod>
  </url>
  <url>
    <loc>https://www.kavehrs.com/blog/2007-12-13-fahishe-to-tanha-nisti/</loc>
    <lastmod>2007-12-13T00:00:00+03:30</lastmod>
  </url>
  <url>
    <loc>https://www.kavehrs.com/blog/2019-02-16-tidy-living-space/</loc>
    <lastmod>2019-02-16T00:00:00+03:30</lastmod>
  </url>
</urlset>
"""

SAMPLE_KAVEHRS_ATOM = """<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="fa-IR">
  <title>kavehrs</title>
  <link href="https://www.kavehrs.com/feed.xml" rel="self" type="application/atom+xml"/>
  <link href="https://pubsubhubbub.appspot.com/" rel="hub"/>
  <id>https://www.kavehrs.com/feed.xml</id>
  <updated>2026-12-06T00:00:00+00:00</updated>
  <entry>
    <title>EAWS</title>
    <link href="https://www.kavehrs.com/blog/2026-12-06-five-eaws-avalanche-problems-explained/" rel="alternate"/>
    <id>https://www.kavehrs.com/blog/2026-12-06-five-eaws-avalanche-problems-explained/</id>
    <published>2026-12-06T00:00:00+00:00</published>
    <updated>2026-12-06T00:00:00+00:00</updated>
  </entry>
</feed>
"""


class KavehrsProfileTests(unittest.TestCase):
    def test_sitemap_articles_sorted_include_eaws(self):
        arts = sp.list_articles_from_sitemap(
            SAMPLE_KAVEHRS_SITEMAP,
            host="www.kavehrs.com",
        )
        self.assertEqual(len(arts), 3)
        self.assertTrue(arts[0].url.endswith("/2007-12-13-fahishe-to-tanha-nisti/"))
        self.assertTrue(arts[-1].url.endswith("/2026-12-06-five-eaws-avalanche-problems-explained/"))
        self.assertTrue(any("eaws" in a.url for a in arts))

    def test_kavehrs_article_cursor_uses_their_start(self):
        arts = sp.list_articles_from_sitemap(SAMPLE_KAVEHRS_SITEMAP, host="www.kavehrs.com")
        # At START+0h → oldest
        a0, i0, n0 = sp.select_article(
            arts,
            now=datetime(2026, 12, 5, 20, 30, tzinfo=timezone.utc),
            start=sp.KAVEHRS_SEARCH_PING_START,
        )
        self.assertEqual((i0, n0), (0, 0))
        self.assertIn("2007-12-13", a0.url)
        # Far future → newest (EAWS)
        aN, iN, nN = sp.select_article(
            arts,
            now=datetime(2027, 1, 1, 0, 0, tzinfo=timezone.utc),
            start=sp.KAVEHRS_SEARCH_PING_START,
        )
        self.assertEqual(iN, 2)
        self.assertIn("eaws", aN.url)
        self.assertGreater(nN, 2)

    def test_kavehrs_feed_dry_run_uses_public_key(self):
        bodies = {"https://www.kavehrs.com/feed.xml": SAMPLE_KAVEHRS_ATOM.encode()}
        results = sp.run_feed_pings(
            dry_run=True,
            feed_bodies=bodies,
            profile=sp.KAVEHRS_PROFILE,
        )
        indexnow = [r for r in results if r.action == "indexnow"]
        targets = {r.target for r in indexnow}
        self.assertIn("https://www.kavehrs.com/feed.xml", targets)
        self.assertIn("https://www.kavehrs.com/sitemap.xml", targets)
        self.assertTrue(all(r.status == "dry-run" for r in indexnow))
        self.assertEqual(sp.resolve_indexnow_key(sp.KAVEHRS_PROFILE), sp.KAVEHRS_INDEXNOW_KEY)

    def test_kavehrs_article_dry_run_from_sitemap_body(self):
        results = sp.run_article_ping(
            dry_run=True,
            now=datetime(2026, 12, 5, 20, 30, tzinfo=timezone.utc),
            profile=sp.KAVEHRS_PROFILE,
            sitemap_body=SAMPLE_KAVEHRS_SITEMAP.encode(),
        )
        select = next(r for r in results if r.action == "article-select")
        self.assertEqual(select.status, "ok")
        self.assertIn("2007-12-13", select.target)
        self.assertTrue(any(r.action == "indexnow" and r.status == "dry-run" for r in results))

    def test_main_kavehrs_article_dry_run(self):
        # Patch fetch so main() does not hit the network for the sitemap.
        fake_sitemap = SAMPLE_KAVEHRS_SITEMAP.encode()

        def fake_fetch(url, *, http=None, user_agent=None):
            return 200, fake_sitemap

        with mock.patch.object(sp, "fetch_bytes", side_effect=fake_fetch):
            code = sp.main(
                [
                    "article",
                    "--site",
                    "kavehrs",
                    "--dry-run",
                    "--now",
                    "2026-12-05T20:30:00+00:00",
                ]
            )
        self.assertEqual(code, 0)

    def test_workflow_file_exists_and_is_separate(self):
        wf = ROOT / ".github" / "workflows" / "kavehrs-search-pings.yml"
        self.assertTrue(wf.is_file())
        text = wf.read_text(encoding="utf-8")
        self.assertIn("TEMPORARY FALLBACK", text)
        self.assertIn("--site kavehrs", text)
        self.assertIn("group: kavehrs-search-pings-", text)
        # Must not reuse skimo.info's exact concurrency group name
        self.assertNotRegex(text, r"(?m)^  group: search-pings-")


if __name__ == "__main__":
    unittest.main()
