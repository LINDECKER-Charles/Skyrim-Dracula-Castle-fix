<p align="center"><img src="docs/images/banner.jpg" alt="Dracula's Castle Fix: bug fixes for ayrasci's Dracula's Castle" width="100%"></p>

# Dracula's Castle Fix

**English** | [Français](README.fr.md)

[![CI](https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/actions/workflows/ci.yml/badge.svg)](https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/actions/workflows/ci.yml)
[![CodeQL](https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/actions/workflows/codeql.yml/badge.svg)](https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/actions/workflows/codeql.yml)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue.svg)](LICENSE)

A patch for [Dracula's Castle](https://www.nexusmods.com/skyrimspecialedition/mods/53976) by ayrasci (v2b), for Skyrim
Special Edition and Anniversary Edition. It fixes familiars that will not leave when dismissed, constant portal noise,
castle guards that cannot wait, enemies respawning in the player home, followers fighting the residents or stuck under
the entrance bridge, castle music leaking into every dungeon, cut by fights or missing in some rooms, a front door that
asks for a key, Leo's quest that does not advance or never leaves the journal, and a few script bugs. It ships an
ESL-flagged `DraculasCastleFix.esp` that requires `DraculasCastle.esp`, plus recompiled Papyrus scripts. No asset of the
original mod is redistributed.

Download it from [Nexus Mods](https://www.nexusmods.com/skyrimspecialedition/mods/204680), or take
`DraculasCastleFix-<version>.zip` (and `SHA256SUMS.txt`) from the
[releases](https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/releases).

## Features

- Every fix is documented, with its cause, its evidence and its in-game test: see [docs/FIXES.md](docs/FIXES.md).
- Works on a save in progress: a maintenance quest repairs the state the original scripts leaked, on every load.
- No SKSE needed. With SkyUI, the *Dracula's Castle Fix* menu (MCM) has options to lock the front door again, to move
  Leo's finished quest to the completed ones, to turn its "Track Leo" objective off and to keep the enemies of Transylvania
  after the Count's death.
- Works with or without Nether's Follower Framework (NFF).
  It is detected softly at runtime: there is no master on it.
- Works with or without [Transylvania Start](https://www.nexusmods.com/skyrimspecialedition/mods/205248), in any order.
- Works with [Enhanced Solitude SSE](https://www.nexusmods.com/skyrimspecialedition/mods/27816) and
  [Enhanced Solitude Docks](https://www.nexusmods.com/skyrimspecialedition/mods/28349), through an optional plugin of the
  installer: the shore of Solitude is theirs again once the castle has moved.
- USSEP compatible: the main plugin changes no vanilla faction or record.
- ESL-flagged plugin with a 1.70 header: Skyrim SE 1.5.97, 1.6.x / AE and 1.7.x. Its new records sit in the
  `0x800`-`0xFFF` range every runtime reads.

## What it fixes

![Illustration: the first ten fixes at a glance.](docs/images/fixes-overview.jpg)
*Illustration: the first ten fixes at a glance.*

"Confirmed" means the cause is established from the plugin data or the scripts. "Hypothesis" is a plausible contributor
that the data alone does not establish.

- [A familiar will not leave when dismissed](docs/FIXES.md#1-a-familiar-will-not-leave-when-dismissed): the dismissal
  acted on a shared alias, not on the pet spoken to. Confirmed.
- [Constant portal noise around a familiar](docs/FIXES.md#2-constant-portal-noise-around-a-familiar): the home package
  teleported on every restart. Cause confirmed; that it is the noise heard in game is likely.
- [A second familiar silently replaces the first](docs/FIXES.md#3-a-second-familiar-silently-replaces-the-first).
  Confirmed.
- [Castle guards cannot wait and never go home](docs/FIXES.md#4-castle-guards-cannot-wait-and-never-go-home): a dialogue
  condition tests the wrong race, and the guards' own script never ran. Confirmed.
- [Enemies keep coming back in the player home](docs/FIXES.md#5-enemies-keep-coming-back-in-the-player-home): five
  hostile references missed the Count's-death enable parent, the game turns others back on after a few days, and those of
  Transylvania never left. Confirmed.
- [Followers fight the castle residents](docs/FIXES.md#6-followers-fight-the-castle-residents): factions, Norman and the
  Bone Guard summon. **Partly a hypothesis**: the individual causes are confirmed, but the data alone does not
  establish that together they are what was seen.
- [Castle music in every dungeon, or no music at all](docs/FIXES.md#7-castle-music-in-every-dungeon-or-no-music-at-all):
  the organ script never popped its music pushes, fights cut the castle music, some rooms stayed silent, and the walkways
  between the towers played Skyrim's own. Confirmed; for the silent rooms, that it is the silence heard in game is likely.
- [Leo Belmont: dismiss on an empty follower slot](docs/FIXES.md#8-leo-belmont-dismiss-on-an-empty-follower-slot).
  Confirmed.
- [Smaller script fixes](docs/FIXES.md#9-smaller-script-fixes): travel skull menu, Ichi loot, zombies. Confirmed.
- ["Two references" for the skeleton dog](docs/FIXES.md#10-two-references-for-the-skeleton-dog): explained, not a bug
  (see [Existing saves](#existing-saves)).
- [Followers stuck under the entrance bridge](docs/FIXES.md#11-followers-stuck-under-the-entrance-bridge): the ground
  below is walkable for the game, but too low to stand in. Cause confirmed; how they get there is a hypothesis.
- [The front door asks for a key](docs/FIXES.md#12-the-front-door-asks-for-a-key): no key is needed, a chain next to it
  opens it. It is now unlocked by default. Confirmed.
- [Finding Ichigato does not advance the quest](docs/FIXES.md#13-finding-ichigato-does-not-advance-the-quest): loot menus
  take his badge without activating the body. Confirmed.
- [The statue of Nocturnal goes through the ceiling with Daedric Shrines](docs/FIXES.md#14-the-statue-of-nocturnal-goes-through-the-ceiling-with-daedric-shrines).
  Confirmed.
- [Residents lean inside the wall](docs/FIXES.md#15-residents-lean-inside-the-wall): the two places where they lean, in
  the entrance hall, are too close to it. Confirmed.
- [Leo's quest never leaves the active quests](docs/FIXES.md#16-leos-quest-never-leaves-the-active-quests): nothing ever
  completes it. Two options do it, or only hide its objective. Confirmed.

**Enhanced Solitude**

- **The castle and Enhanced Solitude share a shore.** The castle leaves for Transylvania, its changes to the paths of the
  NPCs do not, and the Docks build a farm on its site. An optional plugin gives each its turn. Confirmed.

## Installation

1. Install the archive as a new mod.
2. Place the mod **below** "Dracula's Castle" in the left pane, so it has the higher priority and its scripts win the
   conflict.
3. Enable `DraculasCastleFix.esp` and load it right after `DraculasCastle.esp`, before the mods that change the Tamriel
   worldspace itself (water, landscape): it carries that record and the four cells of the castle's shore near Solitude,
   unchanged from `DraculasCastle.esp`.

MO2 and Vortex open a small installer. Its second page offers an optional plugin for Enhanced Solitude SSE and one for
Enhanced Solitude Docks, already selected when the mod is active. Leave *None* if you use neither: the game does not
start when the mod is missing. Load the optional plugin right after the last of `DraculasCastle.esp` and that mod,
before the mods that change the water, the terrain or the Tamriel worldspace itself. If you add one of these mods later,
install the archive again.

With Vortex, the fix must overwrite Dracula's Castle's scripts: add a "load after" rule on Dracula's Castle.

## Existing saves

![Illustration: the entrance of the castle. Existing saves are repaired on every load.](docs/images/entrance.jpg)
*Illustration: the entrance of the castle. Existing saves are repaired on every load.*

The patch can be added mid-game. On every load, a maintenance quest:

- purges the leaked castle music once you are outside the castle;
- clears stale familiar teammate flags and removes familiars from foreign recruit factions;
- disables the stray copies of the castle guards left in the author's test cell;
- catches up Leo's quest when you already carry Ichigato's badge;
- sends the enemies away from a finished castle, inside and in Transylvania, whenever the patch was installed.

### Repairing the skeleton dog Scourge

![Illustration: one Scourge, two IDs: base NPC 2B85C2, placed reference 2B85C3.](docs/images/scourge.jpg)
*Illustration: one Scourge, two IDs: base NPC 2B85C2, placed reference 2B85C3.*

For a save where Scourge was stuck, or disabled from the console. Replace `xx` with `DraculasCastle.esp`'s index (MO2
Plugins tab, *Mod Index* column).

1. Find out who holds him: `prid xx2B85C3`, then `getinfaction 5C84E` (1: a framework treats him as a follower),
   `getplayerteammate` (1: teammate flag still set) and `sqv HO20_CastleWorkerDialogue` (the `Animal` alias: empty
   means the castle does not hold him). If NFF manages him, dismiss him in NFF (MCM or hotkey): the castle's
   "Wait for me at the castle" now only shows a notification for a pet another framework manages, by design.
2. Open the console and run `prid xx2B85C3`, then `getdisabled`. A result of 1 means he was disabled from the console:
   run `enable`.
3. Run `setplayerteammate 0`, then `evp`. He returns to the throne room on his own. If he still follows, talk to him
   and choose "Wait for me at the castle".

`2B85C2` is his base NPC, the "neighbouring reference" that `help scourge` prints and that `prid` refuses. There is
exactly one Scourge in the game, `2B85C3`: see [FIXES.md section 10](docs/FIXES.md#10-two-references-for-the-skeleton-dog).

If an enemy still attacks after the Count's death, outside the spider cave: open the console, click on it and report the ID
shown at the top. What should be gone is listed in
[FIXES.md section 5](docs/FIXES.md#5-enemies-keep-coming-back-in-the-player-home).

## Testing

First check that the patch is loaded: in MO2's *Conflicts* tab, "Dracula's Castle Fix" wins the `HO20_*.pex` files of
Dracula's Castle; in game, `sqv DCF_MaintenanceQuest` shows the quest running with its `Player` alias filled. Without
that, a failed test says nothing about the fixes.

On Skyrim SE 1.7.104 the patch loads, its maintenance quest runs and the Papyrus log shows no error from its scripts.
Nearly every fix in [docs/FIXES.md](docs/FIXES.md) ends with a **Test** protocol to follow in game.

Report a problem with the
[issue template](https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/issues/new/choose), and attach your
Papyrus log. To enable it, set this in `SkyrimCustom.ini`:

```ini
[Papyrus]
bEnableLogging=1
```

## Limitations

- Enhanced Solitude Docks: while the castle is at Solitude, the house that a quest of that mod repairs stands partly in the
  northern tower.
- No "never resets" encounter zone: vendors restock and the spider cave refills, as designed.
- The spiders of the spider cave stay after the quest: the author keeps them on purpose.
- Leo's `PotentialFollowerFaction` is unchanged: no foreign recruit line was found for him.
- The castle music has priority over the combat music: short vanilla cues (discovery, reward) triggered inside the castle
  may play once you leave it.
- The patch targets Dracula's Castle **v2b** only. The build fails loudly if the data differs.

## Images

The pictures of this repository are renders, not in-game screenshots: the castle and its residents, assembled in Blender from the files of the game and of Dracula's Castle and the positions the plugins set.
Sources and credits: [docs/images/CREDITS.md](docs/images/CREDITS.md). The texts of the Nexus page (description,
captions, shot list) are in [docs/nexus/](docs/nexus/).

## Building from source

The plugin is generated, never edited by hand: a C# console app reads `DraculasCastle.esp`, writes the patch, verifies
it, and only then publishes it to `dist/`.

Requirements: Windows, the .NET 10 SDK, a Mod Organizer 2 instance with Dracula's Castle installed, and the Creation
Kit's Papyrus compiler plus `Data\Scripts.zip` for the Papyrus sources.

```sh
dotnet run --project src/DraculasCastleFix -- env      # detected environment
dotnet run --project src/DraculasCastleFix -- stage    # copy the original plugin and the vanilla sources into work/
dotnet run --project src/DraculasCastleFix -- build    # patch ESP and compiled scripts into dist/
dotnet run --project src/DraculasCastleFix -- verify   # checks on the generated plugins
dotnet run --project src/DraculasCastleFix -- compatibility  # optional plugins only: generation and checks
dotnet run --project src/DraculasCastleFix -- deploy   # copy into the MO2 mods folder (not enabled)
dotnet run --project src/DraculasCastleFix -- package  # DraculasCastleFix-<version>.zip and SHA256SUMS.txt
dotnet run --project src/DraculasCastleFix -- version  # print the patch version
dotnet test
```

`verify` checks the ESL flag, the header version, the masters, the ESL FormID range of new records, the absence of ITM
records, that each override changes only the fields its fix declares, that the optional plugins break no navmesh link, and
reports the MO2 load order. The optional plugins need the mod they are made for, in MO2 or in `work/compatibility/`.

`deploy` copies to the MO2 mods folder without enabling anything. Outside the repository the patcher only reads, with
that one exception.

To check a download, see [SECURITY.md](SECURITY.md#verify-a-release).

| Path | Content |
|---|---|
| `src/DraculasCastleFix/` | the patcher (C#): fixes, patching, verification, MO2 and game detection, deploy, packaging |
| `src/Papyrus/` | sources of the shipped scripts |
| `tests/DraculasCastleFix.Tests/` | unit tests, on synthetic plugins (no game data needed) |
| `dist/Dracula's Castle Fix/` | the mod folder: `DraculasCastleFix.esp`, `Scripts/*.pex`, `Scripts/Source/` |
| `dist/Compatibility/` | the optional plugins the installer offers, one folder each |
| `docs/FIXES.md` | every fix: cause, evidence, change, status and in-game test |
| `release/` | release notes script, Nexus Mods page checks and publisher |
| `.github/` | CI, CodeQL, issue and pull request templates, [contributing guide](.github/CONTRIBUTING.md), [changelog](.github/CHANGELOG.md) |

## Credits and license

- **ayrasci** (and thedarkone1047): [Dracula's Castle](https://www.nexusmods.com/skyrimspecialedition/mods/53976), the
  mod this patch is built for. The author's permission: "Feel free to make patches that require this file."
- The patch therefore requires `DraculasCastle.esp` and ships no other asset or plugin of the original mod.

The patcher (C#) and the new `DCF_*` scripts are free software under the
[GNU General Public License v3.0 or later](LICENSE).

The `HO20_*` scripts in `src/Papyrus/` and `Scripts/` are modified versions of ayrasci's scripts, some derived from
Bethesda's vanilla follower scripts. They are redistributed only as part of this patch, which requires the original mod,
under the author's patch permission. They remain the original authors' work; each file's header lists the changes.

Report a security issue privately: see [SECURITY.md](SECURITY.md).
