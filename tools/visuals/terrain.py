"""Top-view maps of Tamriel and the world-map glyphs drawn on them.

    img, proj = terrain.render(game, x0, x1, y0, y1, width)   # cell window, y1 north; proj(x, y) -> pixel
    img = terrain.moonlit(img)                                # the banner's night tone
    icon, origin = terrain.map_icon(game, "CastleKarstaag", 40)
    castle = terrain.castle_marker(game)                      # the castle's own map marker, checked

Colour: the terrain LOD textures (finest level extracted for the window: 4 cells per tile around Haafingar, else 8 or
16). Relief: hillshade of the Skyrim.esm heightmap (`GameAssets world`). Water: wherever the ground lies below its
cell's water level. Map markers: world.json (`mapMarkers`: name, type, position, defining plugin), drawn with the
vector glyph of their type from interface/map.swf.
"""
import glob
import math
import re
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageFilter

import data
import swf
from game import CAPITALS

CELL = 4096.0
HIT_AREA = 35.0  # px of map.swf: the square hit area every location marker shares (its nominal size)

# Map-marker types (MapMarker.MarkerType of Mutagen) whose map.swf glyph is not "<Type>Marker".
MARKER_EXPORTS = {
    "None": "EmptyMarker", "NordicRuins": "NordicRuinMarker", "DwemerRuin": "DwemerMarker",
    "DragonLair": "DragonlairMarker", "CastleKarstaag": "DLC02CastleKarstaagMarker",
    "TempleOfMiraak": "DLC02MiraakTempleMarker", "RavenRock": "DLC02RavenRockMarker",
    "BeastStone": "DLC02StandingStonesMarker", "TelMithryn": "DLC02TelvanniTowerMarker",
    "ToSkyrim": "DLC02ToSkyrimMarker", "ToSolstheim": "DLC02ToSolstheimMarker",
}


@dataclass(frozen=True)
class Projection:
    """Game coordinates -> image pixels for a cell window starting at x0 (west), y1 (north), `k` px per cell."""
    x0: float
    y1: float
    k: float

    def __call__(self, x, y):
        return (x / CELL - self.x0) * self.k, (self.y1 - y / CELL) * self.k

    def inverse(self, px, py):
        return (px / self.k + self.x0) * CELL, (self.y1 - py / self.k) * CELL


# ---------------------------------------------------------------- map markers
def markers(game):
    """Named map markers of Tamriel and the walled cities, merged over the load order up to DraculasCastle.esp."""
    return game.world["mapMarkers"]


def marker(game, name=None, formkey=None):
    """The one map marker with this name (or FormKey); an error if there is none or several."""
    found = [m for m in markers(game) if (name is None or m["name"] == name) and (formkey is None or m["formKey"] == formkey)]
    if len(found) != 1:
        raise LookupError(f"{len(found)} map markers match name={name!r} formkey={formkey!r}")
    return found[0]


def castle_marker(game):
    """The castle's own map marker: defined by DraculasCastle.esp, "Castle Dracula", type CastleKarstaag, in Tamriel."""
    castle = marker(game, formkey=data.CASTLE_MARKER)
    data.expect(castle["plugin"] == data.PLUGIN and castle["name"] == "Castle Dracula"
                and castle["type"] == "CastleKarstaag" and castle["worldspace"] == "Tamriel",
                f"castle map marker: {castle}")
    return castle


def capitals(game):
    """{hold: (capital name, x, y)} from the map markers of Skyrim.esm."""
    by_name = {m["name"]: m for m in markers(game) if m["type"].endswith("Capitol")}
    return {hold: (cap, by_name[cap]["x"], by_name[cap]["y"]) for hold, cap in CAPITALS.items()}


def icon_export(game, marker_type):
    """map.swf export drawing a marker type; an unknown type is an error (no silent fallback)."""
    name = MARKER_EXPORTS.get(marker_type, f"{marker_type}Marker")
    if name not in game.map_swf.exports:
        raise KeyError(f"no map.swf glyph for marker type {marker_type!r} (tried {name!r}): extend terrain.MARKER_EXPORTS")
    return name


def map_icon(game, marker_type, height, tint=None):
    """World-map glyph of a marker type, `height` px for the markers' shared 35 px hit area (so that icons keep their
    relative sizes); tint recolours the light body and keeps the outline. Returns (RGBA image, origin px): the origin
    is the marker's position. Rendered once per (type, height, tint): the image is shared, never modify it."""
    cache = game.__dict__.setdefault("_map_icons", {})
    key = (marker_type, height, tint)
    if key not in cache:
        movie = game.map_swf
        placed, matrix = swf.find(movie, movie.exports[icon_export(game, marker_type)], "IconClip", "up")
        cx = swf.CxForm()
        if tint:
            cx = swf.CxForm(tuple(c / 189 for c in tint[:3]) + (1.0,), (0, 0, 0, 0))
        cache[key] = swf.render_at(movie, placed.char, height / HIT_AREA, 0, matrix, cx)
    return cache[key]


def moonlit(img, grey_mix=0.45, cold_mix=0.35):
    """Terrain colours pulled towards a cold, desaturated night tone (the banner's)."""
    grey = Image.merge("RGB", [img.convert("L")] * 3)
    cold = Image.new("RGB", img.size, (70, 84, 104))
    return Image.blend(Image.blend(img, grey, grey_mix), Image.blend(grey, cold, 0.5), cold_mix)


# ---------------------------------------------------------------- terrain
def height_at(game, x, y):
    w, n = game.world, game.world["samplesPerCell"]
    col = round(x / (CELL / n)) - w["cellMin"]["x"] * n
    row = (w["cellMax"]["y"] + 1) * n - 1 - round(y / (CELL / n))
    return float(heights(game)[row, col])


def heights(game):
    cache = game.__dict__.setdefault("_heights", {})
    if "h" not in cache:
        w = game.world
        cache["h"] = np.fromfile(game.path("world/heights.f32"), dtype="<f4").reshape(w["height"], w["width"])
    return cache["h"]


def _lod(game, level):
    tiles = {}
    for p in glob.glob(str(game.root / f"textures/terrain/tamriel/tamriel.{level}.*.dds")):
        m = re.search(rf"tamriel\.{level}\.(-?\d+)\.(-?\d+)\.dds$", p.replace("\\", "/"))
        if m:
            tiles[(int(m[1]), int(m[2]))] = p
    return tiles


def lod_colour(game, x0, x1, y0, y1, px_per_cell):
    """Terrain LOD diffuse of the cell window, from the coarsest level that holds px_per_cell (16, 8 or 4 cells per
    256 px tile). Level 4 is only extracted around Haafingar: it is used when it covers the whole window."""
    def covers(tiles, level):
        return all((x, y) in tiles for x in range(math.floor(x0 / level) * level, math.ceil(x1), level)
                   for y in range(math.floor(y0 / level) * level, math.ceil(y1), level))

    levels = [(lv, t) for lv, t in ((16, _lod(game, 16)), (8, _lod(game, 8)), (4, _lod(game, 4)))
              if t and (lv != 4 or covers(t, lv))]
    if not levels:
        raise FileNotFoundError(f"no terrain LOD in {game.root}: run the extraction")
    tile_px = Image.open(next(iter(levels[0][1].values()))).width
    level, tiles = next(((lv, t) for lv, t in levels if tile_px / lv >= px_per_cell), levels[-1])
    ppc = tile_px / level
    out = Image.new("RGB", (round((x1 - x0) * ppc), round((y1 - y0) * ppc)))
    for (tx, ty), path in sorted(tiles.items()):
        if tx + level <= x0 or tx >= x1 or ty + level <= y0 or ty >= y1:
            continue
        out.paste(Image.open(path).convert("RGB"), (round((tx - x0) * ppc), round((y1 - ty - level) * ppc)))
    return out


def render(game, x0, x1, y0, y1, width, relief=1.0):
    """Shaded terrain map of the cell window [x0, x1) x [y0, y1) (y1 north), `width` px wide; returns (RGB image,
    Projection). `relief` scales the hillshade contrast."""
    w, n = game.world, game.world["samplesPerCell"]
    k = width / (x1 - x0)
    height = round((y1 - y0) * k)
    rows = np.arange(math.floor((w["cellMax"]["y"] + 1 - y1) * n), math.ceil((w["cellMax"]["y"] + 1 - y0) * n))
    cols = np.arange(math.floor((x0 - w["cellMin"]["x"]) * n), math.ceil((x1 - w["cellMin"]["x"]) * n))
    inside_r = (rows >= 0) & (rows < w["height"])
    inside_c = (cols >= 0) & (cols < w["width"])
    h = np.full((len(rows), len(cols)), w["defaultLandHeight"], dtype=np.float32)
    h[np.ix_(inside_r, inside_c)] = heights(game)[np.ix_(rows[inside_r], cols[inside_c])]
    level = np.full((w["height"] // n, w["width"] // n), w["defaultWaterHeight"], dtype=np.float32)
    for key, v in w["cellWaterHeights"].items():
        cx, cy = map(int, key.split(","))
        level[w["cellMax"]["y"] - cy, cx - w["cellMin"]["x"]] = v
    wl = np.full_like(h, w["defaultWaterHeight"])
    wl[np.ix_(inside_r, inside_c)] = level[np.ix_(rows[inside_r] // n, cols[inside_c] // n)]

    gy, gx = np.gradient(h, CELL / n)
    slope = np.arctan(np.hypot(gx, gy) * 1.2)
    aspect = np.arctan2(-gx, gy)
    az, alt = np.radians(315), np.radians(48)
    shade = np.clip(np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect), 0, 1)
    depth = np.clip((wl - h) / 2500, 0, 1)
    water = h < wl

    def resize(a, mode=Image.Resampling.BICUBIC):
        return np.asarray(Image.fromarray(a.astype(np.float32), "F").resize((width, height), mode))

    colour = np.asarray(lod_colour(game, x0, x1, y0, y1, k).resize((width, height), Image.Resampling.LANCZOS),
                        dtype=np.float32) / 255
    shade, depth = resize(shade), resize(depth)
    wmask = np.asarray(Image.fromarray((water * 255).astype(np.uint8)).resize((width, height), Image.Resampling.BILINEAR)
                       .filter(ImageFilter.GaussianBlur(0.6)), dtype=np.float32)[..., None] / 255
    base = 0.32 + 0.86 * (1 - relief) * 0.62
    land = colour * (base + 0.86 * relief * shade[..., None])
    shallow, deep = np.array([0.17, 0.25, 0.31]), np.array([0.06, 0.10, 0.15])
    sea = shallow * (1 - depth[..., None]) + deep * depth[..., None]
    sea = sea * (0.85 + 0.3 * shade[..., None])
    rgb = land * (1 - wmask) + sea * wmask
    img = Image.fromarray((np.clip(rgb, 0, 1) * 255).round().astype(np.uint8), "RGB")
    return img, Projection(x0, y1, k)
