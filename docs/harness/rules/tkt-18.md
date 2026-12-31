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
  the documents, then commits and pushes with the pull request (TKT-5, TKT-15). **That run runs no second full suite**
  (`checks.py --push`, TKT-6): while the ticket's own files and the code of the checks are those of the last verify that
  passed, its code checks are reused even if `origin/develop` or the other open tickets moved since. It still checks
  that the ticket's change merges cleanly onto `origin/develop`, its documents and `tests/convention` on that merge
  (with nothing moved at all, only the documents). A change of one byte, even the person's, or of the checks' code runs
  every check. The verdict's `mode` and the run's log name which ran (`push`, `reused` or `full`). **CI then runs the
  whole suite on the merge before `automerge.yml` merges it** (TKT-15): that is the safety net for what `develop`
  brought since the verify.
- An approval written before every task is integrated does not count: the run does the work and stops for review
  again. **A plan change of prose only (a title, a brief reworded around the same code) keeps it**: it leaves every
  task integrated (TKT-11, L-183), so the next run goes on to the push; only a task run again, for a material change of
  the plan, calls for a new review.

**Why:** the person answers for what reaches `develop`. Seeing the code before it leaves the machine costs one look at
a diff, and a pushed pull request is merged by GitHub as soon as CI passes (TKT-15), with no other chance to stop it.
The push run ran the whole suite again, about 30 minutes, because the reuse key held the commit of `origin/develop` and
the other tickets' files, which nearly always moved since the verify: only 3 of 40 tickets reused a verdict
(`docs/tickets/HARNESS-EFFICIENCY-P3.md` to `-P9.md`).

**Check:** the workflow returns `awaitingReview` and makes no commit while `PLAN.md` does not say
`**Push:** 🟢 Approved`; the tests of `tests/harness/checks/pre_push/test_checks_reuse.py` (an unchanged tree reuses the
verdict, one byte changed runs every check), `tests/harness/checks/pre_push/test_checks_push_run.py` (a push run
whose `develop` or other tickets moved runs no suite, a changed ticket file or checks code does, a conflict or a failing
convention fails it), `tests/harness/workflows/test_run_gate_and_integration.py` (only the push run's verifier is given
`--push`) and `tests/harness/progress/records/test_progress_review.py` pass; `tests/harness/workflows/rerun/test_changed_tasks.py`
fails when a push approved with no task changed does not go to the push;
`grep -n 'tkt-18' .claude/rules/tickets.md docs/harness/rules/tkt-18.md` finds the index entry and the heading.
