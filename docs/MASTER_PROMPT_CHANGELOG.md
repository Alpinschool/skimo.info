# SKIMO Master Specification Changelog

This document records significant changes to [`SKIMO_MASTER_PROMPT.txt`](../SKIMO_MASTER_PROMPT.txt), the authoritative strategic specification and implementation-status reference for SKIMO (`https://skimo.info`).

## Recording Guidelines

Add a new entry at the top of the **Changelog Entries** section whenever a significant change is made to `SKIMO_MASTER_PROMPT.txt`. Minor typographical or formatting edits do not require a changelog entry.

Each entry must include:
- **Date** (`YYYY-MM-DD`)
- **Summary** of what changed
- **Sections affected** in `SKIMO_MASTER_PROMPT.txt`
- **Reason for change**
- **Related implementation paths or commits** (when available)
- **Change type** — explicitly stating whether the change reflects a **Strategic requirement update**, an **Implementation status update**, or **Both**

### Entry Template

```markdown
## YYYY-MM-DD — Short descriptive title

- **Change type:** Strategic requirement update | Implementation status update | Both
- **Sections affected:** e.g., Part A Section 9 (Interactive Global Map), Part B Section 28.1
- **Summary:** Concise description of the specification or status update.
- **Reason for change:** Approved decision, architectural evolution, or completed implementation milestone.
- **Related implementation paths / commits:** Paths or commit SHAs, if applicable.
```

---

## Changelog Entries

## 2026-12-31 — Persian journal added; scheduled translations moved from kavehrs.com

- **Change type:** Both
- **Sections affected:** Header; Part A Sections 6.1, 6.2, 6.3, 6.5, 7, 20, 23.1; Part B Section 28.1 (3, 3b, 23)
- **Summary:** The Persian edition has a journal at `/fa/blog/`. The 334 Persian translations that were scheduled on kavehrs.com for 2027-01-01 to 2027-11-30 moved to `_posts/fa/` with their text, titles, descriptions, and publication dates unchanged. New Persian translations are published here. The 282 notes kavehrs.com had already published stay there. Journal articles keep their links to those notes, so the rule against linking to kavehrs.com articles no longer covers `/fa/blog/`. The Arabic edition still has no journal.
- **Reason for change:** Owner decision: kavehrs.com becomes a personal and general knowledge site, and SKIMO holds the ski mountaineering articles in every language.
- **Related implementation paths / commits:** `_posts/fa/`, `fa/blog/`, `_data/categories/fa.yml`, `_data/site/languages.yml`, `_data/persian_companions.yml`, `_config.yml`, `_layouts/article.html`, `_includes/views/blog-{archive,tags,categories}.html`, `scripts/editions.py`, `scripts/validate-editorial.py`, `scripts/validate-site-seo.py`, `scripts/search_pings.py`

---

## 2026-12-27 — Persian and Arabic hub pages published

- **Change type:** Implementation status update
- **Sections affected:** Header, Part B Section 28.1 (3b. Persian and Arabic Editions)
- **Summary:** Fifteen hub pages per language are public after their six reviews: safety, learn, discover, training, travel, community, media, alpine world, where disciplines meet, about, editorial policy, privacy, terms, contact, and photo credits. The safety pages use the current EAWS wording for the danger scale and show the pending external review notice. Hub pages leave out the heading of a guide or trip report list that has no live items yet. Schema and collection names no longer show on the Persian and Arabic community pages. Lists on Persian pages use Persian digits, and tables in both editions are more compact on phones.
- **Reason for change:** Owner decision to publish every Persian and Arabic page as soon as it is ready.
- **Related implementation paths / commits:** `{fa,ar}/*.md`, `_data/site/languages.yml`, `_data/navigation/{fa,ar}.yml`, `_data/disciplines/`, `_includes/views/{alpine-world,community-hub}.html`, `_sass/_rtl.scss`

---

## 2026-12-27 — Photo needs list no longer promised on public pages

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (19. Media, Photography & Community Architecture)
- **Summary:** The media and photo credits pages no longer promise a list of photos SKIMO still needs, in any language. Part B now says that `_data/wanted_photos.yml` is an internal working list that no page shows; it had been recorded as live and verified.
- **Reason for change:** Owner decision. The pages announced a list that was never shown.
- **Related implementation paths / commits:** `{en,de,fr,fa,ar}/media.md`, `{en,de,fr,fa,ar}/photo-credits.md`, `README.md`

---

## 2026-12-27 — Persian and Arabic home pages published

- **Change type:** Implementation status update
- **Sections affected:** Header, Part A Sections 6.3 and 27.2 (wording only), Part B Section 28.1 (3b. Persian and Arabic Editions, 13. Mountain Safety)
- **Summary:** Both editions are switched on, and `/fa/` and `/ar/` are public. The home pages, navigation, and UI strings have passed the six reviews in each language. Every other Persian and Arabic page stays unpublished until its own six reviews are done; the home pages name those sections without linking to them. Count labels in the search and map scripts can now place the number themselves, for correct Arabic plurals. Also recorded: the owner keeps the pending expert review notice off the English, German, and French safety hubs and guides until the review of those languages starts.
- **Reason for change:** Owner decision to publish the two home pages first and every other page as soon as it is ready.
- **Related implementation paths / commits:** `fa/index.md`, `ar/index.md`, `_data/translations/{fa,ar}.yml`, `_data/navigation/{fa,ar}.yml`, `_data/images.yml`, `_data/site/languages.yml`, `_config.yml`, `llms.txt`, `assets/js/{main,map,search}.js`

---

## 2026-12-27 — Pending expert review notice on Persian and Arabic safety pages and guides

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (13. Mountain Safety)
- **Summary:** Safety hubs and guides flagged `expert_review_status: pending_external_review` can now show the notice that articles and glossary entries already show. `page_review_notice: true` in `_data/site/languages.yml` switches it on per language. It is on for Persian and Arabic; English, German, and French output is unchanged. CI fails if a flagged page in a switched-on language does not show the notice.
- **Reason for change:** The flag must be visible to readers before the Persian and Arabic safety pages go live.
- **Related implementation paths / commits:** `_includes/expert-review-notice.html`, `_layouts/page.html`, `_layouts/guide.html`, `_data/site/languages.yml`, `_data/translations/fa.yml`, `scripts/validate-site-seo.py`, `scripts/editions.py`

---

## 2026-12-27 — Persian and Arabic editions go live page by page

- **Change type:** Both
- **Sections affected:** Header; Part A Sections 6.1, 6.3; Part B Section 28.1 Subsystem 3b
- **Summary:** Replaced the single first release of the Persian and Arabic editions. The home pages go live first, then every other page once its six language reviews are finished and applied. Part B records the per-page publishing gate: unreviewed pages are not built, live pages do not link to them, and the validators fail on either. Until the editions have their own legal, policy, and contact pages, the footer links to the English ones and says so.
- **Reason for change:** Owner decision on the release order.
- **Related implementation paths / commits:** `_data/site/languages.yml`, `_includes/live-links.html`, `_includes/live-nav.html`, `_includes/live-pages.html`, `_layouts/default.html`, `_layouts/home.html`, `scripts/editions.py`, `scripts/validate-editorial.py`, `scripts/validate-site-seo.py`

## 2026-12-27 — Persian and Arabic reference items drafted (switched off)

- **Change type:** Implementation status update
- **Sections affected:** Header; Part B Section 28.1 Subsystem 3b
- **Summary:** All 131 reference items are drafted in Persian and in Arabic, which completes the content of the first release of the two editions. None of this text has been through the six-pass review yet, and both editions stay switched off in production.
- **Reason for change:** Third step towards the first release of the two editions.
- **Related implementation paths / commits:** `_destinations/{fa,ar}/`, `_glossary/{fa,ar}/`, `_routes/{fa,ar}/`, `_guides/{fa,ar}/`, `_equipment/{fa,ar}/`, `_research/{fa,ar}/`, `_events/{fa,ar}/`, `_trip_reports/{fa,ar}/`, `term_fa`/`term_ar` in `_glossary/{en,de,fr}/`, `_data/tag_labels/`, `_includes/tag-labels.html`, `_sass/_pages.scss`

## 2026-12-27 — Persian and Arabic hub pages and UI strings drafted (switched off)

- **Change type:** Both
- **Sections affected:** Header; Part A Section 6.1; Part B Section 28.1 Subsystem 3b
- **Summary:** Part A records the Arabic number and date conventions: Gregorian calendar, Western digits, and the month names يناير, فبراير and so on. Part B records the drafted UI strings, navigation, shared data strings, and 31 hub pages per language. None of this text has been through the six-pass review yet, and both editions stay switched off in production.
- **Reason for change:** Approved Arabic conventions, and the second step towards the first release of the two editions.
- **Related implementation paths / commits:** `fa/`, `ar/`, `_data/translations/{fa,ar}.yml`, `_data/navigation/{fa,ar}.yml`, `_data/discovery/`, `_data/disciplines/`, `_data/images.yml`, `_data/federation_feeds.yml`, `_data/expansion/registry.yml`, `_data/authors/authors.yml`, `_data/entities/wikidata.yml`

## 2026-12-27 — Persian and Arabic editions approved; technical groundwork (switched off)

- **Change type:** Both
- **Sections affected:** Header; Part A Sections 6.1, 6.2, 6.3, 6.5, 7, 22 (edition governance wording), 23.1, 27.2; Part B Section 28.1 Subsystems 1, 3 (new 3b), 4, 23
- **Summary:** Recorded the two approved editions `/fa/` and `/ar/`, which have no journal and whose first release contains the hub pages together with all 131 reference items per language. The Persian edition does not link to articles on kavehrs.com. Part B records the groundwork: language data drives templates, hreflang, sitemaps, and validators; right-to-left styles; self-hosted Vazirmatn; Persian digits and Solar Hijri dates. Both editions stay switched off in production.
- **Reason for change:** Owner approval of the Persian and Arabic editions, their scope, and the no-journal amendment to Sections 6.2 and 7.
- **Related implementation paths / commits:** `_data/site/languages.yml`, `_config.yml`, `_config_preview.yml`, `_includes/translation-index.html`, `_includes/translation-urls.html`, `_includes/active-languages.html`, `_sass/_rtl.scss`, `scripts/editions.py`, `scripts/validate-site-seo.py`, `scripts/validate-editorial.py`

## 2026-12-27 — Footer profile row: Instagram, Facebook, WhatsApp

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystem 2 (Branding, Domain Independence & Footer Attribution)
- **Summary:** The footer profile row in every language edition now shows exactly Instagram, Facebook, and WhatsApp. GitHub and LinkedIn were removed from that row only and stay in `Organization.sameAs`. The Facebook URL already published in `social.same_as` moved to `social.facebook`. WhatsApp is a button whose destination is stored encoded in `assets/js/main.js` and decoded only on click; the number is not written in markup, data, structured data, or docs. This is obfuscation, not access control: a client that runs the script can recover the number.
- **Reason for change:** Owner request for the footer row.
- **Related implementation paths / commits:** `_includes/footer.html`, `_data/site/config.yml`, `_includes/structured-data.html`, `_sass/_layout.scss`, `assets/js/main.js`, `SKIMO_MASTER_PROMPT.txt`

## 2026-12-21 — 2027-11-01–30 scheduled article batch (30×EN/DE/FR)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystem 5 (Independent Editorial Blogs)
- **Summary:** Added the scheduled 2027-11-01–30 trilingual blog batch (30 topics × EN/DE/FR = 90 posts) with future dates `YYYY-MM-DD 06:00:00 +0000`, shared `translation_id`s, EN `redirect_from`, verified `hero_image_id`s, and `pending_external_review` on safety articles. Blog pagination stubs extended through page 73. Post counts updated to 363 EN / 363 DE / 363 FR. Persian companions out of scope. Completes the H2 yearly calendar through 2027-11-30.
- **Reason for change:** Yearly content calendar implementation for November 2027 (Part B status sync).
- **Related implementation paths / commits:** `_posts/{en,de,fr}/2027-11-01-*` through `2027-11-30-*`, `{en,de,fr}/blog/page/{68..73}/`, `SKIMO_MASTER_PROMPT.txt` Part B blog notes

## 2026-12-21 — 2027-10-01–31 scheduled article batch (31×EN/DE/FR)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystem 5 (Independent Editorial Blogs)
- **Summary:** Added the scheduled 2027-10-01–31 trilingual blog batch (31 topics × EN/DE/FR = 93 posts) with future dates `YYYY-MM-DD 06:00:00 +0000`, shared `translation_id`s, EN `redirect_from`, verified `hero_image_id`s, and `pending_external_review` on safety articles. Competition-calendar pieces publish only verified dates (none invented). Blog pagination stubs extended through page 67. Post counts updated to 333 EN / 333 DE / 333 FR. Persian companions out of scope.
- **Reason for change:** Yearly content calendar implementation for October 2027 (Part B status sync).
- **Related implementation paths / commits:** `_posts/{en,de,fr}/2027-10-01-*` through `2027-10-31-*`, `{en,de,fr}/blog/page/{62..67}/`, `SKIMO_MASTER_PROMPT.txt` Part B blog notes

## 2026-12-21 — 2027-09-01–30 scheduled article batch (30×EN/DE/FR)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystem 5 (Independent Editorial Blogs)
- **Summary:** Added the scheduled 2027-09-01–30 trilingual blog batch (30 topics × EN/DE/FR = 90 posts) with future dates `YYYY-MM-DD 06:00:00 +0000`, shared `translation_id`s, EN `redirect_from`, verified `hero_image_id`s, and `pending_external_review` on safety articles. Blog pagination stubs extended through page 61. Post counts updated to 302 EN / 302 DE / 302 FR. Persian companions out of scope.
- **Reason for change:** Yearly content calendar implementation for September 2027 (Part B status sync).
- **Related implementation paths / commits:** `_posts/{en,de,fr}/2027-09-01-*` through `2027-09-30-*`, `{en,de,fr}/blog/page/{56..61}/`, `SKIMO_MASTER_PROMPT.txt` Part B blog notes

## 2026-12-21 — 2027-08-01–31 scheduled article batch (31×EN/DE/FR)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystem 5 (Independent Editorial Blogs)
- **Summary:** Added the scheduled 2027-08-01–31 trilingual blog batch (31 topics × EN/DE/FR = 93 posts) with future dates `YYYY-MM-DD 06:00:00 +0000`, shared `translation_id`s, `direct_answer` boxes, EN `redirect_from: /en/blog/{slug}/`, verified open-license `hero_image_id`s from `_data/images.yml`, and `expert_review_status: pending_external_review` plus `safety_notice` on transceiver/airbag/pack-access and avalanche-course articles. Blog pagination stubs already extended through page 55 per language. Blog post counts updated to 272 EN / 272 DE / 272 FR. Persian companion notes were out of scope for this batch.
- **Reason for change:** Yearly content calendar implementation for 2027-08-01 through 2027-08-31 (Part B status sync after post-count change).
- **Related implementation paths / commits:** `_posts/{en,de,fr}/2027-08-01-*` through `2027-08-31-*`, `{en,de,fr}/blog/page/{50..55}/`, `SKIMO_MASTER_PROMPT.txt` Part B blog notes

## 2026-12-21 — Blog pagination stubs extended to pages 50–55 (August batch prep)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystem 5 (Independent Editorial Blogs)
- **Summary:** Updated blog pagination path range from `{2..49}` to `{2..55}` in each language edition after adding thin `blog_page` stubs for pages 50–55 (`en/blog/page/` → `/blog/page/N/`, plus `/de/blog/page/N/` and `/fr/blog/page/N/`). Verified trilingual post counts remain 241 EN / 241 DE / 241 FR; the 2027-08-01–31 scheduled batch is in progress and is not marked complete.
- **Reason for change:** Part B path accuracy after pagination stubs were added to capacity for the forthcoming August 2027 post-count increase (`blog_posts_per_page: 5`), without marking incomplete August articles as implemented.
- **Related implementation paths / commits:** `{en,de,fr}/blog/page/{50..55}/`, `SKIMO_MASTER_PROMPT.txt` Part B blog paths/notes

## 2026-12-21 — 2027-06-16–07-31 scheduled article batch (46×EN/DE/FR)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystem 5 (Independent Editorial Blogs)
- **Summary:** Added the scheduled 2027-06-16–07-31 trilingual blog batch (46 topics × EN/DE/FR = 138 posts) with future dates `YYYY-MM-DD 06:00:00 +0000`, shared `translation_id`s, `direct_answer` boxes, EN `redirect_from: /en/blog/{slug}/`, verified open-license `hero_image_id`s from `_data/images.yml`, and `expert_review_status: pending_external_review` plus `safety_notice` on safety-flagged articles. Blog pagination stubs extended to pages 40–49 per language. Blog post counts updated to 241 EN / 241 DE / 241 FR. Persian companion notes were out of scope for this batch.
- **Reason for change:** Yearly content calendar implementation for 2027-06-16 through 2027-07-31 (Part B status sync after post-count change).
- **Related implementation paths / commits:** `_posts/{en,de,fr}/2027-06-16-*` through `2027-07-31-*`, `{en,de,fr}/blog/page/{40..49}/`, `SKIMO_MASTER_PROMPT.txt` Part B blog notes

## 2026-12-19 — Reciprocal Persian fa hreflang for published companion notes

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystem 3 (Language Editions), Subsystem 23 (International SEO)
- **Summary:** Added `_data/persian_companions.yml` keyed by `translation_id` and wired `_includes/seo.html` plus `_includes/sitemap-url.xml` so EN/DE/FR articles emit reciprocal `hreflang="fa"` pointing at the matching published note on `https://www.kavehrs.com/blog/...`. Future-dated notes stay gated until `published_at` (`site.time`), matching `future: false`. Article body text is unchanged. SEO validation now accepts external Persian companion URLs while still requiring on-site EN/DE/FR cluster reciprocity.
- **Reason for change:** Approved Part A requirement (Sections 6.5 and 23.1) that published Persian companions carry reciprocal `fa` hreflang with the skimo.info editions.
- **Related implementation paths / commits:** `_data/persian_companions.yml`, `_includes/persian-companion-url.html`, `_includes/seo.html`, `_includes/sitemap-url.xml`, `scripts/validate-site-seo.py`, `scripts/validate-editorial.py`

## 2026-12-15 — June 2027 scheduled article batch (15×EN/DE/FR, final six-month plan)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystem 5 (Independent Editorial Blogs)
- **Summary:** Added the scheduled 2027-06-01–15 trilingual blog batch (15 topics × EN/DE/FR = 45 posts) with future dates `YYYY-MM-DD 06:00:00 +0000`, shared `translation_id`s, `direct_answer` boxes, EN `redirect_from: /en/blog/{slug}/`, verified open-license `hero_image_id`s from `_data/images.yml`, and `expert_review_status: pending_external_review` plus `safety_notice` on safety-flagged articles. Blog pagination stubs extended to pages 37–39 per language. Blog post counts updated to 195 EN / 195 DE / 195 FR. This closes the six-month scheduled content plan range through 2027-06-15.
- **Reason for change:** Six-month scheduled content plan June batch implementation (Part B status sync; final batch).
- **Related implementation paths / commits:** `_posts/{en,de,fr}/2027-06-01-*` through `2027-06-15-*`, `{en,de,fr}/blog/page/{37..39}/`, `SKIMO_MASTER_PROMPT.txt` Part B blog notes

## 2026-12-15 — May 2027 scheduled article batch (31×EN/DE/FR)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystem 5 (Independent Editorial Blogs)
- **Summary:** Added the scheduled 2027-05-01–31 trilingual blog batch (31 topics × EN/DE/FR = 93 posts) with future dates `YYYY-MM-DD 06:00:00 +0000`, shared `translation_id`s, `direct_answer` boxes, EN `redirect_from: /en/blog/{slug}/`, verified open-license `hero_image_id`s from `_data/images.yml`, and `expert_review_status: pending_external_review` plus `safety_notice` on safety-flagged articles. Blog pagination stubs extended to pages 31–36 per language. Blog post counts updated to 180 EN / 180 DE / 180 FR.
- **Reason for change:** Six-month scheduled content plan May batch implementation (Part B status sync).
- **Related implementation paths / commits:** `_posts/{en,de,fr}/2027-05-01-*` through `2027-05-31-*`, `{en,de,fr}/blog/page/{31..36}/`, `SKIMO_MASTER_PROMPT.txt` Part B blog notes


## 2026-12-15 — April 2027 scheduled article batch (30×EN/DE/FR)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystem 5 (Independent Editorial Blogs)
- **Summary:** Added the scheduled 2027-04-01–30 trilingual blog batch (30 topics × EN/DE/FR = 90 posts) with future dates `YYYY-MM-DD 06:00:00 +0000`, shared `translation_id`s, `direct_answer` boxes, EN `redirect_from: /en/blog/{slug}/`, verified open-license `hero_image_id`s from `_data/images.yml`, and `expert_review_status: pending_external_review` plus `safety_notice` on safety-flagged articles. Blog pagination stubs extended to pages 25–30 per language. Blog post counts updated to 149 EN / 149 DE / 149 FR.
- **Reason for change:** Six-month scheduled content plan April batch implementation (Part B status sync).
- **Related implementation paths / commits:** `_posts/{en,de,fr}/2027-04-01-*` through `2027-04-30-*`, `{en,de,fr}/blog/page/{25..30}/`, `SKIMO_MASTER_PROMPT.txt` Part B blog notes


## 2026-12-15 — March 2027 scheduled article batch (31×EN/DE/FR)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystem 5 (Independent Editorial Blogs)
- **Summary:** Added the scheduled 2027-03-01–31 trilingual blog batch (31 topics × EN/DE/FR = 93 posts) with future dates `YYYY-MM-DD 06:00:00 +0000`, shared `translation_id`s, `direct_answer` boxes, EN `redirect_from: /en/blog/{slug}/`, verified open-license `hero_image_id`s from `_data/images.yml`, and `expert_review_status: pending_external_review` plus `safety_notice` on safety-flagged articles. Blog pagination stubs extended to pages 19–24 per language. Blog post counts updated to 119 EN / 119 DE / 119 FR.
- **Reason for change:** Six-month scheduled content plan March batch implementation (Part B status sync).
- **Related implementation paths / commits:** `_posts/{en,de,fr}/2027-03-01-*` through `2027-03-31-*`, `{en,de,fr}/blog/page/{19..24}/`, `SKIMO_MASTER_PROMPT.txt` Part B blog notes


## 2026-12-15 — February 2027 scheduled article batch (28×EN/DE/FR)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystem 5 (Independent Editorial Blogs)
- **Summary:** Added the scheduled 2027-02-01–28 trilingual blog batch (28 topics × EN/DE/FR = 84 posts) with future dates `YYYY-MM-DD 06:00:00 +0000`, shared `translation_id`s, `direct_answer` boxes, EN `redirect_from: /en/blog/{slug}/`, verified open-license `hero_image_id`s from `_data/images.yml`, and `expert_review_status: pending_external_review` plus `safety_notice` on safety-cluster articles (glide-snow, serac/icefall, rope-team glacier, crevasse rescue, February reality check). Blog pagination stubs extended to pages 13–18 per language. Blog post counts updated to 88 EN / 88 DE / 88 FR.
- **Reason for change:** Six-month scheduled content plan February batch implementation (Part B status sync).
- **Related implementation paths / commits:** `_posts/{en,de,fr}/2027-02-01-*` through `2027-02-28-*`, `{en,de,fr}/blog/page/{13..18}/`, `SKIMO_MASTER_PROMPT.txt` Part B blog notes

## 2026-12-15 — January 2027 scheduled article batch (31×EN/DE/FR)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystem 5 (Independent Editorial Blogs)
- **Summary:** Added the scheduled 2027-01-01–31 trilingual blog batch (31 topics × EN/DE/FR = 93 posts) with future dates `YYYY-MM-DD 06:00:00 +0000`, shared `translation_id`s, `direct_answer` boxes, EN `redirect_from: /en/blog/{slug}/`, verified open-license `hero_image_id`s from `_data/images.yml`, and `expert_review_status: pending_external_review` plus `safety_notice` on safety-cluster articles. Blog pagination stubs pages 2–12 per language. Blog post counts updated to 60 EN / 60 DE / 60 FR. Topics span progressive season goals through midwinter skill maintenance (wind slab, rescue gear, destinations, difficulty scales).
- **Reason for change:** Six-month scheduled content plan January batch implementation (Part B status sync).
- **Related implementation paths / commits:** `_posts/{en,de,fr}/2027-01-01-*` through `2027-01-31-*`, `{en,de,fr}/blog/page/{2..12}/`, `SKIMO_MASTER_PROMPT.txt` Part B blog notes

## 2026-12-15 — Blog pagination stubs through page 12 (EN/DE/FR)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystem 5 (Independent Editorial Blogs)
- **Summary:** Recorded language-edition blog pagination stubs for pages 2–12 (`en/blog/page/` → `/blog/page/N/`, plus `/de/blog/page/N/` and `/fr/blog/page/N/`), matching `blog_posts_per_page: 5` capacity through 60 posts per language. Page 1 remains each edition’s blog index; pages `blog_page > 1` stay `sitemap: false` / `noindex`. Merged post counts remain 29 EN / 29 DE / 29 FR; January 2027 scheduled batch noted as in progress, not yet merged/verified.
- **Reason for change:** Specification sync after adding pagination stubs for upcoming scheduled-article growth (language edition structure).
- **Related implementation paths / commits:** `en/blog/page/{2..12}/`, `de/blog/page/{2..12}/`, `fr/blog/page/{2..12}/`, `SKIMO_MASTER_PROMPT.txt` Part B blog notes

## 2026-12-15 — December 2026 scheduled article batch (16×EN/DE/FR)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystems 5 (Independent Editorial Blogs) and 13 (Mountain Safety)
- **Summary:** Added the scheduled 2026-12-16–31 trilingual blog batch (16 topics × EN/DE/FR = 48 posts) with future dates `YYYY-MM-DD 06:00:00 +0000`, shared `translation_id`s, `direct_answer` answer boxes, EN `redirect_from: /en/blog/{slug}/`, verified `hero_image_id`s from `_data/images.yml`, and `expert_review_status: pending_external_review` plus `safety_notice` on safety-cluster articles. Blog post counts updated to 29 EN / 29 DE / 29 FR. Topics span decision frameworks (3×3 / Reduction / Stop or Go) through holiday crowding in avalanche terrain.
- **Reason for change:** Six-month scheduled content plan December batch implementation (Part B status sync after publishing future-dated posts).
- **Related implementation paths / commits:** `_posts/{en,de,fr}/2026-12-16-*` through `2026-12-31-*`, `SKIMO_MASTER_PROMPT.txt` Part B blog/safety notes

## 2026-12-10 — English unprefixed root URL architecture (option A)

- **Change type:** Both
- **Sections affected:** Part A Section 6.1 (First-Class Trilingual Architecture) and related language/homepage/journal references; Part B Section 28.1 Subsystems 3 (Language Editions) and 23 (International SEO)
- **Summary:** Approved strategic change: English canonical URLs move to the unprefixed root (`/`, `/blog/`, `/guides/`, …) while German and French keep `/de/` and `/fr/`. The site root `/` is the English homepage; `hreflang` `en` and `x-default` target unprefixed English URLs. Legacy `/en/...` URLs remain as redirect stubs; EN feed dual-publishes at `/blog/feed.xml` and `/en/blog/feed.xml`.
- **Reason for change:** Owner chose option A for English-as-default URL architecture (English is not “the /en/ section”; English lives at the root).
- **Related implementation paths / commits:** `_config.yml`, `_data/site/languages.yml`, `_data/navigation/en.yml`, `index.md`, `en/**` redirect stubs, `blog/feed.xml`, `_includes/{seo,sitemap-url,atom-feed,language-switcher,structured-data}.html`, layouts/views lang_prefix helpers, `llms.txt`, `scripts/{validate-site-seo,search_pings,test_search_pings,validate-llms-txt}.py`, `lighthouserc.json`

## 2026-12-10 — Destinations/routes expansion batch 1 (hubs + 8 routes)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystems 6 (Destination Database), 9 (Route Database), 10 (Interactive Global Map)
- **Summary:** Added indexable EN/DE/FR country and Alps range hubs (`/{lang}/destinations/{iran,georgia,norway,japan,morocco,alps}/`) with `_includes/views/geo-hub-directory.html`. Grew verified routes from 13 to 21 per language (8 sourced reference corridors: Sabalan NE, Alam-Kuh/Hesarchal, Erciyes East/Tekir, Kaçkar Ayder–Kavrun, Jiehkkevárri, Vihren/Kabata, Dena Qash-Mastan, Asahidake) with destination `known_routes` links. No GPX published (none verified/permitted yet). Destinations remain at 41 (already above the 40 target). Map marker count rises to 62 per language (41 + 21).
- **Reason for change:** Yearly SEO/GEO plan to-do `destinations-routes-expansion` (batch 1 of multi-PR delivery toward 35 routes).
- **Related implementation paths / commits:** `_includes/views/geo-hub-directory.html`, `{en,de,fr}/destinations/{iran,georgia,norway,japan,morocco,alps}.md`, `_routes/{en,de,fr}/*` (8 new), destination `known_routes` updates, `{en,de,fr}/destinations.md` hub links

## 2026-12-10 — llms.txt upgrade (entity facts + hub summaries + validator)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 Subsystem 23 (International SEO, Sitemaps, JSON-LD & AI Discoverability)
- **Summary:** Upgraded root `llms.txt` with verified operator entity facts (Kaveh Rezaei Shiraz / kavehrs.com; no invented legal fields), one-line summaries for core hubs, selected high-intent safety/destination article URLs, and Impressum / Mentions légales links. Added `scripts/validate-llms-txt.py` and wired it into `scripts/validate_project.py`. No per-language llms.txt variants (none existed).
- **Reason for change:** Yearly SEO/GEO plan to-do `llms-txt-upgrade` (low-priority supplementary AI discovery aid).
- **Related implementation paths / commits:** `llms.txt`, `scripts/validate-llms-txt.py`, `scripts/validate_project.py`

## 2026-12-10 — Content audit refresh (thin guides, FR blog parity, safety lastReviewed)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystem 5 Independent Language Blogs; Subsystem 11 Learning Center; Subsystem 13 Mountain Safety)
- **Summary:** Strengthened previously thin hut-planning, aerobic-endurance, glacier-travel, mountain-ethics, rope-systems, and winter ice/mixed guides in EN/DE/FR with cited references and internal links; restored FR blog parity with an Iran geography companion post (`ski de randonnée` primary); re-checked safety hubs and set `last_reviewed: 2026-12-10` while keeping `expert_review_status: pending_external_review` (no invented reviewers).
- **Reason for change:** Yearly SEO/GEO plan to-do `content-audit-refresh` (thin guides ~212–400 words, FR one post behind, seasonal safety freshness signals).
- **Related implementation paths / commits:** `_guides/{en,de,fr}/` (six refreshed guide triplets), `_posts/fr/2026-01-24-ski-de-randonnee-en-iran-geographie.md`, `{en,de,fr}/safety.md`

## 2026-12-10 — Avalanche danger-levels article (EN/DE/FR)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystem 5 Independent Language Blogs; Subsystem 13 Mountain Safety; Subsystem 19 Media counts)
- **Summary:** Published a trilingual in-depth article on the European Avalanche Danger Scale for ski tourers (`Skitouren` / `ski de randonnée` primary terms)—levels 1–5, snowpack stability / triggering distribution / size, why level 3 concentrates recreational accidents (cited EAWS/SLF/Techel & Zweifel), common misreadings, and pairing with avalanche problems and terrain—with `callout--answer` via `direct_answer`, cited reputable sources, `expert_review_status: pending_external_review`, and new verified open-license hero `pralognan-avalanche-level3` (CC BY-SA 4.0, Florian Pépellin). Blog post counts updated to 13 EN / 13 DE / 12 FR; blog hero-coverage count updated 35 → 38; series backlinks from bulletin/problems/transceiver/companion-rescue articles, safety hubs, and danger-level glossary entries.
- **Reason for change:** Peak-season safety-cluster publishing cadence (next unpublished P0 roadmap topic after the companion-rescue article).
- **Related implementation paths / commits:** `_posts/en/2026-12-10-avalanche-danger-levels-explained.md`, `_posts/de/2026-12-10-lawinenwarnstufen-erklaert.md`, `_posts/fr/2026-12-10-niveaux-de-risque-d-avalanche.md`, `_data/images.yml`, `assets/images/safety/pralognan-avalanche-level3-{1800,960}.webp`

## 2026-12-09 — Avalanche companion-rescue article (EN/DE/FR)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystem 5 Independent Language Blogs; Subsystem 13 Mountain Safety; Subsystem 19 Media counts)
- **Summary:** Published a trilingual in-depth article on avalanche companion rescue for ski tourers (`Skitouren` / `ski de randonnée` primary terms)—first minutes and burial-survival window (cited SLF/Procter/Brugger), scene safety, transceiver search link-through, probing, V-shaped snow conveyor, airway care, help call, and practice—with `callout--answer` via `direct_answer`, cited reputable sources, `expert_review_status: pending_external_review`, and reused verified open-license hero `avalanche-probe-training` (USMC public domain). Blog post counts updated to 12 EN / 12 DE / 11 FR; blog hero-coverage count updated 32 → 35; FR `blog/page/3` added; series backlinks from EAWS/transceiver/bulletin articles, safety hubs, and companion-rescue glossary entries.
- **Reason for change:** Peak-season safety-cluster publishing cadence (next unpublished P0 roadmap topic after the bulletin-reading article).
- **Related implementation paths / commits:** `_posts/en/2026-12-09-avalanche-companion-rescue-for-ski-tourers.md`, `_posts/de/2026-12-09-kameradenrettung-nach-lawinenverschuettung.md`, `_posts/fr/2026-12-09-secours-entre-pratiquants-apres-ensevelissement.md`, `fr/blog/page/3/index.md`

## 2026-12-08 — Avalanche bulletin reading article (EN/DE/FR)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystem 5 Independent Language Blogs; Subsystem 13 Mountain Safety; Subsystem 19 Media counts)
- **Summary:** Published a trilingual in-depth article on how to read an avalanche bulletin for ski tourers (`Skitouren` / `ski de randonnée` primary terms)—EAWS danger levels, problems, aspect/elevation rose, trend, likelihood/size, trip-planning role (never go/no-go alone), regional hosts (SLF, Lawinenwarndienste, BERA, Avalanche Canada, avalanche.org), and bulletin limits—with `callout--answer` via `direct_answer`, cited official sources, `expert_review_status: pending_external_review`, and reused verified open-license hero `snow-pit-profile` (CC BY-SA 3.0). Blog post counts updated to 11 EN / 11 DE / 10 FR; blog hero-coverage count updated 29 → 32.
- **Reason for change:** Peak-season safety-cluster publishing cadence (next unpublished P0 roadmap topic after the transceiver-search article).
- **Related implementation paths / commits:** `_posts/en/2026-12-08-how-to-read-an-avalanche-bulletin.md`, `_posts/de/2026-12-08-lawinenlagebericht-richtig-lesen.md`, `_posts/fr/2026-12-08-comment-lire-le-bera.md`

## 2026-12-07 — Long-tail / question keyword expansion on cluster hubs

- **Change type:** Implementation status update
- **Sections affected:** Part B Subsystem 6 (Multilingual Architecture); Part B Section 23 (International SEO)
- **Summary:** Extended the trilingual keyword map with 201 long-tail and question keywords (67 EN / 67 DE / 67 FR) across start, safety, equipment, destinations, routes, training, competitions, and glossary clusters; assigned a primary native keyword to every planned yearly-roadmap article (40 rows). Applied FAQ answer boxes, question-form H2s, internal anchors, and meta polish on cluster pillars in EN/DE/FR without inventing facts or removing safety flags. Fluency pass under the owner eloquence rule rewrote stuffed FAQ H2s and list-like metas so long-tails appear only where they read naturally; remaining phrases stay map-only.
- **Reason for change:** Owner-approved expansion phase after primary-term rewrite (#29); owner eloquence rule before merge of PR #30.
- **Related implementation paths / commits:** Project store `docs/skimo-keyword-map.md` §§8–9; `{en,de,fr}/{discover,learn,safety,equipment,destinations,routes,training,competitions,glossary}.md`

## 2026-12-07 — Trilingual keyword map & on-page targeting rewrite

- **Change type:** Implementation status update
- **Sections affected:** Part B Subsystem 6 (Multilingual Architecture); Part B Section 23 (International SEO)
- **Summary:** Full EN/DE/FR keyword-and-content targeting review produced a user-facing keyword map aligned with the one-year SEO/GEO article roadmap. On-page rewrites applied native primary terms to previously weak DE/FR destination, route, and equipment titles/descriptions (Skitouren / ski de randonnée), refreshed EN safety/map/travel dual ski-touring wording, added DE/FR discover H2/answer-box anchors to definition pages, and updated alpine-skimo-hero DE/FR alt/caption terminology. Schema `alternateName` and glossary discipline synonyms from PR #27 left intact. No invented facts; Cosmiques mixed routes remain non-ski-tour targets.
- **Reason for change:** Owner task for full keyword map + on-page rewrite after PR #27 EN targeting; closes terminology gaps flagged in `docs/keyword-research.md` §6.2 for destinations/equipment/routes.
- **Related implementation paths / commits:** Project store `docs/skimo-keyword-map.md`; `_destinations/{de,fr,en}/`, `_routes/{en,de,fr}/`, `_equipment/{de,fr,en}/`, `_posts/en/`, `_guides/{en,de,fr}/`, `_research/{en,de,fr}/`, `_events/{en,de,fr}/`, `{en,de,fr}/discover.md`, `en/safety.md`, `en/map.md`, `en/travel.md`, `_data/images.yml`, `SKIMO_MASTER_PROMPT.txt`

## 2026-12-07 — Avalanche transceiver-search article (EN/DE/FR)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystem 4 Independent Language Blogs; Subsystem 13 Mountain Safety; Subsystem 19 Media counts)
- **Summary:** Published a trilingual in-depth article on avalanche transceiver (LVS/DVA) search phases for ski tourers (`Skitouren` / `ski de randonnée` primary terms)—signal, coarse, fine, and probing—with `callout--answer` via `direct_answer`, cited SLF KAT / Avalanche Canada / ANENA / EAWS sources, `expert_review_status: pending_external_review`, and reused verified open-license hero `avalanche-rescue-training` (CC BY-SA 4.0). Blog post counts updated to 10 EN / 10 DE / 9 FR; blog hero-coverage count updated 26 → 29.
- **Reason for change:** Peak-season safety-cluster publishing cadence (next unpublished roadmap topic after the EAWS problems article).
- **Related implementation paths / commits:** `_posts/en/2026-12-07-avalanche-transceiver-search-for-ski-tourers.md`, `_posts/de/2026-12-07-lvs-suche-bei-skitouren.md`, `_posts/fr/2026-12-07-recherche-dva-ski-de-randonnee.md`

## 2026-12-06 — EN skimo / ski mountaineering on-page targeting

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystems 3 Language Architecture, 18 Multilingual Technical Glossary, 23 International SEO / JSON-LD)
- **Summary:** Recorded owner-approved English dual targeting of "ski mountaineering" and "skimo" on the home page, hubs, and key fundamentals articles (natural titles/descriptions/intros; internal links to the What-is article and new glossary head term); added trilingual glossary entries (EN Ski Mountaineering / DE Skibergsteigen / FR Ski-alpinisme) with `skimo` / `SkiMo` synonyms; Organization and WebSite JSON-LD `alternateName` now include `skimo`; `llms.txt` documents the synonym and definition entry points. DE/FR hub primary terms (Skitouren / ski de randonnée) unchanged; URLs and hreflang unchanged. Glossary count updated to 41 terms per language (123 total).
- **Reason for change:** Owner-approved on-page audit and fixes for EN keyword targeting of "skimo" and "ski mountaineering".
- **Related implementation paths / commits:** `_glossary/{en,de,fr}/` discipline head terms, `en/{index,discover,learn,equipment,safety,destinations,routes,glossary,competitions,training,research}.md`, key `_posts/en/*ski-mountaineering*`, `_includes/structured-data.html`, `llms.txt`, `_config.yml`

## 2026-12-06 — Temporary kavehrs.com search-ping fallback on skimo.info Actions

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystem 1 / search pings)
- **Summary:** Added removable `.github/workflows/kavehrs-search-pings.yml` and `--site kavehrs` profile in `scripts/search_pings.py` so kavehrs.com WebSub + IndexNow pings can run from Alpinschool/skimo.info while KavehRS/website Actions is billing-locked. Articles come from the live kavehrs.com sitemap (no other-repo checkout). Documented disable steps and GitHub cron throttle (~3 scheduled runs / 8 hours observed).
- **Reason for change:** Owner-approved workaround after KavehRS account billing lock blocked website Actions jobs.
- **Related implementation paths / commits:** `.github/workflows/kavehrs-search-pings.yml`, `scripts/search_pings.py`, `scripts/test_search_pings.py`, `docs/SEARCH-PINGS.md`, `docs/DEPLOYMENT.md`

## 2026-12-06 — EAWS avalanche-problems article + article pending-review UI

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystem 13 Mountain Safety; Subsystem 19 Media counts)
- **Summary:** Published a trilingual in-depth article on the five EAWS avalanche problems for ski tourers (`Skitouren` / `ski de randonnée` primary terms), with `callout--answer` via `direct_answer`, cited EAWS/SLF sources, `expert_review_status: pending_external_review`, and reused verified open-license hero `south-tyrol-avalanche`. Extended `_layouts/article.html` so pending-external-review safety articles render the same badge and sidebar note already used on glossary entries. Blog hero-coverage count updated 23 → 26.
- **Reason for change:** Peak-season safety-cluster publishing cadence; Part A already required visible pending-review flagging on safety content lacking a credentialed reviewer.
- **Related implementation paths / commits:** `_posts/{en,de,fr}/2026-12-06-*-eaws-*`, `_layouts/article.html`

## 2026-12-05 — IndexNow write-key tolerates read-only Jekyll `_site/`

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystem 23)
- **Summary:** `scripts/indexnow_key.py` `ensure_key_file_in_site` no longer fails when `actions/jekyll-build-pages` leaves a committed `<key>.txt` already present and root-owned/read-only in `_site/` (PermissionError on overwrite). Correct existing content is accepted as success.
- **Reason for change:** Post-merge `jekyll.yml` deploy on `main` failed at Generate IndexNow key file; hotfix so Pages can publish the public key + WebSub hub feeds.
- **Related implementation paths / commits:** `scripts/indexnow_key.py`, `scripts/submit-indexnow.py`, `scripts/test_search_pings.py`

## 2026-12-05 — Committed public IndexNow key (no secret required)

- **Change type:** Both (Strategic requirement clarification and Implementation status update)
- **Sections affected:** Part A Section 23.1, Part A Section 27.1, Part B Section 28.1 (Subsystems 1 and 23)
- **Summary:**
  - Clarified that IndexNow keys are public by design and must be committed as a site-root `<key>.txt` (optional `INDEXNOW_KEY` env/secret is override-only).
  - Added skimo.info key file `18c2ecb3af70154ef88ef681434e729d.txt` (distinct from kavehrs.com), shared resolver `scripts/indexnow_key.py`, and wired `submit-indexnow.py` / `search_pings.py` to it.
  - Part B: removed IndexNow “Blocked by external dependency”; status is Implemented but not fully verified pending next Pages deploy + live ping observation.
- **Reason for change:** Owner directive to make IndexNow fully working without waiting on a GitHub secret.
- **Related implementation paths / commits:** `18c2ecb3af70154ef88ef681434e729d.txt`, `scripts/indexnow_key.py`, `scripts/submit-indexnow.py`, `scripts/search_pings.py`, `scripts/test_search_pings.py`, `_data/site/config.yml`, `.github/workflows/search-pings.yml`, `docs/SEARCH-PINGS.md`, `docs/DEPLOYMENT.md`, `SKIMO_MASTER_PROMPT.txt`

## 2026-12-05 — Scheduled search-engine pings (WebSub + IndexNow)

- **Change type:** Both (Strategic requirement update and Implementation status update)
- **Sections affected:** Part A Section 23.1 (Technical SEO Standards), Part A Section 27.1 (Build and Deployment Process), Part B Section 28.1 (Subsystems 1 and 23)
- **Summary:**
  - Added owner-approved (2026-12-05) Part A requirements for hourly `:00` language Atom feed pings (Google via WebSub / PubSubHubbub; Bing via IndexNow) and `:30` deterministic single-article IndexNow pings, documenting that Google has no general URL-ping API and that retired Google/Bing sitemap ping endpoints must not be used.
  - Implemented `.github/workflows/search-pings.yml` (separate concurrency group), `scripts/search_pings.py`, unit tests, Atom `<link rel="hub">` declaration, and docs (`docs/SEARCH-PINGS.md`, `docs/DEPLOYMENT.md`, README).
- **Reason for change:** Owner request to schedule search-engine discovery pings without breaking existing CI/deploy concurrency.
- **Related implementation paths / commits:** `.github/workflows/search-pings.yml`, `scripts/search_pings.py`, `scripts/test_search_pings.py`, `_includes/atom-feed.xml`, `docs/SEARCH-PINGS.md`, `docs/DEPLOYMENT.md`, `README.md`, `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`

## 2026-12-05 — Merge main into Local-First Validation PR (#13); Integrate SEO Quality Gates

- **Change type:** Both (Strategic requirement clarification and Implementation status update)
- **Sections affected:** Part A Section 27.1 (Build and Deployment Process), Part B Section 28.1 (Subsystem 1)
- **Summary:**
  - Merged latest `origin/main` (quality-gates CI, commit-SHA cache-busting, `validate-site-seo.py`, IndexNow/analytics, Schema `@graph`, standing editorial rules, Caucasus–Asia map expansion, and related SEO/GEO work) into `cursor/local-first-validation-66cf`.
  - Kept both sides: local-first `scripts/validate_project.py` / `git_safety_check.py` / `docs/LOCAL-DEVELOPMENT.md` plus main's Pages IndexNow path, asset-version cache-busting, and `.github/workflows/quality-gates.yml`.
  - Wired `validate_project.py` to write commit-SHA `asset_version.yml` before local production builds and to invoke `scripts/validate-site-seo.py` as the SEO/JSON-LD/hreflang gate instead of duplicating those checks.
- **Reason for change:** Clear post-merge conflicts on PR #13 after sibling PRs landed on `main`, while preserving local-first and remote quality-gate intents.
- **Related implementation paths / commits:** `scripts/validate_project.py`, `scripts/validate-site-seo.py`, `.github/workflows/{jekyll,quality-gates}.yml`, `docs/DEPLOYMENT.md`, `docs/LOCAL-DEVELOPMENT.md`, `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`

## 2026-12-04 — Commit Local-First Validation Deliverables

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystem 1)
- **Summary:** Updated Subsystem 1 notes after landing the coherent local-first commit: `scripts/validate_project.py`, `scripts/git_safety_check.py`, `scripts/test_validate_project.py`, and `docs/LOCAL-DEVELOPMENT.md` are now present in repository history. Status remains "Implemented but not fully verified" pending clean-clone and remote GitHub Actions confirmation.
- **Reason for change:** Commit packaging completed; prior untracked/uncommitted notes would otherwise be inaccurate.
- **Related implementation paths / commits:** `scripts/validate_project.py`, `scripts/git_safety_check.py`, `scripts/test_validate_project.py`, `docs/LOCAL-DEVELOPMENT.md`, `SKIMO_MASTER_PROMPT.txt`

## 2026-12-04 — Correct Local-First Status; Validator Gate Hardening

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystem 1)
- **Summary:** Downgraded Core Jekyll / local-first validation status from "Implemented and verified" to "Implemented but not fully verified" because `scripts/validate_project.py`, `scripts/git_safety_check.py`, and `docs/LOCAL-DEVELOPMENT.md` remain untracked/uncommitted and have not been verified on a clean clone or via remote CI. Recorded corrective hardening (`--skip-build`/`--allow-skip-build` exit semantics, Gemfile.lock content-hash integrity, PR-scoped Actions permissions) as local work still pending a single coherent commit.
- **Reason for change:** Independent code review found premature verification claims and high-priority gate defects.
- **Related implementation paths / commits:** `SKIMO_MASTER_PROMPT.txt`, `scripts/validate_project.py`, `scripts/git_safety_check.py`, `.github/workflows/jekyll.yml`, `docs/LOCAL-DEVELOPMENT.md`, `docs/DEPLOYMENT.md`

## 2026-12-04 — Local-First Validation & GitHub Free Compatibility

- **Change type:** Both (Strategic requirement update and Implementation status update)
- **Sections affected:** Part A Sections 25–27 (Technical Architecture; Deployment & QA), Part B Section 28.1 (Subsystem 1)
- **Summary:**
  - Established local-first validation as the primary quality-control mechanism via portable `scripts/validate_project.py` (standard + `--full`), reusing `scripts/validate-editorial.py`, with optional `scripts/git_safety_check.py`.
  - Clarified that GitHub Actions remains optional remote verification and GitHub Pages deployment; routine editing must not depend on Actions.
  - Documented GitHub Free / public-repo Actions and Pages compatibility (no paid runners; local validation works without Actions).
  - Updated deployment docs and added `docs/LOCAL-DEVELOPMENT.md`; optimized `.github/workflows/jekyll.yml` least-privilege permissions and PR concurrency without removing deployment or the hourly federation schedule.
- **Reason for change:** Improve reliable, cost-conscious development on the owner’s free GitHub account while preserving GitHub Pages deployment.
- **Related implementation paths / commits:** `scripts/validate_project.py`, `scripts/git_safety_check.py`, `.github/workflows/jekyll.yml`, `docs/DEPLOYMENT.md`, `docs/LOCAL-DEVELOPMENT.md`, `docs/EDITORIAL-WORKFLOW.md`, `README.md`, `.github/PULL_REQUEST_TEMPLATE.md`, `.cursor/hooks/check-master-prompt-sync.py`, `SKIMO_MASTER_PROMPT.txt`

## 2026-12-05 — Re-merge main (#11/#14/#15/#16/#20) into Caucasus–Asia Map PR

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystems 1, 10, 19, 21) and Section 28.2 (Discrepancy 5)
- **Summary:**
  - Merged latest `origin/main` (DE/FR Skitouren terminology #16, commit-SHA cache-busting / lazy Leaflet / quality gates #14, open AI crawler policy #11, Schema/@graph + Impressum #15, open-license photography expansion #20) into the Caucasus/West/Central/South Asia map expansion branch.
  - Kept both sides' intents: 54 map markers/language with country/difficulty filter hardening + geographic map ledes; Skitouren / ski de randonnée DE/FR map titles; lazy minimaps + CI quality gates; resolved Discrepancy 5 wording; honest hero coverage note (51/123 destinations, 21/39 routes with verified heroes; new profiles use topo-card fallback).
  - Fixed non-HTTPS reference URLs on Aragats and Pamir destination pages so html-proofer passes.
  - Re-verified: editorial 389 items / 0 errors; production build 500 HTML / 10 XML / 8 JSON; `validate-site-seo.py` 0 errors (162 lazy-minimap pages); html-proofer internal links 0 errors; search 389 (130/130/129); map markers 54/lang.
- **Reason for change:** Clear post-merge conflicts on PR #22 after the owner-approved merge queue landed sibling PRs on `main`.
- **Related implementation paths / commits:** `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`, `_data/translations/{de,fr}.yml`, `{de,fr}/map.md`, `_destinations/{en,de,fr}/{aragats-armenia,pamir-tajikistan}.md`, `assets/js/{map,map-lazy}.js`, `.github/workflows/quality-gates.yml`

## 2026-12-05 — Merge main (#18/#19/#21) into Caucasus–Asia Map PR and Resync Combined Counts

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystems 1, 6, 7, 9, 10, 11, 12, 20, 21) and Section 28.2 (Discrepancy 5)
- **Summary:**
  - Merged latest `origin/main` (PRs #18 contact federation-card removal, #19 beginner/equipment SEO/GEO clusters, #21 standing editorial/publishing standards) into the Caucasus/West/Central/South Asia map expansion branch.
  - Kept both sides' destination/route/map expansion notes and both changelog intents; marked Discrepancy 5 resolved after PR #18 removed the Contact-page Federation News Feed card.
  - Synced combined verified counts after re-validation: 14 guides/language (was 8), expanded equipment profile bodies (still 7 profiles/language), 389 content items, 498 HTML / 10 XML / 8 JSON, search index 389 entries (130 EN, 130 DE, 129 FR), and unchanged map coverage of 54 markers/language (41 destinations + 13 routes).
- **Reason for change:** Resolve merge conflicts with newly merged `main` work while preserving map expansion and editorial-standards intents, then re-verify production build counts.
- **Related implementation paths / commits:** `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`, `_guides/{en,de,fr}/`, `_equipment/{en,de,fr}/`, `_includes/views/contact-form.html`, `.cursor/rules/skimo-editorial-and-publishing-standards.mdc`

## 2026-12-04 — Caucasus, West, Central & South Asia Map & Destination/Route Expansion + Filter Fixes

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystems 1, 6, 7, 9, 10, 20)
- **Summary:**
  - Expanded verified destination profiles from 17 to 41 per language (123 files across EN/DE/FR) and verified route profiles from 7 to 13 per language (39 files), growing interactive map coverage in `/{en,de,fr}/map-data.json` from 24 to 54 coordinate-verified markers per language (`caucasus-west-asia`: 6→20 destinations, 1→5 routes across 8 countries; `central-south-asia`: 1→11 destinations, 0→2 routes across 8 countries).
  - Promoted 4 verified candidates from `_data/discovery/backlog.yml` (`cand-sabalan-iran`, `cand-aragats-armenia`, `cand-tavan-bogd-altai`, `cand-gulmarg-pir-panjal`); 6 candidates remain in backlog.
  - Fixed country substring-matching (`Iran` matching `Iraq`) in `assets/js/map.js`, difficulty substring-matching (`intermediate` matching `intermediate-advanced`) in `assets/js/main.js`, broken Damavand DE/FR `known_routes` links, missing draft guards in `_includes/views/global-map.html`, canonical `known_routes` validation in `scripts/validate-editorial.py`, and outdated map ledes/subtitles across EN/DE/FR.
  - Initially verified at 371 content items / 480 HTML on prior `main`; after merging PRs #18/#19/#21, re-verified at 389 content items / 498 HTML (see 2026-12-05 entry).
- **Reason for change:** Completed regional audit, bug fixes, and verified destination/route expansion across Caucasus, West Asia, Central Asia (including Mongolian Altai), and South Asia.
- **Related implementation paths / commits:** `_destinations/{en,de,fr}/`, `_routes/{en,de,fr}/`, `_data/discovery/backlog.yml`, `assets/js/map.js`, `assets/js/main.js`, `_includes/views/global-map.html`, `scripts/validate-editorial.py`, `{en,de,fr}/map.md`, `_data/translations/{en,de,fr}.yml`, `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`

## 2026-12-05 — Re-merge main (#11/#14/#15/#16) into Image-Coverage Branch

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystem 19), plus absorbed #11/#14/#15/#16 implementation notes
- **Summary:** Merged latest `origin/main` into `cursor/image-coverage-and-rights-d3b6` after PRs #16, #14, #11, and #15 landed. Kept DE/FR Skitouren / ski de randonnée hub descriptions from terminology work while retaining verified `hero_image_id` assignments; adopted the unified Schema.org `@graph` from #15 (superseding earlier per-layout image JSON-LD patches).
- **Reason for change:** Clear post-merge conflicts on PR #20 so the image-coverage branch can merge cleanly.
- **Related implementation paths / commits:** `_includes/structured-data.html`, `de/*.md`, `fr/*.md`, `docs/MASTER_PROMPT_CHANGELOG.md`

## 2026-12-05 — Rebase onto main; Assign Heroes to Merged Beginner/Equipment Guides

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystem 19)
- **Summary:** Merged latest `origin/main` (PRs #18, #19, #21) into `cursor/image-coverage-and-rights-d3b6`, resolved conflicts in `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`, and `docs/CONTENT-AUTHORING.md` keeping both sides' intent (standing editorial/publishing standards + detailed open-license / owner-supplied image workflows). Assigned verified `hero_image_id` values to 15 of 18 newly merged beginner/equipment-cluster guides; left the 3 resort-uphill guides without images pending an owner-supplied piste-skinning photograph.
- **Reason for change:** Resolve post-merge conflicts on PR #20 and complete the planned PR #19 image follow-up.
- **Related implementation paths / commits:** `_guides/{en,de,fr}/` beginner & equipment cluster pages, `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`, `docs/CONTENT-AUTHORING.md`

## 2026-12-04 — Standing Image-Rights Policy & Site-Wide Verified Open-License Photography Expansion

- **Change type:** Both (Strategic requirement update and Implementation status update)
- **Sections affected:** Part A Section 18.1 (Editorial Media & Standing Image-Rights Standard), Part B Section 28.1 (Subsystem 19)
- **Summary:**
  - Formalized the standing image-rights and quality standard in Part A Section 18.1: every published image must be either an owner-supplied copyrighted photograph (`rights_type: owner_supplied`) or a verified openly licensed photograph (`rights_type: open_license` under CC0, Public domain, CC BY, or CC BY-SA) with license URL, source URL, and visible attribution, >= ~1600 px on the long edge for heroes, and no unclear-rights, watermarked, stock-preview, or AI-generated images of real places.
  - Curated and visually verified 40 additional openly licensed Wikimedia Commons photographs (expanding `_data/images.yml` from 23 to 63 verified entries, all responsive 1800px + 960px WebP pairs) with zero owner-supplied entries assumed.
  - Added reusable `_includes/hero-figure.html` across all content layouts (`guide`, `equipment`, `route`, `research`, `event`, `glossary`, `page`, `article`, `destination`), lazy `.card__media` rendering across directory views, `owner_supplied`-ready credit rendering in `_includes/views/photo-credits-list.html`, structured-data `"image"` emission on route/event/page JSON-LD, and automated `_data/images.yml` rights and disk-file validation in `scripts/validate-editorial.py`.
  - Achieved verified hero image coverage across all `_destinations` (51/51), `_routes` (21/21), `_posts` (23/23), `_equipment` (21/21), `_research` (9/9), `_events` (9/9), `_trip_reports` (3/3), and 42 editorial hubs; `_guides` at 39/42 after assigning verified heroes to 15 of 18 newly merged beginner/equipment-cluster guides (3 resort-uphill guides intentionally left without images); plus 54/120 `_glossary` pages (22 glossary concepts / 66 pages intentionally left without images pending owner-supplied photography). Documented both open-license and owner-supplied onboarding workflows in `docs/CONTENT-AUTHORING.md`.
- **Reason for change:** Approved standing image-rights policy and comprehensive image coverage remediation across all three language editions.
- **Related implementation paths / commits:** `_data/images.yml`, `assets/images/{destinations,routes,events,editorial,safety,research,equipment}/`, `_includes/hero-figure.html`, `_includes/views/{photo-credits-list,routes-directory,equipment-directory,guides-by-section,research-directory,events-directory,trip-reports-directory}.html`, `_includes/structured-data.html`, `_layouts/{article,destination,guide,equipment,route,research,event,glossary,page}.html`, `_sass/_components.scss`, `scripts/validate-editorial.py`, `docs/CONTENT-AUTHORING.md`, `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`

## 2026-12-05 — Re-merge main (#11/#14/#16) into Schema/Impressum Branch

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystems 22 and 23), Part B Section 28.2 (Discrepancies 5–7)
- **Summary:** Re-merged latest `origin/main` (open AI crawler policy #11, CI quality gates / lazy maps / commit-SHA cache-busting #14, DE/FR Skitouren terminology #16, plus prior measurement #12) into `cursor/schema-entity-impressum-3de3`. Kept the unified Schema.org `@graph` and verified operator/founder disclosure; absorbed main's robots/llms/CI/terminology status and marked Discrepancies 5–7 resolved.
- **Reason for change:** Owner-approved merge queue for PR #15 required resolving fresh conflicts after sibling PRs landed on `main`.
- **Related implementation paths / commits:** `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`, `_includes/structured-data.html`, `_data/site/config.yml`

## 2026-12-05 — Merge main into Schema/Impressum Branch (Keep Unified @graph + Main Content)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystems 22 and 23), Part B Section 28.2 (Discrepancies 5 and 7)
- **Summary:** Merged latest `origin/main` (glossary expansion, beginner/equipment clusters, standing editorial rules, Contact federation-card removal) into `cursor/schema-entity-impressum-3de3`. Kept the unified Schema.org `@graph` (discarding main's legacy multi-script JSON-LD), folded main's `DefinedTerm` improvements (`termCode`, `alternate_names`, structured `inDefinedTermSet`) into that graph, and updated Part B to reflect verified operator disclosure plus remaining open `robots.txt` AI-crawler policy discrepancy.
- **Reason for change:** Owner-approved merge of PR #15 required resolving conflicts with `main` while preserving both the schema/impressum work and newly merged destinations/guides/glossary coverage.
- **Related implementation paths / commits:** `_includes/structured-data.html`, `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`

## 2026-12-05 — Open Search & AI Crawler Policy (`robots.txt` & `llms.txt` Alignment)

- **Change type:** Both (Strategic requirement update and Implementation status update)
- **Sections affected:** Part A Section 23 (23.1 Technical SEO Standards, 23.3 GEO / AEO and AI Discoverability), Part B Section 28.1 (Subsystem 23), Part B Section 28.2 (Discrepancies 5–6)
- **Summary:**
  - Kept Part A Section 23.1 / 23.3 aligned with the standing SEO/GEO rule from PR #21 that AI crawlers stay allowed, while codifying the owner-approved open-access crawler policy for search engines, AI search/citation bots, user-triggered AI agents, and foundation-model/dataset crawlers.
  - Updated origin `robots.txt` to explicitly `Allow: /` across search and AI crawlers/agents (`Googlebot`, `Bingbot`, `Applebot`, `DuckDuckBot`, `OAI-SearchBot`, `ChatGPT-User`, `Claude-SearchBot`, `Claude-User`, `PerplexityBot`, `Perplexity-User`, `DuckAssistBot`, `MistralAI-User`, `Meta-ExternalFetcher`, `YouBot`, `Google-Extended`, `GPTBot`, `ClaudeBot`, `anthropic-ai`, `Applebot-Extended`, `CCBot`, `Amazonbot`, `Meta-ExternalAgent`, `cohere-ai`, `Bytespider`, `AI2Bot`) alongside `User-agent: *` and `Sitemap: https://skimo.info/sitemap.xml`.
  - Aligned `llms.txt` with a dedicated Crawler & AI Access Policy section and `robots.txt` reference, documented Cloudflare dashboard verification requirements (Managed `robots.txt`, Block AI bots / AI Crawl Control) in `docs/DEPLOYMENT.md`, and marked Discrepancies 5–6 resolved in Part B Section 28.2 after verifying Contact pages no longer embed the federation feed and origin `robots.txt` no longer disallows AI crawlers.
- **Reason for change:** Owner decision (Kaveh Rezaei) on the SEO/GEO AI crawler policy to apply all proposals and open access for all search and AI bots; merge latest `origin/main` (including PRs #12, #14, #16, and #21) into PR #11 and resolve conflicts without weakening either side's intent.
- **Related implementation paths / commits:** `robots.txt`, `llms.txt`, `docs/DEPLOYMENT.md`, `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`

## 2026-12-04 — Commit-SHA Asset Cache-Busting, Lazy-Loaded Leaflet, CI Quality Gates & Truthful Page Freshness

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystems 1, 4, 10, 23, 24)
- **Summary:**
  - Removed the global `last_modified_at: 2026-12-04` default for `type: pages` in `_config.yml` so pages only emit `<lastmod>` / modified timestamps when explicitly declared, and replaced per-build Unix timestamp `?v={{ site.time | date: '%s' }}` cache-busting in `_layouts/default.html` with a 12-character commit-SHA asset version (`_data/generated/asset_version.yml` populated from `GITHUB_SHA` in CI, falling back to `site.github.build_revision`) so hourly scheduled builds preserve CSS/JS caches.
  - Implemented `IntersectionObserver`-based lazy loading of Leaflet (`assets/js/map-lazy.js`, `window.SkimoMap.initMinimap` in `assets/js/map.js`, `needs_map_js: lazy` for all 72 destination/route pages, fixed-height localized `.minimap-placeholder` to avoid CLS) while keeping full interactive map hubs (`/{en,de,fr}/map/`) eagerly loaded.
  - Added a separate CI quality-gates workflow (`.github/workflows/quality-gates.yml`) running `scripts/validate-editorial.py`, `scripts/validate-site-seo.py` (784 JSON-LD blocks after glossary expansion merge, strict HTML + XML sitemap `hreflang` reciprocity, canonicals, non-timestamp `?v=`, lazy-map markup), `html-proofer` (blocking for internal links/anchors, non-blocking for external links), and Lighthouse CI (`lighthouserc.json` performance/a11y/SEO/CLS/asset-size budgets).
  - Repaired 5 mismatched blog post `category` slugs and scoped `_layouts/article.html` tag links to `posts` so `html-proofer` passes across 1,239 internal links/anchors with 0 errors (verified after merging latest `main`).
  - Documented recommended Cloudflare Cache Rules for versioned assets, fonts/images, and HTML/XML/JSON plus the CI quality-gates workflow in `docs/DEPLOYMENT.md`.
- **Reason for change:** Implement `freshness-signals`, `ci-quality-gates`, and `cwv-map-lazy` from the SEO/GEO roadmap while keeping hourly scheduled deployments reliable and cache-friendly.
- **Related implementation paths / commits:** `_config.yml`, `.gitignore`, `_layouts/{default,destination,route,article}.html`, `assets/js/{map-lazy,map}.js`, `_sass/_components.scss`, `_data/translations/{en,de,fr}.yml`, `_posts/{en,de,fr}/`, `.github/workflows/{jekyll,quality-gates}.yml`, `scripts/validate-site-seo.py`, `lighthouserc.json`, `docs/DEPLOYMENT.md`, `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`

## 2026-12-04 — Owner-Approved DE/FR Localized Terminology Policy & SEO Alignment

- **Change type:** Both (Strategic requirement update and Implementation status update)
- **Sections affected:** Part A Section 6.4 (Localized Terminology and Discipline Accuracy Policy), Part B Section 28.1 (Subsystems 3 and 23)
- **Summary:**
  - Codified the owner-approved DE/FR localized terminology policy in Part A Section 6.4: use `Skitour` / `Skitouren` / `Skitourengehen` (DE) and `ski de randonnée` / `ski de rando` (FR, plus `raid à ski` and `DVA/ARVA` where natural) as primary phrases in titles and meta descriptions of broad hubs and touring/beginner/safety/equipment/destination/ski-route pages, while retaining `Skibergsteigen` (DE) and `ski-alpinisme` (FR) as secondary mentions — and keeping them primary on competition, glacier/rope/mixed, Wider Alpine World, and explicit "What is SkiMo?" / discipline-distinction pages.
  - Applied localized titles (`title` / `seo_title`) and `<= 160`-char meta descriptions across DE/FR hub pages, `_data/translations/{de,fr}.yml`, `_data/navigation/{de,fr}.yml`, key DE/FR blog posts, equipment guides, technique/training/travel/ethics guides, all 17 DE and 17 FR destination profiles, and all 6 DE and 6 FR ski route profiles (leaving alpine mixed routes, competition content, EN pages, URLs/permalinks, canonicals, and hreflang links intact).
- **Reason for change:** Owner-approved terminology decision based on DE/FR/EN search-demand keyword research to align search-facing terminology with real DACH and Francophone queries while preserving accurate discipline boundaries.
- **Related implementation paths / commits:** `de/{index,discover,learn,safety,equipment,destinations,routes,glossary,map,training,travel,research,jenseits-der-bekannten-gipfel,about,contact,search}.md`, `de/blog/index.md`, `fr/{index,discover,learn,safety,equipment,destinations,routes,glossary,map,training,travel,research,au-dela-des-sommets-celebres,about,contact,search}.md`, `fr/blog/index.md`, `_data/translations/{de,fr}.yml`, `_data/navigation/{de,fr}.yml`, `_posts/{de,fr}/*`, `_equipment/{de,fr}/*`, `_guides/{de,fr}/*`, `_destinations/{de,fr}/*`, `_routes/{de,fr}/*`, `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`

## 2026-12-04 — Measurement Setup: IndexNow Workflow, Cookieless Analytics, Sitemap Index `<lastmod>`, Verification Guard & Privacy Disclosures

- **Change type:** Both (Strategic requirement clarification and Implementation status update)
- **Sections affected:** Part A Section 24.3 (Privacy), Part B Section 28.1 (Subsystems 23 and 24)
- **Summary:**
  - Clarified Part A Section 24.3 so strictly cookieless, non-profiling aggregate web analytics (Cloudflare Web Analytics, Plausible, Umami) may operate without a consent banner when transparently disclosed in the privacy policy, while preserving explicit consent requirements for newsletter double opt-in and any cookie-based or personal-data analytics, and pairing measurement with Google Search Console, Bing Webmaster Tools, and IndexNow.
  - Added `_includes/analytics.html` (included via `_layouts/default.html`) supporting production-only, cookieless `cloudflare`, `plausible`, and `umami` integrations when configured in `_data/site/config.yml`, emitting zero script tags by default so live Cloudflare Proxy auto-injected `beacon.min.js` is not double-counted.
  - Hardened `_includes/seo.html` search-engine verification meta tags (`google-site-verification`, `msvalidate.01`) with whitespace stripping and strict empty checks.
  - Updated `sitemap.xml` to compute true per-child-sitemap max `<lastmod>` dates and added `status != "draft"` guards across all 6 child sitemaps (`sitemap-*.xml`).
  - Implemented IndexNow support via `scripts/submit-indexnow.py` and `.github/workflows/jekyll.yml`: writes `_site/<INDEXNOW_KEY>.txt` at build time from the `INDEXNOW_KEY` GitHub Actions secret (never committed or logged) and submits changed/removed indexable URLs after `push` deploys (skipping hourly scheduled rebuilds, with optional manual `workflow_dispatch` full-sitemap submission).
  - Updated `{en,de,fr}/privacy.md` to transparently disclose Cloudflare CDN/proxy hosting and active cookieless Cloudflare Web Analytics, and updated `docs/DEPLOYMENT.md` Section 3.
- **Reason for change:** Implement repository-side SEO/GEO measurement infrastructure (GSC/Bing verification readiness, IndexNow automation, sitemap index accuracy, cookieless analytics, and GDPR privacy disclosures).
- **Related implementation paths / commits:** `_data/site/config.yml`, `_includes/seo.html`, `_includes/analytics.html`, `_layouts/default.html`, `sitemap.xml`, `sitemap-{pages,articles,guides,destinations,routes,reference}.xml`, `scripts/submit-indexnow.py`, `.github/workflows/jekyll.yml`, `{en,de,fr}/privacy.md`, `docs/DEPLOYMENT.md`, `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`


## 2026-12-04 — Codify Standing Editorial, Publishing, Media, Map, and SEO/GEO Decisions

- **Change type:** Both (Strategic requirement update and Implementation status update)
- **Sections affected:** Part A Sections 6 (6.4–6.5), 7, 9, 12, 18 (18.1), 19 (19.2), 21, 22, 23 (23.1, 23.3), 24 (24.3), 26, 27; Part B Sections 28.1 (Subsystems 3, 6, 10, 13, 19, 21, 22, 23, 25) and 28.2 (Discrepancies 5–7)
- **Summary:**
  - Codified all standing owner decisions stated on 2026-12-04 into Part A:
    - DE/FR primary terminology (`Skitour`/`Skitouren` and `ski de randonnée` primary in titles/descriptions; `Skibergsteigen` and `ski-alpinisme` secondary for mountaineering-discipline pages).
    - Companion Persian (`fa`) translation on `https://www.kavehrs.com/notes/` for every published `skimo.info` article (with self-referencing canonical, reciprocal `hreflang` `fa` <-> `en`/`de`/`fr`, visible translation statement, and source attribution) gated by a mandatory six-pass review by six different agents (natural fluency, terminology consistency, source accuracy, Iranian reader comprehension, orthography/typography/RTL, and tone/final proofread).
    - Strict image rights and quality standard: owner's own photographs (copyright documented) or verifiable open licenses only (CC0, Public Domain, CC BY, CC BY-SA) with verified license, author, and attribution, in high quality; zero images of unclear rights.
    - Explicit operator identity (`Kaveh Rezaei Shiraz`, `https://www.kavehrs.com`), strict ban on inventing legal data, credentials, or expert reviewers, and mandatory `pending external review` flag (`expert_review_status: pending_external_review`) on safety content without a credentialed human reviewer.
    - Exclusion of the International Alpine Federations news feed from Contact pages (`/{en,de,fr}/contact/`); feed belongs exclusively on `/feed/`.
    - Interactive global map coverage explicitly spanning Caucasus, West Asia, Central Asia, and South Asia (alongside all other global macro-regions) using only real places, reputable sources, and verified coordinates.
    - Standing SEO/GEO operating rules: AI crawlers stay allowed, measurement uses cookieless GDPR-compliant analytics plus Google Search Console, Bing Webmaster Tools, and IndexNow, and CI quality gates must pass before merge/release.
  - Added always-applied Cursor project rule `.cursor/rules/skimo-editorial-and-publishing-standards.mdc` and expanded `docs/CONTENT-AUTHORING.md` with all standing publishing standards.
  - Synchronized Part B Section 28.1 and surfaced open `main`-branch discrepancies (Discrepancies 5–7 in Section 28.2: Contact page federation card, `robots.txt` AI crawler disallows, and pending DE/FR terminology + operator disclosure alignment on `main`) without marking unmerged work as implemented.
- **Reason for change:** Permanently record owner-approved standing publishing, governance, media, map, and SEO/GEO decisions across repository rules, authoritative master specification, and authoring documentation.
- **Related implementation paths / commits:** `.cursor/rules/skimo-editorial-and-publishing-standards.mdc`, `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`, `docs/CONTENT-AUTHORING.md`


## 2026-12-04 — Trilingual Glossary Expansion (12 → 40 Terms/Language) & Build-Time Autolinker

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystems 18, 20, 23)
- **Summary:** Expanded `_glossary/{en,de,fr}/` from 12 to 40 terms per language (+84 files covering EAWS avalanche problems, avalanche/glacier rescue, equipment/bindings/skins, SAC/Toponeige scales, and multi-day/winter-room concepts), upgraded `DefinedTerm` JSON-LD with `alternateName`, `termCode`, and structured `inDefinedTermSet` plus `DefinedTermSet` on glossary hub pages, added pure-Liquid build-time glossary autolinking (`_includes/glossary-autolink.html`) across content layouts, extended glossary layout/translations with `expert_review_status: pending_external_review` badges/callouts for 19 safety and rating-scale terms, and updated verified search index counts (281 entries: 94 EN, 94 DE, 93 FR).
- **Reason for change:** Completed planned `glossary-expansion` milestone under the SKIMO SEO/GEO roadmap while flagging avalanche, glacier-rescue, and difficulty-scale entries for independent external specialist review.
- **Related implementation paths / commits:** `_glossary/{en,de,fr}/`, `_includes/glossary-autolink.html`, `_includes/structured-data.html`, `_includes/views/glossary-directory.html`, `_layouts/{glossary,article,guide,equipment,research,destination,route}.html`, `_data/translations/{en,de,fr}.yml`, `_sass/_pages.scss`, `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`

## 2026-12-04 — Verified Operator Identity, Founder Person Schema & Social Links from kavehrs.com

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystems 22 and 23)
- **Summary:**
  - Populated `_data/site/config.yml` strictly with facts published on `https://www.kavehrs.com/` and `https://www.kavehrs.com/contact/`: `operator.legal_name` and `operator.responsible_person` (`Kaveh Rezaei Shiraz`), `operator.founder_id` (`kaveh-rezaei-shiraz`), `operator.website` (`https://www.kavehrs.com/`), `operator.email` (`me@kavehrs.com`), `operator.city` (`Tehran`), `operator.country` (`Iran`), and verified `social.*` / `social.same_as` URLs (GitHub, Instagram, LinkedIn, `kavehrs.com`, ORCID, X/Twitter, Facebook).
  - Left unpublished legal/contact fields (`street_address`, `postal_code`, `phone`, `legal_form`, `registration_number`, `vat_id`) and missing social accounts (`youtube`, `mastodon`) empty.
  - Added verified founder `type: person` entry `kaveh-rezaei-shiraz` in `_data/authors/authors.yml` (with `alternate_name`, `url`, `same_as`, and factual bio only — zero fabricated alpine/safety credentials and not assigned as a safety reviewer), linked it as `Organization.founder` and `WebSite.copyrightHolder` in `_includes/structured-data.html`, and updated `_includes/views/legal-notice.html` to reflect partial-address disclosure cleanly.
- **Reason for change:** Owner confirmed operator identity (`Kaveh Rezaei Shiraz` / `https://www.kavehrs.com`) and authorized extracting only publicly published facts from `kavehrs.com`.
- **Related implementation paths / commits:** `_data/site/config.yml`, `_data/authors/authors.yml`, `_includes/schema/contributor.json`, `_includes/structured-data.html`, `_includes/author-card.html`, `_includes/views/legal-notice.html`, `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`

## 2026-12-04 — Global Schema.org @graph, Verified Entity Linking & DE/FR Legal Notice Pages

- **Change type:** Both (Strategic requirement update and Implementation status update)
- **Sections affected:** Part A Section 22 (Editorial Trust and Governance), Part A Section 23.2 (Schema.org JSON-LD), Part B Section 28.1 (Subsystems 22 and 23)
- **Summary:**
  - Upgraded `_includes/structured-data.html` (with modular `_includes/schema/{contributor,citations,about}.json`) to emit a unified `@graph` with stable `@id` references across content pages: `Organization` (conditional `sameAs`/`legalName`/`address` rendered only when configured, plus live-verified Wikidata `knowsAbout`), `WebSite`, `ImageObject` (open-license photographer credit, license, and source URLs from `_data/images.yml`), `BreadcrumbList`, and `WebPage`/`CollectionPage`/`AboutPage`/`ContactPage`/`SearchResultsPage` with `reviewedBy`/`lastReviewed` from front matter and `workTranslation`/`translationOfWork` across EN/DE/FR.
  - Implemented `SportsEvent` strictly for confirmed dated events (`milano-cortina-2026` EN/DE/FR), `TechArticle` for research and equipment references, `ItemList` across directory pages, `DefinedTermSet` and `DefinedTerm` (with deduplicated cross-language `alternateName` and verified Wikidata `sameAs`), `Place` routes linked to parent `TouristDestination` `@id` with `PropertyValue` specs, `Dataset` on `{en,de,fr}/map/` referencing `/{lang}/map-data.json`, and `citation`/`about` linked to live-verified Wikidata entities in `_data/entities/wikidata.yml`.
  - Added `type: organization` / `type: person` support in `_data/authors/authors.yml` and `_includes/author-card.html` (emitting `Person` only for real verified individuals; zero fabricated persons).
  - Expanded `_data/site/config.yml` with empty `social.linkedin`, `social.same_as`, and `operator.*` disclosure fields, conditional footer profile links, and dedicated `/de/impressum/` and `/fr/mentions-legales/` pages driven by `_includes/views/legal-notice.html` with zero fabricated legal data.
- **Reason for change:** Complete the `schema-global-graph`, `schema-types`, and `entity-sameas` deliverables of the 12-month SEO/GEO plan while preserving strict editorial truthfulness.
- **Related implementation paths / commits:** `_includes/structured-data.html`, `_includes/schema/{contributor,citations,about}.json`, `_data/entities/wikidata.yml`, `_data/site/config.yml`, `_data/authors/authors.yml`, `_includes/author-card.html`, `_includes/footer.html`, `_includes/views/legal-notice.html`, `de/impressum.md`, `fr/mentions-legales.md`, `_data/navigation/{de,fr}.yml`, `{de,fr}/about.md`, `_data/translations/{en,de,fr}.yml`, `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`

## 2026-12-04 — Hourly Federation Feed / Scheduled Content Rebuild

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystem 21 / deployment schedule)
- **Summary:** Changed `.github/workflows/jekyll.yml` scheduled rebuild from daily `06:00 UTC` to hourly `0 * * * *` UTC so federation RSS/Atom headlines on `/feed/` and any `future: false` scheduled content refresh about once per hour.
- **Reason for change:** User request for hourly automatic feed updates.
- **Related implementation paths / commits:** `.github/workflows/jekyll.yml`, `docs/NEWSLETTER-INTEGRATION.md`, `docs/EDITORIAL-WORKFLOW.md`, `README.md`

## 2026-12-04 — Public `/feed/` Federation Hub; Newsletter Forms Drafted

- **Change type:** Both (Strategic requirement update and Implementation status update)
- **Sections affected:** Part A Section 21 (Newsletter), Part B Section 28.1 (Subsystem 21)
- **Summary:**
  - Published a dedicated Federation Feed Hub at `/feed/` aggregating public alpine federation headlines (ISMF, UIAA, UIAA Ice Climbing, FIS, World Climbing, IFMGA/UIAGM, UIMLA, ICAR/IKAR), with redirects from `/newsletter/` and the former `/en|/de|/fr/newsletter/` URLs.
  - Moved EN/DE/FR newsletter subscription forms into `_drafts/en/newsletter-subscription.md` (unpublished) and removed live signup CTAs from homepage/contact surfaces until a mailing provider is connected.
  - Introduced `_data/federation_feeds.yml`, `scripts/fetch-federation-feeds.py`, generated snapshot `_data/generated/federation_news.yml`, presentation partial `_includes/federation-news.html`, and a CI refresh step in `.github/workflows/jekyll.yml`.
  - Stores title/link/date only with an explicit independence disclaimer; portal-only cards cover federations without reliable public RSS; ISF/Skyrunning intentionally excluded.
- **Reason for change:** User request for a federation news feed hub, with newsletter subscription deferred to draft.
- **Related implementation paths / commits:** `feed.md`, `_drafts/en/newsletter-subscription.md`, `_data/federation_feeds.yml`, `_data/generated/federation_news.yml`, `scripts/fetch-federation-feeds.py`, `_includes/federation-news.html`, `_data/navigation/{en,de,fr}.yml`, `_layouts/{home,article}.html`, `_includes/views/contact-form.html`, `_data/translations/{en,de,fr}.yml`, `_sass/_components.scss`, `.github/workflows/jekyll.yml`, `docs/NEWSLETTER-INTEGRATION.md`, `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`

## 2026-12-04 — Origin robots training Disallows + paginated blog noindex

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystem 23)
- **Summary:** Origin `robots.txt` now explicitly Allows search/citation bots and Disallows foundation-model training crawlers (GPTBot, Google-Extended, ClaudeBot, CCBot, Bytespider, Meta-ExternalAgent, Applebot-Extended). Paginated journal pages (`blog_page > 1`) emit `noindex, follow` via `_includes/seo.html` and front matter on `{en,de,fr}/blog/page/2/`.
- **Reason for change:** Close remaining discoverability gaps after live re-audit of `skimo.info` (thin paginated indexability + training-crawler policy parity with kavehrs.com).
- **Related implementation paths / commits:** `robots.txt`, `_includes/seo.html`, `{en,de,fr}/blog/page/2/index.md`

## 2026-12-04 — Wordmark-Only SKIMO Branding, Root Landing & Full-Bleed Hero Redesign, Asset Cache-Busting & CSS Token Fixes

- **Change type:** Both (Strategic branding update and Implementation status update)
- **Sections affected:** Part A Section 26 (Branding), Part B Section 28.1 (Subsystems 2 and 4)
- **Summary:**
  - Removed all custom personal logo PNG assets (`logo-color*.png`, `logo-mono*.png`, `favicon*.png`) per user direction and switched header, footer, favicon (`assets/favicon.svg`), and Schema.org publisher logo (`assets/images/skimo-wordmark.svg`) to the pure typographic **SKIMO** wordmark.
  - Added build-timestamp cache-busting (`?v={{ site.time | date: '%s' }}`) to all CSS and JS tags in `_layouts/default.html` so Cloudflare's 4-hour edge cache and browsers never serve stale stylesheets or scripts mismatched with updated HTML.
  - Defined previously missing CSS custom properties (`--radius-lg`, `--ink-muted`, `--font-sans`) in `_sass/_tokens.scss`, and kept the SEO-safe lazy lightbox media container from the SEO hardening work.
  - Replaced hardcoded `damavand-mazandaran-winter` on root landing (`_layouts/landing.html`) with full-bleed `alpine-skimo-hero` photography, fixed eyebrow contrast, replaced raw `/en/`/`/de/`/`/fr/` CTA slugs with editorial CTAs, and enriched `index.md` with a 6-continent photographic destination showcase and interactive map banner.
  - Upgraded `/en/`, `/de/`, `/fr/` homepages (`_layouts/home.html`) to a full-bleed cinematic alpine hero, updated `_data/discovery/featured_rotation.yml` so all 6 homepage discovery cards display verified mountain photography across 6 regions, and removed redundant stacked callout banners on `/{en,de,fr}/destinations/`.
- **Reason for change:** Resolve live loading/caching/CSS bugs, remove legacy personal logo imagery in favor of pure `SKIMO` typography, and align root and language homepages with international editorial quality standards.
- **Related implementation paths / commits:** `_layouts/{default,landing,home}.html`, `_includes/{header,footer,lightbox}.html`, `_sass/{_tokens,_layout,_components,_pages}.scss`, `assets/js/main.js`, `assets/favicon.svg`, `assets/images/skimo-wordmark.svg`, `index.md`, `{en,de,fr}/destinations.md`, `_data/discovery/featured_rotation.yml`, `_config.yml`, `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`

## 2026-12-04 — Technical & On-Page SEO Hardening (Titles, Reciprocal Hreflang, Meta Descriptions, Sitemap Hygiene, Lightbox Image Dimensions)

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystems 23, 24)
- **Summary:**
  - Fixed duplicated `site_tagline` appending in `/de/` and `/fr/` `<title>` tags and deduplicated `/` vs `/en/` titles via `seo_title` support and smart brand/tagline detection in `_includes/seo.html` (plus non-generic `og:title`/`twitter:title` and `last_modified_at` support for `article:modified_time`).
  - Made `hreflang="x-default"` strictly reciprocal (`https://skimo.info/`) across `/`, `/en/`, `/de/`, and `/fr/` in both `_includes/seo.html` and `_includes/sitemap-url.xml`, and filtered `noindex`/`draft` items out of hreflang clusters.
  - Replaced mid-word `truncate: 160` in `_includes/seo.html` with whitespace-normalized word-boundary fallback plus `page.definition` fallback, and tightened meta descriptions across landing/home, static hub, collection, and glossary pages so 0 of 294 rendered pages exceed 160 chars or truncate with `...`.
  - Added default `last_modified_at: 2026-12-04` for `type: pages` in `_config.yml` (giving all 91 pages in `sitemap-pages.xml` truthful `<lastmod>` dates) and excluded paginated `/blog/page/2/` pages via `sitemap: false` and a `blog_page > 1` guard in `sitemap-pages.xml`.
  - Removed the empty static `<img alt="" data-lightbox-img>` from `_includes/lightbox.html` in favor of lazy image creation in `assets/js/main.js` with explicit `width`/`height` attributes passed from `_layouts/destination.html` and `_includes/views/photo-credits-list.html` (0 images missing `width`/`height` or `src` across all 294 pages).
- **Reason for change:** Complete remediation of technical and on-page SEO bugs identified during live-site SEO audit of `skimo.info`.
- **Related implementation paths / commits:** `_includes/seo.html`, `_includes/sitemap-url.xml`, `sitemap-pages.xml`, `_config.yml`, `_includes/lightbox.html`, `assets/js/main.js`, `_layouts/destination.html`, `_includes/views/photo-credits-list.html`, `_sass/_components.scss`, `index.md`, `{en,de,fr}/index.md`, `{en,de,fr}/blog/page/2/index.md`, and tightened page/collection/glossary `description` frontmatter.

## 2026-12-04 — Full Reconciliation of PR #2 Platform Expansion with PR #3 / PR #4 Conflict Resolution & Verified Global Photography

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystems 1, 4, 5, 6, 7, 8, 9, 10, 11, 12, 20, 21)
- **Summary:**
  - Reconciled and unified `cursor/skimo-multilingual-platform-3105` (PR #2) with `cursor/resolve-skimo-spec-conflicts-015f` (PR #4 stacked on PR #3), deduplicating all overlapping destinations into **17 unique, coordinate-verified global destinations per language (51 profiles across EN/DE/FR)** across 6 continents and 8 macro-regions (including newly added `east-asia` for Daisetsuzan & Central Hokkaido).
  - Combined PR #2's interactive Leaflet/OSM global map (`/{en,de,fr}/map/` & `map-data.json` with 24 verified markers per language), permanent Beyond the Famous Peaks discovery hubs, Wider Alpine World hubs, faceted search (197 indexed items), language-segmented newsletter architecture, community hubs, 7 routes, 8 guides, 7 equipment profiles, and `scripts/validate-editorial.py` CI validator with PR #4's 11 verified international WebP photographs (`alpine-skimo-hero` + 10 international destination photos), Hokkaido destination, trilingual Where Disciplines Meet pages, and PR #3's Master Spec maintenance infrastructure.
  - Verified `python3 scripts/validate-editorial.py` (197 content items, 0 errors), strict `_data/*.yml` unique-key validation, and full production Jekyll build (`JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter` — 304 HTML pages, 10 XML files, 8 JSON files, 0 errors).
- **Reason for change:** Eliminate merge conflicts across open PRs #2, #3, and #4 and establish one unified, production-verified platform state accurately reflected in Part B.
- **Related implementation paths / commits:** `_config.yml`, `_data/discovery/continents.yml`, `_data/navigation/{en,de,fr}.yml`, `_data/translations/{en,de,fr}.yml`, `_destinations/{en,de,fr}/`, `_posts/{en,de,fr}/`, `{en,de,fr}/index.md`, `scripts/validate-editorial.py`, `SKIMO_MASTER_PROMPT.txt`, `docs/MASTER_PROMPT_CHANGELOG.md`

## 2026-12-04 — Resolution of All Four Baseline Audit Conflicts & Discrepancies

- **Change type:** Implementation status update
- **Sections affected:** Part B Section 28.1 (Subsystems 1, 3, 4, 5, 6, 7, 8, 9, 19, 20, 21) and Part B Section 28.2 (Conflicts 1–3 and Discrepancy 4)
- **Summary:**
  - Updated Part B implementation statuses and marked all four conflicts/discrepancies from the baseline audit as **Resolved** following full implementation and verified production Jekyll build (`JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter`):
    1. **Conflict 1 (Global Hero & Fallback OG Image):** Acquired, visually inspected, converted to responsive WebP (`-1800.webp` / `-960.webp`), and attributed 11 openly licensed international mountain photographs in `_data/images.yml`; switched global fallback OG image and EN/DE/FR home hero to international alpine photography (`alpine-skimo-hero`) while preserving all 12 Iranian photos in Iranian contexts; repaired broken blog `hero_image_id` references; expanded `_data/wanted_photos.yml` internationally.
    2. **Conflict 2 (Balanced Global Destination Geography & Discovery Engine):** Expanded verified destination profiles from 7 to 14 per language (42 profiles across EN/DE/FR) covering all 6 continents (Europe, North America, South America, Africa, Oceania, Asia), added 6-tier classification, verification metadata, homepage "Discover Beyond the Famous Peaks" showcase, and continent/country/classification/region directory filters.
    3. **Conflict 3 (Wider Alpine & Winter Disciplines + "Where Disciplines Meet"):** Updated trilingual platform positioning copy, expanded `_data/disciplines/disciplines.yml` with closely related and wider related alpine/winter disciplines, and added trilingual "Where Disciplines Meet" pages linked from navigation and homepages.
    4. **Discrepancy 4 (Front-Matter, Template, Image-ID & Config Harmonization):** Harmonized front-matter keys and template lookups across all layouts/includes (`home`, `destination`, `route`, `article`, `blog`, `guide`, `research`, `equipment`, `event`, SEO/JSON-LD/sitemaps/search), repaired broken destination image IDs, aligned `docs/DEPLOYMENT.md` with `_config.yml`, and excluded `SKIMO_MASTER_PROMPT.txt` from `_site/` via `_config.yml`.
- **Reason for change:** Synchronize Part B implementation status and conflict tracking with completed and build-verified conflict-resolution work.
- **Related implementation paths / commits:** `_config.yml`, `_data/images.yml`, `_data/wanted_photos.yml`, `_data/disciplines/disciplines.yml`, `_data/navigation/{en,de,fr}.yml`, `_data/translations/{en,de,fr}.yml`, `_layouts/`, `_includes/`, `assets/images/`, `{en,de,fr}/`, `_destinations/{en,de,fr}/`, `_posts/{en,de,fr}/`, `docs/DEPLOYMENT.md`, `index.md`, `llms.txt`

## 2026-12-04 — Initial Master Specification, Repository Audit Baseline, and Continuous Maintenance Setup

- **Change type:** Both (Strategic requirement update and Implementation status update)
- **Sections affected:** All sections — Part A (Sections 1–27), Part B (Section 28: Subsystems 1–25 and Conflicts/Discrepancies 1–4), and Part C (Section 29)
- **Summary:**
  - Established `SKIMO_MASTER_PROMPT.txt` as the single authoritative, self-contained specification for SKIMO across all 27 strategic specification domains, including global geographic coverage, the "Discover Beyond the Famous Peaks" discovery engine with its 6-tier destination classification and 8-stage research backlog, the wider alpine/winter mountaineering scope and "Where Disciplines Meet" section, trilingual architecture (`/en/`, `/de/`, `/fr/`), independent editorial blogs, structured destination/route/equipment databases, interactive global map, safety/training/science/competitions/travel/glossary/media hubs, international SEO/JSON-LD, WCAG 2.2 AA accessibility, privacy, Jekyll/GitHub Pages architecture, branding (`https://skimo.info`, zero `skibergsteigen.ir` references, exact `© 2026 KavehRS.com` footer link), and QA standards.
  - Added Part B (Section 28) recording the verified repository implementation status against base commit `0f29b0a` using the 7 canonical lifecycle statuses and explicitly surfacing four conflicts/discrepancies between existing repository artifacts and Part A:
    1. Default global fallback OG image (`_config.yml`) and English hero image (`en/index.md`) currently use Mount Damavand photography, conflicting with Section 5.4.
    2. Seed destinations are currently 4/7 Iran and 3/7 Europe with 0 coverage in the Americas, Caucasus, Central/South/East Asia, Africa, and Oceania, requiring proportionate global expansion per Sections 2.3 and 3.7.
    3. Existing copy and `_data/disciplines/disciplines.yml` currently cover Ski Mountaineering only, pending expansion to wider alpine disciplines and "Where Disciplines Meet" per Sections 1.1 and 4.
    4. Existing front-matter and configuration key mismatches across `de/index.md`, `fr/index.md`, `_destinations/`, `_routes/`, `docs/CONTENT-AUTHORING.md`, `docs/DEPLOYMENT.md`, and `_config.yml` (`exclude:` missing `SKIMO_MASTER_PROMPT.txt`).
  - Established the continuous maintenance mechanism: permanent always-applied Cursor rule (`.cursor/rules/skimo-master-prompt-maintenance.mdc`), official Cursor `afterFileEdit` + `stop` change-detection hook (`.cursor/hooks.json` and `.cursor/hooks/check-master-prompt-sync.py`), and this changelog.
- **Reason for change:** Establish one authoritative, long-term project specification and an automated, low-noise maintenance workflow that keeps strategic requirements and implementation status synchronized with future approved repository changes.
- **Related implementation paths / commits:**
  - Base repository audit commit: `0f29b0a`
  - Added documentation & maintenance files: `SKIMO_MASTER_PROMPT.txt`, `.cursor/rules/skimo-master-prompt-maintenance.mdc`, `.cursor/hooks.json`, `.cursor/hooks/check-master-prompt-sync.py`, `docs/MASTER_PROMPT_CHANGELOG.md`
