"""Fixes 1 and 3: the castle's quest has one `Animal` slot for its four familiars. Recruiting a second familiar used to
leave the first one following with no way to dismiss it; a familiar following through another framework left the slot
empty, so "Wait for me at the castle." answered and did nothing. With the fix the first familiar is sent home, and a
familiar held by another framework gets a notification saying where to dismiss it."""
import data
import kit
import terrain
from kit import AFTER_INK, BEFORE_INK, BOLD, INK, INK_DIM, LIGHT, PAPER

NAME = "familiar-alias"
SIZE = (1600, 900)
STAMP = False

QUEST = "HO20_CastleWorkerDialogue"
SCRIPT = "HO20_CastleFollowerScript"
POTENTIAL_ANIMAL = "09A7B2:Skyrim.esm"
# Familiars in the order the image shows them (base NPCs, as docs/FIXES.md lists them).
FAMILIARS = ["2B85C2", "005D7C", "299D45", "21B76D"]

COL_BEFORE, COL_AFTER = (350, 945), (975, 1545)
ROWS = ((282, 580), (594, 890))


def facts(assets):
    d, src = assets.data, assets.src
    alias = data.expect_count(d.quest(QUEST)["aliases"], 1, f"aliases of {QUEST}")[0]
    data.expect_equal(alias["name"], "Animal", f"alias of {QUEST}")
    # Every NPC of the plugin in PlayerPotentialAnimalFaction is one of the four familiars, and the patch removes it.
    potential = [n for n in d.npcs if any(f["faction"]["formKey"] == POTENTIAL_ANIMAL for f in n["factions"])]
    data.expect_equal(sorted(data.fid(n["formKey"]) for n in potential), sorted(FAMILIARS), "familiars")
    familiars = [d.npc(f) for f in FAMILIARS]
    for n in familiars:
        data.expect("PlayerPotentialAnimalFaction" in d.faction_ids(n)
                    and "PlayerPotentialAnimalFaction" not in d.faction_ids(n, patched=True),
                    f"{n['editorId']}: PlayerPotentialAnimalFaction before, not with the patch")
    data.expect_equal([n["name"] for n in familiars], ["Scourge", "Pazuzu", "Castle Guard", "Castle Guard"], "names")
    src.doc("PlayerPotentialAnimalFaction` [09A7B2]")

    # Scourge's dismiss line and reply, played by the fragment HO20_CF02.
    dismiss = [i for _t, i in d.infos("CastlePetDismissTopic")
               if any(c["function"] == "GetIsID" and c["parameters"]["object"]["formKey"] == data.formkey("2B85C2")
                      for c in i["conditions"])]
    info = data.expect_count(dismiss, 1, "Scourge's dismiss INFO")[0]
    prompt = d.line(info["prompt"])
    data.expect_equal(prompt, "Wait for me at the castle.", "dismiss prompt")
    reply = d.line(info["responses"][0]["text"])
    data.expect_equal(reply, "Grumble, Grumble", "Scourge's reply")
    data.expect_equal(info["script"], "HO20_CF02", "dismiss fragment")

    return {
        "alias": alias["name"],
        "familiars": [(n["name"], data.fid(n["formKey"])) for n in familiars],
        "prompt": prompt, "reply": reply,
        "none": src.doc("None.IsDead() == False"),
        "nff_line": src.doc("Hey pup, want to come along?"),
        "notification": src.literal(
            "This companion is managed by another follower framework: dismiss it there.", SCRIPT),
        "send_home_first": src.psc("DismissAnimalActor(previous)", SCRIPT),
    }


def render(assets):
    f = facts(assets)
    c = kit.Canvas.on_parchment(assets, SIZE)
    c.note_title(62, "One follower slot for four familiars", 54)
    header(c, f)

    c.tag((sum(COL_BEFORE) / 2, 250), False, 26)
    c.tag((sum(COL_AFTER) / 2, 250), True, 26)
    for y0, y1 in ROWS:
        c.line([(60, y0 - 6), (1545, y0 - 6)], INK_DIM + (150,), 2)
    c.line([(960, ROWS[0][0] + 6), (960, ROWS[1][1] - 6)], INK_DIM + (150,), 2)

    second_familiar(c, f, *ROWS[0])
    other_framework(c, f, *ROWS[1])
    return c.finish()


def header(c, f):
    """Four familiars funnelled into the castle quest's one slot."""
    top, h, w, gap, x = 94, 76, 214, 22, 60
    ys = top + h / 2
    centres = [x + w / 2 + i * (w + gap) for i in range(4)]
    for cx, (name, fid) in zip(centres, f["familiars"]):
        plate(c, (cx, ys), name, fid, w=w, h=h)
    bus = top + h + 26
    for cx in centres:
        c.line([(cx, top + h), (cx, bus)], INK, 3)
    slot_box = (1060, top - 4, 1545, top + h + 4)
    c.line([(centres[0], bus), (sum(slot_box[0::2]) / 2, bus)], INK, 3)
    c.arrow([(sum(slot_box[0::2]) / 2, bus), (sum(slot_box[0::2]) / 2, slot_box[3] + 2)], INK, 3, 16)
    slot(c, slot_box, f["alias"], "1 familiar at a time")


def row_title(c, y0, number, head, sub):
    c.text((60, y0 + 46), head[0], 30, INK, BOLD, "ls")
    c.text((60, y0 + 82), head[1], 30, INK, BOLD, "ls")
    y = c.paragraph((60, y0 + 124), sub, 275, 24, INK, LIGHT, 1.25)
    c.text((60, y + 18), f"Fix {number}", 22, INK, BOLD, "ls", 0.14, upper=True)


def second_familiar(c, f, y0, y1):
    row_title(c, y0, 3, ("Recruit a second", "familiar"), "Pazuzu joins while Scourge follows.")
    scourge, pazuzu = f["familiars"][0], f["familiars"][1]
    for (x0, x1), ok in ((COL_BEFORE, False), (COL_AFTER, True)):
        slot(c, (x0 + 20, y0 + 22, x0 + 320, y0 + 88), f["alias"], pazuzu[0])
        sy = y0 + 168
        plate(c, (x0 + 130, sy), *scourge, tone=kit.tone(ok, ink=True))
        if ok:
            c.arrow([(x0 + 236, sy), (x0 + 412, sy)], AFTER_INK, 4, 18)
            c.text((x0 + 340, sy - 14), "sent home", 22, AFTER_INK, BOLD, "ms")
            castle(c, (x0 + 470, sy + 4), 70, AFTER_INK)
            verdict(c, (x0 + 20, y1 - 26), True, "Scourge is sent home first")
        else:
            c.arrow([(x0 + 236, sy), (x0 + 420, sy)], BEFORE_INK, 4, 18, dashed=True)
            c.text((x0 + 328, sy - 14), "still follows", 22, BEFORE_INK, BOLD, "ms")
            you(c, (x0 + 470, sy))
            verdict(c, (x0 + 20, y1 - 26), False, "Scourge keeps following, no castle line dismisses him")


def other_framework(c, f, y0, y1):
    row_title(c, y0, 1, ("Familiar recruited", "through NFF"),
              "Scourge follows through another framework: the castle slot stays empty.")
    scourge = f["familiars"][0]
    for (x0, x1), ok in ((COL_BEFORE, False), (COL_AFTER, True)):
        slot(c, (x0 + 20, y0 + 22, x0 + 296, y0 + 88), f["alias"], None)
        # What the player says, and the reply.
        bx = x0 + 316
        c.text((bx, y0 + 50), f"\u201c{f['prompt']}\u201d", 24, INK, BOLD, "ls")
        c.text((bx, y0 + 82), f"{scourge[0]}: \u201c{f['reply']}\u201d", 23, INK_DIM, LIGHT, "ls")
        if ok:
            box = (x0 + 20, y0 + 106, x1 - 10, y0 + 194)
            c.box(box, AFTER_INK, fill=PAPER + (80,), width=3, radius=10)
            c.text((box[0] + 16, y0 + 134), "Notification", 22, AFTER_INK, BOLD, "ls", 0.12, upper=True)
            size = c.fit(f["notification"], box[2] - box[0] - 32, 26, LIGHT, minimum=22)
            c.text((box[0] + 16, y0 + 172), f["notification"], size, INK, LIGHT, "ls")
            verdict(c, (x0 + 20, y1 - 52), True, "You are told where to dismiss it")
            verdict(c, (x0 + 20, y1 - 14), True, f"NFF no longer offers \u201c{f['nff_line']}\u201d", 22, LIGHT,
                       INK)
        else:
            sy = y0 + 150
            plate(c, (x0 + 130, sy), *scourge, tone=BEFORE_INK)
            c.arrow([(x0 + 236, sy), (x0 + 420, sy)], BEFORE_INK, 4, 18, dashed=True)
            c.text((x0 + 328, sy - 14), "follows via NFF", 22, BEFORE_INK, BOLD, "ms")
            you(c, (x0 + 470, sy))
            verdict(c, (x0 + 20, y1 - 52), False, "The reply plays, nothing happens")
            c.text((x0 + 49, y1 - 14), f"empty slot: {f['none']} is true", 22, INK, LIGHT, "ls")


# ---------------------------------------------------------------- pieces of the diagram
def verdict(c, xy, ok, text, size=25, font=BOLD, colour=None):
    return c.verdict(xy, ok, text, size, font, colour, ink=True)


def slot(c, box, alias, holder):
    """The quest alias drawn as a slot: its name on the left, what it holds (or empty, dashed) on the right."""
    x0, y0, x1, y1 = box
    cy = (y0 + y1) / 2
    c.box(box, INK, fill=PAPER + (70,), width=3, radius=12)
    lw = c.text((x0 + 18, cy), alias, 26, INK, BOLD, "lm")
    c.line([(x0 + 34 + lw, y0 + 10), (x0 + 34 + lw, y1 - 10)], INK_DIM + (200,), 2)
    inner = (x0 + 48 + lw, y0 + 10, x1 - 10, y1 - 10)
    if holder is None:
        c.box(inner, INK_DIM, width=2, radius=8, dashed=True)
        c.text(((inner[0] + inner[2]) / 2, cy), "empty", 26, INK_DIM, LIGHT, "mm")
    else:
        c.box(inner, INK, fill=INK + (40,), width=2, radius=8)
        c.text(((inner[0] + inner[2]) / 2, cy), holder, 28, INK, BOLD, "mm")


def plate(c, centre, name, fid=None, tone=INK, w=200, h=76):
    """A familiar's name plate: name, and its FormID under it."""
    cx, cy = centre
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    c.box(box, tone, fill=PAPER + (55,), width=3, radius=10)
    if fid:
        c.text((cx, cy - 4), name, 28, tone, BOLD, "ms")
        c.text((cx, cy + 22), fid, 22, INK_DIM, LIGHT, "ms", 0.06)
    else:
        c.text((cx, cy), name, 28, tone, BOLD, "mm")
    return box


def you(c, centre):
    """The player: a ring with YOU."""
    c.token(centre, 34, PAPER + (90,), INK, "YOU", INK, 3, 22, 0.08)


def castle(c, centre, height, caption_colour):
    """The castle's own map marker (Castle Karstaag glyph of map.swf), with its name."""
    m = terrain.castle_marker(c.game)
    c.icon(m["type"], centre, height)
    c.text((centre[0], centre[1] + height * 0.62 + 4), m["name"], 22, caption_colour, BOLD, "mt", 0.06)
