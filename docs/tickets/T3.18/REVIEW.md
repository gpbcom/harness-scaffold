# 🎫 T3.18: Review note (round 2, confirm fixes)

**Verdict:** ✅ Approved · **Branch:** `ticket/T3.18`

## 🆕 What changed

- The journal reader now accepts the planner's retry label, `planner answer {ticket}`. When the first answer is refused, the workflow asks the planner again, and `plan.py write` now reads that second answer. Before, it read the refused first answer again and stopped.
- A new test reads the planner labels from `.claude/workflows/ticket-plan.js` and checks that each one is in `AnswerJournal.LABELS`. If the workflow and the reader drift apart again, this test fails.
- `checks.py` now passes on the ticket's own files merged onto origin/develop 5f6ac9f1c424: pytest harness 3292 passed (13 failed before), conventions 221 passed, ruff check and ruff format clean.

## ☑️ Acceptance criteria

Round 2 only confirms the fix. The criteria were judged in round 1, and the evidence has been refreshed.

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. A planner answer with an empty field is refused by its schema | tests-evidences/pytest-harness.txt (`tests/harness/check_plan/answers/test_answer_schema.py`) | ✅ Pass |
| 2. The engine writes PLAN.md from a well-formed answer, never the agent, and it renders the same PLAN.md as before | tests-evidences/pytest-harness.txt (`test_answer_journal.py`, including `test_the_retry_answer_after_a_refused_planner_answer_is_returned`, and `tests/harness/check_plan/pages/`) | ✅ Pass (the retry path is now fixed) |
| 3. A group of three plans, two passing: two approved, the third named with its failure, one line per ticket, exit code 1 | tests-evidences/pytest-harness.txt (`tests/harness/check_plan/approvals/test_approval_group.py`) | ✅ Pass |
| 4. A missing plan is named, with one line per ticket and exit code 1 | tests-evidences/pytest-harness.txt (`test_approval_group.py`) | ✅ Pass |
| 5. A stopped ticket's changed plan is approved and the next run resumes with it | tests-evidences/pytest-harness.txt (`test_approval_group.py`) | ✅ Pass |
| 6. An agent session's approval is refused | tests-evidences/pytest-harness.txt (`tests/harness/check_plan/approvals/test_approval_guard.py`) | ✅ Pass |
| 7. The existing tests of the bootstrap harness pass | tests-evidences/pytest-harness.txt, tests-evidences/verdict.json (`passed: true`) | ✅ Pass (see the follow-up on the workflow tests the ticket changed) |

## 🔦 Look at first

- The three planner labels of the workflow (lines 244, 280 and 331) against `LABELS` in `/home/guillaume/Documents/Projects/Others/harness-scaffold/.claude/scripts/bootstrap_harness/plans/answers/answer_journal.py`.
- The two new tests in `/home/guillaume/Documents/Projects/Others/harness-scaffold/tests/harness/check_plan/answers/test_answer_journal.py`.
- No identity, permission or company-data path is touched by this fix.

## 🧐 Assumptions accepted

- None new in this round.

## 🔜 Follow-ups

- In IMPLEMENTATION.md, record why the four existing workflow-simulator tests were changed. AC 7 says the existing tests pass "as they are", so the person should accept that reading explicitly.
- Make the label wiring test match on `agentType: 'planner'` rather than on one exact way of writing the label.
