🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🔐 [T8 Credentials and safety](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T08-04 Agents never take the actions reserved to a person

# 📌 REQ-T08-04 Agents never take the actions reserved to a person

**Status:** ✅ specified

## 🗣️ Statement

The engine must keep every agent from the actions reserved to a person: committing, merging, rebasing, stashing, resetting and pushing, pushing to a long-lived branch, releasing, and approving a plan, a push or an issue.

## 💭 Why

An agent that can approve its own plan or merge its own work removes the person's gates ([BR-F5-01](../../../02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [BR-F5-07](../../../02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)). A prompt can be ignored, so the engine enforces it, not the prompt: [BR-F5-04](../../../02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md) lets workers hand off uncommitted patches only, and [BR-F6-03](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md) lets a release reach the main branch by itself.

## ☑️ Acceptance criteria

1. Given an agent attempts `git commit`, `merge`, `rebase`, `stash`, `reset` or `push` in a worktree or in the main checkout, when it tries, then the engine refuses it, logs the attempt and records an event.
2. Given an agent attempts to write the plan's approval line, the push approval, or to remove the approval label of an issue, when it tries, then the engine refuses it and the refusal is logged ([UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)).
3. Given an agent attempts a merge, a push to a long-lived branch, a release or the setting of the bypass variable, when it tries, then it is refused, and the variable is not in the agent's environment ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
4. Given the adapters of Git hosts and project-management tools, when their interfaces are read, then the calls only a person makes are marked apart from the ones an agent may make ([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [I-T04-01](../../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)), and the engine refuses a person-only call when the caller is an agent.
5. Given each AI coding tool adapter, when it generates the permissions, then they refuse the forbidden actions where the tool has permissions, and a guard that the adapter installs (`hscaffold hook guard`, Proposed, [Q10](../../../07-questions/q10-hooks-on-windows.md)) refuses the rest. Where the tool has neither, the lack is reported ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
6. Given each agent kind has a role with its own tools (as the source project's role guard), when an agent calls a tool outside its role, then it is refused.
7. Given a person types the same command in their own terminal, when it runs, then it works: only agents are refused.
8. Given a session started by a schedule or a trigger, when it runs a command, then the reserved actions are refused in it as for an agent, and it never counts as the person's confirmation ([REQ-T08-08](req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)).

## 📊 Measure

Reserved actions that an agent completes in the test corpus: 0. Refused attempts that are logged: 100 %.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md), [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md) (its agent only reads).

## 🧪 Tests

A stand-in agent attempts each reserved action through its tool limits, its permissions and its guard, and each is refused and logged; the same action by the person's own terminal passes. A test runs each adapter's generated permissions against the list of `forbidden_actions()` ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)). On Windows, macOS and Linux.

## ❓ Open questions

[Q10](../../../07-questions/q10-hooks-on-windows.md): the language of the guard hook, on Windows too.

---

⬅️ [REQ-T08-03 No credential in a configuration file or a log](req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T08-05 Least-privilege tokens documented per adapter](req-t08-05-least-privilege-tokens-documented-per-adapter.md)
