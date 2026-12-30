# Fixes

**English** | [Français](FIXES.fr.md)

Every fix of Dracula's Castle Fix, for Dracula's Castle **v2b** (Nexus 53976). Each entry gives the symptom, the root
cause and its evidence, what the patch changes, a status, and how to test it in game.

- **Confirmed**: the cause is established from the plugin data or the scripts, and the change removes it.
- **Hypothesis**: a plausible contributor that the data alone does not establish; the change is harmless if the cause
  lies elsewhere.

FormIDs are written without their load-order prefix: `xx2B85C3` means `2B85C3` with the two-digit index of
`DraculasCastle.esp` (MO2 shows it in the *Mod Index* column of the Plugins tab). Console commands that change a
reference start with `prid xx<ref>`.

| # | Symptom | Where | Status |
|---|---|---|---|
| [1](#1-a-familiar-will-not-leave-when-dismissed) | A familiar (Scourge) will not leave when dismissed | scripts + ESP | Confirmed |
| [2](#2-constant-portal-noise-around-a-familiar) | Constant portal noise around a familiar | script | Confirmed cause, effect on the noise likely |
| [3](#3-a-second-familiar-silently-replaces-the-first) | A second familiar silently replaces the first | script | Confirmed |
| [4](#4-castle-guards-cannot-wait-and-never-go-home) | Castle guards cannot wait and never go home | ESP + script | Confirmed |
| [5](#5-enemies-keep-coming-back-in-the-player-home) | Enemies keep coming back in the player home, and around it | ESP + scripts | Confirmed |
| [6](#6-followers-fight-the-castle-residents) | Followers fight the castle residents | ESP + script | Partly hypothesis |
| [7](#7-castle-music-in-every-dungeon-or-no-music-at-all) | Castle music in every dungeon, or no music at all | ESP + scripts | Confirmed |
| [8](#8-leo-belmont-dismiss-on-an-empty-follower-slot) | Leo Belmont: dismiss on an empty follower slot | script | Confirmed |
| [9](#9-smaller-script-fixes) | Skull menu, Ichi loot, zombies | scripts | Confirmed |
| [10](#10-two-references-for-the-skeleton-dog) | "Two references" for the skeleton dog | ESP + docs | Explained |
| [11](#11-followers-stuck-under-the-entrance-bridge) | Followers stuck under the entrance bridge | ESP + script | Confirmed cause, how they get there is a hypothesis |
| [12](#12-the-front-door-asks-for-a-key) | The front door asks for a key | ESP + scripts | Confirmed |
| [13](#13-finding-ichigato-does-not-advance-the-quest) | Finding Ichigato does not advance the quest | scripts | Confirmed |
| [14](#14-the-statue-of-nocturnal-goes-through-the-ceiling-with-daedric-shrines) | The statue of Nocturnal goes through the ceiling with Daedric Shrines | ESP + script | Confirmed |
| [15](#15-residents-lean-inside-the-wall) | Residents lean inside the wall | ESP | Confirmed |
| [16](#16-leos-quest-never-leaves-the-active-quests) | Leo's quest never leaves the active quests | ESP + scripts | Confirmed |
| [17](#17-enhanced-solitude-on-the-site-of-the-castle) | Enhanced Solitude on the site of the castle | optional ESPs | Confirmed |

The maintenance quest `DCF_MaintenanceQuest` (new record, start-game enabled) repairs on every game load the state the
original scripts leaked into existing saves. It is described under the fixes it completes.

---

## 1. A familiar will not leave when dismissed

![Illustration: “Wait for me at the castle” now sends home the familiar you are talking to.](images/scourge-dismissal.jpg)
*Illustration: “Wait for me at the castle” now sends home the familiar you are talking to.*

**Symptom.** "Wait for me at the castle" answers as if it worked, and the skeleton dog keeps following.

**Cause (confirmed).**
- The castle's pet dialogue (`HO20_CF01/02/03` fragments) calls `HO20_CastleFollowerScript.DismissAnimal()`, which acts
  on the quest alias `Animal`, not on the actor spoken to.
- When the alias is empty, `None.IsDead() == False` is true in Papyrus: the dismissal message shows and nothing else
  happens.
- The alias is empty whenever the familiar follows through another system:
  - NFF's own animal recruit, "Hey pup, want to come along?", offered because Scourge and Pazuzu are in
    `PlayerPotentialAnimalFaction` [09A7B2] and are `ActorTypeAnimal`;
  - NFF's "[Add to Framework (Import)]", offered because the castle recruit sets the teammate flag and nothing ever
    clears it;
  - another familiar recruited after it (see [3](#3-a-second-familiar-silently-replaces-the-first)).
- The pet dismissal INFO is shown to anything in `CurrentFollowerFaction`, which NFF uses too, so the castle line is
  offered for a pet the castle does not hold.

**Changes.**
- `HO20_CastleFollowerScript`: new `DismissAnimalActor(Actor)`, called by `HO20_CF01/02/03` with the speaker.
  - A pet still managed by another framework is left to it. The castle alias is released if it held the pet, and a
    notification says where to dismiss it.
  - Otherwise: waiting state reset, combat alarm stopped, teammate flag cleared, alias cleared, then the pet is sent
    home by its own `HO20_PetHomeScript`.
  - `DismissAnimal()` is kept (the alias timer calls it) as a wrapper over the new function.
- ESP `familiar-recruit`: Scourge [2B85C2], Pazuzu [005D7C] and both friendly guards [299D45], [21B76D] leave
  `PlayerPotentialAnimalFaction`. The castle's "Join me" stays the only way to recruit them, as the author asks.
- Maintenance quest, on load, for each living familiar: removed from `PlayerPotentialAnimalFaction` and excluded from
  NFF's Import when NFF is installed (soft lookup, no master); its teammate flag is cleared when it is not in
  `CurrentFollowerFaction`, i.e. follows through no framework.

**Test.**
1. Recruit Scourge with "Join me…", then "Wait for me at the castle".
2. Expect one teleport with its sound, the dog back in the throne room, and on `prid xx2B85C3`:
   `getplayerteammate` = 0, `getinfaction 5C84E` = 0.
3. With NFF: talk to Scourge; "Hey pup, want to come along?" is no longer offered. While he follows, NFF offers no
   Import option.

---

## 2. Constant portal noise around a familiar

![Illustration: the throne room. Back home, a familiar no longer replays the portal on every AI restart.](images/throne-room.jpg)
*Illustration: the throne room. Back home, a familiar no longer replays the portal on every AI restart.*

**Symptom.** A familiar keeps playing the conjure-portal sound and snapping back into place.

**Cause (confirmed in the script; that it is the noise the user hears is likely).**
- `HO20_PetHomeScript`, attached to the NPC bases of Scourge, Pazuzu, Leo and the friendly guards, plays the portal
  sound and teleport effect, waits 2 s and moves the actor home **every time** its home package (re)starts.
- A sandbox package restarts after every fight, cell load, alias change or AI re-evaluation, and nothing checked whether
  the actor was following, already home, or already teleporting.
- Alternative source to rule out: Scourge uses the Dawnguard death-hound voice, which growls continuously while stuck in
  combat.

**Changes.** `HO20_PetHomeScript` (properties unchanged):
- teleports only an actor that is alive, not a teammate, not in `CurrentFollowerFaction`, and away from its home marker;
- ignores package restarts while a teleport is running;
- acts on the actor carrying the script (`Self`) instead of the reference stored in its property;
- exposes `SendHome()`, used by the dismissal.

**Test.** With Scourge at home in the throne room, start and end a fight nearby, or run `prid xx2B85C3` then `evp`
five times: no portal sound.

---

## 3. A second familiar silently replaces the first

![Illustration: Pazuzu. Recruiting him while Scourge follows you now sends Scourge home first.](images/pazuzu.jpg)
*Illustration: Pazuzu. Recruiting him while Scourge follows you now sends Scourge home first.*

**Cause (confirmed).** The castle has one `Animal` alias for its four familiars. Recruiting a second one forces the
alias onto it; the first keeps its teammate flag and follows with no castle dialogue to dismiss it.

**Change.** `HO20_CastleFollowerScript.SetAnimal` dismisses the familiar already in the alias (as in
[1](#1-a-familiar-will-not-leave-when-dismissed)) before taking the new one.

**Test.** Recruit Scourge, then Pazuzu: Scourge teleports home and `getplayerteammate` on `prid xx2B85C3` is 0.

---

## 4. Castle guards cannot wait and never go home

![Illustration: the castle guards offer “Stay here for a bit.” again.](images/castle-guards.jpg)
*Illustration: the castle guards offer “Stay here for a bit.” again.*

**Symptoms.** The friendly castle guards never offer "Stay here for a bit." (so "Let's go" never shows either); once
dismissed they stand wherever they were left.

**Causes (confirmed).**
- INFO [1A1B17] of `CastlePetWaitTopic` tests `GetIsRace HO20_HulkingDraugrGiantRace` [24E567], the race of the
  **hostile** guard of the spider cave. Its sibling lines test the friendly race [1B0E76].
- Both friendly guard bases [299D45], [21B76D] take their scripts from their template `EncGiant01`, which has none: their
  own `HO20_PetHomeScript` never runs.
- The author's test cell `aaaHO20CastleModel` keeps persistent, enabled copies of both guards ([48B729], [48B702]) and
  two spiders ([48B726], [48B6BE]).

**Changes (ESP).**
- `guard-wait-dialogue`: the race condition of [1A1B17] tests the friendly race.
- `guard-scripts`: the `Script` template flag of both guard bases is cleared, so their own script runs (fixed by
  [2](#2-constant-portal-noise-around-a-familiar)).
- `test-cell-duplicates`: the four test-cell copies are initially disabled; the maintenance quest also disables the two
  guard copies in existing saves (the spiders are temporary references of a cell the game never loads).

**Test.** At the castle gate, recruit a guard, use "Stay here for a bit." then "Let's go". Dismiss it far away, leave
and come back: the guard is at its post (`prid xx299D48`, `getdistance xx20C429` below 1024).

---

## 5. Enemies keep coming back in the player home

![Illustration: the Count in his quarters. His death clears the castle of its enemies.](images/count.jpg)
*Illustration: the Count in his quarters. His death clears the castle of its enemies.*

![Illustration: the spider cave after the Count's death, before and with the fix (its spiders, kept on purpose, are out of frame).](images/spider-cave.jpg)
*Illustration: the spider cave after the Count's death, before and with the fix (its spiders, kept on purpose, are out of frame).*

**Symptom.** After the Count is killed, enemies still attack inside the castle, including giants named "Castle Guard"
that fight the player's party. Some only show up days after the last fight. Around the castle in Transylvania, nothing
ever leaves.

**Cause (confirmed).** Every actor of the plugin was sorted, 260 of them. The Count's death enables
`HO20_CountDeathMarker` [299D46]; 85 enemies use it as enable parent (opposite state) and disappear, 66 of the castle's
inside and 19 of its bridges and entrance near Solitude. Three groups escape that:

1. Five hostile references inside the castle were left without the parent:

   | Cell | References |
   |---|---|
   | `aaaHO20CastleTower5` | 271D54 (skeleton), 271D5C (mummy) |
   | `aaaHO20CastleTower3` | 06B9E6 (mummy; its 6 neighbours have the parent) |
   | `aaaHO20CastleSpiderCave` | 18858A, 18858B (hostile "Castle Guard" giants) |

2. The parent does not hold for good. In saves made on entering the great hall after a few days away, 9 of its
   enemies were enabled again although their parent still says otherwise: 2391A1, 239416, 252BD9,
   2B8510, 2B8511, 2E62E2, 2F061B, 2F061D, 2B8506. They are off again once the player has left. Nothing in their records
   sets them apart, so any of the others can come back the same way.
3. The 53 enemies around the castle in Transylvania have no parent at all: skeletons, bridge enemies, fallen warriors,
   werewolves, slaughterfish.

**Change.**

- ESP `orphan-hostiles`: the five references get the same enable parent as their siblings.
- ESP `lingering-enemies` and script `DCF_CastleEnemy`: each of the 143 enemies checks, whenever it is loaded, whether it
  should be gone. If so, it stops fighting and leaves for a closed cell of the author's. It is not killed, so no death
  script or quest stage runs. Before the Count's death, the script does nothing.
- ESP `lingering-enemies` and script `DCF_Transylvania`: the 53 enemies of Transylvania share a new enable parent,
  `DCF_TransylvaniaEnemiesMarker`, switched off once the Count is dead.
- The list is part of the build: it fails if one actor of the plugin is neither a known enemy nor kept for a stated reason
  (residents, familiars, guards, Leo, the Count, the spiders of the cave).

**Transylvania's enemies: an option.** The original keeps them after the quest. To have them back, use *Keep the enemies
of Transylvania* in the SkyUI menu (MCM), or `set DCF_TransylvaniaEnemiesStay to 1` in the console, then save and reload.
It can be changed at any time.

**Kept.** The spider cave's spiders: the author describes the cave as an armada of spiders to fight and harvest after the
quest.

**Existing saves.** It does not matter when the patch is installed: the state is worked out again on every load, on every
way in or out of the castle, and by each enemy when it is loaded.

**With [Transylvania Start](https://www.nexusmods.com/skyrimspecialedition/mods/205248).** Compatible, in any load order.
That add-on brings its own copies of the 19 outside enemies, with the same check.

**Test.** On a save where the Count is dead:
1. Wait 31 days away from the castle (`set timescale to 10000` for a moment, or *wait*), then go through the great hall,
   the armoury, the gallery and the five towers: no enemy, and nobody is fighting.
2. Visit the spider cave: no giant, the spiders are still there.
3. In Transylvania, walk around the castle: no skeleton, werewolf or bridge enemy. Turn *Keep the enemies of Transylvania*
   on: they are back. Turn it off: they are gone.
4. On a save where the Count is alive, every enemy is at its post.

---

## 6. Followers fight the castle residents

![Illustration: the great hall. Its residents and your followers are now allies (partly a hypothesis).](images/great-hall.jpg)
*Illustration: the great hall. Its residents and your followers are now allies (partly a hypothesis).*

**Symptom.** Followers and residents start fighting; the whole hall joins in.

**Causes.**
- Confirmed: the residents' faction `HO20_CastleWorkerFaction` [299D44] is only "Friend" with itself and has no
  relation with the player's followers.
- Confirmed: Norman [299D41] is the only resident outside `PlayerFaction`, so he is neutral to followers; an
  aggressive follower attacks him on sight, and a stray hit pulls the others in.
- Confirmed: residents conjure a Bone Guard (`HO20_BoneGuardSummon` [065BBB]) that belongs to no faction.
- Confirmed: stale teammates left by [1](#1-a-familiar-will-not-leave-when-dismissed) and the hostiles of
  [5](#5-enemies-keep-coming-back-in-the-player-home) start fights inside the castle.
- Hypothesis: that these together are what the user saw. The data alone does not establish a single root cause.

**Changes (ESP).**
- `resident-allies`: `HO20_CastleWorkerFaction` becomes Ally with itself, `PlayerFaction`, `PlayerFollowerFaction` and
  `CurrentFollowerFaction`; Norman joins `PlayerFaction` like the 17 other residents. Vanilla factions are not touched
  (USSEP and every follower mod rely on them).
- `bone-guard-summon` (hypothesis): the Bone Guard joins `PlayerFaction` and `HO20_CastleWorkerFaction`. Only the 18
  residents and the player (spell tome) can cast it, so no enemy summon is affected; for the player's own Bone Guard the
  change makes no difference.

**Side effect.** Taking from Norman is no longer a crime, as with the other residents.

**Test.** In the castle hall, with a follower, hit Norman once with a weak spell: residents do not turn on the party.
To stop a running brawl: `prid <resident>`, `stopcombat`, `stopcombatalarm`.

---

## 7. Castle music in every dungeon, or no music at all

![Illustration: the organ no longer leaks the castle music into every dungeon.](images/organ.jpg)
*Illustration: the organ no longer leaks the castle music into every dungeon.*

**Symptoms.**
- After playing the organ: castle music in every dungeon, or no music at all in the whole game.
- With version 1.0.0 of this patch: no music inside the castle.
- The castle music stops during fights.
- Some rooms stay silent for up to three and a half minutes, such as the second half of the Portal Tower.
- Skyrim's own music plays on the walkways between the towers.

**Causes (confirmed).**
- `HO20_CastleOrganScript` pushes music types on the global music stack and never pops them: `_NONE` (silences all
  music) on one use of the organ, `HO20_CastleEntrance` on the next, which then plays in every dungeon of the game.
- `MusicType.Remove()` drops one entry of the type from the engine's queue, whoever added it: a script, or the cell the
  player is in. The engine adds a cell's entry only when the music type changes from one cell to the next, and the
  castle's rooms share one type. Version 1.0.0 called `Remove()` each time the great hall was entered and on every load,
  which muted the whole castle.
- The engine plays the type with the lowest priority value: combat music (2) wins over the castle music (50).
- A music type waits for the previous one to finish, unless it carries the flag "Ducks Current Track", as the combat music
  does. On the walkways the previous one is `MUSExploreTundra` [0B9DCB]; when it plays one of its 11 palette tracks, it
  only "finishes" once the whole duration of the track (120 or 210 seconds) is over, though its sound has faded out
  already. A tower entered from outside meanwhile is silent, and so is the next room, since the wait goes on. This is how
  the engine works; that it is the silence heard in the Portal Tower is probable, not proven.
- The walkways are in cells of Tamriel (`0092FC`, `0092DB`, `0092BB`...), without music of their own: they play the music
  of the region.

**Changes.**
- `HO20_CastleOrganScript`: neither adds nor removes the castle music, which the castle cells carry themselves; the
  organ's silence lasts only while its cell is loaded.
- Maintenance quest: removes the leaked `HO20_CastleEntrance` push only outside the castle and Transylvania, whose music
  it is; when the save was loaded inside or next to the castle, as soon as the player is away from it. On load, it also
  removes an organ silence left outside the organ's cell. The organ reference [407C1C] is made persistent so the quest
  can read its state from anywhere.
- ESP `castle-music`: `HO20_CastleEntrance` [0DD15E] and `HO20_CastleUnderground` [3CAF89] go from priority 50 to 1, so
  they keep playing during fights. The organ uses a new silent type, `DCF_OrganSilence` (priority 0), as `_NONE` (5) no
  longer wins over them. No vanilla music type is changed.
- ESP `castle-music`: both castle types get "Ducks Current Track" with the attenuation of the combat music (100 dB), so
  they start at once whatever was playing.
- ESP `walkway-music`: `DCF_WalkwayMusic`, a copy of the patched `HO20_CastleEntrance`. The maintenance quest adds it
  while the player is on the walkways (inside the footprint of the castle, above -6000; the ground is under -12700) and
  removes it when they leave them. The check starts at the castle's doors or on load, and repeats every 2 seconds on the
  walkways only. It is a type of its own because `Remove()` could otherwise take the music of a castle room away. No cell
  or worldspace is changed.

**Side effects.** Short vanilla cues (discovery, reward) triggered inside the castle may play once you leave it. The
castle music also covers fights in Transylvania, and the muted organ silences combat music in the great hall. A new
track starts at each door between a tower and a walkway. The bridge and the front door keep Skyrim's music.

**Test.**
1. Enter the castle, walk through several rooms, save inside and reload: the castle music keeps playing.
2. Fight any enemy, up to the Count: it does not stop.
3. Leave on foot, by fast travel and by the travel skull, then enter any dungeon: the dungeon's own music plays.
4. After the Count's death, use the organ: the great hall falls silent, the other rooms do not. Use it again: the music
   is back.
5. Go up through the towers, across the walkways and through both halves of the Portal Tower: the castle music plays
   everywhere, within a second or two of each door. Do it again after waiting a minute outside the front door.
6. On a walkway, save and reload: the castle music plays. Then fall, fast travel or use the travel skull from there:
   within a few seconds, Skyrim's music takes over.

---

## 8. Leo Belmont: dismiss on an empty follower slot

**Cause (confirmed).** `HO20_KatsController.DismissFollower` has the same `None.IsDead() == False` flaw as
[1](#1-a-familiar-will-not-leave-when-dismissed).

**Change.** `HO20_KatsController`: dismissal does nothing on an empty alias and says so; Leo is excluded from NFF's
Import while he follows through the castle quest.

**Test.** "Join me, I could use a mind like yours.", then "Head back and wait for me at the castle": Leo teleports
once, `getplayerteammate` on him is 0.

---

## 9. Smaller script fixes

![Illustration: the travel skull, whose “Back” button reopens the travel menu.](images/travel-skull.jpg)
*Illustration: the travel skull, whose “Back” button reopens the travel menu.*

- `HO20_SkullScript`: the "Back" button of the travel skull's city menu showed the main menu without handling the
  choice, a dead end; it now reopens the travel menu.
- `HO20_IchiLootScript`: every activation of Ichigato re-set quest stage 15 and its objectives; the quest
  now advances once (see [13](#13-finding-ichigato-does-not-advance-the-quest)).
- `HO20_ZombiesAttackTogether`: `aeCombatState == 1 || 2` was always true, so the partner attacked the player on every
  combat state change, leaving combat included; it now joins only when entering combat, against the actual target,
  and only if alive and enabled.

---

## 10. "Two references" for the skeleton dog

![Illustration: one Scourge, two IDs: base NPC 2B85C2, placed reference 2B85C3.](images/scourge.jpg)
*Illustration: one Scourge, two IDs: base NPC 2B85C2, placed reference 2B85C3.*

There is exactly one Scourge in the game, reference **[2B85C3]**. Its base NPC is **[2B85C2]**: the "neighbouring" ID
the console shows with `help scourge`, which `prid` refuses. Clicking in the crowded throne room also lands on the
ambient spiders or on the dog mid-teleport. The only real duplicates were the guard and spider copies of the test cell,
now disabled ([4](#4-castle-guards-cannot-wait-and-never-go-home)).

---

## 11. Followers stuck under the entrance bridge

**Symptom.** At the entrance of the castle in Solitude, followers end up under the bridge and stay there.

**Cause.**
- Confirmed: the navmesh of the ground [5CB57F] runs under the bridge [1C4436], where only 10 to 125 units are free over
  most of its length. An actor needs about 128. For the game this ground is walkable; a follower who enters it cannot
  move on.
- Confirmed: the marker where fast travel arrives [23A0DA] is on the bridge, right above that ground.
- Hypothesis: followers get there when the game places them around the player, or when they take the shortest path.

**Changes (ESP + script).**
- `DCF_BridgeNavcut`: an invisible box cuts the navmesh under the low part of the bridge. The passage on the castle side,
  the only one that is high enough, stays open: it is the way out of the ground south of the bridge.
- `DCF_BridgeRescueTrigger` (script `DCF_BridgeRescue`): a follower who stays under the bridge for about 5 seconds while
  the player is up on it is put back at the end of the bridge.
- Both follow the bridge: they are off while the castle is in Transylvania. The Transylvanian bridge has no walkable
  ground under it.

**Load order.** The two references are in Tamriel, so the patch carries the records of that worldspace and of its
persistent cell, copied unchanged from `DraculasCastle.esp`. Load the patch right after `DraculasCastle.esp`, before the
mods that change the worldspace itself.

**Test.**
1. Fast travel to the castle with a follower, then walk to the door: the follower crosses the bridge.
2. Stand in the middle of the bridge, `prid <follower>`, `moveto player`, then `setpos z -13700`: the follower is
   back at the end of the bridge within about 10 seconds.

---

## 12. The front door asks for a key

**Symptom.** The front door of the castle is locked and says it requires a key. No key is needed: a chain to the right
of the door opens it, and it is easy to miss.

**Cause (confirmed).**
- `HO20_CastleFrontDoorRef` [0CDDA8] has lock level 255 with the key `HO20_HalloweenKey` [057AAA], so the game shows
  its "requires a key" message.
- The intended way in is the chain [187595] (`HO20_FrontDoorScript`): it unlocks the door, then gives its place to
  `HO20_DoorbellSol` [0A89CE], which locks and unlocks the door from then on.

**Changes.**
- New quest `DCF_FrontDoorQuest` (script `DCF_FrontDoor`): puts the door in the state the first chain leaves, unlocked
  and with the second chain in place. It does so once, then only when the setting changes: a door you lock again with
  the chain stays locked.
- The door record is not overridden: its lock level and key are kept for the original behavior.
- On a save where you had locked the door again, it is unlocked once, on the first load with this version.

**Option.** *Lock the front door*, off by default, in the *Dracula's Castle Fix* page of the SkyUI menu (MCM), locks the
door as in the original mod: the chain opens it. SkyUI is optional: without it, enter `set DCF_FrontDoorLocked to 1` in
the console, then save and reload (`0` for the default).

**Test.**
1. On a save where the chain was never pulled, activate the front door: it opens, with no message about a key.
2. Lock it with the chain, save and reload: it is still locked.
3. Turn *Lock the front door* on: the door is locked and the chain opens it. Turn it off: the door is unlocked.
4. Send the castle to Transylvania, change the option, and bring the castle back: no chain hangs in the air in
   Solitude, and the door follows the option.

---

## 13. Finding Ichigato does not advance the quest

**Symptom.** Leo's friend is found in the castle and his badge taken, but "A Horrible Night to Have a Curse" stays on
"Find Leo's Friend".

**Cause (confirmed).** Stage 15 is only set by `HO20_IchiLootScript.OnActivate`, on the body [2955B4]. Loot taken
without activating the body leaves the quest at stage 10. Loot menus such as QuickLoot IE take items this way.

**Changes.**
- `HO20_IchiLootScript` (properties unchanged): the quest advances when the player activates the body or takes the Soul
  Reaper Badge [2955B3] from it, whichever comes first, and only once.
- If the story is already past stage 15 (killing the hall's necromancers sets stage 25), the stage is left alone: "Find
  Leo's Friend" is completed, and "Talk to Leo" is shown while he still has lines about it (before stage 35).
- Maintenance quest, on load: a save where the player carries the badge but the quest did not advance is caught up.

**Existing saves.** If the badge was stored or used for crafting, activate the body once.

**Test.**
1. At stage 10, take the badge, with or without a loot menu: "Find Leo's Friend" completes, "Talk to Leo" appears, and
   `getstage xx118555` is 15.
2. Activate the body again: nothing changes.
3. Load a save where the badge was already taken at stage 10: the quest advances on load.

---

## 14. The statue of Nocturnal goes through the ceiling with Daedric Shrines

**Symptom.** With *Daedric Shrines - All in One*, the statue of Nocturnal in the great hall goes through the ceiling and
stands off its altar.

**Cause (confirmed).** The reference [2393DE] uses the vanilla activator `ShrineOfNocturnal` [10E8B0:Skyrim.esm], placed
and scaled (1.27) for the vanilla statue. The mod gives that activator a model about twice as large, with another
origin.

**Changes (ESP + script).**
- `DCF_NocturnalReplacerShrine`: a second reference of the same activator, at scale 0.62 and centred on the altar. The
  statue keeps the model of the mod, and the shrine its blessing.
- `DCF_NocturnalReplacerMarker` swaps the two references: the maintenance quest enables it on load when
  `man_DaedricShrines.esp` is there. Without the mod, the original statue stays where the author put it.

**Test.** With the mod, in the great hall: the statue stands on the altar, well below the ceiling, and gives its
blessing. Without it (new game, `coc aaaHO20CastleEntranceNew`): the vanilla statue is in its original place.

---

## 15. Residents lean inside the wall

**Symptom.** Once the Count is dead, residents leaning against the walls of the entrance (Clarice and Buffy among them)
are partly inside the wall.

**Cause (confirmed).** They sandbox, and use the two vanilla `WallLeanMarker` of the castle, [407C2A] and [407C2B], on
either side of the entrance. Both are 6.5 units in front of the hearth wall [248906], [248902] at body height, and their
origin is 9.5 units inside its plinth. On the wall leaning markers of `Skyrim.esm` and `Dawnguard.esm`, the wall is
about 20 units behind the marker (median of 47, and 21 against a flat wall): the actors of the castle stand about
14 units too far back.

**Changes (ESP).**
- [407C2A] and [407C2B] move 14.5 units away from the wall (Y -4377.5 to -4363), which puts the wall 21 units behind
  them and their origin 5 units in front of the plinth. Nothing else changes.

The markers are read from the plugins when the entrance loads, so an existing save gets the new places. A resident who
was already leaning when the game was saved may stay where she was until she moves away and comes back.

**Test.** After the Count's death, or with `coc aaaHO20CastleEntranceNew` and `prid xx1D46CF`, `enable`: wait by the
two hearths until a resident leans there. Her back touches the wall without going into it.

---

## 16. Leo's quest never leaves the active quests

**Symptom.** Once the story is over, "A Horrible Night to Have a Curse" stays with the active quests for good, with the
objective "Track Leo".

**Cause (confirmed).**
- The story ends at stage 65, set by the last talk with Leo. No stage of the quest [118555] has the "Complete Quest"
  flag and no script completes it.
- The same quest makes Leo a follower: it holds his alias, his dialogue and the conditions of his packages. Stage 65
  shows "Track Leo" on that alias, which only holds him while he follows you: once he is dismissed, the objective has no
  marker.

**Changes (ESP + scripts).**
- New quest `DCF_LeoJournalQuest` (script `DCF_LeoJournal`), of the miscellaneous type, with one objective: "Track Leo".
  It applies the two options below, once stage 65 is done.
- The quest of Leo is completed, never stopped, and its record is not overridden. His dialogue and packages only read
  its stage, which does not change: he can still be recruited, dismissed and told to wait.
- `HO20_KatsController` (properties unchanged): telling Leo to wait showed "Find Leo's Friend" again; it no longer does
  once the quest is completed.

**Options.** In the *Dracula's Castle Fix* page of the SkyUI menu (MCM), greyed out until the story is over. By default,
the journal is the one of the original mod. SkyUI is optional: without it, set the global in the console, then save and
reload.
- *Move Leo's quest to completed*, off by default (`set DCF_LeoStoryCompleted to 1`): the quest goes to the completed
  quests, and "Track Leo" to the miscellaneous objectives. **It cannot be undone**: scripts have no way to reopen a
  completed quest, and setting the global back to 0 changes nothing. The new objective follows Leo even when he is
  dismissed.
- *Track Leo*, on by default (`set DCF_LeoTrackerHidden to 1` to turn it off): off, the objective and its marker are
  gone, whether the quest is completed or not. It can be changed at any time.

**Test.**
1. On a save where the story is not over, both options are greyed out.
2. On a save at stage 65 (`getstage xx118555`), turn *Track Leo* off: the objective disappears. Turn it on: it is back.
3. Turn *Move Leo's quest to completed* on and accept: the quest is with the completed ones, "Track Leo" is under
   *Miscellaneous*, and once ticked in the journal, its marker leads to Leo, following or dismissed.
4. Recruit Leo, tell him to wait, to follow, then dismiss him: he obeys, and "Find Leo's Friend" does not come back.
5. Turn *Track Leo* off, save and reload: nothing about Leo is left in the active quests or under *Miscellaneous*.

---

## 17. Enhanced Solitude on the site of the castle

**Symptom.** With [Enhanced Solitude SSE](https://www.nexusmods.com/skyrimspecialedition/mods/27816) or [Enhanced Solitude Docks](https://www.nexusmods.com/skyrimspecialedition/mods/28349), NPCs stop or take odd ways around the
shore opposite the docks. With the Docks, a farm and a shanty town stand inside the castle. Moving the castle to
Transylvania does not repair the shore.

**Cause (confirmed).**
- The castle at Solitude follows a marker [4FE88B]: its objects disappear when it moves. The ground (LAND) and the paths
  of the NPCs (navmesh) cannot: they are the same whatever the marker says.
- `DraculasCastle.esp` overrides 18 navmeshes of the game around Solitude, one of them, the shore [0C48BA], as deleted,
  and lays its own ones instead. The two other mods change some of the same navmeshes. The last plugin loaded wins each
  of them, and its neighbours then lead to triangles that are not there: 6 broken links more with Enhanced Solitude, and
  151 more with the Docks, or 38 when the Docks load last.
- The Docks build on the very site of the castle.

**Changes (two optional plugins, one for each mod).**
- The 18 navmeshes are those the game has without the castle, with the changes of the other mod. The ones the castle laid
  on the ground are out of the way. The navmesh of its bridge keeps the deck and the stairs, joined to the shore at their
  foot. No link is broken any more, besides those that exist without Dracula's Castle.
- 20 navmesh cuts (`DCF_SiteNavcut01` to `20`) follow the castle: while it is at Solitude, they close the ground it stands
  on. The houses of Hearthfire close theirs the same way. A last one does the opposite: it closes the stairs of the bridge
  once the castle is away.
- Docks: 380 objects, residents and animals of the site are away while the castle stands there, and come back when it
  moves. The ground is the one of the Docks, with the few heights the castle needs. The guards of Solitude keep the
  allies both mods give them.

**Which one.** The installer selects the right one when the mod is active. *Enhanced Solitude Docks* also covers *Enhanced Solitude*: never use both.
Load it right after the last of `DraculasCastle.esp` and the other mod, before the mods that change the water, the terrain or
the Tamriel worldspace itself: it carries the records of that worldspace and of up to 15 of its cells, taken from
`DraculasCastle.esp`. The two plugins are made from Enhanced Solitude 2.8b, which 3.1 does not differ from around the castle,
and from Docks 3.6.0.

**With [Transylvania Start](https://www.nexusmods.com/skyrimspecialedition/mods/205248).** Compatible: the castle never
stands at Solitude, so the site belongs to Enhanced Solitude from the start. The patrols of that add-on and the place where
it brings you back are on the repaired shore.

**Kept.**
- The ground does not follow the castle: in front of it and at the foot of its stairs, it stays up to 136 units lower than
  in the game.
- The house that a quest of the Docks repairs appears with that quest. While the castle is at Solitude, part of it stands
  in the northern tower.
- `DraculasCastle.esp` already undoes the changes of USSEP to 4 of the 18 navmeshes. The plugin for Enhanced Solitude,
  which does not require USSEP, does not bring them back; the one for the Docks does.

**Test.** On a separate save, `prid xx4FE88B` then `disable` sends the castle of Solitude away, and `enable` brings it back.
1. Castle at Solitude, with a follower: walk around the castle, then up to the front door. Nobody walks into the walls, and
   the follower comes up the stairs. With the Docks, there is no farm nor shanty town.
2. Castle away: cross its site with the follower, who follows everywhere. With the Docks, the farm, the shanty town and
   their residents are there.
3. Fast travel elsewhere and come back in both cases: nothing changes.

---

## Not changed

- No "never resets" encounter zone: vendors restock and the spider cave refills, as designed.
- The spiders of the spider cave: the author keeps them on purpose, to fight and harvest after the quest.
- Leo's `PotentialFollowerFaction`: no foreign recruit line was found for him.
