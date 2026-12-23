🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F3-07 Add or remove a language, an adapter or a module

# 📝 UC-F3-07 Add or remove a language, an adapter or a module

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U01 Team lead](../../../01-users/personas/u01-team-lead.md) changes the harness after setup: adds or removes a language, an AI coding tool adapter or a module, by editing `harness.yaml` or through commands, and `hscaffold upgrade` brings the files into line.

## 👤 Personas

- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md), who grows the project's harness.
- [👤 U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md), who replays the change in CI.

## 🎯 Goal

The installed files match the new choice: files the new language, adapter or module needs are added, and files only it needed are removed, with the overrides and every other file kept.

## ⚡ Trigger

The person runs `hscaffold add <kind> <name>` or `hscaffold remove <kind> <name>` (Proposed), or edits `harness.yaml` and runs `hscaffold upgrade`.

## ⏰ Frequency

Occasional: when a project adds a language, switches AI coding tool or turns a module on.

## 🛫 Preconditions

- The harness is installed (a manifest exists).
- The language pack, adapter or module is known to the registry, third-party ones included ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)). The languages and modules arrive as their phases land (P2 onwards), the adapters in P1.

## 🛬 Postconditions

- **Succeeded:** `harness.yaml` lists the new set, the files are generated or removed, the manifest matches, and `hscaffold doctor` is healthy.
- **Failed:** `harness.yaml` and the files are as before the command.

## 👣 Main flow

1. The person runs `hscaffold add adapter gemini --scope project` (Proposed form) or edits `harness.yaml`.
2. `hscaffold` validates the new configuration ([REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)), and rewrites `harness.yaml` when it ran the command.
3. The engine renders the files of the new set and compares them with the manifest.
4. `hscaffold` shows the preview ([S-F3-01](../../../02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)): files added, and files that only the removed item needed.
5. The person confirms.
6. The engine writes the new files, removes the files of the removed item that are not edited, and rewrites the manifest.
7. `hscaffold` prints the summary.

## 🛤️ Alternative flows

- **A1: removal.** `hscaffold remove language javascript` previews the removal of its files; edited ones are kept and listed.
- **A2: a module's files are shared with another module.** The shared file stays until the last module that needs it is removed.
- **A3: an adapter at the other scope.** `add adapter` accepts `--scope project|global` like `upgrade`.
- **A4: replay.** In CI, the edited `harness.yaml` is applied with `hscaffold upgrade --yes`.

## 🚨 Error flows

- **E1, step 2: the name is unknown.** The error lists the known names and the registry's third-party ones, and changes nothing.
- **E2, step 2: the adapter does not support the scope.** Refused with the scope named ([REQ-T05-06](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)).
- **E3, step 2: removal of the only AI coding tool, or of a language a module needs.** Refused with the reason, or accepted only with `--force` (Proposed).
- **E4, step 6: a file to remove was edited by hand.** It is kept, and listed so the person decides ([BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)).
- **E5, step 6: a write fails.** The files written stay in the manifest, the failure is named, and re-running finishes the work.

## 📏 Business rules

- [📏 BR-F3-01](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)
- [📏 BR-F3-02](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)
- [📏 BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)
- [📏 BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
- [📏 BR-F3-06](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md)
- [📏 BR-F3-07](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md)

## 🗃️ Entities

- [🗃️ E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md), updated.
- [🗃️ E-F3-02](../../../02-functional/f03-harness-lifecycle/data/e-f3-02-override.md), kept.
- [🗃️ E-F3-03](../../../02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md), chosen for an added adapter.

## 🎛️ Commands and configuration

- `hscaffold add language|adapter|module <name>` and `hscaffold remove language|adapter|module <name>` (Proposed).
- `harness.yaml`: `languages`, `ai-tools` and `modules`.

## 📁 Files written

The files of the added item, the removal of those of the removed item, the manifest, and `harness.yaml` when a command changed it.

## 🪛 Adapters involved

The adapter added or removed, and the language packs and modules named by the registry. Each declares the files it generates.

## 🤖 AI involvement

None. An agent may edit `harness.yaml` when asked, and the upgrade previews the result as any other.

## 🖥️ Terminal screens

1. [S-F3-01](../../../02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold add or remove, or edit harness.yaml"] --> B["Validate the new configuration"]
    B -->|"unknown name"| E1["Error: known names listed, nothing changed"]
    B -->|"scope not supported"| E2["Error: scope refused"]
    B -->|"would leave no AI tool or break a module"| E3["Error: refused, or accepted with force"]
    B --> C["Render the files of the new set"]
    C --> D["Compare with the manifest"]
    D --> F["Preview: files added and files removed"]
    F --> G["Confirm"]
    G --> H{"File to remove edited by hand?"}
    H -->|"yes"| E4["Keep it and list it"]
    H -->|"no"| I["Write, remove, rewrite the manifest"]
    E4 --> I
    I -->|"write fails"| E5["Error: file named, re-run finishes"]
    I --> J["Print the summary"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Engine
    participant R as Registry
    participant A as Adapter or pack
    P->>H: hscaffold add adapter gemini
    H->>R: find gemini
    R-->>H: adapter
    H->>E: validate and save harness.yaml
    E->>A: files and targets
    A-->>E: templates
    E-->>H: preview
    H-->>P: preview
    P->>H: confirm
    H->>E: apply
    E-->>H: files and manifest written
    H-->>P: summary
```

## ☑️ Acceptance criteria

1. Given an installed harness for Claude Code, when Gemini CLI is added at project scope and confirmed, then `.gemini/` and `GEMINI.md` are written and listed in the manifest, and no Claude Code file changed.
2. Given an adapter is removed, when the removal is confirmed, then its unedited files are removed and its edited files are kept and listed.
3. Given an unknown name, when `add` runs, then nothing changes and the known names are listed.
4. Given an adapter that lacks a scope, when `add` asks for that scope, then it is refused with the scope named.
5. Given the same `harness.yaml` replayed with `hscaffold upgrade --yes`, when it ends, then the result equals the one made through the commands.
6. Given the command ran twice, when it ends the second time, then nothing changed.

## 🎚️ Non-functional notes

- `harness.yaml` is written back with its comments and key order preserved where the library allows (Proposed).
- The preview is the safeguard: a removal never deletes without it, except with `--yes`. With no terminal and no `--yes`, the preview is printed, nothing is written and the exit code is `1` (Proposed).
- Works on Windows, macOS and Linux with the same result.

## 📝 Related use cases

- Before: [UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md); first setup in [UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md).
- After: [UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md).
- Instead: [UC-F3-06](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md) to remove everything in a scope.

## ❓ Open questions

- [❓ Q7 Several language packs in one project](../../../07-questions/q7-several-language-packs-in-one-project.md): how several languages share files such as the skeleton and CI.

---

⬅️ [UC-F3-06 Uninstall the harness from a scope](uc-f3-06-uninstall-the-harness-from-a-scope.md) · ⬆️ [Up](README.md) · ➡️ [UC-F3-08 Update the workflow packs and model catalogues](uc-f3-08-update-the-workflow-packs-and-model-catalogues.md)
