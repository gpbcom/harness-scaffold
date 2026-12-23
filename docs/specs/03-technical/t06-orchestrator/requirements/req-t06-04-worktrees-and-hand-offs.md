🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-04 Worktrees and hand-offs

# 📌 REQ-T06-04 Worktrees and hand-offs

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The orchestrator must run each worker in its own worktree, beside the main checkout and never in a temporary folder of the system, take its result as an uncommitted patch, integrate the patches in task order, and remove every worktree even after a failure.

## 💭 Why

[BR-F5-04](../../../02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md): the engine alone knows what is integrated, so it alone moves the checkout, and an uncommitted hand-off makes a resume and a rollback simple. SimpleERP learned that leftover worktrees fill a disk and that a temporary folder with a quota breaks runs (TKT-27 there), so the folder is beside the repository.

## ☑️ Acceptance criteria

1. Given a wave of two workers, when it runs on a sample repository, then each works in its own worktree under a folder beside the main checkout (Proposed: `<parent>/.<repository>-hscaffold/`), none in the system's temporary folder.
2. Given a worker ends, when its hand-off is saved, then the patch holds only its changes since its starting tree, in `.git/hscaffold/<ID>/pending/<task>.patch` (Proposed, [E-F5-04](../../../02-functional/f05-tickets/data/e-f5-04-hand-off.md)).
3. Given a patch touches a file the task does not own, when the engine integrates, then it is refused and the task goes back to its owner ([BR-F5-03](../../../02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)).
4. Given the patches of a wave apply, when the engine integrates them, then it applies them in task order and a conflict stops the wave for the integrator, still without a commit.
5. Given an agent runs `git commit`, `merge`, `rebase`, `stash`, `reset` or `push`, when it tries, then the engine refuses it and records the attempt as an event ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
6. Given a run fails or is killed, when it ends or when the next run starts, then no worktree of the run is left, but the last worktree of each task not integrated yet, which is kept and listed ([REQ-T06-11](../../../03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md)), and `git worktree list` shows only the main one, those, and the worktrees of the tickets not merged yet that have their own ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)).
7. Given a repository path with spaces or non-ASCII letters, when a run happens on Windows, macOS and Linux, then worktrees, patches and integration work.

## 📊 Measure

Worktrees left after a run: 0, but the last one of each task not integrated yet ([REQ-T06-11](../../../03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md)). Commits made by an agent: 0. Patches that touch a file outside their task and are accepted: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md).

## 🧪 Tests

On a sample repository: two workers hand off patches that integrate in order, a patch outside its task is refused, a killed run leaves nothing after the next start, a conflict stops at the integrator, on Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T06-03 Fixed commands run by the engine, their exit code deciding](req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-05 Journal and resume](req-t06-05-journal-and-resume.md)
