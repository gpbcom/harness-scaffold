# <a id="tkt-30"></a>TKT-30: A harness-efficiency report after each phase

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-30).

**Rule:**

- A **phase** is a milestone of the board (`P0: Foundations`, `P1`...; the `milestones` of `.claude/github.json`). It is
  **done** when every ticket of the ticket graph in that phase is done (`done_tickets()`, TKT-23); its milestone then
  closes.
- As soon as a phase is done, the **harness-efficiency analysis** runs and writes
  `docs/tickets/HARNESS-EFFICIENCY-P<n>.md`, one file per phase, next to the tickets' folders:
  1. `python3 .claude/scripts/reports/efficiency.py collect --phase P<n>` gathers the facts deterministically, from
     the repository only: every ticket's `PROGRESS.md` (the timings of TKT-10: overall, agent and waiting time, runs,
     tokens by model, every phase and step; the events: plans, approvals, waves, blocked files, verify rounds and
     stops, review rounds and blocking findings, the person's decisions; the follow-ups), `REVIEW.md`, `PLAN.md`,
     `tests-evidences/`, the ticket graph (dependencies, size estimates) and the first-parent history of
     `origin/develop` (the merge of each ticket, and the harness, CI and fix merges during the phase and after it:
     the harness gaps it met). With `gh` logged in, it adds each pull request's open-to-merge time and the check runs
     of the tickets' pushed commits and whether a pull request was left to a person (`needs-person`, TKT-15);
     without it, those are "not known" (TKT-24). It also reads what `progress.py` records besides the timings (TKT-10):
     the person's code review time, the context of each step's first call, and the coordinator's work of
     `docs/tickets/HARNESS-WORK-P<n>.md`, which `progress.py coordinator --phase P<n> --write` writes first, on the
     machine that holds the transcripts.
     **Its Queues section says what the tickets waited for**, from four records that are made while they run:
     the time of each check and the wait for a heavy-work slot (`started`, `ended`, `duration_s` and `slot_wait_s` of
     `verdict.json`, and every run of them in `tests-evidences/check-times.json`, since a run clears the verdict file);
     a hand-back hook that gave up on a slot (an event of its ticket, else a line of
     `<git common dir>/erp/waits/hook-slot-waits.jsonl`); each wait for the API throttle (`waits.jsonl` of its
     folder, TKT-35); and why the start rule held an approved ticket (TKT-16), with the time from the plan's approval
     to its first build run. A record the machine does not hold reads not known.
  2. The `harness-efficiency` skill (`.claude/skills/harness-efficiency/`), run by the `efficiency-analyst` agent
     (TKT-7), writes the report from its template: header and status callout, 📑 Table of contents, 📊 Phase at a
     glance, ⏱️ Where the time went, 🪙 Where the tokens went, 🔁 Rework, 🧱 Harness gaps met during the phase, 👤 The
     person's load, 🎛️ Levers to improve the harness, 📎 Data sources, in this order, exhaustive and colourised with
     icons. **Every number comes from the collector's output**; what it cannot know is written as not known (TKT-8).
  3. The **🎛️ Levers** table ranks what would make the next phase cheaper or faster: one row per lever, with its ID
     (`LV-P<n>-01`...), its evidence (numbers and files), its expected gain (time, tokens, rework), its cost, the rule
     or file to change and its priority (🔴 before the next phase, 🟡 during it, 🟢 when convenient). The person
     turns the levers into harness changes; the next report measures them.
  4. `python3 .claude/scripts/reports/efficiency.py check --phase P<n>` prints nothing: every section in order, a
     status callout, every lever with an ID of its phase and a priority, no placeholder left, and, from P10 on, the
     `### 🚦 Queues` heading under Where the time went (the earlier phases ran unmeasured).
- **The trigger:** `/issue-run` runs the analysis when the group it watches finishes a phase. **The gate:** the start
  rule (`tickets.py check`, TKT-16) refuses every ticket of a later phase while a done phase has no valid report,
  in the main checkout or committed on `origin/develop`, and names the command to run; `--force` starts it anyway, on
  the person's decision, and logs the problem. `efficiency.py check` with no phase also names the missing report of
  every done phase.
- The report is published like any harness change, on a `feature/harness-*` branch (TKT-28), with its
  `HARNESS-WORK-P<n>.md`. Once a phase is done, its measured agent time recalibrates the estimates of the next ones:
  `python3 .claude/scripts/reports/roadmap_gantt.py calibrate --from-phase P<n> --write` sets `hours.agent` of the
  ticket graph (the median of a size with at least three tickets, else its estimate times the phase's ratio of measured
  to estimated time) and records the calibration in `hours.calibration`; `roadmap_gantt.py build` then redraws the
  parallel plan (LV-P0-14).

**Why:** the person asked on 2026-11-28: "After each milestone is over create a detailed harness efficiency markdown
file, colourised, exhaustive, with icons [...] The idea is to have the list of levers to improve the harness." P0 ran
25 tickets in 115 workflow runs and 483 million tokens (754 million more for the coordinator), and the harness changed twelve times while it ran, and more
just after: without a measured account at the end of each phase, the next one repeats the same costs, and no change
to the harness can be shown to have paid off. The reports of P5 to P9 could not say where a verifier's 20 to 30 minutes
go nor what the tickets wait for, so their speed levers (LV-P5-09 of [the P5 report](../../tickets/HARNESS-EFFICIENCY-P5.md),
LV-P9-13 of [the P9 report](../../tickets/HARNESS-EFFICIENCY-P9.md)) could not be sized: measure the queues before
tuning them.

**Check:** `python3 .claude/scripts/reports/efficiency.py check` prints nothing; the tests of
`tests/harness/efficiency/` pass (the collector on fixture tickets, a report without its sections or with a placeholder
refused, a done phase without its report named, the start rule refusing a ticket of the next phase until the report is
valid in the checkout or on `develop`, `--force` passing, every report of the repository valid, and the code review
time, the first-call context, the coordinator's work and the pull requests left to a person read, and
`tests/harness/efficiency/measures/test_efficiency_queues.py`: the Queues section and its required heading),
`tests/harness/checks/verdicts/test_verdict_times.py` (each command check holds its times, every run is kept),
`tests/harness/check_touched/slot/test_slot_give_up.py` (a hook that gives up is recorded),
`tests/harness/throttle/waits/test_throttle_waits.py` (a wait is kept) and
`tests/harness/tickets/refusal/test_start_refusals.py` (a refusal is one event per reason) pass, those of
`tests/harness/progress/test_progress_coordinator.py` and `tests/harness/roadmap_gantt/test_roadmap_gantt_calibrate.py`
pass; `grep -n 'tkt-30' .claude/rules/tickets.md docs/harness/rules/tkt-30.md` finds the index entry and the heading.
