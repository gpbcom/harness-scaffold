# <a id="tkt-11"></a>TKT-11: Re-running continues

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-11).

**Rule:** `/ticket-run <ID>` skips every task that `python3 .claude/scripts/tickets/ticket_tree.py status --ticket <ID>` lists
as integrated (the integrator records it when it applies the task's hand-off, TKT-5), and starts from the first wave
with work left. For a ticket started before TKT-5 dropped intermediate commits, a task with a commit
`<ID> <task id>:` on `ticket/<ID>` counts as integrated too. A change to an approved plan (a task's brief or check) is approved by the person
and recorded in 📝 Events before the re-run. A new path a fixer adds under its task's own folders is no such change:
`integrate` appends it to the task's files and records it in 📝 Events, and the approval stays (TKT-19). So does a
file `adopt` gives a task, as long as the plan still passes `check_plan.py`; when the adoption leaves it failing (an
interface to pin, a README to give to a doc-writer), the run stops there, before the task's retry, with the change for
the person to approve (TKT-19, L-119): no agent writes it, and the approval is never assumed.

**An integration cut off half-way loses nothing.** `ticket_tree.py integrate` records each task as integrated, with its
files and the tree, as soon as its patch is applied, before the derived files (the graphs, the importers map) are drawn
again, which takes minutes. Run again as it is, it applies no task twice and ends the work the cut left; the next wave's
integration ends it too. `--resolved` speaks of the first task given only: the tasks after it are applied as usual.

**Why:** a stop in wave 3 must not pay again for waves 1 and 2. And a stop for a plan change must be one the person
needs to judge: on 2026-12-01 T1.40 and T1.42 each stopped for a new path under a folder its task already owned. On
2026-12-15 T4.14's integration was cut off while a graph was redrawn: K08 was applied and recorded nowhere, and
integrating it again refused with "No hand-off for K08". On 2026-12-18 T3.24's adoption of two files left the plan failing
`check_plan.py`, the run went on to the person's code review, and only the push run's gate would have refused it.

**Check:** the re-run's timings show no step for the skipped tasks;
`tests/harness/ticket_tree/fixer_files/test_ticket_tree_fixer_files.py` fails when a path a fixer added under its
task's folders leaves `PLAN.md` failing `check_plan.py` or `plan.py check`, or without its approval;
`tests/harness/workflows/blockers/test_adopted_blockers.py` fails when an adoption that leaves `PLAN.md` failing
`check_plan.py` does not stop the run before the task's retry with the plan change to approve;
`tests/harness/ticket_tree/interrupted/test_ticket_tree_interrupted.py` kills an integration while its derived files are
written, and fails when the task applied is not recorded or cannot be integrated again.
