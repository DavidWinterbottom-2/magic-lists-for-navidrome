#!/usr/bin/env python3
"""Generate the Magic Lists app icons from `frontend/static/assets/icon.svg`.

`icon.svg` (the approved radio-and-wand design, issue #69) is the only hand-edited
artwork; every raster icon is rendered from it:

  icon-32.png / icon-192.png / icon-512.png   rounded tile, transparent corners
  apple-touch-icon.png (180)                  full-bleed square: iOS applies its own mask
  icon-maskable-512.png                       full-bleed square, mark scaled so every ink
                                              pixel sits inside Android's 80% safe circle
  favicon.ico                                 16, 32 and 48 px, each rendered at its own size

Rendering is done by headless Chromium through Node Playwright (needs `node` and a
global `playwright`, e.g. `NODE_PATH=$(npm root -g)`); Pillow only measures and packs
the ICO. This is a manual tool: CI never runs it (the tests in tests/test_icons.py
check the committed files instead). The output depends on the Chromium build, so a
re-run reproduces the same artwork, not necessarily the same bytes.

Regenerate with:  python3 scripts/generate-icons.py
"""

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

OUT_DIR = Path(__file__).resolve().parent.parent / "frontend" / "static" / "assets"
SOURCE = OUT_DIR / "icon.svg"
SAFE_RADIUS = 0.40  # Android maskable safe zone: circle of 40% of the side, centred
SAFE_MARGIN_PX = 2  # keep anti-aliased edge pixels clear of the circle

RENDER_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const jobs = JSON.parse(process.env.ICON_JOBS);
  const browser = await chromium.launch();
  for (const job of jobs) {
    const page = await browser.newPage({ viewport: { width: job.size, height: job.size }, deviceScaleFactor: 1 });
    await page.setContent('<!doctype html><style>html,body{margin:0;background:transparent}svg{display:block;width:' +
      job.size + 'px;height:' + job.size + 'px}</style>' + job.svg);
    await page.screenshot({ path: job.out, omitBackground: true, clip: { x: 0, y: 0, width: job.size, height: job.size } });
    await page.close();
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
"""


def render(jobs: list[dict]) -> None:
    """Render {svg, size, out} jobs with Chromium in one browser session."""
    env = dict(os.environ)
    if "NODE_PATH" not in env:
        env["NODE_PATH"] = subprocess.run(
            ["npm", "root", "-g"], capture_output=True, text=True, check=True
        ).stdout.strip()
    env["ICON_JOBS"] = json.dumps(jobs)
    subprocess.run(["node", "-e", RENDER_JS], env=env, check=True)


def variant(svg: str, rounded: bool) -> str:
    """The tile with or without rounded corners (touch icon and maskable are square)."""
    return svg if rounded else svg.replace('rx="36"', 'rx="0"', 1)


def mark_only(svg: str) -> str:
    """The ink mark on a transparent tile, for measuring its extent."""
    return re.sub(r"<rect width=\"180\" height=\"180\"[^>]*/>", "", svg, count=1)


def maskable(svg: str, scale: float) -> str:
    """Square amber tile with the mark scaled about the centre by `scale`."""
    square = variant(svg, rounded=False)
    return square.replace(
        '<g transform="', f'<g transform="translate(90 90) scale({scale:.5f}) translate(-90 -90) ', 1
    )


def safe_scale(svg: str, workdir: Path) -> float:
    """Largest scale (<=1) that keeps every ink pixel inside the maskable safe circle."""
    side = 512
    probe = workdir / "probe.png"
    render([{"svg": mark_only(svg), "size": side, "out": str(probe)}])
    img = Image.open(probe).convert("RGBA")
    centre = (side - 1) / 2  # same convention as the pixel test
    far = max(
        ((x - centre) ** 2 + (y - centre) ** 2) ** 0.5
        for y in range(side)
        for x in range(side)
        if img.getpixel((x, y))[3] > 0
    )
    return min(1.0, (SAFE_RADIUS * side - SAFE_MARGIN_PX) / far)


def main() -> None:
    svg = SOURCE.read_text()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        scale = safe_scale(svg, work)
        jobs = [
            {"svg": svg, "size": 32, "out": str(OUT_DIR / "icon-32.png")},
            {"svg": svg, "size": 192, "out": str(OUT_DIR / "icon-192.png")},
            {"svg": svg, "size": 512, "out": str(OUT_DIR / "icon-512.png")},
            {"svg": variant(svg, rounded=False), "size": 180, "out": str(OUT_DIR / "apple-touch-icon.png")},
            {"svg": maskable(svg, scale), "size": 512, "out": str(OUT_DIR / "icon-maskable-512.png")},
        ] + [{"svg": svg, "size": s, "out": str(work / f"ico-{s}.png")} for s in (16, 32, 48)]
        render(jobs)

        # Pillow's ICO writer resamples the base image to every size unless each size is
        # supplied as its own frame, so hand it the per-size renders explicitly.
        frames = [Image.open(work / f"ico-{s}.png").convert("RGBA") for s in (48, 32, 16)]
        frames[0].save(
            OUT_DIR / "favicon.ico",
            format="ICO",
            sizes=[(f.width, f.height) for f in frames],
            append_images=frames[1:],
        )

    print(f"maskable mark scale: {scale:.4f}")
    for name in ("favicon.ico", "apple-touch-icon.png", "icon-32.png", "icon-192.png", "icon-512.png", "icon-maskable-512.png"):
        print(f"  {name}  {(OUT_DIR / name).stat().st_size:,} bytes")


if __name__ == "__main__":
    sys.exit(main())
