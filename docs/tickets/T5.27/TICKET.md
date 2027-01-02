# 🎫 T5.27: Parity with the bootstrap harness

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.27](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): The whole method, for one ticket and for a group, the flow as data, the specifications from the interview and parity with the bootstrap
- **Epic:** [E5.2 Tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the ticket method on the orchestrator: open, plan, run, check, review, push approval, finish, groups, efficiency, plan questions, the verified assignee, fix routing, progress states, the documents' icons and parity

## 🔭 What it delivers

- A parity checklist of what the bootstrap harness does, built from the TKT rules, the commands of `command-skills.json` and the bootstrap's scripts and workflows, with one row for each, naming the engine's feature that replaces it, in `docs/technical/`, as [REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) states.
- A test for each row that proves the engine's feature on a sample project, in `tests/e2e/parity/`, on the three systems, as [REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) says under Tests.
- A check that reads the checklist and fails on a TKT rule, a command or a script with no row, and on a row with no test, naming it, as [REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) states.
- For each feature the engine deliberately does not carry over, a row that states why and the owner's decision, as [REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) requires.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-19 The engine does everything the bootstrap does before replacing it](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md): "proved by a parity checklist built from the TKT rules and the bootstrap's features, each item proved by a test".
- [📜 D34 A bootstrap harness copied from the source project's](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md): "Once P5 is done, the engine runs Harness-Scaffold's own tickets and the copy is removed".
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): today's behaviour is unchanged, and the `default` pack reproduces today's flow with its existing tests passing unchanged.

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#tree): the tests of the engine are under `tests/`, with `e2e/` on temporary folders on the three systems.
- [🏗️ Architecture](../../technical/architecture.md): the layers of the engine and its orchestrator, whose features the rows of the checklist name.

## 🖥️ Screens touched

- ➖ No screen: the ticket adds tests and a documentation page, and changes no front end.

## 📊 Budgets touched

- [🎚️ Platforms](../../specs/05-non-functional/platforms.md#measure): the parity tests run on the three systems of the CI matrix (Windows, macOS, Linux).

## ☑️ Acceptance criteria

1. **Given** the TKT rules, the commands of `command-skills.json` and the bootstrap's scripts and workflows, **when** the parity checklist is built, **then** it has one row for each, naming the engine's feature that replaces it. ([📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md))
2. **Given** the checklist, **when** a test reads it, **then** it fails on a TKT rule, a command or a script with no row. ([📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md))
3. **Given** a line of the checklist with no test, **when** the check runs, **then** it fails and names the line. ([📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md))
4. **Given** a row of the checklist, **when** its test runs, **then** it proves the engine's feature on a sample project and not only that it exists, and the tests pass on the three systems. ([📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md))
5. **Given** a row that the engine deliberately does not carry over, **when** it is listed, **then** it states why and the owner's decision, never silently. ([📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md))
6. **Given** any row that fails, **when** the removal of the bootstrap is asked for, **then** it is held and the failing rows are named. ([📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), [📜 D34](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md))
7. **Given** the bootstrap harness, **when** the parity check runs, **then** it changes no file of the bootstrap. ([📜 D34](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md))
8. **Given** the `default` pack, **when** the ticket is done, **then** it reproduces today's flow and its existing tests pass unchanged. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- Removing the bootstrap harness, which happens once P5 is done, see [📜 D34](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).
- Running a ticket of the source project end to end on the engine, which P10 takes, see [🛣️ P5: what it hands to the next phases](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#dependencies).

## 🧐 Assumptions

- The file of the checklist in `docs/technical/` is not named: the plan takes one new page there, listed wherever the documentation tests require it.
- What counts as a feature of the bootstrap is not enumerated beyond the TKT rules, the commands of `command-skills.json` and the bootstrap's scripts and workflows: the checklist takes those three sources.
- No owner's decision is recorded for dropping a feature of the bootstrap: no row is marked as dropped without one, the rules that are dormant here included.
- The roadmap row places the ticket in `tests/e2e/parity/` and `docs/technical/`: it builds no missing engine feature, and a feature the engine lacks leaves its row failing and reported to the person.
- No command that asks for the removal of the bootstrap is specified: the failing parity check, which names the rows, is what holds it.
- The sample project of the tests is not described: each test builds the smallest temporary project its row needs.
- REQ-T06-19 is marked proposed, waiting for the owner's confirmation: it is followed as written.
