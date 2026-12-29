# 🎫 T9.58: The roadmap's parallel plan

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.58](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates (sprints are ordering groups): every new epic starts, eight harness improvements among them
- **Epic:** [E9.7 The bootstrap harness's improvements in the engine](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the improvements this repository's bootstrap harness made while building the engine, each with its requirement or rule, and the failing rows of the parity checklist

## 🔭 What it delivers

- The parallel plan of the roadmap (which tickets can run at the same time, in lanes) and its Gantt charts, built from the phase pages and the ticket graph alone, with or without a project-management tool, as [REQ-T04-12](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md) states.
- A check that the written plan and charts are up to date, as [REQ-T04-12](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md) states.
- The hours of each ticket size calibrated from the agent time measured on a finished phase, as [REQ-T04-12](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md) states.
- The pilot tickets of a phase, as [REQ-T04-12](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md) states.
- The rows of the parity checklist for this work turned from `failing` to `carried`, as the [roadmap row](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T04-12: The roadmap's parallel plan, calibrated from the time measured](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md): "The engine must build, from the roadmap's phase pages and its ticket graph alone, the parallel plan of the roadmap".
- [📜 D63: The bootstrap harness's improvements become the engine's](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md): "The roadmap's parallel plan and its Gantt charts, the hours of each ticket size calibrated from the time measured, and the pilots of a phase".
- [📌 REQ-T06-19: The engine does everything the bootstrap does before replacing it](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md): the parity checklist whose rows the ticket turns to `carried`.
- [📏 BR-F5-17: A group starts the largest set of tickets that can run together](../../specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md): "the one with the most work after it in the ticket graph goes first (Proposed, as the parallel plan orders them)".
- [📌 REQ-T01-03: Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md): the second run of the command gives the same bytes (REQ-T04-12 criterion 8).

## 🏗️ Technical pages it builds on

- [🔌 I-T01-01 Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): `board` lists `gantt` with `--check`, `--calibrate`, `--pilots` and `--write` (Proposed), and invalid input exits 2.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): "`command/` holds no logic: each command class calls a module", and `model/` and `tests/` mirror the code.
- [🏗️ Architecture](../../technical/architecture.md#the-six-layers): the six layers, each using only the ones below it.
- [✅ Parity checklist](../../technical/parity.md): the row of `.claude/scripts/reports/roadmap_gantt.py`, "the calibration and the parallel plan of the roadmap", is `failing`.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a command that writes files and prints, and changes no front end.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): files changed by a second run, 0; differences between two runs of the same input, 0 bytes.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): commands with a test that ran on all three systems, all.

## ☑️ Acceptance criteria

1. **Given** the phase pages and the ticket graph (each ticket's prerequisites, areas, size and external items, the hours of each size, and the scenarios with their lanes), **when** `hscaffold board gantt` (Proposed name) runs, **then** it writes the plan page between its markers and the Gantt charts beside the ticket graph, and nothing else. ([REQ-T04-12](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md))
2. **Given** a scenario of K lanes, **when** the schedule is built, **then** a ticket starts once every ticket it needs is merged and no open ticket shares one of its areas, holds its lane until it is merged, one person reviews the tickets one after another, and the ticket with the most work after it goes first. ([REQ-T04-12](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md), [BR-F5-17](../../specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md))
3. **Given** tickets already merged on the development branch, **when** the schedule is built, **then** it starts on the day of the last one merged, and those tickets are drawn as done. ([REQ-T04-12](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md))
4. **Given** a written plan or chart that differs from what the roadmap gives, **when** the command runs with `--check`, **then** it prints one line per stale output and exits 1; with no stale output it prints nothing. ([REQ-T04-12](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md))
5. **Given** a finished phase, **when** the command runs with `--calibrate P<n>`, **then** each size with at least `board.calibration-min-tickets` (Proposed, default 3) measured tickets takes their median agent hours, a size with fewer keeps its estimate times the phase's ratio of measured to estimated hours, the table is printed, and the ticket graph is written only with `--write`. ([REQ-T04-12](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md))
6. **Given** a phase with kinds of area that no earlier phase names, **when** the command runs with `--pilots P<n>`, **then** it prints, for each kind, the ticket of that kind with the fewest prerequisites in the phase, and `no pilot left` once each kind has a merged ticket. ([REQ-T04-12](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md))
7. **Given** a phase whose page or ticket graph is missing or mistyped, **when** the command runs, **then** it names the page or the key, exits 2 and writes nothing. ([REQ-T04-12](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md))
8. **Given** the same roadmap and the same merged tickets, **when** the command runs twice, **then** the outputs are byte for byte the same. ([REQ-T04-12](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md), [REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md))
9. **Given** a sample roadmap of two phases and six tickets on three areas, two of them merged with measured times, **when** the tests run on Windows, macOS and Linux, **then** they pass for the schedule of one and of two lanes, a stale chart caught by `--check`, a calibration with three measured tickets of one size and one of another, and the pilots of a phase that opens a front end. ([REQ-T04-12](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md))
10. **Given** the built command, **when** the parity checklist is read, **then** the row of `.claude/scripts/reports/roadmap_gantt.py` is `carried` and its `xfail` mark is removed. ([REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), [D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md))

## 🚫 Out of scope

- The start rule and the start of a group, the other use of the ticket graph, see [T9.57](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The watch and the progress report, see [T9.54](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The removal of the bootstrap harness, a step of its own outside [D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

## 🧐 Assumptions

- REQ-T04-12 is proposed: the command `hscaffold board gantt`, the key `board.calibration-min-tickets` and its default 3 are Proposed. The ticket takes them as written.
- The roadmap row's paths are `module/ticket/schedule/`, its models and its tests, while the command sits under `board`. The command class, its registration, the configuration key, the parity test and `docs/technical/parity.md` are outside those paths. The plan lists each file it changes there.
- The parity test `tests/e2e/parity/progress/test_efficiency.py` looks for a `--from-phase` option, while REQ-T04-12 and I-T01-01 name `--calibrate P<n>`. The ticket follows the specifications and changes the test with the row.
- REQ-T04-12 does not define a "kind of area" of the pilots. The most conservative reading is the behaviour of the bootstrap harness's `roadmap_gantt.py pilots`.
- The specifications name no format for the Gantt charts beyond their place beside the ticket graph. The most conservative reading is the outputs of the bootstrap harness's `roadmap_gantt.py build`.
- The roadmap row names no use case, screen, entity or flow, so the acceptance criteria cite the requirement and the pages it cites.
