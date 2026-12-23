🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-07 A person reviews the code before the push

# 📏 BR-F5-07 A person reviews the code before the push

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The run that completes a ticket commits and pushes nothing. A person reviews the code and writes `**Push:** 🟢 Approved`, and only the next run commits.

## 💭 Why

The person answers for what reaches the development branch, and a pull request is merged by the host as soon as CI passes, with no other chance to stop it. Seeing the code costs one look at a diff.

## 🔎 Examples

| Case | Result |
|---|---|
| A complete ticket | `**Push:** 🟡 Awaiting code review` and no new commit |
| The line set to Approved, code unchanged | The last passing verdict is reused, then the commit |
| The line set to Approved, one byte changed | Every check runs again |
| An approval before every task is integrated | Does not count |
| An agent writes the approval | Refused |

## 📍 Applies to

- [📝 UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)
- [📝 UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)
- [📝 UC-F5-06](../../../02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- [🗃️ E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)

## 🚧 Exceptions

A project may turn the gate off for its own tickets (Proposed, `tickets.push-approval: false`), recorded in `harness.yaml` and in each `PROGRESS.md`.

## 🎛️ Configurable

Yes, by the `tickets.push-approval` key (Proposed, default `true`). Who may approve is under `team`.

## ❓ Open questions

None.

---

⬅️ [BR-F5-06 A ticket states nothing the specifications and the roadmap do not state](br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md) · ⬆️ [Up](README.md) · ➡️ [BR-F5-08 The start rule](br-f5-08-the-start-rule.md)
