# 🎫 T1.06: Claude Code adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T1.06](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05) in [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Phase:** [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Sprint:** [S05](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05), no fixed dates (sprints are ordering groups): The adapters, their settings and the lifecycle
- **Epic:** [E1.2 AI coding tool adapters](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#epics): the adapter interface with its two scopes, and the adapters of Claude Code, Codex, Gemini CLI and Cursor

## 🔭 What it delivers

- The adapter for Claude Code in `src/hscaffold/adapters/ai/claude_code/`, with its tests in `tests/adapters/ai/`, implementing the interface of [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) and keeping its templates in its own `templates/` folder, as [📌 REQ-T05-02 Claude Code](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md) states.
- `.claude/` and `CLAUDE.md` at project scope and `~/.claude/` at global scope, each file listed in the manifest of its scope, as [📌 REQ-T05-06 Project and global scopes](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md) and [🗃️ E-F3-03 Installation scope](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md) state.
- What only makes sense in one repository (the rule index, the hooks that call repository scripts, the CI files) never written to the global scope, as [📏 BR-F3-05](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md) states.
- The command line of `claude -p` for a headless run (used by P5), built with the model of the tier, the tools and the output format the request asks for, and a report, not a crash, when `claude` is not on the path, as [📌 REQ-T05-02 Claude Code](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md) (criteria 4 and 5) states.
- Hooks that call `hscaffold hook <name>` (Proposed, [❓ Q10 Hooks on Windows](../../specs/07-questions/q10-hooks-on-windows.md)), as [📌 REQ-T05-02 Claude Code](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md) (criterion 7) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T05-02 Claude Code](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md)
- [📌 REQ-T05-01 One interface for every AI coding tool](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)
- [📌 REQ-T05-06 Project and global scopes](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [📝 UC-F3-03 Install the AI coding tool files at project or global scope](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md)
- [📏 BR-F3-04 A project file wins over the global file of the same name](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)
- [📏 BR-F3-05 What belongs to one repository never goes to the global scope](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
- [🗃️ E-F3-01 Manifest of managed files](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)
- [🗃️ E-F3-03 Installation scope](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)
- [📜 D7 AI coding tools of the first release](../../specs/06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)
- [📜 D24 Project or global scope for the AI coding tool](../../specs/06-decisions/product/d24-project-or-global-scope.md)

## 🏗️ Technical pages it builds on

- [⚙️ T5 AI coding tool adapters](../../specs/03-technical/t05-ai-coding-tool-adapters/README.md): the capability whose Claude Code adapter this ticket builds, under `src/hscaffold/adapters/ai/`.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): the adapter is `adapters/ai/claude-code/` with its own `templates/` folder.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds an adapter of the engine and changes no front end.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure of `docs/specs/05-non-functional/`.

## ☑️ Acceptance criteria

1. **Given** the contract tests that every adapter runs, **when** they run against the Claude Code adapter, **then** every test of the interface passes. ([📌 REQ-T05-02](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md), [📌 REQ-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md))
2. **Given** `claude-code` at project scope, **when** the adapter's files are installed, **then** `CLAUDE.md` and `.claude/` are in the repository and listed in the manifest of the project scope. ([📌 REQ-T05-02](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
3. **Given** `claude-code` at global scope and a temporary home folder, **when** the adapter's files are installed, **then** the agents and skills are under `~/.claude/` of that folder, and the global manifest lists exactly what was written. ([📌 REQ-T05-02](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
4. **Given** a file that only makes sense in one repository (the rule index, the hooks that call repository scripts, the CI files), **when** the global scope is installed, **then** it is never written there. ([📏 BR-F3-05](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
5. **Given** the same agent name at both scopes, **when** the adapter is asked where each file goes, **then** the project one is the one in force. ([📏 BR-F3-04](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
6. **Given** a run request for an agent of the strongest tier with read tools only, **when** the adapter builds the headless command, **then** it is `claude -p` with the model mapped to that tier, the read tools only and the output format the orchestrator reads back, checked against a stand-in executable. ([📌 REQ-T05-02](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md), [🔌 I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md))
7. **Given** the `claude` executable is not on the path, **when** a run is requested, **then** the adapter reports that the tool is missing and names how to install it, and nothing crashes. ([📌 REQ-T05-02](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md), [🔌 I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md))
8. **Given** the hooks of the harness are installed, **when** the hooks settings are read, **then** each hook calls `hscaffold hook <name>` (Proposed). ([📌 REQ-T05-02](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md))
9. **Given** a scope the adapter does not declare, **when** it is asked for, **then** it is refused with a message that names the scope. ([📌 REQ-T05-06](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))

## 🚫 Out of scope

- The adapters of the other tools, see [T1.07](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05) (Codex), [T1.08](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05) (Gemini CLI), [T1.09](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05) (Cursor) and [T1.12](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05) (Antigravity CLI).
- The settings file managed key by key, the permissions criteria of REQ-T05-02 (criterion 6) and the check that the whole `.claude/` folder is accounted for, see [T1.11](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- The commands `upgrade`, `uninstall` and `doctor`, see [T1.10](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- The running of agents through `claude -p`, see [P5](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md); this ticket only builds the command line.
- The content of the rules and hooks, see [P3](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md).
- A run with the real Claude Code that answers a fixed prompt, which REQ-T05-02 keeps out of the default CI (Proposed).

## 🧐 Assumptions

- [❓ Q10](../../specs/07-questions/q10-hooks-on-windows.md) is still open: the `hscaffold hook <name>` form of the hooks is Proposed, and the hooks stay at project scope until the owner decides (BR-F3-05, open questions).
- The adapter's `id` is `claude-code` and its package folder is `claude_code`, from the `ai-tools` value in REQ-T05-02 and the folder name in the roadmap row; Python names keep snake_case, data names are kebab-case (D38).
- The interface names of I-T05-01 are Proposed, so the adapter follows them as written and renames them if the interface ticket T1.05 settles otherwise.
- Criterion 6 of REQ-T05-02 (the permissions file refuses the git writes, the settings managed key by key) is left to T1.11, which the roadmap names for the settings; this ticket writes the files and leaves their key-by-key merge to it.
- The manifest of each scope is written by the managed-files tickets (T1.02); this ticket lists its files so they can be listed there, and writes no manifest format of its own.
