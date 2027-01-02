# 🎫 T3.14: Fix routing: blocking findings reach their owners, unfinished agents retried

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.14](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09), no fixed dates (sprints are ordering groups): Rules, enforcement, the specifications folder, packs and the bootstrap harness fixes
- **Epic:** [E3.4 Bootstrap harness V2](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the fixes of the harness that builds this repository (bootstrap harness only, removed after P5)

## 🔭 What it delivers

- The bootstrap harness only (Python 3.13, Linux, removed after P5): a blocker that names a check becomes the plan files its problem names, and each goes to its owner (TKT-12, TKT-19), as [REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md) states.
- One reading of the `files` globs, brace groups expanded and `globCovers` included, shared by the gate and the integration, as [REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md) states.
- A fixer blocked only by its own files counts as done, as [REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md) states.
- An agent that ends without its result is retried once with its earlier work, the cause named (out of context or turn limit), as [REQ-T06-11](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md) states.
- The code is in `.claude/workflows/ticket-run.js`, `.claude/scripts/bootstrap_harness/plans/paths/` and `.claude/scripts/bootstrap_harness/team/`, with its tests in `tests/harness/plan_paths/`, `tests/harness/workflows/` and `tests/harness/team_integration/`, as the roadmap row says.
- Today's behaviour is unchanged: the existing tests pass as they are, and a ticket run that met no blocker routes exactly as before ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📚 Features, use cases and business rules

- [📌 REQ-T06-10 Blocking findings reach the owners of their files](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)
- [📌 REQ-T06-11 An agent that ends without its result is retried once](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md)
- [📜 D34 Bootstrap harness copied from the source project](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T06-10 Blocking findings reach the owners of their files](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md): one reading of the globs, routing of a blocker that names a check or a root file, a fixer blocked only by its own files, brace groups.
- [📌 REQ-T06-11 An agent that ends without its result is retried once](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md): the single retry with the earlier work, and the cause named.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the bootstrap harness (`.claude/`) and its tests only, and has no front end.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure of `docs/specs/05-non-functional/`.

## ☑️ Acceptance criteria

1. **Given** a plan's `files` globs, **when** the gate and the integration read them, **then** both use one reading, and a path is owned by the same task in both. ([📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md))
2. **Given** a blocker that names a check and not a file, **when** it is routed, **then** it becomes the plan files its problem names, and each goes to its owner. ([📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md))
3. **Given** a fixer whose only blockers are files of its own task, **when** it ends, **then** it counts as done and not as blocked. ([📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md))
4. **Given** a glob with brace groups, **when** it is read, **then** the groups are expanded before the match. ([📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md))
5. **Given** a blocking file at the repository root, or whose owner has not run yet, **when** it is routed, **then** a root file reaches its owner like any other, and a file whose owner has not run is kept for when the owner has run. ([📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md))
6. **Given** the fixture of 12 routing cases from the owner's request of 2026-12-11, **when** each blocker is routed, **then** it goes to the owner of its file. ([📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md))
7. **Given** an agent that ends with no result, **when** the run notices, **then** the same task starts once more with its earlier work in the brief, and the cause (out of context or turn limit) is named in the report. ([📌 REQ-T06-11](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md))
8. **Given** an agent stopped by its turn limit whose retry also ends with no result, **when** the task is closed, **then** it is `failed` and never read as a pass. ([📌 REQ-T06-11](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md))
9. **Given** a ticket run that met no blocker, and a task whose agent finishes with its result, **when** the run goes on, **then** it routes exactly as before and there is no retry, and the existing tests pass as they are. ([📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md), [📌 REQ-T06-11](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- The done check's verdict file and the last worktree of a task kept, see [T3.15](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The progress report states and turn counts, see [T3.16](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The workflow constants as provider-neutral data, which waits for this ticket, see [T3.20](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The engine's own version of the routing and the retry, see [P5](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md) (T5.24).

## 🧐 Assumptions

- No business rule or use case of the functional capabilities is named by the roadmap row for this ticket: its acceptance criteria verify the technical requirements REQ-T06-10 and REQ-T06-11, whose own acceptance criteria are taken as the source.
- The 12 routing cases come from the owner's request of 2026-12-11, as the roadmap row says; their content is not in the specifications, so the plan fixes them and records them.
- Criteria 4 and 5 of REQ-T06-10 (fixers receiving interfaces, a test written first never deleted) and the deadlock criterion 6 are not named by the roadmap row for this ticket and are left out, as the most conservative option.
- The keeping of the last worktree of an unintegrated task (REQ-T06-11 criterion 4) is T3.15's, not this ticket's.
- REQ-T06-10 and REQ-T06-11 are Proposed pages waiting for the owner's confirmation.
