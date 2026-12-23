🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F9-04 Run tickets from several machines at once

# 📝 UC-F9-04 Run tickets from several machines at once

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

Several people run tickets at the same time, each from their own clone, and the start rule reads everyone's open tickets and pull requests so that no two overlap.

## 👤 Personas

[U02 Developer](../../../01-users/personas/u02-developer.md), [U01 Team lead](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

Ben's ticket is refused when it would change what Ana's ticket changes, and starts when it does not, without Ben and Ana sharing a machine ([BR-F9-04](../../../02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md)).

## ⚡ Trigger

`hscaffold ticket run <ID>`, `hscaffold ticket plan <ID>` or `hscaffold ticket next` at the gate of a run ([UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)).

## ⏰ Frequency

At every start of a ticket: a few times a day per person.

## 🛫 Preconditions

- The person holds the claim of the ticket ([BR-F9-01](../../../02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md)).
- The ticket's plan is approved ([UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)).
- A project-management tool or a Git host is configured.

## 🛬 Postconditions

- **Success:** the ticket starts, and its areas and plan files are published where the others read them.
- **Failure:** the start is refused, names the other person, the ticket and the shared area or file, and nothing is built.

## 👣 Main flow

1. The person types `hscaffold ticket run T6.11`.
2. The engine runs the start rule of [BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) on the person's own clone.
3. It asks the project-management adapter for every item that is Planned, Running or In review, with its claimant.
4. It asks the Git host adapter for every open pull request, with its changed files.
5. For each other person's ticket, it reads the areas and plan files they published (see step 8) and the files of their pull request.
6. It compares them with this ticket's areas and plan files, the mergeable files left out ([D52](../../../06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)), and its prerequisites.
7. It finds no overlap and every prerequisite done.
8. It publishes this ticket's areas and plan files on its item, as a comment (Proposed), and the run starts.

## 🛤️ Alternative flows

- **3a. Plain Git, no tool.** Only the pull requests are read, and the line says that other people's local work is not visible.
- **6a. A prerequisite is another person's ticket.** The ticket waits, and the line names the person ([FL-F9-01](../../../02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md)).
- **7a. `--force`.** The person starts on their word. The problems are logged, and the other person's item gets a comment (Proposed).
- **8a. A group.** `hscaffold ticket next <refs>` returns only the tickets that the start rule allows across all people ([UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)).

## 🚨 Error flows

- **6b. Overlap with another person's open ticket.** The start is refused, naming the person, their ticket and the shared area or file.
- **3b. The tool or the host is unreachable.** The start is refused with the reason, never allowed by guess (Proposed).
- **5a. A published record is stale.** A record of a ticket that is Done or released is ignored, and the line says so.
- **8b. The comment cannot be written.** The start is refused, since others could not see the lock.

## 📏 Business rules

[BR-F9-04](../../../02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), [BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [BR-F9-01](../../../02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md).

## 🗃️ Entities

[E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md), [E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md), [E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md).

## 🎛️ Commands and configuration

- `hscaffold ticket run <ID>`, `hscaffold ticket next [<refs>]`, `--force`.
- `harness.yaml`: `git.host`, `project-management.tool`, `orchestrator.max-agents`.

## 📁 Files written

`docs/tickets/<ID>/PROGRESS.md` (the start rule's verdict, as for one person). On the tool, a comment on the item with the areas and plan files. Nothing outside the repository.

## 🪛 Adapters involved

Git host adapter (open pull requests and their files, [REQ-T03-07](../../../03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)); project-management adapter (open items and claimants, [REQ-T04-07](../../../03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)); the language packs (areas of a folder).

## 🤖 AI involvement

No agent judges the start rule: its verdict is the command's exit code, reported unchanged ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)).

## 🖥️ Terminal screens

None: the refusal is a short text, and the person-by-person view is [S-F9-01](../../../02-functional/f09-team-collaboration/screens/s-f9-01-who-works-on-what.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["ticket run ID"] --> B["Start rule on this clone"]
    B --> C{"Tool and host reachable?"}
    C -->|"no"| X1["Error: refused, reason shown"]
    C -->|"yes"| D["Read other people's open items and pull requests"]
    D --> E{"Prerequisites done?"}
    E -->|"no, another person's"| F["Alternative: wait, name the person"]
    E -->|"no"| X2["Error: prerequisite not done"]
    E -->|"yes"| G{"Overlap with another person?"}
    G -->|"yes"| H{"force?"}
    H -->|"no"| X3["Error: refused, names the person"]
    H -->|"yes"| I["Alternative: start and log"]
    G -->|"no"| J["Publish areas and files on the item"]
    I --> J
    J --> K{"Comment written?"}
    K -->|"no"| X4["Error: lock not visible, refused"]
    K -->|"yes"| L["Run starts"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Ben
    participant HS as hscaffold
    participant EN as Engine
    participant PM as Project-management adapter
    participant GH as Git host adapter
    Ben->>HS: ticket run T6.11
    HS->>EN: start rule
    EN->>PM: open items and claimants
    PM-->>EN: T6.10 running, ana
    EN->>GH: open pull requests and files
    GH-->>EN: PR 212 by ana
    EN->>EN: compare areas and files
    EN->>PM: publish areas and files on T6.11
    EN-->>HS: allowed
    HS-->>Ben: run starts
```

## ☑️ Acceptance criteria

1. Given two clones and a stand-in host, when Ana has a ticket open on a folder and Ben starts a ticket on the same folder, then Ben's start is refused and names Ana.
2. Given Ben's ticket is on another folder, when it starts, then it is allowed.
3. Given the host is unreachable, when a start is attempted, then it is refused with the reason.
4. Given Ana's pull request changes a file in Ben's plan, when Ben starts, then the file lock names her pull request. Given the only such files are mergeable, then Ben's ticket starts.
5. Given `--force`, when Ben starts on Ana's folder, then the run starts, the problems are logged and Ana's item has a comment.
6. Given the same fixtures on Windows, macOS and Linux, then the verdicts are the same.

## 🎚️ Non-functional notes

- At most two calls per adapter at each start, with a page of 100 items.
- The result is cached for 30 seconds in a clone (Proposed).
- The refusal names only people and tickets, never emails.

## 📝 Related use cases

[UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), [UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md), [FL-F9-01](../../../02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md).

## ❓ Open questions

None.

---

⬅️ [UC-F9-03 Claim a ticket](uc-f9-03-claim-a-ticket.md) · ⬆️ [Up](README.md) · ➡️ [UC-F9-05 Approve as the person named for it](uc-f9-05-approve-as-the-person-named-for-it.md)
