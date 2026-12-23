🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F10-05 Check that every screen state has a fresh mock-up and screenshot

# 📝 UC-F10-05 Check that every screen state has a fresh mock-up and screenshot

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U08](../../../01-users/personas/u08-product-designer.md), a [U05](../../../01-users/personas/u05-product-owner.md) or the CI checks that every state of every screen has its mock-up and every mock-up its screenshots, and that each is fresh against the specifications it comes from, and gets a report that names each gap.

## 👤 Personas

[U08](../../../01-users/personas/u08-product-designer.md), [U05](../../../01-users/personas/u05-product-owner.md), [U02](../../../01-users/personas/u02-developer.md).

## 🎯 Goal

The person knows in one command, with the screen and state of each gap, whether the mock-ups and screenshots are complete and fresh. A clean project prints nothing in plain mode ([BR-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md), [BR-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md)).

## ⚡ Trigger

The command `hscaffold spec gui check [--screen <ID>] [--changed --base <ref>] [--format text|json]` (Proposed name), run by hand, by a hook, by CI or by the done check of a ticket ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)).

## ⏰ Frequency

After every change to a screen, entity or persona page or to the design tokens, in every pull request, and in every ticket that changes a front end.

## 🛫 Preconditions

- The specifications folder exists. The interface is declared, or the check reports the capability as off ([BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).

## 🛬 Postconditions

- **Success:** exit code 0, and nothing printed in plain mode.
- **Failure:** exit code 1 and the report of [S-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md), one finding per gap: screen, state, device, theme and the reason. Nothing is changed.

## 👣 Main flow

1. The persona runs `hscaffold spec gui check`.
2. `hscaffold` reads `gui` and lists the states of every screen page ([E-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md)).
3. For each state that needs one, the check finds the mock-up file ([E-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md)) and refuses a state with none.
4. It computes the fingerprint of the mock-up's sources and refuses a mock-up whose recorded fingerprint differs: stale.
5. For each mock-up, device and theme, it finds the screenshot ([E-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md)) and refuses a missing one, a stale one (fingerprint differs from the mock-up's) and one with the wrong size.
6. It lists mock-ups and screenshots whose state, device or theme is no longer declared, as orphaned (a warning).
7. It lists drawn pages that still hold "(Proposed)" statements, as waiting for confirmation ([BR-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md)).
8. It prints the report and exits with 0 or 1.

## 🛤️ Alternative flows

- **1a. Changed screens only.** `--changed --base <ref>` checks the screens whose sources the change touches, resolving everything else against the whole tree.
- **1b. Machine-readable output.** `--format json` prints the findings for CI and hooks.
- **2a. Capability off.** The check prints "no graphical interface declared, nothing to check" and exits 0.
- **4a. Refresh.** With `--fix` (Proposed) the check runs [UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md) and [UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) for the gaps it found, then checks again.

## 🚨 Error flows

- **2b. The folder or `harness.yaml` is missing or the `gui` key invalid.** The command says so and exits 2.
- **3a. A screen page has no States section.** Reported as a gap of the page, not of a state.
- **5b. The manifest is missing or unreadable.** Every screenshot is reported stale and the manifest named.
- **5c. A screenshot of a native desktop interface.** Reported "not captured", never as a failure, until [Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md) is answered.
- **8a. A state of a screen that is in no manifest and has no file.** Reported as missing mock-up and missing screenshots, once each.

## 📏 Business rules

[BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [BR-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md), [BR-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [BR-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md).

## 🗃️ Entities

[E-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), [E-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), [E-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md), [E-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md).

## 🎛️ Commands and configuration

- `hscaffold spec gui check [--screen <ID>] [--changed --base <ref>] [--format text|json] [--fix]` (Proposed).
- `harness.yaml`: `gui.interfaces`, `gui.mockups.folder`, `gui.screenshots.folder`, `specs.checks` (the check may be listed with the others, Proposed).

## 📁 Files written

None: the check only reads, unless `--fix` is given.

## 🪛 Adapters involved

- None: the check is deterministic and makes no network call. It does not start a browser: freshness is read from fingerprints. Git is used only for `--changed`.

## 🤖 AI involvement

None: no agent judges a picture here. An agent that changed a source runs the check, then the commands that clear it.

## 🖥️ Terminal screens

[S-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold spec gui check"] --> B{"harness.yaml and gui valid?"}
    B -->|no| B1["Error: say so, exit 2"]
    B -->|yes| C{"Interface declared?"}
    C -->|no| C1["Capability off, exit 0"]
    C -->|yes| D["List the states of every screen"]
    D --> E{"States section present?"}
    E -->|no| E1["Error: page named as a gap"]
    E -->|yes| F{"Mock-up file exists?"}
    F -->|no| F1["Error: screen and state, missing mock-up"]
    F -->|yes| G{"Mock-up fingerprint matches its sources?"}
    G -->|no| G1["Error: stale mock-up"]
    G -->|yes| H{"Manifest readable?"}
    H -->|no| H1["Error: manifest named, all screenshots stale"]
    H -->|yes| I{"Screenshot exists, right size, fresh?"}
    I -->|missing| I1["Error: missing screenshot with device and theme"]
    I -->|stale| I2["Error: stale screenshot"]
    I -->|ok| J["Screen state passes"]
    D --> K["List orphans and proposed statements as warnings"]
    J --> L["Print the report"]
    K --> L
    L --> M{"Any error?"}
    M -->|yes| M1["Exit code 1"]
    M -->|no| M2["Exit code 0"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Persona
    participant H as hscaffold
    participant E as Engine specs module
    participant F as Specifications, mock-ups and screenshots
    Persona->>H: hscaffold spec gui check
    H->>E: run the check
    E->>F: read screen pages, entity and persona pages
    E->>F: read mock-ups and the manifest
    F-->>E: files and fingerprints
    E->>E: compare fingerprints
    E-->>H: findings
    H-->>Persona: report and exit code
```

## ☑️ Acceptance criteria

1. Given a screen page listing three states and two mock-ups, when the check runs, then it exits 1 naming the screen and the state with no mock-up.
2. Given a mock-up with no screenshot for the dark theme, when the check runs, then it exits 1 naming the mock-up, the device and the theme.
3. Given an entity page changed after the screenshots were taken, when the check runs, then the screenshots of the screens that show it are reported stale, and no other.
4. Given a project with no declared interface, when the check runs, then it exits 0 and says the capability is off.
5. Given everything is complete and fresh, when the check runs in plain mode, then nothing is printed and the exit code is 0.
6. Given a fresh clone of the project (file times reset), when the check runs, then the result is the same as before the clone, on Windows, macOS and Linux.
7. Given `--format json`, when the check finds a gap, then the finding has the fields screen, state, device, theme, check and message.

## 🎚️ Non-functional notes

- Freshness is judged by fingerprints, not by file times, so a clone, a checkout or a copy does not change the verdict.
- The check starts no browser and finishes in seconds for hundreds of states.

## 📝 Related use cases

[UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) (the commands that clear a finding), [UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md) (the same shape for the pages), [UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md).

## ❓ Open questions

None.

---

⬅️ [UC-F10-04 Take the screenshots of the mock-ups](uc-f10-04-take-the-screenshots-of-the-mock-ups.md) · ⬆️ [Up](README.md) · ➡️ [UC-F10-06 Find the screens of an existing application](uc-f10-06-find-the-screens-of-an-existing-application.md)
