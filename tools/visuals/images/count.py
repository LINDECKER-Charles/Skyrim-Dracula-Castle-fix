"""Fix 5: the Count in his quarters; his death is what clears the castle."""
from images import _scene

NAME = "count"
SIZE = (1920, 1080)
STAMP = True


def render(assets):
    assets.src.doc("After the Count is killed, enemies still respawn inside the castle")
    return _scene.captioned(assets, "count", SIZE, "The Count",
                            "His death clears the castle of its enemies: five of them never got the message")
