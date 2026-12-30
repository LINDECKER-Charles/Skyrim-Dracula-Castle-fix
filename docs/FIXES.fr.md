# Correctifs

[English](FIXES.md) | **Français**

Tous les correctifs de Dracula's Castle Fix, pour Dracula's Castle **v2b** (Nexus 53976). Chaque entrée donne le
symptôme, la cause racine et sa preuve, ce que le patch modifie, un statut, et comment le tester en jeu.

- **Confirmé** : la cause est établie à partir des données du plugin ou des scripts, et la modification la supprime.
- **Hypothèse** : un contributeur plausible que les données seules n'établissent pas ; la modification est sans danger si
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
| [5](#5-les-ennemis-reviennent-dans-la-demeure-du-joueur) | Les ennemis reviennent dans la demeure du joueur, et autour | ESP + scripts | Confirmé |
| [6](#6-les-compagnons-se-battent-contre-les-résidents-du-château) | Les compagnons se battent contre les résidents du château | ESP + script | En partie hypothèse |
| [7](#7-musique-du-château-dans-tous-les-donjons-ou-plus-de-musique-du-tout) | Musique du château dans tous les donjons, ou plus de musique du tout | ESP + scripts | Confirmé |
| [8](#8-leo-belmont--renvoi-sur-un-emplacement-de-compagnon-vide) | Leo Belmont : renvoi sur un emplacement de compagnon vide | script | Confirmé |
| [9](#9-petits-correctifs-de-scripts) | Menu du crâne, butin d'Ichi, zombies | scripts | Confirmé |
| [10](#10-les-deux-références-du-chien-squelette) | « Deux références » pour le chien squelette | ESP + docs | Expliqué |
| [11](#11-compagnons-coincés-sous-le-pont-de-lentrée) | Compagnons coincés sous le pont de l'entrée | ESP + script | Cause confirmée, la façon dont ils y arrivent est une hypothèse |
| [12](#12-la-porte-dentrée-demande-une-clé) | La porte d'entrée demande une clé | ESP + scripts | Confirmé |
| [13](#13-trouver-ichigato-ne-fait-pas-avancer-la-quête) | Trouver Ichigato ne fait pas avancer la quête | scripts | Confirmé |
| [14](#14-la-statue-de-nocturne-traverse-le-plafond-avec-daedric-shrines) | La statue de Nocturne traverse le plafond avec Daedric Shrines | ESP + script | Confirmé |
| [15](#15-les-résidentes-sadossent-dans-le-mur) | Les résidentes s'adossent dans le mur | ESP | Confirmé |
| [16](#16-la-quête-de-leo-ne-quitte-jamais-les-quêtes-actives) | La quête de Leo ne quitte jamais les quêtes actives | ESP + scripts | Confirmé |
| [17](#17-enhanced-solitude-sur-le-site-du-château) | Enhanced Solitude sur le site du château | ESP optionnels | Confirmé |

La quête de maintenance `DCF_MaintenanceQuest` (nouvel enregistrement, activée au démarrage) répare à chaque chargement
de partie l'état que les scripts d'origine ont laissé dans les sauvegardes existantes. Elle est décrite avec les
correctifs qu'elle complète.

---

## 1. Un familier ne part pas quand on le renvoie

![Illustration : « Wait for me at the castle » renvoie désormais chez lui le familier à qui l'on parle.](images/scourge-dismissal.jpg)
*Illustration : « Wait for me at the castle » renvoie désormais chez lui le familier à qui l'on parle.*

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

![Illustration : la salle du trône. Rentré chez lui, un familier ne rejoue plus le portail à chaque redémarrage de l'IA.](images/throne-room.jpg)
*Illustration : la salle du trône. Rentré chez lui, un familier ne rejoue plus le portail à chaque redémarrage de l'IA.*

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

![Illustration : Pazuzu. Le recruter pendant que Scourge vous suit renvoie désormais d'abord Scourge chez lui.](images/pazuzu.jpg)
*Illustration : Pazuzu. Le recruter pendant que Scourge vous suit renvoie désormais d'abord Scourge chez lui.*

**Cause (confirmée).** Le château n'a qu'un alias `Animal` pour ses quatre familiers. Recruter un deuxième force l'alias
sur lui ; le premier garde son drapeau de coéquipier et continue de suivre, sans dialogue du château pour le renvoyer.

**Modification.** `HO20_CastleFollowerScript.SetAnimal` renvoie le familier déjà dans l'alias (comme en
[1](#1-un-familier-ne-part-pas-quand-on-le-renvoie)) avant de prendre le nouveau.

**Test.** Recrutez Scourge, puis Pazuzu : Scourge se téléporte chez lui et `getplayerteammate` sur `prid xx2B85C3` vaut
0.

---

## 4. Les gardes du château ne peuvent pas attendre et ne rentrent jamais

![Illustration : les gardes du château proposent de nouveau « Stay here for a bit. ».](images/castle-guards.jpg)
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

![Illustration : le Comte dans ses quartiers. Sa mort vide le château de ses ennemis.](images/count.jpg)
*Illustration : le Comte dans ses quartiers. Sa mort vide le château de ses ennemis.*

![Illustration : la grotte aux araignées après la mort du Comte, avant et avec le correctif (ses araignées, gardées exprès, sont hors champ).](images/spider-cave.jpg)
*Illustration : la grotte aux araignées après la mort du Comte, avant et avec le correctif (ses araignées, gardées exprès, sont hors champ).*

**Symptôme.** Après la mort du Comte, des ennemis attaquent encore dans le château, dont des géants nommés « Castle
Guard » qui combattent le groupe du joueur. Certains n'apparaissent que des jours après le dernier combat. Autour du
château en Transylvanie, rien ne part jamais.

**Cause (confirmée).** Tous les acteurs du plugin ont été classés, soit 260. La mort du Comte active
`HO20_CountDeathMarker` [299D46] ; 85 ennemis l'utilisent comme parent d'activation (état opposé) et disparaissent : 66 à
l'intérieur du château, 19 sur ses ponts et à son entrée près de Solitude. Trois groupes y échappent :

1. Cinq références hostiles du château étaient restées sans ce parent :

   | Cellule | Références |
   |---|---|
   | `aaaHO20CastleTower5` | 271D54 (squelette), 271D5C (momie) |
   | `aaaHO20CastleTower3` | 06B9E6 (momie ; ses 6 voisines ont le parent) |
   | `aaaHO20CastleSpiderCave` | 18858A, 18858B (géants hostiles « Castle Guard ») |

2. Le parent ne tient pas pour de bon. Dans des sauvegardes faites en entrant dans la grande salle après quelques jours
   d'absence, 9 de ses ennemis étaient de nouveau actifs alors que leur parent dit toujours le contraire :
   2391A1, 239416, 252BD9, 2B8510, 2B8511, 2E62E2, 2F061B, 2F061D, 2B8506. Ils sont de nouveau désactivés une fois le
   joueur parti. Rien ne les distingue dans leurs records : n'importe quel autre peut donc revenir de la même façon.
3. Les 53 ennemis autour du château en Transylvanie n'ont aucun parent : squelettes, ennemis des ponts, guerriers déchus,
   loups-garous, poissons carnassiers.

**Modification.**

- ESP `orphan-hostiles` : les cinq références reçoivent le même parent d'activation que leurs semblables.
- ESP `lingering-enemies` et script `DCF_CastleEnemy` : chacun des 143 ennemis vérifie, dès qu'il est chargé, s'il devrait
  être parti. Si oui, il cesse le combat et part dans une cellule fermée de l'auteur. Il n'est pas tué : aucun script de
  mort ni aucune étape de quête ne se déclenche. Avant la mort du Comte, le script ne fait rien.
- ESP `lingering-enemies` et script `DCF_Transylvania` : les 53 ennemis de la Transylvanie partagent un nouveau parent
  d'activation, `DCF_TransylvaniaEnemiesMarker`, désactivé une fois le Comte mort.
- La liste fait partie du build : il échoue si un acteur du plugin n'est ni un ennemi connu, ni gardé pour une raison
  écrite (résidents, familiers, gardes, Leo, le Comte, les araignées de la grotte).

**Les ennemis de la Transylvanie : une option.** Le mod d'origine les garde après la quête. Pour les retrouver, utilisez
*Keep the enemies of Transylvania* dans le menu SkyUI (MCM), ou `set DCF_TransylvaniaEnemiesStay to 1` dans la console,
puis sauvegardez et rechargez. Le choix peut changer à tout moment.

**Conservé.** Les araignées de la grotte : l'auteur décrit celle-ci comme une armada d'araignées à combattre et à récolter
après la quête.

**Sauvegardes existantes.** Le moment de l'installation ne compte pas : l'état est recalculé à chaque chargement, à chaque
entrée ou sortie du château, et par chaque ennemi quand il est chargé.

**Avec [Transylvania Start](https://www.nexusmods.com/skyrimspecialedition/mods/205248).** Compatible, dans n'importe quel
ordre de chargement. Cet add-on apporte ses propres copies des 19 ennemis extérieurs, avec la même vérification.

**Test.** Sur une sauvegarde où le Comte est mort :
1. Passez 31 jours loin du château (`set timescale to 10000` un instant, ou *attendre*), puis traversez la grande salle,
   l'armurerie, la galerie et les cinq tours : aucun ennemi, et personne ne se bat.
2. Visitez la grotte aux araignées : aucun géant, les araignées sont toujours là.
3. En Transylvanie, faites le tour du château : ni squelette, ni loup-garou, ni ennemi des ponts. Activez *Keep the enemies
   of Transylvania* : ils sont de retour. Désactivez : ils sont partis.
4. Sur une sauvegarde où le Comte est vivant, chaque ennemi est à son poste.

---

## 6. Les compagnons se battent contre les résidents du château

![Illustration : la grande salle. Ses résidents et vos compagnons sont désormais alliés (en partie une hypothèse).](images/great-hall.jpg)
*Illustration : la grande salle. Ses résidents et vos compagnons sont désormais alliés (en partie une hypothèse).*

**Symptôme.** Les compagnons et les résidents se mettent à se battre ; toute la salle s'en mêle.

**Causes.**
- Confirmé : la faction des résidents `HO20_CastleWorkerFaction` [299D44] n'est « Friend » qu'avec elle-même et n'a
  aucune relation avec les compagnons du joueur.
- Confirmé : Norman [299D41] est le seul résident hors de `PlayerFaction`, donc neutre envers les compagnons ; un
  compagnon agressif l'attaque à vue, et un coup perdu entraîne les autres.
- Confirmé : les résidents invoquent un Bone Guard (`HO20_BoneGuardSummon` [065BBB]) qui n'appartient à aucune faction.
- Confirmé : les coéquipiers résiduels laissés par [1](#1-un-familier-ne-part-pas-quand-on-le-renvoie) et les hostiles
  de [5](#5-les-ennemis-reviennent-dans-la-demeure-du-joueur) déclenchent des combats dans le château.
- Hypothèse : que l'ensemble explique ce que l'utilisateur a vu. Les données seules n'établissent pas de
  cause racine unique.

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

![Illustration : l'orgue ne fait plus déborder la musique du château dans tous les donjons.](images/organ.jpg)
*Illustration : l'orgue ne fait plus déborder la musique du château dans tous les donjons.*

**Symptômes.**
- Après avoir joué de l'orgue : la musique du château dans tous les donjons, ou plus aucune musique dans tout le jeu.
- Avec la version 1.0.0 de ce patch : pas de musique dans le château.
- La musique du château s'arrête pendant les combats.
- Certaines salles restent muettes jusqu'à trois minutes et demie, comme la seconde moitié de la tour du portail.
- La musique de Bordeciel joue sur les passages extérieurs entre les tours.

**Causes (confirmées).**
- `HO20_CastleOrganScript` empile des types de musique sur la pile de musique globale et ne les retire jamais : `_NONE`
  (coupe toute la musique) à une utilisation de l'orgue, `HO20_CastleEntrance` à la suivante, qui joue ensuite dans tous
  les donjons du jeu.
- `MusicType.Remove()` retire une entrée du type dans la file du moteur, quel qu'en soit l'auteur : un script, ou la
  cellule où se trouve le joueur. Le moteur n'ajoute l'entrée d'une cellule que lorsque le type de musique change d'une
  cellule à l'autre, et les salles du château partagent le même. La version 1.0.0 appelait `Remove()` à chaque entrée
  dans la grande salle et à chaque chargement, ce qui rendait tout le château muet.
- Le moteur joue le type dont la valeur de priorité est la plus basse : la musique de combat (2) l'emporte sur celle du
  château (50).
- Un type de musique attend la fin du précédent, sauf s'il porte le drapeau « Ducks Current Track », comme la musique de
  combat. Sur les passages, le précédent est `MUSExploreTundra` [0B9DCB] ; quand il joue une de ses 11 pistes de type
  palette, il n'est « fini » qu'une fois écoulée toute la durée de la piste (120 ou 210 secondes), alors que le son s'est
  déjà éteint. Une tour où l'on entre de l'extérieur entre-temps est muette, et la salle suivante aussi, car l'attente
  continue. C'est ainsi que le moteur fonctionne ; que ce soit le silence entendu dans la tour du portail est probable,
  pas prouvé.
- Les passages sont dans des cellules de Tamriel (`0092FC`, `0092DB`, `0092BB`...), sans musique propre : ils jouent celle
  de la région.

**Modifications.**
- `HO20_CastleOrganScript` : n'ajoute ni ne retire la musique du château, que les cellules du château portent
  d'elles-mêmes ; le silence de l'orgue ne dure que tant que sa cellule est chargée.
- Quête de maintenance : retire le push `HO20_CastleEntrance` qui a fuité seulement hors du château et de la
  Transylvanie, dont c'est la musique ; si la partie a été chargée dans le château ou à côté, dès que le joueur s'en éloigne. Au
  chargement, elle retire aussi un silence de l'orgue resté hors de sa cellule. La référence de l'orgue [407C1C] est
  rendue persistante pour que la quête puisse lire son état de n'importe où.
- ESP `castle-music` : `HO20_CastleEntrance` [0DD15E] et `HO20_CastleUnderground` [3CAF89] passent de la priorité 50 à 1,
  donc continuent pendant les combats. L'orgue utilise un nouveau type silencieux, `DCF_OrganSilence` (priorité 0), car
  `_NONE` (5) ne l'emporte plus sur eux. Aucun type de musique vanilla n'est modifié.
- ESP `castle-music` : les deux types du château reçoivent « Ducks Current Track » avec l'atténuation de la musique de
  combat (100 dB), donc démarrent aussitôt, quelle que soit la musique en cours.
- ESP `walkway-music` : `DCF_WalkwayMusic`, copie du `HO20_CastleEntrance` corrigé. La quête de maintenance l'ajoute tant
  que le joueur est sur les passages (dans l'emprise du château, au-dessus de -6000 ; le sol est sous -12700) et la retire
  dès qu'il n'y est plus. Le contrôle démarre aux portes du château ou au chargement, et ne se répète, toutes les 2
  secondes, que sur les passages. C'est un type à part, car `Remove()` pourrait sinon retirer la musique d'une salle du
  château. Aucune cellule ni aucun monde n'est modifié.

**Effets de bord.** Les courts jingles vanilla (découverte, récompense) déclenchés dans le château peuvent jouer à la
sortie. La musique du château couvre aussi les combats en Transylvanie, et l'orgue coupé fait taire la musique de combat
dans la grande salle. Un nouveau morceau commence à chaque porte entre une tour et un passage. Le pont et la porte d'entrée
gardent la musique de Bordeciel.

**Test.**
1. Entrez dans le château, traversez plusieurs salles, sauvegardez à l'intérieur et rechargez : la musique du château
   continue.
2. Combattez n'importe quel ennemi, jusqu'au Comte : elle ne s'arrête pas.
3. Sortez à pied, par voyage rapide et par le crâne de voyage, puis entrez dans n'importe quel donjon : la musique propre
   du donjon joue.
4. Après la mort du Comte, utilisez l'orgue : la grande salle devient silencieuse, pas les autres salles. Utilisez-le de
   nouveau : la musique revient.
5. Montez par les tours, les passages extérieurs et les deux moitiés de la tour du portail : la musique du château joue
   partout, une ou deux secondes au plus après chaque porte. Recommencez après une minute d'attente devant la porte
   d'entrée.
6. Sur un passage, sauvegardez et rechargez : la musique du château joue. Puis tombez, voyagez rapidement ou utilisez le
   crâne de voyage de là : en quelques secondes, la musique de Bordeciel reprend.

---

## 8. Leo Belmont : renvoi sur un emplacement de compagnon vide

**Cause (confirmée).** `HO20_KatsController.DismissFollower` a le même défaut `None.IsDead() == False` que
[1](#1-un-familier-ne-part-pas-quand-on-le-renvoie).

**Modification.** `HO20_KatsController` : le renvoi ne fait rien sur un alias vide et le dit ; Leo est exclu de l'Import
de NFF tant qu'il suit par la quête du château.

**Test.** « Join me, I could use a mind like yours. », puis « Head back and wait for me at the castle » : Leo se
téléporte une fois, `getplayerteammate` sur lui vaut 0.

---

## 9. Petits correctifs de scripts

![Illustration : le crâne de voyage, dont le bouton « Back » rouvre le menu de voyage.](images/travel-skull.jpg)
*Illustration : le crâne de voyage, dont le bouton « Back » rouvre le menu de voyage.*

- `HO20_SkullScript` : le bouton « Back » du menu des villes du crâne de voyage affichait le menu principal sans gérer
  le choix, une impasse ; il rouvre maintenant le menu de voyage.
- `HO20_IchiLootScript` : chaque activation d'Ichigato réinitialisait l'étape 15 de la quête et ses objectifs ; la quête
  n'avance désormais qu'une fois (voir [13](#13-trouver-ichigato-ne-fait-pas-avancer-la-quête)).
- `HO20_ZombiesAttackTogether` : `aeCombatState == 1 || 2` était toujours vrai, donc le partenaire attaquait le joueur à
  chaque changement d'état de combat, y compris en sortie de combat ; il ne se joint plus qu'à l'entrée en combat,
  contre la cible réelle, et seulement s'il est vivant et activé.

---

## 10. Les "deux références" du chien squelette

![Illustration : un seul Scourge, deux ID : PNJ de base 2B85C2, référence placée 2B85C3.](images/scourge.jpg)
*Illustration : un seul Scourge, deux ID : PNJ de base 2B85C2, référence placée 2B85C3.*

Il n'y a qu'un seul Scourge dans le jeu, la référence **[2B85C3]**. Son NPC de base est **[2B85C2]** : l'ID « voisin »
que la console affiche avec `help scourge`, et que `prid` refuse. Cliquer dans la salle du trône bondée tombe aussi sur
les araignées d'ambiance ou sur le chien en pleine téléportation. Les seuls vrais doublons étaient les copies de gardes
et d'araignées de la cellule de test, désormais désactivées
([4](#4-les-gardes-du-château-ne-peuvent-pas-attendre-et-ne-rentrent-jamais)).

---

## 11. Compagnons coincés sous le pont de l'entrée

**Symptôme.** À l'entrée du château à Solitude, les compagnons se retrouvent sous le pont et y restent.

**Cause.**
- Confirmé : le navmesh du sol [5CB57F] passe sous le pont [1C4436], où il ne reste que 10 à 125 unités de hauteur sur
  presque toute la longueur. Un acteur en demande environ 128. Pour le jeu, ce sol est praticable ; un compagnon qui s'y
  engage ne peut plus avancer.
- Confirmé : le marqueur où arrive le voyage rapide [23A0DA] est sur le pont, juste au-dessus de ce sol.
- Hypothèse : les compagnons y arrivent quand le jeu les place autour du joueur, ou en prenant le chemin le plus court.

**Modifications (ESP + script).**
- `DCF_BridgeNavcut` : une boîte invisible coupe le navmesh sous la partie basse du pont. Le passage côté château, le
  seul assez haut, reste ouvert : c'est la sortie du terrain au sud du pont.
- `DCF_BridgeRescueTrigger` (script `DCF_BridgeRescue`) : un compagnon qui reste environ 5 secondes sous le pont pendant
  que le joueur est dessus est ramené au bout du pont.
- Les deux suivent le pont : ils sont inactifs quand le château est en Transylvanie. Le pont de Transylvanie n'a pas de
  sol praticable sous lui.

**Ordre de chargement.** Les deux références sont en Tamriel : le patch porte donc les records de ce monde et de sa
cellule persistante, copiés sans changement depuis `DraculasCastle.esp`. Chargez le patch juste après
`DraculasCastle.esp`, avant les mods qui modifient le monde lui-même.

**Test.**
1. Voyagez rapidement jusqu'au château avec un compagnon, puis marchez jusqu'à la porte : il traverse le pont.
2. Au milieu du pont, `prid <compagnon>`, `moveto player`, puis `setpos z -13700` : le compagnon est de retour au bout
   du pont en 10 secondes environ.

---

## 12. La porte d'entrée demande une clé

**Symptôme.** La porte d'entrée du château est verrouillée et indique qu'il faut une clé. Il n'en faut pas : une chaîne,
à droite de la porte, l'ouvre, et elle passe facilement inaperçue.

**Cause (confirmée).**
- `HO20_CastleFrontDoorRef` [0CDDA8] a un verrou de niveau 255 avec la clé `HO20_HalloweenKey` [057AAA] : le jeu affiche
  donc son message de clé requise.
- L'entrée prévue passe par la chaîne [187595] (`HO20_FrontDoorScript`) : elle déverrouille la porte, puis laisse sa
  place à `HO20_DoorbellSol` [0A89CE], qui verrouille et déverrouille la porte ensuite.

**Modifications.**
- Nouvelle quête `DCF_FrontDoorQuest` (script `DCF_FrontDoor`) : met la porte dans l'état que laisse la première chaîne,
  déverrouillée et avec la deuxième chaîne en place. Elle le fait une fois, puis seulement quand le réglage change : une
  porte reverrouillée avec la chaîne reste verrouillée.
- Le record de la porte n'est pas surchargé : son niveau de verrou et sa clé restent pour le comportement d'origine.
- Sur une sauvegarde où vous aviez reverrouillé la porte, elle est déverrouillée une seule fois, au premier chargement
  avec cette version.

**Option.** *Lock the front door*, désactivée par défaut, dans la page *Dracula's Castle Fix* du menu SkyUI (MCM),
verrouille la porte comme dans le mod d'origine : la chaîne l'ouvre. SkyUI est facultatif : sans lui, entrez
`set DCF_FrontDoorLocked to 1` dans la console, puis sauvegardez et rechargez (`0` pour le réglage par défaut).

**Test.**
1. Sur une sauvegarde où la chaîne n'a jamais été tirée, activez la porte : elle s'ouvre, sans message de clé.
2. Verrouillez-la avec la chaîne, sauvegardez et rechargez : elle est toujours verrouillée.
3. Activez *Lock the front door* : la porte est verrouillée et la chaîne l'ouvre. Désactivez l'option : la porte est
   déverrouillée.
4. Envoyez le château en Transylvanie, changez l'option, puis ramenez-le : aucune chaîne ne flotte à Solitude, et la
   porte suit l'option.

---

## 13. Trouver Ichigato ne fait pas avancer la quête

**Symptôme.** L'ami de Leo est trouvé dans le château et son badge pris, mais « A Horrible Night to Have a Curse » reste
sur « Find Leo's Friend ».

**Cause (confirmée).** L'étape 15 n'est posée que par `HO20_IchiLootScript.OnActivate`, sur le corps [2955B4]. Un butin
pris sans activer le corps laisse la quête à l'étape 10. Les menus de fouille comme QuickLoot IE prennent les objets de
cette façon.

**Modifications.**
- `HO20_IchiLootScript` (propriétés inchangées) : la quête avance quand le joueur active le corps ou y prend le Soul
  Reaper Badge [2955B3], selon ce qui arrive en premier, et une seule fois.
- Si l'histoire a déjà dépassé l'étape 15 (tuer les nécromanciens de la salle pose l'étape 25), l'étape n'est pas
  touchée : « Find Leo's Friend » est terminé, et « Talk to Leo » s'affiche tant qu'il a encore des répliques à ce sujet
  (avant l'étape 35).
- Quête de maintenance, au chargement : une sauvegarde où le joueur porte le badge sans que la quête ait avancé est
  rattrapée.

**Sauvegardes existantes.** Si le badge a été rangé ou utilisé pour fabriquer un objet, activez le corps une fois.

**Test.**
1. À l'étape 10, prenez le badge, avec ou sans menu de fouille : « Find Leo's Friend » se termine, « Talk to Leo »
   apparaît, et `getstage xx118555` vaut 15.
2. Activez de nouveau le corps : rien ne change.
3. Chargez une sauvegarde où le badge a déjà été pris à l'étape 10 : la quête avance au chargement.

---

## 14. La statue de Nocturne traverse le plafond avec Daedric Shrines

**Symptôme.** Avec *Daedric Shrines - All in One*, la statue de Nocturne de la grande salle traverse le plafond et
dépasse de son autel.

**Cause (confirmée).** La référence [2393DE] utilise l'activateur vanilla `ShrineOfNocturnal` [10E8B0:Skyrim.esm], placé
et mis à l'échelle (1,27) pour la statue vanilla. Le mod donne à cet activateur un modèle environ deux fois plus grand,
avec une autre origine.

**Modifications (ESP + script).**
- `DCF_NocturnalReplacerShrine` : une deuxième référence du même activateur, à l'échelle 0,62 et centrée sur l'autel. La
  statue garde le modèle du mod, et le sanctuaire sa bénédiction.
- `DCF_NocturnalReplacerMarker` échange les deux références : la quête de maintenance l'active au chargement quand
  `man_DaedricShrines.esp` est présent. Sans le mod, la statue d'origine reste où l'auteur l'a mise.

**Test.** Avec le mod, dans la grande salle : la statue est sur l'autel, bien sous le plafond, et donne sa bénédiction.
Sans lui (nouvelle partie, `coc aaaHO20CastleEntranceNew`) : la statue vanilla est à sa place d'origine.

---

## 15. Les résidentes s'adossent dans le mur

**Symptôme.** Une fois le Comte mort, les résidentes adossées aux murs de l'entrée (dont Clarice et Buffy) sont en
partie dans le mur.

**Cause (confirmée).** Elles sont en « bac à sable » et utilisent les deux `WallLeanMarker` vanilla du château, [407C2A]
et [407C2B], de part et d'autre de l'entrée. Tous deux sont à 6,5 unités devant le mur à cheminée [248906], [248902] à
hauteur du corps, et leur origine est 9,5 unités à l'intérieur de sa plinthe. Sur les marqueurs d'appui de `Skyrim.esm`
et `Dawnguard.esm`, le mur est à environ 20 unités derrière le marqueur (médiane de 47, et 21 contre un mur plat) : les
actrices du château se tiennent environ 14 unités trop en arrière.

**Modifications (ESP).**
- [407C2A] et [407C2B] s'écartent du mur de 14,5 unités (Y de -4377,5 à -4363), ce qui place le mur 21 unités derrière
  eux et leur origine 5 unités devant la plinthe. Rien d'autre ne change.

Les marqueurs sont relus des plugins au chargement de l'entrée : une sauvegarde existante reçoit les nouvelles places.
Une résidente déjà adossée au moment de la sauvegarde peut rester à l'ancienne jusqu'à ce qu'elle s'éloigne et revienne.

**Test.** Après la mort du Comte, ou avec `coc aaaHO20CastleEntranceNew` puis `prid xx1D46CF`, `enable` : attendre près
des deux cheminées qu'une résidente s'y adosse. Son dos touche le mur sans y entrer.

---

## 16. La quête de Leo ne quitte jamais les quêtes actives

**Symptôme.** Une fois l'histoire finie, « A Horrible Night to Have a Curse » reste pour toujours dans les quêtes
actives, avec l'objectif « Track Leo ».

**Cause (confirmée).**
- L'histoire se termine à l'étape 65, posée par la dernière discussion avec Leo. Aucune étape de la quête [118555] ne
  porte le drapeau « Complete Quest » et aucun script ne la termine.
- C'est aussi cette quête qui fait de Leo un compagnon : elle porte son alias, ses dialogues et les conditions de ses
  packages. L'étape 65 affiche « Track Leo » sur cet alias, qui ne contient Leo que tant qu'il vous suit : une fois Leo
  renvoyé, l'objectif n'a plus de marqueur.

**Modifications (ESP + scripts).**
- Nouvelle quête `DCF_LeoJournalQuest` (script `DCF_LeoJournal`), de type divers, avec un seul objectif : « Track Leo ».
  Elle applique les deux options ci-dessous, une fois l'étape 65 faite.
- La quête de Leo est terminée, jamais arrêtée, et son enregistrement n'est pas modifié. Ses dialogues et ses packages
  ne lisent que son étape, qui ne change pas : on peut toujours le recruter, le renvoyer et le faire attendre.
- `HO20_KatsController` (propriétés inchangées) : demander à Leo d'attendre réaffichait « Find Leo's Friend » ; ce n'est
  plus le cas une fois la quête terminée.

**Options.** Dans la page *Dracula's Castle Fix* du menu SkyUI (MCM), grisées tant que l'histoire n'est pas finie. Par
défaut, le journal est celui du mod d'origine. SkyUI est facultatif : sans lui, réglez la variable globale dans la
console, puis sauvegardez et rechargez.
- *Move Leo's quest to completed*, désactivée par défaut (`set DCF_LeoStoryCompleted to 1`) : la quête passe dans les
  quêtes terminées, et « Track Leo » dans les objectifs divers. **C'est définitif** : les scripts ne peuvent pas rouvrir
  une quête terminée, et remettre la variable à 0 ne change rien. Le nouvel objectif suit Leo même quand il est renvoyé.
- *Track Leo*, activée par défaut (`set DCF_LeoTrackerHidden to 1` pour la couper) : désactivée, l'objectif et son
  marqueur disparaissent, que la quête soit terminée ou non. Elle peut être changée à tout moment.

**Test.**
1. Sur une sauvegarde où l'histoire n'est pas finie, les deux options sont grisées.
2. Sur une sauvegarde à l'étape 65 (`getstage xx118555`), désactivez *Track Leo* : l'objectif disparaît. Réactivez-la :
   il revient.
3. Activez *Move Leo's quest to completed* et acceptez : la quête est avec les quêtes terminées, « Track Leo » est dans
   les objectifs divers et, une fois coché dans le journal, son marqueur mène à Leo, compagnon ou renvoyé.
4. Recrutez Leo, faites-le attendre, suivre, puis renvoyez-le : il obéit, et « Find Leo's Friend » ne revient pas.
5. Désactivez *Track Leo*, sauvegardez et rechargez : il ne reste rien sur Leo dans les quêtes actives ni dans les
   objectifs divers.

---

## 17. Enhanced Solitude sur le site du château

**Symptôme.** Avec [Enhanced Solitude SSE](https://www.nexusmods.com/skyrimspecialedition/mods/27816) ou [Enhanced Solitude Docks](https://www.nexusmods.com/skyrimspecialedition/mods/28349), les PNJ s'arrêtent ou font des
détours autour de la rive en face des docks. Avec les Docks, une ferme et un bidonville se trouvent dans le château.
Déplacer le château en Transylvanie ne répare pas la rive.

**Cause (confirmée).**
- Le château de Solitude suit un marqueur [4FE88B] : ses objets disparaissent quand il part. Le sol (LAND) et les chemins
  des PNJ (navmesh) ne le peuvent pas : ils sont les mêmes quel que soit l'état du marqueur.
- `DraculasCastle.esp` modifie 18 navmeshes du jeu autour de Solitude, dont celui de la rive [0C48BA], qu'il supprime, et
  pose les siens à la place. Les deux autres mods modifient une partie des mêmes navmeshes. Le dernier plugin chargé gagne
  chacun d'eux, et ses voisins mènent alors à des triangles absents : 6 liens cassés de plus avec Enhanced Solitude, et
  151 de plus avec les Docks, ou 38 quand les Docks se chargent en dernier.
- Les Docks construisent sur le site même du château.

**Changements (deux plugins optionnels, un par mod).**
- Les 18 navmeshes sont ceux du jeu sans le château, avec les changements de l'autre mod. Ceux que le château posait au sol
  sont mis hors de portée. Celui de son pont garde le tablier et l'escalier, reliés à la rive au pied des marches. Plus
  aucun lien n'est cassé, hormis ceux qui le sont déjà sans Dracula's Castle.
- 20 coupes de navmesh (`DCF_SiteNavcut01` à `20`) suivent le château : tant qu'il est à Solitude, elles ferment le sol qu'il
  occupe. Les maisons de Hearthfire ferment le leur de la même façon. Une dernière fait l'inverse : elle ferme l'escalier du
  pont quand le château est parti.
- Docks : 380 objets, habitants et animaux du site sont absents tant que le château s'y trouve, et reviennent quand il
  part. Le sol est celui des Docks, avec les quelques hauteurs dont le château a besoin. Les gardes de Solitude gardent les
  alliés que chacun des deux mods leur donne.

**Lequel choisir.** L'installeur sélectionne le bon quand le mod est actif. *Enhanced Solitude Docks* couvre aussi *Enhanced Solitude* : jamais les deux.
Chargez-le juste après le dernier des deux, `DraculasCastle.esp` ou l'autre mod, et avant les mods qui modifient l'eau, le
terrain ou le monde de Tamriel lui-même : il embarque les records de ce monde et de 15 de ses cellules au plus, tirés de
`DraculasCastle.esp`. Les deux plugins sont faits à partir d'Enhanced Solitude 2.8b, dont la 3.1 ne diffère pas autour du
château, et des Docks 3.6.0.

**Avec [Transylvania Start](https://www.nexusmods.com/skyrimspecialedition/mods/205248).** Compatible : le château n'est
jamais à Solitude, le site appartient donc à Enhanced Solitude dès le début. Les patrouilles de cet add-on et l'endroit où il
vous ramène sont sur la rive réparée.

**Conservé.**
- Le sol ne suit pas le château : devant lui et au pied de son escalier, il reste jusqu'à 136 unités plus bas que dans le
  jeu.
- La maison que répare une quête des Docks apparaît avec cette quête. Tant que le château est à Solitude, elle se trouve en
  partie dans la tour nord.
- `DraculasCastle.esp` annule déjà les changements d'USSEP sur 4 des 18 navmeshes. Le plugin pour Enhanced Solitude, qui
  n'exige pas USSEP, ne les rétablit pas ; celui des Docks, si.

**Test.** Sur une sauvegarde à part, `prid xx4FE88B` puis `disable` fait partir le château de Solitude, et `enable` le ramène.
1. Château à Solitude, avec un compagnon : faites le tour du château, puis montez à la porte d'entrée. Personne n'entre dans
   les murs, et le compagnon monte l'escalier. Avec les Docks, il n'y a ni ferme ni bidonville.
2. Château parti : traversez son site avec le compagnon, qui suit partout. Avec les Docks, la ferme, le bidonville et leurs
   habitants sont là.
3. Voyagez ailleurs puis revenez, dans les deux cas : rien ne change.

---

## Non modifié

- Pas de zone de rencontre « ne se réinitialise jamais » : les marchands se réapprovisionnent et la grotte aux
  araignées se remplit de nouveau, comme prévu.
- Les araignées de la grotte : l'auteur les garde volontairement, pour les combattre et les récolter après la quête.
- Le `PotentialFollowerFaction` de Leo : aucune réplique de recrutement étrangère n'a été trouvée pour lui.
