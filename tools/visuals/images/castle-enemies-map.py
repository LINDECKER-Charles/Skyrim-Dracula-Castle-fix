"""Fix 5 on the castle's floor plans: when the Count dies, the actors linked to HO20_CountDeathMarker vanish; five
enemies in two towers and the Underground Cavern had no link and stayed in the player's home. The patch links them;
the cavern's spiders stay, as the author intends."""
import json

import numpy as np
from PIL import Image

import data
import kit
from images import _c_plan as plan
from kit import AFTER, BEFORE, BOLD, DARK, DIM, GREY, LIGHT, UI, WHITE

NAME = "castle-enemies-map"
SIZE = (1920, 1080)
STAMP = False
SS = 2

MARKER = "299D46:DraculasCastle.esp"
CASTLE = "HO20_CastleLocation"
CAVE, TOWER3, TOWER5 = "aaaHO20CastleSpiderCave", "aaaHO20CastleTower3", "aaaHO20CastleTower5"
ORPHANS = {"271D54": TOWER5, "271D5C": TOWER5, "06B9E6": TOWER3, "18858A": CAVE, "18858B": CAVE}

GROUND_LOW, GROUND_HIGH, EDGE = (40, 50, 64), (118, 134, 156), (196, 208, 222, 255)
TILE = (210, 220, 235, 34)
LINKED = (190, 196, 204)   # already linked to the Count's death: vanish in both versions
SPIDER = (226, 222, 196)   # the cavern's spiders: stay, by design


# ---------------------------------------------------------------- data
def _parent(ref, patched):
    ep = data.Castle.patched(ref, "enableParent") if patched else ref["enableParent"]
    return (ep["reference"]["formKey"], ep["opposite"]) if ep and ep["reference"] else None


def facts(assets):
    """What the image shows, asserted against cells.json, factions.json and docs/FIXES.md."""
    castle = assets.data
    raw = json.loads((castle.dir / "cells.json").read_text(encoding="utf-8"))["countDeathMarker"]
    data.expect_equal(raw["marker"]["formKey"], MARKER, "Count's death marker")
    data.expect_equal(raw["marker"]["editorId"], "HO20_CountDeathMarker", "Count's death marker EditorID")
    data.expect_equal(raw["actors"], 85, "actors of the plugin that vanish with the Count")
    total = raw["actors"]
    assets.src.doc("85 hostile references use it as\nenable parent (opposite state)")

    linked, orphans = {}, []
    for cell in sorted(castle.cells, key=lambda c: c["formKey"]):
        for r in sorted(cell["refs"], key=lambda r: r["formKey"]):
            if r["record"] != "ACHR":
                continue
            before, after = _parent(r, False), _parent(r, True)
            if before == (MARKER, True):
                data.expect_equal(after, before, f"{r['formKey']} parent with the patch")
                linked.setdefault(cell["editorId"], []).append(r)
            elif after == (MARKER, True):
                data.expect(before is None, f"{r['formKey']}: parent {before} before the patch")
                orphans.append((cell, r))
    data.expect_equal({data.fid(r["formKey"]): c["editorId"] for c, r in orphans}, ORPHANS, "the five orphans")
    in_castle = {c["editorId"]: linked.get(c["editorId"], []) for c in castle.cells
                 if c["location"] and c["location"]["editorId"] == CASTLE and linked.get(c["editorId"])}
    data.expect_count([r for refs in in_castle.values() for r in refs], 62, "linked actors in the castle's cells")
    data.expect_count(linked.get(TOWER3, []), 6, "linked actors of Tower 3")
    assets.src.doc("06B9E6 (mummy; its 6 neighbours have the parent)")

    names = {}
    for c, r in orphans:
        base = r["base"]["editorId"]
        if base == "HO20_HulkingDraugrGiant":
            data.expect_equal(r["base"]["name"], "Castle Guard", f"{r['formKey']} name")
            race = castle.npc(r["base"]["formKey"])["race"]
            data.expect_equal(race["name"], "Giant", f"{r['formKey']} race")
            names[data.fid(r["formKey"])] = "Castle Guard (giant)"
        elif base == "HO20_LvlCastleSkeleton":
            entries = castle.npc(castle.npc(r["base"]["formKey"])["template"]["formKey"])["entries"]
            data.expect(all("Skeleton" in (e["name"] or "") for e in entries), f"{r['formKey']}: not skeletons")
            names[data.fid(r["formKey"])] = "Skeleton"
        elif base == "HO20_LvlMummy":
            entries = castle.npc(castle.npc(r["base"]["formKey"])["template"]["formKey"])["entries"]
            races = {castle.npc(e["formKey"])["race"]["editorId"] for e in entries}
            data.expect_equal(races, {"HO20_MummyRace"}, f"{r['formKey']} leveled races")
            names[data.fid(r["formKey"])] = "Mummy"
        else:
            raise data.DataMismatch(f"{r['formKey']}: unexpected base {base}")
    assets.src.doc("271D54 (skeleton), 271D5C (mummy)")
    assets.src.doc('18858A, 18858B (hostile "Castle Guard" giants)')

    spiders = [r for _c, r in castle.refs(CAVE) if r["record"] == "ACHR" and data.fid(r["formKey"]) not in ORPHANS]
    data.expect_count(spiders, 17, "spiders of the Underground Cavern")
    for r in spiders:
        data.expect(_parent(r, False) is None and _parent(r, True) is None, f"spider {r['formKey']} has a parent")
        base = castle.npc(r["base"]["formKey"])
        kinds = [base["name"]] if base["name"] else \
            [e["name"] for e in castle.npc(base["template"]["formKey"])["entries"]]
        data.expect(all("Spider" in (k or "") for k in kinds), f"{r['formKey']}: not a spider ({kinds})")
    assets.src.doc("The spider\ncave's spiders are kept")
    return in_castle, orphans, names, spiders, total


# ---------------------------------------------------------------- drawing
HALO = (DARK + (235,), 5)


def render(assets):
    in_castle, orphans, names, spiders, total = facts(assets)
    castle = assets.data
    c = kit.Canvas(assets, kit.dark(SIZE, ss=SS), ss=SS)
    w, h = SIZE
    n, inside = len(orphans), sum(len(v) for v in in_castle.values())

    c.text((w / 2, 68), f"{n} enemies outlived the Count", 58, WHITE, BOLD, "ms", 0.06, (DARK + (220,), 8), upper=True)
    c.glow_rule(w / 2, 92, 760, 24)
    c.text((w / 2, 130), f"When the Count dies, the actors linked to his death marker [{data.fid(MARKER)}] vanish: "
           f"{inside} inside the castle, {total} across the mod.", 25, GREY, LIGHT, "ms", 0.01)
    c.runs((w / 2, 162), [(f"These {n} had no link and stayed in your home.  ", GREY, LIGHT),
                          ("The fix links them: they vanish too.", AFTER, UI)], 25, anchor="m")
    key(c, 208)

    top, bottom = 240, h - 18
    boxes = {CAVE: (24, top, 668, bottom), TOWER3: (684, top, 1124, bottom), TOWER5: (1140, top, 1476, bottom)}
    for cell, box in boxes.items():
        c.panel(box, alpha=150, radius=12)
        info = castle.cell(cell)
        cx = (box[0] + box[2]) / 2
        c.text((cx, box[1] + 42), info["name"], 30, WHITE, BOLD, "ms", 0.08, upper=True)
        c.text((cx, box[1] + 70), cell, 22, DIM, LIGHT, "ms", 0.02)

    cave_map(c, assets, boxes[CAVE], names, spiders)
    tower3_map(c, assets, boxes[TOWER3], names, in_castle[TOWER3])
    tower5_view(c, assets, boxes[TOWER5], names)
    elsewhere(c, castle, in_castle, (1492, top, 1896, bottom))
    return c.finish()


def _content(box, head=92, pad=18):
    return box[0] + pad, box[1] + head, box[2] - pad, box[3] - pad


def _check_on_ground(view, ground, refs, cell):
    for r in refs:
        x, y, _z = r["position"]
        data.expect(view.inside(ground, x, y), f"{cell}: actor {r['formKey']} off the drawn ground (rotation?)")


def north(c, x, y):
    """North arrow: the plans are drawn north up, as the game's local map."""
    c.arrow([(x, y), (x, y - 40)], GREY, 3, 14)
    c.text((x, y + 26), "N", 22, GREY, BOLD, "ms")


def cave_map(c, assets, box, names, spiders):
    items = plan.pieces(assets, CAVE)
    view = plan.Plan(plan.extent(items, 150), _content(box, head=96), SS)
    size = c.img.size
    ground = plan.smooth(plan.fill_holes(view.mask(size, [p.poly for p in items])), 1.5 * SS)
    field = view.heights(size, items)
    c.img.alpha_composite(plan.ground_layer(size, ground, field, (-1900, 1200), SS, GROUND_LOW, GROUND_HIGH, EDGE))
    c.img.alpha_composite(plan.outlines(size, view, items, TILE))
    actors = sorted((r for _c, r in assets.data.refs(CAVE) if r["record"] == "ACHR"), key=lambda r: r["formKey"])
    _check_on_ground(view, ground, actors, CAVE)
    for r in sorted(spiders, key=lambda r: r["formKey"]):
        spider(c, view(*r["position"][:2]))
    giants = [r for r in actors if data.fid(r["formKey"]) in ORPHANS]
    pts = [view(*r["position"][:2]) for r in giants]
    for p in pts:
        orphan(c, p)
    x, y = min(p[0] for p in pts) - 40, sum(p[1] for p in pts) / 2
    callout(c, (x, y), "r", f"{len(giants)} × " + names[data.fid(giants[0]["formKey"])],
            ", ".join(data.fid(r["formKey"]) for r in giants))
    x0, y0 = box[0] + 30, box[1] + 128
    spider(c, (x0 + 7, y0 - 9), 8)
    c.text((x0 + 22, y0), f"{len(spiders)} spiders stay", 26, SPIDER, BOLD, "ls", 0.03, HALO)
    c.text((x0, y0 + 28), "by design: the author's spider", 22, GREY, LIGHT, "ls", 0.0, HALO)
    c.text((x0, y0 + 54), "cave, to fight and harvest", 22, GREY, LIGHT, "ls", 0.0, HALO)
    north(c, box[2] - 40, box[3] - 56)


def tower3_map(c, assets, box, names, linked):
    floor_z = 656.0  # floor of the tower room: every actor of the cell stands at 652-656
    every = plan.pieces(assets, TOWER3)
    band = [p for p in every if p.zmin < floor_z + 300 and p.zmax > floor_z - 40]
    walls = [p for p in band if p.height > 200]
    floors = [p for p in band if p.height <= 200 and p.zmax <= floor_z and p.zmin < floor_z - 60]
    clutter = [p for p in band if p not in walls and p not in floors]
    view = plan.Plan(plan.extent(walls, 100), _content(box, head=96), SS)
    size = c.img.size
    hull = view.mask(size, [plan._hull([pt for p in walls for pt in p.poly])])
    floor_mask = Image.composite(view.mask(size, [p.poly for p in floors]), Image.new("L", size), hull)
    wall_mask = plan.fill_holes(view.mask(size, [p.poly for p in walls]))
    ground = plan.smooth(Image.fromarray(np.maximum(np.array(floor_mask), np.array(wall_mask))), 1.5 * SS)
    field = view.heights(size, walls + floors)
    c.img.alpha_composite(plan.ground_layer(size, ground, field, (300, 1100), SS, GROUND_LOW, GROUND_HIGH, EDGE))
    c.img.alpha_composite(plan.outlines(size, view, walls, TILE))
    c.img.alpha_composite(plan.outlines(size, view, clutter, TILE[:3] + (18,)))
    refs = sorted((r for _c, r in assets.data.refs(TOWER3) if r["record"] == "ACHR"), key=lambda r: r["formKey"])
    _check_on_ground(view, ground, refs, TOWER3)
    for r in linked:
        linked_marker(c, view(*r["position"][:2]))
    for r in refs:
        if data.fid(r["formKey"]) in ORPHANS:
            p = view(*r["position"][:2])
            orphan(c, p)
            callout(c, (p[0] - 34, p[1] - 30), "r", names[data.fid(r["formKey"])], data.fid(r["formKey"]))
    north(c, box[2] - 40, box[3] - 56)


def tower5_view(c, assets, box, names):
    items = plan.pieces(assets, TOWER5)
    y0, y1 = min(p.yz[0] for p in items), max(p.yz[1] for p in items)
    z0, z1 = min(p.zmin for p in items), max(p.zmax for p in items)
    bx0, by0, bx1, by1 = _content(box, head=150)
    view = plan.Section((y0 - 80, z0 - 40, y1 + 80, z1 + 40), (bx0, by0, bx1, by1 - 10), SS)
    c.text(((box[0] + box[2]) / 2, box[1] + 112), "a stairwell: side view", 24, GREY, LIGHT, "ms", 0.02)
    flights = [p for p in items if "Stairs" in p.edid]
    data.expect_count(flights, 2, f"stair flights of {TOWER5}")
    for p in sorted(flights, key=lambda p: p.zmin):
        a, b = view(p.yz[0], p.zmax), view(p.yz[1], p.zmin)
        stairs(c, (a[0], a[1], b[0], b[1]))
    doors = plan.pieces(assets, TOWER5, ("Door",))
    data.expect_count(doors, 2, f"doors of {TOWER5}")
    for p in sorted(doors, key=lambda p: p.zmin):
        a, b = view(p.yz[0], p.zmax), view(p.yz[1], p.zmin)
        c.box((a[0] - 3, a[1], b[0] + 3, b[1]), (196, 208, 222, 230), fill=(20, 24, 30, 240), width=2, radius=2)
    lower = min(flights, key=lambda p: p.zmin)
    left = view(lower.yz[0], 0)[0] - 30
    refs = sorted((r for _c, r in assets.data.refs(TOWER5) if r["record"] == "ACHR"), key=lambda r: r["formKey"])
    for r in refs:
        _x, y, z = r["position"]
        p = view(y, z)
        ly = p[1] + (44 if z >= min(f.zmin for f in flights if f is not lower) else 0)
        c.line([(left + 8, ly - 8), (p[0] - 20, p[1])], (236, 236, 232, 150), 2)
        orphan(c, p)
        callout(c, (left, ly), "r", names[data.fid(r["formKey"])], data.fid(r["formKey"]))


def stairs(c, box):
    """A flight of stairs in a side view: its bounds, with treads."""
    x0, y0, x1, y1 = box
    c.box(box, (196, 208, 222, 200), fill=(58, 70, 88, 220), width=2, radius=3)
    n = 9
    for i in range(1, n):
        y = y0 + (y1 - y0) * i / n
        c.line([(x0 + 6, y), (x1 - 6, y)], (196, 208, 222, 46), 1)


def elsewhere(c, castle, in_castle, box):
    c.panel(box, alpha=150, radius=12)
    x0, y0, x1, y1 = box
    c.text(((x0 + x1) / 2, y0 + 42), "Already linked", 30, WHITE, BOLD, "ms", 0.08, upper=True)
    c.text(((x0 + x1) / 2, y0 + 70), "vanish with the Count, fix or not", 22, DIM, LIGHT, "ms", 0.0)
    y = y0 + 132
    for cell in sorted(in_castle, key=lambda e: (-len(in_castle[e]), e)):
        linked_marker(c, (x0 + 34, y - 9))
        c.text((x0 + 58, y), castle.cell(cell)["name"], 26, WHITE, UI, "ls")
        c.text((x0 + 58, y + 26), cell, 22, DIM, LIGHT, "ls")
        c.text((x1 - 28, y + 6), str(len(in_castle[cell])), 32, WHITE, BOLD, "rs")
        y += 74
    total = sum(len(v) for v in in_castle.values())
    data.expect_equal(total, 62, "linked actors in the castle's cells")
    c.line([(x0 + 24, y - 30), (x1 - 24, y - 30)], (200, 200, 196, 110), 1)
    c.text((x0 + 58, y + 10), "In the castle", 28, WHITE, BOLD, "ls", 0.04, upper=True)
    c.text((x1 - 28, y + 12), str(total), 34, WHITE, BOLD, "rs")


def key(c, y):
    """The key, read before the maps: what each marker means."""
    size, gap, tag_size = 24, 60, 22
    base = y + c.cap_height(size, LIGHT) / 2

    def tag_width(ok):
        return c.measure(f"✓  {kit.AFTER_LABEL if ok else kit.BEFORE_LABEL}", tag_size, BOLD, 0.08) + tag_size * 1.1
    texts = ("stays after the Count dies", "vanishes with the others", "linked already: vanishes either way",
             "spider: stays")
    widths = [44 + tag_width(False) + 12 + c.measure(texts[0], size, LIGHT) + 36 + tag_width(True) + 12
              + c.measure(texts[1], size, LIGHT),
              30 + c.measure(texts[2], size, LIGHT), 26 + c.measure(texts[3], size, LIGHT)]
    x = (SIZE[0] - sum(widths) - gap * 2) / 2
    orphan(c, (x + 15, y))
    tx = c.tag((x + 44, y), False, tag_size, "l")[2] + 12
    tx += c.text((tx, base), texts[0], size, WHITE, LIGHT) + 36
    tx = c.tag((tx, y), True, tag_size, "l")[2] + 12
    c.text((tx, base), texts[1], size, WHITE, LIGHT)
    x += widths[0] + gap
    linked_marker(c, (x + 10, y))
    c.text((x + 30, base), texts[2], size, WHITE, LIGHT)
    x += widths[1] + gap
    spider(c, (x + 8, y))
    c.text((x + 26, base), texts[3], size, WHITE, LIGHT)


# ---------------------------------------------------------------- markers
def orphan(c, p, r=13):
    """An orphan: vermillion ✗ (BEFORE: it stays) inside a green ring (WITH THE FIX: it vanishes)."""
    after_ring(c, p, r + 7)
    c.badge(p, False, 2 * r)


def after_ring(c, p, r=20):
    x, y = p
    c._layer(lambda d: d.ellipse(c.s(x - r, y - r, x + r, y + r), outline=AFTER + (255,), width=round(4 * c.ss)))


def linked_marker(c, p, r=11):
    """Already linked to the Count's death: a dashed grey ghost."""
    x, y = p
    c._layer(lambda d: d.ellipse(c.s(x - r, y - r, x + r, y + r), fill=DARK + (150,)))
    n = 8
    for i in range(n):
        a0, a1 = 360 * i / n, 360 * (i + 0.55) / n
        c._layer(lambda d, a0=a0, a1=a1: d.arc(c.s(x - r, y - r, x + r, y + r), a0, a1, fill=LINKED + (240,),
                                               width=round(2.5 * c.ss)))


def spider(c, p, r=7):
    x, y = p
    c._layer(lambda d: d.ellipse(c.s(x - r, y - r, x + r, y + r), fill=SPIDER + (240,), outline=DARK + (255,),
                                 width=round(1 * c.ss)))


def callout(c, p, anchor, name, ids):
    c.text((p[0], p[1] - 2), name, 26, WHITE, BOLD, anchor + "s", 0.03, HALO)
    c.text((p[0], p[1] + 24), ids, 22, BEFORE, BOLD, anchor + "s", 0.05, HALO)
