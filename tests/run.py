#!/usr/bin/env python3
"""Run the site test suite.

  python3 tests/run.py            all tiers
  python3 tests/run.py content    tier 1 only (fast, no browser)
  python3 tests/run.py layout     tier 2 only (golden HTML + screenshots)
  python3 tests/run.py --update   re-record goldens after an INTENTIONAL design change
"""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

args = sys.argv[1:]
if "--update" in args:
    args.remove("--update")
    os.environ["UPDATE_GOLDEN"] = "1"
    args = args or ["layout"]
which = {"content": ["test_content"], "layout": ["test_layout"]}
names = [m for a in args for m in which[a]] if args else ["test_content", "test_layout"]

result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(names))

from _site import ADVISORIES  # noqa: E402

if os.environ.get("UPDATE_GOLDEN") == "1":
    print("\nGoldens re-recorded. Review `git diff tests/golden` before committing.")
if ADVISORIES:
    print("\nADVISORIES (not failures):")
    for a in ADVISORIES:
        print("  -", a)
if result.skipped:
    print("\nSKIPPED:")
    for t, why in result.skipped:
        print("  -", t.id().split(".", 1)[-1], "|", why)
sys.exit(0 if result.wasSuccessful() else 1)
