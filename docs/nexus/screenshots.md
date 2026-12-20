# Screenshots

## 1. Gallery order and captions

Images 1920x1080 (16:9). Until the in-game shots are taken, the gallery is made of the images below, in this order. `banner.png` is for the GitHub README only, not for Nexus.

| # | File (`docs/images/`) | Caption |
|---|---|---|
| 1 | `nexus-cover.png` (main image) | "Dracula's Castle Fix: ten bug fixes for ayrasci's Dracula's Castle." |
| 2 | `fixes-overview.png` | "The ten fixes at a glance." |
| 3 | `illustration-familiar-dismiss.png` | "Illustration: “Wait for me at the castle” sends home the familiar you are talking to." |
| 4 | `familiar-alias.png` | "One follower slot for four familiars: why Scourge would not leave, and what changed." |
| 5 | `portal-loop.png` | "The home script no longer replays the portal sound and teleport on every AI restart." |
| 6 | `illustration-guard-dialogue.png` | "Illustration: castle guards offer “Stay here for a bit.” again." |
| 7 | `castle-enemies-map.png` | "The five enemies that survived the Count's death now vanish with the others." |
| 8 | `residents-factions.png` | "Residents and your followers are now allies (partly a hypothesis)." |
| 9 | `music-leak-map.png` | "The organ no longer leaks the castle music into every dungeon." |
| 10 | `small-fixes.png` | "Illustration: Leo Belmont, the travel skull, Ichigato's loot and the paired zombies." |
| 11 | `existing-saves.png` | "Existing saves are repaired on every load." |
| 12 | `illustration-console-scourge.png` | "Illustration: one Scourge, two IDs — base NPC 2B85C2, placed reference 2B85C3." |

## 2. Illustration rule

Until the in-game shots exist, the illustrations are used, and **every illustration caption starts with "Illustration:"**: the files named `illustration-*.png`, and `small-fixes.png`, whose travel-skull row draws the game's message box. They are drawn from the game's own files and from the plugin's data, not in-game screenshots, and are never presented as tests: a fix is only tested by the protocol of `../FIXES.md`. Sources: `docs/images/CREDITS.md`.

An in-game shot replaces the illustration of the same subject in the gallery (and in the description's image URL), and its caption loses the "Illustration:" prefix. The diagrams that are not illustrations (`fixes-overview`, `familiar-alias`, `portal-loop`, `castle-enemies-map`, `residents-factions`, `music-leak-map`, `existing-saves`) stay: shots go before or next to them.

## 3. Shot list (in game, to do during the playthrough)

General settings: 1920x1080 or higher, same weather and time of day within a series. `tm` hides the HUD and menus for world shots (type it again to restore); `tfc` gives a free camera for framing (again to leave it). Keep the HUD for notification shots. Replace `xx` with the index of `DraculasCastle.esp`. Each shot follows the **Test** of the matching fix in `../FIXES.md`.

| Shot | Fix | Set-up and commands | Framing | Replaces |
|---|---|---|---|---|
| S1 (before/after) | 1 | Recruit Scourge ("Join me..."), then "Wait for me at the castle". *Before*: an unpatched save with Scourge followed through NFF's recruit (the dialogue acts on nothing). *After*: patched, same steps. Console: `prid xx2B85C3`, `getplayerteammate`, `getinfaction 5C84E`. | Dialogue menu with the line visible; then Scourge at the throne room (`tm`). | `illustration-familiar-dismiss.png` |
| S2 | 1 | With NFF: talk to Scourge, "Hey pup, want to come along?" absent; while he follows, no "Add to Framework (Import)". | Dialogue menu, HUD on. | none, added after `familiar-alias.png` |
| S3 | 1 | Notification for a familiar managed by another framework ("This companion is managed by another follower framework: dismiss it there."). | HUD on, bottom-left notification visible. | none, optional |
| S4 | 2 | Scourge at home in the throne room; `prid xx2B85C3`, `evp` five times, or a fight nearby. Record a short clip, take a still of the quiet throne room. "After" only (a portal-sound before needs the unpatched save). | Wide shot of the throne room, `tm`. | none, supports `portal-loop.png` |
| S5 | 3 | Recruit Scourge, then Pazuzu. Console: `prid xx2B85C3`, `getplayerteammate` = 0. | Console output with the ID, then Scourge back home. | none, optional |
| S6 (before/after) | 4 | Castle gate: recruit a guard, dialogue with "Stay here for a bit." then "Let's go". *Before*: unpatched save, the line is missing. Dismiss far away, come back: `prid xx299D48`, `getdistance xx20C429` below 1024. | Dialogue menu showing the line; then the guard at its post (`tm`). | `illustration-guard-dialogue.png` |
| S7 | 5 | After the Count's death: both towers and the spider cave (cells `aaaHO20CastleTower5`, `aaaHO20CastleTower3`, `aaaHO20CastleSpiderCave`). | Tower interior empty, cave with spiders only, `tm`. One shot per place. | none, supports `castle-enemies-map.png` |
| S8 | 6 | Castle hall with a follower: hit Norman once with a weak spell. Residents do not turn on the party. | Wide shot of the hall, party and residents calm, `tm`. | none, supports `residents-factions.png` |
| S9 (before/after) | 7 | Play the organ, stop it, leave the castle, enter any dungeon: its own music plays. *Before*: unpatched save, the castle music in a dungeon (a screenshot cannot show music: take the dungeon entrance and name the track in the caption, or skip). | Dungeon entrance, `tm`. | none, supports `music-leak-map.png` |
| S10 | 8 | Leo: "Join me, I could use a mind like yours.", then "Head back and wait for me at the castle". `getplayerteammate` = 0. | Dialogue, then Leo at the castle. | none, supports `small-fixes.png` |
| S11 | maintenance | Load a pre-patch save with the patch added: `sqv DCF_MaintenanceQuest` (Player alias filled). | Console output, HUD on. | none, supports `existing-saves.png` |
| S12 | 10 | `prid xx2B85C3` then `getdisabled`, and `help scourge` showing 2B85C2. | Console only. | `illustration-console-scourge.png` |

Before/after pairs only where an unpatched save makes it possible (S1, S6, S9); everywhere else, "after" only. A "before" is never faked: no unpatched save, no "before".
