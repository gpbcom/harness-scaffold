🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F3-06 Uninstall the harness from a scope

# 📝 UC-F3-06 Uninstall the harness from a scope

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md) or a [U01 Team lead](../../../01-users/personas/u01-team-lead.md) removes the harness from one scope: `hscaffold uninstall` deletes exactly the files of that scope's manifest, and nothing else.

## 👤 Personas

- [👤 U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md), who cleans a machine.
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md), who removes the harness from a project.
- [👤 U02 Developer](../../../01-users/personas/u02-developer.md), who removes a global install.

## 🎯 Goal

The scope holds none of the harness's files, and every file the team or the AI tool wrote itself is still there.

## ⚡ Trigger

The person runs `hscaffold uninstall --scope project` or `--scope global`.

## ⏰ Frequency

Rare: when a project leaves the harness, or when a person moves from global to project scope.

## 🛫 Preconditions

- The manifest of the scope exists.
- The scope is given: the command never guesses which one to remove.

## 🛬 Postconditions

- **Succeeded:** the files of the manifest, the manifest and the empty folders the tool created are gone; the overrides folder is kept unless asked otherwise; every other file is untouched.
- **Failed or declined:** the files already removed are no longer in the manifest, and the rest is untouched.

## 👣 Main flow

1. The person runs `hscaffold uninstall --scope <scope>`.
2. `hscaffold` reads the manifest of the scope.
3. The engine lists the files to remove: each managed file that exists, and the manifest.
4. `hscaffold` shows the list and asks to confirm ([REQ-T09-01](../../../03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md)).
5. The person confirms.
6. The engine removes each file, then the empty folders it created, then the manifest.
7. `hscaffold` prints the number of files removed and the files it kept, and exits with `0`.

## 🛤️ Alternative flows

- **A1: preview only.** With `--dry-run`, the list is printed and nothing is removed.
- **A2, step 3: drifted files.** A managed file edited by hand is listed as edited. It is removed only when the person confirms, after a backup copy is saved (Proposed: `.hscaffold/backups/<timestamp>/`).
- **A3: keep the overrides.** The overrides folder is kept by default, because it holds the team's work; `--purge-overrides` (Proposed) removes it too.
- **A4, step 4: non-interactive.** With `--yes` the list is printed and the removal follows with no question. With no terminal and no `--yes`, the list is printed, nothing is removed and the exit code is `1` (Proposed) ([REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)).
- **A5: run again.** A second `uninstall` finds no manifest and does nothing.

## 🚨 Error flows

- **E1, step 1: no scope given.** The command refuses with the scopes found and exits with `2`.
- **E2, step 2: no manifest in the scope.** The command says nothing is installed there and removes nothing, exit `0` as a repeat, or `2` if the scope was never installed (Proposed).
- **E3, step 6: a file cannot be removed.** It is named and stays in the manifest, and the exit code is `1`.
- **E4, step 6: a listed file is outside the scope's root** (a corrupted manifest). The engine refuses to remove it and stops, so that a bad manifest never deletes outside the harness's folders (Proposed).

## 📏 Business rules

- [📏 BR-F3-01](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)
- [📏 BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)
- [📏 BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
- [📏 BR-F3-06](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md)

## 🗃️ Entities

- [🗃️ E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md), read then deleted.
- [🗃️ E-F3-02](../../../02-functional/f03-harness-lifecycle/data/e-f3-02-override.md), kept.
- [🗃️ E-F3-03](../../../02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md), read.

## 🎛️ Commands and configuration

- `hscaffold uninstall --scope project|global [--dry-run] [--yes] [--purge-overrides]`. `--purge-overrides` is Proposed.
- `harness.yaml` is not changed: the person removes the tool from `ai-tools` when they want it gone for good (Proposed).

## 📁 Files written

- Removed: the managed files of the scope and its manifest.
- Written: only the backup of an edited file, when the person confirms its removal (Proposed).
- Never touched: a file that is not in the manifest, the overrides folder by default, `harness.yaml`, the other scope.

## 🪛 Adapters involved

The AI coding tool adapters give the root of each scope, so the engine checks that every file is inside it.

## 🤖 AI involvement

An agent never runs `uninstall` on its own initiative. When the person asks for it, the confirmation stays the person's ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 🖥️ Terminal screens

None of its own: it uses the list and confirmation prompts of the terminal kit ([REQ-T09-01](../../../03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md)), laid out like the preview of [S-F3-01](../../../02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold uninstall with a scope"] -->|"no scope given"| E1["Error: scopes listed, exit 2"]
    A --> B["Read the manifest of the scope"]
    B -->|"no manifest"| E2["Error or no-op: nothing installed there"]
    B --> C["List the files to remove"]
    C -->|"a path outside the scope root"| E4["Error: refuse and stop"]
    C --> D{"Drifted files?"}
    D -->|"yes"| A2["Mark them, back them up if confirmed"]
    D -->|"no"| F["Show the list"]
    A2 --> F
    F -->|"dry run"| A1["Stop, nothing removed"]
    F --> G{"Confirmed or yes option?"}
    G -->|"no terminal and no yes option"| E5["Error: list printed, nothing removed, exit 1"]
    G -->|"no"| H["Nothing removed, exit 0"]
    G -->|"yes"| I["Remove files, empty folders, then the manifest"]
    I -->|"a file cannot be removed"| E3["Error: file named, kept in the manifest, exit 1"]
    I --> J["Keep the overrides folder"]
    J --> K["Print removed and kept files, exit 0"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Engine
    participant A as AI tool adapter
    P->>H: hscaffold uninstall --scope global
    H->>E: read the manifest of the scope
    E->>A: root of the scope
    A-->>E: root
    E->>E: check every path is inside the root
    E-->>H: files to remove
    H-->>P: list and confirmation
    P->>H: confirm
    H->>E: remove
    E->>E: delete files, empty folders, manifest
    E-->>H: removed and kept
    H-->>P: summary, exit 0
```

## ☑️ Acceptance criteria

1. Given a project install, when `hscaffold uninstall --scope project` is confirmed, then every file of the manifest and the manifest are gone, and every other file is byte for byte unchanged.
2. Given a file in `.claude/` that is not in the manifest, when the uninstall runs, then that file and its folder remain.
3. Given the global scope is removed, when the project is listed, then no file of the project changed, and the other way round.
4. Given the overrides folder, when the uninstall runs without `--purge-overrides`, then it is kept.
5. Given `--dry-run`, when the command runs, then nothing is removed.
6. Given the command ran, when it runs again, then it removes nothing and changes nothing more.
7. Given a manifest that names a path outside the scope root, when the uninstall runs, then that path is not removed and the exit code is not `0`.
8. Given Windows, macOS and Linux, when the command runs, then the same files are removed, and a read-only file is reported if it cannot be removed.

## 🎚️ Non-functional notes

- No network call, no credential.
- The command removes only paths it can prove are inside the scope's root, on every system, with symbolic links not followed outside it (Proposed).
- It never removes a folder that still holds a file the tool did not write.

## 📝 Related use cases

- Before: [UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md), [UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md).
- Instead: [UC-F3-07](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md), to remove only one adapter or module.

## ❓ Open questions

None.

---

⬅️ [UC-F3-05 Diagnose an installation](uc-f3-05-diagnose-an-installation.md) · ⬆️ [Up](README.md) · ➡️ [UC-F3-07 Add or remove a language, an adapter or a module](uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md)
