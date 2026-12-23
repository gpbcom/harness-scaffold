🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T01-01 One installable package with one command

# 📌 REQ-T01-01 One installable package with one command

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must install as one package, `harness-scaffold`, that provides one command, `hscaffold`, built with Typer, with one command class per command, and it must run the same way on Windows, macOS and Linux.

## 💭 Why

Every functional capability starts from a command ([F1](../../../02-functional/f01-project-setup/README.md) to [F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)). One package and one command keep the install, the documentation and the contract with the AI coding tools simple ([D1](../../../06-decisions/vision/d1-engine-plus-generated-configuration.md), [D2](../../../06-decisions/vision/d2-python-with-rich-and-typer.md), [D16](../../../06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md)). The first frozen binary and the PyPI package ([D17](../../../06-decisions/distribution/d17-install-channels.md)) hold the same command.

## ☑️ Acceptance criteria

1. Given a clean machine with a supported Python ([Q1](../../../07-questions/q1-minimum-python-version.md)), when `uv tool install harness-scaffold` or `pipx install harness-scaffold` has run, then `hscaffold --version` prints the version and exits 0, on Windows, macOS and Linux.
2. Given the frozen binary of [D17](../../../06-decisions/distribution/d17-install-channels.md) and no Python on the path, when `hscaffold --version` runs, then it prints the same text and exits 0.
3. Given the package, when it is installed, then it declares one console script, `hscaffold`, and no other ([I-T01-01](../../../03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)).
4. When `hscaffold --help` runs, then it lists the commands built so far, each with one line of help, and exits 0.
5. When a command that does not exist is typed, then `hscaffold` prints its usage with the nearest command name (Proposed) and exits 2.
6. Given the source, when the layout is read, then each command is one class in `src/hscaffold/command/` that holds no logic and calls a module ([REQ-T01-06](../../../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)).

## 📊 Measure

Time to print `--version` from a cold start: under 1 second on a CI runner of each system (Proposed). Number of console scripts the package installs: exactly 1.

## 🚦 Priority

Must.

## 🔗 Capabilities served

Every capability: [F1](../../../02-functional/f01-project-setup/README.md), [F2](../../../02-functional/f02-project-adoption/README.md), [F3](../../../02-functional/f03-harness-lifecycle/README.md), [F4](../../../02-functional/f04-specifications/README.md), [F5](../../../02-functional/f05-tickets/README.md), [F6](../../../02-functional/f06-board-gitflow-and-release/README.md), [F7](../../../02-functional/f07-rules-and-enforcement/README.md), [F8](../../../02-functional/f08-qa-persona-fleet/README.md), [F9](../../../02-functional/f09-team-collaboration/README.md), [F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md). Also [T9](../../../03-technical/t09-terminal-experience/README.md) and [T10](../../../03-technical/t10-distribution/README.md).

## 🧪 Tests

`tests/command/` runs the Typer application in-process and as a child process (`python -m hscaffold`) for `--version`, `--help` and an unknown command. CI runs it on Windows, macOS and Linux ([P0](../../../00-vision/roadmap/phases/01-p0-foundations.md), ticket T0.05). The frozen binary is checked by the job of ticket T0.10.

## ❓ Open questions

[Q1](../../../07-questions/q1-minimum-python-version.md) (the Python versions CI runs and PyPI supports).

---

⬆️ [Up](README.md) · ➡️ [REQ-T01-02 `harness.yaml` validated with clear errors](req-t01-02-harness-yaml-validated-with-clear-errors.md)
