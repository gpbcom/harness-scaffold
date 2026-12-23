# 🎫 T1.07: Codex adapter

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Installs the Codex files at project scope: instructions, 13 agents, 3 skills, settings, hooks and rules, all listed for the manifest.
- Refuses any scope other than the project one, naming it and the supported ones.
- Builds the `codex exec` command line for a run request, with the model of the tier and a sandbox, and reports a missing executable.
- Lists what Codex lacks (commands, structured output, tool limits) with what replaces each.
- Reads the JSON Lines output of a run back into the text, result and tokens.
- Registers under the `codex` name of the `hscaffold.ai_tools` group, so the shared contract suite runs on it.

## 🏗️ How it works

1. **Registration:** the registry finds the class through [`pyproject.toml:16`](../../../pyproject.toml#L16).
2. **Construction:** the adapter takes an optional executable and logger, passes both to the base class, and builds its output reader, in [`codex_adapter.py:135-143`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L135-L143). The logger goes last to `super().__init__` ([`codex_adapter.py:142`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L142)), so the base class assigns it.
3. **Shared logic in the base class:** [`ai_tool_adapter.py:32-51`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L32-L51) now holds what every adapter did alike. An adapter only sets `TIER_MODELS` and `FORBIDDEN_ACTIONS` ([`ai_tool_adapter.py:59-60`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L59-L60)), and may override `VERSION_OPTION` and `VERSION_TIMEOUT_S` ([`ai_tool_adapter.py:61-62`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L61-L62)). The base gives `_tier_models` ([`ai_tool_adapter.py:111-117`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L111-L117)), `_version` ([`ai_tool_adapter.py:119-145`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L119-L145)) and `forbidden_actions` ([`ai_tool_adapter.py:389-395`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L389-L395)).
4. **Scopes:** only the project scope is declared, with its six file kinds, in [`codex_adapter.py:263-269`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L263-L269). Any other scope is refused by the base class ([`ai_tool_adapter.py:185-208`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L185-L208)).
5. **File list:** `_entries` lists every file once (instructions, agents, skills, config, hooks, rules) in [`codex_adapter.py:186-204`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L186-L204). `_files` turns it into `FileSpec`s ([`codex_adapter.py:206-227`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L206-L227)) and `templates` into `Template`s ([`codex_adapter.py:271-283`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L271-L283)), so order and ids cannot drift.
6. **Paths:** `_target_path` maps a kind to its path, and refuses an unknown kind, in [`codex_adapter.py:149-184`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L149-L184). The paths are the constants at [`codex_adapter.py:88-95`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L88-L95).
7. **Tiers and forbidden actions:** each agent has a tier ([`codex_adapter.py:96-110`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L96-L110)), each tier a model ([`codex_adapter.py:112-116`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L112-L116)), and the six forbidden git verbs are listed at [`codex_adapter.py:117-124`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L117-L124). The base class reads them.
8. **Headless command:** `_headless_command` picks the `workspace-write` sandbox when the request has an edit or write tool, else `read-only`, and builds `codex exec --model <m> --sandbox <s> --json -` with the prompt on stdin and an empty environment, in [`codex_adapter.py:229-257`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L229-L257). A missing executable is reported by the base class ([`ai_tool_adapter.py:344-371`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L344-L371)).
9. **Version:** `_version` of the base runs the executable with the version option and a timeout (Codex sets 10 seconds, [`codex_adapter.py:133`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L133)), gives `None` on a non-zero exit, and reads the first non-empty line of stdout, then of stderr ([`ai_tool_adapter.py:119-145`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L119-L145)). `check_available` catches a failing process ([`ai_tool_adapter.py:310-315`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L310-L315)).
10. **Lacks:** the three lacks are listed in [`codex_adapter.py:298-320`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L298-L320).
11. **Reading the output:** `read_output` delegates ([`codex_adapter.py:322-333`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L322-L333)) to `CodexOutputReader.read` ([`output_reader.py:186-211`](../../../src/hscaffold/adapters/ai/codex/outputs/output_reader.py#L186-L211)): a non-zero exit is refused ([`output_reader.py:200-202`](../../../src/hscaffold/adapters/ai/codex/outputs/output_reader.py#L200-L202)); `_events` parses each line and refuses bad JSON, a non-object or a failure event ([`output_reader.py:70-100`](../../../src/hscaffold/adapters/ai/codex/outputs/output_reader.py#L70-L100)); `_text` takes the last agent message ([`output_reader.py:102-127`](../../../src/hscaffold/adapters/ai/codex/outputs/output_reader.py#L102-L127)); `_tokens` adds the usage of completed turns ([`output_reader.py:146-164`](../../../src/hscaffold/adapters/ai/codex/outputs/output_reader.py#L146-L164)); `_result` reads a JSON object from the text ([`output_reader.py:166-180`](../../../src/hscaffold/adapters/ai/codex/outputs/output_reader.py#L166-L180)). An invalid output becomes `SEAdapterOutputUnreadable` ([`output_reader.py:205-209`](../../../src/hscaffold/adapters/ai/codex/outputs/output_reader.py#L205-L209)). No error quotes the output.

```mermaid
flowchart LR
    R[registry: pyproject.toml] --> C[CodexAdapter]
    C --> E[_entries] --> F[_files] & T[templates]
    C --> H[_headless_command]
    C --> O[CodexOutputReader]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [16](../../../pyproject.toml#L16) | +1 | −0 |
| [`src/hscaffold/adapters/ai/README.md`](../../../src/hscaffold/adapters/ai/README.md) | Modified | [1-3](../../../src/hscaffold/adapters/ai/README.md#L1), [5-10](../../../src/hscaffold/adapters/ai/README.md#L5), [12-138](../../../src/hscaffold/adapters/ai/README.md#L12) | +136 | −3 |
| [`src/hscaffold/adapters/ai/ai_tool_adapter.py`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py) | Modified | [9](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L9), [42-45](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L42), [59-62](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L59), [115](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L115), [117](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L117), [120](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L120), [123](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L123), [126](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L126), [128-145](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L128), [393](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L393), [395](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L395), [removed after 110](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L110), [removed after 118](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L118), [removed after 388](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L388) | +34 | −9 |
| [`src/hscaffold/adapters/ai/claude_code/README.md`](../../../src/hscaffold/adapters/ai/claude_code/README.md) | Modified | [89-91](../../../src/hscaffold/adapters/ai/claude_code/README.md#L89), [103-105](../../../src/hscaffold/adapters/ai/claude_code/README.md#L103), [110](../../../src/hscaffold/adapters/ai/claude_code/README.md#L110), [196-197](../../../src/hscaffold/adapters/ai/claude_code/README.md#L196) | +9 | −4 |
| [`src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py) | Modified | [removed after 4](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L4), [removed after 53](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L53), [removed after 120](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L120), [removed after 220](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L220), [removed after 404](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py#L404) | +0 | −42 |
| [`src/hscaffold/adapters/ai/codex/README.md`](../../../src/hscaffold/adapters/ai/codex/README.md) | Modified | [1-3](../../../src/hscaffold/adapters/ai/codex/README.md#L1), [5-9](../../../src/hscaffold/adapters/ai/codex/README.md#L5), [11-193](../../../src/hscaffold/adapters/ai/codex/README.md#L11) | +191 | −3 |
| [`src/hscaffold/adapters/ai/codex/codex_adapter.py`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py) | Added | [1-333](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L1) | +333 | −0 |
| [`src/hscaffold/adapters/ai/codex/outputs/__init__.py`](../../../src/hscaffold/adapters/ai/codex/outputs/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapters/ai/codex/outputs/output_reader.py`](../../../src/hscaffold/adapters/ai/codex/outputs/output_reader.py) | Added | [1-211](../../../src/hscaffold/adapters/ai/codex/outputs/output_reader.py#L1) | +211 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/AGENTS.md`](../../../src/hscaffold/adapters/ai/codex/templates/AGENTS.md) | Added | [1-5](../../../src/hscaffold/adapters/ai/codex/templates/AGENTS.md#L1) | +5 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/agents/doc-writer.toml`](../../../src/hscaffold/adapters/ai/codex/templates/agents/doc-writer.toml) | Added | [1-4](../../../src/hscaffold/adapters/ai/codex/templates/agents/doc-writer.toml#L1) | +4 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/agents/efficiency-analyst.toml`](../../../src/hscaffold/adapters/ai/codex/templates/agents/efficiency-analyst.toml) | Added | [1-4](../../../src/hscaffold/adapters/ai/codex/templates/agents/efficiency-analyst.toml#L1) | +4 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/agents/explainer.toml`](../../../src/hscaffold/adapters/ai/codex/templates/agents/explainer.toml) | Added | [1-4](../../../src/hscaffold/adapters/ai/codex/templates/agents/explainer.toml#L1) | +4 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/agents/frontend-implementer.toml`](../../../src/hscaffold/adapters/ai/codex/templates/agents/frontend-implementer.toml) | Added | [1-4](../../../src/hscaffold/adapters/ai/codex/templates/agents/frontend-implementer.toml#L1) | +4 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/agents/implementer.toml`](../../../src/hscaffold/adapters/ai/codex/templates/agents/implementer.toml) | Added | [1-4](../../../src/hscaffold/adapters/ai/codex/templates/agents/implementer.toml#L1) | +4 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/agents/integrator.toml`](../../../src/hscaffold/adapters/ai/codex/templates/agents/integrator.toml) | Added | [1-4](../../../src/hscaffold/adapters/ai/codex/templates/agents/integrator.toml#L1) | +4 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/agents/planner.toml`](../../../src/hscaffold/adapters/ai/codex/templates/agents/planner.toml) | Added | [1-4](../../../src/hscaffold/adapters/ai/codex/templates/agents/planner.toml#L1) | +4 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/agents/reviewer.toml`](../../../src/hscaffold/adapters/ai/codex/templates/agents/reviewer.toml) | Added | [1-4](../../../src/hscaffold/adapters/ai/codex/templates/agents/reviewer.toml#L1) | +4 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/agents/runner.toml`](../../../src/hscaffold/adapters/ai/codex/templates/agents/runner.toml) | Added | [1-4](../../../src/hscaffold/adapters/ai/codex/templates/agents/runner.toml#L1) | +4 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/agents/scribe.toml`](../../../src/hscaffold/adapters/ai/codex/templates/agents/scribe.toml) | Added | [1-4](../../../src/hscaffold/adapters/ai/codex/templates/agents/scribe.toml#L1) | +4 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/agents/test-writer.toml`](../../../src/hscaffold/adapters/ai/codex/templates/agents/test-writer.toml) | Added | [1-4](../../../src/hscaffold/adapters/ai/codex/templates/agents/test-writer.toml#L1) | +4 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/agents/ticket-writer.toml`](../../../src/hscaffold/adapters/ai/codex/templates/agents/ticket-writer.toml) | Added | [1-4](../../../src/hscaffold/adapters/ai/codex/templates/agents/ticket-writer.toml#L1) | +4 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/agents/verifier.toml`](../../../src/hscaffold/adapters/ai/codex/templates/agents/verifier.toml) | Added | [1-4](../../../src/hscaffold/adapters/ai/codex/templates/agents/verifier.toml#L1) | +4 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/config.toml`](../../../src/hscaffold/adapters/ai/codex/templates/config.toml) | Added | [1-5](../../../src/hscaffold/adapters/ai/codex/templates/config.toml#L1) | +5 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/hooks.json`](../../../src/hscaffold/adapters/ai/codex/templates/hooks.json) | Added | [1](../../../src/hscaffold/adapters/ai/codex/templates/hooks.json#L1) | +1 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/rules/hscaffold.rules`](../../../src/hscaffold/adapters/ai/codex/templates/rules/hscaffold.rules) | Added | [1-6](../../../src/hscaffold/adapters/ai/codex/templates/rules/hscaffold.rules#L1) | +6 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/skills/board/SKILL.md`](../../../src/hscaffold/adapters/ai/codex/templates/skills/board/SKILL.md) | Added | [1-6](../../../src/hscaffold/adapters/ai/codex/templates/skills/board/SKILL.md#L1) | +6 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`](../../../src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md) | Added | [1-6](../../../src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md#L1) | +6 | −0 |
| [`src/hscaffold/adapters/ai/codex/templates/skills/release/SKILL.md`](../../../src/hscaffold/adapters/ai/codex/templates/skills/release/SKILL.md) | Added | [1-6](../../../src/hscaffold/adapters/ai/codex/templates/skills/release/SKILL.md#L1) | +6 | −0 |
| [`tests/adapters/ai/codex/codex_adapter/test_codex_adapter_files.py`](../../../tests/adapters/ai/codex/codex_adapter/test_codex_adapter_files.py) | Added | [1-197](../../../tests/adapters/ai/codex/codex_adapter/test_codex_adapter_files.py#L1) | +197 | −0 |
| [`tests/adapters/ai/codex/codex_adapter/test_codex_adapter_headless.py`](../../../tests/adapters/ai/codex/codex_adapter/test_codex_adapter_headless.py) | Added | [1-99](../../../tests/adapters/ai/codex/codex_adapter/test_codex_adapter_headless.py#L1) | +99 | −0 |
| [`tests/adapters/ai/codex/codex_adapter/test_codex_adapter_lacks.py`](../../../tests/adapters/ai/codex/codex_adapter/test_codex_adapter_lacks.py) | Added | [1-84](../../../tests/adapters/ai/codex/codex_adapter/test_codex_adapter_lacks.py#L1) | +84 | −0 |
| [`tests/adapters/ai/codex/codex_adapter/test_codex_adapter_registration.py`](../../../tests/adapters/ai/codex/codex_adapter/test_codex_adapter_registration.py) | Added | [1-74](../../../tests/adapters/ai/codex/codex_adapter/test_codex_adapter_registration.py#L1) | +74 | −0 |
| [`tests/adapters/ai/codex/codex_adapter/test_codex_adapter_scopes.py`](../../../tests/adapters/ai/codex/codex_adapter/test_codex_adapter_scopes.py) | Added | [1-70](../../../tests/adapters/ai/codex/codex_adapter/test_codex_adapter_scopes.py#L1) | +70 | −0 |
| [`tests/adapters/ai/codex/outputs/test_output_reader.py`](../../../tests/adapters/ai/codex/outputs/test_output_reader.py) | Added | [1-105](../../../tests/adapters/ai/codex/outputs/test_output_reader.py#L1) | +105 | −0 |
| [`tests/adapters/ai/shared_ai_tool_adapter.py`](../../../tests/adapters/ai/shared_ai_tool_adapter.py) | Added | [1-61](../../../tests/adapters/ai/shared_ai_tool_adapter.py#L1) | +61 | −0 |
| [`tests/adapters/ai/test_ai_tool_adapter.py`](../../../tests/adapters/ai/test_ai_tool_adapter.py) | Modified | [5-6](../../../tests/adapters/ai/test_ai_tool_adapter.py#L5), [8](../../../tests/adapters/ai/test_ai_tool_adapter.py#L8), [15-16](../../../tests/adapters/ai/test_ai_tool_adapter.py#L15), [33](../../../tests/adapters/ai/test_ai_tool_adapter.py#L33), [43-56](../../../tests/adapters/ai/test_ai_tool_adapter.py#L43), [233-285](../../../tests/adapters/ai/test_ai_tool_adapter.py#L233) | +73 | −1 |
| **37 files** | | | **+1765** | **−62** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml), line [`16`](../../../pyproject.toml#L16): the `codex` entry point, so the registry and the contract suite find the adapter.
- [`codex_adapter.py`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py), lines [`25-333`](../../../src/hscaffold/adapters/ai/codex/codex_adapter.py#L25-L333): the adapter, described above. It only declares its data and what is Codex's own.
- [`ai_tool_adapter.py`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py), lines [`59-62`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L59-L62), [`111-145`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L111-L145) and [`389-395`](../../../src/hscaffold/adapters/ai/ai_tool_adapter.py#L389-L395): `_tier_models`, `_version` and `forbidden_actions` moved here from the adapters, with the data they read as class variables. Added at the owner's code review, so the next adapters do not copy them.
- [`claude_code_adapter.py`](../../../src/hscaffold/adapters/ai/claude_code/claude_code_adapter.py): its own `_tier_models`, `_version`, `forbidden_actions` and `VERSION_TIMEOUT_S` are removed. Its version reading is now the base one, so a non-zero exit gives no version and stderr is read when stdout is empty.
- [`src/hscaffold/adapters/ai/README.md`](../../../src/hscaffold/adapters/ai/README.md) and [`claude_code/README.md`](../../../src/hscaffold/adapters/ai/claude_code/README.md): the ai README, a stub, is rewritten in the root shape and describes the shared logic. The Claude Code README points to it and its class diagram shows the inherited methods.
- [`tests/adapters/ai/test_ai_tool_adapter.py`](../../../tests/adapters/ai/test_ai_tool_adapter.py) and [`shared_ai_tool_adapter.py`](../../../tests/adapters/ai/shared_ai_tool_adapter.py): tests of the shared version, tier copy and forbidden actions, with real stand-in scripts ([`test_ai_tool_adapter.py:43-54`](../../../tests/adapters/ai/test_ai_tool_adapter.py#L43-L54)), and a test that no adapter writes the helpers again ([`test_ai_tool_adapter.py:280-282`](../../../tests/adapters/ai/test_ai_tool_adapter.py#L280-L282)). The stub adapter sits in its own file.
- [`outputs/output_reader.py`](../../../src/hscaffold/adapters/ai/codex/outputs/output_reader.py) and [`outputs/__init__.py`](../../../src/hscaffold/adapters/ai/codex/outputs/__init__.py): the reader of the JSON Lines output, kept in its own folder as one class per entity.
- [`templates/`](../../../src/hscaffold/adapters/ai/codex/templates/): the files the adapter installs: `AGENTS.md`, 13 agent TOML files, 3 skills, `config.toml`, `hooks.json` and `rules/hscaffold.rules`.
- [`README.md`](../../../src/hscaffold/adapters/ai/codex/README.md), lines [`5-192`](../../../src/hscaffold/adapters/ai/codex/README.md#L5-L192): the folder's README, with its Status note, scope, lacks table and graph.
- [`tests/adapters/ai/codex/`](../../../tests/adapters/ai/codex/): tests for files, headless command, lacks, registration, scopes and the output reader.
- [`tests-evidences/`](tests-evidences/), [`TICKET.md`](TICKET.md), [`PLAN.md`](PLAN.md) and [`PROGRESS.md`](PROGRESS.md): the ticket's own records.

## 🧪 How to test it

```bash
uv run pytest tests/adapters/ai/codex -n 2
uv run pytest tests/contracts/ai_adapters -n 2
uv run pytest tests/conventions -n 2
```

The first runs the adapter's own tests, the second the shared contract on every registered adapter, the third the conventions.

## 🧾 Evidence

- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [mypy](tests-evidences/mypy.txt): no issues in 518 source files.
- [pytest](tests-evidences/pytest.txt): 2941 passed, 10 skipped, written after the last source change.
- [harness pytest](tests-evidences/pytest-harness.txt): 2563 passed.
- [Merge onto develop](tests-evidences/onto-develop.txt): checks ran on the ticket merged onto `origin/develop`.
- [Plan view](tests-evidences/plan-view.txt), [ticket references](tests-evidences/ticket-refs.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- K12: the version is stripped of surrounding whitespace, as the existing adapters do. This keeps the previous behaviour.
- K12: the stand-in version executables are Python scripts with a `sys.executable` shebang, made executable. This follows AGENT.md: a real process, no `unittest.mock`.
- K13: `ClaudeCodeAdapter` now uses the base's `_version`, which reads stderr when stdout is empty, uses UTF-8 and gives `None` on a non-zero exit. The approved brief of K13 asks for this. `check_available` still reports `installed=True`, so the change only makes the version stricter.
- K14: the ai README was a stub, so it was rewritten in the root-README shape. `readmes.py check` requires that shape, and the ai, claude_code and codex READMEs now pass it.
- K14: the Claude Code version timeout is the base default of 30 seconds. This is the same value `ClaudeCodeAdapter` had before.
- K14: the antigravity, cursor and gemini READMEs were not touched. They belong to T1.08, T1.09 and T1.12, and their failures under `readmes.py check` come from before this ticket.
- K14: the redrawn `.graphify` files do not appear in `ticket_tree.py diff`. `ticket_tree.py finish` redraws the graphs of the README folders above the changes in its clean tree and commits them from there, so the codex README's graph link will resolve in the commit.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`output_reader.py`](../../../src/hscaffold/adapters/ai/codex/outputs/output_reader.py), [`test_output_reader.py`](../../../tests/adapters/ai/codex/outputs/test_output_reader.py) | `CodexOutputReader.ADAPTER_ID` repeats `CodexAdapter.ID` ("codex"). Pass the adapter id to the reader's constructor, or read it from one constant, so the two cannot drift apart when T1.08, T1.09 and T1.12 copy the pattern. |
| [`src/hscaffold/adapters/ai/README.md`](../../../src/hscaffold/adapters/ai/README.md) | In Business logic, the forbidden-actions example names "a release", but neither adapter's `FORBIDDEN_ACTIONS` holds one (they hold the six git verbs). "Nothing enforces it yet" is also only partly true, because Codex's generated `.codex/rules/hscaffold.rules` already forbids those verbs. Reword both. In the class diagram, mark `_version` and `_tier_models` as private (`-`), not public (`+`). |
| [`planner.toml`](../../../src/hscaffold/adapters/ai/codex/templates/agents/planner.toml), [`reviewer.toml`](../../../src/hscaffold/adapters/ai/codex/templates/agents/reviewer.toml) | Each agent template hard-codes its model, which repeats `TIER_MODELS` and `AGENT_TIERS`. `test_an_agent_is_toml_with_its_name_model_and_description` stops the two from drifting apart. Rendering the model from the adapter's data would remove the 13 copies, and it can wait for T1.11, which manages the settings key by key. |
