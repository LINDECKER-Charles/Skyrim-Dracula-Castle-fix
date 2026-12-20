"""Shared by fixes-overview, residents-factions and existing-saves: the status of each fix as docs/FIXES.md states it,
the README lines the images quote, status chips, actor tokens and key icons."""
import re

from PIL import Image

import data
import kit
from kit import BOLD, DARK

README = data.ROOT / "README.md"

# Status column of the table of docs/FIXES.md -> chip word. Any other wording stops the build.
STATUS = {
    "Confirmed": "CONFIRMED",
    "Confirmed cause, effect on the noise likely": "CAUSE CONFIRMED · EFFECT LIKELY",
    "Partly hypothesis": "PARTLY HYPOTHESIS",
    "Explained": "EXPLAINED",
}
# Chip colours: outlined pills, never filled, so that they never read as the solid BEFORE / WITH THE FIX tags.
_AMBER, _AMBER_INK = (236, 190, 84), (140, 96, 10)
CHIP_DARK = {"CONFIRMED": (222, 222, 216), "CAUSE CONFIRMED · EFFECT LIKELY": _AMBER, "PARTLY HYPOTHESIS": _AMBER,
             "EXPLAINED": (132, 180, 236)}
CHIP_INK = {"CONFIRMED": kit.INK, "CAUSE CONFIRMED · EFFECT LIKELY": _AMBER_INK, "PARTLY HYPOTHESIS": _AMBER_INK,
            "EXPLAINED": kit.BLUE_INK}


def fix_table(src):
    """{number: (symptom, status)} of the table at the top of docs/FIXES.md; exactly 10 rows."""
    rows = re.findall(r"^\| \[(\d+)\]\([^)]*\) \| (.+?) \| (.+?) \| (.+?) \|$", src.fixes, re.M)
    data.expect_count(rows, 10, "fix rows in the table of docs/FIXES.md")
    table = {int(n): (symptom, status) for n, symptom, _where, status in rows}
    data.expect_equal(sorted(table), list(range(1, 11)), "fix numbers of docs/FIXES.md")
    return table


def chip_word(status):
    data.expect(status in STATUS, f"status {status!r} of docs/FIXES.md has no chip (see _d1_common.STATUS)")
    return STATUS[status]


def readme(text):
    """`text` as written in README.md, verbatim; else DataMismatch."""
    data.expect(text in README.read_text(encoding="utf-8"), f"{text!r} not found in README.md")
    return text


def status_chip(c, xy, word, size=22, anchor="r", ink=False, dashed=None):
    """Outlined pill with the status word, centred vertically on xy; anchor l / m / r. Returns its box."""
    colour = (CHIP_INK if ink else CHIP_DARK)[word]
    tracking = 0.1
    w = c.measure(word, size, BOLD, tracking) + size * 1.3
    h = size * 1.55
    x0 = xy[0] - {"l": 0, "m": w / 2, "r": w}[anchor]
    box = (x0, xy[1] - h / 2, x0 + w, xy[1] + h / 2)
    dashed = word != "CONFIRMED" if dashed is None else dashed
    c.box(box, colour, fill=None if ink else DARK + (150,), width=2, radius=h / 2 if not dashed else 6, dashed=dashed)
    c.text((x0 + w / 2, xy[1]), word, size, colour, BOLD, "mm", tracking)
    return box


def token(c, xy, r, fill, outline, letter=None, letter_colour=DARK, width=3, letter_size=None):
    """Round actor token with an optional initial."""
    x, y = xy
    c.box((x - r, y - r, x + r, y + r), outline, fill=fill, width=width, radius=r)
    if letter:
        c.text((x, y), letter, letter_size or r * 0.95, letter_colour, BOLD, "mm")


def key(c, name, xy, height):
    """A key icon of interface/exported/ (game.icon), `height` output px tall, centred on xy."""
    im = c.game.icon(name)
    h = round(height * c.ss)
    im = im.resize((round(im.width * h / im.height), h), Image.Resampling.LANCZOS)
    c.glyph(im, (im.width / 2, im.height / 2), xy)
    return im.width / c.ss
