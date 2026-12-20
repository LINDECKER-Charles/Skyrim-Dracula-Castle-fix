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

## Skyrim Special Edition (ZeniMax Media / Bethesda Softworks)

Rendered from the user's own game files, never redistributed as files:

| Game file (archive path) | Used for |
|---|---|
| `Skyrim.esm`: landscape heights (`LAND`/`VHGT`) and water levels of the Tamriel worldspace | relief shading, coastlines, rivers and lakes |
| `Skyrim.esm`, `Update.esm`, `Dawnguard.esm`: map markers of Tamriel and the walled-city worldspaces | positions and names of the hold capitals |
| `HearthFires.esm`, `Dragonborn.esm` (masters of `DraculasCastle.esp`) | names of the vanilla records the castle's data refers to |
| `textures/terrain/tamriel/tamriel.16.*.dds`, `tamriel.8.*.dds`, `tamriel.4.*.dds` (`Skyrim - Textures*.bsa`) | terrain colour (LOD textures) |
| `interface/map.swf` (`Skyrim - Interface.bsa`): location glyphs (`<Type>Marker`, `DLC02CastleKarstaagMarker`), `<Capital>CapitolMarker`, `QuestTargetMarker` | map markers, drawn from their vector shapes |
| `interface/exported/hudmenu_i2e2.dds` | glow line under the titles (quest notifications of the HUD) |
| `textures/clutter/books/largenote01.dds` | parchment of the diagrams |
| `interface/fonts_en.swf`: glyph outlines of Futura Condensed, Futura Condensed Light, SkyrimBooks_Gaelic, SkyrimBooks_Handwritten_Bold; `interface/fonts_console.swf`: Consolas | all the text |
| `interface/fontconfig.txt`, `interface/translate_english.txt` | fonts of the interface text fields, menu labels |
| `interface/*.swf` (dialogue menu, HUD, message box, console, journal and other menus): vector pieces and text-field layouts | interface pieces of the illustrations, where an image shows them |
| `interface/exported/*.dds` (keyboard and mouse icons) | key prompts, where an image shows them |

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
and reference positions, object bounds, flags, enable parents, factions, FormIDs, and the castle's map marker (name,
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
