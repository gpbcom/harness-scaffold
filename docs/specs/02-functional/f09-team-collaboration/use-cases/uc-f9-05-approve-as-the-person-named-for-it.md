🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F9-05 Approve as the person named for it

# 📝 UC-F9-05 Approve as the person named for it

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A person approves a plan, a push or a release, and the engine accepts the approval only from a person named for it, and records who gave it and when.

## 👤 Personas

[U01 Team lead](../../../01-users/personas/u01-team-lead.md), [U05 Product owner](../../../01-users/personas/u05-product-owner.md), [U02 Developer](../../../01-users/personas/u02-developer.md).

## 🎯 Goal

The approval is valid, visible in the ticket's files with its author, and never given by an agent ([BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md), [BR-F9-03](../../../02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md)).

## ⚡ Trigger

`hscaffold ticket approve <ID>`, or the person's edit of the `Plan` or `Push` line of `PLAN.md` ([UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md), [UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)), or the `release` approval ([UC-F6-06](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md)).

## ⏰ Frequency

Once per plan, once per push, once per release. A few times a day on an active project.

## 🛫 Preconditions

- The thing to approve exists and awaits approval.
- The person is in `team.people`, active, and their credential works.
- `team.approvers` names a role for this kind of approval.

## 🛬 Postconditions

- **Success:** the line says approved, the approval record is written with the person, role and time ([E-F9-04](../../../02-functional/f09-team-collaboration/data/e-f9-04-approval.md)), and `PROGRESS.md` shows the event.
- **Failure:** the ticket does not move, and the message names who may approve.

## 👣 Main flow

1. The lead reads the plan and types `hscaffold ticket approve T6.09`.
2. `hscaffold` finds the lead from their credential through the adapter ([REQ-T03-07](../../../03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)).
3. The engine looks up their roles in `team.people`.
4. It checks that one of them is in `team.approvers.plan`.
5. It checks the plan's hash still matches what was shown.
6. It writes `**Plan:** 🟢 Approved` and the approval record, with the person, role, account and time.
7. It adds the event to `PROGRESS.md` and moves the card, through the adapter ([UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)).
8. It prints `plan approved by ana (lead)`.

## 🛤️ Alternative flows

- **1a. A hand-written line.** The person edits `PLAN.md` themselves. The next `ticket run` reads the line, finds the identity of the machine and checks it as in steps 2 to 5. An unrecorded approval is recorded then, with the same checks.
- **1b. A group.** `hscaffold ticket approve <refs>` approves each plan the person may approve and lists the ones they may not ([UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)).
- **1c. A release.** The kind is `release`, the subject is the version, and the roles are `team.approvers.release`.
- **2a. A host with no account lookup.** The identity is the Git user, and the record says so.

## 🚨 Error flows

- **4a. No role that may approve.** Refused. The message lists the roles and the people who hold them.
- **5a. The plan changed after it was shown.** Refused: the approval would not cover what is run.
- **2b. The credential is missing or refused.** Refused, with `hscaffold credentials set`.
- **1d. An agent tries.** Refused by the guard, and logged ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
- **6a. The record cannot be written.** The line is not changed, so the ticket does not move.

## 📏 Business rules

[BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md), [BR-F9-03](../../../02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md), [BR-F5-01](../../../02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [BR-F5-07](../../../02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md).

## 🗃️ Entities

[E-F9-04](../../../02-functional/f09-team-collaboration/data/e-f9-04-approval.md), [E-F9-01](../../../02-functional/f09-team-collaboration/data/e-f9-01-person.md), [E-F9-02](../../../02-functional/f09-team-collaboration/data/e-f9-02-role.md), [E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md).

## 🎛️ Commands and configuration

- `hscaffold ticket approve <ID>|<refs>`.
- `harness.yaml`: `team.approvers.plan`, `team.approvers.push`, `team.approvers.release` (Proposed keys; `team.approvers` is named in [UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)), `team.people`.

## 📁 Files written

`docs/tickets/<ID>/PLAN.md` (the status line), `docs/tickets/<ID>/approvals.json` (Proposed), `docs/tickets/<ID>/PROGRESS.md` (the event).

## 🪛 Adapters involved

Git host adapter (the person behind the account); project-management adapter (move the card).

## 🤖 AI involvement

An agent may summarise the plan for the approver. It never writes an approval line, never runs `ticket approve` and never edits a record ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 🖥️ Terminal screens

None: the command prints one line. The people table is [S-F9-01](../../../02-functional/f09-team-collaboration/screens/s-f9-01-who-works-on-what.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["ticket approve ID"] --> B{"Credential works?"}
    B -->|"no"| X1["Error: credential missing"]
    B -->|"yes"| C["Find the person"]
    C --> D{"Person in the team?"}
    D -->|"no"| X2["Error: not in the team"]
    D -->|"yes"| E{"Role named for this kind?"}
    E -->|"no"| X3["Error: refused, lists who may"]
    E -->|"yes"| F{"Hash matches what was shown?"}
    F -->|"no"| X4["Error: plan changed"]
    F -->|"yes"| G["Write line and record"]
    G --> H{"Record written?"}
    H -->|"no"| X5["Error: ticket does not move"]
    H -->|"yes"| I["Event in PROGRESS and card moved"]
    A -->|"hand-written line"| J["Alternative: check at next run"]
    J --> C
    A -->|"agent"| X6["Error: refused by the guard"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Lead
    participant HS as hscaffold
    participant EN as Engine
    participant GH as Git host adapter
    participant PM as Project-management adapter
    Lead->>HS: ticket approve T6.09
    HS->>GH: who is this account
    GH-->>EN: ana
    EN->>EN: ana holds lead, plan is approved by lead
    EN->>EN: write line, record and event
    EN->>PM: move card to Running
    EN-->>HS: approved
    HS-->>Lead: plan approved by ana
```

## ☑️ Acceptance criteria

1. Given Ben holds only `developer`, when he approves a plan, then it is refused, the ticket does not move and the roles that may are listed.
2. Given Ana holds `lead`, when she approves, then the record holds `ana`, `lead` and the time, and `PROGRESS.md` shows the event.
3. Given an approval line written by hand by Ben, when the next run starts, then it is refused.
4. Given the plan changed after it was shown, when it is approved, then it is refused.
5. Given a release, when the approval is given, then the role is one of `team.approvers.release`.
6. Given an agent calls `ticket approve`, then the guard refuses it.

## 🎚️ Non-functional notes

- The check is local after one account lookup; under a second.
- An approval is never rewritten, and the record is committed with the ticket's files.
- The refusal message names people, never tokens.

## 📝 Related use cases

[UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md), [UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md), [UC-F6-06](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md), [UC-F9-01](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md).

## ❓ Open questions

None.

---

⬅️ [UC-F9-04 Run tickets from several machines at once](uc-f9-04-run-tickets-from-several-machines-at-once.md) · ⬆️ [Up](README.md) · ➡️ [UC-F9-06 Hand a ticket over to another person](uc-f9-06-hand-a-ticket-over-to-another-person.md)
