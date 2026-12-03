🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🗂️ [T4 Project-management adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T04-07 Assignees of the board items

# 📌 REQ-T04-07 Assignees of the board items

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## Statement

The project-management adapters should read and set the assignee of each item, so that a person's claim of a ticket shows on the board and a move never removes it.

## Why

[D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md): several people work on one project, and a ticket is claimed by one person through the board ([F9](../../../02-functional/f09-team-collaboration/README.md), [UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)). The tool already has an assignee on each item, which is the natural place for the claim.

## Acceptance criteria

1. Given an item and a person named in `team.people` (Proposed) with an account on the tool, when the person claims the ticket, then the adapter sets the item's assignee to that account.
2. Given an item, when it is read, then its assignee is returned as the tool's account with the person it matches, or none ([E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)).
3. Given a claimed ticket, when it is moved or closed, then its assignee is left as it is.
4. Given a ticket already claimed by another person, when a second claim is made, then the adapter refuses it and names the claimant ([UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)).
5. Given a ticket handed over, when the claim is released, then the assignee is removed or set to the new person ([UC-F9-06](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md)).
6. Given a tool whose assignee is a different kind of account (a GitHub login, a Jira account ID, a GitLab user), when the adapter sets it, then it finds the account from the handle in `harness.yaml` and reports an account it cannot find.

## Measure

Claims that show on the board: 100 %. Moves that clear an assignee: 0.

## Priority

Should.

## Capabilities served

[F9](../../../02-functional/f09-team-collaboration/README.md), [F6](../../../02-functional/f06-board-gitflow-and-release/README.md), [F5](../../../02-functional/f05-tickets/README.md).

## Tests

`tests/contracts/` calls `assign`, `assignee` and `unassign` on each adapter's recorded API and on the no-tool adapter (a no-op). Run on the three systems ([P6](../../../00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md), ticket T6.09).

## Open questions

None.

---

⬅️ [REQ-T04-06 No tool: the roadmap in files only](req-t04-06-no-tool-the-roadmap-in-files-only.md) · ⬆️ [Up](README.md)
