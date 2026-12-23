🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F10-02 From an existing application to screen specifications

# 🔀 FL-F10-02 From an existing application to screen specifications

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

For an existing application with a graphical interface, the tool finds its screens, captures them with test accounts and test data, and has an agent draw one screen specification per screen from the code and the screenshots, every statement "(Proposed)" until a person confirms it.

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U08](../../../01-users/personas/u08-product-designer.md), [U05](../../../01-users/personas/u05-product-owner.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["hscaffold adopt on an existing project"] --> B{"Graphical interface?"}
    B -->|no| B1["No graphical interface, nothing written"]
    B -->|yes| C["Declare the interface, the start command, test accounts"]
    C --> D{"Accounts all marked test?"}
    D -->|no| D1["Error: run refused, account named"]
    D -->|yes| E["Find the screens: routes and driving"]
    E --> F{"Application started and signed in?"}
    F -->|no| F1["Error: output shown, screens not reached"]
    F -->|yes| G["Capture each screen, state, device, theme"]
    G --> H{"Real data on a page?"}
    H -->|yes| H1["Error: image not saved, page named"]
    H -->|no| I["Save the screenshots"]
    I --> J["Agent draws one page per screen"]
    J --> K{"Every statement marked and sourced?"}
    K -->|no| K1["Error: page not written"]
    K -->|yes| L["Write the pages and coverage rows"]
    L --> M["Person reviews and confirms statements"]
    M --> N{"All confirmed?"}
    N -->|no| N1["Waiting, listed in the report"]
    N -->|yes| O["Screens specified, mock-ups can be drawn"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Persona
    participant H as hscaffold
    participant P as Language pack
    participant C as Capture interface
    participant App as Running application
    participant A as AI coding tool adapter
    Persona->>H: hscaffold adopt
    H->>P: scan routes
    P-->>H: routes and files
    H->>App: start and sign in with a test account
    H->>C: drive and capture each screen
    C->>App: open the screens
    C-->>H: screenshots
    H->>A: read-only agent, code and screenshots as brief
    A-->>H: pages with Proposed statements and sources
    H-->>Persona: pages written, statements waiting
    Persona->>H: confirm statements
```

## 👣 Steps

1. Run `hscaffold adopt` and answer that the project has a graphical interface ([UC-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), [BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).
2. Find the screens from the routes the language packs scan and by driving the running application ([UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md)).
3. Capture the screenshots with test accounts and test data ([UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md), [BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
4. Draw the screen specifications from the code and the screenshots, every statement "(Proposed)" ([UC-F10-08](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), [BR-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md)).
5. Review the pages and confirm what is right. From a confirmed page, the mock-ups and screenshots of [FL-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-01-from-specifications-to-screenshots.md) keep it fresh.

## 🚨 Errors

- **The application does not start or a sign-in fails.** The output or the account is named; the screens behind it are listed "not reached".
- **An account is not marked as a test one.** The run refuses to start.
- **A page holds real-looking personal data.** No image of it is saved; load test data and run again.
- **A native desktop toolkit.** Its screens are reported "not captured" ([Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md)).
- **A drawn statement cites no source.** The page is not written.
- **The agent has no AI coding tool.** A skeleton page per screen is written from the inventory.

## ❓ Open questions

[Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md): native desktop applications.

---

⬅️ [FL-F10-01 From specifications to screenshots](fl-f10-01-from-specifications-to-screenshots.md) · ⬆️ [Up](README.md)
