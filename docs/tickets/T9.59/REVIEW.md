# 🎫 T9.59: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T9.59`

## 🆕 What changed

- When a done check runs again, it reuses the last passing verdict if three things are unchanged: the fingerprint of the code files (the ticket's own files outside its folder), the list of those files, and the commit the clean tree starts at. Only the documents (`REVIEW.md`, `EXPLAIN.md`, `IMPLEMENTATION.md`) are checked again, by the new link check.
- `VerdictRecord` now holds `code`, `files` and `base-commit`. `VerdictFile.read` reports a passed verdict as not passed once one byte of the code it judged changes.
- A confirm review now reads only the diff since the Git tree the previous review saw. The tree is taken with a temporary index, so the real index, HEAD and refs are never touched, and it is kept in `ReviewRecord.tree` so a re-run after a stop confirms from there.
- After an approved review, `TicketRun` has the explainer, which has read-only tools, write `EXPLAIN.md` and `IMPLEMENTATION.md`, with up to two attempts until every link resolves. It then runs the done check again and writes the push line only if that check passes (otherwise it raises `SETicketRunDoneFailed`).
- The parity rows TKT-6, TKT-12, TKT-14, `checks.py` and `verification.py` now read `carried`, and their tests no longer carry `xfail`.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Unchanged code: the verdict is reused and only the documents are checked | `TestDoneCheckReuse.test_a_reused_verdict_runs_no_check_and_keeps_each_evidence_file`, `test_a_broken_link_in_a_document_fails_the_reused_report`, `TestDoneParity.test_a_passed_verdict_is_reused_while_the_code_is_unchanged`; tests-evidences/pytest.txt | ✅ Pass |
| 2. One changed byte voids the verdict and every check runs | `TestDoneCheckReuse.test_one_changed_byte_of_an_own_file_runs_every_check_again`, `test_a_development_branch_that_moved_the_start_commit_runs_every_check_again`, `tests/module/ticket/verdict/verdict/void/test_void.py`, `TestDoneParity.test_a_passed_verdict_is_void_once_the_code_it_judged_changes` | ✅ Pass |
| 3. One blocking and one follow-up: one fix round, confirmed on the fix diff only, follow-up listed | `TestReviewScope.test_the_confirm_review_after_a_fix_round_reads_only_the_fix`, `TestReviewParity.test_a_confirm_review_reads_only_what_the_fixes_changed` | ✅ Pass |
| 4. Re-run after a stop: confirm-only from the last tree | `TestReviewScope.test_a_re_run_after_a_stop_reads_only_what_changed_since_the_saved_tree`, `test_a_saved_record_with_no_tree_gives_the_whole_diff` | ✅ Pass |
| 5. Approved review: three documents, links resolve, done check again, awaiting code review | `TestRunExplanation.test_a_complete_run_writes_the_three_documents_and_every_link_in_them_resolves`, `test_the_done_check_runs_again_after_the_documents`, `test_the_push_line_awaits_the_code_review_and_nothing_is_committed`, `test_a_done_check_that_fails_after_the_documents_stops_the_run_with_no_push_line` | ✅ Pass |
| 6. Parity rows pass without `xfail` and read `carried` | `tests/e2e/parity/review/test_done.py`, `test_review.py`, `docs/technical/parity.md`; tests-evidences/pytest.txt (Linux; the CI matrix covers Windows and macOS) | ✅ Pass |

## 🔦 Look at first

- The reuse key and the record rewritten on reuse, which is how a stale verdict could slip through: `src/hscaffold/module/ticket/done/check/check.py` (`_reusable`, `_rewritten`, `code_files`, `check`), `src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py`, `src/hscaffold/module/ticket/verdict/verdict.py` (`changed`, `read`).
- The temporary-index snapshot, which must never touch the real index, HEAD or refs: `src/hscaffold/module/ticket/review/diff/diff.py` (`snapshot`, `since`), and how `src/hscaffold/module/ticket/review/review.py` passes the tree from one review to the next.
- The order of the run and the push gate: `src/hscaffold/module/ticket/run/run.py` (review, explanation, done check, then the push line). The explainer goes through `TicketAgent.ask`, which forces read-only tools (NFR-SEC-06).
- The link check stays inside the project root and fetches nothing: `src/hscaffold/module/ticket/done/check/link/link.py` (`_resolves`).
- No company data is involved. No secret or document text is logged (prompt, answer and file contents are never logged).

## 🧐 Assumptions accepted

- K21 wording of `SETicketRunDoneFailed`: accepted, it follows the messages rule.
- K21 test edits (harness.yaml with no language in run tests, only one test of test_rule.py changed, explainer left out of the task-agent lists): accepted. The real DoneCheck still runs, and only the sample project's toolchain is avoided.
- K22 row cells: accepted, same form as the other carried rows.
- K23 README corrections (the verdict file sits in the common Git directory, the placeholder table, the status lines): accepted, checked against the code.
- TICKET.md: the rows read `carried` while the unrelated `xfail` tests in test_done.py keep their marks. Accepted as recorded; the person decides.

## 🔜 Follow-ups

- A run killed during `ReviewDiff.snapshot` can leave a `.review-index.*` file behind; have the next run clear it (NFR-REL-08).
- A reused verdict trusts `verdict.json`, and its key does not cover the pack commands or the engine version. Consider binding the record to the steps that ran.
- A re-run after an approved review whose explanation or done check failed reviews in full again. Consider skipping the review when the tree is unchanged.
- The docstring of `ReviewRecord.tree` still says 'fingerprint of the diff'; it now holds the Git tree ID.
- Model README: the numbered list repeats 12, and two sentences are misleading (the reuse sentence, and 'the review can write both documents', which should name the explanation).
- conf README: a comma is missing between the links in the 'Found by' cell of the `templates/ticket/` row.
- `_stageable` runs one `git ls-files` per own path; batch them into one call.