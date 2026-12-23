# 🎫 T0.05: Package, entry point and `hscaffold --version`

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T0.05](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02) in [🛣️ P0: Foundations](../../specs/00-vision/roadmap/phases/01-p0-foundations.md)
- **Phase:** [🛣️ P0: Foundations](../../specs/00-vision/roadmap/phases/01-p0-foundations.md)
- **Sprint:** [S02](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02), no fixed dates (sprints are ordering groups): The engine's core
- **Epic:** [E0.2 Engine core](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#epics): the package and its command, the `harness.yaml` model, the registry, the logging and the error messages

## 🔭 What it delivers

- The package `harness-scaffold` with its Typer application and the `hscaffold` entry point, declared in `pyproject.toml`, as [REQ-T01-01](../../specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md) and [I-T01-01](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) state.
- One command class per command in `src/hscaffold/commands/`, each holding no logic and calling a module, as [the repository layout](../../specs/03-technical/repository-layout.md#tree) draws it.
- `hscaffold --version` printing the version and exiting 0, and `hscaffold --help` listing the commands built so far.
- A second-run test for the first commands, so that running one twice gives the same output, as [REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T01-01: One installable package with one command](../../specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md)
- [🔌 I-T01-01: Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)
- [📌 REQ-T01-03: Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [📜 D2: Python, with rich and Typer](../../specs/06-decisions/vision/d2-python-with-rich-and-typer.md)
- [📜 D16: Name: harness-scaffold, command `hscaffold`](../../specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#tree): `pyproject.toml` at the root and `src/hscaffold/commands/` as the place of one Typer command class per command, with no logic.
- [⚙️ T1 Engine core](../../specs/03-technical/t01-engine-core/README.md): the technical capability that holds REQ-T01-01 and I-T01-01.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a command line entry point and no front end.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): NFR-PERF-01, `hscaffold --version` prints in under 1 second from a cold start on a CI runner of each system (Proposed target).
- [💻 Platforms](../../specs/05-non-functional/platforms.md): NFR-PLAT-01, the command behaves the same on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** the package installed, **when** `uv run hscaffold --version` runs, **then** it prints the version and exits 0, on Windows, macOS and Linux. ([REQ-T01-01](../../specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md))
2. **Given** the installed package, **when** its metadata is read, **then** it declares one console script, `hscaffold`, and no other. ([I-T01-01](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md))
3. **Given** the package, **when** `hscaffold --help` runs, **then** it lists the commands built so far, each with one line of help, and exits 0. ([REQ-T01-01](../../specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md))
4. **Given** `hscaffold --version` already run, **when** it runs again on the same input, **then** the output and the exit code are the same. ([REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md))
5. **Given** the source, **when** the layout is read, **then** each command is one class in `src/hscaffold/commands/` that holds no logic and calls a module. ([REQ-T01-01](../../specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md))

## 🚫 Out of scope

- The `harness.yaml` model and its validation, see [T0.06](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02).
- The registry of language packs and adapters, see [T0.07](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02).
- The logging set-up and error messages, see [T0.08](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02).
- The frozen binary, see [T0.10](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s03).

## 🧐 Assumptions

- The roadmap row names no use case, business rule, entity or flow, so the acceptance criteria cite the technical requirements and the interface that state them.
- The unknown-command behaviour of REQ-T01-01 (usage with the nearest name, exit 2) is Proposed and not in the roadmap row's "done when", so it is left out of the criteria.
- The Python versions CI runs are open question Q1; the ticket takes whatever the project's `pyproject.toml` already fixes.
- The under 1 second start-up target is Proposed; it is a budget to keep, not a measured gate of this ticket's "done when".
