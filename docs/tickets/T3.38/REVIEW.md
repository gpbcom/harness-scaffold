## Review of T3.38, round 2 (confirm fixes)

**Verdict:** approve. The one blocking finding is fixed, and the fix adds no new blocking defect.

### What changed since round 1
- In a terminal, `spec check` now prints the same result in the question summary and in the final result line. When a usage or duplicate question is skipped or answered freely, both read FAIL and the exit code is 1.
- `SpecClarification.settle` takes a new optional `refusals` argument, a callable. It defaults to `None`, so the other callers (`ContradictionSearch.search` and the clarification tests) behave as before.

### Acceptance criteria
I re-checked only the criterion behind the finding (UC-F4-12 step 10, S-F4-02 Done state, D58):
- Evidence: the skip and free-answer cases of `test_a_skipped_or_freely_answered_usage_question_fails` (tests/module/spec/check/refusal/test_usage.py) and of `test_a_skipped_or_free_answer_refuses` (tests/module/spec/check/refusal/test_duplicate.py), each now asserting that the summary ends with `Result FAIL. Exit code 1.`.
- Result: met.

`tests-evidences/pytest.txt` shows 35582 passed and 58 skipped. `mypy.txt` and `ruff-check.txt` are clean, and `verdict.json` passes.

The other criteria were judged in round 1 and are not re-checked in this round.

### What to look at first
- `src/hscaffold/module/spec/clarification/clarification.py:415-450`: the summary now uses `ExitCode.FAILURE` when `refusals(settled)` lists a question, and `code` otherwise. No company data, identity or permissions are involved.
- `src/hscaffold/module/spec/check/check.py:402`: the caller passes `self.refusals`, then works out the refusals again for the failure lines.

### Assumptions accepted
None new in this round.

### Follow-ups
- `SpecCheck.refusals` now runs twice on the same settled questions, so its DEBUG line appears twice. The result is correct. A later change could work out the refusals once.
