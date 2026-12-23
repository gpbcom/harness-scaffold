## 🔍 Review: T3.23 Rules in any language

**Verdict:** Approved. There are no blocking findings, only 5 follow-ups.

### What changed
- A rule can now have a YAML rule file beside its page (`RuleDefinition`), holding its `scope`, `severity`, broken and clean `examples`, and `enforcers`. Two new enforcer kinds, `command` and `pattern`, need no `path`. `review` is a new reading-only kind, like `agent`.
- `hscaffold rule check` now proves each rule that has a rule file: every runnable enforcer (`pattern`, `command`, or `test` with a command) runs on both examples. The broken example must fail and be named; the clean one must pass. A rule that does not prove itself is a FAIL.
- A command enforcer runs as a real process through `EnforcerCommandRun`, an `AsyncRunnable` built by its factory. It never goes through a shell and takes the file as `{file}` or `HSCAFFOLD_RULE_FILE`. Its findings are read from the exit code, a `line` pattern, JSON or SARIF.
- A rule in today's format with no rule file gets an `ASK no examples, add them?` question. The exit code does not change.
- `rule enforce` refuses `command` and `pattern` in the registry, because those kinds belong in a rule file.

### Acceptance criteria
| # | Criterion | Evidence | Result |
|---|---|---|---|
| 1 | Broken example fails and is named, for each kind | `test_proof.py::test_a_rule_that_fails_on_its_broken_example_naming_it_adds_no_finding` (command, pattern, test, real processes); `review` covered by `test_a_rule_with_only_readings_is_not_run` | Pass |
| 2 | Clean example passes | `test_proof.py::test_a_rule_that_passes_on_its_clean_example_adds_no_finding`; `test_flow.py::test_a_pattern_rule_with_good_examples_succeeds` | Pass |
| 3 | A rule that does not prove itself is listed, naming the wrongly flagged file | `test_proof.py::test_an_enforcer_that_fails_on_its_clean_example_is_reported_with_the_file_flagged`, `test_a_clean_example_flagged_names_the_first_file_the_tool_named`; `test_flow.py::test_a_flagged_clean_example_fails_naming_its_file` | Pass |
| 4 | No examples gives a question, with the exit code unchanged | `test_flow.py::test_a_rule_with_no_examples_asks_and_keeps_the_exit_code`, `test_a_question_does_not_hide_a_failure` | Pass |
| 5 | A rule whose only enforcer is `review` is not a rule on its own | `test_check.py::test_a_rule_whose_only_enforcer_is_a_review_in_its_rule_file_is_reading_only`, `test_a_review_in_the_registry_is_reading_only` | Pass |
| 6 | T3.01 rules give the same results | All the earlier `test_check.py` and `test_flow.py` cases still pass, now through `asyncio.run` (`pytest.txt`: 12416 passed). Only the new question line is added | Pass |

Gates: `verdict.json` passed. ruff, format, mypy (2053 files) and pytest all pass on the change merged onto `origin/develop`.

### What to look at first
- `src/hscaffold/module/rule/enforcer/command/run.py`: a rule file's `command` runs a tool during `rule check`. It uses an argument list (`create_subprocess_exec`, no shell), with the current environment plus `HSCAFFOLD_RULE_FILE`. Its output is never logged. **There is no timeout** (follow-up).
- `src/hscaffold/module/rule/enforcer/proof.py` (`_skipped`, `_enforcer`, `_rule`): which rules get proved. A rule with an invalid file or a missing example is skipped. A run error becomes `ENFORCER_UNRUNNABLE`.
- `src/hscaffold/module/rule/check/check.py:106-233`: reads the rule file once per rule, adds its enforcers to the registry's for UNENFORCED and READING_ONLY, and sends questions to `RuleReport.questions`, which never fail the check.
- `src/hscaffold/model/rule/enforcer/enforcer.py` (`validate_kind_fields`, `provable`): which fields each kind needs or refuses.
- No company data, identity or permission path is touched, and no secret is in the code or logs.

### Assumptions accepted
- An invalid rule file gives only `RULE_FILE_INVALID`. This is conservative, since its enforcers are unknown.
- Proof failures print one detail line under the table. This is what lets the screen name the file, as AC3 requires.
- Severity is recorded but not yet acted on (BR-F7-08 is T3.26). The README says so.
- The mypy and ruff fixes (K04, K07, K11) are type-correct and follow the existing `noqa: N804` pattern.

### Follow-ups
1. A timeout for enforcer command runs (`run.py`).
2. The `RuleSeverity.WARNING` docstring claims a warning does not fail the check, but it does.
3. The verdict wording and the place of the question count differ from the S-F7-01 mock-up.
4. `proof.py` writes a literal `.yaml` instead of `RuleDefinitionFile.SUFFIX`.
5. `rule enforce --kind command|pattern` is refused with an error named "kind unknown", although the kind is known.
