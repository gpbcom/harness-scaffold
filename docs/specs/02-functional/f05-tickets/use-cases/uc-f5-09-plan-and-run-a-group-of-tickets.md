🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F5-09 Plan and run a group of tickets

# 📝 UC-F5-09 Plan and run a group of tickets

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A group of tickets (one ticket, an epic, a phase, or several) is planned at once, approved once, and run as fast as the start rule allows.

## 👤 Personas

- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)
- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)
- [👤 U05 Product owner](../../../01-users/personas/u05-product-owner.md)

## 🎯 Goal

Several tickets progress in parallel with no two on the same files but the mergeable ones, and the person reads the plans and approves them once.

## ⚡ Trigger

`hscaffold ticket plan <refs>`, `hscaffold ticket approve <refs>` and `hscaffold ticket run <refs>`, where `<refs>` is `T2.04`, `E2.1`, `P2` or an issue reference of the project-management tool, several separated by spaces.

## ⏰ Frequency

Once per epic or phase, and again for tickets that wait for prerequisites.

## 🛫 Preconditions

- The roadmap's ticket graph is readable.
- Each ticket of the group has its `TICKET.md`, or the plan step opens it.

## 🛬 Postconditions

- Every ticket of the group is planned, approved, run and finished, or reported as held with its reason.
- Done tickets are left out and nothing starts twice.

## 👣 Main flow

1. The team lead types `hscaffold ticket plan E1.1`.
2. The engine resolves the references to the tickets of the group, every prerequisite before the tickets that need it, each with its state. Done tickets are left out.
3. It plans every ticket with no `PLAN.md` at once, then stops. While the plans are written, it reports each as `plan being written`.
4. The person reads the plans, then runs `hscaffold ticket approve E1.1`: every plan awaiting approval that passes its check is approved, and the person confirms.
5. The team lead types `hscaffold ticket run E1.1`.
6. The engine starts each approved ticket the start rule allows, and each other one as soon as its prerequisites are done ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)). The tickets share the main checkout, each with its own files, but a ticket that shares only mergeable files with a ticket not merged yet runs in its own worktree, on its own branch ([D52](../../../06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)).
7. It reports every two minutes until the group is merged or held ([UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)).

## 🛤️ Alternative flows

1. At step 2, a reference is an epic or a phase: every ticket under it is in the group.
2. At step 6, a ticket is held: the report says which prerequisite, open ticket or file holds it, and starts it when that is released.
3. At step 5, the person starts a held ticket with `--force`: the start is logged in its `PROGRESS.md`.
4. Running the same references again plans and starts nothing twice.

## 🚨 Error flows

1. A reference is unknown (step 2): the engine names it and starts nothing.
2. A plan fails its check (step 4): it is not approved and is named.
3. Two tickets of the group share a file that is not mergeable (step 6): the second waits for the first, and the report names the file.
4. A prerequisite outside the group is not done: the dependent ticket is held with that prerequisite named.
5. The machine is over its limits: no new ticket starts until it drops ([BR-F5-09](../../../02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)).

## 📏 Business rules

- [📏 BR-F5-01](../../../02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)
- [📏 BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)
- [📏 BR-F5-09](../../../02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)

## 🗃️ Entities

- [🗃️ E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [🗃️ E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)
- [🗃️ E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)

## 🎛️ Commands and configuration

- `hscaffold ticket plan|approve|run <refs>`, `hscaffold ticket next <refs>` (the tickets that may start now, Proposed).
- `harness.yaml`: `orchestrator.max-agents` (shared by every ticket running), `project-management` (issue references).

## 📁 Files written

- The files of each ticket's folder ([E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md)).
- A card move per ticket when the board is on.

## 🪛 Adapters involved

- Project-management adapter ([T4](../../../03-technical/t04-project-management-adapters/README.md)): issue references and sub-issues, cards.
- AI coding tool adapter: every agent of every ticket.
- Git host adapter: the pull request of each ticket.

## 🤖 AI involvement

- One planner per ticket. No agent decides the start rule: its verdict is the exit code of the engine's check.
- No agent approves the group.

## 🖥️ Terminal screens

- [🖥️ S-F5-01](../../../02-functional/f05-tickets/screens/s-f5-01-progress-report.md)
- [🖥️ S-F5-02](../../../02-functional/f05-tickets/screens/s-f5-02-plan-view.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["hscaffold ticket plan refs"] --> B["Resolve the group, prerequisites first"]
    B --> C{"All references known?"}
    C -->|"no"| X1["Error: reference named"]
    C -->|"yes"| D["Leave out the done tickets"]
    D --> E["Plan every ticket without a plan"]
    E --> F["Person reads the plans"]
    F --> G["hscaffold ticket approve refs"]
    G --> H{"Plan passes its check?"}
    H -->|"no"| X2["Plan named, not approved"]
    H -->|"yes"| I["Plans approved"]
    I --> J["hscaffold ticket run refs"]
    J --> K{"Ticket may start?"}
    K -->|"prerequisite not done"| L["Hold with the reason"]
    K -->|"file or area held"| L
    K -->|"machine over its limits"| L
    K -->|"yes"| M["Start the ticket in the main checkout"]
    K -->|"yes, only mergeable files shared"| P["Start it in its own worktree"]
    L --> N["Wait for a ticket to finish"]
    N --> K
    M --> O{"Tickets left?"}
    P --> O
    O -->|"yes"| K
    O -->|"no"| Z["Group finished"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Lead as Team lead
    participant HS as hscaffold
    participant EN as Engine
    participant PM as Project-management adapter
    Lead->>HS: ticket plan E1.1
    HS->>EN: resolve the group
    EN->>PM: read the issue references
    EN->>EN: plan each ticket
    Lead->>HS: ticket approve E1.1
    HS->>EN: approve the plans that pass
    Lead->>HS: ticket run E1.1
    loop until the group is finished
        EN->>EN: start rule, start what may start
        EN-->>Lead: report every two minutes
    end
```

## ☑️ Acceptance criteria

1. Given a sample roadmap and a group of five tickets with two on the same source file, when the group runs, then the two are never running together.
2. Given a ticket whose prerequisite is not done, when the group runs, then it is held with the prerequisite named, and starts when the prerequisite is done.
3. Given a done ticket in the group, when the group is planned and run, then it is skipped.
4. Given the same references, when the commands run again, then no plan is written and no ticket is started twice.
5. Given a group of tickets, when `hscaffold ticket approve <refs>` runs, then only plans that pass their check are approved, after the person confirms.
6. Given two tickets of the group that share only `pyproject.toml`, when the group runs, then both run at once, the second in its own worktree, each ends in its own commit and pull request, and once both are merged `pyproject.toml` holds the lines of both.

## 🎚️ Non-functional notes

- The machine is never saturated: limits on agents, CPU and memory are shared by every running ticket.
- A group of a phase can hold dozens of tickets: the plan step starts them in batches within `orchestrator.max-agents` (Proposed).
- Issue references work only with a project-management adapter that has them.

## 📝 Related use cases

- Single ticket: [UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- Flow: [FL-F5-03](../../../02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md)
- Several machines: [UC-F9-04](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md)

## ❓ Open questions

None.

---

⬅️ [UC-F5-08 Finish a ticket with one commit and its pull request](uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md) · ⬆️ [Up](README.md) · ➡️ [UC-F5-10 Follow the progress of the runs](uc-f5-10-follow-the-progress-of-the-runs.md)
