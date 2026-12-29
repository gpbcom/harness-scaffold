# 🎫 T9.18: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets`

## 🆕 What changed

- A read-only agent call now gets a throwaway area through `ScratchChoice`:
  - in a Git checkout, a detached worktree beside the checkout, holding its uncommitted work;
  - for a kind with no tools, an empty folder;
  - outside Git, the project itself, checked by digests, with a `WARNING` that the run is not isolated.
- All three areas share `ScratchSpace` with `prepare`, `verify` and `dispose`. `verify` raises `SEAgentWriteRefused` on any change, naming the first path and the count. Nothing is ever copied back.
- The worktree check stages everything (`git add -A`), compares it with the base tree (`diff --cached`) and also lists ignored files. Added, changed, removed and ignored files are all refused.
- Each area holds an OS file lock (`flock` or `msvcrt`), taken before its folder exists. `ScratchHome.sweep()` removes every area whose lock is free (what a killed command left), then prunes Git. An area another holder keeps is never touched.
- `FolderDigest` moved, unchanged, into `engine/orchestrator/worktree/scratch/digest/`. `ConventionInference` only changes its import.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. A read-only kind in a checkout works in a worktree beside it, never in the system temporary folder, with the uncommitted work | `test_tree.py::test_prepare_makes_a_worktree_beside_the_checkout_with_the_uncommitted_work`, `test_home.py::test_the_folder_sits_beside_the_checkout_and_not_in_the_system_temporary_folder` | ✅ Pass |
| 2. A named folder of the project is the same folder in the worktree | `test_tree.py::test_the_agent_works_in_the_same_folder_of_the_worktree` (relative, absolute, project in a folder) | ✅ Pass |
| 3. A change is refused with `SEAgentWriteRefused` (first path and count), the project is unchanged | `test_tree.py::test_a_stand_in_that_writes_is_refused_and_the_project_is_unchanged`, `test_two_changes_are_named_sorted_and_counted` | ✅ Pass |
| 4. Worktrees are removed after done, failed or refused calls and after a killed command, and `git worktree list` shows none | `test_tree.py::test_dispose_removes_the_worktree_and_can_run_twice`, `test_prepare_removes_a_leftover_worktree_without_a_lock`, `test_home.py::test_sweep_removes_what_a_killed_command_left` | ✅ Pass (no test for cancellation, see follow-ups) |
| 5. A kind with no tools gets an empty folder beside the checkout, refused and removed the same way | `test_empty.py` (`test_anything_written_in_the_workdir_is_refused_and_named`, `test_dispose_removes_the_folder_and_its_lock_file`, `test_a_leftover_folder_with_no_lock_is_removed_by_the_next_prepare`) | ✅ Pass |
| 6. Outside Git, digests refuse any change and a `WARNING` says the run is not isolated | `test_unisolated.py::test_prepare_warns_that_the_run_is_not_isolated`, `test_a_file_the_agent_touched_is_refused_by_name` | ✅ Pass |
| 7. Paths with spaces and non-ASCII letters work on all three systems | `sample répo` and `my project é` checkouts in `test_tree.py`, `test_home.py` and `test_empty.py`, plus `test_digest.py::test_a_path_with_spaces_and_non_ascii_letters_is_digested_and_reported`; `tests-evidences/pytest.txt` (Linux) | ✅ Pass on Linux; Windows and macOS are left to the CI matrix |

## 🔦 Look at first

- **Lock and sweep:** an area counts as a leftover only when its lock can be taken or its lock file is missing. `hold` checks with `samestat` that the lock is still on the file at its path. Read `src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py` (`hold`, `free`, `sweep`).
- **Cleanup on every exit:** `prepare` cleans up in a `finally` (cancellation included), and `dispose` never raises but always frees the lock. Read `src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py`.
- **Folder containment:** the folder is resolved, links and `..` included, before `is_relative_to`. Read `src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py` (`_folder_part`).
- **Choosing the area:** every Git failure falls back to the in-place digest check with a `WARNING`. Read `src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py`.
- **Guard test edit:** one builder branch was added for `(paths, cause, action)`. It exempts nothing. Read `tests/core/exception/test_catalog.py:55`.

## 🧐 Assumptions accepted

- The ticket's assumptions:
  - The proposed REQ-T06-23 items are taken as written.
  - Each area is tested on its own with a stand-in agent, ahead of T9.19.
  - `FolderDigest` moved while `FileDigest` stayed where it is.
  - A leftover is recognised by its lock, which the OS drops when the holder dies.
  
  Accepted: the layer rules allow engine to model imports, and the lock follows BR-F5-04.
- The workers' assumptions (K01 to K17 and FIX) are all accepted. The notable ones:
  - Verify and dispose fail closed.
  - Ignored files count as writes.
  - Every `SEGitError` falls back to `UnisolatedFolder` with a `WARNING`.
  - A linked worktree is treated as its own root (follow-up below).
  - The guard test edit is accepted.

## 🔜 Follow-ups

- README, 'The throwaway areas': it names only ScratchChoice's warning. Add that `UnisolatedFolder.prepare()` always warns that the run is not isolated.
- Add a test for the missing-Git branch of `ScratchChoice.for_read_only`: it should return an `UnisolatedFolder` and log a `WARNING`.
- Add a test that cancels `prepare()` partway and asserts that no worktree, folder or lock is left.
- When the project is a linked worktree, the areas sit beside that worktree, not beside the main checkout. Consider `--git-common-dir`.
- `EmptyFolder.prepare`: a `SEScratchUnavailableError` from `hold` skips `dispose`, so an empty `.<name>-hscaffold` folder can stay behind. Use a `finally`, as `ThrowawayWorktree` does.
- Move `FileDigest` beside the engine's scratch models when T9.21 removes its use by adoption.
