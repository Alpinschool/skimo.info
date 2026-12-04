# SKIMO Content Authoring Guide

SKIMO supports **fully independent publishing** in English (`en`), German (`de`), and French (`fr`). You never need to translate an article into the other two languages before publishing.

---

## 1. Publishing a New Blog Article

Create a Markdown file inside the target language folder under `_posts/`:

- **English:** `_posts/en/YYYY-MM-DD-your-slug.md` → publishes to `/en/blog/your-slug/`
- **German:** `_posts/de/YYYY-MM-DD-ihr-slug.md` → publishes to `/de/blog/ihr-slug/`
- **French:** `_posts/fr/YYYY-MM-DD-votre-slug.md` → publishes to `/fr/blog/votre-slug/`

### Article Front Matter Template

```yaml
---
lang: en                              # en | de | fr
translation_id: my-topic-001          # OPTIONAL: omit if no translation exists yet
title: Your Article Title
subtitle: Concise editorial subtitle explaining the scope.
description: Unique 140–160 character SEO meta description.
date: 2026-04-01
last_modified_at: 2026-04-01
author: skimo-editorial               # ID from _data/authors/authors.yml
reviewer: safety-review-desk          # OPTIONAL: use for safety-sensitive articles
category: fundamentals                # Slug from _data/categories/<lang>.yml
tags:
  - skimo
  - safety
featured: false                       # Set true for blog hero highlight
editor_pick: false                    # Set true for curated picks
hero_image_id: ""                     # OPTIONAL: ID from _data/images.yml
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

Each language blog displays 5 posts per page (`blog_posts_per_page: 5` in `_data/site/config.yml`). When a language's post count exceeds `5 × N`, add a thin pagination file `<lang>/blog/page/<N+1>/index.md` with `layout: blog` and `blog_page: <N+1>`.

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

### Editorial Guardrails

- Never invent coordinates, GPX tracks, elevations, prices, product ratings, credentials, or scientific DOIs.
- Always distinguish historical route/destination geography from live snowpack and avalanche conditions.
- Never imply official affiliation with ISMF or any national federation.
- Add verified photographs only through `_data/images.yml` with explicit photographer credit and open license URL.
