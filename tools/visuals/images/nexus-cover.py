"""Nexus main image: the castle by night on the Solitude coast, with the title."""
import data
import kit
from images import _scene
from kit import BOLD, DARK, GREY, LIGHT, WHITE

NAME = "nexus-cover"
SIZE = (1920, 1080)
STAMP = True

LEFT = 84
HALO = (DARK + (220,), 9)


def render(assets):
    fixes = data.expect_count(assets.src.fix_table, 10, "fixes of docs/FIXES.md")
    assets.src.readme("No SKSE needed.")
    c = _scene.canvas(assets, "castle", SIZE)
    c.shade(kit.ramp(SIZE, [(0, 190), (.36, 130), (.5, 0), (1, 0)], horizontal=True))
    c.shade(kit.vignette(SIZE, 110, 0.6))
    c.text((LEFT, 236), "Skyrim Special Edition patch", 30, GREY, BOLD, "ls", 0.22, HALO, upper=True)
    for y, word in ((366, "Dracula's"), (500, "Castle Fix")):
        width = c.text((LEFT, y), word, 138, WHITE, BOLD, "ls", 0.03, HALO, upper=True)
    c.glow_rule(LEFT + width / 2, 540, width + 80, 30)
    for y, line in ((624, f"{len(fixes)} fixes for ayrasci's Dracula's Castle"), (676, "Works on a save in progress"),
                    (728, "No SKSE needed")):
        c.text((LEFT, y), line, 38, WHITE if y == 624 else GREY, LIGHT, "ls", 0.01, HALO)
    return c.finish()
