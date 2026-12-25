"""The first ten fixes at a glance (version 1.0.0): one view of the castle per fix."""
import data
import kit
from images import _scene
from kit import BLOOD, BOLD, DARK, FRAME, WHITE

NAME = "fixes-overview"
SIZE = (1920, 1080)
STAMP = True

COLUMNS, GAP = 3, 6
# (fixes of docs/FIXES.md, view, part of the view kept, what now works)
TILES = (
    ((1,), "scourge", (0.7, 0.5), "Familiars leave when dismissed"),
    ((2,), "throne-room", (0.5, 0.6), "The portal no longer replays"),
    ((3,), "pazuzu", (0.5, 0.5), "The first familiar goes home"),
    ((4,), "guards", (0.3, 0.5), "Castle guards can wait"),
    ((5,), "cave-before", (0.5, 0.5), "These enemies leave with the Count"),
    ((6,), "great-hall", (0.5, 0.5), "Residents and followers allied"),
    ((7,), "organ", (0.6, 0.5), "The music stays in the castle"),
    ((8, 9), "travel-skull", (0.5, 0.5), "Leo, skull, Ichigato, zombies"),
    ((10,), "scourge-close", (0.5, 0.5), "One Scourge, two IDs explained"),
)


def render(assets):
    data.expect_equal(sorted(n for fixes, *_ in TILES for n in fixes), sorted(assets.src.fix_table)[:10], "fixes shown")
    c = kit.Canvas.on_dark(assets, SIZE, ss=1)
    rows = -(-len(TILES) // COLUMNS)
    w, h = (SIZE[0] - GAP * (COLUMNS - 1)) // COLUMNS, (SIZE[1] - GAP * (rows - 1)) // rows
    for i, (fixes, shot, centring, text) in enumerate(TILES):
        x, y = i % COLUMNS * (w + GAP), i // COLUMNS * (h + GAP)
        view = _scene.frame(shot, (w, h), centring)
        kit.darken(view, kit.ramp((w, h), [(0, 0), (.6, 0), (1, 235)], horizontal=False), DARK)
        c.img.alpha_composite(view, (x, y))
        number = " · ".join(map(str, fixes))
        radius = 25
        c.token((x + 40, y + 40), radius, BLOOD + (255,), FRAME + (200,), number, WHITE, 2,
                30 if len(fixes) == 1 else 20)
        c.text((x + 22, y + h - (56 if i >= len(TILES) - COLUMNS else 24)), text,
               c.fit(text, w - 44, 34, BOLD, 0.02), WHITE, BOLD, "ls", 0.02, (DARK + (230,), 5))
    return c.finish()
