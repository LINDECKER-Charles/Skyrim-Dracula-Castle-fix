# Image credits

The images of this folder are **renders, not in-game screenshots**. [`tools/visuals/`](../../tools/visuals/README.md)
reads an installed copy of **The Elder Scrolls V: Skyrim Special Edition** and of **Dracula's Castle** by ayrasci on the
maintainer's machine, assembles places of the castle in Blender at the positions `DraculasCastle.esp` and this patch's
`DraculasCastleFix.esp` set, and lays the captions over them. Each image says so in a corner. They show where a fix applies.

No file of the game or of Dracula's Castle is in this repository, not even in extracted or converted form: the tools
copy what they need into the gitignored `work/` folder, and only the rendered images are versioned. The mod archive
contains none of these images.

| File | Size | Content |
|---|---|---|
| `banner.jpg` | 1280x400 | the castle by night across from the docks of Solitude, title |
| `nexus-cover.jpg` | 1920x1080 | the same place, title |
| `nexus-header.jpg` | 1300x372 | the same place, no title |
| `fixes-overview.jpg` | 1920x1080 | one view of the castle for each of the first ten fixes |
| `scourge-dismissal.jpg` | 1920x1080 | Scourge in the throne room, behind the game's dialogue menu with the topics the patched plugin offers |
| `throne-room.jpg` | 1920x1080 | the throne room, Scourge at home |
| `pazuzu.jpg` | 1920x1080 | Pazuzu in the alchemy and enchanting room |
| `castle-guards.jpg` | 1920x1080 | the two friendly guards at the castle's gate, behind the dialogue menu of one who follows you |
| `count.jpg` | 1920x1080 | the Count in his quarters |
| `spider-cave.jpg` | 1920x1080 | the spider cave after the Count's death, as the original plugin places it and as the patched one does |
| `great-hall.jpg` | 1920x1080 | the great hall |
| `organ.jpg` | 1920x1080 | the organ of the great hall |
| `travel-skull.jpg` | 1920x1080 | the travel skull, between the entrance and the great hall |
| `scourge.jpg` | 1920x1080 | Scourge, with his two IDs |
| `entrance.jpg` | 1920x1080 | the entrance of the castle |
| `emblem.png` | 900x900 | the emblem of the patch, transparent background |

State of the story shown: the Count is dead and the castle stands near Solitude, except in `count.jpg`. The castle
workers are switched off, as the switch by the front door does: `great-hall.jpg` shows the residents' hall without them.
In `spider-cave.jpg` the "before" half is the placement of the original plugin; the cave's spiders, which the patch
keeps, are out of frame.

**What differs from the game.** The renderer is Blender's Cycles, not the game's engine: light bounces, materials are
approximated, and there are no particles, animated effects or weather. The night sky, the mist, the far relief and some
fill lights are added; the lights the castle's author placed are kept, at an adjusted strength. Actors hold the first
frame of their idle animation.

## Dracula's Castle (ayrasci and thedarkone1047)

[Dracula's Castle](https://www.nexusmods.com/skyrimspecialedition/mods/53976) v2b: the architecture, furniture,
creatures and layout the images show are the mod's. Its author writes that most of its assets "belong to Bethesda,
Konami or modders resources", many of them retextured or altered: the original page credits each resource, and that
credit list applies to what these images show.

The original page credits these authors for its visual resources. The images may show the work of any of them:

- Konami, Zardalu and thedarkone1047 (Dark Lord's Fortress), Zardalu (Vampire Castle), OldSaltyCroc (Dawnguard Castle
  Floor), badgremlin, InsanitySorrow, Mihail (Rustic Weapons Pack, Necromaster Robes, Enemy Bats, Foglings), LWatson95
  (Liam's Clutter Resource), Oaristys (Modder's Resource Pack), Elianora (Extra Resources);
- Prometheus (Beast Skeletons), bfadragon (Resource extra food), Blary, jet4571 (Jets Resources), Stoverjm (Open Books
  Library), Runspect (Resources for modders), Ochinsama (Witch Hat), JadeRoyale (Pottery Recolor), BrettM (FPI Experiment
  Pack 1), Leodoidao, mmccarthy4 (The DoomStryke);
- Deserter X, dianka33, Hanaisse and docteure (DX Staff of Necromancy), cryptoporus (Kinoko Headgear), MyFirstPony
  (Spriggan Mask), ARYANtheAG (Beast Masks of Skyrim), ghosu (Helmets Bone Shield and Staff), Vicn (Creature Pack),
  dogtown1 (Skyrim Monster Mod), Skinnytecboy (Be a Skeleton Ghost Pirate), Misuzu (MSZ Goods), DeadMerc0610
  (Darksiders 2 Death mask);
- BurntBiscuit and Tyf-E (HD Jack of Blades Armour), MoicoM (Guy Fawkes Mask), Gendundrup (Nexus Creature Resource),
  XvomTheMad (The Spider's Leg), Neighgoth (Draugr Cat Resource), Kelretu (Modders Resources), opusGlass (Cannibal
  Draugrs), jerminator (Skeleton Textures), PraedythXVI (Unique Skulls HD), Aipex8 (Fangs and Eyes), patobek (Crimson
  Ranger Armor).

File names tell the origin of some subjects: the exterior is the mod's `castlevania` kit, the Count wears Mihail's
Necromaster Robes, and the organ is `strotiorgan` (Stroti). Pazuzu is a recoloured creature of Dawnguard.

The author allows patches that require the mod ("Feel free to make patches that require this file."). That sentence
covers the patch, not pictures of the mod. The images are here to show where the fixes apply, on a page that requires
and links the original; they will be changed or removed if ayrasci, or the author of a resource they show, asks for it.

## Skyrim Special Edition (ZeniMax Media / Bethesda Softworks)

| Game file | Used for |
|---|---|
| `Skyrim - Meshes*.bsa`, `Skyrim - Textures*.bsa`, `Skyrim - Animations.bsa`, `Dawnguard.bsa`, `HearthFires.bsa`, `Dragonborn.bsa` | the vanilla meshes, textures, skeletons and idle animations the castle's cells place |
| `Skyrim.esm` and the other masters of `DraculasCastle.esp` | placed references, landscape, heightmap of the far relief |
| `textures/sky/masser_full.dds` | the moon |
| `interface/fonts_en.swf`: Futura Condensed and Futura Condensed Light | all the text |
| `interface/dialoguemenu.swf`, `interface/fontconfig.txt` | the dialogue menu of `scourge-dismissal` and `castle-guards` |
| `interface/exported/hudmenu_i2e2.dds` | glow line under the titles |

Skyrim, The Elder Scrolls and Bethesda are trademarks of ZeniMax Media Inc. and its affiliates. This project is not
affiliated with them, nor with Konami; none of their logos appears in any image.

**Typefaces.** Futura Condensed and Futura Condensed Light are third-party typefaces embedded in the game's interface.
The text is rasterized from the glyph outlines found in the game's font movies; no font file, outline or glyph data is
stored in this repository.

**Emblem.** The bat in a cogwheel is a render made by [`emblem.py`](../../tools/visuals/emblem.py): the bat is the one of
Dracula's Castle, a resource by Mihail (Enemy Bats), read from the installed mod and recast in metal; the cogwheel and its
foot were modelled for this patch. The mesh is not stored in this repository. It is not a logo of Dracula's Castle.

## Colours

BEFORE and AFTER are the vermillion and bluish green of the **Okabe-Ito** colour-blind-safe palette (Masataka Okabe
and Kei Ito), a public palette not covered by any license; they are always paired with ✗ / ✓ and the words BEFORE /
WITH THE FIX.

## License

The generator (`tools/visuals/`) is under the repository's [GPL-3.0-or-later license](../../LICENSE), like the rest of
it. The images are **not**: they show content of Skyrim Special Edition, which belongs to ZeniMax Media / Bethesda
Softworks, and of Dracula's Castle, which belongs to ayrasci and to the authors of the resources the mod credits. Do not
reuse them outside this patch's pages.
