# 🎫 T3.13: Hook catalogue: Git and ownership guards, session sync, CI role guard and status line

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.13](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.1 Rules and enforcement](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the rule index, pages and enforcement registry, the rules rendered for each tool, the hooks and the byte budget, rules in any language with their proofs, rule packs, the common layer for any AI coding tool

## 🔭 What it delivers

- The hooks of the catalogue beyond the formatting and checks of T3.03, `guard-git`, `guard-ownership`, `sync-branches` and `guard-role`, each run as `hscaffold hook <name>`, in `src/hscaffold/module/rule/hook/guard/` and `src/hscaffold/command/hook.py`, as [REQ-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) lists them.
- Each hook on the contract of I-T13-01: it reads a `HookEvent`, returns a `HookDecision`, exits with the tool's blocking code when it refuses, and its message names the rule broken and the allowed way, as [REQ-T13-02](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md) requires and [I-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md) defines.
- `guard-git`, which refuses the Git commands that change a long-lived branch or skip its checks and the Git writes reserved to a person, as [REQ-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) states.
- `guard-ownership`, which refuses a write to a file another task of the wave owns. It reads the wave plan of P5 and allows, saying so, until that plan exists (Proposed in the roadmap row).
- `sync-branches`, which prunes and rebases the local branches in the background when a session starts and returns at once. It reads the branch verdicts of P6 and allows, saying so, until they exist (Proposed in the roadmap row).
- `guard-role`, which in CI only refuses a tool or a command outside the agent role's list, as [REQ-T13-05](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md) states.
- The status line `hscaffold status-line` (Proposed name), which shows the branch, the tickets running and the board's counts from the local state, never from the network, as [REQ-T13-06](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md) states.
- The wiring of these hooks and of the status line by each adapter of P1, in `src/hscaffold/extension/adapter/ai/claude/`, `codex/`, `gemini/` and `cursor/`, a hook a tool has no event for being reported as a lack.
- The tests in `tests/module/rule/hook/guard/` and `tests/contract/hook/`.

## 📚 Features, use cases and business rules

- [📌 REQ-T13-01 One catalogue of hooks, run through hscaffold](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)
- [📌 REQ-T13-02 One hook contract for every AI coding tool](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md)
- [📌 REQ-T13-05 Settings of the agents in CI](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)
- [📌 REQ-T13-06 The status line](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md)
- [🔌 I-T13-01 Hook contract](../../specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)
- [📏 BR-F6-01 Long-lived branches change only through pull requests](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)
- [📏 BR-F5-03 A file is owned by one task per wave](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)
- [📝 UC-F6-05 Give each branch its verdict and prune](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md)
- [📌 REQ-T08-04 Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): places `command/`, `module/rule/` and the adapters under `extension/adapter/ai/`.
- [⚙️ T13 AI tool settings and hooks](../../specs/03-technical/t13-ai-tool-settings-and-hooks/README.md): the hook catalogue, the contract and the status line.
- [🔌 I-T13-01 Hook contract](../../specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md): one class per hook in `src/hscaffold/module/rule/hook/`, the adapter's `hook_events()`, `read_event` and `write_decision`, and the contract tests in `tests/contract/`.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds hooks that answer by exit code and message, and a status line drawn in the terminal.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md): the contract tests pass on Windows, macOS and Linux through the frozen binary.

## ☑️ Acceptance criteria

1. **Given** a `guard-git` fixture that changes a long-lived branch or skips its checks, **when** the hook runs, **then** it refuses with the blocking code and a message naming the rule and the allowed way, and the safe command is allowed. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md))
2. **Given** a write to a file another task of the wave owns, **when** `guard-ownership` runs, **then** it refuses and names the rule and the allowed way, and a write to a file the task owns is allowed. ([📏 BR-F5-03](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md))
3. **Given** the wave plan of P5 or the branch verdicts of P6 do not exist yet, **when** `guard-ownership` or `sync-branches` runs, **then** it allows and says so. ([📏 BR-F5-03](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md))
4. **Given** a session starts, **when** `sync-branches` runs, **then** it returns at once and prunes and rebases the local branches in the background. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md))
5. **Given** a broken event, **when** each guard receives it, **then** the guard refuses and says so, and the other hooks allow it. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md))
6. **Given** CI mode and an agent role with its list of tools, **when** the agent calls a tool outside the list, **then** `guard-role` refuses and names the role and the tool. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md))
7. **Given** the network is cut, **when** the status line is drawn, **then** it shows the branch, the tickets running and the board's counts from the local state. ([📏 BR-F5-03](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md))
8. **Given** the contract tests of I-T13-01, **when** they run on Windows, macOS and Linux, **then** they pass for every adapter that declares the hooks. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md))

## 🚫 Out of scope

- The formatting and check hooks `format-edited` and `check-touched`, see [T3.03](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The wave plan that `guard-ownership` reads, see [P5](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).
- The branch verdicts that `sync-branches` reads, see [P6](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md).

## 🧐 Assumptions

- Q10 (hooks on Windows) is still open: `hscaffold hook <name>` and the frozen binary are its Proposed answer, taken as written.
- The hook names and `hscaffold status-line` are Proposed in REQ-T13-01 and REQ-T13-06, taken as written.
- The roadmap row lists `guard-git`, `guard-ownership`, `sync-branches`, `guard-role` and the status line; `guard-confirm` of REQ-T13-01 is not named in it and is not built here.
- The acceptance criteria give the business rules and use cases the hooks serve, since the roadmap row names no use case of its own: `guard-git` and `sync-branches` serve BR-F6-01 and UC-F6-05, `guard-ownership` BR-F5-03.
- The failing mode of each guard (refuse on a broken event) and the time limits are Proposed in REQ-T13-02, taken as written.
