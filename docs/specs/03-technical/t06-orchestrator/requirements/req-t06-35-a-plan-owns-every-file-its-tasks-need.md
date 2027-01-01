🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-35 A plan owns every file its tasks need

# 📌 REQ-T06-35 A plan owns every file its tasks need

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 🗣️ Statement

The planner's facts must list the importers of every public name a ticket may change, the plan check must refuse a plan
where such an importer inside the ticket's areas has no owner, and a blocking file inside the ticket's areas must be given
to the blocked task with no stop for the person. Only a blocking file outside the areas stops the run. The plan check must
also flag a brief that waits for a ticket that is already done.

## 💭 Why

A run that stops for a file nobody owns waits for a person to change the plan: in P0 such files stopped five of seven
tickets ([efficiency of P0](../../../../tickets/HARNESS-EFFICIENCY-P0.md), LV-P0-02; [L-71](../../../../tickets/LESSONS.md#l-71)), and they kept stopping waves later
([P6](../../../../tickets/HARNESS-EFFICIENCY-P6.md), LV-P6-05 and LV-P6-06; [P9](../../../../tickets/HARNESS-EFFICIENCY-P9.md), LV-P9-06 and LV-P9-07; [L-85](../../../../tickets/LESSONS.md#l-85), [L-88](../../../../tickets/LESSONS.md#l-88)).
Plans written before their prerequisites merged waited for, or pinned, what had changed
([P2](../../../../tickets/HARNESS-EFFICIENCY-P2.md), LV-P2-01; [P5](../../../../tickets/HARNESS-EFFICIENCY-P5.md), LV-P5-04; [L-82](../../../../tickets/LESSONS.md#l-82), [L-89](../../../../tickets/LESSONS.md#l-89)) ([D67](../../../06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)).

## ☑️ Acceptance criteria

1. Given a ticket to plan, when the planner's facts are written ([UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)), then they list, for every public name the ticket may change, the files that import it. A script reads them, never a model. (Proposed) The names are those defined in the files of the ticket's areas.
2. Given a plan in which a task changes a public name and a file inside the ticket's areas that imports it has no owner among the tasks, when the plan is checked, then the plan is refused and names the name and the file. (Proposed) A task changes a public name when its `interface` changes or removes a name that already exists.
3. Given such an importer outside the ticket's areas, when the plan is checked, then a warning is shown with the plan and the plan is not refused.
4. Given a language pack that cannot list the importers of a name, when the facts and the check run, then both say so and the check refuses nothing for that language. (Proposed)
5. Given a blocking file inside the ticket's areas that no task owns, its claim proved ([BR-F5-15](../../../02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md)), when it is routed, then it is given to the blocked task, the task is retried, the person is not asked, the plan's approval stands, and an event of `PROGRESS.md` names the file and the task, each time.
6. Given a blocking file outside the ticket's areas, when it is routed, then the run stops and names it for the person.
7. Given a blocking file that another task owns, that another open ticket holds, that the development branch has already fixed, or a source file claimed by a test-writer, when it is routed, then [BR-F5-15](../../../02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md) and [BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) apply as they do today, whatever the areas.
8. Given a brief that says a task waits for a ticket that is already done, when the plan is checked, then the check flags the task and the ticket. (Proposed) It is a warning shown with the plan, never a refusal.

## 📊 Measure

Approved plans with an importer inside the areas that no task owns: 0. Stops for the person on a proved blocking file
inside the areas that no task, ticket or merged change holds: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md)

## 🧪 Tests

Sample plans with an importer owned, unowned inside the areas and outside them; a hand-off blocked by a file inside the
areas, outside them and held by another ticket; a brief that waits for a done ticket. On Windows, macOS and Linux
([P9](../../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md), ticket T9.75).

## ❓ Open questions

None.

---

⬅️ [REQ-T06-34 Between full runs only what a fix changed is verified](req-t06-34-between-full-runs-only-what-a-fix-changed-is-verified.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-36 The done check fails on a page that names what the ticket's tree lacks](req-t06-36-the-done-check-fails-on-a-page-that-names-what-the-ticket-s-tree-lacks.md)
