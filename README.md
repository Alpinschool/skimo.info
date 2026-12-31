# SKIMO (`https://skimo.info`)

International, trilingual Ski Mountaineering (SkiMo) knowledge, education, research, and digital publishing platform built with Jekyll for GitHub Pages.

- **Production Domain:** `https://skimo.info`
- **Languages:** English (`/`), German (`/de/`), French (`/fr/`), plus a multilingual landing page at `/`
- **Copyright:** © 2026 [KavehRS.com](https://www.kavehrs.com/)

## Key Architectural Highlights

- **Three Independent Language Environments:** English, German, and French each have dedicated navigation, localized UI dictionaries (`_data/translations/{en,de,fr}.yml`), localized categories, independent search indexes, Atom feeds, and self-referencing canonical URLs.
- **Three Independent Blogs:** `/blog/`, `/de/blog/`, and `/fr/blog/` each support independent publishing, categories, tags, authors, yearly/monthly archives, pagination, reading time, automatic table of contents, related articles, and optional cross-language `translation_id` links.
- **Multilingual Collections:** `_guides`, `_equipment`, `_destinations`, `_routes`, `_research`, `_trip_reports`, `_events`, and `_glossary`—all organized by language (`en/`, `de/`, `fr/`).
- **International SEO & GEO/AEO:** Self-referencing canonicals, strict `hreflang` (`en`, `de`, `fr`, `x-default`, plus `fa` for published Persian articles and companion notes) only for existing translations, segmented XML sitemaps (`sitemap.xml` index + 6 child sitemaps), `robots.txt`, `llms.txt`, and validated Schema.org JSON-LD (`GeoCoordinates` for verified destinations/routes).
- **Global Ski Mountaineering Discovery Engine ("Discover Beyond the Famous Peaks"):** Dedicated permanent discovery hubs (`/beyond-the-peaks/`, `/de/jenseits-der-bekannten-gipfel/`, `/fr/au-dela-des-sommets-celebres/`), 16 trilingual destination profiles (48 total) spanning Europe, Caucasus & West Asia (including Iran alongside Georgia & Turkey), Central Asia, North America, South America, North Africa, and Oceania, 6 editorial classifications (`_data/discovery/classifications.yml`), curated homepage editorial rotation (`_data/discovery/featured_rotation.yml`), and an 8-stage research pipeline & public backlog (`_data/discovery/backlog.yml`).
- **Expanded Editorial Scope ("The Wider Alpine World" & "Where Disciplines Meet"):** Structured 3-tier alpine discipline taxonomy (`_data/disciplines/alpine_world.yml`), dedicated trilingual hubs (`/alpine-world/`, `/de/alpine-welt/`, `/fr/monde-alpin/`), explicit `primary_activity` route labeling (never mislabeling traditional climbing routes as SkiMo), destination-level `alpine_activities` profiles, cross-disciplinary equipment overlap/non-interchangeability matrices, and shared evidence-based safety frameworks.
- **Interactive Global Destination & Route Map:** Self-hosted Leaflet 1.9.4 with OpenStreetMap and OpenTopoMap tiles (`/map/`, `/de/map/`, `/fr/map/`), continent/classification/country/mountain-range/difficulty filtering, verified WGS84 coordinates, GPX download support for verified tracks, responsive mobile UI, and embedded detail-page mini-maps.
- **Federation Feed Hub:** Public alpine federation headline hub at `/feed/` (ISMF, UIAA, UIAA Ice Climbing, FIS, World Climbing, IFMGA/UIAGM, UIMLA, ICAR/IKAR). Newsletter subscription forms remain in `_drafts/` until a mailing provider is connected.
- **Advanced Content Discovery:** Global and language-scoped multi-facet search (`/search/`, `/de/search/`, `/fr/search/`) filtering by language, content type, category, tag, country, mountain range, equipment type, and route difficulty, plus editor-selected featured content, recently published streams, and multi-signal related content.
- **Professional Editorial Infrastructure & Expansion Blueprint:** Standardized front-matter schema (`content_id`, `lang`, `content_type`, `status`, `author`, `reviewer`, `date`, `last_modified_at`, `categories`, `tags`, `related_ids`, `sources`, optional `translation_id`), `_drafts/` workflow, scheduled publishing (`future: false` + hourly GitHub Actions cron), local-first validation (`scripts/validate_project.py` + `scripts/validate-editorial.py`), and transparent future expansion registry (`/community/`, `/de/community/`, `/fr/community/`).
- **GitHub Pages Compatible:** Uses only the `github-pages` gem and supported plugin `jekyll-redirect-from`; zero JavaScript framework dependencies. Local validation is the primary quality gate; Actions remains optional remote verification and deployment.

## Quick Start (Local Development)

Requirements: Ruby 3.2+, Bundler, Python 3.10+, and PyYAML.

```bash
bundle config set --local path 'vendor/bundle'
bundle install
python3 -m pip install pyyaml
bundle exec jekyll serve --config _config.yml,_config_dev.yml
```

Local-first validation (preferred before every substantive commit). Include
`scripts/validate_project.py`, `scripts/git_safety_check.py`,
`scripts/test_validate_project.py`, and `docs/LOCAL-DEVELOPMENT.md` together
when committing this subsystem:

```bash
python scripts/validate_project.py
python scripts/validate_project.py --full
# Incomplete only (nonzero unless --allow-skip-build):
# python scripts/validate_project.py --skip-build --allow-skip-build
```

Production build only:

```bash
JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter
```

## Documentation

- [Local Development & Validation](docs/LOCAL-DEVELOPMENT.md) — Tooling, portable validation modes, git safety checks, and troubleshooting.
- [Global Destination Discovery Engine](docs/DESTINATION-DISCOVERY.md) — Geographic neutrality principles, 6-tier editorial classification system, structured destination schema, 8-stage research pipeline, and homepage rotation.
- [Expanded Editorial Scope: SkiMo & The Wider Alpine World](docs/ALPINE-WORLD-SCOPE.md) — 3-tier discipline taxonomy, "Where Disciplines Meet" stage-by-stage framework, equipment non-interchangeability rules, and explicit route activity labeling.
- [Content Authoring Guide](docs/CONTENT-AUTHORING.md) — Publishing independent articles in English, German, or French, using `translation_id`, and adding collection items.
- [Editorial Workflow & Metadata Schema](docs/EDITORIAL-WORKFLOW.md) — Git-based peer review, drafts, scheduled publication, front-matter contract, and automated validation.
- [Newsletter & Audience Integration](docs/NEWSLETTER-INTEGRATION.md) — Connecting external GDPR-compliant double opt-in email providers (Listmonk, MailerLite, Buttondown, Brevo) with EN/DE/FR segmentation.
- [Platform Expansion Architecture](docs/ARCHITECTURE-EXPANSION.md) — Blueprint for future community contributions, interviews, verified guides, clubs, manufacturers, courses, and downloadable resources.
- [Build & Deployment Guide](docs/DEPLOYMENT.md) — GitHub Pages configuration, DNS/CNAME setup, GitHub Free notes, analytics/search-console hooks, and verification checks.
- [Search-engine pings](docs/SEARCH-PINGS.md) — Hourly Atom WebSub + IndexNow feed pings and `:30` article IndexNow cursor (`.github/workflows/search-pings.yml`).

## Repository Structure

```text
_config.yml                 Production configuration (https://skimo.info)
_config_dev.yml             Local development override
_config_preview.yml         Local preview of switched-off editions (fa, ar)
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
  wanted_photos.yml         Internal list of needed winter photography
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
