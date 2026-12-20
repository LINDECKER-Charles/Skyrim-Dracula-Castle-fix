"""Fix 4: the dialogue menu of a friendly Castle Guard who follows you. Before, "Stay here for a bit." is never offered
(its INFO tests the hostile guard's race), so "Let's go" never shows either; with the fix the line is there."""
import data
import kit
from images import _interface as ui
from kit import AFTER, BEFORE, GREY, LIGHT, UI, WHITE

NAME = "illustration-guard-dialogue"
SIZE = (1920, 1080)
STAMP = True

QUEST, ALIAS = "HO20_CastleWorkerDialogue", "Animal"
GUARDS = ("299D45", "21B76D")  # both friendly guard bases
WAIT_INFO = "1A1B17"
HOSTILE_RACE, FRIENDLY_RACE = "24E567", "1B0E76"
WINDOW = (735, 352, 1100, 578)  # stage window around the topic list and its ornament
K = 2.15


def render(assets):
    castle, src = assets.data, assets.src
    name, lists = _topics(castle)
    wait_topic, wait_info = castle.info(WAIT_INFO)
    wait_line = castle.line(castle.player_line(wait_topic, wait_info))
    lets_go = castle.line(castle.topic("CastlePetFollowTopic")["text"])
    data.expect_equal(wait_line, "Stay here for a bit.", "INFO 1A1B17 line")

    c = kit.Canvas.on_dark(assets, SIZE)
    c.runs((960, 70), [("Talking to a ", GREY, LIGHT), (name, WHITE, UI), (" who follows you", GREY, LIGHT)], 36,
           anchor="m")
    halves = kit.split(c, top=110, bottom=960, label_size=30)

    for (x0, y0, x1, _y1), patched in zip(halves, (False, True)):
        lines = [castle.line(castle.player_line(t, i)) for t, i in lists[patched]]
        window = kit.Window(c, WINDOW, K, ((x0 + x1) / 2 - (WINDOW[2] - WINDOW[0]) * K / 2, y0 + 52))
        selected = lines.index(wait_line) if wait_line in lines else 0
        ui.dialogue_topics(window, lines, selected)
        window.paste()
        row = len(lines) if not patched else lines.index(wait_line)
        _mark(c, window, row, wait_line, patched)
        cx = (x0 + x1) / 2
        verdict = f"“{wait_line}” is offered" if patched else f"“{wait_line}” is never offered"
        c.runs((cx, window.box[3] + 66), [("✓  " if patched else "✗  ", AFTER if patched else BEFORE),
                                          (verdict, WHITE)], 32, UI, anchor="m")

    hostile, friendly = _races(castle, src)
    notes = (f"The line tests the {hostile} race ({HOSTILE_RACE}): a friendly guard never gets it, "
             f"and never “{lets_go}” either.",
             f"It now tests the {friendly} race ({FRIENDLY_RACE}): he waits, then “{lets_go}” "
             "brings him back.")
    for (x0, _y0, x1, _y1), note in zip(halves, notes):
        c.paragraph(((x0 + x1) / 2, window.box[3] + 140), note, x1 - x0 - 120, 26, GREY, LIGHT, 1.35, "m",
                    max_lines=2)
    return c.finish()


def _topics(castle):
    """Name of the guards and the castle topics a following guard is offered, before and with the patch: the same
    for both friendly guard bases."""
    names, lists = set(), {}
    for patched in (False, True):
        per_guard = []
        for g in GUARDS:
            npc = castle.npc(g)
            data.expect_equal(npc["race"]["formKey"], data.formkey(FRIENDLY_RACE), f"race of {g}")
            names.add(npc["name"])
            subject = ui.follower(castle, g, QUEST, ALIAS, patched)
            per_guard.append(ui.offered(castle, QUEST, subject, patched))
        data.expect(all([i["formKey"] for _, i in p] == [i["formKey"] for _, i in per_guard[0]] for p in per_guard),
                    "the two friendly guards are offered different topics")
        lists[patched] = per_guard[0]
    data.expect_count(names, 1, "names of the friendly guards")
    before = [t["editorId"] for t, _ in lists[False]]
    after = [t["editorId"] for t, _ in lists[True]]
    data.expect_equal(before, ["CastlePetDismissTopic"], "topics offered before the patch")
    data.expect_equal(after, ["CastlePetDismissTopic", "CastlePetWaitTopic"], "topics offered with the patch")
    data.expect_equal(lists[True][1][1]["formKey"], data.formkey(WAIT_INFO), "INFO of the wait line")
    for g in GUARDS:  # once he waits (WaitingForPlayer 1, what the wait line's fragment sets), "Let's go" is offered
        waiting = ui.offered(castle, QUEST, ui.follower(castle, g, QUEST, ALIAS, True, waiting=1), True)
        data.expect("CastlePetFollowTopic" in [t["editorId"] for t, _ in waiting], f"{g}: no \"Let's go\" once waiting")
    return names.pop(), lists


def _races(castle, src):
    """The race INFO 1A1B17 tests, before and with the patch, and whose race each one is (docs/FIXES.md)."""
    _, info = castle.info(WAIT_INFO)
    race = lambda conds: [c["parameters"]["race"]["formKey"] for c in conds if c["function"] == "GetIsRace"]  # noqa: E731
    data.expect_equal(race(info["conditions"]), [data.formkey(HOSTILE_RACE)], "race tested by 1A1B17")
    data.expect_equal(race(info["patchedConditions"]), [data.formkey(FRIENDLY_RACE)], "race tested by 1A1B17, patched")
    src.doc(f"`GetIsRace HO20_HulkingDraugrGiantRace` [{HOSTILE_RACE}]")
    src.doc("**hostile** guard")
    src.doc(f"friendly race [{FRIENDLY_RACE}]")
    return "hostile guard's", "friendly guards'"


def _mark(c, window, row, line, ok):
    """The wait line's row: outlined in green with ✓, or a dashed vermillion empty slot with ✗ where it is missing."""
    f = ui.entry_field(c.game, row)
    x0, y0 = window.at(f.x - 6, f.y + 1)
    x1, y1 = window.at(f.x + f.width * f.scale + 6, f.y + (f.height - 3) * f.scale)
    colour = AFTER if ok else BEFORE
    if ok:
        c.box((x0, y0, x1, y1), colour, width=3, radius=6)
    else:
        c.box((x0, y0, x1, y1), colour, fill=colour + (28,), width=3, radius=6, dashed=True)
        overlay = kit.Window(c, window.window, window.k, window.dest)
        overlay.field(f, line, colour=colour, alpha=150)
        overlay.paste(border=None)
    c.badge((x1 + 30, (y0 + y1) / 2), ok, 40)
