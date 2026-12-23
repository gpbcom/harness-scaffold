# 🎫 T1.08: Gemini CLI adapter

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Adds the Gemini CLI adapter: it says which files Gemini CLI needs at the project scope (`GEMINI.md` and `.gemini/`) and at the global scope (`~/.gemini`), and writes none itself.
- Keeps what belongs to one repository (the hooks and permissions in `settings.json`) out of the global scope.
- Builds the `gemini -p` command line for a request, with the model of its tier and the tools it may use, and reads the JSON answer back.
- Reports the one thing Gemini CLI lacks, the structured output, with what replaces it.
- Ships minimal templates and a `templates.yaml` catalogue beside the adapter.

## 🏗️ How it works

1. **Declare the scopes:** `scopes()` returns the project scope (root `.`, six kinds) then the global scope (root `~/.gemini`, four kinds: instructions, agents, skills, commands), in [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:233-242`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L233-L242). The kinds come from the class variables at [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:66-79`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L66-L79).
2. **List the files of a scope:** `_files` walks the `TEMPLATES` table ([`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:82-90`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L82-L90)) and keeps the kinds the scope holds, dropping a repository-only file at the global scope, in [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:168-192`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L168-L192).
3. **Compute each path:** `_target_path` maps a kind to its path with a `match` ([`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:132-166`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L132-L166)). The project scope adds the `.gemini/` prefix, `settings.json` always stays below `.gemini/`, and a kind Gemini CLI does not have raises `SEAdapterKindUnsupported`.
4. **Choose the files that exist:** the instruction files are `GEMINI.md`, `.gemini/GEMINI.md` and the agents, found read-only by [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:244-259`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L244-L259).
5. **Build the headless command:** `_headless_command` puts `-p <prompt>`, `--model <model of the tier>` and `--output-format json` first, then `--allowed-tools` with the Gemini names of the request's tools, without duplicates, and nothing on standard input, in [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:194-227`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L194-L227). The models and names are the tables at [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:91-102`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L91-L102).
6. **Read the answer:** `read_output` hands the output to `GeminiOutputReader` ([`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:276-287`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L276-L287)). Its `read` refuses a non-zero exit code ([`src/hscaffold/adapters/ai/gemini/outputs/output_reader.py:144-146`](../../../src/hscaffold/adapters/ai/gemini/outputs/output_reader.py#L144-L146)), parses one JSON object and refuses a non-null `error` ([`src/hscaffold/adapters/ai/gemini/outputs/output_reader.py:62-85`](../../../src/hscaffold/adapters/ai/gemini/outputs/output_reader.py#L62-L85)), requires a string `response` ([`src/hscaffold/adapters/ai/gemini/outputs/output_reader.py:148-151`](../../../src/hscaffold/adapters/ai/gemini/outputs/output_reader.py#L148-L151)), takes a JSON object in the response as the `result` ([`src/hscaffold/adapters/ai/gemini/outputs/output_reader.py:110-124`](../../../src/hscaffold/adapters/ai/gemini/outputs/output_reader.py#L110-L124)) and sums the tokens of each model, ignoring a bool ([`src/hscaffold/adapters/ai/gemini/outputs/output_reader.py:87-108`](../../../src/hscaffold/adapters/ai/gemini/outputs/output_reader.py#L87-L108)). The exception never quotes the output.
7. **Report the lack:** `lacks()` lists the structured output with its replacement and message, in [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:261-274`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L261-L274).
8. **Write the files:** the templates are rendered and written by the engine's `Generation`, not by the adapter. The catalogue [`src/hscaffold/adapters/ai/gemini/templates/templates.yaml`](../../../src/hscaffold/adapters/ai/gemini/templates/templates.yaml#L1) repeats the list of [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:82-90`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L82-L90), and a test keeps the two equal. [`settings.json`](../../../src/hscaffold/adapters/ai/gemini/templates/settings.json#L1) refuses the git writes as `run_shell_command(...)` ([`src/hscaffold/adapters/ai/gemini/templates/settings.json:3-10`](../../../src/hscaffold/adapters/ai/gemini/templates/settings.json#L3-L10)) and wires the two hooks ([`src/hscaffold/adapters/ai/gemini/templates/settings.json:12-35`](../../../src/hscaffold/adapters/ai/gemini/templates/settings.json#L12-L35)).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/adapters/ai/gemini/README.md`](../../../src/hscaffold/adapters/ai/gemini/README.md) | Modified | [1-3](../../../src/hscaffold/adapters/ai/gemini/README.md#L1), [5-9](../../../src/hscaffold/adapters/ai/gemini/README.md#L5), [11-194](../../../src/hscaffold/adapters/ai/gemini/README.md#L11) | +192 | −3 |
| [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py) | Added | [1-287](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L1) | +287 | −0 |
| [`src/hscaffold/adapters/ai/gemini/outputs/__init__.py`](../../../src/hscaffold/adapters/ai/gemini/outputs/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapters/ai/gemini/outputs/output_reader.py`](../../../src/hscaffold/adapters/ai/gemini/outputs/output_reader.py) | Added | [1-158](../../../src/hscaffold/adapters/ai/gemini/outputs/output_reader.py#L1) | +158 | −0 |
| [`src/hscaffold/adapters/ai/gemini/templates/GEMINI.md`](../../../src/hscaffold/adapters/ai/gemini/templates/GEMINI.md) | Added | [1-8](../../../src/hscaffold/adapters/ai/gemini/templates/GEMINI.md#L1) | +8 | −0 |
| [`src/hscaffold/adapters/ai/gemini/templates/agents/implementer.md`](../../../src/hscaffold/adapters/ai/gemini/templates/agents/implementer.md) | Added | [1-16](../../../src/hscaffold/adapters/ai/gemini/templates/agents/implementer.md#L1) | +16 | −0 |
| [`src/hscaffold/adapters/ai/gemini/templates/agents/planner.md`](../../../src/hscaffold/adapters/ai/gemini/templates/agents/planner.md) | Added | [1-13](../../../src/hscaffold/adapters/ai/gemini/templates/agents/planner.md#L1) | +13 | −0 |
| [`src/hscaffold/adapters/ai/gemini/templates/commands/ticket-plan.toml`](../../../src/hscaffold/adapters/ai/gemini/templates/commands/ticket-plan.toml) | Added | [1-2](../../../src/hscaffold/adapters/ai/gemini/templates/commands/ticket-plan.toml#L1) | +2 | −0 |
| [`src/hscaffold/adapters/ai/gemini/templates/commands/ticket-run.toml`](../../../src/hscaffold/adapters/ai/gemini/templates/commands/ticket-run.toml) | Added | [1-2](../../../src/hscaffold/adapters/ai/gemini/templates/commands/ticket-run.toml#L1) | +2 | −0 |
| [`src/hscaffold/adapters/ai/gemini/templates/settings.json`](../../../src/hscaffold/adapters/ai/gemini/templates/settings.json) | Added | [1-37](../../../src/hscaffold/adapters/ai/gemini/templates/settings.json#L1) | +37 | −0 |
| [`src/hscaffold/adapters/ai/gemini/templates/skills/hscaffold/SKILL.md`](../../../src/hscaffold/adapters/ai/gemini/templates/skills/hscaffold/SKILL.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/gemini/templates/skills/hscaffold/SKILL.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/gemini/templates/templates.yaml`](../../../src/hscaffold/adapters/ai/gemini/templates/templates.yaml) | Added | [1-50](../../../src/hscaffold/adapters/ai/gemini/templates/templates.yaml#L1) | +50 | −0 |
| [`tests/adapters/ai/gemini/gemini_adapter/test_gemini_adapter_contract.py`](../../../tests/adapters/ai/gemini/gemini_adapter/test_gemini_adapter_contract.py) | Added | [1-54](../../../tests/adapters/ai/gemini/gemini_adapter/test_gemini_adapter_contract.py#L1) | +54 | −0 |
| [`tests/adapters/ai/gemini/gemini_adapter/test_gemini_adapter_files.py`](../../../tests/adapters/ai/gemini/gemini_adapter/test_gemini_adapter_files.py) | Added | [1-87](../../../tests/adapters/ai/gemini/gemini_adapter/test_gemini_adapter_files.py#L1) | +87 | −0 |
| [`tests/adapters/ai/gemini/gemini_adapter/test_gemini_adapter_headless.py`](../../../tests/adapters/ai/gemini/gemini_adapter/test_gemini_adapter_headless.py) | Added | [1-121](../../../tests/adapters/ai/gemini/gemini_adapter/test_gemini_adapter_headless.py#L1) | +121 | −0 |
| [`tests/adapters/ai/gemini/gemini_adapter/test_gemini_adapter_lacks.py`](../../../tests/adapters/ai/gemini/gemini_adapter/test_gemini_adapter_lacks.py) | Added | [1-65](../../../tests/adapters/ai/gemini/gemini_adapter/test_gemini_adapter_lacks.py#L1) | +65 | −0 |
| [`tests/adapters/ai/gemini/gemini_adapter/test_gemini_adapter_scopes.py`](../../../tests/adapters/ai/gemini/gemini_adapter/test_gemini_adapter_scopes.py) | Added | [1-118](../../../tests/adapters/ai/gemini/gemini_adapter/test_gemini_adapter_scopes.py#L1) | +118 | −0 |
| [`tests/adapters/ai/gemini/outputs/test_output_reader.py`](../../../tests/adapters/ai/gemini/outputs/test_output_reader.py) | Added | [1-89](../../../tests/adapters/ai/gemini/outputs/test_output_reader.py#L1) | +89 | −0 |
| [`tests/adapters/ai/gemini/templates/test_template_catalog.py`](../../../tests/adapters/ai/gemini/templates/test_template_catalog.py) | Added | [1-142](../../../tests/adapters/ai/gemini/templates/test_template_catalog.py#L1) | +142 | −0 |
| [`tests/adapters/ai/gemini/templates/test_template_generation.py`](../../../tests/adapters/ai/gemini/templates/test_template_generation.py) | Added | [1-100](../../../tests/adapters/ai/gemini/templates/test_template_generation.py#L1) | +100 | −0 |
| **20 files** | | | **+1548** | **−3** |
<!-- /changes -->

- [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py), lines [`src/hscaffold/adapters/ai/gemini/gemini_adapter.py:24-287`](../../../src/hscaffold/adapters/ai/gemini/gemini_adapter.py#L24-L287): the adapter, a subclass of the T1.05 interface that holds its data in `ClassVar`s because the base class says an adapter opens no file.
- [`src/hscaffold/adapters/ai/gemini/outputs/output_reader.py`](../../../src/hscaffold/adapters/ai/gemini/outputs/output_reader.py), lines [`src/hscaffold/adapters/ai/gemini/outputs/output_reader.py:17-158`](../../../src/hscaffold/adapters/ai/gemini/outputs/output_reader.py#L17-L158): the reader of `gemini -p --output-format json`; it sits in its own `outputs/` folder so `gemini/` stays under five Python files. The folder's `__init__.py` is empty.
- [`src/hscaffold/adapters/ai/gemini/templates/`](../../../src/hscaffold/adapters/ai/gemini/templates/): `GEMINI.md`, the agents `planner` and `implementer`, the skill `hscaffold`, the commands `ticket-plan` and `ticket-run`, `settings.json` and `templates.yaml`. The content is a minimal placeholder: the real rules and agents belong to later phases.
- [`src/hscaffold/adapters/ai/gemini/README.md`](../../../src/hscaffold/adapters/ai/gemini/README.md): the README of the adapter now describes it (TKT-29). The graphify files beside it are regenerated.
- [`tests/adapters/ai/gemini/`](../../../tests/adapters/ai/gemini/): the tests, written first. `gemini_adapter/` holds the contract, files, headless, lacks and scopes tests, `outputs/` the reader tests, `templates/` the catalogue test and [`tests/adapters/ai/gemini/templates/test_template_generation.py:22-100`](../../../tests/adapters/ai/gemini/templates/test_template_generation.py#L22-L100), which renders and writes the files at both scopes into a temporary project and home.

## 🧪 How to test it

```bash
uv run pytest tests/adapters/ai/gemini -n 2
uv run pytest tests/conventions -n 2
uv run ruff check src/hscaffold/adapters/ai/gemini tests/adapters/ai/gemini
uv run mypy src/hscaffold/adapters/ai/gemini
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 3187 passed, 10 skipped.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [mypy](tests-evidences/mypy.txt): clean.
- [Checked onto develop](tests-evidences/onto-develop.txt), [ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [review findings](tests-evidences/review-findings.json).

## 🧐 Assumptions accepted

- The README of `src/hscaffold/adapters/ai/` is T1.12's file under the start rule, and T1.11 names the Gemini CLI adapter there. Accepted: this is the owner's recorded scope decision (T1.11 TICKET.md AC7, T1.08 PLAN.md K10 brief) and it keeps the parallel tickets off each other's files (TKT-16).

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`docs/tickets/T1.11/PLAN.md`](../../../docs/tickets/T1.11/PLAN.md) and [`src/hscaffold/adapters/ai/README.md`](../../../src/hscaffold/adapters/ai/README.md) | The owner moved the Gemini wording of the ai/ README to T1.11 (T1.11 TICKET.md, scope line and AC7, 2026-12-06). But T1.11's PLAN.md (line 62) still lists the ai/ README as a container README that no task owns, and its lines 22 and 136 still call `gemini/` a placeholder. T1.11's plan needs a task that owns the file and rewrites those lines: Gemini CLI adapter delivered by T1.08 and registered by T1.11, GeminiAdapter in the class diagram, `gemini/` in the step 3 list and the Structure tree, and a link to `gemini/README.md`. Until T1.11 merges, the ai/ README on develop understates the code. The owner accepted that. |
