# 🎫 Review of T3.04: Byte budget of what every session loads

**Verdict:** 🟢 Approve (full review, round 1). No blocking finding, five follow-ups.

Note: the relayed user request ("Merge the PR(s) and approve all plans. Start them simultaneously.") was addressed to the coordinator, not to the reviewer. Nothing was done for it here (TKT-19).

## 🆕 What changed

- A new flow, `RuleBudget`, asks the adapters which files every session loads: the rule index, each project-scope tool's instruction and rule files, and its rendered rule index. It counts each file's UTF-8 bytes after CRLF and BOM are normalised, and holds the sum and the index against two limits.
- `harness.yaml` gets a new section, `rules.budget` (`session-bytes`, `index-bytes`, `reason`), modelled by `RuleBudgetConfig`. The defaults are 48,500 and 12,000, recorded as an assumption for the owner to confirm.
- `rule check` now measures the budget last (not with `--only`) and prints it as the last part of S-F7-01. A breach, a missing or unreadable file, or a raised limit without a reason fails the check with exit code 1 and lists the three largest files.
- A new sub-command, `hscaffold rule budget`, prints the budget part alone.
- `RuleReport.passed` now also needs the budget to pass, and `FindingKind` gains five `budget-*` kinds.

## ☑️ Acceptance criteria

| # | Criterion | Evidence | Result |
| --- | --- | --- | --- |
| 1 | Under both limits: passes, prints the total and the index | `tests/module/rule/check/test_budget.py::test_a_project_under_both_limits_succeeds_and_prints_the_total_and_the_index` | ✅ |
| 2 | A 60,000-byte page does not exceed the budget | `test_budget.py::test_a_rule_page_of_60000_bytes_does_not_exceed_the_budget`, `tests/module/rule/budget/test_measure.py::test_a_page_of_sixty_thousand_bytes_changes_nothing` | ✅ |
| 3 | Total over the limit: non-zero exit, three largest files with sizes | `test_budget.py::test_an_instruction_file_over_the_total_fails_and_names_the_largest_files`, `test_show.py::test_the_three_largest_files_show_only_when_a_limit_is_exceeded` | ✅ |
| 4 | Index over its limit: fails, names the index | `test_budget.py::test_an_index_over_its_limit_fails_and_names_the_index` | ✅ |
| 5 | CRLF counts as LF | `test_budget.py::test_crlf_line_ends_count_as_lf`, `test_the_same_text_with_crlf_and_lf_gives_the_same_total` | ✅ |
| 6 | Non-ASCII counts as its UTF-8 bytes | `test_budget.py::test_a_non_ascii_character_counts_as_its_utf8_bytes` | ✅ |
| 7 | Raised budget with a reason: passes, prints the reason | `test_budget.py::test_a_raised_budget_with_a_reason_passes_and_prints_the_reason` | ✅ |
| 8 | No budget set: the default applies and is printed as such | `test_budget.py::test_no_budget_set_prints_that_the_default_applies` | ✅ |
| 9 | Missing or unreadable file: fails, names the file and the reason | `test_budget.py::test_a_missing_instruction_file_fails_and_is_named`, `test_an_unreadable_instruction_file_fails_with_its_reason` | ✅ |

The checks are recorded in `tests-evidences/verdict.json` (passed), along with `pytest.txt` (15,761 passed), `mypy.txt`, `ruff-check.txt` and `ruff-format.txt`. They ran on the ticket's changes merged onto `origin/develop` (`onto-develop.txt`).

## 🔦 What to look at first

1. **`src/hscaffold/module/rule/budget/budget.py`, `session_files` and `measure`.** This decides which files count. Only the adapters name files, and pages are never listed. The source index `.harness/rules/index.md` and Claude Code's rendered `.claude/rules/index.md` both count, so the index weighs twice in the total. That is conservative, but the owner should confirm it.
2. **`src/hscaffold/model/core/config/rule/budget/config.py:46-58`.** A custom `__init__` with Pydantic's internal flag `__pydantic_base_init__` lets keyword construction take snake_case names while files must use kebab-case keys. It works and is tested, but depends on a Pydantic internal.
3. **`src/hscaffold/module/rule/check/check.py`, `check` and `show`.** The budget is measured only without `--only`, shown before the last line, and counted in the failed line and the exit code.
4. **Identity, permissions, data isolation.** Nothing to check here: the code works on one local project only, writes no file, sends nothing over the network, and logs paths, sizes, counts and exception type names, never file text or secrets.

## 🧐 Assumptions accepted

- **Defaults of 48,500 and 12,000 bytes.** These are the source project's figures, the only ones in UC-F7-07 and BR-F7-02, and are recorded for the owner to confirm (TKT-8).
- **The Proposed keys and the `rule budget` command, taken as written.** They are kebab-case per D38.
- **Missing and unreadable files are findings; an absent source index is left out.** This follows UC-F7-07 error flows 1b and 2a.
- **Only project-scope tools count, and pages never do.** This follows BR-F7-02 and alternative flow 1a.
- **A limit raised without a reason fails the check.** This follows the BR-F7-02 exception that a raise needs its reason.
- **Exit code 1 for a breach; the budget is measured only without `--only`.** This is consistent with S-F7-01.
- **The CRLF and timing tests prove NFR-PLAT-04 and NFR-PERF-02** on small real projects.

## 🔜 Follow-ups

- `model/module/rule/README.md:34` says the measure "comes with its ticket" (meaning a later one). It should name `RuleBudget` in `module/rule/budget/` instead.
- `RuleBudget.TITLE` is never used and contains a double space. Use it in `show()` or remove it.
- Replace the `__pydantic_base_init__` workaround (have the tests use kebab-case keys), or pin its behaviour with a test.
- snake_case keys are tolerated in two places (`BudgetMeasure.validate_limits` and the `RuleBudgetConfig` `__init__`). Keep one.
- Ask the owner whether both the source index and each tool's rendered index should count in the total. Record the answer in `IMPLEMENTATION.md`.
