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
- Add verified photographs only through `_data/images.yml` following the image-rights standard below.

---

## 3. Image Rights, Quality Standards & Adding Photographs

Every published image on SKIMO must comply with the standing image-rights standard:

1. **Accepted Rights Sources Only:**
   - **Openly licensed photographs** (`rights_type: open_license`): `CC0`, `Public domain`, `CC BY` (any version), or `CC BY-SA` (any version) with a verifiable source page URL, license URL, and photographer attribution.
   - **Owner-supplied photographs** (`rights_type: owner_supplied`): Original photographs supplied directly by the site owner who holds full copyright.
   - **Strictly prohibited:** Images with unclear rights, scraped web images, stock-agency previews, watermarked images, non-commercial/no-derivatives (`NC`/`ND`) licenses, or AI-generated images presented as real places or equipment.
2. **Quality & Subject Relevance:**
   - Hero images should be sharp, well-composed, and at least ~1600 px on the long edge (encoded to max 1800 px wide `-1800.webp` plus 960 px wide `-960.webp` responsive variants without upscaling).
   - Alt text (`alt_en`, `alt_de`, `alt_fr`) must accurately describe what is visible in the frame.
   - If no verifiable, relevant photograph exists for a page or glossary term, leave the page without `hero_image_id` rather than using an unrelated filler photo.
3. **Performance & Rendering:**
   - Always reference images by their `_data/images.yml` `id` via `hero_image_id` (or `card_image`) in front matter.
   - Layouts render hero images via `_includes/hero-figure.html` with `loading="eager"`, `fetchpriority="high"`, responsive `srcset`/`sizes`, explicit `width`/`height`, and visible photographer + license caption. Directory cards render via `_includes/picture.html` with `loading="lazy"`.

### Generating Responsive WebP Pairs

Place WebP assets under `assets/images/<category>/` (for example `assets/images/destinations/<slug>/`, `assets/images/equipment/`, `assets/images/safety/`, `assets/images/glossary/`, or `assets/images/owner/`). Generate both widths (never upscale originals narrower than 1800 px):

```bash
# Large hero variant (max 1800 px wide) and small responsive variant (960 px wide)
cwebp -q 80 -m 6 -resize 1800 0 original.jpg -o assets/images/owner/my-photo-1800.webp
cwebp -q 80 -m 6 -resize 960 0  original.jpg -o assets/images/owner/my-photo-960.webp
```

### Adding an Openly Licensed Photograph (`open_license`)

Append an entry to `_data/images.yml`:

```yaml
- id: my-verified-photo-id
  src: /assets/images/editorial/my-photo-1800.webp
  src_small: /assets/images/editorial/my-photo-960.webp
  width: 1800
  height: 1200
  alt_en: "Factual description of what is visible in English."
  alt_de: "Sachliche Bildbeschreibung auf Deutsch."
  alt_fr: "Description factuelle de l'image en français."
  caption_en: "Concise English caption."
  caption_de: "Kurze deutsche Bildunterschrift."
  caption_fr: "Légende concise en français."
  rights_type: open_license
  photographer: "Author Name"
  license: "CC BY-SA 4.0"
  license_url: "https://creativecommons.org/licenses/by-sa/4.0/"
  source_name: "Wikimedia Commons"
  source_url: "https://commons.wikimedia.org/wiki/File:Example.jpg"
  location_en: "Range, Country"
  location_de: "Gebirge, Land"
  location_fr: "Massif, Pays"
```

### Dropping In an Owner-Supplied Photograph Later (`owner_supplied`)

When the site owner supplies an original photograph to fill a photo gap or replace an open-licensed image:

1. Convert the original photo into `-1800.webp` and `-960.webp` pairs (for example under `assets/images/owner/` or the relevant section directory) and record the exact pixel `width` and `height` of the larger WebP.
2. Add a documented rights entry to `_data/images.yml` with `rights_type: owner_supplied`:

```yaml
- id: owner-surface-hoar-macro
  src: /assets/images/owner/surface-hoar-macro-1800.webp
  src_small: /assets/images/owner/surface-hoar-macro-960.webp
  width: 1800
  height: 1200
  alt_en: "Close-up of feathery surface hoar crystals resting on a shaded alpine snowpack."
  alt_de: "Nahaufnahme von federartigen Oberflächenreif-Kristallen auf schattigem Schnee."
  alt_fr: "Gros plan de cristaux de givre de surface sur un manteau neigeux ombragé."
  caption_en: "Surface hoar crystals on shaded alpine snow."
  caption_de: "Oberflächenreif-Kristalle auf schattigem Schnee."
  caption_fr: "Cristaux de givre de surface sur neige ombragée."
  rights_type: owner_supplied
  photographer: "Owner Name"
  copyright_holder: "Owner Name"
  license: "All rights reserved (owner-supplied)"
  source_name: "SKIMO Archive (owner-supplied)"
  rights_verified_at: "2026-12-04"
  location_en: "Location, Country"
  location_de: "Ort, Land"
  location_fr: "Lieu, Pays"
```

3. Reference the new `id` in the target Markdown file(s) across EN/DE/FR via `hero_image_id: owner-surface-hoar-macro`.
4. Run `python3 scripts/validate-editorial.py` and `JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter` to verify disk paths, rights fields, alt text, and HTML output. Both `_includes/hero-figure.html` and `_includes/views/photo-credits-list.html` automatically render owner-supplied credits cleanly without requiring an external `source_url` or `license_url`.
