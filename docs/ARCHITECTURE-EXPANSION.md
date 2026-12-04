# SKIMO Platform Expansion Architecture

SKIMO is architected so future capabilities can be activated incrementally as static Jekyll collections or cleanly decoupled external services—without introducing fake accounts, mock booking engines, fabricated profiles, or insecure client-side backends.

All 9 expansion modules are registered in `_data/expansion/registry.yml` and surfaced transparently at `/en/community/`, `/de/community/`, and `/fr/community/`.

## Module Blueprints

| Module | Collection / Data Path | Schema.org Type | External Backend Needed? |
| --- | --- | --- | --- |
| **Community Contributions** | Git PR workflow + `_drafts/` | `CreativeWork` | No (GitHub PRs / editorial email) |
| **Expert Interviews** | `_interviews/<lang>/` (planned) | `Interview` / `Article` | No (static collection) |
| **Verified Guide & Instructor Profiles** | `_guides_directory/<lang>/` (planned) | `Person` | External credential verification workflow (IFMGA/UIAGM/IVBV/national registries) |
| **Club & Association Directory** | `_data/directory/clubs.yml` (planned) | `SportsOrganization` | No (curated verified directory) |
| **Event Submissions** | `_events/<lang>/` (active) | `SportsEvent` | Optional moderation intake form/webhook |
| **Contributor Trip Reports** | `_trip_reports/<lang>/` (active) | `Article` | No (Git PR + editorial review) |
| **Equipment Manufacturer Profiles** | `_manufacturers/<lang>/` (planned) | `Organization` | No (static collection linked to `_equipment/`) |
| **Educational Courses** | `_courses/<lang>/` (planned) | `Course` | Optional LMS / external partner links only (no in-site payment) |
| **Downloadable Educational Resources** | `/<lang>/community/` + `assets/resources/` | `LearningResource` | No (static printable checklists & open-license PDFs) |

## How to Activate a Planned Static Collection

1. **Declare Collection in `_config.yml`**: Add the collection with `output: true` and `permalink: /:path/`, plus default `content_type`, `status: published`, and `layout`.
2. **Adopt Mandatory Editorial Front Matter**: Every new document must satisfy `scripts/validate-editorial.py` (`content_id`, `lang`, `content_type`, `status`, `author`, `reviewer`, `date`, `last_modified_at`, `categories`, `tags`, `related_ids`, `sources`).
3. **Create Shared Layout & Hub Includes**: Reuse existing CSS tokens (`_sass/_tokens.scss`, `_sass/_components.scss`), `_includes/breadcrumbs.html`, `_includes/related-content.html`, and `_includes/structured-data.html`.
4. **Register in Discovery & Sitemaps**: Add the collection to `_includes/search-index.json` and `sitemap.xml` / language sitemaps so all items are automatically indexed and discoverable across EN/DE/FR.
5. **Update `_data/expansion/registry.yml`**: Flip the module's `status` from `planned` to `active`.

## Architectural Guardrails

- **No Fake Accounts or Payments**: User authentication, paid course checkout, or guide booking systems must never be simulated in static JavaScript. If needed in a future phase, delegate them to dedicated, audited external services linked cleanly from verified static profiles.
- **Verification First**: Verified guide profiles require verifiable certification numbers (e.g., IFMGA/IVBV/UIAGM or national alpine association credentials) and explicit consent from the professional before publication.
- **Multilingual Parity**: Every new directory or collection should maintain clean `/en/`, `/de/`, and `/fr/` URL namespaces and localized navigation labels in `_data/translations/` and `_data/navigation/`.
