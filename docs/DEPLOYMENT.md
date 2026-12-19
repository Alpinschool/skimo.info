# SKIMO Build, Deployment & Operations Guide

Local validation is the primary quality-control path. GitHub Actions deploys production to GitHub Pages and provides optional remote verification.

Companion guide: [LOCAL-DEVELOPMENT.md](LOCAL-DEVELOPMENT.md).

## 1. Required development tools

| Tool | Required for | Install (examples) |
| --- | --- | --- |
| Python 3.10+ | Validation scripts | System package / python.org |
| PyYAML | Editorial validator | `python3 -m pip install pyyaml` |
| Ruby 3.2+ | Jekyll | Linux: `ruby-full build-essential zlib1g-dev libssl-dev`; macOS: `brew install ruby`; Windows: RubyInstaller |
| Bundler | Gems | `gem install bundler` |
| Git | Source control | System package |
| Node.js (optional) | JS syntax (`node --check`) | nodejs.org / package manager |

The orchestrator detects the environment and prints install instructions when tools are missing. It never auto-installs packages.

## 2. Environment detection & dependency installation

```bash
# From repository root
bundle config set --local path 'vendor/bundle'
bundle install
python3 -m pip install pyyaml
```

Confirm tooling:

```bash
python scripts/validate_project.py
```

Stage **A. Environment checks** reports OS, shell, Python, Ruby, Bundler, Node (if any), PyYAML, and required paths.

## 3. Local development server

```bash
bundle exec jekyll serve --config _config.yml,_config_dev.yml
```

Serves `http://127.0.0.1:4000/` with drafts/future content enabled (`_config_dev.yml`).

## 4. Production build

Matches `https://skimo.info` / GitHub Pages production:

```bash
JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter
```

PowerShell:

```powershell
$env:JEKYLL_ENV = "production"
bundle exec jekyll build --strict_front_matter
```

Output: `_site/` (gitignored). Do not commit build artifacts.

Before local production builds, `scripts/validate_project.py` writes
`_data/generated/asset_version.yml` from `git rev-parse HEAD` (same 12-char SHA
pattern CI uses) so `?v=` cache-busting and `scripts/validate-site-seo.py`
match remote quality gates. That file is gitignored.

## 5. Standard validation (essential)

```bash
python scripts/validate_project.py
```

Runs environment, editorial (`scripts/validate-editorial.py`), production Jekyll build (with commit-SHA asset version), HTML, internal links, SEO/i18n via `scripts/validate-site-seo.py` (JSON-LD, hreflang reciprocity, sitemaps, cache-busting, lazy maps), assets, JS/SCSS, accessibility subset, and source-integrity checks (`Gemfile.lock` by content hash).

- Nonzero exit ⇒ essential validation failed or blocked (e.g., Ruby missing).
- Optional tools missing ⇒ `skipped` / `blocked` with instructions — never silent.
- `--skip-build` alone ⇒ nonzero exit (incomplete essential build).
- `--skip-build --allow-skip-build` ⇒ may exit 0 but is labeled incomplete and is **not** release QA.

Local validation does **not** refresh federation feeds. CI runs `scripts/fetch-federation-feeds.py` before the Jekyll build. Remote SEO/link/Lighthouse gates also run in `.github/workflows/quality-gates.yml`.

## 6. Full validation (extended)

```bash
python scripts/validate_project.py --full
```

Adds sampled external link checks (non-fatal) and broader accessibility heuristics. Automated checks do **not** claim WCAG 2.2 AA compliance. Lighthouse budgets remain CI-only via `quality-gates.yml`.

## 7. Git working-tree safety checks

```bash
python scripts/git_safety_check.py
```

Reviews the working tree for generated-path accidents, deploy-config edits, and secret-like patterns. It does **not** detect destructive Git commands (`reset --hard`, force-push, etc.). Optional hook:

```bash
python scripts/git_safety_check.py --install-hook
SKIP_SKIMO_GIT_SAFETY=1 git commit ...   # disable one commit
python scripts/git_safety_check.py --uninstall-hook
```

Hooks never auto-commit or auto-push.

## 8. Troubleshooting

| Issue | Resolution |
| --- | --- |
| Ruby / Bundler blocked | Install Ruby 3.2+ and Bundler; `bundle install` into `vendor/bundle` |
| PyYAML blocked | `python3 -m pip install pyyaml` |
| Editorial failures | Fix metadata; `python3 scripts/validate-editorial.py` |
| SEO / JSON-LD / hreflang failures | Fix markup; `python3 scripts/validate-site-seo.py --site-dir ./_site` |
| Liquid / front-matter build errors | Read Jekyll stderr; ensure `--strict_front_matter` clean |
| Broken internal links | Fix hrefs/assets; re-run validator after rebuild |
| External link warnings | Informational in `--full`; offline validation must still pass standard mode |
| Hook blocked unexpectedly | `SKIP_SKIMO_GIT_SAFETY=1` or `--no-verify`; uninstall if undesired |

## 9. GitHub Pages deployment

SKIMO remains compatible with **GitHub Actions Pages** (recommended) via `.github/workflows/jekyll.yml`:

1. Repository **Settings → Pages**: Source = **GitHub Actions**.
2. Custom domain `skimo.info` (`CNAME`) + **Enforce HTTPS** after DNS propagates.
3. DNS: apex `A`/`AAAA` to GitHub Pages; optional `www` CNAME to `<org>.github.io`.

### Workflow behavior (preserved)

| Trigger | Behavior |
| --- | --- |
| `push` to `main` | Editorial validate → federation feed refresh → commit-SHA asset version → Jekyll production build → IndexNow changed URLs → deploy |
| `pull_request` to `main` | Same validation/build **without** deploy (artifact upload / IndexNow skipped) |
| `schedule` hourly (`0 * * * *`) | Rebuild to refresh `/feed/` federation headlines and publish `future: false` dated content (IndexNow skipped) |
| `workflow_dispatch` | Manual rebuild/deploy; optional `indexnow_submit_all` for full-sitemap IndexNow |

Deployment permissions stay least-privilege: workflow `contents: read`; build/deploy jobs grant `pages: write` + `id-token: write` only where needed. PR concurrency cancels superseded validation runs; production deploys are not cancelled mid-flight.

### Companion workflow: search-engine pings

`.github/workflows/search-pings.yml` is **separate** from `jekyll.yml` (own
concurrency group `search-pings-*`; never cancels Pages or quality-gates):

| Trigger | Behavior |
| --- | --- |
| `schedule` `0 * * * *` on `main` | WebSub publish each language Atom feed to Google’s PubSubHubbub hub + IndexNow submit of those feed URLs |
| `schedule` `30 * * * *` on `main` | IndexNow submit of exactly one blog article (deterministic oldest→newest cursor; Google has no general URL-ping API) |
| `workflow_dispatch` | Manual `feeds` / `article` / `auto` with optional `dry_run` |

Full detail, feed URLs, IndexNow key setup, and Google vs Bing delivery matrix:
[SEARCH-PINGS.md](SEARCH-PINGS.md).

A separate temporary workflow (`.github/workflows/kavehrs-search-pings.yml`) may
also run kavehrs.com WebSub/IndexNow pings from this repository while
`KavehRS/website` Actions is billing-locked — see [SEARCH-PINGS.md](SEARCH-PINGS.md)
(“Temporary kavehrs.com fallback”). Disable by deleting that workflow file.

Classic branch-based GitHub Pages remains technically possible via the `github-pages` gem, but Actions Pages is the supported path.

## 10. GitHub Free considerations

This repository is **public** (`Alpinschool/skimo.info`).

| Capability | GitHub Free / public | Notes |
| --- | --- | --- |
| GitHub Pages (custom domain) | Works | No paid Pages plan required for public sites |
| GitHub-hosted Actions (`ubuntu-latest`) | Works for public repos | Public Actions usage is not billed like private-repo minutes |
| Local validation | Works offline (except optional `--full` external probes) | Primary QC path — no Actions dependency |
| Paid/larger runners | Not used | Do not add |
| Private-repo Actions minutes | N/A while public | If the repo becomes private, hourly schedules consume limited free minutes — prefer `workflow_dispatch` + local validation |

Routine content editing must succeed with only local tools. Actions is optional remote verification + deployment.

## 11. Configurable integrations (`_config.yml`, `_data/site/config.yml`, GitHub Secrets)

No fake verification tokens, analytics IDs, secret keys, or inactive third-party endpoints are shipped in production defaults. When ready to connect services:

- **Search Console / Bing Verification:** For Google Search Console Domain properties, DNS TXT verification via Cloudflare is preferred. If HTML meta-tag verification is used, add real verification tokens to `verification.google` / `verification.bing` in `_data/site/config.yml` (`_includes/seo.html` renders the meta tags only when non-empty). Submit `https://skimo.info/sitemap.xml` once verified.
- **Cookieless Privacy-Friendly Analytics:** `https://skimo.info` currently runs cookieless **Cloudflare Web Analytics** via Cloudflare Proxy automatic edge injection (`static.cloudflareinsights.com/beacon.min.js`). Keep `analytics.provider` empty in `_data/site/config.yml` while Cloudflare Proxy auto-injection is enabled so pageviews are not double-counted. If switching to manual Cloudflare beacon mode, Plausible, or Umami, configure `analytics.provider` (`cloudflare`, `plausible`, or `umami`) and the required `domain` / `tracking_id` / `script_url` in `_data/site/config.yml` (`_includes/analytics.html` emits markup only in `JEKYLL_ENV=production` builds when configured), and verify `/privacy/`, `/de/privacy/`, and `/fr/privacy/` accurately reflect the active provider.
- **IndexNow (Instant Indexing for Bing / Copilot / ChatGPT Search):** IndexNow keys are public by design. SKIMO commits the verification file at the repo root (`18c2ecb3af70154ef88ef681434e729d.txt`, also recorded under `indexnow` in `_data/site/config.yml`) so Jekyll serves `https://skimo.info/18c2ecb3af70154ef88ef681434e729d.txt`. `scripts/indexnow_key.py` resolves that committed key; optional GitHub Actions secret `INDEXNOW_KEY` overrides it when set. During CI builds (`.github/workflows/jekyll.yml`), `scripts/submit-indexnow.py write-key` ensures the key file is present in `_site/`, and after GitHub Pages deployment on `push` to `main`, verifies the live key file and pings `https://api.indexnow.org/indexnow` with only the changed/removed indexable URLs (hourly scheduled rebuilds skip post-deploy IndexNow). A manual `workflow_dispatch` option (`indexnow_submit_all: true`) is available for a one-time full-sitemap submission. Scheduled feed/article IndexNow calls live in `.github/workflows/search-pings.yml` (`scripts/search_pings.py`). See [SEARCH-PINGS.md](SEARCH-PINGS.md).
- **Contact / Newsletter Backend:** Configure a verified external endpoint in `_config.yml` (`contact_form.endpoint` / `contact_form.provider` and `newsletter.segments.*`) and update privacy disclosures prior to activation.

## 12. Crawler policy & Cloudflare edge alignment

Origin `robots.txt` openly allows all search engine crawlers, AI search/citation bots, user-triggered AI agents, and foundation-model crawlers (aligned with `llms.txt` and `SKIMO_MASTER_PROMPT.txt` Section 23). Because edge-level CDN controls cannot be modified from this repository, the site owner must verify in the **Cloudflare dashboard** that edge settings do not conflict with origin `robots.txt`:

- **Managed `robots.txt`:** Keep disabled (or aligned) so Cloudflare does not prepend `Disallow` rules over the repository's `robots.txt`.
- **Block AI bots / AI Crawl Control & Bot Fight Mode:** Ensure verified search and AI crawlers/agents are allowed rather than blocked or challenged.

## 13. Asset cache-busting & recommended Cloudflare cache rules

To keep browser and CDN caches warm across hourly scheduled builds (`.github/workflows/jekyll.yml`), static CSS, JS, and vendor assets use a **commit-SHA query parameter** (`?v=<12-char-sha>`) instead of a build-time Unix timestamp:

- During CI builds, `.github/workflows/jekyll.yml` (and `.github/workflows/quality-gates.yml`) writes the first 12 characters of `GITHUB_SHA` to `_data/generated/asset_version.yml` (gitignored). Local `scripts/validate_project.py` writes the same file from `git rev-parse HEAD` before production builds.
- `_layouts/default.html` resolves `asset_ver` from `site.data.generated.asset_version.sha` → `site.github.build_revision` → `site.asset_version` → `"dev"`.
- Hourly scheduled rebuilds that only refresh `/feed/` without a new git commit reuse the exact same `?v=<sha>`, preventing needless cache invalidation of `/assets/css/main.css`, `/assets/js/main.js`, `/assets/js/map-lazy.js`, and Leaflet vendor files.

### Recommended Cloudflare Cache Rules (Dashboard Configuration)

Apply the following **Cloudflare Cache Rules** (Rules → Cache Rules) for `skimo.info` to maximize cache hit ratios and Core Web Vitals without serving stale HTML:

1. **Versioned CSS, JS, Vendor & Icon Assets (`?v=<sha>`)**
   - **When incoming requests match:** `(starts_with(http.request.uri.path, "/assets/css/") or starts_with(http.request.uri.path, "/assets/js/") or starts_with(http.request.uri.path, "/assets/vendor/") or http.request.uri.path eq "/assets/favicon.svg") and http.request.uri.query contains "v="`
   - **Cache eligibility:** Eligible for cache
   - **Edge TTL:** Override origin and use `1 year` (`31536000` seconds)
   - **Browser TTL:** Override origin and use `1 year` (`31536000` seconds)
   - **Why:** Query string `v=` changes on every commit that modifies the repository, making these responses safe to cache aggressively at the edge and in browsers.

2. **Self-Hosted Fonts & Responsive Images**
   - **When incoming requests match:** `starts_with(http.request.uri.path, "/assets/fonts/") or starts_with(http.request.uri.path, "/assets/images/")`
   - **Cache eligibility:** Eligible for cache
   - **Edge TTL:** Override origin and use `30 days` (`2592000` seconds)
   - **Browser TTL:** Override origin and use `30 days` (`2592000` seconds)
   - **Why:** Self-hosted WOFF2 fonts and WebP photography change infrequently; a 30-day TTL avoids repeated GitHub Pages origin fetches while allowing image refreshes without renaming files (raise to `1 year` if filenames are versioned).

3. **HTML Pages, Sitemaps, Feeds & Search JSON**
   - **When incoming requests match:** `http.request.uri.path eq "/" or ends_with(http.request.uri.path, "/") or ends_with(http.request.uri.path, ".html") or ends_with(http.request.uri.path, ".xml") or ends_with(http.request.uri.path, ".json")`
   - **Cache eligibility:** Respect origin headers (or Edge TTL `15 minutes`–`1 hour`, Browser TTL `Respect origin`)
   - **Why:** Keeps hourly `/feed/` federation updates, sitemap refreshes, and editorial changes fresh while avoiding edge staleness between HTML and newly versioned assets.

4. **Post-Configuration Verification**
   - Request `/assets/css/main.css?v=<sha>` and `/assets/js/map-lazy.js?v=<sha>` twice and confirm `CF-Cache-Status: HIT` and `Cache-Control: public, max-age=31536000` (or equivalent).
   - After an hourly scheduled workflow run with no new commit, confirm `?v=<sha>` in production HTML is unchanged and asset requests remain `HIT`.

## 14. Automated CI quality gates

`.github/workflows/quality-gates.yml` runs on every `pull_request` to `main`, `push` to `main`, and `workflow_dispatch` (intentionally decoupled from the hourly cron deployment so scheduled feed refreshes never become flaky):

- **Editorial validation:** `python3 scripts/validate-editorial.py`
- **Production Jekyll build:** `JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter` (after writing commit-SHA `asset_version.yml`)
- **SEO, JSON-LD, hreflang & lazy-map gate:** `python3 scripts/validate-site-seo.py --site-dir ./_site` (also invoked by local `scripts/validate_project.py`)
- **Link checking (`html-proofer`):** Blocking check for internal links, fragment anchors, and local assets (`--disable-external --swap-urls "^https\://skimo\.info/:/"`), plus a separate non-blocking (`continue-on-error: true`) external link audit report.
- **Lighthouse CI performance budgets:** `lighthouserc.json` audits `/`, `/`, a destination page, a route page, and a guide page against performance (≥ 0.85), accessibility/best-practices/SEO (≥ 0.90), CLS (≤ 0.1), asset byte budgets (≤ 50 KB scripts/stylesheets), and zero third-party requests.

## 15. Pre-release QA checklist

Prefer:

```bash
python scripts/validate_project.py --full
```

Then confirm:

- Zero Liquid errors / strict front-matter failures
- Valid XML: `sitemap.xml`, `sitemap-*.xml`, `/{en,de,fr}/blog/feed.xml`
- Valid JSON: `/search.json`, `/{en,de,fr}/search.json`, JSON-LD blocks
- Consistent `robots.txt` (open search & AI crawler access + `Sitemap:` directive) and `llms.txt`
- Canonical URLs under `https://skimo.info`
- `hreflang` targets exist and reciprocity holds (do not assume every page has translations). `hreflang="fa"` may point to a published `https://www.kavehrs.com/blog/...` companion note and is omitted while that note is still future-dated.
- No broken internal links or missing local images
- Footer `© 2026 KavehRS.com` → `https://www.kavehrs.com/`
- Manual accessibility pass (keyboard, contrast, screen reader) — automated checks are heuristics only
- Remote `quality-gates.yml` (html-proofer + Lighthouse) green on the PR before merge
