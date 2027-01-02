<h1 align="center">🎫 Tickets</h1>

<p align="center">
  <strong>One folder per roadmap ticket, with what it planned, delivered and decided, and the pages about the harness that ran them.</strong>
</p>

This folder holds the documents of the tickets of the **Harness-Scaffold** roadmap and the reports about the ticket
harness that worked them. It is not a code folder: it holds Markdown, text and JSON files and no source file, so this
README has no badges and no code graph. The harness that writes and checks every file below is the bootstrap harness
(`.claude/`), specified in [F5 Tickets](../specs/02-functional/f05-tickets/README.md) and ruled by the TKT rules
([`.claude/rules/tickets.md`](../../.claude/rules/tickets.md), one page per rule in
[`docs/harness/rules/`](../harness/rules/README.md)).

> [!NOTE]
> **Status:** one folder per ticket opened so far. The roadmap holds the tickets in
> ([phases](../specs/00-vision/roadmap/phases/README.md)). A folder appears when the ticket is opened by
> `/ticket-plan`, so a ticket not yet opened has none. Three phases are reported on (`HARNESS-EFFICIENCY-P0` to `P2`).

## 📑 Table of contents

- [Overview](#-overview)
- [Business logic](#-business-logic)
- [How it works](#️-how-it-works)
- [Code graph](#️-code-graph)
- [Structure](#-structure)
- [The folder of one ticket](#-the-folder-of-one-ticket)
- [The pages that are not a ticket](#-the-pages-that-are-not-a-ticket)

## 🔭 Overview

| Path | What it holds |
| --- | --- |
| `T<phase>.<nn>/` | One ticket (`T5.16`), with its six documents and `tests-evidences/` |
| [`LESSONS.md`](LESSONS.md) | Every problem the harness caused or let through, one lesson each |
| [`HARNESS-EFFICIENCY-P0.md`](HARNESS-EFFICIENCY-P0.md), [`P1`](HARNESS-EFFICIENCY-P1.md), [`P2`](HARNESS-EFFICIENCY-P2.md) | The efficiency report of each finished phase |
| [`HARNESS-WORK-P0.md`](HARNESS-WORK-P0.md), [`P1`](HARNESS-WORK-P1.md), [`P2`](HARNESS-WORK-P2.md) | The coordinator's work in each phase, which the efficiency report reads |

The ticket IDs are the roadmap's: `T<phase>.<nn>` (`T0.05`). The site leaves this folder out
([`mkdocs.yml`](../../mkdocs.yml), `exclude_docs`), so its pages link to the specifications by relative paths.

## 💼 Business logic

- **A ticket is traceable.** Its folder links the specification IDs it builds (`TICKET.md`), the plan the person
  approved (`PLAN.md`), the choices and their alternatives (`IMPLEMENTATION.md`) and the evidence of every check
  (`tests-evidences/`). A reviewer needs under an hour to read it ([TKT-14](../harness/rules/tkt-14.md)).
- **Nothing is built before the person approves the plan** (`**Plan:** 🟢 Approved`, [TKT-3](../harness/rules/tkt-3.md)),
  and nothing is pushed before the person reviews the code (`**Push:** 🟢 Approved`,
  [TKT-18](../harness/rules/tkt-18.md)). Both lines are in `PLAN.md`.
- **A ticket states nothing the specifications do not** ([TKT-8](../harness/rules/tkt-8.md)). A question they leave open
  gets the most conservative option, written as an assumption and checked by the reviewer.
- **Each gap in the harness is a lesson, then a fix, a test and a rule** ([TKT-22](../harness/rules/tkt-22.md)).
- **Each finished phase is measured** ([TKT-30](../harness/rules/tkt-30.md)): the next phase does not start until its
  report is valid.

## ⚙️ How it works

```mermaid
flowchart LR
    Roadmap[Roadmap phase pages] --> Open[/ticket-plan T5.16/]
    Open --> Ticket[TICKET.md]
    Ticket --> Plan[PLAN.md, person approves]
    Plan --> Run[/ticket-run T5.16/]
    Run --> Progress[PROGRESS.md events and timings]
    Run --> Evidence[tests-evidences/]
    Run --> Review[REVIEW.md]
    Run --> Explain[EXPLAIN.md and IMPLEMENTATION.md]
    Review --> Push[Person approves the push, one commit]
    Progress --> Phase[HARNESS-WORK and HARNESS-EFFICIENCY of the phase]
    Progress --> Lessons[LESSONS.md]
```

1. **Open.** `/ticket-plan <ID>` has the ticket-writer write `TICKET.md` and an empty `PROGRESS.md` from the roadmap and
   the specifications only ([TKT-2](../harness/rules/tkt-2.md)).
2. **Plan.** The planner returns a task graph, and the scribe writes `PLAN.md` ([TKT-3](../harness/rules/tkt-3.md)). The
   run stops for the person.
3. **Run.** `/ticket-run <ID>` runs the tasks in waves, in worktrees, then integrates, verifies and reviews
   ([TKT-4](../harness/rules/tkt-4.md), [TKT-5](../harness/rules/tkt-5.md), [TKT-12](../harness/rules/tkt-12.md)). The
   verifier saves its outputs in `tests-evidences/`, the reviewer's note becomes `REVIEW.md`, the explainer writes
   `EXPLAIN.md` and `IMPLEMENTATION.md`.
4. **Stop for the code review**, then **commit once** and open the pull request, merged by GitHub once CI passes
   ([TKT-18](../harness/rules/tkt-18.md), [TKT-28](../harness/rules/tkt-28.md)).
5. **Report.** When every ticket of a phase is merged, the `harness-efficiency` skill writes the phase's report from
   the `PROGRESS.md` files, and `progress.py coordinator --phase P<n> --write` writes its `HARNESS-WORK` page.

## 🕸️ Code graph

> No code graph: this folder holds documentation, evidence and reports, and no code, so graphify has nothing to draw.

## 📁 Structure

```text
docs/tickets/
├── README.md                    # This page
├── LESSONS.md                   # The harness's lessons, L-22 onwards, written by lessons.py
├── HARNESS-EFFICIENCY-P0.md     # One report per finished phase, P0 to P2
├── HARNESS-EFFICIENCY-P1.md
├── HARNESS-EFFICIENCY-P2.md
├── HARNESS-WORK-P0.md           # The coordinator's work per phase, written by progress.py coordinator
├── HARNESS-WORK-P1.md
├── HARNESS-WORK-P2.md
└── T5.16/                       # One folder per ticket opened
    ├── TICKET.md
    ├── PLAN.md
    ├── PROGRESS.md
    ├── REVIEW.md
    ├── EXPLAIN.md
    ├── IMPLEMENTATION.md
    └── tests-evidences/         # The outputs of the checks
```

## 📜 The folder of one ticket

Every ticket folder holds the six documents ([TKT-1](../harness/rules/tkt-1.md)) and `tests-evidences/`. Taking
[`T5.16`](T5.16/TICKET.md) as the example:

| File | Written by | Holds | Checked by |
| --- | --- | --- | --- |
| [`TICKET.md`](T5.16/TICKET.md) | ticket-writer | Sections `Roadmap`, `What it delivers`, `Features, use cases and business rules`, `Technical pages it builds on`, `Screens touched`, `Budgets touched`, `Acceptance criteria`, `Out of scope`, `Assumptions`. Each specification is linked by its ID | `ticket_refs.py check --ticket <ID>` and `check_ticket.py <ID>`: every ID resolves to its page, every link opens, the sections are in order |
| [`PLAN.md`](T5.16/PLAN.md) | planner (content), scribe (file) | `**Plan:**` and `**Push:**` status lines, the copied specification list, `Summary`, `Assumptions`, `Waves`, `Dependency graph`, `Tasks` (one `K<nn>` each: agent, files, brief, done-when, interface) and the `Task graph` json block. The text view is generated from the json block by `plan.py render`, never edited by hand | `check_plan.py` (the json block, interfaces, shared files, screens, approvals) and `plan.py` |
| [`PROGRESS.md`](T5.16/PROGRESS.md) | scribe, `progress.py` | `Status`, `📚 Specifications` (copied by `ticket_refs.py sync`), `📝 Events` (written only by `progress.py event`), `🔜 Follow-ups`, `⏱️ Timings` with the tokens of every `ticket-plan` and `ticket-run` ([TKT-10](../harness/rules/tkt-10.md)) | `progress.py timings --write` is the only writer of the timings |
| [`REVIEW.md`](T5.16/REVIEW.md) | scribe, from the reviewer's note | `Verdict`, `What changed`, `Acceptance criteria` with their evidence, `Look at first`, `Assumptions accepted`, `Follow-ups`. This is what the person reads before approving the push | The reviewer's rounds ([TKT-12](../harness/rules/tkt-12.md)) |
| [`EXPLAIN.md`](T5.16/EXPLAIN.md) | explainer | `What it does`, `How it works`, `Files and lines changed` (a table between `<!-- changes -->` markers, written by `ticket_tree.py changes --write`, a generated file getting one link and `🔄 generated`), `How to test it`, `Evidence`, `Assumptions accepted`, `Follow-ups` | `ticket_tree.py docs --ticket <ID>`: no placeholder left, every file and line a working link ([TKT-14](../harness/rules/tkt-14.md)) |
| [`IMPLEMENTATION.md`](T5.16/IMPLEMENTATION.md) | explainer | The constraints, then one section per decision: the option chosen, its alternatives, the trade-off and when to revisit it | The same check |
| `tests-evidences/` | verifier, scribe | Plain outputs (`ruff-check.txt`, `ruff-format.txt`, `mypy.txt`, `pytest.txt`, `ticket-refs.txt`, `onto-develop.txt`, `plan-view.txt`), `planner-facts.md`, and JSON verdicts (`verdict.json`, `review-findings.json`). A ticket with no evidence yet keeps a `.gitkeep` | `checks.py` produces them; the reviewer reads them |

Not every ticket folder holds the same evidence files: a ticket that changes no front end has no Playwright report, and
the older folders hold fewer outputs.

## 📋 The pages that are not a ticket

- **[`LESSONS.md`](LESSONS.md).** One lesson per problem, with an ID `L-<nn>` that never changes and is never reused (the
  lessons copied from the source project keep their IDs, so there are gaps). Each lesson has `Status`, `Seen`, `What happened`,
  `Cause`, `Fix`, then `Test` and `Rule` once fixed. Statuses: 🔴 Open, 🟡 Worked around, 🟢 Closed (fix, test and rule all
  exist), ⚪ By design. Its summary table counts them by status. `python3 .claude/scripts/reports/lessons.py` writes it (`add`, `update`, `list`, `format`) and `lessons.py
  check`, run by CI, refuses a page in another shape or a lesson the harness cites that is not here. Nothing else edits it.
- **`HARNESS-EFFICIENCY-P<n>.md`.** Written by the `harness-efficiency` skill once phase `P<n>` is done, from the
  facts of `efficiency.py collect --phase P<n>` and nothing else: what is unknown is written **not known**. Sections: Phase
  at a glance, Where the time went, Where the tokens went, Rework, Harness gaps met during the phase, The person's load,
  Levers to improve the harness (ranked), Data sources. `efficiency.py check` prints nothing when every report is valid
  (every section, no placeholder), and the start rule holds the next phase until it does ([TKT-30](../harness/rules/tkt-30.md)).
- **`HARNESS-WORK-P<n>.md`.** The main session's work and its helper agents, measured from the transcripts by
  `progress.py coordinator --phase P<n> --write` between the `<!-- coordinator -->` markers: active time and tokens by kind of
  branch (tickets, harness and fixes, others). Never edit it by hand.

<p align="center"><sub>Part of <a href="../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
