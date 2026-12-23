"""The game's dialogue menu, drawn in a `kit.Window` of the stage.

- `dialogue_topics`: the topic list of dialoguemenu.swf (CenteredScrollingList, as its ActionScript lays it out on PC).
- `offered`: the topics of a dialogue quest a subject is offered, from the conditions of dialogue.json and the quest's
  dialogue conditions (quests.json).
"""
from dataclasses import dataclass, field

import data
import swf

ROOT = swf.Movie.ROOT

# dialoguemenu.swf
LIST = "DialogueMenu_mc.TopicListHolder"
ENTRY = LIST + ".List_mc.Entry{}"
PANEL = LIST + ".ListPanel"
# CenteredScrollingList.SetEntry (DoAction bytecode of dialoguemenu.swf): on PC (iPlatform 0) an entry's _alpha is
# 100 when it is the selected entry, else 60. SetEntryText: textColor 0xFFFFFF for a new topic, 0x606060 once said.
SELECTED_ALPHA, OTHER_ALPHA = 255, round(255 * 0.60)
NEW_TOPIC = (255, 255, 255)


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
