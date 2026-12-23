# 🎫 T7.01: Scan of an existing project

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T7.01](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19) in [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Phase:** [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Sprint:** [S19](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19), no fixed dates (sprints are ordering groups): the scan, three deterministic extractors and the screens found
- **Epic:** [E7.1 Extraction](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#epics): the scan, then one extractor per source of D11, all producing the same extracted-rule model with its sources

## 🔭 What it delivers

- `hscaffold adopt` starts by scanning the folder: languages, package managers, Git host (from the remote), CI files, AI coding tool files and specifications if any, through the registries of packs and adapters, in `src/hscaffold/module/adoption/scan/` and `src/hscaffold/model/adoption/scan/`, as [UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md) and [REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md) state.
- The scan changes nothing and is shown as [S-F2-01](../../specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), through `src/hscaffold/command/adopt.py`, with the flag `--scan-only` (a flag proposed here) that stops after the scan.
- The extracted-rule and rule-source models that the other tickets of the epic fill, in `src/hscaffold/model/adoption/rule/`, as [E-F2-01](../../specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) and [E-F2-02](../../specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md) describe them.
- The registry of steps of the `adopt` flow, through which the later tickets add their step, as [FL-F2-01](../../specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md) orders the steps.
- Tests in `tests/module/adoption/scan/`.

## 📚 Features, use cases and business rules

- [📝 UC-F2-01 Scan an existing project](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)
- [🖥️ S-F2-01 Scan results](../../specs/02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md)
- [🔀 FL-F2-01 Adopt an existing project](../../specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md)
- [🗃️ E-F2-01 Extracted rule](../../specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md)
- [🗃️ E-F2-02 Rule source](../../specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md)
- [📏 BR-F2-01 Adoption changes no existing file without a backup and a confirmation](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md)
- [📏 BR-F2-02 Every extracted rule cites its source file and line](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): each registered language pack is asked whether it recognises the folder, from its marker files.
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md): the Git host adapters are asked which one claims the remote and which CI files they know.
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): each AI coding tool adapter names the instruction files it owns.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `adopt` is a command class of `command/` that calls the `module/adoption/` code, and the models go in `model/`.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end (`frontend/`); the scan results of S-F2-01 are printed by the command line.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md): the scan runs on Windows, macOS and Linux in CI, and paths print with forward slashes on every system.

## ☑️ Acceptance criteria

1. **Given** a Python sample and a TypeScript sample, **when** `hscaffold adopt --scan-only` runs, **then** each sample's languages, package managers, Git host, CI files and AI tool files are listed, on Windows, macOS and Linux. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))
2. **Given** any sample, **when** the scan ends, **then** the hash of the folder is the same as before and no file is written. ([📏 BR-F2-01](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))
3. **Given** an empty folder, **when** `hscaffold adopt` runs, **then** it exits non-zero, writes nothing and names `hscaffold init`. ([📏 BR-F2-01](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))
4. **Given** a file the process cannot read, **when** the scan runs, **then** it is listed as "not read" with its reason and the scan still ends. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))
5. **Given** a folder with no remote, **when** the scan runs, **then** the Git host is "plain Git" and no network call is made. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))
6. **Given** a scanned file that holds a secret, **when** the scan runs, **then** the output and the log hold its path and never its value. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))
7. **Given** a pack or an adapter that raises an error, **when** the scan runs, **then** it names the adapter and the error, marks its part "not scanned" and continues without printing a guess. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))
8. **Given** a pack or an adapter installed beside the engine, **when** the scan runs, **then** it is asked through the registry with no change to the engine and no name of a pack or adapter in the scan's code. ([📌 REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))
9. **Given** the extracted-rule and rule-source models, **when** a rule has no source or a source has no path, **then** it is refused with the field name. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))
10. **Given** the registry of steps of the `adopt` flow, **when** a later ticket registers its step, **then** it runs after the scan with no change to the scan. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))

## 🚫 Out of scope

- The rules of the AI coding tool instructions, see [T7.02](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- The rules of the linter and formatter configuration, see [T7.03](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- What CI, hooks and branch protection enforce, see [T7.04](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- The conventions inferred by an agent, see [T7.05](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).
- The review of the proposed rules and the installation with backups, see [T7.06 and T7.07](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).
- The screens of a running application, see [T7.08](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).

## 🧐 Assumptions

- The page of S-F2-01 is named `s-f2-01-scan-results.md`, which the ticket checker's screen pattern (`s-fNN-MM-*.md`) refuses, so "Screens touched" says no screen and S-F2-01 stays linked in the other sections; renaming the page is a change to the specifications.
- The flag `--scan-only` is Proposed in the specifications and named by the roadmap row; it is built as the row says.
- [`docs/technical/`](../../technical/README.md) holds no design page for adoption; the specification pages of F2, T1, T2, T3 and T5 are the technical pages.
- The pages of F2 and REQ-T01-05 are Proposed; the ticket builds them as the roadmap row says.
- The roadmap row says the scan "runs on Windows, macOS and Linux in CI"; this is taken as acceptance criterion 1 and linked to the Platforms page.
- The Git host adapters, language packs and AI coding tool adapters are built in earlier phases; the scan only asks them through the registry.
- The roadmap row names the folders `module/adoption/scan/` and `model/adoption/scan/` and `model/adoption/rule/` (singular) while the epic row lists plurals; the ticket row is followed.
- The convention tests (singular folder names, one class per file) apply to the new code; the plan decides the files.
- The structure of the "registry of steps" is not specified beyond "through which the later tickets add their step"; it is left to the plan.
- The `rules.adoption.inference.enabled` key and the `i` toggle of S-F2-01 belong to the inference (T7.05) and are not built here.
