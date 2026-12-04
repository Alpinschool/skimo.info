# Global Ski Mountaineering Discovery Engine — Editorial Architecture & Workflow

This document describes SKIMO's permanent **Global Ski Mountaineering Discovery Engine** (**Discover Beyond the Famous Peaks** / **Jenseits der bekannten Gipfel** / **Au-delà des sommets célèbres**).

## 1. Geographic Neutrality & Editorial Philosophy

SKIMO is an independent international Ski Mountaineering platform covering mountain ranges across all continents. No single country dominates the homepage, hero imagery, or featured rotation.

- **Established destinations** (e.g. Chamonix–Mont-Blanc, Ötztal Alps, Dolomites, Selkirk Mountains / Rogers Pass) sit alongside **regional**, **emerging**, **lesser-known**, and **remote** ski mountaineering regions worldwide (e.g. Julian Alps, Pirin Mountains, Svaneti, Kaçkar Mountains, Terskey Ala-Too, Patagonian Andes, High Atlas, Southern Alps of New Zealand, and Iranian ranges such as Alborz, Damavand, Dena/Zagros, and Sabalan).
- Every country and mountain region—including Iran—is held to identical factual verification and geographic neutrality standards.
- Underdocumented or seasonal-snow-variable mountain regions are never oversold as proven ski mountaineering hubs.

## 2. Six-Tier Editorial Classification System

Defined in `_data/discovery/classifications.yml`, these labels describe **international recognition and documentation status**, never technical difficulty or avalanche safety:

| ID | English | German | French |
| --- | --- | --- | --- |
| `established` | Established | Etabliert | Établie |
| `regional` | Regional | Regional | Régionale |
| `emerging` | Emerging | Aufstrebend | Émergente |
| `lesser_known` | Lesser-Known | Weniger bekannt | Méconnue |
| `remote_expedition` | Remote Expedition | Abgelegene Expedition | Expédition isolée |
| `research_area` | Research Area | Forschungsgebiet | Zone d'étude |

## 3. Structured Destination Data Model

Every destination in `_destinations/{en,de,fr}/` supports structured front-matter metadata:

- Identity & Geography: `content_id`, `translation_id`, `lang`, `title`, `local_name`, `country`, `continent`, `range`, `region`, `latitude`, `longitude`, `coordinates_verified`, `coordinates_label`, `coordinates_source`
- Classification & Discovery: `classification`, `discovery_categories`, `related_destinations`, `known_routes`
- Field & Logistics Metadata: `elevation`, `season`, `difficulty`, `difficulty_level`, `terrain_characteristics`, `access`, `transportation`, `huts`, `accommodation_guiding`, `local_organizations`, `environmental_considerations`, `safety_considerations`, `weather_avalanche_resources`
- Governance: `verification_status`, `last_verified`, `last_modified_at`, `author`, `reviewer`, `references`

Only verified facts are displayed. Missing fields degrade gracefully without fabricated placeholders.

## 4. Eight-Stage Discovery Pipeline & Research Backlog

Defined in `_data/discovery/backlog.yml`:

1. **Candidate Identified** (`candidate_identified`)
2. **Initial Research** (`initial_research`) — using local-language sources (German, French, Italian, Spanish, Norwegian, Russian, Georgian, Turkish, Persian, Japanese, etc.) in addition to English
3. **Source Verification** (`source_verification`) — national federations, alpine clubs, meteorological/avalanche services, peer-reviewed literature, certified guides
4. **Geographic & Technical Review** (`geographic_review`) — coordinate verification, terrain & snow-season assessment
5. **Editorial Drafting** (`editorial_drafting`)
6. **Review & Approval** (`review_approval`)
7. **Publication** (`published`) — independent publication per language (`en`, `de`, `fr`)
8. **Periodic Content Review** (`periodic_review`)

Candidates in `_data/discovery/backlog.yml` are transparently displayed as *Under Verification* in the Discovery Engine hub and are **never** published in `_destinations/` or on the interactive map until verified.

## 5. Maintainable Homepage Editorial Rotation

Homepage featured destinations are curated in `_data/discovery/featured_rotation.yml` (`featured_translation_ids`). Editors rotate `featured_translation_ids` seasonally (for example swapping in `next_cycle_translation_ids`) to maintain geographic, mountain-range, and established-versus-lesser-known diversity without arbitrary randomness.

## 6. Automated Validation

Run `python3 scripts/validate-editorial.py` to verify all destination `continent`, `classification`, `last_verified`, `verification_status`, coordinate bounds, and `_data/discovery/*.yml` integrity before every commit.
