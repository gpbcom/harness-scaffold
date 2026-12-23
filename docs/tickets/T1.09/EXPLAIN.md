# 🎫 T1.09: Cursor adapter

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Adds the adapter for Cursor and its `grok` command line, at project scope only, listing 13 files: `AGENTS.md`, 8 under `.cursor/` and 4 under `.grok/`.
- Builds a headless command when the `grok` executable is installed, and reports its absence while still listing every file.
- Declares three lacks with their replacements (structured output, model tiers, tool limits), so none is dropped silently.
- Reads the output of a headless run as plain text, and as the result when that text is one JSON object.

## 🏗️ How it works

1. **The adapter declares what it is:** its identifier, executable `grok`, capabilities and the table of 13 files (kind, name, path, template id, repository-only) are class constants in [`cursor_adapter.py:49-106`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py#L49-L106).
2. **The project scope:** `scopes()` returns the project scope only, so the global scope is refused by the base class with the supported scope named, in [`cursor_adapter.py:240-246`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py#L240-L246).
3. **The files are listed:** `_files` builds one `FileSpec` per row of `TEMPLATES`, in order, without reading the configuration, in [`cursor_adapter.py:183-204`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py#L183-L204).
4. **The paths are resolved:** `_target_path` looks the row up first, then falls back to a path per kind, and refuses an unknown kind with an error log, in [`cursor_adapter.py:140-181`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py#L140-L181).
5. **The templates are rendered:** each row names a template of the adapter's own folder, catalogued in [`templates.yaml`](../../../src/hscaffold/adapters/ai/cursor/templates/templates.yaml). The guard hooks set `failClosed` ([`cursor/hooks.json:7`](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/hooks.json#L7), [`grok/hooks/hscaffold.json:7`](../../../src/hscaffold/adapters/ai/cursor/templates/grok/hooks/hscaffold.json#L7)) and the deny list of [`grok/config.toml:2`](../../../src/hscaffold/adapters/ai/cursor/templates/grok/config.toml#L2) repeats the six forbidden git writes of [`cursor_adapter.py:99-106`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py#L99-L106).
6. **The lacks:** `lacks()` turns the `LACKS` rows into `Lack` objects, in [`cursor_adapter.py:272-281`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py#L272-L281); every tier maps to `default` ([`cursor_adapter.py:94-98`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py#L94-L98)).
7. **The headless command:** while Q9 is open, `_headless_command` returns the executable alone with the prompt on stdin, in [`cursor_adapter.py:217-234`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py#L217-L234), and `_version` runs nothing, in [`cursor_adapter.py:206-215`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py#L206-L215).
8. **The output is read:** `read_output` hands over to [`output_reader.py:76-103`](../../../src/hscaffold/adapters/ai/cursor/outputs/output_reader.py#L76-L103): a non-zero exit or empty text is refused, and `_result` ([`output_reader.py:56-70`](../../../src/hscaffold/adapters/ai/cursor/outputs/output_reader.py#L56-L70)) keeps the text as the result when it is one JSON object. Stdout and stderr are never logged.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/adapters/ai/cursor/README.md`](../../../src/hscaffold/adapters/ai/cursor/README.md) | Modified | [1-3](../../../src/hscaffold/adapters/ai/cursor/README.md#L1), [5-10](../../../src/hscaffold/adapters/ai/cursor/README.md#L5), [12-182](../../../src/hscaffold/adapters/ai/cursor/README.md#L12) | +180 | −3 |
| [`src/hscaffold/adapters/ai/cursor/cursor_adapter.py`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py) | Added | [1-294](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py#L1) | +294 | −0 |
| [`src/hscaffold/adapters/ai/cursor/outputs/__init__.py`](../../../src/hscaffold/adapters/ai/cursor/outputs/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapters/ai/cursor/outputs/output_reader.py`](../../../src/hscaffold/adapters/ai/cursor/outputs/output_reader.py) | Added | [1-103](../../../src/hscaffold/adapters/ai/cursor/outputs/output_reader.py#L1) | +103 | −0 |
| [`src/hscaffold/adapters/ai/cursor/templates/AGENTS.md`](../../../src/hscaffold/adapters/ai/cursor/templates/AGENTS.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/cursor/templates/AGENTS.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/cursor/templates/cursor/agents/implementer.md`](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/agents/implementer.md) | Added | [1-9](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/agents/implementer.md#L1) | +9 | −0 |
| [`src/hscaffold/adapters/ai/cursor/templates/cursor/agents/planner.md`](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/agents/planner.md) | Added | [1-9](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/agents/planner.md#L1) | +9 | −0 |
| [`src/hscaffold/adapters/ai/cursor/templates/cursor/commands/ticket-plan.md`](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/commands/ticket-plan.md) | Added | [1-5](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/commands/ticket-plan.md#L1) | +5 | −0 |
| [`src/hscaffold/adapters/ai/cursor/templates/cursor/commands/ticket-run.md`](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/commands/ticket-run.md) | Added | [1-5](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/commands/ticket-run.md#L1) | +5 | −0 |
| [`src/hscaffold/adapters/ai/cursor/templates/cursor/hooks.json`](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/hooks.json) | Added | [1-21](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/hooks.json#L1) | +21 | −0 |
| [`src/hscaffold/adapters/ai/cursor/templates/cursor/mcp.json`](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/mcp.json) | Added | [1-3](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/mcp.json#L1) | +3 | −0 |
| [`src/hscaffold/adapters/ai/cursor/templates/cursor/rules/hscaffold.mdc`](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/rules/hscaffold.mdc) | Added | [1-9](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/rules/hscaffold.mdc#L1) | +9 | −0 |
| [`src/hscaffold/adapters/ai/cursor/templates/cursor/skills/hscaffold/SKILL.md`](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/skills/hscaffold/SKILL.md) | Added | [1-10](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/skills/hscaffold/SKILL.md#L1) | +10 | −0 |
| [`src/hscaffold/adapters/ai/cursor/templates/grok/config.toml`](../../../src/hscaffold/adapters/ai/cursor/templates/grok/config.toml) | Added | [1-4](../../../src/hscaffold/adapters/ai/cursor/templates/grok/config.toml#L1) | +4 | −0 |
| [`src/hscaffold/adapters/ai/cursor/templates/grok/hooks/hscaffold.json`](../../../src/hscaffold/adapters/ai/cursor/templates/grok/hooks/hscaffold.json) | Added | [1-21](../../../src/hscaffold/adapters/ai/cursor/templates/grok/hooks/hscaffold.json#L1) | +21 | −0 |
| [`src/hscaffold/adapters/ai/cursor/templates/grok/rules/hscaffold.md`](../../../src/hscaffold/adapters/ai/cursor/templates/grok/rules/hscaffold.md) | Added | [1-6](../../../src/hscaffold/adapters/ai/cursor/templates/grok/rules/hscaffold.md#L1) | +6 | −0 |
| [`src/hscaffold/adapters/ai/cursor/templates/grok/skills/hscaffold/SKILL.md`](../../../src/hscaffold/adapters/ai/cursor/templates/grok/skills/hscaffold/SKILL.md) | Added | [1-10](../../../src/hscaffold/adapters/ai/cursor/templates/grok/skills/hscaffold/SKILL.md#L1) | +10 | −0 |
| [`src/hscaffold/adapters/ai/cursor/templates/templates.yaml`](../../../src/hscaffold/adapters/ai/cursor/templates/templates.yaml) | Added | [1-92](../../../src/hscaffold/adapters/ai/cursor/templates/templates.yaml#L1) | +92 | −0 |
| [`tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_contract.py`](../../../tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_contract.py) | Added | [1-55](../../../tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_contract.py#L1) | +55 | −0 |
| [`tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_files.py`](../../../tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_files.py) | Added | [1-97](../../../tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_files.py#L1) | +97 | −0 |
| [`tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_headless.py`](../../../tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_headless.py) | Added | [1-87](../../../tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_headless.py#L1) | +87 | −0 |
| [`tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_lacks.py`](../../../tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_lacks.py) | Added | [1-129](../../../tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_lacks.py#L1) | +129 | −0 |
| [`tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_scopes.py`](../../../tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_scopes.py) | Added | [1-130](../../../tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_scopes.py#L1) | +130 | −0 |
| [`tests/adapters/ai/cursor/outputs/test_output_reader.py`](../../../tests/adapters/ai/cursor/outputs/test_output_reader.py) | Added | [1-56](../../../tests/adapters/ai/cursor/outputs/test_output_reader.py#L1) | +56 | −0 |
| [`tests/adapters/ai/cursor/templates/test_templates_catalog.py`](../../../tests/adapters/ai/cursor/templates/test_templates_catalog.py) | Added | [1-76](../../../tests/adapters/ai/cursor/templates/test_templates_catalog.py#L1) | +76 | −0 |
| [`tests/adapters/ai/cursor/templates/test_templates_generation.py`](../../../tests/adapters/ai/cursor/templates/test_templates_generation.py) | Added | [1-61](../../../tests/adapters/ai/cursor/templates/test_templates_generation.py#L1) | +61 | −0 |
| [`tests/adapters/ai/cursor/templates/test_templates_rendering.py`](../../../tests/adapters/ai/cursor/templates/test_templates_rendering.py) | Added | [1-127](../../../tests/adapters/ai/cursor/templates/test_templates_rendering.py#L1) | +127 | −0 |
| **27 files** | | | **+1606** | **−3** |
<!-- /changes -->

- [`cursor_adapter.py`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py), lines [`24-294`](../../../src/hscaffold/adapters/ai/cursor/cursor_adapter.py#L24-L294): the adapter on the base class, with the file table, lacks and headless command.
- [`outputs/output_reader.py`](../../../src/hscaffold/adapters/ai/cursor/outputs/output_reader.py): the plain-text reader, with its package marker [`outputs/__init__.py`](../../../src/hscaffold/adapters/ai/cursor/outputs/__init__.py).
- [`templates/`](../../../src/hscaffold/adapters/ai/cursor/templates/templates.yaml): the 13 templates and their catalogue `templates.yaml`, kept in the adapter's own folder as REQ-T05-05 states.
- [`README.md`](../../../src/hscaffold/adapters/ai/cursor/README.md): the folder's documentation, with its tree, the three lacks and the status callout.
- [`tests/adapters/ai/cursor/cursor_adapter/`](../../../tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_contract.py): contract, files, headless, lacks and scopes tests.
- [`tests/adapters/ai/cursor/outputs/test_output_reader.py`](../../../tests/adapters/ai/cursor/outputs/test_output_reader.py): the reader, including that a planted token never reaches the logs.
- [`tests/adapters/ai/cursor/templates/`](../../../tests/adapters/ai/cursor/templates/test_templates_catalog.py): the catalogue equals `TEMPLATES`, and each template renders through the real renderer into a manifest ([generation](../../../tests/adapters/ai/cursor/templates/test_templates_generation.py), [rendering](../../../tests/adapters/ai/cursor/templates/test_templates_rendering.py)).

## 🧪 How to test it

```bash
uv run pytest tests/adapters/ai/cursor -n 2
uv run pytest tests/conventions -n 2
uv run mypy src/hscaffold/adapters/ai/cursor
```

The first runs the contract tests and the adapter's own, the second the `pack-adapter-imports` rule among others.

## 🧾 Evidence

- [Tests](tests-evidences/pytest.txt): 3116 passed, 10 skipped.
- [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt).
- [Merged onto develop](tests-evidences/onto-develop.txt), [start rule](tests-evidences/structure-with-open-tickets.txt), [ticket references](tests-evidences/ticket-refs.txt).
- [Plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- K12: the README names `grok` as the command line, matching `EXECUTABLE` and REQ-T05-05.
- K12: the README says T1.11 registers the adapter as `cursor`, as T1.11's ticket states.
- K12: the three lacks come from `LACKS`, and the guards set `failClosed` with the deny list repeating `FORBIDDEN_ACTIONS`.
- K06: `templates.yaml` entries typed `Dict[str, str]` in the generation and rendering tests (test code only).
- Q9 is open: the headless command is the executable alone, the prompt on stdin, `_version` runs nothing.
- Q14 is open: both `.cursor/` and `.grok/` are written.
- `FileKind` has no MCP kind, so `.cursor/mcp.json` and `.grok/config.toml` are typed `PERMISSIONS`.
- `.grok/agents/` is not written, as its format is undocumented and Grok Build reads `.cursor/agents/`.
- Tiers, structured output and tool limits are lacks, every tier on `default`.
- Criterion 3 is checked at the adapter level; the doctor's wording belongs to T1.10.
- `AGENTS.md` is also written by Codex: which adapter writes it when both are chosen is left to T1.10.
- Registration under `hscaffold.ai_tools` moved to T1.11 by the owner on 2026-12-06.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`README.md`](../../../src/hscaffold/adapters/ai/cursor/README.md) | The forbidden actions are wrongly attributed to D7, which only chooses the tools of the first release: cite REQ-T13-09 criterion 2, REQ-T08-04 or `FORBIDDEN_ACTIONS`, or drop it. Also reword "the adapters of the first release", which leaves Cursor out. Owner: K12 |
| [`cursor/hooks.json`](../../../src/hscaffold/adapters/ai/cursor/templates/cursor/hooks.json), [`grok/hooks/hscaffold.json`](../../../src/hscaffold/adapters/ai/cursor/templates/grok/hooks/hscaffold.json) | Grok reads `.cursor/` and `.grok/`, so each hook runs twice. REQ-T13-09 criterion 5 needs idempotent hook commands: write it down for T1.10/T1.11, with a test. Owner: K09 |
| [`test_templates_catalog.py`](../../../tests/adapters/ai/cursor/templates/test_templates_catalog.py), [`test_templates_rendering.py`](../../../tests/adapters/ai/cursor/templates/test_templates_rendering.py), [`test_templates_generation.py`](../../../tests/adapters/ai/cursor/templates/test_templates_generation.py) | Each loads `templates.yaml` itself with different typing. Move one loader into a `helpers.py`. Owner: K06 |
| [`test_cursor_adapter_lacks.py`](../../../tests/adapters/ai/cursor/cursor_adapter/test_cursor_adapter_lacks.py), [`test_output_reader.py`](../../../tests/adapters/ai/cursor/outputs/test_output_reader.py) | `_tree`, `_paths` and `SECRET` sit at module level: move them into the test class or a `helpers.py`. Owner: K01, K04 |
| [`.graphify/`](../../../src/hscaffold/adapters/ai/cursor/README.md) | The cursor folder's graph is not in the ticket's recorded paths: check the README's graph link resolves once merged |
