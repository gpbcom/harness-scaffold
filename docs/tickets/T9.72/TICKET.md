# 🎫 T9.72: The push run reuses the passing verdict of the ticket's own tree

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.72](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S34](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34), no fixed dates: the five speed-ups of D67, each keeping every gate.
- **Epic:** [E9.10 Faster tickets, same gates](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the five speed-ups of D67, each keeping every quality gate.

## 🔭 What it delivers

- After the person's push approval, the done check reuses the last passing verdict while the ticket's own files and the checks' own code are unchanged, even when the base branch moved, as [REQ-T06-32](../../specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md) asks.
- In that push run, the merge onto the base branch, the ticket's documents and the convention checks are still checked, as [REQ-T06-32](../../specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md) asks.
- The whole suite runs when the checks' own code changed or when there is no passing verdict that can be read, and the checks run again when an own file changed or when the project's CI does not run the whole suite on the merge, as [D67](../../specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md) and [REQ-T06-32](../../specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md) say.
- A reused verdict says in the verdict file and in the event of `PROGRESS.md` that it was reused, from which run, and onto which commit of the base branch the merge was checked, as [REQ-T06-32](../../specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md) criterion 9 asks.
- The work is in `src/hscaffold/module/ticket/{done,verdict,finish,push}/`, `src/hscaffold/model/module/ticket/verdict/` and `tests/module/ticket/{done,verdict,finish}/`, as the [roadmap row of S34](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34) says.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-32 The push run reuses the passing verdict of the ticket's own tree](../../specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md): "the done check must reuse the last passing verdict while the ticket's own files and the checks' own code are the ones that passed".
- [📜 D67 Faster tickets with the same gates](../../specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md): "reuses a passing verdict in the push run, with CI on the merge as the net".
- [📝 UC-F5-05 Verify a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md): "In the push run, the passing verdict is reused while the ticket's own files and the checks' own code are unchanged".
- [📝 UC-F5-08 Finish a ticket with one commit and its pull request](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md): "runs the checks again if the ticket's own files or the checks' own code changed since the last pass".
- [📏 BR-F5-07 A person reviews the code before the push](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md): D67 says this human control does not change.
- [📜 D47 v2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project whose pipeline does not run the whole suite on the merge keeps today's push run.

## 🏗️ Technical pages it builds on

- [🏗️ Parity, speed-ups still to build](../../technical/parity.md#speed-ups-still-to-build): "The push run reuses the passing verdict of the ticket's own tree: T9.72", beside `TKT-6` and `TKT-18`.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the engine's done check and push run, and no front end.

## 📊 Budgets touched

- [⏱️ Platforms](../../specs/05-non-functional/platforms.md#measure): the behaviour is tested on Windows, macOS and Linux, the three systems of the CI matrix.

## ☑️ Acceptance criteria

1. **Given** a ticket whose last verdict passed, whose own files and checks' own code are unchanged and whose base branch has moved, **when** the push run checks it, **then** no linter, type check or test of the whole suite runs again, and the checks of criteria 2 to 4 run. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))
2. **Given** that push run, **when** the ticket's changes no longer merge onto the base branch, **then** the check fails on each conflicting file and nothing is committed. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))
3. **Given** that push run, **when** a document of the ticket is wrong, **then** the documents check fails and names it. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md))
4. **Given** that push run, **when** a convention check of a language pack, run on the ticket's changes merged onto the base branch, fails, **then** the run stops with the failure and nothing is committed. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md))
5. **Given** one byte of one of the ticket's own files changed since the passing verdict, **when** the push run checks it, **then** the checks run again as today. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))
6. **Given** the checks' own code changed since the passing verdict (Proposed: the engine's version, the version of each language pack and the commands of its checks, `harness.yaml` with its overrides, and the project's root files that configure a run as the merged tree holds them), **when** the push run checks it, **then** the whole suite runs. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))
7. **Given** no passing verdict, or one that cannot be read, **when** the push run checks it, **then** the whole suite runs. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))
8. **Given** a project whose pipeline does not run the whole suite on the merge before it merges (plain Git, the hosting features off, no generated test job or one removed by an override), **when** the push run checks it, **then** a moved base branch runs the checks again, as today (Proposed: the whole suite is every test of each language pack that the change calls for). ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md))
9. **Given** a reused verdict, **when** it is written, **then** the verdict file and the event of `PROGRESS.md` say that it was reused, from which run, and onto which commit of the base branch the merge was checked. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md))

## 🚫 Out of scope

- Measuring the queues of a run, see [T9.73](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).
- Verifying only what a fix changed between full runs, see [T9.74](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).
- Plans that own every file their tasks need, see [T9.75](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).
- Splitting the test job of the generated pipelines into shards, see [T9.76](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).

## 🧐 Assumptions

- REQ-T06-32 is proposed, waiting for the owner's confirmation of its "(Proposed)" items: the definition of the checks' own code (criterion 6) and of the whole suite (criterion 8) are built as proposed.
- The specifications list the cases where the project's CI does not run the whole suite on the merge, but not how the engine detects them: when it cannot tell, the checks run again as today (D47).
- The roadmap names only paths of `src/hscaffold/` and `tests/` for this ticket, so the bootstrap harness's own push run (`.claude/`) is not changed.
