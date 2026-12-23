# 🎫 T5.10: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T5.10`

## 🆕 What changed

- After the person approves the push, `hscaffold ticket run <ID>` now finishes the ticket. It makes one commit of only the ticket's changed files, pushes the branch through the Git host adapter, and finds or opens the pull request. It then labels it and turns automerge on as a best effort.
- The commit is built on `origin/develop` in a temporary worktree beside the checkout. List files are merged line by line, generated files are written again by their command, and any other file changed on both sides stops the finish as a conflict. The main checkout's HEAD, index and files never change, and the worktree is always removed.
- A failed push is tried once more after `git fetch --prune origin`. A failed push or pull request keeps the commit, and the next run reuses that commit instead of making a second one. A plain Git host gets the branch and a line saying no pull request was opened.
- Refusals: an awaiting `Push` line, an approval written in an agent's process, a work branch that is long-lived, a push of a long-lived branch (SEGitHostReservedError) and an agent's merge. Error messages give only the class name of the host error.
- `TicketGroupRun` finishes a run that ends with the push approved. For one ticket it lets an approved, complete, unmerged ticket through to its finish.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Sample repo and stand-in host: one commit of exactly the ticket's files, adapter called once to open the PR | `TestTicketFinishCommit.test_one_commit_holds_exactly_the_files_of_the_ticket`, `test_the_pull_request_is_opened_once_on_the_development_branch`, `TestTicketGroupRun.test_a_run_after_the_approval_makes_one_commit_and_opens_one_pull_request`, tests-evidences/pytest.txt | ✅ Pass |
| 2. A foreign file modified: not committed, and named | `TestTicketFinishCommit.test_a_file_outside_the_list_is_not_committed_and_is_reported` | ✅ Pass |
| 3. Repeated on a finished ticket: nothing changes, no second PR | `TestTicketFinishRepeat.test_a_second_run_on_a_finished_ticket_changes_nothing` | ✅ Pass |
| 4. A push that failed once: the existing commit is pushed, no second commit | `TestTicketFinishRepeat.test_a_failed_push_leaves_the_commit_and_the_next_run_pushes_that_commit` | ✅ Pass |
| 5. Plain Git: branch pushed, output says no PR was opened | `TestTicketFinishPlain.test_a_plain_git_host_gets_the_branch_and_no_pull_request` | ✅ Pass |
| 6. Any agent merging or pushing to a long-lived branch is refused | `TestTicketFinishRefusal.test_a_work_branch_that_is_the_development_branch_is_refused`, `test_the_plain_host_refuses_an_agent_to_merge_a_pull_request`, test_publish.py `test_a_push_of_the_development_branch_is_reserved_and_not_tried_again`, `test_publishing_never_merges_and_an_agent_may_not_merge` | ✅ Pass |
| 7. Develop moved: the commit sits on top, generated files regenerated, still one commit | `TestTicketFinishCommit.test_a_branch_that_moved_on_origin_is_the_parent_and_a_generated_file_is_regenerated`, test_rebuild.py `test_the_commit_sits_on_a_development_branch_that_moved` | ✅ Pass |
| 8. `Push` still awaiting: nothing committed | `TestTicketFinishRefusal.test_a_push_line_awaiting_the_review_is_refused_and_commits_nothing`, `TestTicketGroupRun.test_a_run_while_the_line_still_awaits_is_refused_and_commits_nothing` | ✅ Pass |

All checks of tests-evidences/verdict.json passed on the ticket's own changes merged onto origin/develop: ruff, mypy, pytest (31036 passed), structure, ticket refs and plan view.

## 🔦 Look at first

- **The rebuild and the branch move:** `src/hscaffold/module/ticket/finish/rebuild/rebuild.py`. Read `build`, `_place` and `existing`. `update-ref` moves `feature/<ID>` even when another checkout has it checked out (the group worktree case, see follow-ups).
- **Credentials and reserved actions:** `src/hscaffold/module/ticket/finish/publish/publish.py`. Read `push` (the one retry and the errors it wraps) and `_push_failed` (no host text is quoted). The adapter is resolved with `GitCaller.AGENT` in `finish.py` `initialize`, so merging stays reserved to a person.
- **The push gate before any commit:** `src/hscaffold/module/ticket/finish/finish.py` `initialize`, and `_close_out` and `_awaits_finish` in `src/hscaffold/module/ticket/group/run/run.py`. A run awaiting the code review is never finished.
- Data isolation between companies does not apply to this engine. No secret is in code or logs: a test puts a token in the push address and checks the error and the logs.

## 🧐 Assumptions accepted

- The adapter interface is called as it stands, no card is moved, `git.automerge-label` is the label key, and a conflict the merge rules cannot resolve stops the finish: all conservative, as the spec leaves these open.
- The one retry, the errors that are not retried, and messages that give only class names: they match "retried once after a fetch, never in a loop" and keep secrets out of messages.
- List files go through MergeableMerge, so a changed existing line is refused even when develop did not move: conservative, matches D52.
- One approved, complete, unmerged ticket runs to its finish. A group of several tickets does not yet (follow-up).
- The relayed user request also names T6.11. It was the coordinator's to act on, and nothing was done for T6.11 here, nor by this review (TKT-19).

## 🔜 Follow-ups

- `update-ref` on a branch checked out in a worktree leaves that worktree's index behind (rebuild.py, run.py).
- A stale commit is reused after a failed push when the own files changed since (rebuild.py, finish.py).
- PROGRESS.md events are written after the commit and stay uncommitted: say so in the README or decide how they reach develop.
- UC-F5-08 step 1 (run the checks again when the code changed) and error flow 3 (another running ticket's file) are not built. They are not acceptance criteria here.
- A group run of several tickets does not finish its approved members (T5.11 group resolution).
- rebuild.py is the only src file with a module docstring.
- Two log formats in publish.py lack a final full stop.
