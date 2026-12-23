🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F5-07 Review the code and approve the push

# 📝 UC-F5-07 Review the code and approve the push

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A completed ticket stops, uncommitted, for the person to review the code. The person approves the push by changing a status line, and only then does the next run commit.

## 👤 Personas

- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)

## 🎯 Goal

The person answers for what reaches the development branch, after seeing the code on their own machine.

## ⚡ Trigger

The run that completes a ticket writes `**Push:** 🟡 Awaiting code review` and stops.

## ⏰ Frequency

Once per ticket, after its review.

## 🛫 Preconditions

- Checks pass, the review is approved and `EXPLAIN.md`, `IMPLEMENTATION.md` and `REVIEW.md` are written ([UC-F5-06](../../../02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)).

## 🛬 Postconditions

- Waiting: nothing is committed or pushed, and the status line says `🟡 Awaiting code review`.
- Approved: the line says `**Push:** 🟢 Approved` and the next run finishes the ticket ([UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)).

## 👣 Main flow

1. The run ends with `**Push:** 🟡 Awaiting code review` under the plan line of `PLAN.md`, and prints the three commands that help the person.
2. The person starts the review timer: `hscaffold ticket review <ID> --start` (Proposed).
3. The person reads the diff of this ticket's files only: `hscaffold ticket diff <ID>`, with `EXPLAIN.md` as the guide. They may change the code.
4. The person stops the timer: `hscaffold ticket review <ID> --end`. The time is kept for the efficiency report ([UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)).
5. The person sets the line to `**Push:** 🟢 Approved` and runs `hscaffold ticket run <ID>` again.

## 🛤️ Alternative flows

1. At step 3, the person changes the code: the next run runs every check again, since the code changed.
2. At step 5, the person finds a defect: they leave the line as it is and run `hscaffold ticket plan <ID> --replace` or ask for a fix round (Proposed).
3. An approval written before every task is integrated does not count: the run does the work and stops for the review again.

## 🚨 Error flows

1. An agent writes the approval (step 5): the engine refuses it and logs the attempt ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
2. The approver is not one of the people named (step 5): the approval is refused ([BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)).
3. The run is started while the line says awaiting: it exits non-zero, commits nothing and says which line to change.
4. The diff shows a file the ticket does not own: the person reports it and the engine does not commit it ([BR-F5-05](../../../02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)).

## 📏 Business rules

- [📏 BR-F5-07](../../../02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
- [📏 BR-F5-05](../../../02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)
- [📏 BR-F9-03](../../../02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md)

## 🗃️ Entities

- [🗃️ E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)
- [🗃️ E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)

## 🎛️ Commands and configuration

- `hscaffold ticket diff <ID>`, `hscaffold ticket review <ID> --start|--end` (Proposed), `hscaffold ticket run <ID>`.
- `harness.yaml`: `team.approvers` (Proposed).

## 📁 Files written

- `docs/tickets/<ID>/PLAN.md`: the `Push` line.
- `docs/tickets/<ID>/PROGRESS.md`: the review time and the approval event.

## 🪛 Adapters involved

- None: the review is local and nothing leaves the machine.

## 🤖 AI involvement

- No agent approves, and none runs the review timer on its own.
- `EXPLAIN.md`, written by an agent, is the guide the person reads.

## 🖥️ Terminal screens

- [🖥️ S-F5-02](../../../02-functional/f05-tickets/screens/s-f5-02-plan-view.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Ticket complete"] --> B["Write Push awaiting code review"]
    B --> C["Stop: nothing committed or pushed"]
    C --> D["Person reads the diff of the ticket's files"]
    D --> E{"Code acceptable?"}
    E -->|"changes needed"| F["Person edits the code or asks for a fix"]
    F --> D
    E -->|"yes"| G["Person sets Push to Approved"]
    G --> H{"Written by a person, approver allowed?"}
    H -->|"no"| X1["Error: approval refused"]
    H -->|"yes"| I["hscaffold ticket run ID again"]
    I --> J["Finish the ticket"]
    B -->|"run again while awaiting"| X2["Error: nothing committed, line to change named"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Dev as Developer
    participant HS as hscaffold
    participant EN as Engine
    EN-->>Dev: Push awaiting code review
    Dev->>HS: ticket review T1.01 --start
    Dev->>HS: ticket diff T1.01
    HS-->>Dev: the ticket's own diff
    Dev->>HS: ticket review T1.01 --end
    Dev->>Dev: set Push to Approved
    Dev->>HS: ticket run T1.01
    HS->>EN: gate on the Push line
    EN-->>Dev: checks, then the one commit
```

## ☑️ Acceptance criteria

1. Given a ticket that is complete, when the run ends, then `git log` shows no new commit, nothing is pushed and `PLAN.md` says awaiting code review.
2. Given the line still says awaiting, when `hscaffold ticket run <ID>` runs, then it commits nothing and exits non-zero naming the line.
3. Given the person sets the line to Approved and changed one byte of the code, when the next run starts, then every check runs again.
4. Given the person sets the line to Approved and changed nothing, when the next run starts, then the last passing verdict is reused.
5. Given an approval written by an agent, when the gate reads it, then it is refused and logged.

## 🎚️ Non-functional notes

- The review time is timed so that the efficiency report shows the person's load.
- The review needs no network and no Git host.

## 📝 Related use cases

- Before: [UC-F5-06](../../../02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- After: [UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)
- Same gate for the plan: [UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)

## ❓ Open questions

None.

---

⬅️ [UC-F5-06 Review a ticket](uc-f5-06-review-a-ticket.md) · ⬆️ [Up](README.md) · ➡️ [UC-F5-08 Finish a ticket with one commit and its pull request](uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)
