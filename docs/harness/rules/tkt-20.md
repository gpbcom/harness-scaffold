# <a id="tkt-20"></a>TKT-20: An issue with its child issues, or a group of issues

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-20).

**Rule:**

- A group of tickets is named by **references**: an issue number (`#12`: a ticket issue, or an epic or a phase issue
  with every ticket under it, through the sub-issues recorded in `.claude/github.json`), a ticket ID (`T0.10`), an epic
  ID (`E0.4`) or a phase ID (`P1`), several separated by spaces. `python3 .claude/scripts/tickets/tickets.py resolve <refs>`
  lists the tickets, every prerequisite before the tickets that need it, each with its state. **Done sub-issues are
  left out**: merged on `develop` (their `EXPLAIN.md` is there) or closed on GitHub. Running `/issue-plan` or
  `/issue-run` again on the same references never plans or starts them twice; `tickets.py next` never returns a
  ticket that is running, in review or done.
- **`/issue-plan <refs>`** plans every ticket of the group that has no `PLAN.md` yet, all at once (one `ticket-plan`
  workflow each), then stops. While the plans are written, `tickets.py watch <refs>` shows each ticket whose
  `ticket-plan` workflow still runs as 🛠️ plan being written, read from the workflows' journals under
  `CLAUDE_CONFIG_DIR` (TKT-24), and keeps reporting every 2 minutes (TKT-9) until no plan is being written; a run
  whose agents have all returned, or whose files have not changed for 20 minutes, no longer counts.
- **One approval for the group:** the person reads the plans, then calls the `tickets-approve <refs>` skill (TKT-34),
  which runs `python3 .claude/scripts/tickets/tickets.py approve <refs>`, which approves every plan of the group that
  awaits approval and passes `check_plan.py`, records it in each `PROGRESS.md` and moves the cards. It prints one line
  per ticket of the group (`🟢` approved, `✅` already approved, `❌` a missing, failing or being-written plan, or a live
  run), and exits 1 when a line starts with `❌`, naming the plan at fault. A stopped ticket's changed plan is approved
  with `resumed`, so that its next run resumes with it; a subagent cannot run it. The PreToolUse hook asks the person,
  in the chat, before Claude runs it: the approval stays theirs (TKT-3).
- **A new phase is rehearsed with its pilots first** (LV-P0-10: the harness changed twelve times while P0 ran, most
  of them for the first ticket of a kind, and #878 held T0.03 and T0.05). `python3
  .claude/scripts/reports/roadmap_gantt.py pilots --phase P<n>` lists, from the ticket graph, one pilot per kind of
  new area of the phase (an area no earlier phase names: a new service image, a front end, Compose, Helm, Terraform,
  the harness...): the ticket of that kind with the fewest prerequisites of the phase before it. `/issue-run` starts
  only those pilots, fixes each harness gap they meet the harness way (TKT-22), and starts the rest of the phase once
  `pilots` prints `no pilot left` (each kind has a merged ticket); the person may skip it.
- **`/issue-run <refs>`** starts, at once, the approved tickets of the group that `tickets.py next` returns: the
  largest set of them that the start rule allows together, none sharing an area or a plan file with another or with
  a running ticket (TKT-16), with no fixed number of lanes; it follows the group with `tickets.py watch <refs>` (a report
  every 2 minutes, TKT-9) and starts each ticket as soon as its `▶️ CAN START` line appears, until the group is merged.
  A ticket that stops is reported and the others go on; each still stops for the person's code review (TKT-18).

**Why:** an epic or a phase is the unit the person thinks in; planning and approving it in one go, and letting the
start rule pace the runs, keeps the agents busy while the person reviews ([⛓️ Parallel
plan](../../specs/00-vision/roadmap/phases/parallel-plan.md)).

**Check:** the tests of `tests/harness/tickets/test_groups.py` pass, among them the watch that keeps going while the
plans of the group are written, those of `tests/harness/tickets/choice/test_tickets_next_largest_set.py` (`next`
starts the largest set the start rule allows together, not the first tickets in roadmap order), and those of `tests/harness/roadmap_gantt/test_roadmap_gantt_pilots.py` (one pilot per
kind of new area, none once a ticket of that kind is merged);
`grep -n 'tkt-20' .claude/rules/tickets.md docs/harness/rules/tkt-20.md` finds the index entry and the heading.
