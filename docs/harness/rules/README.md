# Ticket rules

These rules apply to every ticket of the Harness-Scaffold roadmap (`docs/specs/00-vision/roadmap/phases/`), worked by the
agent graph of `.claude/agents/` and `.claude/workflows/`. They apply to the person and to every agent.

## How the rules are kept

- **Each rule has its own page here, `tkt-<n>.md`**, with the same three parts: **Rule**, **Why**, **Check**. Its
  heading carries the anchor `tkt-<n>`, the one the rule always had.
- **The index every session loads is [`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md)**: for each
  rule its ID, its title, a statement of one to three lines and the link to its page, with the same anchor. Only the
  index costs every session its bytes; a page is read when a rule is applied (LV-P0-08 of
  [the P0 report](../../tickets/HARNESS-EFFICIENCY-P0.md)). The index and the instruction files every session loads
  stay under the byte budget of TKT-22.
- Each rule has an ID (`TKT-<n>`) that never changes. A new rule takes the next free ID: its page here, its entry in
  the index, and its enforcers in [`.claude/rules/enforcement.json`](../../../.claude/rules/enforcement.json) (TKT-22).
- **A gap found in the harness is closed with three things:** the fix, a test that fails without it, and the rule that
  makes it a gap (a new rule or a changed one), with its enforcers in `.claude/rules/enforcement.json`.
  It is recorded first as a lesson of [`docs/tickets/LESSONS.md`](../../tickets/LESSONS.md), by
  `python3 .claude/scripts/reports/lessons.py add`, the day it is met, and closed there with its test and its rule.
- A rule that changes changes its page, and its statement in the index when the change is one the statement says.

## What the rules work on

| What | Where |
| --- | --- |
| Product and repository | Harness-Scaffold, the GitHub repository named in `.claude/harness.json` (`repo`: `gpbcom/harness-scaffold`), which every harness script reads instead of a name written in its code |
| Board | The GitHub project **Harness-Scaffold roadmap** (`project_title` of `.claude/harness.json`) |
| Roadmap | One page per phase, `docs/specs/00-vision/roadmap/phases/NN-pK-<slug>.md` (`01-p0-foundations.md` to `11-p10-hosted-services.md`: phases P0 to P10, however many there are), their overview `phases/README.md`, the ticket graph `phases/gantt/ticket-graph.json`, and the generated parallel plan `phases/parallel-plan.md` and `phases/gantt/parallel-plan.html` |
| Tickets | `T<phase>.<number>`, such as `T0.07` or `T10.03`; epics `E<phase>.<number>`; phases `P<phase>` |
| Specifications | `docs/specs/`, written to the templates of `docs/specs/_templates/`: features `F6`, use cases `UC-F6-01`, screens `S-F6-01`, business rules `BR-F6-01`, entities `E-F6-01`, flows `FL-F6-01`, technical requirements `REQ-T01-01`, decisions `D123` |
| Layout | The repository layout of decision D438 ([d438-repository-layout.md](../../specs/06-decisions/technical/d438-repository-layout.md)): `backend/models`, `backend/shared/<lib>`, `backend/<service>`, `frontend/backoffice`, `frontend/portals/<portal>`, `frontend/mobile`, `frontend/packages/<pkg>`, `plugins/<plugin>`, `sdk`, `infra/{compose,helm,terraform}`, `packs/`, `tests/` |
| Code rules | `AGENT.md` at the repository root |
| Toolchains | uv (Python 3.13: ruff, mypy, pytest), pnpm (Node 22: the front ends, Vitest, Playwright), terraform and helm |

## Design pages

How parts of the harness work, beyond what one rule says:

- [The load of the checks](../check-load.md): the machine-wide queue of the heavy work (`HS_HEAVY_SLOTS`), the
  worker's light stop hook against the verifier's full gate, process groups that leave no process behind, and the
  VS Code settings that keep the editor off the workers' worktrees (TKT-6, TKT-13, TKT-16, TKT-27).
- [The progress report](../progress-report.md): the one template of the 2-minute report that `tickets.py watch`
  and `progress.py watch` print, its six sections, their sources, the bars and `HS_USAGE_CACHE` (TKT-9, TKT-20).

## The rules

| ID | Rule |
| --- | --- |
| [TKT-1](tkt-1.md) | A ticket is a roadmap ticket, with one folder in `docs/tickets/<ID>/` |
| [TKT-2](tkt-2.md) | `TICKET.md` states what to deliver and how it is accepted, from the specifications only |
| [TKT-3](tkt-3.md) | `PLAN.md` is a task graph, and nothing is built before the person approves it |
| [TKT-4](tkt-4.md) | Tasks are split to run in parallel as much as possible |
| [TKT-5](tkt-5.md) | Every worker runs in its own worktree and hands its changes off uncommitted; the ticket is committed once, when it is done, and reaches `develop` through its pull request |
| [TKT-6](tkt-6.md) | A ticket is done when checks, review and documents are complete |
| [TKT-7](tkt-7.md) | Each agent has a fixed model and effort, chosen for cost and quality |
| [TKT-8](tkt-8.md) | Agents never invent facts; assumptions are recorded and reviewed |
| [TKT-9](tkt-9.md) | The person gets a progress update every 2 minutes while a ticket workflow runs |
| [TKT-10](tkt-10.md) | `PROGRESS.md` records the elapsed time of every step and of the whole ticket, and the tokens consumed |
| [TKT-11](tkt-11.md) | Running a ticket again continues where it stopped |
| [TKT-12](tkt-12.md) | The review converges: only blocking findings are fixed, later rounds only confirm the fixes |
| [TKT-13](tkt-13.md) | Hooks format the edited files and check the touched layer before a task is handed back |
| [TKT-14](tkt-14.md) | `EXPLAIN.md` explains how the work works, file by file and line by line; `IMPLEMENTATION.md` justifies each choice against its alternatives |
| [TKT-15](tkt-15.md) | GitFlow on GitHub: the tickets' branch `feature/tickets`, a pull request merged once CI passes, hooks that refuse the rest |
| [TKT-16](tkt-16.md) | Several tickets run at once in the main checkout, on one shared branch, under a start rule and area locks |
| [TKT-17](tkt-17.md) | The GitHub board mirrors the roadmap and every ticket's state, in Claude Code and VS Code too |
| [TKT-18](tkt-18.md) | The person reviews the code before anything is committed or pushed |
| [TKT-19](tkt-19.md) | A worker blocked by another task's file reports it, and that task's owner fixes it before the retry |
| [TKT-20](tkt-20.md) | A GitHub issue with its child issues, or a group of issues, is planned at once, approved once and run as fast as the start rule allows |
| [TKT-21](tkt-21.md) | A ticket that changes a front end lists the screens it builds and plans a Playwright test for them |
| [TKT-22](tkt-22.md) | Every rule names what enforces it, and more than a reading alone; every gap met is a lesson of `docs/tickets/LESSONS.md` |
| [TKT-23](tkt-23.md) | "Done" has one definition, and every harness command can run again safely |
| [TKT-24](tkt-24.md) | Harness scripts run anywhere: a shallow CI checkout, no local develop, no GitHub |
| [TKT-25](tkt-25.md) | A branch lives as long as its work: only a live branch is rebased, by itself after each merge, the rest is deleted after a backup, and `master` is never rewritten |
| [TKT-26](tkt-26.md) | A release reaches `master` by itself, with its changelog, its release notes and its test reports |
| [TKT-27](tkt-27.md) | The harness cleans up after itself: every temporary file, folder, worktree and process goes when its run ends, even a killed one |
| [TKT-28](tkt-28.md) | Every branch of the person's work is pushed with its pull request labelled `automerge`, without asking first |
| [TKT-29](tkt-29.md) | Every folder's README is as professional as the root one, with a Mermaid diagram and the prose of how it works; its graphify graph is drawn only when each milestone ends, never by a ticket |
| [TKT-30](tkt-30.md) | When a phase is done, the harness-efficiency analysis writes `docs/tickets/HARNESS-EFFICIENCY-P<n>.md`, with its ranked levers, before the next phase starts |
| [TKT-31](tkt-31.md) | In the CI, each agent acts as its role, with that role's tools only, and no role merges, deploys, sets Ready or removes the approval label |
| [TKT-32](tkt-32.md) | The agent team's workers each commit on their own local `team/<ID>/<role>` branch, and a handoff is integrated only once it is checked and Accepted |
| [TKT-33](tkt-33.md) | The harness's Python follows every rule of `AGENT.md`: classes in `bootstrap_harness` and `<project>_ci`, thin command files, and a backlog that only shrinks |
| [TKT-34](tkt-34.md) | Every harness command the person runs is a skill called from the chat, listed in `.claude/rules/command-skills.json`, and the person is never told to type the command |
| [TKT-35](tkt-35.md) | Every agent of every session goes through one API throttle: a cap on agents running and started per minute, and a hold after a rate-limit answer, shared through lock files |
| [TKT-36](tkt-36.md) | A ticket is planned or run only once its starter has claimed it, from their verified account, and confirmed it |
