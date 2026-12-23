🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F6-03 Show the board in the terminal

# 📝 UC-F6-03 Show the board in the terminal

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A person shows the board in the terminal: per phase, what is ready to start, planned, running, in review and done, with each ticket's worktree and pull request, in colour or in a plain form for CI and pipes.

## 👤 Personas

[U05 Product owner](../../../01-users/personas/u05-product-owner.md), [U01 Team lead](../../../01-users/personas/u01-team-lead.md), [U02 Developer](../../../01-users/personas/u02-developer.md).

## 🎯 Goal

See in one screen what runs, what waits for review and what can start next, without opening the project-management tool.

## ⚡ Trigger

The person types `hscaffold board`, or the `board` skill of the AI coding tool runs it.

## ⏰ Frequency

Several times a day, per person.

## 🛫 Preconditions

- The project has a roadmap. The board on a tool is optional: without one, the screen is built from the files.
- For fresh columns, the tool is reachable. Otherwise the screen shows the local cache and says how old it is.

## 🛬 Postconditions

- **Succeeded:** the screen is printed and nothing is changed anywhere: no card moved, no file written but the cache refreshed by `--sync` ([BR-F6-02](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)).
- **Failed:** an error is printed, and the exit code is non-zero only when no data could be read at all.

## 👣 Main flow

1. The person types `hscaffold board`.
2. The engine reads the local cache of the columns and the tracked board file.
3. With `--sync`, it first recomputes the columns ([UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md), flow A1).
4. The engine lists the open tickets with their worktree and their pull request, read through the Git host adapter.
5. The terminal kit prints [S-F6-01](../../../02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md): one block per phase, its tickets under their column, then the open tickets.
6. The command ends with at most three lines of advice: the Ready tickets the start rule accepts now, those In review whose checks failed, and the merged tickets whose worktree is still there ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [UC-F6-05](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md)).

## 🛤️ Alternative flows

- **A1. `--plain`, no TTY or `NO_COLOR`.** The same lines print with no colour code, no box drawing and no cursor control.
- **A2. `--phase <id>` or `--json`.** The screen is limited to one phase, or printed as JSON for a script (Proposed).
- **A3. No project-management tool.** The columns come from the files and the repository, and the screen says that no tool is configured.
- **A4. Several people.** Each ticket shows its assignee, and the start rule counts every person's open tickets ([UC-F9-07](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md), [BR-F9-04](../../../02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md)).
- **A5. Plain Git.** The pull request column shows "no pull request on plain Git" and the branch instead.

## 🚨 Error flows

- **2a. No cache and no tool.** The screen is built from the files and says so.
- **3a. `--sync` fails because the tool is down.** The cached screen is printed, with a warning line giving the age of the data.
- **4a. The Git host is unreachable.** The pull request cells show "unknown", and the warning names the adapter.
- **5a. The roadmap has no phase.** The command says so and exits zero.

## 📏 Business rules

[BR-F6-02](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [BR-F6-05](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [BR-F6-06](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md).

## 🗃️ Entities

[E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md).

## 🎛️ Commands and configuration

- `hscaffold board [--sync] [--plain] [--phase <id>] [--json]` (the options are Proposed).
- `project-management.columns`, `project-management.tool`. The terminal theme is that of [T9](../../../03-technical/t09-terminal-experience/README.md).

## 📁 Files written

None: the command only reads. With `--sync`, it refreshes the local cache.

## 🪛 Adapters involved

The project-management adapter (a read of the cards, only with `--sync`), the Git host adapter (worktrees and pull requests), the terminal kit.

## 🤖 AI involvement

An agent may run the command to tell the person where a ticket stands, and may never change a card from it.

## 🖥️ Terminal screens

[S-F6-01](../../../02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Person types hscaffold board"] --> B["Read cache and board file"]
    B -->|"No cache and no tool"| C["Build columns from the files"]
    B --> D{"--sync given?"}
    D -->|"Yes"| E["Recompute columns"]
    E -->|"Tool down"| W1["Warn with the age of the data, use the cache"]
    E --> F
    W1 --> F
    D -->|"No"| F["List open tickets, worktrees and pull requests"]
    C --> F
    F -->|"Git host unreachable"| W2["Show unknown for pull requests, warn"]
    F --> G{"TTY and colour?"}
    W2 --> G
    G -->|"Yes"| H["Print the coloured screen"]
    G -->|"No or --plain"| I["Print the plain screen"]
    H --> J["Print up to three lines of advice"]
    I --> J
    B -->|"Roadmap has no phase"| K["Say so and exit zero"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Product owner
    participant H as hscaffold
    participant E as Engine
    participant A as Project-management adapter
    participant G as Git host adapter
    P->>H: board
    H->>E: load harness.yaml and cache
    opt option sync
        E->>A: read cards
        A-->>E: cards
    end
    E->>G: worktrees and pull requests of open tickets
    G-->>E: states
    E-->>H: board model
    H-->>P: screen and advice
```

## ☑️ Acceptance criteria

1. Given the sample roadmap, when `hscaffold board` runs, then each ticket is listed under its column and each phase shows its counts.
2. Given `--plain`, when the output is captured, then it holds no colour code and no cursor control, and the snapshot is the same on Windows, macOS and Linux.
3. Given `NO_COLOR` is set, then the output holds no colour code.
4. Given the tool is unreachable with `--sync`, then the cached screen is printed with a warning that gives the age of the data, and the exit code is zero.
5. Given no project-management tool, then the screen is built from the files and says that no tool is configured.
6. Given the command ran, when `git status` runs, then no file changed.
7. Given a ticket In review whose checks failed, then the advice lines name its pull request.
8. Given plain Git, then each pull request cell says there is none, and the branch is shown.

## 🎚️ Non-functional notes

- Without `--sync`, the screen prints within one second on a roadmap of 500 tickets, because it never waits for the tool (Proposed, as SimpleERP's status line reads a local cache).
- Meaning is never carried by colour alone: each column has a name and a symbol ([S-F6-01](../../../02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md)).

## 📝 Related use cases

Before: [UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), [UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md). Several people: [UC-F9-07](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md). Progress of runs: [UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md).

## ❓ Open questions

None.

---

⬅️ [UC-F6-02 Move a card as its ticket progresses](uc-f6-02-move-a-card-as-its-ticket-progresses.md) · ⬆️ [Up](README.md) · ➡️ [UC-F6-04 Publish a branch with its automerge pull request](uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)
