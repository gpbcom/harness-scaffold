# 🎫 T7.10: Screen specifications drawn from the code and the screenshots

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T7.10](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20) in [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Phase:** [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Sprint:** [S20](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20), no fixed dates (sprints are ordering groups): The inference, the review, the installation, the screen specifications and the importers
- **Epic:** [E7.3 Screens of an existing application](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#epics): for a graphical interface only, the screens of a running application found, their screenshots with test data, and the screen specifications drawn from the code and the screenshots, as "(Proposed)"

## 🔭 What it delivers

- One screen specification page per screen found, drawn from the route's source files and its screenshots, with the next free ID, the template's sections in order and none blank, a States section from the states reached and the status `🔄 drawn from the code`, in `src/hscaffold/module/adoption/screen/spec/`, as [📝 UC-F10-08 Draw the screen specifications from the code and the screenshots](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md) states.
- Every statement marked "(Proposed)" and citing the file and line, or the screenshot, that shows it, checked by the engine and not by the agent: a page with a statement that cites no source, or a source that does not exist, is not written, as [📏 BR-F10-05 Reverse-engineered screens stay "(Proposed)" until confirmed](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md) states.
- A read-only drawing agent started through the AI coding tool adapter, with the route's source files, the screenshots and the template as its brief, as [📌 REQ-T06-02 Agents started through the AI coding tool adapter](../../specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md) states.
- A skeleton page per screen from the inventory only, with its routes, files and states, when no AI coding tool is configured, as [🔀 FL-F10-02 From an existing application to screen specifications](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md) states.
- A coverage row for each screen, with its page as `covered-by`, as [🗃️ E-F4-03 Coverage row](../../specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md) states.
- The counts of pages written, pages refused and statements waiting for confirmation, as [🖥️ S-F10-01 Mock-up and screenshot report](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md) states.
- The tests in `tests/module/adoption/screen/spec/`.

## 📚 Features, use cases and business rules

- [📝 UC-F10-08 Draw the screen specifications from the code and the screenshots](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md)
- [📝 UC-F10-02 Specify a screen and its states](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md)
- [🔀 FL-F10-02 From an existing application to screen specifications](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md)
- [📏 BR-F10-01 Only a project with a graphical interface has mock-ups and screenshots](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)
- [📏 BR-F10-05 Reverse-engineered screens stay "(Proposed)" until confirmed](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md)
- [📏 BR-F10-06 Screenshots never show real personal data](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)
- [📏 BR-F4-03 A page keeps its template's sections, in order, none blank](../../specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md)
- [📏 BR-F4-04 Nothing is invented](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)
- [🗃️ E-F10-02 Screen state](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md)
- [🗃️ E-F10-04 Screenshot](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md)
- [🗃️ E-F4-03 Coverage row](../../specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md)
- [📌 REQ-T06-02 Agents started through the AI coding tool adapter](../../specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)
- [📜 D28 Mock-ups and screenshots of graphical interfaces, and their reverse engineering](../../specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T06-01 Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): the request the drawing agent is started with and the answer read back.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/module/adoption/` holds `adopt` (F2), where the drawing step sits.
- [🏗️ Configuration](../../technical/configuration.md#gui): the `gui` section, which "holds the graphical interfaces of the project", their screen states and the folders of the screenshots.
- [🏗️ Configuration](../../technical/configuration.md#specs): the `specs` section, which holds "the owner of each code folder and the settings of the retro-specification".

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end (`frontend/`), and writes specifications of the screens of the adopted application without building one. Its counts appear in the terminal report [S-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md).

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md): a second run on the same input changes no file (NFR-REL-01), and a refusal writes nothing and is never silent (NFR-REL-07).
- [🔐 Security](../../specs/05-non-functional/security.md#statement): no secret in the briefs, the pages and the logs (NFR-SEC-02), writes only inside the given root (NFR-SEC-05), and known secret files excluded from what the agent reads (NFR-SEC-08, Proposed).
- [💻 Platforms](../../specs/05-non-functional/platforms.md#statement): the same behaviour on Windows, macOS and Linux (NFR-PLAT-01), with forward slashes in every stored path (NFR-PLAT-03).

## ☑️ Acceptance criteria

1. **Given** the sample application with its inventory and screenshots, **when** the drawing runs, **then** one page per screen exists, each statement marked "(Proposed)" with its source. ([📏 BR-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), [📝 UC-F10-08](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md))
2. **Given** a drawn page, **when** the specification check of P3 runs, **then** it passes. ([📏 BR-F4-03](../../specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), [📝 UC-F10-08](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md))
3. **Given** a statement that cites no source, or a source that does not exist, **when** the page is checked, **then** the page is not written and the statement is named. ([📏 BR-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), [📝 UC-F10-08](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md))
4. **Given** an agent that tries to write outside the specifications folder, **when** it does, **then** the write is refused, the run fails and the folder is unchanged. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F10-08](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md))
5. **Given** a page a person confirmed, **when** the drawing runs again, **then** the confirmed statements are unchanged. ([📏 BR-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), [📝 UC-F10-08](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md))
6. **Given** a screen drawn, **when** the coverage check runs, **then** the screen's row names its page. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F10-08](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md))
7. **Given** no AI coding tool configured, **when** the drawing runs, **then** a skeleton page per screen is written from the inventory only, and the run says an agent is needed for the rest. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F10-08](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md))
8. **Given** no inventory or no screenshots, **when** the drawing runs, **then** it names the step to run first, exits 2 and writes no page. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-08](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md))
9. **Given** a Windows, a macOS and a Linux machine, **when** the drawing runs on the sample application, **then** the pages are identical in structure and use forward-slash links. ([📏 BR-F4-03](../../specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), [📝 UC-F10-08](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md))

## 🚫 Out of scope

- Finding the screens of the running application, see [T7.08](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- Taking the screenshots of the existing application, see [T7.09](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- Mock-ups drawn from the confirmed pages, see [FL-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-01-from-specifications-to-screenshots.md), built in P3.
- Native desktop toolkits, which wait for [Q13](../../specs/07-questions/q13-capture-of-native-desktop-applications.md).

## 🧐 Assumptions

- The roadmap says the agent "has no write tool outside the specifications folder (Proposed)", while UC-F10-08 starts a read-only agent: the ticket takes the stricter one, a read-only agent whose answer the engine checks and writes.
- The drawing runs as a step of the `adopt` flow. `hscaffold spec gui draw` and its `--screen` and `--format` options are Proposed names in UC-F10-08 and the roadmap row names no `command/` folder, so the ticket adds no command.
- A page already drawn from unchanged sources is not drawn again, so that a second run changes no file; a new draft, when the sources changed, is written as a proposal beside the page (Proposed in UC-F10-08), and no confirmed statement is overwritten.
- The list of rejected statements (UC-F10-08, 8a, Proposed) is not built.
- A refused page is retried once by the agent (Proposed, UC-F10-08, 5a).
- T7.08 already writes screen coverage rows: this ticket fills `covered-by` on the screen's row and adds a row only when none exists.
- The pages go under the capability named by `gui.interfaces[].screens-owner` (Proposed); the specifications do not say where they go when it names none, so no page is written for such an interface and the run reports it.
- The pages cite the screenshots where T7.09 wrote them, under the `application` owner folder, and no screenshot is moved.
- [Q11](../../specs/07-questions/q11-cost-limits-of-agent-runs.md) is answered: the per-run and per-ticket cost limit is off by default (Proposed), and the roadmap row asks this ticket for none, so it adds none.
- A person confirms a statement by removing its mark in the page; the ticket builds no confirmation action.
