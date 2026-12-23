🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F9-04 Approval

# 🗃️ E-F9-04 Approval

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

An approval is the record that one person gave one approval, of a plan, of a push or of a release, at one time. The engine needs it to prove that the approval was given by someone named for it ([BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)), and to show the author in the ticket's documents ([BR-F9-03](../../../02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md)).

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `kind` | `plan`, `push` or `release` | yes | One of the three kinds of `team.approvers` | `plan` |
| `subject` | string | yes | The ticket ID, or the release version | `T6.09`, `1.2.0` |
| `person` | person `id` | yes | The person who gave it | `ana` |
| `role` | role `name` | yes | The role that made it valid | `lead` |
| `at` | UTC time | yes | When it was given | `2026-12-03T10:42:00Z` |
| `account` | string | yes | The host account the identity was found by, or `git config` | `ana-martin` |
| `subject-hash` | string | yes | The hash of what was approved: the plan's json block, the tree of the push, the release notes (Proposed) | `sha256:9f2c...` |

## 🧬 Relations

- Given by a person ([E-F9-01](../../../02-functional/f09-team-collaboration/data/e-f9-01-person.md)) holding a role ([E-F9-02](../../../02-functional/f09-team-collaboration/data/e-f9-02-role.md)).
- Belongs to a ticket ([E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md)) or to a release ([E-F6-03](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md)).
- Appears as an event of `PROGRESS.md`.

## ♻️ Lifecycle

Written once, never changed. A later approval is a new record. A plan changed after its approval has a different `subject-hash`, so the earlier record no longer covers it.

## 📍 Where it is stored

Project scope, tracked with the ticket: an event line in `docs/tickets/<ID>/PROGRESS.md` and the record in `docs/tickets/<ID>/approvals.json` (Proposed path). A release's approvals are in the release notes folder (`release.notes-dir`). Nothing is stored in the personal scope.

## 🛂 Format and validation

JSON, an append-only list, validated by a model of the engine when read. A record with an unknown `kind`, a `person` not in the team, or a `role` that the person did not hold at the time is reported with the file and the line. The line of `PROGRESS.md` is checked against the record.

## 🔗 Used by

[UC-F9-05](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), [UC-F9-07](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md), [UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md), [UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md), [UC-F6-06](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md).

## ❓ Open questions

None.

---

⬅️ [E-F9-03 Claim](e-f9-03-claim.md) · ⬆️ [Up](README.md) · ➡️ [E-F9-05 Personal settings](e-f9-05-personal-settings.md)
