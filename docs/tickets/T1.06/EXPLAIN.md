# 🎫 T1.06: Claude Code adapter

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Adds the Claude Code adapter, which says which files Claude Code needs at project scope and at global scope, and where they go.
- Ships the templates of those files: the instructions, 13 agents, 3 skills, the settings with the hooks, and the rule index.
- Builds the headless command (`claude -p`) of an agent request and reads its JSON output back into an agent output.
- Registers the adapter by id (`claude-code`) under the `hscaffold.ai-tools` entry-point group, so the existing adapter contract suite runs against it.

## 🏗️ How it works

1. **Registration:** the entry point `claude-code` points at the adapter class, in [`pyproject.toml:14-15`](../../../pyproject.toml#L14-L15). The build backend is now hatchling, in [`pyproject.toml:21-25`](../../../pyproject.toml#L21-L25).
2. **Scopes:** [`scopes`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L344) declares the project scope (root `.`, seven kinds) and the global scope (root `~/.claude`, four kinds), from the constants at [`claude_code_adapter.py:71-85`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L71-L85).
3. **Paths:** [`_target_path`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L151) maps a kind and a name to a path: agents, skills and commands under `.claude/` (no prefix at global scope), hooks and permissions to the one settings file of Claude Code, rules to `.claude/rules/`, anything else to the instructions file.
4. **Files of a scope:** [`_files`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L179) lists the agents and skills at both scopes, and adds the instructions, the settings and the rule index at project scope only, each marked repository-only (BR-F3-05).
5. **Templates:** [`templates`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L355) lists the 19 template files of [`templates/`](../../../src/hscaffold/adapters/ai/claude_code/templates/) sorted by id, each with the adapter's template version.
6. **Scope folder and file in force:** [`scope_folder`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L447) gives the project root or `<home>/.claude`. [`file_in_force`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L464) returns the project file when it exists, else the global one (BR-F3-04), else None.
7. **Headless command:** [`_headless_command`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L255) builds `claude -p --model <model> --output-format json`, adds `--allowedTools` from the generic tools ([`TOOL_NAMES`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L115-L121)) and puts the prompt on the standard input. The model comes from the tier ([`TIER_MODELS`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L110-L114)).
8. **Missing tool:** [`_version`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L232) only runs when the executable is found. A missing `claude` is reported by the base class as not installed, and the headless command is refused with `SEAdapterHeadlessUnavailable`. The install files are still written.
9. **Reading the output:** [`read_output`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L400) parses the JSON, refuses non-JSON, a missing `result` or `is_error`, with an `SEAdapterOutputUnreadable` that quotes none of the output, then builds the agent output with [`_structured`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L320) and [`_tokens`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L293).
10. **Forbidden actions:** [`forbidden_actions`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L439) declares the list ([`FORBIDDEN_ACTIONS`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L124-L136)). Nothing enforces it yet.
11. **Installing at a new global root:** [`_missing_folders`](../../../src/hscaffold/managed/generations/generation.py#L117) now walks up until it meets an existing folder, so a first global install creates `~/.claude` and its parents.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [14-16](../../../pyproject.toml#L14), [21-22](../../../pyproject.toml#L21), [24-25](../../../pyproject.toml#L24) | +7 | −4 |
| [`src/hscaffold/adapters/ai/claude_code/README.md`](../../../src/hscaffold/adapters/ai/claude_code/README.md) | Modified | [1-3](../../../src/hscaffold/adapters/ai/claude_code/README.md#L1), [5-10](../../../src/hscaffold/adapters/ai/claude_code/README.md#L5), [12-243](../../../src/hscaffold/adapters/ai/claude_code/README.md#L12) | +241 | −3 |
| [`src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py) | Added | [1-485](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L1) | +485 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/agents/doc-writer.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/doc-writer.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/doc-writer.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/agents/efficiency-analyst.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/efficiency-analyst.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/efficiency-analyst.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/agents/explainer.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/explainer.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/explainer.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/agents/frontend-implementer.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/frontend-implementer.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/frontend-implementer.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/agents/implementer.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/implementer.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/implementer.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/agents/integrator.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/integrator.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/integrator.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/agents/planner.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/planner.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/planner.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/agents/reviewer.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/reviewer.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/reviewer.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/agents/runner.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/runner.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/runner.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/agents/scribe.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/scribe.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/scribe.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/agents/test-writer.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/test-writer.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/test-writer.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/agents/ticket-writer.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/ticket-writer.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/ticket-writer.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/agents/verifier.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/verifier.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/claude_code/templates/agents/verifier.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/instructions.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/instructions.md) | Added | [1-3](../../../src/hscaffold/adapters/ai/claude_code/templates/instructions.md#L1) | +3 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/rules/index.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/rules/index.md) | Added | [1-3](../../../src/hscaffold/adapters/ai/claude_code/templates/rules/index.md#L1) | +3 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/settings.json`](../../../src/hscaffold/adapters/ai/claude_code/templates/settings.json) | Added | [1-56](../../../src/hscaffold/adapters/ai/claude_code/templates/settings.json#L1) | +56 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/skills/board.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/skills/board.md) | Added | [1-6](../../../src/hscaffold/adapters/ai/claude_code/templates/skills/board.md#L1) | +6 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md) | Added | [1-6](../../../src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md#L1) | +6 | −0 |
| [`src/hscaffold/adapters/ai/claude_code/templates/skills/release.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/skills/release.md) | Added | [1-6](../../../src/hscaffold/adapters/ai/claude_code/templates/skills/release.md#L1) | +6 | −0 |
| [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md) | Modified | [230-231](../../../src/hscaffold/managed/README.md#L230) | +2 | −1 |
| [`src/hscaffold/managed/generations/generation.py`](../../../src/hscaffold/managed/generations/generation.py) | Modified | [128](../../../src/hscaffold/managed/generations/generation.py#L128) | +1 | −1 |
| [`tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_files.py`](../../../tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_files.py) | Added | [1-135](../../../tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_files.py#L1) | +135 | −0 |
| [`tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_headless.py`](../../../tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_headless.py) | Added | [1-149](../../../tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_headless.py#L1) | +149 | −0 |
| [`tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_installation.py`](../../../tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_installation.py) | Added | [1-143](../../../tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_installation.py#L1) | +143 | −0 |
| [`tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_scopes.py`](../../../tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_scopes.py) | Added | [1-124](../../../tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_scopes.py#L1) | +124 | −0 |
| [`tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_tool.py`](../../../tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_tool.py) | Added | [1-118](../../../tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_tool.py#L1) | +118 | −0 |
| [`tests/adapters/ai/claude_code/claude_code_project_only_adapter.py`](../../../tests/adapters/ai/claude_code/claude_code_project_only_adapter.py) | Added | [1-13](../../../tests/adapters/ai/claude_code/claude_code_project_only_adapter.py#L1) | +13 | −0 |
| **30 files** | | | **+1589** | **−9** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml), lines [`14-15`](../../../pyproject.toml#L14-L15) and [`21-25`](../../../pyproject.toml#L21-L25): the entry point, and hatchling instead of uv_build so that the group name keeps its hyphen (D38).
- [`src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py): the adapter class, lines [`30-136`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L30-L136) for its data and [`138-485`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L138-L485) for its methods.
- [`src/hscaffold/adapters/ai/claude_code/templates/`](../../../src/hscaffold/adapters/ai/claude_code/templates/): 19 files. [`instructions.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/instructions.md), [`settings.json`](../../../src/hscaffold/adapters/ai/claude_code/templates/settings.json) (the five hooks, calling `hscaffold hook <name>`, Proposed while Q10 is open), [`rules/index.md`](../../../src/hscaffold/adapters/ai/claude_code/templates/rules/index.md), 13 files in `agents/` and 3 in `skills/`. Their content is a short generic placeholder: the rules and hooks content is P3's, the agents' instructions are P5's.
- [`src/hscaffold/adapters/ai/claude_code/README.md`](../../../src/hscaffold/adapters/ai/claude_code/README.md): the README of the folder, now describing the adapter, its scopes, its steps and its class diagram.
- [`src/hscaffold/managed/generations/generation.py`](../../../src/hscaffold/managed/generations/generation.py), line [`128`](../../../src/hscaffold/managed/generations/generation.py#L128): the `!= self.scope_root` stop was removed. [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md), lines [`227-232`](../../../src/hscaffold/managed/README.md#L227-L232), says so.
- [`tests/adapters/ai/claude_code/claude_code_adapter/`](../../../tests/adapters/ai/claude_code/claude_code_adapter/): five test files, on the files ([`test_claude_code_adapter_files.py`](../../../tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_files.py)), the headless command against a stand-in executable ([`test_claude_code_adapter_headless.py`](../../../tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_headless.py)), installation at both scopes ([`test_claude_code_adapter_installation.py`](../../../tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_installation.py)), scopes and file in force ([`test_claude_code_adapter_scopes.py`](../../../tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_scopes.py)), and the description, output and registration ([`test_claude_code_adapter_tool.py`](../../../tests/adapters/ai/claude_code/claude_code_adapter/test_claude_code_adapter_tool.py)).
- [`tests/adapters/ai/claude_code/claude_code_project_only_adapter.py`](../../../tests/adapters/ai/claude_code/claude_code_project_only_adapter.py): a subclass that declares the project scope only, to test an undeclared scope.

## 🧪 How to test it

```bash
uv run pytest tests/adapters/ai/claude_code -n 2
uv run pytest tests/contracts/ai_adapters -n 2
uv run mypy src
```

The first runs the adapter's own tests, the second the contract suite against the registered adapter, the third the types.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 2436 passed, 10 skipped.
- [Harness pytest](tests-evidences/pytest-harness.txt): 2563 passed.
- [mypy](tests-evidences/mypy.txt): no issues in 428 source files.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [ticket-refs](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt): nothing printed.
- [Onto develop](tests-evidences/onto-develop.txt) and [folder limit with open tickets](tests-evidences/structure-with-open-tickets.txt): pass.
- [Planner facts](tests-evidences/planner-facts.md): what the planner read.

## 🧐 Assumptions accepted

- Enforcing the forbidden-actions list is deferred to T1.11, REQ-T08-04 or P5. The README says only that the adapter declares the list (TKT-8).
- The hook commands (`hscaffold hook <name>`) are marked Proposed while Q10 is open, so the open question is settled only as a recorded assumption.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`tests/managed/generations`](../../../tests/managed/generations) | `Generation._missing_folders` now creates a missing scope root and its parents. Only the Claude Code installation tests cover this today. Add tests to the managed tests: a missing scope root is created, and after a failed write it is removed again by `_recover`. |
| [`src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py) | `_tokens` logs a warning when an entry is not a dict, but returns None silently when `inputTokens` or `outputTokens` is not an int. Log the same warning there. Also `_structured` returns None on invalid JSON text without a debug line. |
| [`src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py), [`src/hscaffold/adapters/ai/ai_tool_adapter.py`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py) | `scope_folder` and `file_in_force` are public on ClaudeCodeAdapter only. The Codex, Gemini, Cursor and Antigravity adapters (T1.07 to T1.12) will need the same two methods. Lift them, or abstract versions of them, into `AiToolAdapter` before a second adapter copies them. |
| [`src/hscaffold/adapters/ai/README.md`](../../../src/hscaffold/adapters/ai/README.md), [`src/hscaffold/adapters/README.md`](../../../src/hscaffold/adapters/README.md) | Still the one-paragraph stubs ('Filled from P1 on'). They do not mention the adapter interface (T1.05) or the Claude Code adapter. Bring them to the root README's shape once the P1 adapters land. |
| [`docs/tickets/T1.06/PROGRESS.md`](PROGRESS.md) | List the workers' assumptions (K08, K09) in PROGRESS.md as well as the ticket's own, so the person can find them in one place. |
| [`src/hscaffold/adapters/ai/claude_code/README.md`](../../../src/hscaffold/adapters/ai/claude_code/README.md) | In the Mermaid class diagram, `file_in_force` is shown returning `Path`, but the code returns `Optional[Path]`. Write `Optional~Path~`. Owner task: K09. |
