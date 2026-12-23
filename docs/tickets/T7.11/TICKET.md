# 🎫 T7.11: Importers from BMAD and OpenSpec

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T7.11](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20) in [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Phase:** [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Sprint:** [S20](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20), no fixed dates (sprints are ordering groups): the inference, the review, the installation, the screen specifications and the importers
- **Epic:** [E7.1 Extraction](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#epics): the scan, then one extractor per source of D11, all producing the same extracted-rule model with its sources

## 🔭 What it delivers

- The import of a BMAD project (its brief, PRD, architecture and ticket tree) and of an OpenSpec project (its specifications and changes) into the specifications of the project: one page per item with its next free ID, every ID of the source kept as an alias, in `src/hscaffold/module/adoption/importer/` with tests in `tests/module/adoption/importer/`, as [UC-F2-08 Import a BMAD or OpenSpec project](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md) states.
- OpenSpec changes read as the deltas of T3.37 (change proposals), as [UC-F2-08 Import a BMAD or OpenSpec project](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md) states in its main flow, step 3.
- The import runs as a step of the `adopt` flow, with a flag (`--from bmad` or `--from openspec`, Proposed), added through the registry of steps T7.01 builds; without the flag `hscaffold adopt` behaves as before, as [D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) states.
- A file of the source is read, never changed; a page that would replace an existing one is backed up and asked about, as [BR-F2-01 Adoption changes no existing file without a backup and a confirmation](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md) states.
- A finding of the import is a clarification question, the exit code unchanged, as the roadmap row states.

## 📚 Features, use cases and business rules

- [📝 UC-F2-08 Import a BMAD or OpenSpec project](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md)
- [📏 BR-F2-01 Adoption changes no existing file without a backup and a confirmation](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md)
- [📏 BR-F4-04 Nothing is invented](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)
- [📏 BR-F4-01 One page per item, with its ID](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)
- [🗃️ E-F4-05 Change proposal](../../specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [📜 D46 The scope of V2 and the head-to-head](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [Architecture](../../technical/architecture.md#the-six-layers): the `module` layer holds the `adoption` feature and uses only the layers below it.
- [Repository layout](../../technical/layout.md): `src/hscaffold/module/adoption/` and `tests/module/adoption/` are where the importer module and its tests sit.

## 🖥️ Screens touched

- ➖ No screen: the roadmap row names none, and UC-F2-08 only reuses the shape of the adoption report S-F2-03 and the questions S-F4-02, which other tickets build.

## 📊 Budgets touched

- The roadmap row and the specifications give this ticket no budget of `docs/specs/05-non-functional/`.

## ☑️ Acceptance criteria

1. **Given** a sample BMAD project and a sample OpenSpec project, **when** the import runs with its flag and is confirmed, **then** it writes pages that pass the specification check, each with its next free ID and "(Proposed)". ([📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [📝 UC-F2-08](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md))
2. **Given** an imported source, **when** the import map is read, **then** each source ID is found as an alias of the page that took it. ([📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [📝 UC-F2-08](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md))
3. **Given** the samples, **when** the import ends, **then** the sample's own files are byte-identical. ([📏 BR-F2-01](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [📝 UC-F2-08](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md))
4. **Given** a page that would replace an existing one, **when** the import runs, **then** a backup is saved first and the page is replaced only after the person confirmed that file. ([📏 BR-F2-01](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [📝 UC-F2-08](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md))
5. **Given** no flag, **when** `hscaffold adopt` runs, **then** it behaves as before and the existing tests pass unchanged. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [📝 UC-F2-08](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md))
6. **Given** imported pages with a finding of the checks, **when** the import ends, **then** each finding is a clarification question and the exit code is unchanged. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F2-08](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md))
7. **Given** the same source imported twice, **when** the second run ends, **then** no page is created twice. ([📌 REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), [📝 UC-F2-08](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md))
8. **Given** an OpenSpec change, **when** it is imported, **then** it becomes a change proposal read as a delta. ([🗃️ E-F4-05](../../specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md), [📝 UC-F2-08](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md))

## 🚫 Out of scope

- The scan and the registry of steps of the `adopt` flow, see [T7.01](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- The deltas of change proposals, see [T3.37](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md).
- The review of rules and the installation with backups, see [T7.06](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20) and [T7.07](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).

## 🧐 Assumptions

- The flags `--from bmad` and `--from openspec` are Proposed in the roadmap row; they are used as written. UC-F2-08 names a separate `hscaffold import` command (Proposed); this ticket follows the roadmap row, a step of `adopt`.
- The import map location `.hscaffold/imports/<source>.json` and the backup folder `.hscaffold/backups/<timestamp>/` are Proposed in UC-F2-08 and used as the most conservative option.
- The roadmap row gives the module path `import/`, which cannot be a Python package name; the ticket graph gives `importer/`, which is used.
- Without an AI coding tool set up, only the items the structure of the source states are imported and the rest is listed as "not imported", as UC-F2-08 states.
