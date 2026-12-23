# 🎫 T5.22: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets`

## 🆕 What changed

- A task's `covers` now holds the requirement IDs of the ticket it meets (E-F5-02). It stays optional, and `TaskGraph.uncovered()` lists the requirements no task covers without validating the graph.
- Planning shows the plan view, then raises up to three kinds of question (BR-F5-14): each uncovered `BR`/`NFR`/`REQ`/`UC` ID that `TICKET.md` cites outside "Out of scope" and "Assumptions"; a code task that changes storage while no task changes the data model page (asked only when such a page exists, per BR-F4-12); and an image or chart change without the Compose file.
- The path patterns and requirement prefixes come from a new `plan-questions` section of `app.yaml`, validated by `PlanQuestionCatalog`. No pattern is written in the code.
- Each question lists its options with the recommended one first. Without a terminal, or when the plan is already approved, each question is one warning line, and the exit code stays `SUCCESS` (D47).
- An answer is applied only after an explicit yes. It rewrites `PLAN.md`, which stays awaiting approval, and records an event in `PROGRESS.md`. A kept question is recorded with its reason and is not raised again. The planner's prompt now asks for `covers`.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Three findings give three questions, each with its options and the recommended one first | `test_detection.py::test_a_plan_missing_three_things_gives_three_questions_in_order`; full flow `test_planning.py::test_three_findings_are_three_warnings_and_the_exit_code_is_success`; `test_view.py` | ✅ Pass |
| 2. With no terminal, each question is a warning and the exit code is unchanged | `test_unattended.py::test_without_a_terminal_each_question_is_one_warning_and_nothing_changes`; `test_planning.py::test_an_uncovered_requirement_is_a_warning_after_the_plan_view_with_no_terminal` | ✅ Pass |
| 3. A plan with no `covers` stays valid | `test_coverage.py::test_with_no_covers_every_requirement_is_returned_and_the_plan_is_accepted` | ✅ Pass |
| 4. A covered plan with neither change asks nothing | `test_detection.py::test_a_covered_plan_with_neither_change_gives_no_question`; `test_planning.py::test_a_plan_that_covers_the_requirement_prints_no_question` | ✅ Pass |
| 5. An answer is applied only with approval, and the plan stays awaiting approval | `test_answer.py` (add-covers, add-task, change-file, keep, other, no/empty reply); `test_unattended.py::test_a_review_never_writes_the_approval_line`; `test_planning.py::test_answering_add_covers_a_task_and_yes_rewrites_the_plan_and_shows_it_again` | ✅ Pass |
| 6. Earlier tickets' tests pass unchanged | `tests-evidences/pytest.txt` (19246 passed, 21 skipped), `mypy.txt`, `ruff-check.txt`, `ruff-format.txt`, `verdict.json` | ✅ Pass |

## 🔦 Look at first

- How the review loop applies answers: an edit happens only after `ConfirmPrompt` returns YES (default No). A warning comes instead when input ends partway through, and the approval line is never written. See `src/hscaffold/module/ticket/plan/question/review/review.py` (`review`, `_edit`, `_keep`, `_confirmed`).
- The detection rules: only tasks whose agent has the code role count as changing storage or an image. A data model page or Compose file in any task ends the question. The storage question is skipped when `docs/` has no data model page. See `src/hscaffold/module/ticket/plan/question/detection/detection.py` (`questions`, `_changed`, `_pages`).
- Where the questions hook into planning: after the view, on both the new-plan path and the existing-plan path. A rewritten plan is shown again. See `src/hscaffold/module/ticket/plan/planning.py` (`_present`).
- Identity, permissions and company data: not touched. The code only reads and writes the ticket's own `PLAN.md` and `PROGRESS.md`, and tests check that typed text (reasons, task fields) is never logged.

## 🧐 Assumptions accepted

- Every assumption the workers reported (K01 to K21) is accepted. They follow the pinned interface, the conservative reading of BR-F5-14, BR-F4-12's exception (no data model page means no storage question) and the TKT-19 handling of the relayed request. They are listed one by one in the structured result.
- From TICKET.md: the `tickets.plan-questions` switch is Proposed and is not built, and storage, image and chart changes are judged from the files the tasks own. Both are accepted.

## 🔜 Follow-ups

- `question.py`: the validators come after the Public banner's properties. Move them above the banner, as AGENT.md orders.
- The view numbers the options, but the prompt accepts only the option values, and an empty line does not choose the recommended option. Accept numbers and make the recommended option the default, or drop the numbers.
- The `PlanTaskPrompt.draft` docstring says "acceptance criterion". It should say "requirement ID".
- `review()` runs detection again, including an rglob of `docs/`, before each question. Cache the pages for the review.
- The READMEs name new most-connected graph nodes, but the redrawn `.graphify/graph.svg` files are not among the ticket's own files. Include them at finish.
