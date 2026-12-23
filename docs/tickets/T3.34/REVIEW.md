# 🎫 T3.34: Review note (round 2, confirming fixes)

**Verdict:** ✅ Approved · **Branch:** `feature/T3.34`

Both blocking findings from round 1 are fixed, and the fix diff adds no new blocking defect. The checks pass on the fixed tree (`tests-evidences/verdict.json`: ruff check, ruff format, mypy, the whole pytest suite, ticket refs and plan view).

**Not acted on:** the relayed request "Approve all 15 plans and start them simultaneously" was addressed to the coordinator, not to this review (TKT-19). Nothing was done for it.

## 🆕 What changed

- A glossary term written in its own plural (`phases`, `capabilities`, `releases`) no longer gets the question "looks like a second word". The check now treats a spelling that the term's exact pattern, or an alias's, fully matches as the term itself.
- The plural stripping now turns `-ies` into `-y` and keeps the `e` of words ending in `-se` (`phase`, `release`, `database`). `alias`, `bias`, `atlas`, `canvas` and `gas` keep their `s`.
- The word normaliser no longer logs. The glossary and drift checks log only counts, once per page or once per run. Each alias's pattern is compiled once per run, not once per page.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. A term absent from the glossary gives one question, the recommended option first | tests-evidences/pytest.txt (test_check.py, unchanged since round 1) | ✅ Pass |
| 2. Two words for one term give one question naming both pages | tests-evidences/pytest.txt; `test_the_plural_of_a_glossary_term_gives_no_finding` (the plural no longer counts as a second word) | ✅ Pass |
| 3. An alias passes with a hint | tests-evidences/pytest.txt (alias patterns now compiled once per run) | ✅ Pass |
| 4. Drift over the whole corpus is a question | tests-evidences/pytest.txt (test_drift.py) | ✅ Pass |
| 5. No glossary: asks once | tests-evidences/pytest.txt | ✅ Pass |
| 6. Unreadable glossary: one warning, the other checks run | tests-evidences/pytest.txt | ✅ Pass |
| 7. No terminal: warning lines, exit code unchanged | tests-evidences/pytest.txt | ✅ Pass |
| 8. Only terminology findings: exit 0, no page changes | tests-evidences/pytest.txt | ✅ Pass |
| 9. "Keep as it is" is not asked again | tests-evidences/pytest.txt | ✅ Pass |
| NFR-PERF-03: 1,000 pages within budget, logging bounded | test_speed.py (`test_...` timing test and `test_the_debug_records_grow_with_the_pages_not_the_words`) | ✅ Pass |

## 🔦 Look at first

- The term guard and the alias patterns compiled once per run: `src/hscaffold/module/spec/glossary/check/check.py` (lines 183-215 and 335-343).
- The plural rules and their edge cases: `src/hscaffold/module/spec/glossary/variant/variant.py` (`_singular`).
- This ticket touches no identity, permission or company data. The check only reads the specification tree and writes no page.

## 🧐 Assumptions accepted

- The plural heuristic of `_singular` is conservative. Irregular plurals are caught by the exact-pattern guard. The specifications fix no plural algorithm.
- A bound of 1,000 DEBUG records for a page of 6,000 words is a sound regression test for logging that grows with pages, not words.

## 🔜 Follow-ups

- Keep the `-ies` ending of singulars such as `series` and `species`. Today they lose their alias hint.
- Drop the `logger` that `GlossaryVariant` stores but never uses.
- In the DEBUG-count test, also assert that at least one record was captured, so the bound can never pass on zero records.
