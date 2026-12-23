"""Fix 1: Scourge in the throne room, behind the dialogue menu he offers while he follows you. "Wait for me at the
castle." now acts on the familiar you talk to."""
import data
from images import _interface as ui
from images import _scene

NAME = "scourge-dismissal"
SIZE = (1920, 1080)
STAMP = True

QUEST, ALIAS = "HO20_CastleWorkerDialogue", "Animal"
SCOURGE, DISMISS_INFO = "2B85C2", "1A1B0A"


def render(assets):
    castle, src = assets.data, assets.src
    topics = ui.offered(castle, QUEST, ui.follower(castle, SCOURGE, QUEST, ALIAS, patched=True), patched=True)
    data.expect_equal(topics[0][1]["formKey"], data.formkey(DISMISS_INFO), "Scourge's first topic")
    src.psc("(GetOwningQuest() as HO20_CastleFollowerScript).DismissAnimalActor(akSpeaker)", "HO20_CF02")
    lines = [castle.line(castle.player_line(t, i)) for t, i in topics]
    return _scene.talking(assets, "scourge-talk", SIZE, lines, 0)
