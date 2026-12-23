# 🎫 T3.10: HTML mock-ups of every screen state from the screen, entity and persona specifications

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.3 UI mock-ups and screenshots](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): for graphical interfaces only, the declared interfaces and GUI screen specifications, the HTML mock-ups of every screen state, their screenshots per device and theme, and the checks

## 🔭 What it delivers

- One HTML mock-up per state of each screen, filled with fictional data drawn from the entities, as each persona sees it (role, language, device), in the project's design tokens, as [UC-F10-03](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md) and [E-F10-03](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md) state, in `src/hscaffold/module/spec/mockup/`.
- The command that generates them, in `src/hscaffold/command/spec/mockups.py`, a command class that holds no logic and calls the module, as the [repository layout](../../specs/03-technical/repository-layout.md) states. The name `hscaffold spec gui mockups` is Proposed in UC-F10-03.
- The generation done by an agent task from the specifications, the folder of the mock-ups set in the ticket (Proposed), and each file carrying the fingerprint of its sources so that a second run changes no file.
- The check of each file: it opens in a headless browser with no console error ([REQ-T12-01](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md)), and its visible text holds no real-looking personal data ([BR-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
- The tests in `tests/module/spec/mockup/`.

## 📚 Features, use cases and business rules

- [📝 UC-F10-03 Generate the mock-up of every screen state](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md)
- [📏 BR-F10-02 Every state of every screen has its mock-up](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md)
- [📏 BR-F10-03 Mock-ups show fictional data from the entities, as each persona sees it](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md)
- [📏 BR-F10-06 Screenshots never show real personal data](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)
- [🗃️ E-F10-03 Mock-up](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/module/spec/` holds the specifications (F4), and `command/` holds no logic, each command class calling a module.
- [📌 REQ-T12-01 Mock-ups rendered by a headless browser](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md): the check that a mock-up opens with no console error or failed request.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end, and generates the mock-ups of the screens of the projects the engine serves without building one itself.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure.

## ☑️ Acceptance criteria

1. **Given** a sample project with two screens of three states each, **when** the mock-ups are generated, **then** six mock-up files exist and each opens in a headless browser with no console error. ([📏 BR-F10-02](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md), [📝 UC-F10-03](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md))
2. **Given** the files of criterion 1, **when** the command runs a second time, **then** no file changes. ([📏 BR-F10-02](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md), [📝 UC-F10-03](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md))
3. **Given** a sample that plants a real-looking e-mail address in a mock-up, **when** the command runs, **then** the file is not kept, the state is named and the run exits 1. ([📏 BR-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md), [📝 UC-F10-03](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md))
4. **Given** a mock-up with a reserved-domain address such as `alex@example.test`, **when** its text is scanned, **then** it passes. ([📏 BR-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md), [📝 UC-F10-03](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md))
5. **Given** a screen whose entity has the fields `name`, `email` and `status`, **when** its mock-up is drawn, **then** its data is fictional and its columns are the entity's fields, shown as the persona's role, language and device decide. ([📏 BR-F10-03](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md), [📝 UC-F10-03](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md))
6. **Given** a project with no declared interface, **when** the command runs, **then** it says the capability is off, exits 0 and writes nothing. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-03](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md))
7. **Given** a mock-up file, **when** it is written, **then** it carries the fingerprint of its sources and the generating command in `<meta>` tags, and it is written whole or not at all. ([🗃️ E-F10-03](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md), [📝 UC-F10-03](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md))

## 🚫 Out of scope

- The declaration of the graphical interfaces and the GUI screen templates, see [T3.09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The screenshots per device and theme, see [T3.11](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The check that every state has a fresh mock-up and screenshot, see [T3.12](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The reverse engineering of the screens of an existing application, see [P7](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md).

## 🧐 Assumptions

- The command name `hscaffold spec gui mockups`, its options, the folder of the mock-ups (`gui.mockups.folder`), the `gui.privacy` keys and the reserved test domains are Proposed in the specifications; the ticket takes them as written there, to be confirmed by the owner.
- The roadmap row names `src/hscaffold/command/spec/mockups.py` for the command; the use case's name is taken as the Proposed one.
- The generation by an agent task runs through the AI coding tool adapter; the cost limits of agent runs wait for [Q11](../../specs/07-questions/q11-cost-limits-of-agent-runs.md), so the ticket sets none.
- When no AI coding tool is configured, the skeleton mock-up of the alternative flow 5a is taken as the most conservative option, marked as Proposed in UC-F10-03.
- T3.09 is taken as merged, since the ticket graph names the sprint before this one for its prerequisites.
