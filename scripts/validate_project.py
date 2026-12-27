#!/usr/bin/env python3
"""
SKIMO local-first project validation orchestrator.

Primary quality-control entry point for local development. GitHub Actions remain
an optional remote verification and deployment mechanism — routine editing must
not depend on them.

Usage:
    python scripts/validate_project.py           # standard (essential) mode
    python scripts/validate_project.py --full    # extended / optional checks
    python3 scripts/validate_project.py --help

Design constraints:
- Portable across Windows, macOS, and Linux (pathlib + subprocess lists).
- Standard library preferred; PyYAML only required for editorial validation.
- Never modifies tracked source files.
- Never auto-installs dependencies.
- Never silently skips a check (reports passed / failed / skipped / blocked).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Iterable, Optional
from urllib.error import HTTPError
from urllib.parse import unquote, urlparse
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editions import codes, load_editions, published  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR_NAME = "_site"
PRODUCTION_URL = "https://skimo.info"
EDITIONS = published(load_editions())
VALID_LANGS = tuple(codes(EDITIONS))
ASSET_WARN_BYTES = 500 * 1024
ASSET_FAIL_BYTES = 2 * 1024 * 1024
EXTERNAL_LINK_TIMEOUT = 8
EXTERNAL_LINK_SAMPLE_LIMIT = 40
# Compare these paths by content hash (not mtime) during source-integrity checks.
CONTENT_HASHED_PATHS = frozenset({"Gemfile.lock"})

REQUIRED_FILES = (
    "_config.yml",
    "_config_dev.yml",
    "Gemfile",
    "Gemfile.lock",
    "CNAME",
    "robots.txt",
    "llms.txt",
    "index.md",
    "sitemap.xml",
    "search.json",
    "scripts/validate-editorial.py",
    "scripts/validate-site-seo.py",
    "scripts/validate-llms-txt.py",
)

REQUIRED_DIRS = (
    "_layouts",
    "_includes",
    "_data",
    "_sass",
    "assets",
    "assets/css",
    "assets/js",
    "assets/images",
    "en",
    "de",
    "fr",
    "_posts",
    "_destinations",
    "_routes",
)

@dataclass
class CheckResult:
    name: str
    status: str  # passed | failed | skipped | blocked | warned
    essential: bool
    detail: str = ""
    messages: list[str] = field(default_factory=list)

    @property
    def ok_for_exit(self) -> bool:
        if self.status in ("passed", "skipped", "warned"):
            return True
        if self.status == "blocked":
            return not self.essential
        return False  # failed


class Report:
    def __init__(self) -> None:
        self.results: list[CheckResult] = []

    def add(self, result: CheckResult) -> CheckResult:
        self.results.append(result)
        return result

    def summary_counts(self) -> dict[str, int]:
        counts = {"passed": 0, "failed": 0, "skipped": 0, "blocked": 0, "warned": 0}
        for r in self.results:
            counts[r.status] = counts.get(r.status, 0) + 1
        return counts

    def essential_failed(self) -> bool:
        return any(not r.ok_for_exit and r.essential for r in self.results)


def which(cmd: str) -> Optional[str]:
    return shutil.which(cmd)


def run_cmd(
    args: list[str],
    *,
    cwd: Optional[Path] = None,
    env: Optional[dict[str, str]] = None,
    timeout: Optional[int] = None,
) -> subprocess.CompletedProcess[str]:
    merged = os.environ.copy()
    if env:
        merged.update(env)
    return subprocess.run(
        args,
        cwd=str(cwd or ROOT),
        env=merged,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
        shell=False,
    )


def print_stage(title: str, body: str = "") -> None:
    print()
    print("=" * 72)
    print(title)
    if body:
        print(body)
    print("=" * 72)


def print_result(result: CheckResult) -> None:
    tag = result.status.upper()
    essential = "essential" if result.essential else "optional"
    print(f"[{tag}] ({essential}) {result.name}")
    if result.detail:
        print(f"  {result.detail}")
    for msg in result.messages[:40]:
        print(f"  - {msg}")
    if len(result.messages) > 40:
        print(f"  - … {len(result.messages) - 40} more")


def tool_install_hint(tool: str) -> str:
    system = platform.system().lower()
    hints = {
        "ruby": {
            "windows": "Install Ruby 3.2+ from https://rubyinstaller.org/ then reopen your terminal.",
            "darwin": "Install via Homebrew: brew install ruby",
            "linux": "Install via your package manager, e.g. sudo apt install ruby-full build-essential zlib1g-dev",
        },
        "bundler": {
            "windows": "gem install bundler",
            "darwin": "gem install bundler",
            "linux": "gem install bundler",
        },
        "pyyaml": {
            "windows": "python -m pip install pyyaml",
            "darwin": "python3 -m pip install pyyaml",
            "linux": "python3 -m pip install pyyaml",
        },
        "node": {
            "windows": "Install Node.js LTS from https://nodejs.org/",
            "darwin": "brew install node",
            "linux": "Install Node.js via your package manager or https://nodejs.org/",
        },
    }
    family = "windows" if system.startswith("win") else "darwin" if system == "darwin" else "linux"
    return hints.get(tool, {}).get(family, f"Install '{tool}' for your platform.")


# ---------------------------------------------------------------------------
# A. Environment
# ---------------------------------------------------------------------------


def check_environment(report: Report) -> dict[str, Any]:
    print_stage(
        "A. Environment checks",
        "Detect OS, shell, Ruby/Bundler/Python, project files, and directories.",
    )
    info: dict[str, Any] = {
        "os": platform.platform(),
        "system": platform.system(),
        "python": sys.version.split()[0],
        "python_executable": sys.executable,
        "shell": os.environ.get("SHELL") or os.environ.get("COMSPEC") or "unknown",
        "ruby": None,
        "bundler": None,
        "node": None,
        "pyyaml": False,
        "jekyll_ready": False,
    }

    messages = [
        f"OS: {info['os']}",
        f"Shell: {info['shell']}",
        f"Python: {info['python']} ({info['python_executable']})",
    ]

    ruby = which("ruby")
    if ruby:
        proc = run_cmd([ruby, "-v"])
        info["ruby"] = (proc.stdout or proc.stderr).strip()
        messages.append(f"Ruby: {info['ruby']}")
    else:
        messages.append("Ruby: not found — " + tool_install_hint("ruby"))

    bundler = which("bundle") or which("bundler")
    if bundler:
        proc = run_cmd([bundler, "-v"])
        info["bundler"] = (proc.stdout or proc.stderr).strip()
        messages.append(f"Bundler: {info['bundler']}")
    else:
        messages.append("Bundler: not found — " + tool_install_hint("bundler"))

    node = which("node")
    if node:
        proc = run_cmd([node, "-v"])
        info["node"] = (proc.stdout or proc.stderr).strip()
        messages.append(f"Node.js: {info['node']} (optional)")
    else:
        messages.append("Node.js: not found (optional for JS syntax checks)")

    try:
        import yaml  # noqa: F401

        info["pyyaml"] = True
        messages.append("PyYAML: available")
    except ImportError:
        messages.append("PyYAML: missing — " + tool_install_hint("pyyaml"))

    missing_files = [p for p in REQUIRED_FILES if not (ROOT / p).is_file()]
    missing_dirs = [p for p in REQUIRED_DIRS if not (ROOT / p).is_dir()]
    if missing_files:
        messages.append("Missing required files: " + ", ".join(missing_files))
    if missing_dirs:
        messages.append("Missing required directories: " + ", ".join(missing_dirs))

    gems_ok = False
    if bundler and (ROOT / "Gemfile").is_file():
        # Detect whether github-pages / jekyll is installable or already present.
        check = run_cmd(
            [bundler, "check"],
            cwd=ROOT,
            timeout=60,
        )
        if check.returncode == 0:
            gems_ok = True
            messages.append("Bundler dependencies: installed (bundle check OK)")
        else:
            messages.append(
                "Bundler dependencies: not installed. Run: "
                "bundle config set --local path 'vendor/bundle' && bundle install"
            )
            # Still note if jekyll executable exists somewhere.
            if which("jekyll"):
                messages.append("System jekyll found, but project Gemfile gems are preferred.")
    info["jekyll_ready"] = bool(ruby and bundler and gems_ok)

    status = "passed"
    if missing_files or missing_dirs:
        status = "failed"
    elif not ruby or not bundler:
        status = "blocked"
        messages.append(
            "Jekyll production build will be blocked until Ruby and Bundler are available."
        )
    elif not gems_ok:
        status = "blocked"
    elif not info["pyyaml"]:
        status = "blocked"
        messages.append("Editorial validation will be blocked until PyYAML is available.")

    report.add(
        CheckResult(
            name="Environment readiness",
            status=status,
            essential=True,
            detail="Project tooling and required repository structure",
            messages=messages,
        )
    )
    print_result(report.results[-1])
    return info


# ---------------------------------------------------------------------------
# B. Editorial validation
# ---------------------------------------------------------------------------


def check_editorial(report: Report, env_info: dict[str, Any]) -> None:
    print_stage(
        "B. Editorial validation",
        "Reuses scripts/validate-editorial.py (front matter, IDs, geo, GPX, forbidden domains).",
    )
    script = ROOT / "scripts" / "validate-editorial.py"
    if not script.is_file():
        report.add(
            CheckResult(
                name="Editorial validation",
                status="failed",
                essential=True,
                detail="scripts/validate-editorial.py is missing",
            )
        )
        print_result(report.results[-1])
        return

    if not env_info.get("pyyaml"):
        report.add(
            CheckResult(
                name="Editorial validation",
                status="blocked",
                essential=True,
                detail="PyYAML is required",
                messages=[tool_install_hint("pyyaml")],
            )
        )
        print_result(report.results[-1])
        return

    proc = run_cmd([sys.executable, str(script)], cwd=ROOT, timeout=180)
    combined = ((proc.stdout or "") + (proc.stderr or "")).strip()
    lines = [ln for ln in combined.splitlines() if ln.strip()]
    if proc.returncode == 0:
        report.add(
            CheckResult(
                name="Editorial validation",
                status="passed",
                essential=True,
                detail=lines[-1] if lines else "Editorial validation passed",
                messages=lines[:8],
            )
        )
    else:
        errors = [ln for ln in lines if "ERROR" in ln or "error" in ln.lower()]
        report.add(
            CheckResult(
                name="Editorial validation",
                status="failed",
                essential=True,
                detail=f"validate-editorial.py exited with code {proc.returncode}",
                messages=errors[:40] or lines[-20:],
            )
        )
    print_result(report.results[-1])


# ---------------------------------------------------------------------------
# B2. llms.txt validation (supplementary AI discovery aid)
# ---------------------------------------------------------------------------


def check_llms_txt(report: Report) -> None:
    print_stage(
        "B2. llms.txt validation",
        "Reuses scripts/validate-llms-txt.py (entity facts vs config, hub URLs, no invented legal fields).",
    )
    script = ROOT / "scripts" / "validate-llms-txt.py"
    if not script.is_file():
        report.add(
            CheckResult(
                name="llms.txt validation",
                status="failed",
                essential=True,
                detail="scripts/validate-llms-txt.py is missing",
            )
        )
        print_result(report.results[-1])
        return

    proc = run_cmd([sys.executable, str(script)], cwd=ROOT, timeout=60)
    combined = ((proc.stdout or "") + (proc.stderr or "")).strip()
    lines = [ln for ln in combined.splitlines() if ln.strip()]
    if proc.returncode == 0:
        report.add(
            CheckResult(
                name="llms.txt validation",
                status="passed",
                essential=True,
                detail=lines[-1] if lines else "llms.txt validation passed",
                messages=lines[:8],
            )
        )
    else:
        report.add(
            CheckResult(
                name="llms.txt validation",
                status="failed",
                essential=True,
                detail=f"validate-llms-txt.py exited with code {proc.returncode}",
                messages=lines[:40],
            )
        )
    print_result(report.results[-1])


# ---------------------------------------------------------------------------
# C. Jekyll production build
# ---------------------------------------------------------------------------


def resolve_site_dir(preferred: Optional[Path] = None) -> Path:
    if preferred:
        return preferred
    return ROOT / SITE_DIR_NAME


def write_local_asset_version() -> Optional[str]:
    """Write gitignored commit-SHA asset version used by layouts and SEO gates.

    Mirrors CI (`.github/workflows/jekyll.yml` / `quality-gates.yml`) so local
    production builds emit the same `?v=<12-char-sha>` cache-busting pattern.
    Returns the SHA prefix written, or None when git is unavailable.
    """
    git = which("git")
    if not git:
        return None
    proc = run_cmd([git, "rev-parse", "HEAD"], cwd=ROOT, timeout=30)
    if proc.returncode != 0:
        return None
    sha = (proc.stdout or "").strip()
    if not sha:
        return None
    short = sha[:12]
    out_dir = ROOT / "_data" / "generated"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "asset_version.yml").write_text(f'sha: "{short}"\n', encoding="utf-8")
    return short


def check_jekyll_build(report: Report, env_info: dict[str, Any], site_dir: Path) -> bool:
    print_stage(
        "C. Jekyll production build",
        "JEKYLL_ENV=production bundle exec jekyll build --strict_front_matter",
    )
    if not env_info.get("ruby"):
        report.add(
            CheckResult(
                name="Jekyll production build",
                status="blocked",
                essential=True,
                detail="Ruby is not available",
                messages=[tool_install_hint("ruby")],
            )
        )
        print_result(report.results[-1])
        return False

    bundler = which("bundle") or which("bundler")
    if not bundler:
        report.add(
            CheckResult(
                name="Jekyll production build",
                status="blocked",
                essential=True,
                detail="Bundler is not available",
                messages=[tool_install_hint("bundler")],
            )
        )
        print_result(report.results[-1])
        return False

    if not env_info.get("jekyll_ready"):
        report.add(
            CheckResult(
                name="Jekyll production build",
                status="blocked",
                essential=True,
                detail="Project gems are not installed",
                messages=[
                    "From the repository root run:",
                    "  bundle config set --local path 'vendor/bundle'",
                    "  bundle install",
                    "Then re-run: python scripts/validate_project.py",
                ],
            )
        )
        print_result(report.results[-1])
        return False

    asset_sha = write_local_asset_version()
    if asset_sha:
        print(f"  Wrote _data/generated/asset_version.yml (sha: {asset_sha})")
    else:
        print("  WARN: could not write commit-SHA asset_version.yml; layouts fall back to 'dev'")

    site_dir.mkdir(parents=True, exist_ok=True)
    proc = run_cmd(
        [
            bundler,
            "exec",
            "jekyll",
            "build",
            "--strict_front_matter",
            "--destination",
            str(site_dir),
        ],
        cwd=ROOT,
        env={"JEKYLL_ENV": "production"},
        timeout=600,
    )
    out = ((proc.stdout or "") + (proc.stderr or "")).strip()
    lines = [ln for ln in out.splitlines() if ln.strip()]
    warnings = [ln for ln in lines if re.search(r"warning", ln, re.I)]
    if proc.returncode != 0:
        report.add(
            CheckResult(
                name="Jekyll production build",
                status="failed",
                essential=True,
                detail=f"jekyll build failed (exit {proc.returncode})",
                messages=lines[-40:],
            )
        )
        print_result(report.results[-1])
        return False

    html_count = len(list(site_dir.rglob("*.html")))
    detail = f"Build succeeded → {site_dir} ({html_count} HTML files)"
    status = "warned" if warnings else "passed"
    report.add(
        CheckResult(
            name="Jekyll production build",
            status=status,
            essential=True,
            detail=detail,
            messages=(warnings[:20] if warnings else lines[-8:]),
        )
    )
    print_result(report.results[-1])
    return True


# ---------------------------------------------------------------------------
# HTML helpers
# ---------------------------------------------------------------------------


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title: Optional[str] = None
        self._in_title = False
        self.lang: Optional[str] = None
        self.canonical: Optional[str] = None
        self.description: Optional[str] = None
        self.hreflangs: list[tuple[str, str]] = []
        self.og: dict[str, str] = {}
        self.json_ld: list[str] = []
        self.ids: list[str] = []
        self.headings: list[tuple[int, str]] = []
        self.images: list[dict[str, Any]] = []
        self.links: list[dict[str, str]] = []
        self.scripts: list[str] = []
        self.stylesheets: list[str] = []
        self.landmarks: set[str] = set()
        self.forms: list[dict[str, Any]] = []
        self._current_form: Optional[dict[str, Any]] = None
        self._capture_jsonld = False
        self._jsonld_chunks: list[str] = []
        self._heading_level: Optional[int] = None
        self._heading_chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        ad = {k: (v or "") for k, v in attrs}
        if tag == "html" and ad.get("lang"):
            self.lang = ad["lang"]
        if tag == "title":
            self._in_title = True
        if tag == "meta":
            name = ad.get("name", "").lower()
            prop = ad.get("property", "").lower()
            if name == "description":
                self.description = ad.get("content", "")
            if prop.startswith("og:"):
                self.og[prop] = ad.get("content", "")
        if tag == "link":
            rel = ad.get("rel", "").lower()
            href = ad.get("href", "")
            if "canonical" in rel.split():
                self.canonical = href
            if "stylesheet" in rel.split() and href:
                self.stylesheets.append(href)
            if ad.get("hreflang") and href:
                self.hreflangs.append((ad["hreflang"], href))
            if "alternate" in rel.split() and ad.get("type", "").endswith("xml") and href:
                self.links.append({"href": href, "rel": rel, "tag": "link"})
        if "id" in ad and ad["id"]:
            self.ids.append(ad["id"])
        if tag in {"header", "nav", "main", "footer", "aside", "form"}:
            self.landmarks.add(tag)
        if tag == "img":
            self.images.append(
                {
                    "src": ad.get("src", ""),
                    "alt": ad["alt"] if "alt" in ad else None,
                    "width": ad.get("width", ""),
                    "height": ad.get("height", ""),
                }
            )
        if tag == "a" and ad.get("href"):
            self.links.append({"href": ad["href"], "tag": "a"})
        if tag == "script":
            src = ad.get("src", "")
            if src:
                self.scripts.append(src)
            if ad.get("type", "").lower() == "application/ld+json":
                self._capture_jsonld = True
                self._jsonld_chunks = []
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._heading_level = int(tag[1])
            self._heading_chunks = []
        if tag == "form":
            self._current_form = {"inputs": [], "labels": []}
            self.forms.append(self._current_form)
        if self._current_form is not None:
            if tag == "label":
                self._current_form["labels"].append(ad.get("for", ""))
            if tag in {"input", "select", "textarea"}:
                itype = ad.get("type", "text").lower()
                if itype not in {"hidden", "submit", "button", "image", "reset"}:
                    self._current_form["inputs"].append(
                        {"id": ad.get("id", ""), "name": ad.get("name", ""), "type": itype}
                    )

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        if tag == "script" and self._capture_jsonld:
            self.json_ld.append("".join(self._jsonld_chunks).strip())
            self._capture_jsonld = False
            self._jsonld_chunks = []
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"} and self._heading_level:
            text = re.sub(r"\s+", " ", "".join(self._heading_chunks)).strip()
            self.headings.append((self._heading_level, text))
            self._heading_level = None
            self._heading_chunks = []
        if tag == "form":
            self._current_form = None

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title = (self.title or "") + data
        if self._capture_jsonld:
            self._jsonld_chunks.append(data)
        if self._heading_level is not None:
            self._heading_chunks.append(data)


def iter_html_files(site_dir: Path) -> Iterable[Path]:
    for path in sorted(site_dir.rglob("*.html")):
        if path.is_file():
            yield path


def site_url_to_path(site_dir: Path, url: str) -> Optional[Path]:
    """Map an internal site URL/path to a file under site_dir."""
    if not url or url.startswith("#") or url.startswith("mailto:") or url.startswith("tel:"):
        return None
    parsed = urlparse(url)
    if parsed.scheme in {"http", "https"}:
        host = parsed.netloc.lower()
        if host and host not in {"skimo.info", "www.skimo.info"}:
            return None  # external
        path = parsed.path or "/"
    elif parsed.scheme and parsed.scheme not in {"", "file"}:
        return None
    else:
        path = parsed.path or url.split("#", 1)[0].split("?", 1)[0]

    path = unquote(path)
    if not path.startswith("/"):
        # relative — caller should resolve
        return None

    rel = path.lstrip("/")
    candidates = []
    if rel:
        candidates.append(site_dir / rel)
        if not rel.endswith("/") and not Path(rel).suffix:
            candidates.append(site_dir / (rel + ".html"))
            candidates.append(site_dir / rel / "index.html")
        if rel.endswith("/"):
            candidates.append(site_dir / rel / "index.html")
    else:
        candidates.append(site_dir / "index.html")

    for cand in candidates:
        if cand.is_file():
            return cand
    return None


def resolve_relative(page_path: Path, site_dir: Path, href: str) -> tuple[str, Optional[Path]]:
    """Return (kind, path) where kind is internal-file|internal-missing|external|skip."""
    if not href or href.startswith("data:") or href.startswith("javascript:"):
        return "skip", None
    if href.startswith("#"):
        return "anchor", None
    if href.startswith("mailto:") or href.startswith("tel:"):
        return "skip", None

    parsed = urlparse(href)
    if parsed.scheme in {"http", "https"}:
        host = parsed.netloc.lower()
        if host in {"skimo.info", "www.skimo.info"}:
            mapped = site_url_to_path(site_dir, href)
            return ("internal-file", mapped) if mapped else ("internal-missing", None)
        return "external", None

    # Root-relative
    if href.startswith("/"):
        mapped = site_url_to_path(site_dir, href)
        return ("internal-file", mapped) if mapped else ("internal-missing", None)

    # Page-relative
    base = page_path.parent
    clean = href.split("#", 1)[0].split("?", 1)[0]
    if not clean:
        return "anchor", None
    target = (base / clean).resolve()
    try:
        target.relative_to(site_dir.resolve())
    except ValueError:
        return "internal-missing", None
    if target.is_file():
        return "internal-file", target
    if target.is_dir() and (target / "index.html").is_file():
        return "internal-file", target / "index.html"
    if not target.suffix and (Path(str(target) + ".html")).is_file():
        return "internal-file", Path(str(target) + ".html")
    return "internal-missing", None


def parse_page(path: Path) -> PageParser:
    parser = PageParser()
    text = path.read_text(encoding="utf-8", errors="replace")
    parser.feed(text)
    parser.close()
    return parser


def is_redirect_stub(parsed: PageParser, raw_hint: str = "") -> bool:
    title = (parsed.title or "").lower()
    if "redirecting" in title:
        return True
    if "http-equiv=\"refresh\"" in raw_hint.lower() and "<main" not in raw_hint.lower():
        return True
    return False


# ---------------------------------------------------------------------------
# D–I. Post-build validations
# ---------------------------------------------------------------------------


def check_html_structure(report: Report, site_dir: Path) -> dict[Path, PageParser]:
    print_stage(
        "D. HTML validation",
        "Titles, descriptions, lang, canonicals, duplicate IDs, image alts (stdlib HTML parser).",
    )
    if not site_dir.is_dir():
        report.add(
            CheckResult(
                name="HTML validation",
                status="blocked",
                essential=True,
                detail=f"Build output not found: {site_dir}",
            )
        )
        print_result(report.results[-1])
        return {}

    pages: dict[Path, PageParser] = {}
    errors: list[str] = []
    warnings: list[str] = []
    checked = 0

    for html_path in iter_html_files(site_dir):
        rel = html_path.relative_to(site_dir).as_posix()
        try:
            raw = html_path.read_text(encoding="utf-8", errors="replace")
            parsed = parse_page(html_path)
        except Exception as exc:
            errors.append(f"{rel}: HTML parse error: {exc}")
            continue
        pages[html_path] = parsed
        checked += 1
        redirect = is_redirect_stub(parsed, raw)

        if not parsed.title or not parsed.title.strip():
            errors.append(f"{rel}: missing <title>")
        if (
            not redirect
            and "404" not in rel
            and (parsed.description is None or not str(parsed.description or "").strip())
        ):
            warnings.append(f"{rel}: missing meta description")
        if not parsed.lang:
            errors.append(f"{rel}: missing <html lang>")
        if not parsed.canonical and "404" not in rel:
            errors.append(f"{rel}: missing canonical link")
        elif parsed.canonical and not redirect:
            if not parsed.canonical.startswith(PRODUCTION_URL) and "404" not in rel:
                # Local absolute_url in production build should be https://skimo.info
                if parsed.canonical.startswith("http"):
                    errors.append(f"{rel}: canonical is not under {PRODUCTION_URL}: {parsed.canonical}")

        if redirect:
            continue

        id_counts: dict[str, int] = {}
        for i in parsed.ids:
            id_counts[i] = id_counts.get(i, 0) + 1
        for i, count in id_counts.items():
            if count > 1:
                errors.append(f"{rel}: duplicate id '{i}' ({count} times)")

        for img in parsed.images:
            if img.get("alt") is None:
                errors.append(f"{rel}: <img> missing alt attribute (src={img.get('src')})")

    status = "failed" if errors else ("warned" if warnings else "passed")
    report.add(
        CheckResult(
            name="HTML validation",
            status=status,
            essential=True,
            detail=f"Inspected {checked} HTML files",
            messages=errors[:30] + [f"WARN: {w}" for w in warnings[:15]],
        )
    )
    print_result(report.results[-1])
    return pages


def check_internal_links(
    report: Report,
    site_dir: Path,
    pages: dict[Path, PageParser],
    *,
    full: bool,
) -> list[str]:
    print_stage(
        "E. Internal link validation",
        "Page, asset, CSS/JS, image, anchor, and language-switcher destinations. "
        "External link probing is optional (--full).",
    )
    if not pages:
        report.add(
            CheckResult(
                name="Internal link validation",
                status="blocked",
                essential=True,
                detail="No parsed HTML pages available (build missing?)",
            )
        )
        print_result(report.results[-1])
        return []

    missing: list[str] = []
    external: list[str] = []
    anchors_checked = 0
    anchors_missing: list[str] = []

    for html_path, parsed in pages.items():
        rel = html_path.relative_to(site_dir).as_posix()
        id_set = set(parsed.ids)
        hrefs = [l["href"] for l in parsed.links] + parsed.scripts + parsed.stylesheets
        hrefs += [img.get("src", "") for img in parsed.images]

        for href in hrefs:
            if not href:
                continue
            if href.startswith("#"):
                anchors_checked += 1
                aid = href[1:]
                if aid and aid not in id_set:
                    anchors_missing.append(f"{rel}: missing anchor #{aid}")
                continue

            kind, _target = resolve_relative(html_path, site_dir, href)
            if kind == "internal-missing":
                missing.append(f"{rel}: broken internal reference → {href}")
            elif kind == "external":
                external.append(href)
            elif kind == "anchor":
                # href had only query or empty path after strip — treat as page self
                continue

            # Fragment on internal URL
            if "#" in href and kind.startswith("internal"):
                frag = href.split("#", 1)[1]
                if frag and kind == "internal-file" and _target is not None:
                    anchors_checked += 1
                    try:
                        target_parsed = pages.get(_target) or parse_page(_target)
                        if frag not in set(target_parsed.ids):
                            anchors_missing.append(
                                f"{rel}: missing anchor #{frag} in {_target.relative_to(site_dir).as_posix()}"
                            )
                    except Exception:
                        pass

    messages = missing[:40]
    if anchors_missing:
        messages.extend(anchors_missing[:20])

    status = "failed" if missing else ("warned" if anchors_missing else "passed")
    report.add(
        CheckResult(
            name="Internal link validation",
            status=status,
            essential=True,
            detail=(
                f"{len(missing)} broken internal refs; "
                f"{len(anchors_missing)} missing anchors; "
                f"{len(set(external))} unique external URLs observed"
            ),
            messages=messages,
        )
    )
    print_result(report.results[-1])

    # Optional external checks (full mode only)
    if full:
        print_stage(
            "E2. External link sampling (--full)",
            "Probes a limited sample of unique external URLs. Failures are non-fatal.",
        )
        unique_ext = sorted(set(external))
        sample = unique_ext[:EXTERNAL_LINK_SAMPLE_LIMIT]
        if not sample:
            report.add(
                CheckResult(
                    name="External link sampling",
                    status="skipped",
                    essential=False,
                    detail="No external http(s) links found in built HTML",
                )
            )
        else:
            failures: list[str] = []
            ok = 0
            for url in sample:
                try:
                    req = Request(url, method="HEAD", headers={"User-Agent": "SKIMO-validate/1.0"})
                    with urlopen(req, timeout=EXTERNAL_LINK_TIMEOUT) as resp:
                        code = getattr(resp, "status", 200)
                        if int(code) >= 400:
                            failures.append(f"{url} → HTTP {code}")
                        else:
                            ok += 1
                except HTTPError as exc:
                    # Some hosts reject HEAD; try GET lightly
                    if exc.code in {405, 403, 401}:
                        try:
                            req = Request(url, method="GET", headers={"User-Agent": "SKIMO-validate/1.0"})
                            with urlopen(req, timeout=EXTERNAL_LINK_TIMEOUT) as resp:
                                ok += 1
                        except Exception as exc2:
                            failures.append(f"{url} → {exc2}")
                    else:
                        failures.append(f"{url} → HTTP {exc.code}")
                except Exception as exc:
                    failures.append(f"{url} → {exc}")
            report.add(
                CheckResult(
                    name="External link sampling",
                    status="warned" if failures else "passed",
                    essential=False,
                    detail=f"Checked {len(sample)}/{len(unique_ext)} external URLs ({ok} OK)",
                    messages=failures[:20],
                )
            )
        print_result(report.results[-1])
    else:
        report.add(
            CheckResult(
                name="External link sampling",
                status="skipped",
                essential=False,
                detail="Skipped in standard mode (use --full to enable). Offline validation must not fail on external sites.",
            )
        )
        print_result(report.results[-1])

    return external


def check_seo_i18n(report: Report, site_dir: Path, pages: dict[Path, PageParser]) -> None:
    print_stage(
        "F. SEO and internationalization validation",
        "Reuses scripts/validate-site-seo.py (JSON-LD, hreflang reciprocity, "
        "sitemaps, commit-SHA cache-busting, lazy maps) plus robots/feed sanity.",
    )
    if not pages:
        report.add(
            CheckResult(
                name="SEO / i18n validation",
                status="blocked",
                essential=True,
                detail="No parsed HTML pages available",
            )
        )
        print_result(report.results[-1])
        return

    errors: list[str] = []
    warnings: list[str] = []
    messages: list[str] = []

    # Lightweight source robots / feed sanity (not duplicated in validate-site-seo.py).
    robots_src = ROOT / "robots.txt"
    if not robots_src.is_file():
        errors.append("robots.txt missing from repository")
    else:
        robots_text = robots_src.read_text(encoding="utf-8", errors="replace")
        if "sitemap:" not in robots_text.lower():
            errors.append("robots.txt does not reference a sitemap")
        if PRODUCTION_URL not in robots_text and "skimo.info" not in robots_text:
            warnings.append("robots.txt does not mention skimo.info")

    for lang in codes([entry for entry in EDITIONS if entry.get("has_journal")]):
        feed = site_dir / lang / "blog" / "feed.xml"
        if not feed.is_file():
            alt = list((site_dir / lang).rglob("feed.xml")) if (site_dir / lang).is_dir() else []
            if not alt:
                warnings.append(f"No Atom/RSS feed found under /{lang}/")

    for html_path, parsed in pages.items():
        rel = html_path.relative_to(site_dir).as_posix()
        if is_redirect_stub(parsed):
            continue
        if parsed.og and not parsed.og.get("og:title"):
            warnings.append(f"{rel}: missing og:title")
        parts = rel.split("/")
        if parts and parts[0] in VALID_LANGS and parsed.lang:
            if parsed.lang.lower() != parts[0] and not parsed.lang.lower().startswith(parts[0]):
                warnings.append(
                    f"{rel}: html lang '{parsed.lang}' differs from path language '{parts[0]}'"
                )

    detail = "SEO / i18n checks"
    seo_script = ROOT / "scripts" / "validate-site-seo.py"
    if not seo_script.is_file():
        errors.append("scripts/validate-site-seo.py is missing")
        detail = "scripts/validate-site-seo.py is missing"
    else:
        proc = run_cmd(
            [sys.executable, str(seo_script), "--site-dir", str(site_dir)],
            cwd=ROOT,
            timeout=300,
        )
        combined = ((proc.stdout or "") + (proc.stderr or "")).strip()
        lines = [ln for ln in combined.splitlines() if ln.strip()]
        messages.extend(lines[:12])
        if proc.returncode != 0:
            seo_errors = [ln for ln in lines if "ERROR" in ln or ln.startswith("  ")]
            errors.extend(seo_errors[:40] or lines[-20:])
            detail = f"validate-site-seo.py exited with code {proc.returncode}"
        else:
            detail = lines[-1] if lines else "validate-site-seo.py passed"

    if errors and "validate-site-seo.py" not in detail:
        detail = f"{len(errors)} SEO/i18n issue(s); robots/feed sanity + site SEO gate"
    elif warnings and not errors:
        detail = f"{detail}; {len(warnings)} warning(s)"

    status = "failed" if errors else ("warned" if warnings else "passed")
    report.add(
        CheckResult(
            name="SEO / i18n validation",
            status=status,
            essential=True,
            detail=detail,
            messages=messages[:12] + errors[:30] + [f"WARN: {w}" for w in warnings[:20]],
        )
    )
    print_result(report.results[-1])


def check_assets(report: Report, site_dir: Path, pages: dict[Path, PageParser]) -> None:
    print_stage(
        "G. Asset validation",
        "Missing files, empty/invalid assets, oversized media, referenced images.",
    )
    errors: list[str] = []
    warnings: list[str] = []

    asset_root = ROOT / "assets"
    if not asset_root.is_dir():
        report.add(
            CheckResult(
                name="Asset validation",
                status="failed",
                essential=True,
                detail="assets/ directory missing",
            )
        )
        print_result(report.results[-1])
        return

    for path in asset_root.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        size = path.stat().st_size
        if size == 0:
            errors.append(f"{rel}: empty file")
        elif size >= ASSET_FAIL_BYTES:
            errors.append(f"{rel}: very large asset ({size // 1024} KiB)")
        elif size >= ASSET_WARN_BYTES:
            warnings.append(f"{rel}: large asset ({size // 1024} KiB)")

    # Cross-check image refs from built pages against site_dir
    if pages:
        for html_path, parsed in pages.items():
            rel = html_path.relative_to(site_dir).as_posix()
            for img in parsed.images:
                src = img.get("src") or ""
                if not src or src.startswith("data:"):
                    continue
                kind, target = resolve_relative(html_path, site_dir, src)
                if kind == "internal-missing":
                    errors.append(f"{rel}: missing image asset → {src}")
                elif kind == "internal-file" and target is not None:
                    if not img.get("width") or not img.get("height"):
                        # informational only
                        pass

    status = "failed" if errors else ("warned" if warnings else "passed")
    report.add(
        CheckResult(
            name="Asset validation",
            status=status,
            essential=True,
            detail=f"Scanned source assets under assets/ and built image references",
            messages=errors[:30] + [f"WARN: {w}" for w in warnings[:20]],
        )
    )
    print_result(report.results[-1])


def check_js_scss(report: Report, env_info: dict[str, Any]) -> None:
    print_stage(
        "H. JavaScript and SCSS checks",
        "Lightweight portable checks (no heavy frontend toolchain).",
    )
    errors: list[str] = []
    warnings: list[str] = []
    messages: list[str] = []

    js_files = sorted((ROOT / "assets" / "js").glob("*.js"))
    if not js_files:
        errors.append("No JavaScript files found under assets/js/")
    else:
        node = which("node")
        if node:
            for js in js_files:
                proc = run_cmd([node, "--check", str(js)], cwd=ROOT, timeout=30)
                rel = js.relative_to(ROOT).as_posix()
                if proc.returncode != 0:
                    err = (proc.stderr or proc.stdout or "").strip()
                    errors.append(f"{rel}: syntax error — {err.splitlines()[-1] if err else 'unknown'}")
                else:
                    messages.append(f"{rel}: syntax OK (node --check)")
        else:
            # Fallback: basic balance check
            for js in js_files:
                rel = js.relative_to(ROOT).as_posix()
                text = js.read_text(encoding="utf-8", errors="replace")
                if text.count("{") != text.count("}"):
                    errors.append(f"{rel}: unmatched {{ }} braces")
                elif text.count("(") != text.count(")"):
                    warnings.append(f"{rel}: unmatched ( ) parentheses (heuristic)")
                else:
                    messages.append(f"{rel}: basic brace balance OK (Node.js not available for --check)")
            messages.append("Node.js not found — " + tool_install_hint("node"))

    scss_files = sorted((ROOT / "_sass").glob("*.scss")) + sorted((ROOT / "assets" / "css").glob("*.scss"))
    for scss in scss_files:
        rel = scss.relative_to(ROOT).as_posix()
        text = scss.read_text(encoding="utf-8", errors="replace")
        if not text.strip():
            errors.append(f"{rel}: empty stylesheet")
            continue
        if text.count("{") != text.count("}"):
            errors.append(f"{rel}: unmatched {{ }} braces")
        else:
            messages.append(f"{rel}: brace balance OK")

    status = "failed" if errors else ("warned" if warnings else "passed")
    report.add(
        CheckResult(
            name="JavaScript / SCSS checks",
            status=status,
            essential=True,
            detail=f"{len(js_files)} JS files, {len(scss_files)} SCSS files",
            messages=errors + [f"WARN: {w}" for w in warnings] + messages[:12],
        )
    )
    print_result(report.results[-1])


def check_accessibility(
    report: Report,
    pages: dict[Path, PageParser],
    site_dir: Path,
    *,
    full: bool,
) -> None:
    print_stage(
        "I. Accessibility checks",
        "Automated heuristics only — NOT a WCAG 2.2 AA compliance claim. Manual testing remains required.",
    )
    if not pages:
        report.add(
            CheckResult(
                name="Accessibility checks",
                status="blocked",
                essential=False,
                detail="No parsed HTML pages available",
            )
        )
        print_result(report.results[-1])
        return

    if not full:
        # Still run a minimal essential subset in standard mode
        mode_note = "standard subset (missing alt, html lang, basic landmarks)"
    else:
        mode_note = "full automated heuristic suite"

    errors: list[str] = []
    warnings: list[str] = []
    checked = 0

    for html_path, parsed in pages.items():
        rel = html_path.relative_to(site_dir).as_posix()
        if is_redirect_stub(parsed):
            continue
        checked += 1
        if not parsed.lang:
            errors.append(f"{rel}: missing document language")
        for img in parsed.images:
            if img.get("alt") is None:
                errors.append(f"{rel}: image missing alt")
        if "main" not in parsed.landmarks and "404" not in rel:
            warnings.append(f"{rel}: no <main> landmark")
        if full:
            if "nav" not in parsed.landmarks and "404" not in rel:
                warnings.append(f"{rel}: no <nav> landmark")
            # Heading hierarchy
            levels = [lvl for lvl, _ in parsed.headings]
            if levels:
                if min(levels) > 1:
                    warnings.append(f"{rel}: headings start at h{min(levels)} (no h1)")
                prev = levels[0]
                for lvl in levels[1:]:
                    if lvl > prev + 1:
                        warnings.append(f"{rel}: heading skip h{prev} → h{lvl}")
                        break
                    prev = lvl
            # Forms labels
            for form in parsed.forms:
                label_fors = {x for x in form.get("labels", []) if x}
                for inp in form.get("inputs", []):
                    iid = inp.get("id") or ""
                    if iid and iid not in label_fors:
                        # may use wrapping label without for= ; warn only
                        warnings.append(f"{rel}: input#{iid} may lack associated label")
                    elif not iid and not inp.get("name"):
                        warnings.append(f"{rel}: unlabeled form control")

    messages = [
        "NOTE: These checks are automated heuristics only.",
        "They do NOT prove WCAG 2.2 AA compliance. Perform manual keyboard, "
        "screen-reader, and contrast testing before release claims.",
    ]
    messages.extend(errors[:25])
    messages.extend(f"WARN: {w}" for w in warnings[:25])

    # Accessibility failures for missing alt/lang are essential signal but
    # duplicate HTML stage; mark essential in standard for alt/lang only when errors.
    essential = True if errors else False
    status = "failed" if errors else ("warned" if warnings else "passed")
    if not full and not errors:
        # standard mode with only warnings from limited subset
        pass

    report.add(
        CheckResult(
            name="Accessibility checks",
            status=status,
            essential=essential,
            detail=f"{mode_note}; inspected {checked} pages",
            messages=messages,
        )
    )
    print_result(report.results[-1])


def check_source_tree_unmodified(
    report: Report,
    before: dict[str, tuple[int, str]],
) -> None:
    """Ensure validation did not dirty tracked sources (allow _site/vendor caches).

    Most files are fingerprinted by size+mtime. Paths in CONTENT_HASHED_PATHS
    (notably Gemfile.lock) use a SHA-256 content hash so mtime-only bumps from
    Bundler do not false-fail, while real lockfile edits are reported.
    """
    print_stage(
        "Safety: source tree integrity",
        "Confirm validation did not modify tracked source files.",
    )
    allowed_prefixes = (
        "_site/",
        "vendor/",
        ".jekyll-cache/",
        ".sass-cache/",
        ".bundle/",
        ".lighthouseci/",
    )
    allowed_exact = {
        ".jekyll-metadata",
        # Gitignored commit-SHA cache-busting file written before local builds.
        "_data/generated/asset_version.yml",
    }
    after = snapshot_repo_files()
    changed: list[str] = []
    for path, meta in after.items():
        if path in allowed_exact or path.startswith(allowed_prefixes) or path.endswith(".jekyll-metadata"):
            continue
        if "__pycache__" in path or path.endswith(".pyc"):
            continue
        prev = before.get(path)
        if prev is None:
            changed.append(f"(added) {path}")
        elif prev != meta:
            if path in CONTENT_HASHED_PATHS:
                changed.append(
                    f"{path}: content changed during validation "
                    f"(sha256 {prev[1][:12]}… → {meta[1][:12]}…; validator did not restore the file)"
                )
            else:
                changed.append(f"{path}: metadata/content fingerprint changed during validation")
    for path in before:
        if path in allowed_exact or path.startswith(allowed_prefixes):
            continue
        if path not in after and "__pycache__" not in path:
            changed.append(f"(deleted) {path}")

    if changed:
        report.add(
            CheckResult(
                name="Source tree integrity",
                status="failed",
                essential=True,
                detail="Tracked/source files changed during validation",
                messages=changed[:40],
            )
        )
    else:
        report.add(
            CheckResult(
                name="Source tree integrity",
                status="passed",
                essential=True,
                detail="No unexpected source modifications detected "
                "(Gemfile.lock compared by content hash)",
            )
        )
    print_result(report.results[-1])


def _fingerprint_file(path: Path, rel: str) -> tuple[int, str]:
    """Return (size, fingerprint) where fingerprint is sha256 hex or mtime token."""
    st = path.stat()
    size = int(st.st_size)
    if rel in CONTENT_HASHED_PATHS:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        return size, digest
    return size, f"mtime:{int(st.st_mtime)}"


def snapshot_repo_files() -> dict[str, tuple[int, str]]:
    """Map repo-relative path → (size, fingerprint)."""
    skip = {".git", "_site", "vendor", ".bundle", ".jekyll-cache", ".sass-cache", "__pycache__"}
    out: dict[str, tuple[int, str]] = {}
    for path in ROOT.rglob("*"):
        if any(part in skip for part in path.parts):
            continue
        if not path.is_file():
            continue
        try:
            rel = path.relative_to(ROOT).as_posix()
            out[rel] = _fingerprint_file(path, rel)
        except OSError:
            continue
    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "SKIMO local-first validation (standard or --full). "
            "A normal run always attempts a production Jekyll build."
        ),
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="Run extended checks (external links, fuller accessibility heuristics).",
    )
    parser.add_argument(
        "--skip-build",
        action="store_true",
        help=(
            "Reuse existing _site/ instead of running Jekyll. "
            "This skips an essential production-build stage and is NOT a complete "
            "production validation unless combined with --allow-skip-build "
            "(which still labels the run as incomplete and unsuitable for release QA)."
        ),
    )
    parser.add_argument(
        "--allow-skip-build",
        action="store_true",
        help=(
            "Required with --skip-build to acknowledge an incomplete validation. "
            "Other essential checks may still pass and yield exit 0, but the result "
            "must not be treated as full release-quality verification."
        ),
    )
    parser.add_argument(
        "--destination",
        default=None,
        help="Jekyll destination directory (default: _site).",
    )
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(argv)
    mode = "full" if args.full else "standard"
    print("SKIMO local-first project validation")
    print(f"Repository: {ROOT}")
    print(f"Mode: {mode}")
    print(
        "GitHub Actions is optional remote verification/deployment; "
        "this script is the primary local quality gate."
    )

    if args.allow_skip_build and not args.skip_build:
        print(
            "ERROR: --allow-skip-build requires --skip-build.",
            file=sys.stderr,
        )
        return 2

    before = snapshot_repo_files()
    report = Report()
    env_info = check_environment(report)
    check_editorial(report, env_info)
    check_llms_txt(report)

    site_dir = resolve_site_dir(Path(args.destination) if args.destination else None)
    built = False
    incomplete_skip = False
    if args.skip_build:
        has_site = site_dir.is_dir() and any(site_dir.rglob("*.html"))
        if not args.allow_skip_build:
            report.add(
                CheckResult(
                    name="Jekyll production build",
                    status="failed",
                    essential=True,
                    detail=(
                        "--skip-build was used without --allow-skip-build. "
                        "Skipping the essential production build is not a complete "
                        "production validation."
                    ),
                    messages=[
                        "Re-run without --skip-build for full validation, or pass "
                        "both --skip-build and --allow-skip-build to acknowledge an "
                        "incomplete run (still unsuitable for release QA).",
                        f"Existing site output {'found' if has_site else 'NOT found'} at {site_dir}",
                    ],
                )
            )
            print_result(report.results[-1])
            # Still exercise post-build checks against existing output when present.
            built = has_site
            incomplete_skip = True
        elif has_site:
            incomplete_skip = True
            report.add(
                CheckResult(
                    name="Jekyll production build",
                    status="skipped",
                    essential=False,
                    detail=(
                        "INCOMPLETE: --skip-build --allow-skip-build reuses existing "
                        f"output at {site_dir}. Not full release-quality verification."
                    ),
                )
            )
            print_result(report.results[-1])
            built = True
        else:
            report.add(
                CheckResult(
                    name="Jekyll production build",
                    status="blocked",
                    essential=True,
                    detail="--skip-build set but no usable _site HTML output exists",
                )
            )
            print_result(report.results[-1])
    else:
        built = check_jekyll_build(report, env_info, site_dir)

    pages: dict[Path, PageParser] = {}
    if built or (site_dir.is_dir() and any(site_dir.rglob("*.html"))):
        pages = check_html_structure(report, site_dir)
        check_internal_links(report, site_dir, pages, full=args.full)
        check_seo_i18n(report, site_dir, pages)
        check_assets(report, site_dir, pages)
        check_accessibility(report, pages, site_dir, full=args.full)
    else:
        for name in (
            "HTML validation",
            "Internal link validation",
            "SEO / i18n validation",
            "Asset validation",
            "Accessibility checks",
        ):
            report.add(
                CheckResult(
                    name=name,
                    status="blocked",
                    essential=name != "Accessibility checks",
                    detail="Blocked because production build output is unavailable",
                )
            )
            print_result(report.results[-1])
        # External link stage still recorded
        report.add(
            CheckResult(
                name="External link sampling",
                status="skipped",
                essential=False,
                detail="Skipped because build output is unavailable",
            )
        )
        print_result(report.results[-1])

    check_js_scss(report, env_info)
    check_source_tree_unmodified(report, before)

    counts = report.summary_counts()
    print_stage("Validation summary")
    for key in ("passed", "warned", "failed", "blocked", "skipped"):
        print(f"  {key}: {counts.get(key, 0)}")

    if report.essential_failed():
        print("\nRESULT: ESSENTIAL VALIDATION FAILED")
        if incomplete_skip and args.skip_build and not args.allow_skip_build:
            print(
                "A skipped essential production build cannot be reported as complete. "
                "Omit --skip-build, or pass --allow-skip-build only for incomplete local iteration."
            )
        else:
            print("Fix the failed/blocked essential checks above before relying on GitHub Actions.")
        return 1

    if incomplete_skip and args.allow_skip_build:
        print("\nRESULT: INCOMPLETE VALIDATION (BUILD SKIPPED WITH ACKNOWLEDGEMENT)")
        print(
            "Other essential checks passed, but the production Jekyll build was not executed. "
            "Do NOT treat this as full release-quality verification."
        )
        if counts.get("warned"):
            print("Some warnings were reported; review them before release.")
        return 0

    print("\nRESULT: ESSENTIAL VALIDATION PASSED")
    if counts.get("warned"):
        print("Some warnings were reported; review them before release.")
    if counts.get("blocked") or counts.get("skipped"):
        print("Some optional or dependency-blocked checks did not run; see details above.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        raise SystemExit(130)
