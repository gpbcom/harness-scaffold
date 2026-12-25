---
name: issue-run
description: 'Run a GitHub issue with all its child issues, or a group of issues, of the Harness-Scaffold roadmap - every approved ticket the start rule allows starts at once, each other one as soon as its prerequisites are done - with a report every 2 minutes, until the group is merged (TKT-16, TKT-20). Use when the person types /issue-run with references such as #12, T0.10, E0.4, P1, or asks to run an epic, a phase or a set of approved tickets.'
---

# Run an issue with its child issues, or a group of issues (TKT-20)

The arguments are references: `#12` (a ticket issue, or an epic or phase issue with every ticket under it), `T0.10`,
`E0.4`, `P1`, several separated by spaces. Every ticket runs in the main checkout on `feature/tickets` (TKT-16).

1. Run `python3 .claude/scripts/tickets/tickets.py resolve <refs>` and show it in full. Sub-issues already done (merged on
   `develop`, or closed on GitHub) are left out, and `next` never returns a ticket that is running, in review or done:
   nothing is started twice. When it prints "nothing to do", say so and stop. Name the tickets that are not
   approved yet (⬜ no plan, 📝 plan awaits approval): they do not run; `/issue-plan <refs>` and the
   `tickets-approve <refs>` skill (TKT-34) come first.
2. **Rehearse a new phase with its pilots first (LV-P0-10).** When the group holds tickets of a phase `P<n>` whose
   pilots are not all rehearsed, run `python3 .claude/scripts/reports/roadmap_gantt.py pilots --phase P<n>`: one line
   per kind of area that no earlier phase built (a new service image, a front end, Compose, Helm, Terraform, the
   harness...), with its pilot ticket. Start **only those pilots** (the ones `tickets.py next` allows), each alone in
   its kind, and nothing else of that phase. Each harness gap a pilot meets (a check, a CI job, an image, a README the
   harness does not handle yet) is recorded at once as a lesson (`python3 .claude/scripts/reports/lessons.py add`), then
   closed the harness way, on a `feature/harness-*` branch with its test and its rule, where
   `lessons.py update <ID> --status closed` records the proof (TKT-22), before the rest starts. Once `pilots` prints `no pilot left` (each kind has a ticket merged), go on with
   step 3 for the rest of the group. The person may skip the rehearsal by asking for it; say so in the report.
3. Run `python3 .claude/scripts/tickets/tickets.py next <refs>`: one ticket ID per line, the approved tickets that may start
   now. Call the **Workflow** tool with the saved workflow `ticket-run` and each ID as `args`, **all in the same
   message**, so that they run at once. The person asked for this command, which allows the Workflow tool. Keep the
   list of tickets already started, and never start one twice.
4. Arm the **Monitor** tool (`timeout_ms` 1800000, re-armed at each 30-minute expiry until the watch ends) with
   `python3 .claude/scripts/tickets/tickets.py watch <refs> --every 120`. Relay each report whole, as printed: the six
   sections of its one format, every line and icon, never summarised (TKT-9,
   [the progress report](../../../docs/harness/progress-report.md)).
5. On each line `▶️ CAN START <ID>` of a report, for a ticket not started yet, call the Workflow tool with
   `ticket-run` and that ID. Each run stops for the person's code review (TKT-18): its card shows 🔍; when the person
   approves the push in its `PLAN.md`, run `ticket-run` for it again.
6. A run that stops (checks, review, environment) is reported to the person with its `next` step; the others go on.
7. The watch ends when the group is merged (🏁) or waits for the person (✋): give the last report, then what is left
   to do, and once everything is merged suggest the `tickets-prune` skill. **When the group
   finishes a phase** (every ticket of a phase `P<n>` is done, so its milestone closes), run the analysis at once
   (TKT-30): `python3 .claude/scripts/reports/efficiency.py check --phase P<n>` names the missing report; give the
   `harness-efficiency` skill (`.claude/skills/harness-efficiency/SKILL.md`) to the `efficiency-analyst` agent for
   that phase, then publish `docs/tickets/HARNESS-EFFICIENCY-P<n>.md` on a `feature/harness-*` branch (TKT-28).
   The start rule holds every ticket of a later phase until the report is valid.
   **Then draw the README graphs of the phase, the only time they are drawn** (TKT-29): no ticket draws, commits
   or requires a graph, so they are stale since the phase began. In a worktree of `origin/develop` beside the main
   checkout, on a branch `feature/harness-graphs-P<n>` (never in the main checkout, which holds the running tickets'
   work), run `python3 .claude/scripts/docs/readmes.py graph --all` **in the background, with no `timeout` of your
   own**: it draws every missing or stale graph, several at once and the largest first, removes those no README
   shows, and prints a line per folder, with the most connected nodes of each graph drawn. It ends about when its
   largest graph is drawn (`src/hscaffold`, more than an hour), and stops by itself any graphify run past a time that
   grows with its graph. It exits 1 when a graph could not be drawn (no `uvx`, a graphify failure or a run past its
   time, each named), which is reported to the person. In the README of
   each folder drawn, write the 🕸️ Code graph paragraph again from its `most connected` line, and replace a
   `> No code graph: drawn when its phase ends` line with the image; `python3 .claude/scripts/docs/readmes.py check`
   prints nothing. Commit the `.graphify/` folders and those READMEs, publish them with the `publish-branch` skill
   (automerge, TKT-28, TKT-34), then remove the worktree (TKT-27). The start rule does not wait for the graphs: they
   hold no ticket of the next phase.

Never pass `--force` unless the person asks for it, ticket by ticket.
