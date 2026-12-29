🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F2-07 Install the harness on the adopted project

# 📝 UC-F2-07 Install the harness on the adopted project

**Status:** ✅ specified

## 📑 Summary

`hscaffold adopt` installs the harness on the project beside what exists: the confirmed rules, the files of each AI coding tool and `harness.yaml`, with every replaced file backed up first, ending in an adoption report.

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

The project has the harness installed with the rules the team confirmed, nothing it owned is lost, and a report says what was done.

## ⚡ Trigger

The maintainer confirms the review summary of [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md).

## ⏰ Frequency

Once per adoption. Run again on an adopted project, it changes nothing ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

## 🛫 Preconditions

- The review of [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md) ended with at least one decision, or no rule exists.
- The working tree is committed or the maintainer accepts uncommitted changes (a warning, not a refusal).
- Enough disk space for the backups.

## 🛬 Postconditions

- On success: confirmed rules are in the harness's rule index, pages and enforcement registry ([E-F7-01](../../../02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md), [E-F7-02](../../../02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md)); the AI coding tool files are installed as managed files with a manifest ([E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)); `harness.yaml` is written; every replaced file has its backup; the report is written and shown on [S-F2-03](../../../02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md); `hscaffold doctor` passes.
- On failure: files already replaced are restored from their backups; the project is as it was.

## 👣 Main flow

1. The engine builds `harness.yaml` from the scan and the decisions: `languages`, `git`, `project-management` (as far as found), `ai-tools` and their scope ([D24](../../../06-decisions/product/d24-project-or-global-scope.md)), and the modules chosen ([UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md) shape).
2. The engine renders the files to install through the managed files engine ([REQ-T07-01](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)): the rule index, rule pages and enforcement registry for the confirmed rules, the agent and skill files, hooks and CI of the chosen modules.
3. The engine compares each file to install with the project. A file that does not exist is new; a file that exists is a replacement.
4. `hscaffold` shows the preview: new files, files to replace and their backup path ([REQ-T07-06](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md)), and asks for a confirmation ([BR-F2-01](../../../02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md)).
5. On confirmation, the engine copies each file to replace to `.hscaffold/adoption/backups/<timestamp>/<original path>`, and checks the copy has the same bytes (hash).
6. The engine writes the new and replacement files, lists them in the manifest with their hash ([REQ-T07-02](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)), and keeps what the team still wants of a replaced file as an override ([D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md), [UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md)).
7. The engine runs the doctor ([UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md)) on the result.
8. The engine writes the adoption report ([E-F2-03](../../../02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md)) and shows [S-F2-03](../../../02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md), with the next steps: commit, `hscaffold doctor`, and, for a project with a GUI, [UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md).

## 🛤️ Alternative flows

1. **No confirmed rule (step 2).** The harness is installed with the language packs' own rules; the report says no project rule was adopted.
2. **Non-interactive (step 4).** Confirmation is given by `--yes`; without it, the run writes nothing and prints the preview as its output. Backups are never skipped.
3. **Run again (step 3).** Every file already matches its manifest entry. Nothing is written, no backup is made, and the report says "unchanged".
4. **Global scope (step 1).** AI tool files chosen at global scope go to the user's configuration; replaced files there are backed up the same way ([BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).
5. **A name clash (step 3).** A file the team had that carries the name of a managed file but not its content is a clash: the preview asks to rename it and keep it team-owned (recommended), to keep it as an override merged in and never discarded ([BR-F3-02](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)), or to replace it after its backup ([BR-F2-07](../../../02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md)).
6. **Dry run (step 4).** `--dry-run` prints the preview and stops.
7. **The team's own files (step 3).** Every other file already in a chosen tool's folder that the harness does not generate is kept, scanned, shown as "kept, team-owned" in the preview, and listed team-owned in the manifest once confirmed ([BR-F2-08](../../../02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md)).

## 🚨 Error flows

1. **Backup fails (step 5).** Copy or hash check fails. Nothing is replaced; the error names the file and the cause.
2. **Write fails midway (step 6).** The engine restores every replaced file from its backup, removes the files it created, and exits non-zero with a message listing both ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
3. **Hand-edited managed file found on a second run (step 3).** Reported by the drift check ([BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)); never overwritten silently.
4. **Doctor fails (step 7).** The installation is kept and the report lists the failing checks with what to do.
5. **Confirmation refused (step 4).** Nothing is written.

## 📏 Business rules

[BR-F2-01](../../../02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [BR-F2-04](../../../02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), [BR-F2-02](../../../02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [BR-F3-01](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md), [BR-F2-07](../../../02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md), [BR-F2-08](../../../02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md).

## 🗃️ Entities

Reads [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) and [E-F2-02](../../../02-functional/f02-project-adoption/data/e-f2-02-rule-source.md); creates [E-F2-03](../../../02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md); writes [E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md) and [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).

## 🎛️ Commands and configuration

`hscaffold adopt`, `--yes` and `--dry-run`. `harness.yaml` keys written: `project`, `languages`, `git`, `project-management`, `ai-tools`, `modules`, `rules` ([I-T01-02](../../../03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)).

## 📁 Files written

- `harness.yaml`, the manifest, the rule index, rule pages and enforcement registry, the files of each chosen AI coding tool, at project or global scope.
- `.hscaffold/adoption/backups/<timestamp>/...`, `.hscaffold/adoption/review.yaml` and `.hscaffold/adoption/report.md`.
- Existing files of the project are replaced only after a backup and a confirmation.

## 🪛 Adapters involved

The AI coding tool adapters of `ai-tools` ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)), the language packs found ([I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)), and the Git host adapter for its CI template ([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)).

## 🤖 AI involvement

None: the installation is deterministic. No agent writes a file here.

## 🖥️ Terminal screens

[S-F2-03](../../../02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md) Adoption report, preceded by the preview of replaced files (the preview layout of [S-F3-01](../../../02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Build harness.yaml from scan and decisions"] --> B["Render the files to install"]
    B --> C{"Any rule confirmed?"}
    C -- "No" --> ALT1["Alternative: install pack rules only"]
    C -- "Yes" --> D["Compare with the project"]
    ALT1 --> D
    D --> E{"Every file matches the manifest?"}
    E -- "Yes" --> ALT3["Alternative: unchanged, write nothing"]
    E -- "No" --> F["Show the preview"]
    F --> G{"Dry run?"}
    G -- "Yes" --> ALT6["Alternative: stop after preview"]
    G -- "No" --> H{"Confirmed?"}
    H -- "No" --> E5["Error: nothing written, exit non-zero"]
    H -- "Yes" --> I["Copy replaced files to the backup folder"]
    I --> J{"Backup bytes equal?"}
    J -- "No" --> E1["Error: replace nothing, name the file"]
    J -- "Yes" --> K["Write files, update the manifest"]
    K --> L{"Write fails?"}
    L -- "Yes" --> E2["Error: restore from backups, remove created files"]
    L -- "No" --> M["Run doctor"]
    M --> N{"Doctor passes?"}
    N -- "No" --> E4["Error: keep, list failing checks"]
    N -- "Yes" --> O["Write the adoption report"]
    E4 --> O
    O --> P["Show S-F2-03"]
    ALT3 --> P
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor M as Maintainer
    participant H as hscaffold
    participant E as Engine
    participant T as Managed files
    participant A as Adapters and packs
    M->>H: confirm the summary
    H->>E: install(decisions)
    E->>A: render files for packs and tools
    A-->>E: files to install
    E->>T: plan(files, manifest)
    T-->>E: new files, replacements
    E-->>H: preview
    H-->>M: files to replace and backup paths
    M->>H: confirm
    E->>T: back up replacements, check hashes
    E->>T: write files, update manifest
    E->>E: run doctor, write report
    H-->>M: S-F2-03
```

## ☑️ Acceptance criteria

1. Given a Python sample and a TypeScript sample, when the installation runs on Windows, macOS and Linux, then every replaced file has a backup with the same bytes and `hscaffold doctor` passes.
2. Given a confirmation refused, when the run ends, then the folder hash is unchanged.
3. Given an adopted project, when `hscaffold adopt` runs again, then no file changes and no backup is made.
4. Given a write that fails midway, when the run ends, then every replaced file is restored and every created file is removed.
5. Given no TTY and no `--yes`, when the run reaches the confirmation, then nothing is written.
6. Given an adopted project, when `hscaffold uninstall` runs, then only the files of the manifest are removed ([BR-F3-06](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md)).

## 🎚️ Non-functional notes

- Files are written with the line endings of the project and the encoding of each file ([REQ-T07-05](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)).
- The installation is atomic as far as the system allows: backups first, writes after.
- No secret is written to any file ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).

## 📝 Related use cases

Before: [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md). After: [UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md), [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md) (specify the code), and for a GUI project [UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md).

## ❓ Open questions

[Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) (a mixed repository).

---

⬅️ [UC-F2-06 Review and confirm the proposed rules](uc-f2-06-review-and-confirm-the-proposed-rules.md) · ⬆️ [Up](README.md) · ➡️ [UC-F2-08 Import a BMAD or OpenSpec project](uc-f2-08-import-a-bmad-or-openspec-project.md)
