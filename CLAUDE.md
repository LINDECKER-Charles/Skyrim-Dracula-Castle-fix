# Dracula's Castle Fix — brief projet

Patch de correctifs pour le mod Skyrim SE **Dracula's Castle** (ayrasci, Nexus SE **53976**, v2b, préfixe
`HO20_`) : un `DraculasCastleFix.esp` flaggé ESL qui exige `DraculasCastle.esp`, plus des scripts Papyrus
recompilés, livrés comme un dossier de mod MO2.

## Règles

- **Permissions de l'auteur** : « Feel free to make patches that require this file. » Le patch exige donc
  `DraculasCastle.esp` et ne redistribue **aucun** asset, plugin ou script non modifié du mod d'origine.
  Seuls les scripts qu'on corrige sont publiés (sources + `.pex`), avec crédit à l'auteur.
- **Lecture seule** hors de ce dépôt (jeu, instance MO2, dossier du mod d'origine, `modlist.txt`, `plugins.txt`).
  Seule écriture autorisée : le dossier de mod `Dracula's Castle Fix` dans `mods/`, jamais activé d'office.
- `work/` (gitignoré) contient les copies locales : plugin d'origine, sources vanilla extraites, dumps, audits.
- Pas de dépendance dure à SKSE ni à un framework de followers : le patch fonctionne avec ou sans NFF.
- Un correctif = un `IFix` (override ESP) et/ou un script dans `src/Papyrus/`, documenté dans
  `docs/FIXES.md` avec sa cause, sa preuve et son protocole de test en jeu.
- Pas d'ITM ni de modification hors des champs visés (`verify` le contrôle).
- Docs et sources publiques en anglais, `README.fr.md` en français.

## Commandes

```
dotnet run --project src/DraculasCastleFix -- env      # environnement détecté
dotnet run --project src/DraculasCastleFix -- stage    # copie du plugin d'origine + sources vanilla dans work/
dotnet run --project src/DraculasCastleFix -- build    # patch ESP + scripts compilés dans dist/
dotnet run --project src/DraculasCastleFix -- verify   # contrôles des plugins générés
dotnet run --project src/DraculasCastleFix -- compatibility  # plugins optionnels seuls : génération et contrôles
dotnet run --project src/DraculasCastleFix -- deploy   # copie dans le dossier mods de MO2 (non activé)
dotnet test
```

## commit

Carte `chemin → scope` (Conventional Commits en français).

| Chemin | Scope |
|---|---|
| `src/DraculasCastleFix/Fixes/` | `fix(correctifs)` / `feat(correctifs)` |
| `src/DraculasCastleFix/Compatibility/`, `Navmesh/` | `(compat)` |
| `src/Papyrus/` | `(scripts)` |
| `src/DraculasCastleFix/Patching/`, `Verification/` | `(patch)` / `(verify)` |
| `src/DraculasCastleFix/Mo2/`, `Game/`, `Setup/`, `Cli/`, `Deployment/`, `Packaging/` | `(env)` / `(deploy)` / `(package)` |
| `tests/` | scope du code testé |
| `dist/` | `build(dist)` |
| `README.md`, `README.fr.md` | `docs(readme)` |
| `tools/visuals/`, `docs/images/` | `docs(images)` |
| `docs/nexus/` | `docs(nexus)` |
| `docs/` | `docs` |
| `.github/workflows/` | `ci` |
| `release/` | `(release)` |
| fichiers de build racine, `*.csproj`, `CLAUDE.md`, `.gitignore`, `.gitattributes` | `build` / `chore` |
