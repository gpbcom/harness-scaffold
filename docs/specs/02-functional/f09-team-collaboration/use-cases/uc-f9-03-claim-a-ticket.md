🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F9-03 Claim a ticket

# 📝 UC-F9-03 Claim a ticket

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A person claims a ticket, so that the claim is written on its board item and everyone sees who works on it.

## 👤 Personas

[U02 Developer](../../../01-users/personas/u02-developer.md), [U01 Team lead](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

The ticket's item names the person, and no one else can claim or run it ([BR-F9-01](../../../02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md)).

## ⚡ Trigger

`hscaffold ticket claim <ID>` (Proposed). `hscaffold ticket plan <ID>` and `hscaffold ticket run <ID>` claim the ticket first, before the plan or the run starts, when it has no claimant. The claim shows "T3.04 will be assigned to you (@login)" and waits for the person to confirm, before any agent starts ([BR-F5-11](../../../02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [D44](../../../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).

## ⏰ Frequency

Once per ticket, a few times a day per person on an active project.

## 🛫 Preconditions

- The person's account is verified: the host's own credential, or a handle they stated once with `hscaffold whoami --set <handle>` (Proposed). It is never read from `git config` ([BR-F5-11](../../../02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).
- The person is in `team.people` and active, and `team.me` is set ([UC-F9-02](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md)).
- The ticket exists in the roadmap and its board item exists ([UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)).
- The ticket is not Done.

## 🛬 Postconditions

- **Success:** the item's assignee is the person, a claim record exists ([E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md)), and the cache is updated.
- **Failure:** the item is unchanged and the command exits non-zero, naming the holder when there is one.

## 👣 Main flow

1. The person types `hscaffold ticket claim T6.09`.
2. `hscaffold` finds the person from the verified account of the credential and `team.me`, never from `git config`, and shows who the ticket will be assigned to. The person confirms.
3. The engine reads the item through the project-management adapter, never from the cache alone.
4. It finds no assignee.
5. It checks the start rule is not already refusing the ticket for someone else's overlap ([BR-F9-04](../../../02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md)), and says so as a warning only.
6. It writes the assignee and a comment with the time, through the adapter.
7. It reads the item back, to catch a claim written at the same moment by another person.
8. It prints `T6.09 claimed by ana` and the next command: `hscaffold ticket plan T6.09`.

## 🛤️ Alternative flows

- **1a. A group.** `hscaffold ticket claim T6.09 T6.10` or an epic claims each ticket that is free, and reports the ones it left ([UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)).
- **4a. The person already holds it.** Nothing is written and the command exits zero.
- **4b. The claimant is released by time.** The old claim is released first ([BR-F9-07](../../../02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md)), then the new one is written.

## 🚨 Error flows

- **3a. The item has a claimant.** The command shows the claim conflict screen ([S-F9-02](../../../02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md)) and exits non-zero.
- **3b. The tool is unreachable.** The command stops with the reason. It never claims by guess, because a second person could do the same.
- **3c. The tool has no assignee field, or there is no tool.** The assignee is written in the ticket's `TICKET.md` (`**Assignee:** @login`) and on the files-only board, instead of refusing ([BR-F5-11](../../../02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).
- **2b. The account cannot be verified.** The command asks the person to state who they are once, with `hscaffold whoami --set <handle>` (Proposed), and writes nothing until they do.
- **7a. Two people claimed at once.** The item's assignee shows the other person: the command prints the conflict screen, and its own write is undone.
- **1b. The ticket is Done.** Refused: nothing is left to claim.
- **2a. The person is not in the team or has left.** Refused, with the way to ask the lead ([UC-F9-01](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md)).

## 📏 Business rules

[BR-F5-11](../../../02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [BR-F9-01](../../../02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [BR-F9-04](../../../02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), [BR-F9-07](../../../02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md).

## 🗃️ Entities

[E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md), [E-F9-01](../../../02-functional/f09-team-collaboration/data/e-f9-01-person.md), [E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md).

## 🎛️ Commands and configuration

- `hscaffold ticket claim <ID>|<refs>`, `hscaffold ticket release <ID>` (Proposed).
- `harness.yaml`: `project-management.tool`, `team.claim-idle-days` (Proposed), `team.people`.

## 📁 Files written

The board cache (`.git/hscaffold/board-items.json`, Proposed). On the tool, the assignee and a comment. No tracked file.

## 🪛 Adapters involved

The project-management adapter (read an item, set its assignee, comment, [REQ-T04-07](../../../03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)); the Git host adapter, to find the person from the account ([REQ-T03-07](../../../03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)).

## 🤖 AI involvement

An agent never claims a ticket for a person. A claim is written under the person's own credential, run by them ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 🖥️ Terminal screens

[S-F9-02](../../../02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md) on a conflict.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["ticket claim ID"] --> B{"Person in the team?"}
    B -->|"no"| X1["Error: not in the team"]
    B -->|"yes"| C{"Ticket done?"}
    C -->|"yes"| X2["Error: nothing to claim"]
    C -->|"no"| D{"Tool reachable?"}
    D -->|"no"| X3["Error: tool unreachable"]
    D -->|"yes"| V{"Account verified and confirmed?"}
    V -->|"no"| X7["Stop: ask for whoami set, never git config"]
    V -->|"yes"| E{"Tool has assignees?"}
    E -->|"no"| W["Write the assignee in TICKET.md"]
    W --> K
    E -->|"yes"| F{"Item has a claimant?"}
    F -->|"the person"| G["Alternative: nothing to do"]
    F -->|"another, idle"| H["Alternative: release it first"]
    H --> I
    F -->|"another"| X5["Conflict screen"]
    F -->|"no"| I["Write assignee and comment"]
    I --> J{"Read back is the person?"}
    J -->|"no"| X6["Error: claimed at once, undo"]
    J -->|"yes"| K["Print claimed and next command"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Ana
    participant HS as hscaffold
    participant EN as Engine
    participant PM as Project-management adapter
    Ana->>HS: ticket claim T6.09
    HS->>EN: claim T6.09 as ana, verified account
    EN-->>Ana: T6.09 will be assigned to you, confirm?
    Ana->>EN: confirm
    EN->>PM: read item T6.09
    PM-->>EN: no assignee
    EN->>PM: set assignee ana and comment
    EN->>PM: read item again
    PM-->>EN: assignee ana
    EN-->>HS: claimed
    HS-->>Ana: T6.09 claimed by ana
```

## ☑️ Acceptance criteria

1. Given a ticket with no claimant on a stand-in tool, when Ana claims it, then the item names Ana.
2. Given Ana holds it, when Ben claims it, then the command exits non-zero, names Ana, and the item is unchanged.
3. Given Ana holds it, when Ana claims it again, then nothing changes and the command exits zero.
4. Given a tool with no assignee field, when a claim is made, then the assignee is written in `TICKET.md` and the command succeeds.
7. Given an account that cannot be verified, when a claim is made, then nothing is written until the person states who they are, and `git config` is never read.
8. Given a ticket with no claimant, when it is planned, then the claim is confirmed by the person before the planner starts.
5. Given the tool is unreachable, when a claim is made, then nothing is written and the reason is printed.
6. Given the same commands on Windows, macOS and Linux, then the outcomes are identical.

## 🎚️ Non-functional notes

- The claim is read back to settle a race: the tool's own write order decides.
- Two calls to the tool at most, plus one read-back.
- The conflict message prints no email, only the person's name and id.

## 📝 Related use cases

[UC-F9-06](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md) (hand over), [UC-F9-04](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md) (run from several machines), [UC-F5-01](../../../02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) (open a ticket), [UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md).

## ❓ Open questions

None.

---

⬅️ [UC-F9-02 Join a project already on the harness](uc-f9-02-join-a-project-already-on-the-harness.md) · ⬆️ [Up](README.md) · ➡️ [UC-F9-04 Run tickets from several machines at once](uc-f9-04-run-tickets-from-several-machines-at-once.md)
