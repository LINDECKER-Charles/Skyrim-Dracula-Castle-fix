"""Floor plans of the castle's interior cells, drawn from the placed references of DraculasCastle.esp (cells.json):
each static's object bounds (OBND), scaled and rotated as placed, projected on the ground. Used by castle-enemies-map.

- `pieces(assets, cell)`: the architecture of a cell (statics and movable statics; effects, markers, lights, webs,
  ceilings and the like left out) as `Piece`s: world footprint polygon and vertical extent.
- `Plan`: a top-down view (north up) of a world window into a canvas box: masks of footprints, floor heights.
  `ground_layer` lays a cell's ground (union of footprints, holes filled) shaded by floor height, with a shadow and a
  contour along the walls; `outlines` the pieces' footprints, faint.
- `Section`: a side view (y across, z up) for a cell that is a stairwell, where a top-down cut shows nothing.

Rotations: the game's Euler angles (radians), clockwise seen from above for z; checked by `Plan.inside` (every
actor of a drawn cell must stand on the drawn ground).
"""
import math
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

import data

# EditorID fragments of what is not architecture: effects, markers, lights, webs, ceilings and what hangs from them.
NOT_GROUND = ("FX", "BlackPlane", "Marker", "Light", "Torch", "Candle", "Sconce", "Web", "Mist", "Smoke", "Fog",
              "Ceiling", "Beam", "Cliff", "Snot", "Chain", "Banner", "Dome", "Fire")
MIN_SIZE = 40  # game units: smaller pieces are clutter


@dataclass(frozen=True)
class Piece:
    edid: str
    poly: tuple      # ((x, y), ...) world footprint, convex
    zmin: float
    zmax: float
    yz: tuple        # (ymin, ymax) world extent along y (side views)

    @property
    def height(self):
        return self.zmax - self.zmin


def _rotation(rx, ry, rz):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    x = np.array([[1, 0, 0], [0, cx, sx], [0, -sx, cx]])
    y = np.array([[cy, 0, -sy], [0, 1, 0], [sy, 0, cy]])
    z = np.array([[cz, sz, 0], [-sz, cz, 0], [0, 0, 1]])
    return z @ y @ x


def hull(points):
    pts = sorted(set(points))
    if len(pts) < 3:
        return tuple(pts)

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return tuple(lower[:-1] + upper[:-1])


def pieces(assets, cell, types=("Static", "MoveableStatic")):
    """Architecture of a cell (EditorID), in FormKey order: placed references of these base types."""
    out = []
    for _c, r in sorted(assets.data.refs(cell), key=lambda cr: cr[1]["formKey"]):
        base = r["base"]
        if not base or base["type"] not in types or not r["bounds"]:
            continue
        edid = base["editorId"] or ""
        if any(s in edid for s in NOT_GROUND):
            continue
        lo = np.array(r["bounds"]["min"], float) * r["scale"]
        hi = np.array(r["bounds"]["max"], float) * r["scale"]
        if (hi - lo).max() < MIN_SIZE:
            continue
        corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
        world = corners @ _rotation(*r["rotation"]).T + np.array(r["position"], float)
        poly = hull([(round(float(a), 2), round(float(b), 2)) for a, b, _ in world])
        out.append(Piece(edid, poly, float(world[:, 2].min()), float(world[:, 2].max()),
                         (float(world[:, 1].min()), float(world[:, 1].max()))))
    data.expect(out, f"{cell}: no architecture")
    return out


def extent(items, margin=0.0):
    xs = [x for p in items for x, _ in p.poly]
    ys = [y for p in items for _, y in p.poly]
    return min(xs) - margin, min(ys) - margin, max(xs) + margin, max(ys) + margin


def fill_holes(mask):
    """L mask with the regions it encloses filled (flood from the border)."""
    m = np.array(mask) > 127
    outside = np.zeros_like(m)
    h, w = m.shape
    stack = [(0, x) for x in range(w)] + [(h - 1, x) for x in range(w)] + [(y, 0) for y in range(h)] + \
            [(y, w - 1) for y in range(h)]
    free, seen = ~m, outside  # scanline flood fill over the free pixels connected to the border
    while stack:
        y, x = stack.pop()
        if not free[y, x] or seen[y, x]:
            continue
        x0 = x
        while x0 > 0 and free[y, x0 - 1] and not seen[y, x0 - 1]:
            x0 -= 1
        x1 = x
        while x1 < w - 1 and free[y, x1 + 1] and not seen[y, x1 + 1]:
            x1 += 1
        seen[y, x0:x1 + 1] = True
        for ny in (y - 1, y + 1):
            if 0 <= ny < h:
                row = free[ny, x0:x1 + 1] & ~seen[ny, x0:x1 + 1]
                for i in np.flatnonzero(row):
                    stack.append((ny, x0 + int(i)))
    return Image.fromarray(np.where(seen, 0, 255).astype(np.uint8), "L")


class Plan:
    """Top-down view of the world window (x0, y0, x1, y1) fitted in the output box (bx0, by0, bx1, by1), centred."""

    def __init__(self, window, box, ss):
        x0, y0, x1, y1 = window
        bx0, by0, bx1, by1 = box
        self.k = min((bx1 - bx0) / (x1 - x0), (by1 - by0) / (y1 - y0))
        w, h = (x1 - x0) * self.k, (y1 - y0) * self.k
        self.ox, self.oy = bx0 + (bx1 - bx0 - w) / 2, by0 + (by1 - by0 - h) / 2
        self.window, self.ss = window, ss
        self.box = (self.ox, self.oy, self.ox + w, self.oy + h)

    def __call__(self, x, y):
        """World (x, y) -> output px (north up)."""
        return self.ox + (x - self.window[0]) * self.k, self.oy + (self.window[3] - y) * self.k

    def canvas(self, x, y):
        """World (x, y) -> canvas px (output px x ss)."""
        px, py = self(x, y)
        return px * self.ss, py * self.ss

    def mask(self, size, polys):
        """L mask (canvas scale) of the union of world polygons."""
        m = Image.new("L", size)
        d = ImageDraw.Draw(m)
        for poly in polys:
            d.polygon([self.canvas(x, y) for x, y in poly], fill=255)
        return m

    def heights(self, size, items):
        """Float field (canvas scale): per pixel, the lowest bottom of the pieces covering it; NaN off the ground."""
        field = np.full((size[1], size[0]), np.nan, np.float32)
        for p in sorted(items, key=lambda p: (p.zmin, p.poly)):
            m = Image.new("L", size)
            ImageDraw.Draw(m).polygon([self.canvas(x, y) for x, y in p.poly], fill=255)
            bbox = m.getbbox()
            if not bbox:
                continue
            x0, y0, x1, y1 = bbox
            sub = np.array(m.crop(bbox)) > 127
            cur = field[y0:y1, x0:x1]
            val = np.float32(p.zmin)
            field[y0:y1, x0:x1] = np.where(sub & (np.isnan(cur) | (val < cur)), val, cur)
        return field

    def inside(self, ground, x, y, tolerance=6):
        """True when world (x, y) falls on the ground mask (canvas scale), within `tolerance` output px."""
        px, py = self.canvas(x, y)
        r = tolerance * self.ss
        crop = ground.crop((round(px - r), round(py - r), round(px + r), round(py + r)))
        return crop.getextrema()[1] > 127


def ground_layer(size, ground, field, zrange, ss, low, high, edge, light=(-1, -1)):
    """RGBA layer of the ground: colour from low to high by floor height, a hill-shade of the floor steps, a shadow
    along the walls and the contour."""
    z0, z1 = zrange
    f = np.nan_to_num(field, nan=z0)
    t = np.clip((f - z0) / max(z1 - z0, 1), 0, 1)[..., None]
    rgb = np.array(low, np.float32) * (1 - t) + np.array(high, np.float32) * t
    # Relief: gradient of the (blurred) floor height, lit from the north-west.
    levels = Image.fromarray((t[..., 0] * 255).round().astype(np.uint8), "L")
    blurred = np.array(levels.filter(ImageFilter.GaussianBlur(3 * ss)), np.float32) * (z1 - z0) / 255
    gy, gx = np.gradient(blurred)
    shade = np.clip(1 + (gx * light[0] + gy * light[1]) * 0.048 / ss, 0.55, 1.45)[..., None]
    rgb = rgb * shade
    # Shadow along the walls: darker near the contour, inside the ground.
    inner = np.array(ground.filter(ImageFilter.GaussianBlur(7 * ss)), np.float32) / 255
    rgb = rgb * (0.55 + 0.45 * np.clip((inner - 0.5) * 2, 0, 1))[..., None]
    img = Image.fromarray(np.clip(rgb, 0, 255).round().astype(np.uint8), "RGB").convert("RGBA")
    img.putalpha(ground)
    contour = ImageChops.subtract(ground.filter(ImageFilter.MaxFilter(2 * round(1.2 * ss) + 1)), ground)
    line = Image.new("RGBA", size, tuple(edge[:3]) + (0,))
    line.putalpha(contour)
    img.alpha_composite(line)
    return img


def smooth(mask, radius):
    """Mask with rounded corners: blurred and thresholded again."""
    return mask.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: 255 if v >= 128 else 0)


def outlines(size, plan, items, colour, width=1):
    """RGBA layer: the outline of each piece's footprint (the kit's tiles, faint)."""
    layer = Image.new("RGBA", size)
    d = ImageDraw.Draw(layer)
    for p in items:
        pts = [plan.canvas(x, y) for x, y in p.poly]
        d.line(pts + pts[:1], fill=colour, width=max(1, round(width * plan.ss)))
    return layer


class Section:
    """Side view: world (y, z) window fitted in an output box; y runs left (south) to right (north)."""

    def __init__(self, window, box, ss):
        y0, z0, y1, z1 = window
        bx0, by0, bx1, by1 = box
        self.k = min((bx1 - bx0) / (y1 - y0), (by1 - by0) / (z1 - z0))
        w, h = (y1 - y0) * self.k, (z1 - z0) * self.k
        self.ox, self.oy = bx0 + (bx1 - bx0 - w) / 2, by0 + (by1 - by0 - h) / 2
        self.window, self.ss = window, ss
        self.box = (self.ox, self.oy, self.ox + w, self.oy + h)

    def __call__(self, y, z):
        return self.ox + (y - self.window[0]) * self.k, self.oy + (self.window[3] - z) * self.k
