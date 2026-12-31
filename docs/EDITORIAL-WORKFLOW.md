# SKIMO Editorial Workflow & Publishing Infrastructure

SKIMO operates a structured, Git-based editorial publishing workflow designed for accuracy, multilingual scalability, peer review, and reproducible static deployment on GitHub Pages.

## 1. Content Metadata Schema

Every published item across all 9 collections (`_posts`, `_guides`, `_equipment`, `_destinations`, `_routes`, `_research`, `_trip_reports`, `_events`, `_glossary`) uses a standardized YAML front-matter contract:

| Field | Required | Description |
| --- | --- | --- |
| `content_id` | Yes | Globally unique immutable identifier (e.g., `en-dest-damavand`, `de-route-wildspitze`). |
| `lang` | Yes | Language code from `_data/site/languages.yml`. Posts: `en`, `de`, or `fr` only. |
| `content_type` | Yes | One of `article`, `guide`, `equipment`, `destination`, `route`, `research`, `trip_report`, `event`, `glossary`. |
| `status` | Yes | Lifecycle state: `draft`, `review`, `scheduled`, `published`, or `archived`. |
| `author` | Yes | Author ID defined in `_data/authors/authors.yml`. |
| `reviewer` | Recommended | Technical or editorial reviewer ID from `_data/authors/authors.yml` (mandatory for safety, avalanche, glacier, medical, and route items). |
| `date` | Yes | Publication date (`YYYY-MM-DD`). |
| `last_modified_at` | Yes | Most recent factual or editorial revision date (`YYYY-MM-DD`). |
| `categories` | Yes | Collection or blog category taxonomy (`category_slug` for blog articles). |
| `tags` | Yes | Topical keywords powering faceted discovery and filtering. |
| `related_ids` | Yes | Array of verified same-language `content_id` values for editorial cross-linking. |
| `sources` / `references` | Recommended | Authoritative citations (avalanche bulletins, EAWS, UIAA, ISMF, peer-reviewed papers, topographic references). |
| `translation_id` | Optional | Links genuine cross-language equivalents for `hreflang` and language switcher routing. Omitted on independent language-specific blog articles. Persian articles in `_posts/fa/` share the ID of their source. For translations that stayed on kavehrs.com, `hreflang="fa"` is keyed by this ID in `_data/persian_companions.yml`. |

Additional geographic and discovery fields:

- **Destinations & Routes**: `country`, `mountain_range`, `difficulty_level` (`beginner`, `intermediate`, `intermediate-advanced`, `advanced`, `extreme`), `latitude`, `longitude`, `coordinates_verified`, `coordinates_label`, `coordinates_source`, `gpx_verified`, `gpx_file`.
- **Equipment**: `equipment_type` (`skis`, `bindings`, `boots`, `skins`, `safety`, `clothing`, `accessories`).
- **Editorial Curation**: `featured: true` / `editor_pick: true` to highlight editor-selected pieces across hubs and discovery views.

## 2. Drafts Workflow

Unpublished drafts live under `_drafts/<lang>/` (see `_drafts/en/draft-template-example.md`) with `status: draft` or `status: review`.

- Production builds (`bundle exec jekyll build`) automatically exclude `_drafts/`.
- Editors preview drafts locally with:

```bash
bundle exec jekyll serve --drafts --future
```

When a draft passes review, move it into the target collection directory (for example `_posts/en/YYYY-MM-DD-slug.md`), update `status: published`, set `date` and `last_modified_at`, and verify all references.

## 3. Scheduled Publication

SKIMO sets `future: false` in `_config.yml`. Any post or collection item dated in the future (with `status: scheduled` or `status: published`) is automatically held back by Jekyll until its publication date arrives.

To publish scheduled items without manual intervention, `.github/workflows/jekyll.yml` runs an hourly rebuild via GitHub Actions `schedule` (`cron: "0 * * * *"` UTC). This also refreshes the public federation feed hub at `/feed/`.

## 4. Git-Based Editorial Review Workflow

1. **Branch**: Create a topic branch from `main` (e.g., `editorial/de-glacier-rescue-update`).
2. **Author & Verify**: Draft the document, verify all factual claims, citations, WGS84 coordinates, and open-license media in `_data/images.yml`.
3. **Validate Locally** (primary quality gate — do not rely on GitHub Actions for routine checks):

```bash
python scripts/validate_project.py
# Extended (external link sample + broader a11y heuristics):
python scripts/validate_project.py --full
```

Editorial-only subset (still used by CI as a remote safety net):

```bash
python3 scripts/validate-editorial.py
```

Optional pre-commit safety review (never auto-commits):

```bash
python scripts/git_safety_check.py
```

4. **Pull Request & Peer Review**: Open a Pull Request using `.github/PULL_REQUEST_TEMPLATE.md`. GitHub Actions optionally re-runs editorial validation and a production Jekyll build on every PR (no deploy). Prefer green local `validate_project.py` before opening the PR.
5. **Approval & Merge**: Assign a domain reviewer (`reviewer` field matches reviewer profile). Merging to `main` triggers automated production deployment to `https://skimo.info`.
