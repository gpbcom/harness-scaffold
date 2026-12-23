# 🎫 T5.24: Fix routing, retries and the verdict file

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.24](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): The whole method, for one ticket and for a group, the flow as data, the specifications from the interview and parity with the bootstrap
- **Epic:** [E5.2 Tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the ticket method on the orchestrator: open, plan, run, check, review, push approval, finish, groups, efficiency, plan questions, the verified assignee, fix routing, progress states, the documents' icons and parity

## 🔭 What it delivers

- A blocking finding that names a check becomes the plan files its problem names, each sent to its owner, with one reading of the `files` globs shared by the gate and the integration, brace groups expanded, and a missing path sent to its closest owner or kept as an assumption, as [REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md) states.
- A fixer blocked only by its own files counts as done, and a fixer receives the interfaces of the tasks it fixes, as the same requirement states.
- An agent that ends without its result is retried once, carrying its earlier work, with the cause named (out of context or the turn limit), and the last worktree of each task not integrated is kept, as [REQ-T06-11](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md) and [REQ-T06-04](../../specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md) state.
- The done check writes its whole verdict in one file, read in pages, and every failure is routed from that file, as [REQ-T06-12](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md) states.
- The code is in `src/hscaffold/engine/orchestrator/fix/`, `src/hscaffold/engine/orchestrator/worktree/`, `src/hscaffold/engine/orchestrator/run/agent/` and `src/hscaffold/module/ticket/verdict/`, with its tests in `tests/engine/orchestrator/fix/`, `tests/engine/orchestrator/worktree/`, `tests/engine/orchestrator/run/agent/` and `tests/module/ticket/verdict/`, as the roadmap row says.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-10 Blocking findings reach the owners of their files](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)
- [📌 REQ-T06-11 An agent that ends without its result is retried once](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md)
- [📌 REQ-T06-12 The done check writes one verdict file](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md)
- [📌 REQ-T06-04 Worktrees and hand-offs](../../specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md)
- [📏 BR-F5-03 A file is owned by one task per wave](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)
- [📏 BR-F5-04 Workers hand off uncommitted patches from their own worktrees](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)
- [📏 BR-F5-02 Tests come first](../../specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md)
- [📝 UC-F5-04 Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F5-05 Verify a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)
- [📝 UC-F5-06 Review a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): the engine is one package, `src/hscaffold/`, and everything about a run is under `run/`.
- [🔌 I-T06-01 Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): the contract that already has one retry for an unreadable answer, and under which a task that ends with no result is `failed`.
- [📌 REQ-T06-03 Fixed commands run by the engine, their exit code deciding](../../specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md): the checks whose verdict is written to the verdict file.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds engine and terminal logic with no front end, and the roadmap row names no screen.

## 📊 Budgets touched

- [🎚️ Platforms](../../specs/05-non-functional/platforms.md#measure): the tests of REQ-T06-10, REQ-T06-11 and REQ-T06-12 run on the three systems, and the CI matrix has 3 systems.

## ☑️ Acceptance criteria

1. **Given** a plan's `files` globs, **when** the gate and the integration read them, **then** both use one reading, a path is owned by the same task in both, and a glob with brace groups has them expanded before the match. ([📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md), [📏 BR-F5-03](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
2. **Given** a stand-in review with a blocking finding that names a check and not a file, **when** it is routed, **then** it becomes the plan files its problem names and each reaches its owner, a file at the repository root included. ([📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md), [📏 BR-F5-03](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md))
3. **Given** a fixer whose only blockers are files of its own task, **when** it ends, **then** it counts as done and not as blocked. ([📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
4. **Given** a blocking file whose owner has not run yet, **when** it is routed, **then** it is kept for when the owner has run, and a blocking path that matches no glob goes to the owner of its closest form or is kept as an assumption, never invented as a fact. ([📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md), [📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
5. **Given** a hand-off that deletes or moves a test written first, **when** the engine integrates, **then** it is refused and the task goes back to its owner. ([📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md), [📏 BR-F5-02](../../specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
6. **Given** a stand-in agent that ends out of turns or out of context, **when** the orchestrator notices, **then** it starts the same task once more with its earlier work in the brief and names the cause, and a retry that also ends with no result closes the task as `failed`, never as a pass. ([📌 REQ-T06-11](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md), [📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
7. **Given** a run that ends, **when** its worktrees are cleaned, **then** the last worktree of each task not integrated is kept and listed. ([📌 REQ-T06-11](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md), [📌 REQ-T06-04](../../specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md), [📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
8. **Given** a done check on a sample run with many failing checks, a skipped one and a timeout, **when** it ends, **then** one verdict file holds each check's name, command, exit code, status and the path of its full output, and the skipped and timed-out checks never appear as passes. ([📌 REQ-T06-12](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))
9. **Given** a long verdict, **when** it is read, **then** it is read in pages and a page never cuts a check in two, every failure is routed from the file, and a test shows each failure of the sample run is routed from it. ([📌 REQ-T06-12](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), [📏 BR-F5-03](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))
10. **Given** a run with no failure and the `default` pack, **when** the tests of T5.07 to T5.09 run, **then** they pass unchanged. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))

## 🚫 Out of scope

- Running and integrating a ticket, see [T5.07](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- The done check from the language packs, see [T5.08](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- The review and its rounds, see [T5.09](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The progress report telling every agent state apart, see [T5.25](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The workflow pack schema and the `default` pack, see [T5.15](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).

## 🧐 Assumptions

- The roadmap row names REQ-T06-10, REQ-T06-11, REQ-T06-12 and REQ-T06-04, and D47 in its "Done when". BR-F5-02, BR-F5-03, BR-F5-04, UC-F5-04, UC-F5-05, UC-F5-06 and I-T06-01 are linked because those requirements cite them.
- REQ-T06-10 to REQ-T06-12 are Proposed, so the ticket keeps their wording, including the verdict file name `verdict.json` in the ticket's run folder and the removal of a kept worktree by the person's prune, which it does not build beyond what the row says.
- The requirements' criteria on tasks that block each other (one fixer, shown as deadlocked) and on the fixer receiving the interfaces of the tasks it fixes are not in the row's "Done when". The progress report's states are T5.25, so the deadlock display is not built here.
- The `default` pack is built by T5.15, so the unchanged-behaviour criterion only requires the tests of T5.07 to T5.09 to pass unchanged.
- The ticket builds engine and terminal logic with no front end, so TKT-21 does not apply.
- The only budget named is the three-system test run of the requirements; the roadmap row gives no other measure.
