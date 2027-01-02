# 🎫 T9.56: Blocker claims proved before a file changes hands

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.56](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S27](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27), no fixed dates (sprints are ordering groups): One path for one-off agent calls, the HTTP exchange on httpx, the other runnables, the neutral agent pack, the blocker claims, Git calls and hooks, and no model field a dictionary
- **Epic:** [E9.7 The bootstrap harness's improvements in the engine](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the improvements this repository's bootstrap harness made while building the engine, each with its requirement or rule, and the failing rows of the parity checklist

## 🔭 What it delivers

- A blocker claim proved before the claimed file is sent to its owner or given to the worker, as [📏 BR-F5-15](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md) states.
- The routing of a hand-off's other files to their owners, as [📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md) states and [📜 D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md) lists among what is already required.
- The rows of the [🧾 parity checklist](../../technical/parity.md) for these two turned from `failing` to `carried`, as [📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) asks.

## 📚 Features, use cases and business rules

- [📏 BR-F5-15: A blocker claim is proved before a file changes hands](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md): "the check the claim names runs once, on the ticket's tree and then with the blocked task's own change, and a claim that check does not prove goes back to the worker".
- [📌 REQ-T06-10: Blocking findings reach the owners of their files](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md): "The orchestrator must send each blocking finding to the task that owns the files it concerns".
- [📜 D63: The bootstrap harness's improvements become the engine's](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md): "A blocker claim is proved before a file changes hands: its one check is run once, then with the blocked task's change".
- [📝 UC-F5-04: Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md): "The engine sends each file to its owner as a fix, integrates the fix and retries the blocked task once".
- [📝 UC-F5-05: Verify a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md): BR-F5-15 applies to it.
- [📝 UC-F5-06: Review a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): BR-F5-15 applies to it.
- [📏 BR-F5-03: A file is owned by one task per wave](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md): a file stays with one task.
- [🗃️ E-F5-04: Hand-off](../../specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md): `blocked-by` holds "Each file of another task with exactly what to change".

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#tree): `engine/orchestrator/` holds "runs (run/), worktrees and hand-offs (worktree/), limits (limit/)".
- [🏗️ I-T06-01: Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): an `AgentResult` carries `blocked-by`, "each file of another task and what to change".
- [🏗️ Parity checklist](../../technical/parity.md): the row of `TKT-19`, "sending another task's file to its owner from a hand-off", is `failing`.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the engine's orchestrator and ticket run, and changes no front end.

## 📊 Budgets touched

- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure): tests that passed before a V2 ticket and fail after it: 0; every field with a good-value and a bad-value test.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests run on the three systems of the CI matrix (Windows, macOS, Linux).

## ☑️ Acceptance criteria

1. **Given** a claim on a file another task owns, **when** the named check fails on the ticket's tree, **then** the claim is proved, the file goes to its owner as a fix, and the blocked task is retried. ([📏 BR-F5-15](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
2. **Given** a claim whose named check passes on the ticket's tree, **when** it fails with the blocked task's own change applied, **then** the claim is proved and the file goes to its owner. ([📏 BR-F5-15](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
3. **Given** a claim whose named check passes on the ticket's tree and with the blocked task's change, **when** it is judged, **then** it is not proved, no file changes hands and the claim goes back to the worker with the output of the check. ([📏 BR-F5-15](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
4. **Given** a claim that names a whole suite or no check, **when** it is proved, **then** the engine runs once the one test target the claimed file maps to, never the whole suite. ([📏 BR-F5-15](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
5. **Given** a claim already judged in a round, **when** the same claim is made again in that round, **then** the recorded result is used and nothing runs again. ([📏 BR-F5-15](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
6. **Given** a file no task owns and a proved claim on it, **when** the claim is accepted, **then** the file is given to the blocked task and recorded as the ticket's own file. ([📏 BR-F5-15](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
7. **Given** a file no task owns that the development branch has changed since the ticket started, **when** it is claimed, **then** it is not given, and the run stops and asks for the ticket to be rebuilt on the development branch, with no plan change. ([📏 BR-F5-15](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
8. **Given** a source file claimed by a test-writer, **when** the claim is proved, **then** it goes to the coding task of the same fix when there is one, and otherwise it is not given and the run stops for a change of the plan the person approves. ([📏 BR-F5-15](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
9. **Given** a blocking file whose owner ran in the same wave and is not integrated yet, **when** the blocked task is to be retried, **then** it waits until that owner is integrated. ([📏 BR-F5-15](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
10. **Given** a claim on a file of the same task, or one its plan entry already lists, **when** it is read, **then** it needs no proof. ([📏 BR-F5-15](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
11. **Given** a claim made in a verify or a review fix round, **when** the file is to change hands, **then** the claim is proved in the same way first. ([📏 BR-F5-15](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md))
12. **Given** a hand-off that changes its own files and an existing file of another task, **when** the engine integrates it, **then** the change to the other task's file is sent to its owner and the rest is applied, without running the handing task again. ([📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md), [📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))

## 🚫 Out of scope

- A second commit that fixes a finished ticket on its open pull request, see [T9.60](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The hand-back check that sends a worker back only for its own failures, see [T9.62](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- Running a task again only for a material change of an approved task, see [T9.55](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The agent team of the source project's CI and its hand-off script, not carried over, see [📜 D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

## 🧐 Assumptions

- BR-F5-15 is "proposed, waiting for the owner's confirmation of its (Proposed) items": its fallback to the one test target the claimed file maps to (Proposed) is taken as written.
- The specifications do not say how a claimed file maps to a test target, nor how the check a claim names is read from a `blocked-by` entry, which holds a path and a change: the plan takes the narrowest reading and records it.
- BR-F5-03 ("`integrate` refuses it and the task goes back") and E-F5-04 ("A patch that touches a file outside its task is refused at integration") differ from the parity row of `TKT-19`, where the rest of the hand-off is applied and the task is not run again. The ticket follows the parity row that the roadmap row asks to turn `carried`, and never applies the other task's file from the handing task's patch. The reviewer checks it.
- The roadmap row does not name the parity rows. They are taken to be those of `TKT-19` on this subject. `tests/e2e/parity/run/test_fix.py` holds a second expected failure under `TKT-19`, merging fixers blocked by each other's files (REQ-T06-10 criterion 6): the specifications do not say whether it is part of "the routing of a hand-off's other files", so the plan checks what the engine already does before it includes it.
- The row's areas do not hold `docs/technical/parity.md`, `tests/e2e/parity/`, `src/hscaffold/module/ticket/run/wave/`, where a blocked task's files are sent to their owners today, or `src/hscaffold/model/`, which a new model would need: the plan lists the files it needs, within the start rule.
- The ticket graph gives T9.56 no prerequisite. REQ-T06-10 was first built by T5.24: this ticket adds what is missing and keeps what exists.
