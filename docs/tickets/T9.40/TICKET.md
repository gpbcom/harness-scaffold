# 🎫 T9.40: Pluggable capture

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.40](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates (sprints are ordering groups): the first ticket of every new epic
- **Epic:** [E9.6 Extensible at every level](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): team-owned files, merged MCP files, pluggable capture, the pack index, the vendors' practice, untrusted content as data, layered packs, the company and personal levels, the sandbox, the replay suite and overrides proposed upwards

## 🔭 What it delivers

- `capture` as a registry kind, with its entry-point group `hscaffold.captures` and the first-party Playwright driver declared in `pyproject.toml` as a third party would declare one, as [REQ-T12-08](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) and [I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations) state.
- The capture interface and the Playwright driver in the extension layer (`src/hscaffold/extension/adapter/capture/`), as [I-T12-01](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) states.
- The key `gui.capture.driver` (default `playwright`), and the three callers (screenshots, mock-up render, adoption's screen drive) reaching the chosen driver only through the registry, as [REQ-T12-08](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) states.
- Playwright as an optional extra, so that an install without it works, as [REQ-T12-08](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) states.
- The contract tests in `tests/contract/capture/`, run on every registered driver, as [I-T12-01](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T12-08: Capture is pluggable](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md): "The engine must find every capture implementation, its own included, through the registry as a kind of its own".
- [🔌 I-T12-01: Capture interface](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md): "Every implementation passes the same contract tests, in `tests/contract/`".
- [🔌 I-T01-03: Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md): the five kinds include `capture`, and "The registry reads Python entry points".
- [📌 REQ-T01-05: Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md): "a package installed beside it, first-party or third-party, is found with no change to the engine".
- [📜 D61: Extensible at every level](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): "Capture is a registry kind like the others, chosen by `gui.capture.driver`, with Playwright an optional extra".
- [📌 REQ-T12-01: Mock-ups rendered by a headless browser](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md): the mock-up render that REQ-T12-08 moves behind the capture interface.
- [📝 UC-F10-03: Generate the mock-up of every screen state](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md): the engine checks that each mock-up "opens in a headless browser with no console error or failed request".
- [📝 UC-F10-04: Take the screenshots of the mock-ups](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md): uses "The capture interface I-T12-01 (headless browser)".
- [📝 UC-F10-07: Take the screenshots of an existing application](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md): the screens of a running application, captured with a headless browser, where "no application or browser process of the run remains".
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project that sets none of the new keys behaves as today.

## 🏗️ Technical pages it builds on

- [⚙️ T12 Rendering and capture](../../specs/03-technical/t12-rendering-and-capture/README.md): the technical capability that holds the capture interface and its drivers.
- [🔌 I-T01-02: `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): the `gui` section, which holds `gui.capture.driver`.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the folder names under `extension/adapter/` and `tests/`.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds engine code and tests in `src/hscaffold/` and `tests/`, and no front end.

## 📊 Budgets touched

- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure): names of packs and adapters in the engine's code: 0, and adapters passing their contract suite: all, on the three systems.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests run on the three systems of the CI matrix (Windows, macOS, Linux).

## ☑️ Acceptance criteria

1. **Given** the registry, **when** its kinds are listed, **then** `capture` is one of them, with the group `hscaffold.captures`, and the Playwright driver is declared in the engine's `pyproject.toml` under that group. ([REQ-T12-08](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), [REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md))
2. **Given** `gui.capture.driver` unset, **when** a screenshot is taken, **then** the `playwright` driver is used, and every screenshot test that passed before passes unchanged. ([REQ-T12-08](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [UC-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md))
3. **Given** a stand-in driver package that registers a name set in `gui.capture.driver`, **when** the screenshots, the mock-up render and the adoption's screen drive run, **then** all three use that driver and no other, and no engine file names a driver class. ([REQ-T12-08](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), [UC-F10-03](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [UC-F10-07](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md))
4. **Given** the mock-up renderer, **when** it renders a mock-up, **then** it does so through the capture interface, and no Playwright class remains outside the driver's own folder. ([REQ-T12-08](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), [REQ-T12-01](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md))
5. **Given** each registered driver, **when** the contract suite of I-T12-01 runs on it, **then** it passes the nine tests. ([I-T12-01](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md), [REQ-T12-08](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md))
6. **Given** an installed driver, **when** `hscaffold doctor` runs, **then** it lists it with its interface version and whether it passed, and a driver whose `capabilities()` do not fit the project's interfaces is reported with the interface it cannot capture. ([REQ-T12-08](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md))
7. **Given** a name that no installed package registers, **when** a capture is asked for, **then** the command names the key, the installed drivers and the package to install, and writes nothing. ([REQ-T12-08](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), [I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#errors))
8. **Given** the engine installed without its optional extra, **when** the project has no graphical interface, **then** `playwright` is not installed and nothing fails, and **when** it has one, `hscaffold doctor` and the wizard say which extra or package to install. ([REQ-T12-08](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), [D61](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md))
9. **Given** a third-party driver package installed beside the engine with `pip`, `uv` or `pipx`, **when** the next command runs, **then** it finds the driver with no other registration step. ([REQ-T12-08](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), [REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md))

## 🚫 Out of scope

- Capture of native desktop applications, still open, see [Q13](../../specs/07-questions/q13-capture-of-native-desktop-applications.md).
- The other work of the epic, such as the pack index of [T9.41](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- Desktop capture through a web engine as such, which is [REQ-T12-04](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md) and not part of this ticket's row.

## 🧐 Assumptions

- The roadmap row names no business rule, entity or flow; the use cases linked above are those of the three callers the requirement names.
- REQ-T12-08 is "proposed, waiting for the owner's confirmation of its (Proposed) items": the default `playwright`, the group `hscaffold.captures`, the extra `hscaffold[gui]` and the two folders under `src/hscaffold/extension/adapter/capture/` are followed as proposed.
- The requirement writes the extra as `hscaffold[gui]`, while the roadmap writes the MCP extra as `harness-scaffold[mcp]`. The plan takes the distribution name that `pyproject.toml` declares, with the extra `gui`.
- The requirement asks `doctor` and the wizard to report drivers and the missing extra, but the roadmap row lists neither module among its paths. The ticket keeps criteria 6 and 8, and the plan names the files.
- The requirement says the frozen binary and the installers include the Playwright driver, but the row lists no path of `packaging/`. The most conservative option is to change no packaging file unless the extra would otherwise remove the driver from a channel, and then only to keep it.
- The row lists no `conf/app.yaml` path, though `gui.capture.driver` is a new key; where its default is written is settled by the plan.
- No specification says whether `ElectronCapture` and `TauriCapture` exist in the engine today; the ticket moves the drivers that exist and builds no new one.
