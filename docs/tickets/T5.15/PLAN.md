# 🎫 T5.15: Workflow packs: step kinds, the pack schema and the `default` pack

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-14](../../specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md)
- [🔌 I-T06-01](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [📜 D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- [🔀 FL-F5-02](../../specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md)
- [📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
- [📏 BR-F5-13 A workflow pack names no provider, tool or model](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)
- [📝 UC-F5-12 Choose the workflow pack of a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📜 D54 The engine's code in layers, and one class per entity or action](../../specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)
- [📜 D56 The engine's data and templates in one conf folder](../../specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)
- [Configuration](../../technical/configuration.md#orchestrator)
- [Maintainability](../../specs/05-non-functional/maintainability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📑 Summary

T5.15 is planned as 19 tasks in six waves. Eight test-writer tasks go first, one per behaviour. They cover: the step model and the StepKind enum, the WorkflowPack model with its BR-F5-12 control rules, the two optional keys of OrchestratorConfig, the step-kind registry and the engine errors, the pack reader, the pack choice, the pack run and its factory, and the shipped default pack (its flow, parity with today's limits, and no provider, tool or model named). Eight implementer tasks follow in layer order: the models in src/hscaffold/model/engine/orchestrator/pack/, the config keys, then the engine in src/hscaffold/engine/orchestrator/pack/ (exception, kind, file, choice, run with its factory), then the default pack as the section workflow-pack.default of src/hscaffold/conf/app.yaml (D56). Three doc-writer tasks close the plan. They write the new model README and update the READMEs of model/core/config, engine/orchestrator and conf, plus docs/technical/configuration.md. No .graphify/ folder and no importers map is touched. The module/ticket code is not changed, so the tests of T5.06 to T5.10 run unchanged. The ticket waits for three holders: T5.24 holds src/hscaffold/engine/orchestrator/README.md, T7.08 holds src/hscaffold/model/core/config/README.md, and T5.31 holds src/hscaffold/conf/app.yaml and src/hscaffold/conf/README.md. The first two cannot be avoided: TKT-29 and check_plan.py require a task to own every non-container README above the changed files. The third follows from D56.

## 🧐 Assumptions

- The roadmap row names the step kinds as plan, claim, run, check, review and finish, while REQ-T06-14, I-T06-01 and D43 name run an agent, run a fixed command, integrate hand-offs, run a gate, stop for a person, commit and publish. The registry takes the specification's kinds, and the row's words are read as the stages of the `default` pack. The owner is to confirm.
- The roadmap row gives the models `src/hscaffold/model/workflow/`, which D54 and the repository layout do not allow (the folders of `model/` mirror the layers). The models go under `model/engine/orchestrator/pack/`.
- The row gives no place for the data of the `default` pack. It follows D56, which keeps the engine's data in `src/hscaffold/conf/`.
- The two keys of `harness.yaml` are added to `OrchestratorConfig` although the row's paths do not name it. `orchestrator.routing` is only accepted as optional here, its behaviour belonging to T5.20.
- The file format of a workflow pack, its key names and the form of the `engine` range are not stated by the specifications. The most conservative choice is taken: kebab-case keys (D38).
- The limits of the `default` pack that REQ-T06-14 does not give are those of today's flow, none is invented.
- BR-F5-12, BR-F5-13, UC-F5-12, FL-F5-02, REQ-T06-14 and I-T06-01 are marked proposed, waiting for the owner's confirmation of their "(Proposed)" items, the key names among them.
- The step kinds are the six of D43, REQ-T06-14 and I-T06-01, as a StepKind enum: run-agent, run-command, integrate-handoffs, run-gate, stop-for-person and commit-and-publish. 'Commit and publish' is read as one kind, because today's finish (TicketFinish of T5.10) makes the one commit and opens its pull request in one step. The roadmap's words plan, claim, run, check, review and finish are read as the stages of the default pack, as TICKET.md assumes. The owner is to confirm.
- The default pack is the section workflow-pack.default of src/hscaffold/conf/app.yaml, because D56 keeps every catalogue of the engine's data in one app.yaml. T5.31 holds src/hscaffold/conf/app.yaml and src/hscaffold/conf/README.md, so K16 and K19 make this ticket wait for T5.31 (TKT-16).
- TKT-29 and check_plan.py require a task to own every non-container README above the changed files. So K18 owns src/hscaffold/engine/orchestrator/README.md, held by T5.24, and K17 owns src/hscaffold/model/core/config/README.md, held by T7.08. The ticket's own paths (engine/orchestrator/pack/ and OrchestratorConfig) leave no way around it, so T5.15 waits for T5.24 and T7.08 as well.
- The pack's format and key names are not stated by the specifications. Kebab-case keys are taken (D38): name, version, engine, steps, and per step name, kind, agent-kind, tier, reasoning, max-turns, max-agents, rounds, timeout-s, tests-first, tools and capabilities. 'Capabilities' is read as the AdapterCapability values a step needs, and 'tools' as the generic AgentTool names of I-T06-01.
- BR-F5-12 is held in two ways. First, the schema has no key for any of the person's controls: extra='forbid' refuses approve, start-rule, credit-check, max-cpu-percent, assignee, checks and the like. Second, WorkflowPack refuses a step order that would skip one: the plan's approval and the start gate before the first work step, a gate after the last work step, the person's code review right before the one commit-and-publish step, which is last. The credit check, the machine's limits and the verified assignee stay in the engine's code and the gate, with no key.
- orchestrator.routing is only validated for its shape: a mapping of AgentKind values to kebab-case tool names. Its behaviour, and the check that each tool is in ai-tools, belong to T5.20.
- The default pack's engine range is '>=0.1', which holds the current 0.1.0.dev0, and its version is '1'. No upper bound is invented.
- The default pack holds only the limits that today's code or the specifications state:
- the planner on the strong tier with high reasoning and 40 turns (REQ-T06-14);
- waves of at most 8 agents (the default of OrchestratorConfig.max_agents), tests first;
- 2 rounds for the done check (FL-F5-02, REQ-T06-14) and for the review (TicketReview.FIX_ROUNDS_MAX);
- the tiers of AgentRunRequestBuilder.KIND_TIERS.
No timeout, tools or capabilities are written, so the engine keeps today's (D47).
- The ticket flows of module/ticket (T5.06 to T5.10) are not wired to WorkflowPackRun in this ticket. Their code and tests stay unchanged (acceptance criterion 3, NFR-MAINT-10). The default pack is chosen by WorkflowPackChoice and run through WorkflowPackRun with stand-in performers, compared with today's constants, as the tests section of REQ-T06-14 describes. Making the module's flows into performers is left to a later ticket of E5.4, for the owner to confirm.
- The model tests live in tests/model/engine/orchestrator/pack/, mirroring the source, beside the engine tests of tests/engine/orchestrator/pack/ that TICKET.md names.
- No relayed user request was given to this planner. Only the workflow's planning brief was acted on (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10) | 2 of 2 |
| 3 | [K11](#k11), [K12](#k12) | 2 of 2 |
| 4 | [K13](#k13), [K15](#k15), [K17](#k17) | 3 of 3 |
| 5 | [K14](#k14), [K16](#k16) | 2 of 2 |
| 6 | [K18](#k18), [K19](#k19) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the StepKind enum and the WorkflowStep model | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests: the WorkflowPack model and the person's controls it cannot remove | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K03](#k03) Tests: the optional keys orchestrator.workflow and orchestrator.routing | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Tests: the step-kind registry, the step performer base and the engine errors | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests: WorkflowPackFile reads, validates and range-checks a pack | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests: WorkflowPackChoice gives default to a project that says nothing | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests: WorkflowPackRun walks a pack's steps and its factory | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K08](#k08) Tests: the shipped default pack reproduces today's flow and names no provider, tool or model | 🧪 test-writer | none | [K16](#k16) |
| 2 | [K09](#k09) Models: StepKind and WorkflowStep with their exceptions | 🐍 implementer | [K01](#k01) | [K11](#k11), [K12](#k12), [K17](#k17) |
| 2 | [K10](#k10) Config: the optional keys orchestrator.workflow and orchestrator.routing | 🐍 implementer | [K03](#k03) | [K17](#k17), [K14](#k14), [K19](#k19) |
| 3 | [K11](#k11) Model: WorkflowPack, its schema rules and the controls it cannot remove | 🐍 implementer | [K02](#k02), [K09](#k09) | [K13](#k13), [K15](#k15), [K17](#k17), [K16](#k16) |
| 3 | [K12](#k12) Engine: the workflow pack errors, the step-kind registry and the performer base | 🐍 implementer | [K04](#k04), [K09](#k09) | [K13](#k13), [K15](#k15), [K18](#k18) |
| 4 | [K13](#k13) Engine: WorkflowPackFile reads and checks a workflow pack | 🐍 implementer | [K05](#k05), [K11](#k11), [K12](#k12) | [K14](#k14), [K16](#k16), [K18](#k18) |
| 4 | [K15](#k15) Engine: WorkflowPackRun and its factory | 🐍 implementer | [K07](#k07), [K11](#k11), [K12](#k12) | [K16](#k16), [K18](#k18) |
| 4 | [K17](#k17) READMEs: the new model pack package and the orchestrator keys of model/core/config | 📝 doc-writer | [K09](#k09), [K10](#k10), [K11](#k11) | none |
| 5 | [K14](#k14) Engine: WorkflowPackChoice, default when the project says nothing | 🐍 implementer | [K06](#k06), [K10](#k10), [K13](#k13) | [K18](#k18) |
| 5 | [K16](#k16) Data: the default workflow pack as the section workflow-pack of app.yaml | 🐍 implementer | [K08](#k08), [K11](#k11), [K13](#k13), [K15](#k15) | [K19](#k19) |
| 6 | [K18](#k18) README: the workflow packs of the orchestrator | 📝 doc-writer | [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | none |
| 6 | [K19](#k19) Docs: the workflow-pack section of conf and the two keys of the orchestrator section | 📝 doc-writer | [K10](#k10), [K16](#k16) | none |

## Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the StepKind enum and the WorkflowStep model"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the WorkflowPack model and the person's controls it cannot remove"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the optional keys orchestrator.workflow and orchestrator.routing"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the step-kind registry, the step performer base and the engine errors"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: WorkflowPackFile reads, validates and range-checks a pack"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: WorkflowPackChoice gives default to a project that says nothing"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: WorkflowPackRun walks a pack's steps and its factory"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests: the shipped default pack reproduces today's flow and names no provider, tool or model"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Models: StepKind and WorkflowStep with their exceptions"]:::implementer
    K10["K10 · 🐍 implementer<br/>Config: the optional keys orchestrator.workflow and orchestrator.routing"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Model: WorkflowPack, its schema rules and the controls it cannot remove"]:::implementer
    K12["K12 · 🐍 implementer<br/>Engine: the workflow pack errors, the step-kind registry and the performer base"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Engine: WorkflowPackFile reads and checks a workflow pack"]:::implementer
    K15["K15 · 🐍 implementer<br/>Engine: WorkflowPackRun and its factory"]:::implementer
    K17["K17 · 📝 doc-writer<br/>READMEs: the new model pack package and the orchestrator keys of model/core/config"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Engine: WorkflowPackChoice, default when the project says nothing"]:::implementer
    K16["K16 · 🐍 implementer<br/>Data: the default workflow pack as the section workflow-pack of app.yaml"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K18["K18 · 📝 doc-writer<br/>README: the workflow packs of the orchestrator"]:::doc_writer
    K19["K19 · 📝 doc-writer<br/>Docs: the workflow-pack section of conf and the two keys of the orchestrator section"]:::doc_writer
  end
  K01 --> K09
  K03 --> K10
  K02 --> K11
  K09 --> K11
  K04 --> K12
  K09 --> K12
  K05 --> K13
  K11 --> K13
  K12 --> K13
  K07 --> K15
  K11 --> K15
  K12 --> K15
  K09 --> K17
  K10 --> K17
  K11 --> K17
  K06 --> K14
  K10 --> K14
  K13 --> K14
  K08 --> K16
  K11 --> K16
  K13 --> K16
  K15 --> K16
  K12 --> K18
  K13 --> K18
  K14 --> K18
  K15 --> K18
  K10 --> K19
  K16 --> K19
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## Tasks

### <a id="k01"></a>K01: Tests: the StepKind enum and the WorkflowStep model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/orchestrator/pack/test_enums.py`
- `tests/model/engine/orchestrator/pack/step/test_step.py`

**Done when:** Both files exist with one Test class each. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/model/engine/orchestrator/pack/test_enums.py tests/model/engine/orchestrator/pack/step -n 2` fails only because hscaffold.model.engine.orchestrator.pack does not exist yet.

**Brief:**

Write the tests of the step kinds as data and of one step of a workflow pack, before the code. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), D54 (docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md).

- tests/model/engine/orchestrator/pack/test_enums.py holds one TestEnums class. It checks that StepKind has exactly the six members and values of the interface, in that order, and that every value is kebab-case.
- tests/model/engine/orchestrator/pack/step/test_step.py holds one TestWorkflowStep class. It has the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). It also checks these behaviours:
  - An unknown kind such as 'deploy' raises SEWorkflowStepInvalidKind, and str(error) holds 'deploy'.
  - A bool is refused for max-turns, max-agents, rounds and timeout-s.
  - Tools and capabilities must be distinct.
  - An agent field (agent-kind, tier, reasoning, max-turns, max-agents, tests-first, tools, capabilities) on a step whose kind is not run-agent raises SEWorkflowStepFieldMisplaced, and the message names the kebab-case key.
  - Data is given by its kebab-case keys (agent-kind, max-turns...).
  - An unknown key, such as approve or skip-review, raises pydantic.ValidationError.
- Use pytest.mark.parametrize for cases of one behaviour.
- No mocks, no __init__.py, no docstrings needed.
- Assert the specific exception.

Interface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.pack.enums (src/hscaffold/model/engine/orchestrator/pack/enums.py):
  @unique class StepKind(StrEnum): the step kinds the engine's code knows (D43, REQ-T06-14). Members, in this order:
    RUN_AGENT = "run-agent"
    RUN_COMMAND = "run-command"
    INTEGRATE_HANDOFFS = "integrate-handoffs"
    RUN_GATE = "run-gate"
    STOP_FOR_PERSON = "stop-for-person"
    COMMIT_AND_PUBLISH = "commit-and-publish"

Package hscaffold.model.engine.orchestrator.pack.step.exception (grouped file workflow_step_exceptions.py; __init__.py re-exports every class in a sorted __all__):
  class SEInvalidWorkflowStepException(SEInvalidModelException)   # SEInvalidModelException from hscaffold.core.exception
  Subclasses of SEInvalidWorkflowStepException, sorted: SEWorkflowStepFieldMisplaced, SEWorkflowStepInvalidAgentKind, SEWorkflowStepInvalidCapabilities, SEWorkflowStepInvalidKind, SEWorkflowStepInvalidMaxAgents, SEWorkflowStepInvalidMaxTurns, SEWorkflowStepInvalidName, SEWorkflowStepInvalidReasoning, SEWorkflowStepInvalidRounds, SEWorkflowStepInvalidTestsFirst, SEWorkflowStepInvalidTier, SEWorkflowStepInvalidTimeout, SEWorkflowStepInvalidTools
  Each is built as SEException is: (cause: str, action: str).

Module hscaffold.model.engine.orchestrator.pack.step.step (src/hscaffold/model/engine/orchestrator/pack/step/step.py):
  class WorkflowStep(BaseModel): one step of a workflow pack, provider-neutral.
    model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)
    NAME_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"
    MAX_TURNS_MIN: ClassVar[int] = 1
    MAX_AGENTS_MIN: ClassVar[int] = 1
    ROUNDS_MIN: ClassVar[int] = 0
    TIMEOUT_S_MIN: ClassVar[int] = 1
    AGENT_FIELDS: ClassVar[Tuple[str, ...]] = ("agent_kind", "tier", "reasoning", "max_turns", "max_agents", "tests_first", "tools", "capabilities")
    Fields (the data key is the kebab-case alias). Each has a validate_&lt;field> field_validator(mode="before") that raises its own exception, with a message reading "Invalid &lt;key>: {value!r}." then "Must ...":
      name: str, required, stripped, matching NAME_PATTERN -> SEWorkflowStepInvalidName
      kind: StepKind, required, a StepKind or its value; anything else -> SEWorkflowStepInvalidKind, whose message quotes the value and lists the six values
      agent_kind: Optional[AgentKind] = None -> SEWorkflowStepInvalidAgentKind
      tier: Optional[AgentTier] = None -> SEWorkflowStepInvalidTier
      reasoning: Optional[ReasoningLevel] = None -> SEWorkflowStepInvalidReasoning
      max_turns: Optional[int] = None, an int >= MAX_TURNS_MIN, bool refused -> SEWorkflowStepInvalidMaxTurns
      max_agents: Optional[int] = None, an int >= MAX_AGENTS_MIN, bool refused -> SEWorkflowStepInvalidMaxAgents
      rounds: Optional[int] = None, an int >= ROUNDS_MIN, bool refused -> SEWorkflowStepInvalidRounds
      timeout_s: Optional[int] = None, an int >= TIMEOUT_S_MIN, bool refused -> SEWorkflowStepInvalidTimeout
      tests_first: bool = False, None -> False, anything but a bool -> SEWorkflowStepInvalidTestsFirst
      tools: List[AgentTool] = [] (default_factory), None -> [], members or their values, each once -> SEWorkflowStepInvalidTools
      capabilities: List[AdapterCapability] = [] (default_factory), None -> [], members or their values, each once -> SEWorkflowStepInvalidCapabilities
    @model_validator(mode="after") validate_step(self) -> WorkflowStep: when kind is not StepKind.RUN_AGENT, any field of AGENT_FIELDS that differs from its default raises SEWorkflowStepFieldMisplaced. Its message names the field's kebab-case key and the kind.
    Unknown keys raise pydantic.ValidationError (extra="forbid").
  Imports: AgentKind, AgentTier, AgentTool from hscaffold.model.extension.adapter.ai.run.enums; AdapterCapability from hscaffold.model.extension.adapter.ai.enums; ReasoningLevel from hscaffold.model.extension.catalog.enums; StepKind from hscaffold.model.engine.orchestrator.pack.enums.

### <a id="k02"></a>K02: Tests: the WorkflowPack model and the person's controls it cannot remove

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/orchestrator/pack/pack/test_pack.py`
- `tests/model/engine/orchestrator/pack/pack/test_control.py`
- `tests/model/engine/orchestrator/pack/pack/helpers.py`
- `docs/tickets/T5.15/PLAN.md`

**Done when:** The three files exist, with one Test class per test file. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/model/engine/orchestrator/pack/pack -n 2` fails only because the modules are missing.

**Brief:**

Write the tests of the workflow pack schema before the code. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D38 kebab-case keys (AGENT.md 'Data names').

- helpers.py holds the shared data. It has a function that returns a fresh dict of a full valid pack, shaped as the default pack of the interface, and one for the smallest valid pack.
- test_pack.py holds one TestWorkflowPack class with the six model tests of AGENT.md. It also checks these behaviours:
  - An invalid name, an invalid version or an empty step list raises its own exception.
  - An engine range that is no string, or holds an invalid clause (such as '~0.1'), raises SEWorkflowPackInvalidEngine.
  - engine is normalised (spaces dropped), and engine_range() returns an EngineRange that contains '0.1.0'.
  - kinds() gives the kinds of the steps in order.
  - Two steps with the same name raise SEWorkflowPackDuplicateStep.
- test_control.py holds one TestWorkflowPackControl class for BR-F5-12 (acceptance criterion 6 of the ticket).
  - A pack that drops the plan-approval step is refused with SEWorkflowPackRemovesControl naming "the plan's approval".
  - Dropping the final stop-for-person names "the person's code review".
  - Two commit-and-publish steps, or one that is not last, name "one commit per ticket".
  - Dropping the start gate names "the start rule".
  - Dropping the done-check gate names "the project's checks".
  - Keys that would turn a control off are refused with pydantic.ValidationError, at the pack or the step level: approve: {person: false}, start-rule: false, credit-check: false, max-cpu-percent: 100, assignee: false, checks: [].
  - A pack that only adds a check is accepted: an extra run-gate step, or an extra reviewer run-agent step.
- Parametrise the cases.
- Import helpers by full path (tests.model.engine.orchestrator.pack.pack.helpers).

Interface (the tests and the code meet on it): Package hscaffold.model.engine.orchestrator.pack.exception (grouped file workflow_pack_exceptions.py; __init__.py re-exports in a sorted __all__):
  class SEInvalidWorkflowPackException(SEInvalidModelException)   # from hscaffold.core.exception
  Subclasses, sorted: SEWorkflowPackDuplicateStep, SEWorkflowPackInvalidEngine, SEWorkflowPackInvalidName, SEWorkflowPackInvalidSteps, SEWorkflowPackInvalidVersion, SEWorkflowPackRemovesControl. Each is built as (cause: str, action: str).

Module hscaffold.model.engine.orchestrator.pack.pack (src/hscaffold/model/engine/orchestrator/pack/pack.py):
  class WorkflowPack(BaseModel): a versioned workflow pack, data that names no provider, tool or model.
    model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)
    NAME_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"
    VERSION_PATTERN: ClassVar[str] = r"\d+(\.\d+)*"
    Fields:
      name: str, stripped, NAME_PATTERN -> SEWorkflowPackInvalidName
      version: str, stripped, VERSION_PATTERN (a non-str is refused) -> SEWorkflowPackInvalidVersion
      engine: str, the engine range text, validated and normalised through EngineRange(text=value) of hscaffold.model.extension.registry.source.range.range. A non-str, or any SEInvalidEngineRangeException, raises SEWorkflowPackInvalidEngine, whose message quotes the value.
      steps: List[WorkflowStep], a non-empty list of mappings or WorkflowStep -> SEWorkflowPackInvalidSteps when not a non-empty list. The errors of WorkflowStep propagate unchanged.
    Publicly exposed methods:
      def engine_range(self) -> EngineRange
      def kinds(self) -> List[StepKind]   # the kind of each step, in step order
    @model_validator(mode="after") validate_pack(self) -> WorkflowPack. It checks, in this order:
      1. Two steps share a name -> SEWorkflowPackDuplicateStep naming it.
      2. The last step is not the one and only COMMIT_AND_PUBLISH step -> SEWorkflowPackRemovesControl whose message holds "one commit per ticket".
      3. The step before the last is not STOP_FOR_PERSON -> SEWorkflowPackRemovesControl holding "the person's code review".
      4. A work step is an INTEGRATE_HANDOFFS step, or a RUN_AGENT step whose agent_kind is not AgentKind.PLANNER, AgentKind.REVIEWER or AgentKind.EXPLAINER (None counts as work). When a work step exists, let W be the index of the first one. No STOP_FOR_PERSON before W -> RemovesControl holding "the plan's approval". Then no RUN_GATE before W -> RemovesControl holding "the start rule".
      5. Let L be the index of the last work step (-1 when none). No RUN_GATE strictly between L and the step before the last -> RemovesControl holding "the project's checks".
    Any other step added anywhere else (another RUN_GATE, another reviewer RUN_AGENT) leaves the pack valid. Unknown keys at the pack or the step level (approve, start-rule, credit-check, max-cpu-percent, assignee, checks...) raise pydantic.ValidationError.
  Smallest valid pack: {name: tiny, version: "1", engine: ">=0.1", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}
  The default pack data, valid: name default, version "1", engine ">=0.1", steps in order:
    plan (run-agent, agent-kind planner, tier strong, reasoning high, max-turns 40)
    plan-approval (stop-for-person)
    start-gate (run-gate)
    waves (run-agent, max-agents 8, tests-first true)
    integrate (integrate-handoffs)
    done-check (run-gate, rounds 2)
    review (run-agent, agent-kind reviewer, tier strong, rounds 2)
    explain (run-agent, agent-kind explainer, tier mid)
    code-review (stop-for-person)
    finish (commit-and-publish)

Used from K09: hscaffold.model.engine.orchestrator.pack.enums.StepKind (RUN_AGENT 'run-agent', RUN_COMMAND 'run-command', INTEGRATE_HANDOFFS 'integrate-handoffs', RUN_GATE 'run-gate', STOP_FOR_PERSON 'stop-for-person', COMMIT_AND_PUBLISH 'commit-and-publish'). Also hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep, with kebab-case keys name, kind, agent-kind, tier, reasoning, max-turns, max-agents, rounds, timeout-s, tests-first, tools, capabilities, extra keys forbidden.

### <a id="k03"></a>K03: Tests: the optional keys orchestrator.workflow and orchestrator.routing

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/orchestrator/test_config.py`

**Done when:** `uv run pytest tests/convention -n 2` passes. The existing tests of tests/model/core/config/orchestrator/test_config.py are unchanged and still pass. The new ones fail only because the fields and exceptions are missing.

**Brief:**

Add the tests of the two new optional keys to the existing TestOrchestratorConfig class. Keep every existing test unchanged: NFR-MAINT-10 (docs/specs/05-non-functional/maintainability.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Spec pages: D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), configuration page docs/technical/configuration.md.

Add test methods only, named as sentences. Cover:
- OrchestratorConfig() and a section without the keys give workflow None and routing None (acceptance criterion 8).
- workflow 'default' or ' quick ' is kept stripped.
- workflow values '', 'Not Kebab', 3 or True raise SEOrchestratorConfigInvalidWorkflow.
- routing {'reviewer': 'codex', 'implementer': 'claude-code'} is kept.
- These routings raise SEOrchestratorConfigInvalidRouting:
  - an empty mapping, or a list;
  - a key that is no AgentKind value ('boss');
  - a value that is empty or not kebab-case;
  - a non-str value.
- Data passed by the kebab-case keys (workflow, routing) through the same path the existing tests use to build the section.
Import the exceptions from hscaffold.model.core.config.orchestrator.exception.

Interface (the tests and the code meet on it): hscaffold.model.core.config.orchestrator.config.OrchestratorConfig(HarnessSection) keeps its fields, ClassVars and validators. It gains:
  NAME_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"   # a workflow pack or tool name, kebab-case
  workflow: Optional[str] = Field(default=None, description="The workflow pack the project's tickets run, default when absent.")   # key orchestrator.workflow
  routing: Optional[Dict[str, str]] = Field(default=None, description="The AI coding tool of each agent kind, absent unless written.")   # key orchestrator.routing
  @field_validator("workflow", mode="before") validate_workflow(cls, value: JsonValue) -> Optional[str]:
    None -> None. A str that, once stripped, matches NAME_PATTERN -> the stripped str. Anything else raises SEOrchestratorConfigInvalidWorkflow("Invalid orchestrator.workflow: {value!r}.", "Must be the kebab-case name of a workflow pack, such as default.").
  @field_validator("routing", mode="before") validate_routing(cls, value: JsonValue) -> Optional[Dict[str, str]]:
    None -> None. A non-empty dict whose keys are values of AgentKind (hscaffold.model.extension.adapter.ai.run.enums) and whose values are str matching NAME_PATTERN once stripped -> the dict with stripped values. Anything else raises SEOrchestratorConfigInvalidRouting("Invalid orchestrator.routing: ...", "Give a mapping of each agent kind to the name of a tool of ai-tools, such as {reviewer: codex}.").
  Notes: routing is only validated for its shape here. Its behaviour, and the check against ai-tools, belong to T5.20.
hscaffold.model.core.config.orchestrator.exception (file orchestrator_config_exceptions.py) adds two subclasses of SEInvalidOrchestratorConfigException, placed in sorted order with the others in the file and in __all__: SEOrchestratorConfigInvalidRouting ("Raised when the ``orchestrator.routing`` of harness.yaml is invalid.") and SEOrchestratorConfigInvalidWorkflow ("Raised when the ``orchestrator.workflow`` of harness.yaml is invalid.").

### <a id="k04"></a>K04: Tests: the step-kind registry, the step performer base and the engine errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/pack/kind/test_registry.py`
- `tests/engine/orchestrator/pack/exception/test_workflow_pack_errors.py`

**Done when:** `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/engine/orchestrator/pack/kind tests/engine/orchestrator/pack/exception -n 2` fails only because the modules are missing.

**Brief:**

Write the tests of the registry of step kinds (acceptance criterion 1 of the ticket) and of the workflow pack error family. Spec pages: I-T06-01 step_kinds() (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md).

- test_registry.py holds TestStepKindRegistry. It checks these behaviours:
  - step_kinds() returns exactly the six kinds, in KINDS order, as a new list: changing it leaves the next call unchanged.
  - require() of each value returns its member.
  - require('deploy') raises SEWorkflowPackStepKindUnknown, with 'deploy' and every known value in str(error).
  - StepPerformer cannot be instantiated without perform.
- test_workflow_pack_errors.py holds TestWorkflowPackErrors. It checks that each error subclasses SEWorkflowPackError, which subclasses SEError. It also checks that their exit code is ExitCode.FAILURE, that cause and action read back, and that __all__ of the package is sorted and lists the seven classes.

Interface (the tests and the code meet on it): Package hscaffold.engine.orchestrator.pack.exception (grouped file workflow_pack_errors.py; __init__.py re-exports in a sorted __all__):
  class SEWorkflowPackError(SEError)   # SEError from hscaffold.core.exception. "Base class for every error raised while reading or running a workflow pack."
  Subclasses of SEWorkflowPackError, EXIT_CODE inherited (ExitCode.FAILURE), each built as (cause: str, action: str):
    SEWorkflowPackEngineExcluded   # the pack's engine range excludes the running engine
    SEWorkflowPackInvalid          # the data fails the WorkflowPack schema
    SEWorkflowPackMissing          # no pack of that name
    SEWorkflowPackStepKindUnknown  # a step names a kind the registry lacks
    SEWorkflowPackStepUnperformed  # a run has no performer for a kind of its pack
    SEWorkflowPackUnreadable       # the file cannot be read or is not YAML

Module hscaffold.engine.orchestrator.pack.kind.registry (src/hscaffold/engine/orchestrator/pack/kind/registry.py):
  class StepKindRegistry: the registry of the step kinds the engine's code knows (I-T06-01 step_kinds()).
    KINDS: ClassVar[Tuple[StepKind, ...]] = (StepKind.RUN_AGENT, StepKind.RUN_COMMAND, StepKind.INTEGRATE_HANDOFFS, StepKind.RUN_GATE, StepKind.STOP_FOR_PERSON, StepKind.COMMIT_AND_PUBLISH)
    def __init__(self, logger: Optional[Logger] = None) -> None
    def step_kinds(self) -> List[StepKind]   # a new list, in KINDS order
    def require(self, name: str) -> StepKind   # the member whose value is name. Otherwise it logs at ERROR and raises SEWorkflowPackStepKindUnknown("Unknown step kind: {name!r}.", "Use one of run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish.")

Module hscaffold.engine.orchestrator.pack.kind.performer (src/hscaffold/engine/orchestrator/pack/kind/performer.py):
  class StepPerformer(ABC): what performs the steps of one kind for a pack run.
    @abstractmethod async def perform(self, step: WorkflowStep) -> None

Used: StepKind from hscaffold.model.engine.orchestrator.pack.enums (values run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish); WorkflowStep from hscaffold.model.engine.orchestrator.pack.step.step; ExitCode from hscaffold.core.exception.enums.

### <a id="k05"></a>K05: Tests: WorkflowPackFile reads, validates and range-checks a pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/pack/file/test_file.py`
- `tests/engine/orchestrator/pack/file/helpers.py`

**Done when:** `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/engine/orchestrator/pack/file -n 2` fails only because the modules are missing.

**Brief:**

Write the tests of the reader of workflow packs (acceptance criterion 2 of the ticket). Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D56 (docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md).

Use real files in tmp_path folders, written with yaml.safe_dump and encoding='utf-8'. Put the pack dicts and the writer function in helpers.py. Do not read the shipped app.yaml here: that is K08's. One TestWorkflowPackFile class. Cover:
- read('tiny') of a folder holding tiny.yaml returns the WorkflowPack.
- names() is sorted.
- path('tiny') is folder/tiny.yaml.
- A missing name raises SEWorkflowPackMissing naming it.
- An unreadable or non-YAML file raises SEWorkflowPackUnreadable.
- A step kind 'deploy' raises SEWorkflowPackStepKindUnknown with 'deploy' in str(error).
- A pack whose engine range '>=99' excludes version '0.1.0' (given to the constructor) raises SEWorkflowPackEngineExcluded. Its message holds both '>=99' and '0.1.0'.
- The same pack with '>=0.1' is read.
- A pack that drops its code-review step, or holds an unknown key such as credit-check, raises SEWorkflowPackInvalid naming the pack.
- A pack whose name differs from its file name raises SEWorkflowPackInvalid.
- On Windows, macOS and Linux alike: use pathlib only.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.file.file (src/hscaffold/engine/orchestrator/pack/file/file.py):
  class WorkflowPackFile: reads a workflow pack, a section of app.yaml or a file &lt;name>.yaml of a folder, and checks it against the schema and the running engine.
    SECTION: ClassVar[str] = "workflow-pack"
    SUFFIX: ClassVar[str] = ".yaml"
    def __init__(self, folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None) -> None
      folder None: the packs are the entries of the section workflow-pack of the shipped app.yaml, read through AppConfigFile() of hscaffold.core.config.app.file, only when a pack is asked for. Otherwise the packs are the files &lt;name>.yaml of folder.
      version: the running engine's version. None means PackageVersion().read() of hscaffold.core.terminal.version.version, read when a pack is checked.
    def path(self, name: str) -> Path   # folder / f"{name}.yaml", or the path of app.yaml when folder is None
    def names(self) -> List[str]   # the sorted names of the packs available
    def read(self, name: str) -> WorkflowPack
      1. Missing entry or file -> SEWorkflowPackMissing naming the pack.
      2. OSError, UnicodeDecodeError, yaml.YAMLError or SEAppConfigUnreadable -> SEWorkflowPackUnreadable, raised from error.
      3. Each raw step's 'kind' is checked through StepKindRegistry().require before the model -> SEWorkflowPackStepKindUnknown naming the kind.
      4. WorkflowPack.model_validate(data): any SEInvalidModelException or pydantic.ValidationError -> SEWorkflowPackInvalid naming the pack and holding the model error's message, raised from error. A pack whose name differs from the name asked -> SEWorkflowPackInvalid.
      5. Not pack.engine_range().contains(version) -> SEWorkflowPackEngineExcluded("Workflow pack {name} runs on engine {engine}, not on {version}.", "Update the pack, or use an engine its range holds.").
      Each failure is logged at ERROR just before its raise, with no value of the file.

Errors from hscaffold.engine.orchestrator.pack.exception: SEWorkflowPackEngineExcluded, SEWorkflowPackInvalid, SEWorkflowPackMissing, SEWorkflowPackStepKindUnknown, SEWorkflowPackUnreadable (all subclasses of SEWorkflowPackError(SEError)).
Model hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: fields name, version, engine (range text), steps (List[WorkflowStep]); methods engine_range() -> EngineRange, kinds() -> List[StepKind]. It refuses unknown keys (pydantic.ValidationError) and packs that remove a control (SEWorkflowPackRemovesControl).
File data: the pack mapping itself, kebab-case keys, for example {name: tiny, version: "1", engine: ">=0.1", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]} (the smallest valid pack).

### <a id="k06"></a>K06: Tests: WorkflowPackChoice gives default to a project that says nothing

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/pack/choice/test_choice.py`

**Done when:** `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/engine/orchestrator/pack/choice -n 2` fails only because the modules are missing.

**Brief:**

Write the tests of the choice of a project's workflow pack (acceptance criteria 3 and 8 of the ticket). Spec pages: UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md).

One TestWorkflowPackChoice class. Use a WorkflowPackFile over a tmp_path folder holding default.yaml and quick.yaml, written with yaml.safe_dump in the test, version '0.1.0'. Cover:
- name_for(None) and name_for(OrchestratorConfig()) are 'default'.
- name_for(OrchestratorConfig(workflow='quick')) is 'quick'.
- choose(None) returns the pack named default.
- choose with workflow 'quick' returns quick.
- choose with workflow 'absent' raises SEWorkflowPackMissing.
- WorkflowPackChoice() with no argument reads the shipped packs: choose(None).name == 'default'. Mark this case as reading the shipped app.yaml.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.choice.choice (src/hscaffold/engine/orchestrator/pack/choice/choice.py):
  class WorkflowPackChoice: chooses the workflow pack of a project's tickets.
    DEFAULT: ClassVar[str] = "default"
    def __init__(self, packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None) -> None   # WorkflowPackFile() (the shipped packs) when packs is None
    def name_for(self, config: Optional[OrchestratorConfig]) -> str   # DEFAULT when config is None or config.workflow is None, else config.workflow
    def choose(self, config: Optional[OrchestratorConfig]) -> WorkflowPack   # packs.read(name_for(config)). The errors of WorkflowPackFile.read propagate unchanged.

Used:
  hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None), with read(name) -> WorkflowPack raising SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid and SEWorkflowPackEngineExcluded of hscaffold.engine.orchestrator.pack.exception.
  hscaffold.model.core.config.orchestrator.config.OrchestratorConfig, with the new optional field workflow: Optional[str] = None (key orchestrator.workflow, kebab-case pack name) and routing: Optional[Dict[str, str]] = None.
  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack (name, version, engine, steps).
  Smallest valid pack data: {name: &lt;name>, version: "1", engine: ">=0.1", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}.

### <a id="k07"></a>K07: Tests: WorkflowPackRun walks a pack's steps and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/pack/run/test_run.py`
- `tests/engine/orchestrator/pack/run/stand_in_performer.py`
- `tests/engine/orchestrator/pack/run/factory/test_factory.py`

**Done when:** `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/engine/orchestrator/pack/run -n 2` fails only because the modules are missing.

**Brief:**

Write the tests of the run of a workflow pack through performers, the stand-in runner of REQ-T06-14's tests section. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md).

- stand_in_performer.py holds one StandInPerformer(StepPerformer) class. It appends each performed step to a shared list, and it can be told to raise on a step name.
- test_run.py holds TestWorkflowPackRun. It covers these behaviours:
  - execute() performs every step in order, each through the performer of its kind, and done lists the names in order.
  - A pack with a kind that has no performer raises SEWorkflowPackStepUnperformed from execute(), naming the kind, and performs nothing.
  - A performer that raises stops the run: the later steps are not performed, done holds only those before it, and the error propagates.
  - close() after a failed initialize raises nothing.
- test_factory.py holds TestWorkflowPackRunFactory: create() returns a new, not initialised WorkflowPackRun each call, with the pack and performers given.
- Run coroutines through asyncio.run (no async tests, the async-test rule).
- Build packs with WorkflowPack.model_validate on dicts; the smallest valid pack is given in the interface.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.run.run (src/hscaffold/engine/orchestrator/pack/run/run.py):
  class WorkflowPackRun(AsyncRunnable): runs the steps of one workflow pack, in order, each through the performer of its kind.
    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None) -> None
    Attributes: pack (WorkflowPack); performers (Dict[StepKind, StepPerformer], a copy); done (List[str], the names of the steps performed, in order, empty at first).
    async def initialize(self) -> None   # When a kind of pack.kinds() has no performer, it logs at ERROR and raises SEWorkflowPackStepUnperformed("No performer for step kind {kind}.", ...) naming the first such kind. Nothing is performed.
    async def run(self) -> None   # for each step of pack.steps in order: await performers[step.kind].perform(step), then append step.name to done. An exception of a performer propagates and the later steps are not performed.
    async def close(self) -> None   # releases nothing, safe after a failed or partial initialize
    execute() is AsyncRunnable's (hscaffold.core.runnable.asynchronous).

Module hscaffold.engine.orchestrator.pack.run.factory.factory (src/hscaffold/engine/orchestrator/pack/run/factory/factory.py):
  class WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]):   # RunnableFactory from hscaffold.core.runnable.factory.factory
    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None) -> None
    def create(self) -> WorkflowPackRun   # a new run each call, not initialised

Used:
  hscaffold.engine.orchestrator.pack.kind.performer.StepPerformer(ABC) with @abstractmethod async def perform(self, step: WorkflowStep) -> None.
  hscaffold.engine.orchestrator.pack.exception.SEWorkflowPackStepUnperformed (subclass of SEWorkflowPackError(SEError)).
  hscaffold.model.engine.orchestrator.pack.enums.StepKind: RUN_AGENT 'run-agent', RUN_COMMAND 'run-command', INTEGRATE_HANDOFFS 'integrate-handoffs', RUN_GATE 'run-gate', STOP_FOR_PERSON 'stop-for-person', COMMIT_AND_PUBLISH 'commit-and-publish'.
  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: name, version, engine, steps: List[WorkflowStep]; kinds() -> List[StepKind].
  hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep: name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities.
  Smallest valid pack: {name: tiny, version: "1", engine: ">=0.1", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}.

### <a id="k08"></a>K08: Tests: the shipped default pack reproduces today's flow and names no provider, tool or model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/pack/default/test_flow.py`
- `tests/engine/orchestrator/pack/default/test_parity.py`
- `tests/engine/orchestrator/pack/default/test_neutral.py`
- `tests/engine/orchestrator/pack/default/stand_in_recorder.py`

**Done when:** `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/engine/orchestrator/pack/default -n 2` fails only because the modules or the workflow-pack section are missing.

**Brief:**

Write the tests of the default pack shipped in src/hscaffold/conf/app.yaml, section workflow-pack.default. They cover acceptance criteria 3, 4, 5 and 7 of the ticket. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), NFR-MAINT-10 (docs/specs/05-non-functional/maintainability.md).

- stand_in_recorder.py holds StandInRecorder(StepPerformer). It records each step as a tuple: kind, name, agent_kind, tier, reasoning, max_turns, max_agents, rounds, tests_first.
- test_flow.py holds TestDefaultFlow. It reads WorkflowPackFile().read('default') (the shipped pack, the installed engine version) and checks the exact step list of the interface (AC4):
  - planning on the strong tier with high reasoning and 40 turns;
  - the plan approval, then the start gate;
  - tests first: waves with tests-first and at most 8 agents;
  - integration, then the done check with 2 rounds;
  - the review on the strong tier with 2 rounds, then the explainer;
  - the person's code review, then one commit-and-publish, last.
- test_parity.py holds TestDefaultParity (AC5). It runs the default pack with WorkflowPackRun and a recorder for every kind, through asyncio.run. It compares the recorded steps, their order and their limits with a sequence built in the test from today's code, the run without packs:
  - AgentRunRequestBuilder.KIND_TIERS (hscaffold.engine.orchestrator.run.agent.request) for planner, reviewer and explainer;
  - OrchestratorConfig().max_agents (8) for the waves;
  - TicketReview.FIX_ROUNDS_MAX (hscaffold.module.ticket.review.review, 2) for the review rounds;
  - the done check's fix rounds from today's module/ticket code if a constant holds them, else 2, as FL-F5-02 and REQ-T06-14 state;
  - the planner's high reasoning and 40 turns as REQ-T06-14 states.
  It also checks that WorkflowPackChoice().choose(None) is this pack (AC3).
- test_neutral.py holds TestDefaultNeutral (AC7). No word of the vendor-words section of app.yaml (providers, tools, models), read through AppConfigFile().section('vendor-words'), and no model name of the model-catalog section appears in the default pack's yaml.safe_dump text, compared case-insensitively.
- Change no other test.

Interface (the tests and the code meet on it): Shipped data: src/hscaffold/conf/app.yaml gains a top-level section workflow-pack, whose entry default is this pack. Kebab-case keys; keys left out take the model's defaults.
  workflow-pack:
    default:
      name: default
      version: "1"
      engine: ">=0.1"
      steps:
        - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}
        - {name: plan-approval, kind: stop-for-person}
        - {name: start-gate, kind: run-gate}
        - {name: waves, kind: run-agent, max-agents: 8, tests-first: true}
        - {name: integrate, kind: integrate-handoffs}
        - {name: done-check, kind: run-gate, rounds: 2}
        - {name: review, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 2}
        - {name: explain, kind: run-agent, agent-kind: explainer, tier: mid}
        - {name: code-review, kind: stop-for-person}
        - {name: finish, kind: commit-and-publish}
  The waves step names no agent-kind or tier: each task runs on its own kind's tier (BR-F5-10). No step names a timeout, tools or capabilities: the engine keeps today's (D47).

Modules used:
  hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None); SECTION = "workflow-pack"; read(name: str) -> WorkflowPack; names() -> List[str].
  hscaffold.engine.orchestrator.pack.choice.choice.WorkflowPackChoice(packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None); DEFAULT = "default"; name_for(config: Optional[OrchestratorConfig]) -> str; choose(config: Optional[OrchestratorConfig]) -> WorkflowPack.
  hscaffold.engine.orchestrator.pack.run.run.WorkflowPackRun(pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None), an AsyncRunnable: execute() performs each step in order; done: List[str].
  hscaffold.engine.orchestrator.pack.kind.performer.StepPerformer(ABC): @abstractmethod async def perform(self, step: WorkflowStep) -> None.
  hscaffold.model.engine.orchestrator.pack.enums.StepKind (run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish).
  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack (name, version, engine, steps; engine_range(), kinds()); hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep (name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities).
  hscaffold.core.config.app.file.AppConfigFile().section(*keys) -> JsonValue.

### <a id="k09"></a>K09: Models: StepKind and WorkflowStep with their exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K11](#k11), [K12](#k12), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/pack/__init__.py`
- `src/hscaffold/model/engine/orchestrator/pack/enums.py`
- `src/hscaffold/model/engine/orchestrator/pack/step/__init__.py`
- `src/hscaffold/model/engine/orchestrator/pack/step/step.py`
- `src/hscaffold/model/engine/orchestrator/pack/step/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/pack/step/exception/workflow_step_exceptions.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/pack/test_enums.py tests/model/engine/orchestrator/pack/step -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.

**Brief:**

Create the model of the step kinds and of one workflow step, so that K01's tests pass. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), D54 layers (docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md), repository layout (docs/specs/03-technical/repository-layout.md).

- Follow AGENT.md 'Models (D37)' and 'Pydantic models': every field has Field(description=...) and a validate_&lt;field> field_validator(mode='before'), with no @classmethod. A bool is refused where a number is expected; strings are stripped. extra='forbid' and frozen=True.
- The model imports only hscaffold.model and hscaffold.core.exception, and never logs.
- Exceptions are grouped in step/exception/workflow_step_exceptions.py, the base first, then the others sorted by name. They are re-exported by a sorted __all__.
- @unique StrEnum in enums.py, with its members under Attributes:.
- Messages: one sentence per line, the first ending with '# noqa: E501' when there are two (exception-and-log-messages skill).
- Docstrings are Google style in British English, with banners as AGENT.md says.

Interface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.pack.enums (src/hscaffold/model/engine/orchestrator/pack/enums.py):
  @unique class StepKind(StrEnum): the step kinds the engine's code knows (D43, REQ-T06-14). Members, in this order:
    RUN_AGENT = "run-agent"
    RUN_COMMAND = "run-command"
    INTEGRATE_HANDOFFS = "integrate-handoffs"
    RUN_GATE = "run-gate"
    STOP_FOR_PERSON = "stop-for-person"
    COMMIT_AND_PUBLISH = "commit-and-publish"

Package hscaffold.model.engine.orchestrator.pack.step.exception (grouped file workflow_step_exceptions.py; __init__.py re-exports every class in a sorted __all__):
  class SEInvalidWorkflowStepException(SEInvalidModelException)   # SEInvalidModelException from hscaffold.core.exception
  Subclasses of SEInvalidWorkflowStepException, sorted: SEWorkflowStepFieldMisplaced, SEWorkflowStepInvalidAgentKind, SEWorkflowStepInvalidCapabilities, SEWorkflowStepInvalidKind, SEWorkflowStepInvalidMaxAgents, SEWorkflowStepInvalidMaxTurns, SEWorkflowStepInvalidName, SEWorkflowStepInvalidReasoning, SEWorkflowStepInvalidRounds, SEWorkflowStepInvalidTestsFirst, SEWorkflowStepInvalidTier, SEWorkflowStepInvalidTimeout, SEWorkflowStepInvalidTools
  Each is built as SEException is: (cause: str, action: str).

Module hscaffold.model.engine.orchestrator.pack.step.step (src/hscaffold/model/engine/orchestrator/pack/step/step.py):
  class WorkflowStep(BaseModel): one step of a workflow pack, provider-neutral.
    model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)
    NAME_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"
    MAX_TURNS_MIN: ClassVar[int] = 1
    MAX_AGENTS_MIN: ClassVar[int] = 1
    ROUNDS_MIN: ClassVar[int] = 0
    TIMEOUT_S_MIN: ClassVar[int] = 1
    AGENT_FIELDS: ClassVar[Tuple[str, ...]] = ("agent_kind", "tier", "reasoning", "max_turns", "max_agents", "tests_first", "tools", "capabilities")
    Fields (the data key is the kebab-case alias). Each has a validate_&lt;field> field_validator(mode="before") that raises its own exception, with a message reading "Invalid &lt;key>: {value!r}." then "Must ...":
      name: str, required, stripped, matching NAME_PATTERN -> SEWorkflowStepInvalidName
      kind: StepKind, required, a StepKind or its value; anything else -> SEWorkflowStepInvalidKind, whose message quotes the value and lists the six values
      agent_kind: Optional[AgentKind] = None -> SEWorkflowStepInvalidAgentKind
      tier: Optional[AgentTier] = None -> SEWorkflowStepInvalidTier
      reasoning: Optional[ReasoningLevel] = None -> SEWorkflowStepInvalidReasoning
      max_turns: Optional[int] = None, an int >= MAX_TURNS_MIN, bool refused -> SEWorkflowStepInvalidMaxTurns
      max_agents: Optional[int] = None, an int >= MAX_AGENTS_MIN, bool refused -> SEWorkflowStepInvalidMaxAgents
      rounds: Optional[int] = None, an int >= ROUNDS_MIN, bool refused -> SEWorkflowStepInvalidRounds
      timeout_s: Optional[int] = None, an int >= TIMEOUT_S_MIN, bool refused -> SEWorkflowStepInvalidTimeout
      tests_first: bool = False, None -> False, anything but a bool -> SEWorkflowStepInvalidTestsFirst
      tools: List[AgentTool] = [] (default_factory), None -> [], members or their values, each once -> SEWorkflowStepInvalidTools
      capabilities: List[AdapterCapability] = [] (default_factory), None -> [], members or their values, each once -> SEWorkflowStepInvalidCapabilities
    @model_validator(mode="after") validate_step(self) -> WorkflowStep: when kind is not StepKind.RUN_AGENT, any field of AGENT_FIELDS that differs from its default raises SEWorkflowStepFieldMisplaced. Its message names the field's kebab-case key and the kind.
    Unknown keys raise pydantic.ValidationError (extra="forbid").
  Imports: AgentKind, AgentTier, AgentTool from hscaffold.model.extension.adapter.ai.run.enums; AdapterCapability from hscaffold.model.extension.adapter.ai.enums; ReasoningLevel from hscaffold.model.extension.catalog.enums; StepKind from hscaffold.model.engine.orchestrator.pack.enums.

### <a id="k10"></a>K10: Config: the optional keys orchestrator.workflow and orchestrator.routing

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K17](#k17), [K14](#k14), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/orchestrator/config.py`
- `src/hscaffold/model/core/config/orchestrator/exception/__init__.py`
- `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`

**Done when:** `uv run pytest tests/model/core/config -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.

**Brief:**

Add the two optional keys of D43 to OrchestratorConfig, so that K03's tests pass and every existing test passes unchanged. Spec pages: D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), configuration page docs/technical/configuration.md (read only here), NFR-MAINT-10 (docs/specs/05-non-functional/maintainability.md).

- Keep every existing field, default and message.
- Add the fields, validators, ClassVar and exceptions of the interface, and update the class docstring's Attributes:.
- The model never logs.
- Keep the exceptions file sorted by name after its base, and __all__ sorted.
- routing gets its shape only: its behaviour, and its check against ai-tools, belong to T5.20.

Interface (the tests and the code meet on it): hscaffold.model.core.config.orchestrator.config.OrchestratorConfig(HarnessSection) keeps its fields, ClassVars and validators. It gains:
  NAME_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"   # a workflow pack or tool name, kebab-case
  workflow: Optional[str] = Field(default=None, description="The workflow pack the project's tickets run, default when absent.")   # key orchestrator.workflow
  routing: Optional[Dict[str, str]] = Field(default=None, description="The AI coding tool of each agent kind, absent unless written.")   # key orchestrator.routing
  @field_validator("workflow", mode="before") validate_workflow(cls, value: JsonValue) -> Optional[str]:
    None -> None. A str that, once stripped, matches NAME_PATTERN -> the stripped str. Anything else raises SEOrchestratorConfigInvalidWorkflow("Invalid orchestrator.workflow: {value!r}.", "Must be the kebab-case name of a workflow pack, such as default.").
  @field_validator("routing", mode="before") validate_routing(cls, value: JsonValue) -> Optional[Dict[str, str]]:
    None -> None. A non-empty dict whose keys are values of AgentKind (hscaffold.model.extension.adapter.ai.run.enums) and whose values are str matching NAME_PATTERN once stripped -> the dict with stripped values. Anything else raises SEOrchestratorConfigInvalidRouting("Invalid orchestrator.routing: ...", "Give a mapping of each agent kind to the name of a tool of ai-tools, such as {reviewer: codex}.").
  Notes: routing is only validated for its shape here. Its behaviour, and the check against ai-tools, belong to T5.20.
hscaffold.model.core.config.orchestrator.exception (file orchestrator_config_exceptions.py) adds two subclasses of SEInvalidOrchestratorConfigException, placed in sorted order with the others in the file and in __all__: SEOrchestratorConfigInvalidRouting ("Raised when the ``orchestrator.routing`` of harness.yaml is invalid.") and SEOrchestratorConfigInvalidWorkflow ("Raised when the ``orchestrator.workflow`` of harness.yaml is invalid.").

### <a id="k11"></a>K11: Model: WorkflowPack, its schema rules and the controls it cannot remove

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09) | [K13](#k13), [K15](#k15), [K17](#k17), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/pack/pack.py`
- `src/hscaffold/model/engine/orchestrator/pack/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/pack/exception/workflow_pack_exceptions.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/pack -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.

**Brief:**

Create the WorkflowPack model, so that K02's tests pass. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D54 (docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md).

- Reuse EngineRange of hscaffold.model.extension.registry.source.range.range for the engine range: do not write a second range parser.
- Follow AGENT.md 'Pydantic models' and 'Models (D37)':
  - imports only hscaffold.model and hscaffold.core.exception;
  - no logging;
  - no @classmethod;
  - grouped exceptions, the base first, re-exported in a sorted __all__.
- The person's controls have no key in the schema: extra='forbid' refuses any.
- The validator holds the order rules that make them unremovable. Write those rules in the class docstring's Notes:.
- Put the five control phrases of the interface in a ClassVar mapping, or write them inline in the messages, but keep them exactly as given: the tests assert them.

Interface (the tests and the code meet on it): Package hscaffold.model.engine.orchestrator.pack.exception (grouped file workflow_pack_exceptions.py; __init__.py re-exports in a sorted __all__):
  class SEInvalidWorkflowPackException(SEInvalidModelException)   # from hscaffold.core.exception
  Subclasses, sorted: SEWorkflowPackDuplicateStep, SEWorkflowPackInvalidEngine, SEWorkflowPackInvalidName, SEWorkflowPackInvalidSteps, SEWorkflowPackInvalidVersion, SEWorkflowPackRemovesControl. Each is built as (cause: str, action: str).

Module hscaffold.model.engine.orchestrator.pack.pack (src/hscaffold/model/engine/orchestrator/pack/pack.py):
  class WorkflowPack(BaseModel): a versioned workflow pack, data that names no provider, tool or model.
    model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)
    NAME_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"
    VERSION_PATTERN: ClassVar[str] = r"\d+(\.\d+)*"
    Fields:
      name: str, stripped, NAME_PATTERN -> SEWorkflowPackInvalidName
      version: str, stripped, VERSION_PATTERN (a non-str is refused) -> SEWorkflowPackInvalidVersion
      engine: str, the engine range text, validated and normalised through EngineRange(text=value) of hscaffold.model.extension.registry.source.range.range. A non-str, or any SEInvalidEngineRangeException, raises SEWorkflowPackInvalidEngine, whose message quotes the value.
      steps: List[WorkflowStep], a non-empty list of mappings or WorkflowStep -> SEWorkflowPackInvalidSteps when not a non-empty list. The errors of WorkflowStep propagate unchanged.
    Publicly exposed methods:
      def engine_range(self) -> EngineRange
      def kinds(self) -> List[StepKind]   # the kind of each step, in step order
    @model_validator(mode="after") validate_pack(self) -> WorkflowPack. It checks, in this order:
      1. Two steps share a name -> SEWorkflowPackDuplicateStep naming it.
      2. The last step is not the one and only COMMIT_AND_PUBLISH step -> SEWorkflowPackRemovesControl whose message holds "one commit per ticket".
      3. The step before the last is not STOP_FOR_PERSON -> SEWorkflowPackRemovesControl holding "the person's code review".
      4. A work step is an INTEGRATE_HANDOFFS step, or a RUN_AGENT step whose agent_kind is not AgentKind.PLANNER, AgentKind.REVIEWER or AgentKind.EXPLAINER (None counts as work). When a work step exists, let W be the index of the first one. No STOP_FOR_PERSON before W -> RemovesControl holding "the plan's approval". Then no RUN_GATE before W -> RemovesControl holding "the start rule".
      5. Let L be the index of the last work step (-1 when none). No RUN_GATE strictly between L and the step before the last -> RemovesControl holding "the project's checks".
    Any other step added anywhere else (another RUN_GATE, another reviewer RUN_AGENT) leaves the pack valid. Unknown keys at the pack or the step level (approve, start-rule, credit-check, max-cpu-percent, assignee, checks...) raise pydantic.ValidationError.
  Smallest valid pack: {name: tiny, version: "1", engine: ">=0.1", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}
  The default pack data, valid: name default, version "1", engine ">=0.1", steps in order:
    plan (run-agent, agent-kind planner, tier strong, reasoning high, max-turns 40)
    plan-approval (stop-for-person)
    start-gate (run-gate)
    waves (run-agent, max-agents 8, tests-first true)
    integrate (integrate-handoffs)
    done-check (run-gate, rounds 2)
    review (run-agent, agent-kind reviewer, tier strong, rounds 2)
    explain (run-agent, agent-kind explainer, tier mid)
    code-review (stop-for-person)
    finish (commit-and-publish)

Used from K09: hscaffold.model.engine.orchestrator.pack.enums.StepKind (RUN_AGENT 'run-agent', RUN_COMMAND 'run-command', INTEGRATE_HANDOFFS 'integrate-handoffs', RUN_GATE 'run-gate', STOP_FOR_PERSON 'stop-for-person', COMMIT_AND_PUBLISH 'commit-and-publish'). Also hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep, with kebab-case keys name, kind, agent-kind, tier, reasoning, max-turns, max-agents, rounds, timeout-s, tests-first, tools, capabilities, extra keys forbidden.

### <a id="k12"></a>K12: Engine: the workflow pack errors, the step-kind registry and the performer base

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K09](#k09) | [K13](#k13), [K15](#k15), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/pack/__init__.py`
- `src/hscaffold/engine/orchestrator/pack/exception/__init__.py`
- `src/hscaffold/engine/orchestrator/pack/exception/workflow_pack_errors.py`
- `src/hscaffold/engine/orchestrator/pack/kind/__init__.py`
- `src/hscaffold/engine/orchestrator/pack/kind/registry.py`
- `src/hscaffold/engine/orchestrator/pack/kind/performer.py`

**Done when:** `uv run pytest tests/engine/orchestrator/pack/kind tests/engine/orchestrator/pack/exception -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.

**Brief:**

Create the engine's step kinds in code: the registry of I-T06-01's step_kinds(), the abstract performer of a kind, and the error family of the packs. K04's tests must pass. Spec pages: I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D54 (docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md).

- The engine layer imports only engine, extension, core and model, never module or command.
- Follow AGENT.md: a logger as the last constructor argument, stored by the class itself; lazy log arguments; ERROR just before each raise; one class per file; banners; Google docstrings with Raises:.
- Grouped errors in workflow_pack_errors.py, the base first, then sorted, with a sorted __all__ in exception/__init__.py.

Interface (the tests and the code meet on it): Package hscaffold.engine.orchestrator.pack.exception (grouped file workflow_pack_errors.py; __init__.py re-exports in a sorted __all__):
  class SEWorkflowPackError(SEError)   # SEError from hscaffold.core.exception. "Base class for every error raised while reading or running a workflow pack."
  Subclasses of SEWorkflowPackError, EXIT_CODE inherited (ExitCode.FAILURE), each built as (cause: str, action: str):
    SEWorkflowPackEngineExcluded   # the pack's engine range excludes the running engine
    SEWorkflowPackInvalid          # the data fails the WorkflowPack schema
    SEWorkflowPackMissing          # no pack of that name
    SEWorkflowPackStepKindUnknown  # a step names a kind the registry lacks
    SEWorkflowPackStepUnperformed  # a run has no performer for a kind of its pack
    SEWorkflowPackUnreadable       # the file cannot be read or is not YAML

Module hscaffold.engine.orchestrator.pack.kind.registry (src/hscaffold/engine/orchestrator/pack/kind/registry.py):
  class StepKindRegistry: the registry of the step kinds the engine's code knows (I-T06-01 step_kinds()).
    KINDS: ClassVar[Tuple[StepKind, ...]] = (StepKind.RUN_AGENT, StepKind.RUN_COMMAND, StepKind.INTEGRATE_HANDOFFS, StepKind.RUN_GATE, StepKind.STOP_FOR_PERSON, StepKind.COMMIT_AND_PUBLISH)
    def __init__(self, logger: Optional[Logger] = None) -> None
    def step_kinds(self) -> List[StepKind]   # a new list, in KINDS order
    def require(self, name: str) -> StepKind   # the member whose value is name. Otherwise it logs at ERROR and raises SEWorkflowPackStepKindUnknown("Unknown step kind: {name!r}.", "Use one of run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish.")

Module hscaffold.engine.orchestrator.pack.kind.performer (src/hscaffold/engine/orchestrator/pack/kind/performer.py):
  class StepPerformer(ABC): what performs the steps of one kind for a pack run.
    @abstractmethod async def perform(self, step: WorkflowStep) -> None

Used: StepKind from hscaffold.model.engine.orchestrator.pack.enums (values run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish); WorkflowStep from hscaffold.model.engine.orchestrator.pack.step.step; ExitCode from hscaffold.core.exception.enums.

### <a id="k13"></a>K13: Engine: WorkflowPackFile reads and checks a workflow pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K11](#k11), [K12](#k12) | [K14](#k14), [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/pack/file/__init__.py`
- `src/hscaffold/engine/orchestrator/pack/file/file.py`

**Done when:** `uv run pytest tests/engine/orchestrator/pack/file -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.

**Brief:**

Create the reader of the workflow packs, so that K05's tests pass. Model it on ProviderCatalogFile (src/hscaffold/extension/catalog/provider/provider.py): a section of app.yaml, or a file &lt;name>.yaml of a folder. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D56 (docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md).

- Open files with encoding='utf-8', and parse with the yaml safe loader.
- Never log a value of the file, only paths, names and type names.
- ERROR just before each raise, and keep the cause (raise ... from error).
- One class, banners, docstrings with Raises:.
- pathlib only, so that it runs the same on Windows, macOS and Linux (NFR-PLAT-01).

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.file.file (src/hscaffold/engine/orchestrator/pack/file/file.py):
  class WorkflowPackFile: reads a workflow pack, a section of app.yaml or a file &lt;name>.yaml of a folder, and checks it against the schema and the running engine.
    SECTION: ClassVar[str] = "workflow-pack"
    SUFFIX: ClassVar[str] = ".yaml"
    def __init__(self, folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None) -> None
      folder None: the packs are the entries of the section workflow-pack of the shipped app.yaml, read through AppConfigFile() of hscaffold.core.config.app.file, only when a pack is asked for. Otherwise the packs are the files &lt;name>.yaml of folder.
      version: the running engine's version. None means PackageVersion().read() of hscaffold.core.terminal.version.version, read when a pack is checked.
    def path(self, name: str) -> Path   # folder / f"{name}.yaml", or the path of app.yaml when folder is None
    def names(self) -> List[str]   # the sorted names of the packs available
    def read(self, name: str) -> WorkflowPack
      1. Missing entry or file -> SEWorkflowPackMissing naming the pack.
      2. OSError, UnicodeDecodeError, yaml.YAMLError or SEAppConfigUnreadable -> SEWorkflowPackUnreadable, raised from error.
      3. Each raw step's 'kind' is checked through StepKindRegistry().require before the model -> SEWorkflowPackStepKindUnknown naming the kind.
      4. WorkflowPack.model_validate(data): any SEInvalidModelException or pydantic.ValidationError -> SEWorkflowPackInvalid naming the pack and holding the model error's message, raised from error. A pack whose name differs from the name asked -> SEWorkflowPackInvalid.
      5. Not pack.engine_range().contains(version) -> SEWorkflowPackEngineExcluded("Workflow pack {name} runs on engine {engine}, not on {version}.", "Update the pack, or use an engine its range holds.").
      Each failure is logged at ERROR just before its raise, with no value of the file.

Errors from hscaffold.engine.orchestrator.pack.exception: SEWorkflowPackEngineExcluded, SEWorkflowPackInvalid, SEWorkflowPackMissing, SEWorkflowPackStepKindUnknown, SEWorkflowPackUnreadable (all subclasses of SEWorkflowPackError(SEError)).
Model hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: fields name, version, engine (range text), steps (List[WorkflowStep]); methods engine_range() -> EngineRange, kinds() -> List[StepKind]. It refuses unknown keys (pydantic.ValidationError) and packs that remove a control (SEWorkflowPackRemovesControl).
File data: the pack mapping itself, kebab-case keys, for example {name: tiny, version: "1", engine: ">=0.1", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]} (the smallest valid pack).

### <a id="k15"></a>K15: Engine: WorkflowPackRun and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K11](#k11), [K12](#k12) | [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/pack/run/__init__.py`
- `src/hscaffold/engine/orchestrator/pack/run/run.py`
- `src/hscaffold/engine/orchestrator/pack/run/factory/__init__.py`
- `src/hscaffold/engine/orchestrator/pack/run/factory/factory.py`

**Done when:** `uv run pytest tests/engine/orchestrator/pack/run -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.

**Brief:**

Create the run of a workflow pack: each step goes to the performer of its kind, in the pack's order. K07's tests must pass. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md).

- AGENT.md 'Lifecycle and factories':
  - the run subclasses AsyncRunnable with exactly initialize, run and close, which take no arguments;
  - results go in attributes (done);
  - it is built only by WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]) in run/factory/, modelled on FixedCommandFactory (src/hscaffold/engine/orchestrator/run/command/factory/factory.py).
- Async methods are declared after the sync ones.
- Log INFO for each step performed and ERROR before the raise.
- Do not wire module/ticket into it: the module code stays unchanged in this ticket.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.run.run (src/hscaffold/engine/orchestrator/pack/run/run.py):
  class WorkflowPackRun(AsyncRunnable): runs the steps of one workflow pack, in order, each through the performer of its kind.
    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None) -> None
    Attributes: pack (WorkflowPack); performers (Dict[StepKind, StepPerformer], a copy); done (List[str], the names of the steps performed, in order, empty at first).
    async def initialize(self) -> None   # When a kind of pack.kinds() has no performer, it logs at ERROR and raises SEWorkflowPackStepUnperformed("No performer for step kind {kind}.", ...) naming the first such kind. Nothing is performed.
    async def run(self) -> None   # for each step of pack.steps in order: await performers[step.kind].perform(step), then append step.name to done. An exception of a performer propagates and the later steps are not performed.
    async def close(self) -> None   # releases nothing, safe after a failed or partial initialize
    execute() is AsyncRunnable's (hscaffold.core.runnable.asynchronous).

Module hscaffold.engine.orchestrator.pack.run.factory.factory (src/hscaffold/engine/orchestrator/pack/run/factory/factory.py):
  class WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]):   # RunnableFactory from hscaffold.core.runnable.factory.factory
    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None) -> None
    def create(self) -> WorkflowPackRun   # a new run each call, not initialised

Used:
  hscaffold.engine.orchestrator.pack.kind.performer.StepPerformer(ABC) with @abstractmethod async def perform(self, step: WorkflowStep) -> None.
  hscaffold.engine.orchestrator.pack.exception.SEWorkflowPackStepUnperformed (subclass of SEWorkflowPackError(SEError)).
  hscaffold.model.engine.orchestrator.pack.enums.StepKind: RUN_AGENT 'run-agent', RUN_COMMAND 'run-command', INTEGRATE_HANDOFFS 'integrate-handoffs', RUN_GATE 'run-gate', STOP_FOR_PERSON 'stop-for-person', COMMIT_AND_PUBLISH 'commit-and-publish'.
  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: name, version, engine, steps: List[WorkflowStep]; kinds() -> List[StepKind].
  hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep: name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities.
  Smallest valid pack: {name: tiny, version: "1", engine: ">=0.1", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}.

### <a id="k17"></a>K17: READMEs: the new model pack package and the orchestrator keys of model/core/config

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K09](#k09), [K10](#k10), [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/pack/README.md`
- `src/hscaffold/model/core/config/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/pack` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` print nothing.

**Brief:**

Write the README of the new package src/hscaffold/model/engine/orchestrator/pack/, and update src/hscaffold/model/core/config/README.md for the two new optional keys of OrchestratorConfig (TKT-29). Follow the readme skill (.claude/skills/readme/): the root README's header, the sections in order, prose on how it works, and a Mermaid class diagram. The pack README explains StepKind, WorkflowStep and WorkflowPack with their exceptions, and the rules that keep the person's controls (BR-F5-12). The config README adds workflow and routing to the OrchestratorConfig class of its diagram and to its prose. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Draw no graph and touch no .graphify/ folder: graphs are drawn when the phase ends. Where a graph would go, write the line the skill gives for it. Use plain British English and no em dash.

### <a id="k14"></a>K14: Engine: WorkflowPackChoice, default when the project says nothing

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K10](#k10), [K13](#k13) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/pack/choice/__init__.py`
- `src/hscaffold/engine/orchestrator/pack/choice/choice.py`

**Done when:** `uv run pytest tests/engine/orchestrator/pack/choice -n 2` passes, the shipped-pack case once K16 is integrated. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.

**Brief:**

Create the choice of a project's workflow pack, so that K06's tests pass. The shipped-pack case of K06 passes once K16 has added the section. Spec pages: UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md).

- Build WorkflowPackFile() without passing a logger (logger-not-passed).
- Log at DEBUG the decision, and at INFO the pack chosen.
- One class, banners, Google docstrings.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.choice.choice (src/hscaffold/engine/orchestrator/pack/choice/choice.py):
  class WorkflowPackChoice: chooses the workflow pack of a project's tickets.
    DEFAULT: ClassVar[str] = "default"
    def __init__(self, packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None) -> None   # WorkflowPackFile() (the shipped packs) when packs is None
    def name_for(self, config: Optional[OrchestratorConfig]) -> str   # DEFAULT when config is None or config.workflow is None, else config.workflow
    def choose(self, config: Optional[OrchestratorConfig]) -> WorkflowPack   # packs.read(name_for(config)). The errors of WorkflowPackFile.read propagate unchanged.

Used:
  hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None), with read(name) -> WorkflowPack raising SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid and SEWorkflowPackEngineExcluded of hscaffold.engine.orchestrator.pack.exception.
  hscaffold.model.core.config.orchestrator.config.OrchestratorConfig, with the new optional field workflow: Optional[str] = None (key orchestrator.workflow, kebab-case pack name) and routing: Optional[Dict[str, str]] = None.
  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack (name, version, engine, steps).
  Smallest valid pack data: {name: &lt;name>, version: "1", engine: ">=0.1", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}.

### <a id="k16"></a>K16: Data: the default workflow pack as the section workflow-pack of app.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K08](#k08), [K11](#k11), [K13](#k13), [K15](#k15) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/app.yaml`

**Done when:** `uv run pytest tests/engine/orchestrator/pack -n 2` passes, the default/ and choice/ tests included. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/core/config -n 2` still passes.

**Brief:**

Add the shipped default pack as the top-level section workflow-pack of src/hscaffold/conf/app.yaml, exactly as the interface gives it. D56 puts the engine's data in one app.yaml with a section per catalogue. Spec pages: D56 (docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md), REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- Place the section beside the other sections, and change nothing else in the file.
- Use kebab-case keys (D38).
- Name no provider, tool or model (BR-F5-13): no word of the vendor-words section.
- Add no limit the interface does not give: no timeout, tools or capabilities.

Interface (the tests and the code meet on it): Shipped data: src/hscaffold/conf/app.yaml gains a top-level section workflow-pack, whose entry default is this pack. Kebab-case keys; keys left out take the model's defaults.
  workflow-pack:
    default:
      name: default
      version: "1"
      engine: ">=0.1"
      steps:
        - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}
        - {name: plan-approval, kind: stop-for-person}
        - {name: start-gate, kind: run-gate}
        - {name: waves, kind: run-agent, max-agents: 8, tests-first: true}
        - {name: integrate, kind: integrate-handoffs}
        - {name: done-check, kind: run-gate, rounds: 2}
        - {name: review, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 2}
        - {name: explain, kind: run-agent, agent-kind: explainer, tier: mid}
        - {name: code-review, kind: stop-for-person}
        - {name: finish, kind: commit-and-publish}
  The waves step names no agent-kind or tier: each task runs on its own kind's tier (BR-F5-10). No step names a timeout, tools or capabilities: the engine keeps today's (D47).

Modules used:
  hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None); SECTION = "workflow-pack"; read(name: str) -> WorkflowPack; names() -> List[str].
  hscaffold.engine.orchestrator.pack.choice.choice.WorkflowPackChoice(packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None); DEFAULT = "default"; name_for(config: Optional[OrchestratorConfig]) -> str; choose(config: Optional[OrchestratorConfig]) -> WorkflowPack.
  hscaffold.engine.orchestrator.pack.run.run.WorkflowPackRun(pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None), an AsyncRunnable: execute() performs each step in order; done: List[str].
  hscaffold.engine.orchestrator.pack.kind.performer.StepPerformer(ABC): @abstractmethod async def perform(self, step: WorkflowStep) -> None.
  hscaffold.model.engine.orchestrator.pack.enums.StepKind (run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish).
  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack (name, version, engine, steps; engine_range(), kinds()); hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep (name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities).
  hscaffold.core.config.app.file.AppConfigFile().section(*keys) -> JsonValue.

### <a id="k18"></a>K18: README: the workflow packs of the orchestrator

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` prints nothing.

**Brief:**

Update src/hscaffold/engine/orchestrator/README.md for the new pack/ sub-package (TKT-29). Describe in prose and in its Mermaid diagram:
- the step kinds in code and their registry (StepKindRegistry.step_kinds(), I-T06-01);
- StepPerformer;
- WorkflowPackFile, which reads the section workflow-pack of app.yaml or a folder of &lt;name>.yaml files and checks the schema and the engine range;
- WorkflowPackChoice, with default when orchestrator.workflow is absent;
- WorkflowPackRun and its factory, which give each step to the performer of its kind;
- the error family SEWorkflowPackError.
Keep the existing sections, and follow the readme skill (.claude/skills/readme/). Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md). Touch no .graphify/ folder. Use plain British English and no em dash.

### <a id="k19"></a>K19: Docs: the workflow-pack section of conf and the two keys of the orchestrator section

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K10](#k10), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/README.md`
- `docs/technical/configuration.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` prints nothing. docs/technical/configuration.md lists orchestrator.workflow and orchestrator.routing under its orchestrator section.

**Brief:**

Document the new data and keys.
- In src/hscaffold/conf/README.md, add the section workflow-pack of app.yaml to the list of sections and to the prose: the shipped default pack, what it holds, and that it names no provider, tool or model (BR-F5-13). Keep the README's shape: readme skill, .claude/skills/readme/.
- In docs/technical/configuration.md, under '### orchestrator', add the optional keys workflow (the pack a project's tickets run, default when absent) and routing (the tool of each agent kind; its shape is checked now, its behaviour comes with T5.20). Say that a harness.yaml without them behaves as today (D47).
Spec pages: D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), D56 (docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md).
Mark the key names as Proposed, as D43 does. Touch no .graphify/ folder. Use plain British English and no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the StepKind enum and the WorkflowStep model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/orchestrator/pack/test_enums.py",
      "tests/model/engine/orchestrator/pack/step/test_step.py"
    ],
    "brief": "Write the tests of the step kinds as data and of one step of a workflow pack, before the code. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), D54 (docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md).\n\n- tests/model/engine/orchestrator/pack/test_enums.py holds one TestEnums class. It checks that StepKind has exactly the six members and values of the interface, in that order, and that every value is kebab-case.\n- tests/model/engine/orchestrator/pack/step/test_step.py holds one TestWorkflowStep class. It has the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). It also checks these behaviours:\n  - An unknown kind such as 'deploy' raises SEWorkflowStepInvalidKind, and str(error) holds 'deploy'.\n  - A bool is refused for max-turns, max-agents, rounds and timeout-s.\n  - Tools and capabilities must be distinct.\n  - An agent field (agent-kind, tier, reasoning, max-turns, max-agents, tests-first, tools, capabilities) on a step whose kind is not run-agent raises SEWorkflowStepFieldMisplaced, and the message names the kebab-case key.\n  - Data is given by its kebab-case keys (agent-kind, max-turns...).\n  - An unknown key, such as approve or skip-review, raises pydantic.ValidationError.\n- Use pytest.mark.parametrize for cases of one behaviour.\n- No mocks, no __init__.py, no docstrings needed.\n- Assert the specific exception.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.pack.enums (src/hscaffold/model/engine/orchestrator/pack/enums.py):\n  @unique class StepKind(StrEnum): the step kinds the engine's code knows (D43, REQ-T06-14). Members, in this order:\n    RUN_AGENT = \"run-agent\"\n    RUN_COMMAND = \"run-command\"\n    INTEGRATE_HANDOFFS = \"integrate-handoffs\"\n    RUN_GATE = \"run-gate\"\n    STOP_FOR_PERSON = \"stop-for-person\"\n    COMMIT_AND_PUBLISH = \"commit-and-publish\"\n\nPackage hscaffold.model.engine.orchestrator.pack.step.exception (grouped file workflow_step_exceptions.py; __init__.py re-exports every class in a sorted __all__):\n  class SEInvalidWorkflowStepException(SEInvalidModelException)   # SEInvalidModelException from hscaffold.core.exception\n  Subclasses of SEInvalidWorkflowStepException, sorted: SEWorkflowStepFieldMisplaced, SEWorkflowStepInvalidAgentKind, SEWorkflowStepInvalidCapabilities, SEWorkflowStepInvalidKind, SEWorkflowStepInvalidMaxAgents, SEWorkflowStepInvalidMaxTurns, SEWorkflowStepInvalidName, SEWorkflowStepInvalidReasoning, SEWorkflowStepInvalidRounds, SEWorkflowStepInvalidTestsFirst, SEWorkflowStepInvalidTier, SEWorkflowStepInvalidTimeout, SEWorkflowStepInvalidTools\n  Each is built as SEException is: (cause: str, action: str).\n\nModule hscaffold.model.engine.orchestrator.pack.step.step (src/hscaffold/model/engine/orchestrator/pack/step/step.py):\n  class WorkflowStep(BaseModel): one step of a workflow pack, provider-neutral.\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    NAME_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"\n    MAX_TURNS_MIN: ClassVar[int] = 1\n    MAX_AGENTS_MIN: ClassVar[int] = 1\n    ROUNDS_MIN: ClassVar[int] = 0\n    TIMEOUT_S_MIN: ClassVar[int] = 1\n    AGENT_FIELDS: ClassVar[Tuple[str, ...]] = (\"agent_kind\", \"tier\", \"reasoning\", \"max_turns\", \"max_agents\", \"tests_first\", \"tools\", \"capabilities\")\n    Fields (the data key is the kebab-case alias). Each has a validate_<field> field_validator(mode=\"before\") that raises its own exception, with a message reading \"Invalid <key>: {value!r}.\" then \"Must ...\":\n      name: str, required, stripped, matching NAME_PATTERN -> SEWorkflowStepInvalidName\n      kind: StepKind, required, a StepKind or its value; anything else -> SEWorkflowStepInvalidKind, whose message quotes the value and lists the six values\n      agent_kind: Optional[AgentKind] = None -> SEWorkflowStepInvalidAgentKind\n      tier: Optional[AgentTier] = None -> SEWorkflowStepInvalidTier\n      reasoning: Optional[ReasoningLevel] = None -> SEWorkflowStepInvalidReasoning\n      max_turns: Optional[int] = None, an int >= MAX_TURNS_MIN, bool refused -> SEWorkflowStepInvalidMaxTurns\n      max_agents: Optional[int] = None, an int >= MAX_AGENTS_MIN, bool refused -> SEWorkflowStepInvalidMaxAgents\n      rounds: Optional[int] = None, an int >= ROUNDS_MIN, bool refused -> SEWorkflowStepInvalidRounds\n      timeout_s: Optional[int] = None, an int >= TIMEOUT_S_MIN, bool refused -> SEWorkflowStepInvalidTimeout\n      tests_first: bool = False, None -> False, anything but a bool -> SEWorkflowStepInvalidTestsFirst\n      tools: List[AgentTool] = [] (default_factory), None -> [], members or their values, each once -> SEWorkflowStepInvalidTools\n      capabilities: List[AdapterCapability] = [] (default_factory), None -> [], members or their values, each once -> SEWorkflowStepInvalidCapabilities\n    @model_validator(mode=\"after\") validate_step(self) -> WorkflowStep: when kind is not StepKind.RUN_AGENT, any field of AGENT_FIELDS that differs from its default raises SEWorkflowStepFieldMisplaced. Its message names the field's kebab-case key and the kind.\n    Unknown keys raise pydantic.ValidationError (extra=\"forbid\").\n  Imports: AgentKind, AgentTier, AgentTool from hscaffold.model.extension.adapter.ai.run.enums; AdapterCapability from hscaffold.model.extension.adapter.ai.enums; ReasoningLevel from hscaffold.model.extension.catalog.enums; StepKind from hscaffold.model.engine.orchestrator.pack.enums.",
    "done_when": "Both files exist with one Test class each. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/model/engine/orchestrator/pack/test_enums.py tests/model/engine/orchestrator/pack/step -n 2` fails only because hscaffold.model.engine.orchestrator.pack does not exist yet.",
    "interface": "Module hscaffold.model.engine.orchestrator.pack.enums (src/hscaffold/model/engine/orchestrator/pack/enums.py):\n  @unique class StepKind(StrEnum): the step kinds the engine's code knows (D43, REQ-T06-14). Members, in this order:\n    RUN_AGENT = \"run-agent\"\n    RUN_COMMAND = \"run-command\"\n    INTEGRATE_HANDOFFS = \"integrate-handoffs\"\n    RUN_GATE = \"run-gate\"\n    STOP_FOR_PERSON = \"stop-for-person\"\n    COMMIT_AND_PUBLISH = \"commit-and-publish\"\n\nPackage hscaffold.model.engine.orchestrator.pack.step.exception (grouped file workflow_step_exceptions.py; __init__.py re-exports every class in a sorted __all__):\n  class SEInvalidWorkflowStepException(SEInvalidModelException)   # SEInvalidModelException from hscaffold.core.exception\n  Subclasses of SEInvalidWorkflowStepException, sorted: SEWorkflowStepFieldMisplaced, SEWorkflowStepInvalidAgentKind, SEWorkflowStepInvalidCapabilities, SEWorkflowStepInvalidKind, SEWorkflowStepInvalidMaxAgents, SEWorkflowStepInvalidMaxTurns, SEWorkflowStepInvalidName, SEWorkflowStepInvalidReasoning, SEWorkflowStepInvalidRounds, SEWorkflowStepInvalidTestsFirst, SEWorkflowStepInvalidTier, SEWorkflowStepInvalidTimeout, SEWorkflowStepInvalidTools\n  Each is built as SEException is: (cause: str, action: str).\n\nModule hscaffold.model.engine.orchestrator.pack.step.step (src/hscaffold/model/engine/orchestrator/pack/step/step.py):\n  class WorkflowStep(BaseModel): one step of a workflow pack, provider-neutral.\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    NAME_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"\n    MAX_TURNS_MIN: ClassVar[int] = 1\n    MAX_AGENTS_MIN: ClassVar[int] = 1\n    ROUNDS_MIN: ClassVar[int] = 0\n    TIMEOUT_S_MIN: ClassVar[int] = 1\n    AGENT_FIELDS: ClassVar[Tuple[str, ...]] = (\"agent_kind\", \"tier\", \"reasoning\", \"max_turns\", \"max_agents\", \"tests_first\", \"tools\", \"capabilities\")\n    Fields (the data key is the kebab-case alias). Each has a validate_<field> field_validator(mode=\"before\") that raises its own exception, with a message reading \"Invalid <key>: {value!r}.\" then \"Must ...\":\n      name: str, required, stripped, matching NAME_PATTERN -> SEWorkflowStepInvalidName\n      kind: StepKind, required, a StepKind or its value; anything else -> SEWorkflowStepInvalidKind, whose message quotes the value and lists the six values\n      agent_kind: Optional[AgentKind] = None -> SEWorkflowStepInvalidAgentKind\n      tier: Optional[AgentTier] = None -> SEWorkflowStepInvalidTier\n      reasoning: Optional[ReasoningLevel] = None -> SEWorkflowStepInvalidReasoning\n      max_turns: Optional[int] = None, an int >= MAX_TURNS_MIN, bool refused -> SEWorkflowStepInvalidMaxTurns\n      max_agents: Optional[int] = None, an int >= MAX_AGENTS_MIN, bool refused -> SEWorkflowStepInvalidMaxAgents\n      rounds: Optional[int] = None, an int >= ROUNDS_MIN, bool refused -> SEWorkflowStepInvalidRounds\n      timeout_s: Optional[int] = None, an int >= TIMEOUT_S_MIN, bool refused -> SEWorkflowStepInvalidTimeout\n      tests_first: bool = False, None -> False, anything but a bool -> SEWorkflowStepInvalidTestsFirst\n      tools: List[AgentTool] = [] (default_factory), None -> [], members or their values, each once -> SEWorkflowStepInvalidTools\n      capabilities: List[AdapterCapability] = [] (default_factory), None -> [], members or their values, each once -> SEWorkflowStepInvalidCapabilities\n    @model_validator(mode=\"after\") validate_step(self) -> WorkflowStep: when kind is not StepKind.RUN_AGENT, any field of AGENT_FIELDS that differs from its default raises SEWorkflowStepFieldMisplaced. Its message names the field's kebab-case key and the kind.\n    Unknown keys raise pydantic.ValidationError (extra=\"forbid\").\n  Imports: AgentKind, AgentTier, AgentTool from hscaffold.model.extension.adapter.ai.run.enums; AdapterCapability from hscaffold.model.extension.adapter.ai.enums; ReasoningLevel from hscaffold.model.extension.catalog.enums; StepKind from hscaffold.model.engine.orchestrator.pack.enums.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the WorkflowPack model and the person's controls it cannot remove",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/orchestrator/pack/pack/test_pack.py",
      "tests/model/engine/orchestrator/pack/pack/test_control.py",
      "tests/model/engine/orchestrator/pack/pack/helpers.py",
      "docs/tickets/T5.15/PLAN.md"
    ],
    "brief": "Write the tests of the workflow pack schema before the code. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D38 kebab-case keys (AGENT.md 'Data names').\n\n- helpers.py holds the shared data. It has a function that returns a fresh dict of a full valid pack, shaped as the default pack of the interface, and one for the smallest valid pack.\n- test_pack.py holds one TestWorkflowPack class with the six model tests of AGENT.md. It also checks these behaviours:\n  - An invalid name, an invalid version or an empty step list raises its own exception.\n  - An engine range that is no string, or holds an invalid clause (such as '~0.1'), raises SEWorkflowPackInvalidEngine.\n  - engine is normalised (spaces dropped), and engine_range() returns an EngineRange that contains '0.1.0'.\n  - kinds() gives the kinds of the steps in order.\n  - Two steps with the same name raise SEWorkflowPackDuplicateStep.\n- test_control.py holds one TestWorkflowPackControl class for BR-F5-12 (acceptance criterion 6 of the ticket).\n  - A pack that drops the plan-approval step is refused with SEWorkflowPackRemovesControl naming \"the plan's approval\".\n  - Dropping the final stop-for-person names \"the person's code review\".\n  - Two commit-and-publish steps, or one that is not last, name \"one commit per ticket\".\n  - Dropping the start gate names \"the start rule\".\n  - Dropping the done-check gate names \"the project's checks\".\n  - Keys that would turn a control off are refused with pydantic.ValidationError, at the pack or the step level: approve: {person: false}, start-rule: false, credit-check: false, max-cpu-percent: 100, assignee: false, checks: [].\n  - A pack that only adds a check is accepted: an extra run-gate step, or an extra reviewer run-agent step.\n- Parametrise the cases.\n- Import helpers by full path (tests.model.engine.orchestrator.pack.pack.helpers).\n\nInterface (the tests and the code meet on it): Package hscaffold.model.engine.orchestrator.pack.exception (grouped file workflow_pack_exceptions.py; __init__.py re-exports in a sorted __all__):\n  class SEInvalidWorkflowPackException(SEInvalidModelException)   # from hscaffold.core.exception\n  Subclasses, sorted: SEWorkflowPackDuplicateStep, SEWorkflowPackInvalidEngine, SEWorkflowPackInvalidName, SEWorkflowPackInvalidSteps, SEWorkflowPackInvalidVersion, SEWorkflowPackRemovesControl. Each is built as (cause: str, action: str).\n\nModule hscaffold.model.engine.orchestrator.pack.pack (src/hscaffold/model/engine/orchestrator/pack/pack.py):\n  class WorkflowPack(BaseModel): a versioned workflow pack, data that names no provider, tool or model.\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    NAME_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"\n    VERSION_PATTERN: ClassVar[str] = r\"\\d+(\\.\\d+)*\"\n    Fields:\n      name: str, stripped, NAME_PATTERN -> SEWorkflowPackInvalidName\n      version: str, stripped, VERSION_PATTERN (a non-str is refused) -> SEWorkflowPackInvalidVersion\n      engine: str, the engine range text, validated and normalised through EngineRange(text=value) of hscaffold.model.extension.registry.source.range.range. A non-str, or any SEInvalidEngineRangeException, raises SEWorkflowPackInvalidEngine, whose message quotes the value.\n      steps: List[WorkflowStep], a non-empty list of mappings or WorkflowStep -> SEWorkflowPackInvalidSteps when not a non-empty list. The errors of WorkflowStep propagate unchanged.\n    Publicly exposed methods:\n      def engine_range(self) -> EngineRange\n      def kinds(self) -> List[StepKind]   # the kind of each step, in step order\n    @model_validator(mode=\"after\") validate_pack(self) -> WorkflowPack. It checks, in this order:\n      1. Two steps share a name -> SEWorkflowPackDuplicateStep naming it.\n      2. The last step is not the one and only COMMIT_AND_PUBLISH step -> SEWorkflowPackRemovesControl whose message holds \"one commit per ticket\".\n      3. The step before the last is not STOP_FOR_PERSON -> SEWorkflowPackRemovesControl holding \"the person's code review\".\n      4. A work step is an INTEGRATE_HANDOFFS step, or a RUN_AGENT step whose agent_kind is not AgentKind.PLANNER, AgentKind.REVIEWER or AgentKind.EXPLAINER (None counts as work). When a work step exists, let W be the index of the first one. No STOP_FOR_PERSON before W -> RemovesControl holding \"the plan's approval\". Then no RUN_GATE before W -> RemovesControl holding \"the start rule\".\n      5. Let L be the index of the last work step (-1 when none). No RUN_GATE strictly between L and the step before the last -> RemovesControl holding \"the project's checks\".\n    Any other step added anywhere else (another RUN_GATE, another reviewer RUN_AGENT) leaves the pack valid. Unknown keys at the pack or the step level (approve, start-rule, credit-check, max-cpu-percent, assignee, checks...) raise pydantic.ValidationError.\n  Smallest valid pack: {name: tiny, version: \"1\", engine: \">=0.1\", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}\n  The default pack data, valid: name default, version \"1\", engine \">=0.1\", steps in order:\n    plan (run-agent, agent-kind planner, tier strong, reasoning high, max-turns 40)\n    plan-approval (stop-for-person)\n    start-gate (run-gate)\n    waves (run-agent, max-agents 8, tests-first true)\n    integrate (integrate-handoffs)\n    done-check (run-gate, rounds 2)\n    review (run-agent, agent-kind reviewer, tier strong, rounds 2)\n    explain (run-agent, agent-kind explainer, tier mid)\n    code-review (stop-for-person)\n    finish (commit-and-publish)\n\nUsed from K09: hscaffold.model.engine.orchestrator.pack.enums.StepKind (RUN_AGENT 'run-agent', RUN_COMMAND 'run-command', INTEGRATE_HANDOFFS 'integrate-handoffs', RUN_GATE 'run-gate', STOP_FOR_PERSON 'stop-for-person', COMMIT_AND_PUBLISH 'commit-and-publish'). Also hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep, with kebab-case keys name, kind, agent-kind, tier, reasoning, max-turns, max-agents, rounds, timeout-s, tests-first, tools, capabilities, extra keys forbidden.",
    "done_when": "The three files exist, with one Test class per test file. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/model/engine/orchestrator/pack/pack -n 2` fails only because the modules are missing.",
    "interface": "Package hscaffold.model.engine.orchestrator.pack.exception (grouped file workflow_pack_exceptions.py; __init__.py re-exports in a sorted __all__):\n  class SEInvalidWorkflowPackException(SEInvalidModelException)   # from hscaffold.core.exception\n  Subclasses, sorted: SEWorkflowPackDuplicateStep, SEWorkflowPackInvalidEngine, SEWorkflowPackInvalidName, SEWorkflowPackInvalidSteps, SEWorkflowPackInvalidVersion, SEWorkflowPackRemovesControl. Each is built as (cause: str, action: str).\n\nModule hscaffold.model.engine.orchestrator.pack.pack (src/hscaffold/model/engine/orchestrator/pack/pack.py):\n  class WorkflowPack(BaseModel): a versioned workflow pack, data that names no provider, tool or model.\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    NAME_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"\n    VERSION_PATTERN: ClassVar[str] = r\"\\d+(\\.\\d+)*\"\n    Fields:\n      name: str, stripped, NAME_PATTERN -> SEWorkflowPackInvalidName\n      version: str, stripped, VERSION_PATTERN (a non-str is refused) -> SEWorkflowPackInvalidVersion\n      engine: str, the engine range text, validated and normalised through EngineRange(text=value) of hscaffold.model.extension.registry.source.range.range. A non-str, or any SEInvalidEngineRangeException, raises SEWorkflowPackInvalidEngine, whose message quotes the value.\n      steps: List[WorkflowStep], a non-empty list of mappings or WorkflowStep -> SEWorkflowPackInvalidSteps when not a non-empty list. The errors of WorkflowStep propagate unchanged.\n    Publicly exposed methods:\n      def engine_range(self) -> EngineRange\n      def kinds(self) -> List[StepKind]   # the kind of each step, in step order\n    @model_validator(mode=\"after\") validate_pack(self) -> WorkflowPack. It checks, in this order:\n      1. Two steps share a name -> SEWorkflowPackDuplicateStep naming it.\n      2. The last step is not the one and only COMMIT_AND_PUBLISH step -> SEWorkflowPackRemovesControl whose message holds \"one commit per ticket\".\n      3. The step before the last is not STOP_FOR_PERSON -> SEWorkflowPackRemovesControl holding \"the person's code review\".\n      4. A work step is an INTEGRATE_HANDOFFS step, or a RUN_AGENT step whose agent_kind is not AgentKind.PLANNER, AgentKind.REVIEWER or AgentKind.EXPLAINER (None counts as work). When a work step exists, let W be the index of the first one. No STOP_FOR_PERSON before W -> RemovesControl holding \"the plan's approval\". Then no RUN_GATE before W -> RemovesControl holding \"the start rule\".\n      5. Let L be the index of the last work step (-1 when none). No RUN_GATE strictly between L and the step before the last -> RemovesControl holding \"the project's checks\".\n    Any other step added anywhere else (another RUN_GATE, another reviewer RUN_AGENT) leaves the pack valid. Unknown keys at the pack or the step level (approve, start-rule, credit-check, max-cpu-percent, assignee, checks...) raise pydantic.ValidationError.\n  Smallest valid pack: {name: tiny, version: \"1\", engine: \">=0.1\", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}\n  The default pack data, valid: name default, version \"1\", engine \">=0.1\", steps in order:\n    plan (run-agent, agent-kind planner, tier strong, reasoning high, max-turns 40)\n    plan-approval (stop-for-person)\n    start-gate (run-gate)\n    waves (run-agent, max-agents 8, tests-first true)\n    integrate (integrate-handoffs)\n    done-check (run-gate, rounds 2)\n    review (run-agent, agent-kind reviewer, tier strong, rounds 2)\n    explain (run-agent, agent-kind explainer, tier mid)\n    code-review (stop-for-person)\n    finish (commit-and-publish)\n\nUsed from K09: hscaffold.model.engine.orchestrator.pack.enums.StepKind (RUN_AGENT 'run-agent', RUN_COMMAND 'run-command', INTEGRATE_HANDOFFS 'integrate-handoffs', RUN_GATE 'run-gate', STOP_FOR_PERSON 'stop-for-person', COMMIT_AND_PUBLISH 'commit-and-publish'). Also hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep, with kebab-case keys name, kind, agent-kind, tier, reasoning, max-turns, max-agents, rounds, timeout-s, tests-first, tools, capabilities, extra keys forbidden.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the optional keys orchestrator.workflow and orchestrator.routing",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/orchestrator/test_config.py"
    ],
    "brief": "Add the tests of the two new optional keys to the existing TestOrchestratorConfig class. Keep every existing test unchanged: NFR-MAINT-10 (docs/specs/05-non-functional/maintainability.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Spec pages: D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), configuration page docs/technical/configuration.md.\n\nAdd test methods only, named as sentences. Cover:\n- OrchestratorConfig() and a section without the keys give workflow None and routing None (acceptance criterion 8).\n- workflow 'default' or ' quick ' is kept stripped.\n- workflow values '', 'Not Kebab', 3 or True raise SEOrchestratorConfigInvalidWorkflow.\n- routing {'reviewer': 'codex', 'implementer': 'claude-code'} is kept.\n- These routings raise SEOrchestratorConfigInvalidRouting:\n  - an empty mapping, or a list;\n  - a key that is no AgentKind value ('boss');\n  - a value that is empty or not kebab-case;\n  - a non-str value.\n- Data passed by the kebab-case keys (workflow, routing) through the same path the existing tests use to build the section.\nImport the exceptions from hscaffold.model.core.config.orchestrator.exception.\n\nInterface (the tests and the code meet on it): hscaffold.model.core.config.orchestrator.config.OrchestratorConfig(HarnessSection) keeps its fields, ClassVars and validators. It gains:\n  NAME_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"   # a workflow pack or tool name, kebab-case\n  workflow: Optional[str] = Field(default=None, description=\"The workflow pack the project's tickets run, default when absent.\")   # key orchestrator.workflow\n  routing: Optional[Dict[str, str]] = Field(default=None, description=\"The AI coding tool of each agent kind, absent unless written.\")   # key orchestrator.routing\n  @field_validator(\"workflow\", mode=\"before\") validate_workflow(cls, value: JsonValue) -> Optional[str]:\n    None -> None. A str that, once stripped, matches NAME_PATTERN -> the stripped str. Anything else raises SEOrchestratorConfigInvalidWorkflow(\"Invalid orchestrator.workflow: {value!r}.\", \"Must be the kebab-case name of a workflow pack, such as default.\").\n  @field_validator(\"routing\", mode=\"before\") validate_routing(cls, value: JsonValue) -> Optional[Dict[str, str]]:\n    None -> None. A non-empty dict whose keys are values of AgentKind (hscaffold.model.extension.adapter.ai.run.enums) and whose values are str matching NAME_PATTERN once stripped -> the dict with stripped values. Anything else raises SEOrchestratorConfigInvalidRouting(\"Invalid orchestrator.routing: ...\", \"Give a mapping of each agent kind to the name of a tool of ai-tools, such as {reviewer: codex}.\").\n  Notes: routing is only validated for its shape here. Its behaviour, and the check against ai-tools, belong to T5.20.\nhscaffold.model.core.config.orchestrator.exception (file orchestrator_config_exceptions.py) adds two subclasses of SEInvalidOrchestratorConfigException, placed in sorted order with the others in the file and in __all__: SEOrchestratorConfigInvalidRouting (\"Raised when the ``orchestrator.routing`` of harness.yaml is invalid.\") and SEOrchestratorConfigInvalidWorkflow (\"Raised when the ``orchestrator.workflow`` of harness.yaml is invalid.\").",
    "done_when": "`uv run pytest tests/convention -n 2` passes. The existing tests of tests/model/core/config/orchestrator/test_config.py are unchanged and still pass. The new ones fail only because the fields and exceptions are missing.",
    "interface": "hscaffold.model.core.config.orchestrator.config.OrchestratorConfig(HarnessSection) keeps its fields, ClassVars and validators. It gains:\n  NAME_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"   # a workflow pack or tool name, kebab-case\n  workflow: Optional[str] = Field(default=None, description=\"The workflow pack the project's tickets run, default when absent.\")   # key orchestrator.workflow\n  routing: Optional[Dict[str, str]] = Field(default=None, description=\"The AI coding tool of each agent kind, absent unless written.\")   # key orchestrator.routing\n  @field_validator(\"workflow\", mode=\"before\") validate_workflow(cls, value: JsonValue) -> Optional[str]:\n    None -> None. A str that, once stripped, matches NAME_PATTERN -> the stripped str. Anything else raises SEOrchestratorConfigInvalidWorkflow(\"Invalid orchestrator.workflow: {value!r}.\", \"Must be the kebab-case name of a workflow pack, such as default.\").\n  @field_validator(\"routing\", mode=\"before\") validate_routing(cls, value: JsonValue) -> Optional[Dict[str, str]]:\n    None -> None. A non-empty dict whose keys are values of AgentKind (hscaffold.model.extension.adapter.ai.run.enums) and whose values are str matching NAME_PATTERN once stripped -> the dict with stripped values. Anything else raises SEOrchestratorConfigInvalidRouting(\"Invalid orchestrator.routing: ...\", \"Give a mapping of each agent kind to the name of a tool of ai-tools, such as {reviewer: codex}.\").\n  Notes: routing is only validated for its shape here. Its behaviour, and the check against ai-tools, belong to T5.20.\nhscaffold.model.core.config.orchestrator.exception (file orchestrator_config_exceptions.py) adds two subclasses of SEInvalidOrchestratorConfigException, placed in sorted order with the others in the file and in __all__: SEOrchestratorConfigInvalidRouting (\"Raised when the ``orchestrator.routing`` of harness.yaml is invalid.\") and SEOrchestratorConfigInvalidWorkflow (\"Raised when the ``orchestrator.workflow`` of harness.yaml is invalid.\").",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the step-kind registry, the step performer base and the engine errors",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/pack/kind/test_registry.py",
      "tests/engine/orchestrator/pack/exception/test_workflow_pack_errors.py"
    ],
    "brief": "Write the tests of the registry of step kinds (acceptance criterion 1 of the ticket) and of the workflow pack error family. Spec pages: I-T06-01 step_kinds() (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md).\n\n- test_registry.py holds TestStepKindRegistry. It checks these behaviours:\n  - step_kinds() returns exactly the six kinds, in KINDS order, as a new list: changing it leaves the next call unchanged.\n  - require() of each value returns its member.\n  - require('deploy') raises SEWorkflowPackStepKindUnknown, with 'deploy' and every known value in str(error).\n  - StepPerformer cannot be instantiated without perform.\n- test_workflow_pack_errors.py holds TestWorkflowPackErrors. It checks that each error subclasses SEWorkflowPackError, which subclasses SEError. It also checks that their exit code is ExitCode.FAILURE, that cause and action read back, and that __all__ of the package is sorted and lists the seven classes.\n\nInterface (the tests and the code meet on it): Package hscaffold.engine.orchestrator.pack.exception (grouped file workflow_pack_errors.py; __init__.py re-exports in a sorted __all__):\n  class SEWorkflowPackError(SEError)   # SEError from hscaffold.core.exception. \"Base class for every error raised while reading or running a workflow pack.\"\n  Subclasses of SEWorkflowPackError, EXIT_CODE inherited (ExitCode.FAILURE), each built as (cause: str, action: str):\n    SEWorkflowPackEngineExcluded   # the pack's engine range excludes the running engine\n    SEWorkflowPackInvalid          # the data fails the WorkflowPack schema\n    SEWorkflowPackMissing          # no pack of that name\n    SEWorkflowPackStepKindUnknown  # a step names a kind the registry lacks\n    SEWorkflowPackStepUnperformed  # a run has no performer for a kind of its pack\n    SEWorkflowPackUnreadable       # the file cannot be read or is not YAML\n\nModule hscaffold.engine.orchestrator.pack.kind.registry (src/hscaffold/engine/orchestrator/pack/kind/registry.py):\n  class StepKindRegistry: the registry of the step kinds the engine's code knows (I-T06-01 step_kinds()).\n    KINDS: ClassVar[Tuple[StepKind, ...]] = (StepKind.RUN_AGENT, StepKind.RUN_COMMAND, StepKind.INTEGRATE_HANDOFFS, StepKind.RUN_GATE, StepKind.STOP_FOR_PERSON, StepKind.COMMIT_AND_PUBLISH)\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def step_kinds(self) -> List[StepKind]   # a new list, in KINDS order\n    def require(self, name: str) -> StepKind   # the member whose value is name. Otherwise it logs at ERROR and raises SEWorkflowPackStepKindUnknown(\"Unknown step kind: {name!r}.\", \"Use one of run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish.\")\n\nModule hscaffold.engine.orchestrator.pack.kind.performer (src/hscaffold/engine/orchestrator/pack/kind/performer.py):\n  class StepPerformer(ABC): what performs the steps of one kind for a pack run.\n    @abstractmethod async def perform(self, step: WorkflowStep) -> None\n\nUsed: StepKind from hscaffold.model.engine.orchestrator.pack.enums (values run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish); WorkflowStep from hscaffold.model.engine.orchestrator.pack.step.step; ExitCode from hscaffold.core.exception.enums.",
    "done_when": "`uv run pytest tests/convention -n 2` passes. `uv run pytest tests/engine/orchestrator/pack/kind tests/engine/orchestrator/pack/exception -n 2` fails only because the modules are missing.",
    "interface": "Package hscaffold.engine.orchestrator.pack.exception (grouped file workflow_pack_errors.py; __init__.py re-exports in a sorted __all__):\n  class SEWorkflowPackError(SEError)   # SEError from hscaffold.core.exception. \"Base class for every error raised while reading or running a workflow pack.\"\n  Subclasses of SEWorkflowPackError, EXIT_CODE inherited (ExitCode.FAILURE), each built as (cause: str, action: str):\n    SEWorkflowPackEngineExcluded   # the pack's engine range excludes the running engine\n    SEWorkflowPackInvalid          # the data fails the WorkflowPack schema\n    SEWorkflowPackMissing          # no pack of that name\n    SEWorkflowPackStepKindUnknown  # a step names a kind the registry lacks\n    SEWorkflowPackStepUnperformed  # a run has no performer for a kind of its pack\n    SEWorkflowPackUnreadable       # the file cannot be read or is not YAML\n\nModule hscaffold.engine.orchestrator.pack.kind.registry (src/hscaffold/engine/orchestrator/pack/kind/registry.py):\n  class StepKindRegistry: the registry of the step kinds the engine's code knows (I-T06-01 step_kinds()).\n    KINDS: ClassVar[Tuple[StepKind, ...]] = (StepKind.RUN_AGENT, StepKind.RUN_COMMAND, StepKind.INTEGRATE_HANDOFFS, StepKind.RUN_GATE, StepKind.STOP_FOR_PERSON, StepKind.COMMIT_AND_PUBLISH)\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def step_kinds(self) -> List[StepKind]   # a new list, in KINDS order\n    def require(self, name: str) -> StepKind   # the member whose value is name. Otherwise it logs at ERROR and raises SEWorkflowPackStepKindUnknown(\"Unknown step kind: {name!r}.\", \"Use one of run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish.\")\n\nModule hscaffold.engine.orchestrator.pack.kind.performer (src/hscaffold/engine/orchestrator/pack/kind/performer.py):\n  class StepPerformer(ABC): what performs the steps of one kind for a pack run.\n    @abstractmethod async def perform(self, step: WorkflowStep) -> None\n\nUsed: StepKind from hscaffold.model.engine.orchestrator.pack.enums (values run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish); WorkflowStep from hscaffold.model.engine.orchestrator.pack.step.step; ExitCode from hscaffold.core.exception.enums.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: WorkflowPackFile reads, validates and range-checks a pack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/pack/file/test_file.py",
      "tests/engine/orchestrator/pack/file/helpers.py"
    ],
    "brief": "Write the tests of the reader of workflow packs (acceptance criterion 2 of the ticket). Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D56 (docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md).\n\nUse real files in tmp_path folders, written with yaml.safe_dump and encoding='utf-8'. Put the pack dicts and the writer function in helpers.py. Do not read the shipped app.yaml here: that is K08's. One TestWorkflowPackFile class. Cover:\n- read('tiny') of a folder holding tiny.yaml returns the WorkflowPack.\n- names() is sorted.\n- path('tiny') is folder/tiny.yaml.\n- A missing name raises SEWorkflowPackMissing naming it.\n- An unreadable or non-YAML file raises SEWorkflowPackUnreadable.\n- A step kind 'deploy' raises SEWorkflowPackStepKindUnknown with 'deploy' in str(error).\n- A pack whose engine range '>=99' excludes version '0.1.0' (given to the constructor) raises SEWorkflowPackEngineExcluded. Its message holds both '>=99' and '0.1.0'.\n- The same pack with '>=0.1' is read.\n- A pack that drops its code-review step, or holds an unknown key such as credit-check, raises SEWorkflowPackInvalid naming the pack.\n- A pack whose name differs from its file name raises SEWorkflowPackInvalid.\n- On Windows, macOS and Linux alike: use pathlib only.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.file.file (src/hscaffold/engine/orchestrator/pack/file/file.py):\n  class WorkflowPackFile: reads a workflow pack, a section of app.yaml or a file <name>.yaml of a folder, and checks it against the schema and the running engine.\n    SECTION: ClassVar[str] = \"workflow-pack\"\n    SUFFIX: ClassVar[str] = \".yaml\"\n    def __init__(self, folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None) -> None\n      folder None: the packs are the entries of the section workflow-pack of the shipped app.yaml, read through AppConfigFile() of hscaffold.core.config.app.file, only when a pack is asked for. Otherwise the packs are the files <name>.yaml of folder.\n      version: the running engine's version. None means PackageVersion().read() of hscaffold.core.terminal.version.version, read when a pack is checked.\n    def path(self, name: str) -> Path   # folder / f\"{name}.yaml\", or the path of app.yaml when folder is None\n    def names(self) -> List[str]   # the sorted names of the packs available\n    def read(self, name: str) -> WorkflowPack\n      1. Missing entry or file -> SEWorkflowPackMissing naming the pack.\n      2. OSError, UnicodeDecodeError, yaml.YAMLError or SEAppConfigUnreadable -> SEWorkflowPackUnreadable, raised from error.\n      3. Each raw step's 'kind' is checked through StepKindRegistry().require before the model -> SEWorkflowPackStepKindUnknown naming the kind.\n      4. WorkflowPack.model_validate(data): any SEInvalidModelException or pydantic.ValidationError -> SEWorkflowPackInvalid naming the pack and holding the model error's message, raised from error. A pack whose name differs from the name asked -> SEWorkflowPackInvalid.\n      5. Not pack.engine_range().contains(version) -> SEWorkflowPackEngineExcluded(\"Workflow pack {name} runs on engine {engine}, not on {version}.\", \"Update the pack, or use an engine its range holds.\").\n      Each failure is logged at ERROR just before its raise, with no value of the file.\n\nErrors from hscaffold.engine.orchestrator.pack.exception: SEWorkflowPackEngineExcluded, SEWorkflowPackInvalid, SEWorkflowPackMissing, SEWorkflowPackStepKindUnknown, SEWorkflowPackUnreadable (all subclasses of SEWorkflowPackError(SEError)).\nModel hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: fields name, version, engine (range text), steps (List[WorkflowStep]); methods engine_range() -> EngineRange, kinds() -> List[StepKind]. It refuses unknown keys (pydantic.ValidationError) and packs that remove a control (SEWorkflowPackRemovesControl).\nFile data: the pack mapping itself, kebab-case keys, for example {name: tiny, version: \"1\", engine: \">=0.1\", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]} (the smallest valid pack).",
    "done_when": "`uv run pytest tests/convention -n 2` passes. `uv run pytest tests/engine/orchestrator/pack/file -n 2` fails only because the modules are missing.",
    "interface": "Module hscaffold.engine.orchestrator.pack.file.file (src/hscaffold/engine/orchestrator/pack/file/file.py):\n  class WorkflowPackFile: reads a workflow pack, a section of app.yaml or a file <name>.yaml of a folder, and checks it against the schema and the running engine.\n    SECTION: ClassVar[str] = \"workflow-pack\"\n    SUFFIX: ClassVar[str] = \".yaml\"\n    def __init__(self, folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None) -> None\n      folder None: the packs are the entries of the section workflow-pack of the shipped app.yaml, read through AppConfigFile() of hscaffold.core.config.app.file, only when a pack is asked for. Otherwise the packs are the files <name>.yaml of folder.\n      version: the running engine's version. None means PackageVersion().read() of hscaffold.core.terminal.version.version, read when a pack is checked.\n    def path(self, name: str) -> Path   # folder / f\"{name}.yaml\", or the path of app.yaml when folder is None\n    def names(self) -> List[str]   # the sorted names of the packs available\n    def read(self, name: str) -> WorkflowPack\n      1. Missing entry or file -> SEWorkflowPackMissing naming the pack.\n      2. OSError, UnicodeDecodeError, yaml.YAMLError or SEAppConfigUnreadable -> SEWorkflowPackUnreadable, raised from error.\n      3. Each raw step's 'kind' is checked through StepKindRegistry().require before the model -> SEWorkflowPackStepKindUnknown naming the kind.\n      4. WorkflowPack.model_validate(data): any SEInvalidModelException or pydantic.ValidationError -> SEWorkflowPackInvalid naming the pack and holding the model error's message, raised from error. A pack whose name differs from the name asked -> SEWorkflowPackInvalid.\n      5. Not pack.engine_range().contains(version) -> SEWorkflowPackEngineExcluded(\"Workflow pack {name} runs on engine {engine}, not on {version}.\", \"Update the pack, or use an engine its range holds.\").\n      Each failure is logged at ERROR just before its raise, with no value of the file.\n\nErrors from hscaffold.engine.orchestrator.pack.exception: SEWorkflowPackEngineExcluded, SEWorkflowPackInvalid, SEWorkflowPackMissing, SEWorkflowPackStepKindUnknown, SEWorkflowPackUnreadable (all subclasses of SEWorkflowPackError(SEError)).\nModel hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: fields name, version, engine (range text), steps (List[WorkflowStep]); methods engine_range() -> EngineRange, kinds() -> List[StepKind]. It refuses unknown keys (pydantic.ValidationError) and packs that remove a control (SEWorkflowPackRemovesControl).\nFile data: the pack mapping itself, kebab-case keys, for example {name: tiny, version: \"1\", engine: \">=0.1\", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]} (the smallest valid pack).",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: WorkflowPackChoice gives default to a project that says nothing",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/pack/choice/test_choice.py"
    ],
    "brief": "Write the tests of the choice of a project's workflow pack (acceptance criteria 3 and 8 of the ticket). Spec pages: UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md).\n\nOne TestWorkflowPackChoice class. Use a WorkflowPackFile over a tmp_path folder holding default.yaml and quick.yaml, written with yaml.safe_dump in the test, version '0.1.0'. Cover:\n- name_for(None) and name_for(OrchestratorConfig()) are 'default'.\n- name_for(OrchestratorConfig(workflow='quick')) is 'quick'.\n- choose(None) returns the pack named default.\n- choose with workflow 'quick' returns quick.\n- choose with workflow 'absent' raises SEWorkflowPackMissing.\n- WorkflowPackChoice() with no argument reads the shipped packs: choose(None).name == 'default'. Mark this case as reading the shipped app.yaml.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.choice.choice (src/hscaffold/engine/orchestrator/pack/choice/choice.py):\n  class WorkflowPackChoice: chooses the workflow pack of a project's tickets.\n    DEFAULT: ClassVar[str] = \"default\"\n    def __init__(self, packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None) -> None   # WorkflowPackFile() (the shipped packs) when packs is None\n    def name_for(self, config: Optional[OrchestratorConfig]) -> str   # DEFAULT when config is None or config.workflow is None, else config.workflow\n    def choose(self, config: Optional[OrchestratorConfig]) -> WorkflowPack   # packs.read(name_for(config)). The errors of WorkflowPackFile.read propagate unchanged.\n\nUsed:\n  hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None), with read(name) -> WorkflowPack raising SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid and SEWorkflowPackEngineExcluded of hscaffold.engine.orchestrator.pack.exception.\n  hscaffold.model.core.config.orchestrator.config.OrchestratorConfig, with the new optional field workflow: Optional[str] = None (key orchestrator.workflow, kebab-case pack name) and routing: Optional[Dict[str, str]] = None.\n  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack (name, version, engine, steps).\n  Smallest valid pack data: {name: <name>, version: \"1\", engine: \">=0.1\", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}.",
    "done_when": "`uv run pytest tests/convention -n 2` passes. `uv run pytest tests/engine/orchestrator/pack/choice -n 2` fails only because the modules are missing.",
    "interface": "Module hscaffold.engine.orchestrator.pack.choice.choice (src/hscaffold/engine/orchestrator/pack/choice/choice.py):\n  class WorkflowPackChoice: chooses the workflow pack of a project's tickets.\n    DEFAULT: ClassVar[str] = \"default\"\n    def __init__(self, packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None) -> None   # WorkflowPackFile() (the shipped packs) when packs is None\n    def name_for(self, config: Optional[OrchestratorConfig]) -> str   # DEFAULT when config is None or config.workflow is None, else config.workflow\n    def choose(self, config: Optional[OrchestratorConfig]) -> WorkflowPack   # packs.read(name_for(config)). The errors of WorkflowPackFile.read propagate unchanged.\n\nUsed:\n  hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None), with read(name) -> WorkflowPack raising SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid and SEWorkflowPackEngineExcluded of hscaffold.engine.orchestrator.pack.exception.\n  hscaffold.model.core.config.orchestrator.config.OrchestratorConfig, with the new optional field workflow: Optional[str] = None (key orchestrator.workflow, kebab-case pack name) and routing: Optional[Dict[str, str]] = None.\n  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack (name, version, engine, steps).\n  Smallest valid pack data: {name: <name>, version: \"1\", engine: \">=0.1\", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: WorkflowPackRun walks a pack's steps and its factory",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/pack/run/test_run.py",
      "tests/engine/orchestrator/pack/run/stand_in_performer.py",
      "tests/engine/orchestrator/pack/run/factory/test_factory.py"
    ],
    "brief": "Write the tests of the run of a workflow pack through performers, the stand-in runner of REQ-T06-14's tests section. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md).\n\n- stand_in_performer.py holds one StandInPerformer(StepPerformer) class. It appends each performed step to a shared list, and it can be told to raise on a step name.\n- test_run.py holds TestWorkflowPackRun. It covers these behaviours:\n  - execute() performs every step in order, each through the performer of its kind, and done lists the names in order.\n  - A pack with a kind that has no performer raises SEWorkflowPackStepUnperformed from execute(), naming the kind, and performs nothing.\n  - A performer that raises stops the run: the later steps are not performed, done holds only those before it, and the error propagates.\n  - close() after a failed initialize raises nothing.\n- test_factory.py holds TestWorkflowPackRunFactory: create() returns a new, not initialised WorkflowPackRun each call, with the pack and performers given.\n- Run coroutines through asyncio.run (no async tests, the async-test rule).\n- Build packs with WorkflowPack.model_validate on dicts; the smallest valid pack is given in the interface.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.run.run (src/hscaffold/engine/orchestrator/pack/run/run.py):\n  class WorkflowPackRun(AsyncRunnable): runs the steps of one workflow pack, in order, each through the performer of its kind.\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None) -> None\n    Attributes: pack (WorkflowPack); performers (Dict[StepKind, StepPerformer], a copy); done (List[str], the names of the steps performed, in order, empty at first).\n    async def initialize(self) -> None   # When a kind of pack.kinds() has no performer, it logs at ERROR and raises SEWorkflowPackStepUnperformed(\"No performer for step kind {kind}.\", ...) naming the first such kind. Nothing is performed.\n    async def run(self) -> None   # for each step of pack.steps in order: await performers[step.kind].perform(step), then append step.name to done. An exception of a performer propagates and the later steps are not performed.\n    async def close(self) -> None   # releases nothing, safe after a failed or partial initialize\n    execute() is AsyncRunnable's (hscaffold.core.runnable.asynchronous).\n\nModule hscaffold.engine.orchestrator.pack.run.factory.factory (src/hscaffold/engine/orchestrator/pack/run/factory/factory.py):\n  class WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]):   # RunnableFactory from hscaffold.core.runnable.factory.factory\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None) -> None\n    def create(self) -> WorkflowPackRun   # a new run each call, not initialised\n\nUsed:\n  hscaffold.engine.orchestrator.pack.kind.performer.StepPerformer(ABC) with @abstractmethod async def perform(self, step: WorkflowStep) -> None.\n  hscaffold.engine.orchestrator.pack.exception.SEWorkflowPackStepUnperformed (subclass of SEWorkflowPackError(SEError)).\n  hscaffold.model.engine.orchestrator.pack.enums.StepKind: RUN_AGENT 'run-agent', RUN_COMMAND 'run-command', INTEGRATE_HANDOFFS 'integrate-handoffs', RUN_GATE 'run-gate', STOP_FOR_PERSON 'stop-for-person', COMMIT_AND_PUBLISH 'commit-and-publish'.\n  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: name, version, engine, steps: List[WorkflowStep]; kinds() -> List[StepKind].\n  hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep: name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities.\n  Smallest valid pack: {name: tiny, version: \"1\", engine: \">=0.1\", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}.",
    "done_when": "`uv run pytest tests/convention -n 2` passes. `uv run pytest tests/engine/orchestrator/pack/run -n 2` fails only because the modules are missing.",
    "interface": "Module hscaffold.engine.orchestrator.pack.run.run (src/hscaffold/engine/orchestrator/pack/run/run.py):\n  class WorkflowPackRun(AsyncRunnable): runs the steps of one workflow pack, in order, each through the performer of its kind.\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None) -> None\n    Attributes: pack (WorkflowPack); performers (Dict[StepKind, StepPerformer], a copy); done (List[str], the names of the steps performed, in order, empty at first).\n    async def initialize(self) -> None   # When a kind of pack.kinds() has no performer, it logs at ERROR and raises SEWorkflowPackStepUnperformed(\"No performer for step kind {kind}.\", ...) naming the first such kind. Nothing is performed.\n    async def run(self) -> None   # for each step of pack.steps in order: await performers[step.kind].perform(step), then append step.name to done. An exception of a performer propagates and the later steps are not performed.\n    async def close(self) -> None   # releases nothing, safe after a failed or partial initialize\n    execute() is AsyncRunnable's (hscaffold.core.runnable.asynchronous).\n\nModule hscaffold.engine.orchestrator.pack.run.factory.factory (src/hscaffold/engine/orchestrator/pack/run/factory/factory.py):\n  class WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]):   # RunnableFactory from hscaffold.core.runnable.factory.factory\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None) -> None\n    def create(self) -> WorkflowPackRun   # a new run each call, not initialised\n\nUsed:\n  hscaffold.engine.orchestrator.pack.kind.performer.StepPerformer(ABC) with @abstractmethod async def perform(self, step: WorkflowStep) -> None.\n  hscaffold.engine.orchestrator.pack.exception.SEWorkflowPackStepUnperformed (subclass of SEWorkflowPackError(SEError)).\n  hscaffold.model.engine.orchestrator.pack.enums.StepKind: RUN_AGENT 'run-agent', RUN_COMMAND 'run-command', INTEGRATE_HANDOFFS 'integrate-handoffs', RUN_GATE 'run-gate', STOP_FOR_PERSON 'stop-for-person', COMMIT_AND_PUBLISH 'commit-and-publish'.\n  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: name, version, engine, steps: List[WorkflowStep]; kinds() -> List[StepKind].\n  hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep: name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities.\n  Smallest valid pack: {name: tiny, version: \"1\", engine: \">=0.1\", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests: the shipped default pack reproduces today's flow and names no provider, tool or model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/pack/default/test_flow.py",
      "tests/engine/orchestrator/pack/default/test_parity.py",
      "tests/engine/orchestrator/pack/default/test_neutral.py",
      "tests/engine/orchestrator/pack/default/stand_in_recorder.py"
    ],
    "brief": "Write the tests of the default pack shipped in src/hscaffold/conf/app.yaml, section workflow-pack.default. They cover acceptance criteria 3, 4, 5 and 7 of the ticket. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), NFR-MAINT-10 (docs/specs/05-non-functional/maintainability.md).\n\n- stand_in_recorder.py holds StandInRecorder(StepPerformer). It records each step as a tuple: kind, name, agent_kind, tier, reasoning, max_turns, max_agents, rounds, tests_first.\n- test_flow.py holds TestDefaultFlow. It reads WorkflowPackFile().read('default') (the shipped pack, the installed engine version) and checks the exact step list of the interface (AC4):\n  - planning on the strong tier with high reasoning and 40 turns;\n  - the plan approval, then the start gate;\n  - tests first: waves with tests-first and at most 8 agents;\n  - integration, then the done check with 2 rounds;\n  - the review on the strong tier with 2 rounds, then the explainer;\n  - the person's code review, then one commit-and-publish, last.\n- test_parity.py holds TestDefaultParity (AC5). It runs the default pack with WorkflowPackRun and a recorder for every kind, through asyncio.run. It compares the recorded steps, their order and their limits with a sequence built in the test from today's code, the run without packs:\n  - AgentRunRequestBuilder.KIND_TIERS (hscaffold.engine.orchestrator.run.agent.request) for planner, reviewer and explainer;\n  - OrchestratorConfig().max_agents (8) for the waves;\n  - TicketReview.FIX_ROUNDS_MAX (hscaffold.module.ticket.review.review, 2) for the review rounds;\n  - the done check's fix rounds from today's module/ticket code if a constant holds them, else 2, as FL-F5-02 and REQ-T06-14 state;\n  - the planner's high reasoning and 40 turns as REQ-T06-14 states.\n  It also checks that WorkflowPackChoice().choose(None) is this pack (AC3).\n- test_neutral.py holds TestDefaultNeutral (AC7). No word of the vendor-words section of app.yaml (providers, tools, models), read through AppConfigFile().section('vendor-words'), and no model name of the model-catalog section appears in the default pack's yaml.safe_dump text, compared case-insensitively.\n- Change no other test.\n\nInterface (the tests and the code meet on it): Shipped data: src/hscaffold/conf/app.yaml gains a top-level section workflow-pack, whose entry default is this pack. Kebab-case keys; keys left out take the model's defaults.\n  workflow-pack:\n    default:\n      name: default\n      version: \"1\"\n      engine: \">=0.1\"\n      steps:\n        - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}\n        - {name: plan-approval, kind: stop-for-person}\n        - {name: start-gate, kind: run-gate}\n        - {name: waves, kind: run-agent, max-agents: 8, tests-first: true}\n        - {name: integrate, kind: integrate-handoffs}\n        - {name: done-check, kind: run-gate, rounds: 2}\n        - {name: review, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 2}\n        - {name: explain, kind: run-agent, agent-kind: explainer, tier: mid}\n        - {name: code-review, kind: stop-for-person}\n        - {name: finish, kind: commit-and-publish}\n  The waves step names no agent-kind or tier: each task runs on its own kind's tier (BR-F5-10). No step names a timeout, tools or capabilities: the engine keeps today's (D47).\n\nModules used:\n  hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None); SECTION = \"workflow-pack\"; read(name: str) -> WorkflowPack; names() -> List[str].\n  hscaffold.engine.orchestrator.pack.choice.choice.WorkflowPackChoice(packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None); DEFAULT = \"default\"; name_for(config: Optional[OrchestratorConfig]) -> str; choose(config: Optional[OrchestratorConfig]) -> WorkflowPack.\n  hscaffold.engine.orchestrator.pack.run.run.WorkflowPackRun(pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None), an AsyncRunnable: execute() performs each step in order; done: List[str].\n  hscaffold.engine.orchestrator.pack.kind.performer.StepPerformer(ABC): @abstractmethod async def perform(self, step: WorkflowStep) -> None.\n  hscaffold.model.engine.orchestrator.pack.enums.StepKind (run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish).\n  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack (name, version, engine, steps; engine_range(), kinds()); hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep (name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities).\n  hscaffold.core.config.app.file.AppConfigFile().section(*keys) -> JsonValue.",
    "done_when": "`uv run pytest tests/convention -n 2` passes. `uv run pytest tests/engine/orchestrator/pack/default -n 2` fails only because the modules or the workflow-pack section are missing.",
    "interface": "Shipped data: src/hscaffold/conf/app.yaml gains a top-level section workflow-pack, whose entry default is this pack. Kebab-case keys; keys left out take the model's defaults.\n  workflow-pack:\n    default:\n      name: default\n      version: \"1\"\n      engine: \">=0.1\"\n      steps:\n        - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}\n        - {name: plan-approval, kind: stop-for-person}\n        - {name: start-gate, kind: run-gate}\n        - {name: waves, kind: run-agent, max-agents: 8, tests-first: true}\n        - {name: integrate, kind: integrate-handoffs}\n        - {name: done-check, kind: run-gate, rounds: 2}\n        - {name: review, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 2}\n        - {name: explain, kind: run-agent, agent-kind: explainer, tier: mid}\n        - {name: code-review, kind: stop-for-person}\n        - {name: finish, kind: commit-and-publish}\n  The waves step names no agent-kind or tier: each task runs on its own kind's tier (BR-F5-10). No step names a timeout, tools or capabilities: the engine keeps today's (D47).\n\nModules used:\n  hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None); SECTION = \"workflow-pack\"; read(name: str) -> WorkflowPack; names() -> List[str].\n  hscaffold.engine.orchestrator.pack.choice.choice.WorkflowPackChoice(packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None); DEFAULT = \"default\"; name_for(config: Optional[OrchestratorConfig]) -> str; choose(config: Optional[OrchestratorConfig]) -> WorkflowPack.\n  hscaffold.engine.orchestrator.pack.run.run.WorkflowPackRun(pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None), an AsyncRunnable: execute() performs each step in order; done: List[str].\n  hscaffold.engine.orchestrator.pack.kind.performer.StepPerformer(ABC): @abstractmethod async def perform(self, step: WorkflowStep) -> None.\n  hscaffold.model.engine.orchestrator.pack.enums.StepKind (run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish).\n  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack (name, version, engine, steps; engine_range(), kinds()); hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep (name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities).\n  hscaffold.core.config.app.file.AppConfigFile().section(*keys) -> JsonValue.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Models: StepKind and WorkflowStep with their exceptions",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/pack/__init__.py",
      "src/hscaffold/model/engine/orchestrator/pack/enums.py",
      "src/hscaffold/model/engine/orchestrator/pack/step/__init__.py",
      "src/hscaffold/model/engine/orchestrator/pack/step/step.py",
      "src/hscaffold/model/engine/orchestrator/pack/step/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/pack/step/exception/workflow_step_exceptions.py"
    ],
    "brief": "Create the model of the step kinds and of one workflow step, so that K01's tests pass. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), D54 layers (docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md), repository layout (docs/specs/03-technical/repository-layout.md).\n\n- Follow AGENT.md 'Models (D37)' and 'Pydantic models': every field has Field(description=...) and a validate_<field> field_validator(mode='before'), with no @classmethod. A bool is refused where a number is expected; strings are stripped. extra='forbid' and frozen=True.\n- The model imports only hscaffold.model and hscaffold.core.exception, and never logs.\n- Exceptions are grouped in step/exception/workflow_step_exceptions.py, the base first, then the others sorted by name. They are re-exported by a sorted __all__.\n- @unique StrEnum in enums.py, with its members under Attributes:.\n- Messages: one sentence per line, the first ending with '# noqa: E501' when there are two (exception-and-log-messages skill).\n- Docstrings are Google style in British English, with banners as AGENT.md says.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.pack.enums (src/hscaffold/model/engine/orchestrator/pack/enums.py):\n  @unique class StepKind(StrEnum): the step kinds the engine's code knows (D43, REQ-T06-14). Members, in this order:\n    RUN_AGENT = \"run-agent\"\n    RUN_COMMAND = \"run-command\"\n    INTEGRATE_HANDOFFS = \"integrate-handoffs\"\n    RUN_GATE = \"run-gate\"\n    STOP_FOR_PERSON = \"stop-for-person\"\n    COMMIT_AND_PUBLISH = \"commit-and-publish\"\n\nPackage hscaffold.model.engine.orchestrator.pack.step.exception (grouped file workflow_step_exceptions.py; __init__.py re-exports every class in a sorted __all__):\n  class SEInvalidWorkflowStepException(SEInvalidModelException)   # SEInvalidModelException from hscaffold.core.exception\n  Subclasses of SEInvalidWorkflowStepException, sorted: SEWorkflowStepFieldMisplaced, SEWorkflowStepInvalidAgentKind, SEWorkflowStepInvalidCapabilities, SEWorkflowStepInvalidKind, SEWorkflowStepInvalidMaxAgents, SEWorkflowStepInvalidMaxTurns, SEWorkflowStepInvalidName, SEWorkflowStepInvalidReasoning, SEWorkflowStepInvalidRounds, SEWorkflowStepInvalidTestsFirst, SEWorkflowStepInvalidTier, SEWorkflowStepInvalidTimeout, SEWorkflowStepInvalidTools\n  Each is built as SEException is: (cause: str, action: str).\n\nModule hscaffold.model.engine.orchestrator.pack.step.step (src/hscaffold/model/engine/orchestrator/pack/step/step.py):\n  class WorkflowStep(BaseModel): one step of a workflow pack, provider-neutral.\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    NAME_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"\n    MAX_TURNS_MIN: ClassVar[int] = 1\n    MAX_AGENTS_MIN: ClassVar[int] = 1\n    ROUNDS_MIN: ClassVar[int] = 0\n    TIMEOUT_S_MIN: ClassVar[int] = 1\n    AGENT_FIELDS: ClassVar[Tuple[str, ...]] = (\"agent_kind\", \"tier\", \"reasoning\", \"max_turns\", \"max_agents\", \"tests_first\", \"tools\", \"capabilities\")\n    Fields (the data key is the kebab-case alias). Each has a validate_<field> field_validator(mode=\"before\") that raises its own exception, with a message reading \"Invalid <key>: {value!r}.\" then \"Must ...\":\n      name: str, required, stripped, matching NAME_PATTERN -> SEWorkflowStepInvalidName\n      kind: StepKind, required, a StepKind or its value; anything else -> SEWorkflowStepInvalidKind, whose message quotes the value and lists the six values\n      agent_kind: Optional[AgentKind] = None -> SEWorkflowStepInvalidAgentKind\n      tier: Optional[AgentTier] = None -> SEWorkflowStepInvalidTier\n      reasoning: Optional[ReasoningLevel] = None -> SEWorkflowStepInvalidReasoning\n      max_turns: Optional[int] = None, an int >= MAX_TURNS_MIN, bool refused -> SEWorkflowStepInvalidMaxTurns\n      max_agents: Optional[int] = None, an int >= MAX_AGENTS_MIN, bool refused -> SEWorkflowStepInvalidMaxAgents\n      rounds: Optional[int] = None, an int >= ROUNDS_MIN, bool refused -> SEWorkflowStepInvalidRounds\n      timeout_s: Optional[int] = None, an int >= TIMEOUT_S_MIN, bool refused -> SEWorkflowStepInvalidTimeout\n      tests_first: bool = False, None -> False, anything but a bool -> SEWorkflowStepInvalidTestsFirst\n      tools: List[AgentTool] = [] (default_factory), None -> [], members or their values, each once -> SEWorkflowStepInvalidTools\n      capabilities: List[AdapterCapability] = [] (default_factory), None -> [], members or their values, each once -> SEWorkflowStepInvalidCapabilities\n    @model_validator(mode=\"after\") validate_step(self) -> WorkflowStep: when kind is not StepKind.RUN_AGENT, any field of AGENT_FIELDS that differs from its default raises SEWorkflowStepFieldMisplaced. Its message names the field's kebab-case key and the kind.\n    Unknown keys raise pydantic.ValidationError (extra=\"forbid\").\n  Imports: AgentKind, AgentTier, AgentTool from hscaffold.model.extension.adapter.ai.run.enums; AdapterCapability from hscaffold.model.extension.adapter.ai.enums; ReasoningLevel from hscaffold.model.extension.catalog.enums; StepKind from hscaffold.model.engine.orchestrator.pack.enums.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/pack/test_enums.py tests/model/engine/orchestrator/pack/step -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.",
    "interface": "Module hscaffold.model.engine.orchestrator.pack.enums (src/hscaffold/model/engine/orchestrator/pack/enums.py):\n  @unique class StepKind(StrEnum): the step kinds the engine's code knows (D43, REQ-T06-14). Members, in this order:\n    RUN_AGENT = \"run-agent\"\n    RUN_COMMAND = \"run-command\"\n    INTEGRATE_HANDOFFS = \"integrate-handoffs\"\n    RUN_GATE = \"run-gate\"\n    STOP_FOR_PERSON = \"stop-for-person\"\n    COMMIT_AND_PUBLISH = \"commit-and-publish\"\n\nPackage hscaffold.model.engine.orchestrator.pack.step.exception (grouped file workflow_step_exceptions.py; __init__.py re-exports every class in a sorted __all__):\n  class SEInvalidWorkflowStepException(SEInvalidModelException)   # SEInvalidModelException from hscaffold.core.exception\n  Subclasses of SEInvalidWorkflowStepException, sorted: SEWorkflowStepFieldMisplaced, SEWorkflowStepInvalidAgentKind, SEWorkflowStepInvalidCapabilities, SEWorkflowStepInvalidKind, SEWorkflowStepInvalidMaxAgents, SEWorkflowStepInvalidMaxTurns, SEWorkflowStepInvalidName, SEWorkflowStepInvalidReasoning, SEWorkflowStepInvalidRounds, SEWorkflowStepInvalidTestsFirst, SEWorkflowStepInvalidTier, SEWorkflowStepInvalidTimeout, SEWorkflowStepInvalidTools\n  Each is built as SEException is: (cause: str, action: str).\n\nModule hscaffold.model.engine.orchestrator.pack.step.step (src/hscaffold/model/engine/orchestrator/pack/step/step.py):\n  class WorkflowStep(BaseModel): one step of a workflow pack, provider-neutral.\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    NAME_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"\n    MAX_TURNS_MIN: ClassVar[int] = 1\n    MAX_AGENTS_MIN: ClassVar[int] = 1\n    ROUNDS_MIN: ClassVar[int] = 0\n    TIMEOUT_S_MIN: ClassVar[int] = 1\n    AGENT_FIELDS: ClassVar[Tuple[str, ...]] = (\"agent_kind\", \"tier\", \"reasoning\", \"max_turns\", \"max_agents\", \"tests_first\", \"tools\", \"capabilities\")\n    Fields (the data key is the kebab-case alias). Each has a validate_<field> field_validator(mode=\"before\") that raises its own exception, with a message reading \"Invalid <key>: {value!r}.\" then \"Must ...\":\n      name: str, required, stripped, matching NAME_PATTERN -> SEWorkflowStepInvalidName\n      kind: StepKind, required, a StepKind or its value; anything else -> SEWorkflowStepInvalidKind, whose message quotes the value and lists the six values\n      agent_kind: Optional[AgentKind] = None -> SEWorkflowStepInvalidAgentKind\n      tier: Optional[AgentTier] = None -> SEWorkflowStepInvalidTier\n      reasoning: Optional[ReasoningLevel] = None -> SEWorkflowStepInvalidReasoning\n      max_turns: Optional[int] = None, an int >= MAX_TURNS_MIN, bool refused -> SEWorkflowStepInvalidMaxTurns\n      max_agents: Optional[int] = None, an int >= MAX_AGENTS_MIN, bool refused -> SEWorkflowStepInvalidMaxAgents\n      rounds: Optional[int] = None, an int >= ROUNDS_MIN, bool refused -> SEWorkflowStepInvalidRounds\n      timeout_s: Optional[int] = None, an int >= TIMEOUT_S_MIN, bool refused -> SEWorkflowStepInvalidTimeout\n      tests_first: bool = False, None -> False, anything but a bool -> SEWorkflowStepInvalidTestsFirst\n      tools: List[AgentTool] = [] (default_factory), None -> [], members or their values, each once -> SEWorkflowStepInvalidTools\n      capabilities: List[AdapterCapability] = [] (default_factory), None -> [], members or their values, each once -> SEWorkflowStepInvalidCapabilities\n    @model_validator(mode=\"after\") validate_step(self) -> WorkflowStep: when kind is not StepKind.RUN_AGENT, any field of AGENT_FIELDS that differs from its default raises SEWorkflowStepFieldMisplaced. Its message names the field's kebab-case key and the kind.\n    Unknown keys raise pydantic.ValidationError (extra=\"forbid\").\n  Imports: AgentKind, AgentTier, AgentTool from hscaffold.model.extension.adapter.ai.run.enums; AdapterCapability from hscaffold.model.extension.adapter.ai.enums; ReasoningLevel from hscaffold.model.extension.catalog.enums; StepKind from hscaffold.model.engine.orchestrator.pack.enums.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Config: the optional keys orchestrator.workflow and orchestrator.routing",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/core/config/orchestrator/config.py",
      "src/hscaffold/model/core/config/orchestrator/exception/__init__.py",
      "src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py"
    ],
    "brief": "Add the two optional keys of D43 to OrchestratorConfig, so that K03's tests pass and every existing test passes unchanged. Spec pages: D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), configuration page docs/technical/configuration.md (read only here), NFR-MAINT-10 (docs/specs/05-non-functional/maintainability.md).\n\n- Keep every existing field, default and message.\n- Add the fields, validators, ClassVar and exceptions of the interface, and update the class docstring's Attributes:.\n- The model never logs.\n- Keep the exceptions file sorted by name after its base, and __all__ sorted.\n- routing gets its shape only: its behaviour, and its check against ai-tools, belong to T5.20.\n\nInterface (the tests and the code meet on it): hscaffold.model.core.config.orchestrator.config.OrchestratorConfig(HarnessSection) keeps its fields, ClassVars and validators. It gains:\n  NAME_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"   # a workflow pack or tool name, kebab-case\n  workflow: Optional[str] = Field(default=None, description=\"The workflow pack the project's tickets run, default when absent.\")   # key orchestrator.workflow\n  routing: Optional[Dict[str, str]] = Field(default=None, description=\"The AI coding tool of each agent kind, absent unless written.\")   # key orchestrator.routing\n  @field_validator(\"workflow\", mode=\"before\") validate_workflow(cls, value: JsonValue) -> Optional[str]:\n    None -> None. A str that, once stripped, matches NAME_PATTERN -> the stripped str. Anything else raises SEOrchestratorConfigInvalidWorkflow(\"Invalid orchestrator.workflow: {value!r}.\", \"Must be the kebab-case name of a workflow pack, such as default.\").\n  @field_validator(\"routing\", mode=\"before\") validate_routing(cls, value: JsonValue) -> Optional[Dict[str, str]]:\n    None -> None. A non-empty dict whose keys are values of AgentKind (hscaffold.model.extension.adapter.ai.run.enums) and whose values are str matching NAME_PATTERN once stripped -> the dict with stripped values. Anything else raises SEOrchestratorConfigInvalidRouting(\"Invalid orchestrator.routing: ...\", \"Give a mapping of each agent kind to the name of a tool of ai-tools, such as {reviewer: codex}.\").\n  Notes: routing is only validated for its shape here. Its behaviour, and the check against ai-tools, belong to T5.20.\nhscaffold.model.core.config.orchestrator.exception (file orchestrator_config_exceptions.py) adds two subclasses of SEInvalidOrchestratorConfigException, placed in sorted order with the others in the file and in __all__: SEOrchestratorConfigInvalidRouting (\"Raised when the ``orchestrator.routing`` of harness.yaml is invalid.\") and SEOrchestratorConfigInvalidWorkflow (\"Raised when the ``orchestrator.workflow`` of harness.yaml is invalid.\").",
    "done_when": "`uv run pytest tests/model/core/config -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.",
    "interface": "hscaffold.model.core.config.orchestrator.config.OrchestratorConfig(HarnessSection) keeps its fields, ClassVars and validators. It gains:\n  NAME_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"   # a workflow pack or tool name, kebab-case\n  workflow: Optional[str] = Field(default=None, description=\"The workflow pack the project's tickets run, default when absent.\")   # key orchestrator.workflow\n  routing: Optional[Dict[str, str]] = Field(default=None, description=\"The AI coding tool of each agent kind, absent unless written.\")   # key orchestrator.routing\n  @field_validator(\"workflow\", mode=\"before\") validate_workflow(cls, value: JsonValue) -> Optional[str]:\n    None -> None. A str that, once stripped, matches NAME_PATTERN -> the stripped str. Anything else raises SEOrchestratorConfigInvalidWorkflow(\"Invalid orchestrator.workflow: {value!r}.\", \"Must be the kebab-case name of a workflow pack, such as default.\").\n  @field_validator(\"routing\", mode=\"before\") validate_routing(cls, value: JsonValue) -> Optional[Dict[str, str]]:\n    None -> None. A non-empty dict whose keys are values of AgentKind (hscaffold.model.extension.adapter.ai.run.enums) and whose values are str matching NAME_PATTERN once stripped -> the dict with stripped values. Anything else raises SEOrchestratorConfigInvalidRouting(\"Invalid orchestrator.routing: ...\", \"Give a mapping of each agent kind to the name of a tool of ai-tools, such as {reviewer: codex}.\").\n  Notes: routing is only validated for its shape here. Its behaviour, and the check against ai-tools, belong to T5.20.\nhscaffold.model.core.config.orchestrator.exception (file orchestrator_config_exceptions.py) adds two subclasses of SEInvalidOrchestratorConfigException, placed in sorted order with the others in the file and in __all__: SEOrchestratorConfigInvalidRouting (\"Raised when the ``orchestrator.routing`` of harness.yaml is invalid.\") and SEOrchestratorConfigInvalidWorkflow (\"Raised when the ``orchestrator.workflow`` of harness.yaml is invalid.\").",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Model: WorkflowPack, its schema rules and the controls it cannot remove",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/pack/pack.py",
      "src/hscaffold/model/engine/orchestrator/pack/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/pack/exception/workflow_pack_exceptions.py"
    ],
    "brief": "Create the WorkflowPack model, so that K02's tests pass. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D54 (docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md).\n\n- Reuse EngineRange of hscaffold.model.extension.registry.source.range.range for the engine range: do not write a second range parser.\n- Follow AGENT.md 'Pydantic models' and 'Models (D37)':\n  - imports only hscaffold.model and hscaffold.core.exception;\n  - no logging;\n  - no @classmethod;\n  - grouped exceptions, the base first, re-exported in a sorted __all__.\n- The person's controls have no key in the schema: extra='forbid' refuses any.\n- The validator holds the order rules that make them unremovable. Write those rules in the class docstring's Notes:.\n- Put the five control phrases of the interface in a ClassVar mapping, or write them inline in the messages, but keep them exactly as given: the tests assert them.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.engine.orchestrator.pack.exception (grouped file workflow_pack_exceptions.py; __init__.py re-exports in a sorted __all__):\n  class SEInvalidWorkflowPackException(SEInvalidModelException)   # from hscaffold.core.exception\n  Subclasses, sorted: SEWorkflowPackDuplicateStep, SEWorkflowPackInvalidEngine, SEWorkflowPackInvalidName, SEWorkflowPackInvalidSteps, SEWorkflowPackInvalidVersion, SEWorkflowPackRemovesControl. Each is built as (cause: str, action: str).\n\nModule hscaffold.model.engine.orchestrator.pack.pack (src/hscaffold/model/engine/orchestrator/pack/pack.py):\n  class WorkflowPack(BaseModel): a versioned workflow pack, data that names no provider, tool or model.\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    NAME_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"\n    VERSION_PATTERN: ClassVar[str] = r\"\\d+(\\.\\d+)*\"\n    Fields:\n      name: str, stripped, NAME_PATTERN -> SEWorkflowPackInvalidName\n      version: str, stripped, VERSION_PATTERN (a non-str is refused) -> SEWorkflowPackInvalidVersion\n      engine: str, the engine range text, validated and normalised through EngineRange(text=value) of hscaffold.model.extension.registry.source.range.range. A non-str, or any SEInvalidEngineRangeException, raises SEWorkflowPackInvalidEngine, whose message quotes the value.\n      steps: List[WorkflowStep], a non-empty list of mappings or WorkflowStep -> SEWorkflowPackInvalidSteps when not a non-empty list. The errors of WorkflowStep propagate unchanged.\n    Publicly exposed methods:\n      def engine_range(self) -> EngineRange\n      def kinds(self) -> List[StepKind]   # the kind of each step, in step order\n    @model_validator(mode=\"after\") validate_pack(self) -> WorkflowPack. It checks, in this order:\n      1. Two steps share a name -> SEWorkflowPackDuplicateStep naming it.\n      2. The last step is not the one and only COMMIT_AND_PUBLISH step -> SEWorkflowPackRemovesControl whose message holds \"one commit per ticket\".\n      3. The step before the last is not STOP_FOR_PERSON -> SEWorkflowPackRemovesControl holding \"the person's code review\".\n      4. A work step is an INTEGRATE_HANDOFFS step, or a RUN_AGENT step whose agent_kind is not AgentKind.PLANNER, AgentKind.REVIEWER or AgentKind.EXPLAINER (None counts as work). When a work step exists, let W be the index of the first one. No STOP_FOR_PERSON before W -> RemovesControl holding \"the plan's approval\". Then no RUN_GATE before W -> RemovesControl holding \"the start rule\".\n      5. Let L be the index of the last work step (-1 when none). No RUN_GATE strictly between L and the step before the last -> RemovesControl holding \"the project's checks\".\n    Any other step added anywhere else (another RUN_GATE, another reviewer RUN_AGENT) leaves the pack valid. Unknown keys at the pack or the step level (approve, start-rule, credit-check, max-cpu-percent, assignee, checks...) raise pydantic.ValidationError.\n  Smallest valid pack: {name: tiny, version: \"1\", engine: \">=0.1\", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}\n  The default pack data, valid: name default, version \"1\", engine \">=0.1\", steps in order:\n    plan (run-agent, agent-kind planner, tier strong, reasoning high, max-turns 40)\n    plan-approval (stop-for-person)\n    start-gate (run-gate)\n    waves (run-agent, max-agents 8, tests-first true)\n    integrate (integrate-handoffs)\n    done-check (run-gate, rounds 2)\n    review (run-agent, agent-kind reviewer, tier strong, rounds 2)\n    explain (run-agent, agent-kind explainer, tier mid)\n    code-review (stop-for-person)\n    finish (commit-and-publish)\n\nUsed from K09: hscaffold.model.engine.orchestrator.pack.enums.StepKind (RUN_AGENT 'run-agent', RUN_COMMAND 'run-command', INTEGRATE_HANDOFFS 'integrate-handoffs', RUN_GATE 'run-gate', STOP_FOR_PERSON 'stop-for-person', COMMIT_AND_PUBLISH 'commit-and-publish'). Also hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep, with kebab-case keys name, kind, agent-kind, tier, reasoning, max-turns, max-agents, rounds, timeout-s, tests-first, tools, capabilities, extra keys forbidden.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/pack -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.",
    "interface": "Package hscaffold.model.engine.orchestrator.pack.exception (grouped file workflow_pack_exceptions.py; __init__.py re-exports in a sorted __all__):\n  class SEInvalidWorkflowPackException(SEInvalidModelException)   # from hscaffold.core.exception\n  Subclasses, sorted: SEWorkflowPackDuplicateStep, SEWorkflowPackInvalidEngine, SEWorkflowPackInvalidName, SEWorkflowPackInvalidSteps, SEWorkflowPackInvalidVersion, SEWorkflowPackRemovesControl. Each is built as (cause: str, action: str).\n\nModule hscaffold.model.engine.orchestrator.pack.pack (src/hscaffold/model/engine/orchestrator/pack/pack.py):\n  class WorkflowPack(BaseModel): a versioned workflow pack, data that names no provider, tool or model.\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    NAME_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"\n    VERSION_PATTERN: ClassVar[str] = r\"\\d+(\\.\\d+)*\"\n    Fields:\n      name: str, stripped, NAME_PATTERN -> SEWorkflowPackInvalidName\n      version: str, stripped, VERSION_PATTERN (a non-str is refused) -> SEWorkflowPackInvalidVersion\n      engine: str, the engine range text, validated and normalised through EngineRange(text=value) of hscaffold.model.extension.registry.source.range.range. A non-str, or any SEInvalidEngineRangeException, raises SEWorkflowPackInvalidEngine, whose message quotes the value.\n      steps: List[WorkflowStep], a non-empty list of mappings or WorkflowStep -> SEWorkflowPackInvalidSteps when not a non-empty list. The errors of WorkflowStep propagate unchanged.\n    Publicly exposed methods:\n      def engine_range(self) -> EngineRange\n      def kinds(self) -> List[StepKind]   # the kind of each step, in step order\n    @model_validator(mode=\"after\") validate_pack(self) -> WorkflowPack. It checks, in this order:\n      1. Two steps share a name -> SEWorkflowPackDuplicateStep naming it.\n      2. The last step is not the one and only COMMIT_AND_PUBLISH step -> SEWorkflowPackRemovesControl whose message holds \"one commit per ticket\".\n      3. The step before the last is not STOP_FOR_PERSON -> SEWorkflowPackRemovesControl holding \"the person's code review\".\n      4. A work step is an INTEGRATE_HANDOFFS step, or a RUN_AGENT step whose agent_kind is not AgentKind.PLANNER, AgentKind.REVIEWER or AgentKind.EXPLAINER (None counts as work). When a work step exists, let W be the index of the first one. No STOP_FOR_PERSON before W -> RemovesControl holding \"the plan's approval\". Then no RUN_GATE before W -> RemovesControl holding \"the start rule\".\n      5. Let L be the index of the last work step (-1 when none). No RUN_GATE strictly between L and the step before the last -> RemovesControl holding \"the project's checks\".\n    Any other step added anywhere else (another RUN_GATE, another reviewer RUN_AGENT) leaves the pack valid. Unknown keys at the pack or the step level (approve, start-rule, credit-check, max-cpu-percent, assignee, checks...) raise pydantic.ValidationError.\n  Smallest valid pack: {name: tiny, version: \"1\", engine: \">=0.1\", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}\n  The default pack data, valid: name default, version \"1\", engine \">=0.1\", steps in order:\n    plan (run-agent, agent-kind planner, tier strong, reasoning high, max-turns 40)\n    plan-approval (stop-for-person)\n    start-gate (run-gate)\n    waves (run-agent, max-agents 8, tests-first true)\n    integrate (integrate-handoffs)\n    done-check (run-gate, rounds 2)\n    review (run-agent, agent-kind reviewer, tier strong, rounds 2)\n    explain (run-agent, agent-kind explainer, tier mid)\n    code-review (stop-for-person)\n    finish (commit-and-publish)\n\nUsed from K09: hscaffold.model.engine.orchestrator.pack.enums.StepKind (RUN_AGENT 'run-agent', RUN_COMMAND 'run-command', INTEGRATE_HANDOFFS 'integrate-handoffs', RUN_GATE 'run-gate', STOP_FOR_PERSON 'stop-for-person', COMMIT_AND_PUBLISH 'commit-and-publish'). Also hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep, with kebab-case keys name, kind, agent-kind, tier, reasoning, max-turns, max-agents, rounds, timeout-s, tests-first, tools, capabilities, extra keys forbidden.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "Engine: the workflow pack errors, the step-kind registry and the performer base",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/pack/__init__.py",
      "src/hscaffold/engine/orchestrator/pack/exception/__init__.py",
      "src/hscaffold/engine/orchestrator/pack/exception/workflow_pack_errors.py",
      "src/hscaffold/engine/orchestrator/pack/kind/__init__.py",
      "src/hscaffold/engine/orchestrator/pack/kind/registry.py",
      "src/hscaffold/engine/orchestrator/pack/kind/performer.py"
    ],
    "brief": "Create the engine's step kinds in code: the registry of I-T06-01's step_kinds(), the abstract performer of a kind, and the error family of the packs. K04's tests must pass. Spec pages: I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D54 (docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md).\n\n- The engine layer imports only engine, extension, core and model, never module or command.\n- Follow AGENT.md: a logger as the last constructor argument, stored by the class itself; lazy log arguments; ERROR just before each raise; one class per file; banners; Google docstrings with Raises:.\n- Grouped errors in workflow_pack_errors.py, the base first, then sorted, with a sorted __all__ in exception/__init__.py.\n\nInterface (the tests and the code meet on it): Package hscaffold.engine.orchestrator.pack.exception (grouped file workflow_pack_errors.py; __init__.py re-exports in a sorted __all__):\n  class SEWorkflowPackError(SEError)   # SEError from hscaffold.core.exception. \"Base class for every error raised while reading or running a workflow pack.\"\n  Subclasses of SEWorkflowPackError, EXIT_CODE inherited (ExitCode.FAILURE), each built as (cause: str, action: str):\n    SEWorkflowPackEngineExcluded   # the pack's engine range excludes the running engine\n    SEWorkflowPackInvalid          # the data fails the WorkflowPack schema\n    SEWorkflowPackMissing          # no pack of that name\n    SEWorkflowPackStepKindUnknown  # a step names a kind the registry lacks\n    SEWorkflowPackStepUnperformed  # a run has no performer for a kind of its pack\n    SEWorkflowPackUnreadable       # the file cannot be read or is not YAML\n\nModule hscaffold.engine.orchestrator.pack.kind.registry (src/hscaffold/engine/orchestrator/pack/kind/registry.py):\n  class StepKindRegistry: the registry of the step kinds the engine's code knows (I-T06-01 step_kinds()).\n    KINDS: ClassVar[Tuple[StepKind, ...]] = (StepKind.RUN_AGENT, StepKind.RUN_COMMAND, StepKind.INTEGRATE_HANDOFFS, StepKind.RUN_GATE, StepKind.STOP_FOR_PERSON, StepKind.COMMIT_AND_PUBLISH)\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def step_kinds(self) -> List[StepKind]   # a new list, in KINDS order\n    def require(self, name: str) -> StepKind   # the member whose value is name. Otherwise it logs at ERROR and raises SEWorkflowPackStepKindUnknown(\"Unknown step kind: {name!r}.\", \"Use one of run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish.\")\n\nModule hscaffold.engine.orchestrator.pack.kind.performer (src/hscaffold/engine/orchestrator/pack/kind/performer.py):\n  class StepPerformer(ABC): what performs the steps of one kind for a pack run.\n    @abstractmethod async def perform(self, step: WorkflowStep) -> None\n\nUsed: StepKind from hscaffold.model.engine.orchestrator.pack.enums (values run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish); WorkflowStep from hscaffold.model.engine.orchestrator.pack.step.step; ExitCode from hscaffold.core.exception.enums.",
    "done_when": "`uv run pytest tests/engine/orchestrator/pack/kind tests/engine/orchestrator/pack/exception -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.",
    "interface": "Package hscaffold.engine.orchestrator.pack.exception (grouped file workflow_pack_errors.py; __init__.py re-exports in a sorted __all__):\n  class SEWorkflowPackError(SEError)   # SEError from hscaffold.core.exception. \"Base class for every error raised while reading or running a workflow pack.\"\n  Subclasses of SEWorkflowPackError, EXIT_CODE inherited (ExitCode.FAILURE), each built as (cause: str, action: str):\n    SEWorkflowPackEngineExcluded   # the pack's engine range excludes the running engine\n    SEWorkflowPackInvalid          # the data fails the WorkflowPack schema\n    SEWorkflowPackMissing          # no pack of that name\n    SEWorkflowPackStepKindUnknown  # a step names a kind the registry lacks\n    SEWorkflowPackStepUnperformed  # a run has no performer for a kind of its pack\n    SEWorkflowPackUnreadable       # the file cannot be read or is not YAML\n\nModule hscaffold.engine.orchestrator.pack.kind.registry (src/hscaffold/engine/orchestrator/pack/kind/registry.py):\n  class StepKindRegistry: the registry of the step kinds the engine's code knows (I-T06-01 step_kinds()).\n    KINDS: ClassVar[Tuple[StepKind, ...]] = (StepKind.RUN_AGENT, StepKind.RUN_COMMAND, StepKind.INTEGRATE_HANDOFFS, StepKind.RUN_GATE, StepKind.STOP_FOR_PERSON, StepKind.COMMIT_AND_PUBLISH)\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def step_kinds(self) -> List[StepKind]   # a new list, in KINDS order\n    def require(self, name: str) -> StepKind   # the member whose value is name. Otherwise it logs at ERROR and raises SEWorkflowPackStepKindUnknown(\"Unknown step kind: {name!r}.\", \"Use one of run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish.\")\n\nModule hscaffold.engine.orchestrator.pack.kind.performer (src/hscaffold/engine/orchestrator/pack/kind/performer.py):\n  class StepPerformer(ABC): what performs the steps of one kind for a pack run.\n    @abstractmethod async def perform(self, step: WorkflowStep) -> None\n\nUsed: StepKind from hscaffold.model.engine.orchestrator.pack.enums (values run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish); WorkflowStep from hscaffold.model.engine.orchestrator.pack.step.step; ExitCode from hscaffold.core.exception.enums.",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "Engine: WorkflowPackFile reads and checks a workflow pack",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/pack/file/__init__.py",
      "src/hscaffold/engine/orchestrator/pack/file/file.py"
    ],
    "brief": "Create the reader of the workflow packs, so that K05's tests pass. Model it on ProviderCatalogFile (src/hscaffold/extension/catalog/provider/provider.py): a section of app.yaml, or a file <name>.yaml of a folder. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D56 (docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md).\n\n- Open files with encoding='utf-8', and parse with the yaml safe loader.\n- Never log a value of the file, only paths, names and type names.\n- ERROR just before each raise, and keep the cause (raise ... from error).\n- One class, banners, docstrings with Raises:.\n- pathlib only, so that it runs the same on Windows, macOS and Linux (NFR-PLAT-01).\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.file.file (src/hscaffold/engine/orchestrator/pack/file/file.py):\n  class WorkflowPackFile: reads a workflow pack, a section of app.yaml or a file <name>.yaml of a folder, and checks it against the schema and the running engine.\n    SECTION: ClassVar[str] = \"workflow-pack\"\n    SUFFIX: ClassVar[str] = \".yaml\"\n    def __init__(self, folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None) -> None\n      folder None: the packs are the entries of the section workflow-pack of the shipped app.yaml, read through AppConfigFile() of hscaffold.core.config.app.file, only when a pack is asked for. Otherwise the packs are the files <name>.yaml of folder.\n      version: the running engine's version. None means PackageVersion().read() of hscaffold.core.terminal.version.version, read when a pack is checked.\n    def path(self, name: str) -> Path   # folder / f\"{name}.yaml\", or the path of app.yaml when folder is None\n    def names(self) -> List[str]   # the sorted names of the packs available\n    def read(self, name: str) -> WorkflowPack\n      1. Missing entry or file -> SEWorkflowPackMissing naming the pack.\n      2. OSError, UnicodeDecodeError, yaml.YAMLError or SEAppConfigUnreadable -> SEWorkflowPackUnreadable, raised from error.\n      3. Each raw step's 'kind' is checked through StepKindRegistry().require before the model -> SEWorkflowPackStepKindUnknown naming the kind.\n      4. WorkflowPack.model_validate(data): any SEInvalidModelException or pydantic.ValidationError -> SEWorkflowPackInvalid naming the pack and holding the model error's message, raised from error. A pack whose name differs from the name asked -> SEWorkflowPackInvalid.\n      5. Not pack.engine_range().contains(version) -> SEWorkflowPackEngineExcluded(\"Workflow pack {name} runs on engine {engine}, not on {version}.\", \"Update the pack, or use an engine its range holds.\").\n      Each failure is logged at ERROR just before its raise, with no value of the file.\n\nErrors from hscaffold.engine.orchestrator.pack.exception: SEWorkflowPackEngineExcluded, SEWorkflowPackInvalid, SEWorkflowPackMissing, SEWorkflowPackStepKindUnknown, SEWorkflowPackUnreadable (all subclasses of SEWorkflowPackError(SEError)).\nModel hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: fields name, version, engine (range text), steps (List[WorkflowStep]); methods engine_range() -> EngineRange, kinds() -> List[StepKind]. It refuses unknown keys (pydantic.ValidationError) and packs that remove a control (SEWorkflowPackRemovesControl).\nFile data: the pack mapping itself, kebab-case keys, for example {name: tiny, version: \"1\", engine: \">=0.1\", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]} (the smallest valid pack).",
    "done_when": "`uv run pytest tests/engine/orchestrator/pack/file -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.",
    "interface": "Module hscaffold.engine.orchestrator.pack.file.file (src/hscaffold/engine/orchestrator/pack/file/file.py):\n  class WorkflowPackFile: reads a workflow pack, a section of app.yaml or a file <name>.yaml of a folder, and checks it against the schema and the running engine.\n    SECTION: ClassVar[str] = \"workflow-pack\"\n    SUFFIX: ClassVar[str] = \".yaml\"\n    def __init__(self, folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None) -> None\n      folder None: the packs are the entries of the section workflow-pack of the shipped app.yaml, read through AppConfigFile() of hscaffold.core.config.app.file, only when a pack is asked for. Otherwise the packs are the files <name>.yaml of folder.\n      version: the running engine's version. None means PackageVersion().read() of hscaffold.core.terminal.version.version, read when a pack is checked.\n    def path(self, name: str) -> Path   # folder / f\"{name}.yaml\", or the path of app.yaml when folder is None\n    def names(self) -> List[str]   # the sorted names of the packs available\n    def read(self, name: str) -> WorkflowPack\n      1. Missing entry or file -> SEWorkflowPackMissing naming the pack.\n      2. OSError, UnicodeDecodeError, yaml.YAMLError or SEAppConfigUnreadable -> SEWorkflowPackUnreadable, raised from error.\n      3. Each raw step's 'kind' is checked through StepKindRegistry().require before the model -> SEWorkflowPackStepKindUnknown naming the kind.\n      4. WorkflowPack.model_validate(data): any SEInvalidModelException or pydantic.ValidationError -> SEWorkflowPackInvalid naming the pack and holding the model error's message, raised from error. A pack whose name differs from the name asked -> SEWorkflowPackInvalid.\n      5. Not pack.engine_range().contains(version) -> SEWorkflowPackEngineExcluded(\"Workflow pack {name} runs on engine {engine}, not on {version}.\", \"Update the pack, or use an engine its range holds.\").\n      Each failure is logged at ERROR just before its raise, with no value of the file.\n\nErrors from hscaffold.engine.orchestrator.pack.exception: SEWorkflowPackEngineExcluded, SEWorkflowPackInvalid, SEWorkflowPackMissing, SEWorkflowPackStepKindUnknown, SEWorkflowPackUnreadable (all subclasses of SEWorkflowPackError(SEError)).\nModel hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: fields name, version, engine (range text), steps (List[WorkflowStep]); methods engine_range() -> EngineRange, kinds() -> List[StepKind]. It refuses unknown keys (pydantic.ValidationError) and packs that remove a control (SEWorkflowPackRemovesControl).\nFile data: the pack mapping itself, kebab-case keys, for example {name: tiny, version: \"1\", engine: \">=0.1\", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]} (the smallest valid pack).",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "Engine: WorkflowPackRun and its factory",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/pack/run/__init__.py",
      "src/hscaffold/engine/orchestrator/pack/run/run.py",
      "src/hscaffold/engine/orchestrator/pack/run/factory/__init__.py",
      "src/hscaffold/engine/orchestrator/pack/run/factory/factory.py"
    ],
    "brief": "Create the run of a workflow pack: each step goes to the performer of its kind, in the pack's order. K07's tests must pass. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md).\n\n- AGENT.md 'Lifecycle and factories':\n  - the run subclasses AsyncRunnable with exactly initialize, run and close, which take no arguments;\n  - results go in attributes (done);\n  - it is built only by WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]) in run/factory/, modelled on FixedCommandFactory (src/hscaffold/engine/orchestrator/run/command/factory/factory.py).\n- Async methods are declared after the sync ones.\n- Log INFO for each step performed and ERROR before the raise.\n- Do not wire module/ticket into it: the module code stays unchanged in this ticket.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.run.run (src/hscaffold/engine/orchestrator/pack/run/run.py):\n  class WorkflowPackRun(AsyncRunnable): runs the steps of one workflow pack, in order, each through the performer of its kind.\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None) -> None\n    Attributes: pack (WorkflowPack); performers (Dict[StepKind, StepPerformer], a copy); done (List[str], the names of the steps performed, in order, empty at first).\n    async def initialize(self) -> None   # When a kind of pack.kinds() has no performer, it logs at ERROR and raises SEWorkflowPackStepUnperformed(\"No performer for step kind {kind}.\", ...) naming the first such kind. Nothing is performed.\n    async def run(self) -> None   # for each step of pack.steps in order: await performers[step.kind].perform(step), then append step.name to done. An exception of a performer propagates and the later steps are not performed.\n    async def close(self) -> None   # releases nothing, safe after a failed or partial initialize\n    execute() is AsyncRunnable's (hscaffold.core.runnable.asynchronous).\n\nModule hscaffold.engine.orchestrator.pack.run.factory.factory (src/hscaffold/engine/orchestrator/pack/run/factory/factory.py):\n  class WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]):   # RunnableFactory from hscaffold.core.runnable.factory.factory\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None) -> None\n    def create(self) -> WorkflowPackRun   # a new run each call, not initialised\n\nUsed:\n  hscaffold.engine.orchestrator.pack.kind.performer.StepPerformer(ABC) with @abstractmethod async def perform(self, step: WorkflowStep) -> None.\n  hscaffold.engine.orchestrator.pack.exception.SEWorkflowPackStepUnperformed (subclass of SEWorkflowPackError(SEError)).\n  hscaffold.model.engine.orchestrator.pack.enums.StepKind: RUN_AGENT 'run-agent', RUN_COMMAND 'run-command', INTEGRATE_HANDOFFS 'integrate-handoffs', RUN_GATE 'run-gate', STOP_FOR_PERSON 'stop-for-person', COMMIT_AND_PUBLISH 'commit-and-publish'.\n  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: name, version, engine, steps: List[WorkflowStep]; kinds() -> List[StepKind].\n  hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep: name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities.\n  Smallest valid pack: {name: tiny, version: \"1\", engine: \">=0.1\", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}.",
    "done_when": "`uv run pytest tests/engine/orchestrator/pack/run -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.",
    "interface": "Module hscaffold.engine.orchestrator.pack.run.run (src/hscaffold/engine/orchestrator/pack/run/run.py):\n  class WorkflowPackRun(AsyncRunnable): runs the steps of one workflow pack, in order, each through the performer of its kind.\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None) -> None\n    Attributes: pack (WorkflowPack); performers (Dict[StepKind, StepPerformer], a copy); done (List[str], the names of the steps performed, in order, empty at first).\n    async def initialize(self) -> None   # When a kind of pack.kinds() has no performer, it logs at ERROR and raises SEWorkflowPackStepUnperformed(\"No performer for step kind {kind}.\", ...) naming the first such kind. Nothing is performed.\n    async def run(self) -> None   # for each step of pack.steps in order: await performers[step.kind].perform(step), then append step.name to done. An exception of a performer propagates and the later steps are not performed.\n    async def close(self) -> None   # releases nothing, safe after a failed or partial initialize\n    execute() is AsyncRunnable's (hscaffold.core.runnable.asynchronous).\n\nModule hscaffold.engine.orchestrator.pack.run.factory.factory (src/hscaffold/engine/orchestrator/pack/run/factory/factory.py):\n  class WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]):   # RunnableFactory from hscaffold.core.runnable.factory.factory\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None) -> None\n    def create(self) -> WorkflowPackRun   # a new run each call, not initialised\n\nUsed:\n  hscaffold.engine.orchestrator.pack.kind.performer.StepPerformer(ABC) with @abstractmethod async def perform(self, step: WorkflowStep) -> None.\n  hscaffold.engine.orchestrator.pack.exception.SEWorkflowPackStepUnperformed (subclass of SEWorkflowPackError(SEError)).\n  hscaffold.model.engine.orchestrator.pack.enums.StepKind: RUN_AGENT 'run-agent', RUN_COMMAND 'run-command', INTEGRATE_HANDOFFS 'integrate-handoffs', RUN_GATE 'run-gate', STOP_FOR_PERSON 'stop-for-person', COMMIT_AND_PUBLISH 'commit-and-publish'.\n  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: name, version, engine, steps: List[WorkflowStep]; kinds() -> List[StepKind].\n  hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep: name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities.\n  Smallest valid pack: {name: tiny, version: \"1\", engine: \">=0.1\", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}.",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "READMEs: the new model pack package and the orchestrator keys of model/core/config",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/pack/README.md",
      "src/hscaffold/model/core/config/README.md"
    ],
    "brief": "Write the README of the new package src/hscaffold/model/engine/orchestrator/pack/, and update src/hscaffold/model/core/config/README.md for the two new optional keys of OrchestratorConfig (TKT-29). Follow the readme skill (.claude/skills/readme/): the root README's header, the sections in order, prose on how it works, and a Mermaid class diagram. The pack README explains StepKind, WorkflowStep and WorkflowPack with their exceptions, and the rules that keep the person's controls (BR-F5-12). The config README adds workflow and routing to the OrchestratorConfig class of its diagram and to its prose. Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Draw no graph and touch no .graphify/ folder: graphs are drawn when the phase ends. Where a graph would go, write the line the skill gives for it. Use plain British English and no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/pack` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "Engine: WorkflowPackChoice, default when the project says nothing",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K10",
      "K13"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/pack/choice/__init__.py",
      "src/hscaffold/engine/orchestrator/pack/choice/choice.py"
    ],
    "brief": "Create the choice of a project's workflow pack, so that K06's tests pass. The shipped-pack case of K06 passes once K16 has added the section. Spec pages: UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md).\n\n- Build WorkflowPackFile() without passing a logger (logger-not-passed).\n- Log at DEBUG the decision, and at INFO the pack chosen.\n- One class, banners, Google docstrings.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.choice.choice (src/hscaffold/engine/orchestrator/pack/choice/choice.py):\n  class WorkflowPackChoice: chooses the workflow pack of a project's tickets.\n    DEFAULT: ClassVar[str] = \"default\"\n    def __init__(self, packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None) -> None   # WorkflowPackFile() (the shipped packs) when packs is None\n    def name_for(self, config: Optional[OrchestratorConfig]) -> str   # DEFAULT when config is None or config.workflow is None, else config.workflow\n    def choose(self, config: Optional[OrchestratorConfig]) -> WorkflowPack   # packs.read(name_for(config)). The errors of WorkflowPackFile.read propagate unchanged.\n\nUsed:\n  hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None), with read(name) -> WorkflowPack raising SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid and SEWorkflowPackEngineExcluded of hscaffold.engine.orchestrator.pack.exception.\n  hscaffold.model.core.config.orchestrator.config.OrchestratorConfig, with the new optional field workflow: Optional[str] = None (key orchestrator.workflow, kebab-case pack name) and routing: Optional[Dict[str, str]] = None.\n  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack (name, version, engine, steps).\n  Smallest valid pack data: {name: <name>, version: \"1\", engine: \">=0.1\", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}.",
    "done_when": "`uv run pytest tests/engine/orchestrator/pack/choice -n 2` passes, the shipped-pack case once K16 is integrated. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.",
    "interface": "Module hscaffold.engine.orchestrator.pack.choice.choice (src/hscaffold/engine/orchestrator/pack/choice/choice.py):\n  class WorkflowPackChoice: chooses the workflow pack of a project's tickets.\n    DEFAULT: ClassVar[str] = \"default\"\n    def __init__(self, packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None) -> None   # WorkflowPackFile() (the shipped packs) when packs is None\n    def name_for(self, config: Optional[OrchestratorConfig]) -> str   # DEFAULT when config is None or config.workflow is None, else config.workflow\n    def choose(self, config: Optional[OrchestratorConfig]) -> WorkflowPack   # packs.read(name_for(config)). The errors of WorkflowPackFile.read propagate unchanged.\n\nUsed:\n  hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None), with read(name) -> WorkflowPack raising SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid and SEWorkflowPackEngineExcluded of hscaffold.engine.orchestrator.pack.exception.\n  hscaffold.model.core.config.orchestrator.config.OrchestratorConfig, with the new optional field workflow: Optional[str] = None (key orchestrator.workflow, kebab-case pack name) and routing: Optional[Dict[str, str]] = None.\n  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack (name, version, engine, steps).\n  Smallest valid pack data: {name: <name>, version: \"1\", engine: \">=0.1\", steps: [{name: checks, kind: run-gate}, {name: code-review, kind: stop-for-person}, {name: finish, kind: commit-and-publish}]}.",
    "wave": 5
  },
  {
    "id": "K16",
    "title": "Data: the default workflow pack as the section workflow-pack of app.yaml",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K11",
      "K13",
      "K15"
    ],
    "files": [
      "src/hscaffold/conf/app.yaml"
    ],
    "brief": "Add the shipped default pack as the top-level section workflow-pack of src/hscaffold/conf/app.yaml, exactly as the interface gives it. D56 puts the engine's data in one app.yaml with a section per catalogue. Spec pages: D56 (docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md), REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- Place the section beside the other sections, and change nothing else in the file.\n- Use kebab-case keys (D38).\n- Name no provider, tool or model (BR-F5-13): no word of the vendor-words section.\n- Add no limit the interface does not give: no timeout, tools or capabilities.\n\nInterface (the tests and the code meet on it): Shipped data: src/hscaffold/conf/app.yaml gains a top-level section workflow-pack, whose entry default is this pack. Kebab-case keys; keys left out take the model's defaults.\n  workflow-pack:\n    default:\n      name: default\n      version: \"1\"\n      engine: \">=0.1\"\n      steps:\n        - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}\n        - {name: plan-approval, kind: stop-for-person}\n        - {name: start-gate, kind: run-gate}\n        - {name: waves, kind: run-agent, max-agents: 8, tests-first: true}\n        - {name: integrate, kind: integrate-handoffs}\n        - {name: done-check, kind: run-gate, rounds: 2}\n        - {name: review, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 2}\n        - {name: explain, kind: run-agent, agent-kind: explainer, tier: mid}\n        - {name: code-review, kind: stop-for-person}\n        - {name: finish, kind: commit-and-publish}\n  The waves step names no agent-kind or tier: each task runs on its own kind's tier (BR-F5-10). No step names a timeout, tools or capabilities: the engine keeps today's (D47).\n\nModules used:\n  hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None); SECTION = \"workflow-pack\"; read(name: str) -> WorkflowPack; names() -> List[str].\n  hscaffold.engine.orchestrator.pack.choice.choice.WorkflowPackChoice(packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None); DEFAULT = \"default\"; name_for(config: Optional[OrchestratorConfig]) -> str; choose(config: Optional[OrchestratorConfig]) -> WorkflowPack.\n  hscaffold.engine.orchestrator.pack.run.run.WorkflowPackRun(pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None), an AsyncRunnable: execute() performs each step in order; done: List[str].\n  hscaffold.engine.orchestrator.pack.kind.performer.StepPerformer(ABC): @abstractmethod async def perform(self, step: WorkflowStep) -> None.\n  hscaffold.model.engine.orchestrator.pack.enums.StepKind (run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish).\n  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack (name, version, engine, steps; engine_range(), kinds()); hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep (name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities).\n  hscaffold.core.config.app.file.AppConfigFile().section(*keys) -> JsonValue.",
    "done_when": "`uv run pytest tests/engine/orchestrator/pack -n 2` passes, the default/ and choice/ tests included. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/core/config -n 2` still passes.",
    "interface": "Shipped data: src/hscaffold/conf/app.yaml gains a top-level section workflow-pack, whose entry default is this pack. Kebab-case keys; keys left out take the model's defaults.\n  workflow-pack:\n    default:\n      name: default\n      version: \"1\"\n      engine: \">=0.1\"\n      steps:\n        - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}\n        - {name: plan-approval, kind: stop-for-person}\n        - {name: start-gate, kind: run-gate}\n        - {name: waves, kind: run-agent, max-agents: 8, tests-first: true}\n        - {name: integrate, kind: integrate-handoffs}\n        - {name: done-check, kind: run-gate, rounds: 2}\n        - {name: review, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 2}\n        - {name: explain, kind: run-agent, agent-kind: explainer, tier: mid}\n        - {name: code-review, kind: stop-for-person}\n        - {name: finish, kind: commit-and-publish}\n  The waves step names no agent-kind or tier: each task runs on its own kind's tier (BR-F5-10). No step names a timeout, tools or capabilities: the engine keeps today's (D47).\n\nModules used:\n  hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None); SECTION = \"workflow-pack\"; read(name: str) -> WorkflowPack; names() -> List[str].\n  hscaffold.engine.orchestrator.pack.choice.choice.WorkflowPackChoice(packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None); DEFAULT = \"default\"; name_for(config: Optional[OrchestratorConfig]) -> str; choose(config: Optional[OrchestratorConfig]) -> WorkflowPack.\n  hscaffold.engine.orchestrator.pack.run.run.WorkflowPackRun(pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None), an AsyncRunnable: execute() performs each step in order; done: List[str].\n  hscaffold.engine.orchestrator.pack.kind.performer.StepPerformer(ABC): @abstractmethod async def perform(self, step: WorkflowStep) -> None.\n  hscaffold.model.engine.orchestrator.pack.enums.StepKind (run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish).\n  hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack (name, version, engine, steps; engine_range(), kinds()); hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep (name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities).\n  hscaffold.core.config.app.file.AppConfigFile().section(*keys) -> JsonValue.",
    "wave": 5
  },
  {
    "id": "K18",
    "title": "README: the workflow packs of the orchestrator",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K13",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/README.md"
    ],
    "brief": "Update src/hscaffold/engine/orchestrator/README.md for the new pack/ sub-package (TKT-29). Describe in prose and in its Mermaid diagram:\n- the step kinds in code and their registry (StepKindRegistry.step_kinds(), I-T06-01);\n- StepPerformer;\n- WorkflowPackFile, which reads the section workflow-pack of app.yaml or a folder of <name>.yaml files and checks the schema and the engine range;\n- WorkflowPackChoice, with default when orchestrator.workflow is absent;\n- WorkflowPackRun and its factory, which give each step to the performer of its kind;\n- the error family SEWorkflowPackError.\nKeep the existing sections, and follow the readme skill (.claude/skills/readme/). Spec pages: REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md). Touch no .graphify/ folder. Use plain British English and no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` prints nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K19",
    "title": "Docs: the workflow-pack section of conf and the two keys of the orchestrator section",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K16"
    ],
    "files": [
      "src/hscaffold/conf/README.md",
      "docs/technical/configuration.md"
    ],
    "brief": "Document the new data and keys.\n- In src/hscaffold/conf/README.md, add the section workflow-pack of app.yaml to the list of sections and to the prose: the shipped default pack, what it holds, and that it names no provider, tool or model (BR-F5-13). Keep the README's shape: readme skill, .claude/skills/readme/.\n- In docs/technical/configuration.md, under '### orchestrator', add the optional keys workflow (the pack a project's tickets run, default when absent) and routing (the tool of each agent kind; its shape is checked now, its behaviour comes with T5.20). Say that a harness.yaml without them behaves as today (D47).\nSpec pages: D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), D56 (docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md).\nMark the key names as Proposed, as D43 does. Touch no .graphify/ folder. Use plain British English and no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` prints nothing. docs/technical/configuration.md lists orchestrator.workflow and orchestrator.routing under its orchestrator section.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
