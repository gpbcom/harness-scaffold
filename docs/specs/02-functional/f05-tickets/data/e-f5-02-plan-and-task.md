🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F5-02 Plan and task

# 🗃️ E-F5-02 Plan and task

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A plan is a ticket's task graph, written in the json block of `PLAN.md`. A task is one unit of work for one agent, with the files it alone may change. The engine runs the graph in waves.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
|---|---|---|---|---|
| `id` | string | yes | Unique in the plan, `K01`, `K02`... | `K03` |
| `title` | string | yes | Short, starts with a verb | `Write the graph validator` |
| `agent` | string | yes | An agent kind of the project | `implementer` |
| `depends-on` | list of task IDs | yes, may be empty | No cycle, no unknown task | `["K01"]` |
| `files` | list of paths | yes | The files the task alone may change in its wave ([BR-F5-03](../../../02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)) | `["src/x/graph.py"]` |
| `brief` | string | yes | What to do, linking the pages it applies | `Implement ...` |
| `done-when` | string | yes | A check the engine or the reviewer can run | `The tests of K01 pass` |
| `covers` | list of requirement IDs | no | The requirements of `TICKET.md` the task meets. A requirement no task covers is asked about ([BR-F5-14](../../../02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md)) | `["REQ-T01-02"]` |
| `interface` | string | for a task that creates a module | The module paths, classes, signatures and exceptions, the same text for the tests and the code | `class Graph: def waves(self) -> ...` |

## 🧬 Relations

- Belongs to one [E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md).
- Each task has zero or more [E-F5-04](../../../02-functional/f05-tickets/data/e-f5-04-hand-off.md).
- The approved plan is copied into the journal [E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md).

## ♻️ Lifecycle

1. `awaiting approval`: written by `ticket plan`.
2. `approved`: `**Plan:** 🟢 Approved`.
3. `void`: a task's brief or check changed, back to awaiting approval.
4. The `Push` line, `🟡 Awaiting code review` then `🟢 Approved`, follows the plan line after the run ([BR-F5-07](../../../02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)).
5. A task is `pending`, `running`, `blocked`, `handed-off`, `integrated` or `failed` (in the journal).

## 📍 Where it is stored

`docs/tickets/<ID>/PLAN.md`. The json block, folded at the end of the page, is the only source of the graph. The rendered view (waves table, Mermaid dependency graph, one section per task) is generated from it and never edited by hand.

## 🛂 Format and validation

Markdown holding a json block. The engine validates the graph (known agents, no cycle, every `depends-on` a known task, a test task before each code task, a file owned by one task per wave) and `hscaffold ticket plan --check <ID>` prints nothing when the view is current (Proposed). An invalid plan is reported with the task and the field. The plan check also raises the plan questions of [BR-F5-14](../../../02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md): a requirement no task covers, a change of storage without the data model page, a change of an image or a chart without the Compose file. A question is shown with the plan, never refuses it, and leaves the check's exit code as it is.

## 🔗 Used by

- [📝 UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)
- [📝 UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)
- [📏 BR-F5-14](../../../02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md)

## ❓ Open questions

None.

---

⬅️ [E-F5-01 Ticket](e-f5-01-ticket.md) · ⬆️ [Up](README.md) · ➡️ [E-F5-03 Run journal](e-f5-03-run-journal.md)
