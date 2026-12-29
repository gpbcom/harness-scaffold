🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-16 A ticket starts only in a checkout that holds its merged prerequisites

# 📏 BR-F5-16 A ticket starts only in a checkout that holds its merged prerequisites

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A ticket starts only in a checkout that holds the work of every prerequisite merged on the development branch: when
the checkout it would start in (the main checkout, or the ticket's own worktree) lacks one, the start rule holds the
ticket and names the prerequisite and the command that brings the checkout up to date.

## 💭 Why

[BR-F5-08](br-f5-08-the-start-rule.md) counts a prerequisite done once it is merged on the development branch, but a
ticket's agents work on the checkout they start in, not on the development branch. In the bootstrap harness, a ticket
started in the main checkout the moment its prerequisite was merged, before the checkout had followed the development
branch, so its agents built on code that lacked what the prerequisite delivered (TKT-16, lesson L-164).
[D63](../../../06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md) carries the rule
into the engine.

## 🔎 Examples

| Case | Result |
|---|---|
| The prerequisite is merged, and the main checkout's work branch already holds its merge | Starts |
| The prerequisite is merged, and the main checkout's work branch is behind the development branch | Held: names the prerequisite and the command that rebases the live branches, `hscaffold board prune --rebase-live` ([UC-F6-05](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md)) |
| The work branch holds no commit of its own and is behind | The sync brings it up to the development branch, then the ticket starts ([REQ-T13-01](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), `sync-branches`) |
| A ticket in its own worktree, made from the development branch after the merge | Starts |
| A prerequisite done because its issue was closed, with nothing merged | Starts: there is no work to hold |
| A prerequisite finished with its pull request still open | Held as [BR-F5-08](br-f5-08-the-start-rule.md) says when the ticket needs its own worktree; otherwise starts on the shared work branch that holds it |
| `--force` | Starts on the person's word, with the missing prerequisite logged in `PROGRESS.md` |

## 📍 Applies to

- [📝 UC-F5-04](../use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F5-09](../use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)
- [📝 UC-F9-04](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md)
- [🗃️ E-F5-01](../data/e-f5-01-ticket.md)
- [📏 BR-F5-08](br-f5-08-the-start-rule.md)

## 🚧 Exceptions

`--force`, on the person's decision, as for the rest of the start rule. A ticket with no prerequisite is never held by
this rule.

## 🎛️ Configurable

No. It only stops agents from building on code that lacks what they are told exists.

## ❓ Open questions

None.

---

⬅️ [BR-F5-15 A blocker claim is proved before a file changes hands](br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md) · ⬆️ [Up](README.md) · ➡️ [BR-F5-17 A group starts the largest set of tickets that can run together](br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md)
