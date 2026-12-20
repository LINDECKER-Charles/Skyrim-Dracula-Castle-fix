# Correctifs

[English](FIXES.md) | **Français**

Tous les correctifs de Dracula's Castle Fix, pour Dracula's Castle **v2b** (Nexus 53976). Chaque entrée donne le
symptôme, la cause racine et sa preuve, ce que le patch modifie, un statut, et comment le tester en jeu.

- **Confirmé** : la cause est établie à partir des données du plugin ou des scripts, et la modification la supprime.
- **Hypothèse** : un contributeur plausible qu'on n'a pas pu reproduire hors du jeu ; la modification est sans danger si
  la cause est ailleurs.

Les FormIDs sont écrits sans leur préfixe d'ordre de chargement : `xx2B85C3` désigne `2B85C3` avec l'index à deux
chiffres de `DraculasCastle.esp` (MO2 l'affiche dans la colonne *Mod Index* de l'onglet Plugins). Les commandes de
console qui modifient une référence commencent par `prid xx<ref>`.

| # | Symptôme | Où | Statut |
|---|---|---|---|
| [1](#1-un-familier-ne-part-pas-quand-on-le-renvoie) | Un familier (Scourge) ne part pas quand on le renvoie | scripts + ESP | Confirmé |
| [2](#2-bruit-de-portail-permanent-autour-dun-familier) | Bruit de portail permanent autour d'un familier | script | Cause confirmée, effet sur le bruit probable |
| [3](#3-un-deuxième-familier-remplace-le-premier-sans-rien-dire) | Un deuxième familier remplace le premier sans rien dire | script | Confirmé |
| [4](#4-les-gardes-du-château-ne-peuvent-pas-attendre-et-ne-rentrent-jamais) | Les gardes du château ne peuvent pas attendre et ne rentrent jamais | ESP + script | Confirmé |
| [5](#5-les-ennemis-reviennent-dans-la-demeure-du-joueur) | Les ennemis reviennent dans la demeure du joueur | ESP | Confirmé |
| [6](#6-les-compagnons-se-battent-contre-les-résidents-du-château) | Les compagnons se battent contre les résidents du château | ESP + script | En partie hypothèse |
| [7](#7-musique-du-château-dans-tous-les-donjons-ou-plus-de-musique-du-tout) | Musique du château dans tous les donjons, ou plus de musique du tout | script | Confirmé |
| [8](#8-leo-belmont--renvoi-sur-un-emplacement-de-compagnon-vide) | Leo Belmont : renvoi sur un emplacement de compagnon vide | script | Confirmé |
| [9](#9-petits-correctifs-de-scripts) | Menu du crâne, butin d'Ichi, zombies | scripts | Confirmé |
| [10](#10-les-deux-références-du-chien-squelette) | « Deux références » pour le chien squelette | ESP + docs | Expliqué |

La quête de maintenance `DCF_MaintenanceQuest` (nouvel enregistrement, activée au démarrage) répare à chaque chargement
de partie l'état que les scripts d'origine ont laissé dans les sauvegardes existantes. Elle est décrite avec les
correctifs qu'elle complète.

---

## 1. Un familier ne part pas quand on le renvoie

![Illustration : « Wait for me at the castle » renvoie chez lui le familier à qui l'on parle.](images/illustration-familiar-dismiss.png)
*Illustration : « Wait for me at the castle » renvoie chez lui le familier à qui l'on parle.*

![Un seul emplacement de compagnon pour quatre familiers : pourquoi Scourge ne partait pas, et ce qui change.](images/familiar-alias.png)
*Un seul emplacement de compagnon pour quatre familiers : pourquoi Scourge ne partait pas, et ce qui change.*

**Symptôme.** « Wait for me at the castle » répond comme si cela avait fonctionné, et le chien squelette continue de
suivre.

**Cause (confirmée).**
- Le dialogue des animaux du château (fragments `HO20_CF01/02/03`) appelle `HO20_CastleFollowerScript.DismissAnimal()`,
  qui agit sur l'alias de quête `Animal`, pas sur l'acteur à qui l'on parle.
- Quand l'alias est vide, `None.IsDead() == False` est vrai en Papyrus : le message de renvoi s'affiche et rien d'autre
  ne se passe.
- L'alias est vide dès que le familier suit par un autre système :
  - le recrutement d'animal propre à NFF, « Hey pup, want to come along? », proposé parce que Scourge et Pazuzu sont
    dans `PlayerPotentialAnimalFaction` [09A7B2] et sont `ActorTypeAnimal` ;
  - « [Add to Framework (Import)] » de NFF, proposé parce que le recrutement du château pose le drapeau de coéquipier
    et que rien ne l'efface jamais ;
  - un autre familier recruté après lui (voir [3](#3-un-deuxième-familier-remplace-le-premier-sans-rien-dire)).
- L'INFO de renvoi des animaux est montrée à tout ce qui est dans `CurrentFollowerFaction`, que NFF utilise aussi : la
  réplique du château est donc proposée pour un animal que le château ne tient pas.

**Modifications.**
- `HO20_CastleFollowerScript` : nouvelle `DismissAnimalActor(Actor)`, appelée par `HO20_CF01/02/03` avec
  l'interlocuteur.
  - Un animal encore géré par un autre framework lui est laissé. L'alias du château est libéré s'il contenait
    l'animal, et une notification indique où le renvoyer.
  - Sinon : état d'attente réinitialisé, alarme de combat arrêtée, drapeau de coéquipier effacé, alias vidé, puis
    l'animal est renvoyé chez lui par son propre `HO20_PetHomeScript`.
  - `DismissAnimal()` est conservée (le minuteur de l'alias l'appelle) comme enveloppe de la nouvelle fonction.
- ESP `familiar-recruit` : Scourge [2B85C2], Pazuzu [005D7C] et les deux gardes amicaux [299D45], [21B76D] sortent de
  `PlayerPotentialAnimalFaction`. Le « Join me » du château reste le seul moyen de les recruter, comme le demande
  l'auteur.
- Quête de maintenance, au chargement, pour chaque familier vivant : retiré de `PlayerPotentialAnimalFaction` et exclu
  de l'Import de NFF quand NFF est installé (recherche souple, sans master) ; son drapeau de coéquipier est effacé
  quand il n'est pas dans `CurrentFollowerFaction`, c'est-à-dire qu'il ne suit par aucun framework.

**Test.**
1. Recrutez Scourge avec « Join me… », puis « Wait for me at the castle ».
2. Attendez-vous à une téléportation avec son son, au chien de retour dans la salle du trône, et, sur
   `prid xx2B85C3` : `getplayerteammate` = 0, `getinfaction 5C84E` = 0.
3. Avec NFF : parlez à Scourge ; « Hey pup, want to come along? » n'est plus proposé. Tant qu'il suit, NFF ne propose
   aucune option d'Import.

---

## 2. Bruit de portail permanent autour d'un familier

![Le script de retour ne rejoue plus le son de portail ni la téléportation à chaque redémarrage de l'IA.](images/portal-loop.png)
*Le script de retour ne rejoue plus le son de portail ni la téléportation à chaque redémarrage de l'IA.*

**Symptôme.** Un familier rejoue sans cesse le son du portail d'invocation et se replace d'un coup.

**Cause (confirmée dans le script ; que ce soit le bruit entendu par l'utilisateur est probable).**
- `HO20_PetHomeScript`, attaché aux NPC de base de Scourge, Pazuzu, Leo et des gardes amicaux, joue le son de portail et
  l'effet de téléportation, attend 2 s et déplace l'acteur chez lui **à chaque** (re)démarrage de son package de
  retour.
- Un package de type sandbox redémarre après chaque combat, chargement de cellule, changement d'alias ou réévaluation de
  l'IA, et rien ne vérifiait si l'acteur suivait, était déjà chez lui, ou était déjà en train de se téléporter.
- Autre source à écarter : Scourge utilise la voix du chien de la mort de Dawnguard, qui grogne en continu quand il reste
  bloqué en combat.

**Modifications.** `HO20_PetHomeScript` (propriétés inchangées) :
- ne téléporte qu'un acteur vivant, qui n'est pas coéquipier, pas dans `CurrentFollowerFaction`, et éloigné de son
  marqueur de domicile ;
- ignore les redémarrages de package pendant qu'une téléportation est en cours ;
- agit sur l'acteur porteur du script (`Self`) plutôt que sur la référence stockée dans sa propriété ;
- expose `SendHome()`, utilisée par le renvoi.

**Test.** Scourge chez lui dans la salle du trône, lancez et terminez un combat à proximité, ou exécutez `prid xx2B85C3`
puis `evp` cinq fois : aucun son de portail.

---

## 3. Un deuxième familier remplace le premier sans rien dire

![Un seul emplacement de compagnon pour quatre familiers : pourquoi Scourge ne partait pas, et ce qui change.](images/familiar-alias.png)
*Un seul emplacement de compagnon pour quatre familiers : pourquoi Scourge ne partait pas, et ce qui change.*

**Cause (confirmée).** Le château n'a qu'un alias `Animal` pour ses quatre familiers. Recruter un deuxième force l'alias
sur lui ; le premier garde son drapeau de coéquipier et continue de suivre, sans dialogue du château pour le renvoyer.

**Modification.** `HO20_CastleFollowerScript.SetAnimal` renvoie le familier déjà dans l'alias (comme en
[1](#1-un-familier-ne-part-pas-quand-on-le-renvoie)) avant de prendre le nouveau.

**Test.** Recrutez Scourge, puis Pazuzu : Scourge se téléporte chez lui et `getplayerteammate` sur `prid xx2B85C3` vaut
0.

---

## 4. Les gardes du château ne peuvent pas attendre et ne rentrent jamais

![Illustration : les gardes du château proposent de nouveau « Stay here for a bit. ».](images/illustration-guard-dialogue.png)
*Illustration : les gardes du château proposent de nouveau « Stay here for a bit. ».*

**Symptômes.** Les gardes amicaux du château ne proposent jamais « Stay here for a bit. » (donc « Let's go » non plus) ;
une fois renvoyés, ils restent où on les a laissés.

**Causes (confirmées).**
- L'INFO [1A1B17] de `CastlePetWaitTopic` teste `GetIsRace HO20_HulkingDraugrGiantRace` [24E567], la race du garde
  **hostile** de la grotte aux araignées. Ses répliques sœurs testent la race amicale [1B0E76].
- Les deux bases de garde amicaux [299D45], [21B76D] prennent leurs scripts de leur modèle `EncGiant01`, qui n'en a
  aucun : leur propre `HO20_PetHomeScript` ne tourne jamais.
- La cellule de test de l'auteur `aaaHO20CastleModel` garde des copies persistantes et activées des deux gardes
  ([48B729], [48B702]) et de deux araignées ([48B726], [48B6BE]).

**Modifications (ESP).**
- `guard-wait-dialogue` : la condition de race de [1A1B17] teste la race amicale.
- `guard-scripts` : le drapeau de modèle `Script` des deux bases de garde est effacé, de sorte que leur propre script
  tourne (corrigé par [2](#2-bruit-de-portail-permanent-autour-dun-familier)).
- `test-cell-duplicates` : les quatre copies de la cellule de test sont désactivées au départ ; la quête de maintenance
  désactive aussi les deux copies de garde dans les sauvegardes existantes (les araignées sont des références
  temporaires d'une cellule que le jeu ne charge jamais).

**Test.** À la porte du château, recrutez un garde, utilisez « Stay here for a bit. » puis « Let's go ». Renvoyez-le
loin, partez et revenez : le garde est à son poste (`prid xx299D48`, `getdistance xx20C429` inférieur à 1024).

---

## 5. Les ennemis reviennent dans la demeure du joueur

![Les cinq ennemis qui survivaient à la mort du Comte disparaissent désormais avec les autres.](images/castle-enemies-map.png)
*Les cinq ennemis qui survivaient à la mort du Comte disparaissent désormais avec les autres.*

**Symptôme.** Après la mort du Comte, des ennemis réapparaissent encore dans le château, dont des géants nommés
« Castle Guard » qui combattent le groupe du joueur.

**Cause (confirmée).** La mort du Comte active `HO20_CountDeathMarker` [299D46] ; 85 acteurs du plugin l'utilisent
comme parent d'activation (état opposé) et disparaissent, dont 62 dans le château. Cinq références hostiles du château
en étaient restées dépourvues :

| Cellule | Références |
|---|---|
| `aaaHO20CastleTower5` | 271D54 (squelette), 271D5C (momie) |
| `aaaHO20CastleTower3` | 06B9E6 (momie ; ses 6 voisines ont le parent) |
| `aaaHO20CastleSpiderCave` | 18858A, 18858B (géants hostiles « Castle Guard ») |

**Modification (ESP `orphan-hostiles`).** Ces cinq références reçoivent le même parent d'activation que leurs
semblables. Les araignées de la grotte sont conservées : l'auteur décrit la grotte comme une armada d'araignées à
combattre et à récolter après la quête. Les ennemis de la Transylvanie ne sont pas touchés (l'exception énoncée par
l'auteur).

**Sauvegardes existantes.** Le moteur déduit l'état d'un enfant de celui de son parent au chargement de la cellule, pour
les références que la sauvegarde n'a jamais activées ni désactivées elle-même. Si l'une d'elles est toujours là après la
mort du Comte : `prid xx271D54` puis `disable`.

**Test.** Après la mort du Comte, visitez les deux tours et la grotte aux araignées : ni squelette ni momie dans les
tours, ni géant dans la grotte ; les araignées sont toujours là.

---

## 6. Les compagnons se battent contre les résidents du château

![Les résidents et vos compagnons sont désormais alliés (en partie une hypothèse).](images/residents-factions.png)
*Les résidents et vos compagnons sont désormais alliés (en partie une hypothèse).*

**Symptôme.** Les compagnons et les résidents se mettent à se battre ; toute la salle s'en mêle.

**Causes.**
- Confirmé : la faction des résidents `HO20_CastleWorkerFaction` [299D44] n'est « Friend » qu'avec elle-même et n'a
  aucune relation avec les compagnons du joueur.
- Confirmé : Norman [299D41] est le seul résident hors de `PlayerFaction`, donc neutre envers les compagnons ; un
  compagnon agressif l'attaque à vue, et un coup perdu entraîne les autres.
- Confirmé : les résidents invoquent un Bone Guard (`HO20_BoneGuardSummon` [065BBB]) qui n'appartient à aucune faction.
- Confirmé : les coéquipiers résiduels laissés par [1](#1-un-familier-ne-part-pas-quand-on-le-renvoie) et les hostiles
  de [5](#5-les-ennemis-reviennent-dans-la-demeure-du-joueur) déclenchent des combats dans le château.
- Hypothèse : que l'ensemble explique ce que l'utilisateur a vu. Aucune cause racine unique n'a pu être reproduite hors
  du jeu.

**Modifications (ESP).**
- `resident-allies` : `HO20_CastleWorkerFaction` devient Ally avec elle-même, `PlayerFaction`, `PlayerFollowerFaction`
  et `CurrentFollowerFaction` ; Norman rejoint `PlayerFaction` comme les 17 autres résidents. Les factions vanilla ne
  sont pas touchées (USSEP et tous les mods de compagnons en dépendent).
- `bone-guard-summon` (hypothèse) : le Bone Guard rejoint `PlayerFaction` et `HO20_CastleWorkerFaction`. Seuls les 18
  résidents et le joueur (grimoire) peuvent l'invoquer, donc aucune invocation ennemie n'est affectée ; pour le Bone
  Guard du joueur, le changement ne fait aucune différence.

**Effet de bord.** Prendre chez Norman n'est plus un crime, comme pour les autres résidents.

**Test.** Dans la salle du château, avec un compagnon, frappez Norman une fois avec un sort faible : les résidents ne
se retournent pas contre le groupe. Pour arrêter une bagarre en cours : `prid <resident>`, `stopcombat`,
`stopcombatalarm`.

---

## 7. Musique du château dans tous les donjons, ou plus de musique du tout

![L'orgue ne fait plus déborder la musique du château dans tous les donjons.](images/music-leak-map.png)
*L'orgue ne fait plus déborder la musique du château dans tous les donjons.*

**Cause (confirmée).** `HO20_CastleOrganScript` empile des types de musique sur la pile de musique globale et ne les
retire jamais : `_NONE` (coupe toute la musique) pendant que l'orgue joue, puis `HO20_CastleEntrance` (priorité 50),
qui joue ensuite dans tous les donjons du jeu.

**Modifications.**
- `HO20_CastleOrganScript` : le silence ne dure que tant que la cellule de l'orgue est chargée, et la musique du château
  n'est plus empilée (les cellules du château la portent d'elles-mêmes).
- Quête de maintenance, au chargement : retire le push `HO20_CastleEntrance` qui a fuité, ainsi que le push `_NONE`
  laissé par un orgue encore réglé sur le silence alors que le joueur n'est pas dans sa cellule. La référence de
  l'orgue [407C1C] est rendue persistante pour que la quête puisse lire son état de n'importe où.

**Test.** Jouez de l'orgue, arrêtez, quittez le château et entrez dans n'importe quel donjon : la musique propre du
donjon joue.

---

## 8. Leo Belmont : renvoi sur un emplacement de compagnon vide

![Illustration : Leo Belmont, le crâne de voyage, le butin d'Ichigato et les zombies appariés.](images/small-fixes.png)
*Illustration : Leo Belmont, le crâne de voyage, le butin d'Ichigato et les zombies appariés.*

**Cause (confirmée).** `HO20_KatsController.DismissFollower` a le même défaut `None.IsDead() == False` que
[1](#1-un-familier-ne-part-pas-quand-on-le-renvoie).

**Modification.** `HO20_KatsController` : le renvoi ne fait rien sur un alias vide et le dit ; Leo est exclu de l'Import
de NFF tant qu'il suit par la quête du château.

**Test.** « Join me, I could use a mind like yours. », puis « Head back and wait for me at the castle » : Leo se
téléporte une fois, `getplayerteammate` sur lui vaut 0.

---

## 9. Petits correctifs de scripts

![Illustration : Leo Belmont, le crâne de voyage, le butin d'Ichigato et les zombies appariés.](images/small-fixes.png)
*Illustration : Leo Belmont, le crâne de voyage, le butin d'Ichigato et les zombies appariés.*

- `HO20_SkullScript` : le bouton « Back » du menu des villes du crâne de voyage affichait le menu principal sans gérer
  le choix, une impasse ; il rouvre maintenant le menu de voyage.
- `HO20_IchiLootScript` : chaque activation d'Ichigato réinitialisait l'étape 15 de la quête et ses objectifs ; seule la
  première activation du joueur fait désormais avancer la quête.
- `HO20_ZombiesAttackTogether` : `aeCombatState == 1 || 2` était toujours vrai, donc le partenaire attaquait le joueur à
  chaque changement d'état de combat, y compris en sortie de combat ; il ne se joint plus qu'à l'entrée en combat,
  contre la cible réelle, et seulement s'il est vivant et activé.

---

## 10. Les "deux références" du chien squelette

![Illustration : un seul Scourge, deux ID — PNJ de base 2B85C2, référence placée 2B85C3.](images/illustration-console-scourge.png)
*Illustration : un seul Scourge, deux ID — PNJ de base 2B85C2, référence placée 2B85C3.*

Il n'y a qu'un seul Scourge dans le jeu, la référence **[2B85C3]**. Son NPC de base est **[2B85C2]** : l'ID « voisin »
que la console affiche avec `help scourge`, et que `prid` refuse. Cliquer dans la salle du trône bondée tombe aussi sur
les araignées d'ambiance ou sur le chien en pleine téléportation. Les seuls vrais doublons étaient les copies de gardes
et d'araignées de la cellule de test, désormais désactivées
([4](#4-les-gardes-du-château-ne-peuvent-pas-attendre-et-ne-rentrent-jamais)).

---

## Non modifié

- Pas de zone de rencontre « ne se réinitialise jamais » : les marchands se réapprovisionnent et la grotte aux
  araignées se remplit de nouveau, comme prévu.
- Les ennemis de la Transylvanie : l'auteur les garde volontairement.
- Le `PotentialFollowerFaction` de Leo : aucune réplique de recrutement étrangère n'a été trouvée pour lui.
- Les priorités de musique des cellules du château.
