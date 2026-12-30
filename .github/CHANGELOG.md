# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.5.0] - Unreleased

### Added

- Compatibility with [Enhanced Solitude SSE](https://www.nexusmods.com/skyrimspecialedition/mods/27816) (2.8b and 3.1): an optional plugin of the installer repairs the paths
  of the NPCs where both mods change them.
- Compatibility with [Enhanced Solitude Docks](https://www.nexusmods.com/skyrimspecialedition/mods/28349) (3.6.0): another optional plugin does the same, joins the grounds of
  the two mods, and takes the farm and the shanty town away while the castle stands on their site. They come back when
  the castle moves to Transylvania.
- With either plugin, NPCs walk again on the shore of Solitude once the castle has left it, and none walks into the castle
  while it is there. Both work with the add-on Transylvania Start.

### Changed

- The installer has a second page, *Compatibility patches*: none, or the plugin made for one of these two mods. The right
  one is already selected when the mod is active.

## [1.4.0] - 2026-12-27

### Fixed

- No enemy attacks in a finished castle any more. The game turned some of them back on in the great hall after a few
  days away, against the original's own setting: each of the 143 enemies now leaves by itself if it shows up when it
  should be gone.
- The 53 enemies around the castle in Transylvania leave with the Count: the original never removed them.
- It does not matter when the patch is installed, before or after the Count's death, with or without the add-on
  Transylvania Start.

### Added

- *Keep the enemies of Transylvania*, in the SkyUI menu (MCM, optional) or with the global
  `DCF_TransylvaniaEnemiesStay`, off by default: keeps them after the Count's death, as in the original mod.

## [1.3.1] - 2026-12-25

### Fixed

- The installer names HexAnti as the author of the mod. The installed files are unchanged.

## [1.3.0] - 2026-12-25

### Added

- An installer for MO2 and Vortex: the banner of the mod and a single "Thanks" option, ticked and locked. The installed
  files are unchanged.

## [1.2.0] - 2026-12-25

### Fixed

- Castle music: it starts at once in the rooms entered from outside, such as the Portal Tower, instead of waiting for the
  previous music to end, which could keep them silent for up to three and a half minutes.
- The castle music also plays on the walkways between the towers, instead of Skyrim's own.
- Residents leaning against the walls of the entrance hall no longer stand partly inside them.
- Telling Leo to wait no longer shows the objective "Find Leo's Friend" again once his quest is completed.

### Added

- *Move Leo's quest to completed*, in the SkyUI menu (MCM, optional) or with the global `DCF_LeoStoryCompleted`, off by
  default: once its story is over, files "A Horrible Night to Have a Curse" with the completed quests and keeps only
  "Track Leo", under Miscellaneous. It cannot be undone.
- *Track Leo*, in the SkyUI menu or with the global `DCF_LeoTrackerHidden`, on by default: turns that objective and its
  marker off, or back on.

## [1.1.0] - 2026-12-25

### Fixed

- Castle music plays again inside the castle: version 1.0.0 muted it when entering the great hall and on every load.
  It now also keeps playing during fights, and still never leaves the castle.
- Followers no longer stay stuck under the entrance bridge: its low part is closed to them, and a follower who still ends
  up there is brought back to the end of the bridge.
- The front door of the castle is unlocked by default: it asked for a key although a chain next to it opens it.
- Leo's quest advances when Ichigato's badge is taken, including through loot menus such as QuickLoot; saves where the
  player already carries the badge are caught up on load.
- With Daedric Shrines - All in One, the statue of Nocturnal in the great hall stands on its altar instead of going
  through the ceiling.

### Added

- *Lock the front door*, in the SkyUI menu (MCM, optional) or with the global `DCF_FrontDoorLocked`: brings back the
  original locked door.

## [1.0.0] - 2026-12-23

### Fixed

Cause, evidence and test protocol of each fix:
[docs/FIXES.md](https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/blob/main/docs/FIXES.md).

- "Wait for me at the castle" dismisses the familiar spoken to, even when the castle's follower slot is empty or held
  by another familiar; a familiar managed by another follower framework is left to it, with a notification.
- A dismissed familiar loses its teammate flag and is sent home once; its home script no longer plays the portal sound
  and teleports on every package restart.
- Recruiting a second familiar sends the first one home instead of leaving it following, unreachable by dialogue.
- Scourge, Pazuzu and the castle guards are no longer offered other frameworks' animal recruit or Import.
- Castle guards: "Stay here for a bit." is offered again, and a dismissed guard returns to its post.
- Five hostile actors inside the castle (two towers, two "Castle Guard" giants of the spider cave) now disappear with
  the Count like the rest of the castle's enemies.
- Residents are allied with the player's followers; Norman and the residents' conjured Bone Guard join the residents'
  factions.
- The organ no longer mutes every cell of the game nor leaks the castle music into every dungeon.
- Leo Belmont: dismissing him with an empty follower slot no longer fails silently.
- Travel skull: "Back" in the city menu reopens the travel menu.
- Ichigato's loot no longer resets its quest stage on every activation.
- Paired zombies only join a real fight.
- Stray copies of the castle guards and two spiders in the author's test cell are disabled.

### Added

- `DCF_MaintenanceQuest`: on every game load, repairs the state the original scripts left in existing saves (castle
  music, organ silence, familiars' teammate flags and recruit factions, test-cell guards).

[1.4.0]: https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/releases/tag/v1.4.0
[1.3.1]: https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/releases/tag/v1.3.1
[1.3.0]: https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/releases/tag/v1.3.0
[1.2.0]: https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/releases/tag/v1.2.0
[1.1.0]: https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/releases/tag/v1.1.0
[1.0.0]: https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/releases/tag/v1.0.0
