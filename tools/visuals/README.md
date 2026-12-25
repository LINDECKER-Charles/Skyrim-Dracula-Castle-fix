# Visuals

The images of `docs/images/` are renders of the castle: places assembled in Blender from the installed Skyrim Special
Edition and Dracula's Castle, then captioned. Two commands, from anywhere:

    python -I tools/visuals/scenes.py                          # export the places, assemble them, render the views
    python -I tools/visuals/build.py                           # read the plugins' data, compose docs/images/

`-I` because the scripts parse files read from the game. `--skip-extract` / `--skip-export` / `--skip-build` reuse what
is in `work/`, `--only a,b` limits the run to some images or shots, `--draft` renders small and quick into
`work/scenes/drafts/`, `--game DIR` names the game folder instead of detecting it.

Needs:

- the game and Dracula's Castle v2b installed (both read-only), `DraculasCastle.esp` (staged copy `work/original/`, from
  `dotnet run --project src/DraculasCastleFix -- stage`, or the MO2 mod folder) and the built patch
  `dist/Dracula's Castle Fix/`;
- the .NET SDK of `global.json`; Python 3.13 with Pillow and numpy;
- Blender 5.1 (`BLENDER`: path of `blender.exe`) with an OptiX graphics card, and
  [PyNifly](https://github.com/BadDogSkyrim/PyNifly) (`PYNIFLY`: folder that holds `io_scene_nifly`).

The emblem on them is made apart, and its render is in the repository. Only when it changes, with `PYNIFLY` set and `BAT`
the path of `meshes/halloween/actors/chaurus hunter/bat/mihailbat.nif` in the installed mod:

    blender -b --factory-startup --python-exit-code 3 --python tools/visuals/emblem.py -- BAT docs/images

| Image | Shots | Used by |
|---|---|---|
| `banner` | `castle-wide` | README header |
| `nexus-cover` | `castle` | Nexus main image and description header |
| `nexus-header` | `castle-wide` | Nexus page header (banner above the title) |
| `fixes-overview` | nine | README, Nexus gallery and description |
| `scourge-dismissal` | `scourge-talk` | FIXES (fix 1), Nexus gallery and description |
| `throne-room` | `throne-room` | FIXES (fix 2), Nexus gallery and description |
| `pazuzu` | `pazuzu` | FIXES (fix 3), Nexus gallery and description |
| `castle-guards` | `guards` | FIXES (fix 4), Nexus gallery and description |
| `count` | `count` | FIXES (fix 5), Nexus gallery and description |
| `spider-cave` | `cave-before`, `cave-after` | FIXES (fix 5), Nexus gallery and description |
| `great-hall` | `great-hall` | FIXES (fix 6), Nexus gallery and description |
| `organ` | `organ` | FIXES (fix 7), Nexus gallery and description |
| `travel-skull` | `travel-skull` | FIXES (fix 9), Nexus gallery and description |
| `scourge` | `scourge-close` | README, FIXES (fix 10), Nexus gallery and description |
| `entrance` | `entrance` | README, Nexus gallery and description |

FIXES means `docs/FIXES.md` and `docs/FIXES.fr.md`; the Nexus gallery order and captions are in
`docs/nexus/screenshots.md`. Every image is stamped as a render, and its caption starts with "Illustration:".

## From the plugins to the views (`scenes.py`)

`shots.json` lists the places and their shots. A place: `cell` (EditorID of an interior cell or of a worldspace), `area`
("X,Y,RADIUS" in cells, worldspaces only), `enabled` (object IDs of `DraculasCastle.esp` counted as enabled: the story
state). `cave` enables the two orphan giants of fix 5, which is what the original plugin does; `cave-patched` leaves
them to the enable parent the patch gives them.

1. `GameAssets scene` (C# + Mutagen, in the solution; it compiles without the game, so CI builds it) resolves the place
   over the load order and the patch: enabled references, texture swaps, lights, actors (template, outfit, body, head),
   landscape. It writes `work/scenes/<place>/scenes/<cell>.json` and copies the meshes, textures, skeletons and idle
   animations it names, the mod's loose files first, then the vanilla archives. What is missing is listed.
2. `castle3d.py build`, run by Blender, turns that into `work/scenes/<place>.blend`: meshes through PyNifly, materials
   from the shader properties (lit, effect, alpha, glow), actors posed on the first frame of their idle, landscape
   layers, far relief from the heightmap. A shape whose texture belongs to a mod that is not read is left out and listed.
3. `castle3d.py shoot` renders the shots with Cycles into `work/scenes/frames/<shot>.png`.

A shot: `name`, `camera` and `target` (game units), `lens` (mm, 36 mm sensor), `size` (default 1920x1080), `shift` (view
camera shift: keeps verticals vertical), `exposure`, `samples`, `lights` (factor on the lights of the plugin), `fill`
(`[position, watts, colour]` lamps added for the picture), `ambient` (interiors), `sky` (exteriors: moon, clouds,
horizon and zenith colours, moonlights, mist).

## From the views to the images (`build.py`)

1. `GameAssets extract` copies the interface files of `game.ARCHIVE_PATTERNS` (typefaces, dialogue menu, glow line) and
   `GameAssets castle` writes the data of `DraculasCastle.esp`, before and with the patch, into `work/game-assets/`. A
   file is rewritten only when its content changes. `castle` stops if a fact of `docs/FIXES.md` does not hold (INFO
   `1A1B17` race before and after, the five orphans gaining the Count's-death parent, the organ made persistent, the
   maintenance quest added, 17 then 18 residents in `PlayerFaction`).
2. Each `images/<name>.py` (names starting with `_` are helpers) renders one image; `build.py` checks it, stamps it and
   writes `docs/images/<name>.jpg`. The first image that fails stops the build with its traceback.

`GameAssets list [REGEX]` prints the archive and path of the matching files, to explore; `world` writes the Tamriel
heightmap, water levels and map markers. **Game folder**: `--game DIR`, else the one the patcher's `env` finds:
GameAssets compiles the patcher's own detection as linked sources. `--plugin FILE` and `--patch FILE` override the two
plugins. `interface/startmenu.swf` and `interface/titles.swf` (the game's logos) are never extracted.

## Data files (`work/game-assets/castle/`, `work/scenes/outside/world/`)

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
  `enableParent` {`reference`, `opposite`} | null, `scripts` [script names of its VMAD], `actor` (ACHR)
  {`aggression`, `factions` [{`faction`, `rank`}],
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
  `modifier`}], `patchedRelations` | null}] for `HO20_CastleWorkerFaction`, `HO20_CastleFaction`, every faction of
  the actors below and every target of their relations, before or with the patch (`PlayerFollowerFaction`...); `npcs` [{`formKey`, `editorId`, `name`, `type` (Npc / LeveledNpc), `race`, `aggression`,
  `confidence`, `template`, `templateFlags`, `factions`, `entries` (LeveledNpc), `patched` {`factions`,
  `aggression`, `templateFlags`} | null}] for every actor base placed in the cells, the Bone Guard summon `065BBB`,
  every NPC the patch overrides, and everything they take data from (templates and leveled entries, followed to the
  end). An NPC's fields are its own: when `templateFlags` has `Factions` or `AIData`, the game takes the template's
  (follow `template`; a LeveledNpc template means one of its `entries`).
- `quests.json`: `quests` [{`formKey`, `editorId`, `name`, `plugin`, `flags`, `priority`, `type`, `scripts`,
  `dialogueConditions` (the quest's dialogue conditions, gating all its topics), `stages` [{`index`, `flags`,
  `logEntries` [text]}], `objectives` [{`index`, `text`}], `aliases` [{`id`, `name`, `type`, `flags`,
  `forcedReference`, `uniqueActor`, `factions`, `scripts`, `conditions`}]}]: the quests of `DraculasCastle.esp` and
  `DCF_MaintenanceQuest` of the patch.
- `messages.json`: `messages` [{`formKey`, `editorId`, `title`, `text`, `buttons` [labels, in order], `quest`}]: the
  message boxes of `DraculasCastle.esp`.

## Image modules

One file per image: `tools/visuals/images/<name>.py`, writing `docs/images/<name>.jpg`.

```python
"""Fix 7: the organ that leaked the castle music."""
from images import _scene

NAME = "organ"           # its file stem
SIZE = (1920, 1080)      # checked against the rendered image
STAMP = True             # the "not an in-game screenshot" notice, bottom right


def render(assets):      # assets.game (game.Game), assets.data (data.Castle), assets.src (data.Sources)
    assets.src.doc("never pops them")
    return _scene.captioned(assets, "organ", SIZE, "The organ",
                            "It no longer leaks the castle music into every dungeon")
```

- `_scene.py`: the rendered views as backgrounds (`frame`, `canvas`), under the emblem and a caption (`captioned`) or behind the
  game's dialogue menu (`talking`).
- `_interface.py`: the dialogue menu (`dialogue_topics`) and which topics a quest offers a given actor (`offered`: the
  quest's dialogue conditions, then each INFO's).
- `kit.py`: `Canvas` (text in the game's typefaces, emblem, shades, tags, tokens), `Screen` and `Window` (pieces of the interface
  movies at their stage positions), `stamp`, `save`. `swf.py` renders the interface movies; `symbols.py` draws the
  symbols the game's typefaces lack.
- `data.py`: `Castle` (lookups in the JSON below), `Sources` (`docs/FIXES.md`, `README.md`, the shipped scripts) and the
  `expect*` checks.

Rules:

1. Assert what an image shows: quoted lines, FormIDs and counts through a lookup of the data, claims through
   `assets.src.doc`. A mismatch stops the build.
2. A caption says what the place is and what the patch changes.
3. `STAMP = True` on every image made from a render. No logo of the game, its publisher or Konami.
4. BEFORE / WITH THE FIX always as `Canvas.tag`: colour (Okabe-Ito vermillion and bluish green), sign and words.
5. Open the image before calling it done; add its row to `docs/images/CREDITS.md` and to the table above.

## Reproducibility

`build.py` is byte-deterministic for given views and prints the SHA-256 of each image. The renders are not: Cycles and its
denoiser depend on the graphics card and driver. Reference set-up: Blender 5.1.2, PyNifly 30.4.0, Python 3.13, Pillow
13.0.0, numpy 2.5.5, Skyrim SE 1.7.104, Dracula's Castle v2b.

Credits and licensing of the images: [`docs/images/CREDITS.md`](../../docs/images/CREDITS.md).
