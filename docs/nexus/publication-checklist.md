# Publication checklist

La page Nexus n'est **pas créée** : elle attend la fin des tests en jeu. Détail des champs : `README.md`.

## 1. Tests en jeu

- [ ] Préparation : `DraculasCastleFix.esp` chargé après `DraculasCastle.esp`, mod sous « Dracula's Castle » dans MO2, onglet *Conflicts* : le patch gagne les `HO20_*.pex`. `sqv DCF_MaintenanceQuest` : quête en cours, alias `Player` rempli.
- [ ] Les protocoles **Test** de `../FIXES.md`, correctifs 1 à 8, passés un par un (le 9 se constate en jouant, le 10 est expliqué, sans test) :
  - [ ] 1. renvoi du familier visé (avec et sans NFF)
  - [ ] 2. aucun son de portail au repos
  - [ ] 3. deuxième familier : le premier rentre
  - [ ] 4. garde : « Stay here for a bit. » puis retour au poste
  - [ ] 5. tours et grotte vides après la mort du Comte
  - [ ] 6. les résidents ne se retournent pas contre le groupe
  - [ ] 7. musique du donjon normale après l'orgue
  - [ ] 8. Leo : une seule téléportation, drapeau de coéquipier à 0
- [ ] Sauvegarde existante (avec patch ajouté en cours de partie) : la quête de maintenance répare la musique, les drapeaux et les gardes du test cell.
- [ ] Réparation de Scourge (README, section dédiée) sur une sauvegarde où il était bloqué, si on en a une.
- [ ] Noter l'échec éventuel d'un test dans `../FIXES.md` avant de continuer (pas de publication tant qu'un correctif échoue).

## 2. Captures

- [ ] Prendre les captures de la liste de `screenshots.md` (1920x1080, `tm` pour le décor).
- [ ] Remplacer les illustrations par les captures prises : fichiers de `docs/images/`, légendes sans le préfixe « Illustration: », mêmes noms ou description et galerie à jour.
- [ ] Si le plugin, les scripts ou les visuels ont changé : regénérer les images (`tools/visuals/`), relire chaque PNG.

## 3. Statuts et textes

- [ ] Mettre à jour les statuts après les tests (par exemple hypothèse du correctif 6 → confirmé, ou précisée ; correctif 2 : l'effet sur le bruit) dans `../FIXES.md`, `../FIXES.fr.md`, `README.md`, `README.fr.md` et `description.bbcode`.
- [ ] Retirer de `description.bbcode` le paragraphe « Status of this release » (tests en cours) et l'avertissement sur les illustrations si elles sont remplacées.
- [ ] Mettre à jour `.github/CHANGELOG.md` et `changelog.md` si un correctif a changé ; retirer « Version 1.0.0 is not released yet / Nothing has been tested in game yet » des README.
- [ ] `python -m release.nexus check --version 1.0.0` puis `python -m release.nexus preview --version 1.0.0` : relire l'aperçu.

## 4. Release GitHub

- [ ] `dotnet run --project src/DraculasCastleFix -- build` puis `verify`, `dotnet test`, recommiter `dist/` s'il a changé.
- [ ] **Dater** la section `1.0.0` de `.github/CHANGELOG.md` (remplacer `Unreleased`) et pousser sur `main` : la CI publie la release `v1.0.0` (`DraculasCastleFix-1.0.0.zip`, `SHA256SUMS.txt`, attestation).
- [ ] Télécharger la release : `gh release download v1.0.0 --dir work/nexus-upload` (jamais une reconstruction locale), vérifier le SHA-256 et le contenu de l'archive.

## 5. Page Nexus

- [ ] Créer la page (Skyrim Special Edition, catégorie *Patches*, contenu adulte non), champs de `README.md`.
- [ ] Résumé, description (éditeur en BBCode), requirements, permissions et crédits, tags, changelog.
- [ ] Images : couverture en premier, ordre et légendes de `screenshots.md`.
- [ ] Envoyer `DraculasCastleFix-1.0.0.zip` en fichier principal ; description de `file-description.txt`.
- [ ] Donation Points désactivés pour ce mod ; réponse « Third-party content » (`permissions.md`).
- [ ] Créer le post épinglé (`sticky-post.bbcode`).
- [ ] Publier depuis un onglet de navigateur ordinaire, relire la page en ligne : liens, spoilers, images, `{{` oubliés.
- [ ] Reporter `page`, `modId` et `fileId` dans `release/nexus.json`, puis relancer `check`.
- [ ] Ajouter le lien de la page Nexus aux README du dépôt.

## 6. Après publication

- [ ] Prévenir ayrasci par courtoisie, une fois la page créée (`author-message.md`, brouillon à envoyer soi-même).
- [ ] Surveiller les onglets *Bugs* et *Posts* les premiers jours, répondre en renvoyant au post épinglé.
- [ ] Noter les problèmes récurrents pour une 1.0.1.
