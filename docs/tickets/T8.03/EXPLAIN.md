# 🎫 T8.03: Scenarios of a release

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- From a release manifest and the previous one, it works out the delta of delivered items: added, changed, unchanged and not yet delivered.
- For each item to compile, an agent that sees only the specification text and the personas answers with positive scenarios, and negative ones where a rule forbids.
- Every scenario is checked (it must cite its specification, and a `then` with no citation is refused), retried up to three times, then written as a YAML file, byte for byte the same on a second run.
- An ambiguous item gives an ambiguity finding and its scenarios stay draft. An item the manifest does not list gets no call, no file and no finding.

## 🏗️ How it works

1. **Factory:** [`ScenarioCompileRunFactory.create`](../../../src/hscaffold/module/qa/scenario/run/factory/factory.py#L74) builds the one run, as [`ScenarioCompileRun`](../../../src/hscaffold/module/qa/scenario/run/run.py#L40) is an `AsyncRunnable`.
2. **Read the inputs:** [`initialize`](../../../src/hscaffold/module/qa/scenario/run/run.py#L254) reads the specification IDs with [`SpecSource`](../../../src/hscaffold/module/qa/scenario/source/source.py#L14), the manifests with [`_manifest`](../../../src/hscaffold/module/qa/scenario/run/run.py#L128), and the personas with [`ScenarioPersonas.read`](../../../src/hscaffold/module/qa/scenario/persona/persona.py#L64).
3. **Delta:** [`ReleaseDeltaBuilder.build`](../../../src/hscaffold/module/qa/scenario/delta/delta.py#L66) compares the texts of the two releases, line endings normalised by [`_normalise`](../../../src/hscaffold/module/qa/scenario/delta/delta.py#L35), and gives a [`ReleaseDelta`](../../../src/hscaffold/model/module/qa/release/delta/delta.py#L22) whose `to_compile` ([line 46](../../../src/hscaffold/model/module/qa/release/delta/delta.py#L46)) is what the agent is asked about.
4. **Fan out:** [`run`](../../../src/hscaffold/module/qa/scenario/run/run.py#L274) starts [`_compile_item`](../../../src/hscaffold/module/qa/scenario/run/run.py#L221) for each ID with `asyncio.gather` under a semaphore of `max_agents`.
5. **Ask the agent:** [`ScenarioCompilerAgent.ask`](../../../src/hscaffold/module/qa/scenario/agent/agent.py#L171) builds the prompt ([`prompt`](../../../src/hscaffold/module/qa/scenario/agent/agent.py#L80), from the template [`scenario-compiler.md`](../../../src/hscaffold/conf/templates/qa/scenario-compiler.md), personas sorted), runs the AI tool, and parses the result into a [`ScenarioAnswer`](../../../src/hscaffold/model/module/qa/scenario/answer/answer.py#L22) ([`answer`](../../../src/hscaffold/module/qa/scenario/agent/agent.py#L146)).
6. **Build and check:** [`_mappings`](../../../src/hscaffold/module/qa/scenario/run/run.py#L149) sets the ID, release and draft status the engine owns; [`ScenarioCheck.check`](../../../src/hscaffold/module/qa/scenario/check/check.py#L58) refuses a scenario with an uncited `then`. A refusal or a failed agent run is retried, then the item is compile-failed.
7. **Write:** after all items finish, the valid scenarios are sorted by ID and written by [`ScenarioStore.write`](../../../src/hscaffold/module/qa/scenario/store/store.py#L83), which leaves a file unchanged when its bytes are equal.
8. **Report:** [`ScenarioCompilation`](../../../src/hscaffold/model/module/qa/scenario/compilation/compilation.py#L25) records written, kept ([`_kept`](../../../src/hscaffold/module/qa/scenario/run/run.py#L204)), failed, not-yet-delivered and findings; if [`failure_pct`](../../../src/hscaffold/model/module/qa/scenario/compilation/compilation.py#L87) passes the limit, [`SEScenarioCompileFailed`](../../../src/hscaffold/module/qa/scenario/exception/scenario_errors.py#L34) is raised.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [64-66](../../../src/hscaffold/conf/README.md#L64), [135](../../../src/hscaffold/conf/README.md#L135), [235](../../../src/hscaffold/conf/README.md#L235) | +5 | −0 |
| [`src/hscaffold/conf/templates/qa/scenario-compiler.md`](../../../src/hscaffold/conf/templates/qa/scenario-compiler.md) | Added | [1-35](../../../src/hscaffold/conf/templates/qa/scenario-compiler.md#L1) | +35 | −0 |
| [`src/hscaffold/model/module/qa/.graphify/graph.svg`](../../../src/hscaffold/model/module/qa/.graphify/graph.svg) | Modified | 🔄 generated | +14641 | −10180 |
| [`src/hscaffold/model/module/qa/README.md`](../../../src/hscaffold/model/module/qa/README.md) | Modified | [22-25](../../../src/hscaffold/model/module/qa/README.md#L22), [47](../../../src/hscaffold/model/module/qa/README.md#L47), [50](../../../src/hscaffold/model/module/qa/README.md#L50), [91-95](../../../src/hscaffold/model/module/qa/README.md#L91), [130-139](../../../src/hscaffold/model/module/qa/README.md#L130), [158-160](../../../src/hscaffold/model/module/qa/README.md#L158), [229-249](../../../src/hscaffold/model/module/qa/README.md#L229), [266-268](../../../src/hscaffold/model/module/qa/README.md#L266), [283-286](../../../src/hscaffold/model/module/qa/README.md#L283), [289-290](../../../src/hscaffold/model/module/qa/README.md#L289), [306-308](../../../src/hscaffold/model/module/qa/README.md#L306), [312-313](../../../src/hscaffold/model/module/qa/README.md#L312) | +59 | −9 |
| [`src/hscaffold/model/module/qa/release/delta/__init__.py`](../../../src/hscaffold/model/module/qa/release/delta/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/release/delta/delta.py`](../../../src/hscaffold/model/module/qa/release/delta/delta.py) | Added | [1-205](../../../src/hscaffold/model/module/qa/release/delta/delta.py#L1) | +205 | −0 |
| [`src/hscaffold/model/module/qa/release/delta/exception/__init__.py`](../../../src/hscaffold/model/module/qa/release/delta/exception/__init__.py) | Added | [1-23](../../../src/hscaffold/model/module/qa/release/delta/exception/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/qa/release/delta/exception/release_delta_exceptions.py`](../../../src/hscaffold/model/module/qa/release/delta/exception/release_delta_exceptions.py) | Added | [1-35](../../../src/hscaffold/model/module/qa/release/delta/exception/release_delta_exceptions.py#L1) | +35 | −0 |
| [`src/hscaffold/model/module/qa/scenario/answer/__init__.py`](../../../src/hscaffold/model/module/qa/scenario/answer/__init__.py) | Added | [1](../../../src/hscaffold/model/module/qa/scenario/answer/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/qa/scenario/answer/answer.py`](../../../src/hscaffold/model/module/qa/scenario/answer/answer.py) | Added | [1-98](../../../src/hscaffold/model/module/qa/scenario/answer/answer.py#L1) | +98 | −0 |
| [`src/hscaffold/model/module/qa/scenario/answer/exception/__init__.py`](../../../src/hscaffold/model/module/qa/scenario/answer/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/qa/scenario/answer/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/qa/scenario/answer/exception/scenario_answer_exceptions.py`](../../../src/hscaffold/model/module/qa/scenario/answer/exception/scenario_answer_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/qa/scenario/answer/exception/scenario_answer_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/qa/scenario/answer/rule/__init__.py`](../../../src/hscaffold/model/module/qa/scenario/answer/rule/__init__.py) | Added | [1](../../../src/hscaffold/model/module/qa/scenario/answer/rule/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/qa/scenario/answer/rule/exception/__init__.py`](../../../src/hscaffold/model/module/qa/scenario/answer/rule/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/qa/scenario/answer/rule/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/qa/scenario/answer/rule/exception/scenario_rule_answer_exceptions.py`](../../../src/hscaffold/model/module/qa/scenario/answer/rule/exception/scenario_rule_answer_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/module/qa/scenario/answer/rule/exception/scenario_rule_answer_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/qa/scenario/answer/rule/rule.py`](../../../src/hscaffold/model/module/qa/scenario/answer/rule/rule.py) | Added | [1-150](../../../src/hscaffold/model/module/qa/scenario/answer/rule/rule.py#L1) | +150 | −0 |
| [`src/hscaffold/model/module/qa/scenario/compilation/__init__.py`](../../../src/hscaffold/model/module/qa/scenario/compilation/__init__.py) | Added | [1](../../../src/hscaffold/model/module/qa/scenario/compilation/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/qa/scenario/compilation/compilation.py`](../../../src/hscaffold/model/module/qa/scenario/compilation/compilation.py) | Added | [1-259](../../../src/hscaffold/model/module/qa/scenario/compilation/compilation.py#L1) | +259 | −0 |
| [`src/hscaffold/model/module/qa/scenario/compilation/exception/__init__.py`](../../../src/hscaffold/model/module/qa/scenario/compilation/exception/__init__.py) | Added | [1-25](../../../src/hscaffold/model/module/qa/scenario/compilation/exception/__init__.py#L1) | +25 | −0 |
| [`src/hscaffold/model/module/qa/scenario/compilation/exception/scenario_compilation_exceptions.py`](../../../src/hscaffold/model/module/qa/scenario/compilation/exception/scenario_compilation_exceptions.py) | Added | [1-39](../../../src/hscaffold/model/module/qa/scenario/compilation/exception/scenario_compilation_exceptions.py#L1) | +39 | −0 |
| [`src/hscaffold/model/module/qa/scenario/finding/__init__.py`](../../../src/hscaffold/model/module/qa/scenario/finding/__init__.py) | Added | [1](../../../src/hscaffold/model/module/qa/scenario/finding/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/qa/scenario/finding/exception/__init__.py`](../../../src/hscaffold/model/module/qa/scenario/finding/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/qa/scenario/finding/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/qa/scenario/finding/exception/scenario_finding_exceptions.py`](../../../src/hscaffold/model/module/qa/scenario/finding/exception/scenario_finding_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/qa/scenario/finding/exception/scenario_finding_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/qa/scenario/finding/finding.py`](../../../src/hscaffold/model/module/qa/scenario/finding/finding.py) | Added | [1-113](../../../src/hscaffold/model/module/qa/scenario/finding/finding.py#L1) | +113 | −0 |
| [`src/hscaffold/module/qa/.graphify/graph.svg`](../../../src/hscaffold/module/qa/.graphify/graph.svg) | Modified | 🔄 generated | +8327 | −3979 |
| [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) | Modified | [8](../../../src/hscaffold/module/qa/README.md#L8), [16-18](../../../src/hscaffold/module/qa/README.md#L16), [23](../../../src/hscaffold/module/qa/README.md#L23), [26-30](../../../src/hscaffold/module/qa/README.md#L26), [39](../../../src/hscaffold/module/qa/README.md#L39), [56-57](../../../src/hscaffold/module/qa/README.md#L56), [64](../../../src/hscaffold/module/qa/README.md#L64), [117-118](../../../src/hscaffold/module/qa/README.md#L117), [248-332](../../../src/hscaffold/module/qa/README.md#L248), [371-375](../../../src/hscaffold/module/qa/README.md#L371), [396-404](../../../src/hscaffold/module/qa/README.md#L396) | +115 | −14 |
| [`src/hscaffold/module/qa/scenario/__init__.py`](../../../src/hscaffold/module/qa/scenario/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/scenario/agent/__init__.py`](../../../src/hscaffold/module/qa/scenario/agent/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/scenario/agent/agent.py`](../../../src/hscaffold/module/qa/scenario/agent/agent.py) | Added | [1-210](../../../src/hscaffold/module/qa/scenario/agent/agent.py#L1) | +210 | −0 |
| [`src/hscaffold/module/qa/scenario/check/__init__.py`](../../../src/hscaffold/module/qa/scenario/check/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/scenario/check/check.py`](../../../src/hscaffold/module/qa/scenario/check/check.py) | Added | [1-96](../../../src/hscaffold/module/qa/scenario/check/check.py#L1) | +96 | −0 |
| [`src/hscaffold/module/qa/scenario/delta/__init__.py`](../../../src/hscaffold/module/qa/scenario/delta/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/scenario/delta/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/scenario/delta/delta.py`](../../../src/hscaffold/module/qa/scenario/delta/delta.py) | Added | [1-117](../../../src/hscaffold/module/qa/scenario/delta/delta.py#L1) | +117 | −0 |
| [`src/hscaffold/module/qa/scenario/exception/__init__.py`](../../../src/hscaffold/module/qa/scenario/exception/__init__.py) | Added | [1-23](../../../src/hscaffold/module/qa/scenario/exception/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/module/qa/scenario/exception/scenario_errors.py`](../../../src/hscaffold/module/qa/scenario/exception/scenario_errors.py) | Added | [1-91](../../../src/hscaffold/module/qa/scenario/exception/scenario_errors.py#L1) | +91 | −0 |
| [`src/hscaffold/module/qa/scenario/persona/__init__.py`](../../../src/hscaffold/module/qa/scenario/persona/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/scenario/persona/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/scenario/persona/persona.py`](../../../src/hscaffold/module/qa/scenario/persona/persona.py) | Added | [1-97](../../../src/hscaffold/module/qa/scenario/persona/persona.py#L1) | +97 | −0 |
| [`src/hscaffold/module/qa/scenario/run/__init__.py`](../../../src/hscaffold/module/qa/scenario/run/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/scenario/run/factory/__init__.py`](../../../src/hscaffold/module/qa/scenario/run/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/scenario/run/factory/factory.py`](../../../src/hscaffold/module/qa/scenario/run/factory/factory.py) | Added | [1-91](../../../src/hscaffold/module/qa/scenario/run/factory/factory.py#L1) | +91 | −0 |
| [`src/hscaffold/module/qa/scenario/run/run.py`](../../../src/hscaffold/module/qa/scenario/run/run.py) | Added | [1-328](../../../src/hscaffold/module/qa/scenario/run/run.py#L1) | +328 | −0 |
| [`src/hscaffold/module/qa/scenario/source/__init__.py`](../../../src/hscaffold/module/qa/scenario/source/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/scenario/source/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/scenario/source/source.py`](../../../src/hscaffold/module/qa/scenario/source/source.py) | Added | [1-110](../../../src/hscaffold/module/qa/scenario/source/source.py#L1) | +110 | −0 |
| [`src/hscaffold/module/qa/scenario/store/__init__.py`](../../../src/hscaffold/module/qa/scenario/store/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/scenario/store/store.py`](../../../src/hscaffold/module/qa/scenario/store/store.py) | Added | [1-133](../../../src/hscaffold/module/qa/scenario/store/store.py#L1) | +133 | −0 |
| [`tests/model/module/qa/release/delta/test_delta.py`](../../../tests/model/module/qa/release/delta/test_delta.py) | Added | [1-169](../../../tests/model/module/qa/release/delta/test_delta.py#L1) | +169 | −0 |
| [`tests/model/module/qa/scenario/answer/rule/test_rule.py`](../../../tests/model/module/qa/scenario/answer/rule/test_rule.py) | Added | [1-132](../../../tests/model/module/qa/scenario/answer/rule/test_rule.py#L1) | +132 | −0 |
| [`tests/model/module/qa/scenario/answer/test_answer.py`](../../../tests/model/module/qa/scenario/answer/test_answer.py) | Added | [1-141](../../../tests/model/module/qa/scenario/answer/test_answer.py#L1) | +141 | −0 |
| [`tests/model/module/qa/scenario/compilation/test_compilation.py`](../../../tests/model/module/qa/scenario/compilation/test_compilation.py) | Added | [1-171](../../../tests/model/module/qa/scenario/compilation/test_compilation.py#L1) | +171 | −0 |
| [`tests/model/module/qa/scenario/finding/test_finding.py`](../../../tests/model/module/qa/scenario/finding/test_finding.py) | Added | [1-112](../../../tests/model/module/qa/scenario/finding/test_finding.py#L1) | +112 | −0 |
| [`tests/module/qa/scenario/agent/stand_in_adapter.py`](../../../tests/module/qa/scenario/agent/stand_in_adapter.py) | Added | [1-21](../../../tests/module/qa/scenario/agent/stand_in_adapter.py#L1) | +21 | −0 |
| [`tests/module/qa/scenario/agent/test_agent.py`](../../../tests/module/qa/scenario/agent/test_agent.py) | Added | [1-159](../../../tests/module/qa/scenario/agent/test_agent.py#L1) | +159 | −0 |
| [`tests/module/qa/scenario/check/test_check.py`](../../../tests/module/qa/scenario/check/test_check.py) | Added | [1-63](../../../tests/module/qa/scenario/check/test_check.py#L1) | +63 | −0 |
| [`tests/module/qa/scenario/delta/test_delta.py`](../../../tests/module/qa/scenario/delta/test_delta.py) | Added | [1-128](../../../tests/module/qa/scenario/delta/test_delta.py#L1) | +128 | −0 |
| [`tests/module/qa/scenario/exception/test_scenario_errors.py`](../../../tests/module/qa/scenario/exception/test_scenario_errors.py) | Added | [1-65](../../../tests/module/qa/scenario/exception/test_scenario_errors.py#L1) | +65 | −0 |
| [`tests/module/qa/scenario/persona/test_persona.py`](../../../tests/module/qa/scenario/persona/test_persona.py) | Added | [1-71](../../../tests/module/qa/scenario/persona/test_persona.py#L1) | +71 | −0 |
| [`tests/module/qa/scenario/run/factory/test_factory.py`](../../../tests/module/qa/scenario/run/factory/test_factory.py) | Added | [1-45](../../../tests/module/qa/scenario/run/factory/test_factory.py#L1) | +45 | −0 |
| [`tests/module/qa/scenario/run/run/conftest.py`](../../../tests/module/qa/scenario/run/run/conftest.py) | Added | [1-13](../../../tests/module/qa/scenario/run/run/conftest.py#L1) | +13 | −0 |
| [`tests/module/qa/scenario/run/run/helpers.py`](../../../tests/module/qa/scenario/run/run/helpers.py) | Added | [1-161](../../../tests/module/qa/scenario/run/run/helpers.py#L1) | +161 | −0 |
| [`tests/module/qa/scenario/run/run/test_answer.py`](../../../tests/module/qa/scenario/run/run/test_answer.py) | Added | [1-119](../../../tests/module/qa/scenario/run/run/test_answer.py#L1) | +119 | −0 |
| [`tests/module/qa/scenario/run/run/test_coverage.py`](../../../tests/module/qa/scenario/run/run/test_coverage.py) | Added | [1-85](../../../tests/module/qa/scenario/run/run/test_coverage.py#L1) | +85 | −0 |
| [`tests/module/qa/scenario/run/run/test_determinism.py`](../../../tests/module/qa/scenario/run/run/test_determinism.py) | Added | [1-53](../../../tests/module/qa/scenario/run/run/test_determinism.py#L1) | +53 | −0 |
| [`tests/module/qa/scenario/run/run/test_refusal.py`](../../../tests/module/qa/scenario/run/run/test_refusal.py) | Added | [1-117](../../../tests/module/qa/scenario/run/run/test_refusal.py#L1) | +117 | −0 |
| [`tests/module/qa/scenario/run/stand_in_agent.py`](../../../tests/module/qa/scenario/run/stand_in_agent.py) | Added | [1-60](../../../tests/module/qa/scenario/run/stand_in_agent.py#L1) | +60 | −0 |
| [`tests/module/qa/scenario/source/test_source.py`](../../../tests/module/qa/scenario/source/test_source.py) | Added | [1-79](../../../tests/module/qa/scenario/source/test_source.py#L1) | +79 | −0 |
| [`tests/module/qa/scenario/store/test_store.py`](../../../tests/module/qa/scenario/store/test_store.py) | Added | [1-114](../../../tests/module/qa/scenario/store/test_store.py#L1) | +114 | −0 |
| **66 files** | | | **+27636** | **−14182** |
<!-- /changes -->

- [`src/hscaffold/model/module/qa/release/delta/delta.py`](../../../src/hscaffold/model/module/qa/release/delta/delta.py), [`scenario/answer/`](../../../src/hscaffold/model/module/qa/scenario/answer/answer.py), [`rule.py`](../../../src/hscaffold/model/module/qa/scenario/answer/rule/rule.py), [`compilation.py`](../../../src/hscaffold/model/module/qa/scenario/compilation/compilation.py), [`finding.py`](../../../src/hscaffold/model/module/qa/scenario/finding/finding.py): the new models, each field with its validator and its own exception, with the cross-field rules (no ID in two lists of the delta).
- [`src/hscaffold/module/qa/scenario/`](../../../src/hscaffold/module/qa/scenario/run/run.py): the source, personas, delta, agent, check, store, run and factory classes, and [`scenario_errors.py`](../../../src/hscaffold/module/qa/scenario/exception/scenario_errors.py#L11).
- [`scenario-compiler.md`](../../../src/hscaffold/conf/templates/qa/scenario-compiler.md#L19): the prompt, asking for every field the engine does not set (lines 19-22).
- The READMEs ([`conf`](../../../src/hscaffold/conf/README.md), [`model/module/qa`](../../../src/hscaffold/model/module/qa/README.md), [`module/qa`](../../../src/hscaffold/module/qa/README.md)) and the graphify graphs: documentation of the new folders.
- [`tests/model/module/qa/`](../../../tests/model/module/qa/scenario/answer/test_answer.py) and [`tests/module/qa/scenario/`](../../../tests/module/qa/scenario/run/run/test_coverage.py): the tests, with a [stand-in agent](../../../tests/module/qa/scenario/run/stand_in_agent.py) and a [recording adapter](../../../tests/module/qa/scenario/agent/stand_in_adapter.py).

## 🧪 How to test it

```bash
uv run pytest tests/module/qa/scenario tests/model/module/qa -n 2
uv run pytest tests/convention -n 2
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 23327 passed, 30 skipped.
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt): clean.
- [verdict](tests-evidences/verdict.json): passed. [onto develop](tests-evidences/onto-develop.txt), [ticket refs](tests-evidences/ticket-refs.txt) and [plan view](tests-evidences/plan-view.txt) also pass.

## 🧐 Assumptions accepted

- The command name `hscaffold qa scenarios --release <id>`, the `qa.*` configuration keys and the file paths are marked Proposed in UC-F8-02. Accepted as proposed, not settled (TKT-8).

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) | The T8.03 row says "Built, its tests and the command to come", but the tests ship here: say "Built, the command to come". Step 2 says the agent sees "the personas that cite it", but `ScenarioPersonas.for_item` offers every persona when none cites the item: say so. |
| [`run.py`](../../../src/hscaffold/module/qa/scenario/run/run.py) | One agent call per specification item, while the use case says one per rule: recorded as [D1](IMPLEMENTATION.md#d1); also note it in PROGRESS.md. |
| [`run.py`](../../../src/hscaffold/module/qa/scenario/run/run.py), [`store.py`](../../../src/hscaffold/module/qa/scenario/store/store.py) | A second compile giving fewer scenarios for an item leaves the earlier `SC-<release>-<id>-NN.yaml` files. Consider removing a changed item's stale files of the current release before writing. |
| [`run.py`](../../../src/hscaffold/module/qa/scenario/run/run.py#L204) | `_kept` reads the previous release with the current `known_ids`: a previous scenario citing an ID that no longer exists raises `SEQaContractInvalid` and stops the run. Read unchecked, or skip with a WARNING. |
| [`test_answer.py`](../../../tests/module/qa/scenario/run/run/test_answer.py) | The full-flow test finds the template's key list by matching "- Each scenario is a mapping"; a rewording gives a StopIteration. Compare with QaScenario's required fields instead. |
| [`run.py`](../../../src/hscaffold/module/qa/scenario/run/run.py#L149), [`scenario-compiler.md`](../../../src/hscaffold/conf/templates/qa/scenario-compiler.md#L21) | `rule-refs` is written by the agent and not checked against `rules[].rule`. `_mappings` could set or check it. |
