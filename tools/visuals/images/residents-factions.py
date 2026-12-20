"""Fix 6: who is friendly with whom in the castle hall. Before, the residents' faction is Friend with itself only and
Norman is the one resident outside PlayerFaction, so an aggressive follower attacks him and the hall joins in; the
residents' Bone Guard has no faction. With the fix, the residents are Allies of you and your followers, Norman joins
PlayerFaction and the Bone Guard joins the residents. Marked partly a hypothesis, as docs/FIXES.md states it."""
import re

import data
import kit
from images import _d1_common as common
from kit import AFTER, BEFORE, BOLD, DARK, DIM, GREY, LIGHT, UI, WHITE

NAME = "residents-factions"
SIZE = (1600, 900)
STAMP = False

WORKERS = "299D44"
NORMAN = "299D41"
BONE_GUARD = "065BBB"
SKYRIM = "Skyrim.esm"
RESIDENT = re.compile(r"HO20_CastleWorker\d\d$")

TOKEN_FILL = (206, 204, 196, 255)
TOP, BOTTOM = 112, 806


def facts(castle, src):
    """Everything the image shows, read from factions.json and checked."""
    workers = castle.faction(WORKERS)
    data.expect_equal(workers["editorId"], "HO20_CastleWorkerFaction", "faction 299D44")
    before = [(r["target"]["editorId"], r["reaction"]) for r in workers["relations"]]
    data.expect_equal(before, [("HO20_CastleWorkerFaction", "Friend")], "relations of HO20_CastleWorkerFaction")
    after = sorted((r["target"]["editorId"], r["target"]["formKey"], r["reaction"])
                   for r in workers["patchedRelations"])
    data.expect_equal(after, sorted([
        ("HO20_CastleWorkerFaction", data.formkey(WORKERS), "Ally"),
        ("PlayerFaction", data.formkey("000DB1", SKYRIM), "Ally"),
        ("PlayerFollowerFaction", data.formkey("084D1B", SKYRIM), "Ally"),
        ("CurrentFollowerFaction", data.formkey("05C84E", SKYRIM), "Ally"),
    ]), "patched relations of HO20_CastleWorkerFaction")

    residents = sorted((n for n in castle.npcs if RESIDENT.match(n["editorId"] or "")), key=lambda n: n["editorId"])
    data.expect_count(residents, 18, "residents (HO20_CastleWorker01..18)")
    for n in residents:
        data.expect("HO20_CastleWorkerFaction" in castle.faction_ids(n), f"{n['editorId']} in the residents' faction")
        data.expect("Factions" not in (n["templateFlags"] or ""), f"{n['editorId']} has its own factions")
    outside = [n for n in residents if "PlayerFaction" not in castle.faction_ids(n)]
    data.expect_equal([data.fid(n["formKey"]) for n in outside], [NORMAN], "residents outside PlayerFaction")
    norman = castle.npc(NORMAN)
    data.expect_equal(norman["name"], "Norman", "name of 299D41")
    data.expect_count([n for n in residents if "PlayerFaction" in castle.faction_ids(n, patched=True)], 18,
                      "residents in PlayerFaction with the fix")

    guard = castle.npc(BONE_GUARD)
    data.expect_equal((guard["editorId"], guard["name"]), ("HO20_BoneGuardSummon", "Bone Guard"), "NPC 065BBB")
    data.expect("Factions" not in (guard["templateFlags"] or ""), "the Bone Guard keeps its own (empty) factions")
    data.expect_equal(castle.faction_ids(guard), [], "factions of the Bone Guard")
    data.expect_equal(sorted(castle.faction_ids(guard, patched=True)), ["HO20_CastleWorkerFaction", "PlayerFaction"],
                      "factions of the Bone Guard with the fix")

    # The parts of the explanation docs/FIXES.md calls hypotheses.
    src.doc("| Followers fight the castle residents | ESP + script | Partly hypothesis |")
    src.doc("- Hypothesis: that these together are what the user saw.")
    src.doc("- `bone-guard-summon` (hypothesis)")
    return residents, norman


def render(assets):
    castle = assets.data
    residents, norman = facts(castle, assets.src)
    others = [n for n in residents if n is not norman]

    c = kit.Canvas(assets, kit.dark(SIZE, ss=2), ss=2)
    c.text((800, 56), "Your followers and the castle residents", 40, WHITE, BOLD, "ms", 0.04, upper=True)
    c.glow_rule(800, 76, 720, 22, 0.8)
    c.text((800, 104), "Fix 6 · who is friendly with whom in the castle hall", 24, GREY, LIGHT, "ms", 0.02)
    left, right = kit.split(c, top=TOP + 6, bottom=BOTTOM, label_size=26)
    half(c, left, others, fixed=False)
    half(c, right, others, fixed=True)
    footer(c)
    return c.finish()


def half(c, box, others, fixed):
    x0, top, x1, _ = box
    ok = AFTER if fixed else BEFORE
    you, follow = (x0 + 170, top + 44), (x0 + 500, top + 44)
    hall = (x0 + 48, top + 262, x1 - 48, top + 500)

    # You and your followers.
    common.token(c, you, 34, (236, 236, 232, 255), WHITE)
    c.text((you[0], you[1] + 66), "YOU", 22, WHITE, BOLD, "ms", 0.05)
    c.text((you[0], you[1] + 92), "PlayerFaction", 22, GREY, LIGHT, "ms")
    for dx in (-24, 24):
        common.token(c, (follow[0] + dx, follow[1]), 30, (150, 156, 162, 255), WHITE)
    c.text((follow[0], follow[1] + 66), "YOUR FOLLOWERS", 22, WHITE, BOLD, "ms", 0.05)
    c.text((follow[0], follow[1] + 92), "PlayerFollowerFaction", 22, GREY, LIGHT, "ms")
    c.text((follow[0], follow[1] + 118), "CurrentFollowerFaction", 22, GREY, LIGHT, "ms")

    # The hall: the residents' faction.
    c.box(hall, ok if fixed else (200, 200, 196), fill=(24, 22, 26, 230), width=3 if fixed else 2, radius=14)
    c.text((hall[0] + 24, hall[1] + 42), "18 residents", 28, WHITE, BOLD, "ls", 0.03, upper=True)
    head = c.measure("18 RESIDENTS", 28, BOLD, 0.03)
    c.text((hall[0] + 24 + head + 16, hall[1] + 42), "HO20_CastleWorkerFaction", 22, GREY, LIGHT, "ls")
    if fixed:
        c.runs((hall[0] + 24, hall[1] + 78), [("✓ ", AFTER, BOLD), ("Ally", AFTER, BOLD),
                                              (" with each other, you and your followers", WHITE)], 24, LIGHT)
    else:
        c.runs((hall[0] + 24, hall[1] + 78), [("✗ ", BEFORE, BOLD), ("Friend", BEFORE, BOLD),
                                              (" with each other only: nothing about your followers", WHITE)],
               24, LIGHT)

    # Norman alone in the last column of the first row, the 17 others in PlayerFaction around him.
    cols, r, step = 9, 22, 56
    nx = x0 + 592
    gx = nx - (cols - 1) * step
    rows_y = (hall[1] + 118, hall[1] + 170)
    slots = [(gx + col * step, rows_y[row]) for row in range(2) for col in range(cols) if (row, col) != (0, cols - 1)]
    data.expect_equal(len(others), len(slots), "token slots for the 17 other residents")
    for n, xy in zip(others, slots):
        common.token(c, xy, r, TOKEN_FILL, (120, 120, 116), n["name"][0])
    ny = rows_y[0]
    common.token(c, (nx, ny), r + 3, TOKEN_FILL if fixed else (60, 30, 12, 255), ok, "N",
                 DARK if fixed else BEFORE, width=5)
    c.text((nx + r + 12, ny), "NORMAN", 22, ok, BOLD, "lm", 0.04)

    note_y = hall[3] - 16
    if fixed:
        c.runs((hall[0] + 24, note_y), [("✓ ", AFTER, BOLD), ("18 of 18", AFTER, BOLD),
                                        (" in PlayerFaction: Norman joins", WHITE)], 24, LIGHT)
    else:
        c.runs((hall[0] + 24, note_y), [("17", WHITE, BOLD), (" in PlayerFaction · ", WHITE),
                                        ("✗ Norman is not", BEFORE, BOLD)], 24, LIGHT)

    # Links.
    if fixed:
        ally(c, you[0], you[1] + 110, hall[1])
        ally(c, follow[0], follow[1] + 136, hall[1])
    else:
        fx = follow[0]
        c.line([(fx, follow[1] + 132), (fx, hall[1] - 4)], DIM, 3, dashed=True)
        c.text((fx - 14, (follow[1] + 132 + hall[1]) / 2 + 8), "no relation", 22, GREY, LIGHT, "rs")
        c.arrow([(follow[0] + 56, follow[1]), (nx, follow[1]), (nx, ny - r - 6)], BEFORE, 5, 20)
        c.text((nx + 14, follow[1] + 130), "attacks", 22, BEFORE, BOLD, "ls")
        c.text((nx + 14, follow[1] + 156), "on sight", 22, BEFORE, BOLD, "ls")

    # The residents' summon.
    by = hall[3] + 58
    bx = x0 + 92
    common.token(c, (bx, by), 30, (190, 196, 200, 255) if fixed else (40, 40, 44, 255), ok, "B",
                 DARK if fixed else GREY, width=4)
    c.text((bx + 50, by - 8), "BONE GUARD", 24, WHITE, BOLD, "ls", 0.05)
    c.text((bx + 50 + c.measure("BONE GUARD", 24, BOLD, 0.05) + 12, by - 8), "the residents' summon", 22, GREY, LIGHT)
    if fixed:
        c.runs((bx + 50, by + 24), [("✓ joins the residents and PlayerFaction ", AFTER, BOLD),
                                    ("(hypothesis)", GREY, LIGHT)], 22, UI)
        c.arrow([(bx, by - 34), (bx, hall[3] + 4)], AFTER, 4, 16)
    else:
        c.runs((bx + 50, by + 24), [("✗ no faction at all", BEFORE, BOLD)], 22, UI)
        c.runs((x1 - 40, by - 8), [("✗ one stray hit", BEFORE, BOLD)], 24, UI, anchor="r")
        c.runs((x1 - 40, by + 22), [("→ the whole hall fights", BEFORE, BOLD)], 24, UI, anchor="r")


def ally(c, x, y0, y1):
    """Two-way green Ally link."""
    c.arrow([(x, (y0 + y1) / 2), (x, y0)], AFTER, 5, 18)
    c.arrow([(x, (y0 + y1) / 2), (x, y1 - 2)], AFTER, 5, 18)
    w = c.measure("ALLY", 22, BOLD, 0.08) + 24
    my = (y0 + y1) / 2
    c.box((x - w / 2, my - 16, x + w / 2, my + 16), AFTER, fill=DARK + (255,), width=2, radius=16)
    c.text((x, my), "ALLY", 22, AFTER, BOLD, "mm", 0.08)


def footer(c):
    y = BOTTOM + 48
    box = common.status_chip(c, (60, y), "PARTLY HYPOTHESIS", 22, anchor="l")
    c.paragraph((box[2] + 22, y - 6), "Each cause is confirmed in the plugin data. Not reproduced: that together "
                "they cause the brawl seen in game.", 1540 - box[2] - 22, 24, WHITE, LIGHT, 1.25, max_lines=2)
