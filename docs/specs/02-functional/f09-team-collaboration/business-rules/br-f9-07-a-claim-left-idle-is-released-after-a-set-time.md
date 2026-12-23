🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F9-07 A claim left idle is released after a set time

# 📏 BR-F9-07 A claim left idle is released after a set time

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A claim on a ticket that shows no activity for a set time is released, so that another person can take the ticket.

## 💭 Why

A person falls ill, changes project or forgets a ticket, and the claim holds it for ever, with a start rule that keeps everyone else off its areas. SimpleERP needs no such rule with one person. The default time is an assumption: nobody has set it ([D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md)).

## 🔎 Examples

| Case | Result |
|---|---|
| A claim with no activity for 7 days (Proposed default) | Released at the next board sync, with a line naming the person |
| Activity: a commit on the ticket's branch, a plan or run event, a pull request update | Resets the time |
| `team.claim-idle-days` is 0 | Claims are never released by time (Proposed) |
| A ticket In review with an open pull request | Never released: the review is the activity |
| The released claimant comes back | Claims it again, if nobody took it |

## 📍 Applies to

- [📝 UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)
- [📝 UC-F9-06](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md)
- [📝 UC-F9-07](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md)
- [🗃️ E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md)

## 🚧 Exceptions

A ticket Done is never claimed. Releasing a claim never deletes the claimant's worktree or uncommitted work: they stay on their machine.

## 🎛️ Configurable

Yes, `team.claim-idle-days` in `harness.yaml` (Proposed, default 7, an assumption nobody has confirmed).

## ❓ Open questions

None.

---

⬅️ [BR-F9-06 Each person keeps their own credentials and personal settings](br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md) · ⬆️ [Up](README.md)
