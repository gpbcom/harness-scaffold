# 🎫 T5.06: Open and plan a ticket

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold ticket open <ID>` writes [`TICKET.md`](TICKET.md) and an empty [`PROGRESS.md`](PROGRESS.md) for a roadmap ticket, links every specification item its row names by its ID, checks the page, and changes nothing when a sound page is already there.
- `hscaffold ticket plan <ID>` asks the planner agent for a task graph, writes [`PLAN.md`](PLAN.md) awaiting approval (json block, rendered view and a fingerprint), prints the plan view and stops.
- `hscaffold ticket run <ID>` is only the approval gate: it refuses a plan not approved, and voids an approval when the plan was edited after it. Running the plan is T5.07's.
- A question the specifications do not answer is recorded as an assumption in [`PROGRESS.md`](PROGRESS.md).

## 🏗️ How it works

1. **The command group:** `TicketCommand` registers `ticket open`, `ticket plan` and `ticket run` on the Typer application, in [`src/hscaffold/command/ticket/ticket.py:59`](../../../src/hscaffold/command/ticket/ticket.py#L59), and the application adds it in [`src/hscaffold/command/hscaffold.py:113`](../../../src/hscaffold/command/hscaffold.py#L113). Each method only calls a module under `asyncio.run` ([`ticket.py:84`](../../../src/hscaffold/command/ticket/ticket.py#L84), [`ticket.py:99`](../../../src/hscaffold/command/ticket/ticket.py#L99)) or the gate ([`ticket.py:114`](../../../src/hscaffold/command/ticket/ticket.py#L114)), and exits with the code it returns.
2. **The shared flow:** `TicketFlow` holds the root, the console and the constants of the folders ([`src/hscaffold/module/ticket/flow.py:35-38`](../../../src/hscaffold/module/ticket/flow.py#L35-L38)). It checks the ID form ([`flow.py:108`](../../../src/hscaffold/module/ticket/flow.py#L108)) and loads `harness.yaml`, refusing a missing file or a tickets module that is off ([`flow.py:72`](../../../src/hscaffold/module/ticket/flow.py#L72)).
3. **Open, the row and the items:** `TicketOpening.open_ticket` ([`opening.py:260`](../../../src/hscaffold/module/ticket/opening/opening.py#L260)) finds the roadmap row with `Roadmap.find` ([`roadmap.py:277`](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L277)). It returns at once when [`TICKET.md`](TICKET.md) already passes its check ([`opening.py:287`](../../../src/hscaffold/module/ticket/opening/opening.py#L287)), which is why a second run changes no file. Otherwise `_items` ([`opening.py:99`](../../../src/hscaffold/module/ticket/opening/opening.py#L99)) asks `SpecItemIndex` for the items cited in the row ([`item/index.py:124`](../../../src/hscaffold/module/ticket/opening/item/index.py#L124)) and refuses one that has no page ([`item/index.py:161`](../../../src/hscaffold/module/ticket/opening/item/index.py#L161)), naming it, before any file is written.
4. **Open, the writer and the page:** the ticket-writer agent runs read-only through `TicketAgent.ask` ([`agent/agent.py:88`](../../../src/hscaffold/module/ticket/opening/agent/agent.py#L88)), and its answer becomes a `TicketDraft` ([`opening.py:153`](../../../src/hscaffold/module/ticket/opening/opening.py#L153), model in [`draft/draft.py:19`](../../../src/hscaffold/model/ticket/draft/draft.py#L19)). `TicketTemplate.render` fills `ticket.md` ([`template/template.py:54`](../../../src/hscaffold/module/ticket/opening/template/template.py#L54)). `TicketCheck.problems` judges the text ([`check/check.py:98`](../../../src/hscaffold/module/ticket/opening/check/check.py#L98)): a failing draft is kept as `TICKET.md.rejected` and the command raises ([`opening.py:302-309`](../../../src/hscaffold/module/ticket/opening/opening.py#L302-L309)); a sound one replaces [`TICKET.md`](TICKET.md) ([`opening.py:310`](../../../src/hscaffold/module/ticket/opening/opening.py#L310)).
5. **Open, progress:** `TicketProgressFile` creates [`PROGRESS.md`](PROGRESS.md) and records the writer's assumptions ([`opening.py:311-313`](../../../src/hscaffold/module/ticket/opening/opening.py#L311-L313), [`progress/file.py:134`](../../../src/hscaffold/module/ticket/opening/progress/file.py#L134), [`progress/file.py:151`](../../../src/hscaffold/module/ticket/opening/progress/file.py#L151)).
6. **Plan, preconditions:** `TicketPlanning.plan` ([`planning.py:210`](../../../src/hscaffold/module/ticket/plan/planning.py#L210)) opens the ticket first when it has no page ([`planning.py:232-234`](../../../src/hscaffold/module/ticket/plan/planning.py#L232-L234)), checks the page ([`planning.py:235`](../../../src/hscaffold/module/ticket/plan/planning.py#L235)), refuses an approved plan ([`planning.py:238-243`](../../../src/hscaffold/module/ticket/plan/planning.py#L238-L243)) and shows a plan still awaiting approval instead of replacing it ([`planning.py:244-246`](../../../src/hscaffold/module/ticket/plan/planning.py#L244-L246)).
7. **Plan, the planner:** `PlannerFacts.write` gathers the facts the planner needs ([`fact/facts.py:165`](../../../src/hscaffold/module/ticket/plan/fact/facts.py#L165)), using `TicketHolding` for the files other open tickets hold ([`holding/holding.py:68`](../../../src/hscaffold/module/ticket/plan/holding/holding.py#L68)). `_plan` asks the planner up to twice, sending back the reason a first answer was refused ([`planning.py:164-204`](../../../src/hscaffold/module/ticket/plan/planning.py#L164-L204)); the answer is validated as a `PlanAnswer` ([`answer/answer.py:15`](../../../src/hscaffold/model/plan/answer/answer.py#L15)) and as a task graph by `PlanArrangement` ([`arrangement/arrangement.py:77`](../../../src/hscaffold/module/ticket/plan/arrangement/arrangement.py#L77)).
8. **Plan, the file:** `TicketPlanFile.write` ([`plan/file.py:190`](../../../src/hscaffold/module/ticket/plan/file.py#L190)) writes the awaiting line first, then the title, the view rendered by `PlanPage` ([`page/page.py:159`](../../../src/hscaffold/module/ticket/plan/page/page.py#L159)), the fingerprint line ([`file.py:216`](../../../src/hscaffold/module/ticket/plan/file.py#L216)) and the json block. The fingerprint is a SHA-256 of the canonical task graph ([`file.py:151-163`](../../../src/hscaffold/module/ticket/plan/file.py#L151-L163)). The planner's assumptions and a "Plan written" event go to [`PROGRESS.md`](PROGRESS.md) ([`planning.py:250-255`](../../../src/hscaffold/module/ticket/plan/planning.py#L250-L255)), then `PlanScreen.show` prints the view ([`screen/screen.py:73`](../../../src/hscaffold/module/ticket/plan/screen/screen.py#L73)) and the command returns.
9. **Run, the gate:** `PlanApprovalGate.answer` ([`gate.py:154`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L154)) calls `check` ([`gate.py:108`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L108)): no plan, or a plan whose first line is not the approved line, raises ([`gate.py:127-138`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L127-L138)). Approval is read by `approved` ([`file.py:279`](../../../src/hscaffold/module/ticket/plan/file.py#L279)).
10. **Run, a void approval:** `current` ([`file.py:303`](../../../src/hscaffold/module/ticket/plan/file.py#L303)) says whether the view and the fingerprint still match the json block; the gate also compares the digest with the one in the latest approval event ([`gate.py:143-148`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L143-L148)). On a mismatch `_void` writes the awaiting line back ([`file.py:333`](../../../src/hscaffold/module/ticket/plan/file.py#L333)), records an event and raises ([`gate.py:85-102`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L85-L102)).
11. **Run, an honest plan:** the first check of a sound approval records an "approved" event with the digest ([`gate.py:151`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L151)); `answer` then prints that running is not built and returns failure ([`gate.py:168-170`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L168-L170)).

```mermaid
flowchart LR
    C[TicketCommand] --> O[TicketOpening]
    C --> P[TicketPlanning]
    C --> G[PlanApprovalGate]
    P -->|no page| O
    O --> W[ticket-writer agent]
    P --> F[PlannerFacts]
    P --> A[planner agent]
    P --> PF[TicketPlanFile]
    G --> PF
    O --> PR[TicketProgressFile]
    P --> PR
    G --> PR
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [31-34](../../../src/hscaffold/command/README.md#L31), [82](../../../src/hscaffold/command/README.md#L82), [145-151](../../../src/hscaffold/command/README.md#L145), [330-347](../../../src/hscaffold/command/README.md#L330), [355-357](../../../src/hscaffold/command/README.md#L355), [393-395](../../../src/hscaffold/command/README.md#L393), [425-427](../../../src/hscaffold/command/README.md#L425), [534-539](../../../src/hscaffold/command/README.md#L534) | +45 | −5 |
| [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py) | Modified | [19](../../../src/hscaffold/command/hscaffold.py#L19), [90](../../../src/hscaffold/command/hscaffold.py#L90), [113](../../../src/hscaffold/command/hscaffold.py#L113) | +3 | −1 |
| [`src/hscaffold/command/ticket/__init__.py`](../../../src/hscaffold/command/ticket/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/command/ticket/ticket.py`](../../../src/hscaffold/command/ticket/ticket.py) | Added | [1-115](../../../src/hscaffold/command/ticket/ticket.py#L1) | +115 | −0 |
| [`src/hscaffold/model/plan/answer/__init__.py`](../../../src/hscaffold/model/plan/answer/__init__.py) | Added | [1](../../../src/hscaffold/model/plan/answer/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/plan/answer/answer.py`](../../../src/hscaffold/model/plan/answer/answer.py) | Added | [1-98](../../../src/hscaffold/model/plan/answer/answer.py#L1) | +98 | −0 |
| [`src/hscaffold/model/plan/answer/exception/__init__.py`](../../../src/hscaffold/model/plan/answer/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/plan/answer/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/plan/answer/exception/plan_answer_exceptions.py`](../../../src/hscaffold/model/plan/answer/exception/plan_answer_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/plan/answer/exception/plan_answer_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/ticket/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/model/ticket/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +70 | −0 |
| [`src/hscaffold/model/ticket/.graphify/graph.svg`](../../../src/hscaffold/model/ticket/.graphify/graph.svg) | Added | 🔄 generated | +2169 | −0 |
| [`src/hscaffold/model/ticket/README.md`](../../../src/hscaffold/model/ticket/README.md) | Added | [1-153](../../../src/hscaffold/model/ticket/README.md#L1) | +153 | −0 |
| [`src/hscaffold/model/ticket/__init__.py`](../../../src/hscaffold/model/ticket/__init__.py) | Added | [1](../../../src/hscaffold/model/ticket/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/ticket/draft/__init__.py`](../../../src/hscaffold/model/ticket/draft/__init__.py) | Added | [1](../../../src/hscaffold/model/ticket/draft/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/ticket/draft/draft.py`](../../../src/hscaffold/model/ticket/draft/draft.py) | Added | [1-154](../../../src/hscaffold/model/ticket/draft/draft.py#L1) | +154 | −0 |
| [`src/hscaffold/model/ticket/draft/exception/__init__.py`](../../../src/hscaffold/model/ticket/draft/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/ticket/draft/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/ticket/draft/exception/ticket_draft_exceptions.py`](../../../src/hscaffold/model/ticket/draft/exception/ticket_draft_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/ticket/draft/exception/ticket_draft_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/ticket/row/__init__.py`](../../../src/hscaffold/model/ticket/row/__init__.py) | Added | [1](../../../src/hscaffold/model/ticket/row/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/ticket/row/exception/__init__.py`](../../../src/hscaffold/model/ticket/row/exception/__init__.py) | Added | [1-29](../../../src/hscaffold/model/ticket/row/exception/__init__.py#L1) | +29 | −0 |
| [`src/hscaffold/model/ticket/row/exception/roadmap_ticket_row_exceptions.py`](../../../src/hscaffold/model/ticket/row/exception/roadmap_ticket_row_exceptions.py) | Added | [1-47](../../../src/hscaffold/model/ticket/row/exception/roadmap_ticket_row_exceptions.py#L1) | +47 | −0 |
| [`src/hscaffold/model/ticket/row/row.py`](../../../src/hscaffold/model/ticket/row/row.py) | Added | [1-277](../../../src/hscaffold/model/ticket/row/row.py#L1) | +277 | −0 |
| [`src/hscaffold/module/ticket/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/module/ticket/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +65 | −7 |
| [`src/hscaffold/module/ticket/.graphify/graph.svg`](../../../src/hscaffold/module/ticket/.graphify/graph.svg) | Modified | 🔄 generated | +10747 | −16 |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | Modified | [1-3](../../../src/hscaffold/module/ticket/README.md#L1), [5-10](../../../src/hscaffold/module/ticket/README.md#L5), [12-296](../../../src/hscaffold/module/ticket/README.md#L12) | +294 | −3 |
| [`src/hscaffold/module/ticket/exception/__init__.py`](../../../src/hscaffold/module/ticket/exception/__init__.py) | Added | [1-43](../../../src/hscaffold/module/ticket/exception/__init__.py#L1) | +43 | −0 |
| [`src/hscaffold/module/ticket/exception/ticket_errors.py`](../../../src/hscaffold/module/ticket/exception/ticket_errors.py) | Added | [1-188](../../../src/hscaffold/module/ticket/exception/ticket_errors.py#L1) | +188 | −0 |
| [`src/hscaffold/module/ticket/flow.py`](../../../src/hscaffold/module/ticket/flow.py) | Added | [1-128](../../../src/hscaffold/module/ticket/flow.py#L1) | +128 | −0 |
| [`src/hscaffold/module/ticket/opening/__init__.py`](../../../src/hscaffold/module/ticket/opening/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/opening/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/opening/agent/__init__.py`](../../../src/hscaffold/module/ticket/opening/agent/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/opening/agent/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/opening/agent/agent.py`](../../../src/hscaffold/module/ticket/opening/agent/agent.py) | Added | [1-130](../../../src/hscaffold/module/ticket/opening/agent/agent.py#L1) | +130 | −0 |
| [`src/hscaffold/module/ticket/opening/check/__init__.py`](../../../src/hscaffold/module/ticket/opening/check/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/opening/check/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/opening/check/check.py`](../../../src/hscaffold/module/ticket/opening/check/check.py) | Added | [1-118](../../../src/hscaffold/module/ticket/opening/check/check.py#L1) | +118 | −0 |
| [`src/hscaffold/module/ticket/opening/item/__init__.py`](../../../src/hscaffold/module/ticket/opening/item/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/opening/item/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/opening/item/index.py`](../../../src/hscaffold/module/ticket/opening/item/index.py) | Added | [1-173](../../../src/hscaffold/module/ticket/opening/item/index.py#L1) | +173 | −0 |
| [`src/hscaffold/module/ticket/opening/opening.py`](../../../src/hscaffold/module/ticket/opening/opening.py) | Added | [1-314](../../../src/hscaffold/module/ticket/opening/opening.py#L1) | +314 | −0 |
| [`src/hscaffold/module/ticket/opening/placeholder/__init__.py`](../../../src/hscaffold/module/ticket/opening/placeholder/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/opening/placeholder/file.py`](../../../src/hscaffold/module/ticket/opening/placeholder/file.py) | Added | [1-69](../../../src/hscaffold/module/ticket/opening/placeholder/file.py#L1) | +69 | −0 |
| [`src/hscaffold/module/ticket/opening/progress/__init__.py`](../../../src/hscaffold/module/ticket/opening/progress/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/opening/progress/file.py`](../../../src/hscaffold/module/ticket/opening/progress/file.py) | Added | [1-186](../../../src/hscaffold/module/ticket/opening/progress/file.py#L1) | +186 | −0 |
| [`src/hscaffold/module/ticket/opening/roadmap/__init__.py`](../../../src/hscaffold/module/ticket/opening/roadmap/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/opening/roadmap/roadmap.py`](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py) | Added | [1-297](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L1) | +297 | −0 |
| [`src/hscaffold/module/ticket/opening/template/__init__.py`](../../../src/hscaffold/module/ticket/opening/template/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/opening/template/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/opening/template/template.py`](../../../src/hscaffold/module/ticket/opening/template/template.py) | Added | [1-84](../../../src/hscaffold/module/ticket/opening/template/template.py#L1) | +84 | −0 |
| [`src/hscaffold/module/ticket/opening/template/ticket-writer.md`](../../../src/hscaffold/module/ticket/opening/template/ticket-writer.md) | Added | [1-32](../../../src/hscaffold/module/ticket/opening/template/ticket-writer.md#L1) | +32 | −0 |
| [`src/hscaffold/module/ticket/opening/template/ticket.md`](../../../src/hscaffold/module/ticket/opening/template/ticket.md) | Added | [1-25](../../../src/hscaffold/module/ticket/opening/template/ticket.md#L1) | +25 | −0 |
| [`src/hscaffold/module/ticket/plan/__init__.py`](../../../src/hscaffold/module/ticket/plan/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/plan/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/plan/approval/__init__.py`](../../../src/hscaffold/module/ticket/plan/approval/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/plan/approval/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/plan/approval/gate.py`](../../../src/hscaffold/module/ticket/plan/approval/gate.py) | Added | [1-170](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L1) | +170 | −0 |
| [`src/hscaffold/module/ticket/plan/arrangement/__init__.py`](../../../src/hscaffold/module/ticket/plan/arrangement/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/plan/arrangement/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/plan/arrangement/arrangement.py`](../../../src/hscaffold/module/ticket/plan/arrangement/arrangement.py) | Added | [1-105](../../../src/hscaffold/module/ticket/plan/arrangement/arrangement.py#L1) | +105 | −0 |
| [`src/hscaffold/module/ticket/plan/fact/__init__.py`](../../../src/hscaffold/module/ticket/plan/fact/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/plan/fact/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/plan/fact/facts.py`](../../../src/hscaffold/module/ticket/plan/fact/facts.py) | Added | [1-181](../../../src/hscaffold/module/ticket/plan/fact/facts.py#L1) | +181 | −0 |
| [`src/hscaffold/module/ticket/plan/file.py`](../../../src/hscaffold/module/ticket/plan/file.py) | Added | [1-337](../../../src/hscaffold/module/ticket/plan/file.py#L1) | +337 | −0 |
| [`src/hscaffold/module/ticket/plan/holding/__init__.py`](../../../src/hscaffold/module/ticket/plan/holding/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/plan/holding/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/plan/holding/holding.py`](../../../src/hscaffold/module/ticket/plan/holding/holding.py) | Added | [1-107](../../../src/hscaffold/module/ticket/plan/holding/holding.py#L1) | +107 | −0 |
| [`src/hscaffold/module/ticket/plan/page/__init__.py`](../../../src/hscaffold/module/ticket/plan/page/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/plan/page/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/plan/page/page.py`](../../../src/hscaffold/module/ticket/plan/page/page.py) | Added | [1-197](../../../src/hscaffold/module/ticket/plan/page/page.py#L1) | +197 | −0 |
| [`src/hscaffold/module/ticket/plan/planning.py`](../../../src/hscaffold/module/ticket/plan/planning.py) | Added | [1-258](../../../src/hscaffold/module/ticket/plan/planning.py#L1) | +258 | −0 |
| [`src/hscaffold/module/ticket/plan/screen/__init__.py`](../../../src/hscaffold/module/ticket/plan/screen/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/plan/screen/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/plan/screen/screen.py`](../../../src/hscaffold/module/ticket/plan/screen/screen.py) | Added | [1-127](../../../src/hscaffold/module/ticket/plan/screen/screen.py#L1) | +127 | −0 |
| [`src/hscaffold/module/ticket/plan/template/planner.md`](../../../src/hscaffold/module/ticket/plan/template/planner.md) | Added | [1-26](../../../src/hscaffold/module/ticket/plan/template/planner.md#L1) | +26 | −0 |
| [`tests/command/test_hscaffold.py`](../../../tests/command/test_hscaffold.py) | Modified | [66-72](../../../tests/command/test_hscaffold.py#L66) | +7 | −0 |
| [`tests/command/ticket/conftest.py`](../../../tests/command/ticket/conftest.py) | Added | [1-161](../../../tests/command/ticket/conftest.py#L1) | +161 | −0 |
| [`tests/command/ticket/test_ticket.py`](../../../tests/command/ticket/test_ticket.py) | Added | [1-91](../../../tests/command/ticket/test_ticket.py#L1) | +91 | −0 |
| [`tests/model/plan/answer/test_answer.py`](../../../tests/model/plan/answer/test_answer.py) | Added | [1-123](../../../tests/model/plan/answer/test_answer.py#L1) | +123 | −0 |
| [`tests/model/ticket/draft/test_draft.py`](../../../tests/model/ticket/draft/test_draft.py) | Added | [1-136](../../../tests/model/ticket/draft/test_draft.py#L1) | +136 | −0 |
| [`tests/model/ticket/row/test_row.py`](../../../tests/model/ticket/row/test_row.py) | Added | [1-168](../../../tests/model/ticket/row/test_row.py#L1) | +168 | −0 |
| [`tests/module/ticket/exception/test_ticket_errors.py`](../../../tests/module/ticket/exception/test_ticket_errors.py) | Added | [1-69](../../../tests/module/ticket/exception/test_ticket_errors.py#L1) | +69 | −0 |
| [`tests/module/ticket/opening/agent/conftest.py`](../../../tests/module/ticket/opening/agent/conftest.py) | Added | [1-66](../../../tests/module/ticket/opening/agent/conftest.py#L1) | +66 | −0 |
| [`tests/module/ticket/opening/agent/test_agent.py`](../../../tests/module/ticket/opening/agent/test_agent.py) | Added | [1-113](../../../tests/module/ticket/opening/agent/test_agent.py#L1) | +113 | −0 |
| [`tests/module/ticket/opening/check/test_check.py`](../../../tests/module/ticket/opening/check/test_check.py) | Added | [1-91](../../../tests/module/ticket/opening/check/test_check.py#L1) | +91 | −0 |
| [`tests/module/ticket/opening/helpers.py`](../../../tests/module/ticket/opening/helpers.py) | Added | [1-154](../../../tests/module/ticket/opening/helpers.py#L1) | +154 | −0 |
| [`tests/module/ticket/opening/item/test_index.py`](../../../tests/module/ticket/opening/item/test_index.py) | Added | [1-81](../../../tests/module/ticket/opening/item/test_index.py#L1) | +81 | −0 |
| [`tests/module/ticket/opening/placeholder/test_file.py`](../../../tests/module/ticket/opening/placeholder/test_file.py) | Added | [1-47](../../../tests/module/ticket/opening/placeholder/test_file.py#L1) | +47 | −0 |
| [`tests/module/ticket/opening/progress/test_file.py`](../../../tests/module/ticket/opening/progress/test_file.py) | Added | [1-162](../../../tests/module/ticket/opening/progress/test_file.py#L1) | +162 | −0 |
| [`tests/module/ticket/opening/roadmap/helpers.py`](../../../tests/module/ticket/opening/roadmap/helpers.py) | Added | [1-72](../../../tests/module/ticket/opening/roadmap/helpers.py#L1) | +72 | −0 |
| [`tests/module/ticket/opening/roadmap/test_roadmap.py`](../../../tests/module/ticket/opening/roadmap/test_roadmap.py) | Added | [1-117](../../../tests/module/ticket/opening/roadmap/test_roadmap.py#L1) | +117 | −0 |
| [`tests/module/ticket/opening/template/test_template.py`](../../../tests/module/ticket/opening/template/test_template.py) | Added | [1-82](../../../tests/module/ticket/opening/template/test_template.py#L1) | +82 | −0 |
| [`tests/module/ticket/opening/test_opening.py`](../../../tests/module/ticket/opening/test_opening.py) | Added | [1-84](../../../tests/module/ticket/opening/test_opening.py#L1) | +84 | −0 |
| [`tests/module/ticket/opening/test_refusal.py`](../../../tests/module/ticket/opening/test_refusal.py) | Added | [1-79](../../../tests/module/ticket/opening/test_refusal.py#L1) | +79 | −0 |
| [`tests/module/ticket/plan/approval/test_gate.py`](../../../tests/module/ticket/plan/approval/test_gate.py) | Added | [1-189](../../../tests/module/ticket/plan/approval/test_gate.py#L1) | +189 | −0 |
| [`tests/module/ticket/plan/arrangement/test_arrangement.py`](../../../tests/module/ticket/plan/arrangement/test_arrangement.py) | Added | [1-76](../../../tests/module/ticket/plan/arrangement/test_arrangement.py#L1) | +76 | −0 |
| [`tests/module/ticket/plan/fact/test_facts.py`](../../../tests/module/ticket/plan/fact/test_facts.py) | Added | [1-128](../../../tests/module/ticket/plan/fact/test_facts.py#L1) | +128 | −0 |
| [`tests/module/ticket/plan/helpers.py`](../../../tests/module/ticket/plan/helpers.py) | Added | [1-38](../../../tests/module/ticket/plan/helpers.py#L1) | +38 | −0 |
| [`tests/module/ticket/plan/holding/test_holding.py`](../../../tests/module/ticket/plan/holding/test_holding.py) | Added | [1-86](../../../tests/module/ticket/plan/holding/test_holding.py#L1) | +86 | −0 |
| [`tests/module/ticket/plan/page/test_page.py`](../../../tests/module/ticket/plan/page/test_page.py) | Added | [1-70](../../../tests/module/ticket/plan/page/test_page.py#L1) | +70 | −0 |
| [`tests/module/ticket/plan/planning/helpers.py`](../../../tests/module/ticket/plan/planning/helpers.py) | Added | [1-179](../../../tests/module/ticket/plan/planning/helpers.py#L1) | +179 | −0 |
| [`tests/module/ticket/plan/planning/test_plan.py`](../../../tests/module/ticket/plan/planning/test_plan.py) | Added | [1-88](../../../tests/module/ticket/plan/planning/test_plan.py#L1) | +88 | −0 |
| [`tests/module/ticket/plan/planning/test_refusal.py`](../../../tests/module/ticket/plan/planning/test_refusal.py) | Added | [1-86](../../../tests/module/ticket/plan/planning/test_refusal.py#L1) | +86 | −0 |
| [`tests/module/ticket/plan/screen/test_screen.py`](../../../tests/module/ticket/plan/screen/test_screen.py) | Added | [1-209](../../../tests/module/ticket/plan/screen/test_screen.py#L1) | +209 | −0 |
| [`tests/module/ticket/plan/test_file.py`](../../../tests/module/ticket/plan/test_file.py) | Added | [1-184](../../../tests/module/ticket/plan/test_file.py#L1) | +184 | −0 |
| [`tests/module/ticket/test_flow.py`](../../../tests/module/ticket/test_flow.py) | Added | [1-74](../../../tests/module/ticket/test_flow.py#L1) | +74 | −0 |
| **91 files** | | | **+20961** | **−32** |
<!-- /changes -->

- [`src/hscaffold/command/ticket/ticket.py`](../../../src/hscaffold/command/ticket/ticket.py), lines [`51-115`](../../../src/hscaffold/command/ticket/ticket.py#L51-L115), and [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py), lines [`113`](../../../src/hscaffold/command/hscaffold.py#L113): the three sub-commands, which hold no logic, and their registration. [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) and [`tests/command/test_hscaffold.py`](../../../tests/command/test_hscaffold.py) follow.
- [`src/hscaffold/model/ticket/`](../../../src/hscaffold/model/ticket/README.md) and [`src/hscaffold/model/plan/answer/`](../../../src/hscaffold/model/plan/answer/answer.py): the Pydantic models of a roadmap row ([`row/row.py:25`](../../../src/hscaffold/model/ticket/row/row.py#L25)), of the writer's draft and of the planner's answer, each with its exceptions (D37).
- [`src/hscaffold/module/ticket/flow.py`](../../../src/hscaffold/module/ticket/flow.py) and [`src/hscaffold/module/ticket/exception/`](../../../src/hscaffold/module/ticket/exception/ticket_errors.py): the base class both flows share, and the `SETicket...` errors, each with a cause and an action.
- [`src/hscaffold/module/ticket/opening/`](../../../src/hscaffold/module/ticket/opening/opening.py): the open flow and its parts (roadmap reader, item index, check, placeholder fill, template, progress file, agent call) and the writer's prompt [`ticket-writer.md`](../../../src/hscaffold/module/ticket/opening/template/ticket-writer.md) and page [`ticket.md`](../../../src/hscaffold/module/ticket/opening/template/ticket.md).
- [`src/hscaffold/module/ticket/plan/`](../../../src/hscaffold/module/ticket/plan/planning.py): the plan flow, facts, holding, arrangement, page, screen, the [`PLAN.md`](PLAN.md) file ([`file.py`](../../../src/hscaffold/module/ticket/plan/file.py)), the approval gate ([`approval/gate.py`](../../../src/hscaffold/module/ticket/plan/approval/gate.py)) and the planner's prompt [`planner.md`](../../../src/hscaffold/module/ticket/plan/template/planner.md).
- [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md), [`src/hscaffold/model/ticket/README.md`](../../../src/hscaffold/model/ticket/README.md) and the `.graphify` graphs beside them: updated for the new code.
- [`tests/`](../../../tests/module/ticket/test_flow.py): one test file per source file, in [`tests/command/ticket/`](../../../tests/command/ticket/test_ticket.py), [`tests/model/`](../../../tests/model/ticket/row/test_row.py) and [`tests/module/ticket/`](../../../tests/module/ticket/plan/approval/test_gate.py), with a stand-in agent for the planner and the writer.

## 🧪 How to test it

```bash
uv run pytest tests/module/ticket tests/model/ticket tests/model/plan tests/command -n 2
uv run mypy src tests
python3 .claude/scripts/tickets/ticket_tree.py docs --ticket T5.06
```

The first shows the six acceptance criteria, the second the types, the third that these two pages resolve.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 15049 passed, 19 skipped.
- [mypy](tests-evidences/mypy.txt): no issues found in 2373 source files.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): 81 files already formatted.
- [ticket refs](tests-evidences/ticket-refs.txt): nothing printed.
- [onto develop](tests-evidences/onto-develop.txt): checked on the commit of `origin/develop`.
- [Plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md), [review findings](tests-evidences/review-findings.json) and [verdict](tests-evidences/verdict.json).

## 🧐 Assumptions accepted

- The fingerprint catches an edit, not a person who computes it again on purpose: accepted, the approval is a plain Markdown line by design (UC-F5-03, Non-functional notes) and the limit is written in the docstring of `TicketPlanFile`.
- The approval event holds no approver name, and an approval line written by an agent is not refused: accepted for this ticket, as in the approved plan. T5.07 should not build on the gate before those guards exist.
- `ticket run` is only the gate and exits 1 on an approved plan: accepted, running the plan is out of scope (T5.07).
- The layout of the error messages, one argument per line with trailing commas: accepted, [PROGRESS.md](PROGRESS.md) records it as approved on 2026-12-17 10:38 and the recorded format check passes.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/ticket/plan/approval/gate.py`](../../../src/hscaffold/module/ticket/plan/approval/gate.py), [`tests/module/ticket/plan/approval/test_gate.py`](../../../tests/module/ticket/plan/approval/test_gate.py) | Owner K24, for T5.07. The fingerprint covers every field of every task, `files` included ([`file.py:151-163`](../../../src/hscaffold/module/ticket/plan/file.py#L151-L163)). When T5.07 lets a fixer add a file under its task's own folders, the next check voids the approval, while BR-F5-01 says it stays. Leave such additions out of the comparison, or record a new fingerprint when the engine adds the file itself, and test it. Nothing adds a file to a plan today, so this holds no merge. |
| [`src/hscaffold/module/ticket/plan/file.py`](../../../src/hscaffold/module/ticket/plan/file.py), [`tests/module/ticket/plan/test_file.py`](../../../tests/module/ticket/plan/test_file.py) | Owner K21. `_digest` hashes `PlanTask.model_dump`, defaults included. A later version of the engine that adds a field to `PlanTask` changes the digest of every plan already written, so each one becomes stale although nobody edited it. Hash only the fields that are set, or put a version in the fingerprint line. The failure is on the safe side: it asks for a new approval. |
| [`src/hscaffold/module/ticket/plan/approval/gate.py`](../../../src/hscaffold/module/ticket/plan/approval/gate.py), [`tests/module/ticket/plan/approval/test_gate.py`](../../../tests/module/ticket/plan/approval/test_gate.py) | Owner K24. If a person deletes a plan whose approval was recorded, plans again and approves the new plan, the latest gate event still holds the old fingerprint. The first `ticket run` then voids the fresh approval, and the person must approve a second time. `test_a_plan_edited_in_its_block_and_its_view_after_approval_is_void` shows this path, since it approves again after the rewrite. Record an event when `ticket plan` writes a new plan, and let the gate compare only with an approval later than that event. |
| [`src/hscaffold/module/ticket/plan/approval/gate.py`](../../../src/hscaffold/module/ticket/plan/approval/gate.py), [`src/hscaffold/module/ticket/plan/file.py`](../../../src/hscaffold/module/ticket/plan/file.py) | Owners K24 and K21. The gate's note at [`gate.py:30`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L30) still says that the line goes back to awaiting approval "for a plan that changed after its view", and `VOID_EVENT` ([`gate.py:38`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L38)) says the same, although the approval is now void as well when the plan changed after its approval. Use the wording of the error message: "after its view was written or approved". |
