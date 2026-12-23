🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F5-02 Run a ticket

# 🔀 FL-F5-02 Run a ticket

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

From an approved plan to a ticket waiting for the person's push approval and then merged by the host: waves, integration, done check, review, documents, the person's review, one commit and its pull request.

## 👤 Personas

- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Plan approved, workflow pack read"] --> B{"Gate passes?"}
    B -->|"no"| X1["Error: plan, start rule, assignee or paths"]
    B -->|"yes"| C["Run the waves"]
    C --> D{"Wave integrated?"}
    D -->|"conflict"| E["Integrator resolves it"]
    E --> D
    D -->|"task fails twice"| X2["Stop: person told, journal kept"]
    D -->|"yes, last wave"| F["Done check"]
    F --> G{"Pass?"}
    G -->|"no, rounds left"| H["Send failures to their owners"]
    H --> F
    G -->|"no, none left"| X3["Stop: person decides"]
    G -->|"yes"| I["Review, one reviewer per lens of the pack"]
    I --> J{"Blocking findings?"}
    J -->|"yes, rounds left"| H
    J -->|"yes, none left"| X3
    J -->|"no"| K["Write EXPLAIN, IMPLEMENTATION and REVIEW"]
    K --> L["Stop: Push awaiting code review"]
    L --> M{"Person approves the push?"}
    M -->|"no"| L
    M -->|"yes"| N["Checks again, one commit, pull request"]
    N --> O["Ticket finished"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Dev as Developer
    participant EN as Engine
    participant AI as AI tool adapter
    participant GH as Git host adapter
    Dev->>EN: ticket run T1.01
    EN->>EN: gate: plan approved, start rule, verified assignee
    loop each wave
        EN->>AI: workers in worktrees
        AI-->>EN: hand-offs
        EN->>EN: integrate
    end
    EN->>EN: done check
    EN->>AI: reviewers (one per lens), then explainer
    EN-->>Dev: Push awaiting code review
    Dev->>Dev: review the code, approve the push
    Dev->>EN: ticket run T1.01
    EN->>EN: checks, one commit
    EN->>GH: push and open the pull request
    GH-->>Dev: pull request address
```

## 👣 Steps

1. Pass the gate: the plan is approved, the start rule holds and the assignee is verified ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [BR-F5-11](../../../02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)). The steps that follow are those of the ticket's workflow pack, `default` unless the person chose another ([UC-F5-12](../../../02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md)), and no pack removes a control of the person ([BR-F5-12](../../../02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)).
2. Run the waves: [UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md).
3. Run the done check: [UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md).
4. Review, with the lenses of the pack: [UC-F5-06](../../../02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md).
5. Stop for the code review and wait for the approval: [UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md).
6. Finish with one commit and its pull request: [UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md).
7. At any stop, run again to continue: [UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md).

## 🚨 Errors

- A gate failure, a missing or foreign assignee included, stops before any agent starts.
- A task that fails twice stops the run, keeping the integrated tasks.
- Failures left after two fix rounds stop the run for the person.
- A push that fails keeps the commit, and the next run publishes it.
- Every stop leaves no worktree or temporary file ([BR-F5-04](../../../02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)).

## ❓ Open questions

- Cost limits of a run: [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md).

---

⬅️ [FL-F5-01 Plan a ticket](fl-f5-01-plan-a-ticket.md) · ⬆️ [Up](README.md) · ➡️ [FL-F5-03 Run a group of tickets](fl-f5-03-run-a-group-of-tickets.md)
