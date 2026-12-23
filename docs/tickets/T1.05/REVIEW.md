# 🎫 T1.05: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T1.05`

## 🆕 What changed

- **One adapter interface.** There is now a single abstract base class, `AiToolAdapter` (I-T05-01). It does the shared checks itself: it refuses a scope the adapter does not declare, refuses a kind of file the scope has no place for, changes `\` to `/` in target paths, reports capability gaps, answers a missing executable without raising, and looks up the model of a tier. Each adapter supplies only the tool-specific parts.
- **New Pydantic models for adapters.** The models are in `models/ai_adapters/` (`ScopeSpec`, `FileSpec`, `Lack`, `AdapterDescription`, `ToolAvailability`, `HeadlessCommand`, the `SEAdapter*` errors, which carry `adapter_id`) and `models/agent_runs/` (`AgentRequest`, `AgentOutput`, the part of I-T06-01 that a headless command needs).
- **Repository-only files are refused at global scope in two places.** `ScopeSpec` refuses to declare a global scope that holds `rule`, `hook`, `ci` or `skeleton`. `files()` also refuses a repository-only `FileSpec` at the global scope (BR-F3-05).
- **A contract suite runs on every adapter.** `tests/contracts/ai_adapters/` runs one set of checks on the fake adapter and on every adapter the `Registry` finds under `ai-tool`. A "silent" fake and a "project-only" fake prove that the checks fail with the adapter and the capability named.
- **Exception catalogue test.** `test_exception_catalog.py` now builds exception classes whose constructors take `adapter_id` first (K03 decision, approved by the person).

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. A fake adapter passes every contract test (scopes and kinds, `target_path` inside the root, capabilities implemented or in `lacks()`) | `TestAiAdapterContract` (10 tests parametrised on `FakeAiToolAdapter`); tests-evidences/pytest.txt | ✅ Pass |
| 2. An undeclared scope is refused with the scope and the supported ones named, and nothing is written | `TestAiToolAdapter::test_an_undeclared_scope_is_refused_and_nothing_is_written` (scope, target_path, files), `test_the_refusal_names_every_supported_scope`, `TestAiAdapterContractFailures::test_a_project_only_adapter_refuses_the_global_scope_and_writes_nothing` | ✅ Pass |
| 3. No repository-only kind at global scope | `TestAiAdapterContract::test_nothing_of_one_repository_goes_to_the_global_scope`, `TestAiToolAdapter::test_a_repository_only_file_at_the_global_scope_is_refused`, the `ScopeSpec` tests | ✅ Pass |
| 4. A lack is reported with its replacement and never dropped | `TestAiAdapterContractFailures::test_the_fake_reports_the_lack_of_hooks_with_its_replacement`, `TestAiAdapterContract::test_no_capability_is_silently_missing` | ✅ Pass |
| 5. A capability neither implemented nor listed as lacking fails the suite, naming the adapter and the capability | `TestAiAdapterContractFailures::test_a_silent_adapter_fails_the_capability_check_naming_hooks` | ✅ Pass |
| 6. `headless_command` for each tier against a stand-in gives arguments, environment, folder and stdin; a missing executable gives `check_available()` false with no crash | `TestAiAdapterContract::test_the_headless_command_is_complete_for_every_tier_and_agent`, `test_a_missing_executable_is_reported_as_not_installed`, `TestAiToolAdapter::test_a_missing_executable_is_reported_without_an_exception` | ✅ Pass |

The checks ran on the ticket's own changes merged onto `origin/develop` (tests-evidences/onto-develop.txt). Results: pytest 1728 passed, conventions included; mypy, `ruff check` and `ruff format --check` are clean.

## 🔦 Look at first

- **The scope and kind gates and the base-class rules:** `src/hscaffold/adapters/ai/ai_tool_adapter.py`. Read `scope`, `target_path`, `files`, `check_available` and `headless_command`. The adapter never writes a file. `HeadlessCommand` adds no credential (REQ-T08-03), and logs name only `type(error).__name__`. This ticket touches no company data and no identity.
- **The global-scope rule in the model:** `ScopeSpec.validate_global_kinds` and `REPOSITORY_ONLY_KINDS` in `src/hscaffold/models/ai_adapters/scope_specs/scope_spec.py`, and the path guard (`..`, `/`, `~`, drive letters) in `file_specs/file_spec.py`.
- **The contract itself:** `tests/contracts/ai_adapters/ai_adapter_contract.py` and `conftest.py`. Every real adapter of T1.06 to T1.09 will run these checks, so they must be right.
- **The catalogue change:** `tests/exceptions/test_exception_catalog.py:41-46`.

## 🧐 Assumptions accepted

- K03: SEAdapterError and its subclasses take `adapter_id` first: accepted. I-T05-01 requires the adapter's id on every error, and the person approved keeping it required.
- The fake lives in `tests/`, not `src/`: accepted, so that no fake tool ships in the binary.
- The repository-only kinds are rule, hook, ci and skeleton: accepted as the conservative reading of BR-F3-05.
- `ScopeSpec` has only name, root and kinds; `AgentRequest` and `AgentOutput` are a subset of I-T06-01: accepted. The fields left out belong to T6 and T7.
- `sys.executable` is the stand-in executable, which keeps the Platforms budget: accepted.
- `read_output` is not in the cross-adapter contract yet, and REQ-T05-01 criteria 2 to 5 are left to later tickets: accepted. No acceptance criterion of T1.05 asks for them.
- The container READMEs' graphs are redrawn by the run (TKT-29): accepted.

## 🔜 Follow-ups

- `src/hscaffold/adapters/ai/README.md` is still the placeholder and does not mention `AiToolAdapter`. `src/hscaffold/models/README.md` does not list `ai_adapters/` or `agent_runs/`. Update models/README.md after the other ticket that holds it lands.
- In the Mermaid diagram of `tests/contracts/README.md`, the arrow from `ProjectOnlyAiToolAdapter` to `conftest` is wrong: conftest.py does not use that fake. The sentence "its tests left out" does not fit a folder that holds only tests.
- The `Raises:` sections of `target_path()` and `files()` should list `SEAdapterScopeUnsupported`.
- `RequestBuilder` is a type alias at module level in `ai_adapter_contract.py`. AGENT.md allows only type variables there.
- Add a `read_output` contract check with the first real adapter. The "wrote nothing" check of `check_undeclared_scope` can never fail, because the adapter is never given the folders.
