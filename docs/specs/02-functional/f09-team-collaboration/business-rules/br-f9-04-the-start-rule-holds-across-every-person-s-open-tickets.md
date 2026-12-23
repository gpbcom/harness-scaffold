🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F9-04 The start rule holds across every person's open tickets

# 📏 BR-F9-04 The start rule holds across every person's open tickets

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The start rule of a ticket reads the open tickets and pull requests of every person, through the adapters, and refuses a ticket whose prerequisites are not done, or whose areas or files overlap another person's open ticket. A mergeable file is no overlap ([D52](../../../06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)).

## 💭 Why

[BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) keeps two tickets of one checkout from changing the same files. With one clone per person, a person's open tickets are invisible to the others unless the rule reads them from the shared places: the board and the Git host. Without this, two people would start on the same folder and meet at merge ([D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md), [BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)).

## 🔎 Examples

| Case | Result |
|---|---|
| Ana has `T6.10` Running on `src/hscaffold/module/ticket/`, Ben starts `T6.11` on the same folder | Refused, and the line names Ana and her ticket |
| Ben starts a ticket on another folder | Allowed |
| Ana's pull request is open and changes `src/hscaffold/extension/adapter/pm/tool.py`, and Ben's plan lists it | Held by the file lock, naming Ana's pull request |
| Ana's pull request is open and changes only `pyproject.toml` among the files of Ben's plan | Allowed: the file is mergeable, and the second to merge keeps the lines of both |
| Ana's ticket is In review on the board | Still counts as open until its pull request is merged |
| The Git host or the board cannot be reached | The start is refused with the reason, never allowed by guess (Proposed) |
| `hscaffold ticket run T6.11 --force` | Starts on the person's word and logs the problems, and names the other person on the item (Proposed) |
| Ben's ticket depends on Ana's, not merged | Waits, as for one person |

## 📍 Applies to

- [📝 UC-F9-04](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md)
- [🔀 FL-F9-01](../../../02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md)
- [📝 UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)
- [🗃️ E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md)

## 🚧 Exceptions

`--force` on the person's decision, never for a ticket that is done. A project with no project-management tool and plain Git reads only the pull requests it can see, and says that other people's local work is invisible to it.

## 🎛️ Configurable

No for the rule. Which adapters answer is the project's `git.host` and `project-management.tool`. The way each person's areas and plan files are published for the others to read is Proposed in [UC-F9-04](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md).

## ❓ Open questions

None.

---

⬅️ [BR-F9-03 Every approval records who gave it and when](br-f9-03-every-approval-records-who-gave-it-and-when.md) · ⬆️ [Up](README.md) · ➡️ [BR-F9-05 The shared configuration changes only through a pull request](br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)
