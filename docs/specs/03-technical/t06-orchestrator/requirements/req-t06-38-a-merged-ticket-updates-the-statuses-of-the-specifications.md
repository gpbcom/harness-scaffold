🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-38 A merged ticket updates the statuses of the specifications

# 📌 REQ-T06-38 A merged ticket updates the statuses of the specifications

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 🗣️ Statement

The engine must write the statuses of the specifications that a ticket's merge makes true, the ticket's row of the
roadmap, the exit criteria of its phase that the done tickets now prove and the Built column of each capability, in the
ticket's own change, so that they reach the base branch with its merge and never in a commit of their own.

## 💭 Why

The owner's decision of 2027-01-01
([D68](../../../06-decisions/product/d68-every-command-in-the-catalogue-and-specifications-that-follow-the-code.md)):
the statuses were written by hand after the merges, and fell behind. The ticket's change is the one place where they can
be written with no commit of their own and no push to a long-lived branch, and where the person sees them in the code
review ([BR-F5-05](../../../02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md),
[BR-F3-08](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).

## ☑️ Acceptance criteria

1. Given a ticket of the roadmap, when its statuses are written, then (Proposed) its row's Done when cell ends with the note `_(done)_`, in the form of the `_(not met: ...)_` note of the exit criteria.
2. Given an exit criterion `- [ ]` of the ticket's phase, when every requirement, use case and business rule it cites is delivered by done tickets, this one counted, and by no open ticket, then (Proposed) it is ticked `- [x]`. A ticket delivers an item when its Delivers cell cites it.
3. Given an exit criterion that cites no ID, or that carries a person's note, when the statuses are written, then the engine does not tick it and lists it for the person in the verdict; (Proposed) the engine never unticks a criterion.
4. Given a capability, when the statuses are written, then its Built cell reads `✅ built` when every requirement, use case and business rule of the capability is delivered by done tickets, `🟡 partly (<epics>)` naming the epics of the open tickets that deliver the rest, or `⬜ not yet` when none is delivered, in each table of the specifications that holds the Built column.
5. Given the run of a ticket, when its documents are written, then the statuses are written with them, before the person's code review; and when the ticket finishes and its change is rebuilt on the current base branch ([UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md) step 3), they are written again from that base, as the generated files are.
6. Given the statuses, when they are computed, then they are computed from every done ticket each time, so that a status one merge left behind, such as a criterion proved by two tickets merged in either order, is set by the next ticket's run (Proposed), and by the step that ends a phase.
7. Given a pull request closed without its merge, when it closes, then none of its statuses reaches the base branch.
8. Given the statuses, when they are written, then only these three kinds change: never the `Status:` line of a page, which records the owner's confirmation, and never a page outside the specifications folder; the step is a fixed command of the engine, never an agent, and writes nothing twice ([REQ-T01-03](../../t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
9. Given `specs.sync.statuses: false` (Proposed key, default `true`), when a ticket runs, then no status is written, as today.

## 📊 Measure

On the base branch after each merge: roadmap rows, exit criteria and Built cells that differ from what the done tickets
make them, those left to the person apart: 0. Commits made only to write a status: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F4 Specifications](../../../02-functional/f04-specifications/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md)

## 🧪 Tests

A sample roadmap of two phases and its capabilities: a ticket that completes a capability, one that proves the last item
of an exit criterion, two that prove one criterion merged in either order, a criterion with no ID and one with a person's
note, a pull request closed unmerged, and the key off. On Windows, macOS and Linux
([P9](../../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md), ticket T9.78).

## ❓ Open questions

None.

---

⬅️ [REQ-T06-37 A ticket that moves a name rewrites every page that names it](req-t06-37-a-ticket-that-moves-a-name-rewrites-every-page-that-names-it.md) · ⬆️ [Up](README.md)
