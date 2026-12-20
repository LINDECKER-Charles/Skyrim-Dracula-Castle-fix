"""Nexus main image: the banner's identity at 16:9 (the title over the moonlit Haafingar coast, the castle's own map
marker and the Solitude emblem at their positions in the game) with five confirmed fixes, one line each."""
from PIL import Image

import data
import kit
import terrain
from images import _a_style as style
from kit import AFTER, BOLD, DARK, GREY, LIGHT, WHITE

NAME = "nexus-cover"
SIZE = (1920, 1080)
STAMP = False
SS = 2

K = 58  # px per cell (the finest terrain LOD covers cells x -48..-1, y 8..44: the window stays inside)
CASTLE_AT = (1470, 700)  # px: where the castle stands on the cover
CASTLE_GLOW = (235, 70, 60, 200)  # the banner's
LEFT = 104

# (fix number in docs/FIXES.md, its heading, what changes for the player). Only fixes whose status is "Confirmed".
PROMISES = [
    (1, "A familiar will not leave when dismissed", "Familiars leave when you dismiss them"),
    (3, "A second familiar silently replaces the first", "A second familiar sends the first one home"),
    (4, "Castle guards cannot wait and never go home", "Castle guards wait, then go back to their post"),
    (5, "Enemies keep coming back in the player home", "No more enemies coming back in your home"),
    (7, "Castle music in every dungeon, or no music at all", "The castle music stays in the castle"),
]
FIX_COUNT = 10
# The other fixes (2, 6, 8, 9): (shown, what docs/FIXES.md writes).
MORE = [("portal noise", "portal noise"), ("followers and residents allied", "Residents and your followers are now allies"),
        ("Leo Belmont", "Leo Belmont"), ("the travel skull", "travel skull"), ("Ichigato's loot", "Ichigato's loot"),
        ("paired zombies", "paired zombies")]


def render(assets):
    game, src = assets.game, assets.src
    castle = style.castle_marker(game)
    capital, sx, sy = terrain.capitals(game)["Haafingar"]
    data.expect_equal(capital, "Solitude", "capital of Haafingar")
    check_claims(src)

    w, h = SIZE
    cx, cy = castle["x"] / terrain.CELL, castle["y"] / terrain.CELL
    x0, y1 = cx - CASTLE_AT[0] / K, cy + CASTLE_AT[1] / K
    x1, y0 = x0 + w / K, y1 - h / K
    data.expect(x0 >= -48 and x1 <= 0 and y0 >= 8 and y1 <= 44, f"window {x0, x1, y0, y1} outside the finest LOD")
    img, proj = terrain.render(game, x0, x1, y0, y1, w * SS)
    img = style.moonlit(img).convert("RGBA")
    c = kit.Canvas(assets, img, ss=SS)
    size = img.size
    c.shade(Image.new("L", size, 24))
    c.shade(kit.vignette(size, 150, 0.6))
    c.shade(kit.ramp(size, [(0, 250), (.4, 236), (.58, 120), (.68, 0), (1, 20)], horizontal=True))
    c.shade(kit.ramp(size, [(0, 130), (.2, 0), (.8, 0), (1, 170)], horizontal=False))

    px, py = (v / SS for v in proj(castle["x"], castle["y"]))
    spx, spy = (v / SS for v in proj(sx, sy))
    c.shade(kit.spot(size, (px * SS, (py - 40) * SS), 520 * SS, 150))
    em = game.emblem(capital, 64 * SS)
    c.glyph(em, (em.width / 2, em.height / 2), (spx, spy))
    c.text((spx, spy + 54), capital, 26, GREY, BOLD, "ms", 0.12, (DARK + (230,), 6), upper=True)
    c.shade(kit.spot(size, (px * SS, py * SS), 230 * SS, 110), kit.BLOOD)
    c.icon(castle["type"], (px, py), 150, halo=(CASTLE_GLOW, 22))
    c.text((px, py + 118), castle["name"], 36, WHITE, BOLD, "ms", 0.12, (DARK + (240,), 7), upper=True)

    c.text((LEFT, 196), "Skyrim Special Edition patch", 34, GREY, BOLD, "ls", 0.3, (DARK + (200,), 6), upper=True)
    title_w = c.text((LEFT, 332), "Dracula's Castle Fix", 132, WHITE, BOLD, "ls", 0.04, (DARK + (220,), 10),
                     upper=True)
    data.expect(LEFT + title_w < spx - 50, "title runs into the Solitude emblem")
    c.glow_rule(LEFT + title_w / 2, 370, title_w + 80, 30)

    y = 484
    for _n, _heading, promise in PROMISES:
        c.badge((LEFT + 22, y - 14), True, 40)
        c.text((LEFT + 64, y), promise, 40, WHITE, LIGHT, "ls", 0.01, (DARK + (200,), 5))
        y += 70
    more = "Plus: " + ", ".join(shown for shown, doc in MORE if src.doc(doc))
    c.paragraph((LEFT, y + 24), more, 1000, 30, GREY, LIGHT, 1.3, max_lines=2, halo=(DARK + (200,), 4))

    sub = [("A patch for Dracula's Castle by ayrasci", WHITE), ("  ·  ", GREY), (f"{FIX_COUNT} fixes", WHITE),
           ("  ·  ", GREY), ("existing saves repaired", WHITE), ("  ·  ", GREY), ("no SKSE", WHITE)]
    c.runs((LEFT, 1000), sub, 32, LIGHT, 0.01, (DARK + (220,), 5))
    return c.finish()


def check_claims(src):
    """Every line of the cover against docs/FIXES.md and README.md."""
    headings = style.fix_headings(src)
    data.expect_equal(len(headings), FIX_COUNT, "fixes of docs/FIXES.md")
    data.expect_equal(sorted(headings), list(range(1, FIX_COUNT + 1)), "numbers of the fixes")
    for n, heading, _promise in PROMISES:
        data.expect_equal(headings[n], heading, f"heading of fix {n}")
        data.expect_equal(style.fix_status(src, n), "Confirmed", f"status of fix {n}")
    src.doc("The maintenance quest `DCF_MaintenanceQuest` (new record, start-game enabled) repairs on every game load")
    style.readme("No SKSE needed.")
