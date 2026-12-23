🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F5-01 Ticket

# 🗃️ E-F5-01 Ticket

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A ticket is a roadmap item `T<phase>.<nn>` with one folder of documents. The entity records what the folder holds and where the ticket stands, so that the engine, the person and the board agree.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
|---|---|---|---|---|
| `id` | string | yes | `T<phase>.<nn>` and in the roadmap | `T2.04` |
| `title`, `phase`, `epic`, `sprint` | strings | yes | From the roadmap's ticket row | `Open and plan a ticket` |
| `assignee` | account handle | yes, before the ticket is planned | The verified account of the person who starts it, confirmed by them ([BR-F5-11](../../../02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)). Written to the tracker, or to `TICKET.md` as `**Assignee:** @login` when the tracker has no assignee | `@ana` |
| `prerequisites` | list of ticket IDs | no | The tickets that build what this one uses, from the ticket graph ([D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md)) | `["T5.01", "T5.02"]` |
| `areas` | list of folders | yes | Derived from the plan's files, for the start rule | `["src/hscaffold/module/ticket"]` |
| `specs` | list of item IDs | yes, at least one | Each resolves to a page ([BR-F5-06](../../../02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)) | `["UC-F5-01"]` |
| `state` | enum | yes | See Lifecycle | `approved` |
| `pull-request` | URL | after finish | Set by the Git host adapter | `https://host/org/repo/pull/42` |

## 🧬 Relations

- One [E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) (plan and tasks).
- One [E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md) (run journal).
- Each task of the plan produces [E-F5-04](../../../02-functional/f05-tickets/data/e-f5-04-hand-off.md) hand-offs.
- One claim ([E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md)) naming the assignee.
- One board item ([E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)).

## ♻️ Lifecycle

1. `open`: `TICKET.md` exists and passes its check.
2. `planned`: `PLAN.md` awaits approval.
3. `approved`: the person wrote `**Plan:** 🟢 Approved`.
4. `running`: the journal has a live run.
5. `in-review`: complete, `**Push:** 🟡 Awaiting code review`.
6. `finished`: one commit made and the pull request open.
7. `done`: merged on the development branch, or its issue closed. Defined once.

## 📍 Where it is stored

The folder `docs/tickets/<ID>/` in the project, holding `TICKET.md`, `PLAN.md`, `PROGRESS.md`, `EXPLAIN.md`, `IMPLEMENTATION.md`, `REVIEW.md` and `tests-evidences/`. The state is read from them and from the journal, not kept in a second place. The folder's parent is `tickets.folder` (default `docs/tickets`, Proposed).

## 🛂 Format and validation

Markdown with a fixed template, and relative links. `hscaffold ticket open` checks that every link resolves and that at least one specification page is linked. A failing ticket is reported with each failing link and is not planned.

## 🔗 Used by

- [📝 UC-F5-01](../../../02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)
- [📝 UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-06](../../../02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- [📝 UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)
- [📝 UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [E-F5-02 Plan and task](e-f5-02-plan-and-task.md)
