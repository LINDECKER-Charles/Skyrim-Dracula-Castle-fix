"""Fix 10 and the README's Scourge repair: in the console, `help scourge` finds the base NPC 2B85C2 (the
"neighbouring" ID, which prid refuses); the dog in the world is the reference 2B85C3. Then the repair commands, each
explained beside the console."""
import data
import kit
from images import _interface as ui
from kit import FRAME, GREY, LIGHT, UI, WHITE

NAME = "illustration-console-scourge"
SIZE = (1920, 1080)
STAMP = True

SCOURGE_NPC, SCOURGE_REF = "2B85C2", "2B85C3"
CFF = "05C84E:Skyrim.esm"  # CurrentFollowerFaction
K = 2.2
LEFT = 70
FIND_WINDOW = (44, 428, 420, 482)  # the first two lines of the history
REPAIR_WINDOW = (44, 428, 420, 668)  # the whole history field and the command line


def render(assets):
    castle, src = assets.data, assets.src
    name, ref = _scourge(castle)
    base = "xx" + SCOURGE_NPC
    cff = castle.faction(CFF)
    data.expect_equal(cff["editorId"], "CurrentFollowerFaction", "faction 05C84E")
    faction_id = data.fid(CFF).lstrip("0")
    data.expect(CFF in [f["formKey"] for f in castle.alias("HO20_CastleWorkerDialogue", "Animal")["factions"]],
                "the castle's Animal alias puts its familiar in CurrentFollowerFaction")

    commands = {cmd: src.readme(f"`{cmd}`")[1:-1] for cmd in (
        "help scourge", f"prid {ref}", f"getinfaction {faction_id}", "getplayerteammate", "getdisabled", "enable",
        "setplayerteammate 0", "evp")}
    src.readme("He returns to the throne room on his own.")
    src.readme("(1: a framework treats him as a follower)")
    src.doc("which `prid` refuses")
    src.doc("sets the teammate flag and nothing ever")
    src.doc("`xx2B85C3` means `2B85C3` with the two-digit index of")

    c = kit.Canvas.on_dark(assets, SIZE)
    c.runs((960, 66), [("One ", GREY, LIGHT), (name, WHITE, UI), (", two IDs: the base NPC ", GREY, LIGHT),
                       (SCOURGE_NPC, WHITE, UI), (" and the dog placed in the world, ", GREY, LIGHT),
                       (SCOURGE_REF, WHITE, UI)], 36, anchor="m")

    # 1. Which ID?
    y = 150
    _section(c, y, "1", "Which ID?")
    find = kit.Window(c, FIND_WINDOW, K, (LEFT, y + 22))
    ui.console_background(find)
    rows = ui.console_history(find, [commands["help scourge"], f"NPC_: ({base}) '{name}'"])
    find.paste()
    _callout(c, find, rows, [
        [(SCOURGE_NPC, WHITE, UI), (" is the base NPC, the record the dog is made from:", GREY, LIGHT)],
        [("prid refuses it. The dog in the world is the reference ", GREY, LIGHT), (SCOURGE_REF, WHITE, UI), (".", GREY, LIGHT)],
        [("Select him with ", GREY, LIGHT), (f"prid {ref}", WHITE, UI)],
    ])

    # 2. Repair
    y = find.box[3] + 80
    _section(c, y, "2", f"Repair a stuck {name}")
    rep = kit.Window(c, REPAIR_WINDOW, K, (LEFT, y + 22))
    ui.console_background(rep)
    history = [commands[f"prid {ref}"],
               commands[f"getinfaction {faction_id}"], "GetInFaction >> 0.00",
               commands["getplayerteammate"], "GetPlayerTeammate >> 1.00",
               commands["getdisabled"], "GetDisabled >> 0.00",
               commands["setplayerteammate 0"]]
    rows = ui.console_history(rep, history)
    entry = ui.console_entry(rep, commands["evp"])
    rep.paste()
    groups = [
        (rows[0:1], [[("Selects the dog himself. ", WHITE, LIGHT),
                      ("xx: the load-order index of DraculasCastle.esp", GREY, LIGHT)]]),
        (rows[1:3], [[(f"{faction_id} is {cff['editorId']}. ", WHITE, LIGHT),
                      ("0: nothing holds him as a follower.", WHITE, LIGHT)],
                     [("1: the castle or a framework (NFF) still does: dismiss him there.", GREY, LIGHT)]]),
        (rows[3:5], [[("1: his teammate flag is still set", WHITE, LIGHT)],
                     [("(the original dismissal never cleared it).", GREY, LIGHT)]]),
        (rows[5:7], [[("0: he is enabled. ", WHITE, LIGHT), ("1: disabled from the console: run ", GREY, LIGHT),
                      (commands["enable"], WHITE, UI)]]),
        (rows[7:8], [[("Clears the stale teammate flag.", WHITE, LIGHT)]]),
        ([entry], [[("His AI restarts: he returns to the throne room on his own.", WHITE, LIGHT)]]),
    ]
    for group_rows, text in groups:
        _callout(c, rep, group_rows, text)
    c.text((LEFT, rep.box[3] + 44), "Replies of a stuck " + name + ": still your teammate, held by no framework, "
           "not disabled.", 24, GREY, LIGHT)
    return c.finish()


def _scourge(castle):
    """Scourge's name and his only placed reference, as `xx<id>`."""
    npc = castle.npc(SCOURGE_NPC)
    data.expect_equal(npc["type"], "Npc", "record type of 2B85C2")
    data.expect_equal(data.fid(castle.unique_ref(SCOURGE_NPC)[1]["formKey"]), SCOURGE_REF, "Scourge's reference")
    return npc["name"], "xx" + SCOURGE_REF


def _section(c, y, number, title):
    c.text((LEFT, y), f"{number}  ·  {title}", 26, GREY, kit.BOLD, "ls", 0.1, upper=True)


def _callout(c, window, rows, lines, size=28, leading=36):
    """Explanation of console lines `rows` (ink boxes), beside the console: a bracket spanning the lines, then the
    text centred on them."""
    top, bottom = min(r[1] for r in rows) - 4, max(r[3] for r in rows) + 4
    bx = window.box[2] + 26
    c.line([(bx, top), (bx, bottom)], FRAME + (150,), 2)
    for r in rows:
        c.line([(r[2] + 12, (r[1] + r[3]) / 2), (bx - 6, (r[1] + r[3]) / 2)], FRAME + (60,), 1)
    mid = (top + bottom) / 2
    first = mid - (len(lines) - 1) * leading / 2 + c.cap_height(size, LIGHT) / 2
    x = bx + 22
    for i, parts in enumerate(lines):
        width = c.runs((x, first + i * leading), parts, size)
        data.expect(x + width < SIZE[0] - 50, f"callout {parts[0][0]!r} runs off the image")
