# 🎫 T9.65: A release's artefacts, built by the language packs

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.65](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates (sprints are ordering groups): every new epic starts, with the release definitions and artefacts among them
- **Epic:** [E9.8 Optional releases](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): releases defined in the roadmap, reached when their step is reached, each building its artefacts through the language packs and writing its release note

## 🔭 What it delivers

- Two optional operations of the language pack interface, `release_version` and `release_artefacts`, with empty defaults, and the `ReleaseArtefact` model, as [I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations) states.
- The Python, TypeScript and generic packs saying how to write a release's version and how to build and publish their packages, as [REQ-T02-07](../../specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md) states.
- The engine's build of the other artefacts (an image, a binary, an archive) from the project's settings, as neutral steps, with a checksum for every file, in `src/hscaffold/module/board/release/artefact/`, as [REQ-T02-07](../../specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md) states.
- Tests in `tests/extension/pack/` and `tests/module/board/release/artefact/`, on sample projects.

## 📚 Features, use cases and business rules

- [📌 REQ-T02-07: A language pack builds a release's artefacts](../../specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): "Each language pack must say how to write a release's version into its manifests and how to build and publish its language's package".
- [📌 REQ-T02-06: A generic language pack](../../specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md): the generic pack takes its commands from the project's `harness.yaml`.
- [📏 BR-F6-11: Every release produces its artefacts and its release note](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md): "each artefact is built at the release's version from the release branch, and checksummed".
- [📝 UC-F6-11: Make a release when its step is reached](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md): steps 7 and 8 write the version and build every artefact with its SHA-256 checksum.
- [🗃️ E-F6-05: Release definition](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md): each artefact of `release.artefacts` has a `name`, a `kind`, what builds it, `publish-to` and `credential-key`.
- [🔀 FL-F6-03: From a reached step to a published release](../../specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-03-from-a-reached-step-to-a-published-release.md): step 6, "The version is written into each manifest, and every artefact is built from that tree and checksummed".
- [📜 D62: Optional releases defined in the roadmap](../../specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md): "Each language pack writes the version into its manifests and builds and publishes its package".

## 🏗️ Technical pages it builds on

- [🔌 I-T02-01: Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations): the two Proposed operations, their inputs and outputs, and a new optional operation keeping the interface version.
- [🏗️ Language pack interface](../../technical/interfaces/language-pack.md#signatures): the signatures of `LanguagePack` in `pack.py` that the new operations join.
- [🔌 I-T01-02: `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): lists `artefacts` and `artefacts-dir` of the `release` section (Proposed).

## 🖥️ Screens touched

- ➖ No screen: the ticket builds language packs and a release module of a command line engine, and no front end.

## 📊 Budgets touched

- [🔒 Security](../../specs/05-non-functional/security.md#measure): artefacts of a release without a checksum: 0.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): every command behaves the same on Windows, macOS and Linux, and bytes that differ between two systems for the same generated files: 0.

## ☑️ Acceptance criteria

1. **Given** the pack interface, **when** it is read, **then** it has the optional operations `release_version(version, folders)` and `release_artefacts(config)` with empty defaults, and its version and the packs already written do not change. ([📏 BR-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), [📝 UC-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md))
2. **Given** a sample Python project, **when** release `1.2.0` is built, **then** the pack writes the version with `uv version 1.2.0`, builds the source and binary distributions into `dist/` with `uv build`, and gives `uv publish` as the publish command for the index the artefact names. ([📏 BR-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), [📝 UC-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md))
3. **Given** a sample TypeScript project, **when** release `1.2.0` is built, **then** the pack writes the version with `pnpm version 1.2.0 --no-git-tag-version` in each package of the artefact, packs a tarball with `pnpm pack`, and gives `pnpm publish` as the publish command for the registry the artefact names. ([📏 BR-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), [📝 UC-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md))
4. **Given** the generic pack, **when** a release is built, **then** its version, build and publish commands are those its `harness.yaml` entry gives, and with none it builds no package. ([📏 BR-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), [📝 UC-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md))
5. **Given** an artefact of kind `image` in `release.artefacts`, **when** the release is built, **then** the engine renders a `docker buildx build` step that builds it from its `dockerfile` and `context` and tags it `<image>:<version>`. ([📏 BR-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), [📝 UC-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md))
6. **Given** an artefact of kind `archive` (its `paths`) or `binary` (its `command` and `outputs`), **when** the release is built, **then** the engine makes a `.tar.gz` and a `.zip` of the paths, or runs the project's command and takes its outputs, each named with the version. ([📏 BR-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), [📝 UC-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md))
7. **Given** every artefact built, **when** its files exist, **then** each has its SHA-256 checksum recorded. ([📏 BR-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), [📝 UC-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md))
8. **Given** a built file whose name or metadata gives another version than the release's, **when** the artefacts are checked, **then** it is refused. ([📏 BR-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), [📝 UC-F6-11](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md))

## 🚫 Out of scope

- The release definitions, their check and `release --list`, see [T9.64](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The release note, the release flow, the release workflow each Git host renders, the files attached to the host's release and the publication to an index or registry, see [T9.66](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).
- The engine's own install channels, built by its own pipeline, see [REQ-T02-07](../../specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md).

## 🧐 Assumptions

- REQ-T02-07, BR-F6-11, UC-F6-11, FL-F6-03 and E-F6-05 are proposed, waiting for the owner's confirmation; the ticket keeps their Proposed names (`release_version`, `release_artefacts`, `ReleaseArtefact`, `release.artefacts`) as written.
- The roadmap row does not split REQ-T02-07 with T9.66: criteria 8 to 10 of the requirement (the rendered release workflow, the publication and its skip or refusal) are taken as T9.66's, whose areas hold the Git host release code. T9.65 gives the publish commands and the neutral steps and publishes nothing.
- The ticket's areas name no configuration model: the models of `release.artefacts` and of `ReleaseArtefact`, under `src/hscaffold/model/`, are taken as part of the ticket, since `release_artefacts(config)` needs them.
- The specifications do not name the keys of a generic pack's `languages` entry that give its version, build and publish commands; the most conservative new optional keys are chosen in the plan and recorded.
- The ticket graph gives T9.65 no prerequisite, so the build takes the release's version as an input and reads no release definition of T9.64.
