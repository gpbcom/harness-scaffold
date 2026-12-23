# 🎫 T1.02: Manifest of managed files

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T1.02](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04) in [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Phase:** [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Sprint:** [S04](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04), no fixed dates (sprints are ordering groups): Managed files and the adapter interface
- **Epic:** [E1.1 Managed files](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#epics): template rendering, the manifest, the overrides folder and the drift check

## 🔭 What it delivers

- The manifest of E-F3-01 in `src/hscaffold/managed/`: for each managed file its path, its template, its scope and its hash, written beside the files of its scope, as [REQ-T07-02](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md) states.
- A manifest written so that a second generation of the same input changes no file and not the manifest, as [REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) states.
- The rule that only a file of the manifest is managed, as [BR-F3-01](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md) states.
- Tests in `tests/managed/`.

## 📚 Features, use cases and business rules

- [📌 REQ-T07-02 Manifest of managed files](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [🗃️ E-F3-01 Manifest of managed files](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)
- [📏 BR-F3-01 A managed file belongs to the tool](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)
- [📝 UC-F3-01 Upgrade the engine and the managed files](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)
- [📜 D15 Managed files plus overrides](../../specs/06-decisions/product/d15-managed-files-plus-overrides.md)

## 🏗️ Technical pages it builds on

- [⚙️ T7 Templates and managed files](../../specs/03-technical/t07-templates-and-managed-files/README.md): the technical capability that holds REQ-T07-02.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): `managed/` holds "templates, rendering, manifest, overrides, drift (T7)".

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a file model of a command line engine, and no front end.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): a second run changes no file, and the output of one input gives the same bytes (NFR-REL-01, NFR-REL-02).

## ☑️ Acceptance criteria

1. **Given** a generation, **when** it ends, **then** the manifest of the scope lists every file written, with `path`, `tool`, `kind`, `template` and `hash`, sorted by `path`. ([📏 BR-F3-01](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
2. **Given** a second generation of the same input, **when** it ends, **then** no file and not the manifest is changed. ([📏 BR-F3-01](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
3. **Given** a file that is not in the manifest, **when** the manifest is read, **then** the file is never listed as managed. ([📏 BR-F3-01](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
4. **Given** a manifest with an unknown `manifest-version`, a path outside `root`, a duplicate path or a malformed hash, **when** a command reads it, **then** the command refuses it, names the file and the field, and writes nothing. ([📏 BR-F3-01](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
5. **Given** a generation that fails halfway, **when** it ends, **then** the manifest lists only the files that are really written, and the files it created before the failure are removed. ([📏 BR-F3-01](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
6. **Given** any manifest, **when** it is searched, **then** it holds no credential. ([📏 BR-F3-01](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))

## 🚫 Out of scope

- Template rendering and the line endings and encodings of the files, see [T1.01](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04).
- The overrides folder merged at generation, see [T1.03](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04).
- The drift check that compares each file with its hash, see [T1.04](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04).
- The commands `upgrade`, `uninstall` and `doctor` and `hscaffold unmanage`, see [T1.10](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).

## 🧐 Assumptions

- The manifest's field names, its JSON format and its paths (`.hscaffold/manifest.json`, `~/.hscaffold/manifest.json`) are Proposed in the specifications; the ticket follows them and takes the project path for the scope this ticket writes.
- The roadmap row cites BR-F3-01 only, so the criteria cite it and UC-F3-01 (the use case that writes the manifest) as the closest use case.
- The `hscaffold unmanage <path>` command of REQ-T07-02 is Proposed and belongs to no ticket of P1, so it is left out of the criteria.
- The hash is the `sha256` of the content after the normalisation of REQ-T07-05, which T1.01 builds; the ticket uses that normalisation and does not define it.
