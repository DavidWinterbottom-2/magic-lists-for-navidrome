"""Pixel-level checks on the committed app icons (openspec app-icons spec).

Pillow only: the generator needs Chromium, CI does not, so these tests pin the
*committed* files. A wrong export, a missed file or a regression to the old
monogram fails here without any browser.
"""

import ast
import hashlib
import json
import re
import unittest
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "frontend" / "static" / "assets"
AMBER = (240, 178, 74)  # --accent (dark theme), #f0b24a
INK = (36, 23, 3)       # --accent-ink, #241703


def _rgba(name: str) -> Image.Image:
    return Image.open(ASSETS / name).convert("RGBA")


def _corners(img: Image.Image):
    w, h = img.size
    return [img.getpixel(p) for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))]


class IconFileTests(unittest.TestCase):
    def test_source_svg_is_the_approved_design(self):
        svg = (ASSETS / "icon.svg").read_text()
        self.assertIn('viewBox="0 0 180 180"', svg)
        self.assertIn("#f0b24a", svg)
        self.assertIn("#241703", svg)
        self.assertIn('rx="36"', svg)

    def test_png_sizes(self):
        for name, size in (
            ("apple-touch-icon.png", 180),
            ("icon-32.png", 32),
            ("icon-192.png", 192),
            ("icon-512.png", 512),
            ("icon-maskable-512.png", 512),
        ):
            with self.subTest(name=name):
                img = Image.open(ASSETS / name)
                self.assertEqual(img.format, "PNG")
                self.assertEqual(img.size, (size, size))

    def test_favicon_holds_exactly_16_32_48(self):
        ico = Image.open(ASSETS / "favicon.ico")
        self.assertEqual(ico.format, "ICO")
        self.assertEqual(sorted(ico.info["sizes"]), [(16, 16), (32, 32), (48, 48)])

    def test_manifest_icons_exist_at_declared_size(self):
        manifest = json.loads((ROOT / "frontend" / "static" / "manifest.webmanifest").read_text())
        self.assertTrue(manifest["icons"])
        for icon in manifest["icons"]:
            with self.subTest(src=icon["src"]):
                path = ROOT / "frontend" / icon["src"].lstrip("/")
                self.assertTrue(path.is_file(), path)
                w, h = (int(n) for n in icon["sizes"].split("x"))
                self.assertEqual(Image.open(path).size, (w, h))


class IconShapeTests(unittest.TestCase):
    def test_touch_and_maskable_are_full_bleed_amber(self):
        for name in ("apple-touch-icon.png", "icon-maskable-512.png"):
            with self.subTest(name=name):
                img = _rgba(name)
                self.assertEqual(img.getchannel("A").getextrema(), (255, 255))
                for px in _corners(img):
                    self.assertEqual(px, AMBER + (255,))

    def test_rounded_icons_have_transparent_corners(self):
        for name in ("icon-32.png", "icon-192.png", "icon-512.png"):
            with self.subTest(name=name):
                for px in _corners(_rgba(name)):
                    self.assertEqual(px[3], 0)
        ico = Image.open(ASSETS / "favicon.ico")
        for size in ((16, 16), (32, 32), (48, 48)):
            with self.subTest(ico=size):
                ico.size = size
                # At 16 px the corner arc (radius 3.2 px) still grazes pixel (0, 0):
                # anti-aliasing leaves faint coverage there, so "transparent" is < 25%.
                self.assertLess(ico.convert("RGBA").getpixel((0, 0))[3], 64)

    def test_maskable_ink_stays_inside_the_80_percent_circle(self):
        img = _rgba("icon-maskable-512.png")
        side = img.size[0]
        centre = (side - 1) / 2
        limit = 0.40 * side
        ink_pixels = 0
        for y in range(side):
            for x in range(side):
                r = img.getpixel((x, y))[0]
                if r < 138:  # closer to ink (36) than to amber (240)
                    ink_pixels += 1
                    dist = ((x - centre) ** 2 + (y - centre) ** 2) ** 0.5
                    self.assertLessEqual(dist, limit, (x, y))
        self.assertGreater(ink_pixels, 500, "maskable icon has no mark in it")

    def test_every_icon_actually_contains_ink(self):
        for name in ("apple-touch-icon.png", "icon-32.png", "icon-192.png", "icon-512.png"):
            with self.subTest(name=name):
                img = _rgba(name)
                px = img.load()
                dark = sum(1 for y in range(img.height) for x in range(img.width)
                           if px[x, y][3] and px[x, y][0] < 138)
                self.assertGreater(dark, 20)


# 12x12 ink-density grid of icon-512.png (ink = dark pixel with alpha > 50 percent): a coarse
# fingerprint of the radio-and-wand artwork, so a raster carrying other art (the old "ML"
# monogram, a blob) fails. Regenerating from an unchanged icon.svg stays well inside the
# tolerance; a deliberate redesign updates GOLDEN_GRID and SVG_SHA256 together.
GOLDEN_GRID = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.05, 0.82, 0.04, 0.0, 0.0, 0.0, 0.0, 0.0, 0.01, 0.17, 0.4, 0.22, 0.82, 0.86, 0.83, 0.11, 0.0, 0.11, 0.52, 0.74, 0.83, 0.66, 0.44, 0.08, 0.41, 1.0, 0.41, 0.02, 0.0, 0.11, 0.33, 0.11, 0.0, 0.0, 0.0, 0.0, 0.0, 0.36, 0.0, 0.0, 0.0, 0.12, 0.7, 0.82, 0.82, 0.82, 0.82, 0.82, 0.82, 0.69, 0.11, 0.0, 0.0, 0.67, 0.29, 0.44, 0.65, 0.24, 0.08, 0.18, 0.18, 0.34, 0.64, 0.0, 0.0, 0.76, 0.35, 0.68, 0.21, 0.84, 0.36, 0.64, 0.64, 0.24, 0.74, 0.0, 0.0, 0.76, 0.39, 0.61, 0.1, 0.84, 0.3, 0.23, 0.51, 0.21, 0.74, 0.0, 0.0, 0.69, 0.22, 0.55, 0.76, 0.32, 0.14, 0.11, 0.3, 0.29, 0.67, 0.0, 0.0, 0.18, 0.8, 0.83, 0.83, 0.83, 0.83, 0.83, 0.83, 0.8, 0.16, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
SVG_SHA256 = "9609c71b92b5f4c48c2794772a82ded1e98be2bc980c349b2d9b1f69edc768ca"


def _ink_mask(img: Image.Image) -> Image.Image:
    r, _g, _b, a = img.convert("RGBA").split()
    return ImageChops.multiply(
        r.point(lambda v: 255 if v < 138 else 0), a.point(lambda v: 255 if v > 127 else 0)
    )


class IconArtworkTests(unittest.TestCase):
    """Pins *which artwork* the rasters carry (spec: every raster is an export of icon.svg)."""

    def test_svg_source_is_unchanged_approved_design(self):
        svg = re.sub(r"\s+", "", (ASSETS / "icon.svg").read_text())
        self.assertEqual(hashlib.sha256(svg.encode()).hexdigest(), SVG_SHA256)

    def test_512_png_matches_golden_artwork(self):
        grid = _ink_mask(_rgba("icon-512.png")).resize((12, 12), Image.BOX).tobytes()
        worst = max(abs(v / 255 - g) for v, g in zip(grid, GOLDEN_GRID))
        self.assertLess(worst, 0.12)

    def test_other_rounded_and_touch_icons_carry_the_same_artwork(self):
        ref = _rgba("icon-512.png").resize((60, 60), Image.LANCZOS)
        box = (8, 8, 52, 52)  # inside the rounded corners
        for name in ("icon-192.png", "apple-touch-icon.png"):
            with self.subTest(name=name):
                got = _rgba(name).resize((60, 60), Image.LANCZOS)
                diff = ImageStat.Stat(ImageChops.difference(ref.crop(box), got.crop(box))).mean
                self.assertLess(max(diff), 6)
        ico = Image.open(ASSETS / "favicon.ico")
        ico.size = (48, 48)
        got = ico.convert("RGBA").resize((60, 60), Image.LANCZOS)
        self.assertLess(max(ImageStat.Stat(ImageChops.difference(ref.crop(box), got.crop(box))).mean), 12)
        ico.size = (32, 32)
        self.assertLess(max(ImageStat.Stat(ImageChops.difference(
            _rgba("icon-32.png"), ico.convert("RGBA"))).mean), 1)

    def test_maskable_is_the_scaled_mark(self):
        full = _ink_mask(_rgba("icon-512.png")).getbbox()
        mask = _ink_mask(_rgba("icon-maskable-512.png")).getbbox()
        self.assertTrue(mask)
        ratio = (mask[2] - mask[0]) / (full[2] - full[0])
        self.assertAlmostEqual(ratio, 0.764, delta=0.04)
        # the mark is centred on the tile, not pushed to a side
        self.assertAlmostEqual((mask[0] + mask[2]) / 2, 256, delta=25)
        self.assertAlmostEqual((mask[1] + mask[3]) / 2, 256, delta=25)

    def test_manifest_declares_maskable_on_the_maskable_file(self):
        manifest = json.loads((ROOT / "frontend" / "static" / "manifest.webmanifest").read_text())
        for icon in manifest["icons"]:
            with self.subTest(src=icon["src"]):
                self.assertEqual("maskable" in icon["src"], icon.get("purpose") == "maskable")


class HeadLinkTests(unittest.TestCase):
    def setUp(self):
        self.html = (ROOT / "frontend" / "templates" / "index.html").read_text()

    def _link(self, rel):
        return [m for m in re.findall(r"<link\b[^>]*>", self.html) if f'rel="{rel}"' in m]

    def test_head_links_present_and_targets_exist(self):
        links = self._link("icon") + self._link("apple-touch-icon")
        joined = " ".join(links)
        self.assertIn('href="/static/assets/favicon.ico" sizes="any"', joined)
        self.assertRegex(joined, r'href="/static/assets/icon-32\.png"[^>]*type="image/png"[^>]*sizes="32x32"|'
                                 r'type="image/png"[^>]*sizes="32x32"[^>]*href="/static/assets/icon-32\.png"|'
                                 r'type="image/png"[^>]*href="/static/assets/icon-32\.png"[^>]*sizes="32x32"')
        self.assertIn('href="/static/assets/apple-touch-icon.png"', joined)
        for href in re.findall(r'href="(/static/[^"]+)"', joined):
            self.assertTrue((ROOT / "frontend" / href.lstrip("/")).is_file(), href)


class GeneratorTests(unittest.TestCase):
    def test_generator_renders_the_svg_not_the_monogram(self):
        src = (ROOT / "scripts" / "generate-icons.py").read_text()
        self.assertIn("icon.svg", src)
        self.assertNotIn('"ML"', src)
        self.assertNotIn("ImageFont", src)
        self.assertNotRegex(src, r"""['"]ML['"]""")

    def test_generator_parses_and_writes_every_expected_file(self):
        src = (ROOT / "scripts" / "generate-icons.py").read_text()
        ast.parse(src)  # a syntax error would otherwise only show on the next manual run
        for name in ("favicon.ico", "apple-touch-icon.png", "icon-32.png", "icon-192.png",
                     "icon-512.png", "icon-maskable-512.png"):
            self.assertIn(name, src)
        self.assertIn("(16, 32, 48)", src)
        self.assertIn("SOURCE.read_text()", src)  # artwork is read from icon.svg, not drawn here


if __name__ == "__main__":
    unittest.main()
