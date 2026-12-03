# CLAUDE.md

@AGENT.md

## Class layout

- **Async methods MUST always be declared after the sync methods**, within each banner section of a class: under
  "Internal Helpers Methods", the sync helpers then the async helpers; under "Publicly Exposed Methods", the sync
  public methods then the async ones (`AGENT.md`, "File shape").

## Layout

Harness-Scaffold is one Python package, `src/hscaffold/`, with its tests in `tests/`, laid out as
`docs/specs/03-technical/repository-layout.md` says. `AGENT.md` is SimpleERP's, verbatim, under a section of its own
at the top that says what differs here (D21): read that section first.

## The harness

Harness-Scaffold is the generic engine that SimpleERP's ticket harness becomes (`README.md`). Until the engine can run
its own tickets, it is built with a **bootstrap harness**: SimpleERP's harness copied into this repository and adapted
to it (D34, T0.04), in `.claude/` (the package `bootstrap_harness` in `.claude/scripts/`), its tests in
`tests/harness/`, and the CI scripts it relies on in `.github/scripts/bootstrap_ci/` with their tests in `tests/ci/`.
It is written for Python 3.13 and Linux, CI checks it in a job of its own, and it is removed once P5 is done, when the
engine runs these tickets itself.

- **Rules:** the TKT rules are indexed in `.claude/rules/tickets.md`, which every session loads: one entry per rule,
  its statement and its page. **Each rule's full text (Rule, Why, Check) is its page `docs/harness/rules/tkt-<n>.md`:
  read it before you act on the rule or change it.** Every rule names its enforcers in
  `.claude/rules/enforcement.json`. A gap found in the harness is closed with the fix, a test that fails without it,
  and the rule with its enforcers (TKT-22).
- **Specifications:** `docs/specs/`, in SimpleERP's format: one page per item, each with its ID. Capabilities
  `02-functional/fNN-*/` (use cases, screens, business rules, data, flows), technical capabilities `03-technical/tNN-*/`,
  non-functional `05-non-functional/`, decisions `06-decisions/`, open questions `07-questions/`. A ticket states
  nothing the specifications or the roadmap do not state (TKT-8).
- **Roadmap:** `docs/specs/00-vision/roadmap/phases/`, one page per phase (P0 to P10) with its epics, sprints and
  tickets, and the ticket graph in `phases/gantt/ticket-graph.json`: a ticket's prerequisites are the tickets of the
  sprint before its own, since sprints are ordering groups (D33).
- **Tickets:** the roadmap's tickets, IDs `T<phase>.<nn>` (`T0.05`), are worked by an agent graph under the TKT rules.
  `/ticket-plan <ID>` writes `TICKET.md` and `PLAN.md`, then stops for the person's approval (TKT-3);
  `/ticket-run <ID>` runs the plan, then stops for the person's code review (TKT-18); the next run commits it once
  and opens its pull request to `develop` (TKT-5, TKT-15). Several run at once in the main checkout, on
  `feature/tickets`, under the start rule (TKT-16); `/issue-plan` and `/issue-run` take a group (TKT-20).
- **Commands:** `python3 .claude/scripts/tickets/tickets.py list|prune|branches|sync|setup` (open tickets, cleanup,
  branch verdicts, pruning and rebasing, the git hooks once per clone), `/board` (TKT-17), and
  `python3 .claude/scripts/github/publish.py --title "<title>" --body-file <file>` to push a branch with its
  `automerge` pull request (TKT-28).
- **Progress every 2 minutes** (TKT-9): when a ticket workflow starts, arm the Monitor tool with
  `python3 .claude/scripts/reports/progress.py watch --every 120 --run <run id>` and relay each report in full.
- **GitFlow** (TKT-15, TKT-25, TKT-28): the repository is `gpbcom/harness-scaffold`, its board the GitHub project
  **Harness-Scaffold roadmap**; `develop` and `master` change only through pull requests, merged by `automerge.yml`
  once CI passes. No commit is made outside the harness unless the person asks; once committed, a branch is pushed
  with automerge without asking; a push to `develop` or `master` still asks.
- **Not used here yet:** SimpleERP's front-end and Playwright checks (TKT-21), its release workflow (TKT-26), the
  graphify graphs of its READMEs (TKT-29) and its CI agent team (TKT-31, TKT-32) have nothing to act on in this
  repository: their rules stay, dormant, until the engine's own roadmap brings what they need.
- **Agents:** `.claude/agents/` (planner and reviewer on opus, workers on sonnet, mechanical work on haiku, TKT-7);
  workflows in `.claude/workflows/`. Clean up after yourself (TKT-27).
