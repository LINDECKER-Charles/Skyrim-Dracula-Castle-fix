"""Files of the installed Skyrim Special Edition, as extracted by build.py into work/game-assets/.

Everything here reads files of the game (never versioned) and turns them into in-memory objects: interface movies,
fonts, the HUD's glow line. The castle data is data.py. The archive paths extracted are ARCHIVE_PATTERNS: extend it when
an image needs another vanilla file.
"""
import re
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

from PIL import Image

import swf

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "work" / "game-assets"

# Archive paths used by the visuals (regexes for `GameAssets extract`, each must match at least one file).
ARCHIVE_PATTERNS = [
    r"^interface/fonts_(en|console)\.swf$",  # interface and book typefaces; the console's (Consolas)
    r"^interface/dialoguemenu\.swf$",  # the dialogue menu (vector pieces, text fields)
    r"^interface/fontconfig\.txt$",  # font aliases ($EverywhereMediumFont...)
    r"^interface/exported/hudmenu_i2e2\.dds$",  # HUD glow line
]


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

    @cached_property
    def glow_line(self):
        """White glow line under the quest notifications of the HUD (256x64, alpha)."""
        return Image.open(self.path("interface/exported/hudmenu_i2e2.dds")).convert("RGBA")


def _html_attr(html, name):
    found = re.search(rf'{name}="([^"]*)"', html)
    return found.group(1) if found else None
