"""Fix 10: the one Scourge of the game, with his two IDs."""
import data
from images import _scene

NAME = "scourge"
SIZE = (1920, 1080)
STAMP = True

BASE, REFERENCE = "2B85C2", "2B85C3"


def render(assets):
    castle = assets.data
    name = castle.npc(BASE)["name"]
    data.expect_equal(castle.unique_ref(BASE)[1]["formKey"], data.formkey(REFERENCE), "the one placed Scourge")
    return _scene.captioned(assets, "scourge-close", SIZE, f"One {name}, two IDs",
                            f"{REFERENCE} is the dog, {BASE} his base NPC, which prid refuses")
