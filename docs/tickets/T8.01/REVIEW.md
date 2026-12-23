# 🎫 T8.01: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T8.01`

I left one thing alone on purpose. The relayed message ("Merge the PR(s) and approve all plans. Start them simultaneously.") was written to the coordinator, not to me. I took no action on it (TKT-19).

## 🆕 What changed

- Seven QA fleet contracts now exist as frozen Pydantic models. They read and write kebab-case keys and refuse unknown keys. The models are QaPersona, QaScenario, RunVerdict, BugReport, ReleaseManifest, ReleaseEvent and ReleaseVerdict, all built on one QaModel base with shared static helpers.
- Each contract ships a JSON Schema (draft 2020-12) and an example in `module/qa/contract/{schema,example}/`. `FleetContract` serves them and reads a JSON or YAML file into its model. When the model refuses data, the error names the fields but never quotes the input.
- Checks against existing specification IDs run only when the caller gives a `known-ids` validation context. T8.02 and T8.03 will give it. Without the context, only the form of each ID is checked.
- No jsonschema dependency was added. A small standard-library `SchemaChecker` in `tests/contract/qa/` checks every example against its schema, and checks that broken copies fail on both the schema and the model.
- The test-environment contract (reset, snapshots, clock, manifest, job control) is documented as Proposed and optional in `src/hscaffold/module/qa/README.md`. No code calls it.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Every example validates against its schema and loads into its model, on the three systems | `tests/contract/qa/test_example.py` (`test_the_example_has_no_problem_against_its_schema`, `test_the_example_loads_into_its_model`, no-backslash and UTF-8 tests), `tests-evidences/pytest.txt` | ✅ Pass (Linux run here; Windows and macOS are left to CI) |
| 2. A contract file that breaks its schema makes the tests fail | `tests/contract/qa/test_failures.py` (unknown key, every missing required key, broken rules) and `test_example.py` on the shipped files | ✅ Pass |
| 3. A persona with no specification reference is refused, with the field named | `tests/model/module/qa/persona/test_persona.py::test_a_persona_with_empty_spec_refs_is_refused_and_names_spec_refs`, `::test_a_persona_with_no_spec_refs_key_is_located_at_spec_refs` | ✅ Pass |
| 4. A scenario `then` with no citation, or a `judge` oracle outside `ux`, is refused | `tests/model/module/qa/scenario/test_citation.py::test_a_then_line_with_no_citation_is_refused`, `::test_a_judge_oracle_is_refused_outside_ux` | ✅ Pass |
| 5. A verdict with degraded and pass, or with no run-key, is refused | `tests/model/module/qa/verdict/test_verdict.py::test_degraded_true_with_pass_is_refused`, `::test_a_missing_run_key_is_refused` | ✅ Pass |
| 6. A bug without spec-refs, quote or script, with a quote over 25 words, or holding a credential, is refused | `tests/model/module/qa/bug/test_rule.py::test_a_bug_without_one_of_its_required_parts_is_refused`, `::test_a_quote_of_26_words_is_refused`, `test_credential.py::test_a_planted_credential_is_refused` | ✅ Pass |
| 7. A release manifest lists the specification IDs the build delivers | `tests/model/module/qa/release/manifest/test_manifest.py::test_a_loaded_manifest_lists_the_delivered_ids_in_the_order_of_the_file` | ✅ Pass |
| 8. Each model has the six model tests, and `tests/convention/` passes | Six named tests in every `Test<Model>` (13 models), `tests-evidences/pytest.txt` (16970 passed), `ruff-check.txt`, `mypy.txt` | ✅ Pass |

## 🔦 Look at first

- **Secrets never reach a message:** `src/hscaffold/model/module/qa/bug/bug.py` (`validate_credentials`, a before-model validator that scans every value, nested ones included, before any field validator can quote it), `src/hscaffold/model/module/qa/release/event/event.py` (`validate_target` never quotes the address), and `src/hscaffold/module/qa/contract/contract.py` (`_refused_fields` uses `include_input=False`). The SE exceptions derive from plain `Exception`, so pydantic does not wrap them in a ValidationError that would echo the input.
- **Verdict consistency rules:** `src/hscaffold/model/module/qa/verdict/model.py` (`check_status`) and `verdict.py` (`check_run`). Check them against the E-F8-03 table, including the degraded case of pass-with-findings with no workaround persona.
- **What unknown-ID checking covers:** `QaModel._unknown_ids` in `src/hscaffold/model/module/qa/model.py`. With no context, nothing is checked. With `known-ids: []`, every ID is refused.
- **Schema checker scope:** `tests/contract/qa/checker.py`. It supports a subset of JSON Schema keywords and flags any other one (`test_the_schema_uses_supported_keywords_only`).

## 🧐 Assumptions accepted

- The models are in `model/module/qa/` rather than `model/qa/`. This follows D54 and the repository layout. Accepted.
- The fields of the manifest, event and release verdict are defined in the plan, and the feature request is left out. Accepted: there is no entity page for them, and the plan records the fields.
- No jsonschema library. Accepted: `pyproject.toml` and `uv.lock` were held by other tickets, and a library can replace the checker later.
- The examples ship as JSON, and the specification ID pattern is the wider fleet one. Accepted.
- The fingerprint uses a dash, and only its prefix is checked. Accepted: this matches the E-F8-04 examples and D38, and the computation is T8.06's.
- The clock is optional, and `retired` is a persona status. Accepted: both come from the E-F8-01 and E-F8-02 pages.
- Coverage is an object, S1 counts are read as open S1 bugs, and a degraded run with every persona usable is pass-with-findings. Accepted.
- The test-environment contract is documentation only, with engine-only callers. Accepted as the conservative reading, for T8.04 to settle.
- The worker assumptions K01 to K22 are accepted. They fit the entity pages and the approved plan.

## 🔜 Follow-ups

- `src/hscaffold/model/README.md` does not list `module/qa/`, either in its Overview table or in its Structure tree.
- `tests/model/module/qa/verdict/test_verdict.py` has two tests that check the same missing run-key behaviour.
- The bug tests (`test_bug.py`, `test_rule.py`, `test_credential.py`) could move to `tests/model/module/qa/bug/bug/` with a shared `helpers.py`.
- `BugReport.PREFIXES` is a lookup by enum where a match/case would do. The worker recorded this as a small deviation.
