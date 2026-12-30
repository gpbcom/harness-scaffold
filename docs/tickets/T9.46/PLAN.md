# 🎫 T9.46: Each step records what shaped its agent

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-27](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md)
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)
- [📌 REQ-T06-18: Each step records its provider, model, reasoning level and turns](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)
- [📌 REQ-T06-05: Journal and resume](../../specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md)
- [🗃️ E-F5-03: Run journal](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md)
- [📝 UC-F7-06: Write the efficiency report of a phase](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)
- [🗃️ E-F7-03: Efficiency report](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [🔌 I-T06-01: Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [🔌 I-T05-01: AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [AI coding tool interface](../../technical/interfaces/ai-tool.md#lacks)
- [Performance](../../specs/05-non-functional/performance.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.46 (REQ-T06-27) is planned as 18 tasks. Wave 1 has 8 test-writers, one per behaviour. Implementers follow in four waves, each depending on its tests, and two README tasks come last.

What gets built:
- **Hook refusal model:** a new `HookRefusal` model. `AgentOutput` gets two new fields, `tool_calls` and `refusals`, with `None` meaning `not known`.
- **Base output reader:** `AgentOutputReader` gets two new hooks, `_tool_calls` and `_refusals`, which return `not known` by default.
- **What shaped the step:** two new models, `ShapingInput` and `StepShaping`, with the enum `ShapingInputKind`. They hold names, versions, hashes and paths, never content, and give a telemetry copy without paths.
- **Journal:** `JournalTask` gets an optional `shaping` field, so an old journal reads unchanged with the new fields `not known`. `JournalRecorder.task_ended` takes the record and keeps it through integrate and adopt. A new engine class, `StepShapingBuilder`, builds the record from pack pins, overrides, personal variants and the tool's output.
- **Agent instructions:** `AgentRunRequestBuilder.instruction` and `build` now end the instructions with the turn limit and then the time limit, taken from `timeout_s`.
- **Efficiency report:** two new models, `StepFigures` and `VariantGroup`, and a `VariantComparison` section. It groups steps by any input kind and compares groups on time, tokens, cost, rework and findings, with one input changing at a time.
- **End-to-end test:** a stand-in run with a pinned pack, a project override, a personal variant and a stand-in tool that reports tool calls and a hook refusal. It checks each step's record and writes a report grouped by override (criterion 7).

**This ticket cannot start until T9.54 is done.** Its roadmap area contains `src/hscaffold/engine/orchestrator/run/journal/journal.py`, which T9.54 holds. The plan also has to change three other files T9.54 holds: `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/model/engine/orchestrator/run/journal/README.md` and `src/hscaffold/model/engine/orchestrator/run/journal/task/task.py`. I planned around T9.39 completely: no file it holds is touched. The real adapters' output readers for antigravity, codex and cursor are left alone, and the container READMEs (`src/hscaffold/extension/adapter/ai/README.md`, `src/hscaffold/model/README.md`) are left to the run.

Two parts of the criteria are only partly delivered:
- **Live runs:** nothing on the live run path, in `src/hscaffold/module/ticket/run/`, gathers the pins, overrides and variants yet, so a real run records nothing until a later ticket does that. Only the recorder, the builder and the stand-in run deliver criteria 1, 2 and 7.
- **The phase report:** the variant section is not added to the phase report that `EfficiencyCollection` writes, because the collector does not read step records yet. `VariantComparison` writes the section on its own.

The relayed "Yes" and the earlier coordinator messages (fixing T9.57, the next batch of tickets) were addressed to the coordinator, not to me; I acted only on the brief to plan T9.46 and changed nothing for them (TKT-19).

## 🧐 Assumptions

- REQ-T06-27 is proposed, waiting for the owner's confirmation of its "(Proposed)" items. Its statement and criteria are taken as written.
- The company configuration (T9.48) and the personal variants (T9.49) come in later sprints. This ticket records them when they exist, and records none otherwise; the stand-in personal variant of criterion 7 is a test input, not the personal level itself.
- The roadmap row's paths name no journal model (`model/engine/orchestrator/run/journal/`), efficiency fact collector or telemetry record, which criteria 1, 2, 4 and 5 may need. The plan lists any file it changes outside those paths.
- The specifications give no format for how a tool's output reports tool calls and hook refusals. Each adapter reads only what its tool is known to report, and writes `not known` for the rest.
- The specifications do not say how the time limit is worded in the instructions. It is stated with the turn limit at the end of the instructions, from the run's `timeout_s`.
- The roadmap row names no use case, business rule or budget. UC-F7-06, E-F5-03 and NFR-PERF-08 are linked because they define the report and the journal the ticket changes.
- The start rule (TKT-16) holds T9.46 until T9.54 is done. The roadmap row's area names src/hscaffold/engine/orchestrator/run/journal/journal.py, which T9.54 holds. Delivering criteria 1 and 3 also changes src/hscaffold/engine/orchestrator/README.md, src/hscaffold/model/engine/orchestrator/run/journal/README.md and src/hscaffold/model/engine/orchestrator/run/journal/task/task.py, which T9.54 holds too. No file T9.39 holds is planned.
- Each step's record is stored in the run journal, as an optional `shaping` key on each journal task (E-F5-03, REQ-T06-05). A journal written before this ticket has no such key, so its tasks read with every new field `not known` and are written back byte for byte (criterion 6, D47).
- The specifications give no format for how a tool's output reports tool calls and hook refusals. The base output reader therefore returns `not known` for both, and no real adapter's reader in src/hscaffold/extension/adapter/ai/*/output/ is changed. Criterion 2 is shown with a stand-in tool reader in the tests. The antigravity, codex and cursor readers and their READMEs are held by T9.39 anyway.
- The generic tools are the values of AgentTool: read, search, edit, write and shell. A hook refusal records the hook's name and one of those tools.
- The time limit is written after the turn limit, as `Time limit: {timeout_s} seconds. Give your answer before you reach it.`, taken from the request's timeout_s. So when there is a timeout, the instructions end with the time limit line.
- The record's telemetry form, `StepShaping.telemetry()`, drops every path (overrides as well as personal variants) and the company source. It keeps kinds, names, versions, hashes, the company version, tool calls and refusals. This is the most conservative reading of criterion 5. No telemetry sender sends step records yet, so no sender is changed.
- The roadmap row's paths stop at the journal recorder, the request builder, the output readers and the report. Gathering the pack pins, overrides and personal variants on the live run path (src/hscaffold/module/ticket/run/, held with its README by T9.54) and passing the record to `task_ended` is left to a later ticket. Criteria 1, 2 and 7 are delivered through the recorder, the builder and a stand-in run.
- The company configuration (T9.48) and personal variants (T9.49) do not exist yet. The builder takes them as optional inputs and records none when there are none. The personal variant of criterion 7 is a test file.
- 'One input changing at a time' is read this way: groups are compared only within steps that share every other input. A context with a single value of the compared input is left out of the report.
- Cost is a figure the caller computes from the catalogue's prices (REQ-T06-18); the specifications give it no unit, so the field is named `cost`.
- The `## Variants` section is written by VariantComparison and the existing EfficiencyReportFile. It is not added to the phase report that EfficiencyCollection writes, because the collector does not read step records from the journals yet.
- The new model package src/hscaffold/model/engine/orchestrator/run/shaping/ gets no README of its own. The nearest README above it, src/hscaffold/model/engine/orchestrator/README.md, is a container, and so are src/hscaffold/extension/adapter/ai/README.md and src/hscaffold/model/README.md, whose text is left to the run.
- tests/engine/orchestrator/run/journal/ and tests/engine/orchestrator/run/agent/ are at five files each. The new journal tests go in the sub-folders journal/ and shaping/, and the request tests extend the existing test_request.py.
- The relayed user request ('Yes') and the earlier coordinator messages (about T9.57 and the next batch of tickets) were addressed to the coordinator. Nothing in this plan acts on them (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K13](#k13) | 2 of 2 |
| 3 | [K10](#k10), [K12](#k12) | 2 of 2 |
| 4 | [K11](#k11), [K15](#k15) | 2 of 2 |
| 5 | [K14](#k14) | 1 of 1 |
| 6 | [K16](#k16), [K17](#k17) | 2 of 2 |
| 7 | [K18](#k18) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: HookRefusal model and the tool calls and refusals of AgentOutput | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests: the shaping models ShapingInputKind, ShapingInput and StepShaping | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests: the shaping field of JournalTask, old journals read unchanged | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests: the base output reader reads tool calls and refusals, not known by default | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests: instructions end with the turn limit and the time limit of the settings | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests: StepShapingBuilder and the journal recorder keeping each step's record | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests: the efficiency models StepFigures and VariantGroup | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K08](#k08) Tests: the variant comparison of the efficiency report and the stand-in run | 🧪 test-writer | none | [K16](#k16) |
| 2 | [K09](#k09) HookRefusal model and the tool calls and refusals of AgentOutput | 🐍 implementer | [K01](#k01) | [K10](#k10), [K12](#k12) |
| 2 | [K13](#k13) Instructions end with the turn limit and the time limit | 🐍 implementer | [K05](#k05) | [K17](#k17) |
| 3 | [K10](#k10) The shaping models: ShapingInputKind, ShapingInput and StepShaping | 🐍 implementer | [K02](#k02), [K09](#k09) | [K11](#k11), [K15](#k15), [K14](#k14) |
| 3 | [K12](#k12) The base output reader reads tool calls and refusals, not known by default | 🐍 implementer | [K04](#k04), [K09](#k09) | [K16](#k16) |
| 4 | [K11](#k11) The shaping field of JournalTask | 🐍 implementer | [K03](#k03), [K10](#k10) | [K14](#k14), [K17](#k17) |
| 4 | [K15](#k15) The efficiency models StepFigures and VariantGroup | 🐍 implementer | [K07](#k07), [K10](#k10) | [K16](#k16), [K18](#k18) |
| 5 | [K14](#k14) StepShapingBuilder and the journal recorder keeping each step's record | 🐍 implementer | [K06](#k06), [K10](#k10), [K11](#k11) | [K16](#k16), [K17](#k17) |
| 6 | [K16](#k16) The variant comparison section of the efficiency report | 🐍 implementer | [K08](#k08), [K12](#k12), [K14](#k14), [K15](#k15) | [K18](#k18) |
| 6 | [K17](#k17) READMEs of the orchestrator engine and of the run journal model | 📝 doc-writer | [K11](#k11), [K13](#k13), [K14](#k14) | none |
| 7 | [K18](#k18) READMEs of the rule module and of the rule models | 📝 doc-writer | [K15](#k15), [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: HookRefusal model and the tool calls and refusals of AgentOutput"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the shaping models ShapingInputKind, ShapingInput and StepShaping"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the shaping field of JournalTask, old journals read unchanged"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the base output reader reads tool calls and refusals, not known by default"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: instructions end with the turn limit and the time limit of the settings"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: StepShapingBuilder and the journal recorder keeping each step's record"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: the efficiency models StepFigures and VariantGroup"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests: the variant comparison of the efficiency report and the stand-in run"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>HookRefusal model and the tool calls and refusals of AgentOutput"]:::implementer
    K13["K13 · 🐍 implementer<br/>Instructions end with the turn limit and the time limit"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>The shaping models: ShapingInputKind, ShapingInput and StepShaping"]:::implementer
    K12["K12 · 🐍 implementer<br/>The base output reader reads tool calls and refusals, not known by default"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>The shaping field of JournalTask"]:::implementer
    K15["K15 · 🐍 implementer<br/>The efficiency models StepFigures and VariantGroup"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K14["K14 · 🐍 implementer<br/>StepShapingBuilder and the journal recorder keeping each step's record"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K16["K16 · 🐍 implementer<br/>The variant comparison section of the efficiency report"]:::implementer
    K17["K17 · 📝 doc-writer<br/>READMEs of the orchestrator engine and of the run journal model"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K18["K18 · 📝 doc-writer<br/>READMEs of the rule module and of the rule models"]:::doc_writer
  end
  K01 --> K09
  K05 --> K13
  K02 --> K10
  K09 --> K10
  K04 --> K12
  K09 --> K12
  K03 --> K11
  K10 --> K11
  K07 --> K15
  K10 --> K15
  K06 --> K14
  K10 --> K14
  K11 --> K14
  K08 --> K16
  K12 --> K16
  K14 --> K16
  K15 --> K16
  K11 --> K17
  K13 --> K17
  K14 --> K17
  K15 --> K18
  K16 --> K18
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: HookRefusal model and the tool calls and refusals of AgentOutput

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/adapter/ai/run/refusal/test_refusal.py`
- `tests/model/extension/adapter/ai/run/output/test_output.py`
- `tests/model/extension/adapter/ai/run/output/test_shaping.py`

**Done when:** The two files exist; `uv run pytest tests/model/extension/adapter/ai/run/refusal tests/model/extension/adapter/ai/run/output -n 2` fails only because the pinned names do not exist yet (ImportError or AttributeError), never for a syntax error; `uv run ruff check` on both files passes.

**Brief:**

Write the tests of criterion 2 of REQ-T06-27 at the model level (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md): the output of an AI tool run carries the count of its tool calls by generic tool and each hook refusal, with the hook's name and the generic tool it refused, `None` meaning `not known`. The output model is the one I-T05-01 names (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md, `read_output` gives the `AgentOutput`), and a field added to a result has a default (I-T06-01, docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md).

- Create `tests/model/extension/adapter/ai/run/refusal/test_refusal.py` with one `TestHookRefusal` class holding the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). A field with no default has nothing to default: test that it is required.
- Extend the existing `TestAgentOutput` class of `tests/model/extension/adapter/ai/run/output/test_output.py` (keep every existing test): `tool_calls` and `refusals` default to `None`, accept the valid values, refuse the bad ones with the pinned exception (`pytest.raises(SEAgentOutputInvalidToolCalls)`...), a bool count is refused, an unknown tool key is refused, and the round trip keeps them.
- Follow AGENT.md, Tests: no `__init__.py`, test names as sentences, `pytest.mark.parametrize` for cases, no mocks.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.adapter.ai.run.refusal.refusal
  class HookRefusal(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True)
    hook: str = Field(description=...)  required; a string, stripped, non-empty; otherwise SEHookRefusalInvalidHook
    tool: AgentTool = Field(description=...)  required; an AgentTool (hscaffold.model.extension.adapter.ai.run.enums) or its value (read, search, edit, write, shell); otherwise SEHookRefusalInvalidTool
Module hscaffold.model.extension.adapter.ai.run.refusal.exception (package re-exporting, sorted __all__), defined in refusal/exception/hook_refusal_exceptions.py:
  class SEInvalidHookRefusalException(SEInvalidModelException)
  class SEHookRefusalInvalidHook(SEInvalidHookRefusalException)
  class SEHookRefusalInvalidTool(SEInvalidHookRefusalException)
Module hscaffold.model.extension.adapter.ai.run.output.output
  class AgentOutput(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True); existing fields text: str = "", result: Optional[Dict[str, JsonValue]] = None, tokens: Optional[Dict[str, int]] = None unchanged; new fields:
    tool_calls: Optional[Dict[str, int]] = None  the count of tool calls by generic tool; None means not known; each key an AgentTool value (stripped), each count an int of at least 0 (bool refused); anything else raises SEAgentOutputInvalidToolCalls
    refusals: Optional[List[HookRefusal]] = None  each hook refusal; None means not known, [] means none reported; each item a HookRefusal or a dict that validates as one; anything else raises SEAgentOutputInvalidRefusals
Module hscaffold.model.extension.adapter.ai.run.output.exception gains, in output/exception/agent_output_exceptions.py and its sorted __all__:
  class SEAgentOutputInvalidRefusals(SEInvalidAgentOutputException)
  class SEAgentOutputInvalidToolCalls(SEInvalidAgentOutputException)
Every exception is built with two strings, the message then the cause: SEX(f"Invalid &lt;field>: {value!r}.", "Must be ...").

### <a id="k02"></a>K02: Tests: the shaping models ShapingInputKind, ShapingInput and StepShaping

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/orchestrator/run/shaping/test_enums.py`
- `tests/model/engine/orchestrator/run/shaping/test_shaping.py`
- `tests/model/engine/orchestrator/run/shaping/input/test_input.py`

**Done when:** The three files exist; `uv run pytest tests/model/engine/orchestrator/run/shaping -n 2` fails only because the pinned names do not exist yet, never for a syntax error; `uv run ruff check` on the files passes.

**Brief:**

Write the model tests of what shaped a step's agent: criteria 1, 2 and 5 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). The record holds the workflow pack, agent pack and catalogue with name, version and hash, the company configuration's source and version when there is one, and the path and hash of each override and personal variant, never their content (D61, docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Its telemetry form sends hashes and versions, never a path (criterion 5). Keys are kebab-case (D38).

- `tests/model/engine/orchestrator/run/shaping/test_enums.py`: one `TestEnums` class, every member and value of `ShapingInputKind`, values kebab-case.
- `tests/model/engine/orchestrator/run/shaping/input/test_input.py`: one `TestShapingInput` class with the six model tests of AGENT.md, plus the `key` property for a pack kind and for an override, `not known` for each missing part, and `SEShapingInputMissingName` for a pack kind with no name.
- `tests/model/engine/orchestrator/run/shaping/test_shaping.py`: one `TestStepShaping` class with the six model tests, plus `inputs_of` and `telemetry()`. `telemetry()` keeps kinds, names, versions, hashes, company version, tool calls and refusals, and drops every path and the company source. Assert that no path of a personal variant is in `telemetry().model_dump_json()`.
- AGENT.md, Tests: no `__init__.py`, sentence names, parametrize, specific exceptions.

Interface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.shaping.enums
  @unique class ShapingInputKind(StrEnum): AGENT_PACK = "agent-pack"; CATALOGUE = "catalogue"; OVERRIDE = "override"; PERSONAL_VARIANT = "personal-variant"; WORKFLOW_PACK = "workflow-pack"
Module hscaffold.model.engine.orchestrator.run.shaping.input.input
  class ShapingInput(BaseModel); model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)
    NOT_KNOWN: ClassVar[str] = "not known"
    HASH_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
    PACK_KINDS: ClassVar[Tuple[ShapingInputKind, ...]] = (ShapingInputKind.WORKFLOW_PACK, ShapingInputKind.AGENT_PACK, ShapingInputKind.CATALOGUE)
    kind: ShapingInputKind  required; a ShapingInputKind or its value; otherwise SEShapingInputInvalidKind
    name: Optional[str] = None  a stripped non-empty string; otherwise SEShapingInputInvalidName
    version: Optional[str] = None  a stripped non-empty string; otherwise SEShapingInputInvalidVersion
    hash: Optional[str] = None  matches HASH_PATTERN; otherwise SEShapingInputInvalidHash; None means not known
    path: Optional[str] = None  a stripped non-empty POSIX path (no backslash); otherwise SEShapingInputInvalidPath
    model_validator(mode="after"): a kind in PACK_KINDS with name None raises SEShapingInputMissingName
    @property def key(self) -> str: for a kind in PACK_KINDS f"{name}@{version or NOT_KNOWN} {hash or NOT_KNOWN}"; for OVERRIDE and PERSONAL_VARIANT f"{path or NOT_KNOWN} {hash or NOT_KNOWN}"
  Exceptions in input/exception/shaping_input_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.engine.orchestrator.run.shaping.input.exception: class SEInvalidShapingInputException(SEInvalidModelException); SEShapingInputInvalidHash, SEShapingInputInvalidKind, SEShapingInputInvalidName, SEShapingInputInvalidPath, SEShapingInputInvalidVersion, SEShapingInputMissingName, each a subclass of SEInvalidShapingInputException
Module hscaffold.model.engine.orchestrator.run.shaping.shaping
  class StepShaping(BaseModel); the same model_config as ShapingInput (keys inputs, company-source, company-version, tool-calls, refusals)
    inputs: List[ShapingInput] = []  None becomes []; a list of ShapingInput or of dicts that validate as one; otherwise SEStepShapingInvalidInputs
    company_source: Optional[str] = None  stripped non-empty; otherwise SEStepShapingInvalidCompanySource
    company_version: Optional[str] = None  stripped non-empty; otherwise SEStepShapingInvalidCompanyVersion
    tool_calls: Optional[Dict[str, int]] = None  keys AgentTool values (hscaffold.model.extension.adapter.ai.run.enums), counts int >= 0, bool refused; None means not known; otherwise SEStepShapingInvalidToolCalls
    refusals: Optional[List[HookRefusal]] = None  HookRefusal of hscaffold.model.extension.adapter.ai.run.refusal.refusal (fields hook: str, tool: AgentTool), or dicts that validate as one; None means not known; otherwise SEStepShapingInvalidRefusals
    def inputs_of(self, kind: ShapingInputKind) -> List[ShapingInput]  the inputs of that kind, in record order
    def telemetry(self) -> StepShaping  a copy for telemetry: every input's path None and company_source None; kinds, names, versions, hashes, company_version, tool_calls and refusals kept
  Exceptions in shaping/exception/step_shaping_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.engine.orchestrator.run.shaping.exception: class SEInvalidStepShapingException(SEInvalidModelException); SEStepShapingInvalidCompanySource, SEStepShapingInvalidCompanyVersion, SEStepShapingInvalidInputs, SEStepShapingInvalidRefusals, SEStepShapingInvalidToolCalls, each a subclass of SEInvalidStepShapingException
Every exception is built with two strings, the message then the cause.

### <a id="k03"></a>K03: Tests: the shaping field of JournalTask, old journals read unchanged

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/orchestrator/run/journal/task/test_shaping.py`

**Done when:** The file exists; `uv run pytest tests/model/engine/orchestrator/run/journal/task/test_shaping.py -n 2` fails only because the pinned names do not exist yet, never for a syntax error; `uv run ruff check` on it passes.

**Brief:**

Write the tests of the journal task's new `shaping` field: criteria 1, 2 and 6 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). The run journal of E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md) and REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md) holds the facts of the efficiency report. A task recorded before this requirement is read as before, its new field `not known`, per D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- Create `tests/model/engine/orchestrator/run/journal/task/test_shaping.py` with one `TestJournalTaskShaping` class. Do not change `test_task.py`, `test_tool.py` or `test_definition.py` of that folder.
- Cover these cases: a task with no `shaping` key reads with `shaping` None; a dumped task without shaping (`model_dump(mode="json", by_alias=True, exclude_none=True)`) has no `shaping` key; a task takes a `StepShaping` or a kebab-case dict; a bad value raises `SEJournalTaskInvalidShaping`; a round trip keeps the shaping.

Interface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.journal.task.task
  class JournalTask(BaseModel); existing fields (id, digest, state, started, ended, handoff, tool, definition) and model_config (extra forbid, frozen, validate_default, kebab-case aliases) unchanged; new field:
    shaping: Optional[StepShaping] = Field(default=None, description="What shaped the agent of the task's last step, or None when not known.")  key "shaping"; None stays None; a StepShaping, or a dict with kebab-case keys that validates as one; anything else raises SEJournalTaskInvalidShaping
Module hscaffold.model.engine.orchestrator.run.journal.task.exception gains, in task/exception/journal_task_exceptions.py and its sorted __all__:
  class SEJournalTaskInvalidShaping(SEInvalidJournalTaskException)
StepShaping is hscaffold.model.engine.orchestrator.run.shaping.shaping.StepShaping: fields inputs: List[ShapingInput] = [], company_source: Optional[str] = None, company_version: Optional[str] = None, tool_calls: Optional[Dict[str, int]] = None, refusals: Optional[List[HookRefusal]] = None, keys kebab-case (company-source, company-version, tool-calls). ShapingInput is hscaffold.model.engine.orchestrator.run.shaping.input.input.ShapingInput: kind: ShapingInputKind, name, version, hash (sha256:&lt;64 hex>), path, each Optional[str] = None; a pack kind needs a name. ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums): agent-pack, catalogue, override, personal-variant, workflow-pack.

### <a id="k04"></a>K04: Tests: the base output reader reads tool calls and refusals, not known by default

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/ai/output/test_reader.py`
- `tests/extension/adapter/ai/output/stand_in_reader.py`

**Done when:** Both files exist; `uv run pytest tests/extension/adapter/ai/output -n 2` fails only because the pinned names do not exist yet, never for a syntax error; `uv run ruff check` on both passes.

**Brief:**

Write the tests of criterion 2 of REQ-T06-27 at the adapter level (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). The tool calls by generic tool and the hook refusals are read from the tool's output where the tool reports them, and are `not known` otherwise. `read_output` of I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) turns what the process printed into the `AgentOutput`.

- `tests/extension/adapter/ai/output/stand_in_reader.py`: one class, `StandInOutputReader(AgentOutputReader[Dict[str, JsonValue]])`, `ADAPTER_ID = "stand-in"`, `DISPLAY_NAME = "Stand-in tool"`. It parses stdout as one JSON object with `self._json_object`, its text is the `result` string, it reads `tool-calls` as the tool calls and `refusals` (a list of `{"hook": str, "tool": str}`) as `HookRefusal`s, and returns None for each one absent.
- `tests/extension/adapter/ai/output/test_reader.py`: one `TestAgentOutputReader` class.
  - A reader that does not override the hooks gives `tool_calls` and `refusals` None.
  - The stand-in gives the counts and the refusals.
  - A bad count makes `read` raise `SEAdapterOutputUnreadable` (`hscaffold.model.extension.adapter.ai.exception`).
  - Text, result and tokens are read as before.
- No mocks: real reader subclasses. Do not touch the tests of the real adapters.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.output
  class AgentOutputReader(ABC, Generic[PayloadT]); existing members unchanged (ADAPTER_ID, DISPLAY_NAME, ACTION, _parse, _text, _unreadable, _check_exit_code, _json_object, _result, _tokens, read); new sync private hooks under Internal Helpers Methods:
    def _tool_calls(self, payload: PayloadT) -> Optional[Dict[str, int]]  returns None by default, meaning not known
    def _refusals(self, payload: PayloadT) -> Optional[List[HookRefusal]]  returns None by default, meaning not known
    def read(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput  unchanged signature; builds AgentOutput(text=..., result=..., tokens=self._tokens(payload), tool_calls=self._tool_calls(payload), refusals=self._refusals(payload)); an invalid value raises SEAdapterOutputUnreadable (hscaffold.model.extension.adapter.ai.exception) as today
AgentOutput (hscaffold.model.extension.adapter.ai.run.output.output) has tool_calls: Optional[Dict[str, int]] = None (keys AgentTool values: read, search, edit, write, shell; counts int >= 0, bool refused) and refusals: Optional[List[HookRefusal]] = None.
HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal): hook: str, tool: AgentTool (hscaffold.model.extension.adapter.ai.run.enums).
Test helper tests/extension/adapter/ai/output/stand_in_reader.py: class StandInOutputReader(AgentOutputReader[Dict[str, JsonValue]]), ADAPTER_ID = "stand-in", DISPLAY_NAME = "Stand-in tool", reads {"result": str, "tool-calls": {tool: count}, "refusals": [{"hook": str, "tool": str}]}.

### <a id="k05"></a>K05: Tests: instructions end with the turn limit and the time limit of the settings

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/agent/test_request.py`
- `tests/module/ticket/run/worker/test_worker.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/agent/test_request.py tests/module/ticket/run/worker/test_worker.py -n 2` fails only on the new time-limit assertions (missing TIME_LIMIT_LINE or the new argument), never for a syntax error; `uv run ruff check` on both files passes.

**Brief:**

Write the tests of criterion 3 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md), which extends criterion 2 of REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md). An agent's rendered instructions end with the turn limit and then the time limit of the run's settings, and a test fails when either differs from the setting. The time limit comes from the request's `timeout_s`.

- In `tests/engine/orchestrator/run/agent/test_request.py`, extend the existing test class. Do not add a file: that folder is at five files.
  - `instruction` with both limits ends with the turn line then the time line.
  - With only a timeout it ends with the time line.
  - With neither, the prompt is unchanged.
  - `build` gives a prompt that ends with `TIME_LIMIT_LINE.format(timeout_s=request.timeout_s)` and holds `TURN_LIMIT_LINE.format(max_turns=request.max_turns)` when there is a turn limit.
  - A parametrized test reads the limits back from the prompt and compares them with the request's `timeout_s` and `max_turns`.
- In `tests/module/ticket/run/worker/test_worker.py`, update the two existing tests:
  - the turn-limit test: the prompt holds the turn line and ends with the time line of the worker's timeout;
  - `test_without_a_turn_limit_the_prompt_is_unchanged`: rename it to say that the prompt ends with the time limit only.
  - Keep every other test as it is.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.agent.request
  class AgentRunRequestBuilder; existing members unchanged except:
    TURN_LIMIT_LINE: ClassVar[str] = "Turn limit: {max_turns} turns. Give your answer before you reach it."  (unchanged)
    TIME_LIMIT_LINE: ClassVar[str] = "Time limit: {timeout_s} seconds. Give your answer before you reach it."  (new)
    def instruction(self, prompt: str, max_turns: Optional[int], timeout_s: Optional[int] = None) -> str
      with max_turns None and timeout_s None: the prompt unchanged; otherwise prompt.rstrip() + "\n\n" + the lines joined by "\n": TURN_LIMIT_LINE.format(max_turns=max_turns) when max_turns is not None, then TIME_LIMIT_LINE.format(timeout_s=timeout_s) when timeout_s is not None; so the instructions end with the time limit line when there is a timeout
    def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest
      unchanged signature; the request's prompt is self.instruction(prompt, max_turns, timeout_s); request.timeout_s == timeout_s and request.max_turns == max_turns
  No new exception.

### <a id="k06"></a>K06: Tests: StepShapingBuilder and the journal recorder keeping each step's record

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/journal/shaping/test_shaping.py`
- `tests/engine/orchestrator/run/journal/journal/test_shaping.py`

**Done when:** Both files exist; `uv run pytest tests/engine/orchestrator/run/journal/shaping tests/engine/orchestrator/run/journal/journal -n 2` fails only because the pinned names do not exist yet, never for a syntax error; `uv run ruff check` on both passes.

**Brief:**

Write the engine tests of criteria 1, 2 and 6 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). When a step ends, the journal of REQ-T06-05 and E-F5-03 holds:
- the packs and catalogue that shaped it, with name, version and hash;
- the company source and version;
- the path and hash of each override and personal variant, never their content;
- its tool calls and hook refusals.

The journal is written atomically after each change (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md, docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md). An old journal is read as before (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). `record(event)` writes the journal (I-T06-01, docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md).

- `tests/engine/orchestrator/run/journal/shaping/test_shaping.py`: one `TestStepShapingBuilder` class, using `tmp_path` for real files.
  - `pack_input` maps the workflow, agent and catalogue pins and gives None for language and rule pins.
  - `file_input` gives the POSIX path relative to the root and `sha256:` of the bytes; an unreadable file gets hash None and no raise; the file's text is never in the record.
  - `build` orders the inputs: the packs, then the overrides, then the variants. It copies `tool_calls` and `refusals` from the output, and gives None for both without one.
- `tests/engine/orchestrator/run/journal/journal/test_shaping.py`: one `TestJournalRecorderShaping` class, with a real `JournalRecorder` on a `tmp_path` git folder. Copy the plan-building helpers you need into this file: do not import the folder's other test files, and do not change them, as the folder is at five files.
  - `task_ended(..., shaping=...)` saves the record, and `journal().task(id).shaping` reads it back.
  - `task_integrated` keeps it.
  - `adopt_plan` keeps it for a kept task.
  - `task_started` again clears it.
  - A `state.json` written before this ticket, with no `shaping` key, is parsed with `shaping` None, and `to_json` of it gives the same bytes.
- PackPin needs kind, name, source, version, engine (for example ">=0.1"), signature ("unsigned") and hash ("sha256:" + 64 hex).

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.journal.shaping.shaping
  class StepShapingBuilder
    PACK_KINDS: ClassVar[Dict[PackKind, ShapingInputKind]] = {PackKind.WORKFLOW: ShapingInputKind.WORKFLOW_PACK, PackKind.AGENT: ShapingInputKind.AGENT_PACK, PackKind.CATALOGUE: ShapingInputKind.CATALOGUE}
    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  attributes root, logger
    def pack_input(self, pin: PackPin) -> Optional[ShapingInput]  the pin's name, version and hash under its mapped kind; None for a kind not in PACK_KINDS (language, rule)
    def file_input(self, kind: ShapingInputKind, path: Path) -> ShapingInput  path written as POSIX relative to root when inside it, else the absolute POSIX path; hash "sha256:" + the hex SHA-256 of the file's bytes, or None when the file cannot be read (logged at WARNING, never raised); the content is never stored or logged
    def build(self, pins: Sequence[PackPin], overrides: Sequence[Path], variants: Sequence[Path], output: Optional[AgentOutput] = None, company_source: Optional[str] = None, company_version: Optional[str] = None) -> StepShaping
      inputs: the pack inputs in pin order (None skipped), then one OVERRIDE file input per override, then one PERSONAL_VARIANT file input per variant; tool_calls and refusals copied from output, None when output is None
Module hscaffold.engine.orchestrator.run.journal.journal
  class JournalRecorder; unchanged but:
    def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str] = None, shaping: Optional[StepShaping] = None) -> RunJournal  records shaping on the ended task; raises as today (SEJournalMissing, SEJournalUnknownTask, SEJournalTaskIntegrated, SEJournalTransitionRefused, SEJournalUnreadable, SEJournalUnwritable)
    task_integrated(task_id) keeps the task's shaping; adopt_plan(own_files, tasks) keeps the shaping of every task it keeps; task_started(task_id, tool) starts the task with shaping None
    _build_task(..., definition=None, shaping: Optional[StepShaping] = None)
    A state.json with no "shaping" key parses with every task's shaping None, and to_json of it is unchanged (exclude_none).
Models used: PackPin (hscaffold.model.extension.registry.source.pin.pin: kind, name, source, version, engine, signature, hash, previous); PackKind (hscaffold.model.extension.registry.source.enums: AGENT, CATALOGUE, LANGUAGE, RULE, WORKFLOW); ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums: AGENT_PACK, CATALOGUE, OVERRIDE, PERSONAL_VARIANT, WORKFLOW_PACK); ShapingInput (hscaffold.model.engine.orchestrator.run.shaping.input.input: kind, name, version, hash, path, property key); StepShaping (hscaffold.model.engine.orchestrator.run.shaping.shaping: inputs, company_source, company_version, tool_calls, refusals, inputs_of(kind), telemetry()); AgentOutput (hscaffold.model.extension.adapter.ai.run.output.output: text, result, tokens, tool_calls, refusals); HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal: hook, tool); JournalTask.shaping: Optional[StepShaping] = None; RunJournal.task(task_id) -> Optional[JournalTask].

### <a id="k07"></a>K07: Tests: the efficiency models StepFigures and VariantGroup

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/model/module/rule/efficiency/step/test_step.py`
- `tests/model/module/rule/efficiency/variant/test_variant.py`

**Done when:** Both files exist; `uv run pytest tests/model/module/rule/efficiency/step tests/model/module/rule/efficiency/variant -n 2` fails only because the pinned names do not exist yet, never for a syntax error; `uv run ruff check` on both passes.

**Brief:**

Write the model tests of the figures that the efficiency report compares by variant: criterion 4 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). The groups are compared on time, tokens, cost, rework and review findings. The report is the one of UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), and what the facts do not hold is written `not known` (E-F7-03, docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md).

- `tests/model/module/rule/efficiency/step/test_step.py`: one `TestStepFigures` class with the six model tests of AGENT.md. Also: a bool is refused for every number; a negative is refused; a step without shaping is valid (recorded before REQ-T06-27).
- `tests/model/module/rule/efficiency/variant/test_variant.py`: one `TestVariantGroup` class with the six model tests. Also: `steps` must be at least 1; an empty `value` or `context` is refused.

Interface (the tests and the code meet on it): Module hscaffold.model.module.rule.efficiency.step.step
  class StepFigures(BaseModel); model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)
    ticket: str  stripped non-empty; otherwise SEStepFiguresInvalidTicket
    task: str  stripped non-empty; otherwise SEStepFiguresInvalidTask
    shaping: Optional[StepShaping] = None  a StepShaping or a kebab-case dict that validates as one; None for a step recorded before REQ-T06-27; otherwise SEStepFiguresInvalidShaping
    time_s: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidTimeS (key time-s)
    tokens: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidTokens
    cost: Optional[float] = None  int or float >= 0, bool refused; otherwise SEStepFiguresInvalidCost
    rework: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidRework
    findings: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidFindings
  Exceptions in step/exception/step_figures_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.module.rule.efficiency.step.exception: class SEInvalidStepFiguresException(SEInvalidModelException); SEStepFiguresInvalidCost, SEStepFiguresInvalidFindings, SEStepFiguresInvalidRework, SEStepFiguresInvalidShaping, SEStepFiguresInvalidTask, SEStepFiguresInvalidTicket, SEStepFiguresInvalidTimeS, SEStepFiguresInvalidTokens, each a subclass of SEInvalidStepFiguresException
Module hscaffold.model.module.rule.efficiency.variant.variant
  class VariantGroup(BaseModel); the same model_config
    kind: ShapingInputKind  a ShapingInputKind or its value; otherwise SEVariantGroupInvalidKind
    value: str  stripped non-empty, the input's value in this group; otherwise SEVariantGroupInvalidValue
    context: str  stripped non-empty, the other inputs shared by the compared groups; otherwise SEVariantGroupInvalidContext
    steps: int  int >= 1, bool refused; otherwise SEVariantGroupInvalidSteps
    time_s: Optional[int] = None; tokens: Optional[int] = None; rework: Optional[int] = None; findings: Optional[int] = None  each int >= 0, bool refused; otherwise SEVariantGroupInvalidTimeS, SEVariantGroupInvalidTokens, SEVariantGroupInvalidRework, SEVariantGroupInvalidFindings
    cost: Optional[float] = None  int or float >= 0, bool refused; otherwise SEVariantGroupInvalidCost
  Exceptions in variant/exception/variant_group_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.module.rule.efficiency.variant.exception: class SEInvalidVariantGroupException(SEInvalidModelException); SEVariantGroupInvalidContext, SEVariantGroupInvalidCost, SEVariantGroupInvalidFindings, SEVariantGroupInvalidKind, SEVariantGroupInvalidRework, SEVariantGroupInvalidSteps, SEVariantGroupInvalidTimeS, SEVariantGroupInvalidTokens, SEVariantGroupInvalidValue, each a subclass of SEInvalidVariantGroupException
StepShaping is hscaffold.model.engine.orchestrator.run.shaping.shaping.StepShaping (inputs: List[ShapingInput] = [], company_source, company_version, tool_calls, refusals); ShapingInputKind is hscaffold.model.engine.orchestrator.run.shaping.enums.ShapingInputKind (agent-pack, catalogue, override, personal-variant, workflow-pack). Every exception is built with two strings, the message then the cause.

### <a id="k08"></a>K08: Tests: the variant comparison of the efficiency report and the stand-in run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/efficiency/report/variant/test_variant.py`
- `tests/module/rule/efficiency/report/variant/test_run.py`
- `tests/module/rule/efficiency/report/variant/stand_in_tool.py`

**Done when:** The three files exist; `uv run pytest tests/module/rule/efficiency/report/variant -n 2` fails only because the pinned names do not exist yet, never for a syntax error; `uv run ruff check` on the files passes.

**Brief:**

Write the tests of criteria 4 and 7 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md).
- Criterion 4: the efficiency report of UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md) groups the steps by any input of criterion 1 and compares the groups on time, tokens, cost, rework and review findings, one input changing at a time. What is missing is written `not known` (E-F7-03, docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md).
- Criterion 7: a stand-in run with a pinned pack, a project override and a personal variant, and a stand-in tool that reports its tool calls and a hook refusal. Each step's record holds their versions and hashes, and a report grouped by override is written. The tests must run on Windows, macOS and Linux: only `tmp_path` and `Path`, no shell.

- `tests/module/rule/efficiency/report/variant/test_variant.py`: one `TestVariantComparison` class.
  - `value_of` and `context_of` for a step with and without shaping.
  - `groups` keeps only contexts with at least two values, sums the known figures, and gives None when no step knows a figure.
  - Steps recorded before REQ-T06-27 fall under `not known`.
  - `section` writes the header, one row per group and `not known` cells, or the EMPTY line, and ends with one line feed.
- `tests/module/rule/efficiency/report/variant/stand_in_tool.py`: one class, `StandInToolReader(AgentOutputReader[Dict[str, JsonValue]])`, `ADAPTER_ID = "stand-in"`. It reads a JSON object `{"result": str, "tool-calls": {...}, "refusals": [{"hook": str, "tool": str}]}` through `_tool_calls` and `_refusals`.
- `tests/module/rule/efficiency/report/variant/test_run.py`: one `TestStandInRun` class.
  1. Write a pinned workflow pack (PackPin), a project override file and a personal variant file under `tmp_path`.
  2. Read the stand-in tool's output, which reports `{"shell": 2, "read": 3}` and one refusal.
  3. Build each step's record with `StepShapingBuilder`.
  4. Record two steps through `JournalRecorder.begin`, `task_started` and `task_ended(..., shaping=...)`, with two different override files.
  5. Assert that each journal task's shaping holds the pack version and hash, the override and variant hashes, the tool calls and the refusal, and never the files' text.
  6. Assert that `shaping.telemetry()` holds no variant path.
  7. Build `StepFigures` from the journal tasks, group them with `VariantComparison.groups(..., ShapingInputKind.OVERRIDE)`, and write the section with `EfficiencyReportFile(root).write("P9", text)`.
  8. Assert that the file holds two override rows.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.efficiency.report.variant.variant
  class VariantComparison
    NOT_KNOWN: ClassVar[str] = "not known"
    NONE: ClassVar[str] = "none"
    HEADING: ClassVar[str] = "## Variants"
    HEADER: ClassVar[str] = "| Input | Value | Other inputs | Steps | Time (s) | Tokens | Cost | Rework | Findings |"
    SEPARATOR: ClassVar[str] = "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"
    EMPTY: ClassVar[str] = "No variant to compare: no input changed alone."
    def __init__(self, logger: Optional[Logger] = None) -> None
    def value_of(self, step: StepFigures, kind: ShapingInputKind) -> str  NOT_KNOWN when step.shaping is None; NONE when it has no input of kind; else the ShapingInput.key of its inputs of kind, sorted, joined by ", "
    def context_of(self, step: StepFigures, kind: ShapingInputKind) -> str  NOT_KNOWN when step.shaping is None; else the sorted keys of every input of another kind, plus f"company {company_version}" when company_version is set, joined by ", ", or NONE when there is none
    def groups(self, steps: Sequence[StepFigures], kind: ShapingInputKind) -> List[VariantGroup]  the steps grouped by (context_of, value_of); a context is kept only when it holds at least two distinct values (one input changing at a time); each figure (time_s, tokens, cost, rework, findings) is the sum over the group's steps that know it, None when none does; sorted by context, then value
    def section(self, groups: Sequence[VariantGroup]) -> str  HEADING, "", HEADER, SEPARATOR, then one row per group "| {kind.value} | {value} | {context} | {steps} | {time_s} | {tokens} | {cost} | {rework} | {findings} |" with None written NOT_KNOWN and cost written str(cost); with no group HEADING, "", EMPTY; lines joined by "\n", ending with one "\n"
  No exception raised.
Models: StepFigures (hscaffold.model.module.rule.efficiency.step.step: ticket: str, task: str, shaping: Optional[StepShaping] = None, time_s, tokens, rework, findings: Optional[int] = None, cost: Optional[float] = None); VariantGroup (hscaffold.model.module.rule.efficiency.variant.variant: kind: ShapingInputKind, value: str, context: str, steps: int >= 1, time_s, tokens, rework, findings: Optional[int] = None, cost: Optional[float] = None); ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums: AGENT_PACK "agent-pack", CATALOGUE "catalogue", OVERRIDE "override", PERSONAL_VARIANT "personal-variant", WORKFLOW_PACK "workflow-pack"); ShapingInput (hscaffold.model.engine.orchestrator.run.shaping.input.input: kind, name, version, hash, path: Optional[str]; property key: f"{name}@{version or 'not known'} {hash or 'not known'}" for packs and catalogue, f"{path or 'not known'} {hash or 'not known'}" for override and personal variant); StepShaping (hscaffold.model.engine.orchestrator.run.shaping.shaping: inputs: List[ShapingInput] = [], company_source, company_version: Optional[str] = None, tool_calls: Optional[Dict[str, int]] = None, refusals: Optional[List[HookRefusal]] = None; inputs_of(kind) -> List[ShapingInput]; telemetry() -> StepShaping with every path and the company source None).
For the stand-in run: StepShapingBuilder(root: Path, logger=None) of hscaffold.engine.orchestrator.run.journal.shaping.shaping, with build(pins: Sequence[PackPin], overrides: Sequence[Path], variants: Sequence[Path], output: Optional[AgentOutput] = None, company_source: Optional[str] = None, company_version: Optional[str] = None) -> StepShaping (inputs: packs, then overrides, then variants; paths POSIX relative to root; hash sha256 of the bytes); JournalRecorder(git_dir: Path, ticket: str) of hscaffold.engine.orchestrator.run.journal.journal, with begin(own_files, tasks) -> RunJournal, task_started(task_id, tool=None), task_ended(task_id, state: JournalTaskState, handoff: Optional[str] = None, shaping: Optional[StepShaping] = None) -> RunJournal, journal() -> Optional[RunJournal]; RunJournal.task(task_id) -> Optional[JournalTask] with JournalTask.shaping: Optional[StepShaping]; AgentOutputReader[PayloadT] of hscaffold.extension.adapter.ai.output with the overridable hooks _tool_calls(payload) -> Optional[Dict[str, int]] and _refusals(payload) -> Optional[List[HookRefusal]], and read(stdout, stderr, exit_code) -> AgentOutput; HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal: hook: str, tool: AgentTool); PackPin (hscaffold.model.extension.registry.source.pin.pin: kind: PackKind, name, source, version, engine, signature, hash); EfficiencyReportFile(root: Path) of hscaffold.module.rule.efficiency.report.report with write(phase: str, text: str) -> Path and read(phase) -> str.

### <a id="k09"></a>K09: HookRefusal model and the tool calls and refusals of AgentOutput

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/adapter/ai/run/refusal/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/run/refusal/refusal.py`
- `src/hscaffold/model/extension/adapter/ai/run/refusal/exception/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/run/refusal/exception/hook_refusal_exceptions.py`
- `src/hscaffold/model/extension/adapter/ai/run/output/output.py`
- `src/hscaffold/model/extension/adapter/ai/run/output/exception/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/run/output/exception/agent_output_exceptions.py`

**Done when:** `uv run pytest tests/model/extension/adapter/ai -n 2` and `uv run pytest tests/extension/adapter/ai -n 2` pass; `uv run pytest tests/convention -n 2` passes; `uv run ruff check src/hscaffold/model/extension/adapter/ai` and `uv run mypy src/hscaffold/model/extension/adapter/ai` are clean.

**Brief:**

Implement criterion 2 of REQ-T06-27 at the model level (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). The output of a run carries its tool calls by generic tool and its hook refusals, `None` meaning `not known`. A field added to a result has a default, per I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md) and I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).

- Create the `HookRefusal` model and its grouped exceptions, and add the two fields and their exceptions to `AgentOutput`, exactly as the interface says.
- Follow AGENT.md, Pydantic models:
  - `Field(description=...)` on every field, and a `validate_<field>` (`mode="before"`, no `@classmethod`) raising its own exception, with the message on two strings (`Invalid <field>: {value!r}.`, `Must be ...`).
  - Models never log.
  - Imports only from `hscaffold.model` and `hscaffold.core.exception`.
  - Google docstrings with `Attributes:`.
  - `exception/__init__.py` re-exports in a sorted `__all__`.
- Run the tests of K01 and keep the rest of the suite green: `uv run pytest tests/model/extension/adapter/ai tests/extension/adapter/ai -n 2`.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.adapter.ai.run.refusal.refusal
  class HookRefusal(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True)
    hook: str = Field(description=...)  required; a string, stripped, non-empty; otherwise SEHookRefusalInvalidHook
    tool: AgentTool = Field(description=...)  required; an AgentTool (hscaffold.model.extension.adapter.ai.run.enums) or its value (read, search, edit, write, shell); otherwise SEHookRefusalInvalidTool
Module hscaffold.model.extension.adapter.ai.run.refusal.exception (package re-exporting, sorted __all__), defined in refusal/exception/hook_refusal_exceptions.py:
  class SEInvalidHookRefusalException(SEInvalidModelException)
  class SEHookRefusalInvalidHook(SEInvalidHookRefusalException)
  class SEHookRefusalInvalidTool(SEInvalidHookRefusalException)
Module hscaffold.model.extension.adapter.ai.run.output.output
  class AgentOutput(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True); existing fields text: str = "", result: Optional[Dict[str, JsonValue]] = None, tokens: Optional[Dict[str, int]] = None unchanged; new fields:
    tool_calls: Optional[Dict[str, int]] = None  the count of tool calls by generic tool; None means not known; each key an AgentTool value (stripped), each count an int of at least 0 (bool refused); anything else raises SEAgentOutputInvalidToolCalls
    refusals: Optional[List[HookRefusal]] = None  each hook refusal; None means not known, [] means none reported; each item a HookRefusal or a dict that validates as one; anything else raises SEAgentOutputInvalidRefusals
Module hscaffold.model.extension.adapter.ai.run.output.exception gains, in output/exception/agent_output_exceptions.py and its sorted __all__:
  class SEAgentOutputInvalidRefusals(SEInvalidAgentOutputException)
  class SEAgentOutputInvalidToolCalls(SEInvalidAgentOutputException)
Every exception is built with two strings, the message then the cause: SEX(f"Invalid &lt;field>: {value!r}.", "Must be ...").

### <a id="k13"></a>K13: Instructions end with the turn limit and the time limit

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/agent/request.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/agent -n 2` and `uv run pytest tests/module/ticket/run -n 2` pass; `uv run pytest tests/convention -n 2` passes; `uv run ruff check` and `uv run mypy` on request.py are clean.

**Brief:**

Implement criterion 3 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md), which extends criterion 2 of REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md). An agent's instructions end with the turn limit and the time limit of the run's settings, the time limit coming from `timeout_s`.

- Add `TIME_LIMIT_LINE` to `AgentRunRequestBuilder`, with its line in the class's `Attributes:`.
- Give `instruction` its `timeout_s` argument, and make `build` pass `timeout_s`, as the interface says.
- Log at DEBUG which limits end the instructions.
- This file is in T9.54's lock folder only by its README: change no other file of `src/hscaffold/engine/orchestrator/`.
- Make the tests of K05 pass: `tests/engine/orchestrator/run/agent/test_request.py` and `tests/module/ticket/run/worker/test_worker.py`. Run `tests/engine/orchestrator/run/agent` and `tests/module/ticket/run` to check that nothing else depended on the old ending.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.agent.request
  class AgentRunRequestBuilder; existing members unchanged except:
    TURN_LIMIT_LINE: ClassVar[str] = "Turn limit: {max_turns} turns. Give your answer before you reach it."  (unchanged)
    TIME_LIMIT_LINE: ClassVar[str] = "Time limit: {timeout_s} seconds. Give your answer before you reach it."  (new)
    def instruction(self, prompt: str, max_turns: Optional[int], timeout_s: Optional[int] = None) -> str
      with max_turns None and timeout_s None: the prompt unchanged; otherwise prompt.rstrip() + "\n\n" + the lines joined by "\n": TURN_LIMIT_LINE.format(max_turns=max_turns) when max_turns is not None, then TIME_LIMIT_LINE.format(timeout_s=timeout_s) when timeout_s is not None; so the instructions end with the time limit line when there is a timeout
    def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest
      unchanged signature; the request's prompt is self.instruction(prompt, max_turns, timeout_s); request.timeout_s == timeout_s and request.max_turns == max_turns
  No new exception.

### <a id="k10"></a>K10: The shaping models: ShapingInputKind, ShapingInput and StepShaping

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09) | [K11](#k11), [K15](#k15), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/run/shaping/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/shaping/enums.py`
- `src/hscaffold/model/engine/orchestrator/run/shaping/shaping.py`
- `src/hscaffold/model/engine/orchestrator/run/shaping/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/shaping/exception/step_shaping_exceptions.py`
- `src/hscaffold/model/engine/orchestrator/run/shaping/input/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/shaping/input/input.py`
- `src/hscaffold/model/engine/orchestrator/run/shaping/input/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/shaping/input/exception/shaping_input_exceptions.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/run/shaping -n 2` passes; `uv run pytest tests/convention -n 2` passes; `uv run ruff check src/hscaffold/model/engine/orchestrator/run/shaping` and `uv run mypy src/hscaffold/model/engine/orchestrator/run/shaping` are clean.

**Brief:**

Implement the record of what shaped a step's agent: criteria 1, 2 and 5 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). It holds the names, versions and hashes of the packs and catalogue, the company source and version, and the paths and hashes of overrides and personal variants, never their content. Its telemetry form drops every path and the company source.

- Create the package exactly as the interface says.
- Follow AGENT.md, Pydantic models and Data and enums:
  - `@unique` `StrEnum` in `enums.py` with its members under `Attributes:`.
  - Kebab-case keys (D38), `Field(description=...)` and a `validate_<field>` raising its own exception on every field.
  - `@model_validator(mode="after")` for the missing name.
  - The `key` property under "Publicly Exposed Methods".
  - No logging, imports only from `hscaffold.model` and `hscaffold.core.exception`, and a sorted `__all__` in each `exception/__init__.py`.
  - No more than five Python files a folder.
- `telemetry()` returns a new validated `StepShaping` (`model_copy(update=...)` on frozen models).
- Make the tests of K02 pass.

Interface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.shaping.enums
  @unique class ShapingInputKind(StrEnum): AGENT_PACK = "agent-pack"; CATALOGUE = "catalogue"; OVERRIDE = "override"; PERSONAL_VARIANT = "personal-variant"; WORKFLOW_PACK = "workflow-pack"
Module hscaffold.model.engine.orchestrator.run.shaping.input.input
  class ShapingInput(BaseModel); model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)
    NOT_KNOWN: ClassVar[str] = "not known"
    HASH_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
    PACK_KINDS: ClassVar[Tuple[ShapingInputKind, ...]] = (ShapingInputKind.WORKFLOW_PACK, ShapingInputKind.AGENT_PACK, ShapingInputKind.CATALOGUE)
    kind: ShapingInputKind  required; a ShapingInputKind or its value; otherwise SEShapingInputInvalidKind
    name: Optional[str] = None  a stripped non-empty string; otherwise SEShapingInputInvalidName
    version: Optional[str] = None  a stripped non-empty string; otherwise SEShapingInputInvalidVersion
    hash: Optional[str] = None  matches HASH_PATTERN; otherwise SEShapingInputInvalidHash; None means not known
    path: Optional[str] = None  a stripped non-empty POSIX path (no backslash); otherwise SEShapingInputInvalidPath
    model_validator(mode="after"): a kind in PACK_KINDS with name None raises SEShapingInputMissingName
    @property def key(self) -> str: for a kind in PACK_KINDS f"{name}@{version or NOT_KNOWN} {hash or NOT_KNOWN}"; for OVERRIDE and PERSONAL_VARIANT f"{path or NOT_KNOWN} {hash or NOT_KNOWN}"
  Exceptions in input/exception/shaping_input_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.engine.orchestrator.run.shaping.input.exception: class SEInvalidShapingInputException(SEInvalidModelException); SEShapingInputInvalidHash, SEShapingInputInvalidKind, SEShapingInputInvalidName, SEShapingInputInvalidPath, SEShapingInputInvalidVersion, SEShapingInputMissingName, each a subclass of SEInvalidShapingInputException
Module hscaffold.model.engine.orchestrator.run.shaping.shaping
  class StepShaping(BaseModel); the same model_config as ShapingInput (keys inputs, company-source, company-version, tool-calls, refusals)
    inputs: List[ShapingInput] = []  None becomes []; a list of ShapingInput or of dicts that validate as one; otherwise SEStepShapingInvalidInputs
    company_source: Optional[str] = None  stripped non-empty; otherwise SEStepShapingInvalidCompanySource
    company_version: Optional[str] = None  stripped non-empty; otherwise SEStepShapingInvalidCompanyVersion
    tool_calls: Optional[Dict[str, int]] = None  keys AgentTool values (hscaffold.model.extension.adapter.ai.run.enums), counts int >= 0, bool refused; None means not known; otherwise SEStepShapingInvalidToolCalls
    refusals: Optional[List[HookRefusal]] = None  HookRefusal of hscaffold.model.extension.adapter.ai.run.refusal.refusal (fields hook: str, tool: AgentTool), or dicts that validate as one; None means not known; otherwise SEStepShapingInvalidRefusals
    def inputs_of(self, kind: ShapingInputKind) -> List[ShapingInput]  the inputs of that kind, in record order
    def telemetry(self) -> StepShaping  a copy for telemetry: every input's path None and company_source None; kinds, names, versions, hashes, company_version, tool_calls and refusals kept
  Exceptions in shaping/exception/step_shaping_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.engine.orchestrator.run.shaping.exception: class SEInvalidStepShapingException(SEInvalidModelException); SEStepShapingInvalidCompanySource, SEStepShapingInvalidCompanyVersion, SEStepShapingInvalidInputs, SEStepShapingInvalidRefusals, SEStepShapingInvalidToolCalls, each a subclass of SEInvalidStepShapingException
Every exception is built with two strings, the message then the cause.

### <a id="k12"></a>K12: The base output reader reads tool calls and refusals, not known by default

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K09](#k09) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/output.py`

**Done when:** `uv run pytest tests/extension/adapter/ai -n 2` passes; `uv run pytest tests/convention -n 2` passes; `uv run ruff check src/hscaffold/extension/adapter/ai/output.py` and `uv run mypy src/hscaffold/extension/adapter/ai/output.py` are clean.

**Brief:**

Implement criterion 2 of REQ-T06-27 in the base reader (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). A run's output carries the tool calls by generic tool and each hook refusal where the tool reports them, and `not known` (None) otherwise. `read_output` turns what the process printed into the `AgentOutput` (I-T05-01, docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md; docs/technical/interfaces/ai-tool.md, which is read only).

- Add the two sync private hooks, `_tool_calls` and `_refusals`, after `_tokens` under "Internal Helpers Methods", each returning None with a Google docstring.
- Pass both to `AgentOutput` in `read`.
- Say in the class's `Notes:` that a reader overrides them only for a tool known to report them.
- Do not change any real adapter's reader in `src/hscaffold/extension/adapter/ai/*/output/`. The specifications give no format for them, so they inherit `not known`.
- The folder `src/hscaffold/extension/adapter/ai/` is at five Python files: add no file there.
- Make the tests of K04 pass.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.output
  class AgentOutputReader(ABC, Generic[PayloadT]); existing members unchanged (ADAPTER_ID, DISPLAY_NAME, ACTION, _parse, _text, _unreadable, _check_exit_code, _json_object, _result, _tokens, read); new sync private hooks under Internal Helpers Methods:
    def _tool_calls(self, payload: PayloadT) -> Optional[Dict[str, int]]  returns None by default, meaning not known
    def _refusals(self, payload: PayloadT) -> Optional[List[HookRefusal]]  returns None by default, meaning not known
    def read(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput  unchanged signature; builds AgentOutput(text=..., result=..., tokens=self._tokens(payload), tool_calls=self._tool_calls(payload), refusals=self._refusals(payload)); an invalid value raises SEAdapterOutputUnreadable (hscaffold.model.extension.adapter.ai.exception) as today
AgentOutput (hscaffold.model.extension.adapter.ai.run.output.output) has tool_calls: Optional[Dict[str, int]] = None (keys AgentTool values: read, search, edit, write, shell; counts int >= 0, bool refused) and refusals: Optional[List[HookRefusal]] = None.
HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal): hook: str, tool: AgentTool (hscaffold.model.extension.adapter.ai.run.enums).
Test helper tests/extension/adapter/ai/output/stand_in_reader.py: class StandInOutputReader(AgentOutputReader[Dict[str, JsonValue]]), ADAPTER_ID = "stand-in", DISPLAY_NAME = "Stand-in tool", reads {"result": str, "tool-calls": {tool: count}, "refusals": [{"hook": str, "tool": str}]}.

### <a id="k11"></a>K11: The shaping field of JournalTask

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K10](#k10) | [K14](#k14), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/run/journal/task/task.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/run/journal -n 2` and `uv run pytest tests/engine/orchestrator/run/journal -n 2` pass; `uv run pytest tests/convention -n 2` passes; `uv run ruff check` and `uv run mypy` on the three files are clean.

**Brief:**

Add the record of what shaped each step to the journal task: criteria 1, 2 and 6 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). The record goes into the run journal of E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md) and REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md). A journal written before this ticket reads as before (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- Add the `shaping` field and `validate_shaping` (`mode="before"`) to `JournalTask`, with `SEJournalTaskInvalidShaping` in the grouped file, sorted after the base, and in the sorted `__all__`.
- Add it to the class docstring's `Attributes:`.
- Wrap a failed nested validation in `SEJournalTaskInvalidShaping` (`from error`).
- Do not touch `journal.py` or the journal's own exceptions of `src/hscaffold/model/engine/orchestrator/run/journal/`: they belong to T9.54.
- Make the tests of K03 pass, and keep `tests/model/engine/orchestrator/run/journal` green.

Interface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.journal.task.task
  class JournalTask(BaseModel); existing fields (id, digest, state, started, ended, handoff, tool, definition) and model_config (extra forbid, frozen, validate_default, kebab-case aliases) unchanged; new field:
    shaping: Optional[StepShaping] = Field(default=None, description="What shaped the agent of the task's last step, or None when not known.")  key "shaping"; None stays None; a StepShaping, or a dict with kebab-case keys that validates as one; anything else raises SEJournalTaskInvalidShaping
Module hscaffold.model.engine.orchestrator.run.journal.task.exception gains, in task/exception/journal_task_exceptions.py and its sorted __all__:
  class SEJournalTaskInvalidShaping(SEInvalidJournalTaskException)
StepShaping is hscaffold.model.engine.orchestrator.run.shaping.shaping.StepShaping: fields inputs: List[ShapingInput] = [], company_source: Optional[str] = None, company_version: Optional[str] = None, tool_calls: Optional[Dict[str, int]] = None, refusals: Optional[List[HookRefusal]] = None, keys kebab-case (company-source, company-version, tool-calls). ShapingInput is hscaffold.model.engine.orchestrator.run.shaping.input.input.ShapingInput: kind: ShapingInputKind, name, version, hash (sha256:&lt;64 hex>), path, each Optional[str] = None; a pack kind needs a name. ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums): agent-pack, catalogue, override, personal-variant, workflow-pack.

### <a id="k15"></a>K15: The efficiency models StepFigures and VariantGroup

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K10](#k10) | [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/efficiency/step/__init__.py`
- `src/hscaffold/model/module/rule/efficiency/step/step.py`
- `src/hscaffold/model/module/rule/efficiency/step/exception/__init__.py`
- `src/hscaffold/model/module/rule/efficiency/step/exception/step_figures_exceptions.py`
- `src/hscaffold/model/module/rule/efficiency/variant/__init__.py`
- `src/hscaffold/model/module/rule/efficiency/variant/variant.py`
- `src/hscaffold/model/module/rule/efficiency/variant/exception/__init__.py`
- `src/hscaffold/model/module/rule/efficiency/variant/exception/variant_group_exceptions.py`

**Done when:** `uv run pytest tests/model/module/rule/efficiency -n 2` passes; `uv run pytest tests/convention -n 2` passes; `uv run ruff check` and `uv run mypy` on src/hscaffold/model/module/rule/efficiency are clean.

**Brief:**

Implement the models of the efficiency report's comparison of variants: criterion 4 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). Steps are compared on time, tokens, cost, rework and review findings, and what is missing is `not known`. This follows UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md) and E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md).

- Create both packages exactly as the interface says.
- Follow AGENT.md, Pydantic models:
  - `Field(description=...)` on every field, and a `validate_<field>` raising its own exception (fields with the same rule may share a validator);
  - bool refused where a number is expected, strings stripped;
  - no logging, imports only from `hscaffold.model` and `hscaffold.core.exception`;
  - sorted `__all__`; units in names (`time_s`).
- Make the tests of K07 pass.

Interface (the tests and the code meet on it): Module hscaffold.model.module.rule.efficiency.step.step
  class StepFigures(BaseModel); model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)
    ticket: str  stripped non-empty; otherwise SEStepFiguresInvalidTicket
    task: str  stripped non-empty; otherwise SEStepFiguresInvalidTask
    shaping: Optional[StepShaping] = None  a StepShaping or a kebab-case dict that validates as one; None for a step recorded before REQ-T06-27; otherwise SEStepFiguresInvalidShaping
    time_s: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidTimeS (key time-s)
    tokens: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidTokens
    cost: Optional[float] = None  int or float >= 0, bool refused; otherwise SEStepFiguresInvalidCost
    rework: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidRework
    findings: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidFindings
  Exceptions in step/exception/step_figures_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.module.rule.efficiency.step.exception: class SEInvalidStepFiguresException(SEInvalidModelException); SEStepFiguresInvalidCost, SEStepFiguresInvalidFindings, SEStepFiguresInvalidRework, SEStepFiguresInvalidShaping, SEStepFiguresInvalidTask, SEStepFiguresInvalidTicket, SEStepFiguresInvalidTimeS, SEStepFiguresInvalidTokens, each a subclass of SEInvalidStepFiguresException
Module hscaffold.model.module.rule.efficiency.variant.variant
  class VariantGroup(BaseModel); the same model_config
    kind: ShapingInputKind  a ShapingInputKind or its value; otherwise SEVariantGroupInvalidKind
    value: str  stripped non-empty, the input's value in this group; otherwise SEVariantGroupInvalidValue
    context: str  stripped non-empty, the other inputs shared by the compared groups; otherwise SEVariantGroupInvalidContext
    steps: int  int >= 1, bool refused; otherwise SEVariantGroupInvalidSteps
    time_s: Optional[int] = None; tokens: Optional[int] = None; rework: Optional[int] = None; findings: Optional[int] = None  each int >= 0, bool refused; otherwise SEVariantGroupInvalidTimeS, SEVariantGroupInvalidTokens, SEVariantGroupInvalidRework, SEVariantGroupInvalidFindings
    cost: Optional[float] = None  int or float >= 0, bool refused; otherwise SEVariantGroupInvalidCost
  Exceptions in variant/exception/variant_group_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.module.rule.efficiency.variant.exception: class SEInvalidVariantGroupException(SEInvalidModelException); SEVariantGroupInvalidContext, SEVariantGroupInvalidCost, SEVariantGroupInvalidFindings, SEVariantGroupInvalidKind, SEVariantGroupInvalidRework, SEVariantGroupInvalidSteps, SEVariantGroupInvalidTimeS, SEVariantGroupInvalidTokens, SEVariantGroupInvalidValue, each a subclass of SEInvalidVariantGroupException
StepShaping is hscaffold.model.engine.orchestrator.run.shaping.shaping.StepShaping (inputs: List[ShapingInput] = [], company_source, company_version, tool_calls, refusals); ShapingInputKind is hscaffold.model.engine.orchestrator.run.shaping.enums.ShapingInputKind (agent-pack, catalogue, override, personal-variant, workflow-pack). Every exception is built with two strings, the message then the cause.

### <a id="k14"></a>K14: StepShapingBuilder and the journal recorder keeping each step's record

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K10](#k10), [K11](#k11) | [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/journal/shaping/__init__.py`
- `src/hscaffold/engine/orchestrator/run/journal/shaping/shaping.py`
- `src/hscaffold/engine/orchestrator/run/journal/journal.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/journal -n 2` and `uv run pytest tests/module/ticket/run -n 2` pass; `uv run pytest tests/convention -n 2` passes; `uv run ruff check` and `uv run mypy` on src/hscaffold/engine/orchestrator/run/journal are clean.

**Brief:**

Implement criteria 1, 2 and 6 of REQ-T06-27 in the engine (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). When a step ends, the journal holds what shaped its agent, its tool calls and its hook refusals. The journal is written atomically after each change (E-F5-03, docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md; REQ-T06-05, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md). `record(event)` writes it (I-T06-01, docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md). A journal written before reads and writes unchanged (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- Create `StepShapingBuilder`:
  - hash with `hashlib.sha256` over the file's bytes;
  - catch `OSError` on read, log a WARNING with `type(error).__name__` and record hash None;
  - **never log or store a file's content.**
- Extend `JournalRecorder`:
  - `_build_task` takes `shaping` and puts `shaping.model_dump(mode="json", by_alias=True, exclude_none=True)` under the `shaping` key;
  - `task_ended` takes `shaping`;
  - `task_integrated` and `_adopt_task` pass `task.shaping` on;
  - `task_started` passes none.
- `journal.py` is held by T9.54, so this ticket starts after T9.54: build on the file as it then is.
- Follow AGENT.md:
  - the logger stored by the class itself, lazy log arguments, DEBUG for decisions and INFO for what was done;
  - Google docstrings with `Args:`, `Returns:` and `Raises:`;
  - no logic at module level.
- Make the tests of K06 pass, and keep `tests/engine/orchestrator/run` green.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.journal.shaping.shaping
  class StepShapingBuilder
    PACK_KINDS: ClassVar[Dict[PackKind, ShapingInputKind]] = {PackKind.WORKFLOW: ShapingInputKind.WORKFLOW_PACK, PackKind.AGENT: ShapingInputKind.AGENT_PACK, PackKind.CATALOGUE: ShapingInputKind.CATALOGUE}
    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  attributes root, logger
    def pack_input(self, pin: PackPin) -> Optional[ShapingInput]  the pin's name, version and hash under its mapped kind; None for a kind not in PACK_KINDS (language, rule)
    def file_input(self, kind: ShapingInputKind, path: Path) -> ShapingInput  path written as POSIX relative to root when inside it, else the absolute POSIX path; hash "sha256:" + the hex SHA-256 of the file's bytes, or None when the file cannot be read (logged at WARNING, never raised); the content is never stored or logged
    def build(self, pins: Sequence[PackPin], overrides: Sequence[Path], variants: Sequence[Path], output: Optional[AgentOutput] = None, company_source: Optional[str] = None, company_version: Optional[str] = None) -> StepShaping
      inputs: the pack inputs in pin order (None skipped), then one OVERRIDE file input per override, then one PERSONAL_VARIANT file input per variant; tool_calls and refusals copied from output, None when output is None
Module hscaffold.engine.orchestrator.run.journal.journal
  class JournalRecorder; unchanged but:
    def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str] = None, shaping: Optional[StepShaping] = None) -> RunJournal  records shaping on the ended task; raises as today (SEJournalMissing, SEJournalUnknownTask, SEJournalTaskIntegrated, SEJournalTransitionRefused, SEJournalUnreadable, SEJournalUnwritable)
    task_integrated(task_id) keeps the task's shaping; adopt_plan(own_files, tasks) keeps the shaping of every task it keeps; task_started(task_id, tool) starts the task with shaping None
    _build_task(..., definition=None, shaping: Optional[StepShaping] = None)
    A state.json with no "shaping" key parses with every task's shaping None, and to_json of it is unchanged (exclude_none).
Models used: PackPin (hscaffold.model.extension.registry.source.pin.pin: kind, name, source, version, engine, signature, hash, previous); PackKind (hscaffold.model.extension.registry.source.enums: AGENT, CATALOGUE, LANGUAGE, RULE, WORKFLOW); ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums: AGENT_PACK, CATALOGUE, OVERRIDE, PERSONAL_VARIANT, WORKFLOW_PACK); ShapingInput (hscaffold.model.engine.orchestrator.run.shaping.input.input: kind, name, version, hash, path, property key); StepShaping (hscaffold.model.engine.orchestrator.run.shaping.shaping: inputs, company_source, company_version, tool_calls, refusals, inputs_of(kind), telemetry()); AgentOutput (hscaffold.model.extension.adapter.ai.run.output.output: text, result, tokens, tool_calls, refusals); HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal: hook, tool); JournalTask.shaping: Optional[StepShaping] = None; RunJournal.task(task_id) -> Optional[JournalTask].

### <a id="k16"></a>K16: The variant comparison section of the efficiency report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K08](#k08), [K12](#k12), [K14](#k14), [K15](#k15) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/efficiency/report/variant/__init__.py`
- `src/hscaffold/module/rule/efficiency/report/variant/variant.py`
- `tests/module/rule/efficiency/epic/writing/test_writing.py`

**Done when:** `uv run pytest tests/module/rule/efficiency -n 2` passes; `uv run pytest tests/convention -n 2` passes; `uv run ruff check` and `uv run mypy` on src/hscaffold/module/rule/efficiency/report are clean.

**Brief:**

Implement criterion 4 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md), and make the stand-in run of criterion 7 pass. The efficiency report of UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md) groups the steps by any input of criterion 1 and compares the groups on time, tokens, cost, rework and review findings, one input changing at a time. Missing figures are written `not known` (E-F7-03, docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md). Every figure comes from the collected facts. The budget is NFR-PERF-08 (docs/specs/05-non-functional/performance.md): stay linear in the number of steps.

- Create `VariantComparison` exactly as the interface says, in the module layer (it imports `model` only).
- Follow AGENT.md:
  - the logger stored by the class, lazy log arguments, DEBUG for decisions and INFO for what was done;
  - **no report text logged**, only counts;
  - Google docstrings;
  - `match`/`case` on the enum where it branches;
  - constants as `ClassVar`s.
- Do not change `report.py` or `collect.py`.
- Make the tests of K08 pass: `tests/module/rule/efficiency/report/variant`, including the stand-in run.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.efficiency.report.variant.variant
  class VariantComparison
    NOT_KNOWN: ClassVar[str] = "not known"
    NONE: ClassVar[str] = "none"
    HEADING: ClassVar[str] = "## Variants"
    HEADER: ClassVar[str] = "| Input | Value | Other inputs | Steps | Time (s) | Tokens | Cost | Rework | Findings |"
    SEPARATOR: ClassVar[str] = "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"
    EMPTY: ClassVar[str] = "No variant to compare: no input changed alone."
    def __init__(self, logger: Optional[Logger] = None) -> None
    def value_of(self, step: StepFigures, kind: ShapingInputKind) -> str  NOT_KNOWN when step.shaping is None; NONE when it has no input of kind; else the ShapingInput.key of its inputs of kind, sorted, joined by ", "
    def context_of(self, step: StepFigures, kind: ShapingInputKind) -> str  NOT_KNOWN when step.shaping is None; else the sorted keys of every input of another kind, plus f"company {company_version}" when company_version is set, joined by ", ", or NONE when there is none
    def groups(self, steps: Sequence[StepFigures], kind: ShapingInputKind) -> List[VariantGroup]  the steps grouped by (context_of, value_of); a context is kept only when it holds at least two distinct values (one input changing at a time); each figure (time_s, tokens, cost, rework, findings) is the sum over the group's steps that know it, None when none does; sorted by context, then value
    def section(self, groups: Sequence[VariantGroup]) -> str  HEADING, "", HEADER, SEPARATOR, then one row per group "| {kind.value} | {value} | {context} | {steps} | {time_s} | {tokens} | {cost} | {rework} | {findings} |" with None written NOT_KNOWN and cost written str(cost); with no group HEADING, "", EMPTY; lines joined by "\n", ending with one "\n"
  No exception raised.
Models: StepFigures (hscaffold.model.module.rule.efficiency.step.step: ticket: str, task: str, shaping: Optional[StepShaping] = None, time_s, tokens, rework, findings: Optional[int] = None, cost: Optional[float] = None); VariantGroup (hscaffold.model.module.rule.efficiency.variant.variant: kind: ShapingInputKind, value: str, context: str, steps: int >= 1, time_s, tokens, rework, findings: Optional[int] = None, cost: Optional[float] = None); ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums: AGENT_PACK "agent-pack", CATALOGUE "catalogue", OVERRIDE "override", PERSONAL_VARIANT "personal-variant", WORKFLOW_PACK "workflow-pack"); ShapingInput (hscaffold.model.engine.orchestrator.run.shaping.input.input: kind, name, version, hash, path: Optional[str]; property key: f"{name}@{version or 'not known'} {hash or 'not known'}" for packs and catalogue, f"{path or 'not known'} {hash or 'not known'}" for override and personal variant); StepShaping (hscaffold.model.engine.orchestrator.run.shaping.shaping: inputs: List[ShapingInput] = [], company_source, company_version: Optional[str] = None, tool_calls: Optional[Dict[str, int]] = None, refusals: Optional[List[HookRefusal]] = None; inputs_of(kind) -> List[ShapingInput]; telemetry() -> StepShaping with every path and the company source None).
For the stand-in run: StepShapingBuilder(root: Path, logger=None) of hscaffold.engine.orchestrator.run.journal.shaping.shaping, with build(pins: Sequence[PackPin], overrides: Sequence[Path], variants: Sequence[Path], output: Optional[AgentOutput] = None, company_source: Optional[str] = None, company_version: Optional[str] = None) -> StepShaping (inputs: packs, then overrides, then variants; paths POSIX relative to root; hash sha256 of the bytes); JournalRecorder(git_dir: Path, ticket: str) of hscaffold.engine.orchestrator.run.journal.journal, with begin(own_files, tasks) -> RunJournal, task_started(task_id, tool=None), task_ended(task_id, state: JournalTaskState, handoff: Optional[str] = None, shaping: Optional[StepShaping] = None) -> RunJournal, journal() -> Optional[RunJournal]; RunJournal.task(task_id) -> Optional[JournalTask] with JournalTask.shaping: Optional[StepShaping]; AgentOutputReader[PayloadT] of hscaffold.extension.adapter.ai.output with the overridable hooks _tool_calls(payload) -> Optional[Dict[str, int]] and _refusals(payload) -> Optional[List[HookRefusal]], and read(stdout, stderr, exit_code) -> AgentOutput; HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal: hook: str, tool: AgentTool); PackPin (hscaffold.model.extension.registry.source.pin.pin: kind: PackKind, name, source, version, engine, signature, hash); EfficiencyReportFile(root: Path) of hscaffold.module.rule.efficiency.report.report with write(phase: str, text: str) -> Path and read(phase) -> str.

### <a id="k17"></a>K17: READMEs of the orchestrator engine and of the run journal model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K11](#k11), [K13](#k13), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/README.md`
- `src/hscaffold/model/engine/orchestrator/run/journal/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/run/journal` print nothing.

**Brief:**

Update two READMEs for the code this ticket changes (TKT-29, the `readme` skill in `.claude/skills/readme/`). Apply REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md), REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md) and E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md).

- `src/hscaffold/engine/orchestrator/README.md` explains:
  - how `StepShapingBuilder` (`run/journal/shaping/`) turns pack pins, override files, personal variants and a run's output into a step's record, as names, versions and hashes, never content;
  - how `JournalRecorder.task_ended` stores it and keeps it through integration;
  - that `AgentRunRequestBuilder` ends the instructions with the turn limit and the time limit.
  - Add them to its Mermaid diagram.
- `src/hscaffold/model/engine/orchestrator/run/journal/README.md` explains the new optional `shaping` key of a journal task, and that an old journal reads with it `not known` (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). It names the shaping models of `model/engine/orchestrator/run/shaping/` and their telemetry form.
- Both READMEs are held by T9.54: this ticket runs after it, so build on the text as T9.54 left it, and keep every section it wrote.
- Draw no graph and touch no `.graphify/` folder.

### <a id="k18"></a>K18: READMEs of the rule module and of the rule models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/model/module/rule/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` print nothing.

**Brief:**

Update two READMEs for the efficiency report's comparison of variants (TKT-29, the `readme` skill in `.claude/skills/readme/`). Apply criterion 4 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md), UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md) and E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md).

- `src/hscaffold/module/rule/README.md` explains how `VariantComparison` (`efficiency/report/variant/`) works:
  - it groups the steps by one kind of input (workflow pack, agent pack, catalogue, override, personal variant);
  - it keeps only the groups where that input alone changes;
  - it sums time, tokens, cost, rework and findings, writing `not known` for what no step knows;
  - it writes the `## Variants` section.
  - Add it to the Mermaid diagram.
- `src/hscaffold/model/module/rule/README.md` describes `StepFigures` and `VariantGroup` (`efficiency/step/`, `efficiency/variant/`) and their place in the report.
- Keep every existing section. Draw no graph and touch no `.graphify/` folder.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: HookRefusal model and the tool calls and refusals of AgentOutput",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/adapter/ai/run/refusal/test_refusal.py",
      "tests/model/extension/adapter/ai/run/output/test_output.py",
      "tests/model/extension/adapter/ai/run/output/test_shaping.py"
    ],
    "brief": "Write the tests of criterion 2 of REQ-T06-27 at the model level (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md): the output of an AI tool run carries the count of its tool calls by generic tool and each hook refusal, with the hook's name and the generic tool it refused, `None` meaning `not known`. The output model is the one I-T05-01 names (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md, `read_output` gives the `AgentOutput`), and a field added to a result has a default (I-T06-01, docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md).\n\n- Create `tests/model/extension/adapter/ai/run/refusal/test_refusal.py` with one `TestHookRefusal` class holding the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). A field with no default has nothing to default: test that it is required.\n- Extend the existing `TestAgentOutput` class of `tests/model/extension/adapter/ai/run/output/test_output.py` (keep every existing test): `tool_calls` and `refusals` default to `None`, accept the valid values, refuse the bad ones with the pinned exception (`pytest.raises(SEAgentOutputInvalidToolCalls)`...), a bool count is refused, an unknown tool key is refused, and the round trip keeps them.\n- Follow AGENT.md, Tests: no `__init__.py`, test names as sentences, `pytest.mark.parametrize` for cases, no mocks.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.adapter.ai.run.refusal.refusal\n  class HookRefusal(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    hook: str = Field(description=...)  required; a string, stripped, non-empty; otherwise SEHookRefusalInvalidHook\n    tool: AgentTool = Field(description=...)  required; an AgentTool (hscaffold.model.extension.adapter.ai.run.enums) or its value (read, search, edit, write, shell); otherwise SEHookRefusalInvalidTool\nModule hscaffold.model.extension.adapter.ai.run.refusal.exception (package re-exporting, sorted __all__), defined in refusal/exception/hook_refusal_exceptions.py:\n  class SEInvalidHookRefusalException(SEInvalidModelException)\n  class SEHookRefusalInvalidHook(SEInvalidHookRefusalException)\n  class SEHookRefusalInvalidTool(SEInvalidHookRefusalException)\nModule hscaffold.model.extension.adapter.ai.run.output.output\n  class AgentOutput(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True); existing fields text: str = \"\", result: Optional[Dict[str, JsonValue]] = None, tokens: Optional[Dict[str, int]] = None unchanged; new fields:\n    tool_calls: Optional[Dict[str, int]] = None  the count of tool calls by generic tool; None means not known; each key an AgentTool value (stripped), each count an int of at least 0 (bool refused); anything else raises SEAgentOutputInvalidToolCalls\n    refusals: Optional[List[HookRefusal]] = None  each hook refusal; None means not known, [] means none reported; each item a HookRefusal or a dict that validates as one; anything else raises SEAgentOutputInvalidRefusals\nModule hscaffold.model.extension.adapter.ai.run.output.exception gains, in output/exception/agent_output_exceptions.py and its sorted __all__:\n  class SEAgentOutputInvalidRefusals(SEInvalidAgentOutputException)\n  class SEAgentOutputInvalidToolCalls(SEInvalidAgentOutputException)\nEvery exception is built with two strings, the message then the cause: SEX(f\"Invalid <field>: {value!r}.\", \"Must be ...\").",
    "done_when": "The two files exist; `uv run pytest tests/model/extension/adapter/ai/run/refusal tests/model/extension/adapter/ai/run/output -n 2` fails only because the pinned names do not exist yet (ImportError or AttributeError), never for a syntax error; `uv run ruff check` on both files passes.",
    "interface": "Module hscaffold.model.extension.adapter.ai.run.refusal.refusal\n  class HookRefusal(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    hook: str = Field(description=...)  required; a string, stripped, non-empty; otherwise SEHookRefusalInvalidHook\n    tool: AgentTool = Field(description=...)  required; an AgentTool (hscaffold.model.extension.adapter.ai.run.enums) or its value (read, search, edit, write, shell); otherwise SEHookRefusalInvalidTool\nModule hscaffold.model.extension.adapter.ai.run.refusal.exception (package re-exporting, sorted __all__), defined in refusal/exception/hook_refusal_exceptions.py:\n  class SEInvalidHookRefusalException(SEInvalidModelException)\n  class SEHookRefusalInvalidHook(SEInvalidHookRefusalException)\n  class SEHookRefusalInvalidTool(SEInvalidHookRefusalException)\nModule hscaffold.model.extension.adapter.ai.run.output.output\n  class AgentOutput(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True); existing fields text: str = \"\", result: Optional[Dict[str, JsonValue]] = None, tokens: Optional[Dict[str, int]] = None unchanged; new fields:\n    tool_calls: Optional[Dict[str, int]] = None  the count of tool calls by generic tool; None means not known; each key an AgentTool value (stripped), each count an int of at least 0 (bool refused); anything else raises SEAgentOutputInvalidToolCalls\n    refusals: Optional[List[HookRefusal]] = None  each hook refusal; None means not known, [] means none reported; each item a HookRefusal or a dict that validates as one; anything else raises SEAgentOutputInvalidRefusals\nModule hscaffold.model.extension.adapter.ai.run.output.exception gains, in output/exception/agent_output_exceptions.py and its sorted __all__:\n  class SEAgentOutputInvalidRefusals(SEInvalidAgentOutputException)\n  class SEAgentOutputInvalidToolCalls(SEInvalidAgentOutputException)\nEvery exception is built with two strings, the message then the cause: SEX(f\"Invalid <field>: {value!r}.\", \"Must be ...\").",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the shaping models ShapingInputKind, ShapingInput and StepShaping",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/orchestrator/run/shaping/test_enums.py",
      "tests/model/engine/orchestrator/run/shaping/test_shaping.py",
      "tests/model/engine/orchestrator/run/shaping/input/test_input.py"
    ],
    "brief": "Write the model tests of what shaped a step's agent: criteria 1, 2 and 5 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). The record holds the workflow pack, agent pack and catalogue with name, version and hash, the company configuration's source and version when there is one, and the path and hash of each override and personal variant, never their content (D61, docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Its telemetry form sends hashes and versions, never a path (criterion 5). Keys are kebab-case (D38).\n\n- `tests/model/engine/orchestrator/run/shaping/test_enums.py`: one `TestEnums` class, every member and value of `ShapingInputKind`, values kebab-case.\n- `tests/model/engine/orchestrator/run/shaping/input/test_input.py`: one `TestShapingInput` class with the six model tests of AGENT.md, plus the `key` property for a pack kind and for an override, `not known` for each missing part, and `SEShapingInputMissingName` for a pack kind with no name.\n- `tests/model/engine/orchestrator/run/shaping/test_shaping.py`: one `TestStepShaping` class with the six model tests, plus `inputs_of` and `telemetry()`. `telemetry()` keeps kinds, names, versions, hashes, company version, tool calls and refusals, and drops every path and the company source. Assert that no path of a personal variant is in `telemetry().model_dump_json()`.\n- AGENT.md, Tests: no `__init__.py`, sentence names, parametrize, specific exceptions.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.shaping.enums\n  @unique class ShapingInputKind(StrEnum): AGENT_PACK = \"agent-pack\"; CATALOGUE = \"catalogue\"; OVERRIDE = \"override\"; PERSONAL_VARIANT = \"personal-variant\"; WORKFLOW_PACK = \"workflow-pack\"\nModule hscaffold.model.engine.orchestrator.run.shaping.input.input\n  class ShapingInput(BaseModel); model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)\n    NOT_KNOWN: ClassVar[str] = \"not known\"\n    HASH_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n    PACK_KINDS: ClassVar[Tuple[ShapingInputKind, ...]] = (ShapingInputKind.WORKFLOW_PACK, ShapingInputKind.AGENT_PACK, ShapingInputKind.CATALOGUE)\n    kind: ShapingInputKind  required; a ShapingInputKind or its value; otherwise SEShapingInputInvalidKind\n    name: Optional[str] = None  a stripped non-empty string; otherwise SEShapingInputInvalidName\n    version: Optional[str] = None  a stripped non-empty string; otherwise SEShapingInputInvalidVersion\n    hash: Optional[str] = None  matches HASH_PATTERN; otherwise SEShapingInputInvalidHash; None means not known\n    path: Optional[str] = None  a stripped non-empty POSIX path (no backslash); otherwise SEShapingInputInvalidPath\n    model_validator(mode=\"after\"): a kind in PACK_KINDS with name None raises SEShapingInputMissingName\n    @property def key(self) -> str: for a kind in PACK_KINDS f\"{name}@{version or NOT_KNOWN} {hash or NOT_KNOWN}\"; for OVERRIDE and PERSONAL_VARIANT f\"{path or NOT_KNOWN} {hash or NOT_KNOWN}\"\n  Exceptions in input/exception/shaping_input_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.engine.orchestrator.run.shaping.input.exception: class SEInvalidShapingInputException(SEInvalidModelException); SEShapingInputInvalidHash, SEShapingInputInvalidKind, SEShapingInputInvalidName, SEShapingInputInvalidPath, SEShapingInputInvalidVersion, SEShapingInputMissingName, each a subclass of SEInvalidShapingInputException\nModule hscaffold.model.engine.orchestrator.run.shaping.shaping\n  class StepShaping(BaseModel); the same model_config as ShapingInput (keys inputs, company-source, company-version, tool-calls, refusals)\n    inputs: List[ShapingInput] = []  None becomes []; a list of ShapingInput or of dicts that validate as one; otherwise SEStepShapingInvalidInputs\n    company_source: Optional[str] = None  stripped non-empty; otherwise SEStepShapingInvalidCompanySource\n    company_version: Optional[str] = None  stripped non-empty; otherwise SEStepShapingInvalidCompanyVersion\n    tool_calls: Optional[Dict[str, int]] = None  keys AgentTool values (hscaffold.model.extension.adapter.ai.run.enums), counts int >= 0, bool refused; None means not known; otherwise SEStepShapingInvalidToolCalls\n    refusals: Optional[List[HookRefusal]] = None  HookRefusal of hscaffold.model.extension.adapter.ai.run.refusal.refusal (fields hook: str, tool: AgentTool), or dicts that validate as one; None means not known; otherwise SEStepShapingInvalidRefusals\n    def inputs_of(self, kind: ShapingInputKind) -> List[ShapingInput]  the inputs of that kind, in record order\n    def telemetry(self) -> StepShaping  a copy for telemetry: every input's path None and company_source None; kinds, names, versions, hashes, company_version, tool_calls and refusals kept\n  Exceptions in shaping/exception/step_shaping_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.engine.orchestrator.run.shaping.exception: class SEInvalidStepShapingException(SEInvalidModelException); SEStepShapingInvalidCompanySource, SEStepShapingInvalidCompanyVersion, SEStepShapingInvalidInputs, SEStepShapingInvalidRefusals, SEStepShapingInvalidToolCalls, each a subclass of SEInvalidStepShapingException\nEvery exception is built with two strings, the message then the cause.",
    "done_when": "The three files exist; `uv run pytest tests/model/engine/orchestrator/run/shaping -n 2` fails only because the pinned names do not exist yet, never for a syntax error; `uv run ruff check` on the files passes.",
    "interface": "Module hscaffold.model.engine.orchestrator.run.shaping.enums\n  @unique class ShapingInputKind(StrEnum): AGENT_PACK = \"agent-pack\"; CATALOGUE = \"catalogue\"; OVERRIDE = \"override\"; PERSONAL_VARIANT = \"personal-variant\"; WORKFLOW_PACK = \"workflow-pack\"\nModule hscaffold.model.engine.orchestrator.run.shaping.input.input\n  class ShapingInput(BaseModel); model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)\n    NOT_KNOWN: ClassVar[str] = \"not known\"\n    HASH_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n    PACK_KINDS: ClassVar[Tuple[ShapingInputKind, ...]] = (ShapingInputKind.WORKFLOW_PACK, ShapingInputKind.AGENT_PACK, ShapingInputKind.CATALOGUE)\n    kind: ShapingInputKind  required; a ShapingInputKind or its value; otherwise SEShapingInputInvalidKind\n    name: Optional[str] = None  a stripped non-empty string; otherwise SEShapingInputInvalidName\n    version: Optional[str] = None  a stripped non-empty string; otherwise SEShapingInputInvalidVersion\n    hash: Optional[str] = None  matches HASH_PATTERN; otherwise SEShapingInputInvalidHash; None means not known\n    path: Optional[str] = None  a stripped non-empty POSIX path (no backslash); otherwise SEShapingInputInvalidPath\n    model_validator(mode=\"after\"): a kind in PACK_KINDS with name None raises SEShapingInputMissingName\n    @property def key(self) -> str: for a kind in PACK_KINDS f\"{name}@{version or NOT_KNOWN} {hash or NOT_KNOWN}\"; for OVERRIDE and PERSONAL_VARIANT f\"{path or NOT_KNOWN} {hash or NOT_KNOWN}\"\n  Exceptions in input/exception/shaping_input_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.engine.orchestrator.run.shaping.input.exception: class SEInvalidShapingInputException(SEInvalidModelException); SEShapingInputInvalidHash, SEShapingInputInvalidKind, SEShapingInputInvalidName, SEShapingInputInvalidPath, SEShapingInputInvalidVersion, SEShapingInputMissingName, each a subclass of SEInvalidShapingInputException\nModule hscaffold.model.engine.orchestrator.run.shaping.shaping\n  class StepShaping(BaseModel); the same model_config as ShapingInput (keys inputs, company-source, company-version, tool-calls, refusals)\n    inputs: List[ShapingInput] = []  None becomes []; a list of ShapingInput or of dicts that validate as one; otherwise SEStepShapingInvalidInputs\n    company_source: Optional[str] = None  stripped non-empty; otherwise SEStepShapingInvalidCompanySource\n    company_version: Optional[str] = None  stripped non-empty; otherwise SEStepShapingInvalidCompanyVersion\n    tool_calls: Optional[Dict[str, int]] = None  keys AgentTool values (hscaffold.model.extension.adapter.ai.run.enums), counts int >= 0, bool refused; None means not known; otherwise SEStepShapingInvalidToolCalls\n    refusals: Optional[List[HookRefusal]] = None  HookRefusal of hscaffold.model.extension.adapter.ai.run.refusal.refusal (fields hook: str, tool: AgentTool), or dicts that validate as one; None means not known; otherwise SEStepShapingInvalidRefusals\n    def inputs_of(self, kind: ShapingInputKind) -> List[ShapingInput]  the inputs of that kind, in record order\n    def telemetry(self) -> StepShaping  a copy for telemetry: every input's path None and company_source None; kinds, names, versions, hashes, company_version, tool_calls and refusals kept\n  Exceptions in shaping/exception/step_shaping_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.engine.orchestrator.run.shaping.exception: class SEInvalidStepShapingException(SEInvalidModelException); SEStepShapingInvalidCompanySource, SEStepShapingInvalidCompanyVersion, SEStepShapingInvalidInputs, SEStepShapingInvalidRefusals, SEStepShapingInvalidToolCalls, each a subclass of SEInvalidStepShapingException\nEvery exception is built with two strings, the message then the cause.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the shaping field of JournalTask, old journals read unchanged",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/orchestrator/run/journal/task/test_shaping.py"
    ],
    "brief": "Write the tests of the journal task's new `shaping` field: criteria 1, 2 and 6 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). The run journal of E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md) and REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md) holds the facts of the efficiency report. A task recorded before this requirement is read as before, its new field `not known`, per D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- Create `tests/model/engine/orchestrator/run/journal/task/test_shaping.py` with one `TestJournalTaskShaping` class. Do not change `test_task.py`, `test_tool.py` or `test_definition.py` of that folder.\n- Cover these cases: a task with no `shaping` key reads with `shaping` None; a dumped task without shaping (`model_dump(mode=\"json\", by_alias=True, exclude_none=True)`) has no `shaping` key; a task takes a `StepShaping` or a kebab-case dict; a bad value raises `SEJournalTaskInvalidShaping`; a round trip keeps the shaping.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.journal.task.task\n  class JournalTask(BaseModel); existing fields (id, digest, state, started, ended, handoff, tool, definition) and model_config (extra forbid, frozen, validate_default, kebab-case aliases) unchanged; new field:\n    shaping: Optional[StepShaping] = Field(default=None, description=\"What shaped the agent of the task's last step, or None when not known.\")  key \"shaping\"; None stays None; a StepShaping, or a dict with kebab-case keys that validates as one; anything else raises SEJournalTaskInvalidShaping\nModule hscaffold.model.engine.orchestrator.run.journal.task.exception gains, in task/exception/journal_task_exceptions.py and its sorted __all__:\n  class SEJournalTaskInvalidShaping(SEInvalidJournalTaskException)\nStepShaping is hscaffold.model.engine.orchestrator.run.shaping.shaping.StepShaping: fields inputs: List[ShapingInput] = [], company_source: Optional[str] = None, company_version: Optional[str] = None, tool_calls: Optional[Dict[str, int]] = None, refusals: Optional[List[HookRefusal]] = None, keys kebab-case (company-source, company-version, tool-calls). ShapingInput is hscaffold.model.engine.orchestrator.run.shaping.input.input.ShapingInput: kind: ShapingInputKind, name, version, hash (sha256:<64 hex>), path, each Optional[str] = None; a pack kind needs a name. ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums): agent-pack, catalogue, override, personal-variant, workflow-pack.",
    "done_when": "The file exists; `uv run pytest tests/model/engine/orchestrator/run/journal/task/test_shaping.py -n 2` fails only because the pinned names do not exist yet, never for a syntax error; `uv run ruff check` on it passes.",
    "interface": "Module hscaffold.model.engine.orchestrator.run.journal.task.task\n  class JournalTask(BaseModel); existing fields (id, digest, state, started, ended, handoff, tool, definition) and model_config (extra forbid, frozen, validate_default, kebab-case aliases) unchanged; new field:\n    shaping: Optional[StepShaping] = Field(default=None, description=\"What shaped the agent of the task's last step, or None when not known.\")  key \"shaping\"; None stays None; a StepShaping, or a dict with kebab-case keys that validates as one; anything else raises SEJournalTaskInvalidShaping\nModule hscaffold.model.engine.orchestrator.run.journal.task.exception gains, in task/exception/journal_task_exceptions.py and its sorted __all__:\n  class SEJournalTaskInvalidShaping(SEInvalidJournalTaskException)\nStepShaping is hscaffold.model.engine.orchestrator.run.shaping.shaping.StepShaping: fields inputs: List[ShapingInput] = [], company_source: Optional[str] = None, company_version: Optional[str] = None, tool_calls: Optional[Dict[str, int]] = None, refusals: Optional[List[HookRefusal]] = None, keys kebab-case (company-source, company-version, tool-calls). ShapingInput is hscaffold.model.engine.orchestrator.run.shaping.input.input.ShapingInput: kind: ShapingInputKind, name, version, hash (sha256:<64 hex>), path, each Optional[str] = None; a pack kind needs a name. ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums): agent-pack, catalogue, override, personal-variant, workflow-pack.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the base output reader reads tool calls and refusals, not known by default",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/ai/output/test_reader.py",
      "tests/extension/adapter/ai/output/stand_in_reader.py"
    ],
    "brief": "Write the tests of criterion 2 of REQ-T06-27 at the adapter level (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). The tool calls by generic tool and the hook refusals are read from the tool's output where the tool reports them, and are `not known` otherwise. `read_output` of I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) turns what the process printed into the `AgentOutput`.\n\n- `tests/extension/adapter/ai/output/stand_in_reader.py`: one class, `StandInOutputReader(AgentOutputReader[Dict[str, JsonValue]])`, `ADAPTER_ID = \"stand-in\"`, `DISPLAY_NAME = \"Stand-in tool\"`. It parses stdout as one JSON object with `self._json_object`, its text is the `result` string, it reads `tool-calls` as the tool calls and `refusals` (a list of `{\"hook\": str, \"tool\": str}`) as `HookRefusal`s, and returns None for each one absent.\n- `tests/extension/adapter/ai/output/test_reader.py`: one `TestAgentOutputReader` class.\n  - A reader that does not override the hooks gives `tool_calls` and `refusals` None.\n  - The stand-in gives the counts and the refusals.\n  - A bad count makes `read` raise `SEAdapterOutputUnreadable` (`hscaffold.model.extension.adapter.ai.exception`).\n  - Text, result and tokens are read as before.\n- No mocks: real reader subclasses. Do not touch the tests of the real adapters.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.output\n  class AgentOutputReader(ABC, Generic[PayloadT]); existing members unchanged (ADAPTER_ID, DISPLAY_NAME, ACTION, _parse, _text, _unreadable, _check_exit_code, _json_object, _result, _tokens, read); new sync private hooks under Internal Helpers Methods:\n    def _tool_calls(self, payload: PayloadT) -> Optional[Dict[str, int]]  returns None by default, meaning not known\n    def _refusals(self, payload: PayloadT) -> Optional[List[HookRefusal]]  returns None by default, meaning not known\n    def read(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput  unchanged signature; builds AgentOutput(text=..., result=..., tokens=self._tokens(payload), tool_calls=self._tool_calls(payload), refusals=self._refusals(payload)); an invalid value raises SEAdapterOutputUnreadable (hscaffold.model.extension.adapter.ai.exception) as today\nAgentOutput (hscaffold.model.extension.adapter.ai.run.output.output) has tool_calls: Optional[Dict[str, int]] = None (keys AgentTool values: read, search, edit, write, shell; counts int >= 0, bool refused) and refusals: Optional[List[HookRefusal]] = None.\nHookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal): hook: str, tool: AgentTool (hscaffold.model.extension.adapter.ai.run.enums).\nTest helper tests/extension/adapter/ai/output/stand_in_reader.py: class StandInOutputReader(AgentOutputReader[Dict[str, JsonValue]]), ADAPTER_ID = \"stand-in\", DISPLAY_NAME = \"Stand-in tool\", reads {\"result\": str, \"tool-calls\": {tool: count}, \"refusals\": [{\"hook\": str, \"tool\": str}]}.",
    "done_when": "Both files exist; `uv run pytest tests/extension/adapter/ai/output -n 2` fails only because the pinned names do not exist yet, never for a syntax error; `uv run ruff check` on both passes.",
    "interface": "Module hscaffold.extension.adapter.ai.output\n  class AgentOutputReader(ABC, Generic[PayloadT]); existing members unchanged (ADAPTER_ID, DISPLAY_NAME, ACTION, _parse, _text, _unreadable, _check_exit_code, _json_object, _result, _tokens, read); new sync private hooks under Internal Helpers Methods:\n    def _tool_calls(self, payload: PayloadT) -> Optional[Dict[str, int]]  returns None by default, meaning not known\n    def _refusals(self, payload: PayloadT) -> Optional[List[HookRefusal]]  returns None by default, meaning not known\n    def read(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput  unchanged signature; builds AgentOutput(text=..., result=..., tokens=self._tokens(payload), tool_calls=self._tool_calls(payload), refusals=self._refusals(payload)); an invalid value raises SEAdapterOutputUnreadable (hscaffold.model.extension.adapter.ai.exception) as today\nAgentOutput (hscaffold.model.extension.adapter.ai.run.output.output) has tool_calls: Optional[Dict[str, int]] = None (keys AgentTool values: read, search, edit, write, shell; counts int >= 0, bool refused) and refusals: Optional[List[HookRefusal]] = None.\nHookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal): hook: str, tool: AgentTool (hscaffold.model.extension.adapter.ai.run.enums).\nTest helper tests/extension/adapter/ai/output/stand_in_reader.py: class StandInOutputReader(AgentOutputReader[Dict[str, JsonValue]]), ADAPTER_ID = \"stand-in\", DISPLAY_NAME = \"Stand-in tool\", reads {\"result\": str, \"tool-calls\": {tool: count}, \"refusals\": [{\"hook\": str, \"tool\": str}]}.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: instructions end with the turn limit and the time limit of the settings",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/agent/test_request.py",
      "tests/module/ticket/run/worker/test_worker.py"
    ],
    "brief": "Write the tests of criterion 3 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md), which extends criterion 2 of REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md). An agent's rendered instructions end with the turn limit and then the time limit of the run's settings, and a test fails when either differs from the setting. The time limit comes from the request's `timeout_s`.\n\n- In `tests/engine/orchestrator/run/agent/test_request.py`, extend the existing test class. Do not add a file: that folder is at five files.\n  - `instruction` with both limits ends with the turn line then the time line.\n  - With only a timeout it ends with the time line.\n  - With neither, the prompt is unchanged.\n  - `build` gives a prompt that ends with `TIME_LIMIT_LINE.format(timeout_s=request.timeout_s)` and holds `TURN_LIMIT_LINE.format(max_turns=request.max_turns)` when there is a turn limit.\n  - A parametrized test reads the limits back from the prompt and compares them with the request's `timeout_s` and `max_turns`.\n- In `tests/module/ticket/run/worker/test_worker.py`, update the two existing tests:\n  - the turn-limit test: the prompt holds the turn line and ends with the time line of the worker's timeout;\n  - `test_without_a_turn_limit_the_prompt_is_unchanged`: rename it to say that the prompt ends with the time limit only.\n  - Keep every other test as it is.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.agent.request\n  class AgentRunRequestBuilder; existing members unchanged except:\n    TURN_LIMIT_LINE: ClassVar[str] = \"Turn limit: {max_turns} turns. Give your answer before you reach it.\"  (unchanged)\n    TIME_LIMIT_LINE: ClassVar[str] = \"Time limit: {timeout_s} seconds. Give your answer before you reach it.\"  (new)\n    def instruction(self, prompt: str, max_turns: Optional[int], timeout_s: Optional[int] = None) -> str\n      with max_turns None and timeout_s None: the prompt unchanged; otherwise prompt.rstrip() + \"\\n\\n\" + the lines joined by \"\\n\": TURN_LIMIT_LINE.format(max_turns=max_turns) when max_turns is not None, then TIME_LIMIT_LINE.format(timeout_s=timeout_s) when timeout_s is not None; so the instructions end with the time limit line when there is a timeout\n    def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest\n      unchanged signature; the request's prompt is self.instruction(prompt, max_turns, timeout_s); request.timeout_s == timeout_s and request.max_turns == max_turns\n  No new exception.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/agent/test_request.py tests/module/ticket/run/worker/test_worker.py -n 2` fails only on the new time-limit assertions (missing TIME_LIMIT_LINE or the new argument), never for a syntax error; `uv run ruff check` on both files passes.",
    "interface": "Module hscaffold.engine.orchestrator.run.agent.request\n  class AgentRunRequestBuilder; existing members unchanged except:\n    TURN_LIMIT_LINE: ClassVar[str] = \"Turn limit: {max_turns} turns. Give your answer before you reach it.\"  (unchanged)\n    TIME_LIMIT_LINE: ClassVar[str] = \"Time limit: {timeout_s} seconds. Give your answer before you reach it.\"  (new)\n    def instruction(self, prompt: str, max_turns: Optional[int], timeout_s: Optional[int] = None) -> str\n      with max_turns None and timeout_s None: the prompt unchanged; otherwise prompt.rstrip() + \"\\n\\n\" + the lines joined by \"\\n\": TURN_LIMIT_LINE.format(max_turns=max_turns) when max_turns is not None, then TIME_LIMIT_LINE.format(timeout_s=timeout_s) when timeout_s is not None; so the instructions end with the time limit line when there is a timeout\n    def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest\n      unchanged signature; the request's prompt is self.instruction(prompt, max_turns, timeout_s); request.timeout_s == timeout_s and request.max_turns == max_turns\n  No new exception.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: StepShapingBuilder and the journal recorder keeping each step's record",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/journal/shaping/test_shaping.py",
      "tests/engine/orchestrator/run/journal/journal/test_shaping.py"
    ],
    "brief": "Write the engine tests of criteria 1, 2 and 6 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). When a step ends, the journal of REQ-T06-05 and E-F5-03 holds:\n- the packs and catalogue that shaped it, with name, version and hash;\n- the company source and version;\n- the path and hash of each override and personal variant, never their content;\n- its tool calls and hook refusals.\n\nThe journal is written atomically after each change (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md, docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md). An old journal is read as before (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). `record(event)` writes the journal (I-T06-01, docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md).\n\n- `tests/engine/orchestrator/run/journal/shaping/test_shaping.py`: one `TestStepShapingBuilder` class, using `tmp_path` for real files.\n  - `pack_input` maps the workflow, agent and catalogue pins and gives None for language and rule pins.\n  - `file_input` gives the POSIX path relative to the root and `sha256:` of the bytes; an unreadable file gets hash None and no raise; the file's text is never in the record.\n  - `build` orders the inputs: the packs, then the overrides, then the variants. It copies `tool_calls` and `refusals` from the output, and gives None for both without one.\n- `tests/engine/orchestrator/run/journal/journal/test_shaping.py`: one `TestJournalRecorderShaping` class, with a real `JournalRecorder` on a `tmp_path` git folder. Copy the plan-building helpers you need into this file: do not import the folder's other test files, and do not change them, as the folder is at five files.\n  - `task_ended(..., shaping=...)` saves the record, and `journal().task(id).shaping` reads it back.\n  - `task_integrated` keeps it.\n  - `adopt_plan` keeps it for a kept task.\n  - `task_started` again clears it.\n  - A `state.json` written before this ticket, with no `shaping` key, is parsed with `shaping` None, and `to_json` of it gives the same bytes.\n- PackPin needs kind, name, source, version, engine (for example \">=0.1\"), signature (\"unsigned\") and hash (\"sha256:\" + 64 hex).\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.journal.shaping.shaping\n  class StepShapingBuilder\n    PACK_KINDS: ClassVar[Dict[PackKind, ShapingInputKind]] = {PackKind.WORKFLOW: ShapingInputKind.WORKFLOW_PACK, PackKind.AGENT: ShapingInputKind.AGENT_PACK, PackKind.CATALOGUE: ShapingInputKind.CATALOGUE}\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  attributes root, logger\n    def pack_input(self, pin: PackPin) -> Optional[ShapingInput]  the pin's name, version and hash under its mapped kind; None for a kind not in PACK_KINDS (language, rule)\n    def file_input(self, kind: ShapingInputKind, path: Path) -> ShapingInput  path written as POSIX relative to root when inside it, else the absolute POSIX path; hash \"sha256:\" + the hex SHA-256 of the file's bytes, or None when the file cannot be read (logged at WARNING, never raised); the content is never stored or logged\n    def build(self, pins: Sequence[PackPin], overrides: Sequence[Path], variants: Sequence[Path], output: Optional[AgentOutput] = None, company_source: Optional[str] = None, company_version: Optional[str] = None) -> StepShaping\n      inputs: the pack inputs in pin order (None skipped), then one OVERRIDE file input per override, then one PERSONAL_VARIANT file input per variant; tool_calls and refusals copied from output, None when output is None\nModule hscaffold.engine.orchestrator.run.journal.journal\n  class JournalRecorder; unchanged but:\n    def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str] = None, shaping: Optional[StepShaping] = None) -> RunJournal  records shaping on the ended task; raises as today (SEJournalMissing, SEJournalUnknownTask, SEJournalTaskIntegrated, SEJournalTransitionRefused, SEJournalUnreadable, SEJournalUnwritable)\n    task_integrated(task_id) keeps the task's shaping; adopt_plan(own_files, tasks) keeps the shaping of every task it keeps; task_started(task_id, tool) starts the task with shaping None\n    _build_task(..., definition=None, shaping: Optional[StepShaping] = None)\n    A state.json with no \"shaping\" key parses with every task's shaping None, and to_json of it is unchanged (exclude_none).\nModels used: PackPin (hscaffold.model.extension.registry.source.pin.pin: kind, name, source, version, engine, signature, hash, previous); PackKind (hscaffold.model.extension.registry.source.enums: AGENT, CATALOGUE, LANGUAGE, RULE, WORKFLOW); ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums: AGENT_PACK, CATALOGUE, OVERRIDE, PERSONAL_VARIANT, WORKFLOW_PACK); ShapingInput (hscaffold.model.engine.orchestrator.run.shaping.input.input: kind, name, version, hash, path, property key); StepShaping (hscaffold.model.engine.orchestrator.run.shaping.shaping: inputs, company_source, company_version, tool_calls, refusals, inputs_of(kind), telemetry()); AgentOutput (hscaffold.model.extension.adapter.ai.run.output.output: text, result, tokens, tool_calls, refusals); HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal: hook, tool); JournalTask.shaping: Optional[StepShaping] = None; RunJournal.task(task_id) -> Optional[JournalTask].",
    "done_when": "Both files exist; `uv run pytest tests/engine/orchestrator/run/journal/shaping tests/engine/orchestrator/run/journal/journal -n 2` fails only because the pinned names do not exist yet, never for a syntax error; `uv run ruff check` on both passes.",
    "interface": "Module hscaffold.engine.orchestrator.run.journal.shaping.shaping\n  class StepShapingBuilder\n    PACK_KINDS: ClassVar[Dict[PackKind, ShapingInputKind]] = {PackKind.WORKFLOW: ShapingInputKind.WORKFLOW_PACK, PackKind.AGENT: ShapingInputKind.AGENT_PACK, PackKind.CATALOGUE: ShapingInputKind.CATALOGUE}\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  attributes root, logger\n    def pack_input(self, pin: PackPin) -> Optional[ShapingInput]  the pin's name, version and hash under its mapped kind; None for a kind not in PACK_KINDS (language, rule)\n    def file_input(self, kind: ShapingInputKind, path: Path) -> ShapingInput  path written as POSIX relative to root when inside it, else the absolute POSIX path; hash \"sha256:\" + the hex SHA-256 of the file's bytes, or None when the file cannot be read (logged at WARNING, never raised); the content is never stored or logged\n    def build(self, pins: Sequence[PackPin], overrides: Sequence[Path], variants: Sequence[Path], output: Optional[AgentOutput] = None, company_source: Optional[str] = None, company_version: Optional[str] = None) -> StepShaping\n      inputs: the pack inputs in pin order (None skipped), then one OVERRIDE file input per override, then one PERSONAL_VARIANT file input per variant; tool_calls and refusals copied from output, None when output is None\nModule hscaffold.engine.orchestrator.run.journal.journal\n  class JournalRecorder; unchanged but:\n    def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str] = None, shaping: Optional[StepShaping] = None) -> RunJournal  records shaping on the ended task; raises as today (SEJournalMissing, SEJournalUnknownTask, SEJournalTaskIntegrated, SEJournalTransitionRefused, SEJournalUnreadable, SEJournalUnwritable)\n    task_integrated(task_id) keeps the task's shaping; adopt_plan(own_files, tasks) keeps the shaping of every task it keeps; task_started(task_id, tool) starts the task with shaping None\n    _build_task(..., definition=None, shaping: Optional[StepShaping] = None)\n    A state.json with no \"shaping\" key parses with every task's shaping None, and to_json of it is unchanged (exclude_none).\nModels used: PackPin (hscaffold.model.extension.registry.source.pin.pin: kind, name, source, version, engine, signature, hash, previous); PackKind (hscaffold.model.extension.registry.source.enums: AGENT, CATALOGUE, LANGUAGE, RULE, WORKFLOW); ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums: AGENT_PACK, CATALOGUE, OVERRIDE, PERSONAL_VARIANT, WORKFLOW_PACK); ShapingInput (hscaffold.model.engine.orchestrator.run.shaping.input.input: kind, name, version, hash, path, property key); StepShaping (hscaffold.model.engine.orchestrator.run.shaping.shaping: inputs, company_source, company_version, tool_calls, refusals, inputs_of(kind), telemetry()); AgentOutput (hscaffold.model.extension.adapter.ai.run.output.output: text, result, tokens, tool_calls, refusals); HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal: hook, tool); JournalTask.shaping: Optional[StepShaping] = None; RunJournal.task(task_id) -> Optional[JournalTask].",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: the efficiency models StepFigures and VariantGroup",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/rule/efficiency/step/test_step.py",
      "tests/model/module/rule/efficiency/variant/test_variant.py"
    ],
    "brief": "Write the model tests of the figures that the efficiency report compares by variant: criterion 4 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). The groups are compared on time, tokens, cost, rework and review findings. The report is the one of UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), and what the facts do not hold is written `not known` (E-F7-03, docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md).\n\n- `tests/model/module/rule/efficiency/step/test_step.py`: one `TestStepFigures` class with the six model tests of AGENT.md. Also: a bool is refused for every number; a negative is refused; a step without shaping is valid (recorded before REQ-T06-27).\n- `tests/model/module/rule/efficiency/variant/test_variant.py`: one `TestVariantGroup` class with the six model tests. Also: `steps` must be at least 1; an empty `value` or `context` is refused.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.rule.efficiency.step.step\n  class StepFigures(BaseModel); model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)\n    ticket: str  stripped non-empty; otherwise SEStepFiguresInvalidTicket\n    task: str  stripped non-empty; otherwise SEStepFiguresInvalidTask\n    shaping: Optional[StepShaping] = None  a StepShaping or a kebab-case dict that validates as one; None for a step recorded before REQ-T06-27; otherwise SEStepFiguresInvalidShaping\n    time_s: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidTimeS (key time-s)\n    tokens: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidTokens\n    cost: Optional[float] = None  int or float >= 0, bool refused; otherwise SEStepFiguresInvalidCost\n    rework: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidRework\n    findings: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidFindings\n  Exceptions in step/exception/step_figures_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.module.rule.efficiency.step.exception: class SEInvalidStepFiguresException(SEInvalidModelException); SEStepFiguresInvalidCost, SEStepFiguresInvalidFindings, SEStepFiguresInvalidRework, SEStepFiguresInvalidShaping, SEStepFiguresInvalidTask, SEStepFiguresInvalidTicket, SEStepFiguresInvalidTimeS, SEStepFiguresInvalidTokens, each a subclass of SEInvalidStepFiguresException\nModule hscaffold.model.module.rule.efficiency.variant.variant\n  class VariantGroup(BaseModel); the same model_config\n    kind: ShapingInputKind  a ShapingInputKind or its value; otherwise SEVariantGroupInvalidKind\n    value: str  stripped non-empty, the input's value in this group; otherwise SEVariantGroupInvalidValue\n    context: str  stripped non-empty, the other inputs shared by the compared groups; otherwise SEVariantGroupInvalidContext\n    steps: int  int >= 1, bool refused; otherwise SEVariantGroupInvalidSteps\n    time_s: Optional[int] = None; tokens: Optional[int] = None; rework: Optional[int] = None; findings: Optional[int] = None  each int >= 0, bool refused; otherwise SEVariantGroupInvalidTimeS, SEVariantGroupInvalidTokens, SEVariantGroupInvalidRework, SEVariantGroupInvalidFindings\n    cost: Optional[float] = None  int or float >= 0, bool refused; otherwise SEVariantGroupInvalidCost\n  Exceptions in variant/exception/variant_group_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.module.rule.efficiency.variant.exception: class SEInvalidVariantGroupException(SEInvalidModelException); SEVariantGroupInvalidContext, SEVariantGroupInvalidCost, SEVariantGroupInvalidFindings, SEVariantGroupInvalidKind, SEVariantGroupInvalidRework, SEVariantGroupInvalidSteps, SEVariantGroupInvalidTimeS, SEVariantGroupInvalidTokens, SEVariantGroupInvalidValue, each a subclass of SEInvalidVariantGroupException\nStepShaping is hscaffold.model.engine.orchestrator.run.shaping.shaping.StepShaping (inputs: List[ShapingInput] = [], company_source, company_version, tool_calls, refusals); ShapingInputKind is hscaffold.model.engine.orchestrator.run.shaping.enums.ShapingInputKind (agent-pack, catalogue, override, personal-variant, workflow-pack). Every exception is built with two strings, the message then the cause.",
    "done_when": "Both files exist; `uv run pytest tests/model/module/rule/efficiency/step tests/model/module/rule/efficiency/variant -n 2` fails only because the pinned names do not exist yet, never for a syntax error; `uv run ruff check` on both passes.",
    "interface": "Module hscaffold.model.module.rule.efficiency.step.step\n  class StepFigures(BaseModel); model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)\n    ticket: str  stripped non-empty; otherwise SEStepFiguresInvalidTicket\n    task: str  stripped non-empty; otherwise SEStepFiguresInvalidTask\n    shaping: Optional[StepShaping] = None  a StepShaping or a kebab-case dict that validates as one; None for a step recorded before REQ-T06-27; otherwise SEStepFiguresInvalidShaping\n    time_s: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidTimeS (key time-s)\n    tokens: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidTokens\n    cost: Optional[float] = None  int or float >= 0, bool refused; otherwise SEStepFiguresInvalidCost\n    rework: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidRework\n    findings: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidFindings\n  Exceptions in step/exception/step_figures_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.module.rule.efficiency.step.exception: class SEInvalidStepFiguresException(SEInvalidModelException); SEStepFiguresInvalidCost, SEStepFiguresInvalidFindings, SEStepFiguresInvalidRework, SEStepFiguresInvalidShaping, SEStepFiguresInvalidTask, SEStepFiguresInvalidTicket, SEStepFiguresInvalidTimeS, SEStepFiguresInvalidTokens, each a subclass of SEInvalidStepFiguresException\nModule hscaffold.model.module.rule.efficiency.variant.variant\n  class VariantGroup(BaseModel); the same model_config\n    kind: ShapingInputKind  a ShapingInputKind or its value; otherwise SEVariantGroupInvalidKind\n    value: str  stripped non-empty, the input's value in this group; otherwise SEVariantGroupInvalidValue\n    context: str  stripped non-empty, the other inputs shared by the compared groups; otherwise SEVariantGroupInvalidContext\n    steps: int  int >= 1, bool refused; otherwise SEVariantGroupInvalidSteps\n    time_s: Optional[int] = None; tokens: Optional[int] = None; rework: Optional[int] = None; findings: Optional[int] = None  each int >= 0, bool refused; otherwise SEVariantGroupInvalidTimeS, SEVariantGroupInvalidTokens, SEVariantGroupInvalidRework, SEVariantGroupInvalidFindings\n    cost: Optional[float] = None  int or float >= 0, bool refused; otherwise SEVariantGroupInvalidCost\n  Exceptions in variant/exception/variant_group_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.module.rule.efficiency.variant.exception: class SEInvalidVariantGroupException(SEInvalidModelException); SEVariantGroupInvalidContext, SEVariantGroupInvalidCost, SEVariantGroupInvalidFindings, SEVariantGroupInvalidKind, SEVariantGroupInvalidRework, SEVariantGroupInvalidSteps, SEVariantGroupInvalidTimeS, SEVariantGroupInvalidTokens, SEVariantGroupInvalidValue, each a subclass of SEInvalidVariantGroupException\nStepShaping is hscaffold.model.engine.orchestrator.run.shaping.shaping.StepShaping (inputs: List[ShapingInput] = [], company_source, company_version, tool_calls, refusals); ShapingInputKind is hscaffold.model.engine.orchestrator.run.shaping.enums.ShapingInputKind (agent-pack, catalogue, override, personal-variant, workflow-pack). Every exception is built with two strings, the message then the cause.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests: the variant comparison of the efficiency report and the stand-in run",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/efficiency/report/variant/test_variant.py",
      "tests/module/rule/efficiency/report/variant/test_run.py",
      "tests/module/rule/efficiency/report/variant/stand_in_tool.py"
    ],
    "brief": "Write the tests of criteria 4 and 7 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md).\n- Criterion 4: the efficiency report of UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md) groups the steps by any input of criterion 1 and compares the groups on time, tokens, cost, rework and review findings, one input changing at a time. What is missing is written `not known` (E-F7-03, docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md).\n- Criterion 7: a stand-in run with a pinned pack, a project override and a personal variant, and a stand-in tool that reports its tool calls and a hook refusal. Each step's record holds their versions and hashes, and a report grouped by override is written. The tests must run on Windows, macOS and Linux: only `tmp_path` and `Path`, no shell.\n\n- `tests/module/rule/efficiency/report/variant/test_variant.py`: one `TestVariantComparison` class.\n  - `value_of` and `context_of` for a step with and without shaping.\n  - `groups` keeps only contexts with at least two values, sums the known figures, and gives None when no step knows a figure.\n  - Steps recorded before REQ-T06-27 fall under `not known`.\n  - `section` writes the header, one row per group and `not known` cells, or the EMPTY line, and ends with one line feed.\n- `tests/module/rule/efficiency/report/variant/stand_in_tool.py`: one class, `StandInToolReader(AgentOutputReader[Dict[str, JsonValue]])`, `ADAPTER_ID = \"stand-in\"`. It reads a JSON object `{\"result\": str, \"tool-calls\": {...}, \"refusals\": [{\"hook\": str, \"tool\": str}]}` through `_tool_calls` and `_refusals`.\n- `tests/module/rule/efficiency/report/variant/test_run.py`: one `TestStandInRun` class.\n  1. Write a pinned workflow pack (PackPin), a project override file and a personal variant file under `tmp_path`.\n  2. Read the stand-in tool's output, which reports `{\"shell\": 2, \"read\": 3}` and one refusal.\n  3. Build each step's record with `StepShapingBuilder`.\n  4. Record two steps through `JournalRecorder.begin`, `task_started` and `task_ended(..., shaping=...)`, with two different override files.\n  5. Assert that each journal task's shaping holds the pack version and hash, the override and variant hashes, the tool calls and the refusal, and never the files' text.\n  6. Assert that `shaping.telemetry()` holds no variant path.\n  7. Build `StepFigures` from the journal tasks, group them with `VariantComparison.groups(..., ShapingInputKind.OVERRIDE)`, and write the section with `EfficiencyReportFile(root).write(\"P9\", text)`.\n  8. Assert that the file holds two override rows.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.efficiency.report.variant.variant\n  class VariantComparison\n    NOT_KNOWN: ClassVar[str] = \"not known\"\n    NONE: ClassVar[str] = \"none\"\n    HEADING: ClassVar[str] = \"## Variants\"\n    HEADER: ClassVar[str] = \"| Input | Value | Other inputs | Steps | Time (s) | Tokens | Cost | Rework | Findings |\"\n    SEPARATOR: ClassVar[str] = \"| --- | --- | --- | --- | --- | --- | --- | --- | --- |\"\n    EMPTY: ClassVar[str] = \"No variant to compare: no input changed alone.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def value_of(self, step: StepFigures, kind: ShapingInputKind) -> str  NOT_KNOWN when step.shaping is None; NONE when it has no input of kind; else the ShapingInput.key of its inputs of kind, sorted, joined by \", \"\n    def context_of(self, step: StepFigures, kind: ShapingInputKind) -> str  NOT_KNOWN when step.shaping is None; else the sorted keys of every input of another kind, plus f\"company {company_version}\" when company_version is set, joined by \", \", or NONE when there is none\n    def groups(self, steps: Sequence[StepFigures], kind: ShapingInputKind) -> List[VariantGroup]  the steps grouped by (context_of, value_of); a context is kept only when it holds at least two distinct values (one input changing at a time); each figure (time_s, tokens, cost, rework, findings) is the sum over the group's steps that know it, None when none does; sorted by context, then value\n    def section(self, groups: Sequence[VariantGroup]) -> str  HEADING, \"\", HEADER, SEPARATOR, then one row per group \"| {kind.value} | {value} | {context} | {steps} | {time_s} | {tokens} | {cost} | {rework} | {findings} |\" with None written NOT_KNOWN and cost written str(cost); with no group HEADING, \"\", EMPTY; lines joined by \"\\n\", ending with one \"\\n\"\n  No exception raised.\nModels: StepFigures (hscaffold.model.module.rule.efficiency.step.step: ticket: str, task: str, shaping: Optional[StepShaping] = None, time_s, tokens, rework, findings: Optional[int] = None, cost: Optional[float] = None); VariantGroup (hscaffold.model.module.rule.efficiency.variant.variant: kind: ShapingInputKind, value: str, context: str, steps: int >= 1, time_s, tokens, rework, findings: Optional[int] = None, cost: Optional[float] = None); ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums: AGENT_PACK \"agent-pack\", CATALOGUE \"catalogue\", OVERRIDE \"override\", PERSONAL_VARIANT \"personal-variant\", WORKFLOW_PACK \"workflow-pack\"); ShapingInput (hscaffold.model.engine.orchestrator.run.shaping.input.input: kind, name, version, hash, path: Optional[str]; property key: f\"{name}@{version or 'not known'} {hash or 'not known'}\" for packs and catalogue, f\"{path or 'not known'} {hash or 'not known'}\" for override and personal variant); StepShaping (hscaffold.model.engine.orchestrator.run.shaping.shaping: inputs: List[ShapingInput] = [], company_source, company_version: Optional[str] = None, tool_calls: Optional[Dict[str, int]] = None, refusals: Optional[List[HookRefusal]] = None; inputs_of(kind) -> List[ShapingInput]; telemetry() -> StepShaping with every path and the company source None).\nFor the stand-in run: StepShapingBuilder(root: Path, logger=None) of hscaffold.engine.orchestrator.run.journal.shaping.shaping, with build(pins: Sequence[PackPin], overrides: Sequence[Path], variants: Sequence[Path], output: Optional[AgentOutput] = None, company_source: Optional[str] = None, company_version: Optional[str] = None) -> StepShaping (inputs: packs, then overrides, then variants; paths POSIX relative to root; hash sha256 of the bytes); JournalRecorder(git_dir: Path, ticket: str) of hscaffold.engine.orchestrator.run.journal.journal, with begin(own_files, tasks) -> RunJournal, task_started(task_id, tool=None), task_ended(task_id, state: JournalTaskState, handoff: Optional[str] = None, shaping: Optional[StepShaping] = None) -> RunJournal, journal() -> Optional[RunJournal]; RunJournal.task(task_id) -> Optional[JournalTask] with JournalTask.shaping: Optional[StepShaping]; AgentOutputReader[PayloadT] of hscaffold.extension.adapter.ai.output with the overridable hooks _tool_calls(payload) -> Optional[Dict[str, int]] and _refusals(payload) -> Optional[List[HookRefusal]], and read(stdout, stderr, exit_code) -> AgentOutput; HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal: hook: str, tool: AgentTool); PackPin (hscaffold.model.extension.registry.source.pin.pin: kind: PackKind, name, source, version, engine, signature, hash); EfficiencyReportFile(root: Path) of hscaffold.module.rule.efficiency.report.report with write(phase: str, text: str) -> Path and read(phase) -> str.",
    "done_when": "The three files exist; `uv run pytest tests/module/rule/efficiency/report/variant -n 2` fails only because the pinned names do not exist yet, never for a syntax error; `uv run ruff check` on the files passes.",
    "interface": "Module hscaffold.module.rule.efficiency.report.variant.variant\n  class VariantComparison\n    NOT_KNOWN: ClassVar[str] = \"not known\"\n    NONE: ClassVar[str] = \"none\"\n    HEADING: ClassVar[str] = \"## Variants\"\n    HEADER: ClassVar[str] = \"| Input | Value | Other inputs | Steps | Time (s) | Tokens | Cost | Rework | Findings |\"\n    SEPARATOR: ClassVar[str] = \"| --- | --- | --- | --- | --- | --- | --- | --- | --- |\"\n    EMPTY: ClassVar[str] = \"No variant to compare: no input changed alone.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def value_of(self, step: StepFigures, kind: ShapingInputKind) -> str  NOT_KNOWN when step.shaping is None; NONE when it has no input of kind; else the ShapingInput.key of its inputs of kind, sorted, joined by \", \"\n    def context_of(self, step: StepFigures, kind: ShapingInputKind) -> str  NOT_KNOWN when step.shaping is None; else the sorted keys of every input of another kind, plus f\"company {company_version}\" when company_version is set, joined by \", \", or NONE when there is none\n    def groups(self, steps: Sequence[StepFigures], kind: ShapingInputKind) -> List[VariantGroup]  the steps grouped by (context_of, value_of); a context is kept only when it holds at least two distinct values (one input changing at a time); each figure (time_s, tokens, cost, rework, findings) is the sum over the group's steps that know it, None when none does; sorted by context, then value\n    def section(self, groups: Sequence[VariantGroup]) -> str  HEADING, \"\", HEADER, SEPARATOR, then one row per group \"| {kind.value} | {value} | {context} | {steps} | {time_s} | {tokens} | {cost} | {rework} | {findings} |\" with None written NOT_KNOWN and cost written str(cost); with no group HEADING, \"\", EMPTY; lines joined by \"\\n\", ending with one \"\\n\"\n  No exception raised.\nModels: StepFigures (hscaffold.model.module.rule.efficiency.step.step: ticket: str, task: str, shaping: Optional[StepShaping] = None, time_s, tokens, rework, findings: Optional[int] = None, cost: Optional[float] = None); VariantGroup (hscaffold.model.module.rule.efficiency.variant.variant: kind: ShapingInputKind, value: str, context: str, steps: int >= 1, time_s, tokens, rework, findings: Optional[int] = None, cost: Optional[float] = None); ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums: AGENT_PACK \"agent-pack\", CATALOGUE \"catalogue\", OVERRIDE \"override\", PERSONAL_VARIANT \"personal-variant\", WORKFLOW_PACK \"workflow-pack\"); ShapingInput (hscaffold.model.engine.orchestrator.run.shaping.input.input: kind, name, version, hash, path: Optional[str]; property key: f\"{name}@{version or 'not known'} {hash or 'not known'}\" for packs and catalogue, f\"{path or 'not known'} {hash or 'not known'}\" for override and personal variant); StepShaping (hscaffold.model.engine.orchestrator.run.shaping.shaping: inputs: List[ShapingInput] = [], company_source, company_version: Optional[str] = None, tool_calls: Optional[Dict[str, int]] = None, refusals: Optional[List[HookRefusal]] = None; inputs_of(kind) -> List[ShapingInput]; telemetry() -> StepShaping with every path and the company source None).\nFor the stand-in run: StepShapingBuilder(root: Path, logger=None) of hscaffold.engine.orchestrator.run.journal.shaping.shaping, with build(pins: Sequence[PackPin], overrides: Sequence[Path], variants: Sequence[Path], output: Optional[AgentOutput] = None, company_source: Optional[str] = None, company_version: Optional[str] = None) -> StepShaping (inputs: packs, then overrides, then variants; paths POSIX relative to root; hash sha256 of the bytes); JournalRecorder(git_dir: Path, ticket: str) of hscaffold.engine.orchestrator.run.journal.journal, with begin(own_files, tasks) -> RunJournal, task_started(task_id, tool=None), task_ended(task_id, state: JournalTaskState, handoff: Optional[str] = None, shaping: Optional[StepShaping] = None) -> RunJournal, journal() -> Optional[RunJournal]; RunJournal.task(task_id) -> Optional[JournalTask] with JournalTask.shaping: Optional[StepShaping]; AgentOutputReader[PayloadT] of hscaffold.extension.adapter.ai.output with the overridable hooks _tool_calls(payload) -> Optional[Dict[str, int]] and _refusals(payload) -> Optional[List[HookRefusal]], and read(stdout, stderr, exit_code) -> AgentOutput; HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal: hook: str, tool: AgentTool); PackPin (hscaffold.model.extension.registry.source.pin.pin: kind: PackKind, name, source, version, engine, signature, hash); EfficiencyReportFile(root: Path) of hscaffold.module.rule.efficiency.report.report with write(phase: str, text: str) -> Path and read(phase) -> str.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "HookRefusal model and the tool calls and refusals of AgentOutput",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/extension/adapter/ai/run/refusal/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/run/refusal/refusal.py",
      "src/hscaffold/model/extension/adapter/ai/run/refusal/exception/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/run/refusal/exception/hook_refusal_exceptions.py",
      "src/hscaffold/model/extension/adapter/ai/run/output/output.py",
      "src/hscaffold/model/extension/adapter/ai/run/output/exception/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/run/output/exception/agent_output_exceptions.py"
    ],
    "brief": "Implement criterion 2 of REQ-T06-27 at the model level (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). The output of a run carries its tool calls by generic tool and its hook refusals, `None` meaning `not known`. A field added to a result has a default, per I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md) and I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).\n\n- Create the `HookRefusal` model and its grouped exceptions, and add the two fields and their exceptions to `AgentOutput`, exactly as the interface says.\n- Follow AGENT.md, Pydantic models:\n  - `Field(description=...)` on every field, and a `validate_<field>` (`mode=\"before\"`, no `@classmethod`) raising its own exception, with the message on two strings (`Invalid <field>: {value!r}.`, `Must be ...`).\n  - Models never log.\n  - Imports only from `hscaffold.model` and `hscaffold.core.exception`.\n  - Google docstrings with `Attributes:`.\n  - `exception/__init__.py` re-exports in a sorted `__all__`.\n- Run the tests of K01 and keep the rest of the suite green: `uv run pytest tests/model/extension/adapter/ai tests/extension/adapter/ai -n 2`.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.adapter.ai.run.refusal.refusal\n  class HookRefusal(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    hook: str = Field(description=...)  required; a string, stripped, non-empty; otherwise SEHookRefusalInvalidHook\n    tool: AgentTool = Field(description=...)  required; an AgentTool (hscaffold.model.extension.adapter.ai.run.enums) or its value (read, search, edit, write, shell); otherwise SEHookRefusalInvalidTool\nModule hscaffold.model.extension.adapter.ai.run.refusal.exception (package re-exporting, sorted __all__), defined in refusal/exception/hook_refusal_exceptions.py:\n  class SEInvalidHookRefusalException(SEInvalidModelException)\n  class SEHookRefusalInvalidHook(SEInvalidHookRefusalException)\n  class SEHookRefusalInvalidTool(SEInvalidHookRefusalException)\nModule hscaffold.model.extension.adapter.ai.run.output.output\n  class AgentOutput(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True); existing fields text: str = \"\", result: Optional[Dict[str, JsonValue]] = None, tokens: Optional[Dict[str, int]] = None unchanged; new fields:\n    tool_calls: Optional[Dict[str, int]] = None  the count of tool calls by generic tool; None means not known; each key an AgentTool value (stripped), each count an int of at least 0 (bool refused); anything else raises SEAgentOutputInvalidToolCalls\n    refusals: Optional[List[HookRefusal]] = None  each hook refusal; None means not known, [] means none reported; each item a HookRefusal or a dict that validates as one; anything else raises SEAgentOutputInvalidRefusals\nModule hscaffold.model.extension.adapter.ai.run.output.exception gains, in output/exception/agent_output_exceptions.py and its sorted __all__:\n  class SEAgentOutputInvalidRefusals(SEInvalidAgentOutputException)\n  class SEAgentOutputInvalidToolCalls(SEInvalidAgentOutputException)\nEvery exception is built with two strings, the message then the cause: SEX(f\"Invalid <field>: {value!r}.\", \"Must be ...\").",
    "done_when": "`uv run pytest tests/model/extension/adapter/ai -n 2` and `uv run pytest tests/extension/adapter/ai -n 2` pass; `uv run pytest tests/convention -n 2` passes; `uv run ruff check src/hscaffold/model/extension/adapter/ai` and `uv run mypy src/hscaffold/model/extension/adapter/ai` are clean.",
    "interface": "Module hscaffold.model.extension.adapter.ai.run.refusal.refusal\n  class HookRefusal(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    hook: str = Field(description=...)  required; a string, stripped, non-empty; otherwise SEHookRefusalInvalidHook\n    tool: AgentTool = Field(description=...)  required; an AgentTool (hscaffold.model.extension.adapter.ai.run.enums) or its value (read, search, edit, write, shell); otherwise SEHookRefusalInvalidTool\nModule hscaffold.model.extension.adapter.ai.run.refusal.exception (package re-exporting, sorted __all__), defined in refusal/exception/hook_refusal_exceptions.py:\n  class SEInvalidHookRefusalException(SEInvalidModelException)\n  class SEHookRefusalInvalidHook(SEInvalidHookRefusalException)\n  class SEHookRefusalInvalidTool(SEInvalidHookRefusalException)\nModule hscaffold.model.extension.adapter.ai.run.output.output\n  class AgentOutput(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True); existing fields text: str = \"\", result: Optional[Dict[str, JsonValue]] = None, tokens: Optional[Dict[str, int]] = None unchanged; new fields:\n    tool_calls: Optional[Dict[str, int]] = None  the count of tool calls by generic tool; None means not known; each key an AgentTool value (stripped), each count an int of at least 0 (bool refused); anything else raises SEAgentOutputInvalidToolCalls\n    refusals: Optional[List[HookRefusal]] = None  each hook refusal; None means not known, [] means none reported; each item a HookRefusal or a dict that validates as one; anything else raises SEAgentOutputInvalidRefusals\nModule hscaffold.model.extension.adapter.ai.run.output.exception gains, in output/exception/agent_output_exceptions.py and its sorted __all__:\n  class SEAgentOutputInvalidRefusals(SEInvalidAgentOutputException)\n  class SEAgentOutputInvalidToolCalls(SEInvalidAgentOutputException)\nEvery exception is built with two strings, the message then the cause: SEX(f\"Invalid <field>: {value!r}.\", \"Must be ...\").",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "Instructions end with the turn limit and the time limit",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/agent/request.py"
    ],
    "brief": "Implement criterion 3 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md), which extends criterion 2 of REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md). An agent's instructions end with the turn limit and the time limit of the run's settings, the time limit coming from `timeout_s`.\n\n- Add `TIME_LIMIT_LINE` to `AgentRunRequestBuilder`, with its line in the class's `Attributes:`.\n- Give `instruction` its `timeout_s` argument, and make `build` pass `timeout_s`, as the interface says.\n- Log at DEBUG which limits end the instructions.\n- This file is in T9.54's lock folder only by its README: change no other file of `src/hscaffold/engine/orchestrator/`.\n- Make the tests of K05 pass: `tests/engine/orchestrator/run/agent/test_request.py` and `tests/module/ticket/run/worker/test_worker.py`. Run `tests/engine/orchestrator/run/agent` and `tests/module/ticket/run` to check that nothing else depended on the old ending.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.agent.request\n  class AgentRunRequestBuilder; existing members unchanged except:\n    TURN_LIMIT_LINE: ClassVar[str] = \"Turn limit: {max_turns} turns. Give your answer before you reach it.\"  (unchanged)\n    TIME_LIMIT_LINE: ClassVar[str] = \"Time limit: {timeout_s} seconds. Give your answer before you reach it.\"  (new)\n    def instruction(self, prompt: str, max_turns: Optional[int], timeout_s: Optional[int] = None) -> str\n      with max_turns None and timeout_s None: the prompt unchanged; otherwise prompt.rstrip() + \"\\n\\n\" + the lines joined by \"\\n\": TURN_LIMIT_LINE.format(max_turns=max_turns) when max_turns is not None, then TIME_LIMIT_LINE.format(timeout_s=timeout_s) when timeout_s is not None; so the instructions end with the time limit line when there is a timeout\n    def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest\n      unchanged signature; the request's prompt is self.instruction(prompt, max_turns, timeout_s); request.timeout_s == timeout_s and request.max_turns == max_turns\n  No new exception.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/agent -n 2` and `uv run pytest tests/module/ticket/run -n 2` pass; `uv run pytest tests/convention -n 2` passes; `uv run ruff check` and `uv run mypy` on request.py are clean.",
    "interface": "Module hscaffold.engine.orchestrator.run.agent.request\n  class AgentRunRequestBuilder; existing members unchanged except:\n    TURN_LIMIT_LINE: ClassVar[str] = \"Turn limit: {max_turns} turns. Give your answer before you reach it.\"  (unchanged)\n    TIME_LIMIT_LINE: ClassVar[str] = \"Time limit: {timeout_s} seconds. Give your answer before you reach it.\"  (new)\n    def instruction(self, prompt: str, max_turns: Optional[int], timeout_s: Optional[int] = None) -> str\n      with max_turns None and timeout_s None: the prompt unchanged; otherwise prompt.rstrip() + \"\\n\\n\" + the lines joined by \"\\n\": TURN_LIMIT_LINE.format(max_turns=max_turns) when max_turns is not None, then TIME_LIMIT_LINE.format(timeout_s=timeout_s) when timeout_s is not None; so the instructions end with the time limit line when there is a timeout\n    def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest\n      unchanged signature; the request's prompt is self.instruction(prompt, max_turns, timeout_s); request.timeout_s == timeout_s and request.max_turns == max_turns\n  No new exception.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The shaping models: ShapingInputKind, ShapingInput and StepShaping",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/run/shaping/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/shaping/enums.py",
      "src/hscaffold/model/engine/orchestrator/run/shaping/shaping.py",
      "src/hscaffold/model/engine/orchestrator/run/shaping/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/shaping/exception/step_shaping_exceptions.py",
      "src/hscaffold/model/engine/orchestrator/run/shaping/input/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/shaping/input/input.py",
      "src/hscaffold/model/engine/orchestrator/run/shaping/input/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/shaping/input/exception/shaping_input_exceptions.py"
    ],
    "brief": "Implement the record of what shaped a step's agent: criteria 1, 2 and 5 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). It holds the names, versions and hashes of the packs and catalogue, the company source and version, and the paths and hashes of overrides and personal variants, never their content. Its telemetry form drops every path and the company source.\n\n- Create the package exactly as the interface says.\n- Follow AGENT.md, Pydantic models and Data and enums:\n  - `@unique` `StrEnum` in `enums.py` with its members under `Attributes:`.\n  - Kebab-case keys (D38), `Field(description=...)` and a `validate_<field>` raising its own exception on every field.\n  - `@model_validator(mode=\"after\")` for the missing name.\n  - The `key` property under \"Publicly Exposed Methods\".\n  - No logging, imports only from `hscaffold.model` and `hscaffold.core.exception`, and a sorted `__all__` in each `exception/__init__.py`.\n  - No more than five Python files a folder.\n- `telemetry()` returns a new validated `StepShaping` (`model_copy(update=...)` on frozen models).\n- Make the tests of K02 pass.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.shaping.enums\n  @unique class ShapingInputKind(StrEnum): AGENT_PACK = \"agent-pack\"; CATALOGUE = \"catalogue\"; OVERRIDE = \"override\"; PERSONAL_VARIANT = \"personal-variant\"; WORKFLOW_PACK = \"workflow-pack\"\nModule hscaffold.model.engine.orchestrator.run.shaping.input.input\n  class ShapingInput(BaseModel); model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)\n    NOT_KNOWN: ClassVar[str] = \"not known\"\n    HASH_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n    PACK_KINDS: ClassVar[Tuple[ShapingInputKind, ...]] = (ShapingInputKind.WORKFLOW_PACK, ShapingInputKind.AGENT_PACK, ShapingInputKind.CATALOGUE)\n    kind: ShapingInputKind  required; a ShapingInputKind or its value; otherwise SEShapingInputInvalidKind\n    name: Optional[str] = None  a stripped non-empty string; otherwise SEShapingInputInvalidName\n    version: Optional[str] = None  a stripped non-empty string; otherwise SEShapingInputInvalidVersion\n    hash: Optional[str] = None  matches HASH_PATTERN; otherwise SEShapingInputInvalidHash; None means not known\n    path: Optional[str] = None  a stripped non-empty POSIX path (no backslash); otherwise SEShapingInputInvalidPath\n    model_validator(mode=\"after\"): a kind in PACK_KINDS with name None raises SEShapingInputMissingName\n    @property def key(self) -> str: for a kind in PACK_KINDS f\"{name}@{version or NOT_KNOWN} {hash or NOT_KNOWN}\"; for OVERRIDE and PERSONAL_VARIANT f\"{path or NOT_KNOWN} {hash or NOT_KNOWN}\"\n  Exceptions in input/exception/shaping_input_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.engine.orchestrator.run.shaping.input.exception: class SEInvalidShapingInputException(SEInvalidModelException); SEShapingInputInvalidHash, SEShapingInputInvalidKind, SEShapingInputInvalidName, SEShapingInputInvalidPath, SEShapingInputInvalidVersion, SEShapingInputMissingName, each a subclass of SEInvalidShapingInputException\nModule hscaffold.model.engine.orchestrator.run.shaping.shaping\n  class StepShaping(BaseModel); the same model_config as ShapingInput (keys inputs, company-source, company-version, tool-calls, refusals)\n    inputs: List[ShapingInput] = []  None becomes []; a list of ShapingInput or of dicts that validate as one; otherwise SEStepShapingInvalidInputs\n    company_source: Optional[str] = None  stripped non-empty; otherwise SEStepShapingInvalidCompanySource\n    company_version: Optional[str] = None  stripped non-empty; otherwise SEStepShapingInvalidCompanyVersion\n    tool_calls: Optional[Dict[str, int]] = None  keys AgentTool values (hscaffold.model.extension.adapter.ai.run.enums), counts int >= 0, bool refused; None means not known; otherwise SEStepShapingInvalidToolCalls\n    refusals: Optional[List[HookRefusal]] = None  HookRefusal of hscaffold.model.extension.adapter.ai.run.refusal.refusal (fields hook: str, tool: AgentTool), or dicts that validate as one; None means not known; otherwise SEStepShapingInvalidRefusals\n    def inputs_of(self, kind: ShapingInputKind) -> List[ShapingInput]  the inputs of that kind, in record order\n    def telemetry(self) -> StepShaping  a copy for telemetry: every input's path None and company_source None; kinds, names, versions, hashes, company_version, tool_calls and refusals kept\n  Exceptions in shaping/exception/step_shaping_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.engine.orchestrator.run.shaping.exception: class SEInvalidStepShapingException(SEInvalidModelException); SEStepShapingInvalidCompanySource, SEStepShapingInvalidCompanyVersion, SEStepShapingInvalidInputs, SEStepShapingInvalidRefusals, SEStepShapingInvalidToolCalls, each a subclass of SEInvalidStepShapingException\nEvery exception is built with two strings, the message then the cause.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/run/shaping -n 2` passes; `uv run pytest tests/convention -n 2` passes; `uv run ruff check src/hscaffold/model/engine/orchestrator/run/shaping` and `uv run mypy src/hscaffold/model/engine/orchestrator/run/shaping` are clean.",
    "interface": "Module hscaffold.model.engine.orchestrator.run.shaping.enums\n  @unique class ShapingInputKind(StrEnum): AGENT_PACK = \"agent-pack\"; CATALOGUE = \"catalogue\"; OVERRIDE = \"override\"; PERSONAL_VARIANT = \"personal-variant\"; WORKFLOW_PACK = \"workflow-pack\"\nModule hscaffold.model.engine.orchestrator.run.shaping.input.input\n  class ShapingInput(BaseModel); model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)\n    NOT_KNOWN: ClassVar[str] = \"not known\"\n    HASH_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n    PACK_KINDS: ClassVar[Tuple[ShapingInputKind, ...]] = (ShapingInputKind.WORKFLOW_PACK, ShapingInputKind.AGENT_PACK, ShapingInputKind.CATALOGUE)\n    kind: ShapingInputKind  required; a ShapingInputKind or its value; otherwise SEShapingInputInvalidKind\n    name: Optional[str] = None  a stripped non-empty string; otherwise SEShapingInputInvalidName\n    version: Optional[str] = None  a stripped non-empty string; otherwise SEShapingInputInvalidVersion\n    hash: Optional[str] = None  matches HASH_PATTERN; otherwise SEShapingInputInvalidHash; None means not known\n    path: Optional[str] = None  a stripped non-empty POSIX path (no backslash); otherwise SEShapingInputInvalidPath\n    model_validator(mode=\"after\"): a kind in PACK_KINDS with name None raises SEShapingInputMissingName\n    @property def key(self) -> str: for a kind in PACK_KINDS f\"{name}@{version or NOT_KNOWN} {hash or NOT_KNOWN}\"; for OVERRIDE and PERSONAL_VARIANT f\"{path or NOT_KNOWN} {hash or NOT_KNOWN}\"\n  Exceptions in input/exception/shaping_input_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.engine.orchestrator.run.shaping.input.exception: class SEInvalidShapingInputException(SEInvalidModelException); SEShapingInputInvalidHash, SEShapingInputInvalidKind, SEShapingInputInvalidName, SEShapingInputInvalidPath, SEShapingInputInvalidVersion, SEShapingInputMissingName, each a subclass of SEInvalidShapingInputException\nModule hscaffold.model.engine.orchestrator.run.shaping.shaping\n  class StepShaping(BaseModel); the same model_config as ShapingInput (keys inputs, company-source, company-version, tool-calls, refusals)\n    inputs: List[ShapingInput] = []  None becomes []; a list of ShapingInput or of dicts that validate as one; otherwise SEStepShapingInvalidInputs\n    company_source: Optional[str] = None  stripped non-empty; otherwise SEStepShapingInvalidCompanySource\n    company_version: Optional[str] = None  stripped non-empty; otherwise SEStepShapingInvalidCompanyVersion\n    tool_calls: Optional[Dict[str, int]] = None  keys AgentTool values (hscaffold.model.extension.adapter.ai.run.enums), counts int >= 0, bool refused; None means not known; otherwise SEStepShapingInvalidToolCalls\n    refusals: Optional[List[HookRefusal]] = None  HookRefusal of hscaffold.model.extension.adapter.ai.run.refusal.refusal (fields hook: str, tool: AgentTool), or dicts that validate as one; None means not known; otherwise SEStepShapingInvalidRefusals\n    def inputs_of(self, kind: ShapingInputKind) -> List[ShapingInput]  the inputs of that kind, in record order\n    def telemetry(self) -> StepShaping  a copy for telemetry: every input's path None and company_source None; kinds, names, versions, hashes, company_version, tool_calls and refusals kept\n  Exceptions in shaping/exception/step_shaping_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.engine.orchestrator.run.shaping.exception: class SEInvalidStepShapingException(SEInvalidModelException); SEStepShapingInvalidCompanySource, SEStepShapingInvalidCompanyVersion, SEStepShapingInvalidInputs, SEStepShapingInvalidRefusals, SEStepShapingInvalidToolCalls, each a subclass of SEInvalidStepShapingException\nEvery exception is built with two strings, the message then the cause.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "The base output reader reads tool calls and refusals, not known by default",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/output.py"
    ],
    "brief": "Implement criterion 2 of REQ-T06-27 in the base reader (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). A run's output carries the tool calls by generic tool and each hook refusal where the tool reports them, and `not known` (None) otherwise. `read_output` turns what the process printed into the `AgentOutput` (I-T05-01, docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md; docs/technical/interfaces/ai-tool.md, which is read only).\n\n- Add the two sync private hooks, `_tool_calls` and `_refusals`, after `_tokens` under \"Internal Helpers Methods\", each returning None with a Google docstring.\n- Pass both to `AgentOutput` in `read`.\n- Say in the class's `Notes:` that a reader overrides them only for a tool known to report them.\n- Do not change any real adapter's reader in `src/hscaffold/extension/adapter/ai/*/output/`. The specifications give no format for them, so they inherit `not known`.\n- The folder `src/hscaffold/extension/adapter/ai/` is at five Python files: add no file there.\n- Make the tests of K04 pass.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.output\n  class AgentOutputReader(ABC, Generic[PayloadT]); existing members unchanged (ADAPTER_ID, DISPLAY_NAME, ACTION, _parse, _text, _unreadable, _check_exit_code, _json_object, _result, _tokens, read); new sync private hooks under Internal Helpers Methods:\n    def _tool_calls(self, payload: PayloadT) -> Optional[Dict[str, int]]  returns None by default, meaning not known\n    def _refusals(self, payload: PayloadT) -> Optional[List[HookRefusal]]  returns None by default, meaning not known\n    def read(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput  unchanged signature; builds AgentOutput(text=..., result=..., tokens=self._tokens(payload), tool_calls=self._tool_calls(payload), refusals=self._refusals(payload)); an invalid value raises SEAdapterOutputUnreadable (hscaffold.model.extension.adapter.ai.exception) as today\nAgentOutput (hscaffold.model.extension.adapter.ai.run.output.output) has tool_calls: Optional[Dict[str, int]] = None (keys AgentTool values: read, search, edit, write, shell; counts int >= 0, bool refused) and refusals: Optional[List[HookRefusal]] = None.\nHookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal): hook: str, tool: AgentTool (hscaffold.model.extension.adapter.ai.run.enums).\nTest helper tests/extension/adapter/ai/output/stand_in_reader.py: class StandInOutputReader(AgentOutputReader[Dict[str, JsonValue]]), ADAPTER_ID = \"stand-in\", DISPLAY_NAME = \"Stand-in tool\", reads {\"result\": str, \"tool-calls\": {tool: count}, \"refusals\": [{\"hook\": str, \"tool\": str}]}.",
    "done_when": "`uv run pytest tests/extension/adapter/ai -n 2` passes; `uv run pytest tests/convention -n 2` passes; `uv run ruff check src/hscaffold/extension/adapter/ai/output.py` and `uv run mypy src/hscaffold/extension/adapter/ai/output.py` are clean.",
    "interface": "Module hscaffold.extension.adapter.ai.output\n  class AgentOutputReader(ABC, Generic[PayloadT]); existing members unchanged (ADAPTER_ID, DISPLAY_NAME, ACTION, _parse, _text, _unreadable, _check_exit_code, _json_object, _result, _tokens, read); new sync private hooks under Internal Helpers Methods:\n    def _tool_calls(self, payload: PayloadT) -> Optional[Dict[str, int]]  returns None by default, meaning not known\n    def _refusals(self, payload: PayloadT) -> Optional[List[HookRefusal]]  returns None by default, meaning not known\n    def read(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput  unchanged signature; builds AgentOutput(text=..., result=..., tokens=self._tokens(payload), tool_calls=self._tool_calls(payload), refusals=self._refusals(payload)); an invalid value raises SEAdapterOutputUnreadable (hscaffold.model.extension.adapter.ai.exception) as today\nAgentOutput (hscaffold.model.extension.adapter.ai.run.output.output) has tool_calls: Optional[Dict[str, int]] = None (keys AgentTool values: read, search, edit, write, shell; counts int >= 0, bool refused) and refusals: Optional[List[HookRefusal]] = None.\nHookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal): hook: str, tool: AgentTool (hscaffold.model.extension.adapter.ai.run.enums).\nTest helper tests/extension/adapter/ai/output/stand_in_reader.py: class StandInOutputReader(AgentOutputReader[Dict[str, JsonValue]]), ADAPTER_ID = \"stand-in\", DISPLAY_NAME = \"Stand-in tool\", reads {\"result\": str, \"tool-calls\": {tool: count}, \"refusals\": [{\"hook\": str, \"tool\": str}]}.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "The shaping field of JournalTask",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K10"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/run/journal/task/task.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py"
    ],
    "brief": "Add the record of what shaped each step to the journal task: criteria 1, 2 and 6 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). The record goes into the run journal of E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md) and REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md). A journal written before this ticket reads as before (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- Add the `shaping` field and `validate_shaping` (`mode=\"before\"`) to `JournalTask`, with `SEJournalTaskInvalidShaping` in the grouped file, sorted after the base, and in the sorted `__all__`.\n- Add it to the class docstring's `Attributes:`.\n- Wrap a failed nested validation in `SEJournalTaskInvalidShaping` (`from error`).\n- Do not touch `journal.py` or the journal's own exceptions of `src/hscaffold/model/engine/orchestrator/run/journal/`: they belong to T9.54.\n- Make the tests of K03 pass, and keep `tests/model/engine/orchestrator/run/journal` green.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.journal.task.task\n  class JournalTask(BaseModel); existing fields (id, digest, state, started, ended, handoff, tool, definition) and model_config (extra forbid, frozen, validate_default, kebab-case aliases) unchanged; new field:\n    shaping: Optional[StepShaping] = Field(default=None, description=\"What shaped the agent of the task's last step, or None when not known.\")  key \"shaping\"; None stays None; a StepShaping, or a dict with kebab-case keys that validates as one; anything else raises SEJournalTaskInvalidShaping\nModule hscaffold.model.engine.orchestrator.run.journal.task.exception gains, in task/exception/journal_task_exceptions.py and its sorted __all__:\n  class SEJournalTaskInvalidShaping(SEInvalidJournalTaskException)\nStepShaping is hscaffold.model.engine.orchestrator.run.shaping.shaping.StepShaping: fields inputs: List[ShapingInput] = [], company_source: Optional[str] = None, company_version: Optional[str] = None, tool_calls: Optional[Dict[str, int]] = None, refusals: Optional[List[HookRefusal]] = None, keys kebab-case (company-source, company-version, tool-calls). ShapingInput is hscaffold.model.engine.orchestrator.run.shaping.input.input.ShapingInput: kind: ShapingInputKind, name, version, hash (sha256:<64 hex>), path, each Optional[str] = None; a pack kind needs a name. ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums): agent-pack, catalogue, override, personal-variant, workflow-pack.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/run/journal -n 2` and `uv run pytest tests/engine/orchestrator/run/journal -n 2` pass; `uv run pytest tests/convention -n 2` passes; `uv run ruff check` and `uv run mypy` on the three files are clean.",
    "interface": "Module hscaffold.model.engine.orchestrator.run.journal.task.task\n  class JournalTask(BaseModel); existing fields (id, digest, state, started, ended, handoff, tool, definition) and model_config (extra forbid, frozen, validate_default, kebab-case aliases) unchanged; new field:\n    shaping: Optional[StepShaping] = Field(default=None, description=\"What shaped the agent of the task's last step, or None when not known.\")  key \"shaping\"; None stays None; a StepShaping, or a dict with kebab-case keys that validates as one; anything else raises SEJournalTaskInvalidShaping\nModule hscaffold.model.engine.orchestrator.run.journal.task.exception gains, in task/exception/journal_task_exceptions.py and its sorted __all__:\n  class SEJournalTaskInvalidShaping(SEInvalidJournalTaskException)\nStepShaping is hscaffold.model.engine.orchestrator.run.shaping.shaping.StepShaping: fields inputs: List[ShapingInput] = [], company_source: Optional[str] = None, company_version: Optional[str] = None, tool_calls: Optional[Dict[str, int]] = None, refusals: Optional[List[HookRefusal]] = None, keys kebab-case (company-source, company-version, tool-calls). ShapingInput is hscaffold.model.engine.orchestrator.run.shaping.input.input.ShapingInput: kind: ShapingInputKind, name, version, hash (sha256:<64 hex>), path, each Optional[str] = None; a pack kind needs a name. ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums): agent-pack, catalogue, override, personal-variant, workflow-pack.",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "The efficiency models StepFigures and VariantGroup",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K10"
    ],
    "files": [
      "src/hscaffold/model/module/rule/efficiency/step/__init__.py",
      "src/hscaffold/model/module/rule/efficiency/step/step.py",
      "src/hscaffold/model/module/rule/efficiency/step/exception/__init__.py",
      "src/hscaffold/model/module/rule/efficiency/step/exception/step_figures_exceptions.py",
      "src/hscaffold/model/module/rule/efficiency/variant/__init__.py",
      "src/hscaffold/model/module/rule/efficiency/variant/variant.py",
      "src/hscaffold/model/module/rule/efficiency/variant/exception/__init__.py",
      "src/hscaffold/model/module/rule/efficiency/variant/exception/variant_group_exceptions.py"
    ],
    "brief": "Implement the models of the efficiency report's comparison of variants: criterion 4 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). Steps are compared on time, tokens, cost, rework and review findings, and what is missing is `not known`. This follows UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md) and E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md).\n\n- Create both packages exactly as the interface says.\n- Follow AGENT.md, Pydantic models:\n  - `Field(description=...)` on every field, and a `validate_<field>` raising its own exception (fields with the same rule may share a validator);\n  - bool refused where a number is expected, strings stripped;\n  - no logging, imports only from `hscaffold.model` and `hscaffold.core.exception`;\n  - sorted `__all__`; units in names (`time_s`).\n- Make the tests of K07 pass.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.rule.efficiency.step.step\n  class StepFigures(BaseModel); model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)\n    ticket: str  stripped non-empty; otherwise SEStepFiguresInvalidTicket\n    task: str  stripped non-empty; otherwise SEStepFiguresInvalidTask\n    shaping: Optional[StepShaping] = None  a StepShaping or a kebab-case dict that validates as one; None for a step recorded before REQ-T06-27; otherwise SEStepFiguresInvalidShaping\n    time_s: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidTimeS (key time-s)\n    tokens: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidTokens\n    cost: Optional[float] = None  int or float >= 0, bool refused; otherwise SEStepFiguresInvalidCost\n    rework: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidRework\n    findings: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidFindings\n  Exceptions in step/exception/step_figures_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.module.rule.efficiency.step.exception: class SEInvalidStepFiguresException(SEInvalidModelException); SEStepFiguresInvalidCost, SEStepFiguresInvalidFindings, SEStepFiguresInvalidRework, SEStepFiguresInvalidShaping, SEStepFiguresInvalidTask, SEStepFiguresInvalidTicket, SEStepFiguresInvalidTimeS, SEStepFiguresInvalidTokens, each a subclass of SEInvalidStepFiguresException\nModule hscaffold.model.module.rule.efficiency.variant.variant\n  class VariantGroup(BaseModel); the same model_config\n    kind: ShapingInputKind  a ShapingInputKind or its value; otherwise SEVariantGroupInvalidKind\n    value: str  stripped non-empty, the input's value in this group; otherwise SEVariantGroupInvalidValue\n    context: str  stripped non-empty, the other inputs shared by the compared groups; otherwise SEVariantGroupInvalidContext\n    steps: int  int >= 1, bool refused; otherwise SEVariantGroupInvalidSteps\n    time_s: Optional[int] = None; tokens: Optional[int] = None; rework: Optional[int] = None; findings: Optional[int] = None  each int >= 0, bool refused; otherwise SEVariantGroupInvalidTimeS, SEVariantGroupInvalidTokens, SEVariantGroupInvalidRework, SEVariantGroupInvalidFindings\n    cost: Optional[float] = None  int or float >= 0, bool refused; otherwise SEVariantGroupInvalidCost\n  Exceptions in variant/exception/variant_group_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.module.rule.efficiency.variant.exception: class SEInvalidVariantGroupException(SEInvalidModelException); SEVariantGroupInvalidContext, SEVariantGroupInvalidCost, SEVariantGroupInvalidFindings, SEVariantGroupInvalidKind, SEVariantGroupInvalidRework, SEVariantGroupInvalidSteps, SEVariantGroupInvalidTimeS, SEVariantGroupInvalidTokens, SEVariantGroupInvalidValue, each a subclass of SEInvalidVariantGroupException\nStepShaping is hscaffold.model.engine.orchestrator.run.shaping.shaping.StepShaping (inputs: List[ShapingInput] = [], company_source, company_version, tool_calls, refusals); ShapingInputKind is hscaffold.model.engine.orchestrator.run.shaping.enums.ShapingInputKind (agent-pack, catalogue, override, personal-variant, workflow-pack). Every exception is built with two strings, the message then the cause.",
    "done_when": "`uv run pytest tests/model/module/rule/efficiency -n 2` passes; `uv run pytest tests/convention -n 2` passes; `uv run ruff check` and `uv run mypy` on src/hscaffold/model/module/rule/efficiency are clean.",
    "interface": "Module hscaffold.model.module.rule.efficiency.step.step\n  class StepFigures(BaseModel); model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)\n    ticket: str  stripped non-empty; otherwise SEStepFiguresInvalidTicket\n    task: str  stripped non-empty; otherwise SEStepFiguresInvalidTask\n    shaping: Optional[StepShaping] = None  a StepShaping or a kebab-case dict that validates as one; None for a step recorded before REQ-T06-27; otherwise SEStepFiguresInvalidShaping\n    time_s: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidTimeS (key time-s)\n    tokens: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidTokens\n    cost: Optional[float] = None  int or float >= 0, bool refused; otherwise SEStepFiguresInvalidCost\n    rework: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidRework\n    findings: Optional[int] = None  int >= 0, bool refused; otherwise SEStepFiguresInvalidFindings\n  Exceptions in step/exception/step_figures_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.module.rule.efficiency.step.exception: class SEInvalidStepFiguresException(SEInvalidModelException); SEStepFiguresInvalidCost, SEStepFiguresInvalidFindings, SEStepFiguresInvalidRework, SEStepFiguresInvalidShaping, SEStepFiguresInvalidTask, SEStepFiguresInvalidTicket, SEStepFiguresInvalidTimeS, SEStepFiguresInvalidTokens, each a subclass of SEInvalidStepFiguresException\nModule hscaffold.model.module.rule.efficiency.variant.variant\n  class VariantGroup(BaseModel); the same model_config\n    kind: ShapingInputKind  a ShapingInputKind or its value; otherwise SEVariantGroupInvalidKind\n    value: str  stripped non-empty, the input's value in this group; otherwise SEVariantGroupInvalidValue\n    context: str  stripped non-empty, the other inputs shared by the compared groups; otherwise SEVariantGroupInvalidContext\n    steps: int  int >= 1, bool refused; otherwise SEVariantGroupInvalidSteps\n    time_s: Optional[int] = None; tokens: Optional[int] = None; rework: Optional[int] = None; findings: Optional[int] = None  each int >= 0, bool refused; otherwise SEVariantGroupInvalidTimeS, SEVariantGroupInvalidTokens, SEVariantGroupInvalidRework, SEVariantGroupInvalidFindings\n    cost: Optional[float] = None  int or float >= 0, bool refused; otherwise SEVariantGroupInvalidCost\n  Exceptions in variant/exception/variant_group_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.module.rule.efficiency.variant.exception: class SEInvalidVariantGroupException(SEInvalidModelException); SEVariantGroupInvalidContext, SEVariantGroupInvalidCost, SEVariantGroupInvalidFindings, SEVariantGroupInvalidKind, SEVariantGroupInvalidRework, SEVariantGroupInvalidSteps, SEVariantGroupInvalidTimeS, SEVariantGroupInvalidTokens, SEVariantGroupInvalidValue, each a subclass of SEInvalidVariantGroupException\nStepShaping is hscaffold.model.engine.orchestrator.run.shaping.shaping.StepShaping (inputs: List[ShapingInput] = [], company_source, company_version, tool_calls, refusals); ShapingInputKind is hscaffold.model.engine.orchestrator.run.shaping.enums.ShapingInputKind (agent-pack, catalogue, override, personal-variant, workflow-pack). Every exception is built with two strings, the message then the cause.",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "StepShapingBuilder and the journal recorder keeping each step's record",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/journal/shaping/__init__.py",
      "src/hscaffold/engine/orchestrator/run/journal/shaping/shaping.py",
      "src/hscaffold/engine/orchestrator/run/journal/journal.py"
    ],
    "brief": "Implement criteria 1, 2 and 6 of REQ-T06-27 in the engine (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md). When a step ends, the journal holds what shaped its agent, its tool calls and its hook refusals. The journal is written atomically after each change (E-F5-03, docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md; REQ-T06-05, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md). `record(event)` writes it (I-T06-01, docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md). A journal written before reads and writes unchanged (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- Create `StepShapingBuilder`:\n  - hash with `hashlib.sha256` over the file's bytes;\n  - catch `OSError` on read, log a WARNING with `type(error).__name__` and record hash None;\n  - **never log or store a file's content.**\n- Extend `JournalRecorder`:\n  - `_build_task` takes `shaping` and puts `shaping.model_dump(mode=\"json\", by_alias=True, exclude_none=True)` under the `shaping` key;\n  - `task_ended` takes `shaping`;\n  - `task_integrated` and `_adopt_task` pass `task.shaping` on;\n  - `task_started` passes none.\n- `journal.py` is held by T9.54, so this ticket starts after T9.54: build on the file as it then is.\n- Follow AGENT.md:\n  - the logger stored by the class itself, lazy log arguments, DEBUG for decisions and INFO for what was done;\n  - Google docstrings with `Args:`, `Returns:` and `Raises:`;\n  - no logic at module level.\n- Make the tests of K06 pass, and keep `tests/engine/orchestrator/run` green.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.journal.shaping.shaping\n  class StepShapingBuilder\n    PACK_KINDS: ClassVar[Dict[PackKind, ShapingInputKind]] = {PackKind.WORKFLOW: ShapingInputKind.WORKFLOW_PACK, PackKind.AGENT: ShapingInputKind.AGENT_PACK, PackKind.CATALOGUE: ShapingInputKind.CATALOGUE}\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  attributes root, logger\n    def pack_input(self, pin: PackPin) -> Optional[ShapingInput]  the pin's name, version and hash under its mapped kind; None for a kind not in PACK_KINDS (language, rule)\n    def file_input(self, kind: ShapingInputKind, path: Path) -> ShapingInput  path written as POSIX relative to root when inside it, else the absolute POSIX path; hash \"sha256:\" + the hex SHA-256 of the file's bytes, or None when the file cannot be read (logged at WARNING, never raised); the content is never stored or logged\n    def build(self, pins: Sequence[PackPin], overrides: Sequence[Path], variants: Sequence[Path], output: Optional[AgentOutput] = None, company_source: Optional[str] = None, company_version: Optional[str] = None) -> StepShaping\n      inputs: the pack inputs in pin order (None skipped), then one OVERRIDE file input per override, then one PERSONAL_VARIANT file input per variant; tool_calls and refusals copied from output, None when output is None\nModule hscaffold.engine.orchestrator.run.journal.journal\n  class JournalRecorder; unchanged but:\n    def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str] = None, shaping: Optional[StepShaping] = None) -> RunJournal  records shaping on the ended task; raises as today (SEJournalMissing, SEJournalUnknownTask, SEJournalTaskIntegrated, SEJournalTransitionRefused, SEJournalUnreadable, SEJournalUnwritable)\n    task_integrated(task_id) keeps the task's shaping; adopt_plan(own_files, tasks) keeps the shaping of every task it keeps; task_started(task_id, tool) starts the task with shaping None\n    _build_task(..., definition=None, shaping: Optional[StepShaping] = None)\n    A state.json with no \"shaping\" key parses with every task's shaping None, and to_json of it is unchanged (exclude_none).\nModels used: PackPin (hscaffold.model.extension.registry.source.pin.pin: kind, name, source, version, engine, signature, hash, previous); PackKind (hscaffold.model.extension.registry.source.enums: AGENT, CATALOGUE, LANGUAGE, RULE, WORKFLOW); ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums: AGENT_PACK, CATALOGUE, OVERRIDE, PERSONAL_VARIANT, WORKFLOW_PACK); ShapingInput (hscaffold.model.engine.orchestrator.run.shaping.input.input: kind, name, version, hash, path, property key); StepShaping (hscaffold.model.engine.orchestrator.run.shaping.shaping: inputs, company_source, company_version, tool_calls, refusals, inputs_of(kind), telemetry()); AgentOutput (hscaffold.model.extension.adapter.ai.run.output.output: text, result, tokens, tool_calls, refusals); HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal: hook, tool); JournalTask.shaping: Optional[StepShaping] = None; RunJournal.task(task_id) -> Optional[JournalTask].",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/journal -n 2` and `uv run pytest tests/module/ticket/run -n 2` pass; `uv run pytest tests/convention -n 2` passes; `uv run ruff check` and `uv run mypy` on src/hscaffold/engine/orchestrator/run/journal are clean.",
    "interface": "Module hscaffold.engine.orchestrator.run.journal.shaping.shaping\n  class StepShapingBuilder\n    PACK_KINDS: ClassVar[Dict[PackKind, ShapingInputKind]] = {PackKind.WORKFLOW: ShapingInputKind.WORKFLOW_PACK, PackKind.AGENT: ShapingInputKind.AGENT_PACK, PackKind.CATALOGUE: ShapingInputKind.CATALOGUE}\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  attributes root, logger\n    def pack_input(self, pin: PackPin) -> Optional[ShapingInput]  the pin's name, version and hash under its mapped kind; None for a kind not in PACK_KINDS (language, rule)\n    def file_input(self, kind: ShapingInputKind, path: Path) -> ShapingInput  path written as POSIX relative to root when inside it, else the absolute POSIX path; hash \"sha256:\" + the hex SHA-256 of the file's bytes, or None when the file cannot be read (logged at WARNING, never raised); the content is never stored or logged\n    def build(self, pins: Sequence[PackPin], overrides: Sequence[Path], variants: Sequence[Path], output: Optional[AgentOutput] = None, company_source: Optional[str] = None, company_version: Optional[str] = None) -> StepShaping\n      inputs: the pack inputs in pin order (None skipped), then one OVERRIDE file input per override, then one PERSONAL_VARIANT file input per variant; tool_calls and refusals copied from output, None when output is None\nModule hscaffold.engine.orchestrator.run.journal.journal\n  class JournalRecorder; unchanged but:\n    def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str] = None, shaping: Optional[StepShaping] = None) -> RunJournal  records shaping on the ended task; raises as today (SEJournalMissing, SEJournalUnknownTask, SEJournalTaskIntegrated, SEJournalTransitionRefused, SEJournalUnreadable, SEJournalUnwritable)\n    task_integrated(task_id) keeps the task's shaping; adopt_plan(own_files, tasks) keeps the shaping of every task it keeps; task_started(task_id, tool) starts the task with shaping None\n    _build_task(..., definition=None, shaping: Optional[StepShaping] = None)\n    A state.json with no \"shaping\" key parses with every task's shaping None, and to_json of it is unchanged (exclude_none).\nModels used: PackPin (hscaffold.model.extension.registry.source.pin.pin: kind, name, source, version, engine, signature, hash, previous); PackKind (hscaffold.model.extension.registry.source.enums: AGENT, CATALOGUE, LANGUAGE, RULE, WORKFLOW); ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums: AGENT_PACK, CATALOGUE, OVERRIDE, PERSONAL_VARIANT, WORKFLOW_PACK); ShapingInput (hscaffold.model.engine.orchestrator.run.shaping.input.input: kind, name, version, hash, path, property key); StepShaping (hscaffold.model.engine.orchestrator.run.shaping.shaping: inputs, company_source, company_version, tool_calls, refusals, inputs_of(kind), telemetry()); AgentOutput (hscaffold.model.extension.adapter.ai.run.output.output: text, result, tokens, tool_calls, refusals); HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal: hook, tool); JournalTask.shaping: Optional[StepShaping] = None; RunJournal.task(task_id) -> Optional[JournalTask].",
    "wave": 5
  },
  {
    "id": "K16",
    "title": "The variant comparison section of the efficiency report",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K12",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/rule/efficiency/report/variant/__init__.py",
      "src/hscaffold/module/rule/efficiency/report/variant/variant.py",
      "tests/module/rule/efficiency/epic/writing/test_writing.py"
    ],
    "brief": "Implement criterion 4 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md), and make the stand-in run of criterion 7 pass. The efficiency report of UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md) groups the steps by any input of criterion 1 and compares the groups on time, tokens, cost, rework and review findings, one input changing at a time. Missing figures are written `not known` (E-F7-03, docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md). Every figure comes from the collected facts. The budget is NFR-PERF-08 (docs/specs/05-non-functional/performance.md): stay linear in the number of steps.\n\n- Create `VariantComparison` exactly as the interface says, in the module layer (it imports `model` only).\n- Follow AGENT.md:\n  - the logger stored by the class, lazy log arguments, DEBUG for decisions and INFO for what was done;\n  - **no report text logged**, only counts;\n  - Google docstrings;\n  - `match`/`case` on the enum where it branches;\n  - constants as `ClassVar`s.\n- Do not change `report.py` or `collect.py`.\n- Make the tests of K08 pass: `tests/module/rule/efficiency/report/variant`, including the stand-in run.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.efficiency.report.variant.variant\n  class VariantComparison\n    NOT_KNOWN: ClassVar[str] = \"not known\"\n    NONE: ClassVar[str] = \"none\"\n    HEADING: ClassVar[str] = \"## Variants\"\n    HEADER: ClassVar[str] = \"| Input | Value | Other inputs | Steps | Time (s) | Tokens | Cost | Rework | Findings |\"\n    SEPARATOR: ClassVar[str] = \"| --- | --- | --- | --- | --- | --- | --- | --- | --- |\"\n    EMPTY: ClassVar[str] = \"No variant to compare: no input changed alone.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def value_of(self, step: StepFigures, kind: ShapingInputKind) -> str  NOT_KNOWN when step.shaping is None; NONE when it has no input of kind; else the ShapingInput.key of its inputs of kind, sorted, joined by \", \"\n    def context_of(self, step: StepFigures, kind: ShapingInputKind) -> str  NOT_KNOWN when step.shaping is None; else the sorted keys of every input of another kind, plus f\"company {company_version}\" when company_version is set, joined by \", \", or NONE when there is none\n    def groups(self, steps: Sequence[StepFigures], kind: ShapingInputKind) -> List[VariantGroup]  the steps grouped by (context_of, value_of); a context is kept only when it holds at least two distinct values (one input changing at a time); each figure (time_s, tokens, cost, rework, findings) is the sum over the group's steps that know it, None when none does; sorted by context, then value\n    def section(self, groups: Sequence[VariantGroup]) -> str  HEADING, \"\", HEADER, SEPARATOR, then one row per group \"| {kind.value} | {value} | {context} | {steps} | {time_s} | {tokens} | {cost} | {rework} | {findings} |\" with None written NOT_KNOWN and cost written str(cost); with no group HEADING, \"\", EMPTY; lines joined by \"\\n\", ending with one \"\\n\"\n  No exception raised.\nModels: StepFigures (hscaffold.model.module.rule.efficiency.step.step: ticket: str, task: str, shaping: Optional[StepShaping] = None, time_s, tokens, rework, findings: Optional[int] = None, cost: Optional[float] = None); VariantGroup (hscaffold.model.module.rule.efficiency.variant.variant: kind: ShapingInputKind, value: str, context: str, steps: int >= 1, time_s, tokens, rework, findings: Optional[int] = None, cost: Optional[float] = None); ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums: AGENT_PACK \"agent-pack\", CATALOGUE \"catalogue\", OVERRIDE \"override\", PERSONAL_VARIANT \"personal-variant\", WORKFLOW_PACK \"workflow-pack\"); ShapingInput (hscaffold.model.engine.orchestrator.run.shaping.input.input: kind, name, version, hash, path: Optional[str]; property key: f\"{name}@{version or 'not known'} {hash or 'not known'}\" for packs and catalogue, f\"{path or 'not known'} {hash or 'not known'}\" for override and personal variant); StepShaping (hscaffold.model.engine.orchestrator.run.shaping.shaping: inputs: List[ShapingInput] = [], company_source, company_version: Optional[str] = None, tool_calls: Optional[Dict[str, int]] = None, refusals: Optional[List[HookRefusal]] = None; inputs_of(kind) -> List[ShapingInput]; telemetry() -> StepShaping with every path and the company source None).\nFor the stand-in run: StepShapingBuilder(root: Path, logger=None) of hscaffold.engine.orchestrator.run.journal.shaping.shaping, with build(pins: Sequence[PackPin], overrides: Sequence[Path], variants: Sequence[Path], output: Optional[AgentOutput] = None, company_source: Optional[str] = None, company_version: Optional[str] = None) -> StepShaping (inputs: packs, then overrides, then variants; paths POSIX relative to root; hash sha256 of the bytes); JournalRecorder(git_dir: Path, ticket: str) of hscaffold.engine.orchestrator.run.journal.journal, with begin(own_files, tasks) -> RunJournal, task_started(task_id, tool=None), task_ended(task_id, state: JournalTaskState, handoff: Optional[str] = None, shaping: Optional[StepShaping] = None) -> RunJournal, journal() -> Optional[RunJournal]; RunJournal.task(task_id) -> Optional[JournalTask] with JournalTask.shaping: Optional[StepShaping]; AgentOutputReader[PayloadT] of hscaffold.extension.adapter.ai.output with the overridable hooks _tool_calls(payload) -> Optional[Dict[str, int]] and _refusals(payload) -> Optional[List[HookRefusal]], and read(stdout, stderr, exit_code) -> AgentOutput; HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal: hook: str, tool: AgentTool); PackPin (hscaffold.model.extension.registry.source.pin.pin: kind: PackKind, name, source, version, engine, signature, hash); EfficiencyReportFile(root: Path) of hscaffold.module.rule.efficiency.report.report with write(phase: str, text: str) -> Path and read(phase) -> str.",
    "done_when": "`uv run pytest tests/module/rule/efficiency -n 2` passes; `uv run pytest tests/convention -n 2` passes; `uv run ruff check` and `uv run mypy` on src/hscaffold/module/rule/efficiency/report are clean.",
    "interface": "Module hscaffold.module.rule.efficiency.report.variant.variant\n  class VariantComparison\n    NOT_KNOWN: ClassVar[str] = \"not known\"\n    NONE: ClassVar[str] = \"none\"\n    HEADING: ClassVar[str] = \"## Variants\"\n    HEADER: ClassVar[str] = \"| Input | Value | Other inputs | Steps | Time (s) | Tokens | Cost | Rework | Findings |\"\n    SEPARATOR: ClassVar[str] = \"| --- | --- | --- | --- | --- | --- | --- | --- | --- |\"\n    EMPTY: ClassVar[str] = \"No variant to compare: no input changed alone.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def value_of(self, step: StepFigures, kind: ShapingInputKind) -> str  NOT_KNOWN when step.shaping is None; NONE when it has no input of kind; else the ShapingInput.key of its inputs of kind, sorted, joined by \", \"\n    def context_of(self, step: StepFigures, kind: ShapingInputKind) -> str  NOT_KNOWN when step.shaping is None; else the sorted keys of every input of another kind, plus f\"company {company_version}\" when company_version is set, joined by \", \", or NONE when there is none\n    def groups(self, steps: Sequence[StepFigures], kind: ShapingInputKind) -> List[VariantGroup]  the steps grouped by (context_of, value_of); a context is kept only when it holds at least two distinct values (one input changing at a time); each figure (time_s, tokens, cost, rework, findings) is the sum over the group's steps that know it, None when none does; sorted by context, then value\n    def section(self, groups: Sequence[VariantGroup]) -> str  HEADING, \"\", HEADER, SEPARATOR, then one row per group \"| {kind.value} | {value} | {context} | {steps} | {time_s} | {tokens} | {cost} | {rework} | {findings} |\" with None written NOT_KNOWN and cost written str(cost); with no group HEADING, \"\", EMPTY; lines joined by \"\\n\", ending with one \"\\n\"\n  No exception raised.\nModels: StepFigures (hscaffold.model.module.rule.efficiency.step.step: ticket: str, task: str, shaping: Optional[StepShaping] = None, time_s, tokens, rework, findings: Optional[int] = None, cost: Optional[float] = None); VariantGroup (hscaffold.model.module.rule.efficiency.variant.variant: kind: ShapingInputKind, value: str, context: str, steps: int >= 1, time_s, tokens, rework, findings: Optional[int] = None, cost: Optional[float] = None); ShapingInputKind (hscaffold.model.engine.orchestrator.run.shaping.enums: AGENT_PACK \"agent-pack\", CATALOGUE \"catalogue\", OVERRIDE \"override\", PERSONAL_VARIANT \"personal-variant\", WORKFLOW_PACK \"workflow-pack\"); ShapingInput (hscaffold.model.engine.orchestrator.run.shaping.input.input: kind, name, version, hash, path: Optional[str]; property key: f\"{name}@{version or 'not known'} {hash or 'not known'}\" for packs and catalogue, f\"{path or 'not known'} {hash or 'not known'}\" for override and personal variant); StepShaping (hscaffold.model.engine.orchestrator.run.shaping.shaping: inputs: List[ShapingInput] = [], company_source, company_version: Optional[str] = None, tool_calls: Optional[Dict[str, int]] = None, refusals: Optional[List[HookRefusal]] = None; inputs_of(kind) -> List[ShapingInput]; telemetry() -> StepShaping with every path and the company source None).\nFor the stand-in run: StepShapingBuilder(root: Path, logger=None) of hscaffold.engine.orchestrator.run.journal.shaping.shaping, with build(pins: Sequence[PackPin], overrides: Sequence[Path], variants: Sequence[Path], output: Optional[AgentOutput] = None, company_source: Optional[str] = None, company_version: Optional[str] = None) -> StepShaping (inputs: packs, then overrides, then variants; paths POSIX relative to root; hash sha256 of the bytes); JournalRecorder(git_dir: Path, ticket: str) of hscaffold.engine.orchestrator.run.journal.journal, with begin(own_files, tasks) -> RunJournal, task_started(task_id, tool=None), task_ended(task_id, state: JournalTaskState, handoff: Optional[str] = None, shaping: Optional[StepShaping] = None) -> RunJournal, journal() -> Optional[RunJournal]; RunJournal.task(task_id) -> Optional[JournalTask] with JournalTask.shaping: Optional[StepShaping]; AgentOutputReader[PayloadT] of hscaffold.extension.adapter.ai.output with the overridable hooks _tool_calls(payload) -> Optional[Dict[str, int]] and _refusals(payload) -> Optional[List[HookRefusal]], and read(stdout, stderr, exit_code) -> AgentOutput; HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal: hook: str, tool: AgentTool); PackPin (hscaffold.model.extension.registry.source.pin.pin: kind: PackKind, name, source, version, engine, signature, hash); EfficiencyReportFile(root: Path) of hscaffold.module.rule.efficiency.report.report with write(phase: str, text: str) -> Path and read(phase) -> str.",
    "wave": 6
  },
  {
    "id": "K17",
    "title": "READMEs of the orchestrator engine and of the run journal model",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/README.md",
      "src/hscaffold/model/engine/orchestrator/run/journal/README.md"
    ],
    "brief": "Update two READMEs for the code this ticket changes (TKT-29, the `readme` skill in `.claude/skills/readme/`). Apply REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md), REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md) and E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md).\n\n- `src/hscaffold/engine/orchestrator/README.md` explains:\n  - how `StepShapingBuilder` (`run/journal/shaping/`) turns pack pins, override files, personal variants and a run's output into a step's record, as names, versions and hashes, never content;\n  - how `JournalRecorder.task_ended` stores it and keeps it through integration;\n  - that `AgentRunRequestBuilder` ends the instructions with the turn limit and the time limit.\n  - Add them to its Mermaid diagram.\n- `src/hscaffold/model/engine/orchestrator/run/journal/README.md` explains the new optional `shaping` key of a journal task, and that an old journal reads with it `not known` (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). It names the shaping models of `model/engine/orchestrator/run/shaping/` and their telemetry form.\n- Both READMEs are held by T9.54: this ticket runs after it, so build on the text as T9.54 left it, and keep every section it wrote.\n- Draw no graph and touch no `.graphify/` folder.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/run/journal` print nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K18",
    "title": "READMEs of the rule module and of the rule models",
    "agent": "doc-writer",
    "depends_on": [
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/model/module/rule/README.md"
    ],
    "brief": "Update two READMEs for the efficiency report's comparison of variants (TKT-29, the `readme` skill in `.claude/skills/readme/`). Apply criterion 4 of REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md), UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md) and E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md).\n\n- `src/hscaffold/module/rule/README.md` explains how `VariantComparison` (`efficiency/report/variant/`) works:\n  - it groups the steps by one kind of input (workflow pack, agent pack, catalogue, override, personal variant);\n  - it keeps only the groups where that input alone changes;\n  - it sums time, tokens, cost, rework and findings, writing `not known` for what no step knows;\n  - it writes the `## Variants` section.\n  - Add it to the Mermaid diagram.\n- `src/hscaffold/model/module/rule/README.md` describes `StepFigures` and `VariantGroup` (`efficiency/step/`, `efficiency/variant/`) and their place in the report.\n- Keep every existing section. Draw no graph and touch no `.graphify/` folder.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` print nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
