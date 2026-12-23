# Publication checklist

Première publication, faite le 2026-12-23. Détail des champs et versions suivantes : `README.md`.

## 1. Captures

- [ ] Prendre les captures de la liste de `screenshots.md` (1920x1080, `tm` pour le décor).
- [ ] Remplacer les rendus par les captures prises : fichiers de `docs/images/`, légendes sans le préfixe « Illustration: », mêmes noms ou description et galerie à jour.
- [ ] Si le plugin, les scripts ou les visuels ont changé : regénérer les images (`tools/visuals/`), relire chaque image.

## 2. Textes

- [ ] Retirer de `description.bbcode` l'avertissement sur les images si des captures les remplacent.
- [ ] Mettre à jour `.github/CHANGELOG.md` et `changelog.md` si un correctif a changé.
- [ ] `python -m release.nexus check --version 1.0.0` puis `python -m release.nexus preview --version 1.0.0` : relire l'aperçu.

## 3. Release GitHub

- [ ] `dotnet run --project src/DraculasCastleFix -- build` puis `verify`, `dotnet test`, recommiter `dist/` s'il a changé.
- [x] **Dater** la section `1.0.0` de `.github/CHANGELOG.md` (remplacer `Unreleased`) et pousser sur `main` : la CI publie la release `v1.0.0` (`DraculasCastleFix-1.0.0.zip`, `SHA256SUMS.txt`).
- [x] Télécharger la release : `gh release download v1.0.0 --dir work/nexus-upload` (jamais une reconstruction locale), vérifier le SHA-256 et le contenu de l'archive.

## 4. Page Nexus

- [x] Créer la page (Skyrim Special Edition, catégorie *Patches*, contenu adulte non), champs de `README.md`.
- [x] Résumé, description (éditeur en BBCode), requirements, permissions et crédits, tags, changelog.
- [x] Images : en-tête `nexus-header.jpg`, couverture en premier, ordre et légendes de `screenshots.md`.
- [x] Envoyer `DraculasCastleFix-1.0.0.zip` en fichier principal ; description de `file-description.txt`.
- [x] Donation Points désactivés pour ce mod ; réponse « Third-party content » (`permissions.md`).
- [x] Publier depuis un onglet de navigateur ordinaire, relire la page en ligne : liens, spoilers, images, `{{` oubliés.
- [x] Reporter `page`, `modId` et `fileId` dans `release/nexus.json`, puis relancer `check`.
- [x] Ajouter le lien de la page Nexus aux README du dépôt.

## 5. Après publication

- [ ] Relier la CI : environnement `nexus-mods` restreint à `main`, son secret `NEXUS_API_KEY`, puis la variable de dépôt `NEXUS_PUBLISH=true` (`README.md`, « Configuration GitHub »).
- [x] Créer le post épinglé (`sticky-post.bbcode`) : Nexus verrouille les commentaires d'une page non publiée.
- [ ] Surveiller les onglets *Bugs* et *Posts* les premiers jours, répondre en renvoyant au post épinglé.
- [ ] Noter les problèmes récurrents pour une 1.0.1.
