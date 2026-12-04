# Verified GPX Route Tracks (`assets/gpx/`)

SKIMO's Route Database and Interactive Global Map support direct `.gpx` downloads **strictly for verified tracks**.

## Editorial Policy

1. **Zero Fabricated Tracks**: Never synthesize, auto-generate, or copy unverified GPX tracks.
2. **Verification Requirements**: A GPX file may be committed to `assets/gpx/` only when:
   - Recorded on-site or derived from an openly licensed official alpine topographic source with explicit license permission.
   - Coordinates are verified in WGS84 (`EPSG:4326`) without stray telemetry spikes.
   - Attached to its route document (`_routes/<lang>/<slug>.md`) via:
     ```yaml
     gpx_file: "/assets/gpx/<route-slug>.gpx"
     gpx_verified: true
     ```
   - Validated by `python3 scripts/validate-editorial.py`.
3. **Safety Reminder**: Even verified GPX files represent a historical line under specific past snow/glacier conditions and never replace live avalanche forecasting, terrain assessment, or map-and-compass navigation.
