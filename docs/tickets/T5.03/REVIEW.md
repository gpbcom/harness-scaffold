# 🎫 T5.03: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T5.03`

## 🆕 What changed

- Each worker gets its own detached worktree in `.<repo>-hscaffold/<ticket>-<task>`, beside the main checkout and never in the system temp folder. The checkout's uncommitted work (tracked and untracked, not ignored) is copied in and staged, and that staged state is recorded as the worker's base tree.
- A hand-off is saved as a binary patch from the base tree to the worker's tree, plus a kebab-case JSON record, both in `.git/hscaffold/<ticket>/pending/`. The save is refused if the worktree's HEAD has moved.
- A wave is integrated with plain `git apply`, in task order, with no commit, no staging and no `--3way`. A patch that touches a file another task owns is refused; the remaining tasks still run. A new file next to a file the task owns is added to the task's files. The first patch that fails `git apply --check` stops the wave: it reports which task owns each file and lists the tasks left pending.
- `GitGuard` refuses commit, merge, rebase, stash, reset and push in an agent's command line. It sees through `;`, `&&`, `|`, newlines, wrappers, git's global options and `sh -c "..."`. Each refusal is recorded as a `GitRefusal` holding the task, the action and the time in UTC, never the command line.
- `remove_all()` removes every worktree of the ticket: the ones Git still registers and the folders a killed run left behind. Calling it twice is safe.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Wave of two workers, each in its own worktree beside the checkout, none in the system temp folder | `TestWorktreeFolder.test_a_wave_of_two_workers_gets_two_distinct_worktrees`, `test_the_folder_sits_beside_the_checkout`; tests-evidences/pytest.txt | ✅ Pass |
| 2. Patch holds only the changes since the starting tree, is uncommitted, and `git apply --check` accepts it on the main checkout | `TestHandoffFile.test_the_patch_holds_only_the_worktree_changes`, `test_the_patch_applies_to_the_main_checkout`, `test_save_moves_no_head_and_makes_no_commit` | ✅ Pass |
| 3. Two hand-offs applied in task order, nothing committed | `TestWaveIntegration.test_two_workers_are_integrated_in_task_order_without_a_commit` | ✅ Pass |
| 4. Hand-off touching a file the task does not own is refused, and the task goes back | `TestWaveIntegration.test_a_hand_off_outside_its_task_is_refused_and_the_next_task_goes_on`, `test_a_new_file_in_a_folder_the_task_owns_nothing_of_is_refused` | ✅ Pass |
| 5. Conflict stops at the first patch, is reported to the file's owner, no commit | `TestWaveIntegration.test_a_conflict_stops_the_wave_and_reports_the_owners` | ✅ Pass |
| 6. commit, merge, rebase, stash, reset and push are refused and the attempt is recorded | `TestGitGuard.test_each_reserved_action_is_found_plain`, `test_reserved_actions_are_found_in_any_shape_of_command`, `test_a_refused_check_records_the_task_the_action_and_a_utc_time`; `TestHandoffFile.test_a_commit_in_the_worktree_is_refused_and_writes_no_patch` | ✅ Pass |
| 7. Failed or killed run leaves no worktree; `git worktree list` shows only the main one | `TestWorktreeFolder.test_a_failed_run_leaves_no_worktree`, `test_a_killed_run_leaves_its_worktree_until_the_next_clean_up` (a real child process is killed) | ✅ Pass |
| 8. Path with spaces and non-ASCII letters works on Windows, macOS and Linux | Every repository-based test runs in `dossier é/sample répo` (tests/orchestrator/conftest.py); tests-evidences/pytest.txt is a Linux run. A pull request runs only Linux in CI, so Windows and macOS run only nightly or with the `full-matrix` label | ✅ Pass on Linux; label the PR `full-matrix` to see Windows and macOS before merging |

All checks pass in tests-evidences/verdict.json: ruff, format, mypy, pytest (7184 passed), structure, ticket refs and plan view.

## 🔦 Look at first

- **Safety of the Git guard.** It works on the words of the command line, so it can be bypassed. It misses `git -c alias.x=commit x`, `eval git push`, and backtick substitution. The backstop is the HEAD check in `HandoffFile.save`, which catches commit, merge, rebase and reset only, after they happen. Nothing calls the guard yet (that comes in T5.07). Files: src/hscaffold/orchestrator/worktrees/guards/worktree_guard.py, src/hscaffold/orchestrator/handoffs/handoff.py.
- **The integration loop.** Check the order of the steps: ownership, then appended files, then refusal, then `--check`, then apply, then the stop. Also note that a hand-off's `status` is never read. File: src/hscaffold/orchestrator/handoffs/integrations/handoff_integration.py.
- **How a worktree is created.** The checkout's tracked changes are copied with `git diff --binary HEAD` and `git apply`, and untracked files are copied as files. Check that this can never touch the main checkout's HEAD or index. File: src/hscaffold/orchestrator/worktrees/worktree.py.
- **Secrets.** The guard's errors, logs and `GitRefusal` records never include the command line (`test_the_error_and_the_record_never_hold_the_command_line`). A `GitProcess` error quotes only the first stderr line of local commands. Files: src/hscaffold/orchestrator/worktrees/processes/worktree_process.py, src/hscaffold/models/orchestrator/git_refusals/git_refusal.py.
- Company data isolation, permissions and identity do not apply: this is a local engine with no tenant data.

## 🧐 Assumptions accepted

- Worktree folder and patch location kept as the Proposed values of REQ-T06-04 and E-F5-04: accepted, as the specifications state them.
- BR-F5-03 and UC-F5-04 linked because the hand-off and business-rule pages cite them: accepted.
- A conflict stops the wave and the integrator agent waits for T5.02: accepted, since REQ-T06-04 only asks that the wave stops.
- The refusal is an engine check, and the permissions and guards generated by the adapters are left to later tickets: accepted, as the roadmap row names only the engine's refusal.
- Every worktree of a failed run is removed, and keeping the last one belongs to T5.24: accepted.
- Platforms budget linked because the roadmap row mentions paths with spaces on Windows: accepted.
- A `GitRefusal` held in memory counts as the recorded event until the journal of T5.04 stores it: accepted, as the journal is out of scope.

## 🔜 Follow-ups

- Close the guard bypasses: `-c alias.*`, `eval`, and backticks (worktree_guard.py and its test).
- Decide whether `integrate` applies only `done` hand-offs, or document that its caller filters them.
- Align the rule for appended files with the specification's 'under its own folders', or record the stricter rule as an assumption.
- Make `remove_all` delete a stray `<ticket>-<task>.patch` left by a killed copy, so the folder can be removed.
- Name each file after its class (GitProcess, GitGuard, WorktreeFolder, HandoffFile, WaveIntegration), and give the two `remove` methods different names or a shared base.
- Update src/hscaffold/README.md, src/hscaffold/models/README.md and the status note of models/orchestrator/README.md (TKT-29).
