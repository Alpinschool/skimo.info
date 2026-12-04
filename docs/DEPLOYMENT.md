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
