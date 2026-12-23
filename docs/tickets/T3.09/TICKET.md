# 🎫 T3.09: Graphical interfaces declared and GUI screen specifications

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.3 UI mock-ups and screenshots](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): for graphical interfaces only, the declared interfaces and GUI screen specifications, the HTML mock-ups of every screen state, their screenshots per device and theme, and the checks

## 🔭 What it delivers

- The graphical interfaces of a project (web, mobile, desktop), with their devices and themes, declared under the `gui` key of `harness.yaml` and validated with the rest of the file, as [E-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md) states, in `src/hscaffold/model/core/config/interface/`.
- The GUI screen template and the list-view template, one page per screen with each state listed, added to the set of templates T3.05 created in `docs/specs/_templates/`, as [UC-F10-02](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md) states, in `src/hscaffold/module/spec/screen/`.
- `hscaffold spec new` (Proposed name, T3.06) makes a screen page from these templates when an interface is declared, and a project that declares none gets neither template and no command of the capability changes a file, as [BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md) states.
- The tests in `tests/model/core/config/interface/` and `tests/module/spec/screen/`.

## 📚 Features, use cases and business rules

- [📝 UC-F10-01 Declare the graphical interfaces of the project](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md)
- [📝 UC-F10-02 Specify a screen and its states](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md)
- [📏 BR-F10-01 Only a project with a graphical interface has mock-ups and screenshots](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)
- [🗃️ E-F10-01 Graphical interface](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/module/spec/` holds the specifications (F4), `config/` reads, validates and writes `harness.yaml`, and `command/` holds no logic, each command class calling a module.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end, and declares screens of the projects the engine serves without building one itself.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure.

## ☑️ Acceptance criteria

1. **Given** a wizard answer or a `harness.yaml` of one `web` interface with the devices `desktop` and `mobile`, **when** it is validated, **then** `gui.interfaces` holds that interface with both devices and the two GUI templates exist. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md))
2. **Given** a project that declares no graphical interface, **when** the declaration is read, **then** no GUI template is installed and the capability is reported as off. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md))
3. **Given** a `kind` other than `web`, `mobile` or `desktop`, or a device with no size that is not a default name, **when** the `gui` key is validated, **then** it is refused naming the key and the valid kinds or the device. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md))
4. **Given** a project that overrides the screen template, **when** the templates are added again, **then** the override is kept. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md))
5. **Given** a project that declares a web interface, **when** `hscaffold spec new` (Proposed name) makes a screen with `--owner F6`, **then** a page with the next free `S-F6-NN` ID exists with the template's sections and a States section. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-02](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md))
6. **Given** a project that declares none, **when** the same command runs, **then** it exits 2, says no graphical interface is declared and creates no file. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-02](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md))
7. **Given** `--variant list` (Proposed), **when** the page is made, **then** it uses the list-view template. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-02](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md))

## 🚫 Out of scope

- The HTML mock-ups of every screen state, see [T3.10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The screenshots per device and theme, see [T3.11](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The mock-up and screenshot checks, see [T3.12](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The specifications folder, templates and page creation this ticket extends, see [T3.05](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09) and [T3.06](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The reverse engineering of the screens of an existing application, a later phase, see [P7](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md).

## 🧐 Assumptions

- The names `hscaffold spec new`, `--variant list`, `hscaffold spec gui check` and the keys under `gui` are Proposed in UC-F10-01 and UC-F10-02; the ticket takes them as written there, to be confirmed by the owner.
- The roadmap row says T3.06 makes the pages and T3.05 holds the template set; both are taken as merged, since the ticket graph names sprint S09 before S10.
- The wizard step of `hscaffold init` and `hscaffold adopt` is not in the roadmap row; the ticket delivers the model and the templates, and the wizard is left to the ticket that builds it, the most conservative option.
- [❓ Q13](../../specs/07-questions/q13-capture-of-native-desktop-applications.md) is open: `kind: desktop` is validated as a kind, and how it is captured is not decided here.
