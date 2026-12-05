#!/usr/bin/env python3
"""Regression tests for validate_project / git_safety_check gate semantics.

Run from repository root:
    python3 scripts/test_validate_project.py
"""

from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load(name: str, relative: str):
    path = ROOT / relative
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[name] = mod  # required for dataclasses under importlib
    spec.loader.exec_module(mod)
    return mod


vp = _load("skimo_validate_project", "scripts/validate_project.py")
gs = _load("skimo_git_safety", "scripts/git_safety_check.py")


class SkipBuildExitTests(unittest.TestCase):
    def test_skip_build_without_allow_exits_nonzero(self):
        code = vp.main(["--skip-build"])
        self.assertEqual(code, 1)

    def test_allow_skip_build_without_skip_exits_2(self):
        code = vp.main(["--allow-skip-build"])
        self.assertEqual(code, 2)

    def test_skip_build_with_allow_may_exit_zero_when_site_exists(self):
        site = ROOT / "_site"
        if not site.is_dir() or not any(site.rglob("*.html")):
            self.skipTest("_site HTML output unavailable in this environment")
        code = vp.main(["--skip-build", "--allow-skip-build"])
        self.assertEqual(code, 0)


class GemfileLockIntegrityTests(unittest.TestCase):
    def test_mtime_only_change_does_not_fail_integrity(self):
        lock = ROOT / "Gemfile.lock"
        self.assertTrue(lock.is_file())
        before = vp.snapshot_repo_files()
        original_mtime = lock.stat().st_mtime
        os.utime(lock, (original_mtime + 5, original_mtime + 5))
        try:
            report = vp.Report()
            vp.check_source_tree_unmodified(report, before)
            result = report.results[-1]
            self.assertEqual(result.status, "passed", result.messages)
        finally:
            os.utime(lock, (original_mtime, original_mtime))

    def test_content_change_fails_integrity(self):
        lock = ROOT / "Gemfile.lock"
        self.assertTrue(lock.is_file())
        before = vp.snapshot_repo_files()
        original = lock.read_bytes()
        try:
            lock.write_bytes(original + b"\n# skimo-integrity-test\n")
            report = vp.Report()
            vp.check_source_tree_unmodified(report, before)
            result = report.results[-1]
            self.assertEqual(result.status, "failed")
            self.assertTrue(any("Gemfile.lock" in m for m in result.messages))
            self.assertTrue(any("content changed" in m for m in result.messages))
        finally:
            lock.write_bytes(original)


class GeneratedPathMatchTests(unittest.TestCase):
    def test_prefix_match_detects_site_and_vendor(self):
        def is_gen(rel: str) -> bool:
            for hint in gs.GENERATED_HINTS:
                if hint.endswith("/"):
                    if rel == hint.rstrip("/") or rel.startswith(hint):
                        return True
                elif rel == hint or rel.startswith(hint + "/"):
                    return True
            return False

        self.assertTrue(is_gen("_site/index.html"))
        self.assertTrue(is_gen("vendor/bundle/ruby/x"))
        self.assertTrue(is_gen(".jekyll-metadata"))
        self.assertFalse(is_gen("docs/LOCAL-DEVELOPMENT.md"))
        self.assertFalse(is_gen("assets/site-logo-note.md"))  # substring must not match
        self.assertFalse(is_gen("myvendor/pkg"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
