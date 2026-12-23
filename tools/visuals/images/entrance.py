"""Existing saves: the entrance of the castle."""
from images import _scene

NAME = "entrance"
SIZE = (1920, 1080)
STAMP = True


def render(assets):
    assets.src.doc("repairs on every game load the state the")
    return _scene.captioned(assets, "entrance", SIZE, "Come home to a repaired save",
                            "The state the original scripts leaked is repaired on every load")
