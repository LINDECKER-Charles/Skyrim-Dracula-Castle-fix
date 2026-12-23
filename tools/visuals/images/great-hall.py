"""Fix 6: the great hall the residents live in."""
from images import _scene

NAME = "great-hall"
SIZE = (1920, 1080)
STAMP = True


def render(assets):
    assets.src.doc("`HO20_CastleWorkerFaction` becomes Ally with itself")
    return _scene.captioned(assets, "great-hall", SIZE, "The great hall",
                            "The residents and your followers are now allies (partly a hypothesis)")
