"""README header: the title beside the castle by night."""
import kit
from images import _scene
from kit import BOLD, DARK, GREY, LIGHT, WHITE

NAME = "banner"
SIZE = (1280, 400)
STAMP = True

LEFT = 56
HALO = (DARK + (220,), 6)


def render(assets):
    c = _scene.canvas(assets, "castle-wide", SIZE)
    c.shade(kit.ramp(SIZE, [(0, 200), (.4, 130), (.56, 0), (1, 0)], horizontal=True))
    c.text((LEFT, 122), "Skyrim Special Edition patch", 22, GREY, BOLD, "ls", 0.26, HALO, upper=True)
    width = c.text((LEFT, 200), "Dracula's Castle Fix", 74, WHITE, BOLD, "ls", 0.03, HALO, upper=True)
    c.glow_rule(LEFT + width / 2, 226, width + 40, 24)
    c.text((LEFT, 276), "Bug fixes for Dracula's Castle by ayrasci", 30, WHITE, LIGHT, "ls", 0.02, HALO)
    return c.finish()
