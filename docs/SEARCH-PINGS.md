# Search-engine pings (WebSub + IndexNow)

Scheduled discovery pings for `https://skimo.info`, implemented as a **separate**
GitHub Actions workflow so they never share concurrency with Pages deploys or
quality gates.

| Workflow | Path | Purpose |
| --- | --- | --- |
| Build and Deploy | `.github/workflows/jekyll.yml` | Jekyll build, Pages deploy, post-deploy IndexNow for **changed** URLs |
| Quality Gates | `.github/workflows/quality-gates.yml` | PR/push SEO, links, Lighthouse |
| **Search Engine Pings** | `.github/workflows/search-pings.yml` | Hourly feed WebSub + IndexNow; `:30` single-article IndexNow |

## What is and is not delivered to Google

| Signal | Google | Bing / IndexNow network |
| --- | --- | --- |
| Language Atom feeds (`/en|de|fr/blog/feed.xml`) at `:00` | **Yes — via WebSub** publish to `https://pubsubhubbub.appspot.com/` (feed must declare `<link rel="hub">` + `rel="self"`) | **Yes — via IndexNow** (`https://api.indexnow.org/indexnow`) |
| One blog article URL at `:30` | **No** — Google has no general URL-ping API (the Indexing API is only for JobPosting / livestream) | **Yes — via IndexNow** |

Retired endpoints we deliberately do **not** call:

- Google’s old sitemap/RSS ping endpoint (retired 2023)
- Bing’s old sitemap ping endpoint (retired; replaced by IndexNow)

Post-deploy changed-URL IndexNow on `push` remains in `jekyll.yml` via
`scripts/submit-indexnow.py` and is unchanged by this workflow’s schedule.

## Real feed URLs

Per-language Atom feeds (verified live, `sitemap: false` on the feed pages):

- `https://skimo.info/en/blog/feed.xml`
- `https://skimo.info/de/blog/feed.xml`
- `https://skimo.info/fr/blog/feed.xml`

Source template: `_includes/atom-feed.xml` (included from `{en,de,fr}/blog/feed.xml`).
`/feed/` is the federation news hub, **not** an Atom feed for this ping.

## Article cursor (stateless / deterministic)

At minute `:30`, exactly one published blog article is selected:

1. Build the list from `_posts/**/*.md` (all published EN/DE/FR articles; drafts / `noindex` / `sitemap: false` excluded).
2. Sort by publish date **ascending**, then URL.
3. `n = whole hours since SEARCH_PING_START` (`2026-12-06T00:00:00+00:00` UTC, constant in `scripts/search_pings.py`).
4. `index = min(n, N - 1)` — advances from oldest toward newest; after the newest is reached, every later slot re-pings the newest (new posts automatically become the tip).

No workflow artifacts or git state are required for the cursor.

## IndexNow key (public by design)

IndexNow requires a key file hosted at the site root. That key is **public**
(search engines fetch it). SKIMO therefore commits it in the repository:

- Key file: `18c2ecb3af70154ef88ef681434e729d.txt` (repo root; also noted in `_data/site/config.yml`)
- Served at: `https://skimo.info/18c2ecb3af70154ef88ef681434e729d.txt`
- Resolution (`scripts/indexnow_key.py`): optional `INDEXNOW_KEY` env override → else committed file
- `jekyll.yml` `write-key` step ensures the same file lands in `_site/` after every production build

Do **not** reuse keys from other properties (e.g. kavehrs.com). Rotate by
generating a new hex key, replacing the root `.txt` file + `config.yml` entry,
and removing the old file.

## Local usage

```bash
# Unit tests
python3 scripts/test_search_pings.py

# Dry-run feed slot (no POSTs; live feed validation may warn until hub is deployed)
python3 scripts/search_pings.py feeds --dry-run

# Dry-run article slot at a fixed time
python3 scripts/search_pings.py article --dry-run --now 2026-12-06T00:30:00+00:00
```

Manual Actions run: **Actions → Search Engine Pings → Run workflow** with
`dry_run: true` and mode `feeds` / `article` / `auto`.

## Schedule gating

- Cron jobs execute only when `github.ref == refs/heads/main`.
- `workflow_dispatch` is allowed from any ref for dry-run testing.
- Concurrency group: `search-pings-${{ github.ref }}` (isolated from `pages-*` and `quality-gates-*`).
