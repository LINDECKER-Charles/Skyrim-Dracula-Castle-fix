"""Fixes 8 and 9: the travel skull of the entrance."""
from images import _scene

NAME = "travel-skull"
SIZE = (1920, 1080)
STAMP = True


def render(assets):
    assets.src.doc("it now reopens the travel menu")
    return _scene.captioned(assets, "travel-skull", SIZE, "The travel skull",
                            "“Back” reopens the travel menu; Leo, Ichigato's loot and the paired zombies are fixed too")
