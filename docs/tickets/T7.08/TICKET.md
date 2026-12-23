# 🎫 T7.08: Screens of a running application found

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T7.08](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19) in [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Phase:** [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Sprint:** [S19](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19), no fixed dates (sprints are ordering groups): the scan, three deterministic extractors and the screens found
- **Epic:** [E7.3 Screens of an existing application](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#epics): for a graphical interface only, the screens of a running application found, their screenshots with test data, and the screen specifications drawn from the code and the screenshots, as "(Proposed)"

## 🔭 What it delivers

- For an application that declares a graphical interface, the screens found from the routes the language packs scan, each with its file and line, by route scanners in `src/hscaffold/extension/pack/python/route/` and `src/hscaffold/extension/pack/typescript/route/`, as [UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) and [I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) state.
- The running application started with the command of the adoption configuration, waited for, driven to each route and state, and stopped, in `src/hscaffold/module/adoption/screen/`, as [REQ-T12-07](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md) states.
- The keys of the adoption configuration: `gui.adopt.start-command`, `gui.adopt.base-url`, `gui.adopt.accounts`, `gui.adopt.max-screens` and `gui.adopt.start-timeout-s` (all Proposed), as [UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) lists them.
- The inventory of the screens (route, file, kind, states found) and their screen rows in the coverage file, each marked "(Proposed)", with the screens reached by following links listed apart from the ones found from the routes, and the ones not reached with their cause, as [UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) and [E-F4-03](../../specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md) describe them.
- The step of the `adopt` flow that runs it, as [FL-F10-02](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md) orders it.
- Tests in `tests/module/adoption/screen/`.

## 📚 Features, use cases and business rules

- [📝 UC-F10-06 Find the screens of an existing application](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md)
- [🔀 FL-F10-02 From an existing application to screen specifications](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md)
- [📏 BR-F10-01 Only a project with a graphical interface has mock-ups and screenshots](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)
- [📏 BR-F10-05 Reverse-engineered screens stay "(Proposed)" until confirmed](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md)
- [📏 BR-F10-06 Screenshots never show real personal data](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)
- [🗃️ E-F10-01 Graphical interface](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md)
- [🗃️ E-F10-02 Screen state](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md)
- [🗃️ E-F4-03 Coverage row](../../specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md)
- [📌 REQ-T12-07 A running application driven to each screen and state](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md)
- [⚖️ D28 Mock-ups and screenshots of graphical interfaces, and their reverse engineering](../../specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T12-01 Capture interface](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md): the application is driven through the capture interface, whose first implementation is a headless browser, and a failing step lists its state as "not reached" while the run goes on.
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): `scan(path, source)` gives the code items found, routes included, and a file it cannot parse is reported as a gap.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): the code of `adopt` sits in `module/adoption/`, and the readers of a language in its pack.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end (`frontend/`); the command line prints the screens found, the states reached and the ones not reached.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the same behaviour on Windows, macOS and Linux, with its tests run on the three systems and paths printed with forward slashes.
- [🔒 Security](../../specs/05-non-functional/security.md#measure): no secret of a test account is found in the output, the logs or the files.

## ☑️ Acceptance criteria

1. **Given** a sample web application with three routes and its start command, **when** the step runs, **then** the inventory has three screens, each with its route and its states, marked "(Proposed)". ([📏 BR-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), [📝 UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md))
2. **Given** a command-line project that declares no graphical interface, **when** the step runs, **then** it says there is no graphical interface, writes nothing and exits 0. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md))
3. **Given** an account without `kind: test`, or marked real, **when** the step runs, **then** the run refuses to start and names the account. ([📏 BR-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md), [📝 UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md))
4. **Given** a test account whose sign-in fails, **when** the step runs, **then** the account is named and never its secret, and its screens are listed "not reached". ([📏 BR-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md), [📝 UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md))
5. **Given** an application that does not answer within `gui.adopt.start-timeout-s` (default 120), **when** the step runs, **then** it shows the command, the last lines of its output and the action, exits 1, invents no screen and leaves no process. ([📏 BR-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), [📝 UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md))
6. **Given** a screen or a state that cannot be reached, **when** the run ends, **then** it is listed as "not reached" with its cause, and nothing is invented for it. ([📏 BR-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), [📝 UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md))
7. **Given** a run that ends or fails, **when** it stops the application, **then** its child processes are stopped too and what the tool created to run it is removed, on Windows, macOS and Linux, the start command having run through the system's shell. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md))
8. **Given** the application's folder, **when** the run ends, **then** nothing in it has changed. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md))
9. **Given** the same application, **when** the step runs twice, **then** the two inventories are the same. ([📏 BR-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), [📝 UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md))

## 🚫 Out of scope

- The screenshot of each screen and state, per device and theme, and the stop on real-looking personal data in a captured page, see [T7.09](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- The screen specifications drawn from the code and the screenshots, see [T7.10](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).
- The scan of the existing project that the step belongs to, see [T7.01](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- The capture of native desktop applications, reported "not captured" until [Q13](../../specs/07-questions/q13-capture-of-native-desktop-applications.md) is answered.

## 🧐 Assumptions

- The keys under `gui.adopt` are Proposed: the roadmap row and REQ-T12-07 leave this ticket to set them. The `gui` configuration model holds none of them today, so the ticket adds them, although the row names no folder of `model/`.
- `hscaffold spec gui discover`, its `--base-url` and `--format` options (Proposed names in UC-F10-06) are not built: the roadmap row names the step of the adoption and no command file.
- The application is driven through I-T12-01 with its headless browser, which this ticket takes from the capture of P3 and does not build. The P7 phase page says the capture is built in P3 (T3.11), and the roadmap gives the screenshots of the running application to T7.09.
- UC-F10-06 asks for coverage rows and T7.10 also adds one for each page: this ticket writes the screen rows as UC-F10-06 states, under `specs.retro.folder` (Proposed).
- Links followed from the pages add screens within `gui.adopt.max-screens` (Proposed); the specifications give no default for it, so the plan takes the most conservative one and records it.
- The agent that UC-F10-06 may ask to suggest the next link (Proposed) is not built: the roadmap row names no agent.
- The fallback of UC-F10-06 for a language with no route scanner, following links from the first page, is Proposed and kept as proposed.
- The sample web application with three routes and the sample command-line project are test fixtures of this ticket.
- The pages of F10, T12 and T2 linked here are Proposed; the ticket builds them as the roadmap row says.
