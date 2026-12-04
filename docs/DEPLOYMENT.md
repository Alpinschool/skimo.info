# SKIMO Build, Deployment & Operations Guide

## 1. Local Build & Preview

```bash
# Install dependencies (first run)
bundle config set --local path 'vendor/bundle'
bundle install

# Local development server (overrides url to http://127.0.0.1:4000)
bundle exec jekyll serve --config _config.yml,_config_dev.yml

# Production build validation (matches https://skimo.info)
JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter
```

## 2. GitHub Pages Deployment

SKIMO is 100% compatible with both **GitHub Actions Pages** (`.github/workflows/jekyll.yml`) and classic branch-based GitHub Pages:

1. In GitHub repository **Settings → Pages**, set **Source** to **GitHub Actions** (recommended) or `main` branch `/ (root)`.
2. Verify custom domain `skimo.info` (configured in `CNAME`) and enable **Enforce HTTPS** after DNS propagation.
3. Confirm DNS records point `skimo.info` to GitHub Pages `A`/`AAAA` addresses and `www.skimo.info` (if desired) via CNAME to `<org>.github.io`.

## 3. Configurable Integrations (`_config.yml` & `_data/site/config.yml`)

No fake verification tokens, analytics IDs, or inactive third-party endpoints are shipped in production defaults. When ready to connect services:

- **Search Console / Bing Verification:** Add real verification tokens to `verification.google` / `verification.bing` in `_data/site/config.yml` (`_includes/seo.html` renders the meta tags automatically when non-empty).
- **Privacy-Friendly Analytics:** Set `analytics.provider` (`plausible` or `umami`) and `analytics.domain` in `_data/site/config.yml`, and update `/en/privacy/`, `/de/privacy/`, and `/fr/privacy/` before enabling.
- **Contact / Newsletter Backend:** Configure a verified external endpoint in `_config.yml` (`contact_form.endpoint` / `contact_form.provider` and `newsletter.endpoint` / `newsletter.provider`, read directly by `_includes/views/contact-form.html`) and update privacy disclosures prior to activation.

## 4. Pre-Release QA Checklist

Run a production build and verify:
- Zero Liquid errors or strict front-matter failures.
- Valid XML across `sitemap.xml`, `sitemap-*.xml`, and `/{en,de,fr}/blog/feed.xml`.
- Valid JSON across `/search.json`, `/{en,de,fr}/search.json`, and all `<script type="application/ld+json">` blocks.
- All canonical URLs resolve under `https://skimo.info` and self-reference per language.
- Every `hreflang` link points to an existing built page.
- Zero broken internal links or missing local image assets.
- Exact footer copyright `© 2026 KavehRS.com` linking to `https://www.kavehrs.com/` on all pages.

## 5. Asset Cache-Busting & Recommended Cloudflare Cache Rules

To keep browser and CDN caches warm across hourly scheduled builds (`.github/workflows/jekyll.yml`), static CSS, JS, and vendor assets use a **commit-SHA query parameter** (`?v=<12-char-sha>`) instead of a build-time Unix timestamp:

- During CI builds, `.github/workflows/jekyll.yml` (and `.github/workflows/quality-gates.yml`) writes the first 12 characters of `GITHUB_SHA` to `_data/generated/asset_version.yml` (gitignored).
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

## 6. Automated CI Quality Gates

`.github/workflows/quality-gates.yml` runs on every `pull_request` to `main`, `push` to `main`, and `workflow_dispatch` (intentionally decoupled from the hourly cron deployment so scheduled feed refreshes never become flaky):

- **Editorial validation:** `python3 scripts/validate-editorial.py`
- **Production Jekyll build:** `JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter`
- **SEO, JSON-LD, hreflang & lazy-map gate:** `python3 scripts/validate-site-seo.py --site-dir ./_site` (validates every JSON-LD block, canonicals, strict HTML + XML sitemap `hreflang` reciprocity, JSON/XML syntax, commit-SHA `?v=` cache-busting, and lazy Leaflet markup on destination/route pages)
- **Link checking (`html-proofer`):** Blocking check for internal links, fragment anchors, and local assets (`--disable-external --swap-urls "^https\://skimo\.info/:/"`), plus a separate non-blocking (`continue-on-error: true`) external link audit report.
- **Lighthouse CI performance budgets:** `lighthouserc.json` audits `/`, `/en/`, a destination page, a route page, and a guide page against performance (≥ 0.85), accessibility/best-practices/SEO (≥ 0.90), CLS (≤ 0.1), asset byte budgets (≤ 50 KB scripts/stylesheets), and zero third-party requests.
