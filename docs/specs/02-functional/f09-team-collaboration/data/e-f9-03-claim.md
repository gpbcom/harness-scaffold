🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F9-03 Claim

# 🗃️ E-F9-03 Claim

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A claim is the mark that one person works on one ticket. The engine needs it so that everyone sees who holds a ticket, so that the start rule and the board can name the person, and so that a second person is refused ([BR-F9-01](../../../02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md)).

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `ticket` | `roadmap-id` | yes | A ticket of the roadmap that is not Done | `T6.09` |
| `person` | person `id` | yes | An active person of [E-F9-01](../../../02-functional/f09-team-collaboration/data/e-f9-01-person.md) | `ana` |
| `verified` | `host-credential`, `stated` | yes | How the account was verified: the host's own credential, or a handle the person stated once with `hscaffold whoami --set` (Proposed). Never `git config` ([BR-F5-11](../../../02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)) | `host-credential` |
| `claimed-at` | UTC time | yes | When the claim was written | `2026-12-03T09:15:00Z` |
| `last-activity-at` | UTC time | yes | The last commit, run event or pull request update of the ticket by the person. Read, never written by hand | `2026-12-04T16:02:00Z` |
| `handed-over-from` | person `id` | no | The previous claimant after a hand-over or a take-over | `ben` |
| `release-reason` | `done`, `handed-over`, `idle`, `manual` | no | Written when the claim ends | `idle` |

## 🧬 Relations

- Held by one person ([E-F9-01](../../../02-functional/f09-team-collaboration/data/e-f9-01-person.md)), on one ticket ([E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md)) and its board item ([E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)), whose `assignee` it is.
- Ends by [UC-F9-06](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), by [BR-F9-07](../../../02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md), or when the ticket is Done.

## ♻️ Lifecycle

| State | Meaning | Moved by |
|---|---|---|
| Free | No claim on the item | |
| Claimed | The item names the person | `hscaffold ticket claim <ID>` ([UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)) |
| Handed over | The item names another person | `hscaffold ticket handover` ([UC-F9-06](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md)) |
| Released | Ended by time, by the person or by the ticket becoming Done | [BR-F9-07](../../../02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md), `hscaffold ticket release` |

## 📍 Where it is stored

- **On the tool:** the assignee of the board item, and a comment holding `claimed-at` and the previous claimant, where the tool has comments (Proposed). The tool is the one source everyone reads ([REQ-T04-07](../../../03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)).
- **Untracked, per clone:** a copy in the board cache (`.git/hscaffold/board-items.json`, Proposed path of [E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)), for the plain view.
- A tool with no assignee field, or no tool: the claim is the `**Assignee:** @login` line of `TICKET.md` and of the files-only board ([BR-F5-11](../../../02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).
- **Never** from `git config`: an account that is not verified is asked about once, with `hscaffold whoami --set`.

## 🛂 Format and validation

The assignee is read through the adapter. A claim by a person who is not in `team.people`, or on an item the adapter cannot find, is reported with the ticket and the account, and nothing is written. An assignee the tool shows that matches no person is shown as `unknown (<account>)` and counts as a claim by someone outside the team.

## 🔗 Used by

[UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), [UC-F9-04](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), [UC-F9-06](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), [UC-F9-07](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md), [S-F9-02](../../../02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md).

## ❓ Open questions

None.

---

⬅️ [E-F9-02 Role](e-f9-02-role.md) · ⬆️ [Up](README.md) · ➡️ [E-F9-04 Approval](e-f9-04-approval.md)
