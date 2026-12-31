---
name: ticket
description: Open, plan, run or review a roadmap ticket of Harness-Scaffold (TKT rules). Use it to fill the ticket template, check a TICKET.md or a PLAN.md, split a ticket into a task graph, start the agents in their own worktrees, verify and review the work, then, once the person approves the push, commit it once and open its pull request to develop. Load it with .claude/rules/tickets.md.
---

# Roadmap tickets

A ticket is a roadmap item of `docs/specs/00-vision/roadmap/phases/`, worked by an agent graph. The rules are in
[`.claude/rules/tickets.md`](../../rules/tickets.md) (TKT rules), an index whose entries link each rule's full text,
[`docs/harness/rules/tkt-<n>.md`](../../../docs/harness/rules/README.md). This page says how to use them. It does not
copy them.

A ticket refers to the specifications of `docs/specs/` by their IDs, as the page titles write them: `UC-F6-01`,
`S-F6-01`, `BR-F6-01`, `E-F6-01`, `FL-F6-01`, `REQ-T01-01`, `D438`. Each links to its page, the ID in the link text:
`[📝 UC-F6-01: Capture and qualify a lead](../../specs/02-functional/f06-customers-and-sales/use-cases/01-lead-to-quote/uc-f06-01-capture-and-qualify-a-lead.md)`.
`scripts/spec_ids.py <ID>` prints the page of an ID. The design pages it builds on are in `docs/technical/`.

## The steps

| Step | Command | What runs | Result |
| --- | --- | --- | --- |
| 1. Plan | `/ticket-plan <ID>` | ticket-writer writes `TICKET.md`, `check_ticket.py` checks it, planner writes `PLAN.md`, scribe writes the files, `check_plan.py` checks the graph | `PLAN.md` with `**Plan:** 🟡 Awaiting approval`. The run stops there. |
| 2. Approve | Edit the status line | Nothing runs | `**Plan:** 🟢 Approved`. The person does this, and only the person. |
| 3. Run | `/ticket-run <ID>` | `check_plan.py` as a gate, then the waves in worktrees, the integrator, the verifier, the reviewer, the explainer | `EXPLAIN.md`, `IMPLEMENTATION.md` and `REVIEW.md` written, the work still uncommitted, `**Push:** 🟡 Awaiting code review` in `PLAN.md`. The run stops there. |
| 4. Code review | Edit the push line | Nothing runs | `**Push:** 🟢 Approved`, once the person has reviewed the code (TKT-18). The person does this, and only the person. |
| 5. Push | `/ticket-run <ID>` again | The checks again, then `ticket_tree.py finish` | One commit holding only this ticket's files, pushed, with the pull request to `develop` (label `automerge`); GitHub merges it once CI passes (TKT-15). |

`/ticket-run` refuses any status other than `🟢 Approved`. It skips the tasks already integrated
(`ticket_tree.py status`), so a re-run continues where it stopped (TKT-11).

### Plan

- `TICKET.md` is written by the **ticket-writer** from the specifications and the roadmap only (TKT-2). It is checked
  by `check_ticket.py`, and fixed at most twice. The plan stops when `TICKET.md` links no specification page.
- `PLAN.md` is written by the **planner** (opus). It holds a table and a ` ```json ` block of tasks (TKT-3). It is
  checked by `check_plan.py`.

### Approve

Change the status line of `PLAN.md` from `**Plan:** 🟡 Awaiting approval` to `**Plan:** 🟢 Approved`. A change to an
approved brief or check is approved again and recorded in 📝 Events before the re-run (TKT-11).

### Run

- **Gate:** `check_plan.py` runs again, then the start rule of the `tickets-check` skill (TKT-16): every prerequisite merged on
  `origin/develop`, no open ticket on the same areas, no field ticket before its campaign. `/ticket-run <ID> --force`
  starts anyway on the person's decision.
- **Stale paths (TKT-3):** at the gate, `check_plan_paths.py` reads the approved plan against the tree its merged
  prerequisites left: a path the plan reads as existing that is not there and that no task creates stops the run
  before any wave, for the person to fix and approve the plan (TKT-11).
- **One checkout for every ticket (TKT-16):** `ticket_tree.py prepare` puts the main checkout on `feature/tickets`,
  the branch every running ticket shares (from `origin/develop` when no other ticket runs), and records the ticket's
  own files, starting with `docs/tickets/<ID>/`. Several tickets run at once, each touching only its own files. The
  card moves to 🔄 Running (TKT-17).
- **No intermediate commit (TKT-5):** the ticket's work stays uncommitted in its home until the ticket is done.
- **Waves:** each task runs in its own git worktree. It starts with `ticket_tree.py start` (moves to the ticket's
  commit and copies the uncommitted work in) and ends with `ticket_tree.py handoff` (saves its own changes as a patch).
  At most 8 agents run at once per ticket (TKT-4).
- **Integrator:** after each wave, applies the wave's hand-offs to the home in task order with `ticket_tree.py
  integrate`.
- **A fix of the coordinator (TKT-5, TKT-19):** a file no task owns that the main session changes in the home to
  unblock the ticket (a backlog line in `pyproject.toml`) is tracked at once with `ticket_tree.py track --ticket <ID>
  --path <file>`, never by editing `.git/erp/<ID>/state.json`: the verifier's clean tree and the one commit then hold
  it. A file another open ticket holds is refused.
- **Verifier:** runs `checks.py` for the ticket, in its home. A failure goes back to the agent that owns the files, at
  most twice. A failure flagged `environment` goes to nobody: the run stops and the person fixes the environment
  (TKT-6).
- **Reviewer:** reviews the diff against `TICKET.md`, the specifications and the rules. Only blocking findings go back to
  the fixers (TKT-12). The note is written to `REVIEW.md`.
- **Explainer:** writes `EXPLAIN.md` (how it works, files and lines changed) and `IMPLEMENTATION.md` (each choice
  against its alternatives, with the trade-off) from the workers' decisions and the diff (TKT-14), beside the scribe.
- **Code review by the person (TKT-18):** the run stops before any commit, with `**Push:** 🟡 Awaiting code review`
  in `PLAN.md`. The person reviews the uncommitted code in the ticket's home, changes the line to
  `**Push:** 🟢 Approved` and runs `/ticket-run <ID>` again: the checks run again, then the commit and the push.
- **Commit and pull request (TKT-15):** after the person's code review (TKT-18), the integrator runs `ticket_tree.py
  finish`: one commit on `feature/tickets` holding **only this ticket's files**, pushed, with the pull request of
  `feature/tickets` to `develop` opened or updated (one `Closes #<issue>` per ticket, label `automerge`). The card moves
  to 👀 In review. `automerge.yml` merges it once CI passes, then closes its issues itself (a merge by the workflow
  closes none), every epic and phase left with nothing open and their milestones (`close_done.py`), and the card
  moves to 🏁 Done.

### Several tickets at once, and groups of issues (TKT-16, TKT-20)

| Command | Does |
| --- | --- |
| `/issue-plan <refs>` | Plans every ticket of an issue with its child issues, or of a group: `#12` (a ticket, an epic or a phase issue), `T0.10`, `E0.4`, `P1`, several at once |
| `tickets-approve <refs>` | The person's approval of every plan of the group that passes `check_plan.py` (Claude asks first) |
| `/issue-run <refs>` | Runs the approved tickets of the group, every one the start rule allows at once, the others as soon as they may |
| `python3 .claude/scripts/tickets/tickets.py resolve <refs>` | The tickets of a group, in order, with their state and what they wait for |
| `python3 .claude/scripts/tickets/tickets.py watch <refs>` | The progress report of the group every 2 minutes (TKT-9), with `▶️ CAN START <ID>` lines: relayed whole, never summarised |
| `tickets-list` | Every open ticket: the files it owns and its areas |
| `tickets-prune` | Once everything is merged, puts the main checkout back on `develop`, then deletes every merged, integrated or superseded branch and worker worktree after a backup bundle (TKT-25) |
| `tickets-branches` | Every branch with its verdict: 🔒 protected, 🔄 open, 🧹 delete, 🌱 live (the only ones to rebase) |
| `/board` | The Kanban board in the chat (TKT-17) |

Every command the person runs is a skill (TKT-34): `tickets-approve`, `tickets-list`, `tickets-check`,
`tickets-branches`, `tickets-prune`, `tickets-sync`, `tickets-setup`, `ticket-tree-diff`, `progress-review`,
`board-bootstrap`, `board-refresh` and `publish-branch`, listed with their commands in
[`.claude/rules/command-skills.json`](../../rules/command-skills.json). Tell the person to call the skill, never to
type its command; workflows, agents and hooks call the scripts.

## Templates

| Template | Used for |
| --- | --- |
| [`templates/TICKET.md`](templates/TICKET.md) | The ticket: roadmap links, what it delivers, the specifications it builds on, acceptance criteria, out of scope |
| [`templates/REVIEW.md`](templates/REVIEW.md) | The reviewer's note for the person: verdict, what changed, acceptance criteria |
| [`templates/EXPLAIN.md`](templates/EXPLAIN.md) | How the delivered work works, step by step, with the files and lines changed |
| [`templates/IMPLEMENTATION.md`](templates/IMPLEMENTATION.md) | Each implementation choice against its alternatives, with the trade-off |

## Scripts

| Script | Usage | What it checks |
| --- | --- | --- |
| `scripts/check_ticket.py` | `python3 .claude/skills/ticket/scripts/check_ticket.py <ID>` | `TICKET.md` against the template and `docs/specs/`: IDs, links, sections, screens (TKT-21) |
| `scripts/check_plan.py` | `python3 .claude/skills/ticket/scripts/check_plan.py <ID> [--min-parallel N]` | The task graph of `PLAN.md`: ids, agents, dependencies, files, waves, the Playwright task of the screens (TKT-21) |
| `scripts/check_plan_paths.py` | `python3 .claude/skills/ticket/scripts/check_plan_paths.py <ID>` | At the run gate only: every path the approved plan reads as existing is in the tree or made by one of its tasks (TKT-3) |
| `scripts/spec_ids.py` | `python3 .claude/skills/ticket/scripts/spec_ids.py <ID>...` | Prints the page of each specification ID, or `unknown` |
| `.claude/scripts/tickets/checks.py` | `python3 .claude/scripts/tickets/checks.py --ticket <ID> [--base develop] [--select]` | Every applicable check of the code and the specifications, with the verdict in JSON; `--select` runs only what the files changed since the last full run reach (TKT-6) |
| `.claude/scripts/tickets/ticket_tree.py` | `python3 .claude/scripts/tickets/ticket_tree.py <command> --ticket <ID>` | The uncommitted work: `prepare`, `status`, `start`, `handoff`, `integrate`, `track` (a coordinator's fix outside the plan), `diff`, `changes` (the files and lines table of `EXPLAIN.md`), `docs` (every file and line of `EXPLAIN.md` and `IMPLEMENTATION.md` is a working clickable link), `finish` (the single commit, refused while `docs` finds a problem) |
| `.claude/scripts/reports/progress.py` | `python3 .claude/scripts/reports/progress.py watch --every 120 --run <run id>` | The progress report of a run and its milestone, every 2 minutes, in the one format of [the progress report](../../../docs/harness/progress-report.md) (TKT-9): armed in the Monitor tool when the workflow starts, re-armed at each 30-minute expiry, relayed whole |
| `.claude/scripts/reports/progress.py` | `python3 .claude/scripts/reports/progress.py timings --ticket <ID> --write` | Elapsed time and tokens in `PROGRESS.md` (TKT-10) |
| `.claude/scripts/reports/lessons.py` | `python3 .claude/scripts/reports/lessons.py add --title <t> --seen <s> --what <w> --cause <c>` | Records a problem the harness caused or let through in `docs/tickets/LESSONS.md` the day it is met; `update <ID> --status closed --fix <f> --test <path> --rule TKT-<n>` closes it only with its proof, `list --open` shows what is left, `check` the page and every lesson the harness cites (TKT-22) |
| `.claude/scripts/team/worker_worktrees.py` | `python3 .claude/scripts/team/worker_worktrees.py start --ticket <ID> --contract <path>` | The agent team's worktrees: one worktree and one local `team/<ID>/<role>` branch per role with tasks, from the contract's starting commit (TKT-32) |
| `.claude/scripts/team/worker_checks.py` | `python3 .claude/scripts/team/worker_checks.py run --ticket <ID> --command "<string>"` | Records a team worker's check run with its command, exit code and commit (TKT-32) |
| `.claude/scripts/team/worker_handoff.py` | `python3 .claude/scripts/team/worker_handoff.py check --ticket <ID> --role <role>` | Accepts, refuses or blocks a worker's handoff against its branch, runs and ownership; `accepted` lists those to integrate (TKT-32) |

The scripts print nothing when all is well, except `checks.py`, `progress.py` and `ticket_tree.py`, which print their report.

## Hooks

Hooks are registered in [`.claude/settings.json`](../../settings.json).

| Hook | Event | What it does | Catalogue |
| --- | --- | --- | --- |
| `.claude/hooks/format_edited.py` | After each Edit, Write or MultiEdit | Formats the one file just changed | [`.claude/hooks/formatters.json`](../../hooks/formatters.json) |
| `.claude/hooks/check_touched.py` | When a worker agent stops | Runs, in the worker's worktree, the light checks of the worker's own changes (since `ticket_tree.py start`): ruff, mypy, the changed packages' own tests and `tests/convention`, never the whole `tests/`, nothing for documentation alone; under a heavy-work slot (TKT-16), and hands the task back on failure, at most twice | [`.claude/hooks/layer-checks.json`](../../hooks/layer-checks.json) |
| `.claude/hooks/session/sync_branches.py` | When a session starts | Starts the command of the `tickets-sync` skill in the background: prunes the 🧹 branches and the worktrees of finished runs after a backup, and rebases the 🌱 live branches onto `origin/develop` (TKT-25) | none |
| `.claude/hooks/guard_ownership.py` | Before each Edit, Write or MultiEdit of a team worker | Refuses a write outside the role's files and records it as a blocker (TKT-32) | The role's files in the team record |

The hooks do nothing outside a linked worktree, so the main checkout is never checked by them.

## Agents

| Kind of task | Agent |
| --- | --- |
| Python (`backend/`, `plugins/`, `sdk/`, `packs/`) | `implementer` |
| Front end (`frontend/`) | `frontend-implementer` |
| Tests, Playwright tests of the screens in `frontend/<app>/e2e/` included (TKT-21) | `test-writer` |
| Documentation (`README.md`, `docs/functional/`, `docs/technical/`) | `doc-writer` |
| Review | `reviewer` |
| `EXPLAIN.md` and `IMPLEMENTATION.md` | `explainer` |

The other agents, `planner`, `ticket-writer`, `integrator`, `scribe` and `verifier`, are in
[`.claude/agents/`](../../agents/). Their models are fixed by TKT-7.

## Rules

Read the pages of [`docs/harness/rules/`](../../../docs/harness/rules/README.md) of the rules you apply before
planning or running a ticket. Code follows the
repository's [`AGENT.md`](../../../AGENT.md) and [`.claude/rules/coding-style.md`](../../rules/coding-style.md); tests
follow [`.claude/rules/testing.md`](../../rules/testing.md). The specifications of `docs/specs/` are read-only for a
ticket.
