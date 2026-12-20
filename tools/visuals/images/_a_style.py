"""Shared by nexus-cover and music-leak-map: the night tone of the banner's terrain, cached world-map glyphs, the
facts both images quote from the repository (fixes, README), and the castle's map marker."""
import re

from PIL import Image

import data
import terrain


def moonlit(img, grey_mix=0.45, cold_mix=0.35):
    """Terrain colours pulled towards a cold, desaturated night tone (the banner's)."""
    grey = Image.merge("RGB", [img.convert("L")] * 3)
    cold = Image.new("RGB", img.size, (70, 84, 104))
    return Image.blend(Image.blend(img, grey, grey_mix), Image.blend(grey, cold, 0.5), cold_mix)


def castle_marker(game):
    """The castle's own map marker (DraculasCastle.esp, "Castle Dracula", type CastleKarstaag)."""
    castle = terrain.marker(game, formkey="23A0D7:DraculasCastle.esp")
    data.expect(castle["plugin"] == "DraculasCastle.esp" and castle["name"] == "Castle Dracula"
                and castle["type"] == "CastleKarstaag" and castle["worldspace"] == "Tamriel",
                f"castle map marker: {castle}")
    return castle


def fix_headings(src):
    """{number: title} of the `## N. Title` sections of docs/FIXES.md."""
    return {int(n): t.strip() for n, t in re.findall(r"^## (\d+)\. (.+)$", src.fixes, re.M)}


def fix_status(src, number):
    """Status column of the summary table of docs/FIXES.md for fix `number`."""
    m = re.search(rf"^\| \[{number}\]\([^)]*\) \|[^|]*\|[^|]*\| ([^|]+) \|$", src.fixes, re.M)
    data.expect(m is not None, f"fix {number}: no row in the table of docs/FIXES.md")
    return m[1].strip()


def readme(text):
    """`text` as written in README.md, verbatim; else DataMismatch."""
    body = (data.ROOT / "README.md").read_text(encoding="utf-8")
    data.expect(text in body, f"{text!r} not found in README.md")
    return text


class Glyphs:
    """World-map glyphs rendered once per (type, height, tint) at canvas scale."""

    def __init__(self, canvas):
        self.c, self.cache = canvas, {}

    def put(self, marker_type, xy, height, tint=None):
        key = (marker_type, height, tint)
        if key not in self.cache:
            self.cache[key] = terrain.map_icon(self.c.game, marker_type, height * self.c.ss, tint)
        im, origin = self.cache[key]
        self.c.glyph(im, origin, xy)
