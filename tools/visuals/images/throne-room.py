"""Fix 2: the throne room, where Scourge stays quiet once home."""
from images import _scene

NAME = "throne-room"
SIZE = (1920, 1080)
STAMP = True


def render(assets):
    assets.src.doc("ignores package restarts while a teleport is running")
    return _scene.captioned(assets, "throne-room", SIZE, "A quiet throne room",
                            "The home script no longer replays the portal on every AI restart")
