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

## 3. Configurable Integrations (`_config.yml`, `_data/site/config.yml`, GitHub Secrets)

No fake verification tokens, analytics IDs, secret keys, or inactive third-party endpoints are shipped in production defaults. When ready to connect services:

- **Search Console / Bing Verification:** For Google Search Console Domain properties, DNS TXT verification via Cloudflare is preferred. If HTML meta-tag verification is used, add real verification tokens to `verification.google` / `verification.bing` in `_data/site/config.yml` (`_includes/seo.html` renders the meta tags only when non-empty). Submit `https://skimo.info/sitemap.xml` once verified.
- **Cookieless Privacy-Friendly Analytics:** `https://skimo.info` currently runs cookieless **Cloudflare Web Analytics** via Cloudflare Proxy automatic edge injection (`static.cloudflareinsights.com/beacon.min.js`). Keep `analytics.provider` empty in `_data/site/config.yml` while Cloudflare Proxy auto-injection is enabled so pageviews are not double-counted. If switching to manual Cloudflare beacon mode, Plausible, or Umami, configure `analytics.provider` (`cloudflare`, `plausible`, or `umami`) and the required `domain` / `tracking_id` / `script_url` in `_data/site/config.yml` (`_includes/analytics.html` emits markup only in `JEKYLL_ENV=production` builds when configured), and verify `/en/privacy/`, `/de/privacy/`, and `/fr/privacy/` accurately reflect the active provider.
- **IndexNow (Instant Indexing for Bing / Copilot / ChatGPT Search):** Generate a random 32-character hex key (e.g., `openssl rand -hex 16`) and store it in GitHub repository **Settings → Secrets and variables → Actions** as `INDEXNOW_KEY` (never commit the key to the public repository). During CI builds (`.github/workflows/jekyll.yml`), `scripts/submit-indexnow.py` automatically writes `_site/<INDEXNOW_KEY>.txt` at the site root without logging the key, and after GitHub Pages deployment on `push` to `main`, verifies the key file and pings `https://api.indexnow.org/indexnow` with only the changed/removed indexable URLs (hourly scheduled rebuilds skip IndexNow). A manual `workflow_dispatch` option (`indexnow_submit_all: true`) is available for a one-time full-sitemap submission.
- **Contact / Newsletter Backend:** Configure a verified external endpoint in `_config.yml` (`contact_form.endpoint` / `contact_form.provider` and `newsletter.segments.*`) and update privacy disclosures prior to activation.

## 4. Crawler Policy & Cloudflare Edge Alignment

Origin `robots.txt` openly allows all search engine crawlers, AI search/citation bots, user-triggered AI agents, and foundation-model crawlers (aligned with `llms.txt` and `SKIMO_MASTER_PROMPT.txt` Section 23). Because edge-level CDN controls cannot be modified from this repository, the site owner must verify in the **Cloudflare dashboard** that edge settings do not conflict with origin `robots.txt`:

- **Managed `robots.txt`:** Keep disabled (or aligned) so Cloudflare does not prepend `Disallow` rules over the repository's `robots.txt`.
- **Block AI bots / AI Crawl Control & Bot Fight Mode:** Ensure verified search and AI crawlers/agents are allowed rather than blocked or challenged.

## 5. Pre-Release QA Checklist

Run a production build and verify:
- Zero Liquid errors or strict front-matter failures.
- Valid XML across `sitemap.xml`, `sitemap-*.xml`, and `/{en,de,fr}/blog/feed.xml`.
- Valid JSON across `/search.json`, `/{en,de,fr}/search.json`, and all `<script type="application/ld+json">` blocks.
- Consistent `robots.txt` (open search & AI crawler access + `Sitemap:` directive) and `llms.txt`.
- All canonical URLs resolve under `https://skimo.info` and self-reference per language.
- Every `hreflang` link points to an existing built page.
- Zero broken internal links or missing local image assets.
- Exact footer copyright `© 2026 KavehRS.com` linking to `https://www.kavehrs.com/` on all pages.
