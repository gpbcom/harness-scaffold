🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-14 The plan check asks about what a plan seems to miss

# 📏 BR-F5-14 The plan check asks about what a plan seems to miss

**Status:** ✅ specified

**Built:** ⬜ not yet: `tickets.plan-questions`.

## 🗣️ Statement

When a plan seems to miss something, the plan check asks the person a clarification question and never refuses the plan. It asks when a requirement of the ticket is covered by no task, when a plan changes storage without changing the data model page, and when a plan changes an image or a chart without changing the one Compose file. The questions are shown with the plan, for the person's approval, and the exit code of the check is the one it gives today.

## 💭 Why

Something fishy in a plan costs a whole run when it is found late. V2 keeps today's behaviour and only asks when in doubt ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)), so a plan that passes today still passes, with a question beside it.

## 🔎 Examples

| Case | Result |
|---|---|
| A requirement of `TICKET.md` that no task lists in `covers` | A question: add a task, add it to a task's `covers`, or leave it out with a reason. The recommended option comes first |
| A plan with a task that changes a migration or a model, and no change to the data model page | A question: change the page, or say why not ([BR-F4-12](../../../02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md)) |
| A plan with a task that changes an image or a chart, and not the Compose file | A question: change the one Compose file, or say why not |
| A plan whose every requirement is covered and with none of the two changes | No question |
| No terminal | Each question is printed as a warning in the plan view and the report, and the exit code is unchanged |
| The person answers | The answer is applied only with their approval, and the plan stays awaiting approval ([BR-F5-01](br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)) |

## 📍 Applies to

- [📝 UC-F5-02](../use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-03](../use-cases/uc-f5-03-approve-a-plan.md)
- [🗃️ E-F5-02](../data/e-f5-02-plan-and-task.md)
- [🖥️ S-F5-02](../screens/s-f5-02-plan-view.md)
- [📏 BR-F11-04](../../../02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md) for the shape of a question

## 🚧 Exceptions

None for these questions: they never refuse. One refusal is added beside them, of a plan where a file of the ticket's areas that imports a changed public name has no owner ([REQ-T06-35](../../../03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md)). The refusals that exist today (a cycle, an unknown agent, a code task with no tests before it) stay as they are ([UC-F5-02](../use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)).

## 🎛️ Configurable

Yes. A project may switch a question off in `tickets.plan-questions`. All are on by default, since a question changes nothing but what the person is asked.

## ❓ Open questions

None.

---

⬅️ [BR-F5-13 A workflow pack names no provider, tool or model](br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md) · ⬆️ [Up](README.md) · ➡️ [BR-F5-15 A blocker claim is proved before a file changes hands](br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md)
