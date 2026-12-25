"""Drawing kit shared by the image modules of tools/visuals/images/.

An image module lays a `Canvas` over a rendered view (images/_scene.py), draws shades, text in the game's typefaces and
pieces of its interface on it, then returns it; build.py checks it, stamps it (`stamp`, when the module says
STAMP = True) and writes it (`save`).

Coordinates are output pixels. A canvas made with ss > 1 draws everything ss times larger and `finish()` reduces it
(smooth lines and shapes). Text anchors: first letter l / m / r (left, centre, right of the ink), second s / m / t
(baseline, middle of the capitals, top of the capitals). A character missing from a face is an error; the symbols the
game's faces lack are drawn shapes (symbols.py).

BEFORE and AFTER are the Okabe-Ito vermillion and bluish green, colour-blind safe; they always come with ✗ / ✓ and the
words BEFORE / WITH THE FIX (`tag`), never as colour alone.
"""
import hashlib
import math
from functools import cache, cached_property
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import data
import game as game_module
import swf
import symbols

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "images"
EMBLEM = OUT / "emblem.png"

# Typefaces of fonts_en.swf: the menus' text ($EverywhereMediumFont), its bold ($EverywhereBoldFont: titles), the
# light face ($EverywhereFont, $DialogueFont).
UI, BOLD, LIGHT = "Futura Condensed", "Futura Condensed Bold", "Futura CondensedLight"

WHITE, GREY, DARK = (236, 236, 232), (172, 174, 176), (8, 10, 12)
FRAME = (200, 200, 196)  # thin borders and dividers on dark backgrounds, with an alpha
BEFORE, AFTER = (213, 94, 0), (0, 158, 115)
BLOOD = (150, 26, 30)

BEFORE_LABEL, AFTER_LABEL = "BEFORE", "WITH THE FIX"
NOTICE = "Rendered in Blender from the files of the game and of Dracula's Castle — not an in-game screenshot"
STAGE = (1280, 720)  # Scaleform stage of the interface movies


class Assets:
    """What `render(assets)` receives: the game files (`game`), the castle data (`data`) and the repository sources
    (`src`), all read lazily from work/game-assets/."""

    def __init__(self, root=game_module.ASSETS):
        self.root = Path(root)

    @cached_property
    def game(self):
        return game_module.Game(self.root)

    @cached_property
    def data(self):
        return data.Castle(self.root)

    @cached_property
    def src(self):
        return data.Sources()


@cache
def emblem(height):
    """The emblem of the patch without its margins, reduced with premultiplied alpha: no dark edge."""
    if not EMBLEM.exists():
        raise FileNotFoundError(f"{EMBLEM} missing: render it (tools/visuals/emblem.py)")
    with Image.open(EMBLEM) as image:
        drawn = image.crop(image.getchannel("A").getbbox()).convert("RGBa")
    return drawn.resize((round(drawn.width * height / drawn.height), height), Image.Resampling.LANCZOS).convert("RGBA")


# ---------------------------------------------------------------- masks and backgrounds
def darken(img, mask, colour=DARK):
    """Lay `colour` over img through an L mask (255 = full colour)."""
    img.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", img.size, colour[:3]).split(), mask)))


def ramp(size, stops, horizontal):
    """L mask interpolating (position 0..1, alpha 0..255) stops along one axis."""
    w, h = size
    n = w if horizontal else h
    v = np.interp(np.linspace(0, 1, n), [p for p, _ in stops], [a for _, a in stops]).round().astype(np.uint8)
    a = np.broadcast_to(v[None, :], (h, w)) if horizontal else np.broadcast_to(v[:, None], (h, w))
    return Image.fromarray(np.ascontiguousarray(a), "L")


def vignette(size, strength=200, inner=0.55):
    """L mask darkening the corners (0 in the middle)."""
    w, h = size
    ys, xs = np.mgrid[0:h, 0:w]
    d = np.hypot((xs - w / 2) / (w / 2), (ys - h / 2) / (h / 2)) / math.sqrt(2)
    a = np.clip((d - inner * 0.75) / (1 - inner * 0.75), 0, 1) ** 1.6 * strength
    return Image.fromarray(a.round().astype(np.uint8), "L")


def dark(size, ss=1, top=(26, 24, 28), bottom=(8, 8, 10), vignette_strength=140):
    """Dark gothic background (RGBA, size x ss): a vertical gradient with a faint violet cast, a vignette. No scene."""
    w, h = size[0] * ss, size[1] * ss
    t = np.linspace(0, 1, h)[:, None, None]
    rgb = np.array(top) * (1 - t) + np.array(bottom) * t
    img = Image.fromarray(np.broadcast_to(rgb, (h, w, 3)).round().astype(np.uint8), "RGB").convert("RGBA")
    darken(img, vignette((w, h), vignette_strength, 0.6))
    return img


# ---------------------------------------------------------------- the canvas
class Canvas:
    """Drawing on an RGBA image `img` that is `ss` times the output size. Every coordinate and size is in output px."""

    def __init__(self, assets, img, ss=1):
        self.assets, self.game, self.img, self.ss = assets, assets.game, img, ss
        self.draw = ImageDraw.Draw(img)

    @staticmethod
    def on_dark(assets, size, ss=2):
        """A canvas over the dark background (`dark`)."""
        return Canvas(assets, dark(size, ss=ss), ss=ss)

    @property
    def size(self):
        return round(self.img.width / self.ss), round(self.img.height / self.ss)

    def s(self, *values):
        """Output px -> canvas px."""
        return [round(v * self.ss) for v in values]

    def finish(self):
        """The output image (RGB): reduced from the ss canvas."""
        img = self.img if self.ss == 1 else self.img.resize(self.size, Image.Resampling.LANCZOS)
        return img.convert("RGB")

    # ------------------------------------------------------------ text
    def font(self, face):
        return self.game.fonts[face]

    def measure(self, s, size, font=UI, tracking=0.0):
        """Advance width of one line (output px): glyph advances, kerning and tracking (fraction of the size)."""
        f = self.font(font)
        missing = sorted({ch for ch in s if ch not in f.glyphs})
        if missing:
            raise KeyError(f"font {font!r} has no glyph for {missing}")
        k = size / f.em
        width = sum(f.glyphs[ch][1] * k + tracking * size for ch in s)
        width += sum(f.kerning.get((a, b), 0) * k for a, b in zip(s, s[1:]))
        return width - (tracking * size if s else 0)

    def cap_height(self, size, font=UI):
        return symbols._cap_height(self.font(font)) * size / self.font(font).em

    def text(self, xy, s, size, fill, font=UI, anchor="ls", tracking=0.0, halo=None, upper=False):
        """Draw one line; returns its ink width (output px). halo: (RGBA colour, radius px) behind the letters."""
        s = s.upper() if upper else s
        f = self.font(font)
        mask, base = swf.text_mask(f, s, size * self.ss, tracking)
        bbox = mask.getbbox()
        if bbox is None:
            return 0
        ink_w = bbox[2] - bbox[0]
        x, y = xy[0] * self.ss, xy[1] * self.ss
        x -= bbox[0] + {"l": 0, "m": ink_w / 2, "r": ink_w}[anchor[0]]
        cap = self.cap_height(size, font) * self.ss
        y -= base - {"s": 0, "m": cap / 2, "t": cap}[anchor[1]]
        pos = (round(x), round(y))
        if halo:
            colour, radius = halo
            r = radius * self.ss
            spread = mask.filter(ImageFilter.MaxFilter(2 * math.ceil(r / 2) + 1)).filter(ImageFilter.GaussianBlur(r / 2))
            self._fill(spread, colour, pos)
        self._fill(mask, fill, pos)
        return ink_w / self.ss

    def _fill(self, mask, colour, pos):
        layer = Image.new("RGBA", mask.size, tuple(colour[:3]) + (255,))
        alpha = mask if len(colour) == 3 else mask.point(lambda v: v * colour[3] // 255)
        layer.putalpha(alpha)
        self.img.alpha_composite(layer, (max(pos[0], 0), max(pos[1], 0)), (max(-pos[0], 0), max(-pos[1], 0)))

    def fit(self, s, width, size, font=UI, tracking=0.0, minimum=8.0):
        """Largest size <= `size` (0.5 px steps) at which `s` fits `width`; an error below `minimum`."""
        while self.measure(s, size, font, tracking) > width:
            size -= 0.5
            if size < minimum:
                raise ValueError(f"{s!r} does not fit {width} px at {minimum} px or more")
        return size

    # ------------------------------------------------------------ glyphs and game pieces
    def emblem(self, left, middle, height):
        """The emblem of the patch over a soft dark halo. Returns its width."""
        drawn = emblem(height * self.ss)
        at = round(left * self.ss), round((middle - height / 2) * self.ss)
        halo = Image.new("L", self.img.size)
        halo.paste(drawn.getchannel("A"), at)
        self.shade(halo.filter(ImageFilter.GaussianBlur(height * self.ss / 11)))
        self.img.alpha_composite(drawn, at)
        return drawn.width / self.ss

    def glyph(self, im, origin, xy):
        """Paste an image (at canvas scale) so that its `origin` (canvas px) lands on xy (output px)."""
        self.img.alpha_composite(im, (round(xy[0] * self.ss - origin[0]), round(xy[1] * self.ss - origin[1])))

    def glow_rule(self, cx, y, width, height=26, alpha=1.0):
        """The HUD's notification glow line (hudmenu_i2e2.dds), stretched and centred on cx."""
        line = self.game.glow_line.resize((round(width * self.ss), round(height * self.ss)), Image.Resampling.BICUBIC)
        if alpha < 1:
            line.putalpha(line.getchannel("A").point(lambda v: round(v * alpha)))
        self.img.alpha_composite(line, (round((cx - width / 2) * self.ss), round((y - height / 2) * self.ss)))

    # ------------------------------------------------------------ shapes
    def shade(self, mask, colour=DARK):
        """darken() on this canvas; the mask is at canvas scale."""
        darken(self.img, mask, colour)

    def box(self, box, outline, fill=None, width=2, radius=8, dashed=False):
        """Rounded rectangle: outline colour (RGB or RGBA), optional fill (RGBA), optionally dashed."""
        def paint(d):
            if fill:
                d.rounded_rectangle(self.s(*box), radius * self.ss, fill=fill)
            if not dashed:
                d.rounded_rectangle(self.s(*box), radius * self.ss, outline=_rgba(outline), width=round(width * self.ss))
        self._layer(paint)
        if dashed:
            x0, y0, x1, y1 = box
            self.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], outline, width, dashed=True)

    def line(self, points, colour, width=2, dashed=False, dash=(12, 8)):
        """Polyline through output-px points; dashed: (dash, gap) lengths."""
        segments = _dashes(points, *dash) if dashed else [points]
        self._layer(lambda d: [d.line([tuple(self.s(*p)) for p in seg], fill=_rgba(colour), width=round(width * self.ss),
                                      joint="curve") for seg in segments])

    def ellipse(self, xy, r, fill=None, outline=None, width=2, ry=None):
        """Disc or ring of radius r (ry: vertical radius, default r) centred on xy: fill and / or outline colour."""
        if fill is None and outline is None:
            raise ValueError("ellipse: neither fill nor outline")
        x, y = xy
        ry = r if ry is None else ry
        self._layer(lambda d: d.ellipse(self.s(x - r, y - ry, x + r, y + ry), fill=fill and _rgba(fill),
                                        outline=outline and _rgba(outline), width=round(width * self.ss)))

    def arc(self, xy, r, start, end, colour, width=2):
        """Arc of the circle of radius r centred on xy, from `start` to `end` degrees (clockwise from 3 o'clock)."""
        x, y = xy
        self._layer(lambda d: d.arc(self.s(x - r, y - r, x + r, y + r), start, end, fill=_rgba(colour),
                                    width=round(width * self.ss)))

    def token(self, xy, r, fill, outline, letter=None, letter_colour=DARK, width=3, letter_size=None, tracking=0.0):
        """Round token (an actor, the player...) with an optional initial or short word in the bold face."""
        x, y = xy
        self.box((x - r, y - r, x + r, y + r), outline, fill=fill, width=width, radius=r)
        if letter:
            self.text((x, y), letter, letter_size or r * 0.95, letter_colour, BOLD, "mm", tracking)

    def _layer(self, paint):
        layer = Image.new("RGBA", self.img.size)
        paint(ImageDraw.Draw(layer))
        self.img.alpha_composite(layer)

    # ------------------------------------------------------------ BEFORE / WITH THE FIX
    def tag(self, xy, ok, size=26, anchor="m", text=None):
        """Pill "✗ BEFORE" (vermillion) or "✓ WITH THE FIX" (green), white letters, centred vertically on xy;
        anchor l / m / r. `text` replaces the word. Returns the pill's box."""
        word = text or (AFTER_LABEL if ok else BEFORE_LABEL)
        label = f"{'✓' if ok else '✗'}  {word}"
        tracking = 0.08
        w = self.measure(label, size, BOLD, tracking) + size * 1.1
        h = size * 1.45
        x0 = xy[0] - {"l": 0, "m": w / 2, "r": w}[anchor]
        box = (x0, xy[1] - h / 2, x0 + w, xy[1] + h / 2)
        self._layer(lambda d: d.rounded_rectangle(self.s(*box), h / 2 * self.ss,
                                                  fill=(AFTER if ok else BEFORE) + (240,)))
        self.text((x0 + w / 2, xy[1]), label, size, (255, 255, 255), BOLD, "mm", tracking)
        return box


# ---------------------------------------------------------------- interface pieces
class Screen(Canvas):
    """Canvas in stage coordinates of the interface movies (1280x720), scaled by `k` and shifted by `origin` (output
    px): interface pieces land where the movie places them, text fields keep the movie's font, size and spacing."""

    def __init__(self, assets, img, k, origin=(0, 0), ss=1):
        super().__init__(assets, img, ss)
        self.k, self.origin = k, origin

    def at(self, x, y):
        """Stage px -> output px."""
        return self.origin[0] + x * self.k, self.origin[1] + y * self.k

    def _movie(self, movie):
        return self.game.movie(movie) if isinstance(movie, str) else movie

    def place(self, movie, path, cid=swf.Movie.ROOT, frame=0):
        """The character at instance `path` under `cid`, drawn where the movie places it, with its colour transform."""
        movie = self._movie(movie)
        placed, m = swf.find(movie, cid, path)
        im, (ox, oy) = swf.render_at(movie, placed.char, self.k * self.ss, frame, m, placed.cxform)
        rx, ry = self.origin
        _composite(self.img, im, round(rx * self.ss - ox), round(ry * self.ss - oy))

    def line_height(self, f):
        """Distance between two lines of a multiline text field `f` (game.TextField), in output px."""
        font = self.font(f.face)
        return ((font.ascent + font.descent) / font.em * f.size + f.leading) * f.scale * self.k

    def field(self, f, s, line=0, colour=None, alpha=255, x_shift=0.0):
        """Line `line` of text field `f` (game.TextField, from game.text_field) set to `s`, as the field draws it: 2 px
        gutter, first baseline at gutter + ascent, lines (ascent + descent + leading) apart. `colour` replaces the
        field's own. Returns the ink box (output px)."""
        font = self.font(f.face)
        size = f.size * f.scale
        line_h = ((font.ascent + font.descent) / font.em * f.size + f.leading) * f.scale
        baseline = f.y + (2 + font.ascent / font.em * f.size) * f.scale + line * line_h
        left, right = f.x + 2 * f.scale + x_shift, f.x + (f.width - 2) * f.scale
        anchor = {"left": "l", "center": "m", "right": "r"}[f.align]
        ax = {"l": left, "m": (left + right) / 2, "r": right}[anchor]
        rgb = (colour or f.colour)[:3]
        sx, sy = self.at(ax, baseline)
        w = self.text((sx, sy), s, size * self.k, rgb + (alpha,), f.face, anchor + "s", f.spacing / f.size)
        x0 = {"l": sx, "m": sx - w / 2, "r": sx - w}[anchor]
        cap = self.cap_height(size * self.k, f.face)
        return x0, sy - cap, x0 + w, sy


class Window:
    """A window (x0, y0, x1, y1) of the stage cut out of the screen: drawn at `k` output px per stage px on its own
    layer (`screen`, a Screen: whatever falls outside is cut), then laid with its top-left corner at `dest` (output px)
    of `canvas` by `paste`. Coordinates and boxes it returns are the canvas's output px."""

    def __init__(self, canvas, window, k, dest):
        self.canvas, self.window, self.k, self.dest = canvas, window, k, dest
        self.game = canvas.game
        x0, y0, x1, y1 = window
        self.size = ((x1 - x0) * k, (y1 - y0) * k)
        img = Image.new("RGBA", (round(self.size[0] * canvas.ss), round(self.size[1] * canvas.ss)))
        self.screen = Screen(canvas.assets, img, k, (-x0 * k, -y0 * k), canvas.ss)

    @property
    def box(self):
        return self.dest[0], self.dest[1], self.dest[0] + self.size[0], self.dest[1] + self.size[1]

    def at(self, x, y):
        """Stage px -> canvas output px."""
        sx, sy = self.screen.at(x, y)
        return self.dest[0] + sx, self.dest[1] + sy

    def place(self, movie, path, cid=swf.Movie.ROOT, frame=0):
        self.screen.place(movie, path, cid, frame)

    def field(self, f, s, line=0, colour=None, alpha=255, x_shift=0.0):
        """Screen.field; returns the ink box on the canvas."""
        x0, y0, x1, y1 = self.screen.field(f, s, line, colour, alpha, x_shift)
        return self.dest[0] + x0, self.dest[1] + y0, self.dest[0] + x1, self.dest[1] + y1

    def line_height(self, f):
        return self.screen.line_height(f)

    def paste(self, border=FRAME + (70,)):
        """Lay the window on the canvas, with a thin frame (None: no frame)."""
        c = self.canvas
        c.img.alpha_composite(self.screen.img, (round(self.dest[0] * c.ss), round(self.dest[1] * c.ss)))
        if border:
            c.box(self.box, border, width=1, radius=0)


# ---------------------------------------------------------------- output
def stamp(img, assets, size=None):
    """The illustration notice, bottom right: mandatory on every image that imitates the game's interface."""
    c = Canvas(assets, img if img.mode == "RGBA" else img.convert("RGBA"))
    size = size or max(15, round(img.width / 92))
    margin = round(size * 0.9)
    c.text((img.width - margin, img.height - margin), NOTICE, size, (205, 205, 200), LIGHT, "rs", 0.03,
           (DARK + (235,), 4))
    return c.img


def save(img, name, stamp_assets=None):
    """The only writer of docs/images/<name>.jpg (build.py calls it). Stamped when stamp_assets is given.
    Deterministic: same pixels, same bytes. Returns (path, sha256)."""
    if stamp_assets is not None:
        img = stamp(img, stamp_assets)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.jpg"
    img.convert("RGB").save(path, quality=92, subsampling=0, optimize=True, progressive=True)
    return path, hashlib.sha256(path.read_bytes()).hexdigest()


def _composite(dst, im, x, y):
    """alpha_composite of `im` with its top-left at (x, y) of `dst`, clipped on every side."""
    sx, sy = max(-x, 0), max(-y, 0)
    x, y = max(x, 0), max(y, 0)
    w, h = min(im.width - sx, dst.width - x), min(im.height - sy, dst.height - y)
    if w > 0 and h > 0:
        dst.alpha_composite(im.crop((sx, sy, sx + w, sy + h)), (x, y))


def _rgba(colour):
    return tuple(colour) if len(colour) == 4 else tuple(colour) + (255,)


def _dashes(points, dash, gap):
    out, carry, on = [], 0.0, True
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        length = math.hypot(bx - ax, by - ay)
        t = 0.0
        while t < length:
            step = min((dash if on else gap) - carry, length - t)
            if on:
                p0 = (ax + (bx - ax) * t / length, ay + (by - ay) * t / length)
                p1 = (ax + (bx - ax) * (t + step) / length, ay + (by - ay) * (t + step) / length)
                if carry and out:
                    out[-1].append(p1)
                else:
                    out.append([p0, p1])
            t += step
            carry += step
            if carry >= (dash if on else gap) - 1e-9:
                carry, on = 0.0, not on
    return out
