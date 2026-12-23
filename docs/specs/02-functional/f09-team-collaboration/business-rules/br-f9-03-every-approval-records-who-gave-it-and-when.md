🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F9-03 Every approval records who gave it and when

# 📏 BR-F9-03 Every approval records who gave it and when

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every approval is recorded with the person who gave it and the time, in the ticket's own files, and the record is never rewritten.

## 💭 Why

In a team, "who approved this plan" is a question people ask in a review or after a failure. SimpleERP records the approval as an event in `PROGRESS.md` without an author, since the author is always the one person. Here the author is part of the proof that [BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md) held ([D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md)).

## 🔎 Examples

| Case | Result |
|---|---|
| Ana approves the plan of `T6.09` at 10:42 UTC | `PROGRESS.md` gets the event `plan approved by ana (lead) at 2026-12-03T10:42:00Z` and the approval record is written |
| The person is found by the Git host account of the adapter | The record holds the person's id, and the account used |
| The host is unreachable | The identity falls back to the configured Git user, and the record says `identity: git config` (Proposed) |
| A second approval of the same plan | A second record. The first is kept |
| The plan changes after approval | The approval no longer covers it: the plan's hash differs, so it must be approved again |
| Someone edits a past record by hand | The ticket check reports it, because the record's hash no longer matches (Proposed) |

## 📍 Applies to

- [📝 UC-F9-05](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md)
- [🗃️ E-F9-04](../../../02-functional/f09-team-collaboration/data/e-f9-04-approval.md)
- [🗃️ E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [📝 UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)
- [📝 UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)

## 🚧 Exceptions

None: even the lead's approval is recorded. A tool with no way to find an account (plain Git) records the Git user name and email, and says so.

## 🎛️ Configurable

No. Where the record is kept is set by the ticket folder (`tickets.folder`).

## ❓ Open questions

None.

---

⬅️ [BR-F9-02 Only the people named for an approval may give it](br-f9-02-only-the-people-named-for-an-approval-may-give-it.md) · ⬆️ [Up](README.md) · ➡️ [BR-F9-04 The start rule holds across every person's open tickets](br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md)
