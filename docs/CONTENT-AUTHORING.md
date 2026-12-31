# SKIMO Content Authoring Guide

SKIMO supports **fully independent publishing** in English (`en`), German (`de`), and French (`fr`). You never need to translate an article into the other two languages before publishing on `skimo.info`. Every published article, guide, collection item, and companion Persian note must follow the standing editorial and publishing standards documented below and enforced in `.cursor/rules/skimo-editorial-and-publishing-standards.mdc`.

---

## 1. Publishing a New Blog Article

Create a Markdown file inside the target language folder under `_posts/`:

- **English:** `_posts/YYYY-MM-DD-your-slug.md` → publishes to `/blog/your-slug/`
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

- If an article exists **only in one language**, omit `translation_id` (or give it a unique ID). The language switcher will automatically direct visitors to the other languages' blog homepages (or to the home page of an edition without a journal), and `hreflang` will emit **only** the existing language URL—never a broken link.
- If a genuine native translation is published later in German or French, add the **same** `translation_id` to both files. The language switcher, in-article translation bar, `<link rel="alternate" hreflang="...">`, and XML sitemaps will link them automatically on the next build.

### Blog Pagination

Each language blog displays 5 posts per page (`blog_posts_per_page: 5` in `_config.yml`). When a language's post count exceeds `5 × N`, add a thin pagination file `<lang>/blog/page/<N+1>/index.md` with `layout: blog`, `blog_page: <N+1>`, and `sitemap: false`.

### Language Editions

`_data/site/languages.yml` lists every edition. Templates, hreflang, sitemaps, the search page, and the validators read it, so there are no language lists to edit elsewhere.

- `has_journal: false` (Arabic): no posts, blog pages, or feed. Do not add `_posts/ar/`, or link to a blog from its pages.
- Persian pages must not link to articles on kavehrs.com. The journal articles in `_posts/fa/` are the exception: they moved here from kavehrs.com and keep their links to the notes that stayed there.
- `enabled: false`: the edition is not built or referenced in production. Preview it with `_config_preview.yml` (see `docs/LOCAL-DEVELOPMENT.md`).

- `page_by_page: true` (Persian, Arabic): every page and item carries `published: false` until all six language reviews are finished and applied. A page that is not published is not built, and menus, links, language switchers, hreflang, sitemaps, and search skip it. Do not add it to `llms.txt`.

To publish a page of such an edition:

1. Set `published: true` and `language_reviewed: YYYY-MM-DD`, the day the last review was applied. `fa/search.json` follows the search page, and `fa/map-data.json` follows the map page (the same for `ar`).
2. Run `python3 scripts/validate-editorial.py`, build, and run `python3 scripts/validate-site-seo.py`. They fail if a published page has no review date, if an unpublished page is in the build, or if anything still mentions a page that is not live.

Dead links are handled in `_includes/live-links.html`: in running text the words stay and the link goes; buttons and other calls to action disappear. Add `data-cta` to a link without an arrow that should disappear too. In footer menus, `fallback_url` shows an English page until the edition has its own.

To switch on an edition:

1. Publish its home page. An edition with `page_by_page` needs no other page; any other edition needs complete, reviewed content.
2. Set `enabled: true` in `_data/site/languages.yml`.
3. Remove its two `exclude` lines (`xx/` and `_*/xx/*`) from `_config.yml`.
4. Run `python3 scripts/validate-editorial.py`. It checks that both settings agree and that UI strings and image texts exist for the edition.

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

## 4. Persian Translation & Six-Pass Review Gate

Every editorial article published on `https://skimo.info` also gets a **Persian (`fa`) translation** in the Persian journal, `_posts/fa/` (`https://skimo.info/fa/blog/`). Until 2026-12-27 these translations were published as notes on `https://www.kavehrs.com/notes/`. The notes already live there stay there; everything that was still scheduled moved here. A translation lives on **one site only**.

### Front Matter of a Persian Article

Use the fields of the source article, and:

- `lang: fa-IR`, `published: true`, and `language_reviewed: YYYY-MM-DD` (the day the sixth review was applied). A future `date` schedules the article.
- The **same `translation_id`** as the source. `hreflang` and the language switcher follow from it. Do not add an entry to `_data/persian_companions.yml`.
- `translator` (an id from `_data/authors/authors.yml`) and `translation_of` (`url`, `lang`, `title`), which show the translator and a link to the source article.
- `tags`: use a slug from `_data/tag_labels/fa.yml` if there is one, otherwise write the tag in Persian.
- `related_ids` for related articles here, and `related_links` (`title`, `url`) for related notes on kavehrs.com.
- `image_alt` and `image_caption` (optional) replace the shared text of the hero image. The caption must then include the credit and license.
- Keep `expert_review_status` as in the source.

Links in the text may point to articles that are scheduled for later: they show as plain text until the target is live. When the number of posts exceeds `5 × N`, add `fa/blog/page/<N+1>/index.md`.

### Notes That Stayed on kavehrs.com

Each Persian companion note on `https://www.kavehrs.com/notes/` must include:

- A **self-referencing canonical URL** pointing to the Persian note's URL on `kavehrs.com`.
- **Reciprocal `hreflang` annotations** (`fa` ↔ `en`/`de`/`fr`) linking the Persian note and the published `skimo.info` edition(s). On `skimo.info`, add or update the matching `translation_id` entry in `_data/persian_companions.yml` (`url` + `published_at`). The EN/DE/FR article pages emit `hreflang="fa"` only after `published_at`, so future-dated notes stay gated until their publication day. Do not put the Persian URL into article body text.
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

## 5. Image Rights, Quality Standards & Adding Photographs

Every published image on SKIMO must comply with the standing image-rights standard:

> **Current status:** The owner has not supplied personal photographs yet. Until personal photos are supplied, use verified open-license photography only (`rights_type: open_license`). Leave pages without a verifiable relevant image blank rather than using filler photos; owner photos can be dropped in later via `rights_type: owner_supplied` as documented below.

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
