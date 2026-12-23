"""Fix 7: the organ that leaked the castle music."""
from images import _scene

NAME = "organ"
SIZE = (1920, 1080)
STAMP = True


def render(assets):
    assets.src.doc("never pops them")
    return _scene.captioned(assets, "organ", SIZE, "The organ",
                            "It no longer leaks the castle music into every dungeon")
