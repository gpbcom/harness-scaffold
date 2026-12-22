# 🎫 T6.15: The efficiency report of an epic

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T6.15](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17) in [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Phase:** [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Sprint:** [S17](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17), no fixed dates (sprints are ordering groups): the board, the pull request and the claim
- **Epic:** [E6.1 Board](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#epics): the board created from the roadmap, moved as tickets progress, shown in the terminal

## 🔭 What it delivers

- The efficiency report per epic, written from the facts collected from the epic's tickets, with its ranked levers fed to the next epic, as [UC-F7-10](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md) states. The code is in `src/hscaffold/module/rule/efficiency/`, with tests in `tests/module/rule/efficiency/`.
- A check that every figure of the report comes from the collected facts, as [E-F7-03](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md) and [BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md) require.
- The report of a phase is unchanged, as the roadmap row says, and the `default` pack reproduces today's flow ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- The timings and tokens it reads are those that the progress files hold, as [REQ-T06-07](../../specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md) states.

## 📚 Features, use cases and business rules

- [📝 UC-F7-10 Write the efficiency report of an epic](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md)
- [📝 UC-F7-06 Write the efficiency report of a phase](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)
- [🗃️ E-F7-03 Efficiency report](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md)
- [📏 BR-F4-04 Nothing is invented](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)
- [📏 BR-F5-10 Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [📌 REQ-T06-07 Timings, tokens and costs of each run](../../specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): the layers and folders of `src/hscaffold/`, where `module/rule/` holds the rules, enforcement and efficiency code (F7).
- [📌 REQ-T06-07 Timings, tokens and costs of each run](../../specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md): the progress files whose timings and tokens `hscaffold rule efficiency` reads.

## 🖥️ Screens touched

- ➖ No screen: the roadmap row names none, and UC-F7-10 says the collector and the check print findings as plain lines.

## 📊 Budgets touched

- [🎚️ Performance](../../specs/05-non-functional/performance.md#measure): NFR-PERF-08 asks the collection of a phase report of 30 tickets to end in under 5 minutes, and the phase report stays unchanged by this ticket.

## ☑️ Acceptance criteria

1. **Given** a recorded epic that is done, with timings, **when** the facts are collected twice, **then** the output is identical. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F7-10](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md))
2. **Given** a recorded epic, **when** its report is written from the collected facts, **then** the check that every figure comes from them passes. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F7-10](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md))
3. **Given** a report with a figure that is not in the facts, **when** the check runs, **then** it fails and names the figure, the section and the line. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F7-10](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md))
4. **Given** a lever without a priority, **when** the check runs, **then** it fails and names the section and the line. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F7-10](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md))
5. **Given** a ticket with no timings, **when** the facts are collected, **then** it is listed as "not known" and never guessed. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F7-10](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md))
6. **Given** a lever of an epic report, **when** the next epic's report is written, **then** it says what the lever changed. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F7-10](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md))
7. **Given** a done epic whose report is missing, **when** a later ticket starts, **then** no ticket is held by it. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F7-10](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md))
8. **Given** a phase, **when** its report is written, **then** it is the same bytes as before this ticket and may cite the epic reports. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md))
9. **Given** the `default` pack, **when** the existing tests run, **then** they pass unchanged. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F7-10](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md))

## 🚫 Out of scope

- The efficiency report of a phase and its collector, see [UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md).
- The board, its moves and its terminal view, see [T6.01](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17), [T6.02](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17) and [T6.03](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- Publishing a branch with its pull request, see [T6.04](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).

## 🧐 Assumptions

- The command names `hscaffold rule efficiency collect --epic <E>` and `check --epic <E>`, the path `<rules.efficiency.dir>/EFFICIENCY-E<n>.<m>.md` and the lever IDs `LV-E<n>.<m>-<nn>` are Proposed in UC-F7-10; the ticket follows them as the most conservative option.
- The acceptance criteria 1 to 7 restate the use case's own criteria and error flows; the roadmap row gives the rest.
- No design page of `docs/technical/` describes the efficiency report; the specifications and the repository layout carry it.
- The performance budget of the epic report is not stated; only the phase report's NFR-PERF-08 is, and it is kept as the conservative bound.
