🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📸 [T12 Rendering and capture](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T12-08 Capture is pluggable

# 📌 REQ-T12-08 Capture is pluggable

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must find every capture implementation, its own included, through the registry as a kind of its own, choose it by the key `gui.capture.driver` (Proposed, default `playwright`), and render mock-ups, take screenshots and drive a running application only through the capture interface of [I-T12-01](../../../03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md), so that a team switches from Playwright to another driver by installing a package and changing one key, with no change to the engine ([D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

## 💭 Why

[I-T12-01](../../../03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) says a capture implementation is found by the registry, but [I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) lists four kinds and no capture group, and the engine as built names its Playwright classes directly: the screenshots, the adoption's screen drive and the mock-up renderer, which is a second Playwright class outside the interface. `playwright` is also installed for every project, with or without a graphical interface. A team that wants another browser driver has to change the engine's code. The nine contract tests of I-T12-01 already say what an equal driver must do.

## ☑️ Acceptance criteria

1. Given the registry, when its kinds are listed, then `capture` is one of them, with its entry-point group (Proposed: `hscaffold.captures`, the name the registry's rule gives every kind), and the first-party Playwright driver is declared in the engine's `pyproject.toml` under that group exactly as a third party would declare one ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
2. Given `gui.capture.driver` unset, when a screenshot is taken, then the `playwright` driver is used, and every screenshot test that passed before passes unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
3. Given `gui.capture.driver: <name>` and a package that registers that name, when the screenshots (`hscaffold gui screenshots`), the mock-up render (`hscaffold gui mockups`) and the adoption's screen drive run, then all three use that driver and no other, and no engine file names a driver class.
4. Given the mock-up renderer, when it renders a mock-up, then it does so through the capture interface ([REQ-T12-01](req-t12-01-mock-ups-rendered-by-a-headless-browser.md)), and no Playwright class remains outside the driver's own folder.
5. Given a driver, when the contract suite of I-T12-01 runs on it, then it passes the nine tests, and `hscaffold doctor` lists each installed driver with its interface version and whether it passed; a driver whose `capabilities()` do not fit the project's interfaces is reported with the interface it cannot capture.
6. Given a name that no installed package registers, when a capture is asked for, then the command names the key, the installed drivers and the package to install, and writes nothing.
7. Given the engine installed without its optional extra (Proposed: `hscaffold[gui]`), when the project has no graphical interface, then `playwright` is not installed and nothing fails; when the project has one, `hscaffold doctor` and the wizard say which extra or package to install. The frozen binary and the installers of [D17](../../../06-decisions/distribution/d17-install-channels.md) that set up a project with a graphical interface include the Playwright driver.
8. Given the engine's code, when its layout is checked, then the capture interface and each first-party driver sit in the extension layer, as every registered kind does (Proposed: the interface in `src/hscaffold/extension/adapter/capture/` and the Playwright driver in `src/hscaffold/extension/adapter/capture/playwright/`), and the modules reach a driver only through the registry ([REQ-T01-06](../../../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)).
9. Given a third-party driver package, when it is installed beside the engine with `pip`, `uv` or `pipx`, then the next command finds it, with no other registration step.

## 📊 Measure

Engine files that name a capture driver class outside the driver's own folder: 0. Drivers listed by `doctor` that have not passed the contract suite, shown without saying so: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md), [T1 Engine core](../../../03-technical/t01-engine-core/README.md).

## 🧪 Tests

`tests/extension/registry/` installs a throw-away package that registers a stand-in driver, sets `gui.capture.driver` to it, and checks that the screenshot, the mock-up render and the screen drive all reach it. `tests/contract/` runs the nine tests of I-T12-01 on every registered driver. A test installs the engine without the extra and runs `doctor` on a project with and without a graphical interface. On Windows, macOS and Linux.

## ❓ Open questions

[Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md) (capture of native desktop applications), unchanged: a native driver is one more registered implementation.

---

⬅️ [REQ-T12-07 A running application driven to each screen and state](req-t12-07-a-running-application-driven-to-each-screen-and-state.md) · ⬆️ [Up](README.md)
