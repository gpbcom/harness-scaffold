---
name: issue-run
description: Run a GitHub issue with all its child issues, or a group of issues, of the Harness-Scaffold roadmap - every approved ticket the start rule allows starts at once, each other one as soon as its prerequisites are done - with a report every 2 minutes, until the group is merged (TKT-16, TKT-20). Use when the person types /issue-run with references such as #12, T0.10, E0.4, P1, or asks to run an epic, a phase or a set of approved tickets.
---

# Run an issue with its child issues, or a group of issues (TKT-20)

The arguments are references: `#12` (a ticket issue, or an epic or phase issue with every ticket under it), `T0.10`,
`E0.4`, `P1`, several separated by spaces. Every ticket runs in the main checkout on `feature/tickets` (TKT-16).

1. Run `python3 .claude/scripts/tickets/tickets.py resolve <refs>` and show it in full. Sub-issues already done (merged on
   `develop`, or closed on GitHub) are left out, and `next` never returns a ticket that is running, in review or done:
   nothing is started twice. When it prints "nothing to do", say so and stop. Name the tickets that are not
   approved yet (⬜ no plan, 📝 plan awaits approval): they do not run; `/issue-plan <refs>` and
   `python3 .claude/scripts/tickets/tickets.py approve <refs>` come first.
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
   to do, and once everything is merged suggest `python3 .claude/scripts/tickets/tickets.py prune`. **When the group
   finishes a phase** (every ticket of a phase `P<n>` is done, so its milestone closes), run the analysis at once
   (TKT-30): `python3 .claude/scripts/reports/efficiency.py check --phase P<n>` names the missing report; give the
   `harness-efficiency` skill (`.claude/skills/harness-efficiency/SKILL.md`) to the `efficiency-analyst` agent for
   that phase, then publish `docs/tickets/HARNESS-EFFICIENCY-P<n>.md` on a `feature/harness-*` branch (TKT-28).
   The start rule holds every ticket of a later phase until the report is valid.

Never pass `--force` unless the person asks for it, ticket by ticket.
