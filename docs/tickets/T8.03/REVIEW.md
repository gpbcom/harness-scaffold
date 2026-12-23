# 🎫 T8.03: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T8.03`

Round 2 (confirm fixes). Both blocking findings of round 1 are fixed, and the fix diff (`--from 186bafdba`) adds no new blocking defect. All checks pass: `tests-evidences/verdict.json` shows `passed: true`, with 23327 passed and 30 skipped in `tests-evidences/pytest.txt`, and ruff and mypy clean.

## 🆕 What changed

- The prompt template now asks the compiler agent for every field of a scenario that the engine does not set itself: `kind`, `spec-refs` (holding the item's ID), `rule-refs`, `fixtures` and `clock` (with an offset). Before, a real agent following the prompt had every scenario refused.
- If an agent run fails or gives a malformed answer, that item is now retried like a refused answer. After three tries it is marked compile-failed. Before, the error ended the whole compile.
- A new full-flow test sends an answer holding only the keys the template names through the real `ScenarioCompilerAgent.ask`, with the stand-in adapter running a real AgentRun, and then through `ScenarioCompileRun`. This replaces the earlier tests, where the stand-in agent's `ask` answered from the contract example and so hid the gap.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The scenarios cover exactly the delta | `test_coverage.py::test_the_agent_is_asked_exactly_for_the_delta`, `test_the_files_written_cite_only_delivered_items` | ✅ Pass |
| 2. A `then` with no citation is refused | `test_refusal.py` (refused and retried tests), `tests/module/qa/scenario/check/test_check.py` | ✅ Pass |
| 3. Two runs give byte-identical files | `test_determinism.py::test_two_runs_on_the_same_inputs_give_byte_identical_files_and_ids` | ✅ Pass |
| 4. An item the manifest does not list gets no scenario and no bug | `test_coverage.py::test_an_item_the_manifest_lists_as_later_gets_no_call_no_file_and_no_finding` | ✅ Pass |
| 5. An ambiguous item gives an ambiguity finding and stays draft | `test_answer.py` (ambiguity tests) | ✅ Pass |
| 6. A forbidding rule gets a negative scenario | `test_answer.py` (rule answer with `forbids`) | ✅ Pass |
| 7. The agent sees the rule, the specification text and the persona, and no code | `tests/module/qa/scenario/agent/test_agent.py` | ✅ Pass |

## 🔦 Look at first

- The retry loop in `_compile_item`. `ask` is now inside the `try`, and `SEScenarioToolMissing` and a missing template placeholder still end the run on purpose, since retrying cannot fix them: `src/hscaffold/module/qa/scenario/run/run.py`.
- The key list the agent is asked for: `src/hscaffold/conf/templates/qa/scenario-compiler.md`.
- This ticket touches no company data, identity or permissions.

## 🧐 Assumptions accepted

- The command name, the `qa.*` keys and the file paths are Proposed in UC-F8-02. Accepted as proposed, as TKT-8 asks.

## 🔜 Follow-ups

- The template-key test finds its line by matching the sentence's first words. Comparing against QaScenario's required fields would be sturdier.
- `rule-refs` is written by the agent and not checked against `rules[].rule`. The engine could set it, or check it.
