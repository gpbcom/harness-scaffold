# <a id="tkt-18"></a>TKT-18: The person reviews the code before the push

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-18).

**Rule:**

- The run that completes a ticket (checks passing, review approved, `EXPLAIN.md` and `IMPLEMENTATION.md` written)
  **commits nothing and pushes nothing**. It stops and writes, on its own line under the plan's status line of
  `PLAN.md`:

  ```markdown
  **Push:** 🟡 Awaiting code review
  ```

- The person reviews the code where it lies, uncommitted in the main checkout (the `ticket-tree-diff --ticket <ID>`
  skill, which runs `python3 .claude/scripts/tickets/ticket_tree.py diff --ticket <ID>`, shows only this ticket's files;
  VS Code's Source Control shows every running ticket), with `EXPLAIN.md` as the guide. They may change it.
- The person's review is timed: `python3 .claude/scripts/reports/progress.py review --ticket <ID> --start` when they
  start reading, `--end` when they are done, run by the person with the `progress-review` skill (TKT-34) or by the
  coordinator on their word (TKT-10). The harness-efficiency report reads the time it took (TKT-30).
- **The person approves by changing the line to `**Push:** 🟢 Approved`**, then runs `/ticket-run <ID>` again. That run
  skips the waves and the review already done, runs the checks again (the person may have changed the code), checks
  the documents, then commits and pushes with the pull request (TKT-5, TKT-15). **When the code is unchanged since the
  last verify that passed, the checks reuse that verdict** instead of running again (`checks.py`, TKT-6, LV-P0-13):
  only the ticket's documents are checked again; a change of one byte, even the person's, runs every check.
- An approval written before every task is integrated does not count: the run does the work and stops for review
  again. **A plan change of prose only (a title, a brief reworded around the same code) keeps it**: it leaves every
  task integrated (TKT-11, L-183), so the next run goes on to the push; only a task run again, for a material change of
  the plan, calls for a new review.

**Why:** the person answers for what reaches `develop`. Seeing the code before it leaves the machine costs one look at
a diff, and a pushed pull request is merged by GitHub as soon as CI passes (TKT-15), with no other chance to stop it.

**Check:** the workflow returns `awaitingReview` and makes no commit while `PLAN.md` does not say
`**Push:** 🟢 Approved`; the tests of `tests/harness/checks/pre_push/test_checks_reuse.py` (an unchanged tree reuses the
verdict, one byte changed runs every check) and `tests/harness/progress/records/test_progress_review.py` pass; `tests/harness/workflows/rerun/test_changed_tasks.py`
fails when a push approved with no task changed does not go to the push;
`grep -n 'tkt-18' .claude/rules/tickets.md docs/harness/rules/tkt-18.md` finds the index entry and the heading.
