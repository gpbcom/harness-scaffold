# 🎫 T1.10: `upgrade`, `uninstall` and `doctor`

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T1.10](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05) in [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Phase:** [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Sprint:** [S05](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05), no fixed dates (sprints are ordering groups): The adapters, their settings and the lifecycle
- **Epic:** [E1.3 Lifecycle commands](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#epics): `upgrade`, `uninstall` and `doctor` with their preview and report

## 🔭 What it delivers

- `hscaffold upgrade`, which previews every change to the managed files, then rewrites them from the templates merged with the overrides, as [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md) and [📏 BR-F3-07](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md) state, with the preview of [🖥️ S-F3-01](../../specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md) and [📌 REQ-T07-06](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md).
- `hscaffold uninstall`, which removes the files of the manifest of one scope and leaves every other file, as [📝 UC-F3-06](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md) and [📏 BR-F3-06](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md) state.
- `hscaffold doctor`, which reports what is installed and healthy, drift included, as [📝 UC-F3-05](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md) states, with the report of [🖥️ S-F3-02](../../specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md).
- The three command classes in `src/hscaffold/commands/`, which call the modules of `src/hscaffold/modules/lifecycle/`, with their tests in `tests/lifecycle/`, as [🗂️ Repository layout](../../specs/03-technical/repository-layout.md) draws it.
- Non-interactive behaviour as [📌 REQ-T09-02](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md) states, and commands that run again with no further change, as [📌 REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) states.

## 📚 Features, use cases and business rules

- [📝 UC-F3-01 Upgrade the engine and the managed files](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)
- [📝 UC-F3-05 Diagnose an installation](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md)
- [📝 UC-F3-06 Uninstall the harness from a scope](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md)
- [📏 BR-F3-03 A hand-edited managed file fails the drift check and is never overwritten silently](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)
- [📏 BR-F3-06 Uninstall removes only the files of the manifest](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md)
- [📏 BR-F3-07 An upgrade shows its changes before it writes](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md)
- [📌 REQ-T09-02 Non-interactive mode asks nothing](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `commands/` holds one command class per command and no logic, and `modules/lifecycle/` holds upgrade, scopes, doctor and uninstall.
- [📌 REQ-T07-06 Preview of every change](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md): the preview of every change the upgrade would make.

## 🖥️ Screens touched

- ➖ No screen: this ticket changes no front end (`frontend/`). It builds the terminal output of the upgrade preview (S-F3-01) and the doctor report (S-F3-02), whose pages are named `s-f3-NN-*.md` and so do not match the `s-f03-NN-*` pattern that the checker accepts for a screen link.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): a second run of each command changes no file and gives the same output (NFR-REL-01), and a file is written whole or not at all (NFR-REL-03).

## ☑️ Acceptance criteria

1. **Given** a project with a manifest and a newer template, **when** `hscaffold upgrade` runs, **then** it prints the files it would change and writes nothing until the person confirms, and with `--dry-run` no file and no manifest byte changes. ([📏 BR-F3-07](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
2. **Given** no terminal, **when** `hscaffold upgrade --yes` runs, **then** it asks no question, and **when** `hscaffold upgrade` runs without `--yes`, **then** it prints the preview naming `--yes`, writes nothing and exits with `1` (Proposed). ([📏 BR-F3-07](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
3. **Given** an override for a managed file, **when** `hscaffold upgrade` runs, **then** the override is still in force and its file is byte for byte unchanged. ([📏 BR-F3-07](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
4. **Given** a project install and a file of `.claude/` that is not in the manifest, **when** `hscaffold uninstall --scope project` is confirmed, **then** every file of the manifest and the manifest are gone, and every other file, that one included, is unchanged. ([📏 BR-F3-06](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md), [📝 UC-F3-06](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md))
5. **Given** a manifest that names a path outside the scope root, **when** `hscaffold uninstall` runs, **then** that path is not removed and the exit code is not `0` (Proposed). ([📏 BR-F3-06](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md), [📝 UC-F3-06](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md))
6. **Given** a managed file edited by hand, **when** `hscaffold doctor` runs, **then** it names the file with the fix, and exits with `1`. ([📏 BR-F3-03](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md), [📝 UC-F3-05](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md))
7. **Given** each of the three commands has run, **when** it runs again on the same input, **then** it changes nothing more. ([📏 BR-F3-07](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))

## 🚫 Out of scope

- Upgrading `hscaffold` itself, see [P9](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md).
- The first generation of a whole project and `init`, see [P2](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md).
- Adding or removing one adapter, language or module (UC-F3-07), see [P2](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md).
- The managed files, manifest, overrides and drift check these commands call, see [T1.01](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04) to [T1.04](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04).

## 🧐 Assumptions

- The option names `--scope`, `--dry-run`, `--yes` and `--purge-overrides`, the exit codes and the backup folder are marked Proposed in the use cases; they are taken as written there until the owner confirms them.
- UC-F3-01 and BR-F3-07 write nothing with no terminal and no `--yes` (exit `1`, Proposed), while REQ-T09-02 criterion 1 gives exit code 2 for a prompt reached with no terminal; the ticket follows the command pages, as REQ-T09-02 says each command's page decides.
- The roadmap says `tests/lifecycle/` holds the tests; the ticket places the tests of the three commands there.
- The drift check, manifest and override merge of T1.01 to T1.04 exist when this ticket starts, as its sprint follows theirs.
