# 🎫 T9.57: The start rule and groups

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.57](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates (sprints are ordering groups): every new epic starts, eight harness improvements among them
- **Epic:** [E9.7 The bootstrap harness's improvements in the engine](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the improvements this repository's bootstrap harness made while building the engine, each with its requirement or rule, and the failing rows of the parity checklist

## 🔭 What it delivers

- A ticket held when the checkout it would start in lacks the work of a merged prerequisite, as [BR-F5-16](../../specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md) states.
- A group that starts the largest set of its tickets that can run together, with the pilots of a new phase first, as [BR-F5-17](../../specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md) states.
- The area lock, the root-file row and `--force` of the start rule, as [BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) states.
- The issue references of a group, as [UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md) states.
- The start gate on a phase's efficiency report, as [UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md) states.
- The rows of the parity checklist for this work turned from `failing` to `carried`, as the [roadmap row](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) states.

## 📚 Features, use cases and business rules

- [📏 BR-F5-16: A ticket starts only in a checkout that holds its merged prerequisites](../../specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md): "the start rule holds the ticket and names the prerequisite and the command that brings the checkout up to date".
- [📏 BR-F5-17: A group starts the largest set of tickets that can run together](../../specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md): "the engine starts at once the largest set of its approved tickets that the start rule allows together".
- [📏 BR-F5-08: The start rule](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md): "A ticket starts only when every prerequisite is done, no open ticket and no live run is on the same areas or files".
- [📝 UC-F5-09: Plan and run a group of tickets](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md): "`<refs>` is `T2.04`, `E2.1`, `P2` or an issue reference of the project-management tool".
- [📝 UC-F7-06: Write the efficiency report of a phase](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): "The start rule refuses the tickets of the next phase until the report is valid".
- [📜 D63: The bootstrap harness's improvements become the engine's](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md): "A group starts at once the largest set of its tickets that can run together, and a new phase is rehearsed first by one pilot ticket per new kind of area".
- [📌 REQ-T06-19: The engine does everything the bootstrap does before replacing it](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md): the parity checklist whose rows the ticket turns to `carried`.

## 🏗️ Technical pages it builds on

- [🔌 I-T01-01 Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): `ticket` lists `run`, `next` and `check` with `--force`, a check that fails exits 1 and invalid input exits 2.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): "`command/` holds no logic: each command class calls a module", and `model/` and `tests/` mirror the code.
- [🏗️ Architecture](../../technical/architecture.md#the-six-layers): the six layers, each using only the ones below it.
- [✅ Parity checklist](../../technical/parity.md): the rows of `TKT-16`, `TKT-20`, `TKT-30` and `tickets-check` are `failing`.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the start rule and the group run of the command line, and changes no front end.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): NFR-PERF-07, at most 8 agents run at once, and the limits are shared by every running ticket.
- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): files changed by a second run, 0.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): commands with a test that ran on all three systems, all.

## ☑️ Acceptance criteria

1. **Given** a prerequisite merged on the development branch and a checkout, main or the ticket's own worktree, that lacks its work, **when** the ticket is started, **then** it is held, naming the prerequisite and the command that brings the checkout up to date. ([📏 BR-F5-16](../../specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
2. **Given** a checkout that holds the merge, a worktree made from the development branch after it, a prerequisite done because its issue was closed with nothing merged, or a ticket with no prerequisite, **when** the ticket is started, **then** this rule does not hold it. ([📏 BR-F5-16](../../specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
3. **Given** an open ticket or a live run on the same area, **when** a ticket of that area is judged, **then** it is held, the areas coming from the language packs and the layout of the project. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
4. **Given** a ticket whose area names a file at the repository root, such as `mkdocs.yml`, **when** the areas are locked, **then** that file alone is locked, never the folders of the area's other paths. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
5. **Given** a held ticket, **when** the person starts it with `--force`, **then** it starts and the problems, a missing prerequisite among them, are logged in its `PROGRESS.md`; a done or finished ticket, and a ticket with no verified assignee or someone else's, never start by it. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
6. **Given** a project-management tool with issue references, **when** a group is named by one, **then** it holds the ticket of that reference; an unknown reference is named and nothing starts. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
7. **Given** approved tickets of a group that overlap on an area or a plan file, **when** the group runs, **then** the largest set the start rule allows together starts at once, none overlapping another of the set or a running ticket, the one with the most work after it in the ticket graph going first, and no more than `tickets.max-running` when the team sets it. ([📏 BR-F5-17](../../specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
8. **Given** a group that is a whole phase with kinds of area that no earlier phase has, **when** it runs, **then** one pilot of each kind, the ticket of that kind with the fewest prerequisites in the phase, starts first, and the rest once each kind has a merged ticket. ([📏 BR-F5-17](../../specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
9. **Given** a group that is not a whole phase, the `--no-pilots` option, or `tickets.pilots` off, **when** it runs, **then** no pilot is taken and the largest set starts. ([📏 BR-F5-17](../../specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
10. **Given** a done phase without a valid efficiency report and `rules.efficiency.required-before-next-phase` true (the default), **when** a ticket of the next phase is started, **then** the start rule refuses it and names the command to run; a forced start is logged. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md))
11. **Given** a group already run, **when** the same references run again, **then** no ticket starts twice, and the tests of the start and of the group pass on Windows, macOS and Linux. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
12. **Given** the built behaviour, **when** the parity checklist is read, **then** the rows of `TKT-16`, `TKT-20`, `TKT-30` and `tickets-check` are `carried` and the `xfail` marks of their tests are removed. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))

## 🚫 Out of scope

- The session sync that brings the shared work branch up to the development branch, and the board refresh, see [T9.61](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- The roadmap's parallel plan, its Gantt charts and the list of a phase's pilots, see [T9.58](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The cap on running agents and on starts per minute across the machine, see [T9.53](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The Git hooks and the agent hooks, see [T9.62](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).

## 🧐 Assumptions

- BR-F5-16 and BR-F5-17 are proposed. `--no-pilots`, `tickets.pilots` (on by default), `tickets.max-running` and the order by work after a ticket are Proposed. The ticket takes them as written.
- The roadmap row's paths are `module/ticket/start/`, `module/ticket/group/` and their tests. The command options, the configuration keys, any model, the parity tests and `docs/technical/parity.md` are outside them. The plan lists each file it changes there.
- The parity rows the ticket turns are read from D63 and the roadmap row: `TKT-16`, `TKT-20`, `TKT-30` and `tickets-check`. The rows of `tickets-list`, `tickets-setup` and `.claude/scripts/tickets/tickets.py` (done, next and watch) are not taken, since the roadmap row does not name them and no P9 row names them either.
- `tests/e2e/parity/start/` also holds `xfail` tests that no checklist row names (the largest set, a checkout behind its prerequisites, a start checked without starting, the pilot tickets). The ticket removes the mark of each one its behaviour makes pass, since the marks are strict.
- The pilot test calls `hscaffold ticket pilots`, which I-T01-01 does not list, while REQ-T04-12 gives the pilots to `board gantt --pilots` (T9.58). The ticket adds no `ticket pilots` command, and leaves that test marked.
- The specifications do not define a "kind of area". The most conservative reading is the behaviour of the bootstrap harness's `roadmap_gantt.py pilots`. T9.57 and T9.58 need no ticket of each other, so the group run cannot count on T9.58's code.
- The start rule across several people's machines (UC-F9-04) is not named by the roadmap row and is not changed.
