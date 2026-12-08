# Profile artwork setup

This repository holds the generated SVG artwork behind the GitHub profile
[`zann06`](https://github.com/zann06), published as **Zoeeex**. The README stays
thin: the visuals are self-contained SVG files, and a scheduled GitHub Action
refreshes the live numbers every day.

## What is in here

| Path | Purpose |
| --- | --- |
| `README.md` | The published profile README. Embeds the SVGs and adds native, clickable links. |
| `scripts/build.py` | Builds every desktop and mobile SVG section. |
| `scripts/svgkit.py` | SVG primitives, embedded fonts, heatmap, icons, text helpers. |
| `scripts/data.py` | Fetches the GitHub profile, repositories, and contribution calendar; writes a sanitized `data.json`. |
| `scripts/portrait.py` | Converts `assets/portrait-source.jpg` into the halftone portrait plate. |
| `scripts/subset_fonts.py` | Builds the tiny WOFF2 fonts embedded in each SVG. |
| `scripts/check_privacy.py` | Fails the build if private details leak into published files. |
| `scripts/privacy.py` | Loads the private denylist from a local file or the CI secret. |
| `scripts/screenshot.py` | Local Playwright preview renderer. |
| `data.json` | Cached, sanitized GitHub snapshot. Refreshed by the workflow. |
| `assets/*.svg` | Generated desktop (`1200px`) and mobile (`640px`) sections. |
| `assets/fonts/LICENSES.md` | SIL Open Font License notices for the embedded fonts. |

## Local setup

Python 3.10+ is required.

```powershell
python -m pip install -r requirements.txt
```

For the local screenshot helper, also install the dev extras and point
`scripts/screenshot.py` at a Chrome executable:

```powershell
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
```

The checked-in Chrome path is Windows-specific. On macOS/Linux, replace
`CHROME` in `scripts/screenshot.py` with the path to your browser, or pass
`None` to use Playwright's bundled Chromium.

## Rebuild the artwork

Use the cached `data.json` snapshot:

```powershell
python scripts/build.py
```

Refresh GitHub data first, then rebuild:

```powershell
$env:GITHUB_TOKEN = "ghp_..."   # optional, raises the API rate limit
python scripts/build.py --refresh
```

`GITHUB_TOKEN` is optional locally. The workflow supplies the automatic
`GITHUB_TOKEN` secret.

## Privacy rules

The artwork is public, so the generator never uses a legal name, city,
coordinates, phone number, or email address. It publishes only the handle
(`zann06`), the display name (`Zoeeex`), the country, and public project links.

The list of private terms is **not** stored in this repository. It lives in
`privacy-denylist.txt` locally (git-ignored) and in the `PRIVACY_DENYLIST`
Actions secret in CI. That keeps the public source from spelling out the very
details it is meant to protect.

Three guard rails enforce the rules:

1. `scripts/build.py` checks every SVG it writes (`assert_private_free`) and
   refuses to save a file whose visible text contains a private term.
2. `scripts/check_privacy.py` scans the shipped SVGs, pages, scripts, and
   `data.json` — run it before pushing; CI runs it before and after the
   scheduled rebuild.
3. Both use `scripts/privacy.py`, which also flags generic shapes (an email
   address, an email link, a LinkedIn profile URL) even when no denylist is
   configured, so a fork PR still gets basic coverage.

Failure reports are redacted (`private term #4`), so a public CI log never
echoes the protected value.

Entries may be marked `text:` (for example `text:5.39`) to match only rendered
text. Use that for coordinates and other numbers that would otherwise collide
with SVG path data.

`scripts/data.py` also trims the GitHub API response down to an allow-list
(`PUBLIC_USER_FIELDS`, `PUBLIC_REPO_FIELDS`) before it touches disk. Profile
fields like `name`, `company`, `location`, and `email` are never requested from
the cache, and repository descriptions are dropped entirely because they are
free text that can contain a legal name or city. `sanitize_cache()` cleans an
older snapshot in place.

If you ever need to publish a real name or city, do it in a private repo and
link the image — do not add it here.

## Regenerate the portrait

The halftone portrait is derived from a local source photo that is **not**
committed (`assets/portrait-source.jpg` is git-ignored). Keep your own copy
there, then run:

```powershell
python scripts/portrait.py
python scripts/build.py
```

`portrait.py` writes `assets/portrait-q64.png` (the only portrait file that is
published) and a proof image under `assets/preview/`. Adjust `CROP`, contrast,
and the ellipse mask in `portrait.py` if the source photo changes. Strip
EXIF/GPS before using a new source photo:

```powershell
python -c "from PIL import Image; im=Image.open('in.jpg'); im.save('assets/portrait-source.jpg', quality=92)"
```

If the source photo is missing, `portrait.py` stops with a clear error; the
committed halftone keeps the build working on a fresh clone.

## Regenerate the fonts

The source TTFs are in `assets/fonts/src/`. Rebuild the embedded subsets with:

```powershell
python scripts/subset_fonts.py
```

If you add characters to the SVG copy, add them to `CHARS` in
`scripts/subset_fonts.py` and rebuild. The fonts ship under the SIL Open Font
License; see `assets/fonts/LICENSES.md`.

## Preview locally

Open `preview.html` through a local server (or just open the file directly):

```powershell
python -m http.server 8000
```

Then visit <http://localhost:8000/preview.html>. To render PNG screenshots of
individual sections:

```powershell
python scripts/screenshot.py hero identity toolkit work momentum footer
```

The output goes to `assets/preview/` (git-ignored).

## Customize

- Colors, spacing, and section copy live in `scripts/build.py` (`BG`, `ACCENT`,
  `DISPLAY_NAME`, `FEATURED_META`, `WORK_CLUSTERS`, `TOOLS`, `LINKS`, etc.).
- The four featured projects are in `FEATURED_META`; the smaller repository map
  is in `WORK_CLUSTERS`.
- Native links are in `README.md` and in `LINKS` inside `build.py`. GitHub does
  not make links inside SVG images clickable, so both places matter.
- The workflow schedule is in `.github/workflows/profile.yml`. Change the cron
  expression to refresh at a different time.
- The private denylist is a repository secret, not a file: `PRIVACY_DENYLIST`.
  Keep the local `privacy-denylist.txt` in sync with it. If the secret is
  missing, CI still runs, but only the generic patterns and the `data.json`
  allow-list are enforced — the log prints a warning when that happens.

## Motion

All animation is CSS-only, because GitHub strips `<script>` from SVG images:

- a slow marquee ticker along the bottom of the hero;
- real contribution data drawn as waveforms in the identity card and footer;
- a breathing accent rule under each section label;
- a pulse ring around the latest contribution cell;
- `prefers-reduced-motion: reduce` disables everything.

## Automation notes

- The action runs daily at `03:17 UTC` and can be triggered manually from the
  Actions tab.
- It rebuilds the SVGs, commits `assets/*.svg` and `data.json`, and pushes the
  result with the built-in `GITHUB_TOKEN`.
- `permissions: contents: write` is the only permission granted. Both actions
  are pinned to commit SHAs, and `dependabot.yml` keeps them and the pip
  dependencies current.
- The contribution calendar is parsed from the public GitHub profile page. If
  that request fails, the last cached `data.json` is used.
- The SVGs embed their fonts and the hero portrait as data URIs, so they render
  without external requests. GitHub's image proxy may cache them; a new commit
  will pick up changes.
