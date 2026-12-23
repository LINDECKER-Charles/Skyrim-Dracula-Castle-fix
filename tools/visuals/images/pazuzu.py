"""Fix 3: Pazuzu, the second familiar."""
from images import _scene

NAME = "pazuzu"
SIZE = (1920, 1080)
STAMP = True


def render(assets):
    assets.src.doc("Recruit Scourge, then Pazuzu: Scourge teleports home")
    return _scene.captioned(assets, "pazuzu", SIZE, "A second familiar",
                            "Recruit Pazuzu while Scourge follows you: Scourge now goes home first")
