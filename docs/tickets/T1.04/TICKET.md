# 🎫 T1.04: Drift check of hand-edited files

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T1.04](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04) in [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Phase:** [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Sprint:** [S04](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04), no fixed dates (sprints are ordering groups): Managed files and the adapter interface
- **Epic:** [E1.1 Managed files](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#epics): template rendering, the manifest, the overrides folder and the drift check

## 🔭 What it delivers

- The check that compares each managed file with its hash in the manifest, as a class in `src/hscaffold/managed/` that the CI and `doctor` call, as [REQ-T07-04](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md) states.
- A list of every file edited by hand or missing, and a non-zero exit code, with nothing written, as [UC-F3-04](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md) describes.
- A comparison that ignores line endings and a byte order mark, hashing as [REQ-T07-05](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md) states.
- Its tests in `tests/managed/`.

## 📚 Features, use cases and business rules

- [📌 REQ-T07-04: Drift check](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md)
- [📌 REQ-T07-05: Line endings and encodings right on every platform](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)
- [📌 REQ-T07-02: Manifest of managed files](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)
- [📝 UC-F3-04: Check for hand-edited managed files](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md)
- [📏 BR-F3-03: A hand-edited managed file fails the drift check and is never overwritten silently](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)
- [📏 BR-F3-02: An override is never overwritten](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)
- [🗃️ E-F3-01: Manifest of managed files](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)
- [📜 D15: Managed files plus overrides](../../specs/06-decisions/product/d15-managed-files-plus-overrides.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#tree): `src/hscaffold/managed/` holds the templates, rendering, manifest, overrides and drift (T7).
- [⚙️ T7 Templates and managed files](../../specs/03-technical/t07-templates-and-managed-files/README.md): the technical capability that holds REQ-T07-04 and REQ-T07-05.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a class in the engine; the drift section of S-F3-02 is printed by `doctor` in T1.10.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): NFR-PERF-02, the drift check ends in about 1 second for a few hundred files (Proposed target).
- [💻 Platforms](../../specs/05-non-functional/platforms.md): the verdict is the same on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** a managed file edited by hand, **when** the check runs, **then** it lists the file as drifted and exits non-zero. ([📏 BR-F3-03](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md), [📝 UC-F3-04](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md))
2. **Given** a managed file deleted, **when** the check runs, **then** it lists the file as missing and exits non-zero. ([📏 BR-F3-03](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md), [📝 UC-F3-04](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md))
3. **Given** only a file of the overrides folder changed, **when** the check runs, **then** there is no drift and the exit code is 0. ([📏 BR-F3-03](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md), [📝 UC-F3-04](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md))
4. **Given** a managed file whose only difference is CRLF against LF, or a byte order mark, **when** the check runs, **then** there is no drift. ([📏 BR-F3-03](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md), [📝 UC-F3-04](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md))
5. **Given** nothing changed, **when** the check runs, **then** it prints only a short "No drift." and exits 0. ([📏 BR-F3-03](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md), [📝 UC-F3-04](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md))
6. **Given** the check ran, **when** the files are compared before and after, **then** no file and no manifest changed, and it needed no network and no credential. ([📏 BR-F3-03](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md), [📝 UC-F3-04](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md))

## 🚫 Out of scope

- The `doctor` command and its `--drift-only` option, and its report screen, see [T1.10](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- Rendering templates and the manifest itself, see [T1.01](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04) and [T1.02](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04).
- Restoring a drifted file, which `upgrade` does, see [T1.10](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- Reporting a newer template as outdated (REQ-T07-04 criterion 7) and the exit code 2 for a missing or invalid manifest: neither is in the roadmap row's "done when".

## 🧐 Assumptions

- The exit codes (0 clean, 1 drift or missing, 2 not installed or manifest error) are Proposed in UC-F3-04; the ticket only requires non-zero on drift, as the roadmap row says.
- The roadmap row names no budget; NFR-PERF-02 and the platforms page are listed because REQ-T07-04 and UC-F3-04 give the measures, and they are not a gate of this ticket's "done when".
- The command line (`doctor --drift-only`) is T1.10's, so this ticket delivers the class with an exit status the command will return.
