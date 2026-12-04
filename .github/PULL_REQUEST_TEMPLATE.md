## Editorial & Technical Pull Request Checklist

### Content Metadata & Schema
- [ ] Every added or updated content item includes a unique `content_id`, `lang`, `content_type`, `status`, `author`, `date`, `last_modified_at`, `categories`, `tags`, `related_ids`, and `sources` / `references`.
- [ ] Technical, safety, route, and medical content assigns a verified `reviewer` from `_data/authors/authors.yml`.
- [ ] Optional `translation_id` links only genuine translations (independent language blog articles remain independent).
- [ ] New images are registered in `_data/images.yml` with verified open-license attribution and source URL.

### Geographic & Safety Verification
- [ ] Any `latitude` / `longitude` coordinates with `coordinates_verified: true` are verified WGS84 reference coordinates with `coordinates_source` documented.
- [ ] Any GPX track with `gpx_verified: true` is committed under `assets/gpx/<lang>/` and has verified provenance (no fabricated tracks or live snow conditions).

### Quality & Compliance Checks
- [ ] `python3 scripts/validate-editorial.py` exits with `0`.
- [ ] `JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter` succeeds cleanly.
- [ ] No subscriber PII or secret keys are committed to the repository.
