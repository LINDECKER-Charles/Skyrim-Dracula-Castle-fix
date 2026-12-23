"""Fix 4: the friendly guards at the castle's gate, behind the dialogue menu of one who follows you: "Stay here for a
bit." is offered again."""
import data
from images import _interface as ui
from images import _scene

NAME = "castle-guards"
SIZE = (1920, 1080)
STAMP = True

QUEST, ALIAS = "HO20_CastleWorkerDialogue", "Animal"
GUARDS = ("299D45", "21B76D")  # both friendly guard bases
WAIT_INFO = "1A1B17"


def render(assets):
    castle = assets.data
    menus = {patched: {tuple(info["formKey"] for _, info in _topics(castle, g, patched)) for g in GUARDS}
             for patched in (False, True)}
    wait = data.formkey(WAIT_INFO)
    data.expect(all(wait not in menu for menu in menus[False]), "the guards offer the wait line without the patch")
    data.expect(all(wait in menu for menu in menus[True]), "a guard does not offer the wait line with the patch")
    topics = _topics(castle, GUARDS[0], patched=True)
    lines = [castle.line(castle.player_line(t, i)) for t, i in topics]
    return _scene.talking(assets, "guards", SIZE, lines, [i["formKey"] for _, i in topics].index(wait))


def _topics(castle, guard, patched):
    return ui.offered(castle, QUEST, ui.follower(castle, guard, QUEST, ALIAS, patched), patched)
