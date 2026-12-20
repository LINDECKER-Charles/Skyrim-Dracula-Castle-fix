"""README header: the title over a dark relief map of the Haafingar coast, with the castle's own map marker and the
Solitude emblem at their positions in the game."""
from PIL import Image

import data
import kit
import terrain
from kit import BOLD, DARK, GREY, LIGHT, WHITE

NAME = "banner"
SIZE = (1280, 400)
STAMP = False

K = 46  # px per cell
CASTLE_X = 1000  # px: where the castle stands on the banner


def render(assets):
    game = assets.game
    castle = terrain.marker(game, formkey="23A0D7:DraculasCastle.esp")
    data.expect(castle["plugin"] == "DraculasCastle.esp" and castle["name"] == "Castle Dracula",
                    f"castle map marker: {castle}")
    capital, sx, sy = terrain.capitals(game)["Haafingar"]
    w, h = SIZE
    cx, cy = castle["x"] / terrain.CELL, castle["y"] / terrain.CELL
    mid_y = (cy + sy / terrain.CELL) / 2
    x0 = cx - CASTLE_X / K
    img, proj = terrain.render(game, x0, x0 + w / K, mid_y - h / K / 2, mid_y + h / K / 2, w)
    img = moonlit(img).convert("RGBA")
    c = kit.Canvas(assets, img)
    c.shade(Image.new("L", img.size, 40))
    c.shade(kit.vignette(img.size, 150, 0.6))
    px, py = proj(castle["x"], castle["y"])
    c.shade(kit.spot(img.size, (px, py - 30), 300, 150))
    c.shade(kit.ramp(img.size, [(0, 248), (.34, 225), (.55, 70), (.68, 0), (1, 30)], horizontal=True))
    c.shade(kit.ramp(img.size, [(0, 120), (.22, 0), (.78, 0), (1, 150)], horizontal=False))

    spx, spy = proj(sx, sy)
    em = game.emblem(capital, 44)
    c.glyph(em, (em.width / 2, em.height / 2), (spx, spy))
    c.text((spx, spy + 36), capital, 17, GREY, BOLD, "ms", 0.12, (DARK + (230,), 4), upper=True)
    c.shade(kit.spot(img.size, (px, py), 110, 90), kit.BLOOD)
    c.icon(castle["type"], (px, py), 64, halo=((235, 70, 60, 200), 10))
    c.text((px, py + 52), castle["name"], 21, WHITE, BOLD, "ms", 0.12, (DARK + (240,), 5), upper=True)

    x = 64
    c.text((x, 102), "Skyrim Special Edition patch", 26, GREY, BOLD, "ls", 0.3, (DARK + (200,), 5), upper=True)
    c.text((x, 186), "Dracula's Castle Fix", 86, WHITE, BOLD, "ls", 0.05, (DARK + (220,), 8), upper=True)
    c.glow_rule(x + 270, 212, 560, 26)
    c.text((x, 264), "Bug fixes for Dracula's Castle by ayrasci", 32, WHITE, LIGHT, "ls", 0.02, (DARK + (220,), 5))
    c.text((x, 306), "Familiars · castle guards · followers · music · respawns", 22, GREY, LIGHT, "ls", 0.03,
           (DARK + (220,), 4))
    return c.finish()


def moonlit(img):
    """Terrain colours pulled towards a cold, desaturated night tone."""
    grey = Image.merge("RGB", [img.convert("L")] * 3)
    cold = Image.new("RGB", img.size, (70, 84, 104))
    return Image.blend(Image.blend(img, grey, 0.45), Image.blend(grey, cold, 0.5), 0.35)
