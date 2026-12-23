🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-10 Blocking findings reach the owners of their files

# 📌 REQ-T06-10 Blocking findings reach the owners of their files

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The orchestrator must send each blocking finding to the task that owns the files it concerns, through one reading of a plan's `files` globs shared by the gate and the integration, so that no fixer works on a file it does not own and no finding goes to a task whose work has not run.

## 💭 Why

Runs of SimpleERP's harness stopped and lost fix rounds when a blocker named a check and no file, when a fixer was blocked only by its own files, or when two tasks blocked each other ([BR-F5-03](../../../02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [BR-F5-04](../../../02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)). The engine replaces the bootstrap, so it must route a finding as well as the bootstrap now learns to, with one reading of a glob.

## ☑️ Acceptance criteria

1. Given a plan's `files` globs, when the gate and the integration read them, then both use one reading, and a path is owned by the same task in both.
2. Given a blocker that names a check and not a file, when it is routed, then it becomes the plan files its problem names, and each goes to its owner.
3. Given a fixer whose only blockers are files of its own task, when it ends, then it counts as done and not as blocked.
4. Given a fixer, when it starts, then it receives the interfaces of the tasks it fixes, and a check that contradicts one of them is reported by the fixer as blocked, never forced.
5. Given a hand-off that deletes or moves a test written first, when the engine integrates, then it is refused and the task goes back to its owner ([BR-F5-02](../../../02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md)).
6. Given tasks that block each other, when the blockers are routed, then the tasks become one fixer, and the progress report shows them as deadlocked until it ends ([REQ-T06-13](../../../03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md)).
7. Given a blocking file at the repository root, when it is routed, then it reaches its owner like any other file.
8. Given a blocking file whose owner has not run yet, when it is routed, then it is not sent to that owner and is kept for when the owner has run.
9. Given a glob with brace groups, when it is read, then the groups are expanded before the match.
10. Given a blocking path that matches no glob, when it is routed, then it goes to the owner of its closest form, or is kept as an assumption in the journal and in `PROGRESS.md` ([BR-F5-06](../../../02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)), never invented as a fact.
11. Given a plan with no blocking finding, when the ticket runs, then its steps are those of today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Blocking findings sent to a task that does not own the file: 0. Fix rounds lost to a fixer blocked only by its own files: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md).

## 🧪 Tests

A stand-in runner with plans that block on a check, on a root file, on brace groups and on each other, on the three systems ([P5](../../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md), ticket T5.24).

## ❓ Open questions

None.

---

⬅️ [REQ-T06-09 One credit check shared by every session](req-t06-09-one-credit-check-shared-by-every-session.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-11 An agent that ends without its result is retried once](req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md)
