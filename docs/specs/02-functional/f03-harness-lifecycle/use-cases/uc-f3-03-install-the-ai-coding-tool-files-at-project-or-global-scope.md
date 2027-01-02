🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F3-03 Install the AI coding tool files at project or global scope

# 📝 UC-F3-03 Install the AI coding tool files at project or global scope

**Status:** ✅ specified

## 📑 Summary

A [U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md) or a [U01 Team lead](../../../01-users/personas/u01-team-lead.md) installs the files of an AI coding tool at project scope, in the repository, or at global scope, in the user's own configuration, by choosing the scope in the wizard or in `harness.yaml` ([D24](../../../06-decisions/product/d24-project-or-global-scope.md)).

## 👤 Personas

- [👤 U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md), who sets up developer machines.
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md), who chooses what the team shares.
- [👤 U02 Developer](../../../01-users/personas/u02-developer.md), who installs the harness for themself at global scope.

## 🎯 Goal

The agents, skills and rules of the harness are where the AI coding tool reads them: shared with the team in the repository, or serving every project of one user.

## ⚡ Trigger

The person runs `hscaffold upgrade` (or, from P2, `init`) with an `ai-tools` entry whose scope is `project` or `global`.

## ⏰ Frequency

Once per tool per scope, then again at each upgrade.

## 🛫 Preconditions

- `harness.yaml` lists the AI coding tool ([UC-F1-04](../../../02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md)).
- The tool's adapter declares the scope ([REQ-T05-06](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)): Claude Code and Gemini CLI support both; Codex supports the scopes its configuration supports; Cursor installs rules at project scope (P1 page).
- For global scope: the user's home folder is writable.

## 🛬 Postconditions

- **Succeeded:** each file is under the root of its scope, listed in that scope's manifest; what only makes sense in one repository is in the project, never in the global scope.
- **Failed:** no file is written for the adapter that refused, and the message names the scope.

## 👣 Main flow

1. The person sets `ai-tools[].scope` to `project` or `global` in `harness.yaml`, or answers the wizard ([UC-F1-04](../../../02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md)).
2. The person runs `hscaffold upgrade`.
3. For each tool, the adapter lists every file it generates with its kind (instructions, agent, skill or command, hook, permissions, rule index) and where it goes in the scope.
4. The engine splits the files: kinds that are repository-only go to the project, whatever the scope ([BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).
5. The engine renders and previews the files ([S-F3-01](../../../02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)).
6. After confirmation it writes each file under its root and each scope's manifest.
7. `hscaffold` prints the roots written and the files kept in the project.

## 🛤️ Alternative flows

- **A1: both scopes for one tool.** The tool's entry lists the generic agents and skills at global scope and the repository-only files at project scope. A project file wins over the global one of the same name ([BR-F3-04](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)).
- **A2: a tool lacks a feature.** The adapter reports it, the feature is degraded or left out, and the preview and the doctor report say so ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
- **A3: different tools, different scopes.** Claude Code at global scope and Codex at project scope in one `harness.yaml`.
- **A4: change of scope.** The person moves a tool from `project` to `global`. The next upgrade previews the removal of its generic files from the project manifest and their addition to the global one.

## 🚨 Error flows

- **E1, step 3: the adapter does not support the scope.** The upgrade is refused for that tool with a message that names the scope and the scopes it supports ([REQ-T05-06](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)).
- **E2, step 4: a file that must stay in the project was requested at global scope.** It is written to the project and reported, never to the global folder.
- **E3, step 6: the home folder is not writable.** The file is named, the global manifest is not changed and the exit code is `1`.
- **E4, step 6: a global file of another source has the same name.** The file is not in the global manifest, so it is not managed: the engine does not overwrite it and reports a conflict ([BR-F3-01](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)).

## 📏 Business rules

- [📏 BR-F3-01](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)
- [📏 BR-F3-04](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)
- [📏 BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)

## 🗃️ Entities

- [🗃️ E-F3-03](../../../02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md), chosen and recorded.
- [🗃️ E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md), one manifest per scope.

## 🎛️ Commands and configuration

- `hscaffold upgrade --scope project|global`.
- `harness.yaml`: `ai-tools` as a list whose entries hold `name` and `scope` (`project` or `global`, `project` by default).

## 📁 Files written

| Tool | Project scope | Global scope |
| --- | --- | --- |
| Claude Code | `.claude/`, `CLAUDE.md` | `~/.claude/` |
| Gemini CLI | `.gemini/`, `GEMINI.md` | `~/.gemini/` |
| Codex | its instructions and agent files in the repository | `~/.codex/` |
| Cursor with Grok Build | `AGENTS.md`, `.cursor/`, `.grok/` | not declared in the first release |
| Antigravity CLI | `AGENTS.md`, `.agents/` | `~/.gemini/config` |
| OpenCode | `AGENTS.md`, `.opencode/`, `opencode.json` | `~/.config/opencode` |
| Any other tool (`agents-md`) | `AGENTS.md` | none |

The manifest of each scope sits beside its files (`.hscaffold/manifest.json` and `~/.hscaffold/manifest.json`).

## 🪛 Adapters involved

The adapters of Claude Code, Codex, Gemini CLI, Cursor with Grok Build, Antigravity CLI and OpenCode, and the common layer, through [I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): they declare their scopes, the folder of each kind of file in each scope, and what they lack.

## 🤖 AI involvement

None during the install. Once installed, the agents read the files from either scope as the tool decides; they never move a file between scopes.

## 🖥️ Terminal screens

1. [S-F3-01](../../../02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Set the scope of each AI tool in harness.yaml"] --> B["Run hscaffold upgrade"]
    B --> C["Adapter lists its files with their kind and target per scope"]
    C -->|"scope not declared"| E1["Error: scope refused, scope named"]
    C --> D["Split: repository-only kinds go to the project"]
    D --> F["Preview"]
    F --> G["Confirm"]
    G --> H{"Target folder writable?"}
    H -->|"no"| E3["Error: file named, manifest unchanged, exit 1"]
    H -->|"yes"| I{"File of the same name not in the manifest?"}
    I -->|"yes"| E4["Error: conflict reported, file not overwritten"]
    I -->|"no"| J["Write the files and the manifest of each scope"]
    J --> K["Print the roots and the files kept in the project"]
    C -->|"feature missing"| A2["Alternative: degrade and report"]
    A2 --> D
    D -->|"repository-only file requested globally"| E2["Error: written to the project, reported"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Engine
    participant A as AI tool adapter
    P->>H: hscaffold upgrade
    H->>E: load harness.yaml
    E->>A: files and targets for the scope
    A-->>E: files, kinds, folders, what is lacking
    E->>E: keep repository-only kinds in the project
    E-->>H: preview
    H-->>P: preview
    P->>H: confirm
    H->>E: apply
    E->>E: write files and one manifest per scope
    E-->>H: roots written
    H-->>P: summary
```

## ☑️ Acceptance criteria

1. Given Claude Code at project scope, when `hscaffold upgrade` runs, then `.claude/` and `CLAUDE.md` are in the repository and listed in `.hscaffold/manifest.json`.
2. Given Gemini CLI at global scope and a temporary home folder, when the upgrade runs, then the files are under `~/.gemini/` of that folder, and the repository holds only its repository-only files.
3. Given any tool at global scope, when the upgrade runs, then the rule index, `enforcement.json`, the hooks that call the repository's scripts and the CI files are not written to the global scope.
4. Given an adapter that does not declare `global`, when it is configured with `scope: global`, then the upgrade is refused for it and the message names `global`.
5. Given a file of the same name at both scopes, when the tool reads them, then the project file is the one in force ([BR-F3-04](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)).
6. Given a tool lacks a feature, when the upgrade runs, then the preview and the doctor report name the feature.
7. Given the same `harness.yaml` on Windows, macOS and Linux, when the upgrade runs, then each file lands in the folder of its scope, with `~` resolved to the user's home folder of that system.

## 🎚️ Non-functional notes

- A global install touches only the user's own folder and needs no administrator right.
- A global install on a shared or networked home folder is allowed, and nothing in it names one repository.
- No path is hard-coded: the roots come from the adapters.

## 📝 Related use cases

- Before: [UC-F1-04](../../../02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md) (choose the AI coding tools and their scope), [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md) (generate the harness).
- After: [UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md), [UC-F3-06](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md).
- Flow: [FL-F3-02](../../../02-functional/f03-harness-lifecycle/flows/fl-f3-02-install-the-harness-at-global-scope.md).

## ❓ Open questions

None.

---

⬅️ [UC-F3-02 Customise a managed file through an override](uc-f3-02-customise-a-managed-file-through-an-override.md) · ⬆️ [Up](README.md) · ➡️ [UC-F3-04 Check for hand-edited managed files](uc-f3-04-check-for-hand-edited-managed-files.md)
