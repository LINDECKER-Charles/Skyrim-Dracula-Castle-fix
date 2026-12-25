# Screenshots

## 1. Gallery order and captions

Images 1920x1080 (16:9). The gallery is made of the images below, in this order. `banner.jpg` is for the GitHub README only, not for Nexus. `nexus-header.jpg` (1300x372) goes in the *Header* field, not in the gallery.

| # | File (`docs/images/`) | Caption |
|---|---|---|
| 1 | `nexus-cover.jpg` (main image) | "Dracula's Castle Fix: bug fixes for ayrasci's Dracula's Castle." |
| 2 | `fixes-overview.jpg` | "Illustration: the first ten fixes at a glance." |
| 3 | `scourge-dismissal.jpg` | "Illustration: “Wait for me at the castle” now sends home the familiar you are talking to." |
| 4 | `throne-room.jpg` | "Illustration: the throne room. Back home, a familiar no longer replays the portal on every AI restart." |
| 5 | `pazuzu.jpg` | "Illustration: Pazuzu. Recruiting him while Scourge follows you now sends Scourge home first." |
| 6 | `castle-guards.jpg` | "Illustration: the castle guards offer “Stay here for a bit.” again." |
| 7 | `count.jpg` | "Illustration: the Count in his quarters. His death clears the castle of its enemies." |
| 8 | `spider-cave.jpg` | "Illustration: the spider cave after the Count's death, before and with the fix (its spiders, kept on purpose, are out of frame)." |
| 9 | `great-hall.jpg` | "Illustration: the great hall. Its residents and your followers are now allies (partly a hypothesis)." |
| 10 | `organ.jpg` | "Illustration: the organ no longer leaks the castle music into every dungeon." |
| 11 | `travel-skull.jpg` | "Illustration: the travel skull, whose “Back” button reopens the travel menu." |
| 12 | `scourge.jpg` | "Illustration: one Scourge, two IDs: base NPC 2B85C2, placed reference 2B85C3." |
| 13 | `entrance.jpg` | "Illustration: the entrance of the castle. Existing saves are repaired on every load." |

## 2. Illustration rule

The gallery uses renders of the castle, and **every caption starts with "Illustration:"** (the cover excepted: it says so in its corner, like all of them). They are assembled in Blender from the meshes and textures of the game and of Dracula's Castle, at the positions `DraculasCastle.esp` and the patch set. They show where a fix applies. Sources and credits: `docs/images/CREDITS.md`.

An in-game shot replaces the render of the same subject in the gallery (and in the description's image URL), and its caption loses the "Illustration:" prefix.

## 3. Shot list (in game)

General settings: 1920x1080 or higher, same weather and time of day within a series. `tm` hides the HUD and menus for world shots (type it again to restore); `tfc` gives a free camera for framing (again to leave it). Keep the HUD for notification shots. Replace `xx` with the index of `DraculasCastle.esp`. Each shot follows the **Test** of the matching fix in `../FIXES.md`.

| Shot | Fix | Set-up and commands | Framing | Replaces |
|---|---|---|---|---|
| S1 (before/after) | 1 | Recruit Scourge ("Join me..."), then "Wait for me at the castle". *Before*: an unpatched save with Scourge followed through NFF's recruit (the dialogue acts on nothing). *After*: patched, same steps. Console: `prid xx2B85C3`, `getplayerteammate`, `getinfaction 5C84E`. | Dialogue menu with the line visible; then Scourge at the throne room (`tm`). | `scourge-dismissal.jpg` |
| S2 | 1 | With NFF: talk to Scourge, "Hey pup, want to come along?" absent; while he follows, no "Add to Framework (Import)". | Dialogue menu, HUD on. | none, added after `scourge-dismissal.jpg` |
| S3 | 1 | Notification for a familiar managed by another framework ("This companion is managed by another follower framework: dismiss it there."). | HUD on, bottom-left notification visible. | none, optional |
| S4 | 2 | Scourge at home in the throne room; `prid xx2B85C3`, `evp` five times, or a fight nearby. Record a short clip, take a still of the quiet throne room. "After" only (a portal-sound before needs the unpatched save). | Wide shot of the throne room, `tm`. | `throne-room.jpg` |
| S5 | 3 | Recruit Scourge, then Pazuzu. Console: `prid xx2B85C3`, `getplayerteammate` = 0. | Console output with the ID, then Scourge back home. | `pazuzu.jpg` |
| S6 (before/after) | 4 | Castle gate: recruit a guard, dialogue with "Stay here for a bit." then "Let's go". *Before*: unpatched save, the line is missing. Dismiss far away, come back: `prid xx299D48`, `getdistance xx20C429` below 1024. | Dialogue menu showing the line; then the guard at its post (`tm`). | `castle-guards.jpg` |
| S7 | 5 | After the Count's death: both towers and the spider cave (cells `aaaHO20CastleTower5`, `aaaHO20CastleTower3`, `aaaHO20CastleSpiderCave`). | Tower interior empty, cave with spiders only, `tm`. One shot per place. | `spider-cave.jpg` |
| S8 | 6 | Castle hall with a follower: hit Norman once with a weak spell. Residents do not turn on the party. | Wide shot of the hall, party and residents calm, `tm`. | `great-hall.jpg` |
| S9 (before/after) | 7 | Play the organ, stop it, leave the castle, enter any dungeon: its own music plays. *Before*: unpatched save, the castle music in a dungeon (a screenshot cannot show music: take the dungeon entrance and name the track in the caption, or skip). | Dungeon entrance, `tm`. | `organ.jpg` |
| S10 | 8 | Leo: "Join me, I could use a mind like yours.", then "Head back and wait for me at the castle". `getplayerteammate` = 0. | Dialogue, then Leo at the castle. | none, optional |
| S11 | maintenance | Load a pre-patch save with the patch added: `sqv DCF_MaintenanceQuest` (Player alias filled). | Console output, HUD on. | `entrance.jpg` |
| S12 | 10 | `prid xx2B85C3` then `getdisabled`, and `help scourge` showing 2B85C2. | Console only. | `scourge.jpg` |

Before/after pairs only where an unpatched save makes it possible (S1, S6, S9); everywhere else, "after" only. A "before" is never faked: no unpatched save, no "before".
