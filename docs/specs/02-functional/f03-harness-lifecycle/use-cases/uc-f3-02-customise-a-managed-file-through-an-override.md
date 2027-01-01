🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F3-02 Customise a managed file through an override

# 📝 UC-F3-02 Customise a managed file through an override

**Status:** ✅ specified

**Built:** ⬜ not yet: `hscaffold override`, `project.overrides-dir`.

## 📑 Summary

A [U01 Team lead](../../../01-users/personas/u01-team-lead.md) or a [U02 Developer](../../../01-users/personas/u02-developer.md) changes a generated file through an override in the overrides folder, so that every later generation and upgrade keeps the change.

## 👤 Personas

- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md), who sets the team's conventions.
- [👤 U02 Developer](../../../01-users/personas/u02-developer.md), who tunes an agent's instructions for the project.
- [👤 U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md), who applies a company-wide override.

## 🎯 Goal

A generated file says what the team wants, and an upgrade never loses it ([D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md)).

## ⚡ Trigger

The person finds a managed file that does not fit the project, for example an agent's brief, a skill or an instructions file, and decides to change it.

## ⏰ Frequency

Per project, a few times in its life; more often in the first weeks.

## 🛫 Preconditions

- The harness is installed, so the manifest lists the file to customise ([E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)).
- The file is managed. A file the manifest lists as team-owned ([REQ-T07-10](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md)) is the team's own: it is edited directly and takes no override. Any other file of a tool's folder that is not managed fails the drift check until it is marked team-owned or, when it changes a managed file, moved into the overrides folder.

## 🛬 Postconditions

- **Succeeded:** the override file exists in the overrides folder, the target file shows the merged result, the manifest records that the file has an override, and a later `hscaffold upgrade` keeps it.
- **Failed:** no override file was written, or the one written is refused with its error; the target file is unchanged.

## 👣 Main flow

1. The person identifies the managed file to change, with `hscaffold doctor` or the manifest.
2. The person creates a file with the same relative path in the overrides folder (`.hscaffold/overrides/`, [I-T07-01](../../../03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)), or runs `hscaffold override add <path>`, which copies the current managed file there.
3. The person edits the override file.
4. The person runs `hscaffold upgrade`.
5. The engine merges the override into the render of that file ([REQ-T07-03](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)).
6. `hscaffold` shows in the preview that the file changed because of its override ([S-F3-01](../../../02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)).
7. The person confirms, and the engine writes the merged file and records its hash in the manifest.

## 🛤️ Alternative flows

- **A1, step 2: extend instead of replace.** The override declares the mode `extend`, so its text is added to the generated one instead of replacing it.
- **A2, step 2: customise through the configuration.** When `harness.yaml` already offers a key for the change, the person uses the key and writes no override ([D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md)).
- **A3: remove an override.** The person deletes the override file and runs `hscaffold upgrade`. The next render is the plain template again.
- **A4: global scope.** The same flow with the overrides folder of the global scope (`~/.hscaffold/overrides/`).

## 🚨 Error flows

- **E1, step 2: the override matches no managed file.** `hscaffold doctor` and `upgrade` list it as an orphan override, with the closest managed path, and write nothing for it.
- **E2, step 5: the override is not valid for its mode** (unreadable, wrong encoding, `extend` on a binary file). The error names the file and the problem, and the render of that file is skipped.
- **E3, step 5: the template changed so much that the override no longer applies** (the `extend` anchor is gone). The upgrade keeps the override, reports the file as "override needs review" and exits with `1`.
- **E4, step 7: the person edited the managed file itself instead of the override.** The drift check finds it ([UC-F3-04](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md)); the person moves the change into an override.

## 📏 Business rules

- [📏 BR-F3-01](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)
- [📏 BR-F3-02](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)
- [📏 BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)

## 🗃️ Entities

- [🗃️ E-F3-02](../../../02-functional/f03-harness-lifecycle/data/e-f3-02-override.md), created, changed or deleted by the person.
- [🗃️ E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md), updated with the hash of the merged file.

## 🎛️ Commands and configuration

- `hscaffold override add <path>` and `hscaffold upgrade`.
- `harness.yaml`: `project.overrides-dir` (Proposed), the folder, `.hscaffold/overrides` by default.

## 📁 Files written

- In the overrides folder: the override file, written by the person (or copied by `override add`).
- By `upgrade`: the merged target file, and the manifest.
- Never: the override files, by any generation.

## 🪛 Adapters involved

The AI coding tool adapter that owns the target file: it names the file's relative path for the scope ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)).

## 🤖 AI involvement

An agent may write an override when the person asks for it, as for any file. It never edits a managed file in place to make a change last, and the drift check catches it if it does.

## 🖥️ Terminal screens

1. [S-F3-01](../../../02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md) (the preview names the overrides applied).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Find the managed file to change"] --> B{"Does harness.yaml offer a key?"}
    B -->|"yes"| A2["Alternative: change the key, no override"]
    B -->|"no"| C["Create the override file in the overrides folder"]
    C --> D["Edit the override"]
    D --> E["Run hscaffold upgrade"]
    E --> F{"Does the override match a managed file?"}
    F -->|"no"| E1["Error: orphan override listed, nothing written"]
    F -->|"yes"| G{"Is the override valid?"}
    G -->|"no"| E2["Error: file and problem named, render skipped"]
    G -->|"yes"| H{"Does it still apply to the template?"}
    H -->|"no"| E3["Error: override needs review, exit 1"]
    H -->|"yes"| I["Preview shows the override applied"]
    I --> J["Confirm, write the merged file, update the manifest"]
    K["Alternative: delete the override file"] --> E
    L["Error: managed file edited in place"] --> M["Drift check reports it, move the change to an override"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Engine
    participant A as AI tool adapter
    P->>H: hscaffold override add .claude/agents/planner.md
    H->>E: copy the managed file to the overrides folder
    E-->>H: override created
    P->>P: edit the override file
    P->>H: hscaffold upgrade
    H->>E: render and merge
    E->>A: template of the file
    A-->>E: template
    E->>E: merge the override
    E-->>H: change listed as override applied
    H-->>P: preview
    P->>H: confirm
    H->>E: apply
    E-->>H: file and manifest written
    H-->>P: summary
```

## ☑️ Acceptance criteria

1. Given an override for a managed file, when `hscaffold upgrade` runs, then the target file shows the override's content and the override file is unchanged.
2. Given a newer template and the same override, when the upgrade runs, then the override still applies.
3. Given an override that matches no managed file, when `hscaffold doctor` runs, then it lists the override as an orphan and exits with `1`.
4. Given the override file is deleted, when the upgrade runs, then the target file is the plain template again.
5. Given an override for a file at global scope, when the project is upgraded, then the global file is not changed.
6. Given an override written with Windows line endings, when the same project is upgraded on Linux, then the merged file has the same hash as on Windows ([REQ-T07-05](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)).

## 🎚️ Non-functional notes

- The overrides folder is plain text and versioned with the project, so the team reviews a customisation as any change.
- Paths in the overrides folder use `/` in the manifest and work with `\` on Windows.
- An override is never read from a path outside the overrides folder (no `..`).

## 📝 Related use cases

- Before: [UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md).
- After: [UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md) (the upgrade that keeps it), [UC-F3-04](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md) (the check that tells an override from an edit).

## ❓ Open questions

None.

---

⬅️ [UC-F3-01 Upgrade the engine and the managed files](uc-f3-01-upgrade-the-engine-and-the-managed-files.md) · ⬆️ [Up](README.md) · ➡️ [UC-F3-03 Install the AI coding tool files at project or global scope](uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md)
