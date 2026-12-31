#!/usr/bin/env python3
"""
SKIMO Editorial & Technical Metadata Validator
Validates all content collections, drafts, coordinates, GPX references,
image registry links, author/reviewer IDs, related_ids integrity, and
forbidden domain references.
"""

from datetime import date
from pathlib import Path
import re
import sys
import yaml

from editions import codes, edition_sources, is_companion_article, is_live, load_editions, published

ROOT = Path(__file__).resolve().parent.parent

COLLECTIONS = [
    "_posts",
    "_guides",
    "_equipment",
    "_destinations",
    "_routes",
    "_research",
    "_trip_reports",
    "_events",
    "_glossary",
]

EDITIONS = load_editions()
VALID_LANGS = set(codes(EDITIONS))
ENABLED_LANGS = codes(published(EDITIONS))
JOURNAL_LANGS = [entry["code"] for entry in EDITIONS if entry.get("has_journal")]
VALID_STATUSES = {"draft", "review", "scheduled", "published", "archived"}
VALID_TYPES = {
    "article",
    "guide",
    "equipment",
    "destination",
    "route",
    "research",
    "trip_report",
    "event",
    "glossary",
}
VALID_DIFFICULTIES = {
    "beginner",
    "intermediate",
    "intermediate-advanced",
    "advanced",
    "extreme",
}
VALID_CONTINENTS = {
    "europe",
    "caucasus-west-asia",
    "central-south-asia",
    "east-asia",
    "north-america",
    "south-america",
    "africa",
    "oceania",
}
VALID_CLASSIFICATIONS = {
    "established",
    "regional",
    "emerging",
    "lesser_known",
    "remote_expedition",
    "research_area",
}
ARABIC_SCRIPT_RE = re.compile(r"[\u0600-\u06ff]")
FORBIDDEN_DOMAINS = ["skibergsteigen.ir", "ski-mo.info"]


def parse_front_matter(path: Path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n?", text, re.S)
    if not m:
        return None, text
    try:
        data = yaml.safe_load(m.group(1))
    except Exception as exc:
        return f"YAML_ERROR: {exc}", text
    return data if isinstance(data, dict) else {}, text


def is_companion_article_linked(text: str) -> bool:
    return any(is_companion_article(url) for url in re.findall(r"https?://[^\s\"')>]+", text))


def validate_edition_config(errors: list[str]) -> None:
    """languages.yml, the translation files, and the two build configs must agree."""
    base = yaml.safe_load((ROOT / "_data/translations/en.yml").read_text(encoding="utf-8"))
    for lang in codes(EDITIONS):
        path = ROOT / "_data" / "translations" / f"{lang}.yml"
        if not path.exists():
            if lang in ENABLED_LANGS:
                errors.append(f"_data/translations/{lang}.yml: missing for an enabled edition")
            continue
        strings = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        for key in base:
            if strings.get(key) in (None, "", []):
                errors.append(f"_data/translations/{lang}.yml: missing '{key}'")
        if len(strings.get("months") or []) != 12:
            errors.append(f"_data/translations/{lang}.yml: 'months' must list 12 names")

    config = yaml.safe_load((ROOT / "_config.yml").read_text(encoding="utf-8"))
    preview = yaml.safe_load((ROOT / "_config_preview.yml").read_text(encoding="utf-8"))
    excluded = list(config.get("exclude") or [])
    edition_excludes = {lang: [f"{lang}/", f"_*/{lang}/*"] for lang in codes(EDITIONS)}
    for lang, patterns in edition_excludes.items():
        for pattern in patterns:
            if lang in ENABLED_LANGS and pattern in excluded:
                errors.append(f"_config.yml: edition '{lang}' is enabled but '{pattern}' is excluded")
            elif lang not in ENABLED_LANGS and pattern not in excluded:
                errors.append(f"_config.yml: edition '{lang}' is switched off, so exclude '{pattern}'")
    all_edition_patterns = {p for patterns in edition_excludes.values() for p in patterns}
    if (preview.get("exclude") or []) != [p for p in excluded if p not in all_edition_patterns]:
        errors.append("_config_preview.yml: 'exclude' must repeat _config.yml without the edition folders")
    if config.get("preview_editions"):
        errors.append("_config.yml: preview_editions belongs in _config_preview.yml only")


def validate_page_by_page(errors: list[str]) -> None:
    """Every page of a page-by-page edition says whether it is public, and a public one is reviewed."""
    for edition in EDITIONS:
        if not edition.get("page_by_page"):
            continue
        lang = edition["code"]
        live = {}
        for path, url, data in edition_sources(lang):
            rel = path.relative_to(ROOT).as_posix()
            live[url] = is_live(data)
            if not isinstance(data.get("published"), bool):
                errors.append(f"{rel}: set 'published: false', or 'published: true' once all six language reviews are applied")
            elif live[url] and path.suffix != ".json" and not isinstance(data.get("language_reviewed"), date):
                errors.append(f"{rel}: published without a 'language_reviewed' date (YYYY-MM-DD)")
        if lang in ENABLED_LANGS and not live.get(edition["home_url"]):
            errors.append(f"_data/site/languages.yml: edition '{lang}' is enabled but its home page is not published")
        for index_key, page_url in (("search_index_url", edition["search_url"]), ("map_data_url", f"/{lang}/map/")):
            if live.get(edition[index_key]) != live.get(page_url):
                errors.append(f"{edition[index_key]}: 'published' must match {page_url}")


def main() -> int:
    errors = []
    warnings = []
    validate_edition_config(errors)
    validate_page_by_page(errors)

    authors_data = yaml.safe_load((ROOT / "_data/authors/authors.yml").read_text(encoding="utf-8"))
    if isinstance(authors_data, list):
        valid_authors = {item["id"] for item in authors_data if isinstance(item, dict) and "id" in item}
    elif isinstance(authors_data, dict):
        valid_authors = set(authors_data.keys())
    else:
        valid_authors = set()

    images_data = yaml.safe_load((ROOT / "_data/images.yml").read_text(encoding="utf-8"))
    if isinstance(images_data, list):
        valid_images = {item["id"] for item in images_data if isinstance(item, dict) and "id" in item}
    elif isinstance(images_data, dict):
        valid_images = set(images_data.keys())
    else:
        valid_images = set()

    # 0. Validate _data/images.yml rights, attribution, alt/caption, and files on disk
    ALLOWED_OPEN_LICENSE_RE = re.compile(
        r"^(CC0|Public domain|CC BY [0-9.]+|CC BY-SA [0-9.]+)$"
    )
    seen_img_ids = set()
    if isinstance(images_data, list):
        for idx, img in enumerate(images_data):
            if not isinstance(img, dict) or not img.get("id"):
                errors.append(f"_data/images.yml[{idx}]: missing image id")
                continue
            iid = img["id"]
            if iid in seen_img_ids:
                errors.append(f"_data/images.yml: duplicate image id '{iid}'")
            seen_img_ids.add(iid)

            for field in ("src", "src_small"):
                val = img.get(field)
                if not val or not isinstance(val, str):
                    errors.append(f"_data/images.yml[{iid}]: missing {field}")
                else:
                    disk_path = ROOT / val.lstrip("/")
                    if not disk_path.exists():
                        errors.append(f"_data/images.yml[{iid}]: {field} '{val}' does not exist on disk")

            for dim in ("width", "height"):
                dv = img.get(dim)
                if not isinstance(dv, int) or dv <= 0:
                    errors.append(f"_data/images.yml[{iid}]: invalid {dim} '{dv}'")

            for req_txt in [f"{kind}_{lang}" for kind in ("alt", "caption") for lang in ENABLED_LANGS]:
                tv = img.get(req_txt)
                if not tv or not isinstance(tv, str) or not tv.strip():
                    errors.append(f"_data/images.yml[{iid}]: missing {req_txt}")

            rtype = img.get("rights_type", "open_license")
            if rtype not in ("open_license", "owner_supplied"):
                errors.append(f"_data/images.yml[{iid}]: invalid rights_type '{rtype}'")
            elif rtype == "open_license":
                if not img.get("photographer"):
                    errors.append(f"_data/images.yml[{iid}]: open_license image missing photographer")
                lic = str(img.get("license", "")).strip()
                if not ALLOWED_OPEN_LICENSE_RE.match(lic):
                    errors.append(f"_data/images.yml[{iid}]: open_license image has disallowed license '{lic}'")
                for url_field in ("license_url", "source_url"):
                    u = str(img.get(url_field, "")).strip()
                    if not (u.startswith("https://") or u.startswith("http://")):
                        errors.append(f"_data/images.yml[{iid}]: open_license image missing valid {url_field}")
            elif rtype == "owner_supplied":
                if not (img.get("photographer") or img.get("copyright_holder")):
                    errors.append(f"_data/images.yml[{iid}]: owner_supplied image missing photographer/copyright_holder")
                if not img.get("license"):
                    errors.append(f"_data/images.yml[{iid}]: owner_supplied image missing license notice")
                if not img.get("rights_verified_at"):
                    errors.append(f"_data/images.yml[{iid}]: owner_supplied image missing rights_verified_at date")

    alpine_world_path = ROOT / "_data/disciplines/alpine_world.yml"
    valid_disciplines = set()
    if alpine_world_path.exists():
        aw_data = yaml.safe_load(alpine_world_path.read_text(encoding="utf-8")) or {}
        valid_disciplines = {d["id"] for d in aw_data.get("disciplines", []) if isinstance(d, dict) and "id" in d}
    else:
        errors.append("_data/disciplines/alpine_world.yml: missing expanded alpine discipline taxonomy")

    seen_ids = {}
    records = []

    # Blog category taxonomy (used for /blog/category/#<slug> fragment targets)
    category_slugs_by_lang: dict[str, set[str]] = {lang: set() for lang in JOURNAL_LANGS}
    for lang in JOURNAL_LANGS:
        cat_path = ROOT / "_data" / "categories" / f"{lang}.yml"
        if not cat_path.exists():
            errors.append(f"_data/categories/{lang}.yml: missing category taxonomy")
            continue
        try:
            cat_data = yaml.safe_load(cat_path.read_text(encoding="utf-8")) or []
        except Exception as exc:
            errors.append(f"_data/categories/{lang}.yml: YAML_ERROR: {exc}")
            continue
        if isinstance(cat_data, list):
            for item in cat_data:
                if isinstance(item, dict) and item.get("slug"):
                    category_slugs_by_lang[lang].add(str(item["slug"]))

    # 1. Validate all published collections
    for coll in COLLECTIONS:
        coll_dir = ROOT / coll
        if not coll_dir.exists():
            continue
        for md in sorted(coll_dir.rglob("*.md")):
            rel = md.relative_to(ROOT).as_posix()
            fm, raw = parse_front_matter(md)
            if isinstance(fm, str):
                errors.append(f"{rel}: {fm}")
                continue
            if fm is None:
                errors.append(f"{rel}: missing YAML front matter")
                continue

            cid = fm.get("content_id")
            lang = fm.get("lang")
            ctype = fm.get("content_type")
            status = fm.get("status")
            author = fm.get("author")
            reviewer = fm.get("reviewer")

            if not cid or not isinstance(cid, str):
                errors.append(f"{rel}: missing or invalid content_id")
            elif cid in seen_ids:
                errors.append(f"{rel}: duplicate content_id '{cid}' (already used in {seen_ids[cid]})")
            else:
                seen_ids[cid] = rel

            if lang not in VALID_LANGS:
                errors.append(f"{rel}: invalid lang '{lang}'")

            if ctype not in VALID_TYPES:
                errors.append(f"{rel}: invalid content_type '{ctype}'")

            if status not in VALID_STATUSES:
                errors.append(f"{rel}: invalid status '{status}'")

            if not fm.get("title"):
                errors.append(f"{rel}: missing title")

            if not fm.get("date"):
                errors.append(f"{rel}: missing publication date")

            if not fm.get("last_modified_at"):
                errors.append(f"{rel}: missing last_modified_at")

            if coll == "_posts" and lang in VALID_LANGS and lang not in JOURNAL_LANGS:
                errors.append(f"{rel}: edition '{lang}' has no journal, so it cannot have posts")

            if lang == "fa" and coll != "_posts" and is_companion_article_linked(raw):
                errors.append(f"{rel}: the Persian edition must not link to kavehrs.com articles")

            if coll == "_posts" and lang in JOURNAL_LANGS:
                cat_slug = fm.get("category_slug") or fm.get("category")
                allowed = category_slugs_by_lang.get(lang) or set()
                if not cat_slug:
                    errors.append(f"{rel}: blog post missing category / category_slug")
                elif allowed and cat_slug not in allowed:
                    errors.append(
                        f"{rel}: category '{cat_slug}' is not a valid slug in "
                        f"_data/categories/{lang}.yml (would break /{lang}/blog/category/#{cat_slug})"
                    )

            if author not in valid_authors:
                errors.append(f"{rel}: unknown author '{author}'")

            translator = fm.get("translator")
            if translator and translator not in valid_authors:
                errors.append(f"{rel}: unknown translator '{translator}'")

            if reviewer and reviewer not in valid_authors:
                errors.append(f"{rel}: unknown reviewer '{reviewer}'")

            for img_field in ("hero_image_id", "card_image"):
                img_id = fm.get(img_field)
                if img_id and img_id not in valid_images:
                    errors.append(f"{rel}: {img_field} '{img_id}' not found in _data/images.yml")

            # Coordinates validation
            if fm.get("coordinates_verified") is True:
                lat = fm.get("latitude")
                lng = fm.get("longitude")
                if not isinstance(lat, (int, float)) or not (-90 <= lat <= 90):
                    errors.append(f"{rel}: invalid verified latitude '{lat}'")
                if not isinstance(lng, (int, float)) or not (-180 <= lng <= 180):
                    errors.append(f"{rel}: invalid verified longitude '{lng}'")

            # Routes & destinations specific checks
            if coll in ("_destinations", "_routes"):
                if fm.get("coordinates_verified") is not True:
                    warnings.append(f"{rel}: coordinates_verified is not true")
                diff_lvl = fm.get("difficulty_level")
                if diff_lvl and diff_lvl not in VALID_DIFFICULTIES:
                    errors.append(f"{rel}: invalid difficulty_level '{diff_lvl}'")
                cont = fm.get("continent")
                if cont and cont not in VALID_CONTINENTS:
                    errors.append(f"{rel}: invalid continent '{cont}'")

            if coll == "_destinations":
                if fm.get("continent") not in VALID_CONTINENTS:
                    errors.append(f"{rel}: destination missing valid continent")
                if fm.get("classification") not in VALID_CLASSIFICATIONS:
                    errors.append(f"{rel}: destination missing valid classification")
                if not fm.get("last_verified"):
                    errors.append(f"{rel}: destination missing last_verified date")
                if not fm.get("verification_status"):
                    errors.append(f"{rel}: destination missing verification_status")
                for act in fm.get("alpine_activities") or []:
                    if valid_disciplines and act not in valid_disciplines:
                        errors.append(f"{rel}: unknown alpine_activities discipline '{act}'")

            if coll == "_routes":
                pact = fm.get("primary_activity")
                if not pact or (valid_disciplines and pact not in valid_disciplines):
                    errors.append(f"{rel}: route missing valid primary_activity '{pact}'")

            for disc in fm.get("disciplines") or []:
                if valid_disciplines and disc not in valid_disciplines:
                    errors.append(f"{rel}: unknown discipline '{disc}' in disciplines")

            if fm.get("gpx_verified") is True:
                gpx_file = fm.get("gpx_file")
                if not gpx_file or not (ROOT / str(gpx_file).lstrip("/")).exists():
                    errors.append(f"{rel}: gpx_verified is true but gpx_file '{gpx_file}' does not exist")

            records.append((rel, fm))

    # 1b. Validate Discovery Engine data files (_data/discovery/*.yml)
    discovery_dir = ROOT / "_data/discovery"
    if discovery_dir.exists():
        for yfile in ("classifications.yml", "continents.yml", "categories.yml", "featured_rotation.yml", "backlog.yml"):
            yp = discovery_dir / yfile
            if not yp.exists():
                errors.append(f"_data/discovery/{yfile}: missing required discovery data file")
            else:
                try:
                    yaml.safe_load(yp.read_text(encoding="utf-8"))
                except Exception as exc:
                    errors.append(f"_data/discovery/{yfile}: YAML_ERROR: {exc}")
        rot_path = discovery_dir / "featured_rotation.yml"
        if rot_path.exists():
            rot = yaml.safe_load(rot_path.read_text(encoding="utf-8")) or {}
            dest_tids = {fm.get("translation_id") for rel, fm in records if rel.startswith("_destinations/")}
            for tid in rot.get("featured_translation_ids", []):
                if tid not in dest_tids:
                    errors.append(f"_data/discovery/featured_rotation.yml: featured_translation_ids contains unknown destination '{tid}'")

    # 2. Validate related_ids cross-references
    id_to_lang = {fm.get("content_id"): fm.get("lang") for _, fm in records if fm.get("content_id")}
    dest_tids_all = {fm.get("translation_id") for rel, fm in records if rel.startswith("_destinations/")}
    route_tids_all = {fm.get("translation_id") for rel, fm in records if rel.startswith("_routes/")}
    tag_labels = {
        path.stem: yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        for path in (ROOT / "_data/tag_labels").glob("*.yml")
    }
    for rel, fm in records:
        labels = tag_labels.get(fm.get("lang"))
        if labels is not None:
            for tag in fm.get("tags") or []:
                # A tag written in the edition's own script is its own name
                if tag not in labels and not ARABIC_SCRIPT_RE.search(str(tag)):
                    errors.append(f"{rel}: tag '{tag}' has no name in _data/tag_labels/{fm.get('lang')}.yml")
        if rel.startswith("_destinations/"):
            for kr in fm.get("known_routes") or []:
                if kr not in route_tids_all:
                    errors.append(f"{rel}: known_routes references unknown route translation_id '{kr}'")
            for rd in fm.get("related_destinations") or []:
                if rd not in dest_tids_all:
                    errors.append(f"{rel}: related_destinations references unknown destination '{rd}'")
        rel_ids = fm.get("related_ids")
        if rel_ids is None:
            continue
        if not isinstance(rel_ids, list):
            errors.append(f"{rel}: related_ids must be a list")
            continue
        for rid in rel_ids:
            if rid not in id_to_lang:
                errors.append(f"{rel}: related_ids references unknown content_id '{rid}'")
            elif id_to_lang[rid] != fm.get("lang"):
                errors.append(
                    f"{rel}: related_ids '{rid}' is in language '{id_to_lang[rid]}', expected '{fm.get('lang')}'"
                )

    # 3. Validate _drafts
    drafts_dir = ROOT / "_drafts"
    if drafts_dir.exists():
        for md in sorted(drafts_dir.rglob("*.md")):
            rel = md.relative_to(ROOT).as_posix()
            fm, _ = parse_front_matter(md)
            if isinstance(fm, str) or fm is None:
                errors.append(f"{rel}: invalid draft front matter")
                continue
            if fm.get("status") not in ("draft", "review"):
                errors.append(f"{rel}: draft must have status 'draft' or 'review'")

    # 3b. Validate hero_image_id / card_image / hero_image references on top-level language pages
    for lang_dir in codes(EDITIONS):
        ld = ROOT / lang_dir
        if not ld.exists():
            continue
        for md in sorted(ld.rglob("*.md")):
            rel = md.relative_to(ROOT).as_posix()
            fm, raw = parse_front_matter(md)
            if not isinstance(fm, dict):
                continue
            if lang_dir == "fa" and is_companion_article_linked(raw):
                errors.append(f"{rel}: the Persian edition must not link to kavehrs.com articles")
            for img_field in ("hero_image_id", "card_image", "hero_image"):
                img_id = fm.get(img_field)
                if img_id and img_id not in valid_images:
                    errors.append(f"{rel}: {img_field} '{img_id}' not found in _data/images.yml")

    # 3c. Validate Persian companion mapping used for reciprocal fa hreflang
    companions_path = ROOT / "_data/persian_companions.yml"
    if not companions_path.is_file():
        errors.append("_data/persian_companions.yml: missing Persian companion mapping")
    else:
        try:
            companions = yaml.safe_load(companions_path.read_text(encoding="utf-8"))
        except Exception as exc:
            companions = None
            errors.append(f"_data/persian_companions.yml: YAML_ERROR: {exc}")
        if companions is None:
            companions = {}
        if not isinstance(companions, dict):
            errors.append("_data/persian_companions.yml: expected a mapping keyed by translation_id")
            companions = {}
        post_tids = {
            fm.get("translation_id")
            for rel, fm in records
            if rel.startswith("_posts/") and isinstance(fm, dict) and fm.get("translation_id")
        }
        persian_post_tids = {fm.get("translation_id") for rel, fm in records if rel.startswith("_posts/fa/")}
        seen_urls: dict[str, str] = {}
        note_url_re = re.compile(r"^https://www\.kavehrs\.com/blog/[a-z0-9][a-z0-9\-]+/$")
        date_re = re.compile(
            r"^\d{4}-\d{2}-\d{2}(?: \d{2}:\d{2}:\d{2} \+\d{4})?$"
        )
        for tid, entry in companions.items():
            label = f"_data/persian_companions.yml[{tid}]"
            if not isinstance(tid, str) or not tid.strip():
                errors.append("_data/persian_companions.yml: empty translation_id key")
                continue
            if tid in persian_post_tids:
                errors.append(f"{label}: remove it, the Persian journal has this article")
            if tid not in post_tids:
                errors.append(f"{label}: translation_id is not used by any blog post")
            if not isinstance(entry, dict):
                errors.append(f"{label}: expected url and published_at")
                continue
            url = str(entry.get("url") or "").strip()
            published_at = str(entry.get("published_at") or "").strip()
            if not note_url_re.match(url):
                errors.append(f"{label}: url must be a https://www.kavehrs.com/blog/... companion note")
            elif url in seen_urls:
                errors.append(f"{label}: duplicate companion url also used by {seen_urls[url]}")
            else:
                seen_urls[url] = tid
            if not date_re.match(published_at):
                errors.append(
                    f"{label}: published_at must be YYYY-MM-DD or 'YYYY-MM-DD HH:MM:SS +0000'"
                )

    # 4. Scan repository text files for forbidden domain strings
    skip_dirs = {".git", "_site", "vendor", ".bundle", "node_modules", "__pycache__"}
    skip_policy_docs = {
        "SKIMO_MASTER_PROMPT.txt",
        "docs/MASTER_PROMPT_CHANGELOG.md",
        ".cursor/rules/skimo-master-prompt-maintenance.mdc",
    }
    for path in ROOT.rglob("*"):
        if any(part in skip_dirs for part in path.parts):
            continue
        if not path.is_file() or path.name == "validate-editorial.py":
            continue
        if path.relative_to(ROOT).as_posix() in skip_policy_docs:
            continue
        if path.suffix.lower() in {
            ".jpg",
            ".jpeg",
            ".png",
            ".webp",
            ".gif",
            ".ico",
            ".woff2",
            ".pdf",
            ".pyc",
            ".pyo",
        }:
            continue
        try:
            content = path.read_text(encoding="utf-8", errors="ignore").lower()
        except Exception:
            continue
        for forbidden in FORBIDDEN_DOMAINS:
            if forbidden in content:
                errors.append(f"{path.relative_to(ROOT).as_posix()}: contains forbidden reference '{forbidden}'")

    print(f"Validated {len(records)} content items across {len(COLLECTIONS)} collections.")
    if warnings:
        print(f"Warnings ({len(warnings)}):")
        for w in warnings:
            print(f"  WARN: {w}")
    if errors:
        print(f"Errors ({len(errors)}):", file=sys.stderr)
        for e in errors:
            print(f"  ERROR: {e}", file=sys.stderr)
        return 1

    print("Editorial validation passed with 0 errors.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
