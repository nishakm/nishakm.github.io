"""Tier 2: pin the layout and style exactly as they are today.

A frozen fixture site (tests/fixtures/content) is rendered with the REAL layouts/,
assets/ and hugo.toml, and compared to committed goldens. Writing new posts can't
move these; editing a template, the CSS or the menu config does.

  * golden/html     – full rendered HTML (incl. the inlined, minified CSS)
  * golden/screens  – Chrome screenshots (desktop/mobile, light/dark)

To accept an intentional design change:  make update-golden   (then review git diff)
"""
import os
import re
import difflib
import shutil
import subprocess
import threading
import unittest
import functools
import http.server
import socketserver
from pathlib import Path

from _site import (BUILD, FIXED_CLOCK, FIXTURE_CONTENT, GOLDEN_HTML,
                   GOLDEN_SCREENS, hugo_build)

UPDATE = os.environ.get("UPDATE_GOLDEN") == "1"
# Fraction of pixels allowed to differ (anti-aliasing jitter). Layout moves exceed this.
PIXEL_TOLERANCE = float(os.environ.get("PIXEL_TOLERANCE", "0.0005"))
CHROME = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")

PAGES = {"home": "/", "blog": "/blog/", "post": "/blog/kitchen-sink/", "tag": "/tags/web/", "articles": "/articles/"}
# (name, width, dark, pages)
SHOTS = [("desktop", 1280, False, list(PAGES)), ("mobile", 390, False, list(PAGES)),
         ("dark", 1280, True, ["home", "post"])]
HEIGHT = 1500

_build = {}

# The Hugo version in <meta name="generator"> comes from the installed binary, not the layouts.
_GENERATOR = re.compile(r'(<meta name="generator" content="Hugo )[^"]*(")')


def _norm(txt):
    return None if txt is None else _GENERATOR.sub(r"\1X\2", txt)


def fixture_site():
    if not _build:
        _build["rc"], _build["log"], _build["out"] = hugo_build("fixture", FIXTURE_CONTENT, FIXED_CLOCK)
    return _build


class LayoutHtml(unittest.TestCase):
    def test_rendered_html_matches_golden(self):
        b = fixture_site()
        self.assertEqual(b["rc"], 0, b["log"])
        out: Path = b["out"]
        actual = {p.relative_to(out): p.read_text() for p in out.rglob("*.html")}
        if UPDATE:
            shutil.rmtree(GOLDEN_HTML, ignore_errors=True)
            for rel, txt in actual.items():
                (GOLDEN_HTML / rel).parent.mkdir(parents=True, exist_ok=True)
                (GOLDEN_HTML / rel).write_text(txt)
            return
        golden = {p.relative_to(GOLDEN_HTML): p.read_text() for p in GOLDEN_HTML.rglob("*.html")}
        self.assertTrue(golden, "no goldens yet; run `make update-golden`")
        diffs = []
        for rel in sorted(set(actual) | set(golden)):
            if _norm(actual.get(rel)) != _norm(golden.get(rel)):
                d = difflib.unified_diff((golden.get(rel) or "").splitlines(), (actual.get(rel) or "").splitlines(),
                                         f"golden/{rel}", f"actual/{rel}", lineterm="", n=1)
                diffs.append("\n".join(list(d)[:40]))
        self.assertFalse(diffs, "Rendered layout changed:\n" + "\n\n".join(diffs))


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


@unittest.skipUnless(CHROME, "SKIPPED: no Chrome/Chromium found, so screenshot tests did not run")
class LayoutScreenshots(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b = fixture_site()
        if b["rc"]:
            raise unittest.SkipTest("fixture build failed")
        handler = functools.partial(_Quiet, directory=str(b["out"]))
        cls.srv = socketserver.TCPServer(("127.0.0.1", 0), handler)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.shots = BUILD / "shots"
        shutil.rmtree(cls.shots, ignore_errors=True)
        cls.shots.mkdir(parents=True)

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def shoot(self, name, path, width, dark) -> Path:
        dest = self.shots / f"{name}.png"
        cmd = [CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
               "--force-device-scale-factor=1", "--disable-lcd-text", "--font-render-hinting=none",
               "--virtual-time-budget=3000", f"--window-size={width},{HEIGHT}",
               f"--screenshot={dest}"]
        if dark:
            cmd.append("--force-dark-mode")  # makes prefers-color-scheme: dark match
        cmd.append(f"http://127.0.0.1:{self.port}{path}")
        subprocess.run(cmd, capture_output=True, timeout=60, check=True)
        return dest

    def test_screenshots_match_baseline(self):
        from PIL import Image, ImageChops
        failures = []
        for variant, width, dark, pages in SHOTS:
            for page in pages:
                name = f"{page}-{variant}"
                actual = self.shoot(name, PAGES[page], width, dark)
                base = GOLDEN_SCREENS / f"{name}.png"
                if UPDATE:
                    if dark and Image.open(actual).tobytes() == Image.open(self.shots / f"{page}-desktop.png").tobytes():
                        failures.append(f"{name}: refusing to record a dark baseline identical to light")
                        continue
                    GOLDEN_SCREENS.mkdir(parents=True, exist_ok=True)
                    shutil.copy(actual, base)
                    continue
                if not base.exists():
                    failures.append(f"{name}: no baseline (run `make update-golden`)")
                    continue
                a, g = Image.open(actual).convert("RGB"), Image.open(base).convert("RGB")
                if dark:  # guard: a dark flag that silently does nothing would pin nothing
                    light = Image.open(self.shots / f"{page}-desktop.png").convert("RGB")
                    if a.size == light.size and ImageChops.difference(a, light).getbbox() is None:
                        failures.append(f"{name}: dark screenshot is identical to light; dark mode emulation is not working")
                        continue
                if a.size != g.size:
                    failures.append(f"{name}: size {a.size} != baseline {g.size}")
                    continue
                diff = ImageChops.difference(a, g).convert("L").point(lambda v: 255 if v > 8 else 0)
                changed = sum(1 for v in diff.getdata() if v)
                frac = changed / (a.size[0] * a.size[1])
                if frac > PIXEL_TOLERANCE:
                    out = BUILD / "visual-diff"
                    out.mkdir(exist_ok=True)
                    a.save(out / f"{name}.actual.png")
                    shutil.copy(base, out / f"{name}.baseline.png")
                    diff.save(out / f"{name}.diff.png")
                    failures.append(f"{name}: {frac:.3%} of pixels differ (tolerance {PIXEL_TOLERANCE:.3%})")
        self.assertFalse(
            failures,
            "Visual layout changed:\n" + "\n".join(failures) +
            f"\nLook at {BUILD / 'visual-diff'}/<name>.{{baseline,actual,diff}}.png (or run /site-check).")


if __name__ == "__main__":
    unittest.main()
