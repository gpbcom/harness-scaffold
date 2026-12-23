🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F3-01 Upgrade the engine and the managed files

# 📝 UC-F3-01 Upgrade the engine and the managed files

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U01 Team lead](../../../01-users/personas/u01-team-lead.md) or a [U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md) upgrades the engine's templates in a project: `hscaffold upgrade` previews every change to the managed files, then rewrites them from the newer templates, merging the overrides and leaving every other file alone.

## 👤 Personas

- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md), who upgrades a team's projects.
- [👤 U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md), who runs it on many projects and in CI.
- [👤 U02 Developer](../../../01-users/personas/u02-developer.md), who runs it in a project after a pull.

## 🎯 Goal

The managed files of the chosen scope match the installed engine's templates, the team's overrides are still in force, and the person has seen every change before it was written.

## ⚡ Trigger

The person runs `hscaffold upgrade` after installing a newer `hscaffold`, or changes `harness.yaml` and wants the files to follow. The same command writes the files for the first time when no manifest exists yet (Proposed: `init` takes over this step in P2).

## ⏰ Frequency

Per project, after each engine release, or after each change to `harness.yaml`: a few times a month. A platform engineer may run it over dozens of projects.

## 🛫 Preconditions

- A valid `harness.yaml` at the project root ([REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
- `hscaffold` is installed. Upgrading `hscaffold` itself is out of scope (T10).
- For a re-run: the manifest of the scope exists, written by an earlier generation.

## 🛬 Postconditions

- **Succeeded:** every managed file of the scope equals its template rendered with `harness.yaml` and the overrides; the manifest lists each file with its new hash; a second `hscaffold upgrade` changes nothing.
- **Failed or refused:** no managed file was written, or only whole files were written and each is listed in the manifest; the manifest never lists a hash the file does not have.

## 👣 Main flow

1. The person runs `hscaffold upgrade`, with `--scope project` or `--scope global` when the scope is not the one of `harness.yaml`.
2. `hscaffold` loads and validates `harness.yaml` and reads the manifest of the scope.
3. The engine asks each configured adapter for its templates and renders them with the configuration ([REQ-T07-01](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)).
4. The engine merges the overrides folder into the render ([UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), [BR-F3-02](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)).
5. The engine compares the render with the files on disk and with the manifest, and builds the list of changes: added, changed, removed and unchanged files.
6. `hscaffold` shows the preview ([S-F3-01](../../../02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)) and writes nothing yet ([BR-F3-07](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md)).
7. The person confirms.
8. The engine writes the added and changed files, removes the files the new templates no longer produce, and rewrites the manifest.
9. `hscaffold` prints what it wrote and exits with `0`.

## 🛤️ Alternative flows

- **A1, from step 1: dry run.** With `--dry-run`, `hscaffold` stops after the preview and exits with `0`, whether or not there is a change.
- **A2, from step 5: nothing to change.** `hscaffold` prints "Already up to date." and exits with `0` ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- **A3, from step 7: the person declines.** Nothing is written and `hscaffold` exits with `0`.
- **A4, from step 1: non-interactive.** With `--yes`, the preview is printed and the writing follows with no question. With no terminal and no `--yes`, the preview is printed, it names `--yes` or the CI way to confirm, nothing is written and the exit code is `1` (Proposed) ([REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)).
- **A5, from step 5: a managed file was edited by hand.** The preview marks it as drifted ([BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)). The upgrade does not overwrite it unless the person confirms that file, and a copy of the edited file is saved first (Proposed: `.hscaffold/backups/<timestamp>/`). In non-interactive mode the drifted file is skipped and the exit code is `1`.
- **A7, from step 1: packs and catalogues.** The workflow packs, agent packs, rule packs and model catalogues update apart from the engine, with their own preview and confirmation, by `hscaffold workflow update` ([UC-F3-08](uc-f3-08-update-the-workflow-packs-and-model-catalogues.md)). A pack from a Git repository is installed by [UC-F3-09](uc-f3-09-install-a-pack-from-a-git-repository.md).
- **A8, from step 5: an overridden file whose template changed.** The preview offers a three-way merge, and the file stays as it is today until the person confirms it ([BR-F3-10](../business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md)).
- **A6, from step 1: both scopes.** `--scope all` (Proposed) runs the flow once for each scope the configuration lists, each with its own preview and manifest.

## 🚨 Error flows

- **E1, step 2: `harness.yaml` is missing or invalid.** `hscaffold` names the field and the expected values, writes nothing and exits with `2` ([REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)).
- **E2, step 3: a template uses a variable the configuration does not hold.** The error names the template and the variable; nothing is written.
- **E3, step 3: a configured adapter does not support the scope.** The upgrade is refused for that adapter with a message that names the scope ([REQ-T05-06](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)); the other adapters are not touched until the person fixes the configuration.
- **E4, step 8: a write fails** (read-only file, no space). Files already written stay listed in the manifest with their real hash, the failing one is named, and the exit code is `1`. Running the command again finishes the work.
- **E5, step 2: the manifest is unreadable.** `hscaffold` refuses to guess which files are managed, names the manifest and suggests `hscaffold doctor`.

## 📏 Business rules

- [📏 BR-F3-01](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)
- [📏 BR-F3-02](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)
- [📏 BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)
- [📏 BR-F3-04](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)
- [📏 BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
- [📏 BR-F3-07](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md)
- [📏 BR-F3-08](../business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [BR-F3-09](../business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md) and [BR-F3-10](../business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md)

## 🗃️ Entities

- [🗃️ E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md), read and rewritten.
- [🗃️ E-F3-02](../../../02-functional/f03-harness-lifecycle/data/e-f3-02-override.md), read and merged, never written.
- [🗃️ E-F3-03](../../../02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md), read to choose the folders.
- [🗃️ E-F3-04](../data/e-f3-04-pack-pin-and-lock.md), read to render the pinned packs.

## 🎛️ Commands and configuration

- `hscaffold upgrade [--scope project|global] [--dry-run] [--yes]`. `--scope`, `--dry-run` and `--yes` follow the words of the phase pages and T9 (Proposed as option names).
- `harness.yaml`: `ai-tools` (each tool with its scope), `languages`, `modules` and `project` decide which templates are rendered ([E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)).
- Exit codes (Proposed): `0` done or nothing to do, `1` a file could not be written or a drifted file was skipped, `2` a configuration or usage error.

## 📁 Files written

- **Project scope:** the managed files of each configured adapter, for example `.claude/` and `CLAUDE.md` for Claude Code, `.gemini/` and `GEMINI.md` for Gemini CLI, and the manifest (Proposed: `.hscaffold/manifest.json`).
- **Global scope:** the managed files in the user's folder, for example `~/.claude/` and `~/.gemini/`, with their own manifest (Proposed: `~/.hscaffold/manifest.json`).
- Never: a file of the overrides folder, or a file that is not in the manifest.

## 🪛 Adapters involved

The AI coding tool adapters of `ai-tools` ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)): each supplies its templates, its target folders per scope and what it lacks. The Git host and project-management adapters supply their templates (for example the pipeline file) when they are configured (P4).

## 🤖 AI involvement

None: the command is deterministic and starts no agent. An agent may run it only when the person has asked for it, and it never answers the confirmation on the person's behalf ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 🖥️ Terminal screens

1. [S-F3-01](../../../02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md) (the upgrade preview).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold upgrade"] --> B["Load harness.yaml and the manifest"]
    B -->|"invalid or missing"| E1["Error: configuration refused, exit 2"]
    B -->|"manifest unreadable"| E5["Error: manifest unreadable, nothing written"]
    B --> C["Render the templates of each adapter"]
    C -->|"unknown variable"| E2["Error: variable named, nothing written"]
    C -->|"scope not supported"| E3["Error: scope refused for the adapter"]
    C --> D["Merge the overrides folder"]
    D --> F["Compare with the files and the manifest"]
    F -->|"no change"| A2["Print Already up to date, exit 0"]
    F --> G["Show the preview, write nothing"]
    G -->|"dry run"| A1["Stop, exit 0"]
    G --> H{"Drifted files?"}
    H -->|"yes"| A5["Mark them, ask per file, save a backup"]
    H -->|"no"| I{"Confirmed or yes option?"}
    A5 --> I
    I -->|"no terminal and no yes option"| E6["Error: preview printed, nothing written, exit 1"]
    I -->|"declined"| A3["Nothing written, exit 0"]
    I -->|"yes"| J["Write files, remove obsolete ones, rewrite the manifest"]
    J -->|"write fails"| E4["Error: file named, manifest keeps real hashes, exit 1"]
    J --> K["Print what was written, exit 0"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Engine
    participant A as AI tool adapter
    P->>H: hscaffold upgrade
    H->>E: load harness.yaml and manifest
    E->>A: templates and target folders for the scope
    A-->>E: templates
    E->>E: render, merge overrides, compare
    E-->>H: list of changes
    H-->>P: preview
    P->>H: confirm
    H->>E: apply
    E->>E: write files, rewrite manifest
    E-->>H: files written
    H-->>P: summary, exit 0
```

## ☑️ Acceptance criteria

1. Given a project with a manifest and a newer template, when `hscaffold upgrade --dry-run` runs, then the preview lists the changed files, no file and no manifest byte changes, and the exit code is `0`, on Windows, macOS and Linux.
2. Given the preview was confirmed, when the upgrade finishes, then each changed file equals its rendered template and the manifest holds its new hash.
3. Given an override for `.claude/agents/planner.md`, when the upgrade runs, then the override is still in force and the override file is byte for byte unchanged.
4. Given nothing changed since the last upgrade, when `hscaffold upgrade` runs again, then it prints "Already up to date." and writes nothing.
5. Given a managed file edited by hand, when the upgrade runs with `--yes`, then that file is neither overwritten nor deleted, the preview names it and the exit code is `1`.
6. Given a template with an unknown variable, when the upgrade runs, then no file is written and the error names the template and the variable.
7. Given no TTY, when `hscaffold upgrade --yes` runs, then it asks no question.
8. Given no TTY and no `--yes`, when `hscaffold upgrade` runs, then it prints the preview naming `--yes`, writes nothing and exits with `1`.
9. Given `--scope global`, when the upgrade runs, then only the global manifest and its files change, and no file of the repository.

## 🎚️ Non-functional notes

- The preview of a project of a few hundred files appears in under a few seconds (Proposed target).
- A file is written whole or not at all: it is written to a temporary name and renamed (Proposed), so an interrupted run never leaves a half-written managed file.
- Line endings and encodings follow [REQ-T07-05](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md), so the same input gives the same hashes on the three systems.
- The command writes no credential and logs none ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 📝 Related use cases

- Before: [UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md) (the first install), [UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md) (customisation).
- Alongside: [UC-F3-04](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md) (drift check), [UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md) (doctor).
- Packs: [UC-F3-08](uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), [UC-F3-09](uc-f3-09-install-a-pack-from-a-git-repository.md).
- Flow: [FL-F3-01](../../../02-functional/f03-harness-lifecycle/flows/fl-f3-01-upgrade-a-project.md).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [UC-F3-02 Customise a managed file through an override](uc-f3-02-customise-a-managed-file-through-an-override.md)
