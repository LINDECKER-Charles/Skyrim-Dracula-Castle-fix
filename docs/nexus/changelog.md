# Changelog

## 1.0.0

- First release, for Dracula's Castle v2b.
- "Wait for me at the castle" dismisses the familiar you are talking to, even when the castle's follower slot is empty or held by another familiar. A familiar managed by another follower framework is left to it, with a notification.
- A dismissed familiar loses its teammate flag and is sent home once; its home script no longer plays the portal sound and teleports on every package restart.
- Recruiting a second familiar sends the first one home instead of leaving it following, unreachable by dialogue.
- Scourge, Pazuzu and the castle guards are no longer offered other frameworks' animal recruit or Import.
- Castle guards: "Stay here for a bit." is offered again, and a dismissed guard returns to its post.
- Five hostile actors inside the castle (two towers, two "Castle Guard" giants of the spider cave) now disappear with the Count like the rest of the castle's enemies.
- Residents are allied with the player's followers; Norman and the residents' conjured Bone Guard join the residents' factions.
- The organ no longer mutes every cell of the game nor leaks the castle music into every dungeon.
- Leo Belmont: dismissing him with an empty follower slot no longer fails silently.
- Travel skull: "Back" in the city menu reopens the travel menu.
- Ichigato's loot no longer resets its quest stage on every activation.
- Paired zombies only join a real fight.
- Stray copies of the castle guards and two spiders in the author's test cell are disabled.
- New `DCF_MaintenanceQuest`: on every game load, repairs the state the original scripts left in existing saves (castle music, organ silence, familiars' teammate flags and recruit factions, test-cell guards).
