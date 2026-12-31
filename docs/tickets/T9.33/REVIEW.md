## Review of T9.33, round 2 (confirm fixes)

**Verdict:** Approved. Both blocking findings of round 1 are resolved, and the fix diff adds no blocking defect.

### What changed in this round
- The fix bounds of BR-F6-08 (max-files, max-lines) no longer count tests. `FixRounds._code_files` leaves out the files of the round's test-writer tasks before `FixDiffMeasure.measure`, and the tests are still pushed with the fix.
- The e2e fake build (`AgentBuild`) now writes a real 30-line test file for each test-writer task, which is past the default line bound. The e2e push therefore carries two code files and two test files and still gets through the bounds.
- The board README now states the hold rule of `BoardWatch._round`: an allowed comment judged not simple, a reported one included, holds every round of its pull request until it is edited. It also describes the plan as two tasks per comment.

### Acceptance criteria touched by the fixes
- **AC 1** (two comments on two files reach the push). `tests/e2e/board/babysit/test_push.py` and `test_safety.py` assert the pushed paths `src/app.py`, `src/util.py`, `tests/test_app.py` and `tests/test_util.py`. Passed (`tests-evidences/pytest.txt`: 58717 passed).
- **AC 6** (bounds, tests not counted). `tests/module/board/babysit/round/round/test_build.py::test_tests_past_the_line_bound_do_not_count_against_a_fix_within_it` passes. The existing `test_a_diff_past_the_bounds_is_reported_as_not_simple` still passes for code past the bound.
- The other criteria are unchanged since round 1. `tests-evidences/verdict.json` reports passed.

### What to look at first
- `src/hscaffold/module/board/babysit/round/round.py`, `_code_files` and its call in `_run`. Only the measured set changed; the pushed set (`_paths`) did not. Company data and permissions are untouched.
- `src/hscaffold/module/board/README.md`, step 7 and the plan-gate bullet, read against `watch.py` `_round` and `writer.py` `_pair`.

### Assumptions accepted
- "Tests not counted" means the files of the round's test-writer tasks, chosen by the writer's test-path rule. This follows BR-F6-08 and the round-1 finding.

### Follow-ups
- Reword the plan-gate bullet. The tasks do not carry "the files of the pull request", and the line needs wrapping.
- Share the `"test-writer"` agent name between `round.py` and `writer.py`, and read the plan once.
- Select round tasks by `f"{round_id}:"` rather than a bare prefix, which this fix did not introduce, so that `r1` cannot match `r10`.
