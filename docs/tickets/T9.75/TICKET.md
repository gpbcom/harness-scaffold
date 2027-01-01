# 🎫 T9.75: Plans that own every file their tasks need

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.75](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S34](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34), no fixed dates: the five speed-ups of D67, each keeping every gate.
- **Epic:** [E9.10 Faster tickets, same gates](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the five speed-ups of D67, each keeping every quality gate.

## 🔭 What it delivers

- The importers of every public name a ticket may change, listed in the planner facts by a script and never a model, as [REQ-T06-35](../../specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md) asks.
- A plan check that refuses a plan where an importer inside the ticket's areas has no owner, and warns about one outside them, as [REQ-T06-35](../../specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md) asks.
- A proved blocking file inside the ticket's areas given to the blocked task with no stop for the person, only a file outside the areas stopping the run, as [D67](../../specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md) decides.
- A warning of the plan check for a brief that waits for a ticket already done, as [REQ-T06-35](../../specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md) asks.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-35 A plan owns every file its tasks need](../../specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md): "a blocking file inside the ticket's areas must be given to the blocked task with no stop for the person".
- [📜 D67 Faster tickets with the same gates](../../specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md): "A plan owns every file its tasks need, and only a file outside the ticket's areas stops a run".
- [📝 UC-F5-02 Plan a ticket as a task graph](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md): the planner facts hold "the files that import each public name the ticket may change".
- [📝 UC-F5-04 Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md): the run in which a blocking file is routed.
- [📏 BR-F5-14 The plan check asks about what a plan seems to miss](../../specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md): "One refusal is added beside them, of a plan where a file of the ticket's areas that imports a changed public name has no owner".
- [📏 BR-F5-15 A blocker claim is proved before a file changes hands](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md): "A file no task owns is given to a task only once its claim is proved".
- [📏 BR-F5-08 The start rule](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md): still applies to a blocking file that another open ticket holds, whatever the areas.

## 🏗️ Technical pages it builds on

- [🏗️ Parity, speed-ups still to build](../../technical/parity.md#speed-ups-still-to-build): "A plan owns every file its tasks need: T9.75", beside `TKT-4` and `TKT-19`.
- [🏗️ Language pack interface, operations](../../technical/interfaces/language-pack.md#operations): what a language pack tells the engine about a language, where the ticket's areas add `extension/pack/`.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the layers `command`, `module`, `engine`, `extension`, `core` and `model`, each using only the ones below it.

## 🖥️ Screens touched

- [🖥️ S-F5-02: Plan view](../../specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md)

## 📊 Budgets touched

- [⏱️ Platforms](../../specs/05-non-functional/platforms.md#measure): the requirement's tests run on Windows, macOS and Linux, and bytes that differ between two systems for the same generated files stay 0.

## ☑️ Acceptance criteria

1. **Given** a ticket to plan, **when** the planner's facts are written, **then** they list, for every public name the ticket may change (Proposed: the names defined in the files of the ticket's areas), the files that import it, read by a script and never a model. ([REQ-T06-35](../../specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md) criterion 1, [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md))
2. **Given** a plan in which a task changes a public name (Proposed: its `interface` changes or removes a name that already exists) and a file inside the ticket's areas that imports it has no owner among the tasks, **when** the plan is checked, **then** the plan is refused and names the name and the file. (REQ-T06-35 criterion 2, [📏 BR-F5-14](../../specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), UC-F5-02)
3. **Given** such an importer outside the ticket's areas, **when** the plan is checked, **then** a warning is shown with the plan and the plan is not refused. (REQ-T06-35 criterion 3, UC-F5-02)
4. **Given** a language pack that cannot list the importers of a name, **when** the facts and the check run, **then** both say so and the check refuses nothing for that language (Proposed). (REQ-T06-35 criterion 4, UC-F5-02)
5. **Given** a blocking file inside the ticket's areas that no task owns, its claim proved, **when** it is routed, **then** it is given to the blocked task, the task is retried, the person is not asked, the plan's approval stands, and an event of `PROGRESS.md` names the file and the task, each time. (REQ-T06-35 criterion 5, [📏 BR-F5-15](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
6. **Given** a blocking file outside the ticket's areas, **when** it is routed, **then** the run stops and names it for the person. (REQ-T06-35 criterion 6, BR-F5-15, UC-F5-04)
7. **Given** a blocking file that another task owns, that another open ticket holds, that the development branch has already fixed, or a source file claimed by a test-writer, **when** it is routed, **then** BR-F5-15 and the start rule apply as they do today, whatever the areas. (REQ-T06-35 criterion 7, BR-F5-15, [📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F5-04)
8. **Given** a brief that says a task waits for a ticket that is already done, **when** the plan is checked, **then** the check flags the task and the ticket, as a warning shown with the plan and never a refusal (Proposed). (REQ-T06-35 criterion 8, UC-F5-02)

## 🚫 Out of scope

- The push run that reuses the passing verdict, see [T9.72](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).
- The measure of the queues of a run, see [T9.73](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).
- The verification of only what a fix changed between full runs, see [T9.74](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).
- The test job of the generated pipelines split into shards, see [T9.76](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).
- A change to the plan questions or to the refusals that exist today, which stay as they are, see [BR-F5-14](../../specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md).

## 🧐 Assumptions

- [REQ-T06-35](../../specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md) and [BR-F5-15](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md) are still proposed. Their "(Proposed)" items are taken as written.
- "The ticket's areas" are read as the paths of the roadmap row's "Where" column, and of the plan's own areas where the engine already keeps them. No page read for this ticket defines the term further.
- No page says which operation of a language pack lists the importers of a name, and none of the operations listed does so today. The most conservative option is an operation a pack may leave out, which then says it cannot list them (criterion 4).
- The plan view is listed as a screen because the warnings of criteria 3 and 8 are shown with the plan. The screen page may not yet show them.
