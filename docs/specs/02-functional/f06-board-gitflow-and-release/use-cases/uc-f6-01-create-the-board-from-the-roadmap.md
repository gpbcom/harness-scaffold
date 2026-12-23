🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F6-01 Create the board from the roadmap

# 📝 UC-F6-01 Create the board from the roadmap

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A team lead creates the board of the roadmap on the project's project-management tool with one command: one item per phase, epic and ticket, linked as parent and child, each in its first column. Running it again creates nothing twice.

## 👤 Personas

[U01 Team lead](../../../01-users/personas/u01-team-lead.md), [U05 Product owner](../../../01-users/personas/u05-product-owner.md).

## 🎯 Goal

The whole roadmap is on the team's board, so that everyone sees what waits, what runs and what is done, and the tickets can move their cards ([UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)).

## ⚡ Trigger

The person types `hscaffold board create`, once the roadmap's phase pages exist and a project-management tool is configured. `hscaffold board refresh` (Proposed) is the same command run again after the roadmap changed.

## ⏰ Frequency

Once per project, then again whenever the roadmap's pages, the ticket graph or the specifications they cite change on the development branch (Proposed, as SimpleERP's `board.py refresh`).

## 🛫 Preconditions

- The roadmap has at least one phase page. With none, the command says so and stops.
- `project-management.tool` names GitHub Projects, Jira or GitLab, and the credentials are in the keyring or the environment ([REQ-T08-01](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md), [REQ-T08-02](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)).
- `project-management.columns` is set, or its defaults are accepted ([BR-F6-06](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)).

## 🛬 Postconditions

- **Succeeded:** one item exists per phase, epic and ticket ([BR-F6-05](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md)), tickets linked to their epic, epics to their phase, each prerequisite of the ticket graph as a "blocked by" link where the tool has one, every item in its column. The identifiers the tool gave are recorded in the tracked board file, and the columns in the local cache ([BR-F6-02](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)).
- **Failed:** the items already created are kept and recorded, so the next run resumes where this one stopped. No item is created twice.

## 👣 Main flow

1. The person types `hscaffold board create`.
2. `hscaffold` reads `harness.yaml` and checks the credentials for the tool, without printing them.
3. The engine reads the roadmap's phase pages and the ticket graph: every phase, epic and ticket with its title, its parent and its prerequisites.
4. The engine reads the tracked board file, to know which items already exist.
5. With `--dry-run`, the command prints how many items it would create, per kind, and stops here.
6. The project-management adapter creates the missing items, phases first, then epics, then tickets, and links them.
7. Each ticket is given its first column: Backlog when a prerequisite is open, Ready otherwise ([FL-F6-01](../../../02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md)).
8. The engine records the identifiers in the tracked board file and the columns in the local cache.
9. The command prints the count of items created, already there and linked, and the address of the board.

## 🛤️ Alternative flows

- **3a. The roadmap changed since the last run.** The command creates the new items and links, updates every item whose title or body differs from the pages, and keeps the labels and assignees a person added ([UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)).
- **5a. `--dry-run`.** Nothing is created and the exit code is zero.
- **6a. No project-management tool (`project-management.tool: none`).** The command creates nothing, says the roadmap stays in files only, and exits zero ([REQ-T04-06](../../../03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)).
- **6b. The tool has no parent and child link** (a Jira project without epics, for example). The adapter uses the closest link the tool has and the command reports which one (Proposed).

## 🚨 Error flows

- **2a. Credentials are missing or refused.** The command names the adapter and the way to set them (`hscaffold credentials set`), prints no secret, and creates nothing ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- **3b. The roadmap has no phase page.** The command says where it looked and stops.
- **3c. A page is malformed** (an epic with no phase, a ticket with an unknown prerequisite). The command lists each fault with its file and creates nothing.
- **6c. The tool is unreachable or refuses a call midway.** The items created so far are recorded, the failing call is named, and the command exits non-zero. Running it again resumes.
- **6d. The tool rate-limits the calls.** The adapter waits and retries within its limit, then stops as in 6c (Proposed).
- **8a. The tracked board file cannot be written.** The command reports the items already created, so that nothing is lost, and exits non-zero.

## 📏 Business rules

[BR-F6-05](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [BR-F6-06](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [BR-F6-02](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md).

## 🗃️ Entities

[E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md).

## 🎛️ Commands and configuration

- `hscaffold board create [--dry-run]`, and `hscaffold board refresh [--dry-run]` (Proposed).
- `project-management.tool`: `github-projects`, `jira`, `gitlab` or `none` (Proposed).
- `project-management.project`: the project, key or path on the tool (Proposed).
- `project-management.columns`: the column of each ticket state ([REQ-T04-05](../../../03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)).

## 📁 Files written

- The tracked board file, which records what exists on the tool: the project, the item identifiers, the links and the milestones, and nothing that changes at each move (Proposed path `.hscaffold/board.json`, as SimpleERP's `.claude/github.json`).
- The local cache of the columns, untracked, under the repository's own Git folder (Proposed path `.git/hscaffold/board-items.json`, as SimpleERP's `.git/erp/board-items.json`).
- Nothing in the user's scope.

## 🪛 Adapters involved

The project-management adapter of the configured tool ([T4](../../../03-technical/t04-project-management-adapters/README.md), [I-T04-01](../../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)): GitHub Projects ([REQ-T04-02](../../../03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md)), Jira ([REQ-T04-03](../../../03-technical/t04-project-management-adapters/requirements/req-t04-03-jira.md)), GitLab issues and boards ([REQ-T04-04](../../../03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md)). The Git host adapter is called for the labels and milestones the tool shares with the host (GitHub, GitLab).

## 🤖 AI involvement

None. The command is deterministic and no agent is started. An agent may run it only when a person asked for it, and never with a credential it was not given.

## 🖥️ Terminal screens

None: the command prints a count and an address. The board itself is shown by [S-F6-01](../../../02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Person types hscaffold board create"] --> B["Read harness.yaml and check credentials"]
    B -->|"Missing or refused"| E1["Error: name the adapter, create nothing"]
    B --> C["Read phase pages and ticket graph"]
    C -->|"No phase page"| E2["Error: say where it looked, stop"]
    C -->|"Malformed page"| E3["Error: list each fault, create nothing"]
    C --> D{"Tool is none?"}
    D -->|"Yes"| N["Say the roadmap stays in files, exit zero"]
    D -->|"No"| F["Read the tracked board file"]
    F --> G{"Dry run?"}
    G -->|"Yes"| H["Print the counts, exit zero"]
    G -->|"No"| I["Create missing phases, epics, tickets and links"]
    I -->|"Tool unreachable or refuses"| E4["Error: record what exists, exit non-zero"]
    I --> J["Give each ticket Backlog or Ready"]
    J --> K["Record identifiers and columns"]
    K -->|"Cannot write the board file"| E5["Error: report the created items"]
    K --> L["Print counts and board address"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Team lead
    participant H as hscaffold
    participant E as Engine
    participant K as Credential store
    participant A as Project-management adapter
    P->>H: board create
    H->>E: load harness.yaml
    E->>K: read the tool credential
    K-->>E: credential
    E->>E: read roadmap pages and board file
    E->>A: list existing items
    A-->>E: existing items
    loop each missing item
        E->>A: create item and links
        A-->>E: identifier
    end
    E->>E: record identifiers and columns
    E-->>H: counts and address
    H-->>P: summary
```

## ☑️ Acceptance criteria

1. Given a sample roadmap of 2 phases, 3 epics and 6 tickets and a stand-in tool per adapter, when `hscaffold board create` runs, then 11 items exist, each ticket is linked to its epic and each epic to its phase.
2. Given the board was just created, when the command runs again, then no item is created and the count of items created is zero.
3. Given `project-management.tool: none`, when the command runs, then nothing is created, the output says the roadmap stays in files, and the exit code is zero.
4. Given `--dry-run`, when the command runs, then the stand-in tool received no write call.
5. Given the tool fails on the fourth item, when the command runs, then the first three are recorded, the exit code is non-zero, and a second run creates the remaining items only.
6. Given a roadmap with no phase page, when the command runs, then it says so and creates nothing.
7. Given the same inputs on Windows, macOS and Linux, then the items and the tracked board file are identical.
8. Given `hscaffold board create` finished, when `git status` runs, then only the tracked board file differs, and no credential is in it.

## 🎚️ Non-functional notes

- The stand-in tool of the tests makes no network call, so the three systems run the same suite.
- A roadmap of several hundred items is created in one run within the tool's rate limits, with a progress bar and a plain form for CI ([T9](../../../03-technical/t09-terminal-experience/README.md)).
- No credential is printed or written ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 📝 Related use cases

Next: [UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md), [UC-F6-03](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md). Where the tickets come from: [UC-F5-01](../../../02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md).

## ❓ Open questions

None: the tools are decided ([D6](../../../06-decisions/product/d6-project-management-tools-of-the-first-release.md)), and the Proposed names wait for the owner's confirmation.

---

⬆️ [Up](README.md) · ➡️ [UC-F6-02 Move a card as its ticket progresses](uc-f6-02-move-a-card-as-its-ticket-progresses.md)
