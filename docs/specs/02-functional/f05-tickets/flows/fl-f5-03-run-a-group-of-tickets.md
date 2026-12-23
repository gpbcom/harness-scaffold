🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F5-03 Run a group of tickets

# 🔀 FL-F5-03 Run a group of tickets

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

From a group reference to every ticket of the group finished: resolve, plan all, approve once, then start each ticket as the start rule allows, with a report every two minutes.

## 👤 Personas

- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)
- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)
- [👤 U05 Product owner](../../../01-users/personas/u05-product-owner.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["References of the group"] --> B["Resolve, leave out done tickets"]
    B --> C{"References known?"}
    C -->|"no"| X1["Error: reference named"]
    C -->|"yes"| D["Plan every ticket without a plan"]
    D --> E["Person approves the group once"]
    E --> F["Pick the tickets the start rule allows"]
    F --> G{"Any ticket may start?"}
    G -->|"no, tickets waiting"| H["Hold and report why"]
    H --> I["Wait for a ticket to finish or a limit to drop"]
    I --> F
    G -->|"yes"| J["Run each as in FL-F5-02"]
    J --> K{"Tickets left?"}
    K -->|"yes"| F
    K -->|"no"| L["Group finished"]
    J -->|"a ticket stops"| X2["Report the stop, others go on"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Lead as Team lead
    participant EN as Engine
    participant PM as Project-management adapter
    Lead->>EN: ticket plan E1.1
    EN->>PM: resolve the references
    EN->>EN: plan each ticket
    Lead->>EN: ticket approve E1.1
    Lead->>EN: ticket run E1.1
    loop until the group is finished
        EN->>EN: start rule picks the tickets
        EN->>EN: run each ticket
        EN-->>Lead: report every two minutes
    end
```

## 👣 Steps

1. Resolve, plan and approve the group: [UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md).
2. Run each ticket as [FL-F5-02](../../../02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md) does, as the start rule allows ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)).
3. Follow the runs: [UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md).
4. Resume what stopped: [UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md).

## 🚨 Errors

- A ticket that stops does not stop the others, but the tickets that need it stay held.
- Two plans on one file never run together: the second waits. A mergeable file holds no one: the second ticket runs in its own worktree ([D52](../../../06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)).
- A limit reached delays new starts, never kills a running agent ([BR-F5-09](../../../02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)).

## ❓ Open questions

None.

---

⬅️ [FL-F5-02 Run a ticket](fl-f5-02-run-a-ticket.md) · ⬆️ [Up](README.md)
