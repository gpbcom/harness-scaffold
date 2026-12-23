🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F10-01 From specifications to screenshots

# 🔀 FL-F10-01 From specifications to screenshots

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

For a project with a graphical interface, a person declares it, specifies its screens and their states, has the mock-ups generated and the screenshots taken, and keeps them fresh as the specifications change, until the check passes.

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U08](../../../01-users/personas/u08-product-designer.md), [U02](../../../01-users/personas/u02-developer.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Project starts or adds a graphical interface"] --> B["Declare the interfaces in harness.yaml"]
    B --> C{"Interface declared?"}
    C -->|no| C1["Capability off, flow ends"]
    C -->|yes| D["Specify each screen and its states"]
    D --> E{"Specification check passes?"}
    E -->|no| E1["Error: fix the pages"]
    E1 --> D
    E -->|yes| F["Generate the mock-up of every state"]
    F --> G{"Mock-ups open and hold fictional data?"}
    G -->|no| G1["Error: state failed or real data found"]
    G1 --> F
    G -->|yes| H["Review the mock-ups"]
    H --> I{"Mock-ups accepted?"}
    I -->|no| I1["Adjust the screen, entity or persona page"]
    I1 --> D
    I -->|yes| J["Take the screenshots per device and theme"]
    J --> K{"Captured?"}
    K -->|no| K1["Error: browser missing, page never settles, native toolkit"]
    K1 --> J
    K -->|yes| L["Run the mock-up and screenshot check"]
    L --> M{"Every state complete and fresh?"}
    M -->|no| M1["Error: stale or missing, redraw those"]
    M1 --> F
    M -->|yes| N["Commit the pictures with the specifications"]
    N --> O["A source changes later"]
    O --> L
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Persona
    participant H as hscaffold
    participant E as Engine specs module
    participant A as AI coding tool adapter
    participant R as Headless browser
    Persona->>H: declare the interface in harness.yaml
    Persona->>H: hscaffold spec new s
    H->>E: create the screen page
    Persona->>H: hscaffold spec gui mockups
    H->>A: generation tasks, one per state
    A-->>H: mock-up files
    Persona->>H: hscaffold spec gui screenshots
    H->>R: render each mock-up, device and theme
    R-->>H: PNG files
    Persona->>H: hscaffold spec gui check
    H->>E: compare fingerprints
    E-->>H: report
    H-->>Persona: pass or the gaps to clear
```

## 👣 Steps

1. Declare the graphical interfaces, their devices and themes ([UC-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md)). A project with none stops here ([BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).
2. Specify each screen and list every state ([UC-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md)), then check the pages ([UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)).
3. Generate the mock-up of every state from the specifications ([UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md)), with fictional data only ([BR-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md), [BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)), and review them in a browser.
4. Take the screenshots of the mock-ups per device and theme ([UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md)).
5. Check that every state is complete and fresh ([UC-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md)), in the pull request and in the done check of a ticket.
6. When a screen, entity or persona page changes, run the check: it names the stale pictures ([BR-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md)), and steps 3 and 4 redraw only those.

## 🚨 Errors

- **A page breaks the template.** The specification check names it; fix it and run again.
- **A mock-up fails to open or holds real-looking data.** It is dropped and its state named; correct the source or the data rules and redraw it.
- **No headless browser.** The command names it and offers the install; nothing is captured meanwhile.
- **A native desktop toolkit.** Its screens are reported "not captured" and the flow goes on for the others ([Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md)).
- **An agent fails or times out.** The state is reported and its old mock-up kept; run the command again.
- **A review rejects a mock-up.** The fix is made in the screen, entity or persona page, never in the HTML, which a redraw would replace.

## ❓ Open questions

[Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md): native desktop applications.

---

⬆️ [Up](README.md) · ➡️ [FL-F10-02 From an existing application to screen specifications](fl-f10-02-from-an-existing-application-to-screen-specifications.md)
