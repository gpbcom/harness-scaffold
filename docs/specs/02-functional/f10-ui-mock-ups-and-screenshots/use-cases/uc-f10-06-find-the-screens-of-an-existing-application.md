🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F10-06 Find the screens of an existing application

# 📝 UC-F10-06 Find the screens of an existing application

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md) has the tool find the screens of an existing application: from the routes the language packs scan and by driving the running application to each screen and state, and gets the list of its screens with their routes and states.

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U08](../../../01-users/personas/u08-product-designer.md).

## 🎯 Goal

The persona has the inventory of the application's screens, each with its route, its source file, its personas where known and the states reached, so that they can be captured ([UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md)) and specified ([UC-F10-08](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md)).

## ⚡ Trigger

`hscaffold adopt` on a project whose wizard answer says it has a graphical interface, or `hscaffold spec gui discover` (Proposed name) to run this step alone.

## ⏰ Frequency

Once when the project adopts the harness, then again after large changes to its screens.

## 🛫 Preconditions

- The project declares a graphical interface ([UC-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), [BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).
- The language pack of the project can scan its routes (Proposed: web frameworks of the Python and TypeScript packs).
- `gui.adopt.start-command` and `gui.adopt.base-url` are given, and test accounts are declared ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).

## 🛬 Postconditions

- **Success:** the list of screens is written as an inventory (route, file, kind web, mobile or desktop, states found) and as the screen rows of the coverage file ([E-F4-03](../../../02-functional/f04-specifications/data/e-f4-03-coverage-row.md)), each marked "(Proposed)".
- **Failure:** nothing is written to the application's folder, the application is stopped, and the screens found so far are kept in the inventory.

## 👣 Main flow

1. The persona runs `hscaffold adopt`, or `hscaffold spec gui discover`.
2. `hscaffold` checks the project declares a graphical interface ([BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).
3. The language pack scans the code for routes and screens and returns them with their files and lines ([REQ-T02-01](../../../03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)).
4. The engine starts the application with `gui.adopt.start-command` and waits until `gui.adopt.base-url` answers.
5. It signs in with each declared test account ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)) and drives the application to each route found, then to the states it can reach (empty list, error after a bad input, offline) through the capture interface ([REQ-T12-07](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md)).
6. It adds the screens it reaches that the scan did not find (links followed from the pages), within the limit `gui.adopt.max-screens` (Proposed).
7. It stops the application and writes the inventory and the coverage rows.
8. It prints the screens found, the states reached and the ones it could not reach.

## 🛤️ Alternative flows

- **1a. The application is already running.** `--base-url <url>` skips the start command (Proposed).
- **3a. No route scanner for the language.** The engine drives the running application from its first page by following links only (Proposed).
- **5a. A state needs data the test account has not.** The state is listed "not reached", with the reason, for the person to add test data.
- **5b. Several test accounts.** Each account sees its own screens; the roles are recorded so the specification can say what each persona sees.

## 🚨 Error flows

- **2a. No graphical interface.** The tool says "no graphical interface", writes nothing, and exits 0.
- **4a. The application does not start or does not answer in time.** The command's output is shown, the application is stopped, and the run exits 1.
- **5c. A sign-in fails.** The account is named (never its secret), and its screens are listed "not reached".
- **5d. An account is not marked `kind: test`.** The run refuses to start ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
- **5e. A native desktop application.** Its screens are reported "not captured" until [Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md) is answered.
- **7a. The application does not stop.** It is killed after a timeout and the run says so.

## 📏 Business rules

[BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [BR-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), [BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md).

## 🗃️ Entities

[E-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), [E-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), [E-F4-03](../../../02-functional/f04-specifications/data/e-f4-03-coverage-row.md).

## 🎛️ Commands and configuration

- `hscaffold adopt` (the wizard step) and `hscaffold spec gui discover [--base-url <url>] [--format text|json]` (Proposed).
- `harness.yaml`: `gui.adopt.start-command`, `gui.adopt.base-url`, `gui.adopt.accounts[]` (`name`, `role`, `kind`, `credential-key`), `gui.adopt.max-screens`, `gui.adopt.start-timeout-s` (Proposed). A `credential-key` names an entry of the keyring or an environment variable, never a secret ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 📁 Files written

- The screens inventory and the coverage rows under `specs.retro.folder` (Proposed). Nothing is written to the application's own folders, and the application's test database is the project's, not the tool's.

## 🪛 Adapters involved

- The language packs, to scan routes ([REQ-T02-01](../../../03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)), and the capture interface [I-T12-01](../../../03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md). The OS keyring for the accounts' credentials ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 🤖 AI involvement

None in the scan and the driving, which are deterministic. An agent may be asked to suggest the next link to follow when the engine cannot find one (Proposed), with no write tool and no real credential.

## 🖥️ Terminal screens

None: the command prints the list of screens found and, with a terminal, a progress bar of the routes reached.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold adopt or spec gui discover"] --> B{"Graphical interface declared?"}
    B -->|no| B1["No graphical interface, nothing written, exit 0"]
    B -->|yes| C{"Accounts all kind test?"}
    C -->|no| C1["Error: account named, run refused"]
    C -->|yes| D["Scan routes with the language pack"]
    D --> E{"Route scanner available?"}
    E -->|no| E1["Follow links from the first page"]
    E -->|yes| F["Start the application"]
    E1 --> F
    F --> G{"Answers before the timeout?"}
    G -->|no| G1["Error: output shown, stopped, exit 1"]
    G -->|yes| H["Sign in with each test account"]
    H --> I{"Sign-in works?"}
    I -->|no| I1["Error: account named, screens not reached"]
    I -->|yes| J["Drive to each route and state"]
    J --> K{"State reachable?"}
    K -->|no| K1["List as not reached with the reason"]
    K -->|yes| L["Record the screen and state"]
    I1 --> M["Stop the application"]
    K1 --> M
    L --> M
    M --> N{"Stopped in time?"}
    N -->|no| N1["Warning: killed after the timeout"]
    N -->|yes| O["Write the inventory and coverage rows, Proposed"]
    N1 --> O
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Persona
    participant H as hscaffold
    participant P as Language pack
    participant C as Capture interface
    participant App as Running application
    Persona->>H: hscaffold adopt
    H->>P: scan routes and screens
    P-->>H: routes, files, lines
    H->>App: start-command
    App-->>H: answers at base-url
    H->>C: sign in with a test account
    C->>App: sign in
    loop each route and state
        H->>C: drive to the screen
        C->>App: open it
        App-->>C: page
        C-->>H: reached, states
    end
    H->>App: stop
    H-->>Persona: screens found and not reached
```

## ☑️ Acceptance criteria

1. Given a sample web application with three routes, when the step runs, then the inventory has three screens, each with its route and its states.
2. Given a command-line project, when the step runs, then it says it has no graphical interface, writes nothing and exits 0.
3. Given an account without `kind: test`, when the step runs, then the run refuses to start and names the account.
4. Given the application does not answer within `gui.adopt.start-timeout-s`, when the step runs, then it exits 1 and the application's process is gone.
5. Given a run that ends, when the application's folder is compared with its state before, then nothing in it changed.
6. Given the step runs twice on the same application, when both end, then the inventories are the same.
7. Given the step runs on Windows, macOS and Linux, then the start command is run through the system's shell and the application is stopped on each.

## 🎚️ Non-functional notes

- The application is started and stopped by the tool and nothing is left running, including on Ctrl-C (Proposed).
- A secret never appears in the output or the logs ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 📝 Related use cases

[UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md) (the scan this step belongs to), [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md) (after), [UC-F10-08](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md) (the same inventory idea for routes, jobs and events), [FL-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md).

## ❓ Open questions

[Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md): native desktop applications.

---

⬅️ [UC-F10-05 Check that every screen state has a fresh mock-up and screenshot](uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md) · ⬆️ [Up](README.md) · ➡️ [UC-F10-07 Take the screenshots of an existing application](uc-f10-07-take-the-screenshots-of-an-existing-application.md)
