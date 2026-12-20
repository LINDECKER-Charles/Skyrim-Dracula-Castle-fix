"""Fixes 1 and 3: "Wait for me at the castle." to Scourge. Before, he grumbles and stays your teammate (the line acted
on the castle's single Animal slot and never cleared the flag); with the fix the familiar you talk to is released and
sent home by his own script, or, if another follower framework holds him, a notification says to dismiss him there."""
import data
import kit
from images import _interface as ui
from kit import AFTER, BEFORE, GREY, LIGHT, UI, WHITE

NAME = "illustration-familiar-dismiss"
SIZE = (1920, 1080)
STAMP = True

QUEST, ALIAS = "HO20_CastleWorkerDialogue", "Animal"
SCOURGE_NPC, SCOURGE_REF = "2B85C2", "2B85C3"
DISMISS_INFO = "1A1B0A"
CFF = "05C84E:Skyrim.esm"  # CurrentFollowerFaction
DIALOGUE_WINDOW = (566, 412, 1090, 646)  # topic list from the centre row down, and the subtitle under it
CONSOLE_WINDOW = (44, 427, 404, 507)  # the first three lines of the console's history
HUD_WINDOW = (56, 46, 800, 96)  # the first notification of the HUD
K_DIALOGUE, K_CONSOLE, K_HUD = 1.5, 1.5, 1.12
MARGIN = 70  # px between a half's edge and its pieces


def render(assets):
    castle, src = assets.data, assets.src
    scourge, topics, reply = _dialogue(castle)
    lines = [castle.line(castle.player_line(t, i)) for t, i in topics]
    teammate = (_console_ref(castle), "getplayerteammate")
    notice = src.literal("This companion is managed by another follower framework: dismiss it there.",
                         "HO20_CastleFollowerScript")
    home = _home(castle, src)

    c = kit.Canvas.on_dark(assets, SIZE)
    c.runs((960, 64), [("Talking to ", GREY, LIGHT), (scourge, WHITE, UI), (" while he follows you", GREY, LIGHT)],
           36, anchor="m")
    halves = kit.split(c, top=96, bottom=1000, label_size=30)

    for (x0, y0, x1, _y1), fixed in zip(halves, (False, True)):
        left, width = x0 + MARGIN, x1 - x0 - 2 * MARGIN
        window = kit.Window(c, DIALOGUE_WINDOW, K_DIALOGUE, (left, y0 + 22))
        ui.dialogue_topics(window, lines, 0)
        ui.subtitle(window, reply)
        window.paste()

        con = kit.Window(c, CONSOLE_WINDOW, K_CONSOLE, (left, window.box[3] + 26))
        ui.console_background(con)
        value = "0.00" if fixed else "1.00"
        boxes = ui.console_history(con, [f"prid {teammate[0]}", teammate[1], f"GetPlayerTeammate >> {value}"])
        con.paste()
        reply_box = boxes[-1]
        mid = (reply_box[1] + reply_box[3]) / 2
        colour = AFTER if fixed else BEFORE
        c.box((reply_box[0] - 10, reply_box[1] - 9, reply_box[2] + 10, reply_box[3] + 9), colour,
              fill=colour + (36,), width=2, radius=4)
        c.badge((con.box[2] + 30, mid), fixed, 38)
        c.line([(reply_box[2] + 10, mid), (con.box[2] + 11, mid)], colour, 2)
        verdict = "Teammate flag cleared: he is sent home" if fixed else "He grumbles, and stays your teammate"
        tx = con.box[2] + 62
        lines_v = c.wrap(verdict, left + width - tx, 30, UI)
        data.expect(len(lines_v) <= 2, f"verdict {verdict!r} needs {len(lines_v)} lines")
        top = mid - (len(lines_v) - 1) * 36 / 2 + c.cap_height(30) / 2
        for i, ln in enumerate(lines_v):
            c.text((tx, top + i * 36), ln, 30, AFTER if fixed else BEFORE, UI)

        note_y = con.box[3] + 62
        if fixed:
            note = f"The line now dismisses the familiar you talk to, and his own script sends him home: {home}."
        else:
            note = (f"The line acted on the castle's single “{ALIAS}” follower slot, not on the familiar you talk "
                    "to, and nothing ever cleared his teammate flag.")
        c.paragraph((left, note_y), note, width, 26, WHITE, LIGHT, 1.3, max_lines=2)
        label_y = note_y + 2 * 26 * 1.3 + 26
        c.text((left, label_y), "If NFF manages him instead:", 24, GREY, LIGHT)
        hud = kit.Window(c, HUD_WINDOW, K_HUD, (left, label_y + 16))
        if fixed:
            ui.hud_message(hud, notice)
            hud.paste()
        else:
            # The castle slot is empty: the original script shows its dismissal message and changes nothing.
            c.box(hud.box, BEFORE, fill=BEFORE + (24,), width=2, radius=0, dashed=True)
            c.text((left + 22, (hud.box[1] + hud.box[3]) / 2 + c.cap_height(27) / 2),
                   "The castle's slot is empty: the same answer, and nothing happens.", 27, BEFORE, UI)
    return c.finish()


def _dialogue(castle):
    """Scourge's name, the castle topics he is offered while he follows (the same before and with the patch), and his
    answer to the dismissal."""
    npc = castle.npc(SCOURGE_NPC)
    lists = []
    for patched in (False, True):
        subject = ui.follower(castle, SCOURGE_NPC, QUEST, ALIAS, patched)
        data.expect(CFF in subject.factions, "the Animal alias puts Scourge in CurrentFollowerFaction")
        lists.append(ui.offered(castle, QUEST, subject, patched))
    data.expect_equal([i["formKey"] for _, i in lists[1]], [i["formKey"] for _, i in lists[0]],
                      "Scourge's topics with the patch")
    topics = lists[0]
    data.expect_equal(topics[0][1]["formKey"], data.formkey(DISMISS_INFO), "Scourge's first topic")
    data.expect_equal(topics[0][0]["editorId"], "CastlePetDismissTopic", "topic of INFO 1A1B0A")
    data.expect_count(topics[0][1]["responses"], 1, "responses of 1A1B0A")
    reply = castle.line(topics[0][1]["responses"][0]["text"])
    data.expect_equal(reply, "Grumble, Grumble", "Scourge's answer")
    data.expect_equal(topics[0][1]["script"], "HO20_CF02", "fragment of 1A1B0A")
    return npc["name"], topics, reply


def _console_ref(castle):
    """`xx2B85C3`: the one placed reference of Scourge's base."""
    data.expect_equal(data.fid(castle.unique_ref(SCOURGE_NPC)[1]["formKey"]), SCOURGE_REF, "Scourge's reference")
    return "xx" + SCOURGE_REF


def _home(castle, src):
    """What the fixed dismissal does, as the scripts write it."""
    castle.alias(QUEST, ALIAS)
    src.psc("(GetOwningQuest() as HO20_CastleFollowerScript).DismissAnimalActor(akSpeaker)", "HO20_CF02")
    src.psc("akPet.SetPlayerTeammate(false)", "HO20_CastleFollowerScript")
    src.psc("home.SendHome()", "HO20_CastleFollowerScript")
    src.psc("MAGConjurePortal.Play(pet)", "HO20_PetHomeScript")
    src.psc("pet.MoveTo(PetHomeMarker)", "HO20_PetHomeScript")
    src.doc("teammate flag cleared")
    src.doc("sets the teammate flag and nothing ever")
    src.doc("the dog back in the throne room")
    src.doc("the dismissal message shows and nothing else")
    src.doc("The alias is empty whenever the familiar follows through another system")
    return "a portal, then a teleport to the throne room"
