# SKIMO (`https://skimo.info`)

International, trilingual Ski Mountaineering (SkiMo) knowledge, education, research, and digital publishing platform built with Jekyll for GitHub Pages.

- **Production Domain:** `https://skimo.info`
- **Languages:** English (`/en/`), German (`/de/`), French (`/fr/`), plus a multilingual landing page at `/`
- **Copyright:** © 2026 [KavehRS.com](https://www.kavehrs.com/)

## Key Architectural Highlights

- **Three Independent Language Environments:** English, German, and French each have dedicated navigation, localized UI dictionaries (`_data/translations/{en,de,fr}.yml`), localized categories, independent search indexes, Atom feeds, and self-referencing canonical URLs.
- **Three Independent Blogs:** `/en/blog/`, `/de/blog/`, and `/fr/blog/` each support independent publishing, categories, tags, authors, yearly/monthly archives, pagination, reading time, automatic table of contents, related articles, and optional cross-language `translation_id` links.
- **Multilingual Collections:** `_guides`, `_equipment`, `_destinations`, `_routes`, `_research`, `_trip_reports`, `_events`, and `_glossary`—all organized by language (`en/`, `de/`, `fr/`).
- **International SEO & GEO/AEO:** Self-referencing canonicals, strict `hreflang` (`en`, `de`, `fr`, `x-default`) only for existing translations, segmented XML sitemaps (`sitemap.xml` index + 6 child sitemaps), `robots.txt`, `llms.txt`, and validated Schema.org JSON-LD.
- **GitHub Pages Compatible:** Uses only the `github-pages` gem and supported plugin `jekyll-redirect-from`; zero JavaScript framework dependencies.

## Quick Start (Local Development)

Requirements: Ruby 3.2+ and Bundler.

```bash
bundle config set --local path 'vendor/bundle'
bundle install
bundle exec jekyll serve --config _config.yml,_config_dev.yml
```

Production build check:

```bash
JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter
```

## Documentation

- [Content Authoring Guide](docs/CONTENT-AUTHORING.md) — Publishing independent articles in English, German, or French, using `translation_id`, and adding collection items.
- [Build & Deployment Guide](docs/DEPLOYMENT.md) — GitHub Pages configuration, DNS/CNAME setup, analytics/search-console hooks, and verification checks.

## Repository Structure

```text
_config.yml                 Production configuration (https://skimo.info)
_config_dev.yml             Local development override
CNAME                       skimo.info
robots.txt                  Crawler rules & sitemap index pointer
llms.txt                    Experimental LLM discovery reference
index.md                    Multilingual landing page (/)
404.html                    Trilingual error page
sitemap*.xml                Multilingual XML sitemap index & segmented child sitemaps
_data/
  site/                     Global site metadata & language registry
  navigation/               Localized menus (en.yml, de.yml, fr.yml)
  translations/             Localized UI dictionaries (en.yml, de.yml, fr.yml)
  categories/               Localized blog categories (en.yml, de.yml, fr.yml)
  disciplines/              SkiMo & competition discipline taxonomy
  authors/                  Editorial desks & contributors
  images.yml                Verified Wikimedia Commons image manifest (EN/DE/FR)
  wanted_photos.yml         Transparent list of needed winter photography
_layouts/                   default, landing, home, page, blog, article, guide, destination, route, equipment, research, event, glossary
_includes/                  SEO, JSON-LD, header, footer, language switcher, cards, TOC, search, pagination, feeds, sitemaps
_sass/ & assets/            Design tokens, editorial SCSS, vanilla JS, self-hosted fonts, WebP imagery
en/, de/, fr/               Independent language hubs, blogs, search indexes, Atom feeds, and governance pages
_posts/{en,de,fr}/          Independent language-specific blog posts
_guides/{en,de,fr}/         Educational guides
_equipment/{en,de,fr}/      Equipment profiles
_destinations/{en,de,fr}/   Destination profiles
_routes/{en,de,fr}/         Historical route profiles
_research/{en,de,fr}/       Science & research summaries
_trip_reports/{en,de,fr}/   Dated field report framework & entries
_events/{en,de,fr}/         Competition & race reference profiles
_glossary/{en,de,fr}/       Multilingual technical glossary entries
```
