# Contributing

Issues and pull requests are welcome: bug reports, compatibility reports, new fixes. Report a bug with the
[issue template](https://github.com/LINDECKER-Charles/Skyrim-Dracula-Castle-fix/issues/new/choose). The fixes, their
cause, proof and in-game test protocol are listed in [`docs/FIXES.md`](../docs/FIXES.md).

## Ground rules

- **No asset, plugin or script of the original mod, ever.** The author allows patches that require
  `DraculasCastle.esp`, not its redistribution. Do not commit, attach or paste `DraculasCastle.esp`, its compiled
  scripts or any other mod or game file. The repository holds the patcher, the sources and compiled scripts that the
  patch fixes, the generated patch (`dist/`) and its documentation; the patcher works on copies in the git-ignored
  `work/`.
- The patch has no hard dependency on SKSE or on a follower framework: it works with or without NFF.
- No ITM and no change outside the fields a fix declares (`verify` checks it).
- Unit tests use synthetic plugins and need no game data, so CI never needs any.
- **Security issues are reported privately**, never in a public issue: see [SECURITY.md](../SECURITY.md).

## Prerequisites

- Windows.
- The .NET SDK pinned by `global.json`.
- Unit tests need nothing else. The pipeline verbs additionally need Skyrim Special Edition and a Mod Organizer 2
  instance with Dracula's Castle installed (`--mo2-ini` and `--profile` override the detection). Compiling the
  Papyrus scripts needs the Creation Kit's compiler and the vanilla sources (`Data\Scripts.zip`).

## Tests

```
dotnet build DraculasCastleFix.slnx   # warnings are errors
dotnet test --solution DraculasCastleFix.slnx
```

CI runs both on every push and pull request.

## Pipeline

```
dotnet run --project src/DraculasCastleFix -- <verb> [options]
```

| Verb | Effect |
|---|---|
| `env` | Detect MO2, the profile, the game, Dracula's Castle and the Papyrus toolchain. Read-only. |
| `stage` | Copy `DraculasCastle.esp` and extract the vanilla Papyrus sources into the git-ignored `work/`. |
| `build` | Generate the ESL patch, compile `src/Papyrus`, write `dist/Dracula's Castle Fix/`, then verify. |
| `verify` | Re-check the generated plugin and scripts. Writes nothing. |
| `deploy` | Verify, then copy the mod folder into the MO2 mods folder. Never enables it. |
| `package` | Archive the committed `dist/Dracula's Castle Fix/` to `artifacts/DraculasCastleFix-<version>.zip` with `SHA256SUMS.txt`. No MO2 and no game: this is the CI path. Fails when `dist/` lacks the plugin or a `.pex` for a `src/Papyrus/*.psc`. |
| `version` | Print `PatchVersion.Current` alone (used by CI). |

## Adding a fix

1. Create an `IFix` in `src/DraculasCastleFix/Fixes/` and register it in `FixCatalog`. It overrides the records it
   targets and declares, in `Expected`, every field it changes: `verify` rejects any other difference with the
   original, and any ITM.
2. A script fix goes in `src/Papyrus/` (source and compiled `.pex` both ship), with credit to the original author kept
   in the header.
3. Document it in `docs/FIXES.md`: cause, proof, and the in-game test protocol.
4. Add a test with synthetic records when the fix has logic worth pinning.
5. Run `build` and `verify`, commit `dist/` as `build(dist)`, and add a line to `.github/CHANGELOG.md`.

## Commits and branches

[Conventional Commits](https://www.conventionalcommits.org/): `type(scope): description`, one coherent change per
commit. The history is written in French, with the description in the infinitive, lower case, no final period, and a
subject of at most 72 characters. Types: `feat`, `fix`, `docs`, `refactor`, `perf`, `test`, `style`, `build`, `ci`,
`chore`, `revert`.

| Path | Scope |
|---|---|
| `src/DraculasCastleFix/Fixes/` | `fix(correctifs)` / `feat(correctifs)` |
| `src/Papyrus/` | `(scripts)` |
| `src/DraculasCastleFix/Patching/`, `Verification/` | `(patch)` / `(verify)` |
| `src/DraculasCastleFix/Mo2/`, `Game/`, `Setup/`, `Cli/`, `Deployment/`, `Packaging/` | `(env)` / `(deploy)` / `(package)` |
| `tests/` | scope of the code tested |
| `dist/` | `build(dist)` |
| `README.md`, `README.fr.md` | `docs(readme)` |
| `docs/`, other docs (`SECURITY.md`, `.github/` files, templates, `CHANGELOG.md`) | `docs` |
| `.github/workflows/`, `.github/dependabot.yml` | `ci`, no scope |
| build files at the root, `*.csproj`, `.gitignore`, `.gitattributes` | `build` / `chore` |

A `CHANGELOG.md` entry goes in the commit that it documents.

- Branches: `type/short-kebab-description` (`feat/`, `fix/`, `docs/`, `refactor/`, `chore/`...), 2 to 5 words, created
  from `main`, one subject per branch, merged by pull request.

## Releases

The version has a single source: `PatchVersion.Current` in `src/DraculasCastleFix/Packaging/PatchVersion.cs`.

1. **Locally** (needs the game and MO2): change `PatchVersion.Current`, run `build` and `verify`, and commit `dist/`
   as `build(dist)`. CI has no MO2, so this verification is done here only.
2. In `.github/CHANGELOG.md`, add or date the version's section: `## [X.Y.Z] - YYYY-MM-DD`, or
   `## [X.Y.Z] - Unreleased` while it is not ready. `release/notes.ps1` extracts it as the release notes and fails the
   build when the section is missing, empty or has another heading format; only a dated section is released.
3. Merge to `main`. CI (Windows) builds, tests, runs `package`, extracts the notes and uploads the archive. The
   `release` job (no checkout, only the archive of the build job) then runs when the section is dated and
   `v<version>` does not exist yet: it checks `SHA256SUMS.txt` and creates the GitHub release with
   `DraculasCastleFix-<version>.zip`, `SHA256SUMS.txt` and the notes. A version with a SemVer suffix
   (`1.0.0-beta.1`) is published as a pre-release. When the tag already exists, the job fails if the archive no longer
   has the content of the release: `dist/` changed without a new version.
4. **Nexus Mods**: once the release exists, the `nexus` job calls `.github/workflows/nexus.yml` (environment
   `nexus-mods`, secret `NEXUS_API_KEY`), which downloads the archive of the release, checks its SHA-256 and adds it to
   the file declared in `release/nexus.json`, with the changes of the version. A version already on Nexus is never sent
   twice, a lower one is refused and a pre-release is never sent. A version that did not make it is retried by the next
   push to `main`, or by hand: `gh workflow run nexus.yml --ref main -f version=<version>`. The repository variable
   `NEXUS_PUBLISH` turns this off when it is not `true`. The text and the images of the page stay manual
   (`docs/nexus/`).

CodeQL (C#, Actions) and Dependabot (NuGet, Actions) run weekly. Dependabot commits are generated by the tool
(`build: Bump X from ...`, `ci: Bump ...`: English, capitalized subject); their type prefix complies and the subject
does not, which is an accepted exception.

## Reporting a bug

Use the issue template and include the load order position, the follower framework, whether the save is new, the fix
and test step concerned, and the Papyrus log lines mentioning `HO20_` or `DCF_`.
