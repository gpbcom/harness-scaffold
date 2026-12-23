🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F9-01 One person per ticket at a time

# 📏 BR-F9-01 One person per ticket at a time

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A ticket has at most one claimant at a time, and only the claimant runs it.

## 💭 Why

Two people on one ticket would build the same plan twice and meet in a merge conflict. SimpleERP has one person and one checkout, so it never needed a claim. With several people on several machines, the claim must be seen by everyone, so it is held on the board item, which every clone reads through the project-management adapter ([D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md), [REQ-T04-07](../../../03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)).

## 🔎 Examples

| Case | Result |
|---|---|
| Ana claims `T6.09`, nobody holds it | The claim is written on the item: assignee `ana` |
| Ben claims `T6.09`, Ana holds it | Refused on the claim conflict screen ([S-F9-02](../../../02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md)), which names Ana |
| Ana claims `T6.09` again | Nothing changes and the command exits zero, as it can run again |
| Ben runs `T6.09`, Ana holds it | The run is refused: only the claimant runs a ticket |
| Ana hands `T6.09` over to Ben | The item names Ben, and Ana no longer runs it ([UC-F9-06](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md)) |
| Ana claims a ticket on a tool with no assignee | A warning says the claim cannot be shared (Proposed) |
| Ana claims a ticket that is Done | Refused: nothing is left to claim |

## 📍 Applies to

- [📝 UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)
- [📝 UC-F9-06](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md)
- [📝 UC-F9-04](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md)
- [🗃️ E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md)
- [🗃️ E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)

## 🚧 Exceptions

A claim left idle is released after a set time ([BR-F9-07](../../../02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md)). A person with the lead role may take a ticket over from a claimant who is away, with `hscaffold ticket claim <ID> --take-over` (Proposed), which records the previous claimant.

## 🎛️ Configurable

No: the rule holds for every project. Only the idle time is a setting ([BR-F9-07](../../../02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md)). A project that works alone (one person in `team.people`) is never asked to claim: the claim is made at the first plan (Proposed).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [BR-F9-02 Only the people named for an approval may give it](br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)
