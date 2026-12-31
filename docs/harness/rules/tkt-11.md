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
the person to approve (TKT-19, L-119): no agent writes it, and the approval is never assumed. Nor is a document of
the ticket (`TICKET.md`, `PLAN.md`, `PROGRESS.md`, `REVIEW.md`, `EXPLAIN.md`, `IMPLEMENTATION.md`) ever given to a
task its plan entry does not list, nor changed by its hand-off: the run stops, naming the file and the problem the
worker reported, for the change the person approves (L-178).

**A file inside the ticket's areas is the ticket's to change** (L-213): `adopt` lists such files under `in_areas`, a
README it then leaves without an owner is given with them (to a doc-writer of the plan, or to the task), and a file
`adopt` gave a task needs no pinned interface (the task's `adopted` list). None of this stops the run or asks for an
approval; only a file outside the areas does.

**A task changed since its integration runs again.** `integrate` records what each task was asked to do: a
fingerprint of its material fields in `PLAN.md`. When the person approves a change to one of them, `status` no longer
lists the task as integrated, but under `changed`, the re-run names it and runs it again, and its integrated
dependants stay integrated. A path the harness adds to a task (TKT-19) is no such change.

- **Material** (the task's work changes): `agent`, `files` (their order and repeats aside), `interface`, `depends_on`,
  `done_when`, and the code its `brief` writes between backticks (a module, a class, a signature, a path, a command).
- **Prose** (no change of its work): the `title`, and the `brief`'s wording around that code. A wording fix of an
  approved plan runs nothing again, and so leaves a push the person approved approved (TKT-18): that approval is
  reset only when a task runs again, which a material change of the plan or new code calls for (L-183).
- **An integrated task with no recorded definition has changed** (L-182): its work answered a plan nobody recorded,
  such as the plan before a re-plan that reused its ID, so it runs again. A fix task, which no plan holds, does not.
  A definition recorded before the material fields (the whole brief) is compared as it was recorded.

This is the conservative split (TKT-8): a change that could change the code (who writes it, where, against which
interface, after what, checked how) runs the task again, and only prose the code never reads is ignored. A brief whose
rewording changes the work without touching any of those is a plan to fix with a material field, never left to wording.

**An integration cut off half-way loses nothing.** `ticket_tree.py integrate` records each task as integrated, with its
files and the tree, as soon as its patch is applied, before the derived files (the importers map) are written again,
which takes minutes. Run again as it is, it applies no task twice and ends the work the cut left; the next wave's
integration ends it too. `--resolved` speaks of the first task given only: the tasks after it are applied as usual.

**Why:** a stop in wave 3 must not pay again for waves 1 and 2. And a stop for a plan change must be one the person
needs to judge: on 2026-12-01 T1.40 and T1.42 each stopped for a new path under a folder its task already owned. On
2026-12-15 T4.14's integration was cut off while a graph was redrawn: K08 was applied and recorded nowhere, and
integrating it again refused with "No hand-off for K08". On 2026-12-18 T3.24's adoption of two files left the plan failing
`check_plan.py`, the run went on to the person's code review, and only the push run's gate would have refused it. On
2026-12-24 a wording fix of T6.13's approved plan ran four integrated tasks again, which changed no file, and the
person's push approval had to be written again; on 2026-12-25 T5.26's re-plan reused K01 to K03, integrated under the
old plan with no recorded definition, and the re-run skipped them.

**Check:** the re-run's timings show no step for the skipped tasks;
`tests/harness/ticket_tree/fixer_files/test_ticket_tree_fixer_files.py` fails when a path a fixer added under its
task's folders leaves `PLAN.md` failing `check_plan.py` or `plan.py check`, or without its approval;
`tests/harness/workflows/blockers/test_adopted_blockers.py` fails when an adoption that leaves `PLAN.md` failing
`check_plan.py` does not stop the run before the task's retry with the plan change to approve;
`tests/harness/ticket_tree/interrupted/test_ticket_tree_interrupted.py` kills an integration while its derived files are
written, and fails when the task applied is not recorded or cannot be integrated again;
`tests/harness/ticket_tree/changed_task/test_ticket_tree_changed_task.py` fails when a task whose `agent`, `files`,
`interface`, `depends_on`, `done_when` or brief's code changed since its integration, or that has no recorded definition,
is still listed as integrated, or when a title, a reworded brief or a path the harness added makes it run again;
`tests/harness/workflows/rerun/test_changed_tasks.py` fails when the run does not name and run again a task `status`
lists as changed, or when a push approved with no task changed does not go to the push.
