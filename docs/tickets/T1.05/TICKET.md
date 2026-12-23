# 🎫 T1.05: AI coding tool adapter interface and its two scopes

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T1.05](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04) in [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Phase:** [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Sprint:** [S04](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04), no fixed dates (sprints are ordering groups, D33): Managed files and the adapter interface
- **Epic:** [E1.2 AI coding tool adapters](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#epics): the adapter interface with its two scopes, and the adapters of Claude Code, Codex, Gemini CLI and Cursor

## 🔭 What it delivers

- The adapter interface of I-T05-01 (REQ-T05-01): where each kind of file goes in each scope, how instructions, agents, skills or commands, hooks and permissions are written, and the command line of a headless run, as [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).
- The installation scope of E-F3-03, project and global, declared by each adapter with its root and the kinds that may go there (D24, REQ-T05-06), as [🗃️ E-F3-03 Installation scope](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md).
- What a tool lacks, reported and never dropped silently (REQ-T05-07), as [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).
- A fake adapter and the contract tests in `tests/contracts/` that every real adapter will run, in `src/hscaffold/adapters/ai/`.

## 📚 Features, use cases and business rules

- [📌 REQ-T05-01 One interface for every AI coding tool](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)
- [📌 REQ-T05-06 Project and global scopes](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [🗃️ E-F3-03 Installation scope](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)
- [📏 BR-F3-05 What belongs to one repository never goes to the global scope](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
- [📝 UC-F3-03 Install the AI coding tool files at project or global scope](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md)
- [📜 D24 Project or global scope for the AI coding tool](../../specs/06-decisions/product/d24-project-or-global-scope.md)
- [📜 D7 AI coding tools of the first release](../../specs/06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)

## 🏗️ Technical pages it builds on

- [⚙️ T5 AI coding tool adapters](../../specs/03-technical/t05-ai-coding-tool-adapters/README.md): the capability whose interface, scopes and lacks this ticket builds, under `src/hscaffold/adapters/ai/`.
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): the operations, errors and the contract suite of `tests/contracts/`.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds an interface and its contract tests, with no front end and no screen of its own.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the contract suite runs on Windows, macOS and Linux, and `target_path` uses `/` on every system.

## ☑️ Acceptance criteria

1. **Given** a fake adapter, **when** the contract tests run, **then** it passes every test that each real adapter will run: scopes and kinds declared, `target_path` inside the scope's root, every capability implemented or listed in `lacks()`. ([📌 REQ-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md), [🔌 I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md))
2. **Given** an adapter that does not declare a scope, **when** that scope is asked for, **then** it is refused with a message that names the scope and the supported ones, and nothing is written. ([📌 REQ-T05-06](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md), [🗃️ E-F3-03](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md))
3. **Given** the global scope, **when** an adapter lists its files, **then** no kind marked repository-only is allowed there. ([📏 BR-F3-05](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
4. **Given** an adapter that lacks a capability of the interface, **when** it is asked what it lacks, **then** the lack appears in the report with what replaces it and is never dropped silently. ([📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
5. **Given** an adapter that neither implements a capability nor lists it as lacking, **when** the contract suite runs, **then** it fails and names the adapter and the capability. ([📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
6. **Given** the interface, **when** `headless_command` is built for each tier against a stand-in executable, **then** it returns the argument list, the environment, the working folder and the standard input text, and a missing executable gives `check_available()` false with no crash. ([🔌 I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), [📌 REQ-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md))

## 🚫 Out of scope

- The adapters of Claude Code, Codex, Gemini CLI and Cursor, see [T1.06 to T1.09](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- The Antigravity CLI adapter, see [T1.12](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- The settings of each tool managed key by key, see [T1.11](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- The running of agents, see [P5 Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md): P1 only builds the command line of a headless run.

## 🧐 Assumptions

- The names of the operations, `Lack`, `FileSpec` and `ScopeSpec` are Proposed in I-T05-01; the ticket takes them as written and the plan may rename them.
- The roadmap row has no anchor of its own, so the ticket links the sprint anchor `#s04`.
- The criteria on the registry entry point and the convention tests that search for tool names (REQ-T05-01, criteria 2 to 5) are left to later tickets, since the roadmap's done-when names only the fake adapter, the refused scope and the reported lack.
- The Platforms budget is taken as the one the contract suite must keep, because I-T05-01 says the suite runs on the three systems.
