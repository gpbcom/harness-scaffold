# 🎫 T8.01: Fleet contracts

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Seven QA fleet contracts exist as frozen Pydantic models: persona, scenario, run verdict, bug report, release manifest, release event and release verdict.
- Each contract ships a JSON Schema and an example, and a loader reads a JSON or YAML file into its model.
- The models refuse what the entity pages say they refuse (a persona with no specification reference, a `pass` when `degraded` is true, a bug without a quote) and never quote a secret in a message.
- The test-environment contract (reset, snapshots, clock, manifest, job control) is documented as Proposed and optional.

## 🏗️ How it works

1. **Shared base:** every model extends `QaModel`, which holds the static helpers that validate text, lists, spec IDs, links, counts and enum members, in [`src/hscaffold/model/module/qa/model.py:14`](../../../src/hscaffold/model/module/qa/model.py#L14).
2. **Known IDs:** a spec ID is checked against the catalogue only when the caller gives a `known-ids` context, in [`src/hscaffold/model/module/qa/model.py:194`](../../../src/hscaffold/model/module/qa/model.py#L194).
3. **Persona and scenario:** each field has its own validator and exception, in [`src/hscaffold/model/module/qa/persona/persona.py`](../../../src/hscaffold/model/module/qa/persona/persona.py) and [`src/hscaffold/model/module/qa/scenario/scenario.py`](../../../src/hscaffold/model/module/qa/scenario/scenario.py).
4. **Verdicts:** `VerdictModel` checks the status against the findings and personas in [`check_status`](../../../src/hscaffold/model/module/qa/verdict/model.py#L157), and `RunVerdict` adds the run rules in [`check_run`](../../../src/hscaffold/model/module/qa/verdict/verdict.py#L212).
5. **Bug report:** a before-model validator scans every value for a credential before any field validator can quote it, in [`src/hscaffold/model/module/qa/bug/bug.py:151`](../../../src/hscaffold/model/module/qa/bug/bug.py#L151); the rules by kind run in [`validate_rules`](../../../src/hscaffold/model/module/qa/bug/bug.py#L572).
6. **Release contracts:** manifest, event and release verdict are in [`manifest.py`](../../../src/hscaffold/model/module/qa/release/manifest/manifest.py), [`event.py`](../../../src/hscaffold/model/module/qa/release/event/event.py) and [`verdict.py`](../../../src/hscaffold/model/module/qa/release/verdict/verdict.py).
7. **Loading:** `FleetContract` serves the schema and the example of a contract in [`contract.py:158-169`](../../../src/hscaffold/module/qa/contract/contract.py#L158-L169), validates data in [`load`](../../../src/hscaffold/module/qa/contract/contract.py#L180) and reads a file in [`read`](../../../src/hscaffold/module/qa/contract/contract.py#L208). A refusal names the fields through [`_refused_fields`](../../../src/hscaffold/module/qa/contract/contract.py#L129), never the input.
8. **Schemas and examples:** eight JSON files per kind in [`schema/`](../../../src/hscaffold/module/qa/contract/schema/persona.json) and [`example/`](../../../src/hscaffold/module/qa/contract/example/persona.json).
9. **Schema checker:** tests check every example against its schema with [`SchemaChecker`](../../../tests/contract/qa/checker.py#L11), a standard-library checker that reports any keyword it does not support.

```mermaid
flowchart LR
  F[JSON or YAML file] --> C[FleetContract.read]
  C --> M[QaModel subclass]
  S[schema/*.json] --> K[SchemaChecker in tests]
  E[example/*.json] --> K
  E --> M
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +249170 | −230828 |
| [`src/hscaffold/model/.graphify/graph.svg`](../../../src/hscaffold/model/.graphify/graph.svg) | Modified | 🔄 generated | +108209 | −92178 |
| [`src/hscaffold/model/module/qa/.graphify/graph.svg`](../../../src/hscaffold/model/module/qa/.graphify/graph.svg) | Added | 🔄 generated | +16124 | −0 |
| [`src/hscaffold/model/module/qa/README.md`](../../../src/hscaffold/model/module/qa/README.md) | Added | [1-263](../../../src/hscaffold/model/module/qa/README.md#L1) | +263 | −0 |
| [`src/hscaffold/model/module/qa/__init__.py`](../../../src/hscaffold/model/module/qa/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/bug/__init__.py`](../../../src/hscaffold/model/module/qa/bug/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/bug/bug.py`](../../../src/hscaffold/model/module/qa/bug/bug.py) | Added | [1-620](../../../src/hscaffold/model/module/qa/bug/bug.py#L1) | +620 | −0 |
| [`src/hscaffold/model/module/qa/bug/enums.py`](../../../src/hscaffold/model/module/qa/bug/enums.py) | Added | [1-29](../../../src/hscaffold/model/module/qa/bug/enums.py#L1) | +29 | −0 |
| [`src/hscaffold/model/module/qa/bug/exception/__init__.py`](../../../src/hscaffold/model/module/qa/bug/exception/__init__.py) | Added | [1-65](../../../src/hscaffold/model/module/qa/bug/exception/__init__.py#L1) | +65 | −0 |
| [`src/hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py`](../../../src/hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py) | Added | [1-119](../../../src/hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py#L1) | +119 | −0 |
| [`src/hscaffold/model/module/qa/bug/occurrence/__init__.py`](../../../src/hscaffold/model/module/qa/bug/occurrence/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/bug/occurrence/exception/__init__.py`](../../../src/hscaffold/model/module/qa/bug/occurrence/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/qa/bug/occurrence/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/qa/bug/occurrence/exception/bug_occurrence_exceptions.py`](../../../src/hscaffold/model/module/qa/bug/occurrence/exception/bug_occurrence_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/qa/bug/occurrence/exception/bug_occurrence_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/qa/bug/occurrence/occurrence.py`](../../../src/hscaffold/model/module/qa/bug/occurrence/occurrence.py) | Added | [1-102](../../../src/hscaffold/model/module/qa/bug/occurrence/occurrence.py#L1) | +102 | −0 |
| [`src/hscaffold/model/module/qa/enums.py`](../../../src/hscaffold/model/module/qa/enums.py) | Added | [1-127](../../../src/hscaffold/model/module/qa/enums.py#L1) | +127 | −0 |
| [`src/hscaffold/model/module/qa/model.py`](../../../src/hscaffold/model/module/qa/model.py) | Added | [1-208](../../../src/hscaffold/model/module/qa/model.py#L1) | +208 | −0 |
| [`src/hscaffold/model/module/qa/persona/__init__.py`](../../../src/hscaffold/model/module/qa/persona/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/persona/device/__init__.py`](../../../src/hscaffold/model/module/qa/persona/device/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/persona/device/device.py`](../../../src/hscaffold/model/module/qa/persona/device/device.py) | Added | [1-118](../../../src/hscaffold/model/module/qa/persona/device/device.py#L1) | +118 | −0 |
| [`src/hscaffold/model/module/qa/persona/device/exception/__init__.py`](../../../src/hscaffold/model/module/qa/persona/device/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/qa/persona/device/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/qa/persona/device/exception/persona_device_exceptions.py`](../../../src/hscaffold/model/module/qa/persona/device/exception/persona_device_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/qa/persona/device/exception/persona_device_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/qa/persona/enums.py`](../../../src/hscaffold/model/module/qa/persona/enums.py) | Added | [1-62](../../../src/hscaffold/model/module/qa/persona/enums.py#L1) | +62 | −0 |
| [`src/hscaffold/model/module/qa/persona/exception/__init__.py`](../../../src/hscaffold/model/module/qa/persona/exception/__init__.py) | Added | [1-37](../../../src/hscaffold/model/module/qa/persona/exception/__init__.py#L1) | +37 | −0 |
| [`src/hscaffold/model/module/qa/persona/exception/qa_persona_exceptions.py`](../../../src/hscaffold/model/module/qa/persona/exception/qa_persona_exceptions.py) | Added | [1-63](../../../src/hscaffold/model/module/qa/persona/exception/qa_persona_exceptions.py#L1) | +63 | −0 |
| [`src/hscaffold/model/module/qa/persona/persona.py`](../../../src/hscaffold/model/module/qa/persona/persona.py) | Added | [1-343](../../../src/hscaffold/model/module/qa/persona/persona.py#L1) | +343 | −0 |
| [`src/hscaffold/model/module/qa/release/__init__.py`](../../../src/hscaffold/model/module/qa/release/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/release/event/__init__.py`](../../../src/hscaffold/model/module/qa/release/event/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/release/event/event.py`](../../../src/hscaffold/model/module/qa/release/event/event.py) | Added | [1-120](../../../src/hscaffold/model/module/qa/release/event/event.py#L1) | +120 | −0 |
| [`src/hscaffold/model/module/qa/release/event/exception/__init__.py`](../../../src/hscaffold/model/module/qa/release/event/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/qa/release/event/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/qa/release/event/exception/release_event_exceptions.py`](../../../src/hscaffold/model/module/qa/release/event/exception/release_event_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/qa/release/event/exception/release_event_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/qa/release/manifest/__init__.py`](../../../src/hscaffold/model/module/qa/release/manifest/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/release/manifest/exception/__init__.py`](../../../src/hscaffold/model/module/qa/release/manifest/exception/__init__.py) | Added | [1-23](../../../src/hscaffold/model/module/qa/release/manifest/exception/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/qa/release/manifest/exception/release_manifest_exceptions.py`](../../../src/hscaffold/model/module/qa/release/manifest/exception/release_manifest_exceptions.py) | Added | [1-35](../../../src/hscaffold/model/module/qa/release/manifest/exception/release_manifest_exceptions.py#L1) | +35 | −0 |
| [`src/hscaffold/model/module/qa/release/manifest/manifest.py`](../../../src/hscaffold/model/module/qa/release/manifest/manifest.py) | Added | [1-186](../../../src/hscaffold/model/module/qa/release/manifest/manifest.py#L1) | +186 | −0 |
| [`src/hscaffold/model/module/qa/release/verdict/__init__.py`](../../../src/hscaffold/model/module/qa/release/verdict/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/release/verdict/exception/__init__.py`](../../../src/hscaffold/model/module/qa/release/verdict/exception/__init__.py) | Added | [1-11](../../../src/hscaffold/model/module/qa/release/verdict/exception/__init__.py#L1) | +11 | −0 |
| [`src/hscaffold/model/module/qa/release/verdict/exception/release_verdict_exceptions.py`](../../../src/hscaffold/model/module/qa/release/verdict/exception/release_verdict_exceptions.py) | Added | [1-11](../../../src/hscaffold/model/module/qa/release/verdict/exception/release_verdict_exceptions.py#L1) | +11 | −0 |
| [`src/hscaffold/model/module/qa/release/verdict/verdict.py`](../../../src/hscaffold/model/module/qa/release/verdict/verdict.py) | Added | [1-46](../../../src/hscaffold/model/module/qa/release/verdict/verdict.py#L1) | +46 | −0 |
| [`src/hscaffold/model/module/qa/scenario/__init__.py`](../../../src/hscaffold/model/module/qa/scenario/__init__.py) | Added | [1](../../../src/hscaffold/model/module/qa/scenario/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/qa/scenario/ambiguity/__init__.py`](../../../src/hscaffold/model/module/qa/scenario/ambiguity/__init__.py) | Added | [1](../../../src/hscaffold/model/module/qa/scenario/ambiguity/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/qa/scenario/ambiguity/ambiguity.py`](../../../src/hscaffold/model/module/qa/scenario/ambiguity/ambiguity.py) | Added | [1-91](../../../src/hscaffold/model/module/qa/scenario/ambiguity/ambiguity.py#L1) | +91 | −0 |
| [`src/hscaffold/model/module/qa/scenario/ambiguity/exception/__init__.py`](../../../src/hscaffold/model/module/qa/scenario/ambiguity/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/qa/scenario/ambiguity/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/qa/scenario/ambiguity/exception/scenario_ambiguity_exceptions.py`](../../../src/hscaffold/model/module/qa/scenario/ambiguity/exception/scenario_ambiguity_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/qa/scenario/ambiguity/exception/scenario_ambiguity_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/qa/scenario/enums.py`](../../../src/hscaffold/model/module/qa/scenario/enums.py) | Added | [1-59](../../../src/hscaffold/model/module/qa/scenario/enums.py#L1) | +59 | −0 |
| [`src/hscaffold/model/module/qa/scenario/exception/__init__.py`](../../../src/hscaffold/model/module/qa/scenario/exception/__init__.py) | Added | [1-53](../../../src/hscaffold/model/module/qa/scenario/exception/__init__.py#L1) | +53 | −0 |
| [`src/hscaffold/model/module/qa/scenario/exception/qa_scenario_exceptions.py`](../../../src/hscaffold/model/module/qa/scenario/exception/qa_scenario_exceptions.py) | Added | [1-95](../../../src/hscaffold/model/module/qa/scenario/exception/qa_scenario_exceptions.py#L1) | +95 | −0 |
| [`src/hscaffold/model/module/qa/scenario/scenario.py`](../../../src/hscaffold/model/module/qa/scenario/scenario.py) | Added | [1-519](../../../src/hscaffold/model/module/qa/scenario/scenario.py#L1) | +519 | −0 |
| [`src/hscaffold/model/module/qa/verdict/__init__.py`](../../../src/hscaffold/model/module/qa/verdict/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/verdict/coverage/__init__.py`](../../../src/hscaffold/model/module/qa/verdict/coverage/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/verdict/coverage/coverage.py`](../../../src/hscaffold/model/module/qa/verdict/coverage/coverage.py) | Added | [1-91](../../../src/hscaffold/model/module/qa/verdict/coverage/coverage.py#L1) | +91 | −0 |
| [`src/hscaffold/model/module/qa/verdict/coverage/exception/__init__.py`](../../../src/hscaffold/model/module/qa/verdict/coverage/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/qa/verdict/coverage/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/qa/verdict/coverage/exception/verdict_coverage_exceptions.py`](../../../src/hscaffold/model/module/qa/verdict/coverage/exception/verdict_coverage_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/qa/verdict/coverage/exception/verdict_coverage_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/qa/verdict/enums.py`](../../../src/hscaffold/model/module/qa/verdict/enums.py) | Added | [1-19](../../../src/hscaffold/model/module/qa/verdict/enums.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/qa/verdict/exception/__init__.py`](../../../src/hscaffold/model/module/qa/verdict/exception/__init__.py) | Added | [1-41](../../../src/hscaffold/model/module/qa/verdict/exception/__init__.py#L1) | +41 | −0 |
| [`src/hscaffold/model/module/qa/verdict/exception/run_verdict_exceptions.py`](../../../src/hscaffold/model/module/qa/verdict/exception/run_verdict_exceptions.py) | Added | [1-43](../../../src/hscaffold/model/module/qa/verdict/exception/run_verdict_exceptions.py#L1) | +43 | −0 |
| [`src/hscaffold/model/module/qa/verdict/exception/verdict_exceptions.py`](../../../src/hscaffold/model/module/qa/verdict/exception/verdict_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/module/qa/verdict/exception/verdict_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/qa/verdict/model.py`](../../../src/hscaffold/model/module/qa/verdict/model.py) | Added | [1-191](../../../src/hscaffold/model/module/qa/verdict/model.py#L1) | +191 | −0 |
| [`src/hscaffold/model/module/qa/verdict/result/__init__.py`](../../../src/hscaffold/model/module/qa/verdict/result/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/verdict/result/exception/__init__.py`](../../../src/hscaffold/model/module/qa/verdict/result/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/model/module/qa/verdict/result/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/model/module/qa/verdict/result/exception/script_result_exceptions.py`](../../../src/hscaffold/model/module/qa/verdict/result/exception/script_result_exceptions.py) | Added | [1-31](../../../src/hscaffold/model/module/qa/verdict/result/exception/script_result_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/model/module/qa/verdict/result/result.py`](../../../src/hscaffold/model/module/qa/verdict/result/result.py) | Added | [1-165](../../../src/hscaffold/model/module/qa/verdict/result/result.py#L1) | +165 | −0 |
| [`src/hscaffold/model/module/qa/verdict/verdict.py`](../../../src/hscaffold/model/module/qa/verdict/verdict.py) | Added | [1-240](../../../src/hscaffold/model/module/qa/verdict/verdict.py#L1) | +240 | −0 |
| [`src/hscaffold/module/.graphify/graph.svg`](../../../src/hscaffold/module/.graphify/graph.svg) | Modified | 🔄 generated | +52109 | −49647 |
| [`src/hscaffold/module/qa/.graphify/graph.svg`](../../../src/hscaffold/module/qa/.graphify/graph.svg) | Modified | 🔄 generated | +2601 | −16 |
| [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) | Modified | [7-8](../../../src/hscaffold/module/qa/README.md#L7), [16-17](../../../src/hscaffold/module/qa/README.md#L16), [21-25](../../../src/hscaffold/module/qa/README.md#L21), [32-33](../../../src/hscaffold/module/qa/README.md#L32), [43](../../../src/hscaffold/module/qa/README.md#L43), [47](../../../src/hscaffold/module/qa/README.md#L47), [49-50](../../../src/hscaffold/module/qa/README.md#L49), [52-60](../../../src/hscaffold/module/qa/README.md#L52), [62-64](../../../src/hscaffold/module/qa/README.md#L62), [90](../../../src/hscaffold/module/qa/README.md#L90), [102](../../../src/hscaffold/module/qa/README.md#L102), [108](../../../src/hscaffold/module/qa/README.md#L108), [116-199](../../../src/hscaffold/module/qa/README.md#L116), [204-206](../../../src/hscaffold/module/qa/README.md#L204), [212-216](../../../src/hscaffold/module/qa/README.md#L212) | +122 | −25 |
| [`src/hscaffold/module/qa/contract/__init__.py`](../../../src/hscaffold/module/qa/contract/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/contract/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/contract/contract.py`](../../../src/hscaffold/module/qa/contract/contract.py) | Added | [1-233](../../../src/hscaffold/module/qa/contract/contract.py#L1) | +233 | −0 |
| [`src/hscaffold/module/qa/contract/example/bug-report.json`](../../../src/hscaffold/module/qa/contract/example/bug-report.json) | Added | [1-37](../../../src/hscaffold/module/qa/contract/example/bug-report.json#L1) | +37 | −0 |
| [`src/hscaffold/module/qa/contract/example/persona.json`](../../../src/hscaffold/module/qa/contract/example/persona.json) | Added | [1-31](../../../src/hscaffold/module/qa/contract/example/persona.json#L1) | +31 | −0 |
| [`src/hscaffold/module/qa/contract/example/release-event.json`](../../../src/hscaffold/module/qa/contract/example/release-event.json) | Added | [1-6](../../../src/hscaffold/module/qa/contract/example/release-event.json#L1) | +6 | −0 |
| [`src/hscaffold/module/qa/contract/example/release-manifest.json`](../../../src/hscaffold/module/qa/contract/example/release-manifest.json) | Added | [1-11](../../../src/hscaffold/module/qa/contract/example/release-manifest.json#L1) | +11 | −0 |
| [`src/hscaffold/module/qa/contract/example/release-verdict.json`](../../../src/hscaffold/module/qa/contract/example/release-verdict.json) | Added | [1-13](../../../src/hscaffold/module/qa/contract/example/release-verdict.json#L1) | +13 | −0 |
| [`src/hscaffold/module/qa/contract/example/scenario.json`](../../../src/hscaffold/module/qa/contract/example/scenario.json) | Added | [1-33](../../../src/hscaffold/module/qa/contract/example/scenario.json#L1) | +33 | −0 |
| [`src/hscaffold/module/qa/contract/example/verdict.json`](../../../src/hscaffold/module/qa/contract/example/verdict.json) | Added | [1-35](../../../src/hscaffold/module/qa/contract/example/verdict.json#L1) | +35 | −0 |
| [`src/hscaffold/module/qa/contract/schema/bug-report.json`](../../../src/hscaffold/module/qa/contract/schema/bug-report.json) | Added | [1-279](../../../src/hscaffold/module/qa/contract/schema/bug-report.json#L1) | +279 | −0 |
| [`src/hscaffold/module/qa/contract/schema/persona.json`](../../../src/hscaffold/module/qa/contract/schema/persona.json) | Added | [1-196](../../../src/hscaffold/module/qa/contract/schema/persona.json#L1) | +196 | −0 |
| [`src/hscaffold/module/qa/contract/schema/release-event.json`](../../../src/hscaffold/module/qa/contract/schema/release-event.json) | Added | [1-37](../../../src/hscaffold/module/qa/contract/schema/release-event.json#L1) | +37 | −0 |
| [`src/hscaffold/module/qa/contract/schema/release-manifest.json`](../../../src/hscaffold/module/qa/contract/schema/release-manifest.json) | Added | [1-56](../../../src/hscaffold/module/qa/contract/schema/release-manifest.json#L1) | +56 | −0 |
| [`src/hscaffold/module/qa/contract/schema/release-verdict.json`](../../../src/hscaffold/module/qa/contract/schema/release-verdict.json) | Added | [1-127](../../../src/hscaffold/module/qa/contract/schema/release-verdict.json#L1) | +127 | −0 |
| [`src/hscaffold/module/qa/contract/schema/scenario.json`](../../../src/hscaffold/module/qa/contract/schema/scenario.json) | Added | [1-266](../../../src/hscaffold/module/qa/contract/schema/scenario.json#L1) | +266 | −0 |
| [`src/hscaffold/module/qa/contract/schema/verdict.json`](../../../src/hscaffold/module/qa/contract/schema/verdict.json) | Added | [1-271](../../../src/hscaffold/module/qa/contract/schema/verdict.json#L1) | +271 | −0 |
| [`src/hscaffold/module/qa/exception/__init__.py`](../../../src/hscaffold/module/qa/exception/__init__.py) | Added | [1-9](../../../src/hscaffold/module/qa/exception/__init__.py#L1) | +9 | −0 |
| [`src/hscaffold/module/qa/exception/qa_errors.py`](../../../src/hscaffold/module/qa/exception/qa_errors.py) | Added | [1-38](../../../src/hscaffold/module/qa/exception/qa_errors.py#L1) | +38 | −0 |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Modified | [41-42](../../../tests/contract/README.md#L41), [97-102](../../../tests/contract/README.md#L97), [179-186](../../../tests/contract/README.md#L179), [613-645](../../../tests/contract/README.md#L613), [776](../../../tests/contract/README.md#L776), [884-889](../../../tests/contract/README.md#L884), [948-951](../../../tests/contract/README.md#L948), [997-1003](../../../tests/contract/README.md#L997) | +67 | −1 |
| [`tests/contract/qa/checker.py`](../../../tests/contract/qa/checker.py) | Added | [1-222](../../../tests/contract/qa/checker.py#L1) | +222 | −0 |
| [`tests/contract/qa/test_checker.py`](../../../tests/contract/qa/test_checker.py) | Added | [1-146](../../../tests/contract/qa/test_checker.py#L1) | +146 | −0 |
| [`tests/contract/qa/test_example.py`](../../../tests/contract/qa/test_example.py) | Added | [1-69](../../../tests/contract/qa/test_example.py#L1) | +69 | −0 |
| [`tests/contract/qa/test_failures.py`](../../../tests/contract/qa/test_failures.py) | Added | [1-93](../../../tests/contract/qa/test_failures.py#L1) | +93 | −0 |
| [`tests/contract/qa/test_schema.py`](../../../tests/contract/qa/test_schema.py) | Added | [1-68](../../../tests/contract/qa/test_schema.py#L1) | +68 | −0 |
| [`tests/model/module/qa/bug/occurrence/test_occurrence.py`](../../../tests/model/module/qa/bug/occurrence/test_occurrence.py) | Added | [1-106](../../../tests/model/module/qa/bug/occurrence/test_occurrence.py#L1) | +106 | −0 |
| [`tests/model/module/qa/bug/test_bug.py`](../../../tests/model/module/qa/bug/test_bug.py) | Added | [1-257](../../../tests/model/module/qa/bug/test_bug.py#L1) | +257 | −0 |
| [`tests/model/module/qa/bug/test_credential.py`](../../../tests/model/module/qa/bug/test_credential.py) | Added | [1-86](../../../tests/model/module/qa/bug/test_credential.py#L1) | +86 | −0 |
| [`tests/model/module/qa/bug/test_enums.py`](../../../tests/model/module/qa/bug/test_enums.py) | Added | [1-49](../../../tests/model/module/qa/bug/test_enums.py#L1) | +49 | −0 |
| [`tests/model/module/qa/bug/test_rule.py`](../../../tests/model/module/qa/bug/test_rule.py) | Added | [1-153](../../../tests/model/module/qa/bug/test_rule.py#L1) | +153 | −0 |
| [`tests/model/module/qa/persona/device/test_device.py`](../../../tests/model/module/qa/persona/device/test_device.py) | Added | [1-103](../../../tests/model/module/qa/persona/device/test_device.py#L1) | +103 | −0 |
| [`tests/model/module/qa/persona/test_enums.py`](../../../tests/model/module/qa/persona/test_enums.py) | Added | [1-41](../../../tests/model/module/qa/persona/test_enums.py#L1) | +41 | −0 |
| [`tests/model/module/qa/persona/test_persona.py`](../../../tests/model/module/qa/persona/test_persona.py) | Added | [1-254](../../../tests/model/module/qa/persona/test_persona.py#L1) | +254 | −0 |
| [`tests/model/module/qa/release/event/test_event.py`](../../../tests/model/module/qa/release/event/test_event.py) | Added | [1-159](../../../tests/model/module/qa/release/event/test_event.py#L1) | +159 | −0 |
| [`tests/model/module/qa/release/manifest/test_manifest.py`](../../../tests/model/module/qa/release/manifest/test_manifest.py) | Added | [1-197](../../../tests/model/module/qa/release/manifest/test_manifest.py#L1) | +197 | −0 |
| [`tests/model/module/qa/release/verdict/test_verdict.py`](../../../tests/model/module/qa/release/verdict/test_verdict.py) | Added | [1-197](../../../tests/model/module/qa/release/verdict/test_verdict.py#L1) | +197 | −0 |
| [`tests/model/module/qa/scenario/ambiguity/test_ambiguity.py`](../../../tests/model/module/qa/scenario/ambiguity/test_ambiguity.py) | Added | [1-126](../../../tests/model/module/qa/scenario/ambiguity/test_ambiguity.py#L1) | +126 | −0 |
| [`tests/model/module/qa/scenario/test_citation.py`](../../../tests/model/module/qa/scenario/test_citation.py) | Added | [1-108](../../../tests/model/module/qa/scenario/test_citation.py#L1) | +108 | −0 |
| [`tests/model/module/qa/scenario/test_enums.py`](../../../tests/model/module/qa/scenario/test_enums.py) | Added | [1-57](../../../tests/model/module/qa/scenario/test_enums.py#L1) | +57 | −0 |
| [`tests/model/module/qa/scenario/test_scenario.py`](../../../tests/model/module/qa/scenario/test_scenario.py) | Added | [1-310](../../../tests/model/module/qa/scenario/test_scenario.py#L1) | +310 | −0 |
| [`tests/model/module/qa/test_enums.py`](../../../tests/model/module/qa/test_enums.py) | Added | [1-60](../../../tests/model/module/qa/test_enums.py#L1) | +60 | −0 |
| [`tests/model/module/qa/test_model.py`](../../../tests/model/module/qa/test_model.py) | Added | [1-69](../../../tests/model/module/qa/test_model.py#L1) | +69 | −0 |
| [`tests/model/module/qa/verdict/coverage/test_coverage.py`](../../../tests/model/module/qa/verdict/coverage/test_coverage.py) | Added | [1-106](../../../tests/model/module/qa/verdict/coverage/test_coverage.py#L1) | +106 | −0 |
| [`tests/model/module/qa/verdict/result/test_result.py`](../../../tests/model/module/qa/verdict/result/test_result.py) | Added | [1-151](../../../tests/model/module/qa/verdict/result/test_result.py#L1) | +151 | −0 |
| [`tests/model/module/qa/verdict/test_enums.py`](../../../tests/model/module/qa/verdict/test_enums.py) | Added | [1-26](../../../tests/model/module/qa/verdict/test_enums.py#L1) | +26 | −0 |
| [`tests/model/module/qa/verdict/test_model.py`](../../../tests/model/module/qa/verdict/test_model.py) | Added | [1-207](../../../tests/model/module/qa/verdict/test_model.py#L1) | +207 | −0 |
| [`tests/model/module/qa/verdict/test_verdict.py`](../../../tests/model/module/qa/verdict/test_verdict.py) | Added | [1-258](../../../tests/model/module/qa/verdict/test_verdict.py#L1) | +258 | −0 |
| [`tests/module/qa/contract/test_contract.py`](../../../tests/module/qa/contract/test_contract.py) | Added | [1-187](../../../tests/module/qa/contract/test_contract.py#L1) | +187 | −0 |
| [`tests/module/qa/contract/test_read.py`](../../../tests/module/qa/contract/test_read.py) | Added | [1-139](../../../tests/module/qa/contract/test_read.py#L1) | +139 | −0 |
| [`tests/module/qa/exception/test_qa_errors.py`](../../../tests/module/qa/exception/test_qa_errors.py) | Added | [1-37](../../../tests/module/qa/exception/test_qa_errors.py#L1) | +37 | −0 |
| **114 files** | | | **+438574** | **−372695** |
<!-- /changes -->

- [`src/hscaffold/model/module/qa/`](../../../src/hscaffold/model/module/qa/README.md): the models, their enums and their `SE` exceptions, one folder per entity, and a README with the refusal table.
- [`src/hscaffold/module/qa/contract/`](../../../src/hscaffold/module/qa/contract/contract.py): the loader, the seven schemas and the seven examples.
- [`src/hscaffold/module/qa/exception/qa_errors.py`](../../../src/hscaffold/module/qa/exception/qa_errors.py): the unreadable and invalid contract errors.
- [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md): the contracts, an example and the Proposed test-environment contract.
- [`tests/contract/qa/`](../../../tests/contract/qa/checker.py) and [`tests/contract/README.md`](../../../tests/contract/README.md): the schema checker and the tests of schemas, examples and broken copies.
- [`tests/model/module/qa/`](../../../tests/model/module/qa/test_model.py) and [`tests/module/qa/`](../../../tests/module/qa/contract/test_contract.py): the six model tests of each model and the loader tests.
- The `.graphify/graph.svg` files are redrawn for the folders touched (TKT-29).

## 🧪 How to test it

```bash
uv run pytest tests/model/module/qa tests/module/qa tests/contract/qa -n 2
uv run pytest tests/convention -n 2
uv run ruff check src tests && uv run mypy src tests
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 16970 passed, 21 skipped.
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt): clean.
- [Merged onto develop](tests-evidences/onto-develop.txt), [ticket refs](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [start rule](tests-evidences/structure-with-open-tickets.txt), [planner facts](tests-evidences/planner-facts.md) and the [verdict](tests-evidences/verdict.json).

## 🧐 Assumptions accepted

- The models live in `src/hscaffold/model/module/qa/`, not the `model/qa/` of the roadmap row (D54, repository layout).
- The fields of the release manifest, event and verdict are defined in the plan, as they have no entity page. The feature request is left out.
- No jsonschema dependency: `SchemaChecker` supports the keywords the schemas use.
- The examples ship as JSON, valid YAML, because YAML stays in `conf/`. `FleetContract` reads both.
- Spec IDs use a wider fleet pattern, and an unknown ID is refused only with the known-ids context (T8.02 and T8.03 give it).
- The fingerprint is joined with a dash and only its form and kind prefix are checked. T8.06 computes it.
- The scenario clock is optional but never naive, and `retired` is a persona status.
- Coverage is an object, an S1 in counts is an open S1, and a degraded run with every persona usable may be pass-with-findings.
- The 25-word limit and the credential patterns are model constants.
- The test-environment contract is documented only, with engine-only callers, for T8.04 to settle.
- Worker assumptions K01 to K22 (test data shapes, kebab-case error locations, helpers inlined, messages that never quote a value, README wording).

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/model/README.md`](../../../src/hscaffold/model/README.md) | The Overview table and the Structure tree still omit `module/qa/`. Add it with a link to its README. |
| [`tests/model/module/qa/verdict/test_verdict.py`](../../../tests/model/module/qa/verdict/test_verdict.py) | Two tests check the same missing run-key behaviour. Keep one. |
| [`tests/model/module/qa/bug/test_bug.py`](../../../tests/model/module/qa/bug/test_bug.py), [`test_rule.py`](../../../tests/model/module/qa/bug/test_rule.py), [`test_credential.py`](../../../tests/model/module/qa/bug/test_credential.py) | Move them to `tests/model/module/qa/bug/bug/` with one shared `helpers.py`. |
| [`src/hscaffold/model/module/qa/bug/bug.py`](../../../src/hscaffold/model/module/qa/bug/bug.py) | `PREFIXES` is a dict keyed by `FindingKind`; it could become a match/case. Acceptable as it is. |
