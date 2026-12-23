# 🎫 T1.05: AI coding tool adapter interface

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Gives every AI coding tool one abstract adapter, `AiToolAdapter`, that does the shared checks itself, so each tool's adapter only supplies the tool-specific parts.
- Refuses a scope the adapter does not declare, naming the scope and the supported ones, and never lets a repository-only kind reach the global scope.
- Reports what a tool lacks, with its replacement, and fails when a capability is neither implemented nor reported.
- Ships a contract suite that the adapters of T1.06 to T1.09 will run unchanged, proved by a fake adapter and two broken fakes.

## 🏗️ How it works

1. **Declare the data:** an adapter returns `ScopeSpec` objects. A global one that holds a repository-only kind (rule, hook, ci, skeleton) is refused when the model is built, in [`src/hscaffold/models/ai_adapters/scope_specs/scope_spec.py:116`](../../../src/hscaffold/models/ai_adapters/scope_specs/scope_spec.py#L116), from the set at [`scope_spec.py:33`](../../../src/hscaffold/models/ai_adapters/scope_specs/scope_spec.py#L33).
2. **Resolve a scope:** [`ai_tool_adapter.py:160`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L160) looks the scope up in `scopes()` and otherwise raises `SEAdapterScopeUnsupported` naming the supported scopes.
3. **Place a file:** [`ai_tool_adapter.py:185`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L185) resolves the scope, refuses a kind the scope does not hold, calls the adapter's `_target_path` and turns `\\` into `/` ([`ai_tool_adapter.py:207`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L207)).
4. **List files:** [`ai_tool_adapter.py:211`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L211) checks each `FileSpec` against the scope's kinds and refuses a repository-only file at the global scope (BR-F3-05). Nothing is written.
5. **Report gaps:** [`ai_tool_adapter.py:260`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L260) lists capabilities that are neither in `CAPABILITIES` nor in `lacks()` ([`ai_tool_adapter.py:253`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L253)), and warns for each.
6. **Check the tool:** [`ai_tool_adapter.py:275`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L275) answers `ToolAvailability(installed=False)` for a missing executable, with no exception.
7. **Build a headless command:** [`ai_tool_adapter.py:319`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L319) raises `SEAdapterHeadlessUnavailable` without headless mode or executable, otherwise asks `model_for_tier` ([`ai_tool_adapter.py:297`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L297)) and delegates to the adapter ([`ai_tool_adapter.py:346`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L346)).
8. **Run the contract:** [`tests/contracts/ai_adapters/conftest.py:22`](../../../tests/contracts/ai_adapters/conftest.py#L22) parametrises the suite over the fake and every adapter the registry finds under `ai-tool`; [`ai_adapter_contract.py:25`](../../../tests/contracts/ai_adapters/ai_adapter_contract.py#L25) holds the checks (scopes, [undeclared scope](../../../tests/contracts/ai_adapters/ai_adapter_contract.py#L80), [capabilities](../../../tests/contracts/ai_adapters/ai_adapter_contract.py#L127), [headless commands](../../../tests/contracts/ai_adapters/ai_adapter_contract.py#L145) against `sys.executable`).
9. **Prove it fails by name:** [`silent_ai_tool_adapter.py:11`](../../../tests/contracts/ai_adapters/fakes/silent_ai_tool_adapter.py#L11) hides a lack and [`project_only_ai_tool_adapter.py:12`](../../../tests/contracts/ai_adapters/fakes/project_only_ai_tool_adapter.py#L12) declares no global scope, over the fake at [`fake_ai_tool_adapter.py:24`](../../../tests/contracts/ai_adapters/fakes/fake_ai_tool_adapter.py#L24).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/adapters/ai/ai_tool_adapter.py`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py) | Added | [1-370](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L1) | +370 | −0 |
| [`src/hscaffold/models/agent_runs/__init__.py`](../../../src/hscaffold/models/agent_runs/__init__.py) | Added | [1](../../../src/hscaffold/models/agent_runs/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/agent_runs/enums.py`](../../../src/hscaffold/models/agent_runs/enums.py) | Added | [1-38](../../../src/hscaffold/models/agent_runs/enums.py#L1) | +38 | −0 |
| [`src/hscaffold/models/agent_runs/outputs/__init__.py`](../../../src/hscaffold/models/agent_runs/outputs/__init__.py) | Added | [1](../../../src/hscaffold/models/agent_runs/outputs/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/agent_runs/outputs/exceptions/__init__.py`](../../../src/hscaffold/models/agent_runs/outputs/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/agent_runs/outputs/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/agent_runs/outputs/exceptions/agent_output_exceptions.py`](../../../src/hscaffold/models/agent_runs/outputs/exceptions/agent_output_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/agent_runs/outputs/exceptions/agent_output_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/agent_runs/outputs/output.py`](../../../src/hscaffold/models/agent_runs/outputs/output.py) | Added | [1-114](../../../src/hscaffold/models/agent_runs/outputs/output.py#L1) | +114 | −0 |
| [`src/hscaffold/models/agent_runs/requests/__init__.py`](../../../src/hscaffold/models/agent_runs/requests/__init__.py) | Added | [1](../../../src/hscaffold/models/agent_runs/requests/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/agent_runs/requests/exceptions/__init__.py`](../../../src/hscaffold/models/agent_runs/requests/exceptions/__init__.py) | Added | [1-21](../../../src/hscaffold/models/agent_runs/requests/exceptions/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/models/agent_runs/requests/exceptions/agent_request_exceptions.py`](../../../src/hscaffold/models/agent_runs/requests/exceptions/agent_request_exceptions.py) | Added | [1-31](../../../src/hscaffold/models/agent_runs/requests/exceptions/agent_request_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/models/agent_runs/requests/request.py`](../../../src/hscaffold/models/agent_runs/requests/request.py) | Added | [1-187](../../../src/hscaffold/models/agent_runs/requests/request.py#L1) | +187 | −0 |
| [`src/hscaffold/models/ai_adapters/__init__.py`](../../../src/hscaffold/models/ai_adapters/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/ai_adapters/availabilities/__init__.py`](../../../src/hscaffold/models/ai_adapters/availabilities/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/ai_adapters/availabilities/availability.py`](../../../src/hscaffold/models/ai_adapters/availabilities/availability.py) | Added | [1-112](../../../src/hscaffold/models/ai_adapters/availabilities/availability.py#L1) | +112 | −0 |
| [`src/hscaffold/models/ai_adapters/availabilities/exceptions/__init__.py`](../../../src/hscaffold/models/ai_adapters/availabilities/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/ai_adapters/availabilities/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/ai_adapters/availabilities/exceptions/tool_availability_exceptions.py`](../../../src/hscaffold/models/ai_adapters/availabilities/exceptions/tool_availability_exceptions.py) | Added | [1-23](../../../src/hscaffold/models/ai_adapters/availabilities/exceptions/tool_availability_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/models/ai_adapters/descriptions/__init__.py`](../../../src/hscaffold/models/ai_adapters/descriptions/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/ai_adapters/descriptions/description.py`](../../../src/hscaffold/models/ai_adapters/descriptions/description.py) | Added | [1-157](../../../src/hscaffold/models/ai_adapters/descriptions/description.py#L1) | +157 | −0 |
| [`src/hscaffold/models/ai_adapters/descriptions/exceptions/__init__.py`](../../../src/hscaffold/models/ai_adapters/descriptions/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/ai_adapters/descriptions/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/ai_adapters/descriptions/exceptions/adapter_description_exceptions.py`](../../../src/hscaffold/models/ai_adapters/descriptions/exceptions/adapter_description_exceptions.py) | Added | [1-23](../../../src/hscaffold/models/ai_adapters/descriptions/exceptions/adapter_description_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/models/ai_adapters/enums.py`](../../../src/hscaffold/models/ai_adapters/enums.py) | Added | [1-60](../../../src/hscaffold/models/ai_adapters/enums.py#L1) | +60 | −0 |
| [`src/hscaffold/models/ai_adapters/exceptions/__init__.py`](../../../src/hscaffold/models/ai_adapters/exceptions/__init__.py) | Added | [1-19](../../../src/hscaffold/models/ai_adapters/exceptions/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/models/ai_adapters/exceptions/adapter_errors.py`](../../../src/hscaffold/models/ai_adapters/exceptions/adapter_errors.py) | Added | [1-59](../../../src/hscaffold/models/ai_adapters/exceptions/adapter_errors.py#L1) | +59 | −0 |
| [`src/hscaffold/models/ai_adapters/file_specs/__init__.py`](../../../src/hscaffold/models/ai_adapters/file_specs/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/ai_adapters/file_specs/exceptions/__init__.py`](../../../src/hscaffold/models/ai_adapters/file_specs/exceptions/__init__.py) | Added | [1-19](../../../src/hscaffold/models/ai_adapters/file_specs/exceptions/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/models/ai_adapters/file_specs/exceptions/file_spec_exceptions.py`](../../../src/hscaffold/models/ai_adapters/file_specs/exceptions/file_spec_exceptions.py) | Added | [1-27](../../../src/hscaffold/models/ai_adapters/file_specs/exceptions/file_spec_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/models/ai_adapters/file_specs/file_spec.py`](../../../src/hscaffold/models/ai_adapters/file_specs/file_spec.py) | Added | [1-150](../../../src/hscaffold/models/ai_adapters/file_specs/file_spec.py#L1) | +150 | −0 |
| [`src/hscaffold/models/ai_adapters/headless_commands/__init__.py`](../../../src/hscaffold/models/ai_adapters/headless_commands/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/ai_adapters/headless_commands/exceptions/__init__.py`](../../../src/hscaffold/models/ai_adapters/headless_commands/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/ai_adapters/headless_commands/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/ai_adapters/headless_commands/exceptions/headless_command_exceptions.py`](../../../src/hscaffold/models/ai_adapters/headless_commands/exceptions/headless_command_exceptions.py) | Added | [1-23](../../../src/hscaffold/models/ai_adapters/headless_commands/exceptions/headless_command_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/models/ai_adapters/headless_commands/headless_command.py`](../../../src/hscaffold/models/ai_adapters/headless_commands/headless_command.py) | Added | [1-123](../../../src/hscaffold/models/ai_adapters/headless_commands/headless_command.py#L1) | +123 | −0 |
| [`src/hscaffold/models/ai_adapters/lacks/__init__.py`](../../../src/hscaffold/models/ai_adapters/lacks/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/ai_adapters/lacks/exceptions/__init__.py`](../../../src/hscaffold/models/ai_adapters/lacks/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/ai_adapters/lacks/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/ai_adapters/lacks/exceptions/lack_exceptions.py`](../../../src/hscaffold/models/ai_adapters/lacks/exceptions/lack_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/ai_adapters/lacks/exceptions/lack_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/ai_adapters/lacks/lack.py`](../../../src/hscaffold/models/ai_adapters/lacks/lack.py) | Added | [1-90](../../../src/hscaffold/models/ai_adapters/lacks/lack.py#L1) | +90 | −0 |
| [`src/hscaffold/models/ai_adapters/scope_specs/__init__.py`](../../../src/hscaffold/models/ai_adapters/scope_specs/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/ai_adapters/scope_specs/exceptions/__init__.py`](../../../src/hscaffold/models/ai_adapters/scope_specs/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/ai_adapters/scope_specs/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/ai_adapters/scope_specs/exceptions/scope_spec_exceptions.py`](../../../src/hscaffold/models/ai_adapters/scope_specs/exceptions/scope_spec_exceptions.py) | Added | [1-23](../../../src/hscaffold/models/ai_adapters/scope_specs/exceptions/scope_spec_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/models/ai_adapters/scope_specs/scope_spec.py`](../../../src/hscaffold/models/ai_adapters/scope_specs/scope_spec.py) | Added | [1-132](../../../src/hscaffold/models/ai_adapters/scope_specs/scope_spec.py#L1) | +132 | −0 |
| [`tests/adapters/ai/conftest.py`](../../../tests/adapters/ai/conftest.py) | Added | [1-47](../../../tests/adapters/ai/conftest.py#L1) | +47 | −0 |
| [`tests/adapters/ai/no_headless_ai_tool_adapter.py`](../../../tests/adapters/ai/no_headless_ai_tool_adapter.py) | Added | [1-12](../../../tests/adapters/ai/no_headless_ai_tool_adapter.py#L1) | +12 | −0 |
| [`tests/adapters/ai/stub_ai_tool_adapter.py`](../../../tests/adapters/ai/stub_ai_tool_adapter.py) | Added | [1-95](../../../tests/adapters/ai/stub_ai_tool_adapter.py#L1) | +95 | −0 |
| [`tests/adapters/ai/test_ai_tool_adapter.py`](../../../tests/adapters/ai/test_ai_tool_adapter.py) | Added | [1-213](../../../tests/adapters/ai/test_ai_tool_adapter.py#L1) | +213 | −0 |
| [`tests/contracts/.graphify/GRAPH_REPORT.md`](../../../tests/contracts/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +75 | −0 |
| [`tests/contracts/.graphify/graph.svg`](../../../tests/contracts/.graphify/graph.svg) | Added | 🔄 generated | +3305 | −0 |
| [`tests/contracts/README.md`](../../../tests/contracts/README.md) | Modified | [1-3](../../../tests/contracts/README.md#L1), [5-10](../../../tests/contracts/README.md#L5), [12-183](../../../tests/contracts/README.md#L12) | +181 | −3 |
| [`tests/contracts/ai_adapters/ai_adapter_contract.py`](../../../tests/contracts/ai_adapters/ai_adapter_contract.py) | Added | [1-191](../../../tests/contracts/ai_adapters/ai_adapter_contract.py#L1) | +191 | −0 |
| [`tests/contracts/ai_adapters/conftest.py`](../../../tests/contracts/ai_adapters/conftest.py) | Added | [1-64](../../../tests/contracts/ai_adapters/conftest.py#L1) | +64 | −0 |
| [`tests/contracts/ai_adapters/fakes/fake_ai_tool_adapter.py`](../../../tests/contracts/ai_adapters/fakes/fake_ai_tool_adapter.py) | Added | [1-104](../../../tests/contracts/ai_adapters/fakes/fake_ai_tool_adapter.py#L1) | +104 | −0 |
| [`tests/contracts/ai_adapters/fakes/project_only_ai_tool_adapter.py`](../../../tests/contracts/ai_adapters/fakes/project_only_ai_tool_adapter.py) | Added | [1-22](../../../tests/contracts/ai_adapters/fakes/project_only_ai_tool_adapter.py#L1) | +22 | −0 |
| [`tests/contracts/ai_adapters/fakes/silent_ai_tool_adapter.py`](../../../tests/contracts/ai_adapters/fakes/silent_ai_tool_adapter.py) | Added | [1-21](../../../tests/contracts/ai_adapters/fakes/silent_ai_tool_adapter.py#L1) | +21 | −0 |
| [`tests/contracts/ai_adapters/test_ai_adapter_contract.py`](../../../tests/contracts/ai_adapters/test_ai_adapter_contract.py) | Added | [1-62](../../../tests/contracts/ai_adapters/test_ai_adapter_contract.py#L1) | +62 | −0 |
| [`tests/contracts/ai_adapters/test_ai_adapter_contract_failures.py`](../../../tests/contracts/ai_adapters/test_ai_adapter_contract_failures.py) | Added | [1-58](../../../tests/contracts/ai_adapters/test_ai_adapter_contract_failures.py#L1) | +58 | −0 |
| [`tests/exceptions/test_exception_catalog.py`](../../../tests/exceptions/test_exception_catalog.py) | Modified | [41-46](../../../tests/exceptions/test_exception_catalog.py#L41), [54](../../../tests/exceptions/test_exception_catalog.py#L54) | +7 | −1 |
| [`tests/models/agent_runs/outputs/test_output.py`](../../../tests/models/agent_runs/outputs/test_output.py) | Added | [1-100](../../../tests/models/agent_runs/outputs/test_output.py#L1) | +100 | −0 |
| [`tests/models/agent_runs/requests/test_request.py`](../../../tests/models/agent_runs/requests/test_request.py) | Added | [1-147](../../../tests/models/agent_runs/requests/test_request.py#L1) | +147 | −0 |
| [`tests/models/agent_runs/test_enums.py`](../../../tests/models/agent_runs/test_enums.py) | Added | [1-55](../../../tests/models/agent_runs/test_enums.py#L1) | +55 | −0 |
| [`tests/models/ai_adapters/availabilities/test_availability.py`](../../../tests/models/ai_adapters/availabilities/test_availability.py) | Added | [1-93](../../../tests/models/ai_adapters/availabilities/test_availability.py#L1) | +93 | −0 |
| [`tests/models/ai_adapters/descriptions/test_description.py`](../../../tests/models/ai_adapters/descriptions/test_description.py) | Added | [1-112](../../../tests/models/ai_adapters/descriptions/test_description.py#L1) | +112 | −0 |
| [`tests/models/ai_adapters/exceptions/test_adapter_errors.py`](../../../tests/models/ai_adapters/exceptions/test_adapter_errors.py) | Added | [1-70](../../../tests/models/ai_adapters/exceptions/test_adapter_errors.py#L1) | +70 | −0 |
| [`tests/models/ai_adapters/file_specs/test_file_spec.py`](../../../tests/models/ai_adapters/file_specs/test_file_spec.py) | Added | [1-82](../../../tests/models/ai_adapters/file_specs/test_file_spec.py#L1) | +82 | −0 |
| [`tests/models/ai_adapters/headless_commands/test_headless_command.py`](../../../tests/models/ai_adapters/headless_commands/test_headless_command.py) | Added | [1-108](../../../tests/models/ai_adapters/headless_commands/test_headless_command.py#L1) | +108 | −0 |
| [`tests/models/ai_adapters/lacks/test_lack.py`](../../../tests/models/ai_adapters/lacks/test_lack.py) | Added | [1-70](../../../tests/models/ai_adapters/lacks/test_lack.py#L1) | +70 | −0 |
| [`tests/models/ai_adapters/scope_specs/test_scope_spec.py`](../../../tests/models/ai_adapters/scope_specs/test_scope_spec.py) | Added | [1-100](../../../tests/models/ai_adapters/scope_specs/test_scope_spec.py#L1) | +100 | −0 |
| [`tests/models/ai_adapters/test_enums.py`](../../../tests/models/ai_adapters/test_enums.py) | Added | [1-66](../../../tests/models/ai_adapters/test_enums.py#L1) | +66 | −0 |
| **65 files** | | | **+7400** | **−4** |
<!-- /changes -->

- [`src/hscaffold/adapters/ai/ai_tool_adapter.py`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py): the one abstract base class, with the shared rules above.
- [`src/hscaffold/models/ai_adapters/`](../../../src/hscaffold/models/ai_adapters/__init__.py): ScopeSpec, FileSpec, Lack, AdapterDescription, ToolAvailability, HeadlessCommand, enums, and the SEAdapter errors ([`adapter_errors.py:11`](../../../src/hscaffold/models/ai_adapters/exceptions/adapter_errors.py#L11), carrying `adapter_id`).
- [`src/hscaffold/models/agent_runs/`](../../../src/hscaffold/models/agent_runs/__init__.py): AgentRequest and AgentOutput, the subset of I-T06-01 a headless command needs.
- [`tests/models/ai_adapters/`](../../../tests/models/ai_adapters/test_enums.py) and [`tests/models/agent_runs/`](../../../tests/models/agent_runs/test_enums.py): tests of those models.
- [`tests/adapters/ai/`](../../../tests/adapters/ai/test_ai_tool_adapter.py): tests of the base class on stub adapters.
- [`tests/contracts/ai_adapters/`](../../../tests/contracts/ai_adapters/ai_adapter_contract.py): the contract, its conftest, the fake and the two broken fakes; [`tests/contracts/README.md`](../../../tests/contracts/README.md) and its graph.
- [`tests/exceptions/test_exception_catalog.py:41-45`](../../../tests/exceptions/test_exception_catalog.py#L41-L45): `_build` passes an adapter id first to exceptions whose constructor takes `adapter_id`.

## 🧪 How to test it

```bash
uv run pytest tests/models/ai_adapters tests/models/agent_runs tests/adapters tests/contracts tests/exceptions -n 2
uv run pytest tests/conventions -n 2
uv run mypy src tests
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 1728 passed, 10 skipped.
- [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt): clean.
- [Onto develop](tests-evidences/onto-develop.txt): checks ran on the ticket's changes merged onto origin/develop.
- [Ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt).

## 🧐 Assumptions accepted

- K03: SEAdapterError and its subclasses take (adapter_id, cause, action); the catalogue test passes an adapter id first. I-T05-01 requires the id on every error and the person approved keeping it required.
- K03: the `_build` helper inspects the constructor signature for `adapter_id`; the test stays generic for later families, at the cost of one `type: ignore[call-arg]`.
- The fake adapter is in `tests/contracts/ai_adapters/fakes/`, not in `src/`, so no fake ships in the frozen binary.
- The interface is one ABC directly in `adapters/ai/` and the SEAdapter family is in `models/ai_adapters/exceptions/`, which keeps pack-adapter-imports satisfied.
- The repository-only kinds are rule, hook, ci and skeleton, the conservative reading of BR-F3-05 (TKT-8).
- ScopeSpec holds only name, root and kinds; tool and supported are implicit and manifest belongs to T7.
- AgentRequest and AgentOutput are the subset of I-T06-01 a headless command needs; T6 adds the rest with defaults.
- A capability is implemented when it is in CAPABILITIES; the names are the Proposed list of REQ-T05-07.
- The stand-in executable is `sys.executable`, and "check_available() false" means `ToolAvailability(installed=False, headless=False)`, so the suite runs on the three systems of the Platforms budget.
- `read_output` is not in the cross-adapter contract yet; a follow-up for T1.06 to T1.09.
- REQ-T05-01 criteria 2 to 5 (entry-point registration, convention tests on tool names) are left to later tickets.
- Container READMEs (adapters/ai, models, tests) are left to the run's refresh (TKT-29, LV-P0-02); their prose is a follow-up.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/adapters/ai/README.md`](../../../src/hscaffold/adapters/ai/README.md), [`src/hscaffold/models/README.md`](../../../src/hscaffold/models/README.md) | The first is still the P0 placeholder and does not mention `AiToolAdapter`. The second lists only config/, managed/ and registry/, so ai_adapters/ and agent_runs/ are missing. Neither states anything false. models/README.md sits in another ticket's uncommitted work: update it after that ticket lands. |
| [`tests/contracts/README.md`](../../../tests/contracts/README.md) | In the Mermaid diagram, the arrow `project[ProjectOnlyAiToolAdapter] --> conftest` is wrong: only the fake and the registry adapters are collected, and the project-only fake is used only by the failure tests. Draw a dashed edge like SilentAiToolAdapter. Reword "its tests left out", since this folder is all tests. |
| [`src/hscaffold/adapters/ai/ai_tool_adapter.py`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py) | The `Raises:` sections of `target_path()` ([line 185](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L185)) and `files()` ([line 211](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L211)) leave out SEAdapterScopeUnsupported, raised through `self.scope()`. Add it to both. |
| [`tests/contracts/ai_adapters/ai_adapter_contract.py`](../../../tests/contracts/ai_adapters/ai_adapter_contract.py) | `RequestBuilder = Callable[...]` ([line 22](../../../tests/contracts/ai_adapters/ai_adapter_contract.py#L22)) is a type alias at module level, which AGENT.md does not allow. Write the type in the signature of `check_headless_commands` or make it a ClassVar. |
| [`tests/contracts/ai_adapters/ai_adapter_contract.py`](../../../tests/contracts/ai_adapters/ai_adapter_contract.py), [`tests/contracts/ai_adapters/conftest.py`](../../../tests/contracts/ai_adapters/conftest.py) | Add a `check_read_output` with the first real adapter. The "wrote nothing" check of `check_undeclared_scope` ([line 80](../../../tests/contracts/ai_adapters/ai_adapter_contract.py#L80)) can never fail, because the adapter is never given the folders: give them to the adapter or drop the check. |
