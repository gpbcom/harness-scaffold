# 🎫 T1.09: Cursor adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T1.09](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05) in [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Phase:** [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Sprint:** [S05](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05), no fixed dates (sprints are ordering groups): The adapters, their settings and the lifecycle
- **Epic:** [E1.2 AI coding tool adapters](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#epics): the adapter interface with its two scopes, and the adapters of Claude Code, Codex, Gemini CLI and Cursor

## 🔭 What it delivers

- The adapter for Cursor / Grok Build in `src/hscaffold/adapters/ai/cursor/`, with its tests in `tests/adapters/ai/cursor/`, implementing [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) and keeping its templates in its own `templates/` folder, as [📌 REQ-T05-05 Cursor](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md) states.
- `.cursor/` and `.grok/` configured fully at project scope, with `AGENTS.md`, every surface of the table of [📌 REQ-T13-09 Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) that the tool has.
- The command-line agent used when it is installed, its absence reported and never dropped silently, as [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) states (Proposed, [❓ Q9 Cursor's headless runs](../../specs/07-questions/q9-cursor-headless-runs.md)).
- Not in this ticket: the registration of the adapter under the entry-point group `hscaffold.ai_tools` is delivered by [T1.11](../T1.11/TICKET.md), with those of the other adapters, so that T1.08, T1.09 and T1.12 run in parallel (owner, 2026-12-06).
- The layout of the sibling-folders convention of `AGENT.md`: every file of one entity or operation sits in one parent folder per layer, no two sibling folders share a first word, each file's name starts with its folder's singular name, and the adapter's tests and their helpers sit in its own test folder, `tests/adapters/ai/cursor/`.

## 📚 Features, use cases and business rules

- [📌 REQ-T05-05 Cursor](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md)
- [📌 REQ-T05-01 One interface for every AI coding tool](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)
- [📌 REQ-T05-06 Project and global scopes](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T13-09 Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)
- [📝 UC-F3-03 Install the AI coding tool files at project or global scope](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md)
- [📏 BR-F3-01 A managed file belongs to the tool](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)
- [📏 BR-F3-05 What belongs to one repository never goes to the global scope](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
- [🗃️ E-F3-03 Installation scope](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)
- [📜 D7 AI coding tools of the first release](../../specs/06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)
- [📜 D24 Project or global scope for the AI coding tool](../../specs/06-decisions/product/d24-project-or-global-scope.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md): the entry-point group `hscaffold.ai_tools` under which the adapter registers its class, confirmed by the owner on 2026-12-06.
- [⚙️ T5 AI coding tool adapters](../../specs/03-technical/t05-ai-coding-tool-adapters/README.md): the interface, the contract tests and the rule that an adapter imports the engine's interfaces and never another adapter.
- [⚙️ T13 AI tool settings and hooks](../../specs/03-technical/t13-ai-tool-settings-and-hooks/README.md): every surface of the tool configured, what it lacks kept outside it.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds an adapter in `src/hscaffold/adapters/ai/cursor/` and changes no front end.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure of `docs/specs/05-non-functional/`.

## ☑️ Acceptance criteria

1. **Given** the Cursor adapter, **when** the contract tests that every adapter runs are run, **then** they pass. ([📌 REQ-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
2. **Given** `ai-tools` holds `cursor` at project scope, **when** the adapter lists its files, **then** `AGENTS.md`, `.cursor/` and `.grok/` are in the repository and listed in the project's manifest. ([📏 BR-F3-01](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
3. **Given** no Cursor command-line agent is installed, **when** the report is built, **then** it says agent runs with Cursor are not available, and the rules and every other surface are still written. ([📏 BR-F3-01](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
4. **Given** the command-line agent is installed, **when** a run is requested, **then** the adapter builds its command line (Proposed, Q9 is open). ([📏 BR-F3-01](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
5. **Given** a request for Cursor at global scope, **when** the adapter declares its scopes, **then** it declares none beyond the project and the request is refused with the supported scope named. ([📏 BR-F3-05](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
6. **Given** the sources of `src/hscaffold/adapters/ai/`, **when** the layout test runs, **then** no adapter imports another adapter. ([📏 BR-F3-01](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
7. Moved to [T1.11](../T1.11/TICKET.md) by the owner on 2026-12-06: **Given** the adapter, **when** the registry lists the adapters of the group `hscaffold.ai_tools`, **then** it is T1.11 that checks that the registry finds it.

## 🚫 Out of scope

- The adapters of Claude Code, Codex, Gemini CLI and Antigravity CLI, see [T1.06](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05), [T1.07](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05), [T1.08](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05) and [T1.12](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- The settings merged key by key, the settings check and the check of the whole tool folder, see [T1.11](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- `upgrade`, `uninstall` and `doctor`, see [T1.10](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- The running of agents through Cursor, which the command line only prepares, see [P5](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).

## 🧐 Assumptions

- The owner's decisions of 2026-12-06 are applied: the entry-point group `hscaffold.ai_tools`, now confirmed in I-T05-01 and I-T01-03, and the layout of the sibling-folders convention; the plan is made on the code of `develop` with T1.01 to T1.05 merged.
- Q9 (how agents are started with Cursor) is open, so the use of the command-line agent when installed is Proposed, and the roadmap row's "Proposed" is kept. The ticket writes no argument of Cursor's command line, as REQ-T05-05 criterion 5 requires.
- The adapter is named Cursor as in the roadmap row. Q14 (Cursor, Grok Build, or both) is open, so the adapter writes both `.cursor/` and `.grok/` as the row says, and the file paths of REQ-T13-09 are Proposed, checked again when the ticket starts.
- The adapter builds on the interface, contract tests and scopes of T1.05, and its files are listed through the manifest of T1.02, as the sprint order implies.
- The criteria list `BR-F3-01`, `BR-F3-05` and `UC-F3-03` as the closest business rules and use case, since the roadmap row names none; the requirements carry the precise measures.
- The ticket touches no budget of `docs/specs/05-non-functional/`, since neither the row nor the requirements give it a measure.
