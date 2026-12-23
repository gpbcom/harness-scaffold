# 🎫 T1.12: Antigravity CLI adapter

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Adds the adapter of Antigravity CLI: it says which files to write at the project scope (`AGENTS.md` and `.agents/`) and at the global scope (`~/.gemini/config`), and writes nothing itself.
- Builds the headless command `agy -p <prompt> --model <tier model> --output-format json` and reads its output, refusing a lost, empty or failed output as a failed run.
- Names every rule file whose front matter the tool would drop, and reports what the tool lacks (commands, permissions, structured output, tool limits, and the CI sign-in).
- Lets `harness.yaml` name the id `antigravity`. The registration under `hscaffold.ai_tools` is left to T1.11.

## 🏗️ How it works

1. **The id is accepted:** the enum gains `ANTIGRAVITY = "antigravity"` in [`src/hscaffold/models/config/ai_tools/enums.py:23`](../../../src/hscaffold/models/config/ai_tools/enums.py#L23).
2. **Two scopes are declared:** `scopes()` returns the project scope rooted at `.` and the global scope rooted at `~/.gemini/config`, each with its kinds, in [`antigravity_adapter.py:211`](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py#L211). The global kinds are only instructions, agents and skills ([`GLOBAL_KINDS`](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py#L79)), so nothing tied to one repository goes there (BR-F3-05).
3. **Files are listed:** `_files` filters the single `TEMPLATES` table ([line 87](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py#L87)) by the kinds of the scope, in [`antigravity_adapter.py:164`](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py#L164).
4. **Paths are computed:** `_target_path` matches on the file kind. Rules, hooks and the MCP config always take `.agents/`; agents and skills take the prefix only at the project scope, in [`antigravity_adapter.py:134`](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py#L134).
5. **Templates:** the catalogue is [`templates.yaml`](../../../src/hscaffold/adapters/ai/antigravity/templates/templates.yaml), with [`AGENTS.md`](../../../src/hscaffold/adapters/ai/antigravity/templates/AGENTS.md), the [rule](../../../src/hscaffold/adapters/ai/antigravity/templates/rules/hscaffold.md), the [rules index](../../../src/hscaffold/adapters/ai/antigravity/templates/rules.json), the [planner](../../../src/hscaffold/adapters/ai/antigravity/templates/agents/planner.md) and [implementer](../../../src/hscaffold/adapters/ai/antigravity/templates/agents/implementer.md) agents, three skills, [`hooks.json`](../../../src/hscaffold/adapters/ai/antigravity/templates/hooks.json) and [`mcp-config.json`](../../../src/hscaffold/adapters/ai/antigravity/templates/mcp-config.json).
6. **The headless command is built:** `_headless_command` puts the prompt, the tier model and the JSON format options in the argument list, with no tool option, run in the request's worktree, in [`antigravity_adapter.py:188`](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py#L188). The tier models are in [`TIER_MODELS`](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py#L99).
7. **The output is read:** `read_output` hands stdout, stderr and the exit code to the reader ([`antigravity_adapter.py:289`](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py#L289)). The public `read` in [`output_reader.py:150`](../../../src/hscaffold/adapters/ai/antigravity/outputs/output_reader.py#L150) uses `_envelope` ([line 62](../../../src/hscaffold/adapters/ai/antigravity/outputs/output_reader.py#L62)) to refuse non-zero exits, empty or non-JSON output and a reported error, `_text` ([line 88](../../../src/hscaffold/adapters/ai/antigravity/outputs/output_reader.py#L88)) to refuse an answer with no text, and `_tokens` and `_result` for the rest. Its causes never quote stdout or stderr (`_unreadable`, [line 51](../../../src/hscaffold/adapters/ai/antigravity/outputs/output_reader.py#L51)).
8. **Rules are checked:** `unread_rules` ([`rule_check.py:84`](../../../src/hscaffold/adapters/ai/antigravity/rules/rule_check.py#L84)) lists each `.agents/rules/*.md` for which `_reason` ([line 42](../../../src/hscaffold/adapters/ai/antigravity/rules/rule_check.py#L42)) finds an unclosed, invalid or non-mapping front matter, or any key, since `ACCEPTED_KEYS` is empty ([line 28](../../../src/hscaffold/adapters/ai/antigravity/rules/rule_check.py#L28)).
9. **Lacks are reported:** `lacks()` gives four ([`antigravity_adapter.py:241`](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py#L241)); the CI sign-in is in the separate `ci_lacks()` ([line 274](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py#L274)) so that `HEADLESS` stays a capability.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/adapters/ai/README.md`](../../../src/hscaffold/adapters/ai/README.md) | Modified | [20-23](../../../src/hscaffold/adapters/ai/README.md#L20), [90-92](../../../src/hscaffold/adapters/ai/README.md#L90), [95](../../../src/hscaffold/adapters/ai/README.md#L95), [105-106](../../../src/hscaffold/adapters/ai/README.md#L105), [132](../../../src/hscaffold/adapters/ai/README.md#L132), [143](../../../src/hscaffold/adapters/ai/README.md#L143) | +12 | −4 |
| [`src/hscaffold/adapters/ai/antigravity/README.md`](../../../src/hscaffold/adapters/ai/antigravity/README.md) | Modified | [1-3](../../../src/hscaffold/adapters/ai/antigravity/README.md#L1), [5-10](../../../src/hscaffold/adapters/ai/antigravity/README.md#L5), [12-173](../../../src/hscaffold/adapters/ai/antigravity/README.md#L12) | +171 | −3 |
| [`src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py`](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py) | Added | [1-300](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py#L1) | +300 | −0 |
| [`src/hscaffold/adapters/ai/antigravity/outputs/__init__.py`](../../../src/hscaffold/adapters/ai/antigravity/outputs/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapters/ai/antigravity/outputs/output_reader.py`](../../../src/hscaffold/adapters/ai/antigravity/outputs/output_reader.py) | Added | [1-175](../../../src/hscaffold/adapters/ai/antigravity/outputs/output_reader.py#L1) | +175 | −0 |
| [`src/hscaffold/adapters/ai/antigravity/rules/__init__.py`](../../../src/hscaffold/adapters/ai/antigravity/rules/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapters/ai/antigravity/rules/rule_check.py`](../../../src/hscaffold/adapters/ai/antigravity/rules/rule_check.py) | Added | [1-106](../../../src/hscaffold/adapters/ai/antigravity/rules/rule_check.py#L1) | +106 | −0 |
| [`src/hscaffold/adapters/ai/antigravity/templates/AGENTS.md`](../../../src/hscaffold/adapters/ai/antigravity/templates/AGENTS.md) | Added | [1-9](../../../src/hscaffold/adapters/ai/antigravity/templates/AGENTS.md#L1) | +9 | −0 |
| [`src/hscaffold/adapters/ai/antigravity/templates/agents/implementer.md`](../../../src/hscaffold/adapters/ai/antigravity/templates/agents/implementer.md) | Added | [1-17](../../../src/hscaffold/adapters/ai/antigravity/templates/agents/implementer.md#L1) | +17 | −0 |
| [`src/hscaffold/adapters/ai/antigravity/templates/agents/planner.md`](../../../src/hscaffold/adapters/ai/antigravity/templates/agents/planner.md) | Added | [1-14](../../../src/hscaffold/adapters/ai/antigravity/templates/agents/planner.md#L1) | +14 | −0 |
| [`src/hscaffold/adapters/ai/antigravity/templates/hooks.json`](../../../src/hscaffold/adapters/ai/antigravity/templates/hooks.json) | Added | [1-16](../../../src/hscaffold/adapters/ai/antigravity/templates/hooks.json#L1) | +16 | −0 |
| [`src/hscaffold/adapters/ai/antigravity/templates/mcp-config.json`](../../../src/hscaffold/adapters/ai/antigravity/templates/mcp-config.json) | Added | [1-3](../../../src/hscaffold/adapters/ai/antigravity/templates/mcp-config.json#L1) | +3 | −0 |
| [`src/hscaffold/adapters/ai/antigravity/templates/rules.json`](../../../src/hscaffold/adapters/ai/antigravity/templates/rules.json) | Added | [1-3](../../../src/hscaffold/adapters/ai/antigravity/templates/rules.json#L1) | +3 | −0 |
| [`src/hscaffold/adapters/ai/antigravity/templates/rules/hscaffold.md`](../../../src/hscaffold/adapters/ai/antigravity/templates/rules/hscaffold.md) | Added | [1-8](../../../src/hscaffold/adapters/ai/antigravity/templates/rules/hscaffold.md#L1) | +8 | −0 |
| [`src/hscaffold/adapters/ai/antigravity/templates/skills/hscaffold/SKILL.md`](../../../src/hscaffold/adapters/ai/antigravity/templates/skills/hscaffold/SKILL.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/antigravity/templates/skills/hscaffold/SKILL.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/antigravity/templates/skills/ticket-plan/SKILL.md`](../../../src/hscaffold/adapters/ai/antigravity/templates/skills/ticket-plan/SKILL.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/antigravity/templates/skills/ticket-plan/SKILL.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/antigravity/templates/skills/ticket-run/SKILL.md`](../../../src/hscaffold/adapters/ai/antigravity/templates/skills/ticket-run/SKILL.md) | Added | [1-7](../../../src/hscaffold/adapters/ai/antigravity/templates/skills/ticket-run/SKILL.md#L1) | +7 | −0 |
| [`src/hscaffold/adapters/ai/antigravity/templates/templates.yaml`](../../../src/hscaffold/adapters/ai/antigravity/templates/templates.yaml) | Added | [1-71](../../../src/hscaffold/adapters/ai/antigravity/templates/templates.yaml#L1) | +71 | −0 |
| [`src/hscaffold/models/config/README.md`](../../../src/hscaffold/models/config/README.md) | Modified | [59](../../../src/hscaffold/models/config/README.md#L59), [69-74](../../../src/hscaffold/models/config/README.md#L69), [96-97](../../../src/hscaffold/models/config/README.md#L96) | +9 | −2 |
| [`src/hscaffold/models/config/ai_tools/enums.py`](../../../src/hscaffold/models/config/ai_tools/enums.py) | Modified | [16](../../../src/hscaffold/models/config/ai_tools/enums.py#L16), [23](../../../src/hscaffold/models/config/ai_tools/enums.py#L23) | +2 | −0 |
| [`tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_contract.py`](../../../tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_contract.py) | Added | [1-57](../../../tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_contract.py#L1) | +57 | −0 |
| [`tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_files.py`](../../../tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_files.py) | Added | [1-100](../../../tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_files.py#L1) | +100 | −0 |
| [`tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_headless.py`](../../../tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_headless.py) | Added | [1-103](../../../tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_headless.py#L1) | +103 | −0 |
| [`tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_lacks.py`](../../../tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_lacks.py) | Added | [1-149](../../../tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_lacks.py#L1) | +149 | −0 |
| [`tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_scopes.py`](../../../tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_scopes.py) | Added | [1-120](../../../tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_scopes.py#L1) | +120 | −0 |
| [`tests/adapters/ai/antigravity/outputs/test_output_reader.py`](../../../tests/adapters/ai/antigravity/outputs/test_output_reader.py) | Added | [1-125](../../../tests/adapters/ai/antigravity/outputs/test_output_reader.py#L1) | +125 | −0 |
| [`tests/adapters/ai/antigravity/rules/test_rule_check.py`](../../../tests/adapters/ai/antigravity/rules/test_rule_check.py) | Added | [1-104](../../../tests/adapters/ai/antigravity/rules/test_rule_check.py#L1) | +104 | −0 |
| [`tests/adapters/ai/antigravity/templates/test_template_catalog.py`](../../../tests/adapters/ai/antigravity/templates/test_template_catalog.py) | Added | [1-173](../../../tests/adapters/ai/antigravity/templates/test_template_catalog.py#L1) | +173 | −0 |
| [`tests/adapters/ai/antigravity/templates/test_template_generation.py`](../../../tests/adapters/ai/antigravity/templates/test_template_generation.py) | Added | [1-123](../../../tests/adapters/ai/antigravity/templates/test_template_generation.py#L1) | +123 | −0 |
| [`tests/models/config/ai_tools/test_enums.py`](../../../tests/models/config/ai_tools/test_enums.py) | Modified | [6-8](../../../tests/models/config/ai_tools/test_enums.py#L6), [11](../../../tests/models/config/ai_tools/test_enums.py#L11), [21](../../../tests/models/config/ai_tools/test_enums.py#L21), [41-53](../../../tests/models/config/ai_tools/test_enums.py#L41) | +18 | −0 |
| **30 files** | | | **+2009** | **−9** |
<!-- /changes -->

- [`antigravity_adapter.py`](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py): the adapter, lines [`23-300`](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py#L23-L300).
- [`outputs/output_reader.py`](../../../src/hscaffold/adapters/ai/antigravity/outputs/output_reader.py) and [`rules/rule_check.py`](../../../src/hscaffold/adapters/ai/antigravity/rules/rule_check.py): the output reader and the rule check, each in its own entity folder with its `__init__.py`.
- [`templates/`](../../../src/hscaffold/adapters/ai/antigravity/templates/templates.yaml): the ten template files and their catalogue.
- [`enums.py`](../../../src/hscaffold/models/config/ai_tools/enums.py), lines [`16-23`](../../../src/hscaffold/models/config/ai_tools/enums.py#L16-L23), and [`test_enums.py`](../../../tests/models/config/ai_tools/test_enums.py): the new id and its test.
- [`antigravity/README.md`](../../../src/hscaffold/adapters/ai/antigravity/README.md), [`ai/README.md`](../../../src/hscaffold/adapters/ai/README.md) and [`config/README.md`](../../../src/hscaffold/models/config/README.md): the files per scope, the lacks, the class diagram, and the id with its Proposed status (Q14 is open).
- [`tests/adapters/ai/antigravity/`](../../../tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_contract.py): the contract, files, scopes, headless and lacks tests, plus the tests of the [reader](../../../tests/adapters/ai/antigravity/outputs/test_output_reader.py), the [rule check](../../../tests/adapters/ai/antigravity/rules/test_rule_check.py) and the [templates](../../../tests/adapters/ai/antigravity/templates/test_template_generation.py).

## 🧪 How to test it

```bash
uv run pytest tests/adapters/ai/antigravity tests/models/config/ai_tools -n 2
uv run pytest tests/conventions -n 2
uv run mypy src tests
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 3088 passed, 10 skipped.
- [mypy](tests-evidences/mypy.txt): no issues.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [Merged onto develop](tests-evidences/onto-develop.txt): checked on 7aef43c.
- [Start rule](tests-evidences/structure-with-open-tickets.txt), [references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- K01: `HarnessConfig` is imported from `harness_config.harness_config` and the entry read as `config.ai_tools[0].id`.
- K02/K10: a non-null `error` in the envelope is a failed run, a null one is not.
- K02/K10: the action sentence "Run the agent again." is the Codex reader's.
- K03/K11: an empty file or one with no opening fence is not listed, an unreadable file is listed by its exception type only, CRLF and BOM are kept verbatim, and no content is logged.
- K04: `AntigravityAdapter()` takes no argument, the scopes are project and global, and the inline config uses id `antigravity`.
- K05: the POSIX stand-in `agy` with a Windows skip is accepted for now.
- K06: the home-untouched test covers every kind of every scope.
- K07: agent tools may be a list or a comma-separated string; nothing global goes outside `~/.gemini/config`, and the global scope writes no rules, `hooks.json`, `rules.json` or MCP config (BR-F3-05).
- K08: the new test folder holds five files, within the limit.
- K12: one `TEMPLATES` table filtered by the scope's kinds; the base `files()` still refuses repository-only files at the global scope.
- K13: the agent and skill bodies are generic prose and the skills point to `hscaffold --help`.
- K15/K16: Antigravity is Proposed pending Q14 in both READMEs and the config fields table; the container graphs are redrawn at commit.
- K06/K07: the mid-run mypy errors are gone, as the mypy evidence shows.
- Ticket: the registration under `hscaffold.ai_tools` moved to T1.11 by the owner (criterion 7).

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`antigravity_adapter.py`](../../../src/hscaffold/adapters/ai/antigravity/antigravity_adapter.py), [`planner.md`](../../../src/hscaffold/adapters/ai/antigravity/templates/agents/planner.md), [`implementer.md`](../../../src/hscaffold/adapters/ai/antigravity/templates/agents/implementer.md), [`hooks.json`](../../../src/hscaffold/adapters/ai/antigravity/templates/hooks.json), [`PROGRESS.md`](PROGRESS.md) | `TIER_MODELS`, `TOOL_NAMES` and the `BeforeTool`/`AfterTool` events are copied from Gemini CLI and are in no specification. Record them as assumptions, Proposed with Q14, and check them against the real tool when Q14 is answered. Owner: K12/K13. |
| [`rule_check.py`](../../../src/hscaffold/adapters/ai/antigravity/rules/rule_check.py), [`PROGRESS.md`](PROGRESS.md) | `ACCEPTED_KEYS` is empty, so any front matter key counts as dropped. Record it as an assumption and list the keys the tool really reads. Owner: K11. |
| [`test_antigravity_adapter_headless.py`](../../../tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_headless.py) | The two version tests skip on Windows because the stand-in `agy` is a POSIX script. Use a cross-platform stand-in, as T1.07 did. Owner: K05. |
| [`antigravity/README.md`](../../../src/hscaffold/adapters/ai/antigravity/README.md) | "Registration and contract" says in the present tense that T1.11 registers the adapter. Reword it as future work until T1.11 lands. Owner: K15. |
| [`rule_check.py`](../../../src/hscaffold/adapters/ai/antigravity/rules/rule_check.py) | No settings or drift check calls `unread_rules` yet. Make the check of T1.11 or later call it and fail on a non-empty list. Owner: K11. |
| [`test_output_reader.py`](../../../tests/adapters/ai/antigravity/outputs/test_output_reader.py), [`test_template_catalog.py`](../../../tests/adapters/ai/antigravity/templates/test_template_catalog.py), [`test_antigravity_adapter_headless.py`](../../../tests/adapters/ai/antigravity/antigravity_adapter/test_antigravity_adapter_headless.py) | Module-level constants and functions (`SECRET`, `_stdout`, `_stats`, `AGENT_IDS`, `SKILL_IDS`, `a_request`, `a_stand_in`): move them into the Test classes or a `helpers.py`. Owners: K02, K05, K07. |
