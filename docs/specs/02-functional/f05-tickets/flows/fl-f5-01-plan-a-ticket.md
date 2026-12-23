🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F5-01 Plan a ticket

# 🔀 FL-F5-01 Plan a ticket

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

From a roadmap ticket to an approved plan: the ticket is opened, the facts are collected, the planner writes the task graph, the engine renders `PLAN.md`, and the run waits for the person's approval.

## 👤 Personas

- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)
- [👤 U05 Product owner](../../../01-users/personas/u05-product-owner.md)
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Roadmap ticket"] --> B["Open the ticket"]
    B --> C{"TICKET.md valid?"}
    C -->|"no"| X1["Error: fix the links or write the specification first"]
    C -->|"yes"| C2{"Assignee verified and confirmed?"}
    C2 -->|"no"| X4["Stop: assignee asked or named"]
    C2 -->|"yes"| D["Collect the planner facts"]
    D --> E["Planner writes the task graph"]
    E --> F{"Graph valid?"}
    F -->|"no, twice"| X2["Error: invalid graph, nothing written"]
    F -->|"yes"| G["Compute waves, render PLAN.md"]
    G --> Q["Plan questions: covers, data model, Compose file"]
    Q --> H["Plan awaiting approval, questions beside it"]
    H --> I{"Person approves?"}
    I -->|"asks a change"| E
    I -->|"yes"| J["Plan approved"]
    I -->|"agent tries to approve"| X3["Error: refused"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Dev as Developer
    actor PO as Product owner
    participant HS as hscaffold
    participant EN as Engine
    participant AI as AI tool adapter
    Dev->>HS: ticket open T1.01
    HS->>AI: ticket-writer
    AI-->>HS: TICKET.md
    Dev->>HS: ticket plan T1.01
    HS->>EN: claim the ticket
    EN-->>Dev: T1.01 will be assigned to you, confirm?
    Dev->>EN: confirm
    EN->>EN: write the assignee, collect the facts
    EN->>AI: planner
    AI-->>EN: structured task graph
    EN->>EN: waves, PLAN.md, plan questions
    PO->>HS: set Plan to Approved
```

## 👣 Steps

1. Open the ticket: [UC-F5-01](../../../02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md).
2. Claim the ticket: the verified assignee is shown, confirmed and written before any agent starts ([BR-F5-11](../../../02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)).
3. Plan it as a task graph, with the pack the person chose, `default` otherwise ([UC-F5-12](../../../02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), [UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)).
4. Approve the plan: [UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md). The flow ends here; the run is [FL-F5-02](../../../02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md).

## 🚨 Errors

- A ticket citing an item that does not exist, or no specification that settles it, stops at step 1 ([BR-F5-06](../../../02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)).
- A ticket assigned to someone else, or that nobody can confirm, stops at step 2 before any agent starts ([BR-F5-11](../../../02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).
- An invalid graph stops at step 3 and writes nothing.
- A plan that seems to miss something gets a question beside it, never a refusal ([BR-F5-14](../../../02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md)).
- A plan that changes after approval returns to awaiting approval ([BR-F5-01](../../../02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [FL-F5-02 Run a ticket](fl-f5-02-run-a-ticket.md)
