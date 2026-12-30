# Publication sur Nexus Mods

**La page est en ligne** : <https://www.nexusmods.com/skyrimspecialedition/mods/204680>, depuis le 2026-12-23. La 1.0.0 a
été envoyée à la main ; les versions suivantes partent de la CI (« Versions suivantes »). Le fichier envoyé sur Nexus
vient toujours de la release GitHub, que la CI publie quand la section de la version est **datée** dans
`.github/CHANGELOG.md`. Ce dossier garde ce qui va dans chaque champ du formulaire. Tout le texte destiné aux joueurs est
en anglais.

> Les noms de champs, catégories et tags du formulaire sont indicatifs : reprendre ceux que propose le formulaire, et
> prévisualiser la description dans l'éditeur Nexus avant de publier (balises BBCode `[line]`, `[spoiler]`, `[size]`).

## Fichier

**Un seul fichier principal** : `DraculasCastleFix-<version>.zip`, pris sur la **release GitHub** `v<version>`
(`gh release download v<version> --dir work/nexus-upload`), jamais une reconstruction locale ni le contenu de `dist/` à la
main. Vérifier le SHA-256 contre `SHA256SUMS.txt` : `nexus.yml` le fait à chaque envoi. L'archive contient le dossier de mod : `DraculasCastleFix.esp`,
`Scripts/*.pex`, `Scripts/Source/`, plus les plugins optionnels (`compatibility/`) et l'installeur (`fomod/`).

| Champ du fichier | Valeur |
|---|---|
| File | `DraculasCastleFix-1.0.0.zip` (release GitHub) |
| Display name | `Dracula's Castle Fix` |
| File category | Main |
| File version | `1.0.0` |
| Description | `file-description.txt` (255 caractères au plus) |
| Set as primary file | coché (un seul fichier) |
| Mod manager download | activé |

## Champs de la page

Formulaire « Add a mod » sur la page du jeu (<https://www.nexusmods.com/skyrimspecialedition>) :

| Fichier | Champ Nexus |
|---|---|
| `summary.txt` | *Brief overview* (350 caractères au plus, une ligne) |
| `description.bbcode` | *Description* (éditeur en BBCode, puis coller) |
| `file-description.txt` | description du fichier (255 caractères au plus) |
| `requirements.md` | *Nexus mods requirements*, hors-site, tags |
| `permissions.md` | *Permissions & credits*, Donation Points désactivés |
| `changelog.md` / `../../.github/CHANGELOG.md` | *Changelogs* (section de la version) |
| `sticky-post.bbcode` | post épinglé de l'onglet *Posts* |
| `../images/nexus-header.jpg` | *Header* (1300 × 372) |
| `screenshots.md`, `../images/*.jpg` | *Images* (1920 × 1080, 16:9) : ordre, légendes et liste de captures en jeu |
| `publication-checklist.md` | étapes dans l'ordre |

| Champ | Valeur |
|---|---|
| Mod name | `Dracula's Castle Fix` |
| Category | *Patches* |
| Language | English |
| Version | `1.0.0` |
| Adult content | non |
| Requirements | Dracula's Castle (53976), NFF en option : `requirements.md` |

## Images

Couverture en premier (`nexus-cover.jpg`), puis l'ordre et les légendes de `screenshots.md`. Dans la description, les
images sont appelées par `https://raw.githubusercontent.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/main/docs/images/<nom>.jpg` :
le dépôt doit être public et les images poussées sur `main` avant l'aperçu. `banner.jpg` ne sert qu'au README GitHub.

La page utilise des rendus du château (`tools/visuals/`), dont chaque
légende commence par « Illustration: ». Leurs sources et crédits : `../images/CREDITS.md`.

## Contrôles hors ligne

```
python -m release.nexus check --version 1.0.0     # déclaration, noms, descriptions, changelog, texte de la page
python -m release.nexus preview --version 1.0.0   # aperçu HTML autonome (work/nexus-preview/index.html)
```

`check` vérifie notamment le résumé (350 caractères au plus, une ligne), le BBCode de `description.bbcode` et de
`sticky-post.bbcode` (seules balises de l'éditeur, aucun `{{…}}`, liens `http(s)`, images du dépôt existantes). L'aperçu
n'est pas le rendu de Nexus : l'éditeur du site reste le dernier contrôle. Ces outils vivent dans `release/nexus/`.

## Configuration GitHub

Le workflow `Nexus Mods` (`.github/workflows/nexus.yml`) ne part que de `main` et seulement si :

- l'environnement `nexus-mods` existe, ouvert à la seule branche `main`, sans relecteur requis (une approbation en attente
  bloquerait l'envoi). Le restreindre **avant** de poser `NEXUS_PUBLISH` : sinon GitHub le crée sans restriction au
  premier run ;
- il porte le secret `NEXUS_API_KEY`, la clé d'API personnelle du compte Nexus, tirée du coffre du mainteneur et jamais
  écrite dans une commande ;
- la **variable de dépôt** (pas d'environnement) `NEXUS_PUBLISH` vaut `true` : toute autre valeur coupe l'envoi sans
  toucher au code.

## Versions suivantes

1. Relever `PatchVersion.Current`, lancer `build` puis `verify`, recommiter `dist/`, dater la section de la version dans
   `.github/CHANGELOG.md`, fusionner sur `main`.
2. La CI publie la release GitHub `v<version>`. Si le tag existe déjà et que le contenu de l'archive diffère, le job
   `release` échoue : `dist/` a changé sans nouvelle version.
3. `nexus.yml` télécharge l'archive de cette release, contrôle son SHA-256 et l'envoie sur Nexus. La version précédente
   est archivée, la version du mod mise à jour, les lignes du changelog ajoutées et le prérequis Dracula's Castle reporté
   depuis la version précédente.
4. Relire les avertissements du run : quarantaine antivirus, ou prérequis à vérifier à la main.

Une version déjà sur Nexus ne repart jamais, une version plus basse est refusée et une pré-release SemVer reste sur
GitHub. Après un échec, le prochain push sur `main` réessaie tant que `PatchVersion.Current` n'a pas changé ; sinon :
`gh workflow run nexus.yml --ref main -f version=<version>`.

## Ce qui reste manuel

- Résumé, description, images, prérequis de la page et post épinglé : la CI n'envoie que le fichier et son changelog.
- Captures en jeu, si elles remplacent des images de la galerie.
- Suivi des onglets *Bugs* et *Posts*.
