"""Nexus main image: the castle by night on the Solitude coast, with the emblem and the title."""
import kit
from images import _scene
from kit import BOLD, DARK, GREY, LIGHT, WHITE

NAME = "nexus-cover"
SIZE = (1920, 1080)
STAMP = True

LEFT, TOP = 84, 110
HALO = (DARK + (220,), 9)


def render(assets):
    assets.src.readme("No SKSE needed.")
    c = _scene.canvas(assets, "castle", SIZE)
    c.shade(kit.ramp(SIZE, [(0, 190), (.36, 130), (.5, 0), (1, 0)], horizontal=True))
    c.shade(kit.vignette(SIZE, 110, 0.6))
    c.emblem(LEFT, TOP + 89, 178)
    c.text((LEFT, TOP + 236), "Skyrim Special Edition patch", 30, GREY, BOLD, "ls", 0.22, HALO, upper=True)
    for y, word in ((TOP + 366, "Dracula's"), (TOP + 500, "Castle Fix")):
        width = c.text((LEFT, y), word, 138, WHITE, BOLD, "ls", 0.03, HALO, upper=True)
    c.glow_rule(LEFT + width / 2, TOP + 540, width + 80, 30)
    for i, line in enumerate(("Bug fixes for ayrasci's Dracula's Castle", "Works on a save in progress", "No SKSE needed")):
        c.text((LEFT, TOP + 624 + 52 * i), line, 38, GREY if i else WHITE, LIGHT, "ls", 0.01, HALO)
    return c.finish()
