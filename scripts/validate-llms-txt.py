#!/usr/bin/env python3
"""Validate root llms.txt entity facts and key hub URLs against site config.

llms.txt is a low-priority supplementary discovery aid. This checker keeps it
accurate relative to `_data/site/config.yml` and required published hubs.
It never invents legal fields: unpublished operator postal/phone/register
values must not appear as filled facts in llms.txt.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LLMS_PATH = ROOT / "llms.txt"
CONFIG_PATH = ROOT / "_data" / "site" / "config.yml"

REQUIRED_SUBSTRINGS = (
    "https://skimo.info",
    "Kaveh Rezaei Shiraz",
    "https://www.kavehrs.com/",
    "me@kavehrs.com",
    "Tehran",
    "Iran",
    "Skitour",
    "ski de randonnée",
    "robots.txt",
    "sitemap.xml",
    "/en/safety/",
    "/de/safety/",
    "/fr/safety/",
    "/en/discover/",
    "/de/discover/",
    "/fr/discover/",
    "/en/destinations/",
    "/de/destinations/",
    "/fr/destinations/",
    "/en/glossary/",
    "/de/glossary/",
    "/fr/glossary/",
    "/de/impressum/",
    "/fr/mentions-legales/",
    "never invent legal data",
    "pending external expert review",
)

# Must not claim invented legal disclosures as published facts.
FORBIDDEN_FILLED_CLAIMS = (
    re.compile(r"(?i)street\s*address\s*:\s*\S+"),
    re.compile(r"(?i)postal\s*code\s*:\s*\d"),
    re.compile(r"(?i)vat\s*id\s*:\s*\S+"),
    re.compile(r"(?i)registration\s*number\s*:\s*\S+"),
    re.compile(r"(?i)phone\s*:\s*\+?\d"),
)


def _simple_yaml_get(text: str, key: str) -> str | None:
    """Best-effort single-line YAML scalar reader (no PyYAML required)."""
    pattern = re.compile(rf"(?m)^\s*{re.escape(key)}\s*:\s*[\"']?([^\"'\n#]+?)[\"']?\s*(?:#.*)?$")
    match = pattern.search(text)
    if not match:
        return None
    return match.group(1).strip()


def validate(llms_text: str, config_text: str) -> list[str]:
    errors: list[str] = []
    for needle in REQUIRED_SUBSTRINGS:
        if needle not in llms_text:
            errors.append(f"missing required substring: {needle!r}")

    legal_name = _simple_yaml_get(config_text, "legal_name")
    email = _simple_yaml_get(config_text, "email")
    website = _simple_yaml_get(config_text, "website")
    if legal_name and legal_name not in llms_text:
        errors.append(f"operator legal_name from config missing in llms.txt: {legal_name!r}")
    if email and email not in llms_text:
        errors.append(f"operator/contact email from config missing in llms.txt: {email!r}")
    if website and website not in llms_text:
        errors.append(f"operator website from config missing in llms.txt: {website!r}")

    for pattern in FORBIDDEN_FILLED_CLAIMS:
        if pattern.search(llms_text):
            errors.append(f"forbidden invented/filled legal claim matched: {pattern.pattern}")

    if "llms-full.txt" in llms_text.lower() and "optional" not in llms_text.lower():
        # Soft policy: do not advertise a full dump that does not exist.
        if not (ROOT / "llms-full.txt").exists():
            errors.append("llms.txt references llms-full.txt but file is absent")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--llms",
        type=Path,
        default=LLMS_PATH,
        help="Path to llms.txt (default: repository root)",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=CONFIG_PATH,
        help="Path to site config YAML",
    )
    args = parser.parse_args()

    if not args.llms.is_file():
        print(f"ERROR: {args.llms} not found", file=sys.stderr)
        return 1
    if not args.config.is_file():
        print(f"ERROR: {args.config} not found", file=sys.stderr)
        return 1

    errors = validate(args.llms.read_text(encoding="utf-8"), args.config.read_text(encoding="utf-8"))
    if errors:
        print(f"llms.txt validation failed with {len(errors)} error(s):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"Validated {args.llms.relative_to(ROOT)} against {args.config.relative_to(ROOT)} (0 errors).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
