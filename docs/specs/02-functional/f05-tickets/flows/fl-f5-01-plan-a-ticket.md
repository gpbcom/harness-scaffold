🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F5-01 Plan a ticket

# 🔀 FL-F5-01 Plan a ticket

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## Summary

From a roadmap ticket to an approved plan: the ticket is opened, the facts are collected, the planner writes the task graph, the engine renders `PLAN.md`, and the run waits for the person's approval.

## Personas

- [U02 Developer](../../../01-users/personas/u02-developer.md)
- [U05 Product owner](../../../01-users/personas/u05-product-owner.md)
- [U01 Team lead](../../../01-users/personas/u01-team-lead.md)

## Flowchart

```mermaid
flowchart TD
    A["Roadmap ticket"] --> B["Open the ticket"]
    B --> C{"TICKET.md valid?"}
    C -->|"no"| X1["Error: fix the links or write the specification first"]
    C -->|"yes"| D["Collect the planner facts"]
    D --> E["Planner writes the task graph"]
    E --> F{"Graph valid?"}
    F -->|"no, twice"| X2["Error: invalid graph, nothing written"]
    F -->|"yes"| G["Compute waves, render PLAN.md"]
    G --> H["Plan awaiting approval"]
    H --> I{"Person approves?"}
    I -->|"asks a change"| E
    I -->|"yes"| J["Plan approved"]
    I -->|"agent tries to approve"| X3["Error: refused"]
```

## Sequence diagram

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
    HS->>EN: collect the facts
    EN->>AI: planner
    AI-->>EN: task graph
    EN->>EN: waves, PLAN.md
    PO->>HS: set Plan to Approved
```

## Steps

1. Open the ticket: [UC-F5-01](../../../02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md).
2. Plan it as a task graph: [UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md).
3. Approve the plan: [UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md). The flow ends here; the run is [FL-F5-02](../../../02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md).

## Errors

- A ticket citing an item that does not exist, or no specification that settles it, stops at step 1 ([BR-F5-06](../../../02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)).
- An invalid graph stops at step 2 and writes nothing.
- A plan that changes after approval returns to awaiting approval ([BR-F5-01](../../../02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)).

## Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [FL-F5-02 Run a ticket](fl-f5-02-run-a-ticket.md)
