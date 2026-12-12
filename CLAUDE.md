# Hugo personal site

## Hard rule: layout and style are frozen
The owner hasn't decided whether they like the current look. Do **not** change
`layouts/`, `assets/css/`, or the menus in `hugo.toml` unless explicitly asked.
`make test-layout` enforces this; if it fails after a change you didn't mean to
make to the design, revert the change rather than updating the goldens.

## Verifying your work (do this before saying a change is done)
- `make test` — everything, ~20s. `make test-content` — fast, no browser.
- Run `/site-check` after touching `layouts/`, `assets/`, `hugo.toml`, or adding
  many posts; it has Claude look at the screenshots, not just diff them.
- `make update-golden` re-records the baselines. Never run it on your own
  initiative: only after the owner has confirmed a design change is intended.
  Then show them `git diff tests/golden`.

## What the suite covers (tests/)
- **Layout pin** (`test_layout.py`): a frozen fixture site (`tests/fixtures/content`)
  is rendered with the real layouts/CSS/config and compared to `tests/golden/`
  (full HTML + Chrome screenshots: desktop, mobile, dark). New posts can't move
  these. Don't edit the fixture content casually; it is the measuring stick.
- **Real content** (`test_content.py`): every post's front matter parses, no
  future-dated/expired posts silently hidden, build has zero ERROR/WARN, every
  published post is rendered, internal links/images resolve. `SITE_CONTENT=<dir>`
  runs it against another copy of the content.
- Failures are bugs. Judgement calls print as `ADVISORIES` — report them to the
  owner, don't "fix" them by editing posts or layout without asking.

## Gotchas
- Hugo is the **snap** build: it can't read or write `/tmp`. Build output goes to
  `.test-build/` (gitignored). Never pass `--destination /tmp/...`.
- Never run `hugo` from inside `content/` (that's how `content/articles/public/` got there).
- Front matter is TOML (`+++`). `hugo new` writes values in single quotes, and a
  `'...'` string cannot contain an apostrophe — use `"..."` for titles like "Maintainer's Woe".
- Raw HTML in markdown is dropped by Hugo's default renderer (a WARN, not an error).
  Fixing it means either changing `hugo.toml` (alters rendering; ask first) or rewriting the post.
- Screenshot baselines are machine/Chrome-version specific. If they fail on a clean
  checkout after a Chrome upgrade, inspect `.test-build/visual-diff/` before re-recording.
