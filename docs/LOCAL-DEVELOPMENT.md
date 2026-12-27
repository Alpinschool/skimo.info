# SKIMO Local Development & Validation Guide

Local validation is the **primary** development and quality-control mechanism for SKIMO. GitHub Actions (`.github/workflows/jekyll.yml`) remains an optional remote verification and GitHub Pages deployment path.

## 1. Required tools

| Tool | Purpose | Notes |
| --- | --- | --- |
| Python 3.10+ | Editorial + project validation | `python` or `python3` |
| PyYAML | `scripts/validate-editorial.py` | `python3 -m pip install pyyaml` |
| Ruby 3.2+ | Jekyll builds | See platform install notes below |
| Bundler | Gem installation | `gem install bundler` |
| Git | Source control | Required |
| Node.js (optional) | `node --check` for JS syntax | Validation falls back to heuristics if absent |

The validator detects the current OS/shell and prints install hints when tools are missing. It never auto-installs dependencies.

### Platform install hints

- **Linux (Debian/Ubuntu):** `sudo apt install ruby-full build-essential zlib1g-dev libssl-dev` then `gem install bundler` (libssl-dev is needed to compile the `openssl` gem pulled in by `github-pages`)
- **macOS:** `brew install ruby` then `gem install bundler`
- **Windows:** Install Ruby 3.2+ from [RubyInstaller](https://rubyinstaller.org/), reopen the terminal, then `gem install bundler`

## 2. One-time dependency setup

From the repository root:

```bash
bundle config set --local path 'vendor/bundle'
bundle install
python3 -m pip install pyyaml
```

`vendor/bundle` is gitignored. Do not commit installed gems.

## 3. Local development server

```bash
bundle exec jekyll serve --config _config.yml,_config_dev.yml
```

Open `http://127.0.0.1:4000/`. Drafts and future-dated content are enabled via `_config_dev.yml`.

To preview editions that are switched off in production, and pages that are not published yet (Persian, Arabic):

```bash
bundle exec jekyll serve --config _config.yml,_config_preview.yml
python3 scripts/validate-site-seo.py --preview-editions
```

`_config_preview.yml` repeats the `exclude` list from `_config.yml` without the edition folders, because Jekyll replaces lists instead of merging them.

## 4. Production build (matches GitHub Pages)

```bash
JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter
```

Output lands in `_site/` (gitignored). On Windows PowerShell:

```powershell
$env:JEKYLL_ENV = "production"
bundle exec jekyll build --strict_front_matter
```

## 5. Standard validation (essential)

```bash
python scripts/validate_project.py
```

Equivalent: `python3 scripts/validate_project.py`

Stages:

1. Environment checks  
2. Editorial validation (`scripts/validate-editorial.py`)  
3. Jekyll production build (writes gitignored `_data/generated/asset_version.yml` from `git rev-parse HEAD` first)  
4. HTML validation  
5. Internal link validation  
6. SEO / i18n validation via `scripts/validate-site-seo.py` (JSON-LD, hreflang reciprocity, sitemaps, cache-busting, lazy maps)  
7. Asset validation  
8. JavaScript / SCSS checks  
9. Accessibility heuristics (standard subset)  
10. Source-tree integrity (validator must not dirty sources; asset_version.yml allowed)

Remote counterpart: `.github/workflows/quality-gates.yml` also runs html-proofer and Lighthouse CI (not required for the local standard suite).

Exit code `0` = essential checks passed. Exit code nonzero = fix essential failures/blocks before relying on CI.

Unavailable **optional** tools are reported as `skipped` / `blocked` and are not silently ignored. Missing Ruby/Bundler/gems **blocks** the essential Jekyll stage (nonzero exit).

## 6. Full validation (extended)

```bash
python scripts/validate_project.py --full
```

Adds:

- Sampled external HTTP(S) link probing (non-fatal; offline-safe when skipped)
- Broader accessibility heuristics (landmarks, heading skips, form labels)

Automated accessibility checks **do not** prove WCAG 2.2 AA compliance.

### Useful flags

```bash
# Incomplete run: reuses _site/ but exits nonzero unless explicitly acknowledged
python scripts/validate_project.py --skip-build
# Acknowledged incomplete run (exit 0 possible) — NOT release QA
python scripts/validate_project.py --skip-build --allow-skip-build
python scripts/validate_project.py --destination /tmp/skimo-site
```

`--skip-build` alone always fails essential validation (nonzero exit). Only
`--skip-build --allow-skip-build` may exit 0, and the result is labeled
**INCOMPLETE** / unsuitable for release-quality verification.

### Local validation vs GitHub Actions

| Step | Local `validate_project.py` | `.github/workflows/jekyll.yml` |
| --- | --- | --- |
| Editorial metadata | Yes (`validate-editorial.py`) | Yes |
| Federation feed refresh | No | Yes (`fetch-federation-feeds.py`, continue-on-error) |
| Production Jekyll build | Yes (unless skipped as above) | Yes (`jekyll-build-pages`) |
| HTML / link / SEO / asset / a11y suite | Yes | No (build success only) |
| Deploy to GitHub Pages | No | Yes (non-PR only) |

## 7. Git working-tree safety checks (optional)

Manual review before commit:

```bash
python scripts/git_safety_check.py
```

This inspects the working tree (generated paths, deploy/CI edits, secret-like
patterns, large change sets). It does **not** detect destructive Git commands
such as `git reset --hard` or `git push --force`.

Optional pre-commit hook (easy to disable; does not auto-commit):

```bash
python scripts/git_safety_check.py --install-hook
# skip one commit:
SKIP_SKIMO_GIT_SAFETY=1 git commit ...
# or:
git commit --no-verify ...
# remove hook:
python scripts/git_safety_check.py --uninstall-hook
```

## 8. Commit packaging (avoid partial commits)

When landing the local-first validation work, include **all** of these paths in
the same commit (do not commit docs/workflow references without the scripts):

- `scripts/validate_project.py`
- `scripts/git_safety_check.py`
- `scripts/test_validate_project.py`
- `docs/LOCAL-DEVELOPMENT.md`
- related tracked updates (`.github/workflows/jekyll.yml`, `docs/DEPLOYMENT.md`,
  `README.md`, `SKIMO_MASTER_PROMPT.txt`, changelog, PR template, hooks, etc.)

This task does not stage or commit files; humans must add all four untracked
deliverables explicitly.

## 9. Cursor rules & hooks

- Rule: `.cursor/rules/skimo-master-prompt-maintenance.mdc`
- Hooks: `.cursor/hooks.json` → `.cursor/hooks/check-master-prompt-sync.py`
- Hooks are read-only against the repo, fail open, and never silently edit `SKIMO_MASTER_PROMPT.txt`
- Manual inspection: `python3 .cursor/hooks/check-master-prompt-sync.py --check`

## 10. Troubleshooting

| Symptom | What to do |
| --- | --- |
| `Ruby: not found` | Install Ruby 3.2+ for your OS; reopen terminal |
| `bundle check` fails | `bundle config set --local path 'vendor/bundle' && bundle install` |
| PyYAML missing | `python3 -m pip install pyyaml` |
| Editorial errors | Fix front matter / IDs; re-run `python3 scripts/validate-editorial.py` |
| Build output missing | Run a production build or omit `--skip-build` |
| External link warnings | Expected offline or with flaky hosts; not essential failures |
| Permission / path issues on Windows | Use `python` + PowerShell env vars; avoid Bash-only syntax |

See also: [DEPLOYMENT.md](DEPLOYMENT.md) for GitHub Pages, DNS, and GitHub Free considerations.
