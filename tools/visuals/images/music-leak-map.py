"""Fix 7 on the map of Skyrim: before the patch, once the organ is played and stopped, the castle music plays in every
dungeon (a vermillion ♪ on every cave, Nordic ruin and Dwemer ruin of the world map) and, left playing, the organ
silences the whole game; with the fix, every dungeon keeps its own music and the castle music stays in the castle."""
import math

import numpy as np
from PIL import Image, ImageDraw

import data
import kit
import terrain
from images import _a_style as style
from kit import AFTER, BEFORE, BOLD, DARK, DIM, GREY, LIGHT, UI, WHITE

NAME = "music-leak-map"
SIZE = (1920, 1080)
STAMP = False
SS = 2

# Map markers of the vanilla world map whose type is a dungeon entrance and nothing else. Forts, mines and the other
# types are left out: they also cover inhabited places (High Hrothgar is a Fort, Darkwater Crossing a Mine...).
DUNGEON_TYPES = {"Cave": "caves", "NordicRuins": "Nordic ruins", "DwemerRuin": "Dwemer ruins"}
EXPECTED = {"Cave": 73, "NordicRuins": 34, "DwemerRuin": 9}  # enabled markers of Tamriel, checked against world.json
CASTLE_MUSIC, CASTLE_MUSIC_FID, UNDERGROUND = "HO20_CastleEntrance", "0DD15E", "HO20_CastleUnderground"
CASTLE_CELLS = 11
ORGAN = "407C1C"

X0, X1, Y0 = -56.0, 54.0, -40.0  # map window, cells (west, east, south): room for a panel south-west
MAP_W, MAP_H = 930, 680
GLYPH = 20
NEUTRAL = (205, 205, 200)
CASTLE_GLOW = (235, 70, 60, 200)  # the banner's
SILENCE_SIZE = (470, 112)


def render(assets):
    game = assets.game
    castle = style.castle_marker(game)
    dungeons = dungeon_markers(game)
    castle_music(assets.data)
    organ_ref(assets.data)
    none_name = quoted_facts(assets.src)

    c = kit.Canvas(assets, kit.dark(SIZE, ss=SS), ss=SS)
    w, h = SIZE
    c.text((w / 2, 74), "Castle music in every dungeon", 60, WHITE, BOLD, "ms", 0.06, (DARK + (220,), 6), upper=True)
    c.glow_rule(w / 2, 100, 980, 24)
    c.text((w / 2, 146), "Fix 7 · what you heard after playing the castle's organ, and what you hear now", 30,
           GREY, LIGHT, "ms", 0.02)
    left, right = kit.split(c, top=168, bottom=1004, label_size=26)

    k = MAP_W / (X1 - X0)
    base, proj = terrain.render(game, X0, X1, Y0, Y0 + MAP_H / k, MAP_W * SS)
    base = style.moonlit(base, 0.3, 0.25).convert("RGBA")
    kit.darken(base, Image.new("L", base.size, 60))
    kit.darken(base, kit.vignette(base.size, 170, 0.55))
    glyphs = style.Glyphs(c)
    local = [(px / SS, py / SS) for px, py in (proj(m["x"], m["y"]) for m in dungeons)]
    centre_local = tuple(v / SS for v in proj(castle["x"], castle["y"]))

    for half, ok in ((left, False), (right, True)):
        ox, oy = (half[0] + half[2]) / 2 - MAP_W / 2, half[1] + 6
        frame = (ox, oy, ox + MAP_W, oy + MAP_H)
        c.img.alpha_composite(base, (round(ox * SS), round(oy * SS)))
        c.box(frame, (200, 200, 196, 70), width=1, radius=0)

        def at(m, ox=ox, oy=oy):
            px, py = proj(m["x"], m["y"])
            return ox + px / SS, oy + py / SS

        centre = at(castle)
        if ok:
            ring(c, centre, 36, AFTER + (240,), 3)
        else:
            ripples(c, centre, frame)
        for m in dungeons:
            glyphs.put(m["type"], at(m), GLYPH, NEUTRAL)
        for m in dungeons:
            x, y = at(m)
            c.text((x + 9, y - 6), "♪", 21, NEUTRAL if ok else BEFORE, BOLD, "ls", 0, (DARK + (235,), 3))
        lines = label_lines(castle["name"], ok)
        castle_box = box_around(centre_local, 30)
        label = free_box(local, label_size(c, lines), [castle_box], centre_local)
        silence = free_box(local, SILENCE_SIZE, [castle_box, label], (0, MAP_H))
        c.icon(castle["type"], centre, 48, halo=(CASTLE_GLOW, 9))
        castle_label(c, centre, shift(label, ox, oy), lines)
        silence_panel(c, shift(silence, ox, oy), none_name, ok)

    footer(c, left, False,
           [("Play the organ, then stop it: ", GREY), (CASTLE_MUSIC, WHITE, UI), (f" [{CASTLE_MUSIC_FID}]", GREY),
            (" stays on the game's global music stack", GREY)],
           "The castle theme plays in every dungeon")
    footer(c, right, True,
           [("The organ no longer pushes it: ", GREY), (f"{CASTLE_CELLS} castle cells", WHITE, UI),
            (" carry ", GREY), (CASTLE_MUSIC, WHITE, UI), (" themselves", GREY)],
           "Every dungeon plays its own music again")
    legend(c, glyphs, dungeons, h - 26)
    return c.finish()


# ---------------------------------------------------------------- data
def dungeon_markers(game):
    """Enabled dungeon-type map markers of Tamriel, sorted by FormKey."""
    found = sorted((m for m in terrain.markers(game) if m["worldspace"] == "Tamriel" and m["type"] in DUNGEON_TYPES
                    and not m["initiallyDisabled"]), key=lambda m: m["formKey"])
    for t, n in EXPECTED.items():
        data.expect_count((m for m in found if m["type"] == t), n, f"{t} map markers of Tamriel")
    return found


def castle_music(castle):
    """The castle cells whose own music type is the castle music; the spider cave has its own."""
    cells = [cl for cl in castle.cells if cl["music"] and cl["music"]["editorId"] == CASTLE_MUSIC]
    data.expect(all(data.fid(cl["music"]["formKey"]) == CASTLE_MUSIC_FID and cl["music"]["type"] == "MusicType"
                    and cl["location"]["editorId"] == "HO20_CastleLocation" for cl in cells),
                f"{CASTLE_MUSIC} [{CASTLE_MUSIC_FID}]: castle cells")
    data.expect_count(cells, CASTLE_CELLS, f"cells with music {CASTLE_MUSIC}")
    data.expect_equal(castle.cell("aaaHO20CastleSpiderCave")["music"]["editorId"], UNDERGROUND,
                      "music of the spider cave")


def organ_ref(castle):
    cell, ref = castle.ref(ORGAN)
    data.expect_equal(ref["base"]["name"], "Organ", "base of the organ reference")
    data.expect_equal(cell["editorId"], "aaaHO20CastleEntranceNew", "cell of the organ")
    data.expect(castle.patched(ref, "persistent") and not ref["persistent"], "organ made persistent by the patch")


def quoted_facts(src):
    """What docs/FIXES.md and the shipped scripts say the image shows; returns the silence's EditorID."""
    src.doc("`_NONE` (silences all music)")
    src.doc(f"`{CASTLE_MUSIC}` (priority 50), which then plays in every\ndungeon of the game")
    src.doc("Play the organ, stop it, leave the castle and enter any dungeon: the dungeon's own music plays.")
    src.doc("the castle cells carry it themselves")
    src.doc("the silence lasts only while the organ's cell is loaded")
    src.doc("Maintenance quest, on load: removes the leaked `HO20_CastleEntrance` push, and the `_NONE` push")
    src.psc("NoMusic.Add()", "HO20_CastleOrganScript")
    return src.psc("{_NONE: pushed globally by the original organ script.}", "DCF_MaintenancePlayerAlias")[1:6]


# ---------------------------------------------------------------- drawing
def ring(c, centre, r, colour, width):
    c._layer(lambda d: d.ellipse(c.s(centre[0] - r, centre[1] - r, centre[0] + r, centre[1] + r), outline=colour,
                                 width=round(width * c.ss)))


def ripples(c, centre, frame):
    """Rings of the castle music spreading from the castle over the whole map, clipped to it."""
    layer = Image.new("RGBA", c.img.size)
    d = ImageDraw.Draw(layer)
    for i, r in enumerate((60, 130, 230, 360, 520, 700, 900)):
        d.ellipse(c.s(centre[0] - r, centre[1] - r, centre[0] + r, centre[1] + r),
                  outline=BEFORE + (max(40, 160 - i * 20),), width=round(2.5 * c.ss))
    clip = Image.new("L", c.img.size)
    ImageDraw.Draw(clip).rectangle(c.s(*frame), fill=255)
    layer.putalpha(Image.composite(layer.getchannel("A"), clip, clip))
    c.img.alpha_composite(layer)


def label_lines(name, ok):
    second = [("♪ ", AFTER, BOLD), ("castle music: inside only", WHITE)] if ok else \
             [("organ played, then stopped", WHITE)]
    return name, second


def label_size(c, lines):
    name, second = lines
    width = max(c.measure(name.upper(), 26, BOLD, 0.1), sum(c.measure(p[0], 23, p[2] if len(p) > 2 else UI)
                                                           for p in second))
    return round(width + 28), 70


def castle_label(c, centre, box, lines):
    """Name of the castle and what happens there, on a dark panel in a clear spot, tied to the marker."""
    name, second = lines
    near = (min(max(centre[0], box[0]), box[2]), min(max(centre[1], box[1]), box[3]))
    d = math.dist(centre, near)
    if d > 34:
        t = 30 / d
        c.line([(centre[0] + (near[0] - centre[0]) * t, centre[1] + (near[1] - centre[1]) * t), near],
               WHITE + (170,), 2)
    c.panel(box, alpha=210, radius=6, border=(200, 200, 196, 90))
    c.text((box[0] + 14, box[1] + 30), name, 26, WHITE, BOLD, "ls", 0.1, upper=True)
    c.runs((box[0] + 14, box[1] + 59), second, 23, UI)


def silence_panel(c, box, none_name, ok):
    """The second symptom: the organ's silence left on the stack, and how it ends now."""
    c.panel(box, alpha=225, radius=8, border=(AFTER if ok else BEFORE) + (210,))
    bx, by = box[0] + 22, box[1] + 40
    tx = bx + 52
    if ok:
        c.badge((bx + 14, by + 4), True, 34)
        c.text((tx, by), "Leave while it plays: the silence stays in its cell", 25, WHITE, LIGHT, "ls")
        c.text((tx, by + 36), "Music everywhere else", 28, AFTER, BOLD, "ls", 0.02)
        c.text((tx, by + 66), "existing saves: the leaked pushes are removed on load", 22, GREY, LIGHT, "ls", 0.01)
    else:
        muted_note(c, (bx + 14, by + 4), 40)
        c.runs((tx, by), [("Leave while it plays: ", WHITE), (none_name, BEFORE, BOLD), (" stays on the stack", WHITE)], 25,
               LIGHT)
        c.text((tx, by + 36), "No music at all, anywhere", 28, BEFORE, BOLD, "ls", 0.02)
        c.text((tx, by + 66), "the organ's silence, pushed for the whole game", 22, GREY, LIGHT, "ls", 0.01)


def box_around(p, r):
    return p[0] - r, p[1] - r, p[0] + r, p[1] + r


def shift(box, dx, dy):
    return box[0] + dx, box[1] + dy, box[2] + dx, box[3] + dy


def free_box(points, size, avoid, prefer, step=4, margin=6):
    """A box of `size` (map px) inside the map that hides no marker (its glyph and ♪) and no `avoid` box: of all the
    free positions on a `step` grid, the one whose nearest point is closest to `prefer`. Deterministic."""
    bw, bh = size
    pts = np.array(points)
    ink = np.stack([pts[:, 0] - 12, pts[:, 1] - 24, pts[:, 0] + 26, pts[:, 1] + 12], axis=1)  # glyph and its ♪
    blocks = np.concatenate([ink, np.array(avoid, dtype=float).reshape(-1, 4)])
    best = None
    for y in range(margin, MAP_H - bh - margin + 1, step):
        for x in range(margin, MAP_W - bw - margin + 1, step):
            if np.any((blocks[:, 0] < x + bw) & (blocks[:, 2] > x) & (blocks[:, 1] < y + bh) & (blocks[:, 3] > y)):
                continue
            nx, ny = min(max(prefer[0], x), x + bw), min(max(prefer[1], y), y + bh)
            d = math.dist(prefer, (nx, ny))
            if best is None or d < best[0]:
                best = (d, (x, y, x + bw, y + bh))
    data.expect(best is not None, f"no free spot of {size} on the map")
    return best[1]


def muted_note(c, xy, size):
    c.text(xy, "♪", size, BEFORE, BOLD, "mm")
    r = size * 0.48
    c.line([(xy[0] - r, xy[1] + r), (xy[0] + r, xy[1] - r)], BEFORE, 4)


def footer(c, half, ok, first, second):
    cx = (half[0] + half[2]) / 2
    y = half[1] + 6 + MAP_H + 40
    c.runs((cx, y), first, 24, LIGHT, anchor="m")
    colour = AFTER if ok else BEFORE
    c.runs((cx, y + 40), [("♪  ", NEUTRAL if ok else BEFORE, BOLD), (second, colour, BOLD)], 31, BOLD, 0.03,
           anchor="m")


def legend(c, glyphs, dungeons, y):
    """Bottom line: the marker types drawn, with their counts."""
    w = c.size[0]
    size, gap = 22, 30
    intro = f"{len(dungeons)} dungeon-type markers of the world map:"
    labels = [(t, f"{sum(1 for m in dungeons if m['type'] == t)} {words}") for t, words in DUNGEON_TYPES.items()]
    tail = "Tamriel, drawn from the game files"
    total = (c.measure(intro, size, LIGHT) + sum(gap + 24 + c.measure(s, size, LIGHT) for _t, s in labels)
             + gap * 1.5 + c.measure(tail, size, LIGHT))
    x = w / 2 - total / 2
    x += c.measure(intro, size, LIGHT)
    c.text((x, y), intro, size, GREY, LIGHT, "rs")
    for t, label in labels:
        x += gap
        glyphs.put(t, (x + 9, y - 8), 22, NEUTRAL)
        x += 24
        c.text((x, y), label, size, GREY, LIGHT, "ls")
        x += c.measure(label, size, LIGHT)
    c.text((x + gap * 1.5, y), tail, size, DIM, LIGHT, "ls")
    c.text((x + gap * 0.75, y - 7), "·", size, DIM, LIGHT, "mm")
