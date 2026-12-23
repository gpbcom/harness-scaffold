# 🎫 T5.03: Worktrees and hand-offs

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.03](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S14](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14), no fixed dates (sprints are ordering groups): The engine runs a graph
- **Epic:** [E5.1 Orchestrator](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the engine that runs a task graph in waves through an AI coding tool, in worktrees, with a journal and a report

## 🔭 What it delivers

- A worktree per worker, beside the main checkout and never in a temporary folder of the system, as [REQ-T06-04](../../specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md) states.
- A worker's result as an uncommitted patch, the hand-off, holding only its changes since its starting tree and only its task's files, as [E-F5-04](../../specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md) and [BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md) state.
- The integration by the engine of the patches of a wave in task order, a conflict being reported and stopping the wave, still without a commit, as [REQ-T06-04](../../specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md) states.
- A hand-off that touches a file the task does not own, refused and sent back to its owner, as [BR-F5-03](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md) states.
- The refusal, by the engine and not by a prompt, of an agent's commit, merge, rebase, stash, reset or push, the attempt being recorded as an event, as [REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) states.
- The removal of every worktree, even after a failure.
- The code is in `src/hscaffold/orchestrator/worktrees/` and `src/hscaffold/orchestrator/handoffs/`, with its tests in `tests/orchestrator/worktrees/` and `tests/orchestrator/handoffs/`, as the roadmap row says and the [repository layout](../../specs/03-technical/repository-layout.md) places the orchestrator.

## 📚 Features, use cases and business rules

- [🗃️ E-F5-04 Hand-off](../../specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md)
- [📏 BR-F5-04 Workers hand off uncommitted patches from their own worktrees](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)
- [📏 BR-F5-03 A file is owned by one task per wave](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)
- [📝 UC-F5-04 Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T06-04 Worktrees and hand-offs](../../specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md): a worktree per worker beside the main checkout, the patch as the result, the integration in task order and the removal of every worktree after a failure.
- [📌 REQ-T08-04 Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): the engine refuses `git commit`, `merge`, `rebase`, `stash`, `reset` and `push` by an agent and records the attempt.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/orchestrator/` holds the task graph, agent runs, worktrees, hand-offs, journal and progress.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds the worktrees, the hand-offs and their integration, with no terminal view.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the roadmap row says paths with spaces work on Windows, and REQ-T06-04 asks for worktrees, patches and integration on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** a wave of two workers on a sample repository, **when** it runs, **then** each works in its own worktree under a folder beside the main checkout and none in the system's temporary folder. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
2. **Given** a worker ends, **when** its hand-off is saved, **then** the patch holds only its changes since its starting tree and is an uncommitted patch that `git apply --check` accepts on the main checkout. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
3. **Given** two workers that hand off patches, **when** the engine integrates the wave, **then** the patches are applied in task order and nothing is committed. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
4. **Given** a hand-off that touches a file the task does not own, **when** the engine integrates, **then** it is refused and the task goes back to its owner. ([📏 BR-F5-03](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
5. **Given** patches of a wave that conflict, **when** the engine integrates them, **then** it stops at the first conflict, reports it to the owner of the file, and makes no commit. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
6. **Given** an agent attempts `git commit`, `merge`, `rebase`, `stash`, `reset` or `push`, **when** it tries, **then** the engine refuses it and records the attempt as an event. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
7. **Given** a run that fails or is killed, **when** it ends or the next run starts, **then** no worktree is left and `git worktree list` shows only the main one. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
8. **Given** a repository path with spaces or non-ASCII letters, **when** a run happens on Windows, macOS and Linux, **then** worktrees, patches and integration work. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))

## 🚫 Out of scope

- The graph and its waves, see [T5.01](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14).
- The agent run contract through each AI coding tool, see [T5.02](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14).
- The journal and the resume of a stopped run, see [T5.04](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14).
- Running a ticket end to end through the worktrees, see [T5.07](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- The retry of an agent that ends without its result, which keeps the last worktree of a task not integrated yet, see [T5.24](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The commit of the ticket, see [T5.10](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).

## 🧐 Assumptions

- The roadmap row names REQ-T06-04, E-F5-04, BR-F5-04 and REQ-T08-04 only; BR-F5-03 and UC-F5-04 are linked because the hand-off and the business rule pages cite them.
- The folder of the worktrees (Proposed: `<parent>/.<repository>-hscaffold/`) and the place of the patches (Proposed: `.git/hscaffold/<ID>/pending/<task>.patch`) are Proposed in the specifications; the ticket keeps them as they stand until the owner confirms them.
- A conflict stops the wave and is reported to the owner of the file, as the roadmap row says; running the `integrator` agent that resolves it needs the agent run of T5.02 and is not a criterion here.
- The refusal of the forbidden git actions is built as an engine check on the actions an agent attempts; the permissions and the guard each adapter generates (REQ-T08-04 criteria 5 and 6) are not criteria of this ticket, as the roadmap row names only the engine's refusal.
- The exception of REQ-T06-04 for the last worktree of a task not integrated yet belongs to REQ-T06-11 (T5.24), so this ticket removes every worktree of a failed run.
- The specifications are Proposed, so the ticket keeps their wording as it stands until the owner confirms them.
- The roadmap row names no budget; the platforms page is linked because the row says paths with spaces work on Windows.
