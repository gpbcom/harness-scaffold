🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F5-03 Approve a plan

# 📝 UC-F5-03 Approve a plan

**Status:** ✅ specified

**Built:** ⬜ not yet: `hscaffold ticket show`.

## 📑 Summary

A person reads the plan and approves it by changing its status line. Nothing is built before this, and a plan changed afterwards needs a new approval.

## 👤 Personas

- [👤 U05 Product owner](../../../01-users/personas/u05-product-owner.md)
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)
- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)

## 🎯 Goal

The person's single gate: once the plan is approved, the graph runs to the end without supervision.

## ⚡ Trigger

The person edits `PLAN.md` to `**Plan:** 🟢 Approved`, or runs `hscaffold ticket approve <refs>` for a group.

## ⏰ Frequency

Once per plan, and again for each change to an approved plan.

## 🛫 Preconditions

- `PLAN.md` exists, awaiting approval, and passes `hscaffold ticket plan --check <ID>` (its view matches its json block).

## 🛬 Postconditions

- Approved: the status line is `**Plan:** 🟢 Approved` and the approval is an event in `PROGRESS.md`, with who and when ([F9](../../../02-functional/f09-team-collaboration/README.md)).
- Refused: the plan stays awaiting approval and the command says why.

## 👣 Main flow

1. The person reads the plan view: `hscaffold ticket show <ID>` ([S-F5-02](../../../02-functional/f05-tickets/screens/s-f5-02-plan-view.md)), or the file on the Git host.
2. The person judges the tasks, the files each owns and the waves.
3. The person changes the status line to `**Plan:** 🟢 Approved`.
4. The next `hscaffold ticket run <ID>` reads the line, checks that the json block still matches the plan that was shown, and starts ([UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)).
5. The engine writes the approval event to `PROGRESS.md` with the time and the approver.

## 🛤️ Alternative flows

1. At step 3, the group has many plans: the person runs `hscaffold ticket approve <refs>`, which approves every plan of the group that awaits approval and passes its check, in one go ([UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)). The command asks the person to confirm and cannot be run by an agent. It is never silent: it prints one line per ticket, and exits 1 when a plan is missing or failing, naming it.
2. At step 2, the person wants a change: they edit the plan or ask for a new one with `hscaffold ticket plan <ID> --replace`. The status goes back to awaiting approval.
3. At step 4, the ticket was stopped and its plan changed since (a fixer's plan change, or a re-plan): `hscaffold ticket approve <ref>` takes the changed plan of the stopped ticket, so that the next run resumes with it ([UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)).

## 🚨 Error flows

1. The plan's json block was edited after the view was rendered (step 4): `run` refuses, says the view is stale and asks for `hscaffold ticket plan <ID> --render` and a new approval.
2. An approved plan is changed (a task's brief or check): the approval is void, the line goes back to awaiting approval and the change is an event. A new file a fixer adds under its task's own folders is no such change ([E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)). Nor is a plan carried over from another harness, or a link whose page moved, when the plan means the same ([BR-F2-09](../../f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md)).
3. An agent writes the approval line: the engine refuses it, because approving is reserved to a person ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
4. The approver is not one of the people named for approvals (step 5): the approval is refused ([BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)).

## 📏 Business rules

- [📏 BR-F5-01](../../../02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)
- [📏 BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)
- [📏 BR-F9-03](../../../02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md)

## 🗃️ Entities

- [🗃️ E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)
- [🗃️ E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)

## 🎛️ Commands and configuration

- `hscaffold ticket show <ID>`, `hscaffold ticket approve <refs>`.
- `harness.yaml`: `team.approvers` (who may approve, see [F9](../../../02-functional/f09-team-collaboration/README.md)).

## 📁 Files written

- `docs/tickets/<ID>/PLAN.md`: the status line.
- `docs/tickets/<ID>/PROGRESS.md`: the approval event.

## 🪛 Adapters involved

- The project-management tool adapter moves the card when the module is on ([F6](../../../02-functional/f06-board-gitflow-and-release/README.md)). No AI tool is called.

## 🤖 AI involvement

- None may approve: the agent that wrote the plan cannot write the approval line or run `hscaffold ticket approve`.
- An agent may summarise the plan for the person when asked.

## 🖥️ Terminal screens

- [🖥️ S-F5-02](../../../02-functional/f05-tickets/screens/s-f5-02-plan-view.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Plan awaiting approval"] --> B["Person reads the plan view"]
    B --> C{"Plan acceptable?"}
    C -->|"no"| D["Edit or replace the plan"]
    D --> A
    C -->|"yes"| E["Person sets the line to Approved"]
    E --> F{"Written by a person?"}
    F -->|"an agent"| X1["Error: refused, reserved to a person"]
    F -->|"yes"| G{"Json block matches the shown plan?"}
    G -->|"no"| X2["Error: stale view, new approval needed"]
    G -->|"yes"| H{"Approver allowed?"}
    H -->|"no"| X3["Error: approver not named"]
    H -->|"yes"| I["Record the approval event"]
    I --> J["ticket run may start"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor PO as Product owner
    participant HS as hscaffold
    participant EN as Engine
    PO->>HS: ticket show T1.01
    HS-->>PO: plan view
    PO->>PO: set Plan line to Approved
    PO->>HS: ticket run T1.01
    HS->>EN: gate
    EN->>EN: read the line, compare the json block, check the approver
    EN->>EN: write the approval event
    EN-->>HS: gate passed
    HS-->>PO: the run starts
```

## ☑️ Acceptance criteria

1. Given a plan awaiting approval, when `hscaffold ticket run <ID>` runs, then it exits non-zero, builds nothing and says the plan is not approved.
2. Given a plan the person set to Approved and not changed, when `run` runs, then the gate passes and `PROGRESS.md` holds the approval event.
3. Given an approved plan whose json block changed, when `run` runs, then it refuses with the stale view and the plan returns to awaiting approval.
4. Given an agent session that edits the status line, when the next gate reads it, then the approval is refused and logged.
5. Given a group of three plans, two passing their check, when `hscaffold ticket approve <refs>` runs and the person confirms, then two plans are approved, the third is named with its failure, one line is printed per ticket and the exit code is 1.
6. Given a stopped ticket whose plan changed, when `hscaffold ticket approve <ref>` runs and the person confirms, then the changed plan is approved and the next run resumes with it.

## 🎚️ Non-functional notes

- The approval is a plain Markdown line, so it works on every Git host and can be reviewed in a pull request.
- The approval event holds the person's name from Git or the credential store, never a secret.

## 📝 Related use cases

- Before: [UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- After: [UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- Same gate for the push: [UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)

## ❓ Open questions

None.

---

⬅️ [UC-F5-02 Plan a ticket as a task graph](uc-f5-02-plan-a-ticket-as-a-task-graph.md) · ⬆️ [Up](README.md) · ➡️ [UC-F5-04 Run a ticket in waves](uc-f5-04-run-a-ticket-in-waves.md)
