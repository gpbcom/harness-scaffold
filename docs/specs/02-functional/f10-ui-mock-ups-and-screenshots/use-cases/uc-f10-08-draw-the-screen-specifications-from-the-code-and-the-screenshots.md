🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F10-08 Draw the screen specifications from the code and the screenshots

# 📝 UC-F10-08 Draw the screen specifications from the code and the screenshots

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md) has an agent draw one screen specification page per screen found, from the code and the screenshots, with each state listed and every statement marked "(Proposed)" and citing the file or the screenshot that shows it, then reviews and confirms them.

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U08](../../../01-users/personas/u08-product-designer.md), [U05](../../../01-users/personas/u05-product-owner.md).

## 🎯 Goal

Each screen of the existing application has a screen page in the format of [UC-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), its states from what the application shows, and a coverage row, all waiting for a person's confirmation ([BR-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md)).

## ⚡ Trigger

`hscaffold adopt` after the screenshots, or `hscaffold spec gui draw [--screen <route>]` (Proposed name).

## ⏰ Frequency

Once per screen when the project adopts the harness, then when a screen changes.

## 🛫 Preconditions

- The inventory and the screenshots exist ([UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md), [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md)).
- An AI coding tool is configured ([REQ-T06-02](../../../03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)).
- The specifications folder exists ([UC-F4-01](../../../02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md)).

## 🛬 Postconditions

- **Success:** one page per screen, with the next free ID, the template's sections in order and none blank, a States section from the states reached, every statement "(Proposed)" with its source, and its status `🔄 drawn from the code`. A coverage row covers each screen ([E-F4-03](../../../02-functional/f04-specifications/data/e-f4-03-coverage-row.md)).
- **Failure:** a page whose statement cites no source is not written; no page replaces a page a person confirmed.

## 👣 Main flow

1. The persona runs `hscaffold spec gui draw`.
2. `hscaffold` reads the inventory and the screenshots' manifest.
3. For each screen, the orchestrator creates the page with its next free ID ([UC-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), with the status of a drawn page, [UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md)) and starts a read-only agent through the AI coding tool adapter, with the route's source files, the screenshots and the template as its brief ([REQ-T06-02](../../../03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)).
4. The agent writes the sections from what it sees: purpose, personas where the accounts show them, fields and columns, actions, and one row of States per state reached, each statement marked "(Proposed)" and followed by `Source: <file>#L<line>` or `Source: <screenshot>`.
5. The engine checks the page: the template's sections ([BR-F4-03](../../../02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md)), every statement marked and sourced ([BR-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md)), every source a file or screenshot that exists, and only states of the inventory.
6. It writes a coverage row for each screen, with the page as `covered-by` ([E-F4-03](../../../02-functional/f04-specifications/data/e-f4-03-coverage-row.md)).
7. It prints the pages written, those refused, and how many statements wait for confirmation ([S-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md)).
8. The persona reviews each page and removes the "(Proposed)" mark of the statements they confirm.

## 🛤️ Alternative flows

- **1a. One screen.** `--screen /customers` draws only that page.
- **3a. A page already drawn.** The new draft is written as a proposal beside it (Proposed) and a confirmed statement is never overwritten.
- **4a. A state seen only in the screenshots.** It is listed with `Source: <screenshot>`.
- **8a. The persona rejects a statement.** They delete it, and the next draw does not bring it back if it is in the page's rejected list (Proposed).

## 🚨 Error flows

- **2a. No inventory or no screenshots.** The command says which step to run first, and exits 2.
- **3b. No AI coding tool.** The command writes a skeleton page per screen from the inventory only, with its routes, files and states, and says an agent is needed for the rest.
- **4b. The agent tries to write outside the specifications folder.** The write is refused and the run fails ([REQ-T06-02](../../../03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)).
- **5a. A statement cites no source, or a source that does not exist.** The page is not written and the statement is named. The agent retries once (Proposed).
- **5b. The page breaks the template's sections.** [UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md) reports the page and line.
- **8b. A "(Proposed)" mark left after the review.** Listed as waiting in the report; no error.

## 📏 Business rules

[BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [BR-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), [BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md), [BR-F4-03](../../../02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), [BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [BR-F4-05](../../../02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md).

## 🗃️ Entities

[E-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), [E-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md), [E-F4-01](../../../02-functional/f04-specifications/data/e-f4-01-specification-page.md), [E-F4-03](../../../02-functional/f04-specifications/data/e-f4-03-coverage-row.md).

## 🎛️ Commands and configuration

- `hscaffold spec gui draw [--screen <route>] [--format text|json]` (Proposed).
- `harness.yaml`: `specs.folder`, `specs.retro.folder`, `gui.interfaces[].screens-owner` (Proposed).

## 📁 Files written

- The screen pages under the owner's folder, their Contents rows, and the coverage rows. Nothing in the application's code.

## 🪛 Adapters involved

- The AI coding tool adapter ([REQ-T06-02](../../../03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)) and the language packs, which give the route's files ([REQ-T02-01](../../../03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)).

## 🤖 AI involvement

- The agent drafts the page from the code and the screenshots only, never from what it thinks the application should do ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)). It may not remove a mark, confirm a page, or write outside the specifications folder (Proposed).
- It reads screenshots taken with test data only ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
- The engine, not the agent, checks the sources and the sections.

## 🖥️ Terminal screens

[S-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold spec gui draw"] --> B{"Inventory and screenshots exist?"}
    B -->|no| B1["Error: name the step to run first, exit 2"]
    B -->|yes| C["Create the page with its next free ID"]
    C --> D{"AI coding tool configured?"}
    D -->|no| D1["Write a skeleton page, say an agent is needed"]
    D -->|yes| E["Start a read-only agent with the code and screenshots"]
    E --> F{"Writes only in the specifications folder?"}
    F -->|no| F1["Error: write refused, run fails"]
    F -->|yes| G["Agent drafts the sections and the states"]
    G --> H{"Every statement marked and sourced?"}
    H -->|no| H1["Error: statement named, retry once, page not written"]
    H -->|yes| I{"Template sections in order?"}
    I -->|no| I1["Error: page and line reported"]
    I -->|yes| J["Write the page and the coverage row"]
    D1 --> K["Print pages written, refused, waiting"]
    J --> K
    K --> L["Person reviews"]
    L --> M{"Statement correct?"}
    M -->|yes| M1["Remove the Proposed mark"]
    M -->|no| M2["Edit or delete the statement"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Persona
    participant H as hscaffold
    participant E as Engine specs module
    participant O as Orchestrator
    participant A as AI coding tool adapter
    Persona->>H: hscaffold spec gui draw
    H->>E: read inventory and manifest
    E-->>H: screens, files, screenshots
    H->>E: create the page, next free ID
    H->>O: one drawing task per screen
    O->>A: start a read-only agent with the brief
    A-->>O: page text with Proposed statements and sources
    O->>E: check sections, marks, sources
    E-->>O: accepted or refused
    O->>E: write the page and the coverage row
    H-->>Persona: pages written, refused, waiting
    Persona->>E: confirm statements by removing the marks
```

## ☑️ Acceptance criteria

1. Given the sample application of [UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md), when the command runs, then one page per screen exists, each statement marked "(Proposed)" with its source.
2. Given a drawn page, when `hscaffold spec check` runs, then it passes ([UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)).
3. Given a statement with no source, when the page is checked, then the page is not written and the statement is named.
4. Given an agent that tries to write outside the specifications folder, when it does, then the write is refused and the run fails, leaving the folder unchanged.
5. Given a page a person confirmed, when the command runs again, then the confirmed statements are unchanged.
6. Given a screen drawn, when the coverage check runs ([UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md)), then the screen's row names its page.
7. Given the command runs on Windows, macOS and Linux, then the pages are identical in structure and use forward-slash links.

## 🎚️ Non-functional notes

- The drawing is the costliest step of adoption: its cost limits wait for [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md).
- The pages hold no real personal data: they cite screenshots taken with test data only ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).

## 📝 Related use cases

[UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md), [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md) (before), [UC-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md) (the page a person would write), [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md) (the same idea for routes, jobs and events), [FL-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md).

## ❓ Open questions

[Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md): the cost limits of agent runs.

---

⬅️ [UC-F10-07 Take the screenshots of an existing application](uc-f10-07-take-the-screenshots-of-an-existing-application.md) · ⬆️ [Up](README.md)
