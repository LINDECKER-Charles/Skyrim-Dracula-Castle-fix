<p align="center"><img src="docs/images/banner.jpg" alt="Dracula's Castle Fix : des correctifs pour Dracula's Castle d'ayrasci" width="100%"></p>

# Dracula's Castle Fix

[English](README.md) | **Français**

[![CI](https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/actions/workflows/ci.yml/badge.svg)](https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/actions/workflows/ci.yml)
[![CodeQL](https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/actions/workflows/codeql.yml/badge.svg)](https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/actions/workflows/codeql.yml)
[![Licence : GPL-3.0-or-later](https://img.shields.io/badge/licence-GPL--3.0--or--later-blue.svg)](LICENSE)

Un patch pour [Dracula's Castle](https://www.nexusmods.com/skyrimspecialedition/mods/53976) d'ayrasci (v2b), pour
Skyrim Special Edition et Anniversary Edition. Il corrige les familiers qui ne partent pas quand on les renvoie, le
bruit de portail permanent, les gardes du château qui ne peuvent pas attendre, les ennemis qui réapparaissent dans la
demeure du joueur, les compagnons qui se battent contre les résidents ou restent coincés sous le pont de l'entrée, la
musique du château qui déborde dans tous les donjons, que les combats coupent ou qui manque dans certaines salles, la
porte d'entrée qui demande une clé, la quête de Leo qui n'avance pas ou ne quitte jamais le journal, et quelques bugs de
scripts. Il livre un `DraculasCastleFix.esp` flaggé ESL qui exige `DraculasCastle.esp`, plus des scripts Papyrus
recompilés. Aucun asset du mod d'origine n'est redistribué.

Téléchargez-le sur [Nexus Mods](https://www.nexusmods.com/skyrimspecialedition/mods/204680), ou prenez
`DraculasCastleFix-<version>.zip` (et `SHA256SUMS.txt`) dans les
[releases](https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/releases).

## Fonctionnalités

- Chaque correctif est documenté, avec sa cause, sa preuve et son test en jeu : voir [docs/FIXES.fr.md](docs/FIXES.fr.md).
- Fonctionne sur une sauvegarde en cours : une quête de maintenance répare à chaque chargement l'état que les scripts
  d'origine ont laissé.
- SKSE inutile. Avec SkyUI, le menu *Dracula's Castle Fix* (MCM) a des options pour reverrouiller la porte d'entrée,
  passer la quête finie de Leo dans les quêtes terminées, couper son objectif « Track Leo » et garder les ennemis de la
  Transylvanie après la mort du Comte.
- Fonctionne avec ou sans Nether's Follower Framework (NFF). Il est détecté en douceur à l'exécution : aucun master
  dessus.
- Fonctionne avec ou sans [Transylvania Start](https://www.nexusmods.com/skyrimspecialedition/mods/205248), dans
  n'importe quel ordre.
- Fonctionne avec [Enhanced Solitude SSE](https://www.nexusmods.com/skyrimspecialedition/mods/27816) et
  [Enhanced Solitude Docks](https://www.nexusmods.com/skyrimspecialedition/mods/28349), grâce à un plugin optionnel de
  l'installeur : la rive de Solitude leur revient une fois le château déplacé.
- Compatible USSEP : le plugin principal ne modifie aucune faction ni aucun record vanilla.
- Plugin ESL avec un en-tête 1.70 : Skyrim SE 1.5.97, 1.6.x / AE et 1.7.x. Ses nouveaux records sont dans la plage
  `0x800`-`0xFFF`, lue par toutes les versions du jeu.

## Ce qu'il corrige

![Illustration : les dix premiers correctifs en un coup d'œil.](docs/images/fixes-overview.jpg)
*Illustration : les dix premiers correctifs en un coup d'œil.*

« Confirmé » signifie que la cause est établie à partir des données du plugin ou des scripts. « Hypothèse » désigne un
contributeur plausible que les données seules n'établissent pas.

- [Un familier ne part pas quand on le renvoie](docs/FIXES.fr.md#1-un-familier-ne-part-pas-quand-on-le-renvoie) : le renvoi
  agissait sur un alias partagé, pas sur l'animal à qui on parle. Confirmé.
- [Bruit de portail permanent autour d'un familier](docs/FIXES.fr.md#2-bruit-de-portail-permanent-autour-dun-familier) : le
  package de retour téléportait à chaque redémarrage. Cause confirmée ; que ce soit le bruit entendu en jeu est probable.
- [Un deuxième familier remplace le premier sans rien dire](docs/FIXES.fr.md#3-un-deuxième-familier-remplace-le-premier-sans-rien-dire).
  Confirmé.
- [Les gardes du château ne peuvent pas attendre et ne rentrent jamais](docs/FIXES.fr.md#4-les-gardes-du-château-ne-peuvent-pas-attendre-et-ne-rentrent-jamais) :
  une condition de dialogue teste la mauvaise race, et le script propre aux gardes ne tournait jamais. Confirmé.
- [Les ennemis reviennent dans la demeure du joueur](docs/FIXES.fr.md#5-les-ennemis-reviennent-dans-la-demeure-du-joueur) :
  cinq références hostiles n'avaient pas le parent d'activation lié à la mort du Comte, le jeu en réactive d'autres après
  quelques jours, et ceux de la Transylvanie ne partaient jamais. Confirmé.
- [Les compagnons se battent contre les résidents du château](docs/FIXES.fr.md#6-les-compagnons-se-battent-contre-les-résidents-du-château) :
  factions, Norman et invocation du Bone Guard. **En partie une hypothèse** : les causes prises une à une sont
  confirmées, mais les données seules n'établissent pas qu'elles expliquent ensemble ce qui a été vu.
- [Musique du château dans tous les donjons, ou plus de musique du tout](docs/FIXES.fr.md#7-musique-du-château-dans-tous-les-donjons-ou-plus-de-musique-du-tout) :
  le script de l'orgue ne retirait jamais ses pushs de musique, les combats coupaient celle du château, certaines salles
  restaient muettes et les passages entre les tours jouaient celle de Bordeciel. Confirmé ; pour les salles muettes, que
  ce soit le silence entendu en jeu est probable.
- [Leo Belmont : renvoi sur un emplacement de compagnon vide](docs/FIXES.fr.md#8-leo-belmont--renvoi-sur-un-emplacement-de-compagnon-vide).
  Confirmé.
- [Petits correctifs de scripts](docs/FIXES.fr.md#9-petits-correctifs-de-scripts) : menu du crâne de voyage, butin d'Ichi, zombies.
  Confirmé.
- [Les « deux références » du chien squelette](docs/FIXES.fr.md#10-les-deux-références-du-chien-squelette) : expliqué, ce
  n'est pas un bug (voir [Sauvegardes existantes](#sauvegardes-existantes)).
- [Compagnons coincés sous le pont de l'entrée](docs/FIXES.fr.md#11-compagnons-coincés-sous-le-pont-de-lentrée) : pour le
  jeu, on peut marcher dessous, mais c'est trop bas pour s'y tenir. Cause confirmée ; la façon dont ils y arrivent est une
  hypothèse.
- [La porte d'entrée demande une clé](docs/FIXES.fr.md#12-la-porte-dentrée-demande-une-clé) : aucune clé n'est nécessaire,
  une chaîne à côté l'ouvre. Elle est désormais déverrouillée par défaut. Confirmé.
- [Trouver Ichigato ne fait pas avancer la quête](docs/FIXES.fr.md#13-trouver-ichigato-ne-fait-pas-avancer-la-quête) : les
  menus de fouille prennent son badge sans activer le corps. Confirmé.
- [La statue de Nocturne traverse le plafond avec Daedric Shrines](docs/FIXES.fr.md#14-la-statue-de-nocturne-traverse-le-plafond-avec-daedric-shrines).
  Confirmé.
- [Les résidentes s'adossent dans le mur](docs/FIXES.fr.md#15-les-résidentes-sadossent-dans-le-mur) : les deux endroits
  où elles s'adossent, dans l'entrée, en sont trop proches. Confirmé.
- [La quête de Leo ne quitte jamais les quêtes actives](docs/FIXES.fr.md#16-la-quête-de-leo-ne-quitte-jamais-les-quêtes-actives) :
  rien ne la termine. Deux options le font, ou coupent seulement son objectif. Confirmé.

**Enhanced Solitude**

- **Le château et Enhanced Solitude partagent une rive.** Le château part en Transylvanie, ses changements aux chemins des
  PNJ restent, et les Docks construisent une ferme sur son site. Un plugin optionnel donne sa place à chacun. Confirmé.

## Installation

1. Installez l'archive comme un nouveau mod.
2. Placez le mod **sous** « Dracula's Castle » dans le panneau de gauche, pour qu'il ait la priorité la plus haute et
   que ses scripts gagnent le conflit.
3. Activez `DraculasCastleFix.esp` et chargez-le juste après `DraculasCastle.esp`, avant les mods qui modifient le monde
   de Tamriel lui-même (eau, terrain) : il embarque ce record et les quatre cellules de la rive du château près de Solitude,
   sans les modifier.

MO2 et Vortex ouvrent un petit installeur. Sa seconde page propose un plugin optionnel pour Enhanced Solitude SSE et un
pour Enhanced Solitude Docks, déjà sélectionné quand le mod est actif. Laissez *None* si vous n'utilisez ni l'un ni
l'autre : le jeu ne démarre pas si le mod manque. Chargez le plugin optionnel juste après le dernier des deux,
`DraculasCastle.esp` ou ce mod, et avant les mods qui modifient l'eau, le terrain ou le monde de Tamriel lui-même. Si
vous ajoutez l'un de ces mods plus tard, réinstallez l'archive.

Avec Vortex, le correctif doit écraser les scripts de Dracula's Castle : ajoutez une règle « charger après » sur
Dracula's Castle.

## Sauvegardes existantes

![Illustration : l'entrée du château. Les sauvegardes existantes sont réparées à chaque chargement.](docs/images/entrance.jpg)
*Illustration : l'entrée du château. Les sauvegardes existantes sont réparées à chaque chargement.*

Le patch peut être ajouté en cours de partie. À chaque chargement, une quête de maintenance :

- purge la musique du château restée sur la pile, une fois que vous êtes hors du château ;
- efface les drapeaux de compagnon périmés des familiers et les retire des factions de recrutement étrangères ;
- désactive les copies des gardes du château oubliées dans la cellule de test de l'auteur ;
- rattrape la quête de Leo quand vous portez déjà le badge d'Ichigato ;
- fait partir les ennemis d'un château terminé, à l'intérieur comme en Transylvanie, quel que soit le moment de
  l'installation.

### Réparer Scourge, le chien squelette

![Illustration : un seul Scourge, deux ID : PNJ de base 2B85C2, référence placée 2B85C3.](docs/images/scourge.jpg)
*Illustration : un seul Scourge, deux ID : PNJ de base 2B85C2, référence placée 2B85C3.*

Pour une sauvegarde où Scourge était bloqué, ou désactivé depuis la console. Remplacez `xx` par l'index de
`DraculasCastle.esp` (onglet Plugins de MO2, colonne *Mod Index*).

1. Voyez qui le tient : `prid xx2B85C3`, puis `getinfaction 5C84E` (1 : un framework le traite en follower),
   `getplayerteammate` (1 : drapeau de coéquipier encore posé) et `sqv HO20_CastleWorkerDialogue` (alias `Animal` :
   vide, le château ne le tient pas). Si NFF le gère, renvoyez-le dans NFF (MCM ou raccourci) : pour un familier géré
   par un autre framework, « Wait for me at the castle » n'affiche plus qu'une notification, volontairement.
2. Ouvrez la console et lancez `prid xx2B85C3`, puis `getdisabled`. Un résultat de 1 signifie qu'il a été désactivé
   depuis la console : lancez `enable`.
3. Lancez `setplayerteammate 0`, puis `evp`. Il retourne tout seul dans la salle du trône. S'il suit toujours, parlez-lui
   et choisissez « Wait for me at the castle ».

`2B85C2` est son NPC de base, la « référence voisine » qu'affiche `help scourge` et que `prid` refuse. Il n'y a qu'un
seul Scourge dans le jeu, `2B85C3` : voir la [section 10 de FIXES.fr.md](docs/FIXES.fr.md#10-les-deux-références-du-chien-squelette).

Si un ennemi attaque encore après la mort du Comte, hors de la grotte aux araignées : ouvrez la console, cliquez dessus et
signalez l'ID affiché en haut. Ce qui doit être parti est listé dans la
[section 5 de FIXES.fr.md](docs/FIXES.fr.md#5-les-ennemis-reviennent-dans-la-demeure-du-joueur).

## Tests

Vérifiez d'abord que le patch est chargé : dans l'onglet *Conflicts* de MO2, « Dracula's Castle Fix » gagne les
fichiers `HO20_*.pex` de Dracula's Castle ; en jeu, `sqv DCF_MaintenanceQuest` montre la quête en cours avec son alias
`Player` rempli. Sans cela, un test raté ne dit rien des correctifs.

Sur Skyrim SE 1.7.104, le patch se charge, sa quête de maintenance tourne et le journal Papyrus ne montre aucune erreur
de ses scripts. Presque tous les correctifs de [docs/FIXES.fr.md](docs/FIXES.fr.md) se terminent par un protocole
**Test** à suivre en jeu.

Signalez un problème avec le
[gabarit d'issue](https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/issues/new/choose), en joignant votre
journal Papyrus. Pour l'activer, ajoutez ceci dans `SkyrimCustom.ini` :

```ini
[Papyrus]
bEnableLogging=1
```

## Limites

- Enhanced Solitude Docks : tant que le château est à Solitude, la maison que répare une quête de ce mod se trouve en partie
  dans la tour nord.
- Pas de zone de rencontre « ne se réinitialise jamais » : les marchands se réapprovisionnent et la grotte aux
  araignées se repeuple, comme voulu.
- Les araignées de la grotte restent après la quête : l'auteur les garde volontairement.
- Le `PotentialFollowerFaction` de Leo est inchangé : aucune réplique de recrutement étrangère trouvée pour lui.
- La musique du château passe avant celle des combats : les courts jingles du jeu (découverte, récompense) déclenchés dans
  le château peuvent jouer à la sortie.
- Le patch ne vise que Dracula's Castle **v2b**. Le build échoue bruyamment si les données diffèrent.

## Images

Les images de ce dépôt sont des rendus, pas des captures en jeu : le château et ses habitants, assemblés dans Blender à partir des fichiers du jeu et de Dracula's Castle, aux positions que fixent les
plugins. Sources et crédits : [docs/images/CREDITS.md](docs/images/CREDITS.md). Les textes de la page Nexus
(description, légendes, liste de captures) sont dans [docs/nexus/](docs/nexus/).

## Compiler depuis les sources

Le plugin est généré, jamais édité à la main : une application console C# lit `DraculasCastle.esp`, écrit le patch, le
vérifie, et seulement alors le publie dans `dist/`.

Prérequis : Windows, le SDK .NET 10, une instance Mod Organizer 2 avec Dracula's Castle installé, et le compilateur
Papyrus du Creation Kit plus `Data\Scripts.zip` pour les sources Papyrus.

```sh
dotnet run --project src/DraculasCastleFix -- env      # environnement détecté
dotnet run --project src/DraculasCastleFix -- stage    # copie du plugin d'origine et des sources vanilla dans work/
dotnet run --project src/DraculasCastleFix -- build    # patch ESP et scripts compilés dans dist/
dotnet run --project src/DraculasCastleFix -- verify   # contrôles des plugins générés
dotnet run --project src/DraculasCastleFix -- compatibility  # plugins optionnels seuls : génération et contrôles
dotnet run --project src/DraculasCastleFix -- deploy   # copie dans le dossier mods de MO2 (non activé)
dotnet run --project src/DraculasCastleFix -- package  # DraculasCastleFix-<version>.zip et SHA256SUMS.txt
dotnet run --project src/DraculasCastleFix -- version  # affiche la version du patch
dotnet test
```

`verify` contrôle le drapeau ESL, la version d'en-tête, les masters, la plage de FormID ESL des nouveaux records,
l'absence d'ITM, que chaque override ne modifie que les champs que son correctif déclare, que les plugins optionnels ne
cassent aucun lien de navmesh, et rapporte l'ordre de chargement MO2. Les plugins optionnels demandent le mod pour lequel ils
sont faits, dans MO2 ou dans `work/compatibility/`.

`deploy` copie dans le dossier mods de MO2 sans rien activer. En dehors du dépôt, le patcher ne fait que lire, à cette
seule exception près.

Pour vérifier un téléchargement, voir [SECURITY.md](SECURITY.md#verify-a-release).

| Chemin | Contenu |
|---|---|
| `src/DraculasCastleFix/` | le patcher (C#) : correctifs, patch, vérification, détection de MO2 et du jeu, déploiement, packaging |
| `src/Papyrus/` | sources des scripts livrés |
| `tests/DraculasCastleFix.Tests/` | tests unitaires, sur des plugins synthétiques (sans données du jeu) |
| `dist/Dracula's Castle Fix/` | le dossier de mod : `DraculasCastleFix.esp`, `Scripts/*.pex`, `Scripts/Source/` |
| `dist/Compatibility/` | les plugins optionnels que propose l'installeur, un dossier chacun |
| `docs/FIXES.fr.md` | chaque correctif : cause, preuve, changement, statut et test en jeu (version anglaise : `docs/FIXES.md`) |
| `release/` | script des notes de release, contrôles de la page Nexus Mods et publieur |
| `.github/` | CI, CodeQL, gabarits d'issue et de pull request, [guide de contribution](.github/CONTRIBUTING.md), [changelog](.github/CHANGELOG.md) |

## Crédits et licence

- **ayrasci** (et thedarkone1047) : [Dracula's Castle](https://www.nexusmods.com/skyrimspecialedition/mods/53976), le
  mod pour lequel ce patch est construit. Permission de l'auteur : « Feel free to make patches that require this
  file. » (« N'hésitez pas à faire des patchs qui exigent ce fichier. »)
- Le patch exige donc `DraculasCastle.esp` et ne livre aucun autre asset ni plugin du mod d'origine.

Le patcher (C#) et les nouveaux scripts `DCF_*` sont des logiciels libres sous
[licence publique générale GNU v3.0 ou ultérieure](LICENSE).

Les scripts `HO20_*` de `src/Papyrus/` et `Scripts/` sont des versions modifiées des scripts d'ayrasci, certains dérivés
des scripts de compagnons vanilla de Bethesda. Ils ne sont redistribués qu'avec ce patch, qui exige le mod d'origine,
au titre de la permission de l'auteur. Ils restent l'œuvre de leurs auteurs d'origine ; l'en-tête de chaque fichier
liste les changements.

Signalez une faille de sécurité en privé : voir [SECURITY.md](SECURITY.md).
