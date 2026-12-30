## Why

Magic Lists has no designed icon: every icon file is the two-letter "ML" monogram. David approved a radio with a
magic wand on 2026-12-14 (issue #69; part of docker-infra#396, feeds docker-infra#543). Define was approved with four
recorded answers; they are folded in below.

## What Changes

- **Add** `frontend/static/assets/icon.svg`, the approved 180x180 design, as the committed source of truth.
- **Replace** all five icon files with exports of it: `favicon.ico`, `apple-touch-icon.png`, `icon-192.png`,
  `icon-512.png`, `icon-maskable-512.png`.
- **Add** `frontend/static/assets/icon-32.png` and a `<link rel="icon" type="image/png" sizes="32x32">` in
  `frontend/templates/index.html` (`sizes="any"` ICO link stays).
- **Rewrite** `scripts/generate-icons.py` to render from `icon.svg` instead of drawing the monogram, so re-running it
  cannot revert the icon.
- **Add** `tests/test_icons.py`.
- **Bump** patch 0.7.3 -> 0.7.4 with `bump-my-version bump patch`.

## Non-goals

No change to auth, routes, `Cache-Control: no-cache`, `_PUBLIC_EXACT`, or the `root-icons` spec (the public routes serve
whatever bytes are in the asset files). `ml-logo.svg` (header wordmark) is untouched. No manifest change: it already
points at the three PWA files with the right sizes.

## Capabilities

### New Capabilities
- `app-icons`: what the committed icon files must be (sizes, shape, safe zone, regenerability).

## Decisions

Agreed at define (David, orchestrating session: "approve 69 define, answers ok"):

1. `apple-touch-icon.png` is full-bleed square (iOS rounds it). docker-infra#543 must round the 180 px copy itself
   (CSS radius) or use `icon-192.png`.
2. PWA icons (`icon-192`, `icon-512`, `icon-maskable-512`) are in scope.
3. `ml-logo.svg` is untouched.
4. The 32 px PNG gets a `<link rel="icon" type="image/png" sizes="32x32">`.

Proposed at spec (mine, for David to confirm or change at the spec gate):

5. **Renderer: headless Chromium via Playwright**, run by `scripts/generate-icons.py`; Pillow packs the ICO. Playwright
   is not added to `requirements-dev.txt`, so CI never runs the generator; it stays a manual tool like today. Cost: the
   committed PNGs are reproducible only with the same Chromium build, not byte-for-byte everywhere. The tests therefore
   check dimensions, ICO sizes, colours and the safe zone, not hashes. This relaxes define's "reproduces byte-for-byte"
   to "reproduces the same artwork".
6. **Variants are derived in the script, not committed as extra SVGs.** Touch icon: `icon.svg` with `rx=0`. Maskable:
   `rx=0` background with the mark scaled about the centre so every ink pixel sits inside the central 80% circle.
7. **ICO holds exactly 16, 32, 48**, each rendered at its own size (today's file also has 64; dropped to match the issue).
8. **Safe-zone and colour checks are pixel tests** on the committed PNGs (Pillow is already a dependency), so a wrong
   export fails CI without needing Chromium.
9. **Screenshots**: this is a visual change, so the spec PR carries renders of the approved SVG at 180, 32 and 16 px
   (light and dark page backgrounds) under `screenshots/`, rendered from the issue's SVG only. 390 px layout is
   irrelevant (no layout change).

Correction found at implement: Pillow was *not* in any requirements file (only the manual generator used it), so decision 8's
assumption was wrong. `Pillow>=10.0.0` is added to `requirements-dev.txt` only (tests and generator; never the image).
