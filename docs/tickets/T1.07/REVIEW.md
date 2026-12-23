# 🎫 T1.07: Review note

**Verdict:** ✅ Approved, no blocking finding · **Branch:** `feature/tickets`

## 🆕 What changed

- A Codex adapter, `CodexAdapter`, is registered as `codex` under `hscaffold.ai_tools`. It declares the project scope only, refuses `global` by name, and lists 20 files: `AGENTS.md`, 13 agents in `.codex/agents/*.toml`, 3 skills in `.agents/skills/`, `.codex/config.toml` (approval policy, sandbox and an empty `[mcp_servers]` table), `.codex/hooks.json` and `.codex/rules/hscaffold.rules`.
- The headless command is `codex exec --model <tier model> --sandbox read-only|workspace-write --json -`, with the prompt on stdin. The sandbox is the only tool limit Codex offers: an edit or write tool turns on `workspace-write`.
- `CodexOutputReader` reads the JSON Lines of a run: the last `agent_message` is the text, a JSON object in that text is the result, and the tokens of each `turn.completed` are added up. stderr is never quoted or logged.
- Codex reports three lacks, each with what replaces it: commands (replaced by skills), structured output (the last message) and tool limits (the sandbox, the checks at hand-back and the Git hooks).
- Decision added at the owner's code review: `_version`, `_tier_models` and `forbidden_actions` move into `AiToolAdapter`, so an adapter only sets `TIER_MODELS`, `FORBIDDEN_ACTIONS`, `VERSION_OPTION` and `VERSION_TIMEOUT_S`. Claude Code's version reading is now stricter: a non-zero exit gives no version, and stderr is read when stdout is empty.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Project-scope install writes AGENTS.md, agents, skills, settings and rules, hooks and MCP servers, and lists them in the manifest | `test_codex_adapter_files.py::test_the_installation_writes_every_file_and_lists_it_in_the_manifest`, `test_the_config_is_toml_with_its_policy_sandbox_and_mcp_table`, `tests-evidences/pytest.txt` | ✅ Pass |
| 2. An undeclared scope is refused, naming it and the supported ones | `test_codex_adapter_scopes.py::test_the_global_scope_is_refused_and_nothing_is_written`, `test_codex_adapter_registration.py::test_codex_refuses_an_undeclared_scope_and_writes_nothing` | ✅ Pass |
| 3. `codex exec` with the tier's model, the tool limits and a readable output | `test_codex_adapter_headless.py::test_each_tier_gives_the_exec_command_line`, `test_the_tools_choose_the_sandbox`, `tests/adapters/ai/codex/outputs/test_output_reader.py` | ✅ Pass |
| 4. Each lack is listed with what replaces it, and none is dropped | `test_codex_adapter_lacks.py::test_capabilities_and_lacks_cover_every_capability_without_overlap`, `test_no_capability_gap_is_left_unreported` | ✅ Pass |
| 5. A missing `codex` is reported and nothing crashes | `test_codex_adapter_headless.py::test_a_missing_executable_is_reported_as_not_installed`, `test_a_missing_executable_refuses_the_headless_command` | ✅ Pass |
| 6. The contract tests pass, and no capability is neither implemented nor listed as lacking | `tests/contracts/ai_adapters/` (parametrised from the registry), `test_codex_adapter_registration.py`, `tests-evidences/pytest.txt` (2941 passed, written after the last source change) | ✅ Pass |
| 7. The registry finds `codex`, and the contract suite runs on its class | `test_codex_adapter_registration.py::test_the_registry_gives_the_codex_adapter_class`, `pyproject.toml` entry point, `tests/contracts/ai_adapters/conftest.py` | ✅ Pass |

## 🔦 Look at first

- `src/hscaffold/adapters/ai/ai_tool_adapter.py`, `_version`: this code now runs for every adapter. It runs a subprocess with a timeout. `check_available` catches `OSError` and `SubprocessError`, so a hung or broken tool cannot crash it.
- `src/hscaffold/adapters/ai/codex/codex_adapter.py`, `_headless_command`: this is where the sandbox is chosen, which is Codex's only permission boundary. A run with no edit or write tool is `read-only`.
- `src/hscaffold/adapters/ai/codex/outputs/output_reader.py`, `read` and `_events`: a failure event or a non-zero exit raises `SEAdapterOutputUnreadable` without quoting the output. Only stderr's length is logged.
- `src/hscaffold/adapters/ai/codex/templates/rules/hscaffold.rules` and `config.toml`: the git verbs are forbidden, and the policy is `on-request` with a `workspace-write` sandbox.
- Identity, permissions and data isolation: this ticket touches no identity or tenant data, and writes no secret in code or logs.

## 🧐 Assumptions accepted

- K12 and K13: the version is stripped, the stand-ins are real scripts, and Claude Code now uses the base's stricter version reading, as the approved brief asks.
- K14: the ai README was rewritten in the root shape. The Claude Code timeout stays 30 s. The other adapters' READMEs belong to their own tickets. The `.graphify` files are derived files that `ticket_tree.py finish` redraws and commits from its clean tree.

## 🔜 Follow-ups

- `CodexOutputReader.ADAPTER_ID` repeats `CodexAdapter.ID`.
- In the ai README, the forbidden-actions example names "a release", which neither list holds, and "nothing enforces it yet" ignores the Codex rules file. The private methods are marked `+` in its diagram.
- The agent templates hard-code the model already held in `TIER_MODELS`. A test stops them from drifting apart, and the cleanup can wait for T1.11.
