"""Shared helpers for the site test suite. Standard library + Pillow only."""
import re
import shutil
import subprocess
import tomllib
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "tests"
FIXTURE_CONTENT = TESTS / "fixtures" / "content"
GOLDEN_HTML = TESTS / "golden" / "html"
GOLDEN_SCREENS = TESTS / "golden" / "screens"
# Snap-packaged Hugo cannot see /tmp, so build output must live under $HOME.
BUILD = ROOT / ".test-build"
# Hugo's clock is pinned so `now.Year` in the footer is deterministic.
FIXED_CLOCK = "2026-01-01T12:00:00Z"

ADVISORIES: list[str] = []


def advise(msg: str) -> None:
    """Record something a human should look at that is not a test failure."""
    if msg not in ADVISORIES:
        ADVISORIES.append(msg)


def hugo_build(name: str, content_dir: Path | None = None, clock: str | None = None):
    """Build the site into .test-build/<name>. Returns (returncode, output, outdir)."""
    exe = shutil.which("hugo")
    if not exe:
        raise RuntimeError("hugo not found on PATH")
    dest = BUILD / name
    shutil.rmtree(dest, ignore_errors=True)
    cmd = [exe, "--source", str(ROOT), "--destination", str(dest), "--noBuildLock"]
    if content_dir:
        cmd += ["--contentDir", str(content_dir)]
    if clock:
        cmd += ["--clock", clock]
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    return p.returncode, p.stdout + p.stderr, dest


# ---------- content source ----------
def content_files(content_dir: Path = ROOT / "content"):
    return sorted(content_dir.rglob("*.md"))


def read_front_matter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"\+\+\+\r?\n(.*?)\r?\n\+\+\+", text, re.S)
    if not m:
        raise ValueError("no TOML front matter (expected a block delimited by +++)")
    try:
        return tomllib.loads(m.group(1))
    except tomllib.TOMLDecodeError as e:
        raise ValueError(
            f"invalid TOML front matter: {e}. If a '...' string contains an "
            "apostrophe, switch that value to a \"...\" string."
        ) from e


# ---------- rendered HTML ----------
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.title = ""
        self.h1 = 0
        self.viewport = False
        self.links: list[str] = []
        self.imgs: list[dict] = []
        self._in_title = False
        self._in_main = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "title":
            self._in_title = True
        elif tag == "main":
            self._in_main = True
        elif tag == "h1":
            self.h1 += 1
        elif tag == "meta" and a.get("name") == "viewport":
            self.viewport = True
        elif tag in ("a", "link") and a.get("href"):
            self.links.append(a["href"])
        elif tag in ("img", "source", "video", "script") and a.get("src"):
            self.links.append(a["src"])
            if tag == "img" and self._in_main:  # header/footer images are chrome, not content
                self.imgs.append(a)

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "main":
            self._in_main = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def parse_page(path: Path) -> Page:
    p = Page()
    p.feed(path.read_text(encoding="utf-8"))
    return p


def url_resolves(out: Path, page_file: Path, url: str):
    """True/False for internal URLs, None for external (not checked)."""
    u = urlsplit(url)
    if u.scheme or u.netloc:
        return None
    if not u.path:
        return True  # same-page fragment
    path = unquote(u.path)
    base = out / path.lstrip("/") if path.startswith("/") else page_file.parent / path
    return base.is_file() or (base / "index.html").is_file()
