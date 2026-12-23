🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F6-01 A ticket from Backlog to Done

# 🔀 FL-F6-01 A ticket from Backlog to Done

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The life of one ticket's card from Backlog to Done: it waits while a prerequisite is open, becomes Ready, is planned, runs, waits in review with its pull request, and is Done and closed when the host merges it. Each move is made by the ticket commands, and the epic and phase follow.

## 👤 Personas

[U01 Team lead](../../../01-users/personas/u01-team-lead.md), [U02 Developer](../../../01-users/personas/u02-developer.md), [U05 Product owner](../../../01-users/personas/u05-product-owner.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Card created in Backlog"] --> B{"Every prerequisite Done?"}
    B -->|"No"| A
    B -->|"Yes"| C["Ready"]
    C --> D["Plan written: Planned"]
    D -->|"Plan not approved"| D1["Stays Planned"]
    D --> E["Run starts: Running"]
    E -->|"Run stopped or checks fail"| E1["Stays Running, resume later"]
    E --> F["Code committed, pull request open: In review"]
    F -->|"A check fails or the person asks changes"| F1["Back to Running after the fix"]
    F1 --> F
    F --> G["Host merges the pull request: Done"]
    G --> H["Close the item, then done epics, phases and milestones"]
    G -.->|"Tool unreachable at any move"| X["Move reported, kept pending, board sync repairs it"]
    H --> I["Dependants are re-evaluated: Backlog to Ready"]
    I --> B
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant T as Ticket commands
    participant E as Engine
    participant A as Project-management adapter
    participant G as Git host adapter
    T->>E: prerequisites are done
    E->>A: move to Ready
    P->>T: ticket plan
    T->>E: plan written
    E->>A: move to Planned
    P->>T: ticket run
    T->>E: run starts
    E->>A: move to Running
    T->>G: push with automerge pull request
    G-->>E: pull request open
    E->>A: move to In review
    G-->>E: pull request merged
    E->>A: move to Done and close
    E->>A: move the epic and phase, and Ready for dependants
```

## 👣 Steps

1. **Backlog.** The card is created by [UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) with a prerequisite open ([BR-F6-05](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md)).
2. **Ready.** Every prerequisite of the ticket graph is Done. The start rule still decides whether it may start now ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [BR-F9-04](../../../02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md)).
3. **Planned.** The plan is written, pending approval ([UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)). A person claims it at this point or earlier, and the claim shows as the item's assignee ([UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)).
4. **Running.** The approved plan runs ([UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)).
5. **In review.** The ticket is committed once and its pull request is open with the automerge label ([UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md), [UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)).
6. **Done.** The host merged the pull request. The item is closed, then each epic and phase whose items are all closed, then each milestone left with none open.
7. **Every move** goes through [UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md), maps the state to the tool's own column ([BR-F6-06](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)), and changes no tracked file ([BR-F6-02](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)).
8. **The person sees it** with [UC-F6-03](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md), and several people see everyone's through [UC-F9-07](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md).

## 🚨 Errors

- **The tool is down at a move.** The run continues, the move is reported and kept pending, and the next move or `hscaffold board sync` makes it. No state is lost, because the columns are recomputed from the repository.
- **A column named in `harness.yaml` does not exist on the tool.** The move is not made, and `hscaffold doctor` names the state and column.
- **The board and the repository disagree** (a card moved by hand). `sync` restores the column the repository gives.
- **The host closed no issue on merge.** The engine closes it, since a merge by the automation's own token may close none.
- **A ticket is merged but a prerequisite was not** (a graph changed). The card is Done, and `sync` reports the inconsistency without reopening it (Proposed).
- **Plain Git or no tool.** No card exists. The states are still computed from the files and shown by [UC-F6-03](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [FL-F6-02 Release a version](fl-f6-02-release-a-version.md)
