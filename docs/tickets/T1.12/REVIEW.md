# 🎫 T1.12: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets`

## 🆕 What changed

- `AntigravityAdapter` declares two scopes. The project scope (`.`) holds `AGENTS.md` and `.agents/` with its rules, rules index, agents, skills, hooks and `mcp_config.json`. The global scope (`~/.gemini/config`) holds only the instructions, the agents and the skills.
- The headless command is `agy -p <prompt> --model <tier model> --output-format json`, run in the request's worktree, with no tool option.
- `AntigravityOutputReader` refuses as a failed run a non-zero exit code, an empty output (output lost when piped), output that is not JSON or not an object, an envelope that reports an error, or one with no text response. It never quotes stdout or stderr.
- `AntigravityRuleCheck` names every `.agents/rules/*.md` whose front matter the tool would drop: unclosed, invalid YAML, not a mapping, or holding any key at all, since `ACCEPTED_KEYS` is empty.
- Four lacks with their replacements (commands, permissions, structured output, tool limits), plus a separate `ci_lacks()` for the CI sign-in, so that `HEADLESS` stays a capability on a person's machine. `AiToolId.ANTIGRAVITY` is added so that `harness.yaml` accepts the id.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Project scope: the ten files are written and listed in the project manifest | `test_template_generation.py::test_the_project_generation_writes_the_ten_files`, `::test_the_project_manifest_lists_every_path`, `test_antigravity_adapter_files.py::test_the_project_files_are_the_ten_of_the_interface`; tests-evidences/pytest.txt | ✅ Pass |
| 2. Global scope: files in `~/.gemini/config/`, listed in the global manifest, nothing tied to one repository | `test_template_generation.py::test_the_global_generation_writes_the_six_files_in_the_scope_root`, `::test_the_global_scope_holds_no_rule_hook_or_mcp_config`, `::test_the_global_generation_leaves_the_cli_folder_and_the_rest_of_home_alone`, `test_antigravity_adapter_contract.py::test_antigravity_keeps_repository_only_files_out_of_the_global_scope` | ✅ Pass |
| 3. A rule whose front matter would be dropped is named | `test_rule_check.py::test_a_rule_with_a_key_is_listed`, `::test_a_broken_front_matter_is_listed`, `test_template_generation.py::test_a_rule_with_front_matter_is_named_by_the_rule_check` | ✅ Pass (no settings check calls it yet: follow-up) |
| 4. Guards as hooks that refuse through JSON, the permissions lack reported, user settings never written | `test_antigravity_adapter_lacks.py::test_the_permissions_lack_names_the_missing_file_and_the_hooks_replacement`, `::test_the_user_home_is_never_touched`, `test_template_catalog.py::test_the_hooks_call_the_guard_and_the_formatter` | ✅ Pass |
| 5. `agy -p` with the tier model and `--output-format json`, and output lost when piped is a failed run | `test_antigravity_adapter_headless.py::test_each_tier_gives_the_print_command_line`, `test_output_reader.py::test_output_lost_when_piped_is_a_failed_run` | ✅ Pass |
| 6. Contract suite passes, and an undeclared scope is refused with its name | `test_antigravity_adapter_contract.py` (all 10 checks of `AiAdapterContract`), `test_antigravity_adapter_scopes.py::test_a_scope_the_adapter_no_longer_declares_is_refused_and_nothing_is_written` | ✅ Pass |
| 7. Registry finds the adapter | Moved to T1.11 by the owner | ➖ Not in this ticket |

Checks: tests-evidences/pytest.txt (3088 passed, 10 skipped), mypy.txt (no issues), ruff-check.txt and ruff-format.txt clean, onto-develop.txt on 7aef43c.

## 🔦 Look at first

- **Global scope boundary (BR-F3-05):** `GLOBAL_KINDS` and `_target_path`. Rules, hooks and the MCP config always take `.agents/`, and the global scope cannot hold them. Files: `src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py`.
- **User settings never targeted:** `USER_SETTINGS_PATH` is documentation only and is never returned as a path. Files: `antigravity_adapter.py`, `tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_lacks.py`.
- **No secret or agent content in logs:** the reader logs only the exit code and the length of stderr, and the rule check logs only the file name and the exception type. Files: `src/hscaffold/adapters/ai/antigravity/outputs/output_reader.py`, `src/hscaffold/adapters/ai/antigravity/rules/rule_check.py`.
- **Values not in the specifications:** the tier models, the tool names and the hook event names are borrowed from Gemini CLI (see the follow-ups). Files: `antigravity_adapter.py`, `templates/hooks.json`, `templates/agents/*.md`.

## 🧐 Assumptions accepted

- Antigravity is marked Proposed pending Q14 everywhere (adapter READMEs, the config fields table): accepted, because Q14 is open.
- Registration under `hscaffold.ai_tools` is left to T1.11: accepted, by the owner's decision of 2026-12-06.
- A non-null `error` is a failure and a null one is not; an empty or no-fence rule file is not listed; an unreadable rule file is listed by its exception type: accepted, as the conservative readings.
- One `TEMPLATES` table filtered by scope kinds, and `ci_lacks()` kept apart from `lacks()`: accepted, because it keeps `capability_gaps() == []` true and `HEADLESS` honest.
- Generic agent and skill prose, and skills that point to `hscaffold --help`: accepted, because the specifications give no text.
- The mypy errors reported mid-run: resolved, as mypy.txt shows.

## 🔜 Follow-ups

- Record as assumptions, Proposed with Q14, the Gemini-derived `TIER_MODELS`, `TOOL_NAMES` and hook events (`BeforeTool`/`AfterTool`). TICKET.md says no model names are fixed, but the code fixes three.
- Record the empty `ACCEPTED_KEYS` (every front matter key is flagged) as an assumption.
- Make the stand-in `agy` of the two version tests run on Windows, as T1.07's fix 3dfee34 did.
- Reword the README's 'T1.11 registers' sentence as future work until T1.11 lands.
- Have a settings or drift check call `AntigravityRuleCheck` and fail on a non-empty list.
- Move the module-level constants and helper functions of three test files into their classes or a `helpers.py`.
