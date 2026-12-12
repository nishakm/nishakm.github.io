"""Tier 1 (fast, deterministic): is the REAL content valid and does the real site build?

Failures here are bugs. Judgement calls go to `advise()` and are printed at the end.
"""
import datetime
import os
import unittest
from pathlib import Path

from _site import (ROOT, advise, content_files, hugo_build, parse_page,
                   read_front_matter, url_resolves)

# SITE_CONTENT lets you point the suite at another content dir (e.g. a repaired copy).
CONTENT = Path(os.environ.get("SITE_CONTENT", ROOT / "content")).resolve()


def shown(p):
    return p.relative_to(ROOT) if p.is_relative_to(ROOT) else p


def is_page(p):
    return p.name != "_index.md"


class FrontMatter(unittest.TestCase):
    """Source-level checks. They don't need a build, so a broken file is reported by name."""

    def test_every_file_has_valid_front_matter(self):
        problems = []
        for f in content_files(CONTENT):
            try:
                fm = read_front_matter(f)
            except ValueError as e:
                problems.append(f"{shown(f)}: {e}")
                continue
            rel = shown(f)
            if not str(fm.get("title", "")).strip():
                problems.append(f"{rel}: missing title")
            if "draft" in fm and not isinstance(fm["draft"], bool):
                problems.append(f"{rel}: draft must be true/false")
            if "tags" in fm and not (isinstance(fm["tags"], list) and all(isinstance(t, str) for t in fm["tags"])):
                problems.append(f"{rel}: tags must be a list of strings")
            if is_page(f) and "date" not in fm:
                problems.append(f"{rel}: missing date (post lists show dates)")
        self.assertFalse(problems, "\n" + "\n".join(problems))

    def test_published_posts_are_not_silently_hidden_by_hugo(self):
        """Hugo omits future-dated and expired pages without any warning."""
        now = datetime.datetime.now(datetime.timezone.utc)
        hidden = []
        for f in content_files(CONTENT):
            try:
                fm = read_front_matter(f)
            except ValueError:
                continue  # reported by the test above
            if fm.get("draft", False):
                continue
            for key, bad in (("date", lambda d: d > now), ("publishDate", lambda d: d > now),
                             ("expiryDate", lambda d: d < now)):
                d = fm.get(key)
                if isinstance(d, str):  # Hugo's archetype writes dates as quoted strings
                    try:
                        d = datetime.datetime.fromisoformat(d)
                    except ValueError:
                        hidden.append(f"{shown(f)}: {key}={d!r} is not a valid ISO date")
                        continue
                if isinstance(d, datetime.datetime):
                    if d.tzinfo is None:
                        d = d.replace(tzinfo=datetime.timezone.utc)
                    if bad(d):
                        hidden.append(f"{shown(f)}: {key}={fm[key]} makes Hugo skip it")
        self.assertFalse(hidden, "\n" + "\n".join(hidden))


class RealSiteBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rc, cls.output, cls.out = hugo_build("real", CONTENT if CONTENT != (ROOT / "content").resolve() else None)

    def test_builds_without_errors_or_warnings(self):
        bad = [l for l in self.output.splitlines() if l.startswith(("ERROR", "WARN"))]
        self.assertEqual(self.rc, 0, f"hugo exited {self.rc}\n" + "\n".join(bad))
        self.assertFalse(bad, "\n" + "\n".join(bad))

    def test_every_published_post_is_rendered_and_no_draft_leaks(self):
        if self.rc:
            self.skipTest("build failed; see test_builds_without_errors_or_warnings")
        problems = []
        for f in content_files(CONTENT):
            if not is_page(f):
                continue
            fm = read_front_matter(f)
            rel = f.relative_to(CONTENT)
            slug = fm.get("slug", f.stem)
            out = self.out / rel.parent / slug / "index.html"
            if "url" in fm:
                continue
            if fm.get("draft", False) and out.exists():
                problems.append(f"{rel}: draft but rendered")
            if not fm.get("draft", False) and not out.exists():
                problems.append(f"{rel}: published but missing from output ({out.relative_to(self.out)})")
        self.assertFalse(problems, "\n" + "\n".join(problems))

    def test_html_basics_on_every_page(self):
        if self.rc:
            self.skipTest("build failed")
        problems = []
        for f in sorted(self.out.rglob("*.html")):
            rel = f.relative_to(self.out)
            pg = parse_page(f)
            if "http-equiv=\"refresh\"" in f.read_text() and not pg.title.strip():
                continue  # Hugo alias redirect stub
            if not pg.lang:
                problems.append(f"{rel}: <html> has no lang")
            if not pg.title.strip():
                problems.append(f"{rel}: empty <title>")
            if not pg.viewport:
                problems.append(f"{rel}: no viewport meta")
            if str(rel) == "index.html":
                if pg.h1 == 0:
                    advise("Home page has no <h1> (home.html renders none). Layout is frozen, so left as-is.")
            elif pg.h1 == 0:
                problems.append(f"{rel}: no <h1>")
            elif pg.h1 > 1:
                advise(f"{rel}: {pg.h1} <h1> elements (the template renders one; the rest come from '# ' headings in post bodies)")
        self.assertFalse(problems, "\n" + "\n".join(problems))

    def test_internal_links_and_images_resolve(self):
        if self.rc:
            self.skipTest("build failed")
        broken = []
        for f in sorted(self.out.rglob("*.html")):
            pg = parse_page(f)
            for url in pg.links:
                if url_resolves(self.out, f, url) is False:
                    broken.append(f"{f.relative_to(self.out)}: {url}")
            for img in pg.imgs:
                if not img.get("alt"):
                    advise(f"{f.relative_to(self.out)}: <img src={img.get('src')}> in page body has empty/missing alt text")
        self.assertFalse(broken, "\n" + "\n".join(broken))


class RepoHygiene(unittest.TestCase):
    def test_no_generated_output_inside_content(self):
        for p in CONTENT.rglob("public"):
            if p.is_dir():
                advise(f"Generated site output inside content: {p.relative_to(CONTENT)}/ (hugo was probably run from that directory)")

    def test_base_url_is_placeholder(self):
        if "example.org" in (ROOT / "hugo.toml").read_text():
            advise("hugo.toml baseURL is still https://example.org/ — RSS/sitemap/canonical URLs will be wrong when deployed.")


if __name__ == "__main__":
    unittest.main()
