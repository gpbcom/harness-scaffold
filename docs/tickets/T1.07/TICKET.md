# 🎫 T1.07: Codex adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T1.07](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05) in [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Phase:** [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Sprint:** [S05](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05), no fixed dates (sprints are ordering groups): the adapters, their settings and the lifecycle
- **Epic:** [E1.2 AI coding tool adapters](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#epics): the adapter interface with its two scopes, and the adapters of Claude Code, Codex, Gemini CLI and Cursor

## 🔭 What it delivers

- The adapter for Codex, in `src/hscaffold/adapters/ai/codex/` with its tests in `tests/adapters/ai/codex/`, as [📌 REQ-T05-03 Codex](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md).
- At project scope, its instructions (`AGENTS.md`), agents, skills, settings and rules, hooks and MCP servers, every surface of the table that Codex has, as [📌 REQ-T13-09 Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md).
- The scopes it declares, the ones its configuration supports, a scope it does not declare being refused with its name, as [📌 REQ-T05-06 Project and global scopes](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md).
- The command line of `codex exec` for P5 (built here, run in P5), as [📌 REQ-T05-03 Codex](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md).
- What Codex lacks of the interface, reported and never dropped silently, as [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).
- The adapter passes the contract tests of [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).
- The adapter's class registered under the entry-point group `hscaffold.ai_tools`, in `[project.entry-points."hscaffold.ai_tools"]` of `pyproject.toml` with the name `codex` and `uv.lock` refreshed, in one small task of the last wave, with a test that the registry finds `codex`, so that the shared contract suite of `tests/contracts/ai_adapters/` runs on it, as [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) and [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) state (the group confirmed by the owner on 2026-12-06).
- The layout of the sibling-folders convention of `AGENT.md`: every file of one entity or operation sits in one parent folder per layer, no two sibling folders share a first word, each file's name starts with its folder's singular name, and the adapter's tests and their helpers sit in its own test folder, `tests/adapters/ai/codex/`.

## 📚 Features, use cases and business rules

- [📝 UC-F3-03 Install the AI coding tool files at project or global scope](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md)
- [📏 BR-F3-05 What belongs to one repository never goes to the global scope](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
- [🗃️ E-F3-03 Installation scope](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)
- [📌 REQ-T05-03 Codex](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md)
- [📌 REQ-T05-06 Project and global scopes](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T13-09 Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)
- [📜 D7 AI coding tools of the first release](../../specs/06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)
- [📜 D24 Project or global scope for the AI coding tool](../../specs/06-decisions/product/d24-project-or-global-scope.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md): the entry-point group `hscaffold.ai_tools` under which the adapter registers its class, confirmed by the owner on 2026-12-06.
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): the interface the Codex adapter implements and the contract tests it passes.
- [📌 REQ-T05-01 One interface for every AI coding tool](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md): the names of the tools and their command lines appear only under `adapters/ai/` and in tests.

## 🖥️ Screens touched

- ➖ No screen: the adapter writes files and builds a command line, and the screens that show what a tool lacks (the doctor report) belong to T1.10.

## 📊 Budgets touched

- The roadmap row and the specifications give this ticket no measure of `docs/specs/05-non-functional/`.

## ☑️ Acceptance criteria

1. **Given** `ai-tools` holds `codex` at project scope, **when** the adapter installs, **then** `AGENTS.md`, its agents, skills, settings and rules, hooks and MCP servers are written in the repository and listed in the project's manifest. ([📏 BR-F3-05](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
2. **Given** a scope the Codex adapter does not declare, **when** it is asked for, **then** it is refused with the scope and the supported ones named. ([📏 BR-F3-05](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
3. **Given** a run request, **when** the adapter builds the headless command, **then** it is `codex exec` with the model mapped to the requested tier, the tool limits Codex offers and the output the orchestrator reads back. ([📏 BR-F3-05](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
4. **Given** Codex lacks a capability of the interface, **when** the adapter is asked what it lacks, **then** the capability and what replaces it are listed and none is dropped silently. ([📏 BR-F3-05](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md), [📝 UC-F3-05](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md))
5. **Given** the `codex` executable is not on the path, **when** a run is requested, **then** the adapter reports it and nothing crashes. ([📏 BR-F3-05](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md), [📝 UC-F3-05](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md))
6. **Given** the contract tests of the adapter interface, **when** they run against the Codex adapter, **then** they pass and no capability is neither implemented nor listed as lacking. ([📏 BR-F3-05](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
7. **Given** `pyproject.toml`, **when** the registry lists the AI coding tool adapters of the group `hscaffold.ai_tools`, **then** it finds `codex` and the contract suite of `tests/contracts/ai_adapters/` runs on its class. ([🔌 I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md), [🔌 I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md))

## 🚫 Out of scope

- The settings of each tool managed key by key and the check of its whole folder, see [T1.11](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- The other adapters, see [T1.06](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05), [T1.08](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05), [T1.09](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05) and [T1.12](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- `upgrade`, `uninstall` and `doctor`, see [T1.10](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- The headless run itself, which only has its command line built here, see [P5](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#scope).

## 🧐 Assumptions

- The owner's decisions of 2026-12-06 are applied: the entry-point group `hscaffold.ai_tools`, now confirmed in I-T05-01 and I-T01-03, and the layout of the sibling-folders convention; the plan is made on the code of `develop` with T1.01 to T1.05 merged.
- The roadmap row names no screen, budget or design page of `docs/technical/` (it holds only an index): the technical pages are the pages of T5, and the ticket touches no screen or budget.
- [📌 REQ-T05-03](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md) and [E-F3-03](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md) are Proposed: whether Codex declares the global scope `~/.codex/` is open, so only project scope is assumed to be declared, and any other scope is refused with its name.
- The surfaces and paths of [REQ-T13-09](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) are Proposed and checked again against Codex's documentation when this ticket starts.
- The acceptance criteria that name no business rule of their own cite BR-F3-05 and the use case of the lifecycle they verify, as the specifications give the adapter no business rule of its own.
- Sprints have no dates (D33), so none is written.
