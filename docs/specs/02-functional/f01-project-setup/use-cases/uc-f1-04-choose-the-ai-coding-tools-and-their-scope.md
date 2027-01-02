🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F1-04 Choose the AI coding tools and their scope

# 📝 UC-F1-04 Choose the AI coding tools and their scope

**Status:** ✅ specified

## 📑 Summary

The team lead chooses the AI coding tools the harness is generated for, and, for each tool that supports both, whether it is installed for the project or globally.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U04](../../../01-users/personas/u04-platform-engineer.md).

## 🎯 Goal

The persona has a list of AI coding tools, each with its scope, so that the right agents, skills, rules and hooks are generated for each.

## ⚡ Trigger

The wizard reaches its AI coding tools step, after [UC-F1-03](../../../02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md).

## ⏰ Frequency

Once per project. The global scope may be chosen again on every new machine.

## 🛫 Preconditions

- The registry holds the AI coding tool adapters: Claude Code, Codex, Gemini CLI, Cursor with Grok Build, Antigravity CLI and OpenCode, and the common layer for any other tool ([D7](../../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md), [D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)).
- Each adapter declares the scopes it supports ([D24](../../../06-decisions/product/d24-project-or-global-scope.md), [REQ-T05-06](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)).

## 🛬 Postconditions

- **Success:** `ai-tools` holds one entry per chosen tool with its scope, for example `claude-code` at `project` and `gemini` at `global`.
- **Failure:** the answer is not kept and the persona stays on the step.

## 👣 Main flow

1. The tool lists the adapters of the registry, Claude Code and Codex first ([D7](../../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)), each with the scopes it supports ([S-F1-02](../../../02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md)).
2. The persona selects one or more tools.
3. For each selected tool that supports both scopes, the tool asks "Install for this project, or for every project of your user?". The default is the project scope.
4. For a global choice, the tool prints the target folder (`~/.claude/`, `~/.gemini/`) and the list of files that always stay in the project: the specifications, the rule index, the hooks that call the project's scripts and the CI ([BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).
5. For each selected tool, the tool prints what that tool lacks of the harness, if anything, and how it is degraded ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
6. The wizard moves to [UC-F1-05](../../../02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md).

## 🛤️ Alternative flows

- **2a. The tool is detected on the machine.** The tool preselects the AI coding tools whose command (`claude`, `codex`, `gemini`, `grok`, `agy`, `opencode`) is found on the path.
- **3a. The tool supports only the project scope.** The question is skipped and the scope is `project`.
- **2b. No tool is selected.** Allowed after a confirmation: only `harness.yaml`, the skeleton and the project-level files are generated.

- **2c. The answer is already in `harness.yaml`.** The requirements interview of [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), which may come before `init`, may have written `ai-tools`, with their scope. The step shows it pre-filled with the mark "from the interview" and, in a terminal, asks only "Keep it? [Y/n]"; with `--config` it is used without a question ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [FL-F11-02](../../../02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md)).

## 🚨 Error flows

- **2. No adapter is registered.** The tool stops and says how to install one.
- **3. The global folder is not writable.** The tool names the folder and offers the project scope instead.
- **4. A global file of the same name exists.** The tool says that the project file wins over the global one ([BR-F3-04](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)) and that the global file is left alone until the generation, where an existing file not in a manifest is never overwritten.
- **Any. Ctrl+C.** Nothing was written, so nothing is undone.

## 📏 Business rules

[BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [BR-F1-02](../../../02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), [BR-F3-04](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md), [BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md).

## 🗃️ Entities

[E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) (`ai-tools`), [E-F3-03](../../../02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md).

## 🎛️ Commands and configuration

- `harness.yaml` key `ai-tools`, a list of `{id, scope}` with `id` in `claude-code`, `codex`, `gemini`, `cursor`, `antigravity`, `opencode`, `agents-md` and `scope` in `project`, `global`.
- The interface [I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).

## 📁 Files written

None at this step. [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md) writes, per tool and scope, its instructions file, agents, skills or commands, hooks, rules and permissions, and one manifest per scope ([REQ-T07-02](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)).

## 🪛 Adapters involved

The AI coding tool adapters: [T05](../../../03-technical/t05-ai-coding-tool-adapters/README.md).

## 🤖 AI involvement

None: the step lists adapters and writes nothing. The agents are generated later and started only by the orchestrator.

## 🖥️ Terminal screens

[S-F1-02](../../../02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md), the AI coding tools step.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["List the adapters with their scopes"] --> B["Preselect tools found on the path"]
    B --> C["Persona selects tools"]
    C --> D{"At least one tool?"}
    D -- "No" --> D1{"Confirm no AI tool?"}
    D1 -- "No" --> C
    D1 -- "Yes" --> Z["Hold empty ai-tools"]
    D -- "Yes" --> E{"More than one scope supported?"}
    E -- "No" --> F["Scope is project"]
    E -- "Yes" --> G["Ask the scope"]
    G --> H{"Global chosen?"}
    H -- "Yes" --> I{"Global folder writable?"}
    I -- "No" --> E1["Name the folder, offer project scope"]
    E1 --> G
    I -- "Yes" --> J["Show what stays in the project"]
    H -- "No" --> F
    J --> K["Show what the tool lacks"]
    F --> K
    K --> L["Hold the answers"]
    Z --> L
    L --> M["Go to UC-F1-05"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Team lead
    participant H as hscaffold
    participant E as Engine
    participant A as AI tool adapters
    H->>E: AI tools step
    E->>A: describe each adapter
    A-->>E: scopes, files, gaps
    E->>E: look for the tool commands on the path
    E-->>H: choices with defaults
    H->>P: S-F1-02
    P-->>H: tools and scopes
    H->>E: validate
    E->>A: check the scope folders
    A-->>E: writable or not
    E-->>H: gaps to show
```

## ☑️ Acceptance criteria

1. Given the four adapters are registered, when the step shows, then Claude Code and Codex come first, each with its supported scopes.
2. Given Claude Code is selected, when the persona answers "global", then `ai-tools` holds `claude-code` with scope `global` and the printed list of project-only files includes the specifications and the CI.
3. Given a tool that supports only the project scope, when it is selected, then no scope question is asked.
4. Given `~/.claude/` is read-only, when the global scope is chosen, then the tool names the folder and offers the project scope.
5. Given `codex` is on the path, when the step shows, then Codex is preselected, and the default can be changed.

## 🎚️ Non-functional notes

- Home folders are resolved per platform (`%USERPROFILE%` on Windows), and paths print with the platform's separator.
- Detection reads the path only and runs no AI tool.

## 📝 Related use cases

Before: [UC-F1-03](../../../02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md). After: [UC-F1-05](../../../02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md). Later: [UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md).

## ❓ Open questions

[Q9](../../../07-questions/q9-cursor-headless-runs.md) (Cursor headless runs, which decides what the Cursor adapter can generate).

---

⬅️ [UC-F1-03 Choose the Git host and the project-management tool](uc-f1-03-choose-the-git-host-and-the-project-management-tool.md) · ⬆️ [Up](README.md) · ➡️ [UC-F1-05 Choose the modules](uc-f1-05-choose-the-modules.md)
