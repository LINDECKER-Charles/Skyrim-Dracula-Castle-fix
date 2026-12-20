"""Fixes 8 and 9, one row each: Leo Belmont's dismissal on an empty follower slot, the travel skull's "Back" button,
Ichigato's loot re-setting the quest, and the paired zombies attacking on every combat-state change."""
from PIL import Image, ImageDraw

import data
import swf
from images import _d2_esp as esp
from images import _d2_style as st
from kit import AFTER, BEFORE, BOLD, CONSOLE, DARK, DIM, GREY, LIGHT, UI, WHITE

NAME = "small-fixes"
SIZE = (1600, 900)
STAMP = True

COLS = ((345, 955), (975, 1585))
TOP, ROW_H = 132, 182


def facts(assets):
    d, src = assets.data, assets.src
    f = {}
    # Leo Belmont (fix 8).
    f["leo"] = src.doc("Leo Belmont")
    f["leo_line"] = d.line("Head back and wait for me at the castle.")
    f["leo_note"] = src.literal("Leo is managed by another follower framework: dismiss him there.",
                                "HO20_KatsController")
    src.psc("FollowerAlias.GetActorReference() == None", "HO20_KatsController")
    src.psc("FollowerDismissMessage.Show()", "HO20_KatsController")
    f["leo_alias"] = d.alias("HO20_KatsenbergFollowQuest", "Leo")["name"]

    # Travel skull (fix 9): the city menu's Back button, and the travel menu it shows.
    travel, cities = esp.message("HO20_SkullMenuBox"), esp.message("HO20_CitiesMenuBox")
    data.expect_equal(travel["buttons"], ["Cancel", "Castle", "Cities", "Towns"], "travel menu buttons")
    data.expect_equal(travel["text"], "Where would you like to travel to?", "travel menu text")
    data.expect_equal(cities["buttons"][0], "Back", "first button of the city menu")
    data.expect_count(cities["buttons"], 10, "city menu buttons")
    src.psc("aiButton = HO20_CitiesMenuBox.Show()\n\n\tif aiButton == 0\n\n\t\tHO20_SkullTravelMenu()", "HO20_SkullScript")
    src.doc("a dead end; it now reopens the travel menu")
    src.doc("travel skull's city menu")
    f["travel"], f["cities"] = travel, cities

    # Ichigato's loot (fix 9).
    quest = "HO20_KatsenbergFollowQuest"
    objectives = esp.objectives(quest)
    data.expect(15 in esp.stages(quest), f"{quest}: no stage 15")
    f["objective"] = data.expect_equal(objectives[15], "Talk to Leo", "objective 15")
    data.expect_equal(objectives[10], "Find Leo's Friend", "objective 10")
    f["ichigato"] = data.expect_equal(d.npc("2955B2")["name"], "Ichigato", "Ichigato")
    src.psc("akActionRef == Game.GetPlayer() && !HO20_KatsenbergFollowQuest.GetStageDone(15)", "HO20_IchiLootScript")
    src.doc("every activation of Ichigato re-set quest stage 15 and its objectives")

    # Paired zombies (fix 9).
    pair = data.expect_count(esp.refs_with_script("HO20_ZombiesAttackTogether"), 2, "references with the script")
    for ref, base in pair:
        data.expect_equal(base, "06B9ED", f"base of {ref}")
        data.expect_equal(d.ref(ref)[0]["editorId"], "aaaHO20CastleTower1", f"cell of {ref}")
    f["zombie"] = data.expect_equal(d.npc("06B9ED")["name"], "Zombie", "zombie name")
    f["old_test"] = src.doc("aeCombatState == 1 || 2")
    f["new_test"] = src.psc("aeCombatState == 1", "HO20_ZombiesAttackTogether")
    src.psc("OtherZombie.StartCombat(akTarget)", "HO20_ZombiesAttackTogether")
    src.doc("was always true, so the partner attacked the player on every")
    src.doc("combat state change, leaving combat included; it now joins only when entering combat, against the actual target")
    return f


def render(assets):
    f = facts(assets)
    c = st.dark(assets, SIZE)
    c.text((800, 58), "Four smaller script fixes", 46, WHITE, BOLD, "ms", 0.04)
    c.glow_rule(800, 76, 520, 22, 0.8)
    for (x0, x1), ok in zip(COLS, (False, True)):
        c.tag(((x0 + x1) / 2, 106), ok, 24)
    rows = [leo, skull, ichigato, zombies]
    for i, draw in enumerate(rows):
        y0 = TOP + i * ROW_H
        c.panel((20, y0 + 4, 1585, y0 + ROW_H - 4), alpha=120, radius=10, border=(200, 200, 196, 50))
        draw(c, f, y0 + 4, y0 + ROW_H - 4)
    return c.finish()


def row_label(c, y0, title, sub, fix):
    c.text((40, y0 + 44), title, 30, WHITE, BOLD, "ls")
    y = c.paragraph((40, y0 + 78), sub, 285, 22, GREY, LIGHT, 1.25, max_lines=2)
    c.text((40, max(y, y0 + 132) + 8), f"Fix {fix}", 22, DIM, BOLD, "ls", 0.14, upper=True)


def mark(c, xy, ok, text, size=24, colour=None):
    x, y = xy
    c.badge((x + 13, y - c.cap_height(size, BOLD) / 2), ok, 28)
    return c.text((x + 36, y), text, size, colour or (AFTER if ok else BEFORE), BOLD, "ls")


# ---------------------------------------------------------------- Leo
def leo(c, f, y0, y1):
    row_label(c, y0, f["leo"], "\u201c" + f["leo_line"] + "\u201d while another framework holds him", 8)
    (bx0, _), (ax0, ax1) = COLS
    for x0 in (bx0, ax0):
        empty_slot(c, (x0 + 10, y0 + 22, x0 + 206, y0 + 78), f["leo_alias"])
    mark(c, (bx0 + 226, y0 + 60), False, "Dismissal message anyway")
    c.text((bx0 + 10, y0 + 130), "Nothing is dismissed: Leo keeps following.", 24, GREY, LIGHT, "ls")
    mark(c, (ax0 + 226, y0 + 60), True, "Nothing done, you are told why")
    notification(c, (ax0 + 10, y0 + 130), f["leo_note"], ax1 - ax0 - 30)


def empty_slot(c, box, alias):
    """The quest's follower alias, empty: its name, then a dashed empty place."""
    x0, y0, x1, y1 = box
    cy = (y0 + y1) / 2
    c.box(box, GREY, fill=(255, 255, 255, 18), width=2, radius=10)
    w = c.text((x0 + 14, cy), alias, 24, WHITE, BOLD, "lm")
    inner = (x0 + 30 + w, y0 + 8, x1 - 8, y1 - 8)
    c.box(inner, DIM, width=2, radius=6, dashed=True)
    c.text(((inner[0] + inner[2]) / 2, cy), "empty", 23, GREY, LIGHT, "mm")


def notification(c, xy, text, width):
    """A HUD notification line: white menu text on a soft dark halo."""
    size = c.fit(text, width, 25, UI, minimum=22)
    c.text(xy, text, size, WHITE, UI, "ls", 0.0, (DARK + (230,), 6))


# ---------------------------------------------------------------- travel skull
def skull(c, f, y0, y1):
    row_label(c, y0, "Travel skull", "\u201cBack\u201d in the city menu", 9)
    for (x0, x1), ok in zip(COLS, (False, True)):
        cy = (y0 + y1) / 2
        back = button(c, (x0 + 46, cy), f["cities"]["buttons"][0], True)
        c.arrow([(back[2] + 4, cy), (x0 + 128, cy)], WHITE, 3, 14)
        box = message_box(c, (x0 + 134, y0 + 12), f["travel"], None if not ok else 2, dim=not ok)
        tx = box[2] + 14
        mark(c, (tx, cy - 4), ok, "Choices")
        c.text((tx + 36, cy + 28), "work" if ok else "ignored", 24, AFTER if ok else BEFORE, BOLD, "ls")


def button(c, centre, label, selected):
    """A message-box button of messagebox.swf: its label, and the selection arrows when selected."""
    movie = c.game.movie("messagebox")
    cx, cy = centre
    w = c.measure(label, 22, UI)
    if selected:
        # The indicator's two arrows, at their own size, on each side of the label.
        indicator = swf.find(movie, movie.exports["MessageBoxButton"], "SelectionIndicatorHolder.SelectionIndicator")
        im, (ox, oy) = swf.render_at(movie, indicator[0].char, c.ss, 0)
        half = round(ox)
        left, right = im.crop((0, 0, half, im.height)), im.crop((half, 0, im.width, im.height))
        c.glyph(left, (left.width, oy), (cx - w / 2 - 4, cy))
        c.glyph(right, (0, oy), (cx + w / 2 + 4, cy))
    c.text((cx, cy), label, 22, WHITE, UI, "mm")
    return (cx - w / 2 - 32, cy - 12, cx + w / 2 + 32, cy + 12)


def message_box(c, origin, msg, selected, dim=False):
    """The game's message box (messagebox.swf background and divider) at stage scale 1, top-left at origin."""
    movie = c.game.movie("messagebox")
    w, h = 340, 150
    x0, y0 = origin
    cx = x0 + w / 2
    shape_bg, shape_div = _piece(movie, "MessageMenu.Background_mc"), _piece(movie, "MessageMenu.Divider")
    im, (ox, oy) = swf.render_at(movie, shape_bg, c.ss, 0, swf.Matrix(w / 432.3, 0.0, 0.0, h / 154.8))
    c.glyph(im, (ox, oy), (cx, y0 + h / 2))
    im, (ox, oy) = swf.render_at(movie, shape_div, c.ss, 0, swf.Matrix((w - 34) / 395.5, 0.0, 0.0, 1.0))
    c.glyph(im, (ox, oy), (cx, y0 + h - 52))
    c.text((cx, y0 + 40), msg["text"], 22, WHITE, UI, "ms")
    n = len(msg["buttons"])
    for i, label in enumerate(msg["buttons"]):
        bx = x0 + 22 + (w - 44) * (i + 0.5) / n
        button(c, (bx, y0 + h - 26), label, i == selected)
    if dim:
        layer = Image.new("L", c.img.size)
        ImageDraw.Draw(layer).rectangle(c.s(x0 + 8, y0 + h - 46, x0 + w - 8, y0 + h - 8), fill=150)
        c.shade(layer)
    return (x0, y0, x0 + w, y0 + h)


def _piece(movie, path):
    placed, _matrix = swf.find(movie, swf.Movie.ROOT, path)
    return movie.get(placed.char).frames[0][0].char if movie.kind(placed.char) == "sprite" else placed.char


# ---------------------------------------------------------------- Ichigato
def ichigato(c, f, y0, y1):
    row_label(c, y0, f"{f['ichigato']}'s loot", f"Every activation of {f['ichigato']}", 9)
    key = c.game.icon("e.png")
    for (x0, x1), ok in zip(COLS, (False, True)):
        mark(c, (x0 + 10, y0 + 40), ok, "Player's first activation only" if ok else "Quest re-set on every activation",
             23)
        for i in range(3):
            x = x0 + 12 + i * 200
            k = 30 * c.ss / key.height
            im = key.resize((round(key.width * k), round(key.height * k)), Image.Resampling.LANCZOS)
            c.glyph(im, (0, im.height / 2), (x, y0 + 80))
            c.text((x + 40, y0 + 80), f"#{i + 1}", 23, WHITE, BOLD, "lm")
            if i == 0 or not ok:
                tone = AFTER if ok and i == 0 else (GREY if i == 0 else BEFORE)
                c.text((x, y0 + 124), "Stage 15, objective", 22, tone, LIGHT, "ls")
                c.text((x, y0 + 154), f"\u201c{f['objective']}\u201d" + ("" if i == 0 else " again"), 23, tone, BOLD,
                       "ls")
            else:
                c.text((x, y0 + 124), "nothing", 23, GREY, LIGHT, "ls")


# ---------------------------------------------------------------- zombies
def zombies(c, f, y0, y1):
    row_label(c, y0, f"Paired {f['zombie'].lower()}s", "Called on every change of combat state", 9)
    states = [("enters combat", True), ("searching", False), ("leaves combat", False)]
    for (x0, x1), ok in zip(COLS, (False, True)):
        code = f["new_test"] if ok else f["old_test"]
        w = c.text((x0 + 12, y0 + 40), code, 22, AFTER if ok else BEFORE, CONSOLE, "ls")
        mark(c, (x0 + 32 + w, y0 + 40), ok, "only on entering combat" if ok else "always true", 23)
        for i, (state, first) in enumerate(states):
            x = x0 + 12 + i * 200
            c.text((x, y0 + 88), state, 24, WHITE, BOLD, "ls")
            if ok and not first:
                c.text((x, y0 + 126), "partner stays", 23, GREY, LIGHT, "ls")
            elif ok:
                c.text((x, y0 + 126), "partner joins,", 23, AFTER, BOLD, "ls")
                c.text((x, y0 + 156), "same target", 23, AFTER, BOLD, "ls")
            else:
                c.text((x, y0 + 126), "partner attacks", 23, BEFORE, BOLD, "ls")
                c.text((x, y0 + 156), "you", 23, BEFORE, BOLD, "ls")

