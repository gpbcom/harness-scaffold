# 🎫 T9.61: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T9.61`

## 🆕 What changed

- A new convention rule, `git-command`, fails any module of `src/` outside `core/git/` that starts `git` itself. The last three modules that did (`RepositoryInit`, `MachineCheck`, `RuleBacklogFile`) now go through `GitCommand`/`GitProcess`, so every call is untranslated, never prompts and has no stdin.
- A Git failure that shows a missing credential now gets `GitProcess.CREDENTIAL_ACTION`, which names `hscaffold credentials set`. The failure line is still never logged.
- `hscaffold board prune --rebase-live` now also fast-forwards the checked-out work branch to develop (`BranchForward`, `merge --ff-only` with autostash off). This happens only when the branch holds no commit of its own. main and develop are never moved.
- The `sync-branches` hook now runs `hscaffold board prune --rebase-live` in the background by default.
- `hscaffold board refresh` runs the same `BoardCreation`. It creates the new items and their links, and updates items whose title, parent or prerequisites changed: labels are passed as `[]` and the adapters keep the existing ones and the assignees. It never closes or deletes an item. `BoardRegister.replaced` keeps the roadmap order.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Every Git call goes through the core class, and a test fails otherwise | `tests/convention/scanner/git/call.py` with `fixtures/git-command/`, `tests-evidences/pytest.txt` | ✅ Pass |
| 2. LC_ALL=C, LANGUAGE=C, GIT_TERMINAL_PROMPT=0 win, no stdin | `TestGitCommandLocale.test_the_fixed_variables_win_over_the_process_and_the_caller`, `test_git_has_no_standard_input`, the RecordingGit tests of setup and backlog | ✅ Pass |
| 3. A translated locale gives the same error line | `TestGitCommandLocale.test_a_translated_locale_gives_the_same_cause_as_the_c_locale` | ✅ Pass |
| 4. Non-ASCII names keep their UTF-8 bytes | `test_a_non_ascii_file_name_keeps_its_utf_8_bytes`, `TestRuleBacklogGit` | ✅ Pass |
| 5. A credential prompt fails at once and names the credential | `TestGitProcessCredential` (local 401 server) | ✅ Pass |
| 6. The person's locale and prompts are untouched | `test_a_call_leaves_the_environment_of_the_caller_and_the_process_unchanged` | ✅ Pass |
| 7. A clean, behind branch with no commit of its own is fast-forwarded | `TestBranchForward`, `TestBranchPruneForward`, parity `test_the_checkout_with_no_commit_of_its_own_follows_the_development_branch` | ✅ Pass |
| 8. A branch with commits of its own is not moved, and main/develop are never rebased, reset or pushed | `test_a_branch_with_a_commit_of_its_own_keeps_its_tip`, `test_main_and_develop_never_move_locally_or_on_origin`, protected/detached cases | ✅ Pass |
| 9. The hook starts the sync in the background and returns at once | `TestSyncBranchesHook.test_by_default_the_hook_prunes_and_rebases_the_live_branches`, parity `test_a_session_start_synchronises_the_branches` | ✅ Pass |
| 10. The refresh updates changed items, creates new ones and keeps labels and assignees | `TestBoardRefresh` (changed title, new ticket, new prerequisite, labels and assignee kept) | ✅ Pass |
| 11. A second refresh does nothing twice, and `--dry-run` writes nothing | `test_a_second_refresh_creates_and_updates_nothing`, `test_a_dry_run_writes_nothing_and_says_how_many_items_would_be_updated` | ✅ Pass |
| 12. The three parity rows are `carried` with no xfail | `docs/technical/parity.md`, `tests/e2e/parity/git/`, `tests-evidences/pytest.txt` (50921 passed) | ✅ Pass |

## 🔦 Look at first

- The fast-forward's safety (it never touches uncommitted work and never moves a protected branch): `src/hscaffold/module/board/branch/forward/forward.py`, `src/hscaffold/module/board/branch/prune/prune.py`.
- The refresh's update path and how labels are kept by each adapter's `update_item`: `src/hscaffold/module/board/board/creation/creation.py` (`_changed`, `_update`).
- No secret in the logs: the credential classification logs only a boolean, and the failure line goes into the exception, as before: `src/hscaffold/core/git/process/process.py`.
- The scanner's heuristic, a `"git"` literal plus a process starter, or a list or tuple starting with `"git"`: `tests/convention/scanner/git/call.py`.

## 🧐 Assumptions accepted

- The parity rows chosen, the proposed specs taken as written, and the out-of-area files: accepted, as the criteria need them.
- A behind branch with uncommitted work is left as it is, and a removed page's item is neither closed nor deleted: accepted, conservative and tested.
- The shared work branch is the branch checked out in the prune's folder: accepted as approved in the plan. See the worktree follow-up.
- K21's help transcript and UC-F6-01 link: accepted, they match the code and the spec.

## 🔜 Follow-ups

- `MachineProbe` and its factory are dead code that can still start a process outside `GitCommand`: remove them.
- A parent change updates the body but never makes the PARENT link again.
- The `--dry-run` help of `refresh` mentions only created items.
- `BranchForward` also moves a linked worktree's branch, and takes no lock against a ticket's prepare or finish in the main checkout.
- The session-start parity test leaves a detached real prune running on tmp_path.
- The board README's status note credits T6.01 with `refresh`.
