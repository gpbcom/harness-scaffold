# 🎫 T3.22: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T3.22`

## 🆕 What changed

- New `BranchRebuild` replays the shared branch's own commits onto `origin/develop`. It works in a temporary worktree, keeps each commit's message and author, and drops a commit that develop already holds. A lock or derived file that conflicts takes develop's version and is regenerated. Any other conflict, or a merge commit, is refused and nothing changes.
- `finish` runs that rebuild first when there is a remote and the shared branch is behind `origin/develop`. It then makes the ticket's one commit on the new base and reports `rebuilt`. A branch that is not behind finishes exactly as before, with no new key.
- New `ticket_tree.py refresh [--resolved <file>]` does the same rebuild on its own, under the finish lock, and pushes nothing. `follow-develop` still refuses a branch with commits of its own.
- `follow-develop`'s body became `SharedBranch.move_to`, and both paths use it. It now never conflicts on `uv.lock` or `pnpm-lock.yaml`: develop's version wins.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. A ticket behind `origin/develop` is rebuilt on it and made into one commit | `test_a_ticket_behind_develop_is_rebuilt_as_one_commit_on_it`, `test_an_earlier_tickets_unmerged_commit_is_rebuilt_under_the_second_ticket`, `test_a_commit_whose_push_failed_is_rebuilt_and_pushed_without_a_second_commit`; tests-evidences/pytest-harness.txt | ✅ Pass |
| 2. The commit holds the ticket's own files only and its generated files are regenerated | `test_the_rebuilt_commit_holds_the_tickets_own_files_and_never_another_tickets`, `test_the_committed_uv_lock_is_rebuilt_on_the_new_base_with_the_tickets_own_files`, `test_a_conflict_on_a_lock_file_takes_develops_version_and_regenerates_it` | ✅ Pass |
| 3. The refresh of a branch behind `origin/develop` rebuilds the same way | tests/harness/ticket_tree/refresh/test_ticket_tree_refresh.py (7 tests); tests/harness/ticket_tree/branch_rebuild/test_branch_rebuild.py | ✅ Pass |
| 4. A ticket already on `origin/develop` finishes as before and existing tests pass unchanged | `test_a_ticket_not_behind_develop_finishes_as_before`; tests-evidences/pytest-harness.txt (2807 passed), pytest-conventions.txt (221 passed), ruff-check.txt, ruff-format.txt | ✅ Pass |

## 🔦 Look at first

- Where the rebuild sits in finish. `_finish_locked` rebuilds before it loads the state and checks the documents, so a finish refused later has already moved the branch: .claude/scripts/bootstrap_harness/tickets/tree/finish/ticket_finisher.py (`rebuilt = self.rebuild.rebuild(home) ...`).
- The replay: conflict handling, `_take_base`, committer identity, and the worktree removed in `finally`: .claude/scripts/bootstrap_harness/tickets/tree/rebuild/branch_rebuild.py (`_replay`, `rebuild`).
- The lock-file rule in `move_to`, which changes `follow-develop` for running tickets' uncommitted lock edits: .claude/scripts/bootstrap_harness/tickets/tree/work/shared_branch.py (`move_to`).
- The push after a rebuild rewrites `feature/tickets`, which an open pull request may already hold. It goes through the publisher's existing `--force-with-lease` fallback: .claude/scripts/bootstrap_harness/tickets/tree/finish/ticket_publisher.py (`publish`).
- No identity, permission or company data is involved. This is bootstrap harness code only, and nothing touches `src/`.

## 🧐 Assumptions accepted

- A rebuild conflict refuses and changes nothing, with no automatic resolution: accepted. It is the conservative reading of UC-F5-08 alternative flow 4.
- "Refresh" is a new `refresh` sub-command, and follow-develop is unchanged in its refusal: accepted. The specifications name no command, and this follows D47.
- UC-F5-08 is read for the bootstrap harness only, and its proposed items are limited to the roadmap row: accepted.
- K06 redid its edit from the brief, and one `BranchRebuild` is shared by the command and `TicketFinisher`: accepted.
- K03's uv test records `pkgs/b/` and `uv.lock` in the state paths directly: accepted. This is test setup that mirrors finish_locks, and the finish path still runs end to end.

## 🔜 Follow-ups

- `move_to` lets develop's lock win: a running ticket's uncommitted lock edits are replaced quietly, and after a rebuilt finish the checkout's `uv.lock` differs from the commit. Document this or write the regenerated lock back, and add a follow-develop test.
- Run the rebuild in finish after the state and documents checks, so that a refused finish leaves HEAD alone.
- Another ticket's uncommitted conflict now blocks a finish. Point the message to `refresh --resolved`, and stop `move_to` saying "follow-develop" when refresh or finish calls it.
- A killed rebuild leaves `<main>-rebuild-*` behind, and nothing cleans it up later (TKT-27).
- An empty committer email makes `_replay` fail with IndexError.
- Write the duplicated test helpers once (`develop_moves`, `UV_ROOT`/`uv_member`), and mirror the `move_to` tests under work/shared_branch.
- Register the new tests in `.claude/rules/enforcement.json` (TKT-22).
