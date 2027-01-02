# 🎫 T1.11: Settings of each AI coding tool, managed key by key, and its whole folder accounted for

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T1.11](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05) in [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Phase:** [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Sprint:** [S05](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05), no fixed dates (sprints are ordering groups, [D33](../../specs/06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)): the adapters, their settings and the lifecycle
- **Epic:** [E1.2 AI coding tool adapters](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#epics): the adapter interface with its two scopes, and the adapters of Claude Code, Codex, Gemini CLI and Cursor

## 🔭 What it delivers

- The harness's keys of each tool's settings (hooks, permissions, environment, worktree base, status line) merged key by key with the team's own, so that the team's keys survive every upgrade, as [REQ-T13-03](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md).
- Personal settings never written and ignored by Git, as [REQ-T13-04](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md).
- The CI settings file, as [REQ-T13-05](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md).
- The settings check, as [REQ-T13-07](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md).
- The check that every file of the tool's folder is managed or an exception, as [REQ-T13-08](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md).
- Every surface of each chosen tool configured fully, what a tool lacks kept by Git hooks, the checks at hand-back or CI, as [REQ-T13-09](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md).
- The registration of the Gemini CLI, Cursor and Antigravity CLI adapters under the entry-point group `hscaffold.ai_tools`, in `[project.entry-points."hscaffold.ai_tools"]` of `pyproject.toml` (`gemini`, `cursor` and `antigravity`), with `uv.lock` refreshed, the tests that the registry finds each of them and the naming of the Gemini CLI and Cursor adapters in `src/hscaffold/adapters/ai/README.md`, as [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) states, moved from T1.08, T1.09 and T1.12 by the owner on 2026-12-06 so that they run in parallel.
- The work lives in `src/hscaffold/managed/`, `src/hscaffold/adapters/ai/` and `tests/adapters/ai/`.

## 📚 Features, use cases and business rules

- [📜 D35 AI tool settings and hooks are managed files, specified as T13](../../specs/06-decisions/technical/d35-ai-tool-settings-and-hooks-are-managed-files.md)
- [📌 REQ-T13-03](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md)
- [📌 REQ-T13-04](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md)
- [📌 REQ-T13-05](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)
- [📌 REQ-T13-07](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md)
- [📌 REQ-T13-08](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md)
- [📌 REQ-T13-09](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)
- [📌 REQ-T07-02](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)
- [📌 REQ-T07-03](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)
- [📌 REQ-T07-04](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md)
- [📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📏 BR-F3-03](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)
- [📏 BR-F3-05](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
- [📏 BR-F3-06](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md)
- [📝 UC-F3-04](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md)

## 🏗️ Technical pages it builds on

- [⚙️ T13 AI tool settings and hooks](../../specs/03-technical/t13-ai-tool-settings-and-hooks/README.md): the capability whose requirements REQ-T13-03 to REQ-T13-05 and REQ-T13-07 to REQ-T13-09 this ticket builds.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds engine classes and tests, and no `frontend/` code. The settings check reports through the doctor report that T1.10 builds.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): an upgrade run twice writes nothing the second time and a refusal writes nothing (NFR-REL-01, NFR-REL-07).

## ☑️ Acceptance criteria

1. **Given** a project settings file with a team's own allow entry and a team's own hook, **when** `hscaffold upgrade` runs twice, **then** both stay, the harness's keys are added once, and the second run changes nothing. ([📏 BR-F3-06](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md), [📝 UC-F3-04](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md))
2. **Given** a harness key changed by hand (a deny entry removed), **when** the drift check runs, **then** it fails and names the key. ([📏 BR-F3-03](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md), [📝 UC-F3-04](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md))
3. **Given** `hscaffold upgrade` at project scope, **when** it runs, **then** `settings.local.json` keeps its hash and `.gitignore` lists it. ([📏 BR-F3-05](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md), [📝 UC-F3-04](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md))
4. **Given** a file planted by hand in `.claude/`, **when** the check of the tool's folder runs, **then** it fails and names the file. ([📏 BR-F3-03](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md), [📝 UC-F3-04](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md))
5. **Given** a settings file with the harness's keys and the team's own, **when** `hscaffold uninstall` runs, **then** only the exceptions and the team's keys remain. ([📏 BR-F3-06](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md), [📝 UC-F3-04](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md))
6. **Given** each of the five tools and a sample project, **when** the harness is installed, **then** every surface of the table of REQ-T13-09 that the tool has is written and listed in the manifest, and a forbidden push by that tool's agent is refused. ([📏 BR-F3-03](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md), [📝 UC-F3-04](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md))
7. **Given** `pyproject.toml` registering `gemini`, `cursor` and `antigravity` under `[project.entry-points."hscaffold.ai_tools"]` (the classes `hscaffold.adapters.ai.gemini.gemini_adapter:GeminiAdapter`, `hscaffold.adapters.ai.cursor.cursor_adapter:CursorAdapter` and `hscaffold.adapters.ai.antigravity.antigravity_adapter:AntigravityAdapter`) and `uv.lock` refreshed, **when** the registry lists the AI coding tool adapters of the group `hscaffold.ai_tools` (`Registry().names(RegistryKind.AI_TOOL)`), **then** it finds each of the three and the contract suite of `tests/contracts/ai_adapters/` runs on each class, and `src/hscaffold/adapters/ai/README.md` names the Gemini CLI and Cursor adapters (moved from T1.08, T1.09 and T1.12 by the owner on 2026-12-06). ([🔌 I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md), [🔌 I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md))

## 🚫 Out of scope

- The `upgrade`, `uninstall` and `doctor` commands, see [T1.10](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- The adapter of Antigravity CLI, see [T1.12](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- The hook catalogue and the status line, outside the requirements the roadmap row names, see [T13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/README.md).
- The rules and hooks content, see [P3](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md).
- Proving it on the project the engine was extracted from, see [P10](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#scope).

## 🧐 Assumptions

- The roadmap row lists five tools in its done condition while E1.2 lists four adapters plus T1.12; the adapters of the five tools are taken as available, and a missing one is reported by the plan as a blocker.
- Several requirement pages are still "(Proposed)", and the paths of the REQ-T13-09 table are Proposed; they are followed as written.
- `docs/technical/` holds no design page for this ticket, so only the specification pages of T13 are linked.
- The acceptance criteria are drawn from the roadmap's "Done when" cell and the requirements' own criteria; the use case UC-F3-04 and business rules BR-F3-03, BR-F3-05 and BR-F3-06 are the nearest functional pages, as the roadmap names none for T1.11.
- The roadmap row has no anchor of its own, so the ticket links the sprint anchor `s05`, and the epic links the `epics` anchor.
