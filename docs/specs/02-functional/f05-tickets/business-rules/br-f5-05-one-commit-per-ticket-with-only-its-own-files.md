🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-05 One commit per ticket, with only its own files

# 📏 BR-F5-05 One commit per ticket, with only its own files

**Status:** ✅ specified

**Built:** ⬜ not yet: `hscaffold ticket track`.

## 🗣️ Statement

A ticket ends in one commit that holds only its own files and its documents, and one pull request. A file outside the ticket's list is never committed.

## 💭 Why

Several tickets share the main checkout, so a broader commit would carry another ticket's half-built work. One commit per ticket is easy to review, to revert and to trace to the roadmap.

## 🔎 Examples

| Case | Result |
|---|---|
| A ticket with 12 files and its folder | One commit of exactly those files |
| Another running ticket's file modified in the checkout | Not committed |
| A push that failed | The commit stays and the next run publishes it, with no second commit |
| A fix of the coordinator to unblock the ticket | Recorded as a file of the ticket first, then committed with it (`hscaffold ticket track <ID> --path <file>`) |

## 📍 Applies to

- [📝 UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)
- [📝 UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)
- [🗃️ E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [🗃️ E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)

## 🚧 Exceptions

A finished ticket whose pull request is still open may get one fix-up commit of its own files on the same pull request, after its checks pass ([UC-F5-13](../use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md)). It is never squashed into the first, and a merged ticket is fixed by a new ticket.

## 🎛️ Configurable

The commit message form and the pull request labels, under `git`. Never the one-commit rule.

## ❓ Open questions

None.

---

⬅️ [BR-F5-04 Workers hand off uncommitted patches from their own worktrees](br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md) · ⬆️ [Up](README.md) · ➡️ [BR-F5-06 A ticket states nothing the specifications and the roadmap do not state](br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)
