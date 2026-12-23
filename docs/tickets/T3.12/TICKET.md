# 🎫 T3.12: Mock-up and screenshot checks

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.12](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.3 UI mock-ups and screenshots](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): for graphical interfaces only, the declared interfaces and GUI screen specifications, the HTML mock-ups of every screen state, their screenshots per device and theme, and the checks

## 🔭 What it delivers

- The check that every state of every screen has its mock-up and every mock-up its screenshot for each device and theme, as [UC-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md) states, in `src/hscaffold/module/spec/freshness/`.
- The freshness judgement by fingerprints: a mock-up against its sources, a screenshot against its mock-up and the capture settings, with no browser and no network call, as [BR-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md) states.
- The report, one finding per gap with the screen, the state, the kind, the problem and the command that clears it, as [S-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md) states.
- The command, `hscaffold spec gui check` (Proposed name) with `--screen`, `--changed --base` and `--format`, in `src/hscaffold/command/spec/mockup_check.py`, a command class that holds no logic and calls the module, as the [repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout) states.
- The tests in `tests/module/spec/freshness/`.

## 📚 Features, use cases and business rules

- [📝 UC-F10-05 Check that every screen state has a fresh mock-up and screenshot](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md)
- [📏 BR-F10-01 Only a project with a graphical interface has mock-ups and screenshots](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)
- [📏 BR-F10-02 Every state of every screen has its mock-up](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md)
- [📏 BR-F10-04 A screenshot is redrawn when a specification it comes from changes](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md)
- [🗃️ E-F10-02 Screen state](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md)
- [🗃️ E-F10-03 Mock-up](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md)
- [🗃️ E-F10-04 Screenshot](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md)
- [🔀 FL-F10-01 From specifications to screenshots](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-01-from-specifications-to-screenshots.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): `src/hscaffold/module/spec/` holds the specifications (F4), `command/` holds no logic, each command class calling a module, and each layer uses only the ones below it.

## 🖥️ Screens touched

- [🖥️ S-F10-01 Mock-up and screenshot report](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md)

## 📊 Budgets touched

- [⏱️ Platforms](../../specs/05-non-functional/platforms.md#measure): every command behaves the same on Windows, macOS and Linux, with the same output and exit code apart from path separators (NFR-PLAT-01).

## ☑️ Acceptance criteria

1. **Given** a screen page listing three states and two mock-ups, **when** the check runs, **then** it exits 1 naming the screen and the state with no mock-up. ([📏 BR-F10-02](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md), [📝 UC-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md))
2. **Given** a mock-up with no screenshot for the dark theme, **when** the check runs, **then** it exits 1 naming the screen, the state, the device and the theme. ([📏 BR-F10-02](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md), [📝 UC-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md))
3. **Given** an entity page changed after the screenshots were taken, **when** the check runs, **then** it exits 1 and reports as stale the pictures of the screens that show the entity, and no other. ([📏 BR-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [📝 UC-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md))
4. **Given** a fresh clone of the project, with file times reset, **when** the check runs, **then** the result is the same as before the clone, on Windows, macOS and Linux. ([📏 BR-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [📝 UC-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md))
5. **Given** every state complete and fresh, **when** the check runs in plain mode, **then** nothing is printed and the exit code is 0. ([📏 BR-F10-02](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md), [📝 UC-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md))
6. **Given** a project that declares no graphical interface, **when** the check runs, **then** it says the capability is off, exits 0 and changes no file. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md))
7. **Given** a state the screen page marks `none: <reason>`, **when** the check runs, **then** no mock-up is asked for that state. ([📏 BR-F10-02](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md), [📝 UC-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md))
8. **Given** a screenshot manifest that is missing or unreadable, **when** the check runs, **then** every screenshot is reported stale, the manifest is named and the exit code is 1. ([📏 BR-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [📝 UC-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md))
9. **Given** a `gui` key that is invalid, or a missing `harness.yaml`, **when** the check runs, **then** it says so and exits 2. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md))
10. **Given** only an orphaned picture or a native desktop screen not captured, **when** the check runs, **then** it is reported as a note and the exit code stays 0. ([📏 BR-F10-02](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md), [📝 UC-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md))
11. **Given** `--format json`, **when** the check finds a gap, **then** the finding has the fields screen, state, device, theme, check and message, with the same exit code as the text report. ([📏 BR-F10-02](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md), [📝 UC-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md))
12. **Given** `--screen <ID>` or `--changed --base <ref>`, **when** the check runs, **then** only that screen, or the screens whose sources the change touches, are checked, everything else being resolved against the whole tree. ([📏 BR-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [📝 UC-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md))

## 🚫 Out of scope

- The HTML mock-ups of every screen state, which the check reads, see [T3.10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The screenshots per device and theme and their manifest, which the check reads, see [T3.11](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The "(Proposed)" statements of pages drawn from an existing application, listed as waiting for confirmation, see [T7.10](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).
- The run of the check by the done check of a ticket, see [P5](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).

## 🧐 Assumptions

- The command name `hscaffold spec gui check` and its options are Proposed in UC-F10-05, and the cited pages of F10 are "proposed, waiting for the owner's confirmation"; the ticket takes them as written there.
- The roadmap says "a screenshot older than its specification"; the ticket judges this by fingerprints, not file times, as UC-F10-05 states.
- `--fix` (Proposed, flow 4a of UC-F10-05) is not built: the roadmap row asks for a check and its report, and the check then only reads.
- The "waiting for confirmation" lines of step 7 of UC-F10-05 are left to P7, since the phase page puts BR-F10-05 there.
- The ticket graph names T3.11 as the prerequisite; it has no ticket folder in this checkout, so the screenshot paths, the sizes and the manifest `gui-manifest.json` (all Proposed) are taken from E-F10-04, and are to be checked against what T3.11 builds.
- [❓ Q13](../../specs/07-questions/q13-capture-of-native-desktop-applications.md) is open: a native desktop screenshot is reported "not captured", never as a failure.
