# 🎫 T3.20 plan

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📜 D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- [📌 REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)
- [📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📏 BR-F5-13 A workflow pack names no provider, tool or model](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)
- [📜 D34 Bootstrap harness copied from the source project](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.20 moves the constants of the bootstrap harness's ticket-run workflow and each agent's tier, reasoning level and turn limit into `.claude/harness.json`. The new data names no provider. Each agent file gets a closing turn-limit line, which a wiring test ties to the agent's setting. `ticket-run.js` reads the data in its existing one-runner gate, falling back to today's values (D47), and logs the model and reasoning level of every step.

The plan has 8 tasks in 3 waves:

- **Wave 1, tests:** four test-writer tasks. Two test the data and the agent files, and two run the workflow under node with stand-in agents. They all go in new sub-folders of `tests/harness/wiring/`, because that folder already holds 5 of its 5 files.
- **Wave 2:**
  - one task writes the data and the 13 agent files;
  - one task changes `ticket-run.js`;
  - one task adds the new tests as enforcers of TKT-7 in `.claude/rules/enforcement.json`.
- **Wave 3:** the TKT-7 rule page is updated.

No front end and no README is touched. Every agent keeps the model and effort in its frontmatter, so no agent's model changes and the existing tests still pass.

## 🧐 Assumptions

- The roadmap row names no use case or business rule: BR-F5-10 and BR-F5-13 are linked because they state the tiers and the provider-neutral wording the ticket moves into data.
- REQ-T06-18 is a Proposed page: its Proposed item (one role changed at a time in a candidate protocol) belongs to the engine's efficiency reports and is not built here.
- Only the model and reasoning level of each step are recorded here, as the roadmap row says; provider, turns and tokens of REQ-T06-18 are the engine's (T5.25).
- The shape of `.claude/harness.json` is not specified: the planner proposes it, keeping every value of today's workflows and agents.
- T3.20 waits for T3.14 because both edit `.claude/workflows/ticket-run.js` (phase page risks table).
- No Bash tool was available, so `tests-evidences/` was created through a `.gitkeep` file, and `check_ticket.py` and `spec_ids.py` were not run by me.
- The shape of `.claude/harness.json` is not specified (TICKET.md). Three top-level keys are added: `workflows.ticket-run`, `agents` and `catalogue`. They are written in snake_case, like the file's existing keys (`max_running`, `owner_type`), rather than the kebab-case of D38, which governs the engine's files and not the bootstrap harness copied from the source project (D34). Every existing key is kept, so the throttle, board and GitHub readers are unchanged.
- The provider-neutral data is the `workflows` and `agents` sections: tiers, reasoning levels, turn limits and constants (D43, BR-F5-13). The tier-to-model mapping lives in a `catalogue` section of the same file, with no provider name as its key. It is the only place that names models (opus, sonnet, haiku), as D43's model catalogue does. A separate catalogue file per provider is left to the engine (T5.25).
- The agent files keep `model`, `effort` and `maxTurns` in their frontmatter, because the AI tool reads them there and `test_agent_definitions.py` checks them against TKT-7. A wiring test ties them to `harness.json` instead, so every agent runs on the model it ran on before (D47, BR-F5-10). Making the agent bodies provider-neutral (BR-F5-13's agent instructions) is left to T5.25.
- The constants of the workflows are taken to be the numeric `const` values of `ticket-run.js`: `MAX_PARALLEL` (8), `MAX_FIX_ROUNDS` (2) and `OUTLINE_PARTS` (3). The runner's single retry and the finish loop stay in code. `ticket-plan.js` is unchanged, because the roadmap row and TICKET.md name only `ticket-run.js`.
- The workflow API reads no file, so `ticket-run.js` reads `.claude/harness.json` through one more step of the existing gate runner call. This adds no agent and keeps TKT-7's one runner per gate. As D47's first rule says, a missing or unreadable value falls back to today's value, kept in one `DEFAULT_WORKFLOW` line, and the run logs that it did.
- "Each step records its model and reasoning level" is built as one workflow log line per agent call: `Step <label>: agent <kind>, tier <tier>, model <model>, reasoning <level>`. The workflow's log is the bootstrap's run journal. Values that cannot be read are `not known` (REQ-T06-18 AC1). Provider, turns used and tokens are not recorded, as TICKET.md limits the scope to the model and reasoning level.
- AC5 (a run recorded before is shown as before) holds because no reader of past runs changes (`progress.py`, PROGRESS.md, the workflow's results), and no prompt, label or result of the workflow changes. The new records are additional log lines only.
- The turn-limit line that ends each agent file is exactly `**Turn limit:** <n> turns.`. The ticket and REQ-T06-18 fix no wording, so it is the shortest neutral sentence a test can match.
- `tests/harness/wiring/` already holds 5 Python files, its limit (planner facts), so the new wiring tests go in four new sub-folders: `tiers/`, `turns/`, `settings/` and `steps/`. Their first words differ, so they pass the sibling-folders rule. The workflow tests reuse `tests/harness/workflows/helpers.py` unchanged.
- T3.14's interface is not known yet (planner facts), and it also edits `ticket-run.js`. K06 works on the version of the file in the tree, and no test pins a line that T3.14 is likely to change.
- No README covers `.claude/` or `tests/harness/`, so the ticket has no README task (TKT-29). The TKT-7 page and `enforcement.json` are updated so that the rule names its new enforcers (TKT-22). The TKT-7 table is kept exactly as it is, because `test_agent_definitions.py` parses it.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04) | 4 of 4 |
| 2 | [K05](#k05), [K06](#k06), [K08](#k08) | 3 of 3 |
| 3 | [K07](#k07) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: agent tiers and workflow constants as provider-neutral data in .claude/harness.json | 🧪 test-writer | none | [K05](#k05), [K08](#k08) |
| 1 | [K02](#k02) Tests: each agent's instructions end with its turn limit, tied to its setting | 🧪 test-writer | none | [K05](#k05), [K08](#k08) |
| 1 | [K03](#k03) Tests: ticket-run.js reads its constants from .claude/harness.json at the gate | 🧪 test-writer | none | [K06](#k06), [K08](#k08) |
| 1 | [K04](#k04) Tests: each step of a run records its model and reasoning level | 🧪 test-writer | none | [K06](#k06), [K08](#k08) |
| 2 | [K05](#k05) Data: workflow constants, agent tiers and turn limits in .claude/harness.json; turn limit at the end of each agent | 🐍 implementer | [K01](#k01), [K02](#k02) | [K07](#k07) |
| 2 | [K06](#k06) ticket-run.js: read the constants and agent tiers at the gate, record each step's model and reasoning level | 🐍 implementer | [K03](#k03), [K04](#k04) | [K07](#k07) |
| 2 | [K08](#k08) enforcement.json: the new wiring tests enforce TKT-7 | 🐍 implementer | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04) | none |
| 3 | [K07](#k07) TKT-7 page: tiers, reasoning levels, turn limits and constants as data in .claude/harness.json | 📝 doc-writer | [K05](#k05), [K06](#k06) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: agent tiers and workflow constants as provider-neutral data in .claude/harness.json"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: each agent's instructions end with its turn limit, tied to its setting"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: ticket-run.js reads its constants from .claude/harness.json at the gate"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: each step of a run records its model and reasoning level"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K05["K05 · 🐍 implementer<br/>Data: workflow constants, agent tiers and turn limits in .claude/harness.json; turn limit at the end of each agent"]:::implementer
    K06["K06 · 🐍 implementer<br/>ticket-run.js: read the constants and agent tiers at the gate, record each step's model and reasoning level"]:::implementer
    K08["K08 · 🐍 implementer<br/>enforcement.json: the new wiring tests enforce TKT-7"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K07["K07 · 📝 doc-writer<br/>TKT-7 page: tiers, reasoning levels, turn limits and constants as data in .claude/harness.json"]:::doc_writer
  end
  K01 --> K05
  K02 --> K05
  K03 --> K06
  K04 --> K06
  K01 --> K08
  K02 --> K08
  K03 --> K08
  K04 --> K08
  K05 --> K07
  K06 --> K07
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: agent tiers and workflow constants as provider-neutral data in .claude/harness.json

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K05](#k05), [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/harness/wiring/tiers/test_agent_tiers.py`

**Done when:** `uv run pytest tests/harness/wiring/tiers --collect-only -q` collects every test with no error. `uv run pytest tests/harness/wiring/tiers -n 2` fails only because `.claude/harness.json` lacks the new keys. `uv run ruff check tests/harness/wiring/tiers` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

Write the static wiring tests that check `.claude/harness.json` holds the workflow constants and the tier of each agent as data that names no provider. Apply: D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), plus TKT-7 (docs/harness/rules/tkt-7.md).

`tests/harness/wiring/` already holds 5 Python files, its limit, so the file goes in the new sub-folder `tests/harness/wiring/tiers/`, with no `__init__.py`. Import the helpers you need from `tests.harness.wiring.helpers` (`read_json`, `agent_files`, `agent_frontmatter`, `agent_path`, `repo_root`). Do not change that file.

Write one class, `TestAgentTiers`. Its tests, named as sentences:
- the `agents` keys are exactly the stems of `.claude/agents/*.md`;
- each agent kind is on the tier and reasoning level of BR-F5-10 and TKT-7 (parametrised over the 13 kinds of the interface);
- every tier is one of `strong`, `mid` or `light`, and every reasoning level one of `low`, `medium` or `high`;
- `catalogue.tiers[tier]` equals the frontmatter `model` of each agent, and `catalogue.reasoning[reasoning]` equals its `effort`, so each agent runs on the model it ran on before;
- `workflows['ticket-run']` equals `{max_parallel: 8, max_fix_rounds: 2, outline_parts: 3}`;
- `workflows` and `agents` name no model, provider or tool;
- a copy of the data with a model name injected under `agents` is found by `neutral_problems`;
- the keys `harness.json` had before (`repo`, `owner`, `owner_type`, `project_title`, `product`, `image_prefix`, `throttle`) are all still there.

Use `pytest.mark.parametrize` for the cases of one behaviour, typing from `typing` (`List`, `Dict`), and `from __future__ import annotations` first. The tests must load, and they fail against today's `harness.json`, which has no `agents` key. Prove they load with `uv run pytest tests/harness/wiring/tiers --collect-only -q`.

Interface (the tests and the code meet on it): Data, no Python source module. Tests read it with tests.harness.wiring.helpers (repo_root, repo_text, read_json, agent_frontmatter, agent_body, agent_files, agent_path), which stays unchanged.

.claude/harness.json keeps every key it has today (repo, owner, owner_type, project_title, product, image_prefix, throttle, with their values) and gains three top-level keys, in snake_case like its others:
- "workflows": {"ticket-run": {"max_parallel": 8, "max_fix_rounds": 2, "outline_parts": 3}}
- "agents": {&lt;agent kind>: {"tier": str, "reasoning": str, "max_turns": int}}. The agent kind is the stem of each .claude/agents/*.md file: all 13 of them and only those. tier is one of strong, mid or light. reasoning is one of high, medium or low. max_turns equals int(frontmatter maxTurns) of that agent's file. The kinds:
  - strong / high: planner (40), reviewer (60), efficiency-analyst (60)
  - mid / medium: implementer (80), test-writer (80), frontend-implementer (80), integrator (60), ticket-writer (40), explainer (60)
  - light / low: doc-writer (80), scribe (30), verifier (40), runner (4)
- "catalogue": {"tiers": {"strong": "opus", "mid": "sonnet", "light": "haiku"}, "reasoning": {"high": "high", "medium": "medium", "low": "low"}}

Neutral data (BR-F5-13): no key or string value anywhere under "workflows" or "agents" contains, case-insensitively, a model name of catalogue.tiers (opus, sonnet, haiku) or one of the provider or tool words claude, anthropic, openai, gpt, gemini, google, mistral, codex, copilot, cursor. Only "catalogue" names models, and it names no provider.

Ties (TKT-7, D47): for every agent file, catalogue.tiers[agents[kind].tier] == frontmatter model, and catalogue.reasoning[agents[kind].reasoning] == frontmatter effort. Both stay as they are today.

.claude/agents/&lt;kind>.md: the frontmatter does not change (name, description, tools, model, effort, color, isolation, maxTurns...). The last non-empty line of each file is exactly "**Turn limit:** &lt;n> turns.", which matches ^\*\*Turn limit:\*\* (\d+) turns\.$, where n == int(frontmatter maxTurns) == harness.json agents[kind].max_turns. Nothing else in the body changes.

Test modules:
- tests/harness/wiring/tiers/test_agent_tiers.py holds class TestAgentTiers, with the helper method neutral_problems(self, data: Dict[str, JsonValue]) -> List[str] (JsonValue from pydantic). It returns one problem per forbidden word found under data['workflows'] or data['agents'], and [] for neutral data.
- tests/harness/wiring/turns/test_agent_turn_limits.py holds class TestAgentTurnLimits, with the helper method turn_limit_problems(self, path: Path, max_turns: int) -> List[str]. It returns [] when the last non-empty line of the agent file at path is "**Turn limit:** &lt;max_turns> turns." and the frontmatter maxTurns equals max_turns. Otherwise it returns one problem naming the file and both numbers, or the missing line.

### <a id="k02"></a>K02: Tests: each agent's instructions end with its turn limit, tied to its setting

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K05](#k05), [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/harness/wiring/turns/test_agent_turn_limits.py`

**Done when:** `uv run pytest tests/harness/wiring/turns --collect-only -q` collects with no error. Its tests on the real agent files fail until the agents end with their turn limit, and the tmp-copy tests pass. `uv run ruff check tests/harness/wiring/turns` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

Write the wiring test of REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), acceptance criterion 2. Each agent's instructions in `.claude/agents/` must end with its turn limit, and the test must fail when that limit differs from the agent's setting. The setting is the `maxTurns` of its frontmatter and `agents[kind].max_turns` in `.claude/harness.json`. Also apply D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

`tests/harness/wiring/` already holds its 5 Python files, so the file goes in the new sub-folder `tests/harness/wiring/turns/`, with no `__init__.py`. Use the helpers of `tests.harness.wiring.helpers` (`agent_files`, `agent_frontmatter`, `read_json`), unchanged.

Write one class, `TestAgentTurnLimits`, with the helper method `turn_limit_problems` of the interface. Its tests:
- every agent file ends with its turn limit, equal to its frontmatter `maxTurns` and to `harness.json` `agents[kind].max_turns`. Parametrise over the stems of `agent_files()`.
- a copy of an agent file in `tmp_path` whose last line states another number is found: `turn_limit_problems` returns a problem.
- a copy without the line is found.
- a matching copy gives no problem.

The tests must load. They fail today, because no agent file ends with that line yet. Prove they load with `uv run pytest tests/harness/wiring/turns --collect-only -q`.

Interface (the tests and the code meet on it): Data, no Python source module. Tests read it with tests.harness.wiring.helpers (repo_root, repo_text, read_json, agent_frontmatter, agent_body, agent_files, agent_path), which stays unchanged.

.claude/harness.json keeps every key it has today (repo, owner, owner_type, project_title, product, image_prefix, throttle, with their values) and gains three top-level keys, in snake_case like its others:
- "workflows": {"ticket-run": {"max_parallel": 8, "max_fix_rounds": 2, "outline_parts": 3}}
- "agents": {&lt;agent kind>: {"tier": str, "reasoning": str, "max_turns": int}}. The agent kind is the stem of each .claude/agents/*.md file: all 13 of them and only those. tier is one of strong, mid or light. reasoning is one of high, medium or low. max_turns equals int(frontmatter maxTurns) of that agent's file. The kinds:
  - strong / high: planner (40), reviewer (60), efficiency-analyst (60)
  - mid / medium: implementer (80), test-writer (80), frontend-implementer (80), integrator (60), ticket-writer (40), explainer (60)
  - light / low: doc-writer (80), scribe (30), verifier (40), runner (4)
- "catalogue": {"tiers": {"strong": "opus", "mid": "sonnet", "light": "haiku"}, "reasoning": {"high": "high", "medium": "medium", "low": "low"}}

Neutral data (BR-F5-13): no key or string value anywhere under "workflows" or "agents" contains, case-insensitively, a model name of catalogue.tiers (opus, sonnet, haiku) or one of the provider or tool words claude, anthropic, openai, gpt, gemini, google, mistral, codex, copilot, cursor. Only "catalogue" names models, and it names no provider.

Ties (TKT-7, D47): for every agent file, catalogue.tiers[agents[kind].tier] == frontmatter model, and catalogue.reasoning[agents[kind].reasoning] == frontmatter effort. Both stay as they are today.

.claude/agents/&lt;kind>.md: the frontmatter does not change (name, description, tools, model, effort, color, isolation, maxTurns...). The last non-empty line of each file is exactly "**Turn limit:** &lt;n> turns.", which matches ^\*\*Turn limit:\*\* (\d+) turns\.$, where n == int(frontmatter maxTurns) == harness.json agents[kind].max_turns. Nothing else in the body changes.

Test modules:
- tests/harness/wiring/tiers/test_agent_tiers.py holds class TestAgentTiers, with the helper method neutral_problems(self, data: Dict[str, JsonValue]) -> List[str] (JsonValue from pydantic). It returns one problem per forbidden word found under data['workflows'] or data['agents'], and [] for neutral data.
- tests/harness/wiring/turns/test_agent_turn_limits.py holds class TestAgentTurnLimits, with the helper method turn_limit_problems(self, path: Path, max_turns: int) -> List[str]. It returns [] when the last non-empty line of the agent file at path is "**Turn limit:** &lt;max_turns> turns." and the frontmatter maxTurns equals max_turns. Otherwise it returns one problem naming the file and both numbers, or the missing line.

### <a id="k03"></a>K03: Tests: ticket-run.js reads its constants from .claude/harness.json at the gate

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06), [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/harness/wiring/settings/test_workflow_settings.py`

**Done when:** `uv run pytest tests/harness/wiring/settings --collect-only -q` collects with no error, and the tests fail against today's `ticket-run.js`. `uv run ruff check tests/harness/wiring/settings` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

Write the tests that check `.claude/workflows/ticket-run.js` takes its constants from `.claude/harness.json` (D43, docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md; BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md). The workflow reads them in its one gate runner step (TKT-7, docs/harness/rules/tkt-7.md), and a home without them runs with today's values (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

`tests/harness/wiring/` is at its 5-file limit, so the file goes in the new sub-folder `tests/harness/wiring/settings/`, with no `__init__.py`. Run the workflow under node with `tests.harness.workflows.helpers`: `simulate`, `gate_commands`, `step`, `calls_of`, `js_constant`, `RUN`, `TREE` and `ANSWERS`. Do not change that file.

To give the settings, pass `gate_commands(**{".claude/harness.json": step([json.dumps(SETTINGS)])})`, where `SETTINGS` is a test constant of your own holding `workflows`, `agents` and `catalogue` as the interface says. Do not read the real `harness.json`.

Write one class, `TestWorkflowSettings`. Its tests:
- the single gate runner call (label `gate T9.99`) has `.claude/harness.json` in its prompt;
- with `outline_parts: 2` in `SETTINGS`, the outline runner calls are exactly `outline 1/2 T9.99` and `outline 2/2 T9.99`, and the run still ends with `awaitingReview` True;
- with no settings output (the default `gate_commands()`), there are three outline parts as today, the run ends as today, and the logs hold exactly `Workflow settings not read from .claude/harness.json: today's values are used (D47)`;
- `max_fix_rounds` from the data bounds the review rounds. Give a reviewer that always answers `changes` with one blocking finding on `tests/a.py` (owned by K01 of the helpers' TASKS). With `max_fix_rounds: 1`, there is exactly one reviewer call fewer than with the default value of 2;
- `js_constant(RUN, "DEFAULT_WORKFLOW")` holds `max_parallel: 8`, `max_fix_rounds: 2` and `outline_parts: 3`;
- the source no longer holds the lines `const MAX_PARALLEL = 8`, `const MAX_FIX_ROUNDS = 2` or `const OUTLINE_PARTS = 3`.

The tests must load and, run before the code exists, fail. Prove they load with `uv run pytest tests/harness/wiring/settings --collect-only -q`.

Interface (the tests and the code meet on it): Interface of .claude/workflows/ticket-run.js, a JavaScript workflow run by the Workflow tool. Tests run it under node through tests/harness/workflows/helpers.py, unchanged: simulate, gate_commands, step, calls_of, js_constant, js_function, RUN, TICKET, TREE, TASKS, ANSWERS.

The settings it reads come from .claude/harness.json, as top-level keys:
- workflows: {"ticket-run": {"max_parallel": int, "max_fix_rounds": int, "outline_parts": int}}
- agents: {&lt;agent kind>: {"tier": "strong"|"mid"|"light", "reasoning": "high"|"medium"|"low", "max_turns": int}}
- catalogue: {"tiers": {&lt;tier>: &lt;model>}, "reasoning": {&lt;level>: &lt;effort>}}

In ticket-run.js:
- One single line: const DEFAULT_WORKFLOW = { max_parallel: 8, max_fix_rounds: 2, outline_parts: 3 }. These are today's values, used only when .claude/harness.json gives none (D47).
- The lines const MAX_PARALLEL = 8, const MAX_FIX_ROUNDS = 2 and const OUTLINE_PARTS = 3 no longer exist. MAX_PARALLEL, MAX_FIX_ROUNDS and OUTLINE_PARTS (declared any other way) take the values read at the gate, and every place that used them uses those values.
- GATE_STEPS gains one step, { name: 'settings', command: &lt;command> }, with no when guard. Its command contains the text .claude/harness.json and none of these texts: grep -m1, plan.py outline, ticket_tree.py, review-findings.json, check_plan.py, tickets.py check, board.py move, progress.py. It prints the JSON object of .claude/harness.json (at least its workflows, agents and catalogue keys), for example cat .claude/harness.json. No other step's command or when guard changes. The gate stays one runner call, labelled `gate <ID>`, through runSteps('', GATE_STEPS, ...).
- function settingsOf(lines) returns { workflow: { max_parallel, max_fix_rounds, outline_parts }, agents, catalogue }. It reads the settings step's output with jsonOf. Each workflow value comes from workflows['ticket-run'] when it is an integer within its bound (max_parallel >= 1, max_fix_rounds >= 0, outline_parts >= 1), and from DEFAULT_WORKFLOW otherwise. agents and catalogue are {} when missing.
- When the settings step gives no object with workflows['ticket-run'] (no output, a non-zero exit, no JSON), the run logs exactly the line "Workflow settings not read from .claude/harness.json: today's values are used (D47)" and runs as it does today.
- Step records (REQ-T06-18): every agent call of the run is logged once, when it ends. That covers every agentType, the runner included, and each retry is its own step. The log line is exactly "Step &lt;label>: agent &lt;agentType>, tier &lt;tier>, model &lt;model>, reasoning &lt;reasoning>", where:
  - label is opts.label, or the agentType when there is none;
  - tier = agents[agentType].tier;
  - reasoning = agents[agentType].reasoning;
  - model = catalogue.tiers[tier];
  - each value that cannot be read is the text "not known".
  The calls made before the gate's settings are read (the gate's runner calls) are logged right after the gate returns, with the settings it read, before any stop of the run. function stepRecordOf(agentType, label) returns { label, agent, tier, model, reasoning }.
- Nothing else changes: prompts, labels, schemas, phases, the returned results and the PROGRESS.md events are as today, so a run recorded before reads as before. Every existing test of tests/harness/workflows and tests/harness/wiring passes unchanged.

Test modules:
- tests/harness/wiring/settings/test_workflow_settings.py holds class TestWorkflowSettings.
- tests/harness/wiring/steps/test_step_records.py holds class TestStepRecords.
In both, settings are given with gate_commands(**{".claude/harness.json": step([json.dumps(SETTINGS)])}).

### <a id="k04"></a>K04: Tests: each step of a run records its model and reasoning level

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06), [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/harness/wiring/steps/test_step_records.py`

**Done when:** `uv run pytest tests/harness/wiring/steps --collect-only -q` collects with no error, and the tests fail against today's `ticket-run.js`. `uv run ruff check tests/harness/wiring/steps` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

Write the tests of REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), acceptance criteria 1 and 5, as the ticket builds them. Every step of a ticket run records its model and reasoning level, which `.claude/workflows/ticket-run.js` logs from the provider-neutral data of `.claude/harness.json`. A value that cannot be read is `not known`, and nothing a run recorded before reads changes. Also apply D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

`tests/harness/wiring/` is at its 5-file limit, so the file goes in the new sub-folder `tests/harness/wiring/steps/`, with no `__init__.py`. Run the workflow with `tests.harness.workflows.helpers` (`simulate`, `gate_commands`, `step`, `calls_of`, `RUN`), unchanged. Give the settings as a `SETTINGS` constant of your own, with `agents` for runner, test-writer, implementer, integrator, verifier, reviewer, explainer and scribe (tiers and reasoning as BR-F5-10) and `catalogue` `{tiers: {strong: opus, mid: sonnet, light: haiku}, reasoning: {...}}`, through `gate_commands(**{".claude/harness.json": step([json.dumps(SETTINGS)])})`.

Write one class, `TestStepRecords`. Its tests:
- with the settings, the logs hold `Step gate T9.99: agent runner, tier light, model haiku, reasoning low`, `Step K01 test-writer: agent test-writer, tier mid, model sonnet, reasoning medium`, `Step verifier round 1: agent verifier, tier light, model haiku, reasoning low` and `Step reviewer round 1: agent reviewer, tier strong, model opus, reasoning high`;
- every agent call has exactly one `Step ` log line: the number of log lines starting with `Step ` equals `len(ran["calls"])`, and each call's label appears in one;
- without settings (the default `gate_commands()`), each `Step ` line ends with `tier not known, model not known, reasoning not known`, and the run still ends with `awaitingReview` True;
- a gate runner retried once (`replies=[{"exit_code": 0, "output": []}]`) gives two `Step gate T9.99:` lines;
- a run stopped at the gate (`"grep -m1": step(["**Plan:** 🟡 Awaiting approval"], 1)`) still logs its gate step;
- the agent calls' prompts and labels are the same with and without settings, so a record changes nothing a run already shows (AC5).

The tests must load, and fail before the code exists. Prove they load with `uv run pytest tests/harness/wiring/steps --collect-only -q`.

Interface (the tests and the code meet on it): Interface of .claude/workflows/ticket-run.js, a JavaScript workflow run by the Workflow tool. Tests run it under node through tests/harness/workflows/helpers.py, unchanged: simulate, gate_commands, step, calls_of, js_constant, js_function, RUN, TICKET, TREE, TASKS, ANSWERS.

The settings it reads come from .claude/harness.json, as top-level keys:
- workflows: {"ticket-run": {"max_parallel": int, "max_fix_rounds": int, "outline_parts": int}}
- agents: {&lt;agent kind>: {"tier": "strong"|"mid"|"light", "reasoning": "high"|"medium"|"low", "max_turns": int}}
- catalogue: {"tiers": {&lt;tier>: &lt;model>}, "reasoning": {&lt;level>: &lt;effort>}}

In ticket-run.js:
- One single line: const DEFAULT_WORKFLOW = { max_parallel: 8, max_fix_rounds: 2, outline_parts: 3 }. These are today's values, used only when .claude/harness.json gives none (D47).
- The lines const MAX_PARALLEL = 8, const MAX_FIX_ROUNDS = 2 and const OUTLINE_PARTS = 3 no longer exist. MAX_PARALLEL, MAX_FIX_ROUNDS and OUTLINE_PARTS (declared any other way) take the values read at the gate, and every place that used them uses those values.
- GATE_STEPS gains one step, { name: 'settings', command: &lt;command> }, with no when guard. Its command contains the text .claude/harness.json and none of these texts: grep -m1, plan.py outline, ticket_tree.py, review-findings.json, check_plan.py, tickets.py check, board.py move, progress.py. It prints the JSON object of .claude/harness.json (at least its workflows, agents and catalogue keys), for example cat .claude/harness.json. No other step's command or when guard changes. The gate stays one runner call, labelled `gate <ID>`, through runSteps('', GATE_STEPS, ...).
- function settingsOf(lines) returns { workflow: { max_parallel, max_fix_rounds, outline_parts }, agents, catalogue }. It reads the settings step's output with jsonOf. Each workflow value comes from workflows['ticket-run'] when it is an integer within its bound (max_parallel >= 1, max_fix_rounds >= 0, outline_parts >= 1), and from DEFAULT_WORKFLOW otherwise. agents and catalogue are {} when missing.
- When the settings step gives no object with workflows['ticket-run'] (no output, a non-zero exit, no JSON), the run logs exactly the line "Workflow settings not read from .claude/harness.json: today's values are used (D47)" and runs as it does today.
- Step records (REQ-T06-18): every agent call of the run is logged once, when it ends. That covers every agentType, the runner included, and each retry is its own step. The log line is exactly "Step &lt;label>: agent &lt;agentType>, tier &lt;tier>, model &lt;model>, reasoning &lt;reasoning>", where:
  - label is opts.label, or the agentType when there is none;
  - tier = agents[agentType].tier;
  - reasoning = agents[agentType].reasoning;
  - model = catalogue.tiers[tier];
  - each value that cannot be read is the text "not known".
  The calls made before the gate's settings are read (the gate's runner calls) are logged right after the gate returns, with the settings it read, before any stop of the run. function stepRecordOf(agentType, label) returns { label, agent, tier, model, reasoning }.
- Nothing else changes: prompts, labels, schemas, phases, the returned results and the PROGRESS.md events are as today, so a run recorded before reads as before. Every existing test of tests/harness/workflows and tests/harness/wiring passes unchanged.

Test modules:
- tests/harness/wiring/settings/test_workflow_settings.py holds class TestWorkflowSettings.
- tests/harness/wiring/steps/test_step_records.py holds class TestStepRecords.
In both, settings are given with gate_commands(**{".claude/harness.json": step([json.dumps(SETTINGS)])}).

### <a id="k05"></a>K05: Data: workflow constants, agent tiers and turn limits in .claude/harness.json; turn limit at the end of each agent

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01), [K02](#k02) | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `.claude/harness.json`
- `.claude/agents/doc-writer.md`
- `.claude/agents/efficiency-analyst.md`
- `.claude/agents/explainer.md`
- `.claude/agents/frontend-implementer.md`
- `.claude/agents/implementer.md`
- `.claude/agents/integrator.md`
- `.claude/agents/planner.md`
- `.claude/agents/reviewer.md`
- `.claude/agents/runner.md`
- `.claude/agents/scribe.md`
- `.claude/agents/test-writer.md`
- `.claude/agents/ticket-writer.md`
- `.claude/agents/verifier.md`

**Done when:** `uv run pytest tests/harness/wiring/tiers tests/harness/wiring/turns tests/harness/wiring/test_agent_definitions.py tests/harness/wiring/test_harness_settings.py tests/harness/throttle tests/harness/board -n 2` passes, and `python3 -c "import json; json.load(open('.claude/harness.json', encoding='utf-8'))"` exits 0.

**Brief:**

Bootstrap harness only (D34, docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md). Move the constants of the ticket-run workflow and the tier, reasoning level and turn limit of every agent into `.claude/harness.json`, as data that names no provider: D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) and BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md). Give each agent kind the tier of BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) and TKT-7 (docs/harness/rules/tkt-7.md). Add the `catalogue` that maps the tiers and reasoning levels to today's models and efforts. End each agent's instructions with its turn limit, as REQ-T06-18 requires (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md).

Today's behaviour must not change (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md):
- keep every existing key of `harness.json` and its value, so the throttle, board and GitHub readers are unchanged;
- keep every agent's frontmatter as it is (`model`, `effort`, `maxTurns` included), so each agent runs on the model it ran on before;
- only append the final turn-limit line to each agent body.

Keep the 4-space JSON indentation of `harness.json`. The tests are `tests/harness/wiring/tiers/test_agent_tiers.py` (K01) and `tests/harness/wiring/turns/test_agent_turn_limits.py` (K02). Make them pass without changing them.

Interface (the tests and the code meet on it): Data, no Python source module. Tests read it with tests.harness.wiring.helpers (repo_root, repo_text, read_json, agent_frontmatter, agent_body, agent_files, agent_path), which stays unchanged.

.claude/harness.json keeps every key it has today (repo, owner, owner_type, project_title, product, image_prefix, throttle, with their values) and gains three top-level keys, in snake_case like its others:
- "workflows": {"ticket-run": {"max_parallel": 8, "max_fix_rounds": 2, "outline_parts": 3}}
- "agents": {&lt;agent kind>: {"tier": str, "reasoning": str, "max_turns": int}}. The agent kind is the stem of each .claude/agents/*.md file: all 13 of them and only those. tier is one of strong, mid or light. reasoning is one of high, medium or low. max_turns equals int(frontmatter maxTurns) of that agent's file. The kinds:
  - strong / high: planner (40), reviewer (60), efficiency-analyst (60)
  - mid / medium: implementer (80), test-writer (80), frontend-implementer (80), integrator (60), ticket-writer (40), explainer (60)
  - light / low: doc-writer (80), scribe (30), verifier (40), runner (4)
- "catalogue": {"tiers": {"strong": "opus", "mid": "sonnet", "light": "haiku"}, "reasoning": {"high": "high", "medium": "medium", "low": "low"}}

Neutral data (BR-F5-13): no key or string value anywhere under "workflows" or "agents" contains, case-insensitively, a model name of catalogue.tiers (opus, sonnet, haiku) or one of the provider or tool words claude, anthropic, openai, gpt, gemini, google, mistral, codex, copilot, cursor. Only "catalogue" names models, and it names no provider.

Ties (TKT-7, D47): for every agent file, catalogue.tiers[agents[kind].tier] == frontmatter model, and catalogue.reasoning[agents[kind].reasoning] == frontmatter effort. Both stay as they are today.

.claude/agents/&lt;kind>.md: the frontmatter does not change (name, description, tools, model, effort, color, isolation, maxTurns...). The last non-empty line of each file is exactly "**Turn limit:** &lt;n> turns.", which matches ^\*\*Turn limit:\*\* (\d+) turns\.$, where n == int(frontmatter maxTurns) == harness.json agents[kind].max_turns. Nothing else in the body changes.

Test modules:
- tests/harness/wiring/tiers/test_agent_tiers.py holds class TestAgentTiers, with the helper method neutral_problems(self, data: Dict[str, JsonValue]) -> List[str] (JsonValue from pydantic). It returns one problem per forbidden word found under data['workflows'] or data['agents'], and [] for neutral data.
- tests/harness/wiring/turns/test_agent_turn_limits.py holds class TestAgentTurnLimits, with the helper method turn_limit_problems(self, path: Path, max_turns: int) -> List[str]. It returns [] when the last non-empty line of the agent file at path is "**Turn limit:** &lt;max_turns> turns." and the frontmatter maxTurns equals max_turns. Otherwise it returns one problem naming the file and both numbers, or the missing line.

### <a id="k06"></a>K06: ticket-run.js: read the constants and agent tiers at the gate, record each step's model and reasoning level

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03), [K04](#k04) | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `.claude/workflows/ticket-run.js`

**Done when:** `uv run pytest tests/harness/wiring/settings tests/harness/wiring/steps tests/harness/wiring/test_ticket_workflows.py tests/harness/wiring/test_agent_definitions.py tests/harness/workflows -n 2` passes, and `node --check .claude/workflows/ticket-run.js` cannot be used on its top-level await, so the simulation tests are the syntax check.

**Brief:**

Bootstrap harness only (D34, docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md). Change `.claude/workflows/ticket-run.js` in three ways:
- it reads its constants (`max_parallel`, `max_fix_rounds`, `outline_parts`) and the agents' tiers, reasoning levels and catalogue from `.claude/harness.json` (D43, docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md; BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md);
- it logs, for every step of the run, its agent, tier, model and reasoning level (REQ-T06-18, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md; BR-F5-10, docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md);
- it falls back to today's values when the data is missing (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

The workflow API reads no file, so the data comes from one more step of the existing gate runner call (TKT-7, docs/harness/rules/tkt-7.md: one gate costs one runner). Record steps without changing any prompt, label, schema or result. One way is a single recording function that every `agent(...)` call site goes through. Keep every existing comment, string and function signature that the tests of `tests/harness/workflows/` and `tests/harness/wiring/test_ticket_workflows.py` match, such as `async function runSteps(dir, steps, opts)`, `const gate = await runSteps('', GATE_STEPS`, `limited(...)`, `(await runTasks(waveTasks, 'Waves')).map(r => laterOnly(r, w))` and `agentType: 'explainer'`.

The new tests are `tests/harness/wiring/settings/test_workflow_settings.py` (K03) and `tests/harness/wiring/steps/test_step_records.py` (K04). Make them pass without changing them, and keep every existing test passing as it is (AC6). Note that T3.14 edits this file too: work on the version in the tree.

Interface (the tests and the code meet on it): Interface of .claude/workflows/ticket-run.js, a JavaScript workflow run by the Workflow tool. Tests run it under node through tests/harness/workflows/helpers.py, unchanged: simulate, gate_commands, step, calls_of, js_constant, js_function, RUN, TICKET, TREE, TASKS, ANSWERS.

The settings it reads come from .claude/harness.json, as top-level keys:
- workflows: {"ticket-run": {"max_parallel": int, "max_fix_rounds": int, "outline_parts": int}}
- agents: {&lt;agent kind>: {"tier": "strong"|"mid"|"light", "reasoning": "high"|"medium"|"low", "max_turns": int}}
- catalogue: {"tiers": {&lt;tier>: &lt;model>}, "reasoning": {&lt;level>: &lt;effort>}}

In ticket-run.js:
- One single line: const DEFAULT_WORKFLOW = { max_parallel: 8, max_fix_rounds: 2, outline_parts: 3 }. These are today's values, used only when .claude/harness.json gives none (D47).
- The lines const MAX_PARALLEL = 8, const MAX_FIX_ROUNDS = 2 and const OUTLINE_PARTS = 3 no longer exist. MAX_PARALLEL, MAX_FIX_ROUNDS and OUTLINE_PARTS (declared any other way) take the values read at the gate, and every place that used them uses those values.
- GATE_STEPS gains one step, { name: 'settings', command: &lt;command> }, with no when guard. Its command contains the text .claude/harness.json and none of these texts: grep -m1, plan.py outline, ticket_tree.py, review-findings.json, check_plan.py, tickets.py check, board.py move, progress.py. It prints the JSON object of .claude/harness.json (at least its workflows, agents and catalogue keys), for example cat .claude/harness.json. No other step's command or when guard changes. The gate stays one runner call, labelled `gate <ID>`, through runSteps('', GATE_STEPS, ...).
- function settingsOf(lines) returns { workflow: { max_parallel, max_fix_rounds, outline_parts }, agents, catalogue }. It reads the settings step's output with jsonOf. Each workflow value comes from workflows['ticket-run'] when it is an integer within its bound (max_parallel >= 1, max_fix_rounds >= 0, outline_parts >= 1), and from DEFAULT_WORKFLOW otherwise. agents and catalogue are {} when missing.
- When the settings step gives no object with workflows['ticket-run'] (no output, a non-zero exit, no JSON), the run logs exactly the line "Workflow settings not read from .claude/harness.json: today's values are used (D47)" and runs as it does today.
- Step records (REQ-T06-18): every agent call of the run is logged once, when it ends. That covers every agentType, the runner included, and each retry is its own step. The log line is exactly "Step &lt;label>: agent &lt;agentType>, tier &lt;tier>, model &lt;model>, reasoning &lt;reasoning>", where:
  - label is opts.label, or the agentType when there is none;
  - tier = agents[agentType].tier;
  - reasoning = agents[agentType].reasoning;
  - model = catalogue.tiers[tier];
  - each value that cannot be read is the text "not known".
  The calls made before the gate's settings are read (the gate's runner calls) are logged right after the gate returns, with the settings it read, before any stop of the run. function stepRecordOf(agentType, label) returns { label, agent, tier, model, reasoning }.
- Nothing else changes: prompts, labels, schemas, phases, the returned results and the PROGRESS.md events are as today, so a run recorded before reads as before. Every existing test of tests/harness/workflows and tests/harness/wiring passes unchanged.

Test modules:
- tests/harness/wiring/settings/test_workflow_settings.py holds class TestWorkflowSettings.
- tests/harness/wiring/steps/test_step_records.py holds class TestStepRecords.
In both, settings are given with gate_commands(**{".claude/harness.json": step([json.dumps(SETTINGS)])}).

### <a id="k08"></a>K08: enforcement.json: the new wiring tests enforce TKT-7

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04) | none |

**Files** (only this task may change them in its wave):

- `.claude/rules/enforcement.json`

**Done when:** `uv run pytest tests/harness/wiring/test_enforcement.py -n 2` passes, and the `TKT-7` list names the four test files.

**Brief:**

TKT-22 says every rule names its enforcers. Add four `kind: "test"` entries to the `"TKT-7"` list in `.claude/rules/enforcement.json`, after its existing entries, keeping the file's indentation and order:
- `tests/harness/wiring/tiers/test_agent_tiers.py`: each agent kind's tier and reasoning level come from `.claude/harness.json` as provider-neutral data, and its catalogue gives the model and effort the agent ran on before (D43, docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md; BR-F5-10, docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md; BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md).
- `tests/harness/wiring/turns/test_agent_turn_limits.py`: each agent's instructions end with its turn limit, equal to its setting (REQ-T06-18, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md).
- `tests/harness/wiring/settings/test_workflow_settings.py`: the run reads its constants from `.claude/harness.json` at the gate, and keeps today's values without them (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- `tests/harness/wiring/steps/test_step_records.py`: every step of a run records its model and reasoning level (REQ-T06-18).

Write each `what` as one short sentence. Change nothing else.

### <a id="k07"></a>K07: TKT-7 page: tiers, reasoning levels, turn limits and constants as data in .claude/harness.json

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K05](#k05), [K06](#k06) | none |

**Files** (only this task may change them in its wave):

- `docs/harness/rules/tkt-7.md`

**Done when:** `uv run pytest tests/harness/wiring/test_agent_definitions.py tests/harness/rules -n 2` passes, and the page states where the tiers, reasoning levels, turn limits and workflow constants live, and names the four new tests under **Check:**.

**Brief:**

Update the TKT-7 rule page, `docs/harness/rules/tkt-7.md`, to match what the ticket built. Read `.claude/harness.json` and the top of `.claude/workflows/ticket-run.js` first.
- **Rule:** each agent kind's tier (`strong`, `mid`, `light`), reasoning level (`low`, `medium`, `high`) and turn limit, and the ticket-run constants (`max_parallel`, `max_fix_rounds`, `outline_parts`), are now provider-neutral data in `.claude/harness.json` (D43, docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md; BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md).
- Its `catalogue` maps each tier and level to the model and effort that each agent file's frontmatter holds, unchanged (BR-F5-10, docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md; D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- Each agent's instructions end with `**Turn limit:** <n> turns.`, equal to its `maxTurns`.
- The run gate reads the data in its one runner step, and falls back to today's values when it cannot.
- Every step of a run logs its agent, tier, model and reasoning level (REQ-T06-18, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md).
- **Check:** name the four new tests: `tests/harness/wiring/tiers/test_agent_tiers.py`, `tests/harness/wiring/turns/test_agent_turn_limits.py`, `tests/harness/wiring/settings/test_workflow_settings.py` and `tests/harness/wiring/steps/test_step_records.py`.

**Keep the table `| Agent | Model | Effort | Why |` with its columns, rows and values exactly as they are**: `tests/harness/wiring/test_agent_definitions.py` parses it. Keep the first heading line (`# <a id="tkt-7"></a>TKT-7: ...`). Plain British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: agent tiers and workflow constants as provider-neutral data in .claude/harness.json",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/wiring/tiers/test_agent_tiers.py"
    ],
    "brief": "Write the static wiring tests that check `.claude/harness.json` holds the workflow constants and the tier of each agent as data that names no provider. Apply: D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md), plus TKT-7 (docs/harness/rules/tkt-7.md).\n\n`tests/harness/wiring/` already holds 5 Python files, its limit, so the file goes in the new sub-folder `tests/harness/wiring/tiers/`, with no `__init__.py`. Import the helpers you need from `tests.harness.wiring.helpers` (`read_json`, `agent_files`, `agent_frontmatter`, `agent_path`, `repo_root`). Do not change that file.\n\nWrite one class, `TestAgentTiers`. Its tests, named as sentences:\n- the `agents` keys are exactly the stems of `.claude/agents/*.md`;\n- each agent kind is on the tier and reasoning level of BR-F5-10 and TKT-7 (parametrised over the 13 kinds of the interface);\n- every tier is one of `strong`, `mid` or `light`, and every reasoning level one of `low`, `medium` or `high`;\n- `catalogue.tiers[tier]` equals the frontmatter `model` of each agent, and `catalogue.reasoning[reasoning]` equals its `effort`, so each agent runs on the model it ran on before;\n- `workflows['ticket-run']` equals `{max_parallel: 8, max_fix_rounds: 2, outline_parts: 3}`;\n- `workflows` and `agents` name no model, provider or tool;\n- a copy of the data with a model name injected under `agents` is found by `neutral_problems`;\n- the keys `harness.json` had before (`repo`, `owner`, `owner_type`, `project_title`, `product`, `image_prefix`, `throttle`) are all still there.\n\nUse `pytest.mark.parametrize` for the cases of one behaviour, typing from `typing` (`List`, `Dict`), and `from __future__ import annotations` first. The tests must load, and they fail against today's `harness.json`, which has no `agents` key. Prove they load with `uv run pytest tests/harness/wiring/tiers --collect-only -q`.\n\nInterface (the tests and the code meet on it): Data, no Python source module. Tests read it with tests.harness.wiring.helpers (repo_root, repo_text, read_json, agent_frontmatter, agent_body, agent_files, agent_path), which stays unchanged.\n\n.claude/harness.json keeps every key it has today (repo, owner, owner_type, project_title, product, image_prefix, throttle, with their values) and gains three top-level keys, in snake_case like its others:\n- \"workflows\": {\"ticket-run\": {\"max_parallel\": 8, \"max_fix_rounds\": 2, \"outline_parts\": 3}}\n- \"agents\": {<agent kind>: {\"tier\": str, \"reasoning\": str, \"max_turns\": int}}. The agent kind is the stem of each .claude/agents/*.md file: all 13 of them and only those. tier is one of strong, mid or light. reasoning is one of high, medium or low. max_turns equals int(frontmatter maxTurns) of that agent's file. The kinds:\n  - strong / high: planner (40), reviewer (60), efficiency-analyst (60)\n  - mid / medium: implementer (80), test-writer (80), frontend-implementer (80), integrator (60), ticket-writer (40), explainer (60)\n  - light / low: doc-writer (80), scribe (30), verifier (40), runner (4)\n- \"catalogue\": {\"tiers\": {\"strong\": \"opus\", \"mid\": \"sonnet\", \"light\": \"haiku\"}, \"reasoning\": {\"high\": \"high\", \"medium\": \"medium\", \"low\": \"low\"}}\n\nNeutral data (BR-F5-13): no key or string value anywhere under \"workflows\" or \"agents\" contains, case-insensitively, a model name of catalogue.tiers (opus, sonnet, haiku) or one of the provider or tool words claude, anthropic, openai, gpt, gemini, google, mistral, codex, copilot, cursor. Only \"catalogue\" names models, and it names no provider.\n\nTies (TKT-7, D47): for every agent file, catalogue.tiers[agents[kind].tier] == frontmatter model, and catalogue.reasoning[agents[kind].reasoning] == frontmatter effort. Both stay as they are today.\n\n.claude/agents/<kind>.md: the frontmatter does not change (name, description, tools, model, effort, color, isolation, maxTurns...). The last non-empty line of each file is exactly \"**Turn limit:** <n> turns.\", which matches ^\\*\\*Turn limit:\\*\\* (\\d+) turns\\.$, where n == int(frontmatter maxTurns) == harness.json agents[kind].max_turns. Nothing else in the body changes.\n\nTest modules:\n- tests/harness/wiring/tiers/test_agent_tiers.py holds class TestAgentTiers, with the helper method neutral_problems(self, data: Dict[str, JsonValue]) -> List[str] (JsonValue from pydantic). It returns one problem per forbidden word found under data['workflows'] or data['agents'], and [] for neutral data.\n- tests/harness/wiring/turns/test_agent_turn_limits.py holds class TestAgentTurnLimits, with the helper method turn_limit_problems(self, path: Path, max_turns: int) -> List[str]. It returns [] when the last non-empty line of the agent file at path is \"**Turn limit:** <max_turns> turns.\" and the frontmatter maxTurns equals max_turns. Otherwise it returns one problem naming the file and both numbers, or the missing line.",
    "done_when": "`uv run pytest tests/harness/wiring/tiers --collect-only -q` collects every test with no error. `uv run pytest tests/harness/wiring/tiers -n 2` fails only because `.claude/harness.json` lacks the new keys. `uv run ruff check tests/harness/wiring/tiers` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "Data, no Python source module. Tests read it with tests.harness.wiring.helpers (repo_root, repo_text, read_json, agent_frontmatter, agent_body, agent_files, agent_path), which stays unchanged.\n\n.claude/harness.json keeps every key it has today (repo, owner, owner_type, project_title, product, image_prefix, throttle, with their values) and gains three top-level keys, in snake_case like its others:\n- \"workflows\": {\"ticket-run\": {\"max_parallel\": 8, \"max_fix_rounds\": 2, \"outline_parts\": 3}}\n- \"agents\": {<agent kind>: {\"tier\": str, \"reasoning\": str, \"max_turns\": int}}. The agent kind is the stem of each .claude/agents/*.md file: all 13 of them and only those. tier is one of strong, mid or light. reasoning is one of high, medium or low. max_turns equals int(frontmatter maxTurns) of that agent's file. The kinds:\n  - strong / high: planner (40), reviewer (60), efficiency-analyst (60)\n  - mid / medium: implementer (80), test-writer (80), frontend-implementer (80), integrator (60), ticket-writer (40), explainer (60)\n  - light / low: doc-writer (80), scribe (30), verifier (40), runner (4)\n- \"catalogue\": {\"tiers\": {\"strong\": \"opus\", \"mid\": \"sonnet\", \"light\": \"haiku\"}, \"reasoning\": {\"high\": \"high\", \"medium\": \"medium\", \"low\": \"low\"}}\n\nNeutral data (BR-F5-13): no key or string value anywhere under \"workflows\" or \"agents\" contains, case-insensitively, a model name of catalogue.tiers (opus, sonnet, haiku) or one of the provider or tool words claude, anthropic, openai, gpt, gemini, google, mistral, codex, copilot, cursor. Only \"catalogue\" names models, and it names no provider.\n\nTies (TKT-7, D47): for every agent file, catalogue.tiers[agents[kind].tier] == frontmatter model, and catalogue.reasoning[agents[kind].reasoning] == frontmatter effort. Both stay as they are today.\n\n.claude/agents/<kind>.md: the frontmatter does not change (name, description, tools, model, effort, color, isolation, maxTurns...). The last non-empty line of each file is exactly \"**Turn limit:** <n> turns.\", which matches ^\\*\\*Turn limit:\\*\\* (\\d+) turns\\.$, where n == int(frontmatter maxTurns) == harness.json agents[kind].max_turns. Nothing else in the body changes.\n\nTest modules:\n- tests/harness/wiring/tiers/test_agent_tiers.py holds class TestAgentTiers, with the helper method neutral_problems(self, data: Dict[str, JsonValue]) -> List[str] (JsonValue from pydantic). It returns one problem per forbidden word found under data['workflows'] or data['agents'], and [] for neutral data.\n- tests/harness/wiring/turns/test_agent_turn_limits.py holds class TestAgentTurnLimits, with the helper method turn_limit_problems(self, path: Path, max_turns: int) -> List[str]. It returns [] when the last non-empty line of the agent file at path is \"**Turn limit:** <max_turns> turns.\" and the frontmatter maxTurns equals max_turns. Otherwise it returns one problem naming the file and both numbers, or the missing line.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: each agent's instructions end with its turn limit, tied to its setting",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/wiring/turns/test_agent_turn_limits.py"
    ],
    "brief": "Write the wiring test of REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), acceptance criterion 2. Each agent's instructions in `.claude/agents/` must end with its turn limit, and the test must fail when that limit differs from the agent's setting. The setting is the `maxTurns` of its frontmatter and `agents[kind].max_turns` in `.claude/harness.json`. Also apply D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n`tests/harness/wiring/` already holds its 5 Python files, so the file goes in the new sub-folder `tests/harness/wiring/turns/`, with no `__init__.py`. Use the helpers of `tests.harness.wiring.helpers` (`agent_files`, `agent_frontmatter`, `read_json`), unchanged.\n\nWrite one class, `TestAgentTurnLimits`, with the helper method `turn_limit_problems` of the interface. Its tests:\n- every agent file ends with its turn limit, equal to its frontmatter `maxTurns` and to `harness.json` `agents[kind].max_turns`. Parametrise over the stems of `agent_files()`.\n- a copy of an agent file in `tmp_path` whose last line states another number is found: `turn_limit_problems` returns a problem.\n- a copy without the line is found.\n- a matching copy gives no problem.\n\nThe tests must load. They fail today, because no agent file ends with that line yet. Prove they load with `uv run pytest tests/harness/wiring/turns --collect-only -q`.\n\nInterface (the tests and the code meet on it): Data, no Python source module. Tests read it with tests.harness.wiring.helpers (repo_root, repo_text, read_json, agent_frontmatter, agent_body, agent_files, agent_path), which stays unchanged.\n\n.claude/harness.json keeps every key it has today (repo, owner, owner_type, project_title, product, image_prefix, throttle, with their values) and gains three top-level keys, in snake_case like its others:\n- \"workflows\": {\"ticket-run\": {\"max_parallel\": 8, \"max_fix_rounds\": 2, \"outline_parts\": 3}}\n- \"agents\": {<agent kind>: {\"tier\": str, \"reasoning\": str, \"max_turns\": int}}. The agent kind is the stem of each .claude/agents/*.md file: all 13 of them and only those. tier is one of strong, mid or light. reasoning is one of high, medium or low. max_turns equals int(frontmatter maxTurns) of that agent's file. The kinds:\n  - strong / high: planner (40), reviewer (60), efficiency-analyst (60)\n  - mid / medium: implementer (80), test-writer (80), frontend-implementer (80), integrator (60), ticket-writer (40), explainer (60)\n  - light / low: doc-writer (80), scribe (30), verifier (40), runner (4)\n- \"catalogue\": {\"tiers\": {\"strong\": \"opus\", \"mid\": \"sonnet\", \"light\": \"haiku\"}, \"reasoning\": {\"high\": \"high\", \"medium\": \"medium\", \"low\": \"low\"}}\n\nNeutral data (BR-F5-13): no key or string value anywhere under \"workflows\" or \"agents\" contains, case-insensitively, a model name of catalogue.tiers (opus, sonnet, haiku) or one of the provider or tool words claude, anthropic, openai, gpt, gemini, google, mistral, codex, copilot, cursor. Only \"catalogue\" names models, and it names no provider.\n\nTies (TKT-7, D47): for every agent file, catalogue.tiers[agents[kind].tier] == frontmatter model, and catalogue.reasoning[agents[kind].reasoning] == frontmatter effort. Both stay as they are today.\n\n.claude/agents/<kind>.md: the frontmatter does not change (name, description, tools, model, effort, color, isolation, maxTurns...). The last non-empty line of each file is exactly \"**Turn limit:** <n> turns.\", which matches ^\\*\\*Turn limit:\\*\\* (\\d+) turns\\.$, where n == int(frontmatter maxTurns) == harness.json agents[kind].max_turns. Nothing else in the body changes.\n\nTest modules:\n- tests/harness/wiring/tiers/test_agent_tiers.py holds class TestAgentTiers, with the helper method neutral_problems(self, data: Dict[str, JsonValue]) -> List[str] (JsonValue from pydantic). It returns one problem per forbidden word found under data['workflows'] or data['agents'], and [] for neutral data.\n- tests/harness/wiring/turns/test_agent_turn_limits.py holds class TestAgentTurnLimits, with the helper method turn_limit_problems(self, path: Path, max_turns: int) -> List[str]. It returns [] when the last non-empty line of the agent file at path is \"**Turn limit:** <max_turns> turns.\" and the frontmatter maxTurns equals max_turns. Otherwise it returns one problem naming the file and both numbers, or the missing line.",
    "done_when": "`uv run pytest tests/harness/wiring/turns --collect-only -q` collects with no error. Its tests on the real agent files fail until the agents end with their turn limit, and the tmp-copy tests pass. `uv run ruff check tests/harness/wiring/turns` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "Data, no Python source module. Tests read it with tests.harness.wiring.helpers (repo_root, repo_text, read_json, agent_frontmatter, agent_body, agent_files, agent_path), which stays unchanged.\n\n.claude/harness.json keeps every key it has today (repo, owner, owner_type, project_title, product, image_prefix, throttle, with their values) and gains three top-level keys, in snake_case like its others:\n- \"workflows\": {\"ticket-run\": {\"max_parallel\": 8, \"max_fix_rounds\": 2, \"outline_parts\": 3}}\n- \"agents\": {<agent kind>: {\"tier\": str, \"reasoning\": str, \"max_turns\": int}}. The agent kind is the stem of each .claude/agents/*.md file: all 13 of them and only those. tier is one of strong, mid or light. reasoning is one of high, medium or low. max_turns equals int(frontmatter maxTurns) of that agent's file. The kinds:\n  - strong / high: planner (40), reviewer (60), efficiency-analyst (60)\n  - mid / medium: implementer (80), test-writer (80), frontend-implementer (80), integrator (60), ticket-writer (40), explainer (60)\n  - light / low: doc-writer (80), scribe (30), verifier (40), runner (4)\n- \"catalogue\": {\"tiers\": {\"strong\": \"opus\", \"mid\": \"sonnet\", \"light\": \"haiku\"}, \"reasoning\": {\"high\": \"high\", \"medium\": \"medium\", \"low\": \"low\"}}\n\nNeutral data (BR-F5-13): no key or string value anywhere under \"workflows\" or \"agents\" contains, case-insensitively, a model name of catalogue.tiers (opus, sonnet, haiku) or one of the provider or tool words claude, anthropic, openai, gpt, gemini, google, mistral, codex, copilot, cursor. Only \"catalogue\" names models, and it names no provider.\n\nTies (TKT-7, D47): for every agent file, catalogue.tiers[agents[kind].tier] == frontmatter model, and catalogue.reasoning[agents[kind].reasoning] == frontmatter effort. Both stay as they are today.\n\n.claude/agents/<kind>.md: the frontmatter does not change (name, description, tools, model, effort, color, isolation, maxTurns...). The last non-empty line of each file is exactly \"**Turn limit:** <n> turns.\", which matches ^\\*\\*Turn limit:\\*\\* (\\d+) turns\\.$, where n == int(frontmatter maxTurns) == harness.json agents[kind].max_turns. Nothing else in the body changes.\n\nTest modules:\n- tests/harness/wiring/tiers/test_agent_tiers.py holds class TestAgentTiers, with the helper method neutral_problems(self, data: Dict[str, JsonValue]) -> List[str] (JsonValue from pydantic). It returns one problem per forbidden word found under data['workflows'] or data['agents'], and [] for neutral data.\n- tests/harness/wiring/turns/test_agent_turn_limits.py holds class TestAgentTurnLimits, with the helper method turn_limit_problems(self, path: Path, max_turns: int) -> List[str]. It returns [] when the last non-empty line of the agent file at path is \"**Turn limit:** <max_turns> turns.\" and the frontmatter maxTurns equals max_turns. Otherwise it returns one problem naming the file and both numbers, or the missing line.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: ticket-run.js reads its constants from .claude/harness.json at the gate",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/wiring/settings/test_workflow_settings.py"
    ],
    "brief": "Write the tests that check `.claude/workflows/ticket-run.js` takes its constants from `.claude/harness.json` (D43, docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md; BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md). The workflow reads them in its one gate runner step (TKT-7, docs/harness/rules/tkt-7.md), and a home without them runs with today's values (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n`tests/harness/wiring/` is at its 5-file limit, so the file goes in the new sub-folder `tests/harness/wiring/settings/`, with no `__init__.py`. Run the workflow under node with `tests.harness.workflows.helpers`: `simulate`, `gate_commands`, `step`, `calls_of`, `js_constant`, `RUN`, `TREE` and `ANSWERS`. Do not change that file.\n\nTo give the settings, pass `gate_commands(**{\".claude/harness.json\": step([json.dumps(SETTINGS)])})`, where `SETTINGS` is a test constant of your own holding `workflows`, `agents` and `catalogue` as the interface says. Do not read the real `harness.json`.\n\nWrite one class, `TestWorkflowSettings`. Its tests:\n- the single gate runner call (label `gate T9.99`) has `.claude/harness.json` in its prompt;\n- with `outline_parts: 2` in `SETTINGS`, the outline runner calls are exactly `outline 1/2 T9.99` and `outline 2/2 T9.99`, and the run still ends with `awaitingReview` True;\n- with no settings output (the default `gate_commands()`), there are three outline parts as today, the run ends as today, and the logs hold exactly `Workflow settings not read from .claude/harness.json: today's values are used (D47)`;\n- `max_fix_rounds` from the data bounds the review rounds. Give a reviewer that always answers `changes` with one blocking finding on `tests/a.py` (owned by K01 of the helpers' TASKS). With `max_fix_rounds: 1`, there is exactly one reviewer call fewer than with the default value of 2;\n- `js_constant(RUN, \"DEFAULT_WORKFLOW\")` holds `max_parallel: 8`, `max_fix_rounds: 2` and `outline_parts: 3`;\n- the source no longer holds the lines `const MAX_PARALLEL = 8`, `const MAX_FIX_ROUNDS = 2` or `const OUTLINE_PARTS = 3`.\n\nThe tests must load and, run before the code exists, fail. Prove they load with `uv run pytest tests/harness/wiring/settings --collect-only -q`.\n\nInterface (the tests and the code meet on it): Interface of .claude/workflows/ticket-run.js, a JavaScript workflow run by the Workflow tool. Tests run it under node through tests/harness/workflows/helpers.py, unchanged: simulate, gate_commands, step, calls_of, js_constant, js_function, RUN, TICKET, TREE, TASKS, ANSWERS.\n\nThe settings it reads come from .claude/harness.json, as top-level keys:\n- workflows: {\"ticket-run\": {\"max_parallel\": int, \"max_fix_rounds\": int, \"outline_parts\": int}}\n- agents: {<agent kind>: {\"tier\": \"strong\"|\"mid\"|\"light\", \"reasoning\": \"high\"|\"medium\"|\"low\", \"max_turns\": int}}\n- catalogue: {\"tiers\": {<tier>: <model>}, \"reasoning\": {<level>: <effort>}}\n\nIn ticket-run.js:\n- One single line: const DEFAULT_WORKFLOW = { max_parallel: 8, max_fix_rounds: 2, outline_parts: 3 }. These are today's values, used only when .claude/harness.json gives none (D47).\n- The lines const MAX_PARALLEL = 8, const MAX_FIX_ROUNDS = 2 and const OUTLINE_PARTS = 3 no longer exist. MAX_PARALLEL, MAX_FIX_ROUNDS and OUTLINE_PARTS (declared any other way) take the values read at the gate, and every place that used them uses those values.\n- GATE_STEPS gains one step, { name: 'settings', command: <command> }, with no when guard. Its command contains the text .claude/harness.json and none of these texts: grep -m1, plan.py outline, ticket_tree.py, review-findings.json, check_plan.py, tickets.py check, board.py move, progress.py. It prints the JSON object of .claude/harness.json (at least its workflows, agents and catalogue keys), for example cat .claude/harness.json. No other step's command or when guard changes. The gate stays one runner call, labelled `gate <ID>`, through runSteps('', GATE_STEPS, ...).\n- function settingsOf(lines) returns { workflow: { max_parallel, max_fix_rounds, outline_parts }, agents, catalogue }. It reads the settings step's output with jsonOf. Each workflow value comes from workflows['ticket-run'] when it is an integer within its bound (max_parallel >= 1, max_fix_rounds >= 0, outline_parts >= 1), and from DEFAULT_WORKFLOW otherwise. agents and catalogue are {} when missing.\n- When the settings step gives no object with workflows['ticket-run'] (no output, a non-zero exit, no JSON), the run logs exactly the line \"Workflow settings not read from .claude/harness.json: today's values are used (D47)\" and runs as it does today.\n- Step records (REQ-T06-18): every agent call of the run is logged once, when it ends. That covers every agentType, the runner included, and each retry is its own step. The log line is exactly \"Step <label>: agent <agentType>, tier <tier>, model <model>, reasoning <reasoning>\", where:\n  - label is opts.label, or the agentType when there is none;\n  - tier = agents[agentType].tier;\n  - reasoning = agents[agentType].reasoning;\n  - model = catalogue.tiers[tier];\n  - each value that cannot be read is the text \"not known\".\n  The calls made before the gate's settings are read (the gate's runner calls) are logged right after the gate returns, with the settings it read, before any stop of the run. function stepRecordOf(agentType, label) returns { label, agent, tier, model, reasoning }.\n- Nothing else changes: prompts, labels, schemas, phases, the returned results and the PROGRESS.md events are as today, so a run recorded before reads as before. Every existing test of tests/harness/workflows and tests/harness/wiring passes unchanged.\n\nTest modules:\n- tests/harness/wiring/settings/test_workflow_settings.py holds class TestWorkflowSettings.\n- tests/harness/wiring/steps/test_step_records.py holds class TestStepRecords.\nIn both, settings are given with gate_commands(**{\".claude/harness.json\": step([json.dumps(SETTINGS)])}).",
    "done_when": "`uv run pytest tests/harness/wiring/settings --collect-only -q` collects with no error, and the tests fail against today's `ticket-run.js`. `uv run ruff check tests/harness/wiring/settings` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "Interface of .claude/workflows/ticket-run.js, a JavaScript workflow run by the Workflow tool. Tests run it under node through tests/harness/workflows/helpers.py, unchanged: simulate, gate_commands, step, calls_of, js_constant, js_function, RUN, TICKET, TREE, TASKS, ANSWERS.\n\nThe settings it reads come from .claude/harness.json, as top-level keys:\n- workflows: {\"ticket-run\": {\"max_parallel\": int, \"max_fix_rounds\": int, \"outline_parts\": int}}\n- agents: {<agent kind>: {\"tier\": \"strong\"|\"mid\"|\"light\", \"reasoning\": \"high\"|\"medium\"|\"low\", \"max_turns\": int}}\n- catalogue: {\"tiers\": {<tier>: <model>}, \"reasoning\": {<level>: <effort>}}\n\nIn ticket-run.js:\n- One single line: const DEFAULT_WORKFLOW = { max_parallel: 8, max_fix_rounds: 2, outline_parts: 3 }. These are today's values, used only when .claude/harness.json gives none (D47).\n- The lines const MAX_PARALLEL = 8, const MAX_FIX_ROUNDS = 2 and const OUTLINE_PARTS = 3 no longer exist. MAX_PARALLEL, MAX_FIX_ROUNDS and OUTLINE_PARTS (declared any other way) take the values read at the gate, and every place that used them uses those values.\n- GATE_STEPS gains one step, { name: 'settings', command: <command> }, with no when guard. Its command contains the text .claude/harness.json and none of these texts: grep -m1, plan.py outline, ticket_tree.py, review-findings.json, check_plan.py, tickets.py check, board.py move, progress.py. It prints the JSON object of .claude/harness.json (at least its workflows, agents and catalogue keys), for example cat .claude/harness.json. No other step's command or when guard changes. The gate stays one runner call, labelled `gate <ID>`, through runSteps('', GATE_STEPS, ...).\n- function settingsOf(lines) returns { workflow: { max_parallel, max_fix_rounds, outline_parts }, agents, catalogue }. It reads the settings step's output with jsonOf. Each workflow value comes from workflows['ticket-run'] when it is an integer within its bound (max_parallel >= 1, max_fix_rounds >= 0, outline_parts >= 1), and from DEFAULT_WORKFLOW otherwise. agents and catalogue are {} when missing.\n- When the settings step gives no object with workflows['ticket-run'] (no output, a non-zero exit, no JSON), the run logs exactly the line \"Workflow settings not read from .claude/harness.json: today's values are used (D47)\" and runs as it does today.\n- Step records (REQ-T06-18): every agent call of the run is logged once, when it ends. That covers every agentType, the runner included, and each retry is its own step. The log line is exactly \"Step <label>: agent <agentType>, tier <tier>, model <model>, reasoning <reasoning>\", where:\n  - label is opts.label, or the agentType when there is none;\n  - tier = agents[agentType].tier;\n  - reasoning = agents[agentType].reasoning;\n  - model = catalogue.tiers[tier];\n  - each value that cannot be read is the text \"not known\".\n  The calls made before the gate's settings are read (the gate's runner calls) are logged right after the gate returns, with the settings it read, before any stop of the run. function stepRecordOf(agentType, label) returns { label, agent, tier, model, reasoning }.\n- Nothing else changes: prompts, labels, schemas, phases, the returned results and the PROGRESS.md events are as today, so a run recorded before reads as before. Every existing test of tests/harness/workflows and tests/harness/wiring passes unchanged.\n\nTest modules:\n- tests/harness/wiring/settings/test_workflow_settings.py holds class TestWorkflowSettings.\n- tests/harness/wiring/steps/test_step_records.py holds class TestStepRecords.\nIn both, settings are given with gate_commands(**{\".claude/harness.json\": step([json.dumps(SETTINGS)])}).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: each step of a run records its model and reasoning level",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/wiring/steps/test_step_records.py"
    ],
    "brief": "Write the tests of REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), acceptance criteria 1 and 5, as the ticket builds them. Every step of a ticket run records its model and reasoning level, which `.claude/workflows/ticket-run.js` logs from the provider-neutral data of `.claude/harness.json`. A value that cannot be read is `not known`, and nothing a run recorded before reads changes. Also apply D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n`tests/harness/wiring/` is at its 5-file limit, so the file goes in the new sub-folder `tests/harness/wiring/steps/`, with no `__init__.py`. Run the workflow with `tests.harness.workflows.helpers` (`simulate`, `gate_commands`, `step`, `calls_of`, `RUN`), unchanged. Give the settings as a `SETTINGS` constant of your own, with `agents` for runner, test-writer, implementer, integrator, verifier, reviewer, explainer and scribe (tiers and reasoning as BR-F5-10) and `catalogue` `{tiers: {strong: opus, mid: sonnet, light: haiku}, reasoning: {...}}`, through `gate_commands(**{\".claude/harness.json\": step([json.dumps(SETTINGS)])})`.\n\nWrite one class, `TestStepRecords`. Its tests:\n- with the settings, the logs hold `Step gate T9.99: agent runner, tier light, model haiku, reasoning low`, `Step K01 test-writer: agent test-writer, tier mid, model sonnet, reasoning medium`, `Step verifier round 1: agent verifier, tier light, model haiku, reasoning low` and `Step reviewer round 1: agent reviewer, tier strong, model opus, reasoning high`;\n- every agent call has exactly one `Step ` log line: the number of log lines starting with `Step ` equals `len(ran[\"calls\"])`, and each call's label appears in one;\n- without settings (the default `gate_commands()`), each `Step ` line ends with `tier not known, model not known, reasoning not known`, and the run still ends with `awaitingReview` True;\n- a gate runner retried once (`replies=[{\"exit_code\": 0, \"output\": []}]`) gives two `Step gate T9.99:` lines;\n- a run stopped at the gate (`\"grep -m1\": step([\"**Plan:** 🟡 Awaiting approval\"], 1)`) still logs its gate step;\n- the agent calls' prompts and labels are the same with and without settings, so a record changes nothing a run already shows (AC5).\n\nThe tests must load, and fail before the code exists. Prove they load with `uv run pytest tests/harness/wiring/steps --collect-only -q`.\n\nInterface (the tests and the code meet on it): Interface of .claude/workflows/ticket-run.js, a JavaScript workflow run by the Workflow tool. Tests run it under node through tests/harness/workflows/helpers.py, unchanged: simulate, gate_commands, step, calls_of, js_constant, js_function, RUN, TICKET, TREE, TASKS, ANSWERS.\n\nThe settings it reads come from .claude/harness.json, as top-level keys:\n- workflows: {\"ticket-run\": {\"max_parallel\": int, \"max_fix_rounds\": int, \"outline_parts\": int}}\n- agents: {<agent kind>: {\"tier\": \"strong\"|\"mid\"|\"light\", \"reasoning\": \"high\"|\"medium\"|\"low\", \"max_turns\": int}}\n- catalogue: {\"tiers\": {<tier>: <model>}, \"reasoning\": {<level>: <effort>}}\n\nIn ticket-run.js:\n- One single line: const DEFAULT_WORKFLOW = { max_parallel: 8, max_fix_rounds: 2, outline_parts: 3 }. These are today's values, used only when .claude/harness.json gives none (D47).\n- The lines const MAX_PARALLEL = 8, const MAX_FIX_ROUNDS = 2 and const OUTLINE_PARTS = 3 no longer exist. MAX_PARALLEL, MAX_FIX_ROUNDS and OUTLINE_PARTS (declared any other way) take the values read at the gate, and every place that used them uses those values.\n- GATE_STEPS gains one step, { name: 'settings', command: <command> }, with no when guard. Its command contains the text .claude/harness.json and none of these texts: grep -m1, plan.py outline, ticket_tree.py, review-findings.json, check_plan.py, tickets.py check, board.py move, progress.py. It prints the JSON object of .claude/harness.json (at least its workflows, agents and catalogue keys), for example cat .claude/harness.json. No other step's command or when guard changes. The gate stays one runner call, labelled `gate <ID>`, through runSteps('', GATE_STEPS, ...).\n- function settingsOf(lines) returns { workflow: { max_parallel, max_fix_rounds, outline_parts }, agents, catalogue }. It reads the settings step's output with jsonOf. Each workflow value comes from workflows['ticket-run'] when it is an integer within its bound (max_parallel >= 1, max_fix_rounds >= 0, outline_parts >= 1), and from DEFAULT_WORKFLOW otherwise. agents and catalogue are {} when missing.\n- When the settings step gives no object with workflows['ticket-run'] (no output, a non-zero exit, no JSON), the run logs exactly the line \"Workflow settings not read from .claude/harness.json: today's values are used (D47)\" and runs as it does today.\n- Step records (REQ-T06-18): every agent call of the run is logged once, when it ends. That covers every agentType, the runner included, and each retry is its own step. The log line is exactly \"Step <label>: agent <agentType>, tier <tier>, model <model>, reasoning <reasoning>\", where:\n  - label is opts.label, or the agentType when there is none;\n  - tier = agents[agentType].tier;\n  - reasoning = agents[agentType].reasoning;\n  - model = catalogue.tiers[tier];\n  - each value that cannot be read is the text \"not known\".\n  The calls made before the gate's settings are read (the gate's runner calls) are logged right after the gate returns, with the settings it read, before any stop of the run. function stepRecordOf(agentType, label) returns { label, agent, tier, model, reasoning }.\n- Nothing else changes: prompts, labels, schemas, phases, the returned results and the PROGRESS.md events are as today, so a run recorded before reads as before. Every existing test of tests/harness/workflows and tests/harness/wiring passes unchanged.\n\nTest modules:\n- tests/harness/wiring/settings/test_workflow_settings.py holds class TestWorkflowSettings.\n- tests/harness/wiring/steps/test_step_records.py holds class TestStepRecords.\nIn both, settings are given with gate_commands(**{\".claude/harness.json\": step([json.dumps(SETTINGS)])}).",
    "done_when": "`uv run pytest tests/harness/wiring/steps --collect-only -q` collects with no error, and the tests fail against today's `ticket-run.js`. `uv run ruff check tests/harness/wiring/steps` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "Interface of .claude/workflows/ticket-run.js, a JavaScript workflow run by the Workflow tool. Tests run it under node through tests/harness/workflows/helpers.py, unchanged: simulate, gate_commands, step, calls_of, js_constant, js_function, RUN, TICKET, TREE, TASKS, ANSWERS.\n\nThe settings it reads come from .claude/harness.json, as top-level keys:\n- workflows: {\"ticket-run\": {\"max_parallel\": int, \"max_fix_rounds\": int, \"outline_parts\": int}}\n- agents: {<agent kind>: {\"tier\": \"strong\"|\"mid\"|\"light\", \"reasoning\": \"high\"|\"medium\"|\"low\", \"max_turns\": int}}\n- catalogue: {\"tiers\": {<tier>: <model>}, \"reasoning\": {<level>: <effort>}}\n\nIn ticket-run.js:\n- One single line: const DEFAULT_WORKFLOW = { max_parallel: 8, max_fix_rounds: 2, outline_parts: 3 }. These are today's values, used only when .claude/harness.json gives none (D47).\n- The lines const MAX_PARALLEL = 8, const MAX_FIX_ROUNDS = 2 and const OUTLINE_PARTS = 3 no longer exist. MAX_PARALLEL, MAX_FIX_ROUNDS and OUTLINE_PARTS (declared any other way) take the values read at the gate, and every place that used them uses those values.\n- GATE_STEPS gains one step, { name: 'settings', command: <command> }, with no when guard. Its command contains the text .claude/harness.json and none of these texts: grep -m1, plan.py outline, ticket_tree.py, review-findings.json, check_plan.py, tickets.py check, board.py move, progress.py. It prints the JSON object of .claude/harness.json (at least its workflows, agents and catalogue keys), for example cat .claude/harness.json. No other step's command or when guard changes. The gate stays one runner call, labelled `gate <ID>`, through runSteps('', GATE_STEPS, ...).\n- function settingsOf(lines) returns { workflow: { max_parallel, max_fix_rounds, outline_parts }, agents, catalogue }. It reads the settings step's output with jsonOf. Each workflow value comes from workflows['ticket-run'] when it is an integer within its bound (max_parallel >= 1, max_fix_rounds >= 0, outline_parts >= 1), and from DEFAULT_WORKFLOW otherwise. agents and catalogue are {} when missing.\n- When the settings step gives no object with workflows['ticket-run'] (no output, a non-zero exit, no JSON), the run logs exactly the line \"Workflow settings not read from .claude/harness.json: today's values are used (D47)\" and runs as it does today.\n- Step records (REQ-T06-18): every agent call of the run is logged once, when it ends. That covers every agentType, the runner included, and each retry is its own step. The log line is exactly \"Step <label>: agent <agentType>, tier <tier>, model <model>, reasoning <reasoning>\", where:\n  - label is opts.label, or the agentType when there is none;\n  - tier = agents[agentType].tier;\n  - reasoning = agents[agentType].reasoning;\n  - model = catalogue.tiers[tier];\n  - each value that cannot be read is the text \"not known\".\n  The calls made before the gate's settings are read (the gate's runner calls) are logged right after the gate returns, with the settings it read, before any stop of the run. function stepRecordOf(agentType, label) returns { label, agent, tier, model, reasoning }.\n- Nothing else changes: prompts, labels, schemas, phases, the returned results and the PROGRESS.md events are as today, so a run recorded before reads as before. Every existing test of tests/harness/workflows and tests/harness/wiring passes unchanged.\n\nTest modules:\n- tests/harness/wiring/settings/test_workflow_settings.py holds class TestWorkflowSettings.\n- tests/harness/wiring/steps/test_step_records.py holds class TestStepRecords.\nIn both, settings are given with gate_commands(**{\".claude/harness.json\": step([json.dumps(SETTINGS)])}).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Data: workflow constants, agent tiers and turn limits in .claude/harness.json; turn limit at the end of each agent",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K02"
    ],
    "files": [
      ".claude/harness.json",
      ".claude/agents/doc-writer.md",
      ".claude/agents/efficiency-analyst.md",
      ".claude/agents/explainer.md",
      ".claude/agents/frontend-implementer.md",
      ".claude/agents/implementer.md",
      ".claude/agents/integrator.md",
      ".claude/agents/planner.md",
      ".claude/agents/reviewer.md",
      ".claude/agents/runner.md",
      ".claude/agents/scribe.md",
      ".claude/agents/test-writer.md",
      ".claude/agents/ticket-writer.md",
      ".claude/agents/verifier.md"
    ],
    "brief": "Bootstrap harness only (D34, docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md). Move the constants of the ticket-run workflow and the tier, reasoning level and turn limit of every agent into `.claude/harness.json`, as data that names no provider: D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) and BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md). Give each agent kind the tier of BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) and TKT-7 (docs/harness/rules/tkt-7.md). Add the `catalogue` that maps the tiers and reasoning levels to today's models and efforts. End each agent's instructions with its turn limit, as REQ-T06-18 requires (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md).\n\nToday's behaviour must not change (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md):\n- keep every existing key of `harness.json` and its value, so the throttle, board and GitHub readers are unchanged;\n- keep every agent's frontmatter as it is (`model`, `effort`, `maxTurns` included), so each agent runs on the model it ran on before;\n- only append the final turn-limit line to each agent body.\n\nKeep the 4-space JSON indentation of `harness.json`. The tests are `tests/harness/wiring/tiers/test_agent_tiers.py` (K01) and `tests/harness/wiring/turns/test_agent_turn_limits.py` (K02). Make them pass without changing them.\n\nInterface (the tests and the code meet on it): Data, no Python source module. Tests read it with tests.harness.wiring.helpers (repo_root, repo_text, read_json, agent_frontmatter, agent_body, agent_files, agent_path), which stays unchanged.\n\n.claude/harness.json keeps every key it has today (repo, owner, owner_type, project_title, product, image_prefix, throttle, with their values) and gains three top-level keys, in snake_case like its others:\n- \"workflows\": {\"ticket-run\": {\"max_parallel\": 8, \"max_fix_rounds\": 2, \"outline_parts\": 3}}\n- \"agents\": {<agent kind>: {\"tier\": str, \"reasoning\": str, \"max_turns\": int}}. The agent kind is the stem of each .claude/agents/*.md file: all 13 of them and only those. tier is one of strong, mid or light. reasoning is one of high, medium or low. max_turns equals int(frontmatter maxTurns) of that agent's file. The kinds:\n  - strong / high: planner (40), reviewer (60), efficiency-analyst (60)\n  - mid / medium: implementer (80), test-writer (80), frontend-implementer (80), integrator (60), ticket-writer (40), explainer (60)\n  - light / low: doc-writer (80), scribe (30), verifier (40), runner (4)\n- \"catalogue\": {\"tiers\": {\"strong\": \"opus\", \"mid\": \"sonnet\", \"light\": \"haiku\"}, \"reasoning\": {\"high\": \"high\", \"medium\": \"medium\", \"low\": \"low\"}}\n\nNeutral data (BR-F5-13): no key or string value anywhere under \"workflows\" or \"agents\" contains, case-insensitively, a model name of catalogue.tiers (opus, sonnet, haiku) or one of the provider or tool words claude, anthropic, openai, gpt, gemini, google, mistral, codex, copilot, cursor. Only \"catalogue\" names models, and it names no provider.\n\nTies (TKT-7, D47): for every agent file, catalogue.tiers[agents[kind].tier] == frontmatter model, and catalogue.reasoning[agents[kind].reasoning] == frontmatter effort. Both stay as they are today.\n\n.claude/agents/<kind>.md: the frontmatter does not change (name, description, tools, model, effort, color, isolation, maxTurns...). The last non-empty line of each file is exactly \"**Turn limit:** <n> turns.\", which matches ^\\*\\*Turn limit:\\*\\* (\\d+) turns\\.$, where n == int(frontmatter maxTurns) == harness.json agents[kind].max_turns. Nothing else in the body changes.\n\nTest modules:\n- tests/harness/wiring/tiers/test_agent_tiers.py holds class TestAgentTiers, with the helper method neutral_problems(self, data: Dict[str, JsonValue]) -> List[str] (JsonValue from pydantic). It returns one problem per forbidden word found under data['workflows'] or data['agents'], and [] for neutral data.\n- tests/harness/wiring/turns/test_agent_turn_limits.py holds class TestAgentTurnLimits, with the helper method turn_limit_problems(self, path: Path, max_turns: int) -> List[str]. It returns [] when the last non-empty line of the agent file at path is \"**Turn limit:** <max_turns> turns.\" and the frontmatter maxTurns equals max_turns. Otherwise it returns one problem naming the file and both numbers, or the missing line.",
    "done_when": "`uv run pytest tests/harness/wiring/tiers tests/harness/wiring/turns tests/harness/wiring/test_agent_definitions.py tests/harness/wiring/test_harness_settings.py tests/harness/throttle tests/harness/board -n 2` passes, and `python3 -c \"import json; json.load(open('.claude/harness.json', encoding='utf-8'))\"` exits 0.",
    "interface": "Data, no Python source module. Tests read it with tests.harness.wiring.helpers (repo_root, repo_text, read_json, agent_frontmatter, agent_body, agent_files, agent_path), which stays unchanged.\n\n.claude/harness.json keeps every key it has today (repo, owner, owner_type, project_title, product, image_prefix, throttle, with their values) and gains three top-level keys, in snake_case like its others:\n- \"workflows\": {\"ticket-run\": {\"max_parallel\": 8, \"max_fix_rounds\": 2, \"outline_parts\": 3}}\n- \"agents\": {<agent kind>: {\"tier\": str, \"reasoning\": str, \"max_turns\": int}}. The agent kind is the stem of each .claude/agents/*.md file: all 13 of them and only those. tier is one of strong, mid or light. reasoning is one of high, medium or low. max_turns equals int(frontmatter maxTurns) of that agent's file. The kinds:\n  - strong / high: planner (40), reviewer (60), efficiency-analyst (60)\n  - mid / medium: implementer (80), test-writer (80), frontend-implementer (80), integrator (60), ticket-writer (40), explainer (60)\n  - light / low: doc-writer (80), scribe (30), verifier (40), runner (4)\n- \"catalogue\": {\"tiers\": {\"strong\": \"opus\", \"mid\": \"sonnet\", \"light\": \"haiku\"}, \"reasoning\": {\"high\": \"high\", \"medium\": \"medium\", \"low\": \"low\"}}\n\nNeutral data (BR-F5-13): no key or string value anywhere under \"workflows\" or \"agents\" contains, case-insensitively, a model name of catalogue.tiers (opus, sonnet, haiku) or one of the provider or tool words claude, anthropic, openai, gpt, gemini, google, mistral, codex, copilot, cursor. Only \"catalogue\" names models, and it names no provider.\n\nTies (TKT-7, D47): for every agent file, catalogue.tiers[agents[kind].tier] == frontmatter model, and catalogue.reasoning[agents[kind].reasoning] == frontmatter effort. Both stay as they are today.\n\n.claude/agents/<kind>.md: the frontmatter does not change (name, description, tools, model, effort, color, isolation, maxTurns...). The last non-empty line of each file is exactly \"**Turn limit:** <n> turns.\", which matches ^\\*\\*Turn limit:\\*\\* (\\d+) turns\\.$, where n == int(frontmatter maxTurns) == harness.json agents[kind].max_turns. Nothing else in the body changes.\n\nTest modules:\n- tests/harness/wiring/tiers/test_agent_tiers.py holds class TestAgentTiers, with the helper method neutral_problems(self, data: Dict[str, JsonValue]) -> List[str] (JsonValue from pydantic). It returns one problem per forbidden word found under data['workflows'] or data['agents'], and [] for neutral data.\n- tests/harness/wiring/turns/test_agent_turn_limits.py holds class TestAgentTurnLimits, with the helper method turn_limit_problems(self, path: Path, max_turns: int) -> List[str]. It returns [] when the last non-empty line of the agent file at path is \"**Turn limit:** <max_turns> turns.\" and the frontmatter maxTurns equals max_turns. Otherwise it returns one problem naming the file and both numbers, or the missing line.",
    "wave": 2
  },
  {
    "id": "K06",
    "title": "ticket-run.js: read the constants and agent tiers at the gate, record each step's model and reasoning level",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K04"
    ],
    "files": [
      ".claude/workflows/ticket-run.js"
    ],
    "brief": "Bootstrap harness only (D34, docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md). Change `.claude/workflows/ticket-run.js` in three ways:\n- it reads its constants (`max_parallel`, `max_fix_rounds`, `outline_parts`) and the agents' tiers, reasoning levels and catalogue from `.claude/harness.json` (D43, docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md; BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md);\n- it logs, for every step of the run, its agent, tier, model and reasoning level (REQ-T06-18, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md; BR-F5-10, docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md);\n- it falls back to today's values when the data is missing (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nThe workflow API reads no file, so the data comes from one more step of the existing gate runner call (TKT-7, docs/harness/rules/tkt-7.md: one gate costs one runner). Record steps without changing any prompt, label, schema or result. One way is a single recording function that every `agent(...)` call site goes through. Keep every existing comment, string and function signature that the tests of `tests/harness/workflows/` and `tests/harness/wiring/test_ticket_workflows.py` match, such as `async function runSteps(dir, steps, opts)`, `const gate = await runSteps('', GATE_STEPS`, `limited(...)`, `(await runTasks(waveTasks, 'Waves')).map(r => laterOnly(r, w))` and `agentType: 'explainer'`.\n\nThe new tests are `tests/harness/wiring/settings/test_workflow_settings.py` (K03) and `tests/harness/wiring/steps/test_step_records.py` (K04). Make them pass without changing them, and keep every existing test passing as it is (AC6). Note that T3.14 edits this file too: work on the version in the tree.\n\nInterface (the tests and the code meet on it): Interface of .claude/workflows/ticket-run.js, a JavaScript workflow run by the Workflow tool. Tests run it under node through tests/harness/workflows/helpers.py, unchanged: simulate, gate_commands, step, calls_of, js_constant, js_function, RUN, TICKET, TREE, TASKS, ANSWERS.\n\nThe settings it reads come from .claude/harness.json, as top-level keys:\n- workflows: {\"ticket-run\": {\"max_parallel\": int, \"max_fix_rounds\": int, \"outline_parts\": int}}\n- agents: {<agent kind>: {\"tier\": \"strong\"|\"mid\"|\"light\", \"reasoning\": \"high\"|\"medium\"|\"low\", \"max_turns\": int}}\n- catalogue: {\"tiers\": {<tier>: <model>}, \"reasoning\": {<level>: <effort>}}\n\nIn ticket-run.js:\n- One single line: const DEFAULT_WORKFLOW = { max_parallel: 8, max_fix_rounds: 2, outline_parts: 3 }. These are today's values, used only when .claude/harness.json gives none (D47).\n- The lines const MAX_PARALLEL = 8, const MAX_FIX_ROUNDS = 2 and const OUTLINE_PARTS = 3 no longer exist. MAX_PARALLEL, MAX_FIX_ROUNDS and OUTLINE_PARTS (declared any other way) take the values read at the gate, and every place that used them uses those values.\n- GATE_STEPS gains one step, { name: 'settings', command: <command> }, with no when guard. Its command contains the text .claude/harness.json and none of these texts: grep -m1, plan.py outline, ticket_tree.py, review-findings.json, check_plan.py, tickets.py check, board.py move, progress.py. It prints the JSON object of .claude/harness.json (at least its workflows, agents and catalogue keys), for example cat .claude/harness.json. No other step's command or when guard changes. The gate stays one runner call, labelled `gate <ID>`, through runSteps('', GATE_STEPS, ...).\n- function settingsOf(lines) returns { workflow: { max_parallel, max_fix_rounds, outline_parts }, agents, catalogue }. It reads the settings step's output with jsonOf. Each workflow value comes from workflows['ticket-run'] when it is an integer within its bound (max_parallel >= 1, max_fix_rounds >= 0, outline_parts >= 1), and from DEFAULT_WORKFLOW otherwise. agents and catalogue are {} when missing.\n- When the settings step gives no object with workflows['ticket-run'] (no output, a non-zero exit, no JSON), the run logs exactly the line \"Workflow settings not read from .claude/harness.json: today's values are used (D47)\" and runs as it does today.\n- Step records (REQ-T06-18): every agent call of the run is logged once, when it ends. That covers every agentType, the runner included, and each retry is its own step. The log line is exactly \"Step <label>: agent <agentType>, tier <tier>, model <model>, reasoning <reasoning>\", where:\n  - label is opts.label, or the agentType when there is none;\n  - tier = agents[agentType].tier;\n  - reasoning = agents[agentType].reasoning;\n  - model = catalogue.tiers[tier];\n  - each value that cannot be read is the text \"not known\".\n  The calls made before the gate's settings are read (the gate's runner calls) are logged right after the gate returns, with the settings it read, before any stop of the run. function stepRecordOf(agentType, label) returns { label, agent, tier, model, reasoning }.\n- Nothing else changes: prompts, labels, schemas, phases, the returned results and the PROGRESS.md events are as today, so a run recorded before reads as before. Every existing test of tests/harness/workflows and tests/harness/wiring passes unchanged.\n\nTest modules:\n- tests/harness/wiring/settings/test_workflow_settings.py holds class TestWorkflowSettings.\n- tests/harness/wiring/steps/test_step_records.py holds class TestStepRecords.\nIn both, settings are given with gate_commands(**{\".claude/harness.json\": step([json.dumps(SETTINGS)])}).",
    "done_when": "`uv run pytest tests/harness/wiring/settings tests/harness/wiring/steps tests/harness/wiring/test_ticket_workflows.py tests/harness/wiring/test_agent_definitions.py tests/harness/workflows -n 2` passes, and `node --check .claude/workflows/ticket-run.js` cannot be used on its top-level await, so the simulation tests are the syntax check.",
    "interface": "Interface of .claude/workflows/ticket-run.js, a JavaScript workflow run by the Workflow tool. Tests run it under node through tests/harness/workflows/helpers.py, unchanged: simulate, gate_commands, step, calls_of, js_constant, js_function, RUN, TICKET, TREE, TASKS, ANSWERS.\n\nThe settings it reads come from .claude/harness.json, as top-level keys:\n- workflows: {\"ticket-run\": {\"max_parallel\": int, \"max_fix_rounds\": int, \"outline_parts\": int}}\n- agents: {<agent kind>: {\"tier\": \"strong\"|\"mid\"|\"light\", \"reasoning\": \"high\"|\"medium\"|\"low\", \"max_turns\": int}}\n- catalogue: {\"tiers\": {<tier>: <model>}, \"reasoning\": {<level>: <effort>}}\n\nIn ticket-run.js:\n- One single line: const DEFAULT_WORKFLOW = { max_parallel: 8, max_fix_rounds: 2, outline_parts: 3 }. These are today's values, used only when .claude/harness.json gives none (D47).\n- The lines const MAX_PARALLEL = 8, const MAX_FIX_ROUNDS = 2 and const OUTLINE_PARTS = 3 no longer exist. MAX_PARALLEL, MAX_FIX_ROUNDS and OUTLINE_PARTS (declared any other way) take the values read at the gate, and every place that used them uses those values.\n- GATE_STEPS gains one step, { name: 'settings', command: <command> }, with no when guard. Its command contains the text .claude/harness.json and none of these texts: grep -m1, plan.py outline, ticket_tree.py, review-findings.json, check_plan.py, tickets.py check, board.py move, progress.py. It prints the JSON object of .claude/harness.json (at least its workflows, agents and catalogue keys), for example cat .claude/harness.json. No other step's command or when guard changes. The gate stays one runner call, labelled `gate <ID>`, through runSteps('', GATE_STEPS, ...).\n- function settingsOf(lines) returns { workflow: { max_parallel, max_fix_rounds, outline_parts }, agents, catalogue }. It reads the settings step's output with jsonOf. Each workflow value comes from workflows['ticket-run'] when it is an integer within its bound (max_parallel >= 1, max_fix_rounds >= 0, outline_parts >= 1), and from DEFAULT_WORKFLOW otherwise. agents and catalogue are {} when missing.\n- When the settings step gives no object with workflows['ticket-run'] (no output, a non-zero exit, no JSON), the run logs exactly the line \"Workflow settings not read from .claude/harness.json: today's values are used (D47)\" and runs as it does today.\n- Step records (REQ-T06-18): every agent call of the run is logged once, when it ends. That covers every agentType, the runner included, and each retry is its own step. The log line is exactly \"Step <label>: agent <agentType>, tier <tier>, model <model>, reasoning <reasoning>\", where:\n  - label is opts.label, or the agentType when there is none;\n  - tier = agents[agentType].tier;\n  - reasoning = agents[agentType].reasoning;\n  - model = catalogue.tiers[tier];\n  - each value that cannot be read is the text \"not known\".\n  The calls made before the gate's settings are read (the gate's runner calls) are logged right after the gate returns, with the settings it read, before any stop of the run. function stepRecordOf(agentType, label) returns { label, agent, tier, model, reasoning }.\n- Nothing else changes: prompts, labels, schemas, phases, the returned results and the PROGRESS.md events are as today, so a run recorded before reads as before. Every existing test of tests/harness/workflows and tests/harness/wiring passes unchanged.\n\nTest modules:\n- tests/harness/wiring/settings/test_workflow_settings.py holds class TestWorkflowSettings.\n- tests/harness/wiring/steps/test_step_records.py holds class TestStepRecords.\nIn both, settings are given with gate_commands(**{\".claude/harness.json\": step([json.dumps(SETTINGS)])}).",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "enforcement.json: the new wiring tests enforce TKT-7",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K02",
      "K03",
      "K04"
    ],
    "files": [
      ".claude/rules/enforcement.json"
    ],
    "brief": "TKT-22 says every rule names its enforcers. Add four `kind: \"test\"` entries to the `\"TKT-7\"` list in `.claude/rules/enforcement.json`, after its existing entries, keeping the file's indentation and order:\n- `tests/harness/wiring/tiers/test_agent_tiers.py`: each agent kind's tier and reasoning level come from `.claude/harness.json` as provider-neutral data, and its catalogue gives the model and effort the agent ran on before (D43, docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md; BR-F5-10, docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md; BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md).\n- `tests/harness/wiring/turns/test_agent_turn_limits.py`: each agent's instructions end with its turn limit, equal to its setting (REQ-T06-18, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md).\n- `tests/harness/wiring/settings/test_workflow_settings.py`: the run reads its constants from `.claude/harness.json` at the gate, and keeps today's values without them (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- `tests/harness/wiring/steps/test_step_records.py`: every step of a run records its model and reasoning level (REQ-T06-18).\n\nWrite each `what` as one short sentence. Change nothing else.",
    "done_when": "`uv run pytest tests/harness/wiring/test_enforcement.py -n 2` passes, and the `TKT-7` list names the four test files.",
    "interface": "",
    "wave": 2
  },
  {
    "id": "K07",
    "title": "TKT-7 page: tiers, reasoning levels, turn limits and constants as data in .claude/harness.json",
    "agent": "doc-writer",
    "depends_on": [
      "K05",
      "K06"
    ],
    "files": [
      "docs/harness/rules/tkt-7.md"
    ],
    "brief": "Update the TKT-7 rule page, `docs/harness/rules/tkt-7.md`, to match what the ticket built. Read `.claude/harness.json` and the top of `.claude/workflows/ticket-run.js` first.\n- **Rule:** each agent kind's tier (`strong`, `mid`, `light`), reasoning level (`low`, `medium`, `high`) and turn limit, and the ticket-run constants (`max_parallel`, `max_fix_rounds`, `outline_parts`), are now provider-neutral data in `.claude/harness.json` (D43, docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md; BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md).\n- Its `catalogue` maps each tier and level to the model and effort that each agent file's frontmatter holds, unchanged (BR-F5-10, docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md; D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- Each agent's instructions end with `**Turn limit:** <n> turns.`, equal to its `maxTurns`.\n- The run gate reads the data in its one runner step, and falls back to today's values when it cannot.\n- Every step of a run logs its agent, tier, model and reasoning level (REQ-T06-18, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md).\n- **Check:** name the four new tests: `tests/harness/wiring/tiers/test_agent_tiers.py`, `tests/harness/wiring/turns/test_agent_turn_limits.py`, `tests/harness/wiring/settings/test_workflow_settings.py` and `tests/harness/wiring/steps/test_step_records.py`.\n\n**Keep the table `| Agent | Model | Effort | Why |` with its columns, rows and values exactly as they are**: `tests/harness/wiring/test_agent_definitions.py` parses it. Keep the first heading line (`# <a id=\"tkt-7\"></a>TKT-7: ...`). Plain British English, no em dash.",
    "done_when": "`uv run pytest tests/harness/wiring/test_agent_definitions.py tests/harness/rules -n 2` passes, and the page states where the tiers, reasoning levels, turn limits and workflow constants live, and names the four new tests under **Check:**.",
    "interface": "",
    "wave": 3
  }
]
```

</details>
