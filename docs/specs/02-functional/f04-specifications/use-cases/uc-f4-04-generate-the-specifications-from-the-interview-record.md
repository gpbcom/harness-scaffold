🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F4-04 Generate the specifications from the interview record

# 📝 UC-F4-04 Generate the specifications from the interview record

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U05](../../../01-users/personas/u05-product-owner.md) or a [U01](../../../01-users/personas/u01-team-lead.md) generates the specifications of a project from the confirmed interview record, `INTERVIEW.md` ([E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)): spec-writer then spec-reviewer agents, started by the orchestrator, create the pages through `hscaffold spec new`, each answer becoming a decision page and each open topic a question page, and `hscaffold spec check` runs until it prints nothing. The interview itself is [F11](../../../02-functional/f11-requirements-interview/README.md), decided by [D30](../../../06-decisions/product/d30-requirements-interview-skill.md) (it answers [Q6](../../../07-questions/q6-specification-interview-module.md)).

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U01](../../../01-users/personas/u01-team-lead.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🎯 Goal

The pages of the project (decisions, open questions, personas, capabilities, use cases, rules, entities, requirements and non-functional topics) exist in the folder, each created with its next free ID, each stating only what the record states, and the specification check prints nothing.

## ⚡ Trigger

The command `hscaffold spec generate --from INTERVIEW.md` (Proposed name), once the record is confirmed ([UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)).

## ⏰ Frequency

Once after the first interview, then once after each revisited topic ([UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)): pages already generated are kept and only the new or changed answers are written (Proposed).

## 🛫 Preconditions

- The specifications folder exists ([UC-F4-01](../../../02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md)).
- `INTERVIEW.md` exists and is confirmed by the person ([UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)). An unconfirmed record is refused ([BR-F11-06](../../../02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md)).
- An AI coding tool adapter is configured, and the orchestrator can start agents ([REQ-T06-02](../../../03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)).
- Delivered in P5, by the ticket T5.13 "Specifications generated from `INTERVIEW.md` by writer and reviewer agents".

## 🛬 Postconditions

- **Success:** every answer is a decision page, every topic left open a question page, the functional answers gave personas, capabilities, use cases, rules and entities, the technical answers gave requirements and non-functional pages. What the record marks "(Proposed)" stays "(Proposed)". `hscaffold spec check` prints nothing.
- **Failure or stop:** the pages already written stay and are listed; a second run continues without creating a second page for an item that has one.

## 👣 Main flow

1. The persona runs `hscaffold spec generate --from INTERVIEW.md`.
2. The engine checks that the record is confirmed and reads its topics, answers, decisions, proposals and open topics.
3. The orchestrator starts a spec-writer agent per group of topics, in waves, through the AI coding tool adapter ([D13](../../../06-decisions/technical/d13-engine-orchestrator.md)).
4. Each writer creates its pages through `hscaffold spec new` ([UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md)): a decision page per answer, a question page per open topic, then the pages of the functional and technical answers.
5. Each writer fills every section of the template from the record only. What the record marks Proposed stays "(Proposed)", and nothing is stated that the record does not state ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [BR-F11-06](../../../02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md)).
6. A spec-reviewer agent reads each page against the record, removes or marks any unsourced statement, and checks that every use case and flow has its flowcharts ([BR-F4-07](../../../02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)).
7. The engine runs `hscaffold spec check` ([UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)) and gives the findings back to the agents until it prints nothing.
8. The engine prints the list of the pages created and of the "(Proposed)" items for the owner to confirm.

## 🛤️ Alternative flows

- **1a. Existing project.** The record comes from [UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md); pages already covering an item are kept, and the coverage of the code is [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md).
- **2a. Topics not asked.** A topic the record marks "not asked" (for example screens in a project with no graphical interface) generates no page.
- **4a. A page exists for the item.** It is not created twice: the writer updates it from the record.
- **7a. The check keeps failing after the agents' tries.** The run stops, lists the findings, and leaves the pages for the person.

## 🚨 Error flows

- **2b. `INTERVIEW.md` is missing, unreadable or not confirmed.** The command names the file and the step that confirms it ([UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)), and writes nothing. Exit code 2 (Proposed).
- **3a. No AI coding tool is available.** The command names the tool it needs and stops.
- **5a. A writer states a fact the record does not.** The reviewer flags it, and it is rewritten "(Proposed)" or removed; the findings list it as unsourced ([UC-F4-07](../../../02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md)).
- **3b. The agents run out of budget.** The orchestrator stops the run and keeps the pages written ([REQ-T06-08](../../../03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md)).

## 📏 Business rules

[BR-F4-01](../../../02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F4-02](../../../02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [BR-F4-03](../../../02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), [BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [BR-F4-07](../../../02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md), [BR-F11-06](../../../02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md).

## 🗃️ Entities

[E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md) (read), [E-F4-01](../../../02-functional/f04-specifications/data/e-f4-01-specification-page.md), [E-F4-02](../../../02-functional/f04-specifications/data/e-f4-02-specification-id.md) (created).

## 🎛️ Commands and configuration

- `hscaffold spec generate --from <record> [--owner <owner>]` (Proposed). It calls `hscaffold spec new` and `hscaffold spec check`.
- `harness.yaml`: `specs.folder`, `specs.interview.record` (the record's path, default `docs/INTERVIEW.md`, Proposed key).

## 📁 Files written

- The new pages, their Contents rows and the findings of the run ([UC-F4-07](../../../02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md)). Never `INTERVIEW.md`, and nothing in the user's scope.

## 🪛 Adapters involved

- The AI coding tool adapter of the project, in headless mode ([D13](../../../06-decisions/technical/d13-engine-orchestrator.md)). No Git host or project-management adapter.

## 🤖 AI involvement

The writer agents draft the pages from the record and the reviewer agents check them against it. They never take a decision for the owner, never state a point the record does not, never change the record, and never number a page or write a navigation link by hand.

## 🖥️ Terminal screens

The progress of the run ([REQ-T09-01](../../../03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md)) and the report of [S-F4-01](../../../02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run spec generate from INTERVIEW.md"] --> B{"Record exists and confirmed?"}
    B -->|no| B1["Error: name the file and the confirm step"]
    B1 --> X1["Exit code 2, nothing written"]
    B -->|yes| C{"AI coding tool available?"}
    C -->|no| C1["Error: name the tool needed"]
    C1 --> X2["Stop"]
    C -->|yes| D["Orchestrator starts a writer per group of topics"]
    D --> E["Create pages with spec new"]
    E --> F{"Page exists for the item?"}
    F -->|yes| F1["Update it from the record"]
    F -->|no| F2["Decision per answer, question per open topic, other pages"]
    F1 --> G["Fill from the record, Proposed stays Proposed"]
    F2 --> G
    G --> H{"Budget left?"}
    H -->|no| H1["Stop the run, keep the pages"]
    H1 --> X3["Report to the person"]
    H -->|yes| I["Reviewer checks pages against the record"]
    I --> J{"Unsourced statement?"}
    J -->|yes| J1["Mark it Proposed or remove it"]
    J -->|no| K["Run spec check"]
    J1 --> K
    K --> L{"Prints nothing?"}
    L -->|no| M{"Tries left?"}
    M -->|yes| G
    M -->|no| M1["List the findings for the person"]
    L -->|yes| N["List the pages and the Proposed items"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Persona
    participant H as hscaffold
    participant O as Orchestrator
    participant W as Writer agents
    participant R as Reviewer agents
    participant F as Specifications folder
    Persona->>H: hscaffold spec generate --from INTERVIEW.md
    H->>H: check the record is confirmed
    H->>O: start the generation run
    O->>W: brief and the topics of the record
    W->>F: hscaffold spec new, fill the pages
    O->>R: review the pages against the record
    R->>F: fix unsourced statements
    loop Until the check prints nothing
        H->>F: hscaffold spec check
        F-->>W: findings to fix
    end
    O-->>Persona: pages created and Proposed items to confirm
```

## ☑️ Acceptance criteria

1. Given a confirmed record with four answers and two open topics, when the command runs, then four decision pages and two question pages exist, each with its next free ID.
2. Given a record that marks an item Proposed, when the page is written, then the item reads "(Proposed)".
3. Given a statement in a page that the record does not state, when the reviewer runs, then it is marked "(Proposed)" or removed and listed as unsourced.
4. Given an unconfirmed record, when the command runs, then it writes nothing and exits with 2.
5. Given the run ends, when `hscaffold spec check` runs, then it prints nothing.
6. Given the command is run twice on the same record, when it ends, then no page is duplicated, on Windows, macOS and Linux.
7. Given no AI coding tool, when the command runs, then it writes nothing and names the tool needed.

## 🎚️ Non-functional notes

- The record leaves the machine only through the AI coding tool the project chose.
- The cost of the run is counted like any agent run ([REQ-T06-07](../../../03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)).

## 📝 Related use cases

[UC-F4-01](../../../02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md), [UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), [UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), [UC-F4-07](../../../02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md), [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md) (confirms the record), [UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md), [FL-F4-01](../../../02-functional/f04-specifications/flows/fl-f4-01-specify-a-project.md).

## ❓ Open questions

None: [Q6](../../../07-questions/q6-specification-interview-module.md) is answered yes by [D30](../../../06-decisions/product/d30-requirements-interview-skill.md). The command name and the keys are proposals of the ticket T5.13.

---

⬅️ [UC-F4-03 Check the specifications](uc-f4-03-check-the-specifications.md) · ⬆️ [Up](README.md) · ➡️ [UC-F4-05 Specify existing code from the code](uc-f4-05-specify-existing-code-from-the-code.md)
