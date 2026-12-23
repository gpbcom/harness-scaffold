🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F2-01 Adoption changes no existing file without a backup and a confirmation

# 📏 BR-F2-01 Adoption changes no existing file without a backup and a confirmation

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Adoption changes no existing file of the project without first copying it to a backup, and without the maintainer's confirmation.

## 💭 Why

An existing project holds the team's work: its own `CLAUDE.md`, CI and hooks. Losing one silently breaks trust in the tool, and is the first risk of the adoption phase (P7). Generated files are managed by the tool ([D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md)), so a replaced file must be recoverable.

## 🔎 Examples

| Case | Result |
| --- | --- |
| The project has a `CLAUDE.md` and the harness installs its own | Preview lists it as a replacement with its backup path, the maintainer confirms, the copy is made and checked, then the file is replaced |
| A file the harness creates does not exist yet | No backup needed; it is listed as new in the preview and written after confirmation |
| The maintainer refuses the preview | Nothing is written, no backup is made |
| The backup copy differs from the original (hash) | No file is replaced; the error names the file |
| `hscaffold adopt` runs a second time on an adopted project | Every file matches its manifest entry, so no file is replaced and no backup is made |
| No TTY and no `--yes` (Proposed flag) | The preview is printed and nothing is written |
| A scan, an extraction or a review | They write only under `.hscaffold/adoption/` (Proposed), never an existing project file |

## 📍 Applies to

[UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md) (installation), [UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md) (the scan writes nothing), [FL-F2-01](../../../02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md), [E-F2-03](../../../02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md) (the report lists every backup).

## 🚧 Exceptions

None for the backup. The confirmation may be given non-interactively with `--yes` (Proposed) by a person who wrote the command, never by an agent ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 🎛️ Configurable

The backup folder may be moved with a key under `rules.adoption` (Proposed). The backup and the confirmation cannot be switched off.

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [BR-F2-02 Every extracted rule cites its source file and line](br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)
