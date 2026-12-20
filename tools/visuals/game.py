"""Files of the installed Skyrim Special Edition, as extracted by build.py into work/game-assets/.

Everything here reads files of the game (never versioned) and turns them into in-memory objects: interface movies,
fonts, menu labels, glyphs and textures. The terrain map is terrain.py; the castle data is data.py. The list of archive
paths extracted is ARCHIVE_PATTERNS: extend it there (core file) when an image needs another vanilla file.
"""
import json
import re
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

from PIL import Image

import swf

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "work" / "game-assets"


def _tiles(level, xs, ys):
    """Regex of the terrain LOD tiles of one level whose south-west cell is in xs x ys."""
    alt = lambda vs: "|".join(str(v) for v in vs)  # noqa: E731
    return rf"^textures/terrain/tamriel/tamriel\.{level}\.({alt(xs)})\.({alt(ys)})\.dds$"


# Haafingar and the Solitude coast (cells x -48..-1, y 8..43): the finest terrain LOD (4 cells per tile) is only
# extracted there, where the castle stands.
HAAFINGAR = (range(-48, 0, 4), range(8, 44, 4))

# Archive paths used by the visuals (regexes for `GameAssets extract`, each must match at least one file).
ARCHIVE_PATTERNS = [
    r"^textures/terrain/tamriel/tamriel\.(16|8)\.-?\d+\.-?\d+\.dds$",  # terrain LOD colour of the province
    _tiles(4, *HAAFINGAR),  # finest terrain LOD around the castle
    r"^interface/fonts_(en|console)\.swf$",  # interface and book typefaces; the console's (Consolas)
    r"^interface/(map|hudmenu|quest_journal|dialoguemenu|messagebox|console|tweenmenu|inventorymenu|"
    r"containermenu|sleepwaitmenu|bartermenu|statsmenu)\.swf$",  # interface movies (vector pieces, text fields)
    r"^interface/(fontconfig|translate_english)\.txt$",  # font aliases ($EverywhereMediumFont...), menu labels
    r"^interface/exported/(?!360_|ps[35]_|nx_)[^/]+\.dds$",  # HUD glow line (hudmenu_i2e2), keyboard and mouse icons
    r"^textures/clutter/books/largenote01\.dds$",  # parchment of the notes
]

# Hold capitals: map.swf emblem prefix, map-marker name in Skyrim.esm.
CAPITALS = {
    "Eastmarch": "Windhelm", "Falkreath": "Falkreath", "Haafingar": "Solitude", "Hjaalmarch": "Morthal",
    "The Pale": "Dawnstar", "The Reach": "Markarth", "The Rift": "Riften", "Whiterun": "Whiterun",
    "Winterhold": "Winterhold",
}


@dataclass(frozen=True)
class TextField:
    """A text field of an interface movie as the stage sees it: top-left of its text box (stage px), scale, box size
    (its own px), and the face, size, colour, letter spacing, alignment and leading its initial HTML sets."""
    x: float
    y: float
    scale: float
    width: float
    height: float
    face: str
    size: float
    colour: tuple
    spacing: float
    align: str
    leading: float


class Game:
    """The extracted game files under `root` (work/game-assets by default)."""

    def __init__(self, root=ASSETS):
        self.root = Path(root)

    def path(self, archive_path):
        p = self.root / archive_path
        if not p.exists():
            raise FileNotFoundError(f"{p} missing: add its archive path to game.ARCHIVE_PATTERNS and rerun the "
                                    "extraction (python -I tools/visuals/build.py)")
        return p

    # ------------------------------------------------------------ interface
    def movie(self, name):
        """Interface movie `interface/<name>.swf` (cached): see swf.Movie, and `python -I tools/visuals/swf.py`."""
        cache = self.__dict__.setdefault("_movies", {})
        if name not in cache:
            cache[name] = swf.Movie(self.path(f"interface/{name}.swf"))
        return cache[name]

    def text_field(self, movie_name, path, cid=swf.Movie.ROOT, offset=(0.0, 0.0)):
        """The text field at instance `path` under `cid` (the stage by default) of a movie; `offset` (stage px) moves
        it, for the fields of a symbol the movie instantiates at run time. Rotated or skewed fields are an error."""
        movie = self.movie(movie_name)
        placed, m = swf.find(movie, cid, path)
        et = movie.get(placed.char)
        if not isinstance(et, swf.EditText):
            raise TypeError(f"{movie_name}: {path} is no text field")
        if abs(m.b) >= 1e-6 or abs(m.c) >= 1e-6 or abs(m.a - m.d) >= 1e-3:
            raise ValueError(f"{movie_name}: {path} is rotated or skewed")
        html = et.text
        face = _html_attr(html, "face") or et.font
        size = float(_html_attr(html, "size") or et.font_height / swf.TWIPS)
        colour = _html_attr(html, "color")
        colour = tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5)) if colour else et.color[:3]
        spacing = float(_html_attr(html, "letterSpacing") or 0.0)
        x0, y0, x1, y1 = (v / swf.TWIPS for v in et.bounds)
        return TextField(m.tx / swf.TWIPS + offset[0] + m.a * x0, m.ty / swf.TWIPS + offset[1] + m.a * y0, m.a,
                         x1 - x0, y1 - y0, self.font_for(face), size, colour, spacing, et.align, et.leading / swf.TWIPS)

    @property
    def map_swf(self):
        return self.movie("map")

    @property
    def hud_swf(self):
        return self.movie("hudmenu")

    @cached_property
    def translations(self):
        """$KEY -> English text, as the interface movies resolve their labels."""
        lines = self.path("interface/translate_english.txt").read_text(encoding="utf-16").splitlines()
        return dict(ln.split("\t", 1) for ln in lines if ln.startswith("$") and "\t" in ln)

    def tr(self, key):
        return self.translations[key]

    @cached_property
    def font_aliases(self):
        """fontconfig.txt: alias used by the movies ($EverywhereMediumFont...) -> key of `fonts` (the bold face of a
        family that has both is "<name> Bold", as fontconfig's style asks)."""
        text = self.path("interface/fontconfig.txt").read_text(encoding="utf-8", errors="replace")
        aliases = {}
        for alias, name, style in re.findall(r'^map\s+"([^"]+)"\s*=\s*"([^"]+)"\s*(\w*)', text, re.M):
            aliases[alias] = f"{name} Bold" if style == "Bold" and f"{name} Bold" in self.fonts else name
        return aliases

    def font_for(self, name):
        """Font of a text field: an alias of fontconfig.txt or a key of `fonts`."""
        return self.font_aliases.get(name, name)

    @cached_property
    def fonts(self):
        """{name: swf.Font} of fonts_en.swf and fonts_console.swf, with the symbols the game lacks added as drawn
        shapes (symbols.py)."""
        import symbols
        fonts = {**swf.Movie(self.path("interface/fonts_console.swf")).fonts(),
                 **swf.Movie(self.path("interface/fonts_en.swf")).fonts()}
        for font in fonts.values():
            if "H" in font.glyphs:  # text faces; the rune and button fonts have no use for them
                symbols.add(font)
        return fonts

    def marker(self, height, tint=None, name="QuestTargetMarker"):
        """A world-map glyph of map.swf (quest marker by default), optionally recoloured; returns (image, origin px)."""
        cx = swf.CxForm()
        if tint:
            # Glyph bodies are a light grey (189) in a black outline: scale the body to the tint, keep the outline.
            cx = swf.CxForm(tuple(c / 189 for c in tint[:3]) + (1.0,), (0, 0, 0, 0))
        return swf.render(self.map_swf, self.map_swf.exports[name], height, 0, cx)

    def emblem(self, capital, height):
        """Hold-capital emblem of the world map (`<Capital>CapitolMarker`); returns the image (centred glyph)."""
        return swf.render(self.map_swf, self.map_swf.exports[f"{capital}CapitolMarker"], height)[0]

    @cached_property
    def glow_line(self):
        """White glow line under the quest notifications of the HUD (256x64, alpha)."""
        return Image.open(self.path("interface/exported/hudmenu_i2e2.dds")).convert("RGBA")

    def icon(self, name):
        """A texture of interface/exported/ (key and button icons: "e.png", "esc.png"...), as RGBA."""
        return Image.open(self.path(f"interface/exported/{name}.dds")).convert("RGBA")

    @cached_property
    def parchment(self):
        """Folded note parchment, trimmed of its grey texture margin."""
        im = Image.open(self.path("textures/clutter/books/largenote01.dds")).convert("RGB")
        return im.crop((60, 12, 1012, 1010))

    # ------------------------------------------------------------ world
    @cached_property
    def world(self):
        """world.json of `GameAssets world` (grid, water levels, map markers with type and plugin)."""
        return json.loads(self.path("world/world.json").read_text(encoding="utf-8"))


def _html_attr(html, name):
    found = re.search(rf'{name}="([^"]*)"', html)
    return found.group(1) if found else None
