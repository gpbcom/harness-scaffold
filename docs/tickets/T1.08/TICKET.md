# 🎫 T1.08: Gemini CLI adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T1.08](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05) in [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Phase:** [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Sprint:** [S05](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05), no fixed dates (sprints are ordering groups): The adapters, their settings and the lifecycle
- **Epic:** [E1.2 AI coding tool adapters](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#epics): the adapter interface with its two scopes, and the adapters of Claude Code, Codex, Gemini CLI and Cursor

## 🔭 What it delivers

- The adapter for Gemini CLI in `src/hscaffold/adapters/ai/gemini/`, with its tests in `tests/adapters/ai/`, as [REQ-T05-04](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md) states.
- At project scope, `GEMINI.md` and `.gemini/` (agents, skills, commands, settings with hooks and MCP servers), written in the repository and listed in the project's manifest.
- At global scope, the files that may go global under `~/.gemini/`, listed in the global manifest, and no repository-only kind in the home folder.
- The command line of `gemini -p` for a headless run, built for P5 (the run itself is not delivered here).
- The report of what Gemini CLI lacks of the interface, never dropped silently.
- Not in this ticket: the registration of the adapter under the entry-point group `hscaffold.ai_tools` is delivered by [T1.11](../T1.11/TICKET.md), with those of the other adapters, so that T1.08, T1.09 and T1.12 run in parallel (owner, 2026-12-06).

## 📚 Features, use cases and business rules

- [📌 REQ-T05-04 Gemini CLI](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md)
- [📌 REQ-T05-01 One interface for every AI coding tool](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)
- [📌 REQ-T05-06 Project and global scopes](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T13-09 Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)
- [📝 UC-F3-03 Install the AI coding tool files at project or global scope](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md)
- [📏 BR-F3-04 A project file wins over the global file of the same name](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)
- [📏 BR-F3-05 What belongs to one repository never goes to the global scope](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
- [🗃️ E-F3-01 Manifest of managed files](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)
- [🗃️ E-F3-03 Installation scope](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)
- [📜 D7 AI coding tools of the first release](../../specs/06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)
- [📜 D24 Project or global scope for the AI coding tool](../../specs/06-decisions/product/d24-project-or-global-scope.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): the contract tests of this interface are the measure of REQ-T05-04, and the adapter implements it.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): places the adapter at `ai/gemini/` below `src/hscaffold/adapters/`, with its `templates/`.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds an adapter of the engine and changes no front end.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md): a lack of Gemini CLI is named to the person and in the doctor report, and nothing is dropped silently (NFR-REL-07).

## ☑️ Acceptance criteria

1. **Given** `ai-tools` holds `gemini` at project scope, **when** `hscaffold upgrade` runs, **then** `GEMINI.md` and `.gemini/` (agents, skills, commands, settings with hooks and MCP servers) are written in the repository and listed in the project's manifest, with every surface of REQ-T13-09 that Gemini CLI has. ([📌 REQ-T05-04](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md), [📌 REQ-T13-09](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
2. **Given** `gemini` at global scope, **when** `hscaffold upgrade` runs against a temporary home folder, **then** the files that may go global are under `~/.gemini/` and listed in the global manifest, and the repository-only kinds are written nowhere in the home folder. ([📏 BR-F3-05](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
3. **Given** a skill of the same name at both scopes, **when** the adapter is asked where each goes, **then** the project one wins. ([📏 BR-F3-04](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
4. **Given** a run request, **when** the adapter builds the headless command, **then** the command is `gemini -p` with the model mapped to the tier, the tool limits Gemini CLI offers and the output the orchestrator reads back. ([📌 REQ-T05-04](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md))
5. **Given** what Gemini CLI lacks of the interface, **when** the adapter is asked, **then** each lack is listed with the capability, what replaces it and a message. ([📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
6. **Given** the contract tests of the adapter interface, **when** they run against the Gemini CLI adapter, **then** they all pass. ([📌 REQ-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
7. **Given** a scope the adapter does not declare, **when** it is asked for it, **then** it is refused with the scope named. ([📌 REQ-T05-06](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md), [📏 BR-F3-05](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md))

## 🚫 Out of scope

- The headless run itself, which only has its command line built here, see [P5](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).
- The Claude Code, Codex and Cursor adapters, see [T1.06, T1.07 and T1.09](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- The settings merged key by key and the check of the whole tool folder, see [T1.11](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- The Antigravity CLI adapter, see [T1.12](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- `upgrade`, `uninstall` and `doctor`, see [T1.10](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).

## 🧐 Assumptions

- [❓ Q14](../../specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md) is open: Gemini CLI serves only enterprise users and paid API keys since 2026-06-18. The adapter is built as the roadmap and REQ-T05-04 state, and nothing is assumed about who may use it.
- The adapter is built on the interface of T1.05, which the sprint before it delivers; if its method names differ from the contract tests, the contract tests win.
- The "tool limits" and "output" of the `gemini -p` command line are read as the options Gemini CLI offers, as REQ-T05-04 words them; no option names are fixed here.
- The kinds of file that may go to the global scope are those the interface declares; the roadmap gives no list for Gemini CLI.
- REQ-T05-04 and REQ-T05-06 are "proposed": their "(Proposed)" items wait for the owner.
