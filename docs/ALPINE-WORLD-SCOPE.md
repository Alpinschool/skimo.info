# Expanded Editorial Scope: Ski Mountaineering & The Wider Alpine World

SKIMO keeps **Ski Mountaineering** as its primary identity, central subject, and editorial anchor while systematically documenting the wider alpine and winter mountain disciplines connected to SkiMo by terrain, technique, equipment, history, or expedition logistics.

## Core Editorial Principles

1. **Ski Mountaineering remains central.** Primary navigation, homepage hero, and core content stay focused on Ski Mountaineering.
2. **Clear disciplinary boundaries.** Never redefine Alpine Mountaineering, Mixed Climbing, Ice Climbing, or Alpine Rock Climbing as Ski Mountaineering.
3. **Explicit route labeling.** Every entry in `_routes/` carries a validated `primary_activity` field (e.g., `ski-mountaineering`, `mixed-climbing`, `alpine-mountaineering`). A traditional climbing route in a skiable massif is explicitly labeled by its climbing discipline, never as a SkiMo descent.
4. **Honest equipment boundaries.** Cross-disciplinary gear guides state both where equipment overlaps and where equipment is **not interchangeable** (for example, lightweight alloy ski crampons vs. horizontal/vertical steel ice-climbing crampons, or twin/half alpine ropes vs. ultra-thin SkiMo glacier-only cords).
5. **Evidence-based safety separation.** Shared safety resources (avalanche safety, glacier hazards, crevasse rescue awareness, ice/mixed hazards, cold exposure, rope systems) cite established standards (UIAA, ENSA, DAV, SLF, ICAR) and explicitly separate online educational material from certified field instruction.

## Three-Tier Discipline Taxonomy (`_data/disciplines/alpine_world.yml`)

- **Tier 1 — Primary Discipline:** `ski-mountaineering`.
- **Tier 2 — Closely Related Disciplines (11):** `alpine-mountaineering`, `mixed-climbing`, `winter-mountaineering`, `glacier-travel`, `snowfield-travel`, `ski-touring`, `high-altitude-mountaineering`, `technical-snow-climbing`, `ice-climbing`, `alpine-rock-climbing`, `alpine-expedition-climbing`.
- **Tier 3 — Wider Related Mountain Activities (8, selective):** `multi-pitch-alpine`, `big-wall-alpine`, `technical-ridge-climbing`, `winter-rock-climbing`, `expedition-mountaineering`, `mountain-navigation`, `technical-rescue-safety`, `advanced-equipment-techniques`.

## Multilingual Hubs & Navigation

- English: `/en/alpine-world/`
- German: `/de/alpine-welt/`
- French: `/fr/monde-alpin/`

Each hub presents:
- **Where Disciplines Meet** (6 stage-by-stage interdisciplinary combinations).
- Filterable 3-tier discipline directory with direct anchors (`#disc-<id>`).
- **Technical Equipment Overlap & Non-Interchangeability** matrix.
- **Shared Safety & Knowledge Framework** (4 core pillars).
- Dynamically aggregated interdisciplinary guides, equipment profiles, and non-SkiMo alpine routes.

## Content & Metadata Integration

- **Routes (`_routes/`):** Require `primary_activity` (validated by `scripts/validate-editorial.py`) and optional `disciplines` list; filterable by activity on `/en/routes/`, `/de/routes/`, `/fr/routes/`, and labeled in interactive map popups and sidebar cards.
- **Destinations (`_destinations/`):** Support `alpine_activities` (validated discipline IDs) and localized `wider_alpine_notes` rendered in a dedicated *Mountain Activities Beyond Ski Mountaineering* section.
- **Guides, Equipment & Articles:** Support `disciplines` tags and `interdisciplinary: true`, rendered via `_includes/discipline-pills.html` and indexed in `search.json`.
