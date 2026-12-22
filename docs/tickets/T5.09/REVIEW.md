# 🎫 T5.09: Review note

**Verdict:** ✅ Approved (confirm fixes, round 2) · **Branch:** `feature/tickets`

## 🆕 What changed

- A confirm-only re-run now carries over the follow-ups saved in `review-findings.json`. They are merged with the new ones without duplicates and end up in the record, in `REVIEW.md` and in `PROGRESS.md`, so no follow-up from the first review is lost (UC-F5-06, TKT-12).
- A test checks this: a saved record holds one blocking and one follow-up finding, and a confirm review approves. The test asserts that the reviewer was asked only about the blocking finding and that the follow-up appears in all three places.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. One blocking and one follow-up finding: one fix round, then a confirm, and the follow-up is listed | `test_one_full_review_then_one_fix_round_then_one_confirm_review`, `test_the_follow_up_is_listed_in_the_progress_file`; tests-evidences/pytest.txt | ✅ Pass |
| 2. A complete ticket stays uncommitted and ends `**Push:** 🟡 Awaiting code review` | `test_a_complete_run_ends_awaiting_the_code_review_and_commits_nothing`, `test_nothing_is_committed` | ✅ Pass |
| 3. A re-run after a stop is confirm-only on those findings | `test_open_blocking_findings_start_a_confirm_review_on_exactly_those`, `test_the_follow_ups_of_the_saved_record_are_kept_by_the_confirm_review` | ✅ Pass |
| 4. Blocking findings left after the fix rounds stop the run, are saved, and no new full review starts | `test_blocking_findings_left_after_the_fix_rounds_stop_the_review`, `test_no_second_full_review_happens` | ✅ Pass |
| 5. An assumption that contradicts the specifications gives a blocking finding | `test_an_assumption_marked_blocking_by_the_reviewer_is_a_blocking_finding` | ✅ Pass |
| 6. When the line still says awaiting, `ticket run` commits nothing and exits non-zero, naming the line | `test_a_second_run_while_the_line_awaits_is_refused_and_runs_no_agent`, `test_a_complete_ticket_awaiting_the_review_is_refused_and_says_how_to_approve` | ✅ Pass |
| 7. An approval written by an agent is refused and logged | `test_an_approval_written_by_an_agent_is_refused_logged_and_recorded` | ✅ Pass |

The checks pass on the ticket's own files merged onto origin/develop d802e5b134a3 (tests-evidences/verdict.json): ruff, mypy, and pytest with 29730 passed.

## 🔦 Look at first

- How the saved record seeds a re-run, and how follow-ups are merged: `src/hscaffold/module/ticket/review/review.py` (`review()`, `_merged()`).
- The rule against listing a follow-up twice in PROGRESS.md: `src/hscaffold/module/ticket/progress/progress.py` (`add_follow_ups`).

## 🧐 Assumptions accepted

- No new assumption in this round.

## 🔜 Follow-ups

- None new.
