🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F6-02 Move a card as its ticket progresses

# 📝 UC-F6-02 Move a card as its ticket progresses

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The ticket commands move a ticket's card through the board's columns as the ticket progresses, and `hscaffold board sync` recomputes every column from the repository when a move was missed. A move never changes a tracked file, and a tool that is down delays a move without stopping a run.

## 👤 Personas

[U01 Team lead](../../../01-users/personas/u01-team-lead.md), [U02 Developer](../../../01-users/personas/u02-developer.md), [U05 Product owner](../../../01-users/personas/u05-product-owner.md).

## 🎯 Goal

The board always tells the truth about each ticket, with no one moving a card by hand.

## ⚡ Trigger

A step of a ticket command of F5 (plan, run, finish, merge), or the person typing `hscaffold board sync` (Proposed). The moves are not started by a person's drag and drop.

## ⏰ Frequency

About six moves per ticket, and one `sync` when a person wants it or when the board and the repository disagree.

## 🛫 Preconditions

- The board exists ([UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)) and the ticket has a board item.
- The ticket commands run in a clone of the project, with the credentials of the tool.

## 🛬 Postconditions

- **Succeeded:** the ticket's card is in the column its state gives ([BR-F6-06](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)), its parents' columns follow their children's, and a ticket that is merged is closed on the tool and Done.
- **Failed:** the ticket's own work is untouched, the move is reported, and the next move or `sync` brings the card up to date.

## 👣 Main flow

1. A ticket command reaches a step: the plan is written, the run starts, the code waits for review, the pull request is merged ([FL-F6-01](../../../02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md)).
2. The engine names the ticket's new state: Backlog, Ready, Planned, Running, In review or Done.
3. It reads `project-management.columns` and finds the tool's own column for that state ([BR-F6-06](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)).
4. The project-management adapter moves the item.
5. The engine updates the local cache with the new column. The tracked board file is not opened ([BR-F6-02](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)).
6. The engine recomputes the column of the epic and of the phase from their children: Done when every child is, Running while one child is planned, running or in review or some are done, Ready when one can start, Backlog otherwise (as SimpleERP does; a parent whose children only wait never shows as Running). It also recomputes each ticket the moved one blocked, so that a ticket whose last prerequisite is Done becomes Ready at once, the moves paced under the tool's write limits ([BR-F6-07](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md)).
7. When the ticket is Done, the engine closes its item, then every epic and phase whose items are all closed, then each milestone left with none open.

## 🛤️ Alternative flows

- **A1. `hscaffold board sync`.** The engine recomputes every column from the repository and the tool: a ticket is Done when its pull request is merged, In review once its commit is made or its pull request is open, Running while a run is live, Planned when its plan is approved, Ready when every prerequisite is done, Backlog otherwise ([BR-F6-05](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md)). It moves each card that differs, and closes what is done and still open.
- **A2. `--dry-run`.** `sync` prints the moves it would make and makes none.
- **A3. The ticket is claimed by a person.** The move leaves the assignee on the item as it is ([UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), [E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md)).
- **A4. No project-management tool.** No move is made, nothing is reported as an error, and `hscaffold board` shows the states from the files ([UC-F6-03](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md)).
- **A5. The Git host closes issues itself.** On a host whose merge closes the issues a pull request names only when a person merges, the engine closes them as step 7 says. Where the host closes them, the engine finds them closed and moves on (Proposed).

## 🚨 Error flows

- **4a. The tool is unreachable, or refuses the move.** The run goes on. The move is reported once on the terminal and in the run journal, kept in the local cache as pending, and replayed by the next move or by `sync`.
- **4b. The credential expired.** As 4a, with the message naming the adapter and `hscaffold credentials set`.
- **4c. The column named in `harness.yaml` does not exist on the tool.** The move is not made. The message names the state and the column, and `hscaffold doctor` reports it ([UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md)).
- **5a. The local cache is missing or damaged.** The engine rebuilds it from the repository and the tool, as `sync` does.
- **7a. An item cannot be closed.** The ticket stays Done in the cache, the failure is reported, and `sync` closes it later.

## 📏 Business rules

[BR-F6-02](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [BR-F6-05](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [BR-F6-06](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [BR-F6-07](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md).

## 🗃️ Entities

[E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md), [E-F5-01 Ticket](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md).

## 🎛️ Commands and configuration

- `hscaffold board sync [--dry-run]` (Proposed). The moves made by the ticket commands have no command of their own.
- `project-management.columns`: one tool column per state ([REQ-T04-05](../../../03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)).
- `board.close-done` (Proposed): `true` by default, closes the items of what is done.

## 📁 Files written

The local cache of the columns only, untracked (Proposed path `.git/hscaffold/board-items.json`). The tracked board file and every other tracked file are left as they are.

## 🪛 Adapters involved

The project-management adapter ([I-T04-01](../../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)), and the Git host adapter ([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)) to read whether a pull request is open or merged.

## 🤖 AI involvement

No agent moves a card. The engine moves it from the state of the ticket, so that a worker cannot claim a ticket is done ([UC-F5-06](../../../02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)). Done is defined once, by the merge of the ticket's pull request (Proposed, as SimpleERP's TKT-23).

## 🖥️ Terminal screens

[S-F6-01](../../../02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md) shows the result.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Ticket command reaches a step"] --> B["Name the new state"]
    B --> C["Find the tool column in harness.yaml"]
    C -->|"Column missing on the tool"| E1["Error: name state and column, do not move"]
    C --> D{"Tool configured?"}
    D -->|"No"| N["No move, states shown from files"]
    D -->|"Yes"| F["Adapter moves the item"]
    F -->|"Tool unreachable or credential expired"| E2["Error: report once, keep move pending, run goes on"]
    F --> G["Update the local cache, not the tracked file"]
    G -->|"Cache missing"| R["Rebuild the cache as sync does"]
    R --> H
    G --> H["Recompute epic, phase and the tickets that waited on this one"]
    H --> I{"Ticket Done?"}
    I -->|"No"| Z["End"]
    I -->|"Yes"| J["Close the item, then done epics, phases and milestones"]
    J -->|"Close refused"| E3["Error: report, sync closes it later"]
    J --> Z
    S["Person types hscaffold board sync"] --> T["Recompute every column from repository and tool"]
    T --> F
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    participant T as Ticket command
    participant E as Engine
    participant C as Local cache
    participant G as Git host adapter
    participant A as Project-management adapter
    T->>E: ticket reached state In review
    E->>G: is the pull request open
    G-->>E: open
    E->>A: move the item to the mapped column
    A-->>E: moved
    E->>C: record the column
    E->>A: move the epic and phase if their column changed
    A-->>E: moved
    E->>A: move each ticket the moved one blocked, paced under the write limit
    A-->>E: moved
    E-->>T: continue the run
```

## ☑️ Acceptance criteria

1. Given a sample ticket and a stand-in tool per adapter, when the ticket is planned, run, sent to review and merged, then its card goes through Planned, Running, In review and Done in that order.
2. Given a card moved by the engine, when `git status` runs, then no tracked file changed.
3. Given the tool is unreachable during a run, when a move is due, then the run ends normally, the move is reported once, and `hscaffold board sync` makes it later.
4. Given every child of an epic is Done, when the last one is merged, then the epic is Done and closed, and so is its phase when all its epics are.
5. Given an epic whose children only wait, then it never shows as Running.
6. Given a card moved by hand to a wrong column, when `hscaffold board sync` runs, then it returns to the column the repository gives.
7. Given `project-management.columns` names a column the tool lacks, when a move is due, then no move is made and the message names the state and the column.
8. Given a claimed ticket, when its card moves, then its assignee is unchanged.
9. Given the same sample on Windows, macOS and Linux, then the moves and the cache are identical.
10. Given a ticket that waited only on the one that just became Done, when the card moves, then the waiting ticket is Ready in the same move.

## 🎚️ Non-functional notes

- A move is one call, and it never blocks a run for more than the adapter's timeout (Proposed: 10 seconds).
- The board is eventually consistent: `sync` makes it exact, and is safe to run again at any time ([REQ-T03-01](../../../03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)).
- No credential is logged.

## 📝 Related use cases

Before: [UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md). Moves are made by [UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and [UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md). Several people: [UC-F9-07](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md).

## ❓ Open questions

None.

---

⬅️ [UC-F6-01 Create the board from the roadmap](uc-f6-01-create-the-board-from-the-roadmap.md) · ⬆️ [Up](README.md) · ➡️ [UC-F6-03 Show the board in the terminal](uc-f6-03-show-the-board-in-the-terminal.md)
