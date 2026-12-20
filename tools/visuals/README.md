# Visuals

One command renders the images of `docs/images/` from the installed Skyrim Special Edition and from the data of
`DraculasCastle.esp` and of this patch:

    python -I tools/visuals/build.py                          # extract from the game, then render every image
    python -I tools/visuals/build.py --skip-extract --only banner,fix-music   # reuse work/game-assets/, two images
    python -I tools/visuals/build.py --game "F:\SteamLibrary\steamapps\common\Skyrim Special Edition"

`-I` because the scripts parse files read from the game. Needs: the game (read-only), the .NET SDK of `global.json`,
Python 3.13 with Pillow and numpy, `DraculasCastle.esp` (staged copy `work/original/`, from `dotnet run --project
src/DraculasCastleFix -- stage`, or the MO2 mod folder) and the built patch `dist/Dracula's Castle Fix/`.

| Image | Size | Used by |
|---|---|---|
| `banner` | 1280x400 | README header |

## Steps

1. **`GameAssets/`** (C# + Mutagen, in the solution; it compiles without the game, so CI builds it) reads the game
   and the plugins, read-only, into the gitignored `work/game-assets/`. A file is rewritten only when its content
   changes, through a temporary file: a build reading the folder meanwhile never sees half a file.
   - `extract --out DIR REGEX...`: the vanilla archive files (`Skyrim - *.bsa`, then `Dawnguard.bsa`) matching the
     patterns of `game.ARCHIVE_PATTERNS`, at their archive paths. A pattern matching nothing is an error.
     `interface/startmenu.swf` and `interface/titles.swf` (the game's logos) are never extracted, whatever the patterns.
   - `world --out DIR`: `heights.f32` (Tamriel heightmap of `Skyrim.esm`, float32, 32 samples per cell, north row
     first) and `world.json` (grid, water levels, map markers of Tamriel and the walled cities over the load order up
     to `DraculasCastle.esp`). It checks that neighbouring cells share their edge heights.
   - `castle --out DIR`: `cells.json`, `dialogue.json`, `factions.json`, `quests.json` (below), read over the masters
     of `DraculasCastle.esp` from the game's `Data` folder, then again with `DraculasCastleFix.esp` loaded after it.
     It stops if a fact of `docs/FIXES.md` the images rely on does not hold (INFO `1A1B17` race before and after, the
     five orphans gaining the Count's-death parent, the organ made persistent, one new record, 17 then 18 residents in
     `PlayerFaction`).
   - `list [REGEX]`: archive and path of the matching files, to explore.
   - **Game folder**: `--game DIR`, else the one the patcher's `env` finds. GameAssets compiles the patcher's own
     detection (`src/DraculasCastleFix/Setup`, `Mo2`, `Game`, `Workspace.cs`...) as linked sources, unchanged: the MO2
     instance managing Skyrim SE with Dracula's Castle gives `gamePath`, and the mod folder is the fallback for
     `DraculasCastle.esp`. Nothing is hardcoded, nothing is duplicated, and a change of the detection reaches both
     tools. If the detection fails, the error says to pass `--game` (and `--plugin`). `--plugin FILE` and
     `--patch FILE` override the two plugins.
2. **`build.py`** runs the three commands (unless `--skip-extract`), then imports the image modules selected (all of
   `images/*.py` not starting with `_`, or `--only`), renders each one, checks it and writes it. The first image that
   fails stops the build with its traceback; nothing is written for it.

## What comes from the game, what from the mod

- **Game** (vanilla `Skyrim.esm`, `Update.esm`, `Dawnguard.esm`, and `HearthFires.esm` / `Dragonborn.esm`, which
  `DraculasCastle.esp` also lists as masters, read for record names only; the vanilla archives): terrain (LOD colour
  `tamriel.16/8.*`, `tamriel.4.*` around Haafingar, relief from the heightmap, water), interface movies (`map`,
  `hudmenu`, `quest_journal`, `dialoguemenu`, `messagebox`, `console`, `tweenmenu`, `inventorymenu`,
  `containermenu`, `sleepwaitmenu`, `bartermenu`, `statsmenu`), `fonts_en.swf` and `fonts_console.swf`,
  `fontconfig.txt`, `translate_english.txt`, `interface/exported/*.dds` (HUD glow line `hudmenu_i2e2`, key icons),
  the note parchment `largenote01.dds`.
- **`DraculasCastle.esp` by ayrasci, as data only**: names, dialogue text, conditions, positions, object bounds, flags,
  factions, FormIDs, the castle's map marker (name, type, position). **No mesh, texture, sound or music of the mod is
  read or drawn**: its author credits many third-party resources. The castle marker is drawn with the vanilla
  `map.swf` glyph of its type.
- **`DraculasCastleFix.esp`** (this patch): the patched values.
- **Never**: any Skyrim, The Elder Scrolls, Bethesda or Konami logo.

## Data files (`work/game-assets/castle/`, `world/`)

A record reference everywhere is `{formKey, editorId, name, type}`: `formKey` "2B85C3:DraculasCastle.esp", `type` the
Mutagen record class ("Npc", "PlacedObject", "Faction"...). `null` when absent.

- `world.json`: `worldspace`, `cellUnits`, `samplesPerCell`, `cellMin`, `cellMax`, `width`, `height`,
  `defaultLandHeight`, `defaultWaterHeight`, `worldMap`, `loadOrder`, `cellWaterHeights` {"x,y": height},
  `mapMarkers` [{`formKey`, `plugin` (defines it), `lastEditedBy`, `worldspace`, `name`, `type` (Mutagen
  `MapMarker.MarkerType`: Cave, NordicRuins, SolitudeCapitol, CastleKarstaag...), `flags`, `x`, `y`, `z`,
  `initiallyDisabled`, `enableParent` {`reference`, `opposite`}}].
- `cells.json`: `plugin`, `patch`, `countDeathMarker` {`marker`, `actors` (85: actors of the whole plugin, exteriors
  included, that vanish with the Count), `objects`, `sameState`}, `cells` [{`formKey`, `editorId`, `name`, `flags`, `location`, `owner`, `music`,
  `refs` [{`formKey`, `editorId`, `record` (REFR / ACHR), `base`, `position` [x, y, z], `rotation` [x, y, z]
  (radians), `scale`, `bounds` {`min`, `max`} (OBND of the base) | null, `initiallyDisabled`, `persistent`,
  `enableParent` {`reference`, `opposite`} | null, `actor` (ACHR) {`aggression`, `factions` [{`faction`, `rank`}],
  `template`, `templateFlags`, `leveled` (entries of a leveled base)} | null, `patched` {`initiallyDisabled`,
  `persistent`, `enableParent`} | null (only when the patch overrides the reference)}]}]. Every interior cell
  `DraculasCastle.esp` defines, test cells included.
- `dialogue.json`: `topics` [{`formKey`, `editorId`, `quest`, `branch`, `category`, `subtype`, `text` (the topic
  line the player picks), `priority`, `infos` [{`formKey`, `editorId`, `flags`, `prompt` (replaces the topic text when
  set), `responses` [{`number`, `text`, `emotion`, `emotionValue`}], `conditions`, `script` (fragment file),
  `sharedInfo`, `patchedConditions` | null}]}]. A condition: {`function` ("GetIsRace"), `runOn`, `reference`,
  `parameters` {name: record reference, enum name, number or {`aliasIndex`}}, `operator`, `value` (number or global),
  `flags` ("Or"...)}. All 40 topics of the plugin.
- `factions.json`: `factions` [{`formKey`, `editorId`, `name`, `flags`, `relations` [{`target`, `reaction`,
  `modifier`}], `patchedRelations` | null}] for `HO20_CastleWorkerFaction`, `HO20_CastleFaction` and every faction of
  the actors below; `npcs` [{`formKey`, `editorId`, `name`, `type` (Npc / LeveledNpc), `race`, `aggression`,
  `confidence`, `template`, `templateFlags`, `factions`, `entries` (LeveledNpc), `patched` {`factions`,
  `aggression`, `templateFlags`} | null}] for every actor base placed in the cells, the Bone Guard summon `065BBB`,
  every NPC the patch overrides, and everything they take data from (templates and leveled entries, followed to the
  end). An NPC's fields are its own: when `templateFlags` has `Factions` or `AIData`, the game takes the template's
  (follow `template`; a LeveledNpc template means one of its `entries`).
- `quests.json`: `quests` [{`formKey`, `editorId`, `name`, `plugin`, `flags`, `priority`, `type`, `scripts`,
  `aliases` [{`id`, `name`, `type`, `flags`, `forcedReference`, `uniqueActor`, `factions`, `scripts`,
  `conditions`}]}]: the quests of `DraculasCastle.esp` and `DCF_MaintenanceQuest` of the patch.

## Image modules

One file per image: `tools/visuals/images/<name>.py`, writing `docs/images/<name>.png`.

```python
"""What the image shows, in one or two sentences."""
import kit
from kit import AFTER, BEFORE, UI, WHITE

NAME = "fix-music"       # its file stem
SIZE = (1600, 900)       # checked against the rendered image
STAMP = True             # True for anything that imitates the game's interface: the illustration notice

def render(assets):      # assets.game (game.Game), assets.data (data.Castle), assets.src (data.Sources)
    c = kit.Canvas(assets, kit.dark(SIZE, ss=2), ss=2)
    left, right = kit.split(c, top=110)
    ...
    return c.finish()
```

- `build.py` imports the module as `images.<name>` with `tools/visuals/` on `sys.path`: `import kit, terrain, data,
  swf` work as is. A helper shared by several images is `images/_<topic>.py`, imported with
  `from images import _castle`; it is never rendered.
- `STAMP = True` adds "Illustration rendered from the game files — not an in-game screenshot" bottom right (`kit.stamp`).
  It is mandatory on every image that imitates the game's interface (dialogue menu, HUD, map, console, message box,
  journal). Diagrams on parchment or dark backgrounds that do not imitate the interface use `STAMP = False`.
- Never write a file yourself: `render` returns the image; `kit.save` (called by build.py) is the only writer.

### Rules for image agents

1. Add files under `tools/visuals/images/` only. Never modify a core file (`build.py`, `kit.py`, `game.py`,
   `terrain.py`, `data.py`, `swf.py`, `symbols.py`, `GameAssets/`): ask for the change instead.
2. Always run `python -I tools/visuals/build.py --skip-extract --only <your images>`: the extraction runs once,
   beforehand; concurrent `dotnet run` would fight over `obj/`.
3. Assert what you show: every quoted line through `assets.data.line(...)` or a lookup, every FormID through a lookup
   of the JSON, every script string through `assets.src.psc/literal`, every claim quoted from the docs through
   `assets.src.doc`, every count through `data.expect_count`. Never type a FormID, name or line the data does not
   hold.
4. No art of the original mod (see above), no logo of the game or its publisher. BEFORE / AFTER colours always with
   ✗ / ✓ and the words (`kit.tag`, `kit.split`).
5. Open your PNG and look at it before calling it done. Add its row to `docs/images/CREDITS.md`.

## Kit API (`kit.py`)

Backgrounds and masks
- `dark(size, ss=1, top, bottom, vignette_strength)`: dark gothic gradient with a vignette (RGBA, size x ss).
- `parchment(assets, size, ss=1, vignette_strength)`: the game's note parchment, edges darkened.
- `terrain.render(game, x0, x1, y0, y1, width)`: relief map of a cell window, and its `Projection` (`proj(x, y)` ->
  px, `proj.inverse`). Render at `width = W * ss` for a supersampled canvas.
- `darken(img, mask, colour)`, `ramp(size, stops, horizontal)`, `vignette(size, strength, inner)`,
  `spot(size, centre, radius, strength)`: L masks and how to lay a colour through them.
- `glow(im, colour, radius, strength)`: an RGBA glyph on a soft halo; returns (image, origin offset).

`Canvas(assets, img, ss=1)`: every coordinate in output px; `finish()` returns the RGB output.
- `text(xy, s, size, fill, font=UI, anchor="ls", tracking, halo, upper)`: one line; returns its ink width.
- `measure(s, size, font, tracking)`: advance width. `cap_height(size, font)`.
- `fit(s, width, size, font, tracking, minimum)`: shrink-to-fit size (error below `minimum`).
- `wrap(s, width, size, font, tracking)`: lines. `paragraph(xy, s, width, size, fill, font, leading, anchor, ...,
  max_lines)`: wrapped text; returns the next baseline.
- `runs(xy, [(text, colour[, font]), ...], size, font, ...)`: one line in several colours (e.g. a FormID in BEFORE).
- `glyph(im, origin, xy)`: paste a rendered piece (at canvas scale). `icon(marker_type, xy, height, tint, halo)`:
  world-map glyph of a map-marker type.
- `glow_rule(cx, y, width, height, alpha)`: the HUD's notification glow line (titles).
- `panel(box, alpha, radius, border, fill)`: translucent dark menu panel. `box(box, outline, fill, width, radius,
  dashed)`. `line(points, colour, width, dashed)`. `arrow(points, colour, width, head, dashed)`: straight or along a
  polyline. `elbow(a, b, colour, first="h"|"v", ...)`: one right-angle turn. `shade(mask, colour)`.
- `badge(xy, ok, size)`: round ✓ / ✗ badge. `tag(xy, ok, size, anchor, text)`: pill "✗ BEFORE" / "✓ WITH THE FIX".
  `chip(xy, colour, label, size, font, text_colour, swatch="square"|"dot"|"line")`: legend entry.

Layout and interface
- `split(canvas, top, bottom, gap, label_size, divider, before, after)`: the BEFORE / WITH THE FIX layout: tags at the
  top of each half, a divider; returns the two content boxes.
- `Screen(assets, img, k, origin, ss)`: a canvas in stage coordinates (1280x720) of the interface movies. `at(x, y)`,
  `piece(movie, cid, x, y, frame, sx, sy, cx)` (a movie character where PlaceObject puts it), `field(x, y, width, s,
  size, colour, align, spacing, font="$EverywhereMediumFont", shrink)` (a text field as the movie sets it).
- `stamp(img, assets)`, `save(img, name, stamp_assets)`: used by build.py.

Other modules
- `game.Game`: `movie(name)`, `tr("$KEY")`, `font_for(alias)`, `fonts`, `marker(height, tint, name)` (quest marker),
  `emblem(capital, height)`, `glow_line`, `icon(name)` (key icons of `interface/exported/`), `parchment`, `world`.
- `terrain`: `render`, `Projection`, `markers`, `marker(game, name, formkey)`, `capitals`, `map_icon(game, type,
  height, tint)`, `icon_export`, `height_at`, `lod_colour`, `CELL`.
- `data.Castle`: `cells`, `cell(edid)`, `refs(cell)`, `ref(id)`, `patched(ref, field)`, `topics`, `topic(edid)`,
  `info(id)`, `infos(topic, prompt)`, `line(text)`, `player_line(topic, info)`, `npcs`, `npc(id)`, `factions`,
  `faction(id)`, `faction_ids(npc, patched)`, `quests`, `quest(edid)`, `alias(quest, name)`.
  `data.Sources`: `papyrus(script)`, `psc(text, script)`, `literal(text, script)`, `doc(text)`.
  `data.expect`, `expect_equal`, `expect_count`, `DataMismatch`, `fid(formkey)`, `formkey(id)`, `edid(record)`.
- `swf`: `Movie` (`exports`, `get`, `kind`, `imports`, `ROOT`), `walk(movie, cid, frame)`, `find(movie, cid, path,
  frame)`, `render(movie, cid, height, frame, cx)`, `render_at(movie, cid, px_per_px, frame, matrix, cx)`,
  `text_mask`. Explore a movie: `python -I tools/visuals/swf.py work/game-assets/interface/dialoguemenu.swf root`
  prints the stage tree with instance names, positions and text fields (font, size, colour, alignment).

Fonts: `UI` (Futura Condensed: `$EverywhereMediumFont`, the menus' text), `BOLD` (its bold face:
`$EverywhereBoldFont`, titles), `LIGHT` (Futura Condensed Light: `$EverywhereFont`, `$DialogueFont`), `BOOK`
(SkyrimBooks_Gaelic), `HAND` (SkyrimBooks_Handwritten_Bold), `CONSOLE` (Consolas, the console). A text field's
fontconfig alias gives its face: `game.font_for("$EverywhereBoldFont")`. The book faces have no `’ ” … — – •`: use `'`, `"`,
`...`, `-` there. → ↔ ✓ ✗ ♪ are drawn shapes in every text face.

## Palette

| Name | RGB | Use |
|---|---|---|
| `BEFORE` | `#D55E00` (213, 94, 0) | what the bug does: Okabe-Ito vermillion, always with ✗ and "BEFORE" |
| `AFTER` | `#009E73` (0, 158, 115) | what the patch does: Okabe-Ito bluish green, always with ✓ and "WITH THE FIX" |
| `BEFORE_INK`, `AFTER_INK` | (168, 74, 0), (0, 116, 87) | the same, darker, for text on parchment |
| `WHITE`, `GREY`, `DIM` | (236, 236, 232), (172, 174, 176), (118, 120, 122) | HUD text, secondary, disabled |
| `DARK` | (8, 10, 12) | panels, halos, shades |
| `INK`, `INK_DIM`, `RED_INK`, `BLUE_INK` | (40, 30, 22), (92, 76, 58), (128, 32, 20), (28, 62, 92) | inks of the game's notes (parchment diagrams) |
| `BLOOD` | (150, 26, 30) | gothic accent; never stands for BEFORE |

## Checks

- `GameAssets castle` stops on a contradiction with `docs/FIXES.md` (see Steps). `world` stops on seams in the heightmap.
- `data.expect*`, `Castle` lookups (exactly one match, else `DataMismatch`), `Sources.psc/literal/doc`: an image that
  shows a string, FormID or count the data does not hold stops the build.
- A missing glyph is an error; an unknown map-marker type is an error (`terrain.MARKER_EXPORTS`).
- `build.py` checks `NAME` (= file stem), `SIZE` (= rendered size) and `STAMP` (a bool) of every module.
- `banner` checks that the castle's map marker comes from `DraculasCastle.esp` and is named "Castle Dracula".
- Map-marker glyphs (`terrain.map_icon`) are only the location icons of `map.swf`; console-controller button icons
  (`360_`, `ps3_`, `ps5_`, `nx_`) are not extracted.

## Reproducibility

Byte-deterministic: two runs on the same game files and plugins with the same Pillow and numpy produce identical
PNGs (Python 3.13, Pillow 13.0.0, numpy 2.5.5, Skyrim SE 1.7.104, Dracula's Castle v2b). JSON is sorted by FormKey. build.py prints the
SHA-256 of each PNG.

Credits and licensing of the images: [`docs/images/CREDITS.md`](../../docs/images/CREDITS.md).
