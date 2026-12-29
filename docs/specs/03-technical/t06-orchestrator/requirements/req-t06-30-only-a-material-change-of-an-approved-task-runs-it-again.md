🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-30 Only a material change of an approved task runs it again

# 📌 REQ-T06-30 Only a material change of an approved task runs it again

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

When a run starts again on a plan the person approved again, the orchestrator must run again every integrated task
whose material fields changed since its integration, and only those, so that a wording fix of a plan runs no task again
and keeps the push approval, and a task whose definition was never recorded is never taken for integrated.

## 💭 Why

[REQ-T06-05](req-t06-05-journal-and-resume.md) skips the integrated tasks of a run started again, and refuses a run
whose approved plan changed until the person approves it again
([BR-F5-01](../../../02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)).
It does not say what the run does with an integrated task once the change is approved. The bootstrap harness met both
ways of getting it wrong (TKT-11): a task changed since its integration was skipped and its new work never done
(lessons L-166, L-182), and a wording fix of an approved plan ran four integrated tasks again and reset the person's
push approval (L-183). It also once gave a worker the ticket's own approved plan as a file to fix (L-178).
[D63](../../../06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md) carries the rule
into the engine.

## ☑️ Acceptance criteria

1. Given a task when it is integrated, when the journal is written, then it holds the digest of the task's material
   fields: `agent`, `files`, `interface`, `depends-on`, `done-when` and the code its brief quotes
   ([E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), [E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)).
2. Given an approved change that alters the material fields of an integrated task, when the run starts again, then that
   task runs again, from the tree where the other tasks stand; a task that depends on it and did not change is left to
   the done check, which runs on the result (Proposed).
3. Given an approved change that alters only the wording of a task (its title, or the prose of its brief), when the run
   starts again, then no integrated task runs again, and a push approval already given stays.
4. Given an integrated task with no recorded digest (a task re-planned, or integrated by an earlier version of the
   engine), when the run starts again, then it runs again and the journal says why.
5. Given a fixer that adds a new path under its task's own folders, when it is integrated, then the path joins the
   task's `files`, the event is recorded, and the approval stays ([REQ-T06-10](req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)).
6. Given a ticket's own documents (`TICKET.md`, `PLAN.md`, `PROGRESS.md`, `REVIEW.md`, `EXPLAIN.md`,
   `IMPLEMENTATION.md`), when a task's files, a fix or an adoption would give one to a task its plan entry does not
   list, then the run stops, names the file and the problem, and waits for a change the person approves.
7. Given a run started again on an unchanged plan, when it runs, then it skips the integrated tasks as
   [REQ-T06-05](req-t06-05-journal-and-resume.md) says, unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Integrated tasks run again after a wording-only change: 0. Changed tasks skipped on a run started again: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md).

## 🧪 Tests

A sample plan of four tasks run to the end, then changed three ways and approved again: a title reworded, a brief's
prose reworded, a task's `files` and its `done-when` changed; each re-run runs exactly the tasks the criteria name and
keeps or resets the push approval as they say. A journal written with no digest; a fix that names `PLAN.md`. The
parity row of TKT-11 turns `carried`. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T06-29 The watch follows a run until it really ends](req-t06-29-the-watch-follows-a-run-until-it-really-ends.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-31 Heavy checks never wait on themselves and keep their temporary files with their run](req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)
