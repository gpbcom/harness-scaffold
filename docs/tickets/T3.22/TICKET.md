# 🎫 T3.22: Finish and refresh rebuild a ticket's commits on `origin/develop`

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.22](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09), no fixed dates (sprints are ordering groups): Rules, enforcement, the specifications folder, packs and the bootstrap harness fixes
- **Epic:** [E3.4 Bootstrap harness V2](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the fixes of the harness that builds this repository (bootstrap harness only, removed after P5)

## 🔭 What it delivers

- `finish` of the bootstrap harness rebuilds a ticket's commits on `origin/develop`, with the ticket's own files only and its generated files regenerated, as [📝 UC-F5-08 Finish a ticket with one commit and its pull request](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md) states in its step 3.
- The refresh of a ticket's branch does the same rebuild, so that a branch that fell behind `origin/develop` ends as one commit on a base that includes what was merged meanwhile.
- A ticket already on `origin/develop` finishes as before, and the existing tests pass as they are ([📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- The code is in `.claude/scripts/bootstrap_harness/tickets/tree/`, with its tests in `tests/harness/ticket_tree/`, as the roadmap row says. It touches no engine code in `src/`.

## 📚 Features, use cases and business rules

- [📝 UC-F5-08 Finish a ticket with one commit and its pull request](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)
- [📏 BR-F5-05 One commit per ticket, with only its own files](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)
- [📜 D34 A bootstrap harness copied from the source project's](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T06-04 Worktrees and hand-offs](../../specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md): the engine integrates the hand-off patches in task order, without a commit of an agent, as the bootstrap harness's `finish` does for the ticket's one commit.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the bootstrap harness's ticket-tree scripts only, and builds no front end.

## 📊 Budgets touched

- The ticket touches no budget of `docs/specs/05-non-functional/`: the roadmap row and the specifications give it none.

## ☑️ Acceptance criteria

1. **Given** a ticket whose branch fell behind `origin/develop`, **when** `finish` runs, **then** the ticket's changes are rebuilt on top of `origin/develop` and made into one commit. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md))
2. **Given** that rebuilt ticket, **when** the commit is made, **then** it holds the ticket's own files only and its generated files are regenerated. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md))
3. **Given** the refresh of a ticket's branch behind `origin/develop`, **when** it runs, **then** it rebuilds the ticket's commits on `origin/develop` the same way. ([📝 UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md))
4. **Given** a ticket already on `origin/develop`, **when** `finish` runs, **then** it finishes as before and the existing tests pass as they are. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [📝 UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md))

## 🚫 Out of scope

- The engine's own finish, see [P5](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).
- The other fixes of the bootstrap harness, see [E3.4](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics).
- Code in `src/`: the ticket changes the bootstrap harness only.

## 🧐 Assumptions

- The roadmap row does not say how a conflict met by the rebuild is handled. UC-F5-08 says the `integrator` agent resolves it before the commit and the checks run again; this ticket keeps that and builds nothing more.
- "Refresh" is read as the refresh of a ticket's branch in the ticket-tree scripts the row names; its exact command is not given in the specifications.
- UC-F5-08 is read for the bootstrap harness only (Python 3.13, Linux, removed after P5, [D34](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)); its engine words (`hscaffold ticket run`) do not apply.
- The pages of UC-F5-08 and BR-F5-05 are still "proposed"; only what the roadmap row repeats is built.
