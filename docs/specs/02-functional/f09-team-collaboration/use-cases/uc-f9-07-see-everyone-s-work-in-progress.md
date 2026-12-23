🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F9-07 See everyone's work in progress

# 📝 UC-F9-07 See everyone's work in progress

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

Anyone on the team sees who works on what: each person, their claimed tickets, their pull requests and what waits for an approval.

## 👤 Personas

[U01 Team lead](../../../01-users/personas/u01-team-lead.md), [U05 Product owner](../../../01-users/personas/u05-product-owner.md), [U02 Developer](../../../01-users/personas/u02-developer.md).

## 🎯 Goal

The person knows, in one screen, who is on which ticket, who waits for whom, and which approval is pending, without asking in a chat.

## ⚡ Trigger

`hscaffold board --team` (Proposed name, a view of `hscaffold board`, [UC-F6-03](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md)), or the `board` skill of the AI coding tool.

## ⏰ Frequency

Several times a day, at the start of a working day and before choosing a ticket.

## 🛫 Preconditions

- A board exists ([UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)) and at least one person is listed ([UC-F9-01](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md)).
- Credentials of the adapters, for a live view. Without them the cache is shown.

## 🛬 Postconditions

- **Success:** the screen is printed and nothing changes.
- **Failure:** a message says what could not be read, with the cache's age.

## 👣 Main flow

1. The person types `hscaffold board --team`.
2. `hscaffold` reads the cache, or the tool with `--sync` ([UC-F6-03](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md)).
3. The engine groups the items by assignee, and reads each person's open pull requests from the host.
4. It adds the claim age, and the pending approvals: plans awaiting a lead, pushes awaiting review, with who may approve ([BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)).
5. It adds the unclaimed tickets that the start rule allows ([BR-F9-04](../../../02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md)).
6. It prints the screen ([S-F9-01](../../../02-functional/f09-team-collaboration/screens/s-f9-01-who-works-on-what.md)) and ends.

## 🛤️ Alternative flows

- **1a. One person.** `hscaffold board --team --person ana` shows one person.
- **1b. JSON.** `--json` prints the same data for scripts.
- **1c. Plain.** With `--plain` or `NO_COLOR` or no TTY, no colour codes or box drawing are printed.
- **3a. A ticket with an assignee outside the team.** It is shown as `unknown (account)`.

## 🚨 Error flows

- **2a. The tool is unreachable.** The cache is shown with its age and a warning.
- **2b. No cache and no tool.** The command stops with `The board cannot be read`.
- **3b. The host is unreachable.** The pull request cells show `?`.
- **1d. No `team` section.** The command prints the board of [UC-F6-03](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md) and says no people are named.

## 📏 Business rules

[BR-F9-01](../../../02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [BR-F9-07](../../../02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md), [BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).

## 🗃️ Entities

[E-F9-01](../../../02-functional/f09-team-collaboration/data/e-f9-01-person.md), [E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md), [E-F9-04](../../../02-functional/f09-team-collaboration/data/e-f9-04-approval.md), [E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md).

## 🎛️ Commands and configuration

- `hscaffold board --team [--person <id>] [--sync] [--plain] [--json]` (Proposed).
- `harness.yaml`: `team.people`, `project-management.columns`, `board.cache-file`.

## 📁 Files written

None. The cache is refreshed only with `--sync`, and never a tracked file ([BR-F6-02](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)).

## 🪛 Adapters involved

Project-management adapter (items and assignees), Git host adapter (pull requests).

## 🤖 AI involvement

An agent may print and read this screen, for example to propose which ticket to take. It never claims or moves a card for a person.

## 🖥️ Terminal screens

[S-F9-01](../../../02-functional/f09-team-collaboration/screens/s-f9-01-who-works-on-what.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["board --team"] --> B{"Live or cache?"}
    B -->|"sync"| C["Read the tool and the host"]
    B -->|"cache"| D["Read the cache"]
    C --> E{"Reachable?"}
    E -->|"no"| X1["Error: show the cache and warn"]
    E -->|"yes"| F["Group by person"]
    D --> F
    X1 --> G{"Cache exists?"}
    G -->|"no"| X2["Error: board cannot be read"]
    G -->|"yes"| F
    F --> H["Add pull requests and approvals"]
    H --> I{"Team section present?"}
    I -->|"no"| X3["Alternative: board view, no people"]
    I -->|"yes"| J["Print the screen"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Lead
    participant HS as hscaffold
    participant EN as Engine
    participant PM as Project-management adapter
    participant GH as Git host adapter
    Lead->>HS: board --team --sync
    HS->>PM: items and assignees
    PM-->>EN: items
    HS->>GH: open pull requests
    GH-->>EN: pull requests
    EN->>EN: group by person and add pending approvals
    EN-->>HS: view
    HS-->>Lead: who works on what
```

## ☑️ Acceptance criteria

1. Given two people with claims, when the command runs, then each person is listed with their tickets.
2. Given an unclaimed ticket the start rule allows, when the command runs, then it is listed under `Unclaimed`.
3. Given `NO_COLOR`, when it runs, then the output holds no colour code and every state is a word.
4. Given the host is unreachable, when it runs, then the cache is shown with its age and the exit code is zero.
5. Given a snapshot test, when run on Windows, macOS and Linux, then the plain output matches.
6. Given the command, when it ends, then no tracked file has changed.

## 🎚️ Non-functional notes

- Under 3 seconds from the cache and under 10 with `--sync` on a board of 200 items.
- 80 columns and plain readable with a screen reader ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), [REQ-T09-05](../../../03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)).
- No email or token appears.

## 📝 Related use cases

[UC-F6-03](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md), [UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), [UC-F9-05](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md).

## ❓ Open questions

None.

---

⬅️ [UC-F9-06 Hand a ticket over to another person](uc-f9-06-hand-a-ticket-over-to-another-person.md) · ⬆️ [Up](README.md) · ➡️ [UC-F9-08 Change the shared configuration through a pull request](uc-f9-08-change-the-shared-configuration-through-a-pull-request.md)
