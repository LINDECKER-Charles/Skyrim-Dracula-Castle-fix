"""Drawing kit shared by the image modules of tools/visuals/images/.

An image module builds its picture with a `Canvas` over a background (`dark`, `parchment`, a terrain map), draws text
in the game's typefaces, panels, boxes, arrows, legend chips and the BEFORE / WITH THE FIX layout (`split`), then
returns it; build.py checks it, stamps it (`stamp`, when the module says STAMP = True) and writes it (`save`).

Coordinates are output pixels. A canvas made with ss > 1 draws everything ss times larger and `finish()` reduces it
(smooth lines and shapes); images handed to `Canvas.glyph` must then be rendered at ss scale (`Canvas.icon` does it).
Text anchors: first letter l / m / r (left, centre, right of the ink), second s / m / t (baseline, middle of the
capitals, top of the capitals). A character missing from a face is an error; → ↔ ✓ ✗ ♪ are drawn shapes (symbols.py).

Palette (RGB). BEFORE and AFTER are the Okabe-Ito vermillion and bluish green, colour-blind safe; they always come with
✗ / ✓ and the words BEFORE / WITH THE FIX (`tag`, `split`), never as colour alone.
    BEFORE  #D55E00  what the bug does          BEFORE_INK  #A84A00  the same, for text on parchment
    AFTER   #009E73  what the patch does        AFTER_INK   #007457  the same, for text on parchment
    WHITE, GREY, DIM, DARK                      HUD text, secondary text, disabled text, near-black of the panels
    FRAME                                       thin borders, frames and dividers on dark backgrounds (with an alpha)
    INK, INK_DIM, RED_INK, BLUE_INK             inks of the game's notes and books (parchment diagrams)
    PAPER                                       light paper, with an alpha, for plates and boxes on the parchment
    BLOOD                                       gothic accent (titles, rules); never stands for BEFORE
    CASTLE_GLOW                                 halo of the castle's map marker (RGBA)
"""
import hashlib
import math
from functools import cached_property
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import data
import game as game_module
import swf
import symbols
import terrain

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "images"

# Typefaces of fonts_en.swf: the menus' text ($EverywhereMediumFont), its bold ($EverywhereBoldFont: titles), the
# light face ($EverywhereFont, $DialogueFont), the books' and the handwritten notes'. CONSOLE: fonts_console.swf.
UI, BOLD, LIGHT = "Futura Condensed", "Futura Condensed Bold", "Futura CondensedLight"
BOOK, HAND, CONSOLE = "SkyrimBooks_Gaelic", "SkyrimBooks_Handwritten_Bold", "Consolas"
FACES = (UI, BOLD, LIGHT, BOOK, HAND)

WHITE, GREY, DIM, DARK = (236, 236, 232), (172, 174, 176), (118, 120, 122), (8, 10, 12)
FRAME = (200, 200, 196)  # thin borders, frames and dividers on dark backgrounds, with an alpha
INK, INK_DIM, RED_INK, BLUE_INK = (40, 30, 22), (92, 76, 58), (128, 32, 20), (28, 62, 92)
BEFORE, AFTER = (213, 94, 0), (0, 158, 115)
BEFORE_INK, AFTER_INK = (168, 74, 0), (0, 116, 87)
PAPER = (255, 248, 230)
BLOOD = (150, 26, 30)
CASTLE_GLOW = (235, 70, 60, 200)

BEFORE_LABEL, AFTER_LABEL = "BEFORE", "WITH THE FIX"
NOTICE = "Illustration rendered from the game files — not an in-game screenshot"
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


def tone(ok, ink=False):
    """AFTER or BEFORE; their darker inks for the parchment when `ink`."""
    if ink:
        return AFTER_INK if ok else BEFORE_INK
    return AFTER if ok else BEFORE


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


def spot(size, centre, radius, strength):
    """L mask: a soft disc of shade (strength at the centre, none past `radius`) to set off what stands on it."""
    w, h = size
    ys, xs = np.mgrid[0:h, 0:w]
    d = np.hypot(xs + 0.5 - centre[0], ys + 0.5 - centre[1]) / radius
    return Image.fromarray(np.round(np.clip(1 - d, 0, 1) ** 1.5 * strength).astype(np.uint8), "L")


def dark(size, ss=1, top=(26, 24, 28), bottom=(8, 8, 10), vignette_strength=140):
    """Dark gothic background (RGBA, size x ss): a vertical gradient with a faint violet cast, a vignette. No scene."""
    w, h = size[0] * ss, size[1] * ss
    t = np.linspace(0, 1, h)[:, None, None]
    rgb = np.array(top) * (1 - t) + np.array(bottom) * t
    img = Image.fromarray(np.broadcast_to(rgb, (h, w, 3)).round().astype(np.uint8), "RGB").convert("RGBA")
    darken(img, vignette((w, h), vignette_strength, 0.6))
    return img


def parchment(assets, size, ss=1, vignette_strength=110):
    """The game's note parchment (largenote01.dds) stretched to size x ss, edges darkened (RGBA)."""
    tex = assets.game.parchment.resize((size[0] * ss, size[1] * ss), Image.Resampling.LANCZOS).convert("RGBA")
    darken(tex, vignette(tex.size, vignette_strength, 0.6), (60, 40, 20))
    return tex


def glow(im, colour, radius, strength=1.0):
    """`im` (RGBA) on a soft halo of `colour`; returns (padded image, (dx, dy) added to its origin)."""
    pad = math.ceil(radius * 2.5)
    out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), colour[:3] + (0,))
    alpha = Image.new("L", out.size)
    alpha.paste(im.getchannel("A"), (pad, pad))
    a = alpha.filter(ImageFilter.MaxFilter(2 * max(1, round(radius / 3)) + 1)).filter(ImageFilter.GaussianBlur(radius))
    out.putalpha(a.point(lambda v: min(255, round(v * strength * (colour[3] if len(colour) > 3 else 255) / 255))))
    out.alpha_composite(im, (pad, pad))
    return out, (pad, pad)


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

    @staticmethod
    def on_parchment(assets, size, ss=2):
        """A canvas over the game's note parchment (`parchment`)."""
        return Canvas(assets, parchment(assets, size, ss=ss), ss=ss)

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

    def wrap(self, s, width, size, font=UI, tracking=0.0):
        """Lines of `s` broken at spaces to fit `width` (a word longer than the width stands alone)."""
        lines, cur = [], ""
        for paragraph in s.split("\n"):
            for word in paragraph.split():
                trial = f"{cur} {word}".strip()
                if cur and self.measure(trial, size, font, tracking) > width:
                    lines.append(cur)
                    cur = word
                else:
                    cur = trial
            lines.append(cur)
            cur = ""
        return lines

    def paragraph(self, xy, s, width, size, fill, font=LIGHT, leading=1.3, anchor="l", tracking=0.0, halo=None,
                  max_lines=None):
        """Wrapped text from its first baseline at xy (anchor l / m / r on x); returns the baseline after the last
        line. More lines than `max_lines` is an error (shorten the text or enlarge the box)."""
        lines = self.wrap(s, width, size, font, tracking)
        if max_lines is not None and len(lines) > max_lines:
            raise ValueError(f"{s[:40]!r}... needs {len(lines)} lines, {max_lines} allowed")
        y = xy[1]
        for ln in lines:
            if ln:
                self.text((xy[0], y), ln, size, fill, font, anchor[0] + "s", tracking, halo)
            y += size * leading
        return y

    def runs(self, xy, parts, size, font=UI, tracking=0.0, halo=None, anchor="l"):
        """One line made of (text, colour[, font]) parts laid end to end on the baseline at xy (anchor l / m / r).
        Returns the advance width."""
        fonts = [p[2] if len(p) > 2 else font for p in parts]
        widths = [self.measure(p[0], size, f, tracking) for p, f in zip(parts, fonts)]
        total = sum(widths)
        x = xy[0] - {"l": 0, "m": total / 2, "r": total}[anchor]
        for (text, colour, *_), f, w in zip(parts, fonts, widths):
            if text.strip():
                lead = self.measure(text[:len(text) - len(text.lstrip())], size, f, tracking) if text[0] == " " else 0
                self.text((x + lead, xy[1]), text.strip(), size, colour, f, "ls", tracking, halo)
            x += w
        return total

    # ------------------------------------------------------------ glyphs and game pieces
    def glyph(self, im, origin, xy):
        """Paste an image (at canvas scale) so that its `origin` (canvas px) lands on xy (output px)."""
        self.img.alpha_composite(im, (round(xy[0] * self.ss - origin[0]), round(xy[1] * self.ss - origin[1])))

    def icon(self, marker_type, xy, height, tint=None, halo=None):
        """World-map glyph of a map-marker type (terrain.map_icon) with its origin on xy. halo: (RGBA, radius)."""
        im, origin = terrain.map_icon(self.game, marker_type, height * self.ss, tint)
        if halo:
            im, (dx, dy) = glow(im, halo[0], halo[1] * self.ss)
            origin = (origin[0] + dx, origin[1] + dy)
        self.glyph(im, origin, xy)

    def key(self, name, xy, height, anchor="m"):
        """A key icon of interface/exported/ (game.icon: "e.png", "f9.png"...), `height` output px tall, centred
        vertically on xy; anchor l / m / r on x. Returns its width."""
        im = self.game.icon(name)
        h = round(height * self.ss)
        im = im.resize((round(im.width * h / im.height), h), Image.Resampling.LANCZOS)
        self.glyph(im, ({"l": 0, "m": im.width / 2, "r": im.width}[anchor], im.height / 2), xy)
        return im.width / self.ss

    def glow_rule(self, cx, y, width, height=26, alpha=1.0):
        """The HUD's notification glow line (hudmenu_i2e2.dds), stretched and centred on cx."""
        line = self.game.glow_line.resize((round(width * self.ss), round(height * self.ss)), Image.Resampling.BICUBIC)
        if alpha < 1:
            line.putalpha(line.getchannel("A").point(lambda v: round(v * alpha)))
        self.img.alpha_composite(line, (round((cx - width / 2) * self.ss), round((y - height / 2) * self.ss)))

    def title(self, y, s, size, rule, tracking=0.05, halo=None, upper=True):
        """Title of a dark image: white, in the HUD's bold face, centred, over the notification glow line;
        `rule` = (y, width, height, alpha) of the line."""
        cx = self.size[0] / 2
        self.text((cx, y), s, size, WHITE, BOLD, "ms", tracking, halo, upper)
        self.glow_rule(cx, *rule)

    def note_title(self, y, s, size, colour=INK):
        """Title of a parchment diagram: centred, in the books' face, as a note's heading."""
        self.text((self.size[0] / 2, y), s, size, colour, BOOK, "ms")

    # ------------------------------------------------------------ shapes
    def shade(self, mask, colour=DARK):
        """darken() on this canvas; the mask is at canvas scale."""
        darken(self.img, mask, colour)

    def panel(self, box, alpha=170, radius=10, border=FRAME + (90,), fill=DARK):
        """Translucent dark panel with a thin light border, as the game's menus."""
        mask = Image.new("L", self.img.size)
        ImageDraw.Draw(mask).rounded_rectangle(self.s(*box), radius * self.ss, fill=alpha)
        darken(self.img, mask.filter(ImageFilter.GaussianBlur(self.ss)), fill)
        if border:
            self._layer(lambda d: d.rounded_rectangle(self.s(*box), radius * self.ss, outline=border,
                                                      width=max(1, self.ss)))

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

    def arrow(self, points, colour, width=3, head=14, dashed=False):
        """Arrow along a polyline (two points: straight); the head ends exactly on the last point."""
        (xa, ya), (xb, yb) = points[-2], points[-1]
        n = math.hypot(xb - xa, yb - ya)
        ux, uy = (xb - xa) / n, (yb - ya) / n
        base = (xb - ux * head * 0.9, yb - uy * head * 0.9)
        self.line(list(points[:-1]) + [base], colour, width, dashed)
        left = (xb - ux * head - uy * head * 0.55, yb - uy * head + ux * head * 0.55)
        right = (xb - ux * head + uy * head * 0.55, yb - uy * head - ux * head * 0.55)
        self._layer(lambda d: d.polygon([tuple(self.s(*p)) for p in ((xb, yb), left, right)], fill=_rgba(colour)))

    def elbow(self, a, b, colour, first="h", width=3, head=14, dashed=False):
        """Arrow from a to b with one right-angle turn: horizontal first ("h") or vertical first ("v")."""
        corner = (b[0], a[1]) if first == "h" else (a[0], b[1])
        self.arrow([a, corner, b], colour, width, head, dashed)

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
    def badge(self, xy, ok, size=28):
        """Round badge centred on xy: ✓ on AFTER green, or ✗ on BEFORE vermillion."""
        self.ellipse(xy, size / 2, fill=tone(ok))
        self.text(xy, "✓" if ok else "✗", size * 0.62, (255, 255, 255), BOLD, "mm")

    def verdict(self, xy, ok, text, size=25, font=BOLD, colour=None, ink=False, badge=None, indent=None):
        """A badge ✓ / ✗ then a line, from xy (left, baseline), in AFTER / BEFORE (their inks when `ink`) unless
        `colour`. badge: (dx, diameter) of the badge (default from `size`); indent: x of the text. Returns its end."""
        x, y = xy
        dx, diameter = badge or (size * 0.55, size * 1.15)
        indent = size * 1.45 if indent is None else indent
        self.badge((x + dx, y - self.cap_height(size, font) / 2), ok, diameter)
        w = self.text((x + indent, y), text, size, colour or tone(ok, ink), font)
        return x + indent + w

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

    def chip(self, xy, colour, label, size=20, font=LIGHT, text_colour=WHITE, swatch="square"):
        """Legend entry at xy (left, baseline): a swatch ("square", "dot", "line") and its label; returns the width."""
        s = size * 0.8
        x, y = xy
        top = y - self.cap_height(size, font) / 2 - s / 2
        shape = {"square": lambda d: d.rounded_rectangle(self.s(x, top, x + s, top + s), 3 * self.ss, fill=_rgba(colour)),
                 "dot": lambda d: d.ellipse(self.s(x, top, x + s, top + s), fill=_rgba(colour)),
                 "line": lambda d: d.line(self.s(x, top + s / 2, x + s * 1.6, top + s / 2), fill=_rgba(colour),
                                          width=round(3 * self.ss))}[swatch]
        self._layer(shape)
        gap = s * (2.0 if swatch == "line" else 1.4)
        return gap + self.text((x + gap, y), label, size, text_colour, font)


def split(canvas, top=0, bottom=None, gap=0, label_size=28, divider=FRAME + (110,), before=None, after=None):
    """The standard BEFORE / WITH THE FIX layout: the canvas cut in two halves between `top` and `bottom`, the left
    one tagged "✗ BEFORE", the right one "✓ WITH THE FIX" (`before` / `after` replace the words), centred at the top
    of each half, and a divider between them. Returns the two content boxes (x0, y0, x1, y1), below the tags."""
    w, h = canvas.size
    bottom = h if bottom is None else bottom
    mid = w / 2
    tag_y = top + label_size * 1.2
    halves = ((0, top, mid - gap / 2, bottom), (mid + gap / 2, top, w, bottom))
    for (x0, _y0, x1, _y1), ok in zip(halves, (False, True)):
        canvas.tag(((x0 + x1) / 2, tag_y), ok, label_size, text=after if ok else before)
    if divider:
        canvas.line([(mid, top + 8), (mid, bottom - 8)], divider, 1)
    content_top = tag_y + label_size * 1.2
    return tuple((x0, content_top, x1, y1) for x0, _y0, x1, y1 in halves)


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

    def piece(self, movie, cid, x, y, frame=0, sx=1.0, sy=1.0, cx=swf.CxForm()):
        """Character `cid` of `movie` (name or swf.Movie), its origin at stage (x, y), as PlaceObject would put it."""
        movie = self._movie(movie)
        im, (ox, oy) = swf.render_at(movie, cid, self.k * self.ss, frame, swf.Matrix(sx, 0.0, 0.0, sy), cx)
        px, py = self.at(x, y)
        _composite(self.img, im, round(px * self.ss - ox), round(py * self.ss - oy))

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
    """The only writer of docs/images/<name>.png (build.py calls it). Stamped when stamp_assets is given. Fully
    opaque images are written as RGB. Deterministic: same pixels, same bytes. Returns (path, sha256)."""
    img = img.convert("RGBA") if img.mode not in ("RGB", "RGBA") else img
    if stamp_assets is not None:
        img = stamp(img, stamp_assets)
    if img.mode == "RGBA" and img.getchannel("A").getextrema() == (255, 255):
        img = img.convert("RGB")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.png"
    img.save(path, optimize=True)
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
