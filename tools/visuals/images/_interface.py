"""Interface pieces of the illustrations of the dialogue menu, the console and the HUD (illustration-guard-dialogue,
illustration-familiar-dismiss, illustration-console-scourge), drawn in a `kit.Window` of the stage.

- `dialogue_topics`: the topic list of dialoguemenu.swf (CenteredScrollingList, as its ActionScript lays it out on PC).
- `console_history`, `console_entry`: the console's CommandHistory and CommandEntry fields (Consolas).
- `hud_message`: one notification of the HUD (MessagesBlock > MessageText > tf1).
- `offered`: the topics of a dialogue quest a subject is offered, from the conditions of dialogue.json and the quest's
  dialogue conditions (quests.json).
"""
import math
from dataclasses import dataclass, field

import data
import swf

ROOT = swf.Movie.ROOT

# dialoguemenu.swf
LIST = "DialogueMenu_mc.TopicListHolder"
ENTRY = LIST + ".List_mc.Entry{}"
PANEL = LIST + ".ListPanel"
SUBTITLE = "DialogueMenu_mc.SubtitleText"
# CenteredScrollingList.SetEntry (DoAction bytecode of dialoguemenu.swf): on PC (iPlatform 0) an entry's _alpha is
# 100 when it is the selected entry, else 60. SetEntryText: textColor 0xFFFFFF for a new topic, 0x606060 once said.
SELECTED_ALPHA, OTHER_ALPHA = 255, round(255 * 0.60)
NEW_TOPIC = (255, 255, 255)

# console.swf
CONSOLE = "#1.#1"
# hudmenu.swf
MESSAGES = "HUDMovieBaseInstance.MessagesBlock"


# ---------------------------------------------------------------- dialogue menu
def centre_entry(game):
    """Index of the list's centre entry (iNumTopHalfEntries): the entry built from the same symbol as TextCopy_mc,
    the copy the menu animates when a topic is picked."""
    movie = game.movie("dialoguemenu")
    copy, _ = swf.find(movie, ROOT, LIST + ".TextCopy_mc")
    entries = [i for i in range(16) if _has(movie, ENTRY.format(i)) and
               swf.find(movie, ROOT, ENTRY.format(i))[0].char == copy.char]
    data.expect(len(entries) == 1, f"dialoguemenu.swf: centre entry {entries}")
    return entries[0]


def _has(movie, path):
    try:
        swf.find(movie, ROOT, path)
        return True
    except KeyError:
        return False


def dialogue_topics(window, lines, selected, panel=True):
    """The topic list with `lines` from the centre entry down (scroll position 0: the first topic on the centre row,
    by the ornament), `selected` (index in `lines`) at full opacity, the others at 60 %. Returns the ink box of each
    line (canvas px) and the entry rows' text fields."""
    game = window.game
    if panel:
        window.place("dialoguemenu", PANEL)
    first = centre_entry(game)
    boxes, rows = [], []
    for i, s in enumerate(lines):
        f = game.text_field("dialoguemenu", ENTRY.format(first + i) + ".textField")
        boxes.append(window.field(f, s, colour=NEW_TOPIC, alpha=SELECTED_ALPHA if i == selected else OTHER_ALPHA))
        rows.append(f)
    return boxes, rows


def entry_field(game, row):
    """Text field of the row-th entry below the centre one (0: the centre row)."""
    return game.text_field("dialoguemenu", ENTRY.format(centre_entry(game) + row) + ".textField")


def subtitle(window, s):
    """The speaker's line in the dialogue menu's SubtitleText."""
    return window.field(window.game.text_field("dialoguemenu", SUBTITLE), s)


# ---------------------------------------------------------------- console
def console_background(window):
    window.place("console", CONSOLE + ".Background")


def console_history(window, lines, first_line=0):
    """Lines of CommandHistory (grey Consolas 18, letter spacing 2), from line `first_line` of the field."""
    f = window.game.text_field("console", CONSOLE + ".CommandHistory")
    capacity = math.floor((f.height - 4) * f.scale * window.k / window.line_height(f) + 1e-6)
    data.expect(first_line + len(lines) <= capacity, f"console history: {first_line + len(lines)} lines, "
                                                     f"the field shows {capacity}")
    return [window.field(f, s, first_line + i) for i, s in enumerate(lines)]


def console_entry(window, s):
    """The command being typed in CommandEntry (white Consolas 20, letter spacing 1)."""
    return window.field(window.game.text_field("console", CONSOLE + ".CommandEntry"), s)


# ---------------------------------------------------------------- HUD
def hud_message(window, s):
    """A notification as the HUD shows it: MessageText's tf1 (white, letter spacing 0.8) at the top of
    MessagesBlock, where the first message of the block appears."""
    game = window.game
    hud = game.movie("hudmenu")
    _, block = swf.find(hud, ROOT, MESSAGES)
    f = game.text_field("hudmenu", "TextFieldClip.tf1", hud.exports["MessageText"],
                        (block.tx / swf.TWIPS, block.ty / swf.TWIPS))
    return window.field(f, s)


# ---------------------------------------------------------------- dialogue conditions
@dataclass
class Subject:
    """The actor spoken to: its NPC record (factions.json) and its run-time state."""
    npc: dict
    factions: set = field(default_factory=set)  # FormKeys of the factions it is in
    values: dict = field(default_factory=dict)  # actor value -> number


def _compare(a, op, b):
    return {"EqualTo": a == b, "NotEqualTo": a != b, "GreaterThan": a > b, "LessThan": a < b,
            "GreaterThanOrEqualTo": a >= b, "LessThanOrEqualTo": a <= b}[op]


def _condition(c, subject):
    """True / False, or None when the function is not one this subject state decides."""
    if c["runOn"] != "Subject":
        return None
    p, fn = c["parameters"], c["function"]
    if fn == "GetIsID":
        v = float(p["object"]["formKey"] == subject.npc["formKey"])
    elif fn == "GetIsRace":
        v = float(p["race"]["formKey"] == subject.npc["race"]["formKey"])
    elif fn == "GetInFaction":
        v = float(p["faction"]["formKey"] in subject.factions)
    elif fn == "GetActorValue" and p["actorValue"] in subject.values:
        v = float(subject.values[p["actorValue"]])
    else:
        return None
    if not isinstance(c["value"], (int, float)):
        return None
    return _compare(v, c["operator"], float(c["value"]))


def passes(conditions, subject):
    """Conditions of an INFO or a quest, as the engine combines them: an OR-flagged condition is OR-ed with the next
    one, the groups are AND-ed. True / False; None if it depends on something the subject state does not decide."""
    groups, current = [], []
    for c in conditions:
        current.append(_condition(c, subject))
        if c["flags"] != "OR":
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    results = []
    for g in groups:
        results.append(True if True in g else (None if None in g else False))
    if False in results:
        return False
    return None if None in results else True


def follower(castle, npc_id, quest, alias, patched, waiting=0):
    """An actor of base `npc_id` held by `alias` of `quest`: its own factions (rank >= 0, with the patch's when
    `patched`) plus the factions the alias adds, WaitingForPlayer = `waiting`."""
    npc = castle.npc(npc_id)
    own = npc["patched"]["factions"] if patched and npc.get("patched") else npc["factions"]
    factions = {f["faction"]["formKey"] for f in own if f["rank"] >= 0}
    factions |= {f["formKey"] for f in castle.alias(quest, alias)["factions"]}
    return Subject(npc, factions, {"WaitingForPlayer": waiting})


def offered(castle, quest, subject, patched):
    """[(topic, info)] of the player topics of `quest` offered to `subject`: none unless the quest's dialogue
    conditions pass; else for each topic (in FormID order) its first INFO whose conditions pass, with the patch's
    conditions when `patched`. A quest or topic the subject state cannot decide stops the build."""
    gate = passes(castle.quest(quest)["dialogueConditions"], subject)
    data.expect(gate is not None, f"dialogue conditions of {quest}: undecided for {subject.npc['editorId']}")
    if not gate:
        return []
    out = []
    for t in sorted(castle.topics, key=lambda t: t["formKey"]):
        if (t["quest"] or {}).get("editorId") != quest or t["category"] != "Topic" or t["subtype"] != "Custom":
            continue
        for info in t["infos"]:
            conds = info["patchedConditions"] if patched and info["patchedConditions"] else info["conditions"]
            ok = passes(conds, subject)
            data.expect(ok is not None, f"topic {t['editorId']} INFO {info['formKey']}: undecided for "
                                        f"{subject.npc['editorId']}")
            if ok:
                out.append((t, info))
                break
    return out
