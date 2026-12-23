"""Fix 5: the spider cave after the Count's death, with the two hostile giants the original plugin leaves there, then
as the patched plugin places it."""
import data
import kit
from images import _scene
from kit import DARK, FRAME

NAME = "spider-cave"
SIZE = (1920, 1080)
STAMP = True

DEATH_MARKER = "299D46"
GIANTS = ("18858A", "18858B")


def render(assets):
    castle = assets.data
    for giant in GIANTS:
        ref = castle.ref(giant)[1]
        data.expect(castle.enable_parent(ref) is None, f"{giant} has an enable parent without the patch")
        data.expect_equal(castle.enable_parent(ref, patched=True)[0], data.formkey(DEATH_MARKER), f"parent of {giant}")
    half = (SIZE[0] // 2, SIZE[1])
    c = kit.Canvas.on_dark(assets, SIZE, ss=1)
    for i, shot in enumerate(("cave-before", "cave-after")):
        c.img.alpha_composite(_scene.frame(shot, half), (i * half[0], 0))
        c.shade(kit.ramp(SIZE, [(0, 190 if not i else 0), (.16, 0), (1, 0)], horizontal=False), DARK)
        c.tag((half[0] * (i + .5), 60), bool(i), 34)
    c.shade(kit.ramp(SIZE, [(0, 0), (.9, 0), (1, 190)], horizontal=False))
    c.line([(half[0], 0), (half[0], SIZE[1])], FRAME + (160,), 3)
    return c.finish()
