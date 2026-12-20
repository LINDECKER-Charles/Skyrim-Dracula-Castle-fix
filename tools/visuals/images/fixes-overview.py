"""The ten fixes at a glance, the first image after the cover: one card per fix, grouped by theme, each with what was
broken (✗), what the patch does (✓) and its status as docs/FIXES.md states it."""
import data
import kit
from images import _d1_common as common
from kit import AFTER, BEFORE, BLOOD, BOLD, GREY, LIGHT, UI, WHITE

NAME = "fixes-overview"
SIZE = (1920, 1080)
STAMP = False

COLUMNS = (
    ("Familiars and followers", (1, 2, 3, 6, 8)),
    ("The castle, its music and scripts", (4, 5, 7, 9, 10)),
)
MARGIN, GAP = 48, 32
CARD_TOP, CARD_H, CARD_GAP = 176, 160, 12
TITLE, LINE = 34, 28


def cards(castle, src):
    """{fix: (title, before, after)}; quoted lines, counts and FormIDs are checked against the data."""
    dismiss = castle.line("Wait for me at the castle.")
    wait = castle.line("Stay here for a bit.")

    marker = castle._load("cells.json")["countDeathMarker"]  # no public accessor in data.Castle
    death = marker["marker"]["formKey"]
    data.expect_equal(death, data.formkey("299D46"), "the Count's death marker")

    def parent(enable):
        return enable["reference"]["formKey"] if enable else None

    orphans = sorted(data.fid(r["formKey"]) for _c, r in castle.refs()
                     if parent(castle.patched(r, "enableParent")) == death and parent(r["enableParent"]) != death)
    data.expect_count(orphans, 5, "enemies given the Count's death as enable parent")
    data.expect_equal(marker["actors"], 85, "actors that vanish with the Count before the patch")

    scourge_base, scourge_ref = castle.npc("2B85C2"), castle.ref("2B85C3")[1]
    data.expect_equal(scourge_base["name"], "Scourge", "NPC 2B85C2")
    data.expect_equal(scourge_ref["base"]["formKey"], scourge_base["formKey"], "base of 2B85C3")
    placed = [r for _c, r in castle.refs() if r["base"] and r["base"]["formKey"] == scourge_base["formKey"]]
    data.expect_count(placed, 1, "placed Scourges in the castle's cells")
    src.doc("There is exactly one Scourge in the game, reference **[2B85C3]**. Its base NPC is **[2B85C2]**")

    return {
        1: ("A familiar will not leave", f"\"{dismiss}\" does nothing", "the familiar you talk to goes home"),
        2: ("Constant portal noise", "portal sound and teleport on every AI restart",
            "teleports only when it must go home"),
        3: ("A second familiar replaces the first", "the first one keeps following, no way to dismiss it",
            "the first one is sent home"),
        8: ("Leo Belmont", "on an empty slot, the dismissal message shows anyway",
            "empty slot: you are told why; no NFF Import while he follows"),
        6: ("Followers fight the residents", "one stray hit and the whole hall fights",
            "residents, you and your followers are allies"),
        4: ("Castle guards", f"no \"{wait}\", never go back home", "they wait again and return to their post"),
        5: ("Enemies in your home", f"{len(orphans)} enemies survive the Count's death",
            f"they vanish with the {marker['actors']} others"),
        7: ("Castle music", "castle music in every dungeon, or no music at all", "each dungeon plays its own music"),
        9: ("Travel skull, Ichigato, zombies", "menu dead end, quest stage re-set, zombie re-attacks",
            "three scripts fixed"),
        10: ("\"Two Scourges\" in the console", "two IDs look like two dogs",
             f"not a bug: one dog, base {data.fid(scourge_base['formKey'])}, "
             f"placed {data.fid(scourge_ref['formKey'])}"),
    }


def render(assets):
    table = common.fix_table(assets.src)
    content = cards(assets.data, assets.src)
    data.expect_equal(sorted(n for _t, fixes in COLUMNS for n in fixes), sorted(table), "fixes on the cards")

    c = kit.Canvas(assets, kit.dark(SIZE, ss=2), ss=2)
    w = SIZE[0]
    c.text((w / 2, 70), "Ten fixes at a glance", 50, WHITE, BOLD, "ms", 0.05, upper=True)
    c.glow_rule(w / 2, 92, 760, 22, 0.8)
    assets.src.doc("for Dracula's Castle **v2b**")
    c.text((w / 2, 124), "Dracula's Castle Fix · for Dracula's Castle v2b by ayrasci", 24, GREY, LIGHT, "ms", 0.02)

    legend = c.tag((MARGIN, 58), False, 22, anchor="l")
    c.tag((legend[2] + 14, 58), True, 22, anchor="l")
    col_w = (w - 2 * MARGIN - GAP) / 2
    for i, (theme, fixes) in enumerate(COLUMNS):
        x0 = MARGIN + i * (col_w + GAP)
        c.text((x0 + 4, CARD_TOP - 14), theme, 24, GREY, BOLD, "ls", 0.12, upper=True)
        for j, n in enumerate(fixes):
            top = CARD_TOP + j * (CARD_H + CARD_GAP)
            card(c, (x0, top, x0 + col_w, top + CARD_H), n, content[n], common.chip_word(table[n][1]))
    c.text((w / 2, SIZE[1] - 20), "Status: what the plugin data and the scripts establish. Details and in-game test "
           "steps: docs/FIXES.md", 24, GREY, LIGHT, "ms")
    return c.finish()


def card(c, box, number, content, status):
    title, before, after = content
    x0, y0, x1, _y1 = box
    c.panel(box, alpha=175, radius=10, border=(200, 200, 196, 70))
    cx, cy = x0 + 54, y0 + CARD_H / 2
    common.token(c, (cx, cy), 34, BLOOD + (255,), (200, 70, 66), str(number), WHITE, width=2, letter_size=36)
    chip = common.status_chip(c, (x1 - 18, y0 + 36), status, 24, anchor="r")
    tx = x0 + 106
    size = c.fit(title, chip[0] - tx - 18, TITLE, BOLD, 0.03, minimum=28)
    c.text((tx, y0 + 50), title, size, WHITE, BOLD, "ls", 0.03)
    for y, ok, text in ((y0 + 100, False, before), (y0 + 142, True, after)):
        colour = AFTER if ok else BEFORE
        width = c.runs((tx, y), [("✓ " if ok else "✗ ", colour, BOLD), (text, WHITE if ok else (236, 214, 200))],
                       LINE, UI)
        data.expect(tx + width <= x1 - 18, f"fix {number}: {text!r} too long for its card")
