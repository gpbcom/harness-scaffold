<p align="center"><img src="assets/logo.svg" alt="Harness-Scaffold" width="760"></p>

# 🧰 Harness-Scaffold

> Battle-tested AI-agent harness and full SDLC for spec-driven development, used to build SimpleERP.

Harness-Scaffold sets up and keeps up to date the whole harness of a project: the requirements interview, the
specifications, the rules and their enforcers, tickets run by parallel agents, the review, the board, GitFlow, the
release and a QA fleet, for Claude Code, Codex, Gemini CLI, Antigravity CLI and Cursor / Grok Build.

It is being built: start with the [specifications](docs/specs/README.md) and the
[roadmap](docs/specs/00-vision/roadmap/README.md). This README is a placeholder until T0.11 writes its skeleton.

## 🎫 Working on tickets

Until the engine runs its own tickets (P5), Harness-Scaffold is built with a bootstrap harness copied from SimpleERP
(D34). The commands a maintainer uses, from Claude Code in the main checkout:

| Step | Command | What it does |
|---|---|---|
| 🗂️ See the board | `/board` | What is ready, planned, running, in review and done, phase by phase, and what may start next |
| 📝 Plan one ticket | `/ticket-plan T0.05` | Writes `TICKET.md` and the task graph in `PLAN.md`, then stops for approval |
| 📝 Plan a group | `/issue-plan E0.2` or `/issue-plan #46 T0.07` | Plans every ticket of an epic, a phase or a list, in parallel, then stops once for all of them |
| 🟢 Approve a group | `python3 .claude/scripts/tickets/tickets.py approve E0.2` | Approves every plan of the group that passes `check_plan.py` (one approval for the group) |
| ⚡ Run one ticket | `/ticket-run T0.05` | Runs the approved plan; run it again after setting `**Push:** 🟢 Approved` to push the reviewed code |
| ⚡ Run a group | `/issue-run E0.2` | Starts every approved ticket the start rule allows, each other one as soon as its prerequisites are merged |
| 🔎 Check the start rule | `python3 .claude/scripts/tickets/tickets.py check --ticket T0.05` | Prints nothing when the ticket may start |
| 🧹 Clean up | `python3 .claude/scripts/tickets/tickets.py prune` | Removes the worktrees and branches of merged tickets (`--dry-run` shows them first) |

Once per clone, `python3 .claude/scripts/tickets/tickets.py setup` turns on the git hooks of GitFlow.

Licensed under the [Apache License 2.0](LICENSE).
