# SKIMO Build, Deployment & Operations Guide

Local validation is the primary quality-control path. GitHub Actions deploys production to GitHub Pages and provides optional remote verification.

Companion guide: [LOCAL-DEVELOPMENT.md](LOCAL-DEVELOPMENT.md).

## 1. Required development tools

| Tool | Required for | Install (examples) |
| --- | --- | --- |
| Python 3.10+ | Validation scripts | System package / python.org |
| PyYAML | Editorial validator | `python3 -m pip install pyyaml` |
| Ruby 3.2+ | Jekyll | Linux: `ruby-full build-essential zlib1g-dev libssl-dev`; macOS: `brew install ruby`; Windows: RubyInstaller |
| Bundler | Gems | `gem install bundler` |
| Git | Source control | System package |
| Node.js (optional) | JS syntax (`node --check`) | nodejs.org / package manager |

The orchestrator detects the environment and prints install instructions when tools are missing. It never auto-installs packages.

## 2. Environment detection & dependency installation

```bash
# From repository root
bundle config set --local path 'vendor/bundle'
bundle install
python3 -m pip install pyyaml
```

Confirm tooling:

```bash
python scripts/validate_project.py
```

Stage **A. Environment checks** reports OS, shell, Python, Ruby, Bundler, Node (if any), PyYAML, and required paths.

## 3. Local development server

```bash
bundle exec jekyll serve --config _config.yml,_config_dev.yml
```

Serves `http://127.0.0.1:4000/` with drafts/future content enabled (`_config_dev.yml`).

## 4. Production build

Matches `https://skimo.info` / GitHub Pages production:

```bash
JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter
```

PowerShell:

```powershell
$env:JEKYLL_ENV = "production"
bundle exec jekyll build --strict_front_matter
```

Output: `_site/` (gitignored). Do not commit build artifacts.

## 5. Standard validation (essential)

```bash
python scripts/validate_project.py
```

Runs environment, editorial (`scripts/validate-editorial.py`), production Jekyll build, HTML, internal links, SEO/i18n, assets, JS/SCSS, accessibility subset, and source-integrity checks (`Gemfile.lock` by content hash).

- Nonzero exit ⇒ essential validation failed or blocked (e.g., Ruby missing).
- Optional tools missing ⇒ `skipped` / `blocked` with instructions — never silent.
- `--skip-build` alone ⇒ nonzero exit (incomplete essential build).
- `--skip-build --allow-skip-build` ⇒ may exit 0 but is labeled incomplete and is **not** release QA.

Local validation does **not** refresh federation feeds. CI runs `scripts/fetch-federation-feeds.py` before the Jekyll build.

### Commit packaging

Land these untracked deliverables together with related tracked changes in one commit:

- `scripts/validate_project.py`
- `scripts/git_safety_check.py`
- `scripts/test_validate_project.py`
- `docs/LOCAL-DEVELOPMENT.md`

## 6. Full validation (extended)

```bash
python scripts/validate_project.py --full
```

Adds sampled external link checks (non-fatal) and broader accessibility heuristics. Automated checks do **not** claim WCAG 2.2 AA compliance.

## 7. Git working-tree safety checks

```bash
python scripts/git_safety_check.py
```

Reviews the working tree for generated-path accidents, deploy-config edits, and secret-like patterns. It does **not** detect destructive Git commands (`reset --hard`, force-push, etc.). Optional hook:

```bash
python scripts/git_safety_check.py --install-hook
SKIP_SKIMO_GIT_SAFETY=1 git commit ...   # disable one commit
python scripts/git_safety_check.py --uninstall-hook
```

Hooks never auto-commit or auto-push.

## 8. Troubleshooting

| Issue | Resolution |
| --- | --- |
| Ruby / Bundler blocked | Install Ruby 3.2+ and Bundler; `bundle install` into `vendor/bundle` |
| PyYAML blocked | `python3 -m pip install pyyaml` |
| Editorial failures | Fix metadata; `python3 scripts/validate-editorial.py` |
| Liquid / front-matter build errors | Read Jekyll stderr; ensure `--strict_front_matter` clean |
| Broken internal links | Fix hrefs/assets; re-run validator after rebuild |
| External link warnings | Informational in `--full`; offline validation must still pass standard mode |
| Hook blocked unexpectedly | `SKIP_SKIMO_GIT_SAFETY=1` or `--no-verify`; uninstall if undesired |

## 9. GitHub Pages deployment

SKIMO remains compatible with **GitHub Actions Pages** (recommended) via `.github/workflows/jekyll.yml`:

1. Repository **Settings → Pages**: Source = **GitHub Actions**.
2. Custom domain `skimo.info` (`CNAME`) + **Enforce HTTPS** after DNS propagates.
3. DNS: apex `A`/`AAAA` to GitHub Pages; optional `www` CNAME to `<org>.github.io`.

### Workflow behavior (preserved)

| Trigger | Behavior |
| --- | --- |
| `push` to `main` | Editorial validate → federation feed refresh → Jekyll production build → deploy |
| `pull_request` to `main` | Same validation/build **without** deploy (artifact upload skipped) |
| `schedule` hourly (`0 * * * *`) | Rebuild to refresh `/feed/` federation headlines and publish `future: false` dated content |
| `workflow_dispatch` | Manual rebuild/deploy |

Deployment permissions stay least-privilege: workflow `contents: read`; build/deploy jobs grant `pages: write` + `id-token: write` only where needed. PR concurrency cancels superseded validation runs; production deploys are not cancelled mid-flight.

Classic branch-based GitHub Pages remains technically possible via the `github-pages` gem, but Actions Pages is the supported path.

## 10. GitHub Free considerations

This repository is **public** (`Alpinschool/skimo.info`).

| Capability | GitHub Free / public | Notes |
| --- | --- | --- |
| GitHub Pages (custom domain) | Works | No paid Pages plan required for public sites |
| GitHub-hosted Actions (`ubuntu-latest`) | Works for public repos | Public Actions usage is not billed like private-repo minutes |
| Local validation | Works offline (except optional `--full` external probes) | Primary QC path — no Actions dependency |
| Paid/larger runners | Not used | Do not add |
| Private-repo Actions minutes | N/A while public | If the repo becomes private, hourly schedules consume limited free minutes — prefer `workflow_dispatch` + local validation |

Routine content editing must succeed with only local tools. Actions is optional remote verification + deployment.

## 11. Configurable integrations (`_config.yml` & `_data/site/config.yml`)

No fake verification tokens, analytics IDs, or inactive third-party endpoints ship in production defaults. When ready:

- **Search Console / Bing:** `verification.google` / `verification.bing` in `_data/site/config.yml`
- **Analytics:** `analytics.provider` (`plausible` or `umami`) + `analytics.domain`; update privacy pages first
- **Contact / newsletter backend:** `contact_form.*` / `newsletter.*` in `_config.yml`; update privacy disclosures before activation

## 12. Pre-release QA checklist

Prefer:

```bash
python scripts/validate_project.py --full
```

Then confirm:

- Zero Liquid errors / strict front-matter failures
- Valid XML: `sitemap.xml`, `sitemap-*.xml`, `/{en,de,fr}/blog/feed.xml`
- Valid JSON: `/search.json`, `/{en,de,fr}/search.json`, JSON-LD blocks
- Canonical URLs under `https://skimo.info`
- `hreflang` targets exist (do not assume every page has translations)
- No broken internal links or missing local images
- Footer `© 2026 KavehRS.com` → `https://www.kavehrs.com/`
- Manual accessibility pass (keyboard, contrast, screen reader) — automated checks are heuristics only
