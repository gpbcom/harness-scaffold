# 🎫 T5.20: Agent kinds routed to several AI coding tools

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-16](../../specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)
- [📌 REQ-T05-10 One model catalogue per provider](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)
- [📌 REQ-T01-02 `harness.yaml` validated with clear errors](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)
- [📏 BR-F5-10 Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [📏 BR-F5-12 No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
- [📝 UC-F5-04 Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📜 D43 Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- [🔌 I-T06-01 Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [Configuration](../../technical/configuration.md#orchestrator)
- [Maintainability](../../specs/05-non-functional/maintainability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📑 Summary

T5.20 routes each agent kind of a run to one tool of `ai-tools` through `orchestrator.routing`. A new engine package, `src/hscaffold/engine/orchestrator/routing/`, holds `AgentRouting` (tool, adapter and provider of each kind, defaulting to the first tool of `ai-tools`, and a check that each routed tool is installed), its error family, and `RoutedStepPerformer`, which runs workflow-pack steps through the routing and records the tool of each step. `HarnessConfigFile.validate` refuses a routing that names a tool not in `ai-tools` and lists the tools that are, using the existing `SEOrchestratorConfigInvalidRouting`, so the model files held by T6.02 are not touched. The run journal gains an optional `tool` per task (model, then recorder). `TicketRun`, `TicketRunFactory`, `TicketWave` and `ReviewFixRound` take an optional `AgentRouting`, so workers, integrator, reviewer and fixers each run on the tool of their kind. With no routing, or with an adapter given as the existing tests do, behaviour is exactly as today. Wave 1 is five test-writer tasks, one per behaviour. Wave 2 is the implementers, layer by layer. Then four doc-writer tasks update the READMEs of `engine/orchestrator`, `model/engine/orchestrator/run/journal`, `core/config` and `module/ticket`. No task touches a file another open ticket holds.

## 🧐 Assumptions

- The configuration page says a routing value may carry its model in parentheses, while the model already in the code accepts a kebab-case tool name only, and REQ-T06-16 maps a kind to a tool of `ai-tools`. The most conservative choice is taken: a tool name only, with no model.
- The roadmap row gives only `engine/orchestrator/routing/` and its tests. Refusing a tool that is not in `ai-tools` (the load of `harness.yaml`), recording the tool in the journal and using the routing where agents are started may need changes outside those folders.
- REQ-T06-16 asks for the tool of each step in the journal and cites REQ-T06-18, which T5.25 builds. This ticket records the tool only.
- A routing that names only some agent kinds leaves every other kind on the first tool of `ai-tools`.
- The specifications do not say what a run does when `ai-tools` is empty. Today's behaviour is kept.
- REQ-T06-16, REQ-T06-09, REQ-T05-10, REQ-T01-02, BR-F5-10, BR-F5-12 and I-T06-01 are marked proposed, waiting for the owner's confirmation of their "(Proposed)" items, the key names among them.
- A routing value is a tool name only, with no model in parentheses, as the model in the code already accepts (TICKET.md assumption, the most conservative choice).
- The check that a routed tool is in ai-tools lives in HarnessConfigFile.validate, in src/hscaffold/core/config/file.py, and raises the existing SEOrchestratorConfigInvalidRouting. src/hscaffold/model/core/config/harness/config/config.py and src/hscaffold/model/core/config/README.md are held by T6.02 (and the README by T6.16), so no file of src/hscaffold/model/core/config/ is changed. A refusal through write_keys keeps today's per-section check.
- docs/technical/configuration.md says the behaviour of orchestrator.routing comes with T5.20, but that page is held by T6.02, so this plan does not update it: it is left as a follow-up once T6.02 is done.
- The journal records the tool as an optional `tool` key of each task of state.json, written only when the run has a routing. A run with an adapter given and no routing writes state.json byte for byte as before (D47). The provider, model, reasoning and turns of each step stay T5.25's (REQ-T06-18).
- For a workflow pack run, the tool of each step is recorded in the `tools` mapping of RoutedStepPerformer, by step name. The pack run itself keeps no persistent journal yet.
- The provider of a routed kind, for the credit check, is the adapter's CATALOG_PROVIDER when it is set, else the adapter ID. This ticket does not wire the credit check into the ticket run (T5.14 is out of scope): the per-provider budgets are shown with CreditCheck and AgentRouting.provider_for.
- A routing that names only some agent kinds leaves every other kind on the first tool of ai-tools (TICKET.md assumption).
- When ai-tools is empty, today's behaviour is kept: the run gate still refuses with SETicketToolMissing. AgentRouting raises SERoutingToolMissingError only when it is asked for a tool directly.
- When TicketRun is given an adapter and no routing (as every existing test does), every agent runs on that adapter and no routing is loaded, so the tests of T5.07 pass unchanged. A run given neither builds AgentRouting from harness.yaml.
- The availability of the routed tools is checked by TicketRun.initialize after the gate, and before the journal, the hand-off folder or any worktree. It checks the kinds of the plan tasks, the integrator and the reviewer, and its SERoutingToolUnavailableError names the kind and the tool.
- engine/orchestrator/routing/ gets no README of its own: like its sibling packages (pack, limit, run), it is described in src/hscaffold/engine/orchestrator/README.md. The container READMEs (src/hscaffold/engine/README.md, src/hscaffold/README.md) are left to the run (TKT-29).
- REQ-T06-16, REQ-T06-09, REQ-T05-10, REQ-T01-02, BR-F5-10, BR-F5-12 and I-T06-01 are marked proposed. Their key and error names are used as the specifications give them, and the new error names follow AGENT.md's family pattern SE<Domain><Problem>Error.
- The relayed user request, if any, was addressed to the coordinator. This plan acts only on the planning brief for T5.20 and changes no file.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05) | 5 of 5 |
| 2 | [K06](#k06), [K08](#k08), [K09](#k09) | 3 of 3 |
| 3 | [K07](#k07), [K10](#k10), [K13](#k13), [K14](#k14) | 4 of 4 |
| 4 | [K11](#k11), [K12](#k12) | 2 of 2 |
| 5 | [K15](#k15) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of AgentRouting: default, partial routing, providers, tiers, availability and credit | 🧪 test-writer | none | [K06](#k06) |
| 1 | [K02](#k02) Tests of the default pack run routed across two stand-in adapters | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K03](#k03) Tests of the refusal of a routing that names a tool not in ai-tools | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K04](#k04) Tests of the tool each journal task last started on | 🧪 test-writer | none | [K09](#k09), [K10](#k10) |
| 1 | [K05](#k05) Tests of the ticket run routed across two tools | 🧪 test-writer | none | [K11](#k11) |
| 2 | [K06](#k06) AgentRouting and its errors in engine/orchestrator/routing | 🐍 implementer | [K01](#k01) | [K07](#k07), [K11](#k11), [K12](#k12) |
| 2 | [K08](#k08) harness.yaml refuses a routing to a tool not in ai-tools | 🐍 implementer | [K03](#k03) | [K14](#k14) |
| 2 | [K09](#k09) JournalTask records the tool a task last started on | 🐍 implementer | [K04](#k04) | [K10](#k10), [K13](#k13) |
| 3 | [K07](#k07) RoutedStepPerformer: workflow pack steps run through the routing | 🐍 implementer | [K02](#k02), [K06](#k06) | [K12](#k12) |
| 3 | [K10](#k10) JournalRecorder records and keeps the tool of each task | 🐍 implementer | [K04](#k04), [K09](#k09) | [K11](#k11), [K12](#k12) |
| 3 | [K13](#k13) README of the journal models: the tool of a task | 📝 doc-writer | [K09](#k09) | none |
| 3 | [K14](#k14) README of core/config: the routing checked against ai-tools | 📝 doc-writer | [K08](#k08) | none |
| 4 | [K11](#k11) The ticket run starts each agent on the tool of its kind | 🐍 implementer | [K05](#k05), [K06](#k06), [K10](#k10) | [K15](#k15) |
| 4 | [K12](#k12) README of engine/orchestrator: the routing of agent kinds | 📝 doc-writer | [K06](#k06), [K07](#k07), [K10](#k10) | none |
| 5 | [K15](#k15) README of module/ticket: agents routed by kind | 📝 doc-writer | [K11](#k11) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of AgentRouting: default, partial routing, providers, tiers, availability and credit"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the default pack run routed across two stand-in adapters"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the refusal of a routing that names a tool not in ai-tools"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the tool each journal task last started on"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the ticket run routed across two tools"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K06["K06 · 🐍 implementer<br/>AgentRouting and its errors in engine/orchestrator/routing"]:::implementer
    K08["K08 · 🐍 implementer<br/>harness.yaml refuses a routing to a tool not in ai-tools"]:::implementer
    K09["K09 · 🐍 implementer<br/>JournalTask records the tool a task last started on"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K07["K07 · 🐍 implementer<br/>RoutedStepPerformer: workflow pack steps run through the routing"]:::implementer
    K10["K10 · 🐍 implementer<br/>JournalRecorder records and keeps the tool of each task"]:::implementer
    K13["K13 · 📝 doc-writer<br/>README of the journal models: the tool of a task"]:::doc_writer
    K14["K14 · 📝 doc-writer<br/>README of core/config: the routing checked against ai-tools"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>The ticket run starts each agent on the tool of its kind"]:::implementer
    K12["K12 · 📝 doc-writer<br/>README of engine/orchestrator: the routing of agent kinds"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K15["K15 · 📝 doc-writer<br/>README of module/ticket: agents routed by kind"]:::doc_writer
  end
  K01 --> K06
  K03 --> K08
  K04 --> K09
  K02 --> K07
  K06 --> K07
  K04 --> K10
  K09 --> K10
  K09 --> K13
  K08 --> K14
  K05 --> K11
  K06 --> K11
  K10 --> K11
  K06 --> K12
  K07 --> K12
  K10 --> K12
  K11 --> K15
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of AgentRouting: default, partial routing, providers, tiers, availability and credit

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/routing/conftest.py`
- `tests/engine/orchestrator/routing/tool/first.py`
- `tests/engine/orchestrator/routing/tool/second.py`
- `tests/engine/orchestrator/routing/test_routing.py`
- `tests/engine/orchestrator/routing/test_available.py`
- `tests/engine/orchestrator/routing/test_credit.py`
- `tests/engine/orchestrator/routing/exception/test_routing_errors.py`

**Done when:** `uv run pytest --collect-only -q tests/engine/orchestrator/routing/test_routing.py tests/engine/orchestrator/routing/test_available.py tests/engine/orchestrator/routing/test_credit.py tests/engine/orchestrator/routing/exception` reports no error other than the missing `hscaffold.engine.orchestrator.routing` modules. `uv run pytest tests/convention -n 2` passes on these files. Once K06 is in, `uv run pytest tests/engine/orchestrator/routing/test_routing.py tests/engine/orchestrator/routing/test_available.py tests/engine/orchestrator/routing/test_credit.py tests/engine/orchestrator/routing/exception -n 2` passes.

**Brief:**

Write the tests of the new routing package `hscaffold.engine.orchestrator.routing` (it does not exist yet: the tests meet the code only on the interface below). Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md), [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), [REQ-T05-10](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-12](docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D43](docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [I-T06-01](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md).

Stand-ins: two stand-in AI tool adapters, one class per file, in `tests/engine/orchestrator/routing/tool/first.py` (`StandInFirstTool`, ID `first-tool`) and `tool/second.py` (`StandInSecondTool`, ID `second-tool`). Model them on `tests/engine/orchestrator/run/agent/stand_in_ai_tool.py` (read it; do not import from it). Give each a different `_tier_models()` mapping, so a tier maps to a different model on each tool, and a constructor flag for `installed` / `headless` read by `check_available`. Build `HarnessConfig` objects in `conftest.py` fixtures, with `ai-tools` listing both tools, and pass `adapters={"first-tool": ..., "second-tool": ...}` so no entry point is loaded. Build them in the way the existing helpers do (for example `tests/module/ticket/run/helpers.py` `a_config`).

Cases:
- **test_routing.py `TestAgentRouting`:**
  - With no `orchestrator` section, or no routing, every kind's `tool_for`, `adapter_for` and `routes()` give the first tool, and `is_routed()` is False (acceptance 3).
  - A routing `{reviewer: second-tool}` sends the reviewer to the second tool and every other kind to the first (acceptance 1, and the assumption that unnamed kinds stay on the first tool).
  - `adapter_for(kind).model_for_tier(AgentRunRequestBuilder().tier_for(kind))` gives the routed tool's model for the kind's tier (BR-F5-10, REQ-T05-10).
  - `provider_for` gives each tool's provider, the adapter ID when it sets no `CATALOG_PROVIDER`.
  - `tool_names()` keeps the `ai-tools` order.
  - With empty `ai-tools`, `default_tool`, `tool_for` and `default_adapter` raise `SERoutingToolMissingError`, as does `adapter_for` for a tool with no adapter in the mapping.
  - The config and its routing are unchanged after every call.
- **test_available.py `TestAgentRoutingAvailability`** (acceptance 4):
  - `check_available([AgentKind.IMPLEMENTER, AgentKind.REVIEWER])`, with the reviewer routed to a second tool that is not installed, raises `SERoutingToolUnavailableError` whose `kind == "reviewer"` and `tool == "second-tool"`, its cause naming both.
  - A tool with no headless mode is refused the same way.
  - All installed: nothing is raised, and each distinct tool is checked once.
  - Run coroutines through `asyncio.run`: no async tests.
- **test_credit.py `TestRoutedCredit`** (acceptance 6):
  - With the routing across the two tools, `provider_for` gives two providers.
  - A real `CreditCheck` (`hscaffold.engine.orchestrator.limit.credit.check.CreditCheck`, folder in `tmp_path`, a `CreditPolicy` with a budget for each provider; read `tests/engine/orchestrator/limit/credit/check/` for how to build one) does the following: `report_rate_limit` on the reviewer's provider makes `try_take` of that provider return a `CreditWait`, while `try_take` of the workers' provider still returns a `CreditGrant`, each provider having its own ledger.
- **exception/test_routing_errors.py `TestRoutingErrors`:** the family's bases. `SERoutingToolUnavailableError` keeps `kind` and `tool` stripped, and its cause and action. The package re-exports the three names.

Rules: AGENT.md "Tests" (one `Test<Subject>` class per file, no `__init__.py`, sentence names, no mocks, `pytest.raises` of the exact exception). `tests/engine/orchestrator/test_tool_neutrality.py` must keep passing, so name no real tool.

Interface (the tests and the code meet on it): Package `hscaffold.engine.orchestrator.routing.exception`: its `__init__.py` re-exports, in a sorted `__all__`, `SERoutingError`, `SERoutingToolMissingError` and `SERoutingToolUnavailableError`, all defined in `hscaffold.engine.orchestrator.routing.exception.routing_errors`:
- `class SERoutingError(SEError)`, with `SEError` from `hscaffold.core.exception`; it inherits `__init__(self, cause: str, action: str)`.
- `class SERoutingToolMissingError(SERoutingError)`: raised when `ai-tools` lists no tool, or the tool a kind is routed to has no adapter.
- `class SERoutingToolUnavailableError(SERoutingError)`:
  - `def __init__(self, kind: str, tool: str, cause: str, action: str) -> None` sets `self.kind` (the agent kind value, stripped) and `self.tool` (the tool name, stripped), then calls `super().__init__(cause, action)`.
  - The cause names the kind and the tool: "The {kind} agent is routed to {tool}, which is not installed.", or "..., which has no headless mode."
  - The action: "Install {tool}, or route {kind} to another tool of ai-tools in orchestrator.routing."

Module `hscaffold.engine.orchestrator.routing.routing`, `class AgentRouting` (no base class, no runnable):
- `def __init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`
  - `config` is the validated `harness.yaml`.
  - `adapters` maps each tool name of `ai-tools` to its adapter. When it is `None`, the adapters are loaded on first use with `lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)`, keyed by `adapter.ID`.
  - `lookup` is a new `AdapterLookup()` when `None`.
  - Attributes: `config` (`HarnessConfig`), `adapters` (`Optional[Dict[str, AiToolAdapter]]`), `lookup` (`AdapterLookup`), `logger` (`Logger`).
- `def is_routed(self) -> bool`: True when `config.orchestrator` is set and its `routing` is a non-empty mapping.
- `def tool_names(self) -> List[str]`: the ids of `config.ai_tools` (`tool.id.value`), in order.
- `def default_tool(self) -> str`: the first tool of `ai-tools`. Raises `SERoutingToolMissingError` when `ai-tools` is empty.
- `def tool_for(self, kind: AgentKind) -> str`: `config.orchestrator.routing[kind.value]` when present, else `default_tool()`. Raises `SERoutingToolMissingError`.
- `def routes(self) -> Dict[AgentKind, str]`: `tool_for` of every `AgentKind` member.
- `def adapter_for(self, kind: AgentKind) -> AiToolAdapter`: the adapter of `tool_for(kind)`. Raises `SERoutingToolMissingError` when that tool has no adapter.
- `def default_adapter(self) -> AiToolAdapter`: the adapter of `default_tool()`. Raises `SERoutingToolMissingError`.
- `def provider_for(self, kind: AgentKind) -> str`: `adapter_for(kind).CATALOG_PROVIDER` when it is set, else `adapter_for(kind).ID`. This is the provider id the credit check meters.
- `async def check_available(self, kinds: Sequence[AgentKind]) -> None`:
  - Awaits `adapter.check_available()` once per distinct tool of the kinds, in order.
  - Raises `SERoutingToolUnavailableError(kind.value, tool, cause, action)` for the first kind whose tool's `ToolAvailability.installed` or `.headless` is False.
  - Raises `SERoutingToolMissingError` when a tool has no adapter.
- It never changes the config, a pack or a request (BR-F5-12).

Imports:
- `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`
- `AiToolAdapter`: `hscaffold.extension.adapter.ai.tool.AiToolAdapter`
- `AdapterLookup`: `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`
- `AiToolScope`: `hscaffold.model.core.config.ai.tool.enums.AiToolScope`
- `HarnessConfig`: `hscaffold.model.core.config.harness.config.config.HarnessConfig`

### <a id="k02"></a>K02: Tests of the default pack run routed across two stand-in adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/routing/pack/stand_in_first.py`
- `tests/engine/orchestrator/routing/pack/stand_in_second.py`
- `tests/engine/orchestrator/routing/pack/stand_in_performer.py`
- `tests/engine/orchestrator/routing/pack/test_default.py`
- `tests/engine/orchestrator/routing/performer/test_performer.py`

**Done when:** `uv run pytest --collect-only -q tests/engine/orchestrator/routing/pack tests/engine/orchestrator/routing/performer` reports no error other than the missing `hscaffold.engine.orchestrator.routing` modules. `uv run pytest tests/convention -n 2` passes on these files. Once K07 is in, `uv run pytest tests/engine/orchestrator/routing/pack tests/engine/orchestrator/routing/performer -n 2` passes.

**Brief:**

Write the tests that run the `default` workflow pack routed across two stand-in adapters, and with no routing, through the new `RoutedStepPerformer` (it does not exist yet: meet it on the interface below). Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) (acceptance 4 and its Tests section), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-12](docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D43](docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Stand-ins:
- Two stand-in AI tool adapters, one class per file: `pack/stand_in_first.py` (`StandInFirstTool`, ID `first-tool`) and `pack/stand_in_second.py` (`StandInSecondTool`, ID `second-tool`). Model them on `tests/engine/orchestrator/run/agent/stand_in_ai_tool.py`; do not import from another test folder.
- `pack/stand_in_performer.py`: a `StepPerformer` that records the steps it was given, in order. Read `tests/engine/orchestrator/pack/run/stand_in_performer.py` and `tests/engine/orchestrator/pack/default/` to learn how the default pack is read (`WorkflowPackFile().read("default")`) and run (`WorkflowPackRunFactory(pack, performers).create()`, then `execute()` through `asyncio.run`).

Cases:
- **pack/test_default.py `TestRoutedDefaultPack`** (acceptance 5, 7 and 8):
  - With a routing that sends `reviewer` to the second tool, every step of the default pack that has an `agent_kind` is in `performer.tools`, with the second tool for the reviewer steps and the first tool for every other kind.
  - No step got a tool the routing does not name. This is REQ-T06-16's measure: agents started on a tool the routing does not name, 0.
  - With no routing, every agent step gets the first tool.
  - The steps the inner performer received equal the pack's steps, and the pack read again after the run equals the one before: its controls, tools, tiers and `tests_first` are unchanged (BR-F5-12).
- **performer/test_performer.py `TestRoutedStepPerformer`:**
  - A step with no agent kind is only passed to the inner performer, and gets no tool.
  - With no inner performer, nothing fails.
  - A step whose kind is routed to a tool with no adapter raises `SERoutingToolMissingError`, and the inner performer is not called.
  - Import the stand-ins from `tests.engine.orchestrator.routing.pack...` by their full path.

Rules: AGENT.md "Tests" (one `Test<Subject>` class per file, no `__init__.py`, no async tests, no mocks). `tests/engine/orchestrator/test_tool_neutrality.py` must keep passing, so name no real tool.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.routing.performer.performer`, `class RoutedStepPerformer(StepPerformer)`, with `StepPerformer` (abstract `async def perform(self, step: WorkflowStep) -> None`) from `hscaffold.engine.orchestrator.pack.kind.performer`:
- `def __init__(self, routing: AgentRouting, inner: Optional[StepPerformer] = None, logger: Optional[Logger] = None) -> None`
- Attributes:
  - `routing` (`AgentRouting`)
  - `inner` (`Optional[StepPerformer]`)
  - `tools` (`Dict[str, str]`): the tool of each step name performed, only for steps with an agent kind.
  - `logger` (`Logger`)
- `async def perform(self, step: WorkflowStep) -> None`:
  - For a step whose `step.agent_kind` is set, it resolves `routing.adapter_for(step.agent_kind)` (which raises `SERoutingToolMissingError` before anything else is done) and records `tools[step.name] = routing.tool_for(step.agent_kind)`.
  - Then it awaits `inner.perform(step)` when `inner` is set, passing the step unchanged.
  - A step with no agent kind is only passed to `inner`.
  - It never changes the step or the pack.
- `WorkflowStep` is `hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep` (`name: str`, `kind: StepKind`, `agent_kind: Optional[AgentKind]`, ...).
- Runs through `WorkflowPackRunFactory(pack, {kind: performer for kind in pack.kinds()}).create()` (`hscaffold.engine.orchestrator.pack.run.factory.factory`), with the pack read by `WorkflowPackFile().read("default")` (`hscaffold.engine.orchestrator.pack.file.file`).

It uses `AgentRouting` of module `hscaffold.engine.orchestrator.routing.routing`:
- `__init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`. `adapters` maps each tool name of `ai-tools` to its adapter; when it is `None`, the adapters are loaded through `lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)`, keyed by `adapter.ID`.
- `is_routed() -> bool`
- `tool_names() -> List[str]`
- `default_tool() -> str`
- `tool_for(kind: AgentKind) -> str`: the routed tool, else the first tool of `ai-tools`.
- `routes() -> Dict[AgentKind, str]`
- `adapter_for(kind: AgentKind) -> AiToolAdapter`
- `default_adapter() -> AiToolAdapter`
- `provider_for(kind: AgentKind) -> str`
- `async check_available(kinds: Sequence[AgentKind]) -> None`
- The lookups raise `SERoutingToolMissingError` (from `hscaffold.engine.orchestrator.routing.exception`) when `ai-tools` is empty or a tool has no adapter. `check_available` raises `SERoutingToolUnavailableError(kind, tool, cause, action)`, which has `.kind` and `.tool`.

### <a id="k03"></a>K03: Tests of the refusal of a routing that names a tool not in ai-tools

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/core/config/test_routing_tool.py`

**Done when:** `uv run pytest --collect-only -q tests/core/config/test_routing_tool.py` collects every test. `uv run pytest tests/convention -n 2` passes on it. Once K08 is in, `uv run pytest tests/core/config -n 2` passes.

**Brief:**

Write `tests/core/config/test_routing_tool.py` with one class, `TestHarnessConfigFileRoutingTool`. It tests that `HarnessConfigFile` refuses an `orchestrator.routing` naming a tool that is not in `ai-tools`, and that the message names the tools that are. Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) (acceptance 2), [REQ-T01-02](docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md) (the refusal names the file, the field, the value and the values expected), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Read `tests/core/config/test_harness_config_file.py` for how a valid `harness.yaml` is written to `tmp_path`, and use real tool ids that `AiToolConfig` accepts, such as the ids of the existing tests.

Cases:
- `load` of a file whose `ai-tools` lists two tools and whose `orchestrator.routing` sends `reviewer` to a third, valid kebab-case name raises `SEOrchestratorConfigInvalidRouting`. Its `cause` starts with the path, names `orchestrator.routing` and the refused tool, and its `action` lists both tools of `ai-tools` in order.
- The same data through `validate(data)` raises the same exception.
- With empty `ai-tools` and a routing, the action says `none`.
- A routing naming only tools of `ai-tools` loads, and keeps the routing.
- A file with no `orchestrator` section, or no routing, loads exactly as before.
- Use `pytest.mark.parametrize` for cases of one behaviour.

Rules: AGENT.md "Tests".

Interface (the tests and the code meet on it): Module `hscaffold.core.config.file`, class `HarnessConfigFile` (it exists; its public signatures stay unchanged):
- `def validate(self, data: JsonValue) -> HarnessConfig`:
  - After `HarnessConfig.model_validate`, it checks that each tool of `config.orchestrator.routing` is an id of `config.ai_tools`.
  - Otherwise it raises `SEOrchestratorConfigInvalidRouting`. This is the existing exception from `hscaffold.model.core.config.orchestrator.exception`, a subclass of `SEInvalidHarnessConfigException`.
  - Its cause is `"Invalid orchestrator.routing tool: {tool!r}."`.
  - Its action is `"Must be one of the tools of ai-tools: {names}."`, where `names` are the ids of `ai-tools` joined by `", "` in order, or `none` when `ai-tools` is empty.
- `def load(self, path: Path) -> HarnessConfig`: unchanged. It re-raises the refusal as the same exception type, its cause prefixed with the path (and line when found): `"{path}: Invalid orchestrator.routing tool: 'x'."`, its action kept.
- New private sync helper, under "Internal Helpers Methods": `def _check_routing(self, config: HarnessConfig) -> None`. It raises `SEOrchestratorConfigInvalidRouting` and logs at ERROR before the raise.
- A configuration with no `orchestrator` section, or no routing, is validated exactly as before.

### <a id="k04"></a>K04: Tests of the tool each journal task last started on

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/orchestrator/run/journal/task/test_tool.py`
- `tests/engine/orchestrator/run/journal/test_tool.py`

**Done when:** `uv run pytest --collect-only -q tests/model/engine/orchestrator/run/journal/task/test_tool.py tests/engine/orchestrator/run/journal/test_tool.py` collects every test, or fails only on the missing `SEJournalTaskInvalidTool` name. `uv run pytest tests/convention -n 2` passes on them. Once K09 and K10 are in, `uv run pytest tests/model/engine/orchestrator/run/journal tests/engine/orchestrator/run/journal -n 2` passes.

**Brief:**

Write the tests of the journal recording the tool of each step (task). Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) (acceptance 4: "the journal records the tool of each step"; this ticket records the tool only, T5.25 the rest), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- **`tests/model/engine/orchestrator/run/journal/task/test_tool.py`, `TestJournalTaskTool`:**
  - The `tool` field defaults to `None`, and is left out of `model_dump(by_alias=True, exclude_none=True)`.
  - A valid kebab-case name is stripped and kept, and round-trips under the key `tool`.
  - `None` stays `None`.
  - The bad values (`""`, `"Bad_Tool"`, `3`, `True`, a list) raise `SEJournalTaskInvalidTool`, imported from `hscaffold.model.engine.orchestrator.run.journal.task.exception`.
  - Read the existing `test_task.py` beside it for how a valid task is built.
- **`tests/engine/orchestrator/run/journal/test_tool.py`, `TestJournalRecorderTool`:**
  - With a real `JournalRecorder` on a `tmp_path` git folder (read `test_recorder.py` beside it), `task_started("K01", "second-tool")` records `tool == "second-tool"`, and `task_ended` and `task_integrated` keep it.
  - `task_started("K01")` leaves no `tool` key in `state.json`, whose text is byte for byte what a run without tools writes.
  - A restart with another tool records the new one.
  - A bad tool raises `SEJournalTransitionRefused`.

Rules: AGENT.md "Tests".

Interface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.task.task`, `class JournalTask(BaseModel)` (it exists, with `model_config` unchanged):
- New ClassVar: `TOOL_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"`
- New field: `tool: Optional[str] = Field(default=None, description="The AI coding tool the task last started on.")`, under the key `tool`.
- `@field_validator("tool", mode="before") def validate_tool(cls, value: JsonValue) -> Optional[str]`:
  - `None` stays `None`.
  - A string is stripped and must fullmatch `TOOL_PATTERN`.
  - Anything else (an empty string, a bool, a number, a list, a non-kebab name) raises `SEJournalTaskInvalidTool(f"Invalid tool: {value!r}.", "Must be the kebab-case name of a tool of ai-tools.")`.

New exception `SEJournalTaskInvalidTool(SEInvalidJournalTaskException)`:
- Defined in `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`, sorted among the others.
- Re-exported by `hscaffold.model.engine.orchestrator.run.journal.task.exception` in its sorted `__all__`.

Module `hscaffold.engine.orchestrator.run.journal.journal`, `class JournalRecorder` (it exists):
- `def task_started(self, task_id: str, tool: Optional[str] = None) -> RunJournal`: records the start as before, and the tool. `None` writes no `tool` key.
- `def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str] = None) -> RunJournal`: the signature is unchanged; it keeps the tool of the start.
- `def task_integrated(self, task_id: str) -> RunJournal`: the signature is unchanged; it keeps the tool.
- The private `_build_task` gains `tool: Optional[str] = None` after `handoff`.
- A tool the model refuses raises `SEJournalTransitionRefused` (from `hscaffold.engine.orchestrator.run.journal.exception`), as any refused task does. Every other raise is as before.
- The `state.json` of a run that records no tool is byte for byte what it was.

### <a id="k05"></a>K05: Tests of the ticket run routed across two tools

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/tool/first.py`
- `tests/module/ticket/run/tool/second.py`
- `tests/module/ticket/run/run/test_routing.py`
- `tests/module/ticket/run/wave/test_routing.py`
- `tests/module/ticket/run/factory/test_routing.py`
- `tests/module/ticket/review/fix/test_routing.py`

**Done when:** `uv run pytest --collect-only -q tests/module/ticket/run/run/test_routing.py tests/module/ticket/run/wave/test_routing.py tests/module/ticket/run/factory/test_routing.py tests/module/ticket/review/fix/test_routing.py` reports no error other than the missing `hscaffold.engine.orchestrator.routing` modules. `uv run pytest tests/convention -n 2` passes on these files. Once K11 is in, `uv run pytest tests/module/ticket -n 2` passes.

**Brief:**

Write the tests of a ticket run whose agents are routed to several tools. Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-12](docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [I-T06-01](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md) (`SEAgentUnavailable` names a missing tool and the fix), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Stand-ins: two stand-in AI tool adapters, one class per file: `tests/module/ticket/run/tool/first.py` (`StandInFirstTool`, ID `first-tool`) and `tool/second.py` (`StandInSecondTool`, ID `second-tool`). Each answers a done structured result, and records the task ids and tiers it ran so a test can tell which tool served which agent. Model them on the adapters the existing tests of `tests/module/ticket/run/` use. Reuse `tests/module/ticket/run/helpers.py` (`a_config`, `a_ready_repository`, `a_ticket_run`...) by its full path without changing it. Build an `AgentRouting(config, adapters={...})` with the two stand-ins.

Cases:
- **run/test_routing.py `TestTicketRunRouting`:**
  - Acceptance 1: with a routing that sends `reviewer` to the second tool, a ticket run makes the reviewer run on the second tool and every worker on the first, each on its kind's tier (BR-F5-10).
  - Acceptance 4: a routed tool that is not installed makes `initialize` raise `SERoutingToolUnavailableError` with `kind == "reviewer"` and `tool == "second-tool"`, as an error and not a crash: no worktree is created and no agent starts.
  - Acceptances 3 and 8: with `adapter=` and no routing, every agent runs on that adapter as before, and the journal holds no `tool` key.
- **wave/test_routing.py `TestTicketWaveRouting`:** each task's worker runs on `routing.adapter_for(AgentKind(task.agent))`, and the journal records `routing.tool_for(kind)` as the task's `tool`. Read `test_wave.py` beside it.
- **factory/test_routing.py `TestTicketRunFactoryRouting`:** `TicketRunFactory(..., routing=r).create().routing is r`, and the default is `None`.
- **review/fix/test_routing.py `TestReviewFixRoundRouting`:** with routing, each fixer runs on the adapter of its task's kind. Read `test_fix.py` beside it.

Rules: AGENT.md "Tests" (one `Test<Subject>` class per file, no `__init__.py`, coroutines through `asyncio.run`, no mocks). **Do not change any existing test**: they must pass unchanged (acceptances 3 and 8).

Interface (the tests and the code meet on it): `hscaffold.module.ticket.run.run.TicketRun(AsyncRunnable)`:
- `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`
- New attribute: `routing` (`Optional[AgentRouting]`).
- `async def initialize(self) -> None`:
  - When `routing` and `adapter` are both `None`, it builds `AgentRouting(flow.harness())`.
  - The run gate gets `adapter`, else `routing.default_adapter()`.
  - After the gate, when `routing` is set, it awaits `routing.check_available(kinds)`, with the kinds of the plan tasks (`AgentKind(task.agent)`), `AgentKind.INTEGRATOR` and `AgentKind.REVIEWER`.
  - It raises `SERoutingToolUnavailableError` (with `.kind` and `.tool`) before any worktree is created or agent started, and every error it raised before.
- `async def run(self) -> None`:
  - With `routing`: each worker runs on `routing.adapter_for(AgentKind(task.agent))`, the integration on `routing.adapter_for(AgentKind.INTEGRATOR)`, the reviewer's `TicketAgent` on `routing.adapter_for(AgentKind.REVIEWER)`, and each fixer on the adapter of its task's kind.
  - Without `routing`: every agent runs on `adapter`, as today.

`hscaffold.module.ticket.run.factory.factory.TicketRunFactory(RunnableFactory[TicketRun])`:
- `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`
- New attribute: `routing`. `create()` passes it to `TicketRun`.

`hscaffold.module.ticket.run.wave.wave.TicketWave`:
- `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`
- New attribute: `routing`.
- With `routing`, each worker runs on `routing.adapter_for(AgentKind(task.agent))`, and the start is recorded with `recorder.task_started(task.id, routing.tool_for(kind))`.
- Without `routing`, it uses `adapter` and calls `recorder.task_started(task.id)`, as today.

`hscaffold.module.ticket.review.fix.fix.ReviewFixRound`:
- `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, load: TicketTestLoad, integration: TicketIntegration, done: Optional[DoneCheck] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`
- Each fixer runs on `routing.adapter_for(AgentKind(task.agent))` when `routing` is set, else on `adapter`.

Journal: `JournalRecorder.task_started(self, task_id: str, tool: Optional[str] = None) -> RunJournal`, and `JournalTask.tool: Optional[str]` (key `tool`, left out when `None`).

`AgentRouting` of module `hscaffold.engine.orchestrator.routing.routing`:
- `__init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`. `adapters` maps each tool name of `ai-tools` to its adapter, loaded through the lookup when `None`.
- `is_routed() -> bool`
- `tool_names() -> List[str]`
- `default_tool() -> str`
- `tool_for(kind: AgentKind) -> str`: the routed tool, else the first tool of `ai-tools`.
- `routes() -> Dict[AgentKind, str]`
- `adapter_for(kind: AgentKind) -> AiToolAdapter`
- `default_adapter() -> AiToolAdapter`
- `provider_for(kind: AgentKind) -> str`
- `async check_available(kinds: Sequence[AgentKind]) -> None`

Errors, from `hscaffold.engine.orchestrator.routing.exception`:
- `SERoutingError(SEError)`
- `SERoutingToolMissingError(SERoutingError)`
- `SERoutingToolUnavailableError(SERoutingError)`, with `__init__(self, kind: str, tool: str, cause: str, action: str)` and the attributes `kind` and `tool`.

### <a id="k06"></a>K06: AgentRouting and its errors in engine/orchestrator/routing

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K07](#k07), [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/routing/__init__.py`
- `src/hscaffold/engine/orchestrator/routing/routing.py`
- `src/hscaffold/engine/orchestrator/routing/exception/__init__.py`
- `src/hscaffold/engine/orchestrator/routing/exception/routing_errors.py`

**Done when:** `uv run pytest tests/engine/orchestrator/routing/test_routing.py tests/engine/orchestrator/routing/test_available.py tests/engine/orchestrator/routing/test_credit.py tests/engine/orchestrator/routing/exception tests/engine/orchestrator/test_tool_neutrality.py -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/engine/orchestrator/routing` and `uv run mypy src/hscaffold/engine/orchestrator/routing` print no error.

**Brief:**

Create the engine package `src/hscaffold/engine/orchestrator/routing/`, which maps each agent kind of a run to one tool of `ai-tools` through `orchestrator.routing`. The default is every kind on the first tool, as today. Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md), [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) (`provider_for` gives the provider whose budget the credit check keeps), [REQ-T05-10](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-12](docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) (the routing never changes a control), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D43](docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [I-T06-01](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md).

Write it to every rule of AGENT.md:
- One class per file, Google docstrings with `Attributes:`, `Args:`, `Returns:` and `Raises:`.
- Banners, with async after sync.
- The logger as the last argument, stored by the class.
- `ERROR` logged before each raise, and a log in every function of several statements.
- No `|` unions, `List` and `Dict` from `typing`, messages one sentence per line.
- Layers: engine imports only engine, extension, core and model.

The error family's file holds the base first. `exception/__init__.py` re-exports the three names in a sorted `__all__`. Never name a real AI tool, provider or model in the code: `tests/engine/orchestrator/test_tool_neutrality.py` must pass. Load the adapters lazily, never in the constructor.

Interface (the tests and the code meet on it): Package `hscaffold.engine.orchestrator.routing.exception`: its `__init__.py` re-exports, in a sorted `__all__`, `SERoutingError`, `SERoutingToolMissingError` and `SERoutingToolUnavailableError`, all defined in `hscaffold.engine.orchestrator.routing.exception.routing_errors`:
- `class SERoutingError(SEError)`, with `SEError` from `hscaffold.core.exception`; it inherits `__init__(self, cause: str, action: str)`.
- `class SERoutingToolMissingError(SERoutingError)`: raised when `ai-tools` lists no tool, or the tool a kind is routed to has no adapter.
- `class SERoutingToolUnavailableError(SERoutingError)`:
  - `def __init__(self, kind: str, tool: str, cause: str, action: str) -> None` sets `self.kind` (the agent kind value, stripped) and `self.tool` (the tool name, stripped), then calls `super().__init__(cause, action)`.
  - The cause names the kind and the tool: "The {kind} agent is routed to {tool}, which is not installed.", or "..., which has no headless mode."
  - The action: "Install {tool}, or route {kind} to another tool of ai-tools in orchestrator.routing."

Module `hscaffold.engine.orchestrator.routing.routing`, `class AgentRouting` (no base class, no runnable):
- `def __init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`
  - `config` is the validated `harness.yaml`.
  - `adapters` maps each tool name of `ai-tools` to its adapter. When it is `None`, the adapters are loaded on first use with `lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)`, keyed by `adapter.ID`.
  - `lookup` is a new `AdapterLookup()` when `None`.
  - Attributes: `config` (`HarnessConfig`), `adapters` (`Optional[Dict[str, AiToolAdapter]]`), `lookup` (`AdapterLookup`), `logger` (`Logger`).
- `def is_routed(self) -> bool`: True when `config.orchestrator` is set and its `routing` is a non-empty mapping.
- `def tool_names(self) -> List[str]`: the ids of `config.ai_tools` (`tool.id.value`), in order.
- `def default_tool(self) -> str`: the first tool of `ai-tools`. Raises `SERoutingToolMissingError` when `ai-tools` is empty.
- `def tool_for(self, kind: AgentKind) -> str`: `config.orchestrator.routing[kind.value]` when present, else `default_tool()`. Raises `SERoutingToolMissingError`.
- `def routes(self) -> Dict[AgentKind, str]`: `tool_for` of every `AgentKind` member.
- `def adapter_for(self, kind: AgentKind) -> AiToolAdapter`: the adapter of `tool_for(kind)`. Raises `SERoutingToolMissingError` when that tool has no adapter.
- `def default_adapter(self) -> AiToolAdapter`: the adapter of `default_tool()`. Raises `SERoutingToolMissingError`.
- `def provider_for(self, kind: AgentKind) -> str`: `adapter_for(kind).CATALOG_PROVIDER` when it is set, else `adapter_for(kind).ID`. This is the provider id the credit check meters.
- `async def check_available(self, kinds: Sequence[AgentKind]) -> None`:
  - Awaits `adapter.check_available()` once per distinct tool of the kinds, in order.
  - Raises `SERoutingToolUnavailableError(kind.value, tool, cause, action)` for the first kind whose tool's `ToolAvailability.installed` or `.headless` is False.
  - Raises `SERoutingToolMissingError` when a tool has no adapter.
- It never changes the config, a pack or a request (BR-F5-12).

Imports:
- `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`
- `AiToolAdapter`: `hscaffold.extension.adapter.ai.tool.AiToolAdapter`
- `AdapterLookup`: `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`
- `AiToolScope`: `hscaffold.model.core.config.ai.tool.enums.AiToolScope`
- `HarnessConfig`: `hscaffold.model.core.config.harness.config.config.HarnessConfig`

### <a id="k08"></a>K08: harness.yaml refuses a routing to a tool not in ai-tools

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/config/file.py`

**Done when:** `uv run pytest tests/core/config -n 2` passes, and so does every existing test of `tests/core`, `tests/model/core/config` and `tests/module/setup` that loads `harness.yaml` (`uv run pytest tests/core tests/model/core -n 2`). `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/core/config/file.py` and `uv run mypy src/hscaffold/core/config/file.py` print no error.

**Brief:**

In `src/hscaffold/core/config/file.py`, make `HarnessConfigFile.validate` check, after `HarnessConfig.model_validate`, that each tool of `orchestrator.routing` is an id of `ai-tools`. A tool that is not is refused with the existing `SEOrchestratorConfigInvalidRouting`, its action naming the tools that are. `load` already re-raises it with the path, so the refusal names the file, the field, the value and the values expected. Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) (acceptance 2), [REQ-T01-02](docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

**Do not change `src/hscaffold/model/core/config/`**: `harness/config/config.py` and its README are held by T6.02, so the check lives in the file class, which reads and validates `harness.yaml`. Import the exception from `hscaffold.model.core.config.orchestrator.exception`. Log at ERROR before the raise, without the value (only the field). Write the message one sentence per line, the first ending with `# noqa: E501` (AGENT.md "Messages"). Add the helper under "Internal Helpers Methods", with a full docstring, and update the `Raises:` of `validate` and `load`.

Interface (the tests and the code meet on it): Module `hscaffold.core.config.file`, class `HarnessConfigFile` (it exists; its public signatures stay unchanged):
- `def validate(self, data: JsonValue) -> HarnessConfig`:
  - After `HarnessConfig.model_validate`, it checks that each tool of `config.orchestrator.routing` is an id of `config.ai_tools`.
  - Otherwise it raises `SEOrchestratorConfigInvalidRouting`. This is the existing exception from `hscaffold.model.core.config.orchestrator.exception`, a subclass of `SEInvalidHarnessConfigException`.
  - Its cause is `"Invalid orchestrator.routing tool: {tool!r}."`.
  - Its action is `"Must be one of the tools of ai-tools: {names}."`, where `names` are the ids of `ai-tools` joined by `", "` in order, or `none` when `ai-tools` is empty.
- `def load(self, path: Path) -> HarnessConfig`: unchanged. It re-raises the refusal as the same exception type, its cause prefixed with the path (and line when found): `"{path}: Invalid orchestrator.routing tool: 'x'."`, its action kept.
- New private sync helper, under "Internal Helpers Methods": `def _check_routing(self, config: HarnessConfig) -> None`. It raises `SEOrchestratorConfigInvalidRouting` and logs at ERROR before the raise.
- A configuration with no `orchestrator` section, or no routing, is validated exactly as before.

### <a id="k09"></a>K09: JournalTask records the tool a task last started on

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K10](#k10), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/run/journal/task/task.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/run/journal -n 2` passes, the existing `test_task.py` unchanged. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/engine/orchestrator/run/journal` and `uv run mypy src/hscaffold/model/engine/orchestrator/run/journal` print no error.

**Brief:**

Add the optional `tool` field to the `JournalTask` model, with its validator and its exception `SEJournalTaskInvalidTool`, so that the journal records the tool of each step. Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) (acceptance 4; the tool only, the rest of REQ-T06-18 being T5.25's), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) (a journal without tools is unchanged).

Model rules (AGENT.md "Pydantic models", D37):
- `Field(description=...)`, and a `validate_tool` before-validator that raises its own exception.
- Reject bools and non-strings, strip strings, refuse empty ones.
- Import only `hscaffold.model` and `hscaffold.core.exception`, and never log.
- List the new ClassVar and field under `Attributes:`.

Add the exception to `journal_task_exceptions.py`, after the base, sorted by name. Re-export it from `exception/__init__.py` in the sorted `__all__`. Keep `model_config` as it is.

Interface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.task.task`, `class JournalTask(BaseModel)` (it exists, with `model_config` unchanged):
- New ClassVar: `TOOL_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"`
- New field: `tool: Optional[str] = Field(default=None, description="The AI coding tool the task last started on.")`, under the key `tool`.
- `@field_validator("tool", mode="before") def validate_tool(cls, value: JsonValue) -> Optional[str]`:
  - `None` stays `None`.
  - A string is stripped and must fullmatch `TOOL_PATTERN`.
  - Anything else (an empty string, a bool, a number, a list, a non-kebab name) raises `SEJournalTaskInvalidTool(f"Invalid tool: {value!r}.", "Must be the kebab-case name of a tool of ai-tools.")`.

New exception `SEJournalTaskInvalidTool(SEInvalidJournalTaskException)`:
- Defined in `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`, sorted among the others.
- Re-exported by `hscaffold.model.engine.orchestrator.run.journal.task.exception` in its sorted `__all__`.

Module `hscaffold.engine.orchestrator.run.journal.journal`, `class JournalRecorder` (it exists):
- `def task_started(self, task_id: str, tool: Optional[str] = None) -> RunJournal`: records the start as before, and the tool. `None` writes no `tool` key.
- `def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str] = None) -> RunJournal`: the signature is unchanged; it keeps the tool of the start.
- `def task_integrated(self, task_id: str) -> RunJournal`: the signature is unchanged; it keeps the tool.
- The private `_build_task` gains `tool: Optional[str] = None` after `handoff`.
- A tool the model refuses raises `SEJournalTransitionRefused` (from `hscaffold.engine.orchestrator.run.journal.exception`), as any refused task does. Every other raise is as before.
- The `state.json` of a run that records no tool is byte for byte what it was.

### <a id="k07"></a>K07: RoutedStepPerformer: workflow pack steps run through the routing

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K06](#k06) | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/routing/performer/__init__.py`
- `src/hscaffold/engine/orchestrator/routing/performer/performer.py`

**Done when:** `uv run pytest tests/engine/orchestrator/routing -n 2` passes. `uv run pytest tests/engine/orchestrator/pack -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/engine/orchestrator/routing` and `uv run mypy src/hscaffold/engine/orchestrator/routing` print no error.

**Brief:**

Create `RoutedStepPerformer` in `src/hscaffold/engine/orchestrator/routing/performer/performer.py`. It is a `StepPerformer` (T5.15) that resolves the routed tool of each agent step of a workflow pack, records the tool of each step, and hands the step on, unchanged, to an inner performer. With it, the `default` pack runs routed across several tools. Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) (acceptance 4 and the measure "agents started on a tool the routing does not name: 0"), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-12](docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) (never change a step or a control), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D43](docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md).

Read `src/hscaffold/engine/orchestrator/pack/kind/performer.py` for the base and its constructor, and `routing/routing.py` (K06). Resolve the adapter before recording, so a missing adapter raises `SERoutingToolMissingError` before the inner performer runs. Log the step name, the kind and the tool at INFO, never a prompt. Write it to every rule of AGENT.md: the docstrings, the banners with `perform` under "Publicly Exposed Methods", the logger argument, and no `|` unions.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.routing.performer.performer`, `class RoutedStepPerformer(StepPerformer)`, with `StepPerformer` (abstract `async def perform(self, step: WorkflowStep) -> None`) from `hscaffold.engine.orchestrator.pack.kind.performer`:
- `def __init__(self, routing: AgentRouting, inner: Optional[StepPerformer] = None, logger: Optional[Logger] = None) -> None`
- Attributes:
  - `routing` (`AgentRouting`)
  - `inner` (`Optional[StepPerformer]`)
  - `tools` (`Dict[str, str]`): the tool of each step name performed, only for steps with an agent kind.
  - `logger` (`Logger`)
- `async def perform(self, step: WorkflowStep) -> None`:
  - For a step whose `step.agent_kind` is set, it resolves `routing.adapter_for(step.agent_kind)` (which raises `SERoutingToolMissingError` before anything else is done) and records `tools[step.name] = routing.tool_for(step.agent_kind)`.
  - Then it awaits `inner.perform(step)` when `inner` is set, passing the step unchanged.
  - A step with no agent kind is only passed to `inner`.
  - It never changes the step or the pack.
- `WorkflowStep` is `hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep` (`name: str`, `kind: StepKind`, `agent_kind: Optional[AgentKind]`, ...).
- Runs through `WorkflowPackRunFactory(pack, {kind: performer for kind in pack.kinds()}).create()` (`hscaffold.engine.orchestrator.pack.run.factory.factory`), with the pack read by `WorkflowPackFile().read("default")` (`hscaffold.engine.orchestrator.pack.file.file`).

It uses `AgentRouting` of module `hscaffold.engine.orchestrator.routing.routing`:
- `__init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`. `adapters` maps each tool name of `ai-tools` to its adapter; when it is `None`, the adapters are loaded through `lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)`, keyed by `adapter.ID`.
- `is_routed() -> bool`
- `tool_names() -> List[str]`
- `default_tool() -> str`
- `tool_for(kind: AgentKind) -> str`: the routed tool, else the first tool of `ai-tools`.
- `routes() -> Dict[AgentKind, str]`
- `adapter_for(kind: AgentKind) -> AiToolAdapter`
- `default_adapter() -> AiToolAdapter`
- `provider_for(kind: AgentKind) -> str`
- `async check_available(kinds: Sequence[AgentKind]) -> None`
- The lookups raise `SERoutingToolMissingError` (from `hscaffold.engine.orchestrator.routing.exception`) when `ai-tools` is empty or a tool has no adapter. `check_available` raises `SERoutingToolUnavailableError(kind, tool, cause, action)`, which has `.kind` and `.tool`.

### <a id="k10"></a>K10: JournalRecorder records and keeps the tool of each task

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K09](#k09) | [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/journal/journal.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/journal -n 2` passes, the existing tests unchanged. `uv run pytest tests/module/ticket/run -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/engine/orchestrator/run/journal` and `uv run mypy src/hscaffold/engine/orchestrator/run/journal` print no error.

**Brief:**

In `src/hscaffold/engine/orchestrator/run/journal/journal.py`, give `JournalRecorder.task_started` an optional `tool`. Record it in the task, and keep it through `task_ended` and `task_integrated` (pass `task.tool` into `_build_task`). The `state.json` of a run that records no tool must stay byte for byte as it was (`to_json` already dumps with `exclude_none=True`). Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) (acceptance 4), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Keep every existing signature and behaviour; the new parameter is last, with a default. Update the docstrings (`Args:`). Log the task id and the tool at DEBUG, never anything else.

Interface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.task.task`, `class JournalTask(BaseModel)` (it exists, with `model_config` unchanged):
- New ClassVar: `TOOL_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"`
- New field: `tool: Optional[str] = Field(default=None, description="The AI coding tool the task last started on.")`, under the key `tool`.
- `@field_validator("tool", mode="before") def validate_tool(cls, value: JsonValue) -> Optional[str]`:
  - `None` stays `None`.
  - A string is stripped and must fullmatch `TOOL_PATTERN`.
  - Anything else (an empty string, a bool, a number, a list, a non-kebab name) raises `SEJournalTaskInvalidTool(f"Invalid tool: {value!r}.", "Must be the kebab-case name of a tool of ai-tools.")`.

New exception `SEJournalTaskInvalidTool(SEInvalidJournalTaskException)`:
- Defined in `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`, sorted among the others.
- Re-exported by `hscaffold.model.engine.orchestrator.run.journal.task.exception` in its sorted `__all__`.

Module `hscaffold.engine.orchestrator.run.journal.journal`, `class JournalRecorder` (it exists):
- `def task_started(self, task_id: str, tool: Optional[str] = None) -> RunJournal`: records the start as before, and the tool. `None` writes no `tool` key.
- `def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str] = None) -> RunJournal`: the signature is unchanged; it keeps the tool of the start.
- `def task_integrated(self, task_id: str) -> RunJournal`: the signature is unchanged; it keeps the tool.
- The private `_build_task` gains `tool: Optional[str] = None` after `handoff`.
- A tool the model refuses raises `SEJournalTransitionRefused` (from `hscaffold.engine.orchestrator.run.journal.exception`), as any refused task does. Every other raise is as before.
- The `state.json` of a run that records no tool is byte for byte what it was.

### <a id="k13"></a>K13: README of the journal models: the tool of a task

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/run/journal/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/run/journal` prints nothing.

**Brief:**

Update `src/hscaffold/model/engine/orchestrator/run/journal/README.md`, following the `readme` skill (`.claude/skills/readme/`):
- Document the new optional `tool` field of `JournalTask` (key `tool`, kebab-case, the tool the task last started on, left out when unknown) and `SEJournalTaskInvalidTool`.
- Update the field table, the exception list and the Mermaid diagram.
- No graph is drawn (TKT-29).

Link [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) with relative links. Say that the provider, model, reasoning and turns of a step are T5.25's (REQ-T06-18). British English, no em dash.

### <a id="k14"></a>K14: README of core/config: the routing checked against ai-tools

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K08](#k08) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/config/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/config` prints nothing.

**Brief:**

Update `src/hscaffold/core/config/README.md`, following the `readme` skill (`.claude/skills/readme/`):
- Say that `HarnessConfigFile.validate` and `load` refuse an `orchestrator.routing` naming a tool not in `ai-tools`, with `SEOrchestratorConfigInvalidRouting`, whose message names the file, the tool and the tools of `ai-tools`.
- Give a short YAML example of a routing `{reviewer: <second tool>}`.
- Update the Mermaid diagram if the validation flow is drawn.
- No graph is drawn (TKT-29).

Link [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) and [REQ-T01-02](docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md) with relative links, and say that the key is Proposed. British English, no em dash.

### <a id="k11"></a>K11: The ticket run starts each agent on the tool of its kind

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K06](#k06), [K10](#k10) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/run.py`
- `src/hscaffold/module/ticket/run/factory/factory.py`
- `src/hscaffold/module/ticket/run/wave/wave.py`
- `src/hscaffold/module/ticket/review/fix/fix.py`

**Done when:** `uv run pytest tests/module/ticket -n 2` passes, every existing test unchanged. `uv run pytest tests/engine/orchestrator -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` print no error.

**Brief:**

Use `AgentRouting` (K06) wherever the ticket run starts agents, so that each agent kind runs on its routed tool. Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-12](docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [I-T06-01](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), [D43](docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Where each agent is started:
- The workers of `TicketWave` (and its retries).
- The integrator, through the adapter given to `TicketIntegration`.
- The reviewer, through the adapter given to `TicketAgent` in `TicketRun.run`.
- The fixers of `ReviewFixRound`.

There is no need to change `integration.py`, `gate.py` or the review agent: pass them the routed adapter. `TicketRun.initialize`:
- Builds the routing from `flow.harness()` only when neither `adapter` nor `routing` is given.
- Gives the gate `routing.default_adapter()` when no adapter is given.
- Calls `routing.check_available(...)` after the gate and before `HandoffFile`, the journal or any worktree, so a routed tool that is not installed is reported with the kind and the tool as an error, not a crash.

**With `adapter=` and no routing, every path stays exactly as today** (acceptances 3 and 8): the existing tests of `tests/module/ticket` must pass unchanged, and the journal gets no `tool` key. Add the new parameters just before `logger`, with defaults, and update `Attributes:`, `Args:` and `Raises:`. Log the kind and the tool at DEBUG when an agent is routed. Keep files at five Python files a folder (no new file is needed). Never name a real tool.

Interface (the tests and the code meet on it): `hscaffold.module.ticket.run.run.TicketRun(AsyncRunnable)`:
- `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`
- New attribute: `routing` (`Optional[AgentRouting]`).
- `async def initialize(self) -> None`:
  - When `routing` and `adapter` are both `None`, it builds `AgentRouting(flow.harness())`.
  - The run gate gets `adapter`, else `routing.default_adapter()`.
  - After the gate, when `routing` is set, it awaits `routing.check_available(kinds)`, with the kinds of the plan tasks (`AgentKind(task.agent)`), `AgentKind.INTEGRATOR` and `AgentKind.REVIEWER`.
  - It raises `SERoutingToolUnavailableError` (with `.kind` and `.tool`) before any worktree is created or agent started, and every error it raised before.
- `async def run(self) -> None`:
  - With `routing`: each worker runs on `routing.adapter_for(AgentKind(task.agent))`, the integration on `routing.adapter_for(AgentKind.INTEGRATOR)`, the reviewer's `TicketAgent` on `routing.adapter_for(AgentKind.REVIEWER)`, and each fixer on the adapter of its task's kind.
  - Without `routing`: every agent runs on `adapter`, as today.

`hscaffold.module.ticket.run.factory.factory.TicketRunFactory(RunnableFactory[TicketRun])`:
- `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`
- New attribute: `routing`. `create()` passes it to `TicketRun`.

`hscaffold.module.ticket.run.wave.wave.TicketWave`:
- `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`
- New attribute: `routing`.
- With `routing`, each worker runs on `routing.adapter_for(AgentKind(task.agent))`, and the start is recorded with `recorder.task_started(task.id, routing.tool_for(kind))`.
- Without `routing`, it uses `adapter` and calls `recorder.task_started(task.id)`, as today.

`hscaffold.module.ticket.review.fix.fix.ReviewFixRound`:
- `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, load: TicketTestLoad, integration: TicketIntegration, done: Optional[DoneCheck] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`
- Each fixer runs on `routing.adapter_for(AgentKind(task.agent))` when `routing` is set, else on `adapter`.

Journal: `JournalRecorder.task_started(self, task_id: str, tool: Optional[str] = None) -> RunJournal`, and `JournalTask.tool: Optional[str]` (key `tool`, left out when `None`).

`AgentRouting` of module `hscaffold.engine.orchestrator.routing.routing`:
- `__init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`. `adapters` maps each tool name of `ai-tools` to its adapter, loaded through the lookup when `None`.
- `is_routed() -> bool`
- `tool_names() -> List[str]`
- `default_tool() -> str`
- `tool_for(kind: AgentKind) -> str`: the routed tool, else the first tool of `ai-tools`.
- `routes() -> Dict[AgentKind, str]`
- `adapter_for(kind: AgentKind) -> AiToolAdapter`
- `default_adapter() -> AiToolAdapter`
- `provider_for(kind: AgentKind) -> str`
- `async check_available(kinds: Sequence[AgentKind]) -> None`

Errors, from `hscaffold.engine.orchestrator.routing.exception`:
- `SERoutingError(SEError)`
- `SERoutingToolMissingError(SERoutingError)`
- `SERoutingToolUnavailableError(SERoutingError)`, with `__init__(self, kind: str, tool: str, cause: str, action: str)` and the attributes `kind` and `tool`.

### <a id="k12"></a>K12: README of engine/orchestrator: the routing of agent kinds

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K06](#k06), [K07](#k07), [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` prints nothing.

**Brief:**

Update `src/hscaffold/engine/orchestrator/README.md` for the new `routing/` package and the tool recorded by the journal, following the `readme` skill (`.claude/skills/readme/`).

What to add:
- **`AgentRouting`:** each agent kind runs on the tool `orchestrator.routing` names, the others on the first tool of `ai-tools`, one provider per tool for the credit check.
- **`check_available`** and its errors.
- **`RoutedStepPerformer`:** a workflow pack routed across several tools.
- **`JournalRecorder.task_started(task_id, tool)`.**

Also:
- Update the Mermaid diagram.
- Write the prose of how it works, and a usage example.
- Keep the graph line as it is: no task draws a `.graphify/` graph (TKT-29).

Link [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md), [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-12](docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [D43](docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) with relative links from the README. State that the key names are Proposed in the specifications. British English, no em dash.

### <a id="k15"></a>K15: README of module/ticket: agents routed by kind

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.

**Brief:**

Update `src/hscaffold/module/ticket/README.md`, following the `readme` skill (`.claude/skills/readme/`):
- Say that a ticket run starts each worker, the integrator, the reviewer and each fixer on the tool of its kind, through `AgentRouting`, and that every kind stays on the first tool of `ai-tools` when no routing is set, as before.
- Say that a routed tool that is not installed is reported, with the kind and the tool, before any worktree is made.
- Say that the journal records the tool of each task.
- Document the new `routing` parameter of `TicketRun`, `TicketRunFactory`, `TicketWave` and `ReviewFixRound`.
- Update the Mermaid diagram.
- No graph is drawn (TKT-29).

Link [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) with relative links. British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of AgentRouting: default, partial routing, providers, tiers, availability and credit",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/routing/conftest.py",
      "tests/engine/orchestrator/routing/tool/first.py",
      "tests/engine/orchestrator/routing/tool/second.py",
      "tests/engine/orchestrator/routing/test_routing.py",
      "tests/engine/orchestrator/routing/test_available.py",
      "tests/engine/orchestrator/routing/test_credit.py",
      "tests/engine/orchestrator/routing/exception/test_routing_errors.py"
    ],
    "brief": "Write the tests of the new routing package `hscaffold.engine.orchestrator.routing` (it does not exist yet: the tests meet the code only on the interface below). Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md), [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), [REQ-T05-10](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-12](docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D43](docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [I-T06-01](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md).\n\nStand-ins: two stand-in AI tool adapters, one class per file, in `tests/engine/orchestrator/routing/tool/first.py` (`StandInFirstTool`, ID `first-tool`) and `tool/second.py` (`StandInSecondTool`, ID `second-tool`). Model them on `tests/engine/orchestrator/run/agent/stand_in_ai_tool.py` (read it; do not import from it). Give each a different `_tier_models()` mapping, so a tier maps to a different model on each tool, and a constructor flag for `installed` / `headless` read by `check_available`. Build `HarnessConfig` objects in `conftest.py` fixtures, with `ai-tools` listing both tools, and pass `adapters={\"first-tool\": ..., \"second-tool\": ...}` so no entry point is loaded. Build them in the way the existing helpers do (for example `tests/module/ticket/run/helpers.py` `a_config`).\n\nCases:\n- **test_routing.py `TestAgentRouting`:**\n  - With no `orchestrator` section, or no routing, every kind's `tool_for`, `adapter_for` and `routes()` give the first tool, and `is_routed()` is False (acceptance 3).\n  - A routing `{reviewer: second-tool}` sends the reviewer to the second tool and every other kind to the first (acceptance 1, and the assumption that unnamed kinds stay on the first tool).\n  - `adapter_for(kind).model_for_tier(AgentRunRequestBuilder().tier_for(kind))` gives the routed tool's model for the kind's tier (BR-F5-10, REQ-T05-10).\n  - `provider_for` gives each tool's provider, the adapter ID when it sets no `CATALOG_PROVIDER`.\n  - `tool_names()` keeps the `ai-tools` order.\n  - With empty `ai-tools`, `default_tool`, `tool_for` and `default_adapter` raise `SERoutingToolMissingError`, as does `adapter_for` for a tool with no adapter in the mapping.\n  - The config and its routing are unchanged after every call.\n- **test_available.py `TestAgentRoutingAvailability`** (acceptance 4):\n  - `check_available([AgentKind.IMPLEMENTER, AgentKind.REVIEWER])`, with the reviewer routed to a second tool that is not installed, raises `SERoutingToolUnavailableError` whose `kind == \"reviewer\"` and `tool == \"second-tool\"`, its cause naming both.\n  - A tool with no headless mode is refused the same way.\n  - All installed: nothing is raised, and each distinct tool is checked once.\n  - Run coroutines through `asyncio.run`: no async tests.\n- **test_credit.py `TestRoutedCredit`** (acceptance 6):\n  - With the routing across the two tools, `provider_for` gives two providers.\n  - A real `CreditCheck` (`hscaffold.engine.orchestrator.limit.credit.check.CreditCheck`, folder in `tmp_path`, a `CreditPolicy` with a budget for each provider; read `tests/engine/orchestrator/limit/credit/check/` for how to build one) does the following: `report_rate_limit` on the reviewer's provider makes `try_take` of that provider return a `CreditWait`, while `try_take` of the workers' provider still returns a `CreditGrant`, each provider having its own ledger.\n- **exception/test_routing_errors.py `TestRoutingErrors`:** the family's bases. `SERoutingToolUnavailableError` keeps `kind` and `tool` stripped, and its cause and action. The package re-exports the three names.\n\nRules: AGENT.md \"Tests\" (one `Test<Subject>` class per file, no `__init__.py`, sentence names, no mocks, `pytest.raises` of the exact exception). `tests/engine/orchestrator/test_tool_neutrality.py` must keep passing, so name no real tool.\n\nInterface (the tests and the code meet on it): Package `hscaffold.engine.orchestrator.routing.exception`: its `__init__.py` re-exports, in a sorted `__all__`, `SERoutingError`, `SERoutingToolMissingError` and `SERoutingToolUnavailableError`, all defined in `hscaffold.engine.orchestrator.routing.exception.routing_errors`:\n- `class SERoutingError(SEError)`, with `SEError` from `hscaffold.core.exception`; it inherits `__init__(self, cause: str, action: str)`.\n- `class SERoutingToolMissingError(SERoutingError)`: raised when `ai-tools` lists no tool, or the tool a kind is routed to has no adapter.\n- `class SERoutingToolUnavailableError(SERoutingError)`:\n  - `def __init__(self, kind: str, tool: str, cause: str, action: str) -> None` sets `self.kind` (the agent kind value, stripped) and `self.tool` (the tool name, stripped), then calls `super().__init__(cause, action)`.\n  - The cause names the kind and the tool: \"The {kind} agent is routed to {tool}, which is not installed.\", or \"..., which has no headless mode.\"\n  - The action: \"Install {tool}, or route {kind} to another tool of ai-tools in orchestrator.routing.\"\n\nModule `hscaffold.engine.orchestrator.routing.routing`, `class AgentRouting` (no base class, no runnable):\n- `def __init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`\n  - `config` is the validated `harness.yaml`.\n  - `adapters` maps each tool name of `ai-tools` to its adapter. When it is `None`, the adapters are loaded on first use with `lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)`, keyed by `adapter.ID`.\n  - `lookup` is a new `AdapterLookup()` when `None`.\n  - Attributes: `config` (`HarnessConfig`), `adapters` (`Optional[Dict[str, AiToolAdapter]]`), `lookup` (`AdapterLookup`), `logger` (`Logger`).\n- `def is_routed(self) -> bool`: True when `config.orchestrator` is set and its `routing` is a non-empty mapping.\n- `def tool_names(self) -> List[str]`: the ids of `config.ai_tools` (`tool.id.value`), in order.\n- `def default_tool(self) -> str`: the first tool of `ai-tools`. Raises `SERoutingToolMissingError` when `ai-tools` is empty.\n- `def tool_for(self, kind: AgentKind) -> str`: `config.orchestrator.routing[kind.value]` when present, else `default_tool()`. Raises `SERoutingToolMissingError`.\n- `def routes(self) -> Dict[AgentKind, str]`: `tool_for` of every `AgentKind` member.\n- `def adapter_for(self, kind: AgentKind) -> AiToolAdapter`: the adapter of `tool_for(kind)`. Raises `SERoutingToolMissingError` when that tool has no adapter.\n- `def default_adapter(self) -> AiToolAdapter`: the adapter of `default_tool()`. Raises `SERoutingToolMissingError`.\n- `def provider_for(self, kind: AgentKind) -> str`: `adapter_for(kind).CATALOG_PROVIDER` when it is set, else `adapter_for(kind).ID`. This is the provider id the credit check meters.\n- `async def check_available(self, kinds: Sequence[AgentKind]) -> None`:\n  - Awaits `adapter.check_available()` once per distinct tool of the kinds, in order.\n  - Raises `SERoutingToolUnavailableError(kind.value, tool, cause, action)` for the first kind whose tool's `ToolAvailability.installed` or `.headless` is False.\n  - Raises `SERoutingToolMissingError` when a tool has no adapter.\n- It never changes the config, a pack or a request (BR-F5-12).\n\nImports:\n- `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`\n- `AiToolAdapter`: `hscaffold.extension.adapter.ai.tool.AiToolAdapter`\n- `AdapterLookup`: `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`\n- `AiToolScope`: `hscaffold.model.core.config.ai.tool.enums.AiToolScope`\n- `HarnessConfig`: `hscaffold.model.core.config.harness.config.config.HarnessConfig`",
    "done_when": "`uv run pytest --collect-only -q tests/engine/orchestrator/routing/test_routing.py tests/engine/orchestrator/routing/test_available.py tests/engine/orchestrator/routing/test_credit.py tests/engine/orchestrator/routing/exception` reports no error other than the missing `hscaffold.engine.orchestrator.routing` modules. `uv run pytest tests/convention -n 2` passes on these files. Once K06 is in, `uv run pytest tests/engine/orchestrator/routing/test_routing.py tests/engine/orchestrator/routing/test_available.py tests/engine/orchestrator/routing/test_credit.py tests/engine/orchestrator/routing/exception -n 2` passes.",
    "interface": "Package `hscaffold.engine.orchestrator.routing.exception`: its `__init__.py` re-exports, in a sorted `__all__`, `SERoutingError`, `SERoutingToolMissingError` and `SERoutingToolUnavailableError`, all defined in `hscaffold.engine.orchestrator.routing.exception.routing_errors`:\n- `class SERoutingError(SEError)`, with `SEError` from `hscaffold.core.exception`; it inherits `__init__(self, cause: str, action: str)`.\n- `class SERoutingToolMissingError(SERoutingError)`: raised when `ai-tools` lists no tool, or the tool a kind is routed to has no adapter.\n- `class SERoutingToolUnavailableError(SERoutingError)`:\n  - `def __init__(self, kind: str, tool: str, cause: str, action: str) -> None` sets `self.kind` (the agent kind value, stripped) and `self.tool` (the tool name, stripped), then calls `super().__init__(cause, action)`.\n  - The cause names the kind and the tool: \"The {kind} agent is routed to {tool}, which is not installed.\", or \"..., which has no headless mode.\"\n  - The action: \"Install {tool}, or route {kind} to another tool of ai-tools in orchestrator.routing.\"\n\nModule `hscaffold.engine.orchestrator.routing.routing`, `class AgentRouting` (no base class, no runnable):\n- `def __init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`\n  - `config` is the validated `harness.yaml`.\n  - `adapters` maps each tool name of `ai-tools` to its adapter. When it is `None`, the adapters are loaded on first use with `lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)`, keyed by `adapter.ID`.\n  - `lookup` is a new `AdapterLookup()` when `None`.\n  - Attributes: `config` (`HarnessConfig`), `adapters` (`Optional[Dict[str, AiToolAdapter]]`), `lookup` (`AdapterLookup`), `logger` (`Logger`).\n- `def is_routed(self) -> bool`: True when `config.orchestrator` is set and its `routing` is a non-empty mapping.\n- `def tool_names(self) -> List[str]`: the ids of `config.ai_tools` (`tool.id.value`), in order.\n- `def default_tool(self) -> str`: the first tool of `ai-tools`. Raises `SERoutingToolMissingError` when `ai-tools` is empty.\n- `def tool_for(self, kind: AgentKind) -> str`: `config.orchestrator.routing[kind.value]` when present, else `default_tool()`. Raises `SERoutingToolMissingError`.\n- `def routes(self) -> Dict[AgentKind, str]`: `tool_for` of every `AgentKind` member.\n- `def adapter_for(self, kind: AgentKind) -> AiToolAdapter`: the adapter of `tool_for(kind)`. Raises `SERoutingToolMissingError` when that tool has no adapter.\n- `def default_adapter(self) -> AiToolAdapter`: the adapter of `default_tool()`. Raises `SERoutingToolMissingError`.\n- `def provider_for(self, kind: AgentKind) -> str`: `adapter_for(kind).CATALOG_PROVIDER` when it is set, else `adapter_for(kind).ID`. This is the provider id the credit check meters.\n- `async def check_available(self, kinds: Sequence[AgentKind]) -> None`:\n  - Awaits `adapter.check_available()` once per distinct tool of the kinds, in order.\n  - Raises `SERoutingToolUnavailableError(kind.value, tool, cause, action)` for the first kind whose tool's `ToolAvailability.installed` or `.headless` is False.\n  - Raises `SERoutingToolMissingError` when a tool has no adapter.\n- It never changes the config, a pack or a request (BR-F5-12).\n\nImports:\n- `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`\n- `AiToolAdapter`: `hscaffold.extension.adapter.ai.tool.AiToolAdapter`\n- `AdapterLookup`: `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`\n- `AiToolScope`: `hscaffold.model.core.config.ai.tool.enums.AiToolScope`\n- `HarnessConfig`: `hscaffold.model.core.config.harness.config.config.HarnessConfig`",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the default pack run routed across two stand-in adapters",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/routing/pack/stand_in_first.py",
      "tests/engine/orchestrator/routing/pack/stand_in_second.py",
      "tests/engine/orchestrator/routing/pack/stand_in_performer.py",
      "tests/engine/orchestrator/routing/pack/test_default.py",
      "tests/engine/orchestrator/routing/performer/test_performer.py"
    ],
    "brief": "Write the tests that run the `default` workflow pack routed across two stand-in adapters, and with no routing, through the new `RoutedStepPerformer` (it does not exist yet: meet it on the interface below). Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) (acceptance 4 and its Tests section), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-12](docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D43](docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nStand-ins:\n- Two stand-in AI tool adapters, one class per file: `pack/stand_in_first.py` (`StandInFirstTool`, ID `first-tool`) and `pack/stand_in_second.py` (`StandInSecondTool`, ID `second-tool`). Model them on `tests/engine/orchestrator/run/agent/stand_in_ai_tool.py`; do not import from another test folder.\n- `pack/stand_in_performer.py`: a `StepPerformer` that records the steps it was given, in order. Read `tests/engine/orchestrator/pack/run/stand_in_performer.py` and `tests/engine/orchestrator/pack/default/` to learn how the default pack is read (`WorkflowPackFile().read(\"default\")`) and run (`WorkflowPackRunFactory(pack, performers).create()`, then `execute()` through `asyncio.run`).\n\nCases:\n- **pack/test_default.py `TestRoutedDefaultPack`** (acceptance 5, 7 and 8):\n  - With a routing that sends `reviewer` to the second tool, every step of the default pack that has an `agent_kind` is in `performer.tools`, with the second tool for the reviewer steps and the first tool for every other kind.\n  - No step got a tool the routing does not name. This is REQ-T06-16's measure: agents started on a tool the routing does not name, 0.\n  - With no routing, every agent step gets the first tool.\n  - The steps the inner performer received equal the pack's steps, and the pack read again after the run equals the one before: its controls, tools, tiers and `tests_first` are unchanged (BR-F5-12).\n- **performer/test_performer.py `TestRoutedStepPerformer`:**\n  - A step with no agent kind is only passed to the inner performer, and gets no tool.\n  - With no inner performer, nothing fails.\n  - A step whose kind is routed to a tool with no adapter raises `SERoutingToolMissingError`, and the inner performer is not called.\n  - Import the stand-ins from `tests.engine.orchestrator.routing.pack...` by their full path.\n\nRules: AGENT.md \"Tests\" (one `Test<Subject>` class per file, no `__init__.py`, no async tests, no mocks). `tests/engine/orchestrator/test_tool_neutrality.py` must keep passing, so name no real tool.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.routing.performer.performer`, `class RoutedStepPerformer(StepPerformer)`, with `StepPerformer` (abstract `async def perform(self, step: WorkflowStep) -> None`) from `hscaffold.engine.orchestrator.pack.kind.performer`:\n- `def __init__(self, routing: AgentRouting, inner: Optional[StepPerformer] = None, logger: Optional[Logger] = None) -> None`\n- Attributes:\n  - `routing` (`AgentRouting`)\n  - `inner` (`Optional[StepPerformer]`)\n  - `tools` (`Dict[str, str]`): the tool of each step name performed, only for steps with an agent kind.\n  - `logger` (`Logger`)\n- `async def perform(self, step: WorkflowStep) -> None`:\n  - For a step whose `step.agent_kind` is set, it resolves `routing.adapter_for(step.agent_kind)` (which raises `SERoutingToolMissingError` before anything else is done) and records `tools[step.name] = routing.tool_for(step.agent_kind)`.\n  - Then it awaits `inner.perform(step)` when `inner` is set, passing the step unchanged.\n  - A step with no agent kind is only passed to `inner`.\n  - It never changes the step or the pack.\n- `WorkflowStep` is `hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep` (`name: str`, `kind: StepKind`, `agent_kind: Optional[AgentKind]`, ...).\n- Runs through `WorkflowPackRunFactory(pack, {kind: performer for kind in pack.kinds()}).create()` (`hscaffold.engine.orchestrator.pack.run.factory.factory`), with the pack read by `WorkflowPackFile().read(\"default\")` (`hscaffold.engine.orchestrator.pack.file.file`).\n\nIt uses `AgentRouting` of module `hscaffold.engine.orchestrator.routing.routing`:\n- `__init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`. `adapters` maps each tool name of `ai-tools` to its adapter; when it is `None`, the adapters are loaded through `lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)`, keyed by `adapter.ID`.\n- `is_routed() -> bool`\n- `tool_names() -> List[str]`\n- `default_tool() -> str`\n- `tool_for(kind: AgentKind) -> str`: the routed tool, else the first tool of `ai-tools`.\n- `routes() -> Dict[AgentKind, str]`\n- `adapter_for(kind: AgentKind) -> AiToolAdapter`\n- `default_adapter() -> AiToolAdapter`\n- `provider_for(kind: AgentKind) -> str`\n- `async check_available(kinds: Sequence[AgentKind]) -> None`\n- The lookups raise `SERoutingToolMissingError` (from `hscaffold.engine.orchestrator.routing.exception`) when `ai-tools` is empty or a tool has no adapter. `check_available` raises `SERoutingToolUnavailableError(kind, tool, cause, action)`, which has `.kind` and `.tool`.",
    "done_when": "`uv run pytest --collect-only -q tests/engine/orchestrator/routing/pack tests/engine/orchestrator/routing/performer` reports no error other than the missing `hscaffold.engine.orchestrator.routing` modules. `uv run pytest tests/convention -n 2` passes on these files. Once K07 is in, `uv run pytest tests/engine/orchestrator/routing/pack tests/engine/orchestrator/routing/performer -n 2` passes.",
    "interface": "Module `hscaffold.engine.orchestrator.routing.performer.performer`, `class RoutedStepPerformer(StepPerformer)`, with `StepPerformer` (abstract `async def perform(self, step: WorkflowStep) -> None`) from `hscaffold.engine.orchestrator.pack.kind.performer`:\n- `def __init__(self, routing: AgentRouting, inner: Optional[StepPerformer] = None, logger: Optional[Logger] = None) -> None`\n- Attributes:\n  - `routing` (`AgentRouting`)\n  - `inner` (`Optional[StepPerformer]`)\n  - `tools` (`Dict[str, str]`): the tool of each step name performed, only for steps with an agent kind.\n  - `logger` (`Logger`)\n- `async def perform(self, step: WorkflowStep) -> None`:\n  - For a step whose `step.agent_kind` is set, it resolves `routing.adapter_for(step.agent_kind)` (which raises `SERoutingToolMissingError` before anything else is done) and records `tools[step.name] = routing.tool_for(step.agent_kind)`.\n  - Then it awaits `inner.perform(step)` when `inner` is set, passing the step unchanged.\n  - A step with no agent kind is only passed to `inner`.\n  - It never changes the step or the pack.\n- `WorkflowStep` is `hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep` (`name: str`, `kind: StepKind`, `agent_kind: Optional[AgentKind]`, ...).\n- Runs through `WorkflowPackRunFactory(pack, {kind: performer for kind in pack.kinds()}).create()` (`hscaffold.engine.orchestrator.pack.run.factory.factory`), with the pack read by `WorkflowPackFile().read(\"default\")` (`hscaffold.engine.orchestrator.pack.file.file`).\n\nIt uses `AgentRouting` of module `hscaffold.engine.orchestrator.routing.routing`:\n- `__init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`. `adapters` maps each tool name of `ai-tools` to its adapter; when it is `None`, the adapters are loaded through `lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)`, keyed by `adapter.ID`.\n- `is_routed() -> bool`\n- `tool_names() -> List[str]`\n- `default_tool() -> str`\n- `tool_for(kind: AgentKind) -> str`: the routed tool, else the first tool of `ai-tools`.\n- `routes() -> Dict[AgentKind, str]`\n- `adapter_for(kind: AgentKind) -> AiToolAdapter`\n- `default_adapter() -> AiToolAdapter`\n- `provider_for(kind: AgentKind) -> str`\n- `async check_available(kinds: Sequence[AgentKind]) -> None`\n- The lookups raise `SERoutingToolMissingError` (from `hscaffold.engine.orchestrator.routing.exception`) when `ai-tools` is empty or a tool has no adapter. `check_available` raises `SERoutingToolUnavailableError(kind, tool, cause, action)`, which has `.kind` and `.tool`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the refusal of a routing that names a tool not in ai-tools",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/config/test_routing_tool.py"
    ],
    "brief": "Write `tests/core/config/test_routing_tool.py` with one class, `TestHarnessConfigFileRoutingTool`. It tests that `HarnessConfigFile` refuses an `orchestrator.routing` naming a tool that is not in `ai-tools`, and that the message names the tools that are. Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) (acceptance 2), [REQ-T01-02](docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md) (the refusal names the file, the field, the value and the values expected), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nRead `tests/core/config/test_harness_config_file.py` for how a valid `harness.yaml` is written to `tmp_path`, and use real tool ids that `AiToolConfig` accepts, such as the ids of the existing tests.\n\nCases:\n- `load` of a file whose `ai-tools` lists two tools and whose `orchestrator.routing` sends `reviewer` to a third, valid kebab-case name raises `SEOrchestratorConfigInvalidRouting`. Its `cause` starts with the path, names `orchestrator.routing` and the refused tool, and its `action` lists both tools of `ai-tools` in order.\n- The same data through `validate(data)` raises the same exception.\n- With empty `ai-tools` and a routing, the action says `none`.\n- A routing naming only tools of `ai-tools` loads, and keeps the routing.\n- A file with no `orchestrator` section, or no routing, loads exactly as before.\n- Use `pytest.mark.parametrize` for cases of one behaviour.\n\nRules: AGENT.md \"Tests\".\n\nInterface (the tests and the code meet on it): Module `hscaffold.core.config.file`, class `HarnessConfigFile` (it exists; its public signatures stay unchanged):\n- `def validate(self, data: JsonValue) -> HarnessConfig`:\n  - After `HarnessConfig.model_validate`, it checks that each tool of `config.orchestrator.routing` is an id of `config.ai_tools`.\n  - Otherwise it raises `SEOrchestratorConfigInvalidRouting`. This is the existing exception from `hscaffold.model.core.config.orchestrator.exception`, a subclass of `SEInvalidHarnessConfigException`.\n  - Its cause is `\"Invalid orchestrator.routing tool: {tool!r}.\"`.\n  - Its action is `\"Must be one of the tools of ai-tools: {names}.\"`, where `names` are the ids of `ai-tools` joined by `\", \"` in order, or `none` when `ai-tools` is empty.\n- `def load(self, path: Path) -> HarnessConfig`: unchanged. It re-raises the refusal as the same exception type, its cause prefixed with the path (and line when found): `\"{path}: Invalid orchestrator.routing tool: 'x'.\"`, its action kept.\n- New private sync helper, under \"Internal Helpers Methods\": `def _check_routing(self, config: HarnessConfig) -> None`. It raises `SEOrchestratorConfigInvalidRouting` and logs at ERROR before the raise.\n- A configuration with no `orchestrator` section, or no routing, is validated exactly as before.",
    "done_when": "`uv run pytest --collect-only -q tests/core/config/test_routing_tool.py` collects every test. `uv run pytest tests/convention -n 2` passes on it. Once K08 is in, `uv run pytest tests/core/config -n 2` passes.",
    "interface": "Module `hscaffold.core.config.file`, class `HarnessConfigFile` (it exists; its public signatures stay unchanged):\n- `def validate(self, data: JsonValue) -> HarnessConfig`:\n  - After `HarnessConfig.model_validate`, it checks that each tool of `config.orchestrator.routing` is an id of `config.ai_tools`.\n  - Otherwise it raises `SEOrchestratorConfigInvalidRouting`. This is the existing exception from `hscaffold.model.core.config.orchestrator.exception`, a subclass of `SEInvalidHarnessConfigException`.\n  - Its cause is `\"Invalid orchestrator.routing tool: {tool!r}.\"`.\n  - Its action is `\"Must be one of the tools of ai-tools: {names}.\"`, where `names` are the ids of `ai-tools` joined by `\", \"` in order, or `none` when `ai-tools` is empty.\n- `def load(self, path: Path) -> HarnessConfig`: unchanged. It re-raises the refusal as the same exception type, its cause prefixed with the path (and line when found): `\"{path}: Invalid orchestrator.routing tool: 'x'.\"`, its action kept.\n- New private sync helper, under \"Internal Helpers Methods\": `def _check_routing(self, config: HarnessConfig) -> None`. It raises `SEOrchestratorConfigInvalidRouting` and logs at ERROR before the raise.\n- A configuration with no `orchestrator` section, or no routing, is validated exactly as before.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the tool each journal task last started on",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/orchestrator/run/journal/task/test_tool.py",
      "tests/engine/orchestrator/run/journal/test_tool.py"
    ],
    "brief": "Write the tests of the journal recording the tool of each step (task). Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) (acceptance 4: \"the journal records the tool of each step\"; this ticket records the tool only, T5.25 the rest), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- **`tests/model/engine/orchestrator/run/journal/task/test_tool.py`, `TestJournalTaskTool`:**\n  - The `tool` field defaults to `None`, and is left out of `model_dump(by_alias=True, exclude_none=True)`.\n  - A valid kebab-case name is stripped and kept, and round-trips under the key `tool`.\n  - `None` stays `None`.\n  - The bad values (`\"\"`, `\"Bad_Tool\"`, `3`, `True`, a list) raise `SEJournalTaskInvalidTool`, imported from `hscaffold.model.engine.orchestrator.run.journal.task.exception`.\n  - Read the existing `test_task.py` beside it for how a valid task is built.\n- **`tests/engine/orchestrator/run/journal/test_tool.py`, `TestJournalRecorderTool`:**\n  - With a real `JournalRecorder` on a `tmp_path` git folder (read `test_recorder.py` beside it), `task_started(\"K01\", \"second-tool\")` records `tool == \"second-tool\"`, and `task_ended` and `task_integrated` keep it.\n  - `task_started(\"K01\")` leaves no `tool` key in `state.json`, whose text is byte for byte what a run without tools writes.\n  - A restart with another tool records the new one.\n  - A bad tool raises `SEJournalTransitionRefused`.\n\nRules: AGENT.md \"Tests\".\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.task.task`, `class JournalTask(BaseModel)` (it exists, with `model_config` unchanged):\n- New ClassVar: `TOOL_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"`\n- New field: `tool: Optional[str] = Field(default=None, description=\"The AI coding tool the task last started on.\")`, under the key `tool`.\n- `@field_validator(\"tool\", mode=\"before\") def validate_tool(cls, value: JsonValue) -> Optional[str]`:\n  - `None` stays `None`.\n  - A string is stripped and must fullmatch `TOOL_PATTERN`.\n  - Anything else (an empty string, a bool, a number, a list, a non-kebab name) raises `SEJournalTaskInvalidTool(f\"Invalid tool: {value!r}.\", \"Must be the kebab-case name of a tool of ai-tools.\")`.\n\nNew exception `SEJournalTaskInvalidTool(SEInvalidJournalTaskException)`:\n- Defined in `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`, sorted among the others.\n- Re-exported by `hscaffold.model.engine.orchestrator.run.journal.task.exception` in its sorted `__all__`.\n\nModule `hscaffold.engine.orchestrator.run.journal.journal`, `class JournalRecorder` (it exists):\n- `def task_started(self, task_id: str, tool: Optional[str] = None) -> RunJournal`: records the start as before, and the tool. `None` writes no `tool` key.\n- `def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str] = None) -> RunJournal`: the signature is unchanged; it keeps the tool of the start.\n- `def task_integrated(self, task_id: str) -> RunJournal`: the signature is unchanged; it keeps the tool.\n- The private `_build_task` gains `tool: Optional[str] = None` after `handoff`.\n- A tool the model refuses raises `SEJournalTransitionRefused` (from `hscaffold.engine.orchestrator.run.journal.exception`), as any refused task does. Every other raise is as before.\n- The `state.json` of a run that records no tool is byte for byte what it was.",
    "done_when": "`uv run pytest --collect-only -q tests/model/engine/orchestrator/run/journal/task/test_tool.py tests/engine/orchestrator/run/journal/test_tool.py` collects every test, or fails only on the missing `SEJournalTaskInvalidTool` name. `uv run pytest tests/convention -n 2` passes on them. Once K09 and K10 are in, `uv run pytest tests/model/engine/orchestrator/run/journal tests/engine/orchestrator/run/journal -n 2` passes.",
    "interface": "Module `hscaffold.model.engine.orchestrator.run.journal.task.task`, `class JournalTask(BaseModel)` (it exists, with `model_config` unchanged):\n- New ClassVar: `TOOL_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"`\n- New field: `tool: Optional[str] = Field(default=None, description=\"The AI coding tool the task last started on.\")`, under the key `tool`.\n- `@field_validator(\"tool\", mode=\"before\") def validate_tool(cls, value: JsonValue) -> Optional[str]`:\n  - `None` stays `None`.\n  - A string is stripped and must fullmatch `TOOL_PATTERN`.\n  - Anything else (an empty string, a bool, a number, a list, a non-kebab name) raises `SEJournalTaskInvalidTool(f\"Invalid tool: {value!r}.\", \"Must be the kebab-case name of a tool of ai-tools.\")`.\n\nNew exception `SEJournalTaskInvalidTool(SEInvalidJournalTaskException)`:\n- Defined in `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`, sorted among the others.\n- Re-exported by `hscaffold.model.engine.orchestrator.run.journal.task.exception` in its sorted `__all__`.\n\nModule `hscaffold.engine.orchestrator.run.journal.journal`, `class JournalRecorder` (it exists):\n- `def task_started(self, task_id: str, tool: Optional[str] = None) -> RunJournal`: records the start as before, and the tool. `None` writes no `tool` key.\n- `def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str] = None) -> RunJournal`: the signature is unchanged; it keeps the tool of the start.\n- `def task_integrated(self, task_id: str) -> RunJournal`: the signature is unchanged; it keeps the tool.\n- The private `_build_task` gains `tool: Optional[str] = None` after `handoff`.\n- A tool the model refuses raises `SEJournalTransitionRefused` (from `hscaffold.engine.orchestrator.run.journal.exception`), as any refused task does. Every other raise is as before.\n- The `state.json` of a run that records no tool is byte for byte what it was.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the ticket run routed across two tools",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/tool/first.py",
      "tests/module/ticket/run/tool/second.py",
      "tests/module/ticket/run/run/test_routing.py",
      "tests/module/ticket/run/wave/test_routing.py",
      "tests/module/ticket/run/factory/test_routing.py",
      "tests/module/ticket/review/fix/test_routing.py"
    ],
    "brief": "Write the tests of a ticket run whose agents are routed to several tools. Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-12](docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [I-T06-01](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md) (`SEAgentUnavailable` names a missing tool and the fix), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nStand-ins: two stand-in AI tool adapters, one class per file: `tests/module/ticket/run/tool/first.py` (`StandInFirstTool`, ID `first-tool`) and `tool/second.py` (`StandInSecondTool`, ID `second-tool`). Each answers a done structured result, and records the task ids and tiers it ran so a test can tell which tool served which agent. Model them on the adapters the existing tests of `tests/module/ticket/run/` use. Reuse `tests/module/ticket/run/helpers.py` (`a_config`, `a_ready_repository`, `a_ticket_run`...) by its full path without changing it. Build an `AgentRouting(config, adapters={...})` with the two stand-ins.\n\nCases:\n- **run/test_routing.py `TestTicketRunRouting`:**\n  - Acceptance 1: with a routing that sends `reviewer` to the second tool, a ticket run makes the reviewer run on the second tool and every worker on the first, each on its kind's tier (BR-F5-10).\n  - Acceptance 4: a routed tool that is not installed makes `initialize` raise `SERoutingToolUnavailableError` with `kind == \"reviewer\"` and `tool == \"second-tool\"`, as an error and not a crash: no worktree is created and no agent starts.\n  - Acceptances 3 and 8: with `adapter=` and no routing, every agent runs on that adapter as before, and the journal holds no `tool` key.\n- **wave/test_routing.py `TestTicketWaveRouting`:** each task's worker runs on `routing.adapter_for(AgentKind(task.agent))`, and the journal records `routing.tool_for(kind)` as the task's `tool`. Read `test_wave.py` beside it.\n- **factory/test_routing.py `TestTicketRunFactoryRouting`:** `TicketRunFactory(..., routing=r).create().routing is r`, and the default is `None`.\n- **review/fix/test_routing.py `TestReviewFixRoundRouting`:** with routing, each fixer runs on the adapter of its task's kind. Read `test_fix.py` beside it.\n\nRules: AGENT.md \"Tests\" (one `Test<Subject>` class per file, no `__init__.py`, coroutines through `asyncio.run`, no mocks). **Do not change any existing test**: they must pass unchanged (acceptances 3 and 8).\n\nInterface (the tests and the code meet on it): `hscaffold.module.ticket.run.run.TicketRun(AsyncRunnable)`:\n- `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`\n- New attribute: `routing` (`Optional[AgentRouting]`).\n- `async def initialize(self) -> None`:\n  - When `routing` and `adapter` are both `None`, it builds `AgentRouting(flow.harness())`.\n  - The run gate gets `adapter`, else `routing.default_adapter()`.\n  - After the gate, when `routing` is set, it awaits `routing.check_available(kinds)`, with the kinds of the plan tasks (`AgentKind(task.agent)`), `AgentKind.INTEGRATOR` and `AgentKind.REVIEWER`.\n  - It raises `SERoutingToolUnavailableError` (with `.kind` and `.tool`) before any worktree is created or agent started, and every error it raised before.\n- `async def run(self) -> None`:\n  - With `routing`: each worker runs on `routing.adapter_for(AgentKind(task.agent))`, the integration on `routing.adapter_for(AgentKind.INTEGRATOR)`, the reviewer's `TicketAgent` on `routing.adapter_for(AgentKind.REVIEWER)`, and each fixer on the adapter of its task's kind.\n  - Without `routing`: every agent runs on `adapter`, as today.\n\n`hscaffold.module.ticket.run.factory.factory.TicketRunFactory(RunnableFactory[TicketRun])`:\n- `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`\n- New attribute: `routing`. `create()` passes it to `TicketRun`.\n\n`hscaffold.module.ticket.run.wave.wave.TicketWave`:\n- `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`\n- New attribute: `routing`.\n- With `routing`, each worker runs on `routing.adapter_for(AgentKind(task.agent))`, and the start is recorded with `recorder.task_started(task.id, routing.tool_for(kind))`.\n- Without `routing`, it uses `adapter` and calls `recorder.task_started(task.id)`, as today.\n\n`hscaffold.module.ticket.review.fix.fix.ReviewFixRound`:\n- `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, load: TicketTestLoad, integration: TicketIntegration, done: Optional[DoneCheck] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`\n- Each fixer runs on `routing.adapter_for(AgentKind(task.agent))` when `routing` is set, else on `adapter`.\n\nJournal: `JournalRecorder.task_started(self, task_id: str, tool: Optional[str] = None) -> RunJournal`, and `JournalTask.tool: Optional[str]` (key `tool`, left out when `None`).\n\n`AgentRouting` of module `hscaffold.engine.orchestrator.routing.routing`:\n- `__init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`. `adapters` maps each tool name of `ai-tools` to its adapter, loaded through the lookup when `None`.\n- `is_routed() -> bool`\n- `tool_names() -> List[str]`\n- `default_tool() -> str`\n- `tool_for(kind: AgentKind) -> str`: the routed tool, else the first tool of `ai-tools`.\n- `routes() -> Dict[AgentKind, str]`\n- `adapter_for(kind: AgentKind) -> AiToolAdapter`\n- `default_adapter() -> AiToolAdapter`\n- `provider_for(kind: AgentKind) -> str`\n- `async check_available(kinds: Sequence[AgentKind]) -> None`\n\nErrors, from `hscaffold.engine.orchestrator.routing.exception`:\n- `SERoutingError(SEError)`\n- `SERoutingToolMissingError(SERoutingError)`\n- `SERoutingToolUnavailableError(SERoutingError)`, with `__init__(self, kind: str, tool: str, cause: str, action: str)` and the attributes `kind` and `tool`.",
    "done_when": "`uv run pytest --collect-only -q tests/module/ticket/run/run/test_routing.py tests/module/ticket/run/wave/test_routing.py tests/module/ticket/run/factory/test_routing.py tests/module/ticket/review/fix/test_routing.py` reports no error other than the missing `hscaffold.engine.orchestrator.routing` modules. `uv run pytest tests/convention -n 2` passes on these files. Once K11 is in, `uv run pytest tests/module/ticket -n 2` passes.",
    "interface": "`hscaffold.module.ticket.run.run.TicketRun(AsyncRunnable)`:\n- `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`\n- New attribute: `routing` (`Optional[AgentRouting]`).\n- `async def initialize(self) -> None`:\n  - When `routing` and `adapter` are both `None`, it builds `AgentRouting(flow.harness())`.\n  - The run gate gets `adapter`, else `routing.default_adapter()`.\n  - After the gate, when `routing` is set, it awaits `routing.check_available(kinds)`, with the kinds of the plan tasks (`AgentKind(task.agent)`), `AgentKind.INTEGRATOR` and `AgentKind.REVIEWER`.\n  - It raises `SERoutingToolUnavailableError` (with `.kind` and `.tool`) before any worktree is created or agent started, and every error it raised before.\n- `async def run(self) -> None`:\n  - With `routing`: each worker runs on `routing.adapter_for(AgentKind(task.agent))`, the integration on `routing.adapter_for(AgentKind.INTEGRATOR)`, the reviewer's `TicketAgent` on `routing.adapter_for(AgentKind.REVIEWER)`, and each fixer on the adapter of its task's kind.\n  - Without `routing`: every agent runs on `adapter`, as today.\n\n`hscaffold.module.ticket.run.factory.factory.TicketRunFactory(RunnableFactory[TicketRun])`:\n- `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`\n- New attribute: `routing`. `create()` passes it to `TicketRun`.\n\n`hscaffold.module.ticket.run.wave.wave.TicketWave`:\n- `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`\n- New attribute: `routing`.\n- With `routing`, each worker runs on `routing.adapter_for(AgentKind(task.agent))`, and the start is recorded with `recorder.task_started(task.id, routing.tool_for(kind))`.\n- Without `routing`, it uses `adapter` and calls `recorder.task_started(task.id)`, as today.\n\n`hscaffold.module.ticket.review.fix.fix.ReviewFixRound`:\n- `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, load: TicketTestLoad, integration: TicketIntegration, done: Optional[DoneCheck] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`\n- Each fixer runs on `routing.adapter_for(AgentKind(task.agent))` when `routing` is set, else on `adapter`.\n\nJournal: `JournalRecorder.task_started(self, task_id: str, tool: Optional[str] = None) -> RunJournal`, and `JournalTask.tool: Optional[str]` (key `tool`, left out when `None`).\n\n`AgentRouting` of module `hscaffold.engine.orchestrator.routing.routing`:\n- `__init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`. `adapters` maps each tool name of `ai-tools` to its adapter, loaded through the lookup when `None`.\n- `is_routed() -> bool`\n- `tool_names() -> List[str]`\n- `default_tool() -> str`\n- `tool_for(kind: AgentKind) -> str`: the routed tool, else the first tool of `ai-tools`.\n- `routes() -> Dict[AgentKind, str]`\n- `adapter_for(kind: AgentKind) -> AiToolAdapter`\n- `default_adapter() -> AiToolAdapter`\n- `provider_for(kind: AgentKind) -> str`\n- `async check_available(kinds: Sequence[AgentKind]) -> None`\n\nErrors, from `hscaffold.engine.orchestrator.routing.exception`:\n- `SERoutingError(SEError)`\n- `SERoutingToolMissingError(SERoutingError)`\n- `SERoutingToolUnavailableError(SERoutingError)`, with `__init__(self, kind: str, tool: str, cause: str, action: str)` and the attributes `kind` and `tool`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "AgentRouting and its errors in engine/orchestrator/routing",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/routing/__init__.py",
      "src/hscaffold/engine/orchestrator/routing/routing.py",
      "src/hscaffold/engine/orchestrator/routing/exception/__init__.py",
      "src/hscaffold/engine/orchestrator/routing/exception/routing_errors.py"
    ],
    "brief": "Create the engine package `src/hscaffold/engine/orchestrator/routing/`, which maps each agent kind of a run to one tool of `ai-tools` through `orchestrator.routing`. The default is every kind on the first tool, as today. Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md), [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) (`provider_for` gives the provider whose budget the credit check keeps), [REQ-T05-10](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-12](docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) (the routing never changes a control), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D43](docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [I-T06-01](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md).\n\nWrite it to every rule of AGENT.md:\n- One class per file, Google docstrings with `Attributes:`, `Args:`, `Returns:` and `Raises:`.\n- Banners, with async after sync.\n- The logger as the last argument, stored by the class.\n- `ERROR` logged before each raise, and a log in every function of several statements.\n- No `|` unions, `List` and `Dict` from `typing`, messages one sentence per line.\n- Layers: engine imports only engine, extension, core and model.\n\nThe error family's file holds the base first. `exception/__init__.py` re-exports the three names in a sorted `__all__`. Never name a real AI tool, provider or model in the code: `tests/engine/orchestrator/test_tool_neutrality.py` must pass. Load the adapters lazily, never in the constructor.\n\nInterface (the tests and the code meet on it): Package `hscaffold.engine.orchestrator.routing.exception`: its `__init__.py` re-exports, in a sorted `__all__`, `SERoutingError`, `SERoutingToolMissingError` and `SERoutingToolUnavailableError`, all defined in `hscaffold.engine.orchestrator.routing.exception.routing_errors`:\n- `class SERoutingError(SEError)`, with `SEError` from `hscaffold.core.exception`; it inherits `__init__(self, cause: str, action: str)`.\n- `class SERoutingToolMissingError(SERoutingError)`: raised when `ai-tools` lists no tool, or the tool a kind is routed to has no adapter.\n- `class SERoutingToolUnavailableError(SERoutingError)`:\n  - `def __init__(self, kind: str, tool: str, cause: str, action: str) -> None` sets `self.kind` (the agent kind value, stripped) and `self.tool` (the tool name, stripped), then calls `super().__init__(cause, action)`.\n  - The cause names the kind and the tool: \"The {kind} agent is routed to {tool}, which is not installed.\", or \"..., which has no headless mode.\"\n  - The action: \"Install {tool}, or route {kind} to another tool of ai-tools in orchestrator.routing.\"\n\nModule `hscaffold.engine.orchestrator.routing.routing`, `class AgentRouting` (no base class, no runnable):\n- `def __init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`\n  - `config` is the validated `harness.yaml`.\n  - `adapters` maps each tool name of `ai-tools` to its adapter. When it is `None`, the adapters are loaded on first use with `lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)`, keyed by `adapter.ID`.\n  - `lookup` is a new `AdapterLookup()` when `None`.\n  - Attributes: `config` (`HarnessConfig`), `adapters` (`Optional[Dict[str, AiToolAdapter]]`), `lookup` (`AdapterLookup`), `logger` (`Logger`).\n- `def is_routed(self) -> bool`: True when `config.orchestrator` is set and its `routing` is a non-empty mapping.\n- `def tool_names(self) -> List[str]`: the ids of `config.ai_tools` (`tool.id.value`), in order.\n- `def default_tool(self) -> str`: the first tool of `ai-tools`. Raises `SERoutingToolMissingError` when `ai-tools` is empty.\n- `def tool_for(self, kind: AgentKind) -> str`: `config.orchestrator.routing[kind.value]` when present, else `default_tool()`. Raises `SERoutingToolMissingError`.\n- `def routes(self) -> Dict[AgentKind, str]`: `tool_for` of every `AgentKind` member.\n- `def adapter_for(self, kind: AgentKind) -> AiToolAdapter`: the adapter of `tool_for(kind)`. Raises `SERoutingToolMissingError` when that tool has no adapter.\n- `def default_adapter(self) -> AiToolAdapter`: the adapter of `default_tool()`. Raises `SERoutingToolMissingError`.\n- `def provider_for(self, kind: AgentKind) -> str`: `adapter_for(kind).CATALOG_PROVIDER` when it is set, else `adapter_for(kind).ID`. This is the provider id the credit check meters.\n- `async def check_available(self, kinds: Sequence[AgentKind]) -> None`:\n  - Awaits `adapter.check_available()` once per distinct tool of the kinds, in order.\n  - Raises `SERoutingToolUnavailableError(kind.value, tool, cause, action)` for the first kind whose tool's `ToolAvailability.installed` or `.headless` is False.\n  - Raises `SERoutingToolMissingError` when a tool has no adapter.\n- It never changes the config, a pack or a request (BR-F5-12).\n\nImports:\n- `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`\n- `AiToolAdapter`: `hscaffold.extension.adapter.ai.tool.AiToolAdapter`\n- `AdapterLookup`: `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`\n- `AiToolScope`: `hscaffold.model.core.config.ai.tool.enums.AiToolScope`\n- `HarnessConfig`: `hscaffold.model.core.config.harness.config.config.HarnessConfig`",
    "done_when": "`uv run pytest tests/engine/orchestrator/routing/test_routing.py tests/engine/orchestrator/routing/test_available.py tests/engine/orchestrator/routing/test_credit.py tests/engine/orchestrator/routing/exception tests/engine/orchestrator/test_tool_neutrality.py -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/engine/orchestrator/routing` and `uv run mypy src/hscaffold/engine/orchestrator/routing` print no error.",
    "interface": "Package `hscaffold.engine.orchestrator.routing.exception`: its `__init__.py` re-exports, in a sorted `__all__`, `SERoutingError`, `SERoutingToolMissingError` and `SERoutingToolUnavailableError`, all defined in `hscaffold.engine.orchestrator.routing.exception.routing_errors`:\n- `class SERoutingError(SEError)`, with `SEError` from `hscaffold.core.exception`; it inherits `__init__(self, cause: str, action: str)`.\n- `class SERoutingToolMissingError(SERoutingError)`: raised when `ai-tools` lists no tool, or the tool a kind is routed to has no adapter.\n- `class SERoutingToolUnavailableError(SERoutingError)`:\n  - `def __init__(self, kind: str, tool: str, cause: str, action: str) -> None` sets `self.kind` (the agent kind value, stripped) and `self.tool` (the tool name, stripped), then calls `super().__init__(cause, action)`.\n  - The cause names the kind and the tool: \"The {kind} agent is routed to {tool}, which is not installed.\", or \"..., which has no headless mode.\"\n  - The action: \"Install {tool}, or route {kind} to another tool of ai-tools in orchestrator.routing.\"\n\nModule `hscaffold.engine.orchestrator.routing.routing`, `class AgentRouting` (no base class, no runnable):\n- `def __init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`\n  - `config` is the validated `harness.yaml`.\n  - `adapters` maps each tool name of `ai-tools` to its adapter. When it is `None`, the adapters are loaded on first use with `lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)`, keyed by `adapter.ID`.\n  - `lookup` is a new `AdapterLookup()` when `None`.\n  - Attributes: `config` (`HarnessConfig`), `adapters` (`Optional[Dict[str, AiToolAdapter]]`), `lookup` (`AdapterLookup`), `logger` (`Logger`).\n- `def is_routed(self) -> bool`: True when `config.orchestrator` is set and its `routing` is a non-empty mapping.\n- `def tool_names(self) -> List[str]`: the ids of `config.ai_tools` (`tool.id.value`), in order.\n- `def default_tool(self) -> str`: the first tool of `ai-tools`. Raises `SERoutingToolMissingError` when `ai-tools` is empty.\n- `def tool_for(self, kind: AgentKind) -> str`: `config.orchestrator.routing[kind.value]` when present, else `default_tool()`. Raises `SERoutingToolMissingError`.\n- `def routes(self) -> Dict[AgentKind, str]`: `tool_for` of every `AgentKind` member.\n- `def adapter_for(self, kind: AgentKind) -> AiToolAdapter`: the adapter of `tool_for(kind)`. Raises `SERoutingToolMissingError` when that tool has no adapter.\n- `def default_adapter(self) -> AiToolAdapter`: the adapter of `default_tool()`. Raises `SERoutingToolMissingError`.\n- `def provider_for(self, kind: AgentKind) -> str`: `adapter_for(kind).CATALOG_PROVIDER` when it is set, else `adapter_for(kind).ID`. This is the provider id the credit check meters.\n- `async def check_available(self, kinds: Sequence[AgentKind]) -> None`:\n  - Awaits `adapter.check_available()` once per distinct tool of the kinds, in order.\n  - Raises `SERoutingToolUnavailableError(kind.value, tool, cause, action)` for the first kind whose tool's `ToolAvailability.installed` or `.headless` is False.\n  - Raises `SERoutingToolMissingError` when a tool has no adapter.\n- It never changes the config, a pack or a request (BR-F5-12).\n\nImports:\n- `AgentKind`: `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`\n- `AiToolAdapter`: `hscaffold.extension.adapter.ai.tool.AiToolAdapter`\n- `AdapterLookup`: `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`\n- `AiToolScope`: `hscaffold.model.core.config.ai.tool.enums.AiToolScope`\n- `HarnessConfig`: `hscaffold.model.core.config.harness.config.config.HarnessConfig`",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "harness.yaml refuses a routing to a tool not in ai-tools",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/core/config/file.py"
    ],
    "brief": "In `src/hscaffold/core/config/file.py`, make `HarnessConfigFile.validate` check, after `HarnessConfig.model_validate`, that each tool of `orchestrator.routing` is an id of `ai-tools`. A tool that is not is refused with the existing `SEOrchestratorConfigInvalidRouting`, its action naming the tools that are. `load` already re-raises it with the path, so the refusal names the file, the field, the value and the values expected. Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) (acceptance 2), [REQ-T01-02](docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n**Do not change `src/hscaffold/model/core/config/`**: `harness/config/config.py` and its README are held by T6.02, so the check lives in the file class, which reads and validates `harness.yaml`. Import the exception from `hscaffold.model.core.config.orchestrator.exception`. Log at ERROR before the raise, without the value (only the field). Write the message one sentence per line, the first ending with `# noqa: E501` (AGENT.md \"Messages\"). Add the helper under \"Internal Helpers Methods\", with a full docstring, and update the `Raises:` of `validate` and `load`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.core.config.file`, class `HarnessConfigFile` (it exists; its public signatures stay unchanged):\n- `def validate(self, data: JsonValue) -> HarnessConfig`:\n  - After `HarnessConfig.model_validate`, it checks that each tool of `config.orchestrator.routing` is an id of `config.ai_tools`.\n  - Otherwise it raises `SEOrchestratorConfigInvalidRouting`. This is the existing exception from `hscaffold.model.core.config.orchestrator.exception`, a subclass of `SEInvalidHarnessConfigException`.\n  - Its cause is `\"Invalid orchestrator.routing tool: {tool!r}.\"`.\n  - Its action is `\"Must be one of the tools of ai-tools: {names}.\"`, where `names` are the ids of `ai-tools` joined by `\", \"` in order, or `none` when `ai-tools` is empty.\n- `def load(self, path: Path) -> HarnessConfig`: unchanged. It re-raises the refusal as the same exception type, its cause prefixed with the path (and line when found): `\"{path}: Invalid orchestrator.routing tool: 'x'.\"`, its action kept.\n- New private sync helper, under \"Internal Helpers Methods\": `def _check_routing(self, config: HarnessConfig) -> None`. It raises `SEOrchestratorConfigInvalidRouting` and logs at ERROR before the raise.\n- A configuration with no `orchestrator` section, or no routing, is validated exactly as before.",
    "done_when": "`uv run pytest tests/core/config -n 2` passes, and so does every existing test of `tests/core`, `tests/model/core/config` and `tests/module/setup` that loads `harness.yaml` (`uv run pytest tests/core tests/model/core -n 2`). `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/core/config/file.py` and `uv run mypy src/hscaffold/core/config/file.py` print no error.",
    "interface": "Module `hscaffold.core.config.file`, class `HarnessConfigFile` (it exists; its public signatures stay unchanged):\n- `def validate(self, data: JsonValue) -> HarnessConfig`:\n  - After `HarnessConfig.model_validate`, it checks that each tool of `config.orchestrator.routing` is an id of `config.ai_tools`.\n  - Otherwise it raises `SEOrchestratorConfigInvalidRouting`. This is the existing exception from `hscaffold.model.core.config.orchestrator.exception`, a subclass of `SEInvalidHarnessConfigException`.\n  - Its cause is `\"Invalid orchestrator.routing tool: {tool!r}.\"`.\n  - Its action is `\"Must be one of the tools of ai-tools: {names}.\"`, where `names` are the ids of `ai-tools` joined by `\", \"` in order, or `none` when `ai-tools` is empty.\n- `def load(self, path: Path) -> HarnessConfig`: unchanged. It re-raises the refusal as the same exception type, its cause prefixed with the path (and line when found): `\"{path}: Invalid orchestrator.routing tool: 'x'.\"`, its action kept.\n- New private sync helper, under \"Internal Helpers Methods\": `def _check_routing(self, config: HarnessConfig) -> None`. It raises `SEOrchestratorConfigInvalidRouting` and logs at ERROR before the raise.\n- A configuration with no `orchestrator` section, or no routing, is validated exactly as before.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "JournalTask records the tool a task last started on",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/run/journal/task/task.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py"
    ],
    "brief": "Add the optional `tool` field to the `JournalTask` model, with its validator and its exception `SEJournalTaskInvalidTool`, so that the journal records the tool of each step. Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) (acceptance 4; the tool only, the rest of REQ-T06-18 being T5.25's), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) (a journal without tools is unchanged).\n\nModel rules (AGENT.md \"Pydantic models\", D37):\n- `Field(description=...)`, and a `validate_tool` before-validator that raises its own exception.\n- Reject bools and non-strings, strip strings, refuse empty ones.\n- Import only `hscaffold.model` and `hscaffold.core.exception`, and never log.\n- List the new ClassVar and field under `Attributes:`.\n\nAdd the exception to `journal_task_exceptions.py`, after the base, sorted by name. Re-export it from `exception/__init__.py` in the sorted `__all__`. Keep `model_config` as it is.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.task.task`, `class JournalTask(BaseModel)` (it exists, with `model_config` unchanged):\n- New ClassVar: `TOOL_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"`\n- New field: `tool: Optional[str] = Field(default=None, description=\"The AI coding tool the task last started on.\")`, under the key `tool`.\n- `@field_validator(\"tool\", mode=\"before\") def validate_tool(cls, value: JsonValue) -> Optional[str]`:\n  - `None` stays `None`.\n  - A string is stripped and must fullmatch `TOOL_PATTERN`.\n  - Anything else (an empty string, a bool, a number, a list, a non-kebab name) raises `SEJournalTaskInvalidTool(f\"Invalid tool: {value!r}.\", \"Must be the kebab-case name of a tool of ai-tools.\")`.\n\nNew exception `SEJournalTaskInvalidTool(SEInvalidJournalTaskException)`:\n- Defined in `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`, sorted among the others.\n- Re-exported by `hscaffold.model.engine.orchestrator.run.journal.task.exception` in its sorted `__all__`.\n\nModule `hscaffold.engine.orchestrator.run.journal.journal`, `class JournalRecorder` (it exists):\n- `def task_started(self, task_id: str, tool: Optional[str] = None) -> RunJournal`: records the start as before, and the tool. `None` writes no `tool` key.\n- `def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str] = None) -> RunJournal`: the signature is unchanged; it keeps the tool of the start.\n- `def task_integrated(self, task_id: str) -> RunJournal`: the signature is unchanged; it keeps the tool.\n- The private `_build_task` gains `tool: Optional[str] = None` after `handoff`.\n- A tool the model refuses raises `SEJournalTransitionRefused` (from `hscaffold.engine.orchestrator.run.journal.exception`), as any refused task does. Every other raise is as before.\n- The `state.json` of a run that records no tool is byte for byte what it was.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/run/journal -n 2` passes, the existing `test_task.py` unchanged. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/engine/orchestrator/run/journal` and `uv run mypy src/hscaffold/model/engine/orchestrator/run/journal` print no error.",
    "interface": "Module `hscaffold.model.engine.orchestrator.run.journal.task.task`, `class JournalTask(BaseModel)` (it exists, with `model_config` unchanged):\n- New ClassVar: `TOOL_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"`\n- New field: `tool: Optional[str] = Field(default=None, description=\"The AI coding tool the task last started on.\")`, under the key `tool`.\n- `@field_validator(\"tool\", mode=\"before\") def validate_tool(cls, value: JsonValue) -> Optional[str]`:\n  - `None` stays `None`.\n  - A string is stripped and must fullmatch `TOOL_PATTERN`.\n  - Anything else (an empty string, a bool, a number, a list, a non-kebab name) raises `SEJournalTaskInvalidTool(f\"Invalid tool: {value!r}.\", \"Must be the kebab-case name of a tool of ai-tools.\")`.\n\nNew exception `SEJournalTaskInvalidTool(SEInvalidJournalTaskException)`:\n- Defined in `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`, sorted among the others.\n- Re-exported by `hscaffold.model.engine.orchestrator.run.journal.task.exception` in its sorted `__all__`.\n\nModule `hscaffold.engine.orchestrator.run.journal.journal`, `class JournalRecorder` (it exists):\n- `def task_started(self, task_id: str, tool: Optional[str] = None) -> RunJournal`: records the start as before, and the tool. `None` writes no `tool` key.\n- `def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str] = None) -> RunJournal`: the signature is unchanged; it keeps the tool of the start.\n- `def task_integrated(self, task_id: str) -> RunJournal`: the signature is unchanged; it keeps the tool.\n- The private `_build_task` gains `tool: Optional[str] = None` after `handoff`.\n- A tool the model refuses raises `SEJournalTransitionRefused` (from `hscaffold.engine.orchestrator.run.journal.exception`), as any refused task does. Every other raise is as before.\n- The `state.json` of a run that records no tool is byte for byte what it was.",
    "wave": 2
  },
  {
    "id": "K07",
    "title": "RoutedStepPerformer: workflow pack steps run through the routing",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K06"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/routing/performer/__init__.py",
      "src/hscaffold/engine/orchestrator/routing/performer/performer.py"
    ],
    "brief": "Create `RoutedStepPerformer` in `src/hscaffold/engine/orchestrator/routing/performer/performer.py`. It is a `StepPerformer` (T5.15) that resolves the routed tool of each agent step of a workflow pack, records the tool of each step, and hands the step on, unchanged, to an inner performer. With it, the `default` pack runs routed across several tools. Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) (acceptance 4 and the measure \"agents started on a tool the routing does not name: 0\"), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-12](docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) (never change a step or a control), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D43](docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md).\n\nRead `src/hscaffold/engine/orchestrator/pack/kind/performer.py` for the base and its constructor, and `routing/routing.py` (K06). Resolve the adapter before recording, so a missing adapter raises `SERoutingToolMissingError` before the inner performer runs. Log the step name, the kind and the tool at INFO, never a prompt. Write it to every rule of AGENT.md: the docstrings, the banners with `perform` under \"Publicly Exposed Methods\", the logger argument, and no `|` unions.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.routing.performer.performer`, `class RoutedStepPerformer(StepPerformer)`, with `StepPerformer` (abstract `async def perform(self, step: WorkflowStep) -> None`) from `hscaffold.engine.orchestrator.pack.kind.performer`:\n- `def __init__(self, routing: AgentRouting, inner: Optional[StepPerformer] = None, logger: Optional[Logger] = None) -> None`\n- Attributes:\n  - `routing` (`AgentRouting`)\n  - `inner` (`Optional[StepPerformer]`)\n  - `tools` (`Dict[str, str]`): the tool of each step name performed, only for steps with an agent kind.\n  - `logger` (`Logger`)\n- `async def perform(self, step: WorkflowStep) -> None`:\n  - For a step whose `step.agent_kind` is set, it resolves `routing.adapter_for(step.agent_kind)` (which raises `SERoutingToolMissingError` before anything else is done) and records `tools[step.name] = routing.tool_for(step.agent_kind)`.\n  - Then it awaits `inner.perform(step)` when `inner` is set, passing the step unchanged.\n  - A step with no agent kind is only passed to `inner`.\n  - It never changes the step or the pack.\n- `WorkflowStep` is `hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep` (`name: str`, `kind: StepKind`, `agent_kind: Optional[AgentKind]`, ...).\n- Runs through `WorkflowPackRunFactory(pack, {kind: performer for kind in pack.kinds()}).create()` (`hscaffold.engine.orchestrator.pack.run.factory.factory`), with the pack read by `WorkflowPackFile().read(\"default\")` (`hscaffold.engine.orchestrator.pack.file.file`).\n\nIt uses `AgentRouting` of module `hscaffold.engine.orchestrator.routing.routing`:\n- `__init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`. `adapters` maps each tool name of `ai-tools` to its adapter; when it is `None`, the adapters are loaded through `lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)`, keyed by `adapter.ID`.\n- `is_routed() -> bool`\n- `tool_names() -> List[str]`\n- `default_tool() -> str`\n- `tool_for(kind: AgentKind) -> str`: the routed tool, else the first tool of `ai-tools`.\n- `routes() -> Dict[AgentKind, str]`\n- `adapter_for(kind: AgentKind) -> AiToolAdapter`\n- `default_adapter() -> AiToolAdapter`\n- `provider_for(kind: AgentKind) -> str`\n- `async check_available(kinds: Sequence[AgentKind]) -> None`\n- The lookups raise `SERoutingToolMissingError` (from `hscaffold.engine.orchestrator.routing.exception`) when `ai-tools` is empty or a tool has no adapter. `check_available` raises `SERoutingToolUnavailableError(kind, tool, cause, action)`, which has `.kind` and `.tool`.",
    "done_when": "`uv run pytest tests/engine/orchestrator/routing -n 2` passes. `uv run pytest tests/engine/orchestrator/pack -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/engine/orchestrator/routing` and `uv run mypy src/hscaffold/engine/orchestrator/routing` print no error.",
    "interface": "Module `hscaffold.engine.orchestrator.routing.performer.performer`, `class RoutedStepPerformer(StepPerformer)`, with `StepPerformer` (abstract `async def perform(self, step: WorkflowStep) -> None`) from `hscaffold.engine.orchestrator.pack.kind.performer`:\n- `def __init__(self, routing: AgentRouting, inner: Optional[StepPerformer] = None, logger: Optional[Logger] = None) -> None`\n- Attributes:\n  - `routing` (`AgentRouting`)\n  - `inner` (`Optional[StepPerformer]`)\n  - `tools` (`Dict[str, str]`): the tool of each step name performed, only for steps with an agent kind.\n  - `logger` (`Logger`)\n- `async def perform(self, step: WorkflowStep) -> None`:\n  - For a step whose `step.agent_kind` is set, it resolves `routing.adapter_for(step.agent_kind)` (which raises `SERoutingToolMissingError` before anything else is done) and records `tools[step.name] = routing.tool_for(step.agent_kind)`.\n  - Then it awaits `inner.perform(step)` when `inner` is set, passing the step unchanged.\n  - A step with no agent kind is only passed to `inner`.\n  - It never changes the step or the pack.\n- `WorkflowStep` is `hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep` (`name: str`, `kind: StepKind`, `agent_kind: Optional[AgentKind]`, ...).\n- Runs through `WorkflowPackRunFactory(pack, {kind: performer for kind in pack.kinds()}).create()` (`hscaffold.engine.orchestrator.pack.run.factory.factory`), with the pack read by `WorkflowPackFile().read(\"default\")` (`hscaffold.engine.orchestrator.pack.file.file`).\n\nIt uses `AgentRouting` of module `hscaffold.engine.orchestrator.routing.routing`:\n- `__init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`. `adapters` maps each tool name of `ai-tools` to its adapter; when it is `None`, the adapters are loaded through `lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT)`, keyed by `adapter.ID`.\n- `is_routed() -> bool`\n- `tool_names() -> List[str]`\n- `default_tool() -> str`\n- `tool_for(kind: AgentKind) -> str`: the routed tool, else the first tool of `ai-tools`.\n- `routes() -> Dict[AgentKind, str]`\n- `adapter_for(kind: AgentKind) -> AiToolAdapter`\n- `default_adapter() -> AiToolAdapter`\n- `provider_for(kind: AgentKind) -> str`\n- `async check_available(kinds: Sequence[AgentKind]) -> None`\n- The lookups raise `SERoutingToolMissingError` (from `hscaffold.engine.orchestrator.routing.exception`) when `ai-tools` is empty or a tool has no adapter. `check_available` raises `SERoutingToolUnavailableError(kind, tool, cause, action)`, which has `.kind` and `.tool`.",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "JournalRecorder records and keeps the tool of each task",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/journal/journal.py"
    ],
    "brief": "In `src/hscaffold/engine/orchestrator/run/journal/journal.py`, give `JournalRecorder.task_started` an optional `tool`. Record it in the task, and keep it through `task_ended` and `task_integrated` (pass `task.tool` into `_build_task`). The `state.json` of a run that records no tool must stay byte for byte as it was (`to_json` already dumps with `exclude_none=True`). Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) (acceptance 4), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nKeep every existing signature and behaviour; the new parameter is last, with a default. Update the docstrings (`Args:`). Log the task id and the tool at DEBUG, never anything else.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.task.task`, `class JournalTask(BaseModel)` (it exists, with `model_config` unchanged):\n- New ClassVar: `TOOL_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"`\n- New field: `tool: Optional[str] = Field(default=None, description=\"The AI coding tool the task last started on.\")`, under the key `tool`.\n- `@field_validator(\"tool\", mode=\"before\") def validate_tool(cls, value: JsonValue) -> Optional[str]`:\n  - `None` stays `None`.\n  - A string is stripped and must fullmatch `TOOL_PATTERN`.\n  - Anything else (an empty string, a bool, a number, a list, a non-kebab name) raises `SEJournalTaskInvalidTool(f\"Invalid tool: {value!r}.\", \"Must be the kebab-case name of a tool of ai-tools.\")`.\n\nNew exception `SEJournalTaskInvalidTool(SEInvalidJournalTaskException)`:\n- Defined in `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`, sorted among the others.\n- Re-exported by `hscaffold.model.engine.orchestrator.run.journal.task.exception` in its sorted `__all__`.\n\nModule `hscaffold.engine.orchestrator.run.journal.journal`, `class JournalRecorder` (it exists):\n- `def task_started(self, task_id: str, tool: Optional[str] = None) -> RunJournal`: records the start as before, and the tool. `None` writes no `tool` key.\n- `def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str] = None) -> RunJournal`: the signature is unchanged; it keeps the tool of the start.\n- `def task_integrated(self, task_id: str) -> RunJournal`: the signature is unchanged; it keeps the tool.\n- The private `_build_task` gains `tool: Optional[str] = None` after `handoff`.\n- A tool the model refuses raises `SEJournalTransitionRefused` (from `hscaffold.engine.orchestrator.run.journal.exception`), as any refused task does. Every other raise is as before.\n- The `state.json` of a run that records no tool is byte for byte what it was.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/journal -n 2` passes, the existing tests unchanged. `uv run pytest tests/module/ticket/run -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/engine/orchestrator/run/journal` and `uv run mypy src/hscaffold/engine/orchestrator/run/journal` print no error.",
    "interface": "Module `hscaffold.model.engine.orchestrator.run.journal.task.task`, `class JournalTask(BaseModel)` (it exists, with `model_config` unchanged):\n- New ClassVar: `TOOL_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"`\n- New field: `tool: Optional[str] = Field(default=None, description=\"The AI coding tool the task last started on.\")`, under the key `tool`.\n- `@field_validator(\"tool\", mode=\"before\") def validate_tool(cls, value: JsonValue) -> Optional[str]`:\n  - `None` stays `None`.\n  - A string is stripped and must fullmatch `TOOL_PATTERN`.\n  - Anything else (an empty string, a bool, a number, a list, a non-kebab name) raises `SEJournalTaskInvalidTool(f\"Invalid tool: {value!r}.\", \"Must be the kebab-case name of a tool of ai-tools.\")`.\n\nNew exception `SEJournalTaskInvalidTool(SEInvalidJournalTaskException)`:\n- Defined in `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`, sorted among the others.\n- Re-exported by `hscaffold.model.engine.orchestrator.run.journal.task.exception` in its sorted `__all__`.\n\nModule `hscaffold.engine.orchestrator.run.journal.journal`, `class JournalRecorder` (it exists):\n- `def task_started(self, task_id: str, tool: Optional[str] = None) -> RunJournal`: records the start as before, and the tool. `None` writes no `tool` key.\n- `def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str] = None) -> RunJournal`: the signature is unchanged; it keeps the tool of the start.\n- `def task_integrated(self, task_id: str) -> RunJournal`: the signature is unchanged; it keeps the tool.\n- The private `_build_task` gains `tool: Optional[str] = None` after `handoff`.\n- A tool the model refuses raises `SEJournalTransitionRefused` (from `hscaffold.engine.orchestrator.run.journal.exception`), as any refused task does. Every other raise is as before.\n- The `state.json` of a run that records no tool is byte for byte what it was.",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "README of the journal models: the tool of a task",
    "agent": "doc-writer",
    "depends_on": [
      "K09"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/run/journal/README.md"
    ],
    "brief": "Update `src/hscaffold/model/engine/orchestrator/run/journal/README.md`, following the `readme` skill (`.claude/skills/readme/`):\n- Document the new optional `tool` field of `JournalTask` (key `tool`, kebab-case, the tool the task last started on, left out when unknown) and `SEJournalTaskInvalidTool`.\n- Update the field table, the exception list and the Mermaid diagram.\n- No graph is drawn (TKT-29).\n\nLink [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) with relative links. Say that the provider, model, reasoning and turns of a step are T5.25's (REQ-T06-18). British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/run/journal` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "README of core/config: the routing checked against ai-tools",
    "agent": "doc-writer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "src/hscaffold/core/config/README.md"
    ],
    "brief": "Update `src/hscaffold/core/config/README.md`, following the `readme` skill (`.claude/skills/readme/`):\n- Say that `HarnessConfigFile.validate` and `load` refuse an `orchestrator.routing` naming a tool not in `ai-tools`, with `SEOrchestratorConfigInvalidRouting`, whose message names the file, the tool and the tools of `ai-tools`.\n- Give a short YAML example of a routing `{reviewer: <second tool>}`.\n- Update the Mermaid diagram if the validation flow is drawn.\n- No graph is drawn (TKT-29).\n\nLink [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) and [REQ-T01-02](docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md) with relative links, and say that the key is Proposed. British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/config` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "The ticket run starts each agent on the tool of its kind",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K06",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/run.py",
      "src/hscaffold/module/ticket/run/factory/factory.py",
      "src/hscaffold/module/ticket/run/wave/wave.py",
      "src/hscaffold/module/ticket/review/fix/fix.py"
    ],
    "brief": "Use `AgentRouting` (K06) wherever the ticket run starts agents, so that each agent kind runs on its routed tool. Specs: [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-12](docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [I-T06-01](docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), [D43](docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhere each agent is started:\n- The workers of `TicketWave` (and its retries).\n- The integrator, through the adapter given to `TicketIntegration`.\n- The reviewer, through the adapter given to `TicketAgent` in `TicketRun.run`.\n- The fixers of `ReviewFixRound`.\n\nThere is no need to change `integration.py`, `gate.py` or the review agent: pass them the routed adapter. `TicketRun.initialize`:\n- Builds the routing from `flow.harness()` only when neither `adapter` nor `routing` is given.\n- Gives the gate `routing.default_adapter()` when no adapter is given.\n- Calls `routing.check_available(...)` after the gate and before `HandoffFile`, the journal or any worktree, so a routed tool that is not installed is reported with the kind and the tool as an error, not a crash.\n\n**With `adapter=` and no routing, every path stays exactly as today** (acceptances 3 and 8): the existing tests of `tests/module/ticket` must pass unchanged, and the journal gets no `tool` key. Add the new parameters just before `logger`, with defaults, and update `Attributes:`, `Args:` and `Raises:`. Log the kind and the tool at DEBUG when an agent is routed. Keep files at five Python files a folder (no new file is needed). Never name a real tool.\n\nInterface (the tests and the code meet on it): `hscaffold.module.ticket.run.run.TicketRun(AsyncRunnable)`:\n- `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`\n- New attribute: `routing` (`Optional[AgentRouting]`).\n- `async def initialize(self) -> None`:\n  - When `routing` and `adapter` are both `None`, it builds `AgentRouting(flow.harness())`.\n  - The run gate gets `adapter`, else `routing.default_adapter()`.\n  - After the gate, when `routing` is set, it awaits `routing.check_available(kinds)`, with the kinds of the plan tasks (`AgentKind(task.agent)`), `AgentKind.INTEGRATOR` and `AgentKind.REVIEWER`.\n  - It raises `SERoutingToolUnavailableError` (with `.kind` and `.tool`) before any worktree is created or agent started, and every error it raised before.\n- `async def run(self) -> None`:\n  - With `routing`: each worker runs on `routing.adapter_for(AgentKind(task.agent))`, the integration on `routing.adapter_for(AgentKind.INTEGRATOR)`, the reviewer's `TicketAgent` on `routing.adapter_for(AgentKind.REVIEWER)`, and each fixer on the adapter of its task's kind.\n  - Without `routing`: every agent runs on `adapter`, as today.\n\n`hscaffold.module.ticket.run.factory.factory.TicketRunFactory(RunnableFactory[TicketRun])`:\n- `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`\n- New attribute: `routing`. `create()` passes it to `TicketRun`.\n\n`hscaffold.module.ticket.run.wave.wave.TicketWave`:\n- `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`\n- New attribute: `routing`.\n- With `routing`, each worker runs on `routing.adapter_for(AgentKind(task.agent))`, and the start is recorded with `recorder.task_started(task.id, routing.tool_for(kind))`.\n- Without `routing`, it uses `adapter` and calls `recorder.task_started(task.id)`, as today.\n\n`hscaffold.module.ticket.review.fix.fix.ReviewFixRound`:\n- `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, load: TicketTestLoad, integration: TicketIntegration, done: Optional[DoneCheck] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`\n- Each fixer runs on `routing.adapter_for(AgentKind(task.agent))` when `routing` is set, else on `adapter`.\n\nJournal: `JournalRecorder.task_started(self, task_id: str, tool: Optional[str] = None) -> RunJournal`, and `JournalTask.tool: Optional[str]` (key `tool`, left out when `None`).\n\n`AgentRouting` of module `hscaffold.engine.orchestrator.routing.routing`:\n- `__init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`. `adapters` maps each tool name of `ai-tools` to its adapter, loaded through the lookup when `None`.\n- `is_routed() -> bool`\n- `tool_names() -> List[str]`\n- `default_tool() -> str`\n- `tool_for(kind: AgentKind) -> str`: the routed tool, else the first tool of `ai-tools`.\n- `routes() -> Dict[AgentKind, str]`\n- `adapter_for(kind: AgentKind) -> AiToolAdapter`\n- `default_adapter() -> AiToolAdapter`\n- `provider_for(kind: AgentKind) -> str`\n- `async check_available(kinds: Sequence[AgentKind]) -> None`\n\nErrors, from `hscaffold.engine.orchestrator.routing.exception`:\n- `SERoutingError(SEError)`\n- `SERoutingToolMissingError(SERoutingError)`\n- `SERoutingToolUnavailableError(SERoutingError)`, with `__init__(self, kind: str, tool: str, cause: str, action: str)` and the attributes `kind` and `tool`.",
    "done_when": "`uv run pytest tests/module/ticket -n 2` passes, every existing test unchanged. `uv run pytest tests/engine/orchestrator -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` print no error.",
    "interface": "`hscaffold.module.ticket.run.run.TicketRun(AsyncRunnable)`:\n- `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`\n- New attribute: `routing` (`Optional[AgentRouting]`).\n- `async def initialize(self) -> None`:\n  - When `routing` and `adapter` are both `None`, it builds `AgentRouting(flow.harness())`.\n  - The run gate gets `adapter`, else `routing.default_adapter()`.\n  - After the gate, when `routing` is set, it awaits `routing.check_available(kinds)`, with the kinds of the plan tasks (`AgentKind(task.agent)`), `AgentKind.INTEGRATOR` and `AgentKind.REVIEWER`.\n  - It raises `SERoutingToolUnavailableError` (with `.kind` and `.tool`) before any worktree is created or agent started, and every error it raised before.\n- `async def run(self) -> None`:\n  - With `routing`: each worker runs on `routing.adapter_for(AgentKind(task.agent))`, the integration on `routing.adapter_for(AgentKind.INTEGRATOR)`, the reviewer's `TicketAgent` on `routing.adapter_for(AgentKind.REVIEWER)`, and each fixer on the adapter of its task's kind.\n  - Without `routing`: every agent runs on `adapter`, as today.\n\n`hscaffold.module.ticket.run.factory.factory.TicketRunFactory(RunnableFactory[TicketRun])`:\n- `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, load: Optional[TicketTestLoad] = None, limit: Optional[LimitGate] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`\n- New attribute: `routing`. `create()` passes it to `TicketRun`.\n\n`hscaffold.module.ticket.run.wave.wave.TicketWave`:\n- `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`\n- New attribute: `routing`.\n- With `routing`, each worker runs on `routing.adapter_for(AgentKind(task.agent))`, and the start is recorded with `recorder.task_started(task.id, routing.tool_for(kind))`.\n- Without `routing`, it uses `adapter` and calls `recorder.task_started(task.id)`, as today.\n\n`hscaffold.module.ticket.review.fix.fix.ReviewFixRound`:\n- `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, load: TicketTestLoad, integration: TicketIntegration, done: Optional[DoneCheck] = None, routing: Optional[AgentRouting] = None, logger: Optional[Logger] = None) -> None`\n- Each fixer runs on `routing.adapter_for(AgentKind(task.agent))` when `routing` is set, else on `adapter`.\n\nJournal: `JournalRecorder.task_started(self, task_id: str, tool: Optional[str] = None) -> RunJournal`, and `JournalTask.tool: Optional[str]` (key `tool`, left out when `None`).\n\n`AgentRouting` of module `hscaffold.engine.orchestrator.routing.routing`:\n- `__init__(self, config: HarnessConfig, adapters: Optional[Mapping[str, AiToolAdapter]] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None`. `adapters` maps each tool name of `ai-tools` to its adapter, loaded through the lookup when `None`.\n- `is_routed() -> bool`\n- `tool_names() -> List[str]`\n- `default_tool() -> str`\n- `tool_for(kind: AgentKind) -> str`: the routed tool, else the first tool of `ai-tools`.\n- `routes() -> Dict[AgentKind, str]`\n- `adapter_for(kind: AgentKind) -> AiToolAdapter`\n- `default_adapter() -> AiToolAdapter`\n- `provider_for(kind: AgentKind) -> str`\n- `async check_available(kinds: Sequence[AgentKind]) -> None`\n\nErrors, from `hscaffold.engine.orchestrator.routing.exception`:\n- `SERoutingError(SEError)`\n- `SERoutingToolMissingError(SERoutingError)`\n- `SERoutingToolUnavailableError(SERoutingError)`, with `__init__(self, kind: str, tool: str, cause: str, action: str)` and the attributes `kind` and `tool`.",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "README of engine/orchestrator: the routing of agent kinds",
    "agent": "doc-writer",
    "depends_on": [
      "K06",
      "K07",
      "K10"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/README.md"
    ],
    "brief": "Update `src/hscaffold/engine/orchestrator/README.md` for the new `routing/` package and the tool recorded by the journal, following the `readme` skill (`.claude/skills/readme/`).\n\nWhat to add:\n- **`AgentRouting`:** each agent kind runs on the tool `orchestrator.routing` names, the others on the first tool of `ai-tools`, one provider per tool for the credit check.\n- **`check_available`** and its errors.\n- **`RoutedStepPerformer`:** a workflow pack routed across several tools.\n- **`JournalRecorder.task_started(task_id, tool)`.**\n\nAlso:\n- Update the Mermaid diagram.\n- Write the prose of how it works, and a usage example.\n- Keep the graph line as it is: no task draws a `.graphify/` graph (TKT-29).\n\nLink [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md), [REQ-T06-09](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [BR-F5-12](docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [D43](docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) with relative links from the README. State that the key names are Proposed in the specifications. British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` prints nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "README of module/ticket: agents routed by kind",
    "agent": "doc-writer",
    "depends_on": [
      "K11"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md"
    ],
    "brief": "Update `src/hscaffold/module/ticket/README.md`, following the `readme` skill (`.claude/skills/readme/`):\n- Say that a ticket run starts each worker, the integrator, the reviewer and each fixer on the tool of its kind, through `AgentRouting`, and that every kind stays on the first tool of `ai-tools` when no routing is set, as before.\n- Say that a routed tool that is not installed is reported, with the kind and the tool, before any worktree is made.\n- Say that the journal records the tool of each task.\n- Document the new `routing` parameter of `TicketRun`, `TicketRunFactory`, `TicketWave` and `ReviewFixRound`.\n- Update the Mermaid diagram.\n- No graph is drawn (TKT-29).\n\nLink [REQ-T06-16](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md), [UC-F5-04](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) with relative links. British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
