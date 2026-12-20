# Image credits

The images of this folder are rendered by [`tools/visuals/`](../../tools/visuals/README.md) from the files of an
installed copy of **The Elder Scrolls V: Skyrim Special Edition**, read on the maintainer's machine, from the **data**
of `DraculasCastle.esp` (Dracula's Castle by ayrasci) and of this patch's `DraculasCastleFix.esp`, and from this
repository (the Papyrus sources of `src/Papyrus/`, `docs/FIXES.md`).

**Images that imitate the game's interface are illustrations, not screenshots.** Each one says so in a corner
("Illustration rendered from the game files — not an in-game screenshot"). They lay out the game's interface pieces by
hand around the patch's data; they prove nothing about the patch's behaviour in game, which is tested separately.

No file of the game or of Dracula's Castle is in this repository, not even in extracted or converted form: the
generator copies what it needs into the gitignored `work/game-assets/`, and only the rendered PNGs are versioned. The
mod archive contains none of these images.

| File | Size | Content |
|---|---|---|
| `banner.png` | 1280x400 | relief map of the Haafingar coast (terrain LOD, heightmap), the castle's map marker drawn with the vanilla Castle Karstaag glyph of `map.swf`, the Solitude emblem, title in the HUD typeface, HUD glow line |
| `nexus-cover.png` | 1920x1080 | relief map of the Haafingar coast (terrain LOD, heightmap), the castle's map marker drawn with the vanilla Castle Karstaag glyph of `map.swf`, the Solitude emblem, title in the HUD typeface, HUD glow line, drawn ✓ badges |
| `music-leak-map.png` | 1920x1080 | relief map of Tamriel, twice; the 116 enabled cave, Nordic-ruin and Dwemer-ruin map markers of the vanilla load order with their `map.swf` glyphs; the castle's marker; music-type EditorIDs and FormIDs from the plugin data; drawn ♪, rings and panels |
| `castle-enemies-map.png` | 1920x1080 | floor plans of the Underground Cavern and Castle Tower (Tower3) and side view of Castle Tower (Tower5), drawn from the positions, rotations, scales and object bounds of the statics placed by `DraculasCastle.esp`; positions, names and enable parents (`HO20_CountDeathMarker` [299D46]) of the actors, before and with `DraculasCastleFix.esp`; HUD typefaces and glow line |
| `fixes-overview.png` | 1920x1080 | the ten fixes as cards; statuses from `docs/FIXES.md`; dialogue lines from the plugin; HUD typefaces, glow line |
| `residents-factions.png` | 1600x900 | faction relations and memberships of the residents, Norman and the Bone Guard, before and with the patch; drawn tokens and links; HUD typefaces and glow line |
| `existing-saves.png` | 1600x900 | the maintenance quest and what it repairs, on the note parchment (`largenote01.dds`); F9 and tilde key icons of `interface/exported/`; Cave and Nordic-ruin glyphs of `map.swf`; Gaelic book face, Futura, Consolas |
| `familiar-alias.png` | 1600x900 | parchment diagram: the four familiars and the single `Animal` alias, before and with fixes 1 and 3; the castle's Castle Karstaag glyph; names, FormIDs, dialogue line and reply from the plugin; notification text from the patched script |
| `portal-loop.png` | 1600x900 | parchment timeline of the home-package restarts, before and with fix 2; drawn ♪ and portal marks; status from `docs/FIXES.md` |
| `small-fixes.png` | 1600x900 | **illustration** (stamped): four rows for fixes 8 and 9; the message box of `messagebox.swf` (background, divider, selection arrows) with the plugin's message text and buttons; the keyboard E icon (`interface/exported/e.png.dds`); quest objective and NPC names from the plugin |
| `illustration-guard-dialogue.png` | 1920x1080 | **illustration**: the dialogue menu's topic list (`dialoguemenu.swf` ListPanel and entry fields), the castle guards' topics from the dialogue data of `DraculasCastle.esp` |
| `illustration-familiar-dismiss.png` | 1920x1080 | **illustration**: the dialogue menu's topic list and subtitle (`dialoguemenu.swf`), the console history (`console.swf`, Consolas), a HUD notification (`hudmenu.swf` MessageText); Scourge's topics and reply, the notification string of `HO20_CastleFollowerScript` |
| `illustration-console-scourge.png` | 1920x1080 | **illustration**: the console's background, history and command line (`console.swf`, Consolas of `fonts_console.swf`), the commands of the README's Scourge repair |

## Skyrim Special Edition (ZeniMax Media / Bethesda Softworks)

Rendered from the user's own game files, never redistributed as files:

| Game file (archive path) | Used for |
|---|---|
| `Skyrim.esm`: landscape heights (`LAND`/`VHGT`) and water levels of the Tamriel worldspace | relief shading, coastlines, rivers and lakes |
| `Skyrim.esm`, `Update.esm`, `Dawnguard.esm`: map markers of Tamriel and the walled-city worldspaces | positions and names of the hold capitals; positions and types of the dungeon markers (`music-leak-map`) |
| `HearthFires.esm`, `Dragonborn.esm` (masters of `DraculasCastle.esp`) | names of the vanilla records the castle's data refers to |
| `textures/terrain/tamriel/tamriel.16.*.dds`, `tamriel.8.*.dds`, `tamriel.4.*.dds` (`Skyrim - Textures*.bsa`) | terrain colour (LOD textures) |
| `interface/map.swf` (`Skyrim - Interface.bsa`): location glyphs (`<Type>Marker`, `DLC02CastleKarstaagMarker`), `<Capital>CapitolMarker`, `QuestTargetMarker` | map markers, drawn from their vector shapes |
| `interface/exported/hudmenu_i2e2.dds` | glow line under the titles (quest notifications of the HUD) |
| `textures/clutter/books/largenote01.dds` | parchment of the diagrams |
| `interface/fonts_en.swf`: glyph outlines of Futura Condensed, Futura Condensed Light, SkyrimBooks_Gaelic, SkyrimBooks_Handwritten_Bold; `interface/fonts_console.swf`: Consolas | all the text |
| `interface/fontconfig.txt`, `interface/translate_english.txt` | fonts of the interface text fields, menu labels |
| `interface/dialoguemenu.swf`: topic list panel (`ListPanel`), entry and subtitle text fields | dialogue menus of the illustrations |
| `interface/console.swf`: background, `CommandHistory` and `CommandEntry` fields | consoles of the illustrations |
| `interface/hudmenu.swf`: `MessagesBlock`, `MessageText` | HUD notification of `illustration-familiar-dismiss` |
| `interface/messagebox.swf`: background, divider, button selection arrows | message box of `small-fixes` |
| `interface/*.swf` (journal and other menus): vector pieces and text-field layouts | extracted for the illustrations; drawn only where an image shows them |
| `interface/exported/e.png.dds`, `f9.png.dds`, `tilde.png.dds` (keyboard icons) | the E key of `small-fixes`, the F9 and tilde keys of `existing-saves` |
| `interface/exported/*.dds` (other keyboard and mouse icons) | extracted; drawn only where an image shows them |

Skyrim, The Elder Scrolls and Bethesda are trademarks of ZeniMax Media Inc. and its affiliates. This project is not
affiliated with them; no Skyrim, The Elder Scrolls or Bethesda logo appears in any image (`startmenu.swf` and
`titles.swf` are never read).

**Typefaces.** Futura Condensed, Futura Condensed Light and Consolas are third-party typefaces embedded in the game's
interface; the SkyrimBooks faces ship with the game. The text is rasterized from the glyph outlines found in the
game's font movies; no font file, outline or glyph data is stored in this repository.

**Drawn here, not taken from the game.** The symbols → ↔ ✓ ✗ ♪ (the game's typefaces have none), the boxes, arrows,
badges, tags and legend chips, the dark backgrounds, panels, gradients, vignettes and tints, the BEFORE / WITH THE FIX
colours, and the layout. In the illustrations: the placement of what the menus fill in at run time.

## Dracula's Castle (ayrasci)

[Dracula's Castle](https://www.nexusmods.com/skyrimspecialedition/mods/53976) by ayrasci (v2b). The author allows
patches that require the mod: "Feel free to make patches that require this file."

**Data only.** The images use data records of `DraculasCastle.esp`: names, dialogue lines and their conditions, cell
and reference positions, object bounds, flags, enable parents, factions, FormIDs, message-box texts and buttons, quest
stages and objectives, the names of the scripts attached to placed references, and the castle's map marker (name,
type, position). **No asset of the mod** (mesh, texture, sound, music, interface file) is read, extracted or drawn:
the mod credits many third-party resources, and none of them appears here. Where an image shows the castle on the
map, it is the game's own map glyph for the marker type the plugin sets (Castle Karstaag).

## Colours

BEFORE and AFTER are the vermillion and bluish green of the **Okabe-Ito** colour-blind-safe palette (Masataka Okabe
and Kei Ito), a public palette not covered by any license; they are always paired with ✗ / ✓ and the words BEFORE /
WITH THE FIX.

## License

The generator (`tools/visuals/`) is under the repository's [GPL-3.0-or-later license](../../LICENSE), like the rest of
it. The PNGs are **not** under GPL-3.0-or-later as a whole: they reproduce Skyrim Special Edition content, which
belongs to ZeniMax Media / Bethesda Softworks and is shown here as mod-page material, and quote data of Dracula's
Castle, which remains ayrasci's work. This repository's additions (layout, texts, drawn elements) are under
GPL-3.0-or-later.
