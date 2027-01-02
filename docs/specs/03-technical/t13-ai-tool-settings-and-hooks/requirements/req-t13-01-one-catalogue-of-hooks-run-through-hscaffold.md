🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🪝 [T13 AI tool settings and hooks](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T13-01 One catalogue of hooks, run through hscaffold

# 📌 REQ-T13-01 One catalogue of hooks, run through hscaffold

**Status:** ✅ specified

## 🗣️ Statement

The engine must ship one catalogue of hooks, each run as `hscaffold hook <name>` ([Q10](../../../07-questions/q10-hooks-on-windows.md)) and wired by each AI coding tool adapter to that tool's own event, so that the guards, the formatting and the checks are the same whatever the tool. The hook names are:

| Hook | Runs | Does | Module |
|---|---|---|---|
| `guard-git` | Before a shell command | Refuses the Git commands that change a long-lived branch or skip its checks ([BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)), and the Git writes reserved to a person ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)) | Board and release |
| `guard-ownership` | Before a file is written | Refuses a write to a file that another task of the wave owns ([BR-F5-03](../../../02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)) | Tickets |
| `format-edited` | After a file is written | Formats the edited file with its language pack's formatter ([UC-F7-04](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md)) | Rules |
| `check-touched` | When a worker agent stops | Runs the checks of the layers it touched, at most twice, and sends the failures back to it ([UC-F7-04](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md)) | Rules |
| `sync-branches` | When a session starts | Prunes and rebases the local branches in the background, fast-forwards the shared work branch to the development branch when it holds no commit of its own ([BR-F5-16](../../../02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md)), and returns at once ([UC-F6-05](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md)) | Board and release |
| `guard-role` | Before every tool call, in CI only | Refuses a tool or a command outside the agent role's list ([REQ-T13-05](req-t13-05-settings-of-the-agents-in-ci.md)) | Tickets |
| `guard-confirm` | Before a shell command | Refuses an agent's `--yes` on any command of `hscaffold`, so that only the person confirms a write ([REQ-T08-07](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md), [D49](../../../06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)) | Tickets |

## 💭 Why

The source project's harness runs five hooks from Claude Code's settings (`guard_git.py`, `guard_ownership.py`, `format_edited.py`, `check_touched.py`, `session/sync_branches.py`) and a sixth from its CI settings (`guard_role.py`). They hold what an agent's reading cannot: a forbidden push, a write to another task's file, an unformatted file, a failing check handed back. Written once per tool as separate scripts, they would drift apart; one catalogue in the engine keeps one behaviour and one set of tests.

## ☑️ Acceptance criteria

1. Given Claude Code at project scope with every module on, when `hscaffold upgrade` runs, then the project settings hold the six local hooks of the catalogue, each calling `hscaffold hook <name>`, and no hook calls a script copied into the repository.
2. Given the tickets module off, when the harness is installed, then `guard-ownership` and `guard-role` are not installed, and the other hooks are.
3. Given a tool that has no event for a hook, when the harness is installed, then the hook is listed as a lack with what replaces it ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)): the orchestrator runs the same formatting and checks at hand-back.
4. Given `hscaffold hook --list`, when it runs, then it prints each hook with its module and, for each installed tool, the event it is wired to or "not available".
5. Given an unknown hook name, when `hscaffold hook <name>` runs, then it exits 2 and lists the known hooks.

## 📊 Measure

Hooks of the catalogue installed for Claude Code: 7 of 7 (6 in the project settings, 1 in the CI settings). Hook scripts outside the engine: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md).

## 🧪 Tests

For each hook, a recorded event of each tool sent on the standard input and the decision checked. For each adapter, the settings it writes compared with the catalogue: one hook per event, the module switches respected.

## ❓ Open questions

[Q10](../../../07-questions/q10-hooks-on-windows.md): how the hooks run on Windows.

---

⬆️ [Up](README.md) · ➡️ [REQ-T13-02 One hook contract for every AI coding tool](req-t13-02-one-hook-contract-for-every-ai-coding-tool.md)
