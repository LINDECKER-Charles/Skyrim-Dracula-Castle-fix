"""Data the images show, read from its sources, and the checks that stop the build when an image and its data disagree.

- `Castle`: the JSON of `GameAssets castle` (work/game-assets/castle/): cells and placed references, dialogue,
  factions and NPCs, quests of DraculasCastle.esp, each with its patched values
  (DraculasCastleFix.esp) where the patch overrides it.
- `Sources`: files of this repository: the shipped Papyrus scripts (src/Papyrus/), docs/FIXES.md (text and its table
  of fixes) and README.md.
- `expect`, `expect_equal`, `expect_count`: assertions for what an image shows. A failure raises DataMismatch and
  stops the build: an image never shows a string, FormID or count the data does not hold.

FormIDs: a FormKey is "2B85C3:DraculasCastle.esp"; images show the 6-digit id ("2B85C3"), as docs/FIXES.md
writes them. Lookups accept either form; the bare id means DraculasCastle.esp.
"""
import json
import re
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAPYRUS = ROOT / "src" / "Papyrus"
FIXES = ROOT / "docs" / "FIXES.md"
README = ROOT / "README.md"
PLUGIN = "DraculasCastle.esp"


class DataMismatch(Exception):
    """What an image shows does not match its source."""


def expect(condition, message):
    if not condition:
        raise DataMismatch(message)


def expect_equal(actual, expected, what):
    if actual != expected:
        raise DataMismatch(f"{what}: the data holds {actual!r}, the image shows {expected!r}")
    return actual


def expect_count(items, n, what):
    items = list(items)
    expect(len(items) == n, f"{what}: {len(items)} in the data, the image shows {n}")
    return items


def formkey(key, plugin=PLUGIN):
    """'2B85C3' or '2B85C3:DraculasCastle.esp' -> '2B85C3:DraculasCastle.esp'."""
    return key if ":" in key else f"{key.upper()}:{plugin}"


class Castle:
    """JSON of `GameAssets castle`. Records are plain dicts with the field names of tools/visuals/README.md."""

    def __init__(self, assets_root):
        self.dir = Path(assets_root) / "castle"

    def _load(self, name):
        path = self.dir / name
        if not path.exists():
            raise FileNotFoundError(f"{path} missing: run the extraction (python -I tools/visuals/build.py)")
        return json.loads(path.read_text(encoding="utf-8"))

    @cached_property
    def _cells(self):
        return self._load("cells.json")

    @property
    def cells(self):
        return self._cells["cells"]

    @cached_property
    def topics(self):
        return self._load("dialogue.json")["topics"]

    @cached_property
    def _factions(self):
        return self._load("factions.json")

    @property
    def factions(self):
        return self._factions["factions"]

    @property
    def npcs(self):
        return self._factions["npcs"]

    @cached_property
    def quests(self):
        return self._load("quests.json")["quests"]

    # ------------------------------------------------------------ cells and references
    def cell(self, editor_id):
        return _one((c for c in self.cells if c["editorId"] == editor_id), f"cell {editor_id}")

    def refs(self, cell=None):
        """(cell, ref) of every placed reference, or of one cell (EditorID)."""
        for c in self.cells:
            if cell is None or c["editorId"] == cell:
                for r in c["refs"]:
                    yield c, r

    def ref(self, key):
        """(cell, ref) of a placed reference by FormKey or 6-digit id."""
        key = formkey(key)
        return _one(((c, r) for c, r in self.refs() if r["formKey"] == key), f"reference {key}")

    def placed(self, base):
        """(cell, ref) of the placed references of a base record (FormKey or 6-digit id)."""
        key = formkey(base)
        return [(c, r) for c, r in self.refs() if r["base"] and r["base"]["formKey"] == key]

    def unique_ref(self, base):
        """(cell, ref) of the one placed reference of a base record; none, or several, stop the build."""
        return _one(self.placed(base), f"placed references of {formkey(base)}")

    @staticmethod
    def patched(ref, field):
        """Value of `field` (initiallyDisabled, persistent, enableParent) once the patch is loaded."""
        return ref["patched"][field] if ref.get("patched") else ref[field]

    @classmethod
    def enable_parent(cls, ref, patched=False):
        """(parent FormKey, opposite state) of a reference, before or with the patch; None without a parent."""
        parent = cls.patched(ref, "enableParent") if patched else ref["enableParent"]
        return (parent["reference"]["formKey"], parent["opposite"]) if parent and parent["reference"] else None

    # ------------------------------------------------------------ dialogue
    def topic(self, editor_id):
        return _one((t for t in self.topics if t["editorId"] == editor_id), f"topic {editor_id}")

    def info(self, key):
        """(topic, info) of an INFO by FormKey or 6-digit id."""
        key = formkey(key)
        return _one(((t, i) for t in self.topics for i in t["infos"] if i["formKey"] == key), f"INFO {key}")

    def line(self, text):
        """`text` as the plugin holds it: a topic text, an INFO prompt or a response, verbatim; else DataMismatch."""
        for t in self.topics:
            if t["text"] == text or any(i["prompt"] == text or any(r["text"] == text for r in i["responses"])
                                        for i in t["infos"]):
                return text
        raise DataMismatch(f"{text!r} is no topic text, prompt or response of {PLUGIN}")

    @staticmethod
    def player_line(topic, info):
        """What the player picks in the dialogue menu: the INFO's prompt, else its topic's text."""
        return info["prompt"] or topic["text"]

    # ------------------------------------------------------------ actors, factions, quests
    def npc(self, key):
        key = formkey(key)
        return _one((n for n in self.npcs if n["formKey"] == key), f"NPC {key}")

    def quest(self, editor_id):
        return _one((q for q in self.quests if q["editorId"] == editor_id), f"quest {editor_id}")

    def alias(self, quest, name):
        return _one((a for a in self.quest(quest)["aliases"] if a["name"] == name), f"alias {name} of {quest}")


@dataclass(frozen=True)
class Fix:
    """A fix of docs/FIXES.md: its `## N. Title` heading and its row of the summary table."""
    number: int
    title: str
    symptom: str
    where: str
    status: str


class Sources:
    """Files of this repository the images quote."""

    @cached_property
    def fixes(self):
        return FIXES.read_text(encoding="utf-8")

    @cached_property
    def fix_table(self):
        """{number: Fix} of docs/FIXES.md: every row of its summary table, with the heading of the same number."""
        headings = {int(n): t.strip() for n, t in re.findall(r"^## (\d+)\. (.+)$", self.fixes, re.M)}
        rows = re.findall(r"^\| \[(\d+)\]\([^)]*\) \| (.+?) \| (.+?) \| (.+?) \|$", self.fixes, re.M)
        table = {int(n): (symptom, where, status) for n, symptom, where, status in rows}
        expect_equal(sorted(table), sorted(headings), "fix numbers of the table and the headings of docs/FIXES.md")
        expect_equal(sorted(table), list(range(1, len(table) + 1)), "fix numbers of docs/FIXES.md")
        return {n: Fix(n, headings[n], *row) for n, row in sorted(table.items())}

    @cached_property
    def readme_text(self):
        return README.read_text(encoding="utf-8")

    def readme(self, text):
        """`text` as written in README.md (English), verbatim; else DataMismatch."""
        expect(text in self.readme_text, f"{text!r} not found in README.md")
        return text

    def papyrus(self, script):
        """Source of src/Papyrus/<script>.psc."""
        path = PAPYRUS / f"{script}.psc"
        if not path.exists():
            raise FileNotFoundError(f"{path}: no such shipped script")
        return path.read_text(encoding="utf-8", errors="replace")

    def psc(self, text, script):
        """`text` (code or literal) as written in src/Papyrus/<script>.psc, verbatim; else DataMismatch."""
        expect(text in self.papyrus(script), f"{text!r} not found in src/Papyrus/{script}.psc")
        return text

    def doc(self, text):
        """`text` as written in docs/FIXES.md, verbatim; else DataMismatch."""
        expect(text in self.fixes, f"{text!r} not found in docs/FIXES.md")
        return text


def _one(items, what):
    found = list(items)
    if len(found) != 1:
        raise DataMismatch(f"{what}: {len(found)} found in the data, expected exactly one")
    return found[0]
