🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F5-01 Open a ticket from the roadmap

# 📝 UC-F5-01 Open a ticket from the roadmap

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A developer opens a ticket of the roadmap: the engine writes `docs/tickets/<ID>/TICKET.md` from its template, from the roadmap and the specifications only, each item linked by its ID, and checks it.

## 👤 Personas

- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)

## 🎯 Goal

A `TICKET.md` that states what to deliver and how it is accepted, and nothing the specifications and the roadmap do not state ([BR-F5-06](../../../02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)), so that the plan and the review start from a sound ticket.

## ⚡ Trigger

`hscaffold ticket open <ID>`, for example `hscaffold ticket open T1.01`. `hscaffold ticket plan <ID>` ([UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)) opens the ticket first when it has no `TICKET.md`.

## ⏰ Frequency

Once per ticket, by the developer who takes it. Running it again on an opened ticket changes nothing.

## 🛫 Preconditions

- `harness.yaml` has the `tickets` module on, and the project holds a roadmap with phase pages and a ticket graph.
- The ticket `<ID>` is in the roadmap and is not done or finished ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)).
- The AI coding tool of `ai-tools` is installed and signed in, for the `ticket-writer` agent.

## 🛬 Postconditions

- Success: `docs/tickets/<ID>/TICKET.md` and an empty `PROGRESS.md` exist, and the ticket check prints nothing.
- Failure: no `TICKET.md` is left half written. The error says which reference or section is missing.

## 👣 Main flow

1. The developer types `hscaffold ticket open T1.01`.
2. The engine reads the ticket's row in its phase page and in the ticket graph: sprint, epic, prerequisites, what it delivers and where.
3. It collects the specification items the row names (features, use cases, business rules, entities, flows, requirements, decisions) and the screens and budgets the ticket touches.
4. When the row names no item, the engine has the `ticket-writer` agent link the specification sections that settle what the ticket builds, each with one line quoting what the section says for the ticket.
5. The `ticket-writer` agent fills the ticket template. The acceptance criteria are the ticket's "done when" plus the Given / When / Then criteria of the use cases and rules it closes.
6. The engine writes `TICKET.md` and an empty `PROGRESS.md`, then runs the ticket check: every link resolves and at least one specification page is linked.
7. It prints the path of `TICKET.md` and the next command, `hscaffold ticket plan T1.01`.

## 🛤️ Alternative flows

1. At step 1, `TICKET.md` already exists and passes the check: the engine prints it and writes nothing.
2. At step 4, the project has no specifications folder (the `specs` module is off): the ticket links the roadmap row only, and the engine reports it as an assumption in `PROGRESS.md` ([BR-F5-06](../../../02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)).
3. At step 5, the ticket changes a screen of a project with a graphical interface: the template adds a `Screens touched` list of screen pages (Proposed, from TKT-21; see [F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)).

## 🚨 Error flows

1. The ID is not in the roadmap (step 2): the engine exits non-zero with `Unknown ticket <ID>` and the nearest IDs.
2. The ticket is done or finished (step 2): the engine refuses with the reason, even with `--force`.
3. The row cites an item the specifications do not hold (step 3): the engine exits non-zero and names the item. Nothing is written.
4. No specification section settles the ticket (step 4): the ticket is not opened. The specification is written first ([F4](../../../02-functional/f04-specifications/README.md)).
5. The check fails (step 6): the engine keeps the draft as `TICKET.md.rejected` beside the folder, prints each failing link, and exits non-zero (Proposed).
6. The AI tool call fails (step 5): the error of the adapter is printed, and a second run starts again from step 2 ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).

## 📏 Business rules

- [📏 BR-F5-06](../../../02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)
- [📏 BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)

## 🗃️ Entities

- [🗃️ E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md)

## 🎛️ Commands and configuration

- `hscaffold ticket open <ID>`.
- `harness.yaml`: `tickets.folder` (default `docs/tickets`, Proposed), `modules.tickets`, `ai-tools` for the agent's tool and tier.

## 📁 Files written

- `docs/tickets/<ID>/TICKET.md`.
- `docs/tickets/<ID>/PROGRESS.md`, empty but for its header.

## 🪛 Adapters involved

- AI coding tool adapter ([T5](../../../03-technical/t05-ai-coding-tool-adapters/README.md)): runs the `ticket-writer` agent in headless mode, on the mid tier ([BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)).
- No Git host or project-management call.

## 🤖 AI involvement

- The `ticket-writer` agent drafts `TICKET.md` from the roadmap and the specifications. It may read them and write only the ticket's folder.
- It never invents a fact: what the specifications do not answer is the most conservative option, recorded as an assumption ([BR-F5-06](../../../02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)).
- The engine's check decides whether the ticket is valid, never the agent.

## 🖥️ Terminal screens

None: the command prints two lines, the path written and the next command.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["hscaffold ticket open ID"] --> B{"ID in the roadmap?"}
    B -->|"no"| E1["Error: unknown ticket"]
    B -->|"yes"| C{"Ticket done or finished?"}
    C -->|"yes"| E2["Error: refused with the reason"]
    C -->|"no"| D{"TICKET.md exists and passes the check?"}
    D -->|"yes"| N["Print the path, write nothing"]
    D -->|"no"| F["Read the row and the graph"]
    F --> G{"Items cited all exist?"}
    G -->|"no"| E3["Error: item not held"]
    G -->|"yes"| H{"Row names an item?"}
    H -->|"no"| I{"A section settles it?"}
    I -->|"no"| E4["Error: write the specification first"]
    I -->|"yes"| J["Link the sections with a quote"]
    H -->|"yes"| J2["Link the named items"]
    J --> K["ticket-writer fills the template"]
    J2 --> K
    K --> L{"Ticket check passes?"}
    L -->|"no"| E5["Error: draft kept as rejected"]
    L -->|"yes"| M["Write TICKET.md and PROGRESS.md"]
    M --> Z["Print the next command"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Dev as Developer
    participant HS as hscaffold
    participant EN as Engine
    participant AI as AI tool adapter
    Dev->>HS: ticket open T1.01
    HS->>EN: open ticket
    EN->>EN: read roadmap row, graph and specifications
    EN->>AI: run ticket-writer in headless mode
    AI-->>EN: draft of TICKET.md
    EN->>EN: write files and run the ticket check
    EN-->>HS: path, or the failing links
    HS-->>Dev: next command, or the error
```

## ☑️ Acceptance criteria

1. Given a roadmap ticket whose row names three specification items, when `hscaffold ticket open <ID>` runs, then `TICKET.md` links those three items by their IDs and the ticket check prints nothing.
2. Given a ticket row that cites an item no specification page holds, when the command runs, then it exits non-zero, names the item and writes no `TICKET.md`.
3. Given an ID of a ticket already done, when the command runs, with or without `--force`, then it refuses and writes nothing.
4. Given a ticket row that names no item and a specification section that settles it, when the command runs, then `TICKET.md` links the section with one line quoting it.
5. Given a `TICKET.md` that passes the check, when the command runs again, then no file changes.
6. Given Windows, macOS and Linux, when the command runs on a sample project, then the files and the output are the same, with `/` in the links.

## 🎚️ Non-functional notes

- The engine reads files only, so the time is that of one agent call. The check runs in under a second.
- The ticket is Markdown with relative links, so it renders on any Git host.
- No credential is read.

## 📝 Related use cases

- Next: [UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- Specifications that the ticket cites: [UC-F4-01](../../../02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md)

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [UC-F5-02 Plan a ticket as a task graph](uc-f5-02-plan-a-ticket-as-a-task-graph.md)
