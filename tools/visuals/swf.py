"""Minimal reader and rasterizer for the Scaleform SWF files of the Skyrim interface.

Covers what the visuals need: compressed (CWS) movies, shapes (DefineShape 1-4) with solid and gradient fills and
lines, sprites (PlaceObject2/3 with instance names, RemoveObject, frame labels), text fields (DefineEditText: bounds,
font, size, colour, alignment, variable, initial text), imported assets (font names) and fonts (DefineFont3 glyphs and
advances). Bitmap fills, filters, blend modes, masks and ActionScript are ignored.

Shapes are rasterized with a nonzero-winding scanline fill, supersampled for anti-aliasing: deterministic, numpy only.

Explore a movie (exports, sprite tree with instance names and positions, text fields):
    python -I tools/visuals/swf.py work/game-assets/interface/dialoguemenu.swf [EXPORT_OR_ID] [--frame N|LABEL]
"""
import math
import struct
import zlib
from dataclasses import dataclass, field

import numpy as np
from PIL import Image

TWIPS = 20.0
SUPERSAMPLE = 4
CURVE_STEPS = 12


# ---------------------------------------------------------------- bit reader
class Bits:
    def __init__(self, buf, pos=0):
        self.buf, self.bit = buf, pos * 8

    def ub(self, n):
        v = 0
        for _ in range(n):
            v = (v << 1) | ((self.buf[self.bit >> 3] >> (7 - (self.bit & 7))) & 1)
            self.bit += 1
        return v

    def sb(self, n):
        v = self.ub(n)
        return v - (1 << n) if n and v & (1 << (n - 1)) else v

    def fb(self, n):
        return self.sb(n) / 65536.0

    def align(self):
        self.bit = (self.bit + 7) & ~7

    @property
    def pos(self):
        self.align()
        return self.bit >> 3

    def u8(self):
        p = self.pos
        self.bit += 8
        return self.buf[p]

    def u16(self):
        p = self.pos
        self.bit += 16
        return struct.unpack_from("<H", self.buf, p)[0]

    def s16(self):
        p = self.pos
        self.bit += 16
        return struct.unpack_from("<h", self.buf, p)[0]

    def string(self):
        p = self.pos
        end = self.buf.index(b"\0", p)
        self.bit = (end + 1) * 8
        return self.buf[p:end].decode("utf-8", "replace")

    def rgb(self, alpha):
        p = self.pos
        n = 4 if alpha else 3
        self.bit += n * 8
        c = tuple(self.buf[p:p + n])
        return c if alpha else c + (255,)

    def matrix(self):
        self.align()
        a = d = 1.0
        b = c = 0.0
        if self.ub(1):
            n = self.ub(5)
            a, d = self.fb(n), self.fb(n)
        if self.ub(1):
            n = self.ub(5)
            b, c = self.fb(n), self.fb(n)
        n = self.ub(5)
        tx, ty = self.sb(n), self.sb(n)
        return Matrix(a, b, c, d, tx, ty)

    def cxform(self, alpha=True):
        self.align()
        has_add, has_mult, n = self.ub(1), self.ub(1), self.ub(4)
        k = 4 if alpha else 3
        mult = [self.sb(n) / 256.0 for _ in range(k)] if has_mult else [1.0] * k
        add = [self.sb(n) for _ in range(k)] if has_add else [0] * k
        if not alpha:
            mult, add = mult + [1.0], add + [0]
        return CxForm(tuple(mult), tuple(add))


@dataclass(frozen=True)
class Matrix:
    """x' = a*x + c*y + tx ; y' = b*x + d*y + ty (SWF: ScaleX=a, RotateSkew0=b, RotateSkew1=c, ScaleY=d)."""
    a: float = 1.0
    b: float = 0.0
    c: float = 0.0
    d: float = 1.0
    tx: float = 0.0
    ty: float = 0.0

    def __matmul__(self, o):  # self applied after o
        return Matrix(self.a * o.a + self.c * o.b, self.b * o.a + self.d * o.b,
                      self.a * o.c + self.c * o.d, self.b * o.c + self.d * o.d,
                      self.a * o.tx + self.c * o.ty + self.tx, self.b * o.tx + self.d * o.ty + self.ty)

    def apply(self, x, y):
        return self.a * x + self.c * y + self.tx, self.b * x + self.d * y + self.ty

    def inverse(self):
        det = self.a * self.d - self.b * self.c
        a, b, c, d = self.d / det, -self.b / det, -self.c / det, self.a / det
        return Matrix(a, b, c, d, -(a * self.tx + c * self.ty), -(b * self.tx + d * self.ty))

    @staticmethod
    def scale(s, tx=0.0, ty=0.0):
        return Matrix(s, 0.0, 0.0, s, tx, ty)


@dataclass(frozen=True)
class CxForm:
    mult: tuple = (1.0, 1.0, 1.0, 1.0)
    add: tuple = (0, 0, 0, 0)

    def __matmul__(self, o):  # self applied after o
        return CxForm(tuple(m * om for m, om in zip(self.mult, o.mult)),
                      tuple(m * oa + a for m, oa, a in zip(self.mult, o.add, self.add)))

    def apply(self, rgba):
        return tuple(max(0, min(255, round(c * m + a))) for c, m, a in zip(rgba, self.mult, self.add))


# ---------------------------------------------------------------- definitions
@dataclass
class Fill:
    kind: int
    color: tuple = (0, 0, 0, 255)
    matrix: Matrix = Matrix()
    stops: list = field(default_factory=list)  # (ratio 0..255, rgba)


@dataclass
class Line:
    width: float
    color: tuple


@dataclass
class Shape:
    bounds: tuple
    paths: list  # (Fill or Line, [polyline of (x, y) twips], role) role: "fill" / "line"


@dataclass(frozen=True)
class Placed:
    """One entry of a sprite's display list."""
    depth: int
    char: int
    matrix: Matrix
    cxform: CxForm
    clip: int | None
    name: str | None  # instance name given by PlaceObject (what ActionScript calls it)


@dataclass
class Sprite:
    frames: list  # display list per frame: list of Placed, by depth
    labels: dict  # frame label -> 0-based frame index


@dataclass
class EditText:
    """Text field (DefineEditText). Bounds in twips; font_height in twips; font: font name (defined or imported)."""
    bounds: tuple
    font: str | None
    font_height: float
    color: tuple | None
    align: str  # left / right / center / justify
    leading: float
    left_margin: float
    right_margin: float
    variable: str
    text: str
    multiline: bool
    word_wrap: bool
    html: bool


@dataclass
class Font:
    name: str
    bold: bool
    em: float  # glyph units per em (DefineFont3: 1024 * 20)
    ascent: float
    descent: float
    glyphs: dict  # char -> (paths, advance)
    kerning: dict


def tags(buf, pos, end):
    while pos < end:
        head = struct.unpack_from("<H", buf, pos)[0]
        pos += 2
        code, length = head >> 6, head & 0x3F
        if length == 0x3F:
            length = struct.unpack_from("<I", buf, pos)[0]
            pos += 4
        yield code, pos, length
        pos += length
        if code == 0:
            return


class Movie:
    def __init__(self, path):
        raw = open(path, "rb").read()
        if raw[:3] == b"CWS":
            body = zlib.decompress(raw[8:])
        elif raw[:3] == b"FWS":
            body = raw[8:]
        else:
            raise ValueError(f"{path}: not an SWF (signature {raw[:3]!r})")
        bits = Bits(body)
        n = bits.ub(5)
        _ = [bits.sb(n) for _ in range(4)]
        self.path = path
        self.body = body
        self._root_span = (bits.pos + 4, len(body))
        self.defs, self.exports, self.imports = {}, {}, {}
        for code, p, ln in tags(body, bits.pos + 4, len(body)):
            if code in (2, 22, 32, 83):
                sid = struct.unpack_from("<H", body, p)[0]
                self.defs[sid] = ("shape", code, p, ln)
            elif code == 39:
                sid = struct.unpack_from("<H", body, p)[0]
                self.defs[sid] = ("sprite", code, p, ln)
            elif code == 75:
                sid = struct.unpack_from("<H", body, p)[0]
                self.defs[sid] = ("font", code, p, ln)
            elif code == 37:
                sid = struct.unpack_from("<H", body, p)[0]
                self.defs[sid] = ("text", code, p, ln)
            elif code == 56:
                b = Bits(body, p)
                for _ in range(b.u16()):
                    cid = b.u16()
                    self.exports[b.string()] = cid
            elif code in (57, 71):  # ImportAssets / ImportAssets2: characters (fonts) taken from another movie
                b = Bits(body, p)
                b.string()
                if code == 71:
                    b.u8()
                    b.u8()
                for _ in range(b.u16()):
                    cid = b.u16()
                    self.imports[cid] = b.string()
        self._cache = {}

    def get(self, cid):
        if cid == Movie.ROOT:
            if cid not in self._cache:
                self._cache[cid] = self._display_list(*self._root_span)
            return self._cache[cid]
        if cid not in self._cache:
            kind, code, p, ln = self.defs[cid]
            self._cache[cid] = {"shape": self._shape, "sprite": self._sprite, "font": self._font,
                                "text": self._edit_text}[kind](code, p, ln)
        return self._cache[cid]

    def kind(self, cid):
        """"shape", "sprite", "font", "text", or "import:<name>" / None for a character not defined here."""
        if cid == Movie.ROOT:
            return "sprite"
        if cid in self.defs:
            return self.defs[cid][0]
        return f"import:{self.imports[cid]}" if cid in self.imports else None

    def font_name(self, cid):
        if cid in self.imports:
            return self.imports[cid]
        return self.get(cid).name if self.kind(cid) == "font" else None

    def fonts(self):
        """{name: Font}. When a regular and a bold face share a name (Futura Condensed), the bold one is
        "<name> Bold"."""
        faces = [self.get(cid) for cid, d in self.defs.items() if d[0] == "font"]
        names = [f.name for f in faces]
        return {(f"{f.name} Bold" if f.bold and names.count(f.name) > 1 else f.name): f for f in faces}

    # ------------------------------------------------------------ shapes
    def _shape(self, code, p, ln):
        version = {2: 1, 22: 2, 32: 3, 83: 4}[code]
        b = Bits(self.body, p + 2)
        nb = b.ub(5)
        xmin, xmax, ymin, ymax = (b.sb(nb) for _ in range(4))
        if version == 4:
            b.align()
            nb = b.ub(5)
            _ = [b.sb(nb) for _ in range(4)]
            b.u8()
        return Shape((xmin, ymin, xmax, ymax), read_shape_records(b, version))

    # ------------------------------------------------------------ sprites
    ROOT = -1  # character id of the movie's main timeline (where the menu objects sit on the stage)

    def _sprite(self, code, p, ln):
        return self._display_list(p + 4, p + ln)

    def _display_list(self, start, end):
        display, frames, labels = {}, [], {}
        for c, q, n in tags(self.body, start, end):
            if c in (26, 70):
                b = Bits(self.body, q)
                f1 = b.u8()
                f2 = b.u8() if c == 70 else 0
                depth = b.u16()
                if c == 70 and (f2 & 0x08 or (f2 & 0x10 and f1 & 0x02)):
                    b.string()
                prev = display.get(depth)
                keep = prev is not None and not f1 & 0x02  # a move keeps what it does not set
                char = b.u16() if f1 & 0x02 else (prev.char if prev else None)
                mat = b.matrix() if f1 & 0x04 else (prev.matrix if keep else Matrix())
                cx = b.cxform() if f1 & 0x08 else (prev.cxform if keep else CxForm())
                if f1 & 0x10:
                    b.u16()
                name = b.string() if f1 & 0x20 else (prev.name if keep else None)
                clip = b.u16() if f1 & 0x40 else (prev.clip if keep else None)
                if char is not None:
                    display[depth] = Placed(depth, char, mat, cx, clip, name)
            elif c == 28:
                display.pop(struct.unpack_from("<H", self.body, q)[0], None)
            elif c == 5:
                display.pop(struct.unpack_from("<HH", self.body, q)[1], None)
            elif c == 43:
                labels[self.body[q:self.body.index(b"\0", q)].decode("utf-8", "replace")] = len(frames)
            elif c == 1:
                frames.append([display[d] for d in sorted(display)])
        if not frames:
            frames.append([display[d] for d in sorted(display)])
        return Sprite(frames, labels)

    # ------------------------------------------------------------ text fields
    def _edit_text(self, code, p, ln):
        b = Bits(self.body, p + 2)
        nb = b.ub(5)
        xmin, xmax, ymin, ymax = (b.sb(nb) for _ in range(4))
        b.align()
        f1, f2 = b.u8(), b.u8()
        has_text, word_wrap, multiline = f1 & 0x80, bool(f1 & 0x40), bool(f1 & 0x20)
        has_color, has_max, has_font = f1 & 0x04, f1 & 0x02, f1 & 0x01
        has_class, has_layout, html = f2 & 0x80, f2 & 0x20, bool(f2 & 0x02)
        font = None
        height = 0.0
        if has_font:
            font = self.font_name(b.u16())
        if has_class:
            font = b.string()
        if has_font or has_class:
            height = b.u16()
        color = b.rgb(True) if has_color else None
        if has_max:
            b.u16()
        align, left, right, leading = "left", 0.0, 0.0, 0.0
        if has_layout:
            align = ("left", "right", "center", "justify")[min(b.u8(), 3)]
            left, right = b.u16(), b.u16()
            b.u16()  # indent
            leading = b.s16()
        variable = b.string()
        text = b.string() if has_text else ""
        return EditText((xmin, ymin, xmax, ymax), font, height, color, align, leading, left, right, variable, text,
                        multiline, word_wrap, html)

    # ------------------------------------------------------------ fonts
    def _font(self, code, p, ln):
        b = Bits(self.body, p + 2)
        flags = b.u8()
        b.u8()  # language
        name_len = b.u8()
        q = b.pos
        name = self.body[q:q + name_len].decode("utf-8", "replace").rstrip("\0")
        b.bit = (q + name_len) * 8
        count = b.u16()
        wide_offsets, wide_codes, has_layout = flags & 0x08, flags & 0x04, flags & 0x80
        table = b.pos
        offsets = [struct.unpack_from("<I" if wide_offsets else "<H", self.body, table + i * (4 if wide_offsets else 2))[0]
                   for i in range(count + 1)]
        shapes = []
        for i in range(count):
            gb = Bits(self.body, table + offsets[i])
            shapes.append(read_glyph(gb))
        b.bit = (table + offsets[count]) * 8
        codes = [b.u16() if wide_codes else b.u8() for _ in range(count)]
        ascent = descent = 0
        advances = [0] * count
        kerning = {}
        if has_layout:
            ascent, descent, _leading = b.s16(), b.s16(), b.s16()
            advances = [b.s16() for _ in range(count)]
            for _ in range(count):  # bounds
                b.align()
                nb = b.ub(5)
                _ = [b.sb(nb) for _ in range(4)]
            for _ in range(b.u16()):
                c1 = b.u16() if wide_codes else b.u8()
                c2 = b.u16() if wide_codes else b.u8()
                kerning[(chr(c1), chr(c2))] = b.s16()
        glyphs = {chr(cp): (shapes[i], advances[i]) for i, cp in enumerate(codes)}
        return Font(name, bool(flags & 0x01), 1024 * TWIPS, ascent, descent, glyphs, kerning)


def read_styles(b, version):
    fills = []
    n = b.u8()
    if n == 0xFF and version >= 2:
        n = b.u16()
    for _ in range(n):
        fills.append(read_fill(b, version))
    lines = []
    n = b.u8()
    if n == 0xFF:
        n = b.u16()
    for _ in range(n):
        if version == 4:
            width = b.u16()
            b.ub(2)
            join = b.ub(2)
            has_fill = b.ub(1)
            b.ub(11)
            if join == 2:
                b.u16()
            color = read_fill(b, version).color if has_fill else b.rgb(True)
        else:
            width = b.u16()
            color = b.rgb(version >= 3)
        lines.append(Line(width, color))
    b.align()
    return fills, lines, b.ub(4), b.ub(4)


def read_fill(b, version):
    kind = b.u8()
    if kind == 0x00:
        return Fill(kind, b.rgb(version >= 3))
    if kind in (0x10, 0x12, 0x13):
        m = b.matrix()
        b.align()
        b.ub(4)
        stops = [(b.u8(), b.rgb(version >= 3)) for _ in range(b.ub(4))]
        if kind == 0x13:
            b.u16()
        return Fill(kind, stops[-1][1], m, stops)
    if kind in (0x40, 0x41, 0x42, 0x43):
        b.u16()
        return Fill(kind, (0, 0, 0, 0), b.matrix())
    raise ValueError(f"unknown fill style type {kind:#x}")


def edges(b, nfill, nline, version, fills=(), lines=()):
    """Walk SHAPERECORDs into [(style, polyline)]; style = (fills, lines, fill0, fill1, line), indices 1-based, 0 = none."""
    x = y = 0
    style = [fills, lines, 0, 0, 0]
    current, out = [(0, 0)], []

    def close():
        if len(current) > 1:
            out.append((tuple(style), current))

    while True:
        if b.ub(1) == 0:
            flags = b.ub(5)
            close()
            if flags == 0:
                return out
            if flags & 0x01:
                n = b.ub(5)
                x, y = b.sb(n), b.sb(n)
            if flags & 0x02:
                style[2] = b.ub(nfill)
            if flags & 0x04:
                style[3] = b.ub(nfill)
            if flags & 0x08:
                style[4] = b.ub(nline)
            if flags & 0x10:
                style[0], style[1], nfill, nline = read_styles(b, version)
            current = [(x, y)]
        elif b.ub(1):  # straight
            n = b.ub(4) + 2
            if b.ub(1):
                x, y = x + b.sb(n), y + b.sb(n)
            elif b.ub(1):
                y += b.sb(n)
            else:
                x += b.sb(n)
            current.append((x, y))
        else:  # quadratic curve
            n = b.ub(4) + 2
            cx, cy = x + b.sb(n), y + b.sb(n)
            ax, ay = cx + b.sb(n), cy + b.sb(n)
            for i in range(1, CURVE_STEPS + 1):
                t = i / CURVE_STEPS
                current.append(((1 - t) ** 2 * x + 2 * (1 - t) * t * cx + t * t * ax,
                                (1 - t) ** 2 * y + 2 * (1 - t) * t * cy + t * t * ay))
            x, y = ax, ay


def read_shape_records(b, version):
    fills, lines, nfill, nline = read_styles(b, version)
    segments = edges(b, nfill, nline, version, fills, lines)
    by_fill, out = {}, []
    for (fl, _ll, fs0, fs1, _ls), poly in segments:
        if fs1:
            by_fill.setdefault((id(fl), fs1), (fl[fs1 - 1], []))[1].append(poly)
        if fs0:
            by_fill.setdefault((id(fl), fs0), (fl[fs0 - 1], []))[1].append(poly[::-1])
    out.extend((fill, polys, "fill") for fill, polys in by_fill.values())
    out.extend((ll[ls - 1], [poly], "line") for (_fl, ll, _fs0, _fs1, ls), poly in segments if ls)
    return out


def read_glyph(b):
    nfill, nline = b.ub(4), b.ub(4)
    polys = [poly for _style, poly in edges(b, nfill, nline, 1)]
    return [(Fill(0, (255, 255, 255, 255)), polys, "fill")] if polys else []


# ---------------------------------------------------------------- rasterization
def coverage(polys, size, matrix):
    """Nonzero-winding coverage (0..1 float array, h x w) of closed polylines given in twips, mapped by matrix to px."""
    w, h = size
    ss = SUPERSAMPLE
    acc = np.zeros((h * ss, w * ss + 1), dtype=np.int32)
    m = Matrix.scale(ss) @ matrix
    for poly in polys:
        pts = np.array([m.apply(x, y) for x, y in poly], dtype=np.float64)
        x0, y0, x1, y1 = pts[:-1, 0], pts[:-1, 1], pts[1:, 0], pts[1:, 1]
        for xa, ya, xb, yb in zip(x0, y0, x1, y1):
            if ya == yb:
                continue
            direction = 1 if yb > ya else -1
            lo, hi = (ya, yb) if ya < yb else (yb, ya)
            r0, r1 = max(0, math.ceil(lo - 0.5)), min(h * ss - 1, math.ceil(hi - 0.5) - 1)
            if r1 < r0:
                continue
            rows = np.arange(r0, r1 + 1)
            xs = xa + (rows + 0.5 - ya) * (xb - xa) / (yb - ya)
            cols = np.clip(np.ceil(xs - 0.5).astype(np.int64), 0, w * ss)
            np.add.at(acc, (rows, cols), direction)
    inside = (np.cumsum(acc, axis=1)[:, :w * ss] != 0).astype(np.float32)
    return inside.reshape(h, ss, w, ss).mean(axis=(1, 3))


def stroke_polys(poly, width):
    """Closed outlines approximating a stroked polyline: one quad per segment plus round joins."""
    out = []
    r = width / 2
    for (xa, ya), (xb, yb) in zip(poly, poly[1:]):
        dx, dy = xb - xa, yb - ya
        length = math.hypot(dx, dy)
        if length == 0:
            continue
        nx, ny = -dy / length * r, dx / length * r
        quad = [(xa + nx, ya + ny), (xb + nx, yb + ny), (xb - nx, yb - ny), (xa - nx, ya - ny)]
        if nx * dy - ny * dx > 0:
            quad.reverse()
        out.append(quad + [quad[0]])
    for x, y in poly:
        circle = [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)]
        out.append(circle)
    return out


def paint(fill, cov, matrix, cx):
    """RGBA float image (h x w x 4, premultiplied) for a fill over a coverage mask."""
    h, w = cov.shape
    if fill.kind in (0x10, 0x12, 0x13) and fill.stops:
        inv = (matrix @ fill.matrix).inverse()
        ys, xs = np.mgrid[0:h, 0:w].astype(np.float64) + 0.5
        gx = inv.a * xs + inv.c * ys + inv.tx
        gy = inv.b * xs + inv.d * ys + inv.ty
        t = (gx + 16384) / 32768 if fill.kind == 0x10 else np.hypot(gx, gy) / 16384
        t = np.clip(t, 0, 1) * 255
        ratios = np.array([s[0] for s in fill.stops], dtype=np.float64)
        cols = np.array([cx.apply(s[1]) for s in fill.stops], dtype=np.float64)
        rgba = np.stack([np.interp(t, ratios, cols[:, k]) for k in range(4)], axis=-1)
    else:
        rgba = np.broadcast_to(np.array(cx.apply(fill.color), dtype=np.float64), (h, w, 4))
    alpha = rgba[..., 3:4] / 255.0 * cov[..., None]
    return np.concatenate([rgba[..., :3] * alpha, alpha * 255], axis=-1)


def flatten(movie, cid, frame=0, matrix=Matrix(), cx=CxForm(), out=None):
    """Draw list [(Shape, Matrix, CxForm)] of a character at a frame (0-based index or label)."""
    out = [] if out is None else out
    item = movie.get(cid)
    if isinstance(item, Shape):
        out.append((item, matrix, cx))
    elif isinstance(item, Sprite):
        index = item.labels[frame] if isinstance(frame, str) else frame
        for placed in item.frames[min(index, len(item.frames) - 1)]:
            if placed.char in movie.defs and placed.clip is None:
                flatten(movie, placed.char, 0, matrix @ placed.matrix, cx @ placed.cxform, out)
    return out


def walk(movie, cid, frame=0, matrix=Matrix(), path=""):
    """Every placed character under `cid` at `frame` (children at their first frame): (path, Placed, Matrix to the
    root, in twips). Path: instance names (or #depth) joined by dots, as ActionScript reaches them."""
    item = movie.get(cid) if cid in movie.defs or cid == Movie.ROOT else None
    if not isinstance(item, Sprite):
        return
    index = item.labels[frame] if isinstance(frame, str) else frame
    for placed in item.frames[min(index, len(item.frames) - 1)]:
        here = f"{path}.{placed.name or '#' + str(placed.depth)}".lstrip(".")
        full = matrix @ placed.matrix
        yield here, placed, full
        yield from walk(movie, placed.char, 0, full, here)


def find(movie, cid, path, frame=0):
    """(Placed, Matrix to the root) of the instance at `path` (e.g. "TopicList.Entry0.textField") under `cid`."""
    for here, placed, full in walk(movie, cid, frame):
        if here == path:
            return placed, full
    raise KeyError(f"{movie.path}: no instance {path!r} under character {cid} at frame {frame!r}")


def bounds(draw):
    xs, ys = [], []
    for shape, m, _ in draw:
        x0, y0, x1, y1 = shape.bounds
        for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            px, py = m.apply(x, y)
            xs.append(px)
            ys.append(py)
    return min(xs), min(ys), max(xs), max(ys)


def composite(draw, size, matrix):
    w, h = size
    acc = np.zeros((h, w, 4), dtype=np.float64)
    for shape, m, cx in draw:
        full = matrix @ m
        for style, polys, role in shape.paths:
            if role == "fill":
                cov = coverage(polys, size, full)
                layer = paint(style, cov, full, cx)
            else:
                width = max(style.width, TWIPS / max(abs(full.a), abs(full.d), 1e-9))
                cov = coverage(stroke_polys(polys[0], width), size, full)
                layer = paint(Fill(0, style.color), cov, full, cx)
            acc = layer + acc * (1 - layer[..., 3:4] / 255.0)
    alpha = acc[..., 3:4]
    rgb = np.where(alpha > 0, acc[..., :3] / np.maximum(alpha / 255.0, 1e-9), 0)
    return Image.fromarray(np.concatenate([rgb, alpha], axis=-1).round().clip(0, 255).astype(np.uint8), "RGBA")


def render(movie, cid, height, frame=0, cx=CxForm(), pad=0.08):
    """RGBA image of a character scaled to `height` px tall plus padding, and the pixel position of its origin."""
    draw = flatten(movie, cid, frame, cx=cx)
    x0, y0, x1, y1 = bounds(draw)
    s = height / (y1 - y0)
    p = height * pad
    size = (math.ceil((x1 - x0) * s + 2 * p), math.ceil(height + 2 * p))
    m = Matrix.scale(s, p - x0 * s, p - y0 * s)
    return composite(draw, size, m), (m.tx, m.ty)


def render_at(movie, cid, px_per_px, frame=0, matrix=Matrix(), cx=CxForm(), pad=2):
    """RGBA image of a character at a fixed scale (output px per movie px), placed by `matrix` (twips), and the
    pixel position of the parent's origin in it: a piece keeps the size the movie gives it."""
    draw = flatten(movie, cid, frame, matrix, cx)
    x0, y0, x1, y1 = bounds(draw)
    s = px_per_px / TWIPS
    size = (math.ceil((x1 - x0) * s) + 2 * pad, math.ceil((y1 - y0) * s) + 2 * pad)
    m = Matrix.scale(s, pad - x0 * s, pad - y0 * s)
    return composite(draw, size, m), (m.tx, m.ty)


def text_mask(font, text, size_px, tracking=0.0):
    """L-mode coverage of one line of text in a SWF font, and its baseline y. Missing glyphs are an error."""
    missing = sorted({ch for ch in text if ch not in font.glyphs})
    if missing:
        raise KeyError(f"font {font.name!r} has no glyph for {missing}")
    s = size_px / font.em
    pen, placed = 0.0, []
    for i, ch in enumerate(text):
        paths, adv = font.glyphs[ch]
        placed.append((paths, pen))
        kern = font.kerning.get((ch, text[i + 1]), 0) if i + 1 < len(text) else 0
        pen += (adv + kern) * s + tracking * size_px
    pad = math.ceil(size_px * 0.2)
    asc = (font.ascent or font.em * 0.8) * s
    desc = (font.descent or font.em * 0.25) * s
    w, h = math.ceil(pen + 2 * pad), math.ceil(asc + desc + 2 * pad)
    acc = np.zeros((h, w), dtype=np.float32)
    for paths, x in placed:
        polys = [poly for _fill, ps, _role in paths for poly in ps]
        if not polys:
            continue
        gx0 = math.floor(pad + x + min(px for poly in polys for px, _ in poly) * s) - 1
        gx1 = math.ceil(pad + x + max(px for poly in polys for px, _ in poly) * s) + 1
        gx0, gx1 = max(gx0, 0), min(gx1, w)
        cov = coverage(polys, (gx1 - gx0, h), Matrix.scale(s, pad + x - gx0, pad + asc))
        acc[:, gx0:gx1] = np.maximum(acc[:, gx0:gx1], cov)
    return Image.fromarray((acc * 255).round().astype(np.uint8), "L"), pad + asc


# ---------------------------------------------------------------- exploration
def _describe(movie, cid):
    kind = movie.kind(cid)
    if kind == "text":
        t = movie.get(cid)
        x0, y0, x1, y1 = (v / TWIPS for v in t.bounds)
        return (f"text font={t.font!r} size={t.font_height / TWIPS:g}px colour={t.color} align={t.align} "
                f"box=({x0:g},{y0:g})-({x1:g},{y1:g}) var={t.variable!r} text={t.text[:60]!r}")
    if kind == "sprite":
        sp = movie.get(cid)
        return f"sprite frames={len(sp.frames)} labels={sp.labels}"
    if kind == "shape":
        x0, y0, x1, y1 = (v / TWIPS for v in movie.get(cid).bounds)
        return f"shape bounds=({x0:g},{y0:g})-({x1:g},{y1:g})"
    return str(kind)


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description="Explore a Scaleform movie of the game (exports, sprite tree, text fields).")
    ap.add_argument("movie")
    ap.add_argument("character", nargs="?",
                    help="export name, character id or 'root' (main timeline); default: list the exports")
    ap.add_argument("--frame", default="0", help="frame index or label of the character (default 0)")
    args = ap.parse_args(argv)
    m = Movie(args.movie)
    if args.character is None:
        for name, cid in sorted(m.exports.items()):
            print(f"{name}\t{cid}\t{_describe(m, cid)}")
        print(f"imports: {sorted(set(m.imports.values()))}")
        return
    cid = (Movie.ROOT if args.character == "root" else m.exports[args.character] if args.character in m.exports
           else int(args.character))
    frame = int(args.frame) if args.frame.isdigit() else args.frame
    print(f"{args.character} = {cid}: {_describe(m, cid)}")
    for path, placed, full in walk(m, cid, frame):
        indent = "  " * path.count(".")
        print(f"{indent}{path}  id={placed.char} at ({full.tx / TWIPS:.1f}, {full.ty / TWIPS:.1f}) "
              f"scale=({full.a:.3g}, {full.d:.3g})  {_describe(m, placed.char)}")


if __name__ == "__main__":
    import sys
    main(sys.argv[1:])
