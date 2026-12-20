"""Interface pieces of the illustrations of the dialogue menu, the console and the HUD (illustration-guard-dialogue,
illustration-familiar-dismiss, illustration-console-scourge).

- `Crop`: a window of the 1280x720 stage drawn at k output px per stage px and pasted on a canvas. Pieces and text
  fields are found in the movie by their instance path (`swf.find`) and drawn where PlaceObject puts them, with the
  field's own font, size, colour and letter spacing.
- `dialogue_topics`: the topic list of dialoguemenu.swf (CenteredScrollingList, as its ActionScript lays it out on PC).
- `console_history`, `console_entry`: the console's CommandHistory and CommandEntry fields (Consolas).
- `hud_message`: one notification of the HUD (MessagesBlock > MessageText > tf1).
- `offered`: the topics of a dialogue quest a subject is offered, from the conditions of dialogue.json.
"""
import math
import re
from dataclasses import dataclass, field as _dc_field

from PIL import Image

import data
import kit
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


# ---------------------------------------------------------------- text fields
@dataclass(frozen=True)
class Field:
    """A text field of a movie as the stage sees it: origin of its text box (stage px), scale, box width (local px),
    and the font, size, colour and letter spacing its initial HTML sets."""
    x: float
    y: float
    scale: float
    width: float
    height: float
    face: str
    size: float
    colour: tuple
    spacing: float
    align: str
    leading: float


def field(game, movie_name, path, cid=ROOT, offset=(0.0, 0.0)):
    """The text field at `path` under `cid` (root by default); `offset` (stage px) moves it, for fields of a symbol
    the movie instantiates at run time."""
    movie = game.movie(movie_name)
    placed, m = swf.find(movie, cid, path)
    et = movie.get(placed.char)
    if not isinstance(et, swf.EditText):
        raise TypeError(f"{movie_name}: {path} is no text field")
    html = et.text
    face = _attr(html, "face") or et.font
    size = float(_attr(html, "size") or et.font_height / swf.TWIPS)
    colour = _attr(html, "color")
    colour = tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5)) if colour else et.color[:3]
    spacing = float(_attr(html, "letterSpacing") or 0.0)
    x0, y0, x1, y1 = (v / swf.TWIPS for v in et.bounds)
    data.expect(abs(m.b) < 1e-6 and abs(m.c) < 1e-6 and abs(m.a - m.d) < 1e-3, f"{path}: rotated or skewed field")
    return Field(m.tx / swf.TWIPS + offset[0] + m.a * x0, m.ty / swf.TWIPS + offset[1] + m.a * y0, m.a, x1 - x0,
                 y1 - y0, game.font_for(face), size, colour, spacing, et.align, et.leading / swf.TWIPS)


def _attr(html, name):
    found = re.search(rf'{name}="([^"]*)"', html)
    return found.group(1) if found else None


# ---------------------------------------------------------------- crops of the stage
class Crop:
    """The stage window (x0, y0, x1, y1) drawn at `k` output px per stage px, its top-left corner at `dest` (output
    px) of `canvas`. Draw with piece / text, then `paste`."""

    def __init__(self, canvas, window, k, dest):
        self.c, self.window, self.k, self.dest = canvas, window, k, dest
        self.game, self.ss = canvas.game, canvas.ss
        x0, y0, x1, y1 = window
        self.size = ((x1 - x0) * k, (y1 - y0) * k)
        img = Image.new("RGBA", (round(self.size[0] * self.ss), round(self.size[1] * self.ss)))
        self.screen = kit.Screen(canvas.assets, img, k, (-x0 * k, -y0 * k), self.ss)

    @property
    def box(self):
        """The crop on the canvas (output px)."""
        return (self.dest[0], self.dest[1], self.dest[0] + self.size[0], self.dest[1] + self.size[1])

    def at(self, x, y):
        """Stage px -> canvas output px."""
        sx, sy = self.screen.at(x, y)
        return self.dest[0] + sx, self.dest[1] + sy

    def piece(self, movie_name, path, cid=ROOT, frame=0):
        """The character at `path`, drawn where the movie places it, with its colour transform."""
        movie = self.game.movie(movie_name)
        placed, m = swf.find(movie, cid, path)
        im, (ox, oy) = swf.render_at(movie, placed.char, self.k * self.ss, frame, m, placed.cxform)
        rx, ry = self.screen.origin
        _composite(self.screen.img, im, round(rx * self.ss - ox), round(ry * self.ss - oy))

    def text(self, f, s, line=0, colour=None, alpha=255, x_shift=0.0):
        """One line of text field `f` (line index for multiline fields), as the field draws it: 2 px gutter, first
        baseline at gutter + ascent, lines (ascent + descent + leading) apart. Returns the ink box (canvas px)."""
        font = self.game.fonts[f.face]
        size = f.size * f.scale
        line_h = ((font.ascent + font.descent) / font.em * f.size + f.leading) * f.scale
        baseline = f.y + (2 + font.ascent / font.em * f.size) * f.scale + line * line_h
        left, right = f.x + 2 * f.scale + x_shift, f.x + (f.width - 2) * f.scale
        anchor = {"left": "l", "center": "m", "right": "r"}[f.align]
        ax = {"l": left, "m": (left + right) / 2, "r": right}[anchor]
        rgb = (colour or f.colour)[:3]
        sx, sy = self.screen.at(ax, baseline)
        w = self.screen.text((sx, sy), s, size * self.k, rgb + (alpha,), f.face, anchor + "s", f.spacing / f.size)
        x0 = {"l": sx, "m": sx - w / 2, "r": sx - w}[anchor]
        cap = self.screen.cap_height(size * self.k, f.face)
        return (self.dest[0] + x0, self.dest[1] + sy - cap, self.dest[0] + x0 + w, self.dest[1] + sy)

    def line_height(self, f):
        """Distance between two lines of a multiline field (canvas px)."""
        font = self.game.fonts[f.face]
        return ((font.ascent + font.descent) / font.em * f.size + f.leading) * f.scale * self.k

    def paste(self, border=(200, 200, 196, 70)):
        """Composite the crop on the canvas, with a thin frame: a window cut out of the screen."""
        c = self.c
        img = self.screen.img
        c.img.alpha_composite(img, (round(self.dest[0] * c.ss), round(self.dest[1] * c.ss)))
        if border:
            c.box(self.box, border, width=1, radius=0)


def _composite(dst, im, x, y):
    """alpha_composite of `im` at (x, y) of `dst`, clipped on every side."""
    sx, sy = max(-x, 0), max(-y, 0)
    x, y = max(x, 0), max(y, 0)
    w, h = min(im.width - sx, dst.width - x), min(im.height - sy, dst.height - y)
    if w > 0 and h > 0:
        dst.alpha_composite(im.crop((sx, sy, sx + w, sy + h)), (x, y))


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


def dialogue_topics(crop, lines, selected, panel=True):
    """The topic list with `lines` from the centre entry down (scroll position 0: the first topic on the centre row,
    by the ornament), `selected` (index in `lines`) at full opacity, the others at 60 %. Returns the ink box of each
    line (canvas px) and the entry rows (stage y of each entry's text box)."""
    game = crop.game
    if panel:
        crop.piece("dialoguemenu", PANEL)
    first = centre_entry(game)
    boxes, rows = [], []
    for i, s in enumerate(lines):
        f = field(game, "dialoguemenu", ENTRY.format(first + i) + ".textField")
        boxes.append(crop.text(f, s, colour=NEW_TOPIC, alpha=SELECTED_ALPHA if i == selected else OTHER_ALPHA))
        rows.append(f)
    return boxes, rows


def entry_field(game, row):
    """Text field of the row-th entry below the centre one (0: the centre row)."""
    return field(game, "dialoguemenu", ENTRY.format(centre_entry(game) + row) + ".textField")


def subtitle(crop, s):
    """The speaker's line in the dialogue menu's SubtitleText."""
    return crop.text(field(crop.game, "dialoguemenu", SUBTITLE), s)


# ---------------------------------------------------------------- console
def console_background(crop):
    crop.piece("console", CONSOLE + ".Background")


def console_history(crop, lines, first_line=0):
    """Lines of CommandHistory (grey Consolas 18, letter spacing 2), from line `first_line` of the field."""
    f = field(crop.game, "console", CONSOLE + ".CommandHistory")
    capacity = math.floor((f.height - 4) * f.scale * crop.k / crop.line_height(f) + 1e-6)
    data.expect(first_line + len(lines) <= capacity, f"console history: {first_line + len(lines)} lines, "
                                                     f"the field shows {capacity}")
    return [crop.text(f, s, first_line + i) for i, s in enumerate(lines)]


def console_entry(crop, s):
    """The command being typed in CommandEntry (white Consolas 20, letter spacing 1)."""
    return crop.text(field(crop.game, "console", CONSOLE + ".CommandEntry"), s)


def console_field(game, name):
    return field(game, "console", f"{CONSOLE}.{name}")


# ---------------------------------------------------------------- HUD
def hud_message(crop, s):
    """A notification as the HUD shows it: MessageText's tf1 (white, letter spacing 0.8) at the top of
    MessagesBlock, where the first message of the block appears."""
    game = crop.game
    hud = game.movie("hudmenu")
    _, block = swf.find(hud, ROOT, MESSAGES)
    f = field(game, "hudmenu", "TextFieldClip.tf1", hud.exports["MessageText"],
              (block.tx / swf.TWIPS, block.ty / swf.TWIPS))
    return crop.text(f, s)


# ---------------------------------------------------------------- dialogue conditions
@dataclass
class Subject:
    """The actor spoken to: its NPC record (factions.json) and its run-time state."""
    npc: dict
    factions: set = _dc_field(default_factory=set)  # FormKeys of the factions it is in
    values: dict = _dc_field(default_factory=dict)  # actor value -> number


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
    """Conditions of an INFO, as the engine combines them: an OR-flagged condition is OR-ed with the next one,
    the groups are AND-ed. True / False; None if it depends on something the subject state does not decide."""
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
    """[(topic, info)] of the player topics of `quest` offered to `subject`: for each topic (in FormID order) its
    first INFO whose INFO conditions pass, with the patch's conditions when `patched`. A topic the subject state
    cannot decide stops the build. Quest-level dialogue conditions are not extracted: the castle's other quest
    (Leo's) gates its topics on its stage, which a subject state cannot decide, so the images keep to one quest."""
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


# ---------------------------------------------------------------- README quotes
README = data.ROOT / "README.md"


def readme(text):
    """`text` as written in README.md (English), verbatim; else DataMismatch."""
    data.expect(text in README.read_text(encoding="utf-8"), f"{text!r} not found in README.md")
    return text


def only_reference(castle, npc_id):
    """The one placed reference of base `npc_id` (its 6-digit id); several, or none, stop the build."""
    key = data.formkey(npc_id)
    refs = [r for _, r in castle.refs() if r["base"] and r["base"]["formKey"] == key]
    data.expect_count(refs, 1, f"placed references of {npc_id}")
    return data.fid(refs[0]["formKey"])
