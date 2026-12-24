# 🎫 T7.07: Installation on the adopted project, with backups

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T7.07](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20) in [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Phase:** [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Sprint:** [S20](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20), no fixed dates (sprints are ordering groups): the inference, the review, the installation, the screen specifications and the importers
- **Epic:** [E7.2 Adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#epics): the review of the proposed rules and the installation with backups, ending in the adoption report

## 🔭 What it delivers

- The installation step of the `adopt` flow, in `src/hscaffold/module/adoption/install/` and `src/hscaffold/command/adopt.py`, as [UC-F2-07 Install the harness on the adopted project](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md) states: `harness.yaml` built from the scan and the decisions, the files rendered through the managed files engine, a preview, a confirmation, the backups, the writes and the doctor.
- Every existing file the harness would replace copied to a backup, with its bytes checked by hash, and replaced only after confirmation, as [BR-F2-01 Adoption changes no existing file without a backup and a confirmation](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md) states.
- The written files listed in the manifest with their hash, as [REQ-T07-02 Manifest of managed files](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md) states.
- The adoption report model, in `src/hscaffold/model/adoption/report/`, listing rules, sources, backups, installed files, unenforced rules and what was not read, written for people and for tools, also after a cancelled or failed run, as [E-F2-03 Adoption report](../../specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md) states.
- The report screen with its next steps, as [S-F2-03 Adoption report](../../specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md) states.
- The tests of the step in `tests/module/adoption/install/` and an end-to-end test on temporary copies of a Python sample and a TypeScript sample in `tests/e2e/adoption/`, as [Repository layout](../../technical/layout.md#tree) places them.

## 📚 Features, use cases and business rules

- [📝 UC-F2-07 Install the harness on the adopted project](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md)
- [🔀 FL-F2-01 Adopt an existing project](../../specs/02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md): step 8, "Install the harness with backups and write the report".
- [📏 BR-F2-01 Adoption changes no existing file without a backup and a confirmation](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md)
- [📏 BR-F2-02 Every extracted rule cites its source file and line](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)
- [📏 BR-F2-04 A rule with no enforcer is listed as unenforced](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)
- [📏 BR-F3-01 A managed file belongs to the tool](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)
- [📏 BR-F3-02 An override is never overwritten](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)
- [📏 BR-F3-03 A hand-edited managed file fails the drift check and is never overwritten silently](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)
- [📏 BR-F3-05 What belongs to one repository never goes to the global scope](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
- [🗃️ E-F2-01 Extracted rule](../../specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md)
- [🗃️ E-F2-02 Rule source](../../specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md)
- [🗃️ E-F2-03 Adoption report](../../specs/02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md)
- [🗃️ E-F3-01 Manifest of managed files](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)
- [🗃️ E-F1-01 Harness configuration (`harness.yaml`)](../../specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)
- [🗃️ E-F7-01 Rule](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md)
- [🗃️ E-F7-02 Enforcer](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [📌 REQ-T07-01 Templates rendered with the project's configuration](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)
- [📌 REQ-T07-02 Manifest of managed files](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)
- [📌 REQ-T07-05 Line endings and encodings right on every platform](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)
- [📌 REQ-T07-06 Preview of every change](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📌 REQ-T08-04 Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📌 REQ-T09-02 Non-interactive mode asks nothing](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)
- [📌 REQ-T09-03 Plain output without a TTY or with `NO_COLOR`](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)
- [📜 D15 Managed files plus overrides](../../specs/06-decisions/product/d15-managed-files-plus-overrides.md)
- [📜 D24 Project or global scope for the AI coding tool](../../specs/06-decisions/product/d24-project-or-global-scope.md)

## 🏗️ Technical pages it builds on

- [🏗️ Architecture: the six layers](../../technical/architecture.md#the-six-layers): the `module` layer holds the `adoption` feature and uses only the layers below it, and a command class calls a module.
- [🏗️ Architecture: managed files and the orchestrator](../../technical/architecture.md#managed-files-and-the-orchestrator): `engine/managed/` renders the files, keeps the manifest and applies the overrides.
- [🏗️ Repository layout](../../technical/layout.md#tree): where the module, the model, the command and the tests sit.

## 🖥️ Screens touched

- [🖥️ S-F2-03: Adoption report](../../specs/02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md)

## 📊 Budgets touched

- [⏱️ Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): a second run changes no file (NFR-REL-01), and an install that fails at its third file leaves the backups of the replaced files in place and names the folder (NFR-REL-03).
- [⏱️ Platforms](../../specs/05-non-functional/platforms.md#measure): printed and stored project paths use forward slashes (NFR-PLAT-03), and files are written with the line endings and encoding of the project (NFR-PLAT-04).

## ☑️ Acceptance criteria

1. **Given** temporary copies of a Python sample and a TypeScript sample, **when** the installation runs on Windows, macOS and Linux, **then** every replaced file has a backup with the same bytes and `hscaffold doctor` passes. ([📏 BR-F2-01](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [📝 UC-F2-07](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md))
2. **Given** an adopted project, **when** `hscaffold adopt` runs again, **then** no file changes, no backup is made and the report says "unchanged". ([📏 BR-F2-01](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [📝 UC-F2-07](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md))
3. **Given** the preview of the installation, **when** the confirmation is refused, **then** nothing is written, no backup is made and the folder hash is unchanged. ([📏 BR-F2-01](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [📝 UC-F2-07](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md))
4. **Given** no TTY and no `--yes`, **when** the run reaches the confirmation, **then** the preview is printed and nothing is written. ([📏 BR-F2-01](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [📝 UC-F2-07](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md))
5. **Given** `--dry-run`, **when** the run reaches the preview, **then** it prints the new files and the files to replace with their backup paths, and stops without writing. ([📏 BR-F2-01](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [📝 UC-F2-07](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md))
6. **Given** a backup whose bytes differ from the original, **when** the hash is checked, **then** no file is replaced and the error names the file and the cause. ([📏 BR-F2-01](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [📝 UC-F2-07](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md))
7. **Given** a write that fails midway, **when** the run ends, **then** every replaced file is restored, every created file is removed and the run exits non-zero with a message listing both. ([📏 BR-F2-01](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [📝 UC-F2-07](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md))
8. **Given** a confirmed installation, **when** it ends, **then** every new and replacement file is listed in the manifest with its hash. ([📏 BR-F3-01](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md), [📝 UC-F2-07](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md))
9. **Given** a finished installation, **when** the adoption report is written, **then** it lists the rules with their status and sources, the backups, the installed files, the unenforced rules and what was not read, and holds no secret. ([📏 BR-F2-04](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), [📝 UC-F2-07](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md))
10. **Given** no confirmed rule, **when** the installation runs, **then** the harness is installed with the rules of the language packs and the report says no project rule was adopted. ([📏 BR-F2-04](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), [📝 UC-F2-07](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md))
11. **Given** a doctor that fails after the writes, **when** the run ends, **then** the installation is kept, the report lists the failing checks with what to do and the exit code is non-zero. ([📏 BR-F2-01](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [📝 UC-F2-07](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md))

## 🚫 Out of scope

- The review of the proposed rules, see [T7.06](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).
- The screens of an existing application, their screenshots and specifications, see [T7.08 and T7.09](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19) and [T7.10](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).
- The import of a BMAD or OpenSpec project, see [T7.11](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).

## 🧐 Assumptions

- The backup folder `.hscaffold/adoption/backups/<timestamp>/`, the report files `.hscaffold/adoption/report.md` and `report.json`, and the `--yes` and `--dry-run` flags are Proposed in UC-F2-07 and E-F2-03; the ticket takes them as written.
- The `rules.adoption` key that moves the backup folder is Proposed in BR-F2-01 and the roadmap row does not name it; the ticket does not add it.
- The `hscaffold adopt --report` flag is Proposed in S-F2-03 and the roadmap row does not name it; the ticket does not add it.
- A working tree with uncommitted changes gives a warning, not a refusal (Proposed in UC-F2-07).
- `hscaffold uninstall` removing only the files of the manifest (UC-F2-07, acceptance criterion 6) is the uninstall command's behaviour; the roadmap row does not give it to this ticket, which only writes the manifest.
- The ticket uses the managed files engine, the doctor and the adapters and packs as they exist; it builds none of them.
- The specifications give the adoption no time or size measure for the installation; no performance budget is taken.
- The adoption of a repository that mixes language packs is still open (Q7); the ticket settles nothing about it.
