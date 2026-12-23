# 🎫 T5.12: Timings, tokens and the efficiency report

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.12](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): the whole method, for one ticket and for a group, the flow as data, the specifications from the interview and parity with the bootstrap
- **Epic:** [E5.2 Tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the ticket method on the orchestrator: open, plan, run, check, review, push approval, finish, groups, efficiency, plan questions, the verified assignee, fix routing, progress states, the documents' icons and parity

## 🔭 What it delivers

- Per run, the elapsed time and the tokens of each agent kind and model, each API call counted once, written to the ticket's progress file, as [REQ-T06-07](../../specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md) states.
- When a phase is done, the efficiency report: where time and tokens went, the rework, the harness gaps, the person's load and a ranked list of levers, from the facts the engine collected, as [UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md) and [E-F7-03](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md) state.
- At the same moment, the engine draws every code graph of the project once and publishes them as a change of their own, and no ticket step draws, regenerates or commits a code graph, as [D57](../../specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md) states.
- The cost limits of [Q11](../../specs/07-questions/q11-cost-limits-of-agent-runs.md) are not built until answered: a per-run and per-ticket limit in `harness.yaml`, off by default (Proposed), as the roadmap row says.
- The code is in `src/hscaffold/module/ticket/timing/`, `src/hscaffold/module/rule/efficiency/` and `src/hscaffold/module/ticket/phase/`, with its tests in `tests/module/ticket/timing/`, `tests/module/rule/efficiency/` and `tests/module/ticket/phase/`, as the roadmap row says.

## 📚 Features, use cases and business rules

- [📝 UC-F7-06 Write the efficiency report of a phase](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)
- [🗃️ E-F7-03 Efficiency report](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md)
- [📌 REQ-T06-07 Timings, tokens and costs of each run](../../specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)
- [📜 D57 Code graphs are drawn only when a phase ends](../../specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md)
- [📏 BR-F5-05 One commit per ticket, with only its own files](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)
- [📏 BR-F5-08 The start rule](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `ticket/` and `rule/` are folders of `module/`, where the roadmap row places the timing, efficiency and phase code.
- [⚙️ T6 Orchestrator](../../specs/03-technical/t06-orchestrator/README.md): the run journal and the tokens read from each agent's output by the AI coding tool adapter, as REQ-T06-07 states.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds the timings, the report and the graph drawing in the engine. UC-F7-06 says "Terminal screens: None", and the ticket changes no front end.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md): NFR-PERF-08, collecting the efficiency report of a phase of 30 tickets must take under 5 minutes (Proposed).

## ☑️ Acceptance criteria

1. **Given** a recorded run, **when** its timings and tokens are written to the progress file, **then** they match the recorded values and no API call is counted twice. ([📌 REQ-T06-07](../../specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), [📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md))
2. **Given** a tool that reports no tokens or no cost, **when** the figures are recorded, **then** they are `not known` and never an estimate. ([📌 REQ-T06-07](../../specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), [📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md))
3. **Given** a sample phase that is done, **when** the report is written, **then** it holds the sections of E-F7-03 in order, and a check that every figure comes from collected facts passes. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md))
4. **Given** a report with a figure not in the facts, or a lever with no priority, **when** the check runs, **then** it fails and names the section, the line or the lever. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md))
5. **Given** a sample project run through a phase, **when** its tickets run, **then** no ticket step writes a file under `.graphify/` and no ticket's commit holds one. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md))
6. **Given** the phase is done, **when** the phase-end step runs, **then** the graph of every README folder is drawn once, in a change of its own, and running the step again changes nothing. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md))
7. **Given** a phase of 30 tickets, **when** the facts are collected, **then** it ends in under 5 minutes (Proposed). ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md))

## 🚫 Out of scope

- The cost limits of runs and tickets, not built until Q11 is answered, see [Q11](../../specs/07-questions/q11-cost-limits-of-agent-runs.md).
- Provider, model, reasoning level and turns of each step, and the cost from the catalogue's prices, see [T5.25](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The icons of the report, see [T5.30](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The start rule that holds the next phase, see [T5.11](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).

## 🧐 Assumptions

- The command names `hscaffold rule efficiency collect` and `check`, the path `<rules.efficiency.dir>/EFFICIENCY-P<n>.md` and the keys of `harness.yaml` are marked Proposed in UC-F7-06 and E-F7-03; they are used as written.
- Money is not computed, as E-F7-03 says: cost is given in tokens by model and tier.
- Pull-request figures are `not known` when no Git host adapter is available, as UC-F7-06 says.
- Collection under 5 minutes for 30 tickets is NFR-PERF-08, marked Proposed.
- "Tests pass" is read as the done check of the project; the roadmap row gives no list of systems for this ticket.
