# 🎫 T3.24: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T3.24`

## 🆕 What changed

- There is a new enforcer kind, `structure`: its `path` is a query file. A match on the syntax tree of the judged file fails that file and names it, and no match passes it. The kind is provable, so `RuleEnforcer.prove`, `rule check`, `rule add` and the backlog run it on the examples.
- The engine sits behind one interface, `SyntaxTreeEngine`. Its only implementation is `TreeSitterEngine`, the one module that imports `tree_sitter`. This choice is the Q15 assumption.
- The engine names no language itself. Each pack declares its `TreeLanguage` entries through `tree_languages()`, the Proposed operation of I-T02-01. Python declares `.py` and `.pyi`. TypeScript declares `typescript` (`.ts`, `.mts`, `.cts`) and `tsx` (`.tsx`). `PackTreeLanguages` reads these entries from the registry.
- Anything that cannot be judged raises `SERuleEnforcerRunError` and becomes the finding `enforcer-unrunnable`, never a pass. That covers no query file, an unknown suffix, a file that cannot be read, an empty query, a query that does not compile and a query with no capture. A source with a syntax error is still judged, with a WARNING.
- The cx_Freeze set-up also freezes the grammar modules the shipped packs name (`FreezeSetup.PACKS`, `frozen_packages()`). The grammars are loaded by name, so without this the freezer would leave them out. Three dependencies were added: `tree-sitter` (0.25.x), `tree-sitter-python` and `tree-sitter-typescript`, all MIT.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Broken and clean examples in two languages: the structure rule fails on the broken one naming the file, and passes on the clean one | `tests/module/rule/structure/test_proof.py` (`test_a_structure_rule_fails_on_its_broken_example_naming_it`, `test_a_structure_rule_passes_on_a_clean_example_that_names_the_call_in_a_comment`, parametrised python/typescript, real tree-sitter). Also `tests/module/rule/structure/test_check.py` (the whole `rule check` flow) and `tests-evidences/pytest.txt` | ✅ Pass |
| 2. Q15 unanswered: the engine is reached only through one interface, and the choice is recorded as an assumption | `tests/module/rule/structure/engine/test_engine.py::test_only_the_sitter_module_imports_tree_sitter`, `test_the_interface_cannot_be_instantiated`. The assumption is in `PLAN.md` (Assumptions) and in `src/hscaffold/module/rule/README.md` (The structural rules) | ✅ Pass |
| 3. The other enforcer kinds and the T3.01/T3.23 rules: existing tests pass unchanged | `tests-evidences/pytest.txt` (19183 passed, 21 skipped), `tests-evidences/pytest-harness.txt`, `tests-evidences/verdict.json` (all checks passed). `test_proof.py::test_a_pattern_and_a_structure_enforcer_both_run_and_only_the_failing_one_is_reported` | ✅ Pass |

## 🔦 Look at first

- How a match is judged, and how failures are refused: `src/hscaffold/module/rule/structure/engine/sitter/sitter.py` (the capture-count guard, the line taken as the lowest captured row, the WARNING on a syntax error, a broad `except` around grammar loading) and `src/hscaffold/module/rule/structure/structure.py` (`language()` takes the first pack's language whose suffixes hold the file's suffix).
- How the language is found: `src/hscaffold/module/rule/structure/language/language.py`. It instantiates every registered pack on every call, which is fine today but scales with the size of the backlog (follow-up).
- The dispatch in `src/hscaffold/module/rule/enforcer/enforcer.py` (`judge`, the new `structure` constructor argument) and `Enforcer.provable` in `src/hscaffold/model/module/rule/enforcer/enforcer.py`.
- `packaging/freeze/freeze_setup.py` (`frozen_packages()`) and its stand-in-cx_Freeze test `tests/packaging/freeze/grammar/test_frozen.py`.
- Safety: no identity, permission or company data is involved. Neither the source text nor the query is ever logged. `test_no_log_record_holds_the_text_of_a_file` and `test_no_log_record_holds_the_source_or_the_query` check this. All three new dependencies are MIT.

## 🧐 Assumptions accepted

- Q15 is answered with tree-sitter behind `SyntaxTreeEngine`: accepted. It is the first family Q15 lists, swapping it means replacing one class, and the owner still has to confirm it.
- The two languages are Python and TypeScript, plus TSX: accepted. These are the shipped packs, as TICKET.md assumes.
- The query format is tree-sitter's S-expression query, Proposed: accepted. E-F7-02 says only "the query file".
- An unknown suffix (including `.vue`) is unrunnable, never a pass: accepted, as the conservative choice under BR-F7-06.
- `tree_languages()` is not abstract and not in `OPERATIONS`: accepted. I-T02-01 marks it Proposed, and older packs keep passing the registry check.
- K18, the plan change is approved: accepted. The person's relayed message approves it, and PLAN.md records it. That message was addressed to the coordinator and asked nothing of the reviewer.
- K18, the packaging graph already matched: accepted. The README text matches `frozen_packages()`.

## 🔜 Follow-ups

- `src/hscaffold/module/rule/README.md`: the section "Adding a rule from a draft" appears twice, word for word (lines 509 and 537). Remove one copy.
- Cache the pack languages once per `StructureEnforcer`, and the grammars and compiled queries per (language, query) in `TreeSitterEngine`. Today the backlog re-scans the registry and recompiles for every file.
- Give `tree-sitter-python` and `tree-sitter-typescript` an upper bound, as the binding has, so that a new grammar ABI cannot break loading.
- Narrow the `except Exception` in `TreeSitterEngine._grammar`, or say why it is broad under `Notes:`.
- In `PackTreeLanguages`, skip a third-party pack whose constructor or `tree_languages()` raises, with a warning, so the proof does not crash.
- Carried over: add a frozen-binary test that runs one structure enforcer in the real build.
