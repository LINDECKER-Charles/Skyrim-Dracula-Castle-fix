"""Existing saves: what the maintenance quest DCF_MaintenanceQuest repairs on every load (leaked castle music and the
organ's silence, familiars left as teammates or recruitable by other frameworks, the two guard copies of the test
cell), and the two repairs that still need the console (README.md), so that nobody expects them to happen alone."""
import data
import kit
from images import _d1_common as common
from kit import AFTER_INK, BEFORE_INK, BOLD, BOOK, CONSOLE, INK, INK_DIM, LIGHT, UI

NAME = "existing-saves"
SIZE = (1600, 900)
STAMP = False

SCRIPT = "DCF_MaintenancePlayerAlias"
COMPAT = "DCF_Compat"
FAMILIARS = ("2B85C2", "005D7C", "299D45", "21B76D")  # base NPCs: Scourge, Pazuzu, the two friendly castle guards
FAMILIAR_REFS = {"2B85C3": "2B85C2", "00AF9E": "005D7C"}
TEST_COPIES = ("48B729", "48B702")
ORGAN = "407C1C"

CARD_X0, CARD_X1 = 560, 1548
CARD_H = 150
FILL = (255, 248, 230, 70)


def facts(castle, src):
    quest = castle.quest("DCF_MaintenanceQuest")
    data.expect_equal((quest["plugin"], quest["flags"]), (data.PATCH, "StartGameEnabled"), "DCF_MaintenanceQuest")
    alias = castle.alias("DCF_MaintenanceQuest", "Player")
    data.expect_equal(alias["forcedReference"]["formKey"], data.formkey("000014", "Skyrim.esm"), "Player alias")
    data.expect_equal(alias["scripts"], [SCRIPT], "script of the Player alias")
    for event in ("OnInit", "OnPlayerLoadGame"):
        src.psc(f"Event {event}()\n\tMaintain()\nEndEvent", SCRIPT)
    src.psc("\tPurgeLeakedMusic()\n\tReleaseFamiliars()\n\tDisableTestCellDuplicates()", SCRIPT)

    # Music: the leaked push, the organ's silence only away from the organ, the castle cells keep their music.
    src.psc("{HO20_CastleEntrance: pushed globally by the original organ script.}", SCRIPT)
    src.psc("{_NONE: pushed globally by the original organ script.}", SCRIPT)
    src.psc("CastleMusic.Remove()", SCRIPT)
    src.psc("Game.GetPlayer().GetParentCell() != CastleOrgan.GetParentCell()", SCRIPT)
    src.psc("NoMusic.Remove()", SCRIPT)
    data.expect_equal(castle.cell("aaaHO20CastleEntranceNew")["music"]["editorId"], "HO20_CastleEntrance",
                      "music of the castle's main cell")
    _cell, organ = castle.ref(ORGAN)
    data.expect(organ["base"]["name"] == "Organ" and castle.patched(organ, "persistent") and not organ["persistent"],
                "the organ 407C1C is made persistent by the patch")

    # Familiars.
    src.psc("{Scourge, Pazuzu and the two friendly castle guards.}", SCRIPT)
    names = []
    for key in FAMILIARS:
        npc = castle.npc(key)
        data.expect("PlayerPotentialAnimalFaction" in castle.faction_ids(npc), f"{key} recruitable as an animal")
        data.expect("PlayerPotentialAnimalFaction" not in castle.faction_ids(npc, patched=True), f"{key} patched")
        names.append(npc["name"])
    data.expect_equal(names, ["Scourge", "Pazuzu", "Castle Guard", "Castle Guard"], "familiar names")
    for ref, base in FAMILIAR_REFS.items():
        data.expect_equal(castle.ref(ref)[1]["base"]["formKey"], data.formkey(base), f"base of {ref}")
    src.psc("familiar.RemoveFromFaction(PlayerPotentialAnimalFaction)", SCRIPT)
    src.psc("DCF_Compat.ExcludeFromForeignFrameworks(familiar)", SCRIPT)
    src.psc("familiar.GetFactionRank(CurrentFollowerFaction) < 0 && familiar.IsPlayerTeammate()", SCRIPT)
    src.psc("familiar.SetPlayerTeammate(false)", SCRIPT)
    src.psc("nwsFF_NoImport [5C4445:nwsFollowerFramework.esp]: hides NFF's \"[Add to Framework (Import)]\".", COMPAT)
    src.literal("nwsFollowerFramework.esp", COMPAT)

    # The test cell's guard copies.
    src.doc("The author's test cell `aaaHO20CastleModel`")
    for key in TEST_COPIES:
        cell, ref = castle.ref(key)
        data.expect_equal(cell["editorId"], "aaaHO20CastleModel", f"cell of {key}")
        data.expect_equal(ref["base"]["name"], "Castle Guard", f"base of {key}")
        data.expect(ref["persistent"] and not ref["initiallyDisabled"] and castle.patched(ref, "initiallyDisabled"),
                    f"{key}: persistent, enabled, disabled by the patch")
    src.psc("duplicate.Disable()", SCRIPT)

    # Still by hand (README.md, FIXES.md section 5).
    common.readme("`prid xx2B85C3`, then `getdisabled`. A result of 1 means he was disabled from the console:\n   run "
                  "`enable`.")
    common.readme("If an enemy is still in the castle after the Count's death: `prid xx<ref>`, then `disable`.")


def render(assets):
    facts(assets.data, assets.src)
    c = kit.Canvas(assets, kit.parchment(assets, SIZE, ss=2), ss=2)
    c.text((800, 74), "Existing saves: repaired on every load", 54, INK, BOOK, "ms")
    c.text((800, 114), common.readme("The patch can be added mid-game."), 26, INK_DIM, LIGHT, "ms")
    quest_block(c)
    tops = (156, 326, 496)
    music(c, tops[0])
    familiars(c, tops[1])
    test_copies(c, tops[2])
    for top in tops:
        c.arrow([(470, 434), (510, 434), (510, top + CARD_H / 2), (CARD_X0 - 4, top + CARD_H / 2)], INK, 3, 14)
    console_box(c)
    return c.finish()


def quest_block(c):
    x0, x1 = 52, 470
    common.key(c, "f9.png", (x0 + 40, 244), 60)
    c.text((x0 + 86, 236), "Load a save", 30, INK, BOLD, "ls")
    c.text((x0 + 86, 266), "(any save, every time)", 24, INK_DIM, LIGHT, "ls")
    c.arrow([((x0 + x1) / 2, 296), ((x0 + x1) / 2, 350)], INK, 3, 14)
    box = (x0, 358, x1, 510)
    c.box(box, INK, fill=FILL, width=3, radius=10)
    c.text(((x0 + x1) / 2, 404), "DCF_MaintenanceQuest", 30, INK, BOLD, "ms")
    c.text(((x0 + x1) / 2, 440), "new quest of the patch, starts with the game", 22, INK_DIM, LIGHT, "ms")
    c.text(((x0 + x1) / 2, 472), "its player script runs on start", 24, INK, UI, "ms")
    c.text(((x0 + x1) / 2, 498), "and on every load", 24, INK, UI, "ms")


def card(c, top, title, before, after):
    """A repair: title, what the save holds (✗), what the load does (✓). Returns the icon area's centre."""
    c.box((CARD_X0, top, CARD_X1, top + CARD_H), INK_DIM, fill=FILL, width=2, radius=10)
    x = CARD_X0 + 196
    c.text((x, top + 40), title, 30, INK, BOLD, "ls")
    for y, parts in ((top + 82, [("✗ ", BEFORE_INK, BOLD)] + before), (top + 120, [("✓ ", AFTER_INK, BOLD)] + after)):
        width = c.runs((x, y), parts, 24, UI)
        data.expect(x + width <= CARD_X1 - 16, f"card line too long: {''.join(p[0] for p in parts)!r}")
    return CARD_X0 + 98, top + CARD_H / 2


def music(c, top):
    cx, cy = card(c, top, "Castle music", [
        ("HO20_CastleEntrance", BEFORE_INK, BOLD), (" plays in every dungeon; ", INK),
        ("_NONE", BEFORE_INK, BOLD), (" silences all music", INK)], [
        ("both removed", AFTER_INK, BOLD), (" (the silence only when you are away from the organ)", INK)])
    c.icon("Cave", (cx - 30, cy + 22), 54, tint=(120, 104, 84))
    c.icon("NordicRuins", (cx + 30, cy + 22), 54, tint=(120, 104, 84))
    c.text((cx, cy - 22), "♪", 54, BEFORE_INK, BOLD, "mm")


def familiars(c, top):
    cx, cy = card(c, top, "Scourge, Pazuzu and the two Castle Guards", [
        ("still flagged as your teammate", BEFORE_INK, BOLD), ("; other frameworks offer to recruit them", INK)], [
        ("flag cleared", AFTER_INK, BOLD), (" when not following you; ", INK),
        ("no foreign recruit", AFTER_INK, BOLD), ("; NFF Import hidden (if NFF is installed)", INK)])
    for (dx, dy), letter in zip(((-26, -24), (26, -24), (-26, 28), (26, 28)), "SPGG"):
        common.token(c, (cx + dx, cy + dy), 22, (226, 214, 190, 255), INK, letter, INK, width=2)


def test_copies(c, top):
    ids = []
    for i, key in enumerate(TEST_COPIES):
        ids += ([(", ", INK)] if i else []) + [(key, BEFORE_INK, BOLD)]
    cx, cy = card(c, top, "Two stray Castle Guard copies", [("enabled in the author's test cell: ", INK)] + ids,
                  [("disabled", AFTER_INK, BOLD), (" (the patch also disables them for new games)", INK)])
    for dx in (-26, 26):
        common.token(c, (cx + dx, cy), 24, None, INK_DIM, "G", INK_DIM, width=2)
    c.line([(cx - 60, cy + 34), (cx + 60, cy - 34)], AFTER_INK, 5)


def console_box(c):
    box = (52, 680, 1548, 862)
    c.box(box, BEFORE_INK, width=3, radius=10, dashed=True)
    common.key(c, "tilde.png", (box[0] + 56, box[1] + 52), 56)
    c.text((box[0] + 100, box[1] + 62), "Not automatic: two cases still need the console", 32, INK, BOLD, "ls")
    c.text((box[2] - 30, box[1] + 62), "xx = load-order index of DraculasCastle.esp", 22, INK_DIM, LIGHT, "rs")
    rows = (("Scourge was disabled from the console", "prid xx2B85C3", "getdisabled", "enable"),
            ("An enemy is still in the castle after the Count's death", "prid xx<ref>", "disable"))
    for i, (what, *cmds) in enumerate(rows):
        y = box[1] + 112 + i * 44
        c.text((box[0] + 100, y), what, 26, INK, UI, "ls")
        x = box[0] + 760
        for cmd in cmds:
            w = c.measure(cmd, 24, CONSOLE) + 24
            c.box((x, y - 26, x + w, y + 8), INK, fill=(40, 30, 22, 220), width=1, radius=5)
            c.text((x + 12, y), cmd, 24, (236, 228, 210), CONSOLE, "ls")
            x += w + 14
