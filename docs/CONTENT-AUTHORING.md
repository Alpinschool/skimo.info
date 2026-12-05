# SKIMO Content Authoring Guide

SKIMO supports **fully independent publishing** in English (`en`), German (`de`), and French (`fr`). You never need to translate an article into the other two languages before publishing on `skimo.info`. Every published article, guide, collection item, and companion Persian note must follow the standing editorial and publishing standards documented below and enforced in `.cursor/rules/skimo-editorial-and-publishing-standards.mdc`.

---

## 1. Publishing a New Blog Article

Create a Markdown file inside the target language folder under `_posts/`:

- **English:** `_posts/en/YYYY-MM-DD-your-slug.md` → publishes to `/en/blog/your-slug/`
- **German:** `_posts/de/YYYY-MM-DD-ihr-slug.md` → publishes to `/de/blog/ihr-slug/`
- **French:** `_posts/fr/YYYY-MM-DD-votre-slug.md` → publishes to `/fr/blog/votre-slug/`

### Article Front Matter Template

```yaml
---
content_id: en-post-my-topic          # Globally unique immutable ID (see docs/EDITORIAL-WORKFLOW.md)
lang: en                              # en | de | fr
content_type: article
status: published                     # draft | review | scheduled | published | archived
translation_id: my-topic-001          # OPTIONAL: omit if no translation exists yet
title: Your Article Title
subtitle: Concise editorial subtitle explaining the scope.
description: Unique 140–160 character SEO meta description.
date: 2026-04-01
last_modified_at: 2026-04-01
author: skimo-editorial               # ID from _data/authors/authors.yml
reviewer: safety-review-desk          # OPTIONAL: use for safety-sensitive articles
expert_review_status: pending_external_review  # REQUIRED on safety content lacking a credentialed human reviewer
category: fundamentals                # Slug from _data/categories/<lang>.yml
tags:
  - skimo
  - safety
related_ids: []                       # Verified same-language content_id values
featured: false                       # Set true for blog hero highlight
editor_pick: false                    # Set true for curated picks
hero_image_id: ""                     # OPTIONAL: verified ID from _data/images.yml
direct_answer: "One-to-two sentence direct answer for readers and answer engines."
references:
  - title: "Authoritative Source Title"
    url: "https://example.org/"
    note: "Brief context on what this source supports."
---
```

### How `translation_id` Works

- If an article exists **only in one language**, omit `translation_id` (or give it a unique ID). The language switcher will automatically direct visitors to the other languages' blog homepages, and `hreflang` will emit **only** the existing language URL—never a broken link.
- If a genuine native translation is published later in German or French, add the **same** `translation_id` to both files. The language switcher, in-article translation bar, `<link rel="alternate" hreflang="...">`, and XML sitemaps will link them automatically on the next build.

### Blog Pagination

Each language blog displays 5 posts per page (`blog_posts_per_page: 5` in `_config.yml`). When a language's post count exceeds `5 × N`, add a thin pagination file `<lang>/blog/page/<N+1>/index.md` with `layout: blog`, `blog_page: <N+1>`, and `sitemap: false`.

---

## 2. Adding Collection Items

All collections are partitioned into `en/`, `de/`, and `fr/` subdirectories:

| Collection | Directory | URL Pattern |
| --- | --- | --- |
| Guides | `_guides/<lang>/` | `/<lang>/guides/<slug>/` |
| Equipment | `_equipment/<lang>/` | `/<lang>/equipment/<slug>/` |
| Destinations | `_destinations/<lang>/` | `/<lang>/destinations/<slug>/` |
| Routes | `_routes/<lang>/` | `/<lang>/routes/<slug>/` |
| Research | `_research/<lang>/` | `/<lang>/research/<slug>/` |
| Trip Reports | `_trip_reports/<lang>/` | `/<lang>/trip-reports/<slug>/` |
| Events | `_events/<lang>/` | `/<lang>/events/<slug>/` |
| Glossary | `_glossary/<lang>/` | `/<lang>/glossary/<slug>/` |

See `docs/EDITORIAL-WORKFLOW.md` for the full metadata schema across collections.

---

## 3. German and French Terminology Standards

- **German (`de`):** Use **Skitour** / **Skitouren** as the primary terms in page titles, meta descriptions, and general ski-touring content. Keep **Skibergsteigen** as a secondary term used on pages specifically focused on the alpine mountaineering / ski-mountaineering discipline itself.
- **French (`fr`):** Use **ski de randonnée** as the primary term in page titles, meta descriptions, and general ski-touring content. Keep **ski-alpinisme** as a secondary term used on pages specifically focused on the alpine mountaineering / ski-mountaineering discipline itself.

---

## 4. Companion Persian Translation & Six-Pass Review Gate

Every editorial article published on `https://skimo.info` also gets a **Persian (`fa`) translation** published as a note on `https://www.kavehrs.com/notes/`.

### Required Metadata and Attribution on the Persian Note

Each Persian note on `https://www.kavehrs.com/notes/` must include:

- A **self-referencing canonical URL** pointing to the Persian note's URL on `kavehrs.com`.
- **Reciprocal `hreflang` annotations** (`fa` ↔ `en`/`de`/`fr`) linking the Persian note and the published `skimo.info` edition(s).
- A **visible translation statement** stating that the note is a Persian translation.
- **Explicit attribution** linking back to the `skimo.info` source article.
- Proper **RTL formatting**, keeping code, filenames, commands, and URLs unchanged.

### Mandatory Six-Pass Review Gate Before Publication

Before a Persian translation is published, **six different agents** must independently review it using six distinct review lenses:

1. **Natural fluency** — fluent, idiomatic Persian that reads naturally.
2. **Terminology consistency** — consistent alpine, ski-touring, ski-mountaineering, and safety terminology.
3. **Accuracy against the source** — faithful to the `skimo.info` source with zero distortion, omission, or invented claims.
4. **Comprehension for an Iranian reader** — clear and natural for an Iranian audience.
5. **Orthography, typography, and RTL formatting** — accurate Persian spelling, ZWNJ/half-space usage, punctuation, and RTL layout (code, filenames, commands, and URLs kept unchanged).
6. **Tone and final proofread** — cohesive tone and clean final proofread.

All findings from all six review passes must be applied before publishing.

---

## 5. Image Rights and Quality Standards

- Every published image must be either:
  - One of the **owner's own photographs** with copyright explicitly documented, **or**
  - An **openly licensed photograph** under a verifiable open license only (**CC0**, **Public Domain**, **CC BY**, or **CC BY-SA**) with verified license name, license URL, photographer/author, and source URL.
- Register every photograph in `_data/images.yml` with responsive WebP variants (`src` / `src_small`), exact pixel `width` and `height`, and accurate localized `alt` text describing the actual frame.
- All images must meet **high visual and technical quality** standards.
- **No images of unclear, unverified, or restricted rights** may be committed or published.
- Note: The owner has not supplied personal photographs yet; until personal photos are supplied, use verified open-license photography only.

---

## 6. Operator Identity, Safety Review Gate & Editorial Guardrails

- **Operator:** Kaveh Rezaei Shiraz (`https://www.kavehrs.com`).
- **No invented data:** Never invent legal disclosures (addresses, registration numbers, phone numbers), credentials, expert reviewers, coordinates, GPX tracks, elevations, prices, product ratings, event dates/results, scientific DOIs, or live snow/avalanche conditions.
- **Safety external review flag:** Safety-sensitive articles, guides, and reference entries (including avalanche, glacier-rescue, and difficulty-scale entries) without sign-off from an independent, credentialed human expert must keep `expert_review_status: pending_external_review` in front matter and visibly rendered in the UI.
- **Historical vs. live conditions:** Always distinguish historical route/destination geography from live snowpack, weather, and avalanche conditions.
- **Editorial independence:** Never imply official affiliation with ISMF or any national alpine federation.
- **Contact page scope:** Contact pages (`/{en,de,fr}/contact/`) must **not** display the International Alpine Federations news feed; the federation feed lives exclusively on `/feed/`.

---

## 7. Global Map & Geographic Coverage Rules

- Global destination and interactive map coverage explicitly includes the **Caucasus, West Asia, Central Asia, and South Asia** alongside Europe, East Asia, North America, South America, Africa, and Oceania.
- Publish **only real places** backed by **reputable sources** and **verified WGS84 coordinates** (`coordinates_verified: true` with `coordinates_source`). Never fabricate locations, coordinates, or GPX tracks.

---

## 8. SEO, GEO & Pre-Merge Quality Gates

- **AI crawlers stay allowed:** Keep search, citation, grounding, and AI crawlers permitted in `robots.txt` and Cloudflare/edge settings.
- **Measurement and indexing:** Use **cookieless, GDPR-compliant analytics** plus **Google Search Console**, **Bing Webmaster Tools**, and **IndexNow** (submitting changed URLs post-deploy). Leave verification/analytics fields blank in `_data/site/config.yml` until real, authorized values are configured.
- **CI quality gates must pass:** Before opening or merging a PR, verify locally and in CI:

```bash
python3 scripts/validate-editorial.py
JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter
```

- **Master specification synchronization:** Whenever a change modifies architecture, content models, editorial policies, SEO/crawler policy, integrations, or implementation status, update `SKIMO_MASTER_PROMPT.txt` (keeping Part A and Part B strictly separated) and prepend an entry to `docs/MASTER_PROMPT_CHANGELOG.md` per `.cursor/rules/skimo-master-prompt-maintenance.mdc`.
