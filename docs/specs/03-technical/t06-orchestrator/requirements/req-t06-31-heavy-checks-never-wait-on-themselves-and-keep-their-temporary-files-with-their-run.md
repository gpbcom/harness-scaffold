🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-31 Heavy checks never wait on themselves and keep their temporary files with their run

# 📌 REQ-T06-31 Heavy checks never wait on themselves and keep their temporary files with their run

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The heavy checks must never wait for a slot their own parent holds, must take the one end-to-end lock only inside a
heavy slot, must let the hand-back check give up its wait and leave the checks to the done check, and must keep every
temporary file of the test tools in a folder of their own run, never in a shared temporary folder nor in a session's
own folder.

## 💭 Why

[REQ-T06-08](req-t06-08-limits-on-agents-cpu-and-memory.md) caps the heavy commands of a repository with shared slots,
and [REQ-T06-04](req-t06-04-worktrees-and-hand-offs.md) keeps worktrees out of the system's temporary folder. The
bootstrap harness learnt what else keeps the machine usable (TKT-27, its note on the load of the checks): a check
started by a check must not wait for its parent's slot; two runs may test at once but only one runs the end-to-end
stack; the hand-back hook of a worker must not outwait the AI tool's own hook timeout; pytest's shared temporary folder
was deleted under a long run (lesson L-158), and the leftovers of the checks filled the per-user quota of `/tmp`, a
memory file system (L-47); and workers once wrote into the coordinator's own scratch folder (L-192).
[D63](../../../06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md) carries these
into the engine.

## ☑️ Acceptance criteria

1. Given a process that holds a heavy slot, when it starts an engine command that would take one (a test of the
   checks, in the suite it runs), then that command takes no slot and never waits for its parent.
2. Given a done check with an end-to-end step, when it runs, then it takes the one end-to-end lock of the repository
   only while it holds a heavy slot, always after it, so that two checks may test at once, only one runs the end-to-end
   stack, and the two locks never wait on each other in a circle.
3. Given a hand-back check ([UC-F7-04](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md))
   that has waited `orchestrator.hand-back-wait-s` (Proposed, default 1,200, below the hook timeout of the AI tool)
   for a slot, when the time passes, then it runs no command, lets the worker go with a note, and leaves the checks to
   the done check.
4. Given the test tools a check runs, when they write temporary files, then they write them in a folder of the run
   beside its clean tree (for pytest, its base temporary folder), removed with the tree, and never in the system's
   shared temporary folder.
5. Given a worker or a fixer, when it writes a scratch file, then it writes it in its own worktree or the run's folder,
   and never in the folder of the session that started it.
6. Given an agent whose check ran past its time or was killed, when it reports, then it never starts the check again
   in the background; the done check is the one that runs it again.
7. Given a project whose checks hold no end-to-end step and whose machine has room, when they run, then their steps
   and results are those of today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Checks waiting for their own parent's slot: 0. Files left by a run in the system's temporary folder, after it ends or
is killed: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md).

## 🧪 Tests

A check that runs the engine's own checks as a child; two done checks with an end-to-end step at once; a hand-back
hook held past its wait; a pytest run in a clean tree, killed half-way, then the next run; a worker given a session
folder in its environment. Before and after each, the system's temporary folder is listed. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T06-30 Only a material change of an approved task runs it again](req-t06-30-only-a-material-change-of-an-approved-task-runs-it-again.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-32 The push run reuses the passing verdict of the ticket's own tree](req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md)
