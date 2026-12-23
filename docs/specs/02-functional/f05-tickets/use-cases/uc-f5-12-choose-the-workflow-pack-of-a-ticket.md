🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F5-12 Choose the workflow pack of a ticket

# 📝 UC-F5-12 Choose the workflow pack of a ticket

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A person picks the workflow pack a ticket goes through: `default` unless they choose, `quick` for a small ticket, `thorough` for a risky one. The ticket's size proposes a pack, and the person confirms.

## 👤 Personas

- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)

## 🎯 Goal

A small ticket does not pay for the full flow, and a risky one gets more review, without changing what protects the person ([BR-F5-12](../../../02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)).

## ⚡ Trigger

`hscaffold ticket plan <ID> --workflow <pack>` (Proposed), or the pack proposed when the ticket is planned.

## ⏰ Frequency

Once per ticket, at its first plan, and again when the person changes their mind before the plan is approved.

## 🛫 Preconditions

- `TICKET.md` exists and passes its check ([UC-F5-01](../../../02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)).
- The packs `default`, `quick` and `thorough` are installed, and the pin of the project allows them ([UC-F3-08](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md)).

## 🛬 Postconditions

- Success: the plan records the pack and its version, and the run follows the pack's steps.
- Failure: nothing changes, and the ticket keeps the pack it had, `default` when none.

## 👣 Main flow

1. The developer types `hscaffold ticket plan T2.07`, with no pack named.
2. The engine reads the ticket's size from the roadmap row and proposes a pack: `quick` for a small ticket, `thorough` for a risky one, `default` otherwise (Proposed thresholds).
3. The engine asks, with the options and the recommended one first: "T2.07 is small. Plan it with `quick`? (recommended) / `default`".
4. The developer confirms `quick`.
5. The engine plans the ticket with the steps of the pack ([UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)) and writes the pack's name and version in `PLAN.md`.

## 🛤️ Alternative flows

1. At step 1, the developer names the pack: the engine asks nothing and uses it.
2. At step 3, there is no terminal: the engine uses the pack already set for the ticket, or `default`, and prints the proposal as a warning. The behaviour is today's.
3. At step 3, the project sets `orchestrator.workflow` (Proposed): that pin is the default instead of `default`.
4. The developer changes the pack of a plan awaiting approval with `--workflow` and `--replace`. The plan is written again and awaits approval.

## 🚨 Error flows

1. The named pack is not installed or fails `hscaffold workflow check` (step 1): the engine names the pack and the problem and plans nothing.
2. The pack's `engine` range does not include the running engine (step 5): the engine refuses that pack, and proposes `default`.
3. The plan is already approved (step 4 of the alternatives): the engine refuses to replace it ([UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)).

## 📏 Business rules

- [📏 BR-F5-12](../../../02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
- [📏 BR-F5-13](../../../02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)
- [📏 BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)

## 🗃️ Entities

- [🗃️ E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [🗃️ E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)

## 🎛️ Commands and configuration

- `hscaffold ticket plan <ID> [--workflow <pack>]` (Proposed option).
- `harness.yaml`: `orchestrator.workflow` (the pinned pack, default `default`, Proposed).

## 📁 Files written

- `docs/tickets/<ID>/PLAN.md`: the pack's name and version.

## 🪛 Adapters involved

- None to choose the pack. The AI coding tool adapter runs the steps afterwards ([T5](../../../03-technical/t05-ai-coding-tool-adapters/README.md)).

## 🤖 AI involvement

- None. The size is read from the roadmap, and the person chooses. An agent never changes the pack of a ticket.

## 🖥️ Terminal screens

- [🖥️ S-F5-02](../../../02-functional/f05-tickets/screens/s-f5-02-plan-view.md): the plan view names the pack.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["hscaffold ticket plan ID"] --> B{"Pack named?"}
    B -->|"yes"| C{"Pack installed and valid?"}
    C -->|"no"| E1["Error: pack and problem named, nothing planned"]
    C -->|"yes"| G["Plan with the pack"]
    B -->|"no"| D["Read the ticket size, propose a pack"]
    D --> F{"A terminal to ask?"}
    F -->|"no"| W["Warning: use the set pack or default"]
    W --> G
    F -->|"yes"| H["Ask, recommended option first"]
    H --> G
    G --> I["Write PLAN.md with the pack and its version"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Dev as Developer
    participant HS as hscaffold
    participant EN as Engine
    Dev->>HS: ticket plan T2.07
    HS->>EN: plan ticket
    EN->>EN: read the size, propose quick
    EN-->>Dev: Plan it with quick? (recommended) or default
    Dev->>EN: quick
    EN->>EN: check the pack, plan with its steps
    EN-->>HS: plan view naming the pack
    HS-->>Dev: plan view and the next step
```

## ☑️ Acceptance criteria

1. Given a project that says nothing about workflows, when a ticket is planned, then the pack is `default` and the plan is the one of today.
2. Given a small ticket and a terminal, when the ticket is planned, then the person is asked, with `quick` first, and the answer is the pack of the plan.
3. Given no terminal, when the ticket is planned, then the pack is the one already set or `default`, and a warning shows the proposal.
4. Given a pack that holds a model name, when `--workflow` names it, then the command stops, names the word and writes no plan.
5. Given any pack, when the plan is written, then the approval of the plan and the person's code review are still required.

## 🎚️ Non-functional notes

- Choosing a pack costs no AI call.
- The `quick` pack keeps the tests, the checks, the plan approval and the code review ([BR-F5-12](../../../02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)).

## 📝 Related use cases

- Before: [UC-F5-01](../../../02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)
- After: [UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- Packs updated apart from the engine: [UC-F3-08](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md)

## ❓ Open questions

None.

---

⬅️ [UC-F5-11 Resume a stopped run](uc-f5-11-resume-a-stopped-run.md) · ⬆️ [Up](README.md)
