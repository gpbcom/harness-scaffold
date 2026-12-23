🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F10-02 Specify a screen and its states

# 📝 UC-F10-02 Specify a screen and its states

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U05](../../../01-users/personas/u05-product-owner.md) or a [U08](../../../01-users/personas/u08-product-designer.md) writes the specification of a screen, or of a list view, from the GUI template: its purpose, personas, fields, actions and every state it can be in, one page per screen, so that each state can get a mock-up.

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U08](../../../01-users/personas/u08-product-designer.md), [U02](../../../01-users/personas/u02-developer.md).

## 🎯 Goal

A screen page exists with its next free ID, its template's sections in order and none blank, and its States section lists every state, the entities it shows and the personas who see it, ready for the mock-ups to be drawn ([E-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md)).

## ⚡ Trigger

The command `hscaffold spec new s --owner <owner> --title "<title>" [--variant list]` (Proposed: with `gui` declared, kind `s` uses the GUI screen template instead of the terminal one, and `--variant list` the list-view template; the kinds are those of [UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md)), run by a person or an agent.

## ⏰ Frequency

Once per screen, then whenever its states, fields or personas change. Many times a day while a front end is specified.

## 🛫 Preconditions

- A graphical interface is declared ([UC-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), [BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).
- The owner is a functional capability whose folder exists.
- The entities the screen shows have their pages ([E-F4-01](../../../02-functional/f04-specifications/data/e-f4-01-specification-page.md)), and the personas theirs.

## 🛬 Postconditions

- **Success:** one new page, ID `S-F<n>-NN`, for a screen or a list view alike, its navigation and Contents row in place. Once filled, its States section lists each state with the personas, the entities and the devices.
- **Failure:** no page, no ID taken, nothing changed.

## 👣 Main flow

1. The persona runs `hscaffold spec new s --owner F6 --title "Customer list"`.
2. `hscaffold` checks that the capability is on ([BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).
3. It creates the page as [UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md) does: next free ID, file name, template unchanged below the title, breadcrumb, footer and Contents row.
4. The persona (or an agent) fills the sections: purpose, personas and what each sees differently, entry points, wireframe, fields and columns, actions, responsive behaviour, accessibility, components.
5. In the States section the persona lists each state from `gui.states`, what it shows, the shown entities with the entity states that change the screen, and the devices ([BR-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md)).
6. The persona runs `hscaffold spec check`: the sections, IDs, links and navigation pass ([UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)).

## 🛤️ Alternative flows

- **1a. A list view.** `--variant list` (Proposed) gives the list-view template, with its columns, filters, sorting and bulk actions sections (Proposed).
- **1b. Several pages at once.** `--batch <file.json>` as in [UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md).
- **5a. A state a person never sees.** The row says `images: none: <reason>` and gets no mock-up.
- **5b. A screen shared by several personas.** The page lists each persona with what they see differently; one mock-up is drawn per persona who differs ([BR-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md)).

## 🚨 Error flows

- **2a. No interface declared.** The command prints "no graphical interface declared" and exits 2, creating nothing ([BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).
- **3a. Unknown owner or kind.** As [UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md): the kinds or the folder expected are named, and nothing is created.
- **5c. A state name not in `gui.states`.** `hscaffold spec gui check` reports the page and line.
- **5d. A state row with no persona or no device.** Reported with the page and line.
- **6a. A blank section.** [UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md) reports it.

## 📏 Business rules

[BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [BR-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md), [BR-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md), [BR-F4-01](../../../02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F4-03](../../../02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md).

## 🗃️ Entities

[E-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), [E-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), [E-F4-01](../../../02-functional/f04-specifications/data/e-f4-01-specification-page.md), [E-F4-02](../../../02-functional/f04-specifications/data/e-f4-02-specification-id.md).

## 🎛️ Commands and configuration

- `hscaffold spec new s --owner <owner> --title "<title>" [--variant list]` (Proposed).
- `harness.yaml`: `gui.interfaces`, `gui.states`, `specs.folder`, `specs.templates` (Proposed).

## 📁 Files written

- The new page, the previous page's next link, the Contents row. Nothing outside `specs.folder`.

## 🪛 Adapters involved

- None: the page is created deterministically.

## 🤖 AI involvement

Agents may fill the page from the interview record or from an existing design ([UC-F10-08](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md) is for existing applications). They never number the page, write navigation by hand, or invent a field, state or persona the specifications do not hold: an unknown is marked "(Proposed)" ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).

## 🖥️ Terminal screens

None: the command prints one line, `<ID> <path>`.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold spec new s"] --> B{"Interface declared?"}
    B -->|no| B1["Error: no graphical interface, exit 2"]
    B -->|yes| C{"Kind and owner valid?"}
    C -->|no| C1["Error: list kinds or name the folder, nothing created"]
    C -->|yes| D["Create the page with the next free ID"]
    D --> E["Fill purpose, personas, fields, actions"]
    E --> F["List every state with persona, entity, device"]
    F --> G{"Persona sees a state?"}
    G -->|no| G1["Write images: none with a reason"]
    G -->|yes| H["State will get a mock-up"]
    G1 --> I["Run hscaffold spec check"]
    H --> I
    I --> J{"Sections, IDs, links pass?"}
    J -->|no| J1["Error: report page and line, fix"]
    J1 --> I
    J -->|yes| K{"State names valid?"}
    K -->|no| K1["Error: unknown state or missing persona"]
    K1 --> F
    K -->|yes| L["Screen specified, ready for mock-ups"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Persona
    participant H as hscaffold
    participant E as Engine specs module
    participant F as Specifications folder
    Persona->>H: hscaffold spec new s --owner F6 --title "..."
    H->>E: create page
    E->>E: capability on?
    E->>F: next ID, write page, Contents row
    E-->>H: S-F6-01 and its path
    H-->>Persona: ID and path
    Persona->>F: fill sections and states
    Persona->>H: hscaffold spec check
    H->>E: check pages
    E-->>H: findings or none
    H-->>Persona: report
```

## ☑️ Acceptance criteria

1. Given a project that declares a web interface, when `hscaffold spec new s --owner F6 --title "Customer list"` runs, then a page with the next free `S-F6-NN` ID exists with the template's sections.
2. Given a project that declares none, when the same command runs, then it exits 2, says no graphical interface is declared, and creates no file.
3. Given a page whose States section lists a state not in `gui.states`, when `hscaffold spec gui check` runs, then it names the page, the line and the state.
4. Given a state row with `images: none: <reason>`, when the mock-up check runs, then that state needs no mock-up.
5. Given two runs started together, when both finish, then the two IDs differ, on Windows, macOS and Linux.
6. Given a filled page, when `hscaffold spec check` runs, then it passes.

## 🎚️ Non-functional notes

- The command is deterministic and makes no network call.
- File names use forward-slash paths and are valid on every system.

## 📝 Related use cases

[UC-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md) (before), [UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md) (after), [UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md) (the same creation), [UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md).

## ❓ Open questions

None. The choice of the GUI template by `gui` and the `--variant` option are (Proposed): the phase P3 only names `hscaffold spec new`.

---

⬅️ [UC-F10-01 Declare the graphical interfaces of the project](uc-f10-01-declare-the-graphical-interfaces-of-the-project.md) · ⬆️ [Up](README.md) · ➡️ [UC-F10-03 Generate the mock-up of every screen state](uc-f10-03-generate-the-mock-up-of-every-screen-state.md)
