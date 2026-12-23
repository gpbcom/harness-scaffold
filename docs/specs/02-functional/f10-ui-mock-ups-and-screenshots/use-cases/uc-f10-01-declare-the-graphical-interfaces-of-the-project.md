🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F10-01 Declare the graphical interfaces of the project

# 📝 UC-F10-01 Declare the graphical interfaces of the project

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U05](../../../01-users/personas/u05-product-owner.md) or a [U08](../../../01-users/personas/u08-product-designer.md) declares the graphical interfaces of the project (web, mobile or desktop) with their devices and themes, in the wizard or in `harness.yaml`, so that the project gets the screen templates and the mock-up and screenshot commands, and a project without one gets none.

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U08](../../../01-users/personas/u08-product-designer.md), [U02](../../../01-users/personas/u02-developer.md).

## 🎯 Goal

`harness.yaml` holds a valid `gui` key that names each interface, its kind, devices, themes and design tokens, and the capability is on for exactly the projects that have a graphical interface ([BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).

## ⚡ Trigger

The wizard of `hscaffold init` or `hscaffold adopt` asking "Does the project have a graphical interface?" ([D12](../../../06-decisions/product/d12-wizard-and-configuration-file.md)), or the person editing the `gui` key of `harness.yaml` and running `hscaffold spec gui check` (Proposed name).

## ⏰ Frequency

Once per project, then when an interface or a device is added or removed.

## 🛫 Preconditions

- The specifications folder exists, or is created by the same run ([UC-F4-01](../../../02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md)).
- For `desktop`, the application is built on a web engine, or the screens are reported as not captured ([Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md)).

## 🛬 Postconditions

- **Success:** `gui.interfaces` lists each interface with its devices. The two GUI templates (screen and list view) are in the project's templates, and the capability is on.
- **Failure or "no":** `gui` holds no interface, no template is installed, and the capability is off. Nothing else changes.

## 👣 Main flow

1. The wizard asks whether the project has a graphical interface.
2. The persona answers yes and gives, for each interface: a name, its kind (`web`, `mobile` or `desktop`), the devices it supports (`desktop`, `tablet`, `mobile`, or custom sizes), the themes (light and dark by default) and the file of its design tokens ([E-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md)).
3. The wizard shows a summary of the `gui` key and asks for confirmation.
4. `hscaffold` validates the key and writes it to `harness.yaml`.
5. `hscaffold` adds the GUI screen template and the list-view template to the templates of the specifications module ([UC-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md)).
6. `hscaffold` prints the interfaces declared and the commands that are now available.

## 🛤️ Alternative flows

- **1a. Replay.** `hscaffold init --config harness.yaml` replays the `gui` key with no question, in CI too ([D12](../../../06-decisions/product/d12-wizard-and-configuration-file.md)).
- **2a. The language packs suggest an interface.** A pack that finds a web framework in the project proposes `kind: web` and a start command as the default answer (Proposed).
- **2b. No design tokens.** The persona leaves the path empty: the mock-ups use a neutral style and the check says so.
- **4a. Several interfaces.** A project with a web back office and a mobile app declares two entries.
- **5a. The project overrides the templates.** The override of the project is kept ([BR-F4-06](../../../02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)).

## 🚨 Error flows

- **2c. Unknown kind.** The wizard and the validation list the three kinds and ask again, or exit 2 in non-interactive mode.
- **2d. A device with no size or an unknown device name.** The key and line are named, and `harness.yaml` is not written.
- **2e. The design-token path does not exist.** A warning names the path; the key is still written (Proposed).
- **4b. `harness.yaml` cannot be written.** The reason is printed and no file is changed.
- **5b. The templates folder is read-only or has a hand-edited managed file.** The drift is named and the templates are not replaced ([D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md)).

## 📏 Business rules

[BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [BR-F4-06](../../../02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md).

## 🗃️ Entities

[E-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md).

## 🎛️ Commands and configuration

- `hscaffold init` and `hscaffold adopt`: the wizard step; `hscaffold init --config harness.yaml` replays it.
- `hscaffold spec gui check` to validate the key without drawing anything (Proposed).
- `harness.yaml`: `gui.interfaces`, `gui.states`, `gui.default-language`, `gui.mockups.folder`, `gui.screenshots.folder` (Proposed).

## 📁 Files written

- `harness.yaml` (the `gui` key) and the GUI templates in the project's templates folder. Nothing in the user's scope.

## 🪛 Adapters involved

- The language packs, to suggest the kind and the start command from the project's framework (Proposed). No Git host, project-management or AI tool adapter.

## 🤖 AI involvement

None: the declaration is the person's answer. An agent never declares an interface to turn the capability on.

## 🖥️ Terminal screens

None: the wizard step is the screen of [UC-F4-01](../../../02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md) and the wizard of F1, with one question and one summary block.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Wizard or edit of harness.yaml"] --> B{"Graphical interface?"}
    B -->|no| B1["Capability off, no template installed"]
    B -->|yes| C["Give name, kind, devices, themes, tokens"]
    C --> D{"Kind and devices valid?"}
    D -->|no, interactive| D1["Error: list the kinds, ask again"]
    D1 --> C
    D -->|no, non-interactive| D2["Error: name the key and line, exit 2"]
    D -->|yes| E{"Tokens path exists?"}
    E -->|no| E1["Warning: neutral style will be used"]
    E1 --> F["Show the summary"]
    E -->|yes| F
    F --> G["Write harness.yaml"]
    G --> H{"Write succeeds?"}
    H -->|no| H1["Error: reason, no file changed"]
    H -->|yes| I["Add the GUI templates"]
    I --> J{"Templates replaceable?"}
    J -->|no| J1["Error: drift named, templates kept"]
    J -->|yes| K["Print the interfaces and commands"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Persona
    participant H as hscaffold
    participant E as Engine config and specs module
    participant P as Language packs
    Persona->>H: hscaffold init
    H->>P: suggest a kind and a start command
    P-->>H: web, pnpm dev
    H->>Persona: Graphical interface? Kind, devices, themes
    Persona-->>H: answers
    H->>E: validate the gui key
    E-->>H: valid or errors with key and line
    H->>E: write harness.yaml, add the GUI templates
    E-->>H: written
    H-->>Persona: interfaces declared, commands available
```

## ☑️ Acceptance criteria

1. Given a wizard answer of one `web` interface with the devices `desktop` and `mobile`, when the run ends, then `harness.yaml` holds `gui.interfaces` with that interface and both devices, and the two GUI templates exist.
2. Given the answer "no graphical interface", when the run ends, then `harness.yaml` has no interface, no GUI template is installed, and `hscaffold spec gui check` exits 0 saying the capability is off.
3. Given `kind: terminal`, when `harness.yaml` is validated, then it is refused with exit code 2, naming the key and the three valid kinds.
4. Given a device with no `width-px` or `height-px` and not one of the three default names, when the key is validated, then it is refused and the device is named.
5. Given a saved `harness.yaml`, when `hscaffold init --config harness.yaml` runs on a clean folder, then no question is asked and the same `gui` key results, on Windows, macOS and Linux.
6. Given a project that overrides the screen template, when the declaration is made again, then the override is kept.

## 🎚️ Non-functional notes

- No network call and no browser start at this step.
- The summary uses the terminal kit of F1, with plain output without a TTY.

## 📝 Related use cases

[UC-F4-01](../../../02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md) (before), [UC-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md) (after), [UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md) (the scan that finds a web framework).

## ❓ Open questions

[Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md): the capture of native desktop applications, which decides what `kind: desktop` means for them.

---

⬆️ [Up](README.md) · ➡️ [UC-F10-02 Specify a screen and its states](uc-f10-02-specify-a-screen-and-its-states.md)
