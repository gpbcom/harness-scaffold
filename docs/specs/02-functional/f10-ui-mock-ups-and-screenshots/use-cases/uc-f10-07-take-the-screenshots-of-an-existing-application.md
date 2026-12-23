🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F10-07 Take the screenshots of an existing application

# 📝 UC-F10-07 Take the screenshots of an existing application

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md) or a [U08](../../../01-users/personas/u08-product-designer.md) has the tool take a screenshot of every screen and state found in an existing application, at each device size and theme, with test accounts and test data only, so that the application's screens are pictured before they are specified.

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U08](../../../01-users/personas/u08-product-designer.md).

## 🎯 Goal

Every screen and state of the inventory ([UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md)) has a screenshot per device and theme, taken from the running application with test data, stable between runs, and none shows real personal data ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md), [E-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md)).

## ⚡ Trigger

`hscaffold adopt` after the screens are found, or `hscaffold spec gui capture [--screen <route>] [--device <name>] [--theme <name>]` (Proposed name).

## ⏰ Frequency

Once when the project adopts the harness, then when the persona wants fresh pictures of the application.

## 🛫 Preconditions

- The inventory of screens exists ([UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md)).
- Test accounts are declared `kind: test`, and test data is loaded in the application's test environment by the project ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
- A headless browser is installed.

## 🛬 Postconditions

- **Success:** one PNG per screen, state, device and theme, with `origin: application` in the manifest, and a capture log with no secret. A second run changes no file if the application's data and code did not change.
- **Failure:** screenshots already taken stay; each failing screen is named; the application is stopped.

## 👣 Main flow

1. The persona runs `hscaffold spec gui capture`.
2. `hscaffold` checks the interface is declared, reads the inventory, and checks every account is `kind: test` ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
3. It starts the application ([UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) step 4) and signs in with the account of each persona.
4. For each screen, state, device and theme, the engine drives the application to the state ([REQ-T12-07](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md)), sets the size, the theme, the fonts, the clock and the locale ([REQ-T12-06](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)), and waits for the page to settle.
5. It scans the visible text for real-looking personal data and stops the capture of a page that holds some ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
6. It writes the PNG and the manifest row, with the account's name and the application's route.
7. It stops the application and prints the screenshots taken, failed and not reached.

## 🛤️ Alternative flows

- **1a. One screen, device or theme.** The options narrow the run.
- **2a. The application is already running.** `--base-url <url>` skips the start.
- **4a. A mobile device.** The page is captured with mobile emulation ([REQ-T12-03](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md)).
- **4b. A desktop application with a web engine** (Electron, Tauri). It is captured through its web engine ([REQ-T12-04](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md)).

## 🚨 Error flows

- **2b. An account is not `kind: test`, or has no kind.** The run refuses to start and names the account.
- **3a. The application does not start, or a sign-in fails.** As [UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md): output shown, account named, nothing saved for it.
- **4c. The page never settles.** After the timeout the screenshot is reported failed with the request that did not finish.
- **5a. Real-looking personal data is on the page.** No image is saved, and the page, the text and the account are named, with a hint to use test data. The run exits 1.
- **4d. A native desktop toolkit.** Not captured, reported, no failure ([Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md)).
- **6a. A secret in the page's text** (a token shown on screen). The image is not saved and the type of value is named, never the value.

## 📏 Business rules

[BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [BR-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md).

## 🗃️ Entities

[E-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), [E-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md).

## 🎛️ Commands and configuration

- `hscaffold spec gui capture [--screen <route>] [--device <name>] [--theme <name>] [--base-url <url>] [--format text|json]` (Proposed).
- `harness.yaml`: `gui.adopt.*` as in [UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md), `gui.interfaces[].devices[]`, `gui.interfaces[].themes`, `gui.capture.*`, `gui.privacy` (Proposed).

## 📁 Files written

- The PNG files and the manifest under `gui.screenshots.folder`, and the capture log. Nothing is written in the application.

## 🪛 Adapters involved

- The capture interface [I-T12-01](../../../03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md); the OS keyring or environment variables for the account credentials ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 🤖 AI involvement

None: no agent drives the capture or looks at the pictures. The scan for personal data is deterministic.

## 🖥️ Terminal screens

[S-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md) shows the screenshots taken and failed, with an "application" origin.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold spec gui capture"] --> B{"Interface declared and inventory present?"}
    B -->|no| B1["Error: nothing to capture, exit 0 or 2"]
    B -->|yes| C{"Every account kind test?"}
    C -->|no| C1["Error: account named, run refused"]
    C -->|yes| D["Start the application"]
    D --> E{"Started and signed in?"}
    E -->|no| E1["Error: output shown or account named"]
    E -->|yes| F["Drive to a screen, state, device, theme"]
    F --> G{"Native toolkit?"}
    G -->|yes| G1["Reported not captured, Q13"]
    G -->|no| H["Fix size, theme, fonts, clock, locale"]
    H --> I{"Page settles in time?"}
    I -->|no| I1["Error: request named, no file"]
    I -->|yes| J{"Real personal data or secret on the page?"}
    J -->|yes| J1["Error: no image saved, page named, exit 1"]
    J -->|no| K["Write the PNG and manifest row"]
    K --> L["Stop the application, print the result"]
    G1 --> L
    I1 --> L
    J1 --> L
    E1 --> L
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Persona
    participant H as hscaffold
    participant K as Keyring or environment
    participant C as Capture interface
    participant App as Running application
    Persona->>H: hscaffold spec gui capture
    H->>H: check accounts are kind test
    H->>App: start-command
    H->>K: read the account credential
    K-->>H: credential, never printed
    H->>C: sign in
    loop each screen, state, device, theme
        H->>C: drive and capture with fixed settings
        C->>App: open the screen
        App-->>C: page
        C-->>H: PNG and visible text
        H->>H: scan the text for real data
        H->>H: write the PNG and manifest row
    end
    H->>App: stop
    H-->>Persona: taken, failed, not reached
```

## ☑️ Acceptance criteria

1. Given the sample application of [UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md), when the capture runs, then one screenshot exists per screen, state, device and theme.
2. Given the screenshots of criterion 1 and an unchanged application, when the capture runs again, then the files are identical.
3. Given an account declared `kind: real`, when the capture runs, then it refuses to start and says so, and no application is started.
4. Given a page that shows an e-mail address on a real domain, when the capture runs, then no image of that page is saved and the run exits 1.
5. Given the run, when its output and log files are read, then they hold no password or token.
6. Given the run ends or is interrupted, when the processes are listed, then no application or browser process of the run remains.
7. Given a Windows, a macOS and a Linux machine, when the capture runs on the sample application, then it succeeds on each.

## 🎚️ Non-functional notes

- Test data is the project's responsibility: the tool refuses what it can recognise as real and records the account used, and cannot prove data is fictional ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
- Credentials come from the keyring or the environment and never from `harness.yaml` ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 📝 Related use cases

[UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) (before), [UC-F10-08](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md) (after), [UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) (the same capture of a mock-up), [FL-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md).

## ❓ Open questions

[Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md): native desktop applications.

---

⬅️ [UC-F10-06 Find the screens of an existing application](uc-f10-06-find-the-screens-of-an-existing-application.md) · ⬆️ [Up](README.md) · ➡️ [UC-F10-08 Draw the screen specifications from the code and the screenshots](uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md)
