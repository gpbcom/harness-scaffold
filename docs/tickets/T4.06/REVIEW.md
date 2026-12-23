# 🎫 T4.06: Review note (round 1 continued, fixes confirmed)

**Verdict:** ✅ Approved · **Branch:** `ticket/T4.06`

The three blocking findings are fixed, and the fixes bring no new blocking defect. I read the fixes and the recorded check results, and ran no test myself. All recorded checks pass on Linux (`tests-evidences/verdict.json`). Windows and macOS have not been run.

## 🆕 What changed

- `git.host: plain` now has an adapter that pushes, lists and deletes branches with Git alone.
- Every hosting call answers "off" with its feature name, logged once per feature at `INFO`. With no remote, a push does nothing and says so.
- `base_branch` and `is_merged` answer the done check from the repository. A person gets the merge commands to type in place of a pull request.
- **Fixed since the last review:** a push or a delete accepts only a plain branch name, so `refs/heads/main` or `feature/x:develop` can no longer reach a long-lived branch.
- **Fixed since the last review:** the offline tests allow the loopback connection Python itself makes on Windows. The README's three wrong statements are corrected.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The contract suite passes on Windows, macOS and Linux, no network | `tests-evidences/pytest.txt` (Linux, 12817 passed), `TestPlainGitContract`, `TestOfflineFixture` | ✅ Pass on Linux. The known Windows blocker is fixed. Windows and macOS are still to be confirmed by the nightly run. |
| 2. A branch is pushed when a remote exists, and the message says how to merge | `test_push_branch_puts_the_branch_in_the_remote_and_returns_it`, `test_open_pull_request_answers_off_with_the_merge_instructions` | ✅ Pass |
| 3. Every hosting call is off, reported once per run | `test_every_hosting_call_answers_off_with_its_feature_in_the_reason`, `test_each_feature_is_logged_once_at_info_however_many_calls_are_made` | ✅ Pass |
| 4. No remote: nothing is pushed, and the message says so | `test_push_branch_with_no_remote_degrades_and_raises_nothing` | ✅ Pass (the exit code belongs to a later command) |
| 5. The done check works from Git alone | `TestPlainGitDone` | ✅ Pass |
| 6. No pipeline files | `test_the_pipeline_gives_no_file_because_the_feature_is_off` | ✅ Pass |
| 7. Every hosting call is off, no connection but to the remote | `TestPlainGitContract` under `offline`, `test_a_connection_to_a_non_loopback_address_is_refused` | ✅ Pass on Linux, as for criterion 1 |

## 🔦 Look at first

- **Permissions, line by line:** `_check_name`, `push` and `delete` in `src/hscaffold/adapter/git/plain/repository/repository.py`, with `check_branch` in `src/hscaffold/adapter/git/host.py`. A plain remote has no branch protection behind this guard.
- **The proof of that guard:** the two `test_another_spelling_of_a_long_lived_branch_never_changes_it_on_...` tests in `tests/adapter/git/plain/repository/test_repository.py`. They compare the bare repository's branches before and after each refused call.
- **Offline tests:** the `offline` fixture in `tests/contract/git/host/plain/conftest.py`. It watches connections opened by Python, not those of the `git` process, whose remotes are local folders here.
- **Done check:** `is_merged` in `src/hscaffold/adapter/git/plain/plain.py` uses the local development branch before the remote one, as the plan says.

## 🧐 Assumptions accepted

- The wizard test runs on a real registry with no Git host entries: this is the plan change you approved.
- "Once per run" means once per adapter instance: the report across the engine comes with later commands.
- `pipeline_files` answers "off" rather than an empty list: the T4.02 contract requires it.
- A missing remote is a degradation, not a feature turned off: it is not a hosting feature.
- `origin` is used first, else the first remote by name: the specifications name none.
- A squash merge is not detected: the answer stays on the safe side.
- The `board publish` and `doctor` outputs are left to their own tickets, as `TICKET.md` says.
- The `Degradation` value and the "off" answer follow I-T03-01, where they are still marked Proposed: you are to confirm them.

## 🔜 Follow-ups

New in this round:

- Both READMEs say the `offline` fixture refuses any socket connection, but loopback now passes. The plain README also gives 15 edges for `PlainRepository` where the graph has 16.
- Deleting a branch on an unreachable remote reports the failed operation as `list_branches`, not `delete_branch`.

Already recorded in `PROGRESS.md`:

- `is_merged` answers "not merged" when only the remote's development branch holds the merge. Changing this is your decision, since the plan pins the order.
- `test_an_agent_is_refused_the_reserved_hosting_calls` does not test what its name says.
- The push class already merged for GitHub (`src/hscaffold/adapter/git/push.py`) still has the branch-name weakness fixed here. It needs its own ticket.
- The README badges say AGPL-3.0, but the project is Apache-2.0.

Not part of this ticket:

- `src/hscaffold/model/spec/page/request.py` still has an uncommitted docstring change in the shared checkout. Check whether it is wanted.
