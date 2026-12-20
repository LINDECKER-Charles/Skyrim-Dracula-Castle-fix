# Fixes

**English** | [Français](FIXES.fr.md)

Every fix of Dracula's Castle Fix, for Dracula's Castle **v2b** (Nexus 53976). Each entry gives the symptom, the root
cause and its evidence, what the patch changes, a status, and how to test it in game.

- **Confirmed**: the cause is established from the plugin data or the scripts, and the change removes it.
- **Hypothesis**: a plausible contributor that could not be reproduced outside the game; the change is harmless if the
  cause lies elsewhere.

FormIDs are written without their load-order prefix: `xx2B85C3` means `2B85C3` with the two-digit index of
`DraculasCastle.esp` (MO2 shows it in the *Mod Index* column of the Plugins tab). Console commands that change a
reference start with `prid xx<ref>`.

| # | Symptom | Where | Status |
|---|---|---|---|
| [1](#1-a-familiar-will-not-leave-when-dismissed) | A familiar (Scourge) will not leave when dismissed | scripts + ESP | Confirmed |
| [2](#2-constant-portal-noise-around-a-familiar) | Constant portal noise around a familiar | script | Confirmed cause, effect on the noise likely |
| [3](#3-a-second-familiar-silently-replaces-the-first) | A second familiar silently replaces the first | script | Confirmed |
| [4](#4-castle-guards-cannot-wait-and-never-go-home) | Castle guards cannot wait and never go home | ESP + script | Confirmed |
| [5](#5-enemies-keep-coming-back-in-the-player-home) | Enemies keep coming back in the player home | ESP | Confirmed |
| [6](#6-followers-fight-the-castle-residents) | Followers fight the castle residents | ESP + script | Partly hypothesis |
| [7](#7-castle-music-in-every-dungeon-or-no-music-at-all) | Castle music in every dungeon, or no music at all | script | Confirmed |
| [8](#8-leo-belmont-dismiss-on-an-empty-follower-slot) | Leo Belmont: dismiss on an empty follower slot | script | Confirmed |
| [9](#9-smaller-script-fixes) | Skull menu, Ichi loot, zombies | scripts | Confirmed |
| [10](#10-two-references-for-the-skeleton-dog) | "Two references" for the skeleton dog | ESP + docs | Explained |

The maintenance quest `DCF_MaintenanceQuest` (new record, start-game enabled) repairs on every game load the state the
original scripts leaked into existing saves. It is described under the fixes it completes.

---

## 1. A familiar will not leave when dismissed

![Illustration: “Wait for me at the castle” sends home the familiar you are talking to.](images/illustration-familiar-dismiss.png)
*Illustration: “Wait for me at the castle” sends home the familiar you are talking to.*

![One follower slot for four familiars: why Scourge would not leave, and what changed.](images/familiar-alias.png)
*One follower slot for four familiars: why Scourge would not leave, and what changed.*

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

![The home script no longer replays the portal sound and teleport on every AI restart.](images/portal-loop.png)
*The home script no longer replays the portal sound and teleport on every AI restart.*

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

![One follower slot for four familiars: why Scourge would not leave, and what changed.](images/familiar-alias.png)
*One follower slot for four familiars: why Scourge would not leave, and what changed.*

**Cause (confirmed).** The castle has one `Animal` alias for its four familiars. Recruiting a second one forces the
alias onto it; the first keeps its teammate flag and follows with no castle dialogue to dismiss it.

**Change.** `HO20_CastleFollowerScript.SetAnimal` dismisses the familiar already in the alias (as in
[1](#1-a-familiar-will-not-leave-when-dismissed)) before taking the new one.

**Test.** Recruit Scourge, then Pazuzu: Scourge teleports home and `getplayerteammate` on `prid xx2B85C3` is 0.

---

## 4. Castle guards cannot wait and never go home

![Illustration: castle guards offer “Stay here for a bit.” again.](images/illustration-guard-dialogue.png)
*Illustration: castle guards offer “Stay here for a bit.” again.*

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

![The five enemies that survived the Count's death now vanish with the others.](images/castle-enemies-map.png)
*The five enemies that survived the Count's death now vanish with the others.*

**Symptom.** After the Count is killed, enemies still respawn inside the castle, including giants named
"Castle Guard" that fight the player's party.

**Cause (confirmed).** The Count's death enables `HO20_CountDeathMarker` [299D46]; 85 actors of the plugin use it as
enable parent (opposite state) and disappear, 62 of them inside the castle. Five hostile references inside the castle
were left without it:

| Cell | References |
|---|---|
| `aaaHO20CastleTower5` | 271D54 (skeleton), 271D5C (mummy) |
| `aaaHO20CastleTower3` | 06B9E6 (mummy; its 6 neighbours have the parent) |
| `aaaHO20CastleSpiderCave` | 18858A, 18858B (hostile "Castle Guard" giants) |

**Change (ESP `orphan-hostiles`).** These five references get the same enable parent as their siblings. The spider
cave's spiders are kept: the author describes the cave as an armada of spiders to fight and harvest after the quest.
Transylvania's enemies are untouched (the author's stated exception).

**Existing saves.** The engine derives a child's state from its parent when the cell loads, for references the save
never enabled or disabled itself. If one of them is still there after the Count's death: `prid xx271D54` then `disable`.

**Test.** After the Count's death, visit both towers and the spider cave: no skeleton or mummy in the towers, no giant
in the cave; spiders still there.

---

## 6. Followers fight the castle residents

![Residents and your followers are now allies (partly a hypothesis).](images/residents-factions.png)
*Residents and your followers are now allies (partly a hypothesis).*

**Symptom.** Followers and residents start fighting; the whole hall joins in.

**Causes.**
- Confirmed: the residents' faction `HO20_CastleWorkerFaction` [299D44] is only "Friend" with itself and has no
  relation with the player's followers.
- Confirmed: Norman [299D41] is the only resident outside `PlayerFaction`, so he is neutral to followers; an
  aggressive follower attacks him on sight, and a stray hit pulls the others in.
- Confirmed: residents conjure a Bone Guard (`HO20_BoneGuardSummon` [065BBB]) that belongs to no faction.
- Confirmed: stale teammates left by [1](#1-a-familiar-will-not-leave-when-dismissed) and the hostiles of
  [5](#5-enemies-keep-coming-back-in-the-player-home) start fights inside the castle.
- Hypothesis: that these together are what the user saw. No single root cause could be reproduced outside the game.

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

![The organ no longer leaks the castle music into every dungeon.](images/music-leak-map.png)
*The organ no longer leaks the castle music into every dungeon.*

**Cause (confirmed).** `HO20_CastleOrganScript` pushes music types on the global music stack and never pops them:
`_NONE` (silences all music) while the organ plays, then `HO20_CastleEntrance` (priority 50), which then plays in every
dungeon of the game.

**Changes.**
- `HO20_CastleOrganScript`: the silence lasts only while the organ's cell is loaded, and the castle music is no longer
  pushed (the castle cells carry it themselves).
- Maintenance quest, on load: removes the leaked `HO20_CastleEntrance` push, and the `_NONE` push left by an organ
  still set to silence when the player is not in its cell. The organ reference [407C1C] is made persistent so the quest
  can read its state from anywhere.

**Test.** Play the organ, stop it, leave the castle and enter any dungeon: the dungeon's own music plays.

---

## 8. Leo Belmont: dismiss on an empty follower slot

![Illustration: Leo Belmont, the travel skull, Ichigato's loot and the paired zombies.](images/small-fixes.png)
*Illustration: Leo Belmont, the travel skull, Ichigato's loot and the paired zombies.*

**Cause (confirmed).** `HO20_KatsController.DismissFollower` has the same `None.IsDead() == False` flaw as
[1](#1-a-familiar-will-not-leave-when-dismissed).

**Change.** `HO20_KatsController`: dismissal does nothing on an empty alias and says so; Leo is excluded from NFF's
Import while he follows through the castle quest.

**Test.** "Join me, I could use a mind like yours.", then "Head back and wait for me at the castle": Leo teleports
once, `getplayerteammate` on him is 0.

---

## 9. Smaller script fixes

![Illustration: Leo Belmont, the travel skull, Ichigato's loot and the paired zombies.](images/small-fixes.png)
*Illustration: Leo Belmont, the travel skull, Ichigato's loot and the paired zombies.*

- `HO20_SkullScript`: the "Back" button of the travel skull's city menu showed the main menu without handling the
  choice, a dead end; it now reopens the travel menu.
- `HO20_IchiLootScript`: every activation of Ichigato re-set quest stage 15 and its objectives; only the player's first
  activation advances the quest now.
- `HO20_ZombiesAttackTogether`: `aeCombatState == 1 || 2` was always true, so the partner attacked the player on every
  combat state change, leaving combat included; it now joins only when entering combat, against the actual target,
  and only if alive and enabled.

---

## 10. "Two references" for the skeleton dog

![Illustration: one Scourge, two IDs — base NPC 2B85C2, placed reference 2B85C3.](images/illustration-console-scourge.png)
*Illustration: one Scourge, two IDs — base NPC 2B85C2, placed reference 2B85C3.*

There is exactly one Scourge in the game, reference **[2B85C3]**. Its base NPC is **[2B85C2]**: the "neighbouring" ID
the console shows with `help scourge`, which `prid` refuses. Clicking in the crowded throne room also lands on the
ambient spiders or on the dog mid-teleport. The only real duplicates were the guard and spider copies of the test cell,
now disabled ([4](#4-castle-guards-cannot-wait-and-never-go-home)).

---

## Not changed

- No "never resets" encounter zone: vendors restock and the spider cave refills, as designed.
- Transylvania's enemies: the author keeps them on purpose.
- Leo's `PotentialFollowerFaction`: no foreign recruit line was found for him.
- Music priorities of the castle cells.
