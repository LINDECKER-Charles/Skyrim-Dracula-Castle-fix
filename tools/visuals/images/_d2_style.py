"""Shared pieces of the fix diagrams familiar-alias, portal-loop and small-fixes: parchment canvas, titles, slots,
name plates, verdict lines and the castle / player marks."""
import data
import kit
import terrain
from kit import AFTER_INK, BEFORE_INK, BOLD, BOOK, INK, INK_DIM, LIGHT

SS = 2
CASTLE_MARKER = "23A0D7:DraculasCastle.esp"


def parchment(assets, size):
    return kit.Canvas(assets, kit.parchment(assets, size, ss=SS), ss=SS)


def dark(assets, size):
    return kit.Canvas(assets, kit.dark(size, ss=SS), ss=SS)


def title(c, text, y=70, size=54, colour=INK):
    c.text((c.size[0] / 2, y), text, size, colour, BOOK, "ms")


def ink(ok):
    return AFTER_INK if ok else BEFORE_INK


def verdict(c, xy, ok, text, size=25, font=BOLD, colour_=None):
    """Badge ✓ / ✗ then a line in the matching ink; returns the right end."""
    x, y = xy
    c.badge((x + size * 0.55, y - c.cap_height(size, font) / 2), ok, size * 1.15)
    w = c.text((x + size * 1.45, y), text, size, colour_ or ink(ok), font)
    return x + size * 1.45 + w


def slot(c, box, alias, holder, state=None, empty_text="empty"):
    """The quest alias drawn as a slot: its name on the left, what it holds (or empty, dashed) on the right."""
    x0, y0, x1, y1 = box
    cy = (y0 + y1) / 2
    c.box(box, INK, fill=(255, 248, 230, 70), width=3, radius=12)
    lw = c.text((x0 + 18, cy), alias, 26, INK, BOLD, "lm")
    c.line([(x0 + 34 + lw, y0 + 10), (x0 + 34 + lw, y1 - 10)], INK_DIM + (200,), 2)
    inner = (x0 + 48 + lw, y0 + 10, x1 - 10, y1 - 10)
    if holder is None:
        c.box(inner, INK_DIM, width=2, radius=8, dashed=True)
        c.text(((inner[0] + inner[2]) / 2, cy), empty_text, 26, INK_DIM, LIGHT, "mm")
    else:
        tone = {None: INK, True: AFTER_INK, False: BEFORE_INK}[state]
        c.box(inner, tone, fill=tone + (40,), width=2, radius=8)
        c.text(((inner[0] + inner[2]) / 2, cy), holder, 28, tone, BOLD, "mm")


def plate(c, centre, name, fid=None, tone=INK, w=200, h=76, fill_alpha=55, dashed=False):
    """A familiar's name plate: name, and its FormID under it."""
    cx, cy = centre
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    c.box(box, tone, fill=(255, 248, 230, fill_alpha), width=3, radius=10, dashed=dashed)
    if fid:
        c.text((cx, cy - 4), name, 28, tone, BOLD, "ms")
        c.text((cx, cy + 22), fid, 22, INK_DIM, LIGHT, "ms", 0.06)
    else:
        c.text((cx, cy), name, 28, tone, BOLD, "mm")
    return box


def you(c, centre, r=34, tone=INK):
    """The player: a ring with YOU."""
    cx, cy = centre
    c.box((cx - r, cy - r, cx + r, cy + r), tone, fill=(255, 248, 230, 90), width=3, radius=r)
    c.text((cx, cy), "YOU", 22, tone, BOLD, "mm", 0.08)


def castle(c, centre, height=74, tint=None, caption=True, caption_colour=INK):
    """The castle's own map marker (DraculasCastle.esp, Castle Karstaag glyph of map.swf), with its name."""
    m = terrain.marker(c.game, formkey=CASTLE_MARKER)
    data.expect(m["plugin"] == data.PLUGIN and m["name"] == "Castle Dracula", f"castle map marker: {m}")
    c.icon(m["type"], centre, height, tint)
    if caption:
        c.text((centre[0], centre[1] + height * 0.62 + 4), m["name"], 22, caption_colour, BOLD, "mt", 0.06)
    return m


def portal(c, centre, r, tone, width=3):
    """A teleport: three nested ellipses (drawn here)."""
    cx, cy = centre
    for k, a in ((1.0, 255), (0.68, 200), (0.38, 150)):
        c.box((cx - r * k, cy - r * k * 1.25, cx + r * k, cy + r * k * 1.25), tone + (a,), width=width,
              radius=r * k)

