---
name: site-check
description: Run the site test suite and have Claude visually review any layout differences and content problems. Use after changing layouts/, assets/, hugo.toml, or content, and before declaring any site change done.
---

# site-check

The deterministic suite finds *that* something changed. Your job is to judge *whether it matters*.

1. Run `make test`. Note failures, ADVISORIES and SKIPPED separately.
2. **Layout failures** (`Visual layout changed` / `Rendered layout changed`):
   - Read `.test-build/visual-diff/<name>.baseline.png` and `<name>.actual.png`
     (and `.diff.png`, where white = changed pixels) for each failing name.
   - State in plain words what moved or changed (spacing, color, wrapping, missing element).
   - Decide: was that change requested? The site's layout is **frozen** (see CLAUDE.md),
     so an unrequested change is a regression. Revert it; don't re-record goldens.
   - If the change *was* requested, show the user the before/after and ask before running `make update-golden`.
   - If pixels differ but the pages look identical (tiny % across all pages, text edges only),
     suspect a Chrome/font update rather than a regression, and say so.
3. **Build/content failures**: report each file and the fix (e.g. use `"..."` quoting for
   titles with apostrophes). Don't edit the user's posts unasked; offer to.
4. **Look at the real site once**, not just the fixture: run `hugo serve` in the background,
   screenshot the home page and one recent post with
   `google-chrome --headless=new --no-sandbox --screenshot=<path under the project> --window-size=1280,1400 http://localhost:1313/`,
   Read the image, and flag anything that looks broken (overflowing code blocks or images,
   missing images, unstyled content, raw HTML dropped from a post). Stop the server afterwards.
5. Finish with a short report: PASS/FAIL per tier, what you looked at, advisories the owner should know.
   Never say "all good" if anything was SKIPPED; say what didn't run.
