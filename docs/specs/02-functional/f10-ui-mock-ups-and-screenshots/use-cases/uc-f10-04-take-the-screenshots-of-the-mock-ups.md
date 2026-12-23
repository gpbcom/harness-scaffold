🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F10-04 Take the screenshots of the mock-ups

# 📝 UC-F10-04 Take the screenshots of the mock-ups

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U08](../../../01-users/personas/u08-product-designer.md) or the CI has the tool render every mock-up with a headless browser, at each device size and in each theme of its interface, and write one screenshot per state, device and theme, identical when taken twice.

## 👤 Personas

[U08](../../../01-users/personas/u08-product-designer.md), [U05](../../../01-users/personas/u05-product-owner.md), [U02](../../../01-users/personas/u02-developer.md).

## 🎯 Goal

Every mock-up has its screenshots for each declared device and theme, stable from one run and one machine to the next, ready for the documentation and for review ([BR-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md), [BR-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [REQ-T12-06](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)).

## ⚡ Trigger

The command `hscaffold spec gui screenshots [--screen <ID>] [--device <name>] [--theme <name>] [--force]` (Proposed name), run by a person, by CI, or by the flow [FL-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-01-from-specifications-to-screenshots.md).

## ⏰ Frequency

After mock-ups are drawn or redrawn, and in every pull request that changes a source. Taking them twice is routine, since it changes nothing.

## 🛫 Preconditions

- Mock-ups exist ([UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md)).
- A headless browser is installed.

## 🛬 Postconditions

- **Success:** one PNG per mock-up, device and theme, named after them, with the fingerprint of its sources in `gui-manifest.json`. A second run changes no byte of any file.
- **Failure:** the screenshots already written stay; each failing one is named; a partial file is deleted.

## 👣 Main flow

1. The persona runs `hscaffold spec gui screenshots`.
2. `hscaffold` reads the interfaces, devices and themes, and lists the mock-ups with their fingerprints.
3. For each mock-up, device and theme, the engine computes the fingerprint (mock-up, device, theme, capture settings) and skips a screenshot that is fresh ([BR-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md)).
4. It starts the headless browser with the capture settings: the device's size, mobile emulation for a mobile device ([REQ-T12-03](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md)), the theme, fixed fonts, no animation, a fixed clock and locale ([REQ-T12-06](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)).
5. It opens the mock-up, waits until fonts and images are loaded, and captures the page ([REQ-T12-02](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md), [REQ-T12-05](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md)).
6. It writes the PNG and records the fingerprint in the manifest.
7. It prints the screenshots written, kept and failed.

## 🛤️ Alternative flows

- **1a. One device or theme.** `--device mobile --theme dark` takes only those.
- **1b. A desktop interface on a web engine.** The application's mock-ups are rendered as web pages, and the capture of the running application goes through its web engine ([REQ-T12-04](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md)).
- **3a. Everything fresh.** Nothing is captured and the command exits 0.
- **4a. Parallel capture.** Captures run in parallel browser pages up to a limit (Proposed: the number of CPU cores).

## 🚨 Error flows

- **2a. No interface declared.** The capability is off, nothing is written, exit 0 ([BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).
- **2b. A mock-up listed has no file.** The state is named and the check of [UC-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md) fails; the command goes on with the others.
- **4b. No headless browser.** The command names it, offers the install, exits 2.
- **4c. A desktop interface on a native toolkit.** Its screens are reported "not captured" and the run does not fail on them, until [Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md) is answered.
- **5a. The page loads slowly or never settles.** After a timeout (`gui.capture.timeout-s`, Proposed) the screenshot is reported failed with the page and the request that did not finish; no file is written.
- **5b. Real-looking personal data on the page.** The screenshot is not saved ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
- **6a. The folder is not writable.** The reason is printed and the manifest is not changed.

## 📏 Business rules

[BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [BR-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md), [BR-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md).

## 🗃️ Entities

[E-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), [E-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md), [E-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md).

## 🎛️ Commands and configuration

- `hscaffold spec gui screenshots [--screen <ID>] [--device <name>] [--theme <name>] [--force] [--format text|json]` (Proposed).
- `harness.yaml`: `gui.interfaces[].devices[]`, `gui.interfaces[].themes`, `gui.screenshots.folder`, `gui.capture.clock`, `gui.capture.locale`, `gui.capture.timezone`, `gui.capture.timeout-s` (Proposed).

## 📁 Files written

- The PNG files under `gui.screenshots.folder` and the manifest `gui-manifest.json`. The browser's temporary profile is removed when the run ends.

## 🪛 Adapters involved

- The capture interface [I-T12-01](../../../03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) (headless browser). No Git host, project-management or AI adapter: the capture is deterministic.

## 🤖 AI involvement

None: no agent takes or judges a screenshot. An agent that changed a source runs the command and commits the result.

## 🖥️ Terminal screens

[S-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md) shows the screenshots written, kept and failed.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold spec gui screenshots"] --> B{"Interface declared?"}
    B -->|no| B1["Capability off, exit 0"]
    B -->|yes| C{"Browser installed?"}
    C -->|no| C1["Error: name the browser, exit 2"]
    C -->|yes| D["List mock-ups, devices, themes"]
    D --> E{"Mock-up file exists?"}
    E -->|no| E1["Error: state named, others go on"]
    E -->|yes| F{"Native desktop toolkit?"}
    F -->|yes| F1["Reported not captured, Q13"]
    F -->|no| G{"Screenshot fresh?"}
    G -->|yes| G1["Keep it"]
    G -->|no| H["Set size, theme, fonts, clock, no animation"]
    H --> I["Open the mock-up and wait for fonts"]
    I --> J{"Settled before the timeout?"}
    J -->|no| J1["Error: page and request named, no file"]
    J -->|yes| K{"Only fictional data?"}
    K -->|no| K1["Error: not saved"]
    K -->|yes| L["Write the PNG and the manifest row"]
    L --> M{"Write succeeds?"}
    M -->|no| M1["Error: reason printed"]
    M -->|yes| N["Print written, kept, failed"]
    G1 --> N
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Persona
    participant H as hscaffold
    participant E as Engine specs module
    participant R as Capture interface and headless browser
    participant F as Screenshots folder
    Persona->>H: hscaffold spec gui screenshots
    H->>E: list mock-ups, devices, themes, fingerprints
    E-->>H: screenshots to take
    loop each mock-up, device and theme
        H->>R: open the mock-up with the capture settings
        R-->>H: PNG bytes
        H->>E: scan the page text for real data
        E-->>H: clean or finding
        H->>F: write the PNG and the manifest row
    end
    H-->>Persona: written, kept, failed
```

## ☑️ Acceptance criteria

1. Given sample mock-ups for two screens of three states, two devices and two themes, when the command runs, then 24 screenshots exist, one per state, device and theme.
2. Given the screenshots of criterion 1, when the command runs again, then no file changes and the files are byte-identical.
3. Given one mock-up changes, when the command runs, then only its screenshots are redrawn.
4. Given the `mobile` device with `mobile: true`, when its screenshot is taken, then its width is the device's width.
5. Given the dark theme, when a screenshot is taken, then the page is rendered with the dark tokens.
6. Given the same sources, when the command runs on Windows, macOS and Linux, then it succeeds on each (the bytes may differ between systems, and the manifest records the engine and browser version, Proposed).
7. Given a mock-up of a native desktop interface, when the command runs, then the state is reported "not captured" and the exit code is 0.

## 🎚️ Non-functional notes

- Stability is the point: fonts, animations, clock, locale and data are fixed ([REQ-T12-06](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)).
- A project of 600 screenshots should finish within minutes on a laptop through parallel pages (Proposed target, not a promise).
- The browser runs with no network access to outside hosts.

## 📝 Related use cases

[UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md) (before), [UC-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md) (after), [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md) (the same capture of a running application), [FL-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-01-from-specifications-to-screenshots.md).

## ❓ Open questions

[Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md): native desktop applications.

---

⬅️ [UC-F10-03 Generate the mock-up of every screen state](uc-f10-03-generate-the-mock-up-of-every-screen-state.md) · ⬆️ [Up](README.md) · ➡️ [UC-F10-05 Check that every screen state has a fresh mock-up and screenshot](uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md)
