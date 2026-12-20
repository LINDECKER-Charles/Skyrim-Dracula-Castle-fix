"""Symbols the game's typefaces lack, drawn here as glyph outlines: → ↔ ✓ ✗ ♪.

They are added to every face of fonts_en.swf (game.Game.fonts) so that text can carry them like any character. Glyph
space is the SWF one: em = 20480 units, y down, baseline at 0. Sizes follow the cap height of each face (its "H").
A glyph the face already has is left alone.
"""
import math

import swf

SYMBOLS = "→↔✓✗♪"


def add(font):
    cap = _cap_height(font)
    em = font.em
    makers = {"→": lambda: _arrow(cap, em, False), "↔": lambda: _arrow(cap, em, True), "✓": lambda: _check(cap),
              "✗": lambda: _cross(cap), "♪": lambda: _note(cap)}
    for ch, make in makers.items():
        if ch not in font.glyphs:
            polys, advance = make()
            font.glyphs[ch] = ([(swf.Fill(0, (255, 255, 255, 255)), [_ccw(p) for p in polys], "fill")], advance)


def _cap_height(font):
    paths, _ = font.glyphs["H"]
    return -min(y for _fill, polys, _role in paths for poly in polys for _x, y in poly)


def _ccw(poly):
    """Closed, and wound the same way as every other drawn polygon: overlapping parts add up under nonzero winding."""
    pts = list(poly) if poly[0] == poly[-1] else list(poly) + [poly[0]]
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:]))
    return pts if area > 0 else pts[::-1]


def _bar(a, b, half):
    """Rectangle of half-width `half` around the segment a-b."""
    (xa, ya), (xb, yb) = a, b
    n = math.hypot(xb - xa, yb - ya)
    nx, ny = -(yb - ya) / n * half, (xb - xa) / n * half
    return [(xa + nx, ya + ny), (xb + nx, yb + ny), (xb - nx, yb - ny), (xa - nx, ya - ny)]


def _disc(cx, cy, rx, ry, angle=0.0, steps=32):
    ca, sa = math.cos(angle), math.sin(angle)
    return [(cx + rx * math.cos(t) * ca - ry * math.sin(t) * sa, cy + rx * math.cos(t) * sa + ry * math.sin(t) * ca)
            for t in (2 * math.pi * i / steps for i in range(steps))]


def _arrow(cap, em, both):
    mid, stem, head, length = -0.47 * cap, 0.05 * cap, 0.19 * cap, 0.95 * em * 0.72
    x0, x1 = 0.06 * em, 0.06 * em + length
    pts = [(x1, mid), (x1 - head * 1.3, mid - head), (x1 - head * 1.3, mid - stem)]
    if both:
        pts += [(x0 + head * 1.3, mid - stem), (x0 + head * 1.3, mid - head), (x0, mid),
                (x0 + head * 1.3, mid + head), (x0 + head * 1.3, mid + stem)]
    else:
        pts += [(x0, mid - stem), (x0, mid + stem)]
    pts += [(x1 - head * 1.3, mid + stem), (x1 - head * 1.3, mid + head)]
    return [pts], length + 0.12 * em


def _check(cap):
    w = 0.09 * cap
    a, b, c = (0.12 * cap, -0.48 * cap), (0.40 * cap, -0.10 * cap), (0.98 * cap, -0.95 * cap)
    joint = _disc(*b, w, w, steps=16)
    return [_bar(a, b, w), _bar(b, c, w), joint], 1.12 * cap


def _cross(cap):
    w = 0.09 * cap
    lo, hi = 0.14 * cap, 0.86 * cap
    return [_bar((lo, -0.08 * cap), (hi, -0.92 * cap), w), _bar((lo, -0.92 * cap), (hi, -0.08 * cap), w)], 1.0 * cap


def _note(cap):
    head = _disc(0.30 * cap, -0.14 * cap, 0.22 * cap, 0.15 * cap, -0.35)
    sx = 0.49 * cap
    stem = [(sx - 0.07 * cap, -0.16 * cap), (sx, -0.16 * cap), (sx, -1.02 * cap), (sx - 0.07 * cap, -1.02 * cap)]
    flag = [(sx - 0.01 * cap, -1.02 * cap), (sx + 0.06 * cap, -1.02 * cap), (sx + 0.34 * cap, -0.78 * cap),
            (sx + 0.30 * cap, -0.52 * cap), (sx + 0.24 * cap, -0.45 * cap), (sx + 0.26 * cap, -0.66 * cap),
            (sx + 0.08 * cap, -0.82 * cap), (sx - 0.01 * cap, -0.84 * cap)]
    return [head, stem, flag], 0.95 * cap
