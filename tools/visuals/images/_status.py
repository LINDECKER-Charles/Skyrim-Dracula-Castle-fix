"""Status of a fix as docs/FIXES.md states it (`data.Sources.fix`), drawn as an outlined chip. Used by fixes-overview
and residents-factions."""
import data
from kit import BOLD, DARK

# Status column of the table of docs/FIXES.md -> chip word. Any other wording stops the build.
WORDS = {
    "Confirmed": "CONFIRMED",
    "Confirmed cause, effect on the noise likely": "CAUSE CONFIRMED · EFFECT LIKELY",
    "Partly hypothesis": "PARTLY HYPOTHESIS",
    "Explained": "EXPLAINED",
}
# Outlined pills, never filled, so that they never read as the solid BEFORE / WITH THE FIX tags.
_AMBER = (236, 190, 84)
COLOURS = {"CONFIRMED": (222, 222, 216), "CAUSE CONFIRMED · EFFECT LIKELY": _AMBER, "PARTLY HYPOTHESIS": _AMBER,
           "EXPLAINED": (132, 180, 236)}


def word(fix):
    """Chip word of a fix (data.Fix)."""
    data.expect(fix.status in WORDS, f"status {fix.status!r} of fix {fix.number} has no chip (see _status.WORDS)")
    return WORDS[fix.status]


def chip(c, xy, fix, size=22, anchor="r"):
    """Outlined pill with the fix's status word, centred vertically on xy; anchor l / m / r. Dashed unless confirmed.
    Returns its box."""
    text = word(fix)
    colour = COLOURS[text]
    tracking = 0.1
    w = c.measure(text, size, BOLD, tracking) + size * 1.3
    h = size * 1.55
    x0 = xy[0] - {"l": 0, "m": w / 2, "r": w}[anchor]
    box = (x0, xy[1] - h / 2, x0 + w, xy[1] + h / 2)
    dashed = text != "CONFIRMED"
    c.box(box, colour, fill=DARK + (150,), width=2, radius=h / 2 if not dashed else 6, dashed=dashed)
    c.text((x0 + w / 2, xy[1]), text, size, colour, BOLD, "mm", tracking)
    return box
