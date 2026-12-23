# Publication checklist

La page Nexus n'est **pas créée**. Détail des champs : `README.md`.

## 1. Captures

- [ ] Prendre les captures de la liste de `screenshots.md` (1920x1080, `tm` pour le décor).
- [ ] Remplacer les rendus par les captures prises : fichiers de `docs/images/`, légendes sans le préfixe « Illustration: », mêmes noms ou description et galerie à jour.
- [ ] Si le plugin, les scripts ou les visuels ont changé : regénérer les images (`tools/visuals/`), relire chaque image.

## 2. Textes

- [ ] Retirer de `description.bbcode` l'avertissement sur les images si des captures les remplacent.
- [ ] Mettre à jour `.github/CHANGELOG.md` et `changelog.md` si un correctif a changé ; retirer « Version 1.0.0 is not released yet » des README.
- [ ] `python -m release.nexus check --version 1.0.0` puis `python -m release.nexus preview --version 1.0.0` : relire l'aperçu.

## 3. Release GitHub

- [ ] `dotnet run --project src/DraculasCastleFix -- build` puis `verify`, `dotnet test`, recommiter `dist/` s'il a changé.
- [ ] **Dater** la section `1.0.0` de `.github/CHANGELOG.md` (remplacer `Unreleased`) et pousser sur `main` : la CI publie la release `v1.0.0` (`DraculasCastleFix-1.0.0.zip`, `SHA256SUMS.txt`, attestation).
- [ ] Télécharger la release : `gh release download v1.0.0 --dir work/nexus-upload` (jamais une reconstruction locale), vérifier le SHA-256 et le contenu de l'archive.

## 4. Page Nexus

- [ ] **D'abord** écrire à ayrasci (`author-message.md`, brouillon à envoyer soi-même) : les images montrent son mod. Remplacer les images si la réponse est non.
- [ ] Créer la page (Skyrim Special Edition, catégorie *Patches*, contenu adulte non), champs de `README.md`.
- [ ] Résumé, description (éditeur en BBCode), requirements, permissions et crédits, tags, changelog.
- [ ] Images : couverture en premier, ordre et légendes de `screenshots.md`.
- [ ] Envoyer `DraculasCastleFix-1.0.0.zip` en fichier principal ; description de `file-description.txt`.
- [ ] Donation Points désactivés pour ce mod ; réponse « Third-party content » (`permissions.md`).
- [ ] Créer le post épinglé (`sticky-post.bbcode`).
- [ ] Publier depuis un onglet de navigateur ordinaire, relire la page en ligne : liens, spoilers, images, `{{` oubliés.
- [ ] Reporter `page`, `modId` et `fileId` dans `release/nexus.json`, puis relancer `check`.
- [ ] Ajouter le lien de la page Nexus aux README du dépôt.

## 5. Après publication

- [ ] Envoyer à ayrasci le lien de la page Nexus.
- [ ] Surveiller les onglets *Bugs* et *Posts* les premiers jours, répondre en renvoyant au post épinglé.
- [ ] Noter les problèmes récurrents pour une 1.0.1.
