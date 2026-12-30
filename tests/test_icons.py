"""Pixel-level checks on the committed app icons (openspec app-icons spec).

Pillow only: the generator needs Chromium, CI does not, so these tests pin the
*committed* files. A wrong export, a missed file or a regression to the old
monogram fails here without any browser.
"""

import json
import re
import unittest
from pathlib import Path

from PIL import Image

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


if __name__ == "__main__":
    unittest.main()
