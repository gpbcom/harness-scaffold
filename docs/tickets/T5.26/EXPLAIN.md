# 🎫 T5.26: An adapter for an open, multi-provider coding agent

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A project may name OpenCode as its AI coding tool, and the harness writes OpenCode's instructions, agents, commands and permissions at the project or the global scope.
- The harness runs OpenCode headless and reads back its answer and token count.
- A caller that builds the adapter with a provider gets that provider's model for each tier. An installed project names no provider yet, so OpenCode uses the model it is configured with and the run reports a lack of tiers.
- What the adapter does not give OpenCode (skills, hooks, tool limits, structured output, reasoning levels, turn limit) is reported as a lack.

## 🏗️ How it works

1. **Name the tool:** `harness.yaml` accepts `opencode` as an AI tool id, the new member at [`src/hscaffold/model/core/config/ai/tool/enums.py:26`](../../../src/hscaffold/model/core/config/ai/tool/enums.py#L26).
2. **Find the adapter:** the registry reads the `hscaffold.ai_tools` entry point, where [`pyproject.toml:29`](../../../pyproject.toml#L29) maps `opencode` to the class [`src/hscaffold/extension/adapter/ai/opencode/opencode.py:21`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L21).
3. **List and write the files:** the shared base lists them ([`src/hscaffold/extension/adapter/ai/tool.py:496`](../../../src/hscaffold/extension/adapter/ai/tool.py#L496)) from the tool's declarations ([`src/hscaffold/extension/adapter/ai/opencode/opencode.py:95-100`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L95-L100)), and [`src/hscaffold/extension/adapter/ai/opencode/opencode.py:167`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L167) gives each its path. Agents and commands sit under `.opencode/` in a project and at the root of the global folder. A kind OpenCode has no file for is refused ([`src/hscaffold/extension/adapter/ai/opencode/opencode.py:192`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L192)).
4. **Render the templates:** the catalogue at [`src/hscaffold/conf/app.yaml:7471`](../../../src/hscaffold/conf/app.yaml#L7471) points at the files under [`src/hscaffold/conf/templates/adapter/ai/opencode/`](../../../src/hscaffold/conf/templates/adapter/ai/opencode). The permissions template denies six git actions ([`src/hscaffold/conf/templates/adapter/ai/opencode/opencode.json:3-11`](../../../src/hscaffold/conf/templates/adapter/ai/opencode/opencode.json#L3-L11)), and its path is key-managed ([`src/hscaffold/extension/adapter/ai/opencode/opencode.py:103`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L103)), so a person's own keys are kept.
5. **Start a run:** `initialize` checks that the tool is installed, reads the lacks and builds the command ([`src/hscaffold/engine/orchestrator/run/agent/agent.py:322-330`](../../../src/hscaffold/engine/orchestrator/run/agent/agent.py#L322-L330)).
6. **Report the lacks:** [`src/hscaffold/engine/orchestrator/run/agent/agent.py:98`](../../../src/hscaffold/engine/orchestrator/run/agent/agent.py#L98) now joins the adapter's lacks with those of the request, and keeps only the run capabilities ([`src/hscaffold/engine/orchestrator/run/agent/agent.py:59-61`](../../../src/hscaffold/engine/orchestrator/run/agent/agent.py#L59-L61)). With no provider, the adapter adds a lack of tiers ([`src/hscaffold/extension/adapter/ai/opencode/opencode.py:252-255`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L252-L255)).
7. **Choose the catalogue:** [`src/hscaffold/extension/adapter/ai/opencode/opencode.py:223`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L223) reads the named provider's catalogue, or `opencode`'s when none is named ([`src/hscaffold/extension/adapter/ai/opencode/opencode.py:235`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L235)). That catalogue maps every tier to `default` ([`src/hscaffold/conf/app.yaml:185-197`](../../../src/hscaffold/conf/app.yaml#L185-L197)).
8. **Build the command:** the base resolves the executable and the model ([`src/hscaffold/extension/adapter/ai/tool.py:864`](../../../src/hscaffold/extension/adapter/ai/tool.py#L864)), then [`src/hscaffold/extension/adapter/ai/opencode/opencode.py:196`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L196) builds `opencode run --format json`, adds `--model <provider>/<model>` only for a named provider ([`src/hscaffold/extension/adapter/ai/opencode/opencode.py:208-209`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L208-L209)), adds `--auto` only for a request that may edit, write or use a shell ([`src/hscaffold/extension/adapter/ai/opencode/opencode.py:210-212`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L210-L212)), and puts the prompt last with an empty standard input ([`src/hscaffold/extension/adapter/ai/opencode/opencode.py:213-217`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L213-L217)).
9. **Read the answer:** [`src/hscaffold/extension/adapter/ai/opencode/output/output.py:57`](../../../src/hscaffold/extension/adapter/ai/opencode/output/output.py#L57) parses one JSON object per line and refuses an `error` event ([`src/hscaffold/extension/adapter/ai/opencode/output/output.py:76-78`](../../../src/hscaffold/extension/adapter/ai/opencode/output/output.py#L76-L78)). [`src/hscaffold/extension/adapter/ai/opencode/output/output.py:83`](../../../src/hscaffold/extension/adapter/ai/opencode/output/output.py#L83) takes the last text event, and [`src/hscaffold/extension/adapter/ai/opencode/output/output.py:129`](../../../src/hscaffold/extension/adapter/ai/opencode/output/output.py#L129) adds up the input and output tokens of the finished steps.

```mermaid
sequenceDiagram
    participant Run as AgentRun
    participant Adapter as OpenCodeAdapter
    participant Tool as opencode
    participant Reader as OpenCodeOutputReader
    Run->>Adapter: lacks() and lacks_for(request)
    Run->>Adapter: headless_command(request)
    Run->>Tool: opencode run --format json
    Tool-->>Run: JSON events
    Run->>Adapter: read_output
    Adapter->>Reader: read
    Reader-->>Run: text and tokens
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [29](../../../pyproject.toml#L29) | +1 | −0 |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [101](../../../src/hscaffold/conf/README.md#L101), [116](../../../src/hscaffold/conf/README.md#L116) | +2 | −2 |
| [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | Modified | [185-198](../../../src/hscaffold/conf/app.yaml#L185), [7470-7501](../../../src/hscaffold/conf/app.yaml#L7470) | +46 | −0 |
| [`src/hscaffold/conf/templates/adapter/ai/opencode/AGENTS.md`](../../../src/hscaffold/conf/templates/adapter/ai/opencode/AGENTS.md) | Added | [1-9](../../../src/hscaffold/conf/templates/adapter/ai/opencode/AGENTS.md#L1) | +9 | −0 |
| [`src/hscaffold/conf/templates/adapter/ai/opencode/agent/implementer.md`](../../../src/hscaffold/conf/templates/adapter/ai/opencode/agent/implementer.md) | Added | [1-6](../../../src/hscaffold/conf/templates/adapter/ai/opencode/agent/implementer.md#L1) | +6 | −0 |
| [`src/hscaffold/conf/templates/adapter/ai/opencode/agent/planner.md`](../../../src/hscaffold/conf/templates/adapter/ai/opencode/agent/planner.md) | Added | [1-6](../../../src/hscaffold/conf/templates/adapter/ai/opencode/agent/planner.md#L1) | +6 | −0 |
| [`src/hscaffold/conf/templates/adapter/ai/opencode/opencode.json`](../../../src/hscaffold/conf/templates/adapter/ai/opencode/opencode.json) | Added | [1-13](../../../src/hscaffold/conf/templates/adapter/ai/opencode/opencode.json#L1) | +13 | −0 |
| [`src/hscaffold/engine/orchestrator/README.md`](../../../src/hscaffold/engine/orchestrator/README.md) | Modified | [347-350](../../../src/hscaffold/engine/orchestrator/README.md#L347) | +4 | −2 |
| [`src/hscaffold/engine/orchestrator/run/agent/agent.py`](../../../src/hscaffold/engine/orchestrator/run/agent/agent.py) | Modified | [99](../../../src/hscaffold/engine/orchestrator/run/agent/agent.py#L99), [102](../../../src/hscaffold/engine/orchestrator/run/agent/agent.py#L102), [104-105](../../../src/hscaffold/engine/orchestrator/run/agent/agent.py#L104) | +4 | −3 |
| [`src/hscaffold/extension/adapter/ai/README.md`](../../../src/hscaffold/extension/adapter/ai/README.md) | Modified | [78](../../../src/hscaffold/extension/adapter/ai/README.md#L78), [151](../../../src/hscaffold/extension/adapter/ai/README.md#L151), [157](../../../src/hscaffold/extension/adapter/ai/README.md#L157), [194](../../../src/hscaffold/extension/adapter/ai/README.md#L194), [360](../../../src/hscaffold/extension/adapter/ai/README.md#L360) | +5 | −1 |
| [`src/hscaffold/extension/adapter/ai/opencode/README.md`](../../../src/hscaffold/extension/adapter/ai/opencode/README.md) | Added | [1-158](../../../src/hscaffold/extension/adapter/ai/opencode/README.md#L1) | +158 | −0 |
| [`src/hscaffold/extension/adapter/ai/opencode/__init__.py`](../../../src/hscaffold/extension/adapter/ai/opencode/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/adapter/ai/opencode/opencode.py`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py) | Added | [1-256](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L1) | +256 | −0 |
| [`src/hscaffold/extension/adapter/ai/opencode/output/__init__.py`](../../../src/hscaffold/extension/adapter/ai/opencode/output/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/adapter/ai/opencode/output/output.py`](../../../src/hscaffold/extension/adapter/ai/opencode/output/output.py) | Added | [1-146](../../../src/hscaffold/extension/adapter/ai/opencode/output/output.py#L1) | +146 | −0 |
| [`src/hscaffold/model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md) | Modified | [118](../../../src/hscaffold/model/core/config/README.md#L118), [217](../../../src/hscaffold/model/core/config/README.md#L217) | +2 | −2 |
| [`src/hscaffold/model/core/config/ai/tool/enums.py`](../../../src/hscaffold/model/core/config/ai/tool/enums.py) | Modified | [17](../../../src/hscaffold/model/core/config/ai/tool/enums.py#L17), [26](../../../src/hscaffold/model/core/config/ai/tool/enums.py#L26) | +2 | −0 |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Modified | [30](../../../tests/contract/README.md#L30), [196](../../../tests/contract/README.md#L196) | +2 | −2 |
| [`tests/contract/ai/opencode/conftest.py`](../../../tests/contract/ai/opencode/conftest.py) | Added | [1-54](../../../tests/contract/ai/opencode/conftest.py#L1) | +54 | −0 |
| [`tests/contract/ai/opencode/output/test_output.py`](../../../tests/contract/ai/opencode/output/test_output.py) | Added | [1-121](../../../tests/contract/ai/opencode/output/test_output.py#L1) | +121 | −0 |
| [`tests/contract/ai/opencode/stand_in.py`](../../../tests/contract/ai/opencode/stand_in.py) | Added | [1-69](../../../tests/contract/ai/opencode/stand_in.py#L1) | +69 | −0 |
| [`tests/contract/ai/opencode/template/test_catalog.py`](../../../tests/contract/ai/opencode/template/test_catalog.py) | Added | [1-129](../../../tests/contract/ai/opencode/template/test_catalog.py#L1) | +129 | −0 |
| [`tests/contract/ai/opencode/test_headless.py`](../../../tests/contract/ai/opencode/test_headless.py) | Added | [1-230](../../../tests/contract/ai/opencode/test_headless.py#L1) | +230 | −0 |
| [`tests/contract/ai/opencode/test_lacks.py`](../../../tests/contract/ai/opencode/test_lacks.py) | Added | [1-119](../../../tests/contract/ai/opencode/test_lacks.py#L1) | +119 | −0 |
| [`tests/contract/ai/opencode/test_registration.py`](../../../tests/contract/ai/opencode/test_registration.py) | Added | [1-33](../../../tests/contract/ai/opencode/test_registration.py#L1) | +33 | −0 |
| [`tests/contract/ai/opencode/test_scopes.py`](../../../tests/contract/ai/opencode/test_scopes.py) | Added | [1-191](../../../tests/contract/ai/opencode/test_scopes.py#L1) | +191 | −0 |
| [`tests/contract/ai/pack/fake/tool.py`](../../../tests/contract/ai/pack/fake/tool.py) | Modified | [25](../../../tests/contract/ai/pack/fake/tool.py#L25), [47-48](../../../tests/contract/ai/pack/fake/tool.py#L47), [55](../../../tests/contract/ai/pack/fake/tool.py#L55) | +4 | −1 |
| [`tests/extension/catalog/provider/test_file.py`](../../../tests/extension/catalog/provider/test_file.py) | Modified | [53](../../../tests/extension/catalog/provider/test_file.py#L53), [59](../../../tests/extension/catalog/provider/test_file.py#L59), [66](../../../tests/extension/catalog/provider/test_file.py#L66), [73](../../../tests/extension/catalog/provider/test_file.py#L73), [155](../../../tests/extension/catalog/provider/test_file.py#L155) | +5 | −2 |
| [`tests/model/core/config/ai/tool/test_enums.py`](../../../tests/model/core/config/ai/tool/test_enums.py) | Modified | [22](../../../tests/model/core/config/ai/tool/test_enums.py#L22) | +1 | −0 |
| [`tests/module/setup/wizard/step/ai/test_step.py`](../../../tests/module/setup/wizard/step/ai/test_step.py) | Modified | [63](../../../tests/module/setup/wizard/step/ai/test_step.py#L63) | +1 | −1 |
| **30 files** | | | **+1619** | **−16** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml), line [`29`](../../../pyproject.toml#L29): registers the adapter.
- [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md), lines [`101`](../../../src/hscaffold/conf/README.md#L101) and [`116`](../../../src/hscaffold/conf/README.md#L116): name the new catalogue and templates sections.
- [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml), lines [`185-198`](../../../src/hscaffold/conf/app.yaml#L185-L198) and [`7470-7501`](../../../src/hscaffold/conf/app.yaml#L7470-L7501): the `opencode` model catalogue with every figure `not-known`, and the four template entries.
- [`src/hscaffold/conf/templates/adapter/ai/opencode/AGENTS.md`](../../../src/hscaffold/conf/templates/adapter/ai/opencode/AGENTS.md), [`src/hscaffold/conf/templates/adapter/ai/opencode/agent/planner.md`](../../../src/hscaffold/conf/templates/adapter/ai/opencode/agent/planner.md), [`src/hscaffold/conf/templates/adapter/ai/opencode/agent/implementer.md`](../../../src/hscaffold/conf/templates/adapter/ai/opencode/agent/implementer.md) and [`src/hscaffold/conf/templates/adapter/ai/opencode/opencode.json`](../../../src/hscaffold/conf/templates/adapter/ai/opencode/opencode.json): the instructions, two placeholder subagents that name no model, and the permissions.
- [`src/hscaffold/engine/orchestrator/README.md`](../../../src/hscaffold/engine/orchestrator/README.md), lines [`347-350`](../../../src/hscaffold/engine/orchestrator/README.md#L347-L350): a run reports the request's lacks too.
- [`src/hscaffold/engine/orchestrator/run/agent/agent.py`](../../../src/hscaffold/engine/orchestrator/run/agent/agent.py), lines [`98-108`](../../../src/hscaffold/engine/orchestrator/run/agent/agent.py#L98-L108): `_run_lacks` also asks `lacks_for(request)`, so that the tiers lack reaches a run.
- [`src/hscaffold/extension/adapter/ai/README.md`](../../../src/hscaffold/extension/adapter/ai/README.md): adds the sixth adapter to the list ([`line 78`](../../../src/hscaffold/extension/adapter/ai/README.md#L78)), diagram, table ([`line 194`](../../../src/hscaffold/extension/adapter/ai/README.md#L194)) and links.
- [`src/hscaffold/extension/adapter/ai/opencode/README.md`](../../../src/hscaffold/extension/adapter/ai/opencode/README.md), [`src/hscaffold/extension/adapter/ai/opencode/__init__.py`](../../../src/hscaffold/extension/adapter/ai/opencode/__init__.py) and [`src/hscaffold/extension/adapter/ai/opencode/output/__init__.py`](../../../src/hscaffold/extension/adapter/ai/opencode/output/__init__.py): the folder's documentation and the two empty package markers.
- [`src/hscaffold/extension/adapter/ai/opencode/opencode.py`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py), lines [`66-146`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L66-L146): the declarations; [`148-161`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L148-L161): the constructor with its optional provider; [`167-217`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L167-L217): paths and command; [`223-256`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py#L223-L256): catalogue and lacks.
- [`src/hscaffold/extension/adapter/ai/opencode/output/output.py`](../../../src/hscaffold/extension/adapter/ai/opencode/output/output.py), lines [`57-146`](../../../src/hscaffold/extension/adapter/ai/opencode/output/output.py#L57-L146): the reader of the JSON events.
- [`src/hscaffold/model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md) and [`src/hscaffold/model/core/config/ai/tool/enums.py`](../../../src/hscaffold/model/core/config/ai/tool/enums.py): add `opencode` to the AI tool ids, at [`line 17`](../../../src/hscaffold/model/core/config/ai/tool/enums.py#L17) and [`line 26`](../../../src/hscaffold/model/core/config/ai/tool/enums.py#L26).
- [`tests/contract/README.md`](../../../tests/contract/README.md): describes the new suite.
- Under [`tests/contract/ai/opencode/`](../../../tests/contract/ai/opencode): the stand-in executable ([`tests/contract/ai/opencode/stand_in.py`](../../../tests/contract/ai/opencode/stand_in.py)) with its fixtures ([`tests/contract/ai/opencode/conftest.py`](../../../tests/contract/ai/opencode/conftest.py)), and the tests of the scopes ([`tests/contract/ai/opencode/test_scopes.py`](../../../tests/contract/ai/opencode/test_scopes.py)), registration ([`tests/contract/ai/opencode/test_registration.py`](../../../tests/contract/ai/opencode/test_registration.py)), headless runs ([`tests/contract/ai/opencode/test_headless.py`](../../../tests/contract/ai/opencode/test_headless.py)), lacks ([`tests/contract/ai/opencode/test_lacks.py`](../../../tests/contract/ai/opencode/test_lacks.py)), reader ([`tests/contract/ai/opencode/output/test_output.py`](../../../tests/contract/ai/opencode/output/test_output.py)) and templates ([`tests/contract/ai/opencode/template/test_catalog.py`](../../../tests/contract/ai/opencode/template/test_catalog.py)).
- [`tests/contract/ai/pack/fake/tool.py`](../../../tests/contract/ai/pack/fake/tool.py): the shared pack stand-in answers for `opencode`, so the shipped packs run on it.
- [`tests/extension/catalog/provider/test_file.py`](../../../tests/extension/catalog/provider/test_file.py), [`tests/model/core/config/ai/tool/test_enums.py`](../../../tests/model/core/config/ai/tool/test_enums.py) and [`tests/module/setup/wizard/step/ai/test_step.py`](../../../tests/module/setup/wizard/step/ai/test_step.py): updated because a fifth catalogue and a sixth adapter now exist.

## 🧪 How to test it

The first command runs the adapter's own suite, the second the shipped packs on every stand-in, the third the changed unit tests and the run of an agent, and the fourth the convention rules.

```bash
uv run pytest tests/contract/ai/opencode -n 2
uv run pytest tests/contract/ai/pack -n 2
uv run pytest tests/extension/catalog/provider tests/model/core/config/ai/tool tests/module/setup/wizard/step/ai tests/engine/orchestrator/run/agent -n 2
uv run pytest tests/convention -n 2
```

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): passed. The structure check with open tickets was skipped, as no other ticket was open.
- [Tests](tests-evidences/pytest.txt): 43371 passed, 59 skipped.
- [Harness and CI tests](tests-evidences/pytest-harness.txt): 4240 passed.
- [mypy](tests-evidences/mypy.txt): no issue found.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt): 18 files already formatted.
- [Base of the checks](tests-evidences/onto-develop.txt): the shared branch's commit, which holds `origin/develop`.
- [Ticket references](tests-evidences/ticket-refs.txt) and [plan view](tests-evidences/plan-view.txt): passed.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/engine/orchestrator/README.md`](../../../src/hscaffold/engine/orchestrator/README.md) | Name `AgentRun` ([`run/agent/agent.py`](../../../src/hscaffold/engine/orchestrator/run/agent/agent.py)) as the class that adds `lacks_for(request)`, or move the sentence to the AgentRun section. |
| [`src/hscaffold/extension/adapter/ai/opencode/opencode.py`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py) [`src/hscaffold/extension/adapter/ai/tool.py`](../../../src/hscaffold/extension/adapter/ai/tool.py) | Remove the dead branch. Log the provider that was actually read, for example through an overridable property, when [`tool.py`](../../../src/hscaffold/extension/adapter/ai/tool.py) is next touched. |
| [`src/hscaffold/extension/adapter/ai/opencode/opencode.py`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py) [`tests/contract/ai/opencode/test_headless.py`](../../../tests/contract/ai/opencode/test_headless.py) | Put '--' before the prompt, if `opencode run` accepts it (check its documentation), and pin it in [`test_headless`](../../../tests/contract/ai/opencode/test_headless.py). |
| [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) [`tests/contract/ai/opencode/test_headless.py`](../../../tests/contract/ai/opencode/test_headless.py) | When the `catalogues` or provider key lands, give OpenCode the provider API model ids, or a catalogue of its own per provider, with a test. |
| [`src/hscaffold/extension/adapter/ai/opencode/opencode.py`](../../../src/hscaffold/extension/adapter/ai/opencode/opencode.py) | In a later ticket, map max_turns onto the agent's `steps`, and consider plugin hooks. |
| [`tests/engine/orchestrator/run/agent/`](../../../tests/engine/orchestrator/run/agent/test_run.py) [`src/hscaffold/engine/orchestrator/run/agent/agent.py`](../../../src/hscaffold/engine/orchestrator/run/agent/agent.py) | Add a unit test of AgentRun (the finding names `test_agent.py`, which does not exist in that folder) in which a request lack of a run capability is reported and the base reasoning and turn lacks are filtered out. Reword the stdin note so it says the adapter decides. |
| [`PROGRESS.md`](PROGRESS.md) [`TICKET.md`](TICKET.md) | Drop or rewrite the stale follow-up rows. Widen the assumption to the files the plan names. |
| [`src/hscaffold/extension/adapter/ai/opencode/README.md`](../../../src/hscaffold/extension/adapter/ai/opencode/README.md) | Line 389 of the Configuration paragraph runs past the 120-character wrap the rest of the README keeps. Wrap it like its neighbours. (In the file as it stands, the long line is [`line 149`](../../../src/hscaffold/extension/adapter/ai/opencode/README.md#L149).) |
