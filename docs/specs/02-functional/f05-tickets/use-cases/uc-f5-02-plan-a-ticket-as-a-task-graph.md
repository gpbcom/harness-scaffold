🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F5-02 Plan a ticket as a task graph

# 📝 UC-F5-02 Plan a ticket as a task graph

**Status:** ✅ specified

**Built:** ⬜ not yet: `tickets.folder`.

## 📑 Summary

A developer has the planner agent turn an opened ticket into a task graph, written as `PLAN.md` with its waves, then the run stops until a person approves.

## 👤 Personas

- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)
- [👤 U05 Product owner](../../../01-users/personas/u05-product-owner.md)

## 🎯 Goal

A plan the person can read in one sitting: small tasks, tests first, each file owned by one task per wave, ready to run without supervision once approved.

## ⚡ Trigger

`hscaffold ticket plan <ID>`, or `hscaffold ticket plan <refs>` for a group ([UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)).

## ⏰ Frequency

Once per ticket, and again when the person asks for a new plan.

## 🛫 Preconditions

- `TICKET.md` exists and passes its check ([UC-F5-01](../../../02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)).
- The ticket is not done or finished.
- The person's account is verified, so that the ticket can be assigned to them ([BR-F5-11](../../../02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).
- The AI coding tool of `ai-tools` is installed and signed in.

## 🛬 Postconditions

- Success: `PLAN.md` holds `**Plan:** 🟡 Awaiting approval`, the task graph in its json block and the rendered view. Nothing is built.
- Failure: no `PLAN.md` is written, or the previous approved one is left untouched.

## 👣 Main flow

1. The developer types `hscaffold ticket plan T1.01`.
2. The engine checks `TICKET.md`, refuses a ticket done or finished, and claims the ticket first: it shows "T1.01 will be assigned to you (@login)", the person confirms, and the assignee is written to the tracker before any agent starts ([BR-F5-11](../../../02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)).
3. The engine writes the planner's facts to `tests-evidences/planner-facts.md`: the open tickets and the files each holds, the shared files with their holder, the folders at or near the folder limit of the project's rules, the public interface of each prerequisite, and the files that import each public name the ticket may change ([REQ-T06-35](../../../03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md)). A script reads them from Git and the files, never a model.
4. The engine runs the `planner` agent, read-only, on the strongest tier ([BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)), with the ticket, the facts and the specifications it links.
5. The planner returns the graph as a structured answer, whose schema refuses an empty field: per task `id`, `title`, `agent`, `depends-on`, `files`, `brief`, `done-when`, `covers` and `interface` ([E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)). The engine writes the plan from that answer, never the agent.
6. The engine validates the graph and computes its waves from `depends-on`. A task that shares a file with another of its wave moves to the next wave, and the move is logged ([BR-F5-03](../../../02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)).
7. The engine writes `PLAN.md`: the status line, the waves table, a Mermaid dependency graph and one section per task, then the json block folded at the end, and checks that the view matches the json. It also raises the plan questions of [BR-F5-14](../../../02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md): a requirement no task covers, a change of storage without the data model page, a change of an image or a chart without the Compose file. It refuses a plan where a file of the ticket's areas that imports a changed public name has no owner ([REQ-T06-35](../../../03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md)).
8. It shows the plan view ([S-F5-02](../../../02-functional/f05-tickets/screens/s-f5-02-plan-view.md)) with its questions beside it, and stops: `Approve the plan, then run: hscaffold ticket run T1.01`.

## 🛤️ Alternative flows

1. At step 2, `PLAN.md` already exists: the engine refuses to replace an approved plan. A plan awaiting approval is replaced when the developer adds `--replace` (Proposed).
2. At step 6, a task writes tests: it is in the first wave, and each task that builds code depends on its tests ([BR-F5-02](../../../02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md)).
3. At step 6, a task creates a module: its `interface` pins the module paths, classes, signatures and exceptions, and the tests and the code are written against that same text.
4. For a group of tickets, steps 3 to 8 run once per ticket without a plan, all at once ([FL-F5-03](../../../02-functional/f05-tickets/flows/fl-f5-03-run-a-group-of-tickets.md)).

## 🚨 Error flows

1. The ticket is assigned to someone else, or no one can confirm the claim (step 2): the engine names the assignee, asks whether to leave the ticket to them, and plans nothing until the claim or the reassignment is settled ([BR-F5-11](../../../02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).
2. `TICKET.md` fails its check (step 2): the engine stops and names the failing links.
3. The planner returns a graph with a cycle, an unknown agent or a task with no file (step 6): the engine sends it back once with the error, then stops with the error. No `PLAN.md` is written.
4. A task of a code wave has no tests before it (step 6): the graph is refused with the task named.
5. A plan names a file another open ticket holds (step 6): the plan is written, and the start rule will hold the run ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)). The plan view shows the holder.
6. The AI tool call fails (step 4): the adapter's error is printed and nothing is written ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).

## 📏 Business rules

- [📏 BR-F5-01](../../../02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)
- [📏 BR-F5-02](../../../02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md)
- [📏 BR-F5-03](../../../02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)
- [📏 BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [📏 BR-F5-11](../../../02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- [📏 BR-F5-14](../../../02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md)

## 🗃️ Entities

- [🗃️ E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [🗃️ E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)

## 🎛️ Commands and configuration

- `hscaffold ticket plan <ID>|<refs>`, and `hscaffold whoami --set <handle>` for plain Git, asked once.
- `harness.yaml`: `ai-tools` (tool and tiers), `orchestrator.max-agents` (the plan is sized for it), `tickets.folder`.

## 📁 Files written

- `docs/tickets/<ID>/PLAN.md`.
- `docs/tickets/<ID>/tests-evidences/planner-facts.md`.
- An event line in `docs/tickets/<ID>/PROGRESS.md`: `Plan written: <n> tasks, <m> waves`.
- The assignee, in the tracker, or in `TICKET.md` when the tracker has none.

## 🪛 Adapters involved

- AI coding tool adapter ([T5](../../../03-technical/t05-ai-coding-tool-adapters/README.md)): the planner in headless mode, read-only tools.
- Language packs ([T2](../../../03-technical/t02-language-packs/README.md)): the folder limits and the test layout the planner reads.
- No Git host call.

## 🤖 AI involvement

- The planner proposes the graph as a structured answer. It reads and never writes: the engine writes `PLAN.md`.
- The plan questions are asked by the engine's check, never decided by an agent.
- It starts from the facts the engine collected and never searches the repository again for them.
- It never marks the plan approved ([BR-F5-01](../../../02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)).

## 🖥️ Terminal screens

- [🖥️ S-F5-02](../../../02-functional/f05-tickets/screens/s-f5-02-plan-view.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["hscaffold ticket plan ID"] --> B{"TICKET.md passes its check?"}
    B -->|"no"| E1["Error: failing links named"]
    B -->|"yes"| C{"Ticket done or finished?"}
    C -->|"yes"| E2["Error: refused"]
    C -->|"no"| C2{"Assignee verified and confirmed?"}
    C2 -->|"no"| E6["Stop: assignee named or to be confirmed"]
    C2 -->|"yes"| D{"PLAN.md already exists?"}
    D -->|"approved"| E3["Error: an approved plan is not replaced"]
    D -->|"awaiting, no replace flag"| N["Show the plan view"]
    D -->|"no, or replace flag"| F["Write planner-facts.md"]
    F --> G["Planner agent returns the graph"]
    G --> H{"Valid graph?"}
    H -->|"no, first time"| G
    H -->|"no, again"| E4["Error: invalid graph, nothing written"]
    H -->|"yes"| I["Compute the waves, move shared files to a later wave"]
    I --> Q["Plan questions: covers, data model, Compose file"]
    Q --> J["Write PLAN.md awaiting approval, questions beside it"]
    J --> K["Show the plan view and stop"]
    G -->|"AI tool call fails"| E5["Error: adapter error, nothing written"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Dev as Developer
    participant HS as hscaffold
    participant EN as Engine
    participant AI as AI tool adapter
    Dev->>HS: ticket plan T1.01
    HS->>EN: plan ticket
    EN-->>Dev: T1.01 will be assigned to you, confirm?
    Dev->>EN: confirm
    EN->>EN: check TICKET.md, write the assignee, collect the planner facts
    EN->>AI: run planner, read-only, strongest tier
    AI-->>EN: structured task graph
    EN->>EN: validate, compute waves, write PLAN.md, raise the plan questions
    EN-->>HS: plan view
    HS-->>Dev: plan view and the next step
```

## ☑️ Acceptance criteria

1. Given a valid `TICKET.md`, when `hscaffold ticket plan <ID>` runs with a stand-in planner, then `PLAN.md` starts with `**Plan:** 🟡 Awaiting approval` and its json block validates.
2. Given a plan with two tasks that own one file in one wave, when the plan is written, then the second task is in the next wave and the move is logged.
3. Given a graph with a cycle, when the planner returns it twice, then the command exits non-zero and writes no `PLAN.md`.
4. Given a plan not approved, when `hscaffold ticket run <ID>` runs, then it exits non-zero and builds nothing.
5. Given an approved `PLAN.md`, when `ticket plan` runs again without `--replace`, then the file is unchanged and the command says why.
6. Given Windows, macOS and Linux, when the command runs, then `PLAN.md` is the same, with `/` in every path.
7. Given an unassigned ticket and a verified account, when the person confirms, then the tracker's assignee is set before the planner starts.
8. Given a ticket assigned to someone else, when `ticket plan` runs, then no agent starts and the assignee is named.
9. Given a planner answer with an empty `brief`, when it is checked, then its schema refuses it and the answer is sent back once.
10. Given a requirement no task covers, when the plan is written, then a question is shown beside the plan, the plan is still written and the exit code is the one of today.

## 🎚️ Non-functional notes

- Planning costs one strongest-tier call: the facts script exists so that the planner does not search again for what a script reads in a second.
- The plan is Markdown and renders on any Git host.
- The agent runs with read-only tools.

## 📝 Related use cases

- Before: [UC-F5-01](../../../02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)
- After: [UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)
- Group: [UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)

## ❓ Open questions

None.

---

⬅️ [UC-F5-01 Open a ticket from the roadmap](uc-f5-01-open-a-ticket-from-the-roadmap.md) · ⬆️ [Up](README.md) · ➡️ [UC-F5-03 Approve a plan](uc-f5-03-approve-a-plan.md)
