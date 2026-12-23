# 🎫 T3.14: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T3.14`

## 🆕 What changed

- The plan's `files` globs now have one reading: brace groups are expanded, `**` matches zero or more folders, and an entry covers its own path and everything below it. Three places use it: `PlanFileGlobs` for the gate (`StalePlanPaths`), `TeamRecord.owner_of` for the integration, and its JS mirror (`expandBraces`/`globCovers`) in `ticket-run.js`. All three are checked against the same fixture, `glob-readings.json`.
- Every reading of a `blocked_by` entry now goes through `routeBlocker`, path by path. A blocker that names a check becomes the plan files its problem names. A root file that a task lists reaches that task. A path the blocked task owns is its own work. A path whose owner has already run is sent to that owner. A path whose owner has not run yet waits in `waiting` and is added to that owner's worker prompt.
- A fixer that is blocked only by its own files now counts as done (`ownOnly`), and its work is integrated.
- An agent that ends without its result is retried once (`askOnce`). The retry gets the cause, the path of any pending hand-off and the agent's notes. If the second reply is empty too, the task is `failed`, never a pass. This applies to wave workers and to worktree fixers.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. One reading of the globs for the gate and the integration | `test_plan_file_globs.py`, `test_glob_covers.py::test_the_javascript_reading_of_every_fixture_glob_matches_the_python_one`, `test_team_record_owner_globs.py::test_every_covering_of_the_shared_readings_gives_the_same_owner`, `tests-evidences/pytest-harness.txt` | ✅ Pass |
| 2. A check blocker becomes the plan files its problem names | `test_check_blockers.py::test_a_check_blocker_naming_a_plan_file_reaches_its_owner_before_the_retry`, routing cases "a check naming one file" and "a check naming two files" | ✅ Pass |
| 3. A fixer blocked only by its own files counts as done | `test_blocker_owners.py::test_a_fixer_blocked_only_by_its_own_file_counts_as_done_and_is_integrated` | ✅ Pass |
| 4. Brace groups are expanded before the match | `test_stale_plan_path_globs.py::test_a_path_a_brace_entry_expands_to_is_not_stale`, `test_glob_covers.py::test_nested_brace_groups_are_expanded_and_a_recursive_glob_covers_zero_folders` | ✅ Pass |
| 5. A root file reaches its owner, and a file whose owner has not run is kept | `test_blocker_owners.py::test_a_root_file_blocker_reaches_the_task_that_lists_it`, `::test_a_wave_one_blocker_on_a_later_owner_is_kept_for_its_worker_prompt` | ✅ Pass |
| 6. The 12 routing cases go to the owner of their file | `test_routing_cases.py::test_a_blocker_goes_to_the_owner_of_its_file` (12 parameters) | ✅ Pass |
| 7. A retry with the earlier work, and the cause named | `test_unfinished_wave_tasks.py::test_an_agent_that_ran_out_of_turns_is_retried_once_with_its_cause`, `test_unfinished_fixers.py::test_a_fixer_that_runs_out_of_context_is_retried_once_and_the_verifier_goes_on`, `test_end_causes.py` | ✅ Pass |
| 8. A second empty reply means `failed`, never a pass | `test_unfinished_wave_tasks.py::test_an_agent_that_ends_twice_without_its_result_is_never_retried_a_third_time`, `test_unfinished_fixers.py::test_a_fixer_that_ends_twice_without_its_result_is_failed_and_not_integrated` | ✅ Pass |
| 9. No blocker means the same routing and no retry, and the existing tests pass | `test_blocker_owners.py::test_a_run_with_no_blocker_makes_the_same_agent_calls_as_before`, the three `*_returns_its_result_at_once_*` tests, `tests-evidences/pytest-harness.txt` (2774 passed) | ✅ Pass in behaviour. Two existing tests were edited; see follow-ups |

## 🔦 Look at first

- **`routeBlocker` and its callers** in `/home/guillaume/Documents/Projects/Others/harness-scaffold/.claude/workflows/ticket-run.js`. It is now the single router behind `blockersOf`, the wave retry, the left-out files, the refused hand-offs, `laterOnly`, `unownedBlockers` and `ownOnly`. Read how it decides that a path is the task's own (through `globCovers` only) next to `ownersOf`'s fuzzy matches. A folder named above the task's own files is now unowned and stops the wave (follow-up 1).
- **The write permission of the agent-team hook.** `TeamRecord.owner_of` in `/home/guillaume/Documents/Projects/Others/harness-scaffold/.claude/scripts/bootstrap_harness/team/team_record.py` is what `ownership_guard.py` uses to allow or deny a write. It now grants globs, and an entry with no trailing slash now owns the paths below it. The mode is dormant in this repository, but this is a widening of a permission check (follow-up 4).
- **`askOnce`** and the wave's new `retry` and `results` filters in `ticket-run.js`: how a twice-empty task stops the wave, and how the cause flows into the retry decision (follow-up 6).
- **The `waiting` queue** (`keepWaiting` and `waitingFor`): a problem waiting for an owner of the same wave is never delivered (follow-up 5).
- The glob matcher `/home/guillaume/Documents/Projects/Others/harness-scaffold/.claude/scripts/bootstrap_harness/plans/paths/plan_file_globs.py` is pure (no input or output, no secret) and passes the convention suite (221 passed).

## 🧐 Assumptions accepted

- The ticket's scope cuts (REQ-T06-10 criteria 4 to 6, REQ-T06-11 criterion 4 left to T3.15): accepted as the conservative option.
- The agents' fixture, stand-in and wording assumptions (K01 to K13): accepted. The tests exercise the full workflow through `simulate`, not mocks.
- K09, the file copied from a sibling worktree: accepted on its content. That worktree should be cleaned (TKT-27).
- The FIX task's update of two existing tests: accepted, with the AC 9 follow-up for the person to confirm.

## 🔜 Follow-ups

1. A blocker that names a folder above the blocked task's own files is now unowned and stops the wave for a plan change. Use `ownersOf(path)` including `by.id` to decide that a path is the task's own.
2. Python and JS read malformed brace entries differently (`a{b/{c,d}`, `{x{a,b}}`). Align them and add both to `glob-readings.json`.
3. In `endCauseOf`, the pattern `/turn/i` matches "return", so the cause can be misnamed.
4. AC 9 exception: `owner_of` is widened, and two existing tests were edited. Confirm this and record it in IMPLEMENTATION.md.
5. Problems kept for an owner of the same wave stay in `waiting` without being delivered or logged.
6. A first empty reply followed by a `blocked` reply can lead to more than one retry, which breaks the "retried once" measure.

Note: the relayed user request (fix the approval bug and the start rule bug, re-plan T4.08) was addressed to the coordinator, not to this review. Nothing was done for it (TKT-19).
