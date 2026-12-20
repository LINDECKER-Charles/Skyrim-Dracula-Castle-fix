# Publication sur Nexus Mods

**Brouillon : la page n'est PAS créée.** Elle sera créée par le mainteneur une fois tous les correctifs testés en jeu
(`publication-checklist.md`) et la section `1.0.0` de `.github/CHANGELOG.md` **datée** : dater la section fait publier
la release GitHub `v1.0.0` par la CI, et c'est de cette release que part le fichier envoyé sur Nexus. Ce dossier garde ce
qui va dans chaque champ du formulaire. Tout le texte destiné aux joueurs est en anglais.

> Les noms de champs, catégories et tags du formulaire sont indicatifs : reprendre ceux que propose le formulaire, et
> prévisualiser la description dans l'éditeur Nexus avant de publier (balises BBCode `[line]`, `[spoiler]`, `[size]`).

## Fichier

**Un seul fichier principal** : `DraculasCastleFix-<version>.zip`, pris sur la **release GitHub** `v<version>`
(`gh release download v1.0.0 --dir work/nexus-upload`), jamais une reconstruction locale ni le contenu de `dist/` à la
main. Vérifier le SHA-256 contre `SHA256SUMS.txt`. L'archive contient le dossier de mod : `DraculasCastleFix.esp`,
`Scripts/*.pex`, `Scripts/Source/`.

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
| `screenshots.md`, `../images/*.png` | *Images* (1920 × 1080, 16:9) : ordre, légendes et liste de captures en jeu |
| `author-message.md` | brouillon de message à ayrasci (à envoyer soi-même, jamais automatique) |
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

Couverture en premier (`nexus-cover.png`), puis l'ordre et les légendes de `screenshots.md`. Dans la description, les
images sont appelées par `https://raw.githubusercontent.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/main/docs/images/<nom>.png` :
le dépôt doit être public et les PNG poussés sur `main` avant l'aperçu. `banner.png` ne sert qu'au README GitHub.

Tant que les captures en jeu ne sont pas prises, la page utilise les illustrations, dont chaque légende commence par
« Illustration: ». Leurs sources et crédits : `../images/CREDITS.md`.

## Contrôles hors ligne

```
python -m release.nexus check --version 1.0.0     # déclaration, noms, descriptions, changelog, texte de la page
python -m release.nexus preview --version 1.0.0   # aperçu HTML autonome (work/nexus-preview/index.html)
```

`check` vérifie notamment le résumé (350 caractères au plus, une ligne), le BBCode de `description.bbcode` et de
`sticky-post.bbcode` (seules balises de l'éditeur, aucun `{{…}}`, liens `http(s)`, images du dépôt existantes). L'aperçu
n'est pas le rendu de Nexus : l'éditeur du site reste le dernier contrôle. Ces outils vivent dans `release/nexus/`.

## Ce qui reste manuel

- Tests en jeu de chaque correctif, captures, mise à jour des statuts (hypothèse → confirmé) après les tests.
- Création de la page, envoi du fichier, report de `page`, `modId` et `fileId` dans `release/nexus.json`.
- Réponse « Third-party content » et Donation Points : `permissions.md`.
- Message de courtoisie à ayrasci une fois la page créée.
- Post épinglé, suivi des onglets *Bugs* et *Posts*.
