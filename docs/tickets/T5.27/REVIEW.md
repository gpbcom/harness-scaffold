# 🎫 T5.27: Review note

**Verdict:** ✅ Approved (confirm fixes) · **Branch:** `feature/tickets` (main checkout)

## 🆕 What changed

- New page `docs/technical/parity.md` with 88 rows (36 rules, 14 commands, 38 scripts and workflows): 39 carried, 49 failing, none dropped.
- Fix 1: the Engine feature column of a carried row now names the `src/` class its test runs, mostly in `module/`, for example BoardMove, ReleaseFlow, StartRule, DoneTickets and TicketClaim. A failing row now names the missing feature in prose, so the held line "X fails, the engine lacks <feature>" reads true.
- Fix 2: the README and the page now describe strict xfail correctly. The suite stays green while the feature is missing, and goes red with an unexpected pass once the engine does it, which forces the row to move to `carried`.
- A test-side checker in `tests/e2e/parity/` only reads. It reports missing, stale, untested, undecided and failing rows. No file of `src/` changes, so D47 holds.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. One row per rule, command and script, naming the replacing feature | `TestParityRepository.test_the_checklist_of_the_repository_has_no_finding`; I checked by hand that the 29 named classes exist and that each row's test uses its class | ✅ Pass |
| 2. Fails on an item with no row | `TestParityCheck.test_an_item_of_the_bootstrap_with_no_row_is_missing_and_named` | ✅ Pass |
| 3. A line with no test fails and names the line | `TestParityCheck.test_a_row_naming_no_test_that_exists_is_untested_and_named_by_its_line` | ✅ Pass |
| 4. Each row's test proves the feature on a sample project | area tests in `tests/e2e/parity/*/`; tests-evidences/pytest.txt | ✅ Pass |
| 5. A dropped row states why and the decision | `TestParityCheck.test_a_dropped_row_without_its_why_and_decision_is_undecided` | ✅ Pass |
| 6. A failing row holds the removal and is named | `TestParityHold`; `TestParityRepository.test_every_failing_row_names_a_test_marked_as_a_strict_expected_failure`; each row's reason is now prose | ✅ Pass |
| 7. The check changes no bootstrap file | `TestParityCheck.test_a_run_changes_no_byte_of_the_bootstrap_or_the_documentation` | ✅ Pass |
| 8. The default pack is unchanged and its tests pass | tests-evidences/pytest.txt (43654 passed, 73 xfailed); tests-evidences/verdict.json (passed: true, mypy now passes) | ✅ Pass |

## 🔦 Look at first

- The Engine feature column of `docs/technical/parity.md`: a carried row holds a class in backticks, and a failing row holds prose.
- "How the removal is held" in `docs/technical/parity.md` and "The failing rows" in `tests/e2e/README.md`: the strict xfail wording.
- The checker: `tests/e2e/parity/check/check.py` and `tests/e2e/parity/check/test_repository.py`.
- No identity, permission or company-data path is touched, and there is no secret in the code or the evidence.

## 🧐 Assumptions accepted

- All the TICKET.md assumptions: accepted.
- K16, a row is failing when any of its tests is xfail: accepted because it is the stricter choice.
- K16 taking the Engine feature only from `engine/`: rejected in round 1. The fix now names the class each row's test runs, in any layer.

## 🔜 Follow-ups

- `docs/technical/parity.md`: add one sentence on what the Engine feature column holds (a class for a carried row, prose for a failing row), and wrap line 37 at 120 characters.
- `tests/e2e/README.md`: the `check/...` links leave out `parity/`.
- `docs/technical/parity.md`: either add a check for the claim that a row is "never carried while one of its tests fails", or reword it.
- The xfail tests for the rewrite command and the lessons command only test that the command exists. Give them an assertion about what it does before their rows become carried.

The relayed user request was addressed to the coordinator. It is not this review's task, and nothing was done for it (TKT-19).
