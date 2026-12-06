# Search-engine pings (WebSub + IndexNow)

Scheduled discovery pings for `https://skimo.info`, implemented as a **separate**
GitHub Actions workflow so they never share concurrency with Pages deploys or
quality gates.

| Workflow | Path | Purpose |
| --- | --- | --- |
| Build and Deploy | `.github/workflows/jekyll.yml` | Jekyll build, Pages deploy, post-deploy IndexNow for **changed** URLs |
| Quality Gates | `.github/workflows/quality-gates.yml` | PR/push SEO, links, Lighthouse |
| **Search Engine Pings** | `.github/workflows/search-pings.yml` | Hourly feed WebSub + IndexNow; `:30` single-article IndexNow for **skimo.info** |
| **KavehRS Search Pings (temporary)** | `.github/workflows/kavehrs-search-pings.yml` | Temporary fallback for **kavehrs.com** while KavehRS/website Actions is billing-locked |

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

# Temporary kavehrs.com fallback (same script, --site kavehrs)
python3 scripts/search_pings.py feeds --site kavehrs --dry-run
python3 scripts/search_pings.py article --site kavehrs --dry-run --now 2026-12-05T20:30:00+00:00
```

Manual Actions run: **Actions → Search Engine Pings → Run workflow** with
`dry_run: true` and mode `feeds` / `article` / `auto`.

## Schedule gating

- Cron jobs execute only when `github.ref == refs/heads/main`.
- `workflow_dispatch` is allowed from any ref for dry-run testing.
- Concurrency group: `search-pings-${{ github.ref }}` (isolated from `pages-*` and `quality-gates-*`).

## Known GitHub Actions cron throttle

GitHub does **not** guarantee every scheduled cron fires on time. On this
repository, scheduled workflows have been observed at roughly **~3 runs per
8 hours** under load/throttling (far fewer than the nominal 24× `:00` + 24×
`:30` per day). Prefer `workflow_dispatch` for ad-hoc verification. The
stateless article cursor (`whole hours since START`) still advances correctly
when a slot is skipped — it simply jumps ahead by the elapsed hours.

## Temporary kavehrs.com fallback (billing lock)

**Why:** `KavehRS/website` GitHub Actions is blocked by an account billing lock
(jobs never start), so the site’s own `.github/workflows/search-pings.yml`
cannot run. Owner-approved workaround (2026-12-06): run the equivalent pings
from `Alpinschool/skimo.info` runners.

**Workflow:** `.github/workflows/kavehrs-search-pings.yml`  
**Script:** `python3 scripts/search_pings.py <mode> --site kavehrs`  
**Concurrency:** `kavehrs-search-pings-*` (does **not** share skimo.info’s
`search-pings-*` group).

| Cron (UTC) | Action |
| --- | --- |
| `0 * * * *` | Validate + WebSub publish `https://www.kavehrs.com/feed.xml`; IndexNow(`[feed.xml, sitemap.xml]`) |
| `30 * * * *` | IndexNow one `/blog/` article from the **live sitemap** (oldest→newest; `START=2026-12-05T20:00:00Z`) |

- IndexNow key (public): `https://www.kavehrs.com/c8e4f0a1b2d39567e8f1a0c4b7d6e529.txt` — **no repo secret**.
- Articles are discovered from `https://www.kavehrs.com/sitemap.xml` (all `/blog/` URLs, including the 2026-12-06 EAWS note). No checkout of `KavehRS/website` is required.
- Google delivery remains WebSub-only for the feed; `:30` article pings are IndexNow-only.

### How to disable / remove

When `KavehRS/website` Actions are billing-unlocked again:

1. Delete `.github/workflows/kavehrs-search-pings.yml`.
2. Optionally drop `--site kavehrs` docs/tests and the `KAVEHRS_*` profile constants in `scripts/search_pings.py` (skimo.info’s own pings keep working either way).
3. Confirm `KavehRS/website` `.github/workflows/search-pings.yml` is running again.
