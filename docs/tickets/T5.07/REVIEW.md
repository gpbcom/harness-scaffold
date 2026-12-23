# 🎫 T5.07: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T5.07`

Round 3, confirm fixes. The one blocking finding left is resolved, and the fix adds no blocking defect. This round read only the fixes since round 2 and the code around them. I ran no test myself: the results below come from the recorded check run, which is later than the fix (15560 passed, 21 skipped).

## 🆕 What changed

- `hscaffold ticket run <ID>` runs an approved plan wave by wave and leaves the files in the working tree, uncommitted.
- Each worker runs in its own worktree on the tier of its agent kind, and hands off a patch that the engine integrates in task order.
- A patch outside its task is refused and goes back to that task. A task that fails or is refused twice stops the run.
- When a patch conflicts, an integrator agent resolves the conflicting files and the engine applies the rest of the patch.
- **Fixed in this round:** the rest of the patch now includes files whose names hold `[`, `*`, `?` or a backslash. Before, Git skipped them without an error and the work was lost.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. A three-wave plan ends with its files uncommitted and every task integrated | `test_the_run_ends_with_success_and_every_file_of_the_plan_is_in_the_working_tree`, `test_nothing_is_staged_and_no_commit_is_made`, `test_every_task_is_integrated_in_the_journal_of_the_git_directory`, `test_a_partial_conflict_keeps_the_other_files_of_the_patch` | ✅ Pass |
| 2. Test tasks run before the code they test, and their tests load before the hand-off | `test_the_test_writer_ends_before_the_implementer_starts`, `test_tests_that_do_not_load_give_a_problem_and_leave_no_pending_hand_off` | ✅ Pass |
| 3. Two tasks owning one file never run together | `test_two_tasks_that_share_a_file_never_overlap`, `test_two_tasks_of_one_wave_owning_one_file_are_refused_and_the_adapter_ran_nothing` | ✅ Pass |
| 4. A patch outside its task is refused and goes back to its owner | `test_a_patch_outside_its_task_is_refused_and_the_next_one_goes_on`, `test_a_patch_outside_its_task_goes_back_to_its_task_with_the_files_named` | ✅ Pass |
| 5. Each agent kind runs on its tier | `test_each_request_is_on_the_tier_of_its_kind`, `test_each_agent_kind_runs_on_its_tier` | ✅ Pass |
| 6. A plan not approved exits non-zero, names the step and builds nothing | `test_a_plan_not_approved_is_refused_and_creates_nothing`, `test_a_plan_not_approved_is_refused_before_any_agent` | ✅ Pass |
| 7. No worktree or temporary file of the run is left | `test_no_worktree_and_no_patch_file_is_left`, `test_no_worktree_is_left_when_the_run_raises`, `test_a_task_that_fails_twice_stops_the_run_and_keeps_the_waves_before_it` | ✅ Pass |
| 8. A second run does nothing twice | `test_a_second_run_of_a_finished_ticket_starts_no_agent_and_changes_nothing`, `test_a_second_call_exits_zero_and_changes_no_file` | ✅ Pass |

The test results are in `tests-evidences/pytest.txt`.

## 🔦 Look at first

- **Conflict handling, where both silent losses were found:** `_escape`, `_apply_rest` and `_resolve` in `src/hscaffold/module/ticket/run/integration/integration.py`. The pending patch is deleted only after the rest of it has been applied.
- **A conflict nobody resolves keeps its pending patch on purpose,** so the work is not lost and the next run can use it. Check that you agree with this reading of criterion 7: same file.
- **The approval gate, the only permission point of the ticket:** read `src/hscaffold/module/ticket/plan/approval/gate.py` and `src/hscaffold/module/ticket/run/gate/gate.py` line by line.
- **Retries and blocked tasks:** `src/hscaffold/module/ticket/run/wave/wave.py`.

## 🧐 Assumptions accepted

- The linked business rules and entities are in scope: accepted, UC-F5-04 lists them for the run.
- UC-F5-04 and FL-F5-02 are still Proposed, so `--force` is not built: accepted, the conservative choice.
- The start rule, done check, review and assignee are not checked here: accepted, they belong to other tickets.
- The stand-in AI tool follows T5.02's contract suites: accepted, the roadmap row asks for a stand-in.
- The technical pages are linked although the row names none: accepted, they settle the layout and the parts reused.
- No screen is touched: accepted, the ticket is a terminal command.

## 🔜 Follow-ups

- Add test cases for names holding `*`, `?` and a backslash. Only `[` is covered: `tests/module/ticket/run/integration/test_integration.py`.
- No run of the new test failing before the fix is recorded. Read against the old code it would fail, but that is a reading, not a run.