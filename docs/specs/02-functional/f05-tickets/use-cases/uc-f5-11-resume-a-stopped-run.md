🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F5-11 Resume a stopped run

# 📝 UC-F5-11 Resume a stopped run

**Status:** ✅ specified

## 📑 Summary

A run that stopped, was killed or ended on a failure is started again with the same command: tasks already integrated are not redone and the run starts from the first wave with work left.

## 👤 Personas

- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)

## 🎯 Goal

A stop in wave 3 never pays again for waves 1 and 2.

## ⚡ Trigger

`hscaffold ticket run <ID>` on a ticket with a journal.

## ⏰ Frequency

After every stop, kill, reboot or approved plan change.

## 🛫 Preconditions

- A journal exists for the ticket ([E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)).
- The plan is still approved and unchanged.

## 🛬 Postconditions

- The run continues, the skipped tasks appear in no timing, and no task is integrated twice.

## 👣 Main flow

1. The developer types `hscaffold ticket run T1.01` again.
2. The engine runs the gate and reads the journal.
3. It lists the tasks integrated and skips them.
4. It removes the worktrees and clean trees whose process is gone, before making its own.
5. It starts from the first wave with work left, and if the last review left blocking findings, it starts in confirm-only mode ([UC-F5-06](../../../02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)).
6. It continues as in [UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md).

## 🛤️ Alternative flows

1. A hand-off patch was saved but not integrated: it is integrated first, if its base still applies, and otherwise its task is run again.
2. The ticket is complete and committed: the run says the ticket is finished and does nothing ([UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)).
3. The person changed a task's brief: the plan returns to awaiting approval and the person approves first ([UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)), then only the tasks whose material fields changed run again ([REQ-T06-30](../../../03-technical/t06-orchestrator/requirements/req-t06-30-only-a-material-change-of-an-approved-task-runs-it-again.md)).

## 🚨 Error flows

1. The journal is unreadable: the engine rebuilds the list of integrated tasks from the Git directory's records, or stops and says which file to restore.
2. The plan changed since the journal: the run refuses and names the changed task.
3. A worktree is still in use by a live process: it is kept and the run waits or stops, naming the process.
4. The ticket is done or finished: the run refuses, even with `--force` ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)).

## 📏 Business rules

- [📏 BR-F5-01](../../../02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)
- [📏 BR-F5-04](../../../02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)
- [📏 BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)

## 🗃️ Entities

- [🗃️ E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)
- [🗃️ E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)
- [🗃️ E-F5-04](../../../02-functional/f05-tickets/data/e-f5-04-hand-off.md)

## 🎛️ Commands and configuration

- `hscaffold ticket run <ID>`, `hscaffold ticket status <ID>` (which tasks are integrated).

## 📁 Files written

- The journal ([E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)) and `docs/tickets/<ID>/PROGRESS.md`: a `Resumed` event.
- No file is written for a task skipped.

## 🪛 Adapters involved

- AI coding tool adapter: only for the tasks left.

## 🤖 AI involvement

- None for the skipped tasks. The agents of the tasks left start from the ticket's uncommitted work.

## 🖥️ Terminal screens

- [🖥️ S-F5-01](../../../02-functional/f05-tickets/screens/s-f5-01-progress-report.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["hscaffold ticket run ID again"] --> B{"Journal readable?"}
    B -->|"no"| X1["Error: restore or rebuild the journal"]
    B -->|"yes"| C{"Ticket done or finished?"}
    C -->|"yes"| X2["Refused, nothing to do"]
    C -->|"no"| D{"Plan unchanged since the journal?"}
    D -->|"no"| X3["Error: approve the change first"]
    D -->|"yes"| E["List the integrated tasks"]
    E --> F["Remove leftover worktrees of dead processes"]
    F --> G{"Hand-off saved but not integrated?"}
    G -->|"yes"| H["Integrate it, or run its task again"]
    G -->|"no"| I["First wave with work left"]
    H --> I
    I --> J["Continue the run"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Dev as Developer
    participant HS as hscaffold
    participant EN as Engine
    Dev->>HS: ticket run T1.01
    HS->>EN: resume
    EN->>EN: read the journal and the plan
    EN->>EN: list integrated tasks, remove leftovers
    EN->>EN: find the first wave with work left
    EN-->>HS: run continues
    HS-->>Dev: progress reports, no step for the skipped tasks
```

## ☑️ Acceptance criteria

1. Given a ticket stopped in wave 2, when the run is started again, then wave 1 is not redone and the timings show no step for its tasks.
2. Given a run killed with `Ctrl+C`, when it is started again, then the worktrees of the dead run are removed and the integrated tasks are kept.
3. Given a plan changed after the journal, when the run is started again, then it refuses until the person approves the change.
4. Given a finished ticket, when the run is started again, then nothing changes.
5. Given a stop on blocking findings, when the run is started again, then the review is confirm-only on them.

## 🎚️ Non-functional notes

- The journal is written as the run goes, so a power cut loses at most the task being integrated.
- The same on Windows, macOS and Linux, including a stop by `Ctrl+C` or `Ctrl+Break`.

## 📝 Related use cases

- Continues: [UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- Approval after a change: [UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)

## ❓ Open questions

None.

---

⬅️ [UC-F5-10 Follow the progress of the runs](uc-f5-10-follow-the-progress-of-the-runs.md) · ⬆️ [Up](README.md) · ➡️ [UC-F5-12 Choose the workflow pack of a ticket](uc-f5-12-choose-the-workflow-pack-of-a-ticket.md)
