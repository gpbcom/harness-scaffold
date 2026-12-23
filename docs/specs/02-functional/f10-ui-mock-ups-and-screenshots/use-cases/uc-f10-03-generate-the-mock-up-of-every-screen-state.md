🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F10-03 Generate the mock-up of every screen state

# 📝 UC-F10-03 Generate the mock-up of every screen state

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U08](../../../01-users/personas/u08-product-designer.md) or a [U05](../../../01-users/personas/u05-product-owner.md) has the tool generate one HTML mock-up for every state of every screen, from the screen, entity and persona specifications, filled with fictional data and styled with the project's design tokens, then opens them in a browser to review them.

## 👤 Personas

[U08](../../../01-users/personas/u08-product-designer.md), [U05](../../../01-users/personas/u05-product-owner.md), [U02](../../../01-users/personas/u02-developer.md).

## 🎯 Goal

Every state listed in a screen page has its mock-up file, one per persona who sees it differently and per device, that opens in a browser with no error and shows only fictional data ([BR-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md), [BR-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md), [BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).

## ⚡ Trigger

The command `hscaffold spec gui mockups [--screen <ID>] [--state <state>] [--persona <ID>] [--interface <name>] [--force]` (Proposed name; the phase P3 sets the folder in the ticket), run by a person, by an agent or by the flow [FL-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-01-from-specifications-to-screenshots.md).

## ⏰ Frequency

After a screen page, an entity, a persona or the design tokens change; at least once per screen, and in every pull request that changes a source.

## 🛫 Preconditions

- A graphical interface is declared ([UC-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md)) and the screen pages list their states ([UC-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md)).
- An AI coding tool is installed and configured, because the generation is an agent task (T3.10).
- The entity and persona pages the screens link exist.

## 🛬 Postconditions

- **Success:** for each state to draw, one mock-up file exists at its path, carrying the fingerprint of its sources. A second run changes no file.
- **Failure:** no half-written file is left: a mock-up is written whole or not at all, and the failing state is named. The mock-ups already written stay.

## 👣 Main flow

1. The persona runs `hscaffold spec gui mockups`.
2. `hscaffold` checks the capability is on ([BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)) and reads the declared interfaces, devices and design tokens.
3. The engine lists the states of every screen page, with their personas, entities and devices ([E-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md)).
4. For each state it computes the fingerprint of its sources ([BR-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md)) and skips a state whose mock-up is fresh.
5. For each remaining state, the orchestrator starts a generation task through the AI coding tool adapter with the screen page, the entity pages, the persona page, the design tokens and the fictional data rules as its brief ([REQ-T06-02](../../../03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)). Tasks run in parallel up to the orchestrator's limit.
6. The agent writes the HTML file for the state, the device and the persona, with data drawn from the entities ([BR-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md)).
7. The engine checks each file: it is well-formed, opens in a headless browser with no console error or failed request ([REQ-T12-01](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md)), and the visible text holds no real-looking personal data ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
8. The engine writes the fingerprint into the file and prints the list of files written, kept and failed.

## 🛤️ Alternative flows

- **1a. One screen or one state.** `--screen S-F6-01 --state empty` draws that one.
- **1b. Redraw.** `--force` redraws a fresh mock-up (Proposed).
- **4a. No change.** Every mock-up is fresh: nothing is generated and the command exits 0.
- **5a. No AI coding tool configured.** The command writes a skeleton mock-up per state (title, states, fields, tokens) with the placeholders marked, and says an agent is needed to fill them (Proposed).
- **6a. A screen shown to every persona the same way.** One mock-up per state and device.

## 🚨 Error flows

- **2a. No interface declared.** The command says the capability is off and exits 0 with nothing written ([BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).
- **3a. A screen page has no States section or an unknown state.** The page and line are named and that screen is skipped.
- **5b. The agent fails or times out.** The state is reported as failed, its old mock-up (if any) is kept, and the others continue.
- **7a. The mock-up does not open cleanly.** The file is not kept, the console message is printed, and the task is retried once (Proposed) before it is reported as failed.
- **7b. Real-looking personal data in the text.** The file is not kept, the text and the state are named, and the run exits 1 ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
- **7c. No headless browser installed.** The command names the browser it needs, offers to install it, and exits 2 ([REQ-T12-01](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md)).

## 📏 Business rules

[BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [BR-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md), [BR-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md), [BR-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md), [BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).

## 🗃️ Entities

[E-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), [E-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), [E-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md), [E-F4-01](../../../02-functional/f04-specifications/data/e-f4-01-specification-page.md).

## 🎛️ Commands and configuration

- `hscaffold spec gui mockups [--screen <ID>] [--state <state>] [--persona <ID>] [--interface <name>] [--force] [--format text|json]` (Proposed).
- `harness.yaml`: `gui.mockups.folder`, `gui.interfaces[].design-tokens`, `gui.default-language`, `gui.fictional-data`, `gui.privacy` (Proposed).

## 📁 Files written

- The mock-up files under `gui.mockups.folder`, and the shared assets (fonts, tokens as CSS) beside them. Nothing outside the project.

## 🪛 Adapters involved

- The AI coding tool adapter of the project, to start the generation agents ([REQ-T06-02](../../../03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)).
- The rendering of [I-T12-01](../../../03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) to check each file opens. No Git host or project-management adapter.

## 🤖 AI involvement

- The agent writes each mock-up from the specifications only. It may not invent a field, a state or a persona the specifications do not hold ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)), may not use real data, and has no write tool outside the mock-ups folder (Proposed).
- The engine, not the agent, checks the file opens and holds no real-looking data.

## 🖥️ Terminal screens

[S-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md) shows the list of files written and the checks.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold spec gui mockups"] --> B{"Interface declared?"}
    B -->|no| B1["Capability off, nothing written, exit 0"]
    B -->|yes| C{"Browser installed?"}
    C -->|no| C1["Error: name the browser, exit 2"]
    C -->|yes| D["List the states of every screen"]
    D --> E{"Screen page and states valid?"}
    E -->|no| E1["Error: page and line, screen skipped"]
    E -->|yes| F["Compute the fingerprint of the sources"]
    F --> G{"Mock-up fresh?"}
    G -->|yes| G1["Keep it, nothing generated"]
    G -->|no| H{"AI tool configured?"}
    H -->|no| H1["Write a skeleton mock-up, say an agent is needed"]
    H -->|yes| I["Start a generation task for the state"]
    I --> J{"Agent finished?"}
    J -->|no| J1["Error: state failed, old mock-up kept"]
    J -->|yes| K{"Opens with no console error?"}
    K -->|no| K1["Error: retry once, then state failed"]
    K -->|yes| L{"Only fictional data?"}
    L -->|no| L1["Error: file dropped, text and state named, exit 1"]
    L -->|yes| M["Write the fingerprint and keep the file"]
    G1 --> N["Print written, kept, failed"]
    H1 --> N
    M --> N
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Persona
    participant H as hscaffold
    participant E as Engine specs module
    participant O as Orchestrator
    participant A as AI coding tool adapter
    participant R as Headless browser
    Persona->>H: hscaffold spec gui mockups
    H->>E: list states and fingerprints
    E-->>H: states to draw
    H->>O: one generation task per state
    O->>A: start agent with the specifications as brief
    A-->>O: mock-up HTML
    O->>R: open the file
    R-->>O: console and requests
    O->>E: scan visible text for real data
    E-->>O: clean or finding
    O-->>H: written, kept, failed
    H-->>Persona: report
```

## ☑️ Acceptance criteria

1. Given a sample project with two screens of three states each, when the command runs, then six mock-up files exist and each opens in a headless browser with no console error.
2. Given the files of criterion 1, when the command runs again, then no file changes.
3. Given a sample that plants an e-mail address on a real domain in a mock-up, when the command runs, then the file is not kept and the run exits 1 naming the state.
4. Given a project with no declared interface, when the command runs, then it exits 0, says the capability is off and writes nothing.
5. Given a persona page changes, when the command runs, then only the mock-ups of that persona are redrawn.
6. Given a state marked `images: none`, when the command runs, then no mock-up is drawn for it.
7. Given the same inputs, when the command runs on Windows, macOS and Linux, then the mock-ups are valid on each.

## 🎚️ Non-functional notes

- Generation tasks run in parallel up to the orchestrator's limit; a project of 100 states needs no more than the agent runs it asks for (cost limits wait for the owner's decision on agent runs, [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md)).
- The files hold no script that reaches the network and no external URL.
- Mock-ups hold the text of fictional personas only, in the language the persona uses.

## 📝 Related use cases

[UC-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md) (before), [UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) (after), [UC-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md), [FL-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-01-from-specifications-to-screenshots.md).

## ❓ Open questions

[Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md): the cost limits of agent runs, which bound the generation.

---

⬅️ [UC-F10-02 Specify a screen and its states](uc-f10-02-specify-a-screen-and-its-states.md) · ⬆️ [Up](README.md) · ➡️ [UC-F10-04 Take the screenshots of the mock-ups](uc-f10-04-take-the-screenshots-of-the-mock-ups.md)
