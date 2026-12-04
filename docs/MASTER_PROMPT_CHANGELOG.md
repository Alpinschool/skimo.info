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
