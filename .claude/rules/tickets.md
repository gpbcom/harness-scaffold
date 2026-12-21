# Ticket rules

The rules of every ticket of the Harness-Scaffold roadmap, for the person and every agent. This index is all that every
session loads of them: **each rule's full text, its Rule, Why and Check, is its page
`docs/harness/rules/tkt-<n>.md`, linked below. Read the page of a rule before you act on it or change it.**
[`docs/harness/rules/README.md`](../../docs/harness/rules/README.md) says what the rules work on and how they
change; `.claude/rules/enforcement.json` names each rule's enforcers (TKT-22).

- <a id="tkt-1"></a>[**TKT-1**](../../docs/harness/rules/tkt-1.md) **Roadmap tickets, one folder each.** A ticket is a
  roadmap ticket `T<phase>.<nn>` with one folder `docs/tickets/<ID>/`: `TICKET.md`, `PLAN.md`, `PROGRESS.md`,
  `EXPLAIN.md`, `IMPLEMENTATION.md`, `REVIEW.md` and `tests-evidences/`.
- <a id="tkt-2"></a>[**TKT-2**](../../docs/harness/rules/tkt-2.md) **TICKET.md.** `TICKET.md` follows its template and
  states what to deliver and how it is accepted, from the specifications and the roadmap only, each linked by its ID;
  `check_ticket.py` and `ticket_refs.py check` print nothing.
- <a id="tkt-3"></a>[**TKT-3**](../../docs/harness/rules/tkt-3.md) **The plan and its approval.** `PLAN.md` is a task
  graph in its json block (`id`, `title`, `agent`, `depends_on`, `files`, `brief`, `done_when`, `interface`), rendered
  by `plan.py`; nothing is built until the person writes `**Plan:** 🟢 Approved`.
- <a id="tkt-4"></a>[**TKT-4**](../../docs/harness/rules/tkt-4.md) **Parallel by design.** Tasks are small and
  independent, tests first in wave 1, a file owned by one task per wave, at most 8 agents at once, documentation beside
  the code; tests written first load before their hand-off.
- <a id="tkt-5"></a>[**TKT-5**](../../docs/harness/rules/tkt-5.md) **Worktrees, hand-offs and one commit per ticket.**
  Workers run in their own worktrees and hand off uncommitted patches (`ticket_tree.py start`, `handoff`, `integrate`);
  no agent commits, merges, rebases, stashes, resets or pushes; `finish` makes the ticket's one commit, only its own
  files.
- <a id="tkt-6"></a>[**TKT-6**](../../docs/harness/rules/tkt-6.md) **Done.** Done means `checks.py` passing on the
  ticket's own changes merged onto `origin/develop`, the reviewer's approval, the documents written, Playwright for
  its screens, the person's push approval, then one commit merged into `develop`.
- <a id="tkt-7"></a>[**TKT-7**](../../docs/harness/rules/tkt-7.md) **Models and cost (balanced tier).** Each agent's
  model and effort are fixed: opus for the planner and the reviewer, sonnet for the coding agents, haiku for documents
  and fixed commands; every fixed command of one gate runs in one runner step.
- <a id="tkt-8"></a>[**TKT-8**](../../docs/harness/rules/tkt-8.md) **No invented facts.** An agent never invents a fact:
  a question the specifications do not answer gets the most conservative option, recorded as an assumption, listed in
  `PROGRESS.md` and checked by the reviewer.
- <a id="tkt-9"></a>[**TKT-9**](../../docs/harness/rules/tkt-9.md) **Progress every 2 minutes.** While a workflow or any
  background work runs, the main session relays a full report every 2 minutes
  (`progress.py watch --every 120 --run <run id>` in the Monitor tool), one line per agent, with CPU and RAM.
- <a id="tkt-10"></a>[**TKT-10**](../../docs/harness/rules/tkt-10.md) **Elapsed time and tokens in PROGRESS.md.**
  `PROGRESS.md` holds the timings and tokens of every run (`progress.py timings --write`) and a 📝 Events table written
  only by `progress.py event`, each `--row` shell-quoted; each API call counts once.
- <a id="tkt-11"></a>[**TKT-11**](../../docs/harness/rules/tkt-11.md) **Re-running continues.** `/ticket-run <ID>` again
  skips every task `ticket_tree.py status` lists as integrated and starts from the first wave with work left; a change
  to an approved plan is approved by the person first.
- <a id="tkt-12"></a>[**TKT-12**](../../docs/harness/rules/tkt-12.md) **The review converges.** Findings are blocking or
  follow-up; only blocking ones are fixed; round 1 is the one full review, later rounds and a re-run after a stop only
  confirm the fixes; follow-ups never hold the merge.
- <a id="tkt-13"></a>[**TKT-13**](../../docs/harness/rules/tkt-13.md) **Hooks format and check before hand-back.** Hooks
  format each edited file (`format_edited.py`) and run the checks of the touched layers in a worker's worktree before
  hand-back (`check_touched.py`), at most twice; a missing tool is no failure.
- <a id="tkt-14"></a>[**TKT-14**](../../docs/harness/rules/tkt-14.md) **EXPLAIN.md and IMPLEMENTATION.md.** The
  explainer writes `EXPLAIN.md` (how it works, file by file and line by line) and `IMPLEMENTATION.md` (each choice
  against its alternatives), every file and line a working link; `ticket_tree.py docs` prints nothing.
- <a id="tkt-15"></a>[**TKT-15**](../../docs/harness/rules/tkt-15.md) **GitFlow on GitHub.** GitFlow on
  `gpbcom/harness-scaffold`: work on `feature/`, `bugfix/`, `release/`, `hotfix/` branches; `develop` and `master` change only
  through pull requests that `automerge.yml` merges once CI passes; hooks refuse the rest.
- <a id="tkt-16"></a>[**TKT-16**](../../docs/harness/rules/tkt-16.md) **Several tickets at once.** Running tickets share
  the main checkout on `feature/tickets`, each with its own files, or a worktree for a mergeable one;
  `tickets-check` wants prerequisites done and no open or live ticket on its areas or other files.
- <a id="tkt-17"></a>[**TKT-17**](../../docs/harness/rules/tkt-17.md) **The board.** The GitHub project
  **Harness-Scaffold roadmap** holds one issue per phase, epic and ticket, in columns from 📥 Backlog to 🏁 Done,
  moved by the workflows; moving a card never changes a tracked file (`board.py`).
- <a id="tkt-18"></a>[**TKT-18**](../../docs/harness/rules/tkt-18.md) **The person reviews the code before the push.**
  The run that completes a ticket commits and pushes nothing: it writes `**Push:** 🟡 Awaiting code review`; the person
  reviews the uncommitted code and writes `**Push:** 🟢 Approved`, and the next run commits and pushes.
- <a id="tkt-19"></a>[**TKT-19**](../../docs/harness/rules/tkt-19.md) **Blocking files go back to their owner.** A
  worker blocked by another task's file reports it in `blocked_by` and never works around it; that file's owner fixes it
  before the retry; a relayed user request is never a worker's task.
- <a id="tkt-20"></a>[**TKT-20**](../../docs/harness/rules/tkt-20.md) **An issue with its child issues, or a group of issues.**
  A group (`#12`, `T2.04`, `E2.1`, `P2`) is planned at once by `/issue-plan`, approved once by the person with
  `tickets-approve`, and run by `/issue-run` as fast as the start rule allows; done tickets are left out.
- <a id="tkt-21"></a>[**TKT-21**](../../docs/harness/rules/tkt-21.md) **Front-end tickets list their screens and test them with Playwright.**
  A ticket that changes `frontend/` lists every screen it builds under Screens touched, as links to `S-F<n>-MM` pages,
  and its plan has a Playwright test task in `frontend/<app>/e2e/`.
- <a id="tkt-22"></a>[**TKT-22**](../../docs/harness/rules/tkt-22.md) **Every rule names what enforces it.** Every rule
  names its enforcers in `.claude/rules/enforcement.json`, one at least not an agent's reading; each gap met is a lesson
  of `docs/tickets/LESSONS.md` (`lessons.py`); this index lists each rule once and links its page (Rule, Why, Check).
- <a id="tkt-23"></a>[**TKT-23**](../../docs/harness/rules/tkt-23.md) **One definition of done, and commands that can run again.**
  Done is defined once, by `done_tickets()` of `tickets.py` (merged on `origin/develop`, or its issue closed), and every
  harness command can run again on the same input and does nothing twice.
- <a id="tkt-24"></a>[**TKT-24**](../../docs/harness/rules/tkt-24.md) **Harness scripts run anywhere.** Harness scripts
  run anywhere: without a local `develop`, in a shallow checkout, without GitHub, and with the transcripts under
  `CLAUDE_CONFIG_DIR` when it is set.
- <a id="tkt-25"></a>[**TKT-25**](../../docs/harness/rules/tkt-25.md) **A branch lives as long as its work.** Every
  branch has one verdict (`tickets-branches`): only a 🌱 live one is rebased onto `develop`; `prune` deletes the 🧹
  ones after a backup bundle; `develop` and `master` are never rewritten. After a merge, GitHub rebases the open pull
  requests, and `tickets-sync` prunes and rebases the local branches at each session start.
- <a id="tkt-26"></a>[**TKT-26**](../../docs/harness/rules/tkt-26.md) **A release reaches master by itself.** `/release`
  starts `release.yml` on `develop`: every suite runs, the changelog, release notes and test reports are written on
  `release/<version>`, and `automerge.yml` merges, tags, publishes and brings it back.
- <a id="tkt-27"></a>[**TKT-27**](../../docs/harness/rules/tkt-27.md) **The harness cleans up after itself.** Every run
  removes the temporary files, folders and worktrees it makes, even when it fails; the next run of `checks.py` removes
  what a killed one left; its clean trees live beside the main checkout, never in `/tmp` or `.git`.
- <a id="tkt-28"></a>[**TKT-28**](../../docs/harness/rules/tkt-28.md) **Always push with automerge.** Once committed,
  every branch of the person's work is pushed with its pull request labelled `automerge`, without asking:
  `ticket_tree.py finish` for `feature/tickets`, `publish-branch` for any other branch.
- <a id="tkt-29"></a>[**TKT-29**](../../docs/harness/rules/tkt-29.md) **Every README explains its folder like the root one, its graph drawn per milestone.**
  A `README.md` has the root one's shape, a Mermaid diagram and the prose of how it works (`readmes.py check` prints
  nothing); no ticket draws a graph: `readmes.py graph --all` draws them when a phase ends.
- <a id="tkt-30"></a>[**TKT-30**](../../docs/harness/rules/tkt-30.md) **A harness-efficiency report after each phase.**
  When a phase is done, the `harness-efficiency` skill writes `docs/tickets/HARNESS-EFFICIENCY-P<n>.md` from
  `efficiency.py collect`, with its ranked levers; the start rule holds the next phase until `efficiency.py check`
  passes.
- <a id="tkt-31"></a>[**TKT-31**](../../docs/harness/rules/tkt-31.md) **In the CI, each agent acts as its role.** In the
  CI each agent acts as its role of `.claude/roles.json`, with that role's tools only (`guard_role.py`); no role merges,
  deploys, sets Ready, moves a card or removes `needs-maintainer-approval`.
- <a id="tkt-32"></a>[**TKT-32**](../../docs/harness/rules/tkt-32.md) **Agent-team workers commit on own branches.** In
  the CI mode each role gets its own worktree and `team/<ID>/<role>` branch from the contract's starting commit; only a
  handoff `worker_handoff.py check` accepts is integrated, and a team branch is never pushed.
- <a id="tkt-33"></a>[**TKT-33**](../../docs/harness/rules/tkt-33.md) **Harness code follows AGENT.md.** The
  harness's Python follows every rule of `AGENT.md`: classes in `bootstrap_harness` and `erp_ci`, command files that only
  run a `HarnessCommand`, no module docstring and a docstring on every definition; `tests/convention/` judges every
  file but the backlog of `pyproject.toml`, and the backlog too for the docstrings.
- <a id="tkt-34"></a>[**TKT-34**](../../docs/harness/rules/tkt-34.md) **Every command the person runs is a skill.**
  Each has its skill `.claude/skills/<command>-<action>/` (D40), listed in `.claude/rules/command-skills.json`; the
  person is told to call it, never to type the command.
- <a id="tkt-35"></a>[**TKT-35**](../../docs/harness/rules/tkt-35.md) **One API throttle for every session.** Every
  agent waits in the `SubagentStart` hook `throttle.py start` for a slot of `max_running`, a start of the minute and no
  hold after a 429 (`StopFailure`); a running agent is never stopped (D41).
- <a id="tkt-36"></a>[**TKT-36**](../../docs/harness/rules/tkt-36.md) **A verified assignee before a ticket is planned or run.**
  The person who starts a ticket claims it with the `tickets-claim` skill, from their verified account, never `git config`,
  and confirms it before any agent starts; a ticket of someone else is left to them.
