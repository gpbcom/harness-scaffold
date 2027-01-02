# 🎫 T3.15: The done check's verdict file, and the last worktree of a task kept

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.15](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09), no fixed dates (sprints are ordering groups): Rules, enforcement, the specifications folder, packs and the bootstrap harness fixes
- **Epic:** [E3.4 Bootstrap harness V2](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the fixes of the harness that builds this repository (bootstrap harness only, removed after P5)

## 🔭 What it delivers

- The bootstrap harness only (Python 3.13, Linux): the done check writes its whole verdict in one file, read in pages, and every failure is routed from that file and not from the printed output, as [REQ-T06-12](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md) states (TKT-6).
- The verdict file holds each check's name, command, exit code, status and the path of its full output, and a skipped or timed-out check appears with that status and never as a pass, as [REQ-T06-12](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md) states.
- The cleanup keeps the last worktree of each task that was not integrated, and removes the others (TKT-27), as [REQ-T06-11](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md) states.
- The code is in `.claude/scripts/bootstrap_harness/checks/` and `.claude/scripts/bootstrap_harness/tickets/cleanup/`, with its tests in `tests/harness/checks/` and `tests/harness/tickets/cleanup/`, as the roadmap row says.
- Today's behaviour is unchanged: the existing tests pass as they are, and a passing run writes the same checks as before ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📚 Features, use cases and business rules

- [📌 REQ-T06-12 The done check writes one verdict file](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md)
- [📌 REQ-T06-11 An agent that ends without its result is retried once](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md)
- [📌 REQ-T06-10 Blocking findings reach the owners of their files](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)
- [📜 D34 Bootstrap harness copied from the source project](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T06-12 The done check writes one verdict file](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md): the verdict file, its pages that never cut a check in two, routing from the file and the statuses of skipped and timed-out checks.
- [📌 REQ-T06-11 An agent that ends without its result is retried once](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md): the last worktree of each task not integrated is kept and listed, and removed when the task is integrated or the person prunes it.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the bootstrap harness (`.claude/`) and its tests only, and has no front end.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure of `docs/specs/05-non-functional/`.

## ☑️ Acceptance criteria

1. **Given** a done check that ends, **when** its verdict is written, **then** one verdict file holds each check's name, command, exit code, status and the path of its full output. ([📌 REQ-T06-12](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md))
2. **Given** a verdict of more failures than one page holds, **when** it is read, **then** it is read in pages (an offset and a size), no page cuts a check in two, and every failure reaches its owner. ([📌 REQ-T06-12](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), [📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md))
3. **Given** a verdict file, **when** it is read again, **then** it gives the same routes. ([📌 REQ-T06-12](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md))
4. **Given** a check that is skipped or that times out, **when** the verdict is written, **then** it appears with that status and never as a pass. ([📌 REQ-T06-12](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md))
5. **Given** a cleanup after a killed run, **when** it ends, **then** the last worktree of each task that was not integrated is kept and listed, and the others are removed. ([📌 REQ-T06-11](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md))
6. **Given** a passing done check, **when** it ends, **then** its exit code, its result and the checks it writes are those of today, and the existing tests pass as they are. ([📌 REQ-T06-12](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- The routing of blocking findings and the retry of an unfinished agent, see [T3.14](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The progress report states and turn counts, see [T3.16](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The engine's own version of the verdict file and the retry, see [P5](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md) (T5.24).

## 🧐 Assumptions

- No business rule or use case of the functional capabilities is named by the roadmap row for this ticket: its acceptance criteria verify the technical requirements REQ-T06-12 and REQ-T06-11, whose own acceptance criteria are taken as the source.
- The name `verdict.json` and its place in the ticket's run folder are marked Proposed by REQ-T06-12; the ticket takes them as the most conservative option.
- The page size of a verdict read is not given by the specifications; it is fixed by the plan and recorded there.
- The removal of a kept worktree "when the person prunes it" is marked Proposed by REQ-T06-11; this ticket keeps and lists the worktree and adds no prune command.
- REQ-T06-12 and REQ-T06-11 are Proposed pages waiting for the owner's confirmation.
