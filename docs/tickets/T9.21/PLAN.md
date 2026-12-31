# 🎫 T9.21: Adoption and QA agent calls on the one-shot call

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)
- [📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)
- [📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)
- [📏 BR-F2-06: The inference agent only reads the code](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md)
- [📏 BR-F5-10: Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [🔌 I-T06-01: Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

I planned T9.21 as 18 tasks. The five agent classes (DrawingAgent, ConventionInference, PersonaAgent, ScenarioCompilerAgent, TriageAgent) move onto the one-shot call that T9.19 delivered (OneShotAgentFactory). Each class keeps only its brief, its answer model, and AsyncCallGuard decorators that turn the call's errors into its own exceptions with today's messages and exit codes. Every TIER, AgentTier, AgentTool, AgentRequest and AgentRun goes, and so do the hand-written retry loops and the before-and-after project snapshots, because the call's write check now does that job.

**Waves**
- **Wave 1 (K01-K08):** eight test-writers, the limit. Three write the tests of three new answer models (DrawingAnswer, InferenceAnswer, PersonaAnswer). Five rewrite the tests of the five classes, plus the caller tests that build them, so they run a stand-in through AgentRouting with the throttle, credit and journal kept under tmp_path.
- **Wave 2 (K09-K11, K15, K16):** the three models; ScenarioCompilerAgent and TriageAgent need no new model, so they also start here.
- **Wave 3 (K12-K14):**
  - DrawingAgent, with the two call sites in drawing.py.
  - ConventionInference, its answer reader and three new inference errors. The InferenceRequest package and the two errors nothing raises any more are removed.
  - PersonaAgent, with PersonaFlow.
- **Wave 4 (K17, K18):** the READMEs of src/hscaffold/module/adoption, src/hscaffold/model/module/adoption, src/hscaffold/module/qa and src/hscaffold/model/module/qa.

**Files and locks**
- No task touches a file held by T9.30 or T9.41.
- No task touches src/hscaffold/conf/app.yaml or the engine's OneShotAgent, so the ticket does not wait for T9.30.
- No file is added to tests/module/adoption/inference/inference, which already has 5 files.

**Not acted on**
- The relayed message (claim and plan the seven tickets with no prerequisites, and auto-approve the plans) was addressed to the coordinator, not to this planning step. I changed nothing for it and approved no plan.
- The note about weekly consumption was also not addressed to me.

## 🧐 Assumptions

- REQ-T06-20, REQ-T06-21 and REQ-T06-23 are "proposed, waiting for the owner's confirmation of its (Proposed) items": their names, keys, paths and defaults marked (Proposed) are taken as written.
- The roadmap row's areas list the five class folders and their tests only: a change that a class needs in its callers, its factory, its models or `src/hscaffold/conf/app.yaml` (a retry entry of its kind) is the smallest one possible, and the plan names it.
- The specifications do not say how many attempts each class makes once its own loop goes, when today's differs from the default of two: the kind's policy keeps today's behaviour, as REQ-T06-20 criterion 6 asks of messages and exit codes.
- Moving the `FileDigest` model, which the engine imports from the models of adoption, is in no roadmap row: it is left where it is.
- Retry policy: OneShotAgent reads only `agent.default` (two attempts), and choosing `agent.<kind>` (REQ-T06-21 criterion 3) would mean changing the engine and app.yaml. The READMEs of those folders, src/hscaffold/engine/orchestrator/README.md and src/hscaffold/conf/README.md, are held by T9.30, so this plan changes neither. The drawing and the scenario compiler, which never retried, now get the default second attempt after an unreadable answer, a refused answer or a run that did not finish. Their messages and exit codes are unchanged. TICKET.md's assumption 3 prefers per-kind policies: the reviewer should confirm this choice or ask for a follow-up once T9.30 merges.
- Callers changed, the smallest changes TICKET.md's assumption 2 allows: drawing.py (how the agent is built and the two draw calls) and persona/flow.py (_draw). Each routes its own test stand-in adapter to the kind's tool through AgentRouting, so DrawingRun and PersonaFlow keep their constructors. ScenarioRun, VerdictRun, TriageStep and the inference step keep their code; step.py only has its Raises docstring updated.
- Adoption has no harness.yaml yet, so ConventionInference builds the smallest valid HarnessConfig listing the tool InferenceToolChoice chose, and routes the call to that adapter. The tool choice of UC-F2-05 is kept.
- Timeouts: the call takes each kind's timeout from the `agent-kinds` catalogue (1800 s for all five kinds). `InferenceConfig.timeout_s` therefore no longer sets the inference's run timeout, because OneShotAgent offers no per-call timeout. The reviewer should confirm.
- Answer models use extra="forbid" (AGENT.md), so a structured result with keys other than the answer's (and `status`, which the call removes) is refused and retried. Today the drawing and the inference ignored extra keys.
- The persona agent now asks for a structured result instead of a YAML mapping in its text, because the call validates only structured results (REQ-T06-20 criterion 3). Persona and triage lose their retry prompt that quoted the refusal: the call retries with the same brief (D59: the classes keep only their brief).
- A triage answer for another candidate, or one citing an unknown specification ID, is checked after the call and refused without a retry. The call cannot pass the validation context, so this check stays outside it.
- The read-only write check is now the call's (REQ-T06-23 criterion 8). For the inference, SEAgentWriteRefused passes unchanged with the call's message. For the drawing, it is mapped to SEDrawingWriteRefusedError with the call's cause and today's action. SEInferenceFolderChangedError and SEInferenceToolRefusedError are removed, together with InferenceRequest, because nothing raises them any more.
- The personas' exported folder is outside the project, so it is the call's project: a read-only call there keeps the digest check of REQ-T06-23 criterion 6, with its WARNING. The flow passes CallJournal(project root), so the call's line still reaches the project journal.
- ScenarioCompilerAgent and TriageAgent get an optional `project` parameter: when it is omitted, the call's project is their folder. Their callers do not know the project root, so they are left unchanged.
- FileDigest stays in the adoption models, as TICKET.md's assumption 4 says.
- Container READMEs (src/hscaffold/module/README.md, src/hscaffold/model/README.md, the second held by T9.41) are left to the run, as the planning rules say.
- The relayed user message (claim and plan seven tickets, and auto-approve the plans) and the background note about weekly consumption were addressed to the coordinator, not to this planner (TKT-19). Nothing in this plan acts on them, and no plan is approved here.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10), [K11](#k11), [K15](#k15), [K16](#k16) | 5 of 5 |
| 3 | [K12](#k12), [K13](#k13), [K14](#k14) | 3 of 3 |
| 4 | [K17](#k17), [K18](#k18) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the DrawingAnswer model | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the InferenceAnswer model | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the PersonaAnswer model | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of DrawingAgent on the one-shot call | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of ConventionInference on the one-shot call | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of PersonaAgent on the one-shot call | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests of ScenarioCompilerAgent on the one-shot call | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K08](#k08) Tests of TriageAgent on the one-shot call | 🧪 test-writer | none | [K16](#k16) |
| 2 | [K09](#k09) The DrawingAnswer model | 🐍 implementer | [K01](#k01) | [K12](#k12), [K17](#k17) |
| 2 | [K10](#k10) The InferenceAnswer model | 🐍 implementer | [K02](#k02) | [K13](#k13), [K17](#k17) |
| 2 | [K11](#k11) The PersonaAnswer model | 🐍 implementer | [K03](#k03) | [K14](#k14), [K18](#k18) |
| 2 | [K15](#k15) ScenarioCompilerAgent on the one-shot call | 🐍 implementer | [K07](#k07) | [K18](#k18) |
| 2 | [K16](#k16) TriageAgent on the one-shot call | 🐍 implementer | [K08](#k08) | [K18](#k18) |
| 3 | [K12](#k12) DrawingAgent on the one-shot call | 🐍 implementer | [K04](#k04), [K09](#k09) | [K17](#k17) |
| 3 | [K13](#k13) ConventionInference on the one-shot call | 🐍 implementer | [K05](#k05), [K10](#k10) | [K17](#k17) |
| 3 | [K14](#k14) PersonaAgent on the one-shot call | 🐍 implementer | [K06](#k06), [K11](#k11) | [K18](#k18) |
| 4 | [K17](#k17) READMEs of the adoption module and its models | 📝 doc-writer | [K09](#k09), [K10](#k10), [K12](#k12), [K13](#k13) | none |
| 4 | [K18](#k18) READMEs of the QA module and its models | 📝 doc-writer | [K11](#k11), [K14](#k14), [K15](#k15), [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the DrawingAnswer model"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the InferenceAnswer model"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the PersonaAnswer model"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of DrawingAgent on the one-shot call"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of ConventionInference on the one-shot call"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of PersonaAgent on the one-shot call"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of ScenarioCompilerAgent on the one-shot call"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of TriageAgent on the one-shot call"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The DrawingAnswer model"]:::implementer
    K10["K10 · 🐍 implementer<br/>The InferenceAnswer model"]:::implementer
    K11["K11 · 🐍 implementer<br/>The PersonaAnswer model"]:::implementer
    K15["K15 · 🐍 implementer<br/>ScenarioCompilerAgent on the one-shot call"]:::implementer
    K16["K16 · 🐍 implementer<br/>TriageAgent on the one-shot call"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K12["K12 · 🐍 implementer<br/>DrawingAgent on the one-shot call"]:::implementer
    K13["K13 · 🐍 implementer<br/>ConventionInference on the one-shot call"]:::implementer
    K14["K14 · 🐍 implementer<br/>PersonaAgent on the one-shot call"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>READMEs of the adoption module and its models"]:::doc_writer
    K18["K18 · 📝 doc-writer<br/>READMEs of the QA module and its models"]:::doc_writer
  end
  K01 --> K09
  K02 --> K10
  K03 --> K11
  K07 --> K15
  K08 --> K16
  K04 --> K12
  K09 --> K12
  K05 --> K13
  K10 --> K13
  K06 --> K14
  K11 --> K14
  K09 --> K17
  K10 --> K17
  K12 --> K17
  K13 --> K17
  K11 --> K18
  K14 --> K18
  K15 --> K18
  K16 --> K18
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the DrawingAnswer model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/adoption/screen/answer/test_answer.py`

**Done when:** `uv run ruff check tests/model/module/adoption/screen/answer/test_answer.py` passes, and `uv run pytest tests/model/module/adoption/screen/answer -n 2` fails only because `hscaffold.model.module.adoption.screen.answer` does not exist yet.

**Brief:**

Write the tests of the new answer model of the screen drawing, the structured answer that the one-shot call validates for the `screen-drawer` kind (REQ-T06-20 criteria 3 and 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md). Write one `TestDrawingAnswer` class with the six model tests of AGENT.md: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. `page` is required, so `test_defaults` and `test_none_becomes_the_default` check that a missing page raises `pydantic.ValidationError` and that `None` raises `SEDrawingAnswerInvalidPage`. Use `pytest.mark.parametrize` for the bad values: a bool, an int, an empty string and a blank string. Check that a page with surrounding spaces is stripped. Assert the specific exceptions, imported from the `exception` package. Do not write the model itself. Place the file as docs/specs/03-technical/repository-layout.md says. Follow the Tests section of AGENT.md: no `__init__.py`, and test names written as sentences.

Interface (the tests and the code meet on it): Module hscaffold.model.module.adoption.screen.answer.answer (src/hscaffold/model/module/adoption/screen/answer/answer.py): class DrawingAnswer(pydantic.BaseModel), model_config = ConfigDict(extra="forbid", frozen=True). Field page: str = Field(description="The specification page the agent drew, stripped."), required and with no default (its key is DrawingBrief.ANSWER_KEY, "page"). Validator @field_validator("page", mode="before") def validate_page(cls, value: JsonValue) -> str: returns the stripped string, and raises SEDrawingAnswerInvalidPage for None, a bool, a value that is not a string, or a blank string. A missing page raises pydantic.ValidationError. Package hscaffold.model.module.adoption.screen.answer.exception (src/hscaffold/model/module/adoption/screen/answer/exception/__init__.py) re-exports, in a sorted __all__, SEDrawingAnswerInvalidPage and SEInvalidDrawingAnswerException. Both are defined in src/hscaffold/model/module/adoption/screen/answer/exception/drawing_answer_exceptions.py: class SEInvalidDrawingAnswerException(hscaffold.core.exception.SEInvalidModelException) first, docstring "Exception raised when an invalid DrawingAnswer is provided.", then class SEDrawingAnswerInvalidPage(SEInvalidDrawingAnswerException), docstring "Exception raised when an invalid ``page`` is provided.". src/hscaffold/model/module/adoption/screen/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.

### <a id="k02"></a>K02: Tests of the InferenceAnswer model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/module/adoption/inference/answer/test_answer.py`

**Done when:** `uv run ruff check tests/model/module/adoption/inference/answer/test_answer.py` passes, and `uv run pytest tests/model/module/adoption/inference/answer -n 2` fails only because `hscaffold.model.module.adoption.inference.answer` does not exist yet.

**Brief:**

Write the tests of the new answer model of the convention inference, the structured answer that the one-shot call validates for the `convention-analyst` kind (REQ-T06-20 criteria 3 and 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md). Write one `TestInferenceAnswer` class with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). `conventions` is required: a missing value raises `pydantic.ValidationError`, and `None` raises `SEInferenceAnswerInvalidConventions`. Check that a list is kept item for item, even items that are not mappings, because the reader drops invalid items one by one as today. Check that an empty list is accepted and a tuple becomes a list. Parametrize the refused values: a bool, a string, a mapping and an int. Do not write the model. Follow the Tests section of AGENT.md.

Interface (the tests and the code meet on it): Module hscaffold.model.module.adoption.inference.answer.answer (src/hscaffold/model/module/adoption/inference/answer/answer.py): class InferenceAnswer(pydantic.BaseModel), model_config = ConfigDict(extra="forbid", frozen=True). Field conventions: List[JsonValue] = Field(description="The conventions the agent inferred, each item read one by one by InferenceAnswerReader."), required and with no default (its key is "conventions", today's InferenceAnswerReader.ANSWER_KEY). Validator @field_validator("conventions", mode="before") def validate_conventions(cls, value: JsonValue) -> List[JsonValue]: returns a list or a tuple as a list with its items untouched (an empty list is allowed), and raises SEInferenceAnswerInvalidConventions for None, a bool, a string, a mapping or any other value that is not a list. A missing value raises pydantic.ValidationError. Package hscaffold.model.module.adoption.inference.answer.exception (src/hscaffold/model/module/adoption/inference/answer/exception/__init__.py) re-exports, in a sorted __all__, SEInferenceAnswerInvalidConventions and SEInvalidInferenceAnswerException. Both are defined in src/hscaffold/model/module/adoption/inference/answer/exception/inference_answer_exceptions.py: class SEInvalidInferenceAnswerException(hscaffold.core.exception.SEInvalidModelException) first, then class SEInferenceAnswerInvalidConventions(SEInvalidInferenceAnswerException). src/hscaffold/model/module/adoption/inference/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.

### <a id="k03"></a>K03: Tests of the PersonaAnswer model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/model/module/qa/persona/answer/test_answer.py`

**Done when:** `uv run ruff check tests/model/module/qa/persona/answer/test_answer.py` passes, and `uv run pytest tests/model/module/qa/persona/answer -n 2` fails only because `hscaffold.model.module.qa.persona.answer` does not exist yet.

**Brief:**

Write the tests of the new answer model of the persona agent, the structured answer that the one-shot call validates for the `persona-writer` kind (REQ-T06-20 criteria 3 and 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; REQ-T06-21: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md). Write one `TestPersonaAnswer` class with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`).
- `personas` is required.
- `denied` defaults to an empty list, `None` becomes the default, and its paths are stripped with blank ones dropped.
- Parametrize the refused values of each field, asserting `SEPersonaAnswerInvalidPersonas` or `SEPersonaAnswerInvalidDenied`. For `personas`: None, a bool, a string, a mapping, and a list holding a string. For `denied`: a bool, a string, a mapping, and a list holding an int.

Do not write the model. Follow the Tests section of AGENT.md.

Interface (the tests and the code meet on it): Module hscaffold.model.module.qa.persona.answer.answer (src/hscaffold/model/module/qa/persona/answer/answer.py): class PersonaAnswer(pydantic.BaseModel), model_config = ConfigDict(extra="forbid", frozen=True). Field personas: List[Dict[str, JsonValue]] = Field(description="The persona records the agent drew, validated later by PersonaRoster."), required and with no default. Validator @field_validator("personas", mode="before") def validate_personas(cls, value: JsonValue) -> JsonValue: accepts a list or a tuple whose every item is a mapping, returned as a list, and raises SEPersonaAnswerInvalidPersonas for None, a bool, a string, a mapping, or a list holding an item that is not a mapping. Field denied: List[str] = Field(default=[], description="The paths of every read that was refused."). Validator @field_validator("denied", mode="before") def validate_denied(cls, value: JsonValue) -> List[str]: turns None into [], strips each string and drops the blank ones, and raises SEPersonaAnswerInvalidDenied for a bool, a string, a mapping, or a list holding an item that is not a string. A missing personas raises pydantic.ValidationError. Package hscaffold.model.module.qa.persona.answer.exception (src/hscaffold/model/module/qa/persona/answer/exception/__init__.py) re-exports, in a sorted __all__, SEInvalidPersonaAnswerException, SEPersonaAnswerInvalidDenied and SEPersonaAnswerInvalidPersonas. All three are defined in src/hscaffold/model/module/qa/persona/answer/exception/persona_answer_exceptions.py: class SEInvalidPersonaAnswerException(hscaffold.core.exception.SEInvalidModelException) first, then class SEPersonaAnswerInvalidDenied(SEInvalidPersonaAnswerException) and class SEPersonaAnswerInvalidPersonas(SEInvalidPersonaAnswerException). src/hscaffold/model/module/qa/persona/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.

### <a id="k04"></a>K04: Tests of DrawingAgent on the one-shot call

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/screen/spec/agent/test_agent.py`
- `tests/module/adoption/screen/spec/agent/stand_in_tool.py`
- `tests/module/adoption/screen/spec/drawing/stand_in_tool.py`
- `tests/module/adoption/screen/spec/drawing/drawing/conftest.py`
- `tests/module/adoption/screen/spec/drawing/drawing/helpers.py`
- `tests/module/adoption/screen/spec/drawing/drawing/test_refusal.py`

**Done when:** `uv run ruff check tests/module/adoption/screen/spec` passes, and `uv run pytest tests/module/adoption/screen/spec/agent -n 2` fails only on the interface below not being built yet (the new `draw(config, task_id, brief)` signature, the `routing` parameter, `KIND`).

**Brief:**

Rewrite the tests of `DrawingAgent` for the one-shot call (REQ-T06-20 criteria 2, 3, 4 and 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criterion 7: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criteria 3, 6 and 8: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md; I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md).

**Setup.** Run the stand-in AI tool through the routing, never as an adapter of the class's own: use a HarnessConfig whose ai-tools lists the stand-in's tool, `routing=AgentRouting(config, adapters={<tool>: stand_in})`, and keep the throttle, the credit and the journal under tmp_path (`MachineThrottle(None, str(root), credit=credit, folder=tmp_path / "throttle")`, `CreditCheck(CreditPolicy(), folder=tmp_path / "credits")`, `CallJournal(root, home=tmp_path / "home")`).

**Cover:**
- A done run whose structured result holds `page` returns the stripped page, and the request carries the agent kind `screen-drawer`.
- `drawing_tool` returns the routed adapter, or `None` when ai-tools lists no tool.
- A run not done raises `SEDrawingAgentFailedError` with the cause `The agent of <task> did not finish.`
- An answer with no page raises it with `answered no page.`
- An unavailable tool raises it with `failed.`
- A stand-in that writes a project file raises `SEDrawingWriteRefusedError` and leaves the project unchanged.
- The brief and the answer are never in the logs.

Drop the tests of today's `_snapshot`, `IGNORED` and the adapter given to the constructor. Update the drawing-run test helpers and `test_refusal.py` only as far as the routed stand-in needs: `DrawingRun` keeps its own constructor and routes the adapter it is given to the kind. The tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). Follow the Tests section of AGENT.md, and use no `unittest.mock` and no async test (use `asyncio.run`).

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.spec.agent.agent (src/hscaffold/module/adoption/screen/spec/agent/agent.py): class DrawingAgent, with no base class.

**Constants and constructor**
- KIND: ClassVar[AgentKind] = AgentKind.SCREEN_DRAWER (hscaffold.model.extension.adapter.ai.run.enums).
- FAILED_ACTION: ClassVar[str] = "Run the command again, and check the AI tool."
- WRITE_ACTION: ClassVar[str] = "Undo the change, keep the project unchanged during the drawing, and run the command again."
- def __init__(self, root: Path, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. It stores root, routing, throttle, credit, journal and logger.

**Publicly exposed methods**
- def drawing_tool(self, config: HarnessConfig) -> Optional[AiToolAdapter]: returns (self.routing, else AgentRouting(config)).adapter_for(KIND), or None when that raises SERoutingToolMissingError.
- async def draw(self, config: HarnessConfig, task_id: str, brief: str) -> str: makes one call, OneShotAgentFactory(KIND, task_id, brief, DrawingAnswer, config, root, routing=self.routing, throttle=self.throttle, credit=self.credit, journal=self.journal).create(), and awaits execute() under AsyncCallGuard decorators. It returns call.answer.page.

**What draw raises**
- SEDrawingAgentFailedError(f"The agent of {task_id} failed.", FAILED_ACTION) from SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable.
- SEDrawingAgentFailedError(f"The agent of {task_id} did not finish.", FAILED_ACTION) from SEAgentNotDone.
- SEDrawingAgentFailedError(f"The agent of {task_id} answered no page.", FAILED_ACTION) from SEAgentAnswerInvalid.
- SEDrawingWriteRefusedError(&lt;the call's cause>, WRITE_ACTION) from SEAgentWriteRefused.

SEDrawingAgentFailedError and SEDrawingWriteRefusedError come from hscaffold.module.adoption.screen.spec.exception, unchanged. DrawingAnswer comes from hscaffold.model.module.adoption.screen.answer.answer (field page: str, stripped and required).

**Removed:** TIMEOUT_S, IGNORED, the adapter and lookup attributes and parameters, _snapshot and _refuse_writes. The class names no AgentRequest, AgentRun, AgentRunFactory, AgentRunRequestBuilder, AgentTier or AgentTool, and has no try/except of SEAgentRunError.

**Caller:** DrawingRun of hscaffold.module.adoption.screen.spec.drawing.drawing keeps its constructor. It builds DrawingAgent(self.root, routing), where routing is AgentRouting(config, adapters={AgentRouting(config).tool_for(AgentKind.SCREEN_DRAWER): self.adapter}) when self.adapter is given, else AgentRouting(config, lookup=self.lookup). It calls agent.draw(config, task_id, brief) where it called agent.draw(adapter, task_id, brief).

**Engine names used, from T9.19 and never redefined**
- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.
- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing, with tool_for(kind) and adapter_for(kind).
- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.
- MachineThrottle of hscaffold.engine.orchestrator.limit.throttle.throttle, CreditCheck of hscaffold.engine.orchestrator.limit.credit.check and CallJournal of hscaffold.engine.orchestrator.run.journal.call.call.
- SEAgentAnswerInvalid, SEAgentNotDone, SEAgentOutputUnreadable, SEAgentTimeout and SEAgentUnavailable of hscaffold.engine.orchestrator.run.agent.exception.
- SEAgentWriteRefused of hscaffold.engine.orchestrator.worktree.scratch.exception.
- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard: one attempt per guard, since the retries are the call's (agent.default).

### <a id="k05"></a>K05: Tests of ConventionInference on the one-shot call

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/inference/inference/conftest.py`
- `tests/module/adoption/inference/inference/helpers.py`
- `tests/module/adoption/inference/inference/test_merge.py`
- `tests/module/adoption/inference/inference/test_proposal.py`
- `tests/module/adoption/inference/inference/test_refusal.py`
- `tests/module/adoption/inference/inference/test_retry.py`
- `tests/module/adoption/inference/fake/tool.py`
- `tests/module/adoption/inference/answer/test_answer.py`
- `tests/module/adoption/inference/exception/test_inference_errors.py`
- `tests/module/adoption/inference/request/test_request.py`

**Done when:** `uv run ruff check tests/module/adoption/inference` passes, tests/module/adoption/inference/request/test_request.py is deleted, and `uv run pytest tests/module/adoption/inference -n 2` fails only on the interface below not being built yet.

**Brief:**

Rewrite the tests of the convention inference for the one-shot call (REQ-T06-20 criteria 3 to 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criteria 3, 6 and 8: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).

**Folder limit.** tests/module/adoption/inference/inference/ is at 5 of 5 Python files: add no file there, and only change the existing ones.

**Setup.** Keep the throttle, the credit and the journal under tmp_path through the constructor's `throttle`, `credit` and `journal`. Keep the fake tool, or pass the stand-in through `routing`.

**Cover:**
- A structured `conventions` answer gives proposed rules as today.
- An answer the call refuses twice (output unreadable or refused by InferenceAnswer) skips with `skip_reason` `The answer of <tool> was not structured data.`, after the call's two attempts.
- An unavailable tool skips with `<tool> is not available. Install <tool> and sign in.`
- A timeout sets `incomplete` and skips with `The run of <tool> timed out.`
- A run not done skips with `The run of <tool> failed, so its output was discarded.`
- A stand-in that writes a project file raises `SEAgentWriteRefused`, which is the call's check, and the inference no longer records the folder before and after.
- The prompt and the answer are never logged.

Rewrite `test_answer.py` for `InferenceAnswerReader.read(answer: InferenceAnswer)`: it keeps the valid conventions in order and drops the invalid items. Rewrite `test_inference_errors.py` for the errors of the interface: the three new ones, and no `SEInferenceFolderChangedError` or `SEInferenceToolRefusedError`. Delete `tests/module/adoption/inference/request/test_request.py`, because InferenceRequest goes. The tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). Follow the Tests section of AGENT.md, with no mocks and no async tests.

Interface (the tests and the code meet on it): **ConventionInference**
Module hscaffold.module.adoption.inference.inference.inference (src/hscaffold/module/adoption/inference/inference/inference.py): class ConventionInference, with no base class.
- KIND: ClassVar[AgentKind] = AgentKind.CONVENTION_ANALYST.
- TASK_ID: ClassVar[str], the task id today's InferenceRequest gives the run.
- def __init__(self, root: Path, adapter: AiToolAdapter, config: InferenceConfig, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: root, adapter (the tool InferenceToolChoice chose), config, routing, throttle, credit, journal, skip_reason: Optional[str] = None, incomplete: bool = False, logger.
- async def infer(self, scan: Optional[ScanResult], rules: Sequence[ExtractedRule]) -> List[ExtractedRule]:
  - It builds brief = InferenceBrief().build(scan, rules).
  - It makes one call, OneShotAgentFactory(KIND, TASK_ID, brief, InferenceAnswer, harness, root, routing=..., throttle=..., credit=..., journal=...).create(). harness is the smallest valid HarnessConfig whose ai-tools lists adapter.ID. The routing is self.routing, else AgentRouting(harness, adapters={adapter.ID: adapter}).
  - It maps the call's errors with AsyncCallGuard decorators: SEAgentUnavailable to SEInferenceAgentUnavailableError, SEAgentTimeout to SEInferenceTimeoutError, SEAgentNotDone to SEInferenceRunFailedError, and SEAgentOutputUnreadable and SEAgentAnswerInvalid to SEInferenceAnswerUnreadableError.
  - It catches those of its own family to set skip_reason to today's sentence (name = adapter.DISPLAY_NAME): "{name} is not available. Install {name} and sign in."; "The run of {name} timed out." with incomplete = True; "The run of {name} failed, so its output was discarded."; "The answer of {name} was not structured data.". It then returns list(rules).
  - On an answer, it returns InferredRuleMaker(adapter.ID).make(EvidenceCheck(root).keep(InferenceAnswerReader().read(call.answer)), rules).
  - Raises: SEAgentWriteRefused (passed unchanged) when the agent changed the project, and SEScratchUnavailableError or SEScratchFolderOutsideError from the call. It no longer raises SEInferenceFolderChangedError or SEInferenceToolRefusedError.
- **Removed:** RETRIES, _ask, _check_unchanged, and every use of FolderDigest, AgentRequest, AgentRunFactory and AgentStatus.

**InferenceAnswerReader**
Module hscaffold.module.adoption.inference.answer.answer: class InferenceAnswerReader.
- def __init__(self, logger: Optional[Logger] = None) -> None.
- def read(self, answer: InferenceAnswer) -> List[InferredConvention]: returns the items of answer.conventions that InferredConvention.model_validate accepts, in order, and logs each dropped index at WARNING. It raises nothing.
- ANSWER_KEY, ACTION and _answer are removed.

**Errors**
Module hscaffold.module.adoption.inference.exception.inference_errors: class SEInferenceError(SEAdoptionError) first, then SEInferenceAgentUnavailableError, SEInferenceAnswerUnreadableError, SEInferenceRunFailedError and SEInferenceTimeoutError, each a subclass of SEInferenceError with EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and the constructor (cause: str, action: str). SEInferenceFolderChangedError and SEInferenceToolRefusedError are removed. The package hscaffold.module.adoption.inference.exception re-exports the five in a sorted __all__.

**Removed package:** hscaffold.module.adoption.inference.request (InferenceRequest).

**Models used**
- InferenceAnswer of hscaffold.model.module.adoption.inference.answer.answer (conventions: List[JsonValue], required).
- InferenceConfig of hscaffold.model.module.adoption.inference.config.config, InferredConvention of hscaffold.model.module.adoption.inference.convention.convention, ExtractedRule of hscaffold.model.module.adoption.rule.rule and ScanResult of hscaffold.model.module.adoption.scan.result.result.

**Engine names used, from T9.19 and never redefined**
- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.
- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.
- MachineThrottle of hscaffold.engine.orchestrator.limit.throttle.throttle, CreditCheck of hscaffold.engine.orchestrator.limit.credit.check and CallJournal(project, home=None) of hscaffold.engine.orchestrator.run.journal.call.call.
- SEAgentAnswerInvalid, SEAgentNotDone, SEAgentOutputUnreadable, SEAgentTimeout and SEAgentUnavailable of hscaffold.engine.orchestrator.run.agent.exception.
- SEAgentWriteRefused and SEScratchUnavailableError of hscaffold.engine.orchestrator.worktree.scratch.exception.
- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.

### <a id="k06"></a>K06: Tests of PersonaAgent on the one-shot call

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/persona/agent/test_agent.py`
- `tests/module/qa/persona/fake/adapter.py`
- `tests/module/qa/persona/flow/conftest.py`
- `tests/module/qa/persona/flow/helpers.py`
- `tests/module/qa/persona/flow/test_flow.py`
- `tests/module/qa/persona/flow/test_refusal.py`
- `tests/module/qa/persona/flow/test_rerun.py`

**Done when:** `uv run ruff check tests/module/qa/persona` passes, and `uv run pytest tests/module/qa/persona -n 2` fails only on the interface below not being built yet.

**Brief:**

Rewrite the tests of `PersonaAgent` for the one-shot call (REQ-T06-20 criteria 3 to 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criterion 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).

**The fake adapter.** Change it to answer a structured result `{personas: [...], denied: [...]}` instead of YAML text.

**Setup.** Reach the agent through `routing=AgentRouting(config, adapters={<tool>: fake})`, with the throttle, the credit and the journal under tmp_path.

**Cover:**
- A valid answer gives a PersonaDraw with the roster's valid records and refusals, and the stripped denied paths, each logged at WARNING.
- `attempts` is 1 after a first valid answer, and 2 after one refused answer and then a valid one.
- Two refused answers, or two runs not done, raise `SEPersonaOutputInvalid` whose cause starts with `agent-output-invalid: no valid answer after 2 attempts.`
- The request carries the kind `persona-writer`.
- Neither the prompt nor the answer is logged.

Drop the tests of `parse`, of the retry prompt and of `TIER`. Update the flow tests only as far as the structured answer of the fake needs. PersonaFlow keeps its constructor and still prints `SEPersonaToolMissing` when no tool is configured, with the same messages and exit codes. The tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). Follow the Tests section of AGENT.md, with no mocks and no async tests.

Interface (the tests and the code meet on it): **PersonaAgent**
Module hscaffold.module.qa.persona.agent.agent (src/hscaffold/module/qa/persona/agent/agent.py): class PersonaAgent, with no base class.
- KIND: ClassVar[AgentKind] = AgentKind.PERSONA_WRITER.
- TASK_ID: ClassVar[str] = "qa-personas".
- INVALID_REPORT: ClassVar[str] = "agent-output-invalid".
- ACTION: ClassVar[str] = "Run the command again, and check the AI tool."
- PROMPT: ClassVar[str]: the brief. It gives today's instructions, but its answer line reads "Answer with one structured result and nothing else." and it names the keys "personas" and "denied" as today.
- def __init__(self, roster: PersonaRoster, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: roster, routing, throttle, credit, journal, attempts: int = 0, logger.
- async def draw(self, config: HarnessConfig, folder: Path) -> PersonaDraw:
  - It makes one call, OneShotAgentFactory(KIND, TASK_ID, PROMPT, PersonaAnswer, config, folder, routing=..., throttle=..., credit=..., journal=...).create(), with the exported folder as the call's project.
  - It sets attempts to call.attempts, after a failure too.
  - It logs each answer.denied path at WARNING.
  - It returns PersonaDraw(personas=valid, refusals=refusals, denied=answer.denied), where valid, refusals = roster.validate(answer.personas).
  - Raises SEPersonaOutputInvalid(f"{INVALID_REPORT}: no valid answer after {n} attempts.", ACTION) from SEAgentNotDone or SEAgentAnswerInvalid, through an AsyncCallGuard, where n = RetryPolicyFile().policy(OneShotAgent.POLICY).attempts. SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable, SEAgentWriteRefused and SERoutingToolMissingError pass unchanged.
- **Removed:** TIER, TIMEOUT_S, ATTEMPTS_MAX, PERSONAS_KEY, DENIED_KEY, RETRY, the adapter attribute and parameter, _invalid, _request and parse.
- SEPersonaOutputInvalid comes from hscaffold.module.qa.persona.exception, unchanged.

**Caller**
PersonaFlow of hscaffold.module.qa.persona.flow keeps its constructor and its _adapter_for(config) check, which raises SEPersonaToolMissing. Its _draw(bundle: SpecBundle, config: HarnessConfig, roster: PersonaRoster) -> PersonaDraw exports the specifications as today and returns asyncio.run(PersonaAgent(roster, routing=routing, journal=CallJournal(self.root)).draw(config, export)). routing is AgentRouting(config, adapters={AgentRouting(config).tool_for(AgentKind.PERSONA_WRITER): self.adapter}) when self.adapter is given, else AgentRouting(config, lookup=self.lookup).

**Models used:** PersonaAnswer of hscaffold.model.module.qa.persona.answer.answer (personas: List[Dict[str, JsonValue]] required; denied: List[str] = []), PersonaDraw of hscaffold.model.module.qa.persona.draw.draw and PersonaRoster of hscaffold.module.qa.persona.roster.roster.

**Engine names used, from T9.19 and never redefined**
- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.
- OneShotAgent.POLICY ("agent.default") of hscaffold.engine.orchestrator.run.agent.call.call.
- RetryPolicyFile().policy(key) of hscaffold.core.call.policy.file, which returns a RetryPolicy with attempts.
- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.
- MachineThrottle, CreditCheck and CallJournal(project, home=None).
- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.
- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.

### <a id="k07"></a>K07: Tests of ScenarioCompilerAgent on the one-shot call

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/scenario/agent/test_agent.py`
- `tests/module/qa/scenario/agent/stand_in_adapter.py`
- `tests/module/qa/scenario/run/run/test_answer.py`

**Done when:** `uv run ruff check tests/module/qa/scenario` passes, and `uv run pytest tests/module/qa/scenario/agent tests/module/qa/scenario/run -n 2` fails only on the interface below not being built yet.

**Brief:**

Rewrite the tests of `ScenarioCompilerAgent` for the one-shot call (REQ-T06-20 criteria 2 to 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criterion 5: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).

**Setup.** Reach the stand-in through `routing=AgentRouting(config, adapters={<tool>: stand_in})`, with the throttle, the credit and the journal under tmp_path.

**Cover:**
- `prompt` fills the template as today.
- A done run with a structured answer returns a ScenarioAnswer, and the request carries the kind `scenario-writer`, which has no tool.
- A run not done raises `SEScenarioAnswerInvalid` with the cause `The compiler agent of <id> gave no usable answer.`
- A refused answer raises it with `gave an invalid answer.`
- No tool in ai-tools raises `SEScenarioToolMissing` with `The configuration lists no AI tool.`
- The prompt and the answer are never logged.

Drop the tests of `request`, `adapter_for`, `answer` and `TIER`. In `tests/module/qa/scenario/run/run/test_answer.py`, build the agent with the stand-in through `routing=` instead of the second positional adapter, and keep its assertions. The tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). Follow the Tests section of AGENT.md, with no mocks and no async tests.

Interface (the tests and the code meet on it): Module hscaffold.module.qa.scenario.agent.agent (src/hscaffold/module/qa/scenario/agent/agent.py): class ScenarioCompilerAgent, with no base class.

**Constants and constructor**
- KIND: ClassVar[AgentKind] = AgentKind.SCENARIO_WRITER.
- OWNER: ClassVar[str] = "qa".
- TEMPLATE: ClassVar[str] = "scenario-compiler.md".
- ACTION: ClassVar[str] = "Run the command again, and check the AI tool."
- def __init__(self, spec_folder: Path, routing: Optional[AgentRouting] = None, template: Optional[Path] = None, project: Optional[Path] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: spec_folder, routing, template (the shipped template by default, as today), project (the project of the call, spec_folder when None), throttle, credit, journal, logger.

**Publicly exposed methods**
- def prompt(self, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]) -> str: unchanged. Raises SETemplateVariableMissing.
- async def ask(self, config: HarnessConfig, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]) -> ScenarioAnswer: makes one call, OneShotAgentFactory(KIND, spec_id, self.prompt(...), ScenarioAnswer, config, project, routing=..., throttle=..., credit=..., journal=...).create(), and returns call.answer.

**What ask raises, through AsyncCallGuard decorators**
- SEScenarioAnswerInvalid(f"The compiler agent of {spec_id} gave no usable answer.", ACTION) from SEAgentNotDone.
- SEScenarioAnswerInvalid(f"The compiler agent of {spec_id} gave an invalid answer.", ACTION) from SEAgentAnswerInvalid.
- SEScenarioToolMissing("The configuration lists no AI tool.", "Add an AI tool to ai-tools in harness.yaml.") from SERoutingToolMissingError.
- SETemplateVariableMissing.
- SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable and SEAgentWriteRefused pass unchanged.

SEScenarioAnswerInvalid and SEScenarioToolMissing come from hscaffold.module.qa.scenario.exception, unchanged.

**Removed:** TIMEOUT_S, TIER, the adapter and lookup attributes and parameters, request, adapter_for and answer.

**Caller:** ScenarioRun of hscaffold.module.qa.scenario.run.run is unchanged (ScenarioCompilerAgent(spec_folder)).

**Models used:** ScenarioAnswer of hscaffold.model.module.qa.scenario.answer.answer and QaPersona of hscaffold.model.module.qa.persona.persona.

**Engine names used, from T9.19 and never redefined**
- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory.
- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.
- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.
- MachineThrottle, CreditCheck and CallJournal(project, home=None).
- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.
- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.

### <a id="k08"></a>K08: Tests of TriageAgent on the one-shot call

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/verdict/triage/agent/test_agent.py`
- `tests/module/qa/verdict/triage/agent/stand_in_adapter.py`
- `tests/module/qa/verdict/triage/test_triage.py`
- `tests/module/qa/verdict/run/stand_in_agent.py`

**Done when:** `uv run ruff check tests/module/qa/verdict` passes, and `uv run pytest tests/module/qa/verdict -n 2` fails only on the interface below not being built yet.

**Brief:**

Rewrite the tests of `TriageAgent` for the one-shot call (REQ-T06-20 criteria 2 to 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criteria 2 and 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).

**Setup.** Reach the stand-in through `routing=AgentRouting(config, adapters={<tool>: stand_in})`, with the throttle, the credit and the journal under tmp_path.

**Cover:**
- `prompt(candidate)` fills today's prompt.
- A valid answer returns the TriageAnswer, `attempts` is 1, and the request carries the kind `qa-triager`.
- A refused answer and then a valid one return the answer with `attempts` 2.
- Two runs not done, or two refused answers, raise `SEVerdictTriageInvalid` with the cause `The triage agent of <id> gave no valid answer.`
- An answer for another candidate raises it with `answered for another candidate.`
- An answer citing an unknown specification ID, when known_ids is given, raises it with `gave an invalid answer.`
- No tool in ai-tools raises `SEVerdictToolMissing`.
- The prompt and the answer are never logged.

Drop the tests of `request`, `adapter_for`, `answer`, the retry prompt and `TIER`. In `tests/module/qa/verdict/triage/test_triage.py`, build `TriageAgent(tmp_path, routing=...)` instead of the positional adapter. Keep `CannedTriageAgent` of `tests/module/qa/verdict/run/stand_in_agent.py` a working subclass of the new constructor. The tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). Follow the Tests section of AGENT.md, with no mocks and no async tests.

Interface (the tests and the code meet on it): Module hscaffold.module.qa.verdict.triage.agent.agent (src/hscaffold/module/qa/verdict/triage/agent/agent.py): class TriageAgent, with no base class.

**Constants and constructor**
- KIND: ClassVar[AgentKind] = AgentKind.QA_TRIAGER.
- TASK_ID: ClassVar[str] = "qa-triage".
- PROMPT: ClassVar[str]: today's prompt, unchanged, with the placeholders candidate, source, persona, scenario, spec_refs and evidence.
- ACTION: ClassVar[str] = "Run the command again, and check the AI tool."
- def __init__(self, folder: Path, routing: Optional[AgentRouting] = None, project: Optional[Path] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: folder, routing, project, throttle, credit, journal, attempts: int = 0, logger.

**Publicly exposed methods**
- def prompt(self, candidate: TriageCandidate) -> str: PROMPT filled as today. The error parameter is removed.
- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer:
  - It makes one call, OneShotAgentFactory(KIND, f"{TASK_ID}-{candidate.id}", self.prompt(candidate), TriageAnswer, config, project if project else folder, folder=folder if project else None, routing=..., throttle=..., credit=..., journal=...).create().
  - It sets attempts to call.attempts, after a failure too.
  - It checks that answer.candidate == candidate.id. When known_ids is given, it validates the answer again with TriageAnswer.model_validate(answer.model_dump(by_alias=True), context={QaModel.KNOWN_IDS: list(known_ids)}).

**What ask raises**
- SEVerdictTriageInvalid(f"The triage agent of {candidate.id} gave no valid answer.", ACTION) from SEAgentNotDone or SEAgentAnswerInvalid, through an AsyncCallGuard.
- SEVerdictTriageInvalid(f"The triage agent of {candidate.id} answered for another candidate.", ACTION).
- SEVerdictTriageInvalid(f"The triage agent of {candidate.id} gave an invalid answer.", ACTION) when the known ids refuse the answer, from the model's error.
- SEVerdictToolMissing("The configuration lists no AI tool.", "Add an AI tool to ai-tools in harness.yaml.") from SERoutingToolMissingError, through an AsyncCallGuard.
- SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable and SEAgentWriteRefused pass unchanged.

SEVerdictTriageInvalid and SEVerdictToolMissing come from hscaffold.module.qa.verdict.exception, unchanged.

**Removed:** TIER, TIMEOUT_S, ATTEMPTS_MAX, RETRY, the adapter and lookup attributes and parameters, _refusal, request, adapter_for and answer.

**Callers:** VerdictRun (TriageAgent(self.folder)) and TriageStep are unchanged.

**Models used:** TriageAnswer of hscaffold.model.module.qa.judge.answer.answer, TriageCandidate of hscaffold.model.module.qa.judge.candidate.candidate and QaModel (KNOWN_IDS) of hscaffold.model.module.qa.model.

**Engine names used, from T9.19 and never redefined**
- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory.
- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.
- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.
- MachineThrottle, CreditCheck and CallJournal(project, home=None).
- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.
- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.

### <a id="k09"></a>K09: The DrawingAnswer model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K12](#k12), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/adoption/screen/answer/__init__.py`
- `src/hscaffold/model/module/adoption/screen/answer/answer.py`
- `src/hscaffold/model/module/adoption/screen/answer/exception/__init__.py`
- `src/hscaffold/model/module/adoption/screen/answer/exception/drawing_answer_exceptions.py`

**Done when:** `uv run pytest tests/model/module/adoption/screen/answer -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/adoption/screen/answer` and `uv run mypy src/hscaffold/model/module/adoption/screen/answer` print no error.

**Brief:**

Create the answer model that the one-shot call validates the screen drawer's structured result as (REQ-T06-20 criterion 3: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md). Follow the Pydantic models, Exceptions and File shape sections of AGENT.md: a `Field(description=...)`, a `validate_page` validator in mode before with no `@classmethod`, `extra="forbid"`, `frozen=True`, an exceptions package that re-exports in a sorted `__all__`, Google docstrings and British English. The model imports only pydantic, `hscaffold.model` and `hscaffold.core.exception`, and never logs (D37). Place it as docs/specs/03-technical/repository-layout.md says.

Interface (the tests and the code meet on it): Module hscaffold.model.module.adoption.screen.answer.answer (src/hscaffold/model/module/adoption/screen/answer/answer.py): class DrawingAnswer(pydantic.BaseModel), model_config = ConfigDict(extra="forbid", frozen=True). Field page: str = Field(description="The specification page the agent drew, stripped."), required and with no default (its key is DrawingBrief.ANSWER_KEY, "page"). Validator @field_validator("page", mode="before") def validate_page(cls, value: JsonValue) -> str: returns the stripped string, and raises SEDrawingAnswerInvalidPage for None, a bool, a value that is not a string, or a blank string. A missing page raises pydantic.ValidationError. Package hscaffold.model.module.adoption.screen.answer.exception (src/hscaffold/model/module/adoption/screen/answer/exception/__init__.py) re-exports, in a sorted __all__, SEDrawingAnswerInvalidPage and SEInvalidDrawingAnswerException. Both are defined in src/hscaffold/model/module/adoption/screen/answer/exception/drawing_answer_exceptions.py: class SEInvalidDrawingAnswerException(hscaffold.core.exception.SEInvalidModelException) first, docstring "Exception raised when an invalid DrawingAnswer is provided.", then class SEDrawingAnswerInvalidPage(SEInvalidDrawingAnswerException), docstring "Exception raised when an invalid ``page`` is provided.". src/hscaffold/model/module/adoption/screen/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.

### <a id="k10"></a>K10: The InferenceAnswer model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K13](#k13), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/adoption/inference/answer/__init__.py`
- `src/hscaffold/model/module/adoption/inference/answer/answer.py`
- `src/hscaffold/model/module/adoption/inference/answer/exception/__init__.py`
- `src/hscaffold/model/module/adoption/inference/answer/exception/inference_answer_exceptions.py`

**Done when:** `uv run pytest tests/model/module/adoption/inference/answer -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/adoption/inference/answer` and `uv run mypy src/hscaffold/model/module/adoption/inference/answer` print no error.

**Brief:**

Create the answer model that the one-shot call validates the convention analyst's structured result as (REQ-T06-20 criterion 3: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md). The items stay raw, because `InferenceAnswerReader` still drops the invalid conventions one by one, as today. Follow the Pydantic models, Exceptions and File shape sections of AGENT.md. The model imports only pydantic, `hscaffold.model` and `hscaffold.core.exception`, and never logs (D37). Leave `FileDigest` where it is.

Interface (the tests and the code meet on it): Module hscaffold.model.module.adoption.inference.answer.answer (src/hscaffold/model/module/adoption/inference/answer/answer.py): class InferenceAnswer(pydantic.BaseModel), model_config = ConfigDict(extra="forbid", frozen=True). Field conventions: List[JsonValue] = Field(description="The conventions the agent inferred, each item read one by one by InferenceAnswerReader."), required and with no default (its key is "conventions", today's InferenceAnswerReader.ANSWER_KEY). Validator @field_validator("conventions", mode="before") def validate_conventions(cls, value: JsonValue) -> List[JsonValue]: returns a list or a tuple as a list with its items untouched (an empty list is allowed), and raises SEInferenceAnswerInvalidConventions for None, a bool, a string, a mapping or any other value that is not a list. A missing value raises pydantic.ValidationError. Package hscaffold.model.module.adoption.inference.answer.exception (src/hscaffold/model/module/adoption/inference/answer/exception/__init__.py) re-exports, in a sorted __all__, SEInferenceAnswerInvalidConventions and SEInvalidInferenceAnswerException. Both are defined in src/hscaffold/model/module/adoption/inference/answer/exception/inference_answer_exceptions.py: class SEInvalidInferenceAnswerException(hscaffold.core.exception.SEInvalidModelException) first, then class SEInferenceAnswerInvalidConventions(SEInvalidInferenceAnswerException). src/hscaffold/model/module/adoption/inference/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.

### <a id="k11"></a>K11: The PersonaAnswer model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K14](#k14), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/qa/persona/answer/__init__.py`
- `src/hscaffold/model/module/qa/persona/answer/answer.py`
- `src/hscaffold/model/module/qa/persona/answer/exception/__init__.py`
- `src/hscaffold/model/module/qa/persona/answer/exception/persona_answer_exceptions.py`

**Done when:** `uv run pytest tests/model/module/qa/persona/answer -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/qa/persona/answer` and `uv run mypy src/hscaffold/model/module/qa/persona/answer` print no error.

**Brief:**

Create the answer model that the one-shot call validates the persona writer's structured result as (REQ-T06-20 criterion 3: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; REQ-T06-21: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md). The records stay raw mappings, because `PersonaRoster` validates them afterwards, as today. Follow the Pydantic models, Exceptions and File shape sections of AGENT.md. The model imports only pydantic, `hscaffold.model` and `hscaffold.core.exception`, and never logs (D37).

Interface (the tests and the code meet on it): Module hscaffold.model.module.qa.persona.answer.answer (src/hscaffold/model/module/qa/persona/answer/answer.py): class PersonaAnswer(pydantic.BaseModel), model_config = ConfigDict(extra="forbid", frozen=True). Field personas: List[Dict[str, JsonValue]] = Field(description="The persona records the agent drew, validated later by PersonaRoster."), required and with no default. Validator @field_validator("personas", mode="before") def validate_personas(cls, value: JsonValue) -> JsonValue: accepts a list or a tuple whose every item is a mapping, returned as a list, and raises SEPersonaAnswerInvalidPersonas for None, a bool, a string, a mapping, or a list holding an item that is not a mapping. Field denied: List[str] = Field(default=[], description="The paths of every read that was refused."). Validator @field_validator("denied", mode="before") def validate_denied(cls, value: JsonValue) -> List[str]: turns None into [], strips each string and drops the blank ones, and raises SEPersonaAnswerInvalidDenied for a bool, a string, a mapping, or a list holding an item that is not a string. A missing personas raises pydantic.ValidationError. Package hscaffold.model.module.qa.persona.answer.exception (src/hscaffold/model/module/qa/persona/answer/exception/__init__.py) re-exports, in a sorted __all__, SEInvalidPersonaAnswerException, SEPersonaAnswerInvalidDenied and SEPersonaAnswerInvalidPersonas. All three are defined in src/hscaffold/model/module/qa/persona/answer/exception/persona_answer_exceptions.py: class SEInvalidPersonaAnswerException(hscaffold.core.exception.SEInvalidModelException) first, then class SEPersonaAnswerInvalidDenied(SEInvalidPersonaAnswerException) and class SEPersonaAnswerInvalidPersonas(SEInvalidPersonaAnswerException). src/hscaffold/model/module/qa/persona/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.

### <a id="k15"></a>K15: ScenarioCompilerAgent on the one-shot call

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K07](#k07) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/scenario/agent/agent.py`

**Done when:** `uv run pytest tests/module/qa/scenario -n 2` and `uv run pytest tests/convention -n 2` pass, `uv run ruff check src/hscaffold/module/qa/scenario` and `uv run mypy src/hscaffold/module/qa/scenario` print no error, and `grep -nE 'AgentTier|AgentTool|AgentRequest|AgentRunFactory|TIER' src/hscaffold/module/qa/scenario/agent/agent.py` prints nothing.

**Brief:**

Move `ScenarioCompilerAgent` onto the one-shot call `OneShotAgentFactory` of T9.19 (REQ-T06-20 criteria 2 to 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7, kind `scenario-writer`, tools `none`: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criterion 5: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).
- The class keeps only its brief (`prompt`, from its template, unchanged), its answer model (`ScenarioAnswer`) and the AsyncCallGuard decorators that map the call's errors to `SEScenarioAnswerInvalid` and `SEScenarioToolMissing` with today's messages.
- `TIER`, `TIMEOUT_S`, `request`, `adapter_for`, `answer`, the adapter and the lookup go.
- `ScenarioRun` needs no change.

Log at ERROR before each raise, and never log the prompt or the answer. Follow AGENT.md.

Interface (the tests and the code meet on it): Module hscaffold.module.qa.scenario.agent.agent (src/hscaffold/module/qa/scenario/agent/agent.py): class ScenarioCompilerAgent, with no base class.

**Constants and constructor**
- KIND: ClassVar[AgentKind] = AgentKind.SCENARIO_WRITER.
- OWNER: ClassVar[str] = "qa".
- TEMPLATE: ClassVar[str] = "scenario-compiler.md".
- ACTION: ClassVar[str] = "Run the command again, and check the AI tool."
- def __init__(self, spec_folder: Path, routing: Optional[AgentRouting] = None, template: Optional[Path] = None, project: Optional[Path] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: spec_folder, routing, template (the shipped template by default, as today), project (the project of the call, spec_folder when None), throttle, credit, journal, logger.

**Publicly exposed methods**
- def prompt(self, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]) -> str: unchanged. Raises SETemplateVariableMissing.
- async def ask(self, config: HarnessConfig, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]) -> ScenarioAnswer: makes one call, OneShotAgentFactory(KIND, spec_id, self.prompt(...), ScenarioAnswer, config, project, routing=..., throttle=..., credit=..., journal=...).create(), and returns call.answer.

**What ask raises, through AsyncCallGuard decorators**
- SEScenarioAnswerInvalid(f"The compiler agent of {spec_id} gave no usable answer.", ACTION) from SEAgentNotDone.
- SEScenarioAnswerInvalid(f"The compiler agent of {spec_id} gave an invalid answer.", ACTION) from SEAgentAnswerInvalid.
- SEScenarioToolMissing("The configuration lists no AI tool.", "Add an AI tool to ai-tools in harness.yaml.") from SERoutingToolMissingError.
- SETemplateVariableMissing.
- SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable and SEAgentWriteRefused pass unchanged.

SEScenarioAnswerInvalid and SEScenarioToolMissing come from hscaffold.module.qa.scenario.exception, unchanged.

**Removed:** TIMEOUT_S, TIER, the adapter and lookup attributes and parameters, request, adapter_for and answer.

**Caller:** ScenarioRun of hscaffold.module.qa.scenario.run.run is unchanged (ScenarioCompilerAgent(spec_folder)).

**Models used:** ScenarioAnswer of hscaffold.model.module.qa.scenario.answer.answer and QaPersona of hscaffold.model.module.qa.persona.persona.

**Engine names used, from T9.19 and never redefined**
- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory.
- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.
- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.
- MachineThrottle, CreditCheck and CallJournal(project, home=None).
- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.
- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.

### <a id="k16"></a>K16: TriageAgent on the one-shot call

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K08](#k08) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/verdict/triage/agent/agent.py`

**Done when:** `uv run pytest tests/module/qa/verdict -n 2` and `uv run pytest tests/convention -n 2` pass, `uv run ruff check src/hscaffold/module/qa/verdict` and `uv run mypy src/hscaffold/module/qa/verdict` print no error, and `grep -nE 'AgentTier|AgentTool|AgentRequest|AgentRunFactory|TIER|ATTEMPTS_MAX' src/hscaffold/module/qa/verdict/triage/agent/agent.py` prints nothing.

**Brief:**

Move `TriageAgent` onto the one-shot call `OneShotAgentFactory` of T9.19 (REQ-T06-20 criteria 2 to 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7, kind `qa-triager`: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criterion 2: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).
- The class keeps only its brief (`PROMPT`), its answer model (`TriageAgent` answers a `TriageAgent`-free `TriageAnswer`) and the AsyncCallGuard decorators that map the call's errors to `SEVerdictTriageInvalid` and `SEVerdictToolMissing` with today's messages.
- Its own retry loop, the retry prompt, `TIER`, `ATTEMPTS_MAX`, `AgentRequest`, `AgentTool`, the adapter and the lookup go.
- The candidate check and the known-ids check stay after the call.
- `VerdictRun` and `TriageStep` need no change.

Log at ERROR before each raise, and never log the prompt or the answer. Follow AGENT.md.

Interface (the tests and the code meet on it): Module hscaffold.module.qa.verdict.triage.agent.agent (src/hscaffold/module/qa/verdict/triage/agent/agent.py): class TriageAgent, with no base class.

**Constants and constructor**
- KIND: ClassVar[AgentKind] = AgentKind.QA_TRIAGER.
- TASK_ID: ClassVar[str] = "qa-triage".
- PROMPT: ClassVar[str]: today's prompt, unchanged, with the placeholders candidate, source, persona, scenario, spec_refs and evidence.
- ACTION: ClassVar[str] = "Run the command again, and check the AI tool."
- def __init__(self, folder: Path, routing: Optional[AgentRouting] = None, project: Optional[Path] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: folder, routing, project, throttle, credit, journal, attempts: int = 0, logger.

**Publicly exposed methods**
- def prompt(self, candidate: TriageCandidate) -> str: PROMPT filled as today. The error parameter is removed.
- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer:
  - It makes one call, OneShotAgentFactory(KIND, f"{TASK_ID}-{candidate.id}", self.prompt(candidate), TriageAnswer, config, project if project else folder, folder=folder if project else None, routing=..., throttle=..., credit=..., journal=...).create().
  - It sets attempts to call.attempts, after a failure too.
  - It checks that answer.candidate == candidate.id. When known_ids is given, it validates the answer again with TriageAnswer.model_validate(answer.model_dump(by_alias=True), context={QaModel.KNOWN_IDS: list(known_ids)}).

**What ask raises**
- SEVerdictTriageInvalid(f"The triage agent of {candidate.id} gave no valid answer.", ACTION) from SEAgentNotDone or SEAgentAnswerInvalid, through an AsyncCallGuard.
- SEVerdictTriageInvalid(f"The triage agent of {candidate.id} answered for another candidate.", ACTION).
- SEVerdictTriageInvalid(f"The triage agent of {candidate.id} gave an invalid answer.", ACTION) when the known ids refuse the answer, from the model's error.
- SEVerdictToolMissing("The configuration lists no AI tool.", "Add an AI tool to ai-tools in harness.yaml.") from SERoutingToolMissingError, through an AsyncCallGuard.
- SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable and SEAgentWriteRefused pass unchanged.

SEVerdictTriageInvalid and SEVerdictToolMissing come from hscaffold.module.qa.verdict.exception, unchanged.

**Removed:** TIER, TIMEOUT_S, ATTEMPTS_MAX, RETRY, the adapter and lookup attributes and parameters, _refusal, request, adapter_for and answer.

**Callers:** VerdictRun (TriageAgent(self.folder)) and TriageStep are unchanged.

**Models used:** TriageAnswer of hscaffold.model.module.qa.judge.answer.answer, TriageCandidate of hscaffold.model.module.qa.judge.candidate.candidate and QaModel (KNOWN_IDS) of hscaffold.model.module.qa.model.

**Engine names used, from T9.19 and never redefined**
- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory.
- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.
- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.
- MachineThrottle, CreditCheck and CallJournal(project, home=None).
- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.
- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.

### <a id="k12"></a>K12: DrawingAgent on the one-shot call

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K09](#k09) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/screen/spec/agent/agent.py`
- `src/hscaffold/module/adoption/screen/spec/drawing/drawing.py`

**Done when:** `uv run pytest tests/module/adoption/screen -n 2` and `uv run pytest tests/convention -n 2` pass, `uv run ruff check src/hscaffold/module/adoption/screen` and `uv run mypy src/hscaffold/module/adoption/screen` print no error, and `grep -nE 'AgentTier|AgentTool|AgentRequest|AgentRunFactory|TIER' src/hscaffold/module/adoption/screen/spec/agent/agent.py` prints nothing.

**Brief:**

Move `DrawingAgent` onto the one-shot call `OneShotAgentFactory` of T9.19, so that it keeps only its answer model (`DrawingAnswer`) and the AsyncCallGuard decorators that map the call's errors to its own family (REQ-T06-20 criterion 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7, kind `screen-drawer`: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criterion 8: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md; I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md).
- Remove the snapshot of the project, because the call's write check is the class's now.
- Remove the request building, the read-only tools, `TIMEOUT_S` and the try/except of the run errors.
- Build the guards inside `draw`, one per message, so that each message and exit code stays as today (acceptance criterion 4). Log at ERROR before each raise, and never log the brief or the answer.
- In `drawing.py`, change only the line that builds the agent and the two `agent.draw(...)` calls, as the interface says. `DrawingRun`'s own retry with the findings of the draft check stays.

Follow AGENT.md: banners, async after sync, lazy logs, docstrings with Raises, and no `Any`.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.spec.agent.agent (src/hscaffold/module/adoption/screen/spec/agent/agent.py): class DrawingAgent, with no base class.

**Constants and constructor**
- KIND: ClassVar[AgentKind] = AgentKind.SCREEN_DRAWER (hscaffold.model.extension.adapter.ai.run.enums).
- FAILED_ACTION: ClassVar[str] = "Run the command again, and check the AI tool."
- WRITE_ACTION: ClassVar[str] = "Undo the change, keep the project unchanged during the drawing, and run the command again."
- def __init__(self, root: Path, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. It stores root, routing, throttle, credit, journal and logger.

**Publicly exposed methods**
- def drawing_tool(self, config: HarnessConfig) -> Optional[AiToolAdapter]: returns (self.routing, else AgentRouting(config)).adapter_for(KIND), or None when that raises SERoutingToolMissingError.
- async def draw(self, config: HarnessConfig, task_id: str, brief: str) -> str: makes one call, OneShotAgentFactory(KIND, task_id, brief, DrawingAnswer, config, root, routing=self.routing, throttle=self.throttle, credit=self.credit, journal=self.journal).create(), and awaits execute() under AsyncCallGuard decorators. It returns call.answer.page.

**What draw raises**
- SEDrawingAgentFailedError(f"The agent of {task_id} failed.", FAILED_ACTION) from SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable.
- SEDrawingAgentFailedError(f"The agent of {task_id} did not finish.", FAILED_ACTION) from SEAgentNotDone.
- SEDrawingAgentFailedError(f"The agent of {task_id} answered no page.", FAILED_ACTION) from SEAgentAnswerInvalid.
- SEDrawingWriteRefusedError(&lt;the call's cause>, WRITE_ACTION) from SEAgentWriteRefused.

SEDrawingAgentFailedError and SEDrawingWriteRefusedError come from hscaffold.module.adoption.screen.spec.exception, unchanged. DrawingAnswer comes from hscaffold.model.module.adoption.screen.answer.answer (field page: str, stripped and required).

**Removed:** TIMEOUT_S, IGNORED, the adapter and lookup attributes and parameters, _snapshot and _refuse_writes. The class names no AgentRequest, AgentRun, AgentRunFactory, AgentRunRequestBuilder, AgentTier or AgentTool, and has no try/except of SEAgentRunError.

**Caller:** DrawingRun of hscaffold.module.adoption.screen.spec.drawing.drawing keeps its constructor. It builds DrawingAgent(self.root, routing), where routing is AgentRouting(config, adapters={AgentRouting(config).tool_for(AgentKind.SCREEN_DRAWER): self.adapter}) when self.adapter is given, else AgentRouting(config, lookup=self.lookup). It calls agent.draw(config, task_id, brief) where it called agent.draw(adapter, task_id, brief).

**Engine names used, from T9.19 and never redefined**
- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.
- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing, with tool_for(kind) and adapter_for(kind).
- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.
- MachineThrottle of hscaffold.engine.orchestrator.limit.throttle.throttle, CreditCheck of hscaffold.engine.orchestrator.limit.credit.check and CallJournal of hscaffold.engine.orchestrator.run.journal.call.call.
- SEAgentAnswerInvalid, SEAgentNotDone, SEAgentOutputUnreadable, SEAgentTimeout and SEAgentUnavailable of hscaffold.engine.orchestrator.run.agent.exception.
- SEAgentWriteRefused of hscaffold.engine.orchestrator.worktree.scratch.exception.
- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard: one attempt per guard, since the retries are the call's (agent.default).

### <a id="k13"></a>K13: ConventionInference on the one-shot call

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K10](#k10) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/inference/inference/inference.py`
- `src/hscaffold/module/adoption/inference/answer/answer.py`
- `src/hscaffold/module/adoption/inference/exception/__init__.py`
- `src/hscaffold/module/adoption/inference/exception/inference_errors.py`
- `src/hscaffold/module/adoption/inference/request/__init__.py`
- `src/hscaffold/module/adoption/inference/request/request.py`
- `src/hscaffold/module/adoption/inference/step/step.py`

**Done when:** `uv run pytest tests/module/adoption -n 2` and `uv run pytest tests/convention -n 2` pass, `uv run ruff check src/hscaffold/module/adoption/inference` and `uv run mypy src/hscaffold/module/adoption/inference` print no error, src/hscaffold/module/adoption/inference/request/ no longer exists, and `grep -rnE 'AgentTier|AgentTool|AgentRequest|AgentRunFactory|RETRIES' src/hscaffold/module/adoption/inference` prints nothing.

**Brief:**

Move `ConventionInference` onto the one-shot call `OneShotAgentFactory` of T9.19 (REQ-T06-20 criteria 5 and 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7, kind `convention-analyst`: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criteria 6 and 8: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md).

**Remove:**
- The retry loop (`RETRIES`, `_ask`) and the folder snapshot (`_check_unchanged`, `FolderDigest`), because the call's retries and write check are the class's now.
- The package `src/hscaffold/module/adoption/inference/request/` (InferenceRequest and its read-only tool check), deleting both files.
- The errors that nothing raises any more.

**Map the call's errors.** Use AsyncCallGuard decorators, built inside `infer`, to map them to the new inference errors. Catch only those of the inference's own family to set `skip_reason` and `incomplete` with today's sentences, so that the adoption command prints and exits as before (acceptance criterion 4).

**The tool and its configuration.** Adoption has no harness.yaml yet, so build the smallest valid HarnessConfig that lists the tool InferenceToolChoice chose (`adapter.ID`) in ai-tools. Route through `AgentRouting(harness, adapters={adapter.ID: adapter})` unless `routing` is given.

**The reader and the step.** Change `InferenceAnswerReader.read` to take the validated `InferenceAnswer`. In `step.py`, update only the `Raises:` of `perform`.

Log at ERROR before each raise, and never log the prompt or the answer. Follow AGENT.md.

Interface (the tests and the code meet on it): **ConventionInference**
Module hscaffold.module.adoption.inference.inference.inference (src/hscaffold/module/adoption/inference/inference/inference.py): class ConventionInference, with no base class.
- KIND: ClassVar[AgentKind] = AgentKind.CONVENTION_ANALYST.
- TASK_ID: ClassVar[str], the task id today's InferenceRequest gives the run.
- def __init__(self, root: Path, adapter: AiToolAdapter, config: InferenceConfig, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: root, adapter (the tool InferenceToolChoice chose), config, routing, throttle, credit, journal, skip_reason: Optional[str] = None, incomplete: bool = False, logger.
- async def infer(self, scan: Optional[ScanResult], rules: Sequence[ExtractedRule]) -> List[ExtractedRule]:
  - It builds brief = InferenceBrief().build(scan, rules).
  - It makes one call, OneShotAgentFactory(KIND, TASK_ID, brief, InferenceAnswer, harness, root, routing=..., throttle=..., credit=..., journal=...).create(). harness is the smallest valid HarnessConfig whose ai-tools lists adapter.ID. The routing is self.routing, else AgentRouting(harness, adapters={adapter.ID: adapter}).
  - It maps the call's errors with AsyncCallGuard decorators: SEAgentUnavailable to SEInferenceAgentUnavailableError, SEAgentTimeout to SEInferenceTimeoutError, SEAgentNotDone to SEInferenceRunFailedError, and SEAgentOutputUnreadable and SEAgentAnswerInvalid to SEInferenceAnswerUnreadableError.
  - It catches those of its own family to set skip_reason to today's sentence (name = adapter.DISPLAY_NAME): "{name} is not available. Install {name} and sign in."; "The run of {name} timed out." with incomplete = True; "The run of {name} failed, so its output was discarded."; "The answer of {name} was not structured data.". It then returns list(rules).
  - On an answer, it returns InferredRuleMaker(adapter.ID).make(EvidenceCheck(root).keep(InferenceAnswerReader().read(call.answer)), rules).
  - Raises: SEAgentWriteRefused (passed unchanged) when the agent changed the project, and SEScratchUnavailableError or SEScratchFolderOutsideError from the call. It no longer raises SEInferenceFolderChangedError or SEInferenceToolRefusedError.
- **Removed:** RETRIES, _ask, _check_unchanged, and every use of FolderDigest, AgentRequest, AgentRunFactory and AgentStatus.

**InferenceAnswerReader**
Module hscaffold.module.adoption.inference.answer.answer: class InferenceAnswerReader.
- def __init__(self, logger: Optional[Logger] = None) -> None.
- def read(self, answer: InferenceAnswer) -> List[InferredConvention]: returns the items of answer.conventions that InferredConvention.model_validate accepts, in order, and logs each dropped index at WARNING. It raises nothing.
- ANSWER_KEY, ACTION and _answer are removed.

**Errors**
Module hscaffold.module.adoption.inference.exception.inference_errors: class SEInferenceError(SEAdoptionError) first, then SEInferenceAgentUnavailableError, SEInferenceAnswerUnreadableError, SEInferenceRunFailedError and SEInferenceTimeoutError, each a subclass of SEInferenceError with EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and the constructor (cause: str, action: str). SEInferenceFolderChangedError and SEInferenceToolRefusedError are removed. The package hscaffold.module.adoption.inference.exception re-exports the five in a sorted __all__.

**Removed package:** hscaffold.module.adoption.inference.request (InferenceRequest).

**Models used**
- InferenceAnswer of hscaffold.model.module.adoption.inference.answer.answer (conventions: List[JsonValue], required).
- InferenceConfig of hscaffold.model.module.adoption.inference.config.config, InferredConvention of hscaffold.model.module.adoption.inference.convention.convention, ExtractedRule of hscaffold.model.module.adoption.rule.rule and ScanResult of hscaffold.model.module.adoption.scan.result.result.

**Engine names used, from T9.19 and never redefined**
- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.
- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.
- MachineThrottle of hscaffold.engine.orchestrator.limit.throttle.throttle, CreditCheck of hscaffold.engine.orchestrator.limit.credit.check and CallJournal(project, home=None) of hscaffold.engine.orchestrator.run.journal.call.call.
- SEAgentAnswerInvalid, SEAgentNotDone, SEAgentOutputUnreadable, SEAgentTimeout and SEAgentUnavailable of hscaffold.engine.orchestrator.run.agent.exception.
- SEAgentWriteRefused and SEScratchUnavailableError of hscaffold.engine.orchestrator.worktree.scratch.exception.
- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.

### <a id="k14"></a>K14: PersonaAgent on the one-shot call

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K11](#k11) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/persona/agent/agent.py`
- `src/hscaffold/module/qa/persona/flow.py`

**Done when:** `uv run pytest tests/module/qa/persona -n 2` and `uv run pytest tests/convention -n 2` pass, `uv run ruff check src/hscaffold/module/qa/persona` and `uv run mypy src/hscaffold/module/qa/persona` print no error, and `grep -nE 'AgentTier|AgentTool|AgentRequest|AgentRunFactory|TIER|ATTEMPTS_MAX' src/hscaffold/module/qa/persona/agent/agent.py` prints nothing.

**Brief:**

Move `PersonaAgent` onto the one-shot call `OneShotAgentFactory` of T9.19 (REQ-T06-20 criteria 3 to 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7, kind `persona-writer`: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criterion 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).
- The class keeps only its brief (`PROMPT`, asking for a structured result), its answer model (`PersonaAnswer`) and the AsyncCallGuard that maps the call's errors to `SEPersonaOutputInvalid` with today's report.
- Its own retry loop, the YAML parsing, the retry prompt, `TIER`, `AgentRequest` and `AgentTool` go.
- The roster still validates the records, and the denied reads are still logged at WARNING.
- In `flow.py`, change only `_draw` and its call site, as the interface says. The flow keeps its constructor, its `_adapter_for` check and its messages and exit codes (acceptance criterion 4).

Never log the prompt or the answer. Follow AGENT.md.

Interface (the tests and the code meet on it): **PersonaAgent**
Module hscaffold.module.qa.persona.agent.agent (src/hscaffold/module/qa/persona/agent/agent.py): class PersonaAgent, with no base class.
- KIND: ClassVar[AgentKind] = AgentKind.PERSONA_WRITER.
- TASK_ID: ClassVar[str] = "qa-personas".
- INVALID_REPORT: ClassVar[str] = "agent-output-invalid".
- ACTION: ClassVar[str] = "Run the command again, and check the AI tool."
- PROMPT: ClassVar[str]: the brief. It gives today's instructions, but its answer line reads "Answer with one structured result and nothing else." and it names the keys "personas" and "denied" as today.
- def __init__(self, roster: PersonaRoster, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: roster, routing, throttle, credit, journal, attempts: int = 0, logger.
- async def draw(self, config: HarnessConfig, folder: Path) -> PersonaDraw:
  - It makes one call, OneShotAgentFactory(KIND, TASK_ID, PROMPT, PersonaAnswer, config, folder, routing=..., throttle=..., credit=..., journal=...).create(), with the exported folder as the call's project.
  - It sets attempts to call.attempts, after a failure too.
  - It logs each answer.denied path at WARNING.
  - It returns PersonaDraw(personas=valid, refusals=refusals, denied=answer.denied), where valid, refusals = roster.validate(answer.personas).
  - Raises SEPersonaOutputInvalid(f"{INVALID_REPORT}: no valid answer after {n} attempts.", ACTION) from SEAgentNotDone or SEAgentAnswerInvalid, through an AsyncCallGuard, where n = RetryPolicyFile().policy(OneShotAgent.POLICY).attempts. SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable, SEAgentWriteRefused and SERoutingToolMissingError pass unchanged.
- **Removed:** TIER, TIMEOUT_S, ATTEMPTS_MAX, PERSONAS_KEY, DENIED_KEY, RETRY, the adapter attribute and parameter, _invalid, _request and parse.
- SEPersonaOutputInvalid comes from hscaffold.module.qa.persona.exception, unchanged.

**Caller**
PersonaFlow of hscaffold.module.qa.persona.flow keeps its constructor and its _adapter_for(config) check, which raises SEPersonaToolMissing. Its _draw(bundle: SpecBundle, config: HarnessConfig, roster: PersonaRoster) -> PersonaDraw exports the specifications as today and returns asyncio.run(PersonaAgent(roster, routing=routing, journal=CallJournal(self.root)).draw(config, export)). routing is AgentRouting(config, adapters={AgentRouting(config).tool_for(AgentKind.PERSONA_WRITER): self.adapter}) when self.adapter is given, else AgentRouting(config, lookup=self.lookup).

**Models used:** PersonaAnswer of hscaffold.model.module.qa.persona.answer.answer (personas: List[Dict[str, JsonValue]] required; denied: List[str] = []), PersonaDraw of hscaffold.model.module.qa.persona.draw.draw and PersonaRoster of hscaffold.module.qa.persona.roster.roster.

**Engine names used, from T9.19 and never redefined**
- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.
- OneShotAgent.POLICY ("agent.default") of hscaffold.engine.orchestrator.run.agent.call.call.
- RetryPolicyFile().policy(key) of hscaffold.core.call.policy.file, which returns a RetryPolicy with attempts.
- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.
- MachineThrottle, CreditCheck and CallJournal(project, home=None).
- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.
- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.

### <a id="k17"></a>K17: READMEs of the adoption module and its models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K09](#k09), [K10](#k10), [K12](#k12), [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/README.md`
- `src/hscaffold/model/module/adoption/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption` print nothing.

**Brief:**

Update the two READMEs above the adoption code this ticket changed (TKT-29). Follow the `readme` skill of `.claude/skills/readme/`: the root README's header, the sections in order, prose on how it works, and a Mermaid diagram. Draw no graph, and do not touch any `.graphify/` folder.
- **The module README:** the screen drawing and the convention inference now ask their agent through the one-shot call, with the kinds `screen-drawer` and `convention-analyst` (REQ-T06-20: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). Each keeps only its brief, its answer model and the decorator that maps the call's errors. The call's throwaway worktree and write check replace their own snapshot of the project (REQ-T06-23: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md). InferenceRequest is gone, and the inference errors have changed.
- **The model README:** the new answer models `DrawingAnswer` (screen/answer/) and `InferenceAnswer` (inference/answer/).

Read the code of K09, K10, K12 and K13 for the facts, and state nothing the code and the specifications do not state. Write plain British English with no em dash.

### <a id="k18"></a>K18: READMEs of the QA module and its models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K11](#k11), [K14](#k14), [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/README.md`
- `src/hscaffold/model/module/qa/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/qa` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/qa` print nothing.

**Brief:**

Update the two READMEs above the QA code this ticket changed (TKT-29). Follow the `readme` skill of `.claude/skills/readme/`: the root README's header, the sections in order, prose on how it works, and a Mermaid diagram. Draw no graph, and do not touch any `.graphify/` folder.
- **The module README:** the personas, the scenario compiler and the triage now ask their agent through the one-shot call, with the kinds `persona-writer`, `scenario-writer` and `qa-triager` (REQ-T06-20: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md). Each keeps only its brief, its answer model and the decorator that maps the call's errors to its own family. The retries are the call's policy, and no class names a tier or a tool any more.
- **The model README:** the new answer model `PersonaAnswer` (persona/answer/).

Read the code of K11, K14, K15 and K16 for the facts, and state nothing the code and the specifications do not state. Write plain British English with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the DrawingAnswer model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/adoption/screen/answer/test_answer.py"
    ],
    "brief": "Write the tests of the new answer model of the screen drawing, the structured answer that the one-shot call validates for the `screen-drawer` kind (REQ-T06-20 criteria 3 and 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md). Write one `TestDrawingAnswer` class with the six model tests of AGENT.md: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. `page` is required, so `test_defaults` and `test_none_becomes_the_default` check that a missing page raises `pydantic.ValidationError` and that `None` raises `SEDrawingAnswerInvalidPage`. Use `pytest.mark.parametrize` for the bad values: a bool, an int, an empty string and a blank string. Check that a page with surrounding spaces is stripped. Assert the specific exceptions, imported from the `exception` package. Do not write the model itself. Place the file as docs/specs/03-technical/repository-layout.md says. Follow the Tests section of AGENT.md: no `__init__.py`, and test names written as sentences.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.adoption.screen.answer.answer (src/hscaffold/model/module/adoption/screen/answer/answer.py): class DrawingAnswer(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). Field page: str = Field(description=\"The specification page the agent drew, stripped.\"), required and with no default (its key is DrawingBrief.ANSWER_KEY, \"page\"). Validator @field_validator(\"page\", mode=\"before\") def validate_page(cls, value: JsonValue) -> str: returns the stripped string, and raises SEDrawingAnswerInvalidPage for None, a bool, a value that is not a string, or a blank string. A missing page raises pydantic.ValidationError. Package hscaffold.model.module.adoption.screen.answer.exception (src/hscaffold/model/module/adoption/screen/answer/exception/__init__.py) re-exports, in a sorted __all__, SEDrawingAnswerInvalidPage and SEInvalidDrawingAnswerException. Both are defined in src/hscaffold/model/module/adoption/screen/answer/exception/drawing_answer_exceptions.py: class SEInvalidDrawingAnswerException(hscaffold.core.exception.SEInvalidModelException) first, docstring \"Exception raised when an invalid DrawingAnswer is provided.\", then class SEDrawingAnswerInvalidPage(SEInvalidDrawingAnswerException), docstring \"Exception raised when an invalid ``page`` is provided.\". src/hscaffold/model/module/adoption/screen/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.",
    "done_when": "`uv run ruff check tests/model/module/adoption/screen/answer/test_answer.py` passes, and `uv run pytest tests/model/module/adoption/screen/answer -n 2` fails only because `hscaffold.model.module.adoption.screen.answer` does not exist yet.",
    "interface": "Module hscaffold.model.module.adoption.screen.answer.answer (src/hscaffold/model/module/adoption/screen/answer/answer.py): class DrawingAnswer(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). Field page: str = Field(description=\"The specification page the agent drew, stripped.\"), required and with no default (its key is DrawingBrief.ANSWER_KEY, \"page\"). Validator @field_validator(\"page\", mode=\"before\") def validate_page(cls, value: JsonValue) -> str: returns the stripped string, and raises SEDrawingAnswerInvalidPage for None, a bool, a value that is not a string, or a blank string. A missing page raises pydantic.ValidationError. Package hscaffold.model.module.adoption.screen.answer.exception (src/hscaffold/model/module/adoption/screen/answer/exception/__init__.py) re-exports, in a sorted __all__, SEDrawingAnswerInvalidPage and SEInvalidDrawingAnswerException. Both are defined in src/hscaffold/model/module/adoption/screen/answer/exception/drawing_answer_exceptions.py: class SEInvalidDrawingAnswerException(hscaffold.core.exception.SEInvalidModelException) first, docstring \"Exception raised when an invalid DrawingAnswer is provided.\", then class SEDrawingAnswerInvalidPage(SEInvalidDrawingAnswerException), docstring \"Exception raised when an invalid ``page`` is provided.\". src/hscaffold/model/module/adoption/screen/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the InferenceAnswer model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/adoption/inference/answer/test_answer.py"
    ],
    "brief": "Write the tests of the new answer model of the convention inference, the structured answer that the one-shot call validates for the `convention-analyst` kind (REQ-T06-20 criteria 3 and 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md). Write one `TestInferenceAnswer` class with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). `conventions` is required: a missing value raises `pydantic.ValidationError`, and `None` raises `SEInferenceAnswerInvalidConventions`. Check that a list is kept item for item, even items that are not mappings, because the reader drops invalid items one by one as today. Check that an empty list is accepted and a tuple becomes a list. Parametrize the refused values: a bool, a string, a mapping and an int. Do not write the model. Follow the Tests section of AGENT.md.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.adoption.inference.answer.answer (src/hscaffold/model/module/adoption/inference/answer/answer.py): class InferenceAnswer(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). Field conventions: List[JsonValue] = Field(description=\"The conventions the agent inferred, each item read one by one by InferenceAnswerReader.\"), required and with no default (its key is \"conventions\", today's InferenceAnswerReader.ANSWER_KEY). Validator @field_validator(\"conventions\", mode=\"before\") def validate_conventions(cls, value: JsonValue) -> List[JsonValue]: returns a list or a tuple as a list with its items untouched (an empty list is allowed), and raises SEInferenceAnswerInvalidConventions for None, a bool, a string, a mapping or any other value that is not a list. A missing value raises pydantic.ValidationError. Package hscaffold.model.module.adoption.inference.answer.exception (src/hscaffold/model/module/adoption/inference/answer/exception/__init__.py) re-exports, in a sorted __all__, SEInferenceAnswerInvalidConventions and SEInvalidInferenceAnswerException. Both are defined in src/hscaffold/model/module/adoption/inference/answer/exception/inference_answer_exceptions.py: class SEInvalidInferenceAnswerException(hscaffold.core.exception.SEInvalidModelException) first, then class SEInferenceAnswerInvalidConventions(SEInvalidInferenceAnswerException). src/hscaffold/model/module/adoption/inference/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.",
    "done_when": "`uv run ruff check tests/model/module/adoption/inference/answer/test_answer.py` passes, and `uv run pytest tests/model/module/adoption/inference/answer -n 2` fails only because `hscaffold.model.module.adoption.inference.answer` does not exist yet.",
    "interface": "Module hscaffold.model.module.adoption.inference.answer.answer (src/hscaffold/model/module/adoption/inference/answer/answer.py): class InferenceAnswer(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). Field conventions: List[JsonValue] = Field(description=\"The conventions the agent inferred, each item read one by one by InferenceAnswerReader.\"), required and with no default (its key is \"conventions\", today's InferenceAnswerReader.ANSWER_KEY). Validator @field_validator(\"conventions\", mode=\"before\") def validate_conventions(cls, value: JsonValue) -> List[JsonValue]: returns a list or a tuple as a list with its items untouched (an empty list is allowed), and raises SEInferenceAnswerInvalidConventions for None, a bool, a string, a mapping or any other value that is not a list. A missing value raises pydantic.ValidationError. Package hscaffold.model.module.adoption.inference.answer.exception (src/hscaffold/model/module/adoption/inference/answer/exception/__init__.py) re-exports, in a sorted __all__, SEInferenceAnswerInvalidConventions and SEInvalidInferenceAnswerException. Both are defined in src/hscaffold/model/module/adoption/inference/answer/exception/inference_answer_exceptions.py: class SEInvalidInferenceAnswerException(hscaffold.core.exception.SEInvalidModelException) first, then class SEInferenceAnswerInvalidConventions(SEInvalidInferenceAnswerException). src/hscaffold/model/module/adoption/inference/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the PersonaAnswer model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/qa/persona/answer/test_answer.py"
    ],
    "brief": "Write the tests of the new answer model of the persona agent, the structured answer that the one-shot call validates for the `persona-writer` kind (REQ-T06-20 criteria 3 and 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; REQ-T06-21: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md). Write one `TestPersonaAnswer` class with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`).\n- `personas` is required.\n- `denied` defaults to an empty list, `None` becomes the default, and its paths are stripped with blank ones dropped.\n- Parametrize the refused values of each field, asserting `SEPersonaAnswerInvalidPersonas` or `SEPersonaAnswerInvalidDenied`. For `personas`: None, a bool, a string, a mapping, and a list holding a string. For `denied`: a bool, a string, a mapping, and a list holding an int.\n\nDo not write the model. Follow the Tests section of AGENT.md.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.qa.persona.answer.answer (src/hscaffold/model/module/qa/persona/answer/answer.py): class PersonaAnswer(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). Field personas: List[Dict[str, JsonValue]] = Field(description=\"The persona records the agent drew, validated later by PersonaRoster.\"), required and with no default. Validator @field_validator(\"personas\", mode=\"before\") def validate_personas(cls, value: JsonValue) -> JsonValue: accepts a list or a tuple whose every item is a mapping, returned as a list, and raises SEPersonaAnswerInvalidPersonas for None, a bool, a string, a mapping, or a list holding an item that is not a mapping. Field denied: List[str] = Field(default=[], description=\"The paths of every read that was refused.\"). Validator @field_validator(\"denied\", mode=\"before\") def validate_denied(cls, value: JsonValue) -> List[str]: turns None into [], strips each string and drops the blank ones, and raises SEPersonaAnswerInvalidDenied for a bool, a string, a mapping, or a list holding an item that is not a string. A missing personas raises pydantic.ValidationError. Package hscaffold.model.module.qa.persona.answer.exception (src/hscaffold/model/module/qa/persona/answer/exception/__init__.py) re-exports, in a sorted __all__, SEInvalidPersonaAnswerException, SEPersonaAnswerInvalidDenied and SEPersonaAnswerInvalidPersonas. All three are defined in src/hscaffold/model/module/qa/persona/answer/exception/persona_answer_exceptions.py: class SEInvalidPersonaAnswerException(hscaffold.core.exception.SEInvalidModelException) first, then class SEPersonaAnswerInvalidDenied(SEInvalidPersonaAnswerException) and class SEPersonaAnswerInvalidPersonas(SEInvalidPersonaAnswerException). src/hscaffold/model/module/qa/persona/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.",
    "done_when": "`uv run ruff check tests/model/module/qa/persona/answer/test_answer.py` passes, and `uv run pytest tests/model/module/qa/persona/answer -n 2` fails only because `hscaffold.model.module.qa.persona.answer` does not exist yet.",
    "interface": "Module hscaffold.model.module.qa.persona.answer.answer (src/hscaffold/model/module/qa/persona/answer/answer.py): class PersonaAnswer(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). Field personas: List[Dict[str, JsonValue]] = Field(description=\"The persona records the agent drew, validated later by PersonaRoster.\"), required and with no default. Validator @field_validator(\"personas\", mode=\"before\") def validate_personas(cls, value: JsonValue) -> JsonValue: accepts a list or a tuple whose every item is a mapping, returned as a list, and raises SEPersonaAnswerInvalidPersonas for None, a bool, a string, a mapping, or a list holding an item that is not a mapping. Field denied: List[str] = Field(default=[], description=\"The paths of every read that was refused.\"). Validator @field_validator(\"denied\", mode=\"before\") def validate_denied(cls, value: JsonValue) -> List[str]: turns None into [], strips each string and drops the blank ones, and raises SEPersonaAnswerInvalidDenied for a bool, a string, a mapping, or a list holding an item that is not a string. A missing personas raises pydantic.ValidationError. Package hscaffold.model.module.qa.persona.answer.exception (src/hscaffold/model/module/qa/persona/answer/exception/__init__.py) re-exports, in a sorted __all__, SEInvalidPersonaAnswerException, SEPersonaAnswerInvalidDenied and SEPersonaAnswerInvalidPersonas. All three are defined in src/hscaffold/model/module/qa/persona/answer/exception/persona_answer_exceptions.py: class SEInvalidPersonaAnswerException(hscaffold.core.exception.SEInvalidModelException) first, then class SEPersonaAnswerInvalidDenied(SEInvalidPersonaAnswerException) and class SEPersonaAnswerInvalidPersonas(SEInvalidPersonaAnswerException). src/hscaffold/model/module/qa/persona/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of DrawingAgent on the one-shot call",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/screen/spec/agent/test_agent.py",
      "tests/module/adoption/screen/spec/agent/stand_in_tool.py",
      "tests/module/adoption/screen/spec/drawing/stand_in_tool.py",
      "tests/module/adoption/screen/spec/drawing/drawing/conftest.py",
      "tests/module/adoption/screen/spec/drawing/drawing/helpers.py",
      "tests/module/adoption/screen/spec/drawing/drawing/test_refusal.py"
    ],
    "brief": "Rewrite the tests of `DrawingAgent` for the one-shot call (REQ-T06-20 criteria 2, 3, 4 and 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criterion 7: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criteria 3, 6 and 8: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md; I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md).\n\n**Setup.** Run the stand-in AI tool through the routing, never as an adapter of the class's own: use a HarnessConfig whose ai-tools lists the stand-in's tool, `routing=AgentRouting(config, adapters={<tool>: stand_in})`, and keep the throttle, the credit and the journal under tmp_path (`MachineThrottle(None, str(root), credit=credit, folder=tmp_path / \"throttle\")`, `CreditCheck(CreditPolicy(), folder=tmp_path / \"credits\")`, `CallJournal(root, home=tmp_path / \"home\")`).\n\n**Cover:**\n- A done run whose structured result holds `page` returns the stripped page, and the request carries the agent kind `screen-drawer`.\n- `drawing_tool` returns the routed adapter, or `None` when ai-tools lists no tool.\n- A run not done raises `SEDrawingAgentFailedError` with the cause `The agent of <task> did not finish.`\n- An answer with no page raises it with `answered no page.`\n- An unavailable tool raises it with `failed.`\n- A stand-in that writes a project file raises `SEDrawingWriteRefusedError` and leaves the project unchanged.\n- The brief and the answer are never in the logs.\n\nDrop the tests of today's `_snapshot`, `IGNORED` and the adapter given to the constructor. Update the drawing-run test helpers and `test_refusal.py` only as far as the routed stand-in needs: `DrawingRun` keeps its own constructor and routes the adapter it is given to the kind. The tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). Follow the Tests section of AGENT.md, and use no `unittest.mock` and no async test (use `asyncio.run`).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.spec.agent.agent (src/hscaffold/module/adoption/screen/spec/agent/agent.py): class DrawingAgent, with no base class.\n\n**Constants and constructor**\n- KIND: ClassVar[AgentKind] = AgentKind.SCREEN_DRAWER (hscaffold.model.extension.adapter.ai.run.enums).\n- FAILED_ACTION: ClassVar[str] = \"Run the command again, and check the AI tool.\"\n- WRITE_ACTION: ClassVar[str] = \"Undo the change, keep the project unchanged during the drawing, and run the command again.\"\n- def __init__(self, root: Path, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. It stores root, routing, throttle, credit, journal and logger.\n\n**Publicly exposed methods**\n- def drawing_tool(self, config: HarnessConfig) -> Optional[AiToolAdapter]: returns (self.routing, else AgentRouting(config)).adapter_for(KIND), or None when that raises SERoutingToolMissingError.\n- async def draw(self, config: HarnessConfig, task_id: str, brief: str) -> str: makes one call, OneShotAgentFactory(KIND, task_id, brief, DrawingAnswer, config, root, routing=self.routing, throttle=self.throttle, credit=self.credit, journal=self.journal).create(), and awaits execute() under AsyncCallGuard decorators. It returns call.answer.page.\n\n**What draw raises**\n- SEDrawingAgentFailedError(f\"The agent of {task_id} failed.\", FAILED_ACTION) from SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable.\n- SEDrawingAgentFailedError(f\"The agent of {task_id} did not finish.\", FAILED_ACTION) from SEAgentNotDone.\n- SEDrawingAgentFailedError(f\"The agent of {task_id} answered no page.\", FAILED_ACTION) from SEAgentAnswerInvalid.\n- SEDrawingWriteRefusedError(<the call's cause>, WRITE_ACTION) from SEAgentWriteRefused.\n\nSEDrawingAgentFailedError and SEDrawingWriteRefusedError come from hscaffold.module.adoption.screen.spec.exception, unchanged. DrawingAnswer comes from hscaffold.model.module.adoption.screen.answer.answer (field page: str, stripped and required).\n\n**Removed:** TIMEOUT_S, IGNORED, the adapter and lookup attributes and parameters, _snapshot and _refuse_writes. The class names no AgentRequest, AgentRun, AgentRunFactory, AgentRunRequestBuilder, AgentTier or AgentTool, and has no try/except of SEAgentRunError.\n\n**Caller:** DrawingRun of hscaffold.module.adoption.screen.spec.drawing.drawing keeps its constructor. It builds DrawingAgent(self.root, routing), where routing is AgentRouting(config, adapters={AgentRouting(config).tool_for(AgentKind.SCREEN_DRAWER): self.adapter}) when self.adapter is given, else AgentRouting(config, lookup=self.lookup). It calls agent.draw(config, task_id, brief) where it called agent.draw(adapter, task_id, brief).\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing, with tool_for(kind) and adapter_for(kind).\n- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.\n- MachineThrottle of hscaffold.engine.orchestrator.limit.throttle.throttle, CreditCheck of hscaffold.engine.orchestrator.limit.credit.check and CallJournal of hscaffold.engine.orchestrator.run.journal.call.call.\n- SEAgentAnswerInvalid, SEAgentNotDone, SEAgentOutputUnreadable, SEAgentTimeout and SEAgentUnavailable of hscaffold.engine.orchestrator.run.agent.exception.\n- SEAgentWriteRefused of hscaffold.engine.orchestrator.worktree.scratch.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard: one attempt per guard, since the retries are the call's (agent.default).",
    "done_when": "`uv run ruff check tests/module/adoption/screen/spec` passes, and `uv run pytest tests/module/adoption/screen/spec/agent -n 2` fails only on the interface below not being built yet (the new `draw(config, task_id, brief)` signature, the `routing` parameter, `KIND`).",
    "interface": "Module hscaffold.module.adoption.screen.spec.agent.agent (src/hscaffold/module/adoption/screen/spec/agent/agent.py): class DrawingAgent, with no base class.\n\n**Constants and constructor**\n- KIND: ClassVar[AgentKind] = AgentKind.SCREEN_DRAWER (hscaffold.model.extension.adapter.ai.run.enums).\n- FAILED_ACTION: ClassVar[str] = \"Run the command again, and check the AI tool.\"\n- WRITE_ACTION: ClassVar[str] = \"Undo the change, keep the project unchanged during the drawing, and run the command again.\"\n- def __init__(self, root: Path, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. It stores root, routing, throttle, credit, journal and logger.\n\n**Publicly exposed methods**\n- def drawing_tool(self, config: HarnessConfig) -> Optional[AiToolAdapter]: returns (self.routing, else AgentRouting(config)).adapter_for(KIND), or None when that raises SERoutingToolMissingError.\n- async def draw(self, config: HarnessConfig, task_id: str, brief: str) -> str: makes one call, OneShotAgentFactory(KIND, task_id, brief, DrawingAnswer, config, root, routing=self.routing, throttle=self.throttle, credit=self.credit, journal=self.journal).create(), and awaits execute() under AsyncCallGuard decorators. It returns call.answer.page.\n\n**What draw raises**\n- SEDrawingAgentFailedError(f\"The agent of {task_id} failed.\", FAILED_ACTION) from SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable.\n- SEDrawingAgentFailedError(f\"The agent of {task_id} did not finish.\", FAILED_ACTION) from SEAgentNotDone.\n- SEDrawingAgentFailedError(f\"The agent of {task_id} answered no page.\", FAILED_ACTION) from SEAgentAnswerInvalid.\n- SEDrawingWriteRefusedError(<the call's cause>, WRITE_ACTION) from SEAgentWriteRefused.\n\nSEDrawingAgentFailedError and SEDrawingWriteRefusedError come from hscaffold.module.adoption.screen.spec.exception, unchanged. DrawingAnswer comes from hscaffold.model.module.adoption.screen.answer.answer (field page: str, stripped and required).\n\n**Removed:** TIMEOUT_S, IGNORED, the adapter and lookup attributes and parameters, _snapshot and _refuse_writes. The class names no AgentRequest, AgentRun, AgentRunFactory, AgentRunRequestBuilder, AgentTier or AgentTool, and has no try/except of SEAgentRunError.\n\n**Caller:** DrawingRun of hscaffold.module.adoption.screen.spec.drawing.drawing keeps its constructor. It builds DrawingAgent(self.root, routing), where routing is AgentRouting(config, adapters={AgentRouting(config).tool_for(AgentKind.SCREEN_DRAWER): self.adapter}) when self.adapter is given, else AgentRouting(config, lookup=self.lookup). It calls agent.draw(config, task_id, brief) where it called agent.draw(adapter, task_id, brief).\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing, with tool_for(kind) and adapter_for(kind).\n- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.\n- MachineThrottle of hscaffold.engine.orchestrator.limit.throttle.throttle, CreditCheck of hscaffold.engine.orchestrator.limit.credit.check and CallJournal of hscaffold.engine.orchestrator.run.journal.call.call.\n- SEAgentAnswerInvalid, SEAgentNotDone, SEAgentOutputUnreadable, SEAgentTimeout and SEAgentUnavailable of hscaffold.engine.orchestrator.run.agent.exception.\n- SEAgentWriteRefused of hscaffold.engine.orchestrator.worktree.scratch.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard: one attempt per guard, since the retries are the call's (agent.default).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of ConventionInference on the one-shot call",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/inference/inference/conftest.py",
      "tests/module/adoption/inference/inference/helpers.py",
      "tests/module/adoption/inference/inference/test_merge.py",
      "tests/module/adoption/inference/inference/test_proposal.py",
      "tests/module/adoption/inference/inference/test_refusal.py",
      "tests/module/adoption/inference/inference/test_retry.py",
      "tests/module/adoption/inference/fake/tool.py",
      "tests/module/adoption/inference/answer/test_answer.py",
      "tests/module/adoption/inference/exception/test_inference_errors.py",
      "tests/module/adoption/inference/request/test_request.py"
    ],
    "brief": "Rewrite the tests of the convention inference for the one-shot call (REQ-T06-20 criteria 3 to 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criteria 3, 6 and 8: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).\n\n**Folder limit.** tests/module/adoption/inference/inference/ is at 5 of 5 Python files: add no file there, and only change the existing ones.\n\n**Setup.** Keep the throttle, the credit and the journal under tmp_path through the constructor's `throttle`, `credit` and `journal`. Keep the fake tool, or pass the stand-in through `routing`.\n\n**Cover:**\n- A structured `conventions` answer gives proposed rules as today.\n- An answer the call refuses twice (output unreadable or refused by InferenceAnswer) skips with `skip_reason` `The answer of <tool> was not structured data.`, after the call's two attempts.\n- An unavailable tool skips with `<tool> is not available. Install <tool> and sign in.`\n- A timeout sets `incomplete` and skips with `The run of <tool> timed out.`\n- A run not done skips with `The run of <tool> failed, so its output was discarded.`\n- A stand-in that writes a project file raises `SEAgentWriteRefused`, which is the call's check, and the inference no longer records the folder before and after.\n- The prompt and the answer are never logged.\n\nRewrite `test_answer.py` for `InferenceAnswerReader.read(answer: InferenceAnswer)`: it keeps the valid conventions in order and drops the invalid items. Rewrite `test_inference_errors.py` for the errors of the interface: the three new ones, and no `SEInferenceFolderChangedError` or `SEInferenceToolRefusedError`. Delete `tests/module/adoption/inference/request/test_request.py`, because InferenceRequest goes. The tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). Follow the Tests section of AGENT.md, with no mocks and no async tests.\n\nInterface (the tests and the code meet on it): **ConventionInference**\nModule hscaffold.module.adoption.inference.inference.inference (src/hscaffold/module/adoption/inference/inference/inference.py): class ConventionInference, with no base class.\n- KIND: ClassVar[AgentKind] = AgentKind.CONVENTION_ANALYST.\n- TASK_ID: ClassVar[str], the task id today's InferenceRequest gives the run.\n- def __init__(self, root: Path, adapter: AiToolAdapter, config: InferenceConfig, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: root, adapter (the tool InferenceToolChoice chose), config, routing, throttle, credit, journal, skip_reason: Optional[str] = None, incomplete: bool = False, logger.\n- async def infer(self, scan: Optional[ScanResult], rules: Sequence[ExtractedRule]) -> List[ExtractedRule]:\n  - It builds brief = InferenceBrief().build(scan, rules).\n  - It makes one call, OneShotAgentFactory(KIND, TASK_ID, brief, InferenceAnswer, harness, root, routing=..., throttle=..., credit=..., journal=...).create(). harness is the smallest valid HarnessConfig whose ai-tools lists adapter.ID. The routing is self.routing, else AgentRouting(harness, adapters={adapter.ID: adapter}).\n  - It maps the call's errors with AsyncCallGuard decorators: SEAgentUnavailable to SEInferenceAgentUnavailableError, SEAgentTimeout to SEInferenceTimeoutError, SEAgentNotDone to SEInferenceRunFailedError, and SEAgentOutputUnreadable and SEAgentAnswerInvalid to SEInferenceAnswerUnreadableError.\n  - It catches those of its own family to set skip_reason to today's sentence (name = adapter.DISPLAY_NAME): \"{name} is not available. Install {name} and sign in.\"; \"The run of {name} timed out.\" with incomplete = True; \"The run of {name} failed, so its output was discarded.\"; \"The answer of {name} was not structured data.\". It then returns list(rules).\n  - On an answer, it returns InferredRuleMaker(adapter.ID).make(EvidenceCheck(root).keep(InferenceAnswerReader().read(call.answer)), rules).\n  - Raises: SEAgentWriteRefused (passed unchanged) when the agent changed the project, and SEScratchUnavailableError or SEScratchFolderOutsideError from the call. It no longer raises SEInferenceFolderChangedError or SEInferenceToolRefusedError.\n- **Removed:** RETRIES, _ask, _check_unchanged, and every use of FolderDigest, AgentRequest, AgentRunFactory and AgentStatus.\n\n**InferenceAnswerReader**\nModule hscaffold.module.adoption.inference.answer.answer: class InferenceAnswerReader.\n- def __init__(self, logger: Optional[Logger] = None) -> None.\n- def read(self, answer: InferenceAnswer) -> List[InferredConvention]: returns the items of answer.conventions that InferredConvention.model_validate accepts, in order, and logs each dropped index at WARNING. It raises nothing.\n- ANSWER_KEY, ACTION and _answer are removed.\n\n**Errors**\nModule hscaffold.module.adoption.inference.exception.inference_errors: class SEInferenceError(SEAdoptionError) first, then SEInferenceAgentUnavailableError, SEInferenceAnswerUnreadableError, SEInferenceRunFailedError and SEInferenceTimeoutError, each a subclass of SEInferenceError with EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and the constructor (cause: str, action: str). SEInferenceFolderChangedError and SEInferenceToolRefusedError are removed. The package hscaffold.module.adoption.inference.exception re-exports the five in a sorted __all__.\n\n**Removed package:** hscaffold.module.adoption.inference.request (InferenceRequest).\n\n**Models used**\n- InferenceAnswer of hscaffold.model.module.adoption.inference.answer.answer (conventions: List[JsonValue], required).\n- InferenceConfig of hscaffold.model.module.adoption.inference.config.config, InferredConvention of hscaffold.model.module.adoption.inference.convention.convention, ExtractedRule of hscaffold.model.module.adoption.rule.rule and ScanResult of hscaffold.model.module.adoption.scan.result.result.\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.\n- MachineThrottle of hscaffold.engine.orchestrator.limit.throttle.throttle, CreditCheck of hscaffold.engine.orchestrator.limit.credit.check and CallJournal(project, home=None) of hscaffold.engine.orchestrator.run.journal.call.call.\n- SEAgentAnswerInvalid, SEAgentNotDone, SEAgentOutputUnreadable, SEAgentTimeout and SEAgentUnavailable of hscaffold.engine.orchestrator.run.agent.exception.\n- SEAgentWriteRefused and SEScratchUnavailableError of hscaffold.engine.orchestrator.worktree.scratch.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.",
    "done_when": "`uv run ruff check tests/module/adoption/inference` passes, tests/module/adoption/inference/request/test_request.py is deleted, and `uv run pytest tests/module/adoption/inference -n 2` fails only on the interface below not being built yet.",
    "interface": "**ConventionInference**\nModule hscaffold.module.adoption.inference.inference.inference (src/hscaffold/module/adoption/inference/inference/inference.py): class ConventionInference, with no base class.\n- KIND: ClassVar[AgentKind] = AgentKind.CONVENTION_ANALYST.\n- TASK_ID: ClassVar[str], the task id today's InferenceRequest gives the run.\n- def __init__(self, root: Path, adapter: AiToolAdapter, config: InferenceConfig, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: root, adapter (the tool InferenceToolChoice chose), config, routing, throttle, credit, journal, skip_reason: Optional[str] = None, incomplete: bool = False, logger.\n- async def infer(self, scan: Optional[ScanResult], rules: Sequence[ExtractedRule]) -> List[ExtractedRule]:\n  - It builds brief = InferenceBrief().build(scan, rules).\n  - It makes one call, OneShotAgentFactory(KIND, TASK_ID, brief, InferenceAnswer, harness, root, routing=..., throttle=..., credit=..., journal=...).create(). harness is the smallest valid HarnessConfig whose ai-tools lists adapter.ID. The routing is self.routing, else AgentRouting(harness, adapters={adapter.ID: adapter}).\n  - It maps the call's errors with AsyncCallGuard decorators: SEAgentUnavailable to SEInferenceAgentUnavailableError, SEAgentTimeout to SEInferenceTimeoutError, SEAgentNotDone to SEInferenceRunFailedError, and SEAgentOutputUnreadable and SEAgentAnswerInvalid to SEInferenceAnswerUnreadableError.\n  - It catches those of its own family to set skip_reason to today's sentence (name = adapter.DISPLAY_NAME): \"{name} is not available. Install {name} and sign in.\"; \"The run of {name} timed out.\" with incomplete = True; \"The run of {name} failed, so its output was discarded.\"; \"The answer of {name} was not structured data.\". It then returns list(rules).\n  - On an answer, it returns InferredRuleMaker(adapter.ID).make(EvidenceCheck(root).keep(InferenceAnswerReader().read(call.answer)), rules).\n  - Raises: SEAgentWriteRefused (passed unchanged) when the agent changed the project, and SEScratchUnavailableError or SEScratchFolderOutsideError from the call. It no longer raises SEInferenceFolderChangedError or SEInferenceToolRefusedError.\n- **Removed:** RETRIES, _ask, _check_unchanged, and every use of FolderDigest, AgentRequest, AgentRunFactory and AgentStatus.\n\n**InferenceAnswerReader**\nModule hscaffold.module.adoption.inference.answer.answer: class InferenceAnswerReader.\n- def __init__(self, logger: Optional[Logger] = None) -> None.\n- def read(self, answer: InferenceAnswer) -> List[InferredConvention]: returns the items of answer.conventions that InferredConvention.model_validate accepts, in order, and logs each dropped index at WARNING. It raises nothing.\n- ANSWER_KEY, ACTION and _answer are removed.\n\n**Errors**\nModule hscaffold.module.adoption.inference.exception.inference_errors: class SEInferenceError(SEAdoptionError) first, then SEInferenceAgentUnavailableError, SEInferenceAnswerUnreadableError, SEInferenceRunFailedError and SEInferenceTimeoutError, each a subclass of SEInferenceError with EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and the constructor (cause: str, action: str). SEInferenceFolderChangedError and SEInferenceToolRefusedError are removed. The package hscaffold.module.adoption.inference.exception re-exports the five in a sorted __all__.\n\n**Removed package:** hscaffold.module.adoption.inference.request (InferenceRequest).\n\n**Models used**\n- InferenceAnswer of hscaffold.model.module.adoption.inference.answer.answer (conventions: List[JsonValue], required).\n- InferenceConfig of hscaffold.model.module.adoption.inference.config.config, InferredConvention of hscaffold.model.module.adoption.inference.convention.convention, ExtractedRule of hscaffold.model.module.adoption.rule.rule and ScanResult of hscaffold.model.module.adoption.scan.result.result.\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.\n- MachineThrottle of hscaffold.engine.orchestrator.limit.throttle.throttle, CreditCheck of hscaffold.engine.orchestrator.limit.credit.check and CallJournal(project, home=None) of hscaffold.engine.orchestrator.run.journal.call.call.\n- SEAgentAnswerInvalid, SEAgentNotDone, SEAgentOutputUnreadable, SEAgentTimeout and SEAgentUnavailable of hscaffold.engine.orchestrator.run.agent.exception.\n- SEAgentWriteRefused and SEScratchUnavailableError of hscaffold.engine.orchestrator.worktree.scratch.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of PersonaAgent on the one-shot call",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/persona/agent/test_agent.py",
      "tests/module/qa/persona/fake/adapter.py",
      "tests/module/qa/persona/flow/conftest.py",
      "tests/module/qa/persona/flow/helpers.py",
      "tests/module/qa/persona/flow/test_flow.py",
      "tests/module/qa/persona/flow/test_refusal.py",
      "tests/module/qa/persona/flow/test_rerun.py"
    ],
    "brief": "Rewrite the tests of `PersonaAgent` for the one-shot call (REQ-T06-20 criteria 3 to 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criterion 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).\n\n**The fake adapter.** Change it to answer a structured result `{personas: [...], denied: [...]}` instead of YAML text.\n\n**Setup.** Reach the agent through `routing=AgentRouting(config, adapters={<tool>: fake})`, with the throttle, the credit and the journal under tmp_path.\n\n**Cover:**\n- A valid answer gives a PersonaDraw with the roster's valid records and refusals, and the stripped denied paths, each logged at WARNING.\n- `attempts` is 1 after a first valid answer, and 2 after one refused answer and then a valid one.\n- Two refused answers, or two runs not done, raise `SEPersonaOutputInvalid` whose cause starts with `agent-output-invalid: no valid answer after 2 attempts.`\n- The request carries the kind `persona-writer`.\n- Neither the prompt nor the answer is logged.\n\nDrop the tests of `parse`, of the retry prompt and of `TIER`. Update the flow tests only as far as the structured answer of the fake needs. PersonaFlow keeps its constructor and still prints `SEPersonaToolMissing` when no tool is configured, with the same messages and exit codes. The tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). Follow the Tests section of AGENT.md, with no mocks and no async tests.\n\nInterface (the tests and the code meet on it): **PersonaAgent**\nModule hscaffold.module.qa.persona.agent.agent (src/hscaffold/module/qa/persona/agent/agent.py): class PersonaAgent, with no base class.\n- KIND: ClassVar[AgentKind] = AgentKind.PERSONA_WRITER.\n- TASK_ID: ClassVar[str] = \"qa-personas\".\n- INVALID_REPORT: ClassVar[str] = \"agent-output-invalid\".\n- ACTION: ClassVar[str] = \"Run the command again, and check the AI tool.\"\n- PROMPT: ClassVar[str]: the brief. It gives today's instructions, but its answer line reads \"Answer with one structured result and nothing else.\" and it names the keys \"personas\" and \"denied\" as today.\n- def __init__(self, roster: PersonaRoster, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: roster, routing, throttle, credit, journal, attempts: int = 0, logger.\n- async def draw(self, config: HarnessConfig, folder: Path) -> PersonaDraw:\n  - It makes one call, OneShotAgentFactory(KIND, TASK_ID, PROMPT, PersonaAnswer, config, folder, routing=..., throttle=..., credit=..., journal=...).create(), with the exported folder as the call's project.\n  - It sets attempts to call.attempts, after a failure too.\n  - It logs each answer.denied path at WARNING.\n  - It returns PersonaDraw(personas=valid, refusals=refusals, denied=answer.denied), where valid, refusals = roster.validate(answer.personas).\n  - Raises SEPersonaOutputInvalid(f\"{INVALID_REPORT}: no valid answer after {n} attempts.\", ACTION) from SEAgentNotDone or SEAgentAnswerInvalid, through an AsyncCallGuard, where n = RetryPolicyFile().policy(OneShotAgent.POLICY).attempts. SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable, SEAgentWriteRefused and SERoutingToolMissingError pass unchanged.\n- **Removed:** TIER, TIMEOUT_S, ATTEMPTS_MAX, PERSONAS_KEY, DENIED_KEY, RETRY, the adapter attribute and parameter, _invalid, _request and parse.\n- SEPersonaOutputInvalid comes from hscaffold.module.qa.persona.exception, unchanged.\n\n**Caller**\nPersonaFlow of hscaffold.module.qa.persona.flow keeps its constructor and its _adapter_for(config) check, which raises SEPersonaToolMissing. Its _draw(bundle: SpecBundle, config: HarnessConfig, roster: PersonaRoster) -> PersonaDraw exports the specifications as today and returns asyncio.run(PersonaAgent(roster, routing=routing, journal=CallJournal(self.root)).draw(config, export)). routing is AgentRouting(config, adapters={AgentRouting(config).tool_for(AgentKind.PERSONA_WRITER): self.adapter}) when self.adapter is given, else AgentRouting(config, lookup=self.lookup).\n\n**Models used:** PersonaAnswer of hscaffold.model.module.qa.persona.answer.answer (personas: List[Dict[str, JsonValue]] required; denied: List[str] = []), PersonaDraw of hscaffold.model.module.qa.persona.draw.draw and PersonaRoster of hscaffold.module.qa.persona.roster.roster.\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.\n- OneShotAgent.POLICY (\"agent.default\") of hscaffold.engine.orchestrator.run.agent.call.call.\n- RetryPolicyFile().policy(key) of hscaffold.core.call.policy.file, which returns a RetryPolicy with attempts.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.\n- MachineThrottle, CreditCheck and CallJournal(project, home=None).\n- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.",
    "done_when": "`uv run ruff check tests/module/qa/persona` passes, and `uv run pytest tests/module/qa/persona -n 2` fails only on the interface below not being built yet.",
    "interface": "**PersonaAgent**\nModule hscaffold.module.qa.persona.agent.agent (src/hscaffold/module/qa/persona/agent/agent.py): class PersonaAgent, with no base class.\n- KIND: ClassVar[AgentKind] = AgentKind.PERSONA_WRITER.\n- TASK_ID: ClassVar[str] = \"qa-personas\".\n- INVALID_REPORT: ClassVar[str] = \"agent-output-invalid\".\n- ACTION: ClassVar[str] = \"Run the command again, and check the AI tool.\"\n- PROMPT: ClassVar[str]: the brief. It gives today's instructions, but its answer line reads \"Answer with one structured result and nothing else.\" and it names the keys \"personas\" and \"denied\" as today.\n- def __init__(self, roster: PersonaRoster, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: roster, routing, throttle, credit, journal, attempts: int = 0, logger.\n- async def draw(self, config: HarnessConfig, folder: Path) -> PersonaDraw:\n  - It makes one call, OneShotAgentFactory(KIND, TASK_ID, PROMPT, PersonaAnswer, config, folder, routing=..., throttle=..., credit=..., journal=...).create(), with the exported folder as the call's project.\n  - It sets attempts to call.attempts, after a failure too.\n  - It logs each answer.denied path at WARNING.\n  - It returns PersonaDraw(personas=valid, refusals=refusals, denied=answer.denied), where valid, refusals = roster.validate(answer.personas).\n  - Raises SEPersonaOutputInvalid(f\"{INVALID_REPORT}: no valid answer after {n} attempts.\", ACTION) from SEAgentNotDone or SEAgentAnswerInvalid, through an AsyncCallGuard, where n = RetryPolicyFile().policy(OneShotAgent.POLICY).attempts. SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable, SEAgentWriteRefused and SERoutingToolMissingError pass unchanged.\n- **Removed:** TIER, TIMEOUT_S, ATTEMPTS_MAX, PERSONAS_KEY, DENIED_KEY, RETRY, the adapter attribute and parameter, _invalid, _request and parse.\n- SEPersonaOutputInvalid comes from hscaffold.module.qa.persona.exception, unchanged.\n\n**Caller**\nPersonaFlow of hscaffold.module.qa.persona.flow keeps its constructor and its _adapter_for(config) check, which raises SEPersonaToolMissing. Its _draw(bundle: SpecBundle, config: HarnessConfig, roster: PersonaRoster) -> PersonaDraw exports the specifications as today and returns asyncio.run(PersonaAgent(roster, routing=routing, journal=CallJournal(self.root)).draw(config, export)). routing is AgentRouting(config, adapters={AgentRouting(config).tool_for(AgentKind.PERSONA_WRITER): self.adapter}) when self.adapter is given, else AgentRouting(config, lookup=self.lookup).\n\n**Models used:** PersonaAnswer of hscaffold.model.module.qa.persona.answer.answer (personas: List[Dict[str, JsonValue]] required; denied: List[str] = []), PersonaDraw of hscaffold.model.module.qa.persona.draw.draw and PersonaRoster of hscaffold.module.qa.persona.roster.roster.\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.\n- OneShotAgent.POLICY (\"agent.default\") of hscaffold.engine.orchestrator.run.agent.call.call.\n- RetryPolicyFile().policy(key) of hscaffold.core.call.policy.file, which returns a RetryPolicy with attempts.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.\n- MachineThrottle, CreditCheck and CallJournal(project, home=None).\n- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of ScenarioCompilerAgent on the one-shot call",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/scenario/agent/test_agent.py",
      "tests/module/qa/scenario/agent/stand_in_adapter.py",
      "tests/module/qa/scenario/run/run/test_answer.py"
    ],
    "brief": "Rewrite the tests of `ScenarioCompilerAgent` for the one-shot call (REQ-T06-20 criteria 2 to 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criterion 5: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).\n\n**Setup.** Reach the stand-in through `routing=AgentRouting(config, adapters={<tool>: stand_in})`, with the throttle, the credit and the journal under tmp_path.\n\n**Cover:**\n- `prompt` fills the template as today.\n- A done run with a structured answer returns a ScenarioAnswer, and the request carries the kind `scenario-writer`, which has no tool.\n- A run not done raises `SEScenarioAnswerInvalid` with the cause `The compiler agent of <id> gave no usable answer.`\n- A refused answer raises it with `gave an invalid answer.`\n- No tool in ai-tools raises `SEScenarioToolMissing` with `The configuration lists no AI tool.`\n- The prompt and the answer are never logged.\n\nDrop the tests of `request`, `adapter_for`, `answer` and `TIER`. In `tests/module/qa/scenario/run/run/test_answer.py`, build the agent with the stand-in through `routing=` instead of the second positional adapter, and keep its assertions. The tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). Follow the Tests section of AGENT.md, with no mocks and no async tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.qa.scenario.agent.agent (src/hscaffold/module/qa/scenario/agent/agent.py): class ScenarioCompilerAgent, with no base class.\n\n**Constants and constructor**\n- KIND: ClassVar[AgentKind] = AgentKind.SCENARIO_WRITER.\n- OWNER: ClassVar[str] = \"qa\".\n- TEMPLATE: ClassVar[str] = \"scenario-compiler.md\".\n- ACTION: ClassVar[str] = \"Run the command again, and check the AI tool.\"\n- def __init__(self, spec_folder: Path, routing: Optional[AgentRouting] = None, template: Optional[Path] = None, project: Optional[Path] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: spec_folder, routing, template (the shipped template by default, as today), project (the project of the call, spec_folder when None), throttle, credit, journal, logger.\n\n**Publicly exposed methods**\n- def prompt(self, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]) -> str: unchanged. Raises SETemplateVariableMissing.\n- async def ask(self, config: HarnessConfig, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]) -> ScenarioAnswer: makes one call, OneShotAgentFactory(KIND, spec_id, self.prompt(...), ScenarioAnswer, config, project, routing=..., throttle=..., credit=..., journal=...).create(), and returns call.answer.\n\n**What ask raises, through AsyncCallGuard decorators**\n- SEScenarioAnswerInvalid(f\"The compiler agent of {spec_id} gave no usable answer.\", ACTION) from SEAgentNotDone.\n- SEScenarioAnswerInvalid(f\"The compiler agent of {spec_id} gave an invalid answer.\", ACTION) from SEAgentAnswerInvalid.\n- SEScenarioToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\") from SERoutingToolMissingError.\n- SETemplateVariableMissing.\n- SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable and SEAgentWriteRefused pass unchanged.\n\nSEScenarioAnswerInvalid and SEScenarioToolMissing come from hscaffold.module.qa.scenario.exception, unchanged.\n\n**Removed:** TIMEOUT_S, TIER, the adapter and lookup attributes and parameters, request, adapter_for and answer.\n\n**Caller:** ScenarioRun of hscaffold.module.qa.scenario.run.run is unchanged (ScenarioCompilerAgent(spec_folder)).\n\n**Models used:** ScenarioAnswer of hscaffold.model.module.qa.scenario.answer.answer and QaPersona of hscaffold.model.module.qa.persona.persona.\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.\n- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.\n- MachineThrottle, CreditCheck and CallJournal(project, home=None).\n- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.",
    "done_when": "`uv run ruff check tests/module/qa/scenario` passes, and `uv run pytest tests/module/qa/scenario/agent tests/module/qa/scenario/run -n 2` fails only on the interface below not being built yet.",
    "interface": "Module hscaffold.module.qa.scenario.agent.agent (src/hscaffold/module/qa/scenario/agent/agent.py): class ScenarioCompilerAgent, with no base class.\n\n**Constants and constructor**\n- KIND: ClassVar[AgentKind] = AgentKind.SCENARIO_WRITER.\n- OWNER: ClassVar[str] = \"qa\".\n- TEMPLATE: ClassVar[str] = \"scenario-compiler.md\".\n- ACTION: ClassVar[str] = \"Run the command again, and check the AI tool.\"\n- def __init__(self, spec_folder: Path, routing: Optional[AgentRouting] = None, template: Optional[Path] = None, project: Optional[Path] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: spec_folder, routing, template (the shipped template by default, as today), project (the project of the call, spec_folder when None), throttle, credit, journal, logger.\n\n**Publicly exposed methods**\n- def prompt(self, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]) -> str: unchanged. Raises SETemplateVariableMissing.\n- async def ask(self, config: HarnessConfig, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]) -> ScenarioAnswer: makes one call, OneShotAgentFactory(KIND, spec_id, self.prompt(...), ScenarioAnswer, config, project, routing=..., throttle=..., credit=..., journal=...).create(), and returns call.answer.\n\n**What ask raises, through AsyncCallGuard decorators**\n- SEScenarioAnswerInvalid(f\"The compiler agent of {spec_id} gave no usable answer.\", ACTION) from SEAgentNotDone.\n- SEScenarioAnswerInvalid(f\"The compiler agent of {spec_id} gave an invalid answer.\", ACTION) from SEAgentAnswerInvalid.\n- SEScenarioToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\") from SERoutingToolMissingError.\n- SETemplateVariableMissing.\n- SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable and SEAgentWriteRefused pass unchanged.\n\nSEScenarioAnswerInvalid and SEScenarioToolMissing come from hscaffold.module.qa.scenario.exception, unchanged.\n\n**Removed:** TIMEOUT_S, TIER, the adapter and lookup attributes and parameters, request, adapter_for and answer.\n\n**Caller:** ScenarioRun of hscaffold.module.qa.scenario.run.run is unchanged (ScenarioCompilerAgent(spec_folder)).\n\n**Models used:** ScenarioAnswer of hscaffold.model.module.qa.scenario.answer.answer and QaPersona of hscaffold.model.module.qa.persona.persona.\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.\n- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.\n- MachineThrottle, CreditCheck and CallJournal(project, home=None).\n- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of TriageAgent on the one-shot call",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/verdict/triage/agent/test_agent.py",
      "tests/module/qa/verdict/triage/agent/stand_in_adapter.py",
      "tests/module/qa/verdict/triage/test_triage.py",
      "tests/module/qa/verdict/run/stand_in_agent.py"
    ],
    "brief": "Rewrite the tests of `TriageAgent` for the one-shot call (REQ-T06-20 criteria 2 to 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criteria 2 and 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).\n\n**Setup.** Reach the stand-in through `routing=AgentRouting(config, adapters={<tool>: stand_in})`, with the throttle, the credit and the journal under tmp_path.\n\n**Cover:**\n- `prompt(candidate)` fills today's prompt.\n- A valid answer returns the TriageAnswer, `attempts` is 1, and the request carries the kind `qa-triager`.\n- A refused answer and then a valid one return the answer with `attempts` 2.\n- Two runs not done, or two refused answers, raise `SEVerdictTriageInvalid` with the cause `The triage agent of <id> gave no valid answer.`\n- An answer for another candidate raises it with `answered for another candidate.`\n- An answer citing an unknown specification ID, when known_ids is given, raises it with `gave an invalid answer.`\n- No tool in ai-tools raises `SEVerdictToolMissing`.\n- The prompt and the answer are never logged.\n\nDrop the tests of `request`, `adapter_for`, `answer`, the retry prompt and `TIER`. In `tests/module/qa/verdict/triage/test_triage.py`, build `TriageAgent(tmp_path, routing=...)` instead of the positional adapter. Keep `CannedTriageAgent` of `tests/module/qa/verdict/run/stand_in_agent.py` a working subclass of the new constructor. The tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). Follow the Tests section of AGENT.md, with no mocks and no async tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.qa.verdict.triage.agent.agent (src/hscaffold/module/qa/verdict/triage/agent/agent.py): class TriageAgent, with no base class.\n\n**Constants and constructor**\n- KIND: ClassVar[AgentKind] = AgentKind.QA_TRIAGER.\n- TASK_ID: ClassVar[str] = \"qa-triage\".\n- PROMPT: ClassVar[str]: today's prompt, unchanged, with the placeholders candidate, source, persona, scenario, spec_refs and evidence.\n- ACTION: ClassVar[str] = \"Run the command again, and check the AI tool.\"\n- def __init__(self, folder: Path, routing: Optional[AgentRouting] = None, project: Optional[Path] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: folder, routing, project, throttle, credit, journal, attempts: int = 0, logger.\n\n**Publicly exposed methods**\n- def prompt(self, candidate: TriageCandidate) -> str: PROMPT filled as today. The error parameter is removed.\n- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer:\n  - It makes one call, OneShotAgentFactory(KIND, f\"{TASK_ID}-{candidate.id}\", self.prompt(candidate), TriageAnswer, config, project if project else folder, folder=folder if project else None, routing=..., throttle=..., credit=..., journal=...).create().\n  - It sets attempts to call.attempts, after a failure too.\n  - It checks that answer.candidate == candidate.id. When known_ids is given, it validates the answer again with TriageAnswer.model_validate(answer.model_dump(by_alias=True), context={QaModel.KNOWN_IDS: list(known_ids)}).\n\n**What ask raises**\n- SEVerdictTriageInvalid(f\"The triage agent of {candidate.id} gave no valid answer.\", ACTION) from SEAgentNotDone or SEAgentAnswerInvalid, through an AsyncCallGuard.\n- SEVerdictTriageInvalid(f\"The triage agent of {candidate.id} answered for another candidate.\", ACTION).\n- SEVerdictTriageInvalid(f\"The triage agent of {candidate.id} gave an invalid answer.\", ACTION) when the known ids refuse the answer, from the model's error.\n- SEVerdictToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\") from SERoutingToolMissingError, through an AsyncCallGuard.\n- SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable and SEAgentWriteRefused pass unchanged.\n\nSEVerdictTriageInvalid and SEVerdictToolMissing come from hscaffold.module.qa.verdict.exception, unchanged.\n\n**Removed:** TIER, TIMEOUT_S, ATTEMPTS_MAX, RETRY, the adapter and lookup attributes and parameters, _refusal, request, adapter_for and answer.\n\n**Callers:** VerdictRun (TriageAgent(self.folder)) and TriageStep are unchanged.\n\n**Models used:** TriageAnswer of hscaffold.model.module.qa.judge.answer.answer, TriageCandidate of hscaffold.model.module.qa.judge.candidate.candidate and QaModel (KNOWN_IDS) of hscaffold.model.module.qa.model.\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.\n- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.\n- MachineThrottle, CreditCheck and CallJournal(project, home=None).\n- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.",
    "done_when": "`uv run ruff check tests/module/qa/verdict` passes, and `uv run pytest tests/module/qa/verdict -n 2` fails only on the interface below not being built yet.",
    "interface": "Module hscaffold.module.qa.verdict.triage.agent.agent (src/hscaffold/module/qa/verdict/triage/agent/agent.py): class TriageAgent, with no base class.\n\n**Constants and constructor**\n- KIND: ClassVar[AgentKind] = AgentKind.QA_TRIAGER.\n- TASK_ID: ClassVar[str] = \"qa-triage\".\n- PROMPT: ClassVar[str]: today's prompt, unchanged, with the placeholders candidate, source, persona, scenario, spec_refs and evidence.\n- ACTION: ClassVar[str] = \"Run the command again, and check the AI tool.\"\n- def __init__(self, folder: Path, routing: Optional[AgentRouting] = None, project: Optional[Path] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: folder, routing, project, throttle, credit, journal, attempts: int = 0, logger.\n\n**Publicly exposed methods**\n- def prompt(self, candidate: TriageCandidate) -> str: PROMPT filled as today. The error parameter is removed.\n- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer:\n  - It makes one call, OneShotAgentFactory(KIND, f\"{TASK_ID}-{candidate.id}\", self.prompt(candidate), TriageAnswer, config, project if project else folder, folder=folder if project else None, routing=..., throttle=..., credit=..., journal=...).create().\n  - It sets attempts to call.attempts, after a failure too.\n  - It checks that answer.candidate == candidate.id. When known_ids is given, it validates the answer again with TriageAnswer.model_validate(answer.model_dump(by_alias=True), context={QaModel.KNOWN_IDS: list(known_ids)}).\n\n**What ask raises**\n- SEVerdictTriageInvalid(f\"The triage agent of {candidate.id} gave no valid answer.\", ACTION) from SEAgentNotDone or SEAgentAnswerInvalid, through an AsyncCallGuard.\n- SEVerdictTriageInvalid(f\"The triage agent of {candidate.id} answered for another candidate.\", ACTION).\n- SEVerdictTriageInvalid(f\"The triage agent of {candidate.id} gave an invalid answer.\", ACTION) when the known ids refuse the answer, from the model's error.\n- SEVerdictToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\") from SERoutingToolMissingError, through an AsyncCallGuard.\n- SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable and SEAgentWriteRefused pass unchanged.\n\nSEVerdictTriageInvalid and SEVerdictToolMissing come from hscaffold.module.qa.verdict.exception, unchanged.\n\n**Removed:** TIER, TIMEOUT_S, ATTEMPTS_MAX, RETRY, the adapter and lookup attributes and parameters, _refusal, request, adapter_for and answer.\n\n**Callers:** VerdictRun (TriageAgent(self.folder)) and TriageStep are unchanged.\n\n**Models used:** TriageAnswer of hscaffold.model.module.qa.judge.answer.answer, TriageCandidate of hscaffold.model.module.qa.judge.candidate.candidate and QaModel (KNOWN_IDS) of hscaffold.model.module.qa.model.\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.\n- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.\n- MachineThrottle, CreditCheck and CallJournal(project, home=None).\n- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "The DrawingAnswer model",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/adoption/screen/answer/__init__.py",
      "src/hscaffold/model/module/adoption/screen/answer/answer.py",
      "src/hscaffold/model/module/adoption/screen/answer/exception/__init__.py",
      "src/hscaffold/model/module/adoption/screen/answer/exception/drawing_answer_exceptions.py"
    ],
    "brief": "Create the answer model that the one-shot call validates the screen drawer's structured result as (REQ-T06-20 criterion 3: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md). Follow the Pydantic models, Exceptions and File shape sections of AGENT.md: a `Field(description=...)`, a `validate_page` validator in mode before with no `@classmethod`, `extra=\"forbid\"`, `frozen=True`, an exceptions package that re-exports in a sorted `__all__`, Google docstrings and British English. The model imports only pydantic, `hscaffold.model` and `hscaffold.core.exception`, and never logs (D37). Place it as docs/specs/03-technical/repository-layout.md says.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.adoption.screen.answer.answer (src/hscaffold/model/module/adoption/screen/answer/answer.py): class DrawingAnswer(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). Field page: str = Field(description=\"The specification page the agent drew, stripped.\"), required and with no default (its key is DrawingBrief.ANSWER_KEY, \"page\"). Validator @field_validator(\"page\", mode=\"before\") def validate_page(cls, value: JsonValue) -> str: returns the stripped string, and raises SEDrawingAnswerInvalidPage for None, a bool, a value that is not a string, or a blank string. A missing page raises pydantic.ValidationError. Package hscaffold.model.module.adoption.screen.answer.exception (src/hscaffold/model/module/adoption/screen/answer/exception/__init__.py) re-exports, in a sorted __all__, SEDrawingAnswerInvalidPage and SEInvalidDrawingAnswerException. Both are defined in src/hscaffold/model/module/adoption/screen/answer/exception/drawing_answer_exceptions.py: class SEInvalidDrawingAnswerException(hscaffold.core.exception.SEInvalidModelException) first, docstring \"Exception raised when an invalid DrawingAnswer is provided.\", then class SEDrawingAnswerInvalidPage(SEInvalidDrawingAnswerException), docstring \"Exception raised when an invalid ``page`` is provided.\". src/hscaffold/model/module/adoption/screen/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.",
    "done_when": "`uv run pytest tests/model/module/adoption/screen/answer -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/adoption/screen/answer` and `uv run mypy src/hscaffold/model/module/adoption/screen/answer` print no error.",
    "interface": "Module hscaffold.model.module.adoption.screen.answer.answer (src/hscaffold/model/module/adoption/screen/answer/answer.py): class DrawingAnswer(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). Field page: str = Field(description=\"The specification page the agent drew, stripped.\"), required and with no default (its key is DrawingBrief.ANSWER_KEY, \"page\"). Validator @field_validator(\"page\", mode=\"before\") def validate_page(cls, value: JsonValue) -> str: returns the stripped string, and raises SEDrawingAnswerInvalidPage for None, a bool, a value that is not a string, or a blank string. A missing page raises pydantic.ValidationError. Package hscaffold.model.module.adoption.screen.answer.exception (src/hscaffold/model/module/adoption/screen/answer/exception/__init__.py) re-exports, in a sorted __all__, SEDrawingAnswerInvalidPage and SEInvalidDrawingAnswerException. Both are defined in src/hscaffold/model/module/adoption/screen/answer/exception/drawing_answer_exceptions.py: class SEInvalidDrawingAnswerException(hscaffold.core.exception.SEInvalidModelException) first, docstring \"Exception raised when an invalid DrawingAnswer is provided.\", then class SEDrawingAnswerInvalidPage(SEInvalidDrawingAnswerException), docstring \"Exception raised when an invalid ``page`` is provided.\". src/hscaffold/model/module/adoption/screen/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The InferenceAnswer model",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/module/adoption/inference/answer/__init__.py",
      "src/hscaffold/model/module/adoption/inference/answer/answer.py",
      "src/hscaffold/model/module/adoption/inference/answer/exception/__init__.py",
      "src/hscaffold/model/module/adoption/inference/answer/exception/inference_answer_exceptions.py"
    ],
    "brief": "Create the answer model that the one-shot call validates the convention analyst's structured result as (REQ-T06-20 criterion 3: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md). The items stay raw, because `InferenceAnswerReader` still drops the invalid conventions one by one, as today. Follow the Pydantic models, Exceptions and File shape sections of AGENT.md. The model imports only pydantic, `hscaffold.model` and `hscaffold.core.exception`, and never logs (D37). Leave `FileDigest` where it is.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.adoption.inference.answer.answer (src/hscaffold/model/module/adoption/inference/answer/answer.py): class InferenceAnswer(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). Field conventions: List[JsonValue] = Field(description=\"The conventions the agent inferred, each item read one by one by InferenceAnswerReader.\"), required and with no default (its key is \"conventions\", today's InferenceAnswerReader.ANSWER_KEY). Validator @field_validator(\"conventions\", mode=\"before\") def validate_conventions(cls, value: JsonValue) -> List[JsonValue]: returns a list or a tuple as a list with its items untouched (an empty list is allowed), and raises SEInferenceAnswerInvalidConventions for None, a bool, a string, a mapping or any other value that is not a list. A missing value raises pydantic.ValidationError. Package hscaffold.model.module.adoption.inference.answer.exception (src/hscaffold/model/module/adoption/inference/answer/exception/__init__.py) re-exports, in a sorted __all__, SEInferenceAnswerInvalidConventions and SEInvalidInferenceAnswerException. Both are defined in src/hscaffold/model/module/adoption/inference/answer/exception/inference_answer_exceptions.py: class SEInvalidInferenceAnswerException(hscaffold.core.exception.SEInvalidModelException) first, then class SEInferenceAnswerInvalidConventions(SEInvalidInferenceAnswerException). src/hscaffold/model/module/adoption/inference/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.",
    "done_when": "`uv run pytest tests/model/module/adoption/inference/answer -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/adoption/inference/answer` and `uv run mypy src/hscaffold/model/module/adoption/inference/answer` print no error.",
    "interface": "Module hscaffold.model.module.adoption.inference.answer.answer (src/hscaffold/model/module/adoption/inference/answer/answer.py): class InferenceAnswer(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). Field conventions: List[JsonValue] = Field(description=\"The conventions the agent inferred, each item read one by one by InferenceAnswerReader.\"), required and with no default (its key is \"conventions\", today's InferenceAnswerReader.ANSWER_KEY). Validator @field_validator(\"conventions\", mode=\"before\") def validate_conventions(cls, value: JsonValue) -> List[JsonValue]: returns a list or a tuple as a list with its items untouched (an empty list is allowed), and raises SEInferenceAnswerInvalidConventions for None, a bool, a string, a mapping or any other value that is not a list. A missing value raises pydantic.ValidationError. Package hscaffold.model.module.adoption.inference.answer.exception (src/hscaffold/model/module/adoption/inference/answer/exception/__init__.py) re-exports, in a sorted __all__, SEInferenceAnswerInvalidConventions and SEInvalidInferenceAnswerException. Both are defined in src/hscaffold/model/module/adoption/inference/answer/exception/inference_answer_exceptions.py: class SEInvalidInferenceAnswerException(hscaffold.core.exception.SEInvalidModelException) first, then class SEInferenceAnswerInvalidConventions(SEInvalidInferenceAnswerException). src/hscaffold/model/module/adoption/inference/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "The PersonaAnswer model",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/module/qa/persona/answer/__init__.py",
      "src/hscaffold/model/module/qa/persona/answer/answer.py",
      "src/hscaffold/model/module/qa/persona/answer/exception/__init__.py",
      "src/hscaffold/model/module/qa/persona/answer/exception/persona_answer_exceptions.py"
    ],
    "brief": "Create the answer model that the one-shot call validates the persona writer's structured result as (REQ-T06-20 criterion 3: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; REQ-T06-21: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md). The records stay raw mappings, because `PersonaRoster` validates them afterwards, as today. Follow the Pydantic models, Exceptions and File shape sections of AGENT.md. The model imports only pydantic, `hscaffold.model` and `hscaffold.core.exception`, and never logs (D37).\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.qa.persona.answer.answer (src/hscaffold/model/module/qa/persona/answer/answer.py): class PersonaAnswer(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). Field personas: List[Dict[str, JsonValue]] = Field(description=\"The persona records the agent drew, validated later by PersonaRoster.\"), required and with no default. Validator @field_validator(\"personas\", mode=\"before\") def validate_personas(cls, value: JsonValue) -> JsonValue: accepts a list or a tuple whose every item is a mapping, returned as a list, and raises SEPersonaAnswerInvalidPersonas for None, a bool, a string, a mapping, or a list holding an item that is not a mapping. Field denied: List[str] = Field(default=[], description=\"The paths of every read that was refused.\"). Validator @field_validator(\"denied\", mode=\"before\") def validate_denied(cls, value: JsonValue) -> List[str]: turns None into [], strips each string and drops the blank ones, and raises SEPersonaAnswerInvalidDenied for a bool, a string, a mapping, or a list holding an item that is not a string. A missing personas raises pydantic.ValidationError. Package hscaffold.model.module.qa.persona.answer.exception (src/hscaffold/model/module/qa/persona/answer/exception/__init__.py) re-exports, in a sorted __all__, SEInvalidPersonaAnswerException, SEPersonaAnswerInvalidDenied and SEPersonaAnswerInvalidPersonas. All three are defined in src/hscaffold/model/module/qa/persona/answer/exception/persona_answer_exceptions.py: class SEInvalidPersonaAnswerException(hscaffold.core.exception.SEInvalidModelException) first, then class SEPersonaAnswerInvalidDenied(SEInvalidPersonaAnswerException) and class SEPersonaAnswerInvalidPersonas(SEInvalidPersonaAnswerException). src/hscaffold/model/module/qa/persona/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.",
    "done_when": "`uv run pytest tests/model/module/qa/persona/answer -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/qa/persona/answer` and `uv run mypy src/hscaffold/model/module/qa/persona/answer` print no error.",
    "interface": "Module hscaffold.model.module.qa.persona.answer.answer (src/hscaffold/model/module/qa/persona/answer/answer.py): class PersonaAnswer(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). Field personas: List[Dict[str, JsonValue]] = Field(description=\"The persona records the agent drew, validated later by PersonaRoster.\"), required and with no default. Validator @field_validator(\"personas\", mode=\"before\") def validate_personas(cls, value: JsonValue) -> JsonValue: accepts a list or a tuple whose every item is a mapping, returned as a list, and raises SEPersonaAnswerInvalidPersonas for None, a bool, a string, a mapping, or a list holding an item that is not a mapping. Field denied: List[str] = Field(default=[], description=\"The paths of every read that was refused.\"). Validator @field_validator(\"denied\", mode=\"before\") def validate_denied(cls, value: JsonValue) -> List[str]: turns None into [], strips each string and drops the blank ones, and raises SEPersonaAnswerInvalidDenied for a bool, a string, a mapping, or a list holding an item that is not a string. A missing personas raises pydantic.ValidationError. Package hscaffold.model.module.qa.persona.answer.exception (src/hscaffold/model/module/qa/persona/answer/exception/__init__.py) re-exports, in a sorted __all__, SEInvalidPersonaAnswerException, SEPersonaAnswerInvalidDenied and SEPersonaAnswerInvalidPersonas. All three are defined in src/hscaffold/model/module/qa/persona/answer/exception/persona_answer_exceptions.py: class SEInvalidPersonaAnswerException(hscaffold.core.exception.SEInvalidModelException) first, then class SEPersonaAnswerInvalidDenied(SEInvalidPersonaAnswerException) and class SEPersonaAnswerInvalidPersonas(SEInvalidPersonaAnswerException). src/hscaffold/model/module/qa/persona/answer/__init__.py is empty. The model imports only pydantic, hscaffold.model and hscaffold.core.exception, and never logs.",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "ScenarioCompilerAgent on the one-shot call",
    "agent": "implementer",
    "depends_on": [
      "K07"
    ],
    "files": [
      "src/hscaffold/module/qa/scenario/agent/agent.py"
    ],
    "brief": "Move `ScenarioCompilerAgent` onto the one-shot call `OneShotAgentFactory` of T9.19 (REQ-T06-20 criteria 2 to 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7, kind `scenario-writer`, tools `none`: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criterion 5: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).\n- The class keeps only its brief (`prompt`, from its template, unchanged), its answer model (`ScenarioAnswer`) and the AsyncCallGuard decorators that map the call's errors to `SEScenarioAnswerInvalid` and `SEScenarioToolMissing` with today's messages.\n- `TIER`, `TIMEOUT_S`, `request`, `adapter_for`, `answer`, the adapter and the lookup go.\n- `ScenarioRun` needs no change.\n\nLog at ERROR before each raise, and never log the prompt or the answer. Follow AGENT.md.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.qa.scenario.agent.agent (src/hscaffold/module/qa/scenario/agent/agent.py): class ScenarioCompilerAgent, with no base class.\n\n**Constants and constructor**\n- KIND: ClassVar[AgentKind] = AgentKind.SCENARIO_WRITER.\n- OWNER: ClassVar[str] = \"qa\".\n- TEMPLATE: ClassVar[str] = \"scenario-compiler.md\".\n- ACTION: ClassVar[str] = \"Run the command again, and check the AI tool.\"\n- def __init__(self, spec_folder: Path, routing: Optional[AgentRouting] = None, template: Optional[Path] = None, project: Optional[Path] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: spec_folder, routing, template (the shipped template by default, as today), project (the project of the call, spec_folder when None), throttle, credit, journal, logger.\n\n**Publicly exposed methods**\n- def prompt(self, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]) -> str: unchanged. Raises SETemplateVariableMissing.\n- async def ask(self, config: HarnessConfig, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]) -> ScenarioAnswer: makes one call, OneShotAgentFactory(KIND, spec_id, self.prompt(...), ScenarioAnswer, config, project, routing=..., throttle=..., credit=..., journal=...).create(), and returns call.answer.\n\n**What ask raises, through AsyncCallGuard decorators**\n- SEScenarioAnswerInvalid(f\"The compiler agent of {spec_id} gave no usable answer.\", ACTION) from SEAgentNotDone.\n- SEScenarioAnswerInvalid(f\"The compiler agent of {spec_id} gave an invalid answer.\", ACTION) from SEAgentAnswerInvalid.\n- SEScenarioToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\") from SERoutingToolMissingError.\n- SETemplateVariableMissing.\n- SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable and SEAgentWriteRefused pass unchanged.\n\nSEScenarioAnswerInvalid and SEScenarioToolMissing come from hscaffold.module.qa.scenario.exception, unchanged.\n\n**Removed:** TIMEOUT_S, TIER, the adapter and lookup attributes and parameters, request, adapter_for and answer.\n\n**Caller:** ScenarioRun of hscaffold.module.qa.scenario.run.run is unchanged (ScenarioCompilerAgent(spec_folder)).\n\n**Models used:** ScenarioAnswer of hscaffold.model.module.qa.scenario.answer.answer and QaPersona of hscaffold.model.module.qa.persona.persona.\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.\n- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.\n- MachineThrottle, CreditCheck and CallJournal(project, home=None).\n- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.",
    "done_when": "`uv run pytest tests/module/qa/scenario -n 2` and `uv run pytest tests/convention -n 2` pass, `uv run ruff check src/hscaffold/module/qa/scenario` and `uv run mypy src/hscaffold/module/qa/scenario` print no error, and `grep -nE 'AgentTier|AgentTool|AgentRequest|AgentRunFactory|TIER' src/hscaffold/module/qa/scenario/agent/agent.py` prints nothing.",
    "interface": "Module hscaffold.module.qa.scenario.agent.agent (src/hscaffold/module/qa/scenario/agent/agent.py): class ScenarioCompilerAgent, with no base class.\n\n**Constants and constructor**\n- KIND: ClassVar[AgentKind] = AgentKind.SCENARIO_WRITER.\n- OWNER: ClassVar[str] = \"qa\".\n- TEMPLATE: ClassVar[str] = \"scenario-compiler.md\".\n- ACTION: ClassVar[str] = \"Run the command again, and check the AI tool.\"\n- def __init__(self, spec_folder: Path, routing: Optional[AgentRouting] = None, template: Optional[Path] = None, project: Optional[Path] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: spec_folder, routing, template (the shipped template by default, as today), project (the project of the call, spec_folder when None), throttle, credit, journal, logger.\n\n**Publicly exposed methods**\n- def prompt(self, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]) -> str: unchanged. Raises SETemplateVariableMissing.\n- async def ask(self, config: HarnessConfig, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]) -> ScenarioAnswer: makes one call, OneShotAgentFactory(KIND, spec_id, self.prompt(...), ScenarioAnswer, config, project, routing=..., throttle=..., credit=..., journal=...).create(), and returns call.answer.\n\n**What ask raises, through AsyncCallGuard decorators**\n- SEScenarioAnswerInvalid(f\"The compiler agent of {spec_id} gave no usable answer.\", ACTION) from SEAgentNotDone.\n- SEScenarioAnswerInvalid(f\"The compiler agent of {spec_id} gave an invalid answer.\", ACTION) from SEAgentAnswerInvalid.\n- SEScenarioToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\") from SERoutingToolMissingError.\n- SETemplateVariableMissing.\n- SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable and SEAgentWriteRefused pass unchanged.\n\nSEScenarioAnswerInvalid and SEScenarioToolMissing come from hscaffold.module.qa.scenario.exception, unchanged.\n\n**Removed:** TIMEOUT_S, TIER, the adapter and lookup attributes and parameters, request, adapter_for and answer.\n\n**Caller:** ScenarioRun of hscaffold.module.qa.scenario.run.run is unchanged (ScenarioCompilerAgent(spec_folder)).\n\n**Models used:** ScenarioAnswer of hscaffold.model.module.qa.scenario.answer.answer and QaPersona of hscaffold.model.module.qa.persona.persona.\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.\n- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.\n- MachineThrottle, CreditCheck and CallJournal(project, home=None).\n- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.",
    "wave": 2
  },
  {
    "id": "K16",
    "title": "TriageAgent on the one-shot call",
    "agent": "implementer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "src/hscaffold/module/qa/verdict/triage/agent/agent.py"
    ],
    "brief": "Move `TriageAgent` onto the one-shot call `OneShotAgentFactory` of T9.19 (REQ-T06-20 criteria 2 to 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7, kind `qa-triager`: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criterion 2: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).\n- The class keeps only its brief (`PROMPT`), its answer model (`TriageAgent` answers a `TriageAgent`-free `TriageAnswer`) and the AsyncCallGuard decorators that map the call's errors to `SEVerdictTriageInvalid` and `SEVerdictToolMissing` with today's messages.\n- Its own retry loop, the retry prompt, `TIER`, `ATTEMPTS_MAX`, `AgentRequest`, `AgentTool`, the adapter and the lookup go.\n- The candidate check and the known-ids check stay after the call.\n- `VerdictRun` and `TriageStep` need no change.\n\nLog at ERROR before each raise, and never log the prompt or the answer. Follow AGENT.md.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.qa.verdict.triage.agent.agent (src/hscaffold/module/qa/verdict/triage/agent/agent.py): class TriageAgent, with no base class.\n\n**Constants and constructor**\n- KIND: ClassVar[AgentKind] = AgentKind.QA_TRIAGER.\n- TASK_ID: ClassVar[str] = \"qa-triage\".\n- PROMPT: ClassVar[str]: today's prompt, unchanged, with the placeholders candidate, source, persona, scenario, spec_refs and evidence.\n- ACTION: ClassVar[str] = \"Run the command again, and check the AI tool.\"\n- def __init__(self, folder: Path, routing: Optional[AgentRouting] = None, project: Optional[Path] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: folder, routing, project, throttle, credit, journal, attempts: int = 0, logger.\n\n**Publicly exposed methods**\n- def prompt(self, candidate: TriageCandidate) -> str: PROMPT filled as today. The error parameter is removed.\n- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer:\n  - It makes one call, OneShotAgentFactory(KIND, f\"{TASK_ID}-{candidate.id}\", self.prompt(candidate), TriageAnswer, config, project if project else folder, folder=folder if project else None, routing=..., throttle=..., credit=..., journal=...).create().\n  - It sets attempts to call.attempts, after a failure too.\n  - It checks that answer.candidate == candidate.id. When known_ids is given, it validates the answer again with TriageAnswer.model_validate(answer.model_dump(by_alias=True), context={QaModel.KNOWN_IDS: list(known_ids)}).\n\n**What ask raises**\n- SEVerdictTriageInvalid(f\"The triage agent of {candidate.id} gave no valid answer.\", ACTION) from SEAgentNotDone or SEAgentAnswerInvalid, through an AsyncCallGuard.\n- SEVerdictTriageInvalid(f\"The triage agent of {candidate.id} answered for another candidate.\", ACTION).\n- SEVerdictTriageInvalid(f\"The triage agent of {candidate.id} gave an invalid answer.\", ACTION) when the known ids refuse the answer, from the model's error.\n- SEVerdictToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\") from SERoutingToolMissingError, through an AsyncCallGuard.\n- SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable and SEAgentWriteRefused pass unchanged.\n\nSEVerdictTriageInvalid and SEVerdictToolMissing come from hscaffold.module.qa.verdict.exception, unchanged.\n\n**Removed:** TIER, TIMEOUT_S, ATTEMPTS_MAX, RETRY, the adapter and lookup attributes and parameters, _refusal, request, adapter_for and answer.\n\n**Callers:** VerdictRun (TriageAgent(self.folder)) and TriageStep are unchanged.\n\n**Models used:** TriageAnswer of hscaffold.model.module.qa.judge.answer.answer, TriageCandidate of hscaffold.model.module.qa.judge.candidate.candidate and QaModel (KNOWN_IDS) of hscaffold.model.module.qa.model.\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.\n- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.\n- MachineThrottle, CreditCheck and CallJournal(project, home=None).\n- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.",
    "done_when": "`uv run pytest tests/module/qa/verdict -n 2` and `uv run pytest tests/convention -n 2` pass, `uv run ruff check src/hscaffold/module/qa/verdict` and `uv run mypy src/hscaffold/module/qa/verdict` print no error, and `grep -nE 'AgentTier|AgentTool|AgentRequest|AgentRunFactory|TIER|ATTEMPTS_MAX' src/hscaffold/module/qa/verdict/triage/agent/agent.py` prints nothing.",
    "interface": "Module hscaffold.module.qa.verdict.triage.agent.agent (src/hscaffold/module/qa/verdict/triage/agent/agent.py): class TriageAgent, with no base class.\n\n**Constants and constructor**\n- KIND: ClassVar[AgentKind] = AgentKind.QA_TRIAGER.\n- TASK_ID: ClassVar[str] = \"qa-triage\".\n- PROMPT: ClassVar[str]: today's prompt, unchanged, with the placeholders candidate, source, persona, scenario, spec_refs and evidence.\n- ACTION: ClassVar[str] = \"Run the command again, and check the AI tool.\"\n- def __init__(self, folder: Path, routing: Optional[AgentRouting] = None, project: Optional[Path] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: folder, routing, project, throttle, credit, journal, attempts: int = 0, logger.\n\n**Publicly exposed methods**\n- def prompt(self, candidate: TriageCandidate) -> str: PROMPT filled as today. The error parameter is removed.\n- async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]] = None) -> TriageAnswer:\n  - It makes one call, OneShotAgentFactory(KIND, f\"{TASK_ID}-{candidate.id}\", self.prompt(candidate), TriageAnswer, config, project if project else folder, folder=folder if project else None, routing=..., throttle=..., credit=..., journal=...).create().\n  - It sets attempts to call.attempts, after a failure too.\n  - It checks that answer.candidate == candidate.id. When known_ids is given, it validates the answer again with TriageAnswer.model_validate(answer.model_dump(by_alias=True), context={QaModel.KNOWN_IDS: list(known_ids)}).\n\n**What ask raises**\n- SEVerdictTriageInvalid(f\"The triage agent of {candidate.id} gave no valid answer.\", ACTION) from SEAgentNotDone or SEAgentAnswerInvalid, through an AsyncCallGuard.\n- SEVerdictTriageInvalid(f\"The triage agent of {candidate.id} answered for another candidate.\", ACTION).\n- SEVerdictTriageInvalid(f\"The triage agent of {candidate.id} gave an invalid answer.\", ACTION) when the known ids refuse the answer, from the model's error.\n- SEVerdictToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\") from SERoutingToolMissingError, through an AsyncCallGuard.\n- SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable and SEAgentWriteRefused pass unchanged.\n\nSEVerdictTriageInvalid and SEVerdictToolMissing come from hscaffold.module.qa.verdict.exception, unchanged.\n\n**Removed:** TIER, TIMEOUT_S, ATTEMPTS_MAX, RETRY, the adapter and lookup attributes and parameters, _refusal, request, adapter_for and answer.\n\n**Callers:** VerdictRun (TriageAgent(self.folder)) and TriageStep are unchanged.\n\n**Models used:** TriageAnswer of hscaffold.model.module.qa.judge.answer.answer, TriageCandidate of hscaffold.model.module.qa.judge.candidate.candidate and QaModel (KNOWN_IDS) of hscaffold.model.module.qa.model.\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.\n- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.\n- MachineThrottle, CreditCheck and CallJournal(project, home=None).\n- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "DrawingAgent on the one-shot call",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/adoption/screen/spec/agent/agent.py",
      "src/hscaffold/module/adoption/screen/spec/drawing/drawing.py"
    ],
    "brief": "Move `DrawingAgent` onto the one-shot call `OneShotAgentFactory` of T9.19, so that it keeps only its answer model (`DrawingAnswer`) and the AsyncCallGuard decorators that map the call's errors to its own family (REQ-T06-20 criterion 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7, kind `screen-drawer`: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criterion 8: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md; I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md).\n- Remove the snapshot of the project, because the call's write check is the class's now.\n- Remove the request building, the read-only tools, `TIMEOUT_S` and the try/except of the run errors.\n- Build the guards inside `draw`, one per message, so that each message and exit code stays as today (acceptance criterion 4). Log at ERROR before each raise, and never log the brief or the answer.\n- In `drawing.py`, change only the line that builds the agent and the two `agent.draw(...)` calls, as the interface says. `DrawingRun`'s own retry with the findings of the draft check stays.\n\nFollow AGENT.md: banners, async after sync, lazy logs, docstrings with Raises, and no `Any`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.spec.agent.agent (src/hscaffold/module/adoption/screen/spec/agent/agent.py): class DrawingAgent, with no base class.\n\n**Constants and constructor**\n- KIND: ClassVar[AgentKind] = AgentKind.SCREEN_DRAWER (hscaffold.model.extension.adapter.ai.run.enums).\n- FAILED_ACTION: ClassVar[str] = \"Run the command again, and check the AI tool.\"\n- WRITE_ACTION: ClassVar[str] = \"Undo the change, keep the project unchanged during the drawing, and run the command again.\"\n- def __init__(self, root: Path, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. It stores root, routing, throttle, credit, journal and logger.\n\n**Publicly exposed methods**\n- def drawing_tool(self, config: HarnessConfig) -> Optional[AiToolAdapter]: returns (self.routing, else AgentRouting(config)).adapter_for(KIND), or None when that raises SERoutingToolMissingError.\n- async def draw(self, config: HarnessConfig, task_id: str, brief: str) -> str: makes one call, OneShotAgentFactory(KIND, task_id, brief, DrawingAnswer, config, root, routing=self.routing, throttle=self.throttle, credit=self.credit, journal=self.journal).create(), and awaits execute() under AsyncCallGuard decorators. It returns call.answer.page.\n\n**What draw raises**\n- SEDrawingAgentFailedError(f\"The agent of {task_id} failed.\", FAILED_ACTION) from SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable.\n- SEDrawingAgentFailedError(f\"The agent of {task_id} did not finish.\", FAILED_ACTION) from SEAgentNotDone.\n- SEDrawingAgentFailedError(f\"The agent of {task_id} answered no page.\", FAILED_ACTION) from SEAgentAnswerInvalid.\n- SEDrawingWriteRefusedError(<the call's cause>, WRITE_ACTION) from SEAgentWriteRefused.\n\nSEDrawingAgentFailedError and SEDrawingWriteRefusedError come from hscaffold.module.adoption.screen.spec.exception, unchanged. DrawingAnswer comes from hscaffold.model.module.adoption.screen.answer.answer (field page: str, stripped and required).\n\n**Removed:** TIMEOUT_S, IGNORED, the adapter and lookup attributes and parameters, _snapshot and _refuse_writes. The class names no AgentRequest, AgentRun, AgentRunFactory, AgentRunRequestBuilder, AgentTier or AgentTool, and has no try/except of SEAgentRunError.\n\n**Caller:** DrawingRun of hscaffold.module.adoption.screen.spec.drawing.drawing keeps its constructor. It builds DrawingAgent(self.root, routing), where routing is AgentRouting(config, adapters={AgentRouting(config).tool_for(AgentKind.SCREEN_DRAWER): self.adapter}) when self.adapter is given, else AgentRouting(config, lookup=self.lookup). It calls agent.draw(config, task_id, brief) where it called agent.draw(adapter, task_id, brief).\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing, with tool_for(kind) and adapter_for(kind).\n- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.\n- MachineThrottle of hscaffold.engine.orchestrator.limit.throttle.throttle, CreditCheck of hscaffold.engine.orchestrator.limit.credit.check and CallJournal of hscaffold.engine.orchestrator.run.journal.call.call.\n- SEAgentAnswerInvalid, SEAgentNotDone, SEAgentOutputUnreadable, SEAgentTimeout and SEAgentUnavailable of hscaffold.engine.orchestrator.run.agent.exception.\n- SEAgentWriteRefused of hscaffold.engine.orchestrator.worktree.scratch.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard: one attempt per guard, since the retries are the call's (agent.default).",
    "done_when": "`uv run pytest tests/module/adoption/screen -n 2` and `uv run pytest tests/convention -n 2` pass, `uv run ruff check src/hscaffold/module/adoption/screen` and `uv run mypy src/hscaffold/module/adoption/screen` print no error, and `grep -nE 'AgentTier|AgentTool|AgentRequest|AgentRunFactory|TIER' src/hscaffold/module/adoption/screen/spec/agent/agent.py` prints nothing.",
    "interface": "Module hscaffold.module.adoption.screen.spec.agent.agent (src/hscaffold/module/adoption/screen/spec/agent/agent.py): class DrawingAgent, with no base class.\n\n**Constants and constructor**\n- KIND: ClassVar[AgentKind] = AgentKind.SCREEN_DRAWER (hscaffold.model.extension.adapter.ai.run.enums).\n- FAILED_ACTION: ClassVar[str] = \"Run the command again, and check the AI tool.\"\n- WRITE_ACTION: ClassVar[str] = \"Undo the change, keep the project unchanged during the drawing, and run the command again.\"\n- def __init__(self, root: Path, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. It stores root, routing, throttle, credit, journal and logger.\n\n**Publicly exposed methods**\n- def drawing_tool(self, config: HarnessConfig) -> Optional[AiToolAdapter]: returns (self.routing, else AgentRouting(config)).adapter_for(KIND), or None when that raises SERoutingToolMissingError.\n- async def draw(self, config: HarnessConfig, task_id: str, brief: str) -> str: makes one call, OneShotAgentFactory(KIND, task_id, brief, DrawingAnswer, config, root, routing=self.routing, throttle=self.throttle, credit=self.credit, journal=self.journal).create(), and awaits execute() under AsyncCallGuard decorators. It returns call.answer.page.\n\n**What draw raises**\n- SEDrawingAgentFailedError(f\"The agent of {task_id} failed.\", FAILED_ACTION) from SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable.\n- SEDrawingAgentFailedError(f\"The agent of {task_id} did not finish.\", FAILED_ACTION) from SEAgentNotDone.\n- SEDrawingAgentFailedError(f\"The agent of {task_id} answered no page.\", FAILED_ACTION) from SEAgentAnswerInvalid.\n- SEDrawingWriteRefusedError(<the call's cause>, WRITE_ACTION) from SEAgentWriteRefused.\n\nSEDrawingAgentFailedError and SEDrawingWriteRefusedError come from hscaffold.module.adoption.screen.spec.exception, unchanged. DrawingAnswer comes from hscaffold.model.module.adoption.screen.answer.answer (field page: str, stripped and required).\n\n**Removed:** TIMEOUT_S, IGNORED, the adapter and lookup attributes and parameters, _snapshot and _refuse_writes. The class names no AgentRequest, AgentRun, AgentRunFactory, AgentRunRequestBuilder, AgentTier or AgentTool, and has no try/except of SEAgentRunError.\n\n**Caller:** DrawingRun of hscaffold.module.adoption.screen.spec.drawing.drawing keeps its constructor. It builds DrawingAgent(self.root, routing), where routing is AgentRouting(config, adapters={AgentRouting(config).tool_for(AgentKind.SCREEN_DRAWER): self.adapter}) when self.adapter is given, else AgentRouting(config, lookup=self.lookup). It calls agent.draw(config, task_id, brief) where it called agent.draw(adapter, task_id, brief).\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing, with tool_for(kind) and adapter_for(kind).\n- SERoutingToolMissingError of hscaffold.engine.orchestrator.routing.exception.\n- MachineThrottle of hscaffold.engine.orchestrator.limit.throttle.throttle, CreditCheck of hscaffold.engine.orchestrator.limit.credit.check and CallJournal of hscaffold.engine.orchestrator.run.journal.call.call.\n- SEAgentAnswerInvalid, SEAgentNotDone, SEAgentOutputUnreadable, SEAgentTimeout and SEAgentUnavailable of hscaffold.engine.orchestrator.run.agent.exception.\n- SEAgentWriteRefused of hscaffold.engine.orchestrator.worktree.scratch.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard: one attempt per guard, since the retries are the call's (agent.default).",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "ConventionInference on the one-shot call",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/adoption/inference/inference/inference.py",
      "src/hscaffold/module/adoption/inference/answer/answer.py",
      "src/hscaffold/module/adoption/inference/exception/__init__.py",
      "src/hscaffold/module/adoption/inference/exception/inference_errors.py",
      "src/hscaffold/module/adoption/inference/request/__init__.py",
      "src/hscaffold/module/adoption/inference/request/request.py",
      "src/hscaffold/module/adoption/inference/step/step.py"
    ],
    "brief": "Move `ConventionInference` onto the one-shot call `OneShotAgentFactory` of T9.19 (REQ-T06-20 criteria 5 and 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7, kind `convention-analyst`: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criteria 6 and 8: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md).\n\n**Remove:**\n- The retry loop (`RETRIES`, `_ask`) and the folder snapshot (`_check_unchanged`, `FolderDigest`), because the call's retries and write check are the class's now.\n- The package `src/hscaffold/module/adoption/inference/request/` (InferenceRequest and its read-only tool check), deleting both files.\n- The errors that nothing raises any more.\n\n**Map the call's errors.** Use AsyncCallGuard decorators, built inside `infer`, to map them to the new inference errors. Catch only those of the inference's own family to set `skip_reason` and `incomplete` with today's sentences, so that the adoption command prints and exits as before (acceptance criterion 4).\n\n**The tool and its configuration.** Adoption has no harness.yaml yet, so build the smallest valid HarnessConfig that lists the tool InferenceToolChoice chose (`adapter.ID`) in ai-tools. Route through `AgentRouting(harness, adapters={adapter.ID: adapter})` unless `routing` is given.\n\n**The reader and the step.** Change `InferenceAnswerReader.read` to take the validated `InferenceAnswer`. In `step.py`, update only the `Raises:` of `perform`.\n\nLog at ERROR before each raise, and never log the prompt or the answer. Follow AGENT.md.\n\nInterface (the tests and the code meet on it): **ConventionInference**\nModule hscaffold.module.adoption.inference.inference.inference (src/hscaffold/module/adoption/inference/inference/inference.py): class ConventionInference, with no base class.\n- KIND: ClassVar[AgentKind] = AgentKind.CONVENTION_ANALYST.\n- TASK_ID: ClassVar[str], the task id today's InferenceRequest gives the run.\n- def __init__(self, root: Path, adapter: AiToolAdapter, config: InferenceConfig, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: root, adapter (the tool InferenceToolChoice chose), config, routing, throttle, credit, journal, skip_reason: Optional[str] = None, incomplete: bool = False, logger.\n- async def infer(self, scan: Optional[ScanResult], rules: Sequence[ExtractedRule]) -> List[ExtractedRule]:\n  - It builds brief = InferenceBrief().build(scan, rules).\n  - It makes one call, OneShotAgentFactory(KIND, TASK_ID, brief, InferenceAnswer, harness, root, routing=..., throttle=..., credit=..., journal=...).create(). harness is the smallest valid HarnessConfig whose ai-tools lists adapter.ID. The routing is self.routing, else AgentRouting(harness, adapters={adapter.ID: adapter}).\n  - It maps the call's errors with AsyncCallGuard decorators: SEAgentUnavailable to SEInferenceAgentUnavailableError, SEAgentTimeout to SEInferenceTimeoutError, SEAgentNotDone to SEInferenceRunFailedError, and SEAgentOutputUnreadable and SEAgentAnswerInvalid to SEInferenceAnswerUnreadableError.\n  - It catches those of its own family to set skip_reason to today's sentence (name = adapter.DISPLAY_NAME): \"{name} is not available. Install {name} and sign in.\"; \"The run of {name} timed out.\" with incomplete = True; \"The run of {name} failed, so its output was discarded.\"; \"The answer of {name} was not structured data.\". It then returns list(rules).\n  - On an answer, it returns InferredRuleMaker(adapter.ID).make(EvidenceCheck(root).keep(InferenceAnswerReader().read(call.answer)), rules).\n  - Raises: SEAgentWriteRefused (passed unchanged) when the agent changed the project, and SEScratchUnavailableError or SEScratchFolderOutsideError from the call. It no longer raises SEInferenceFolderChangedError or SEInferenceToolRefusedError.\n- **Removed:** RETRIES, _ask, _check_unchanged, and every use of FolderDigest, AgentRequest, AgentRunFactory and AgentStatus.\n\n**InferenceAnswerReader**\nModule hscaffold.module.adoption.inference.answer.answer: class InferenceAnswerReader.\n- def __init__(self, logger: Optional[Logger] = None) -> None.\n- def read(self, answer: InferenceAnswer) -> List[InferredConvention]: returns the items of answer.conventions that InferredConvention.model_validate accepts, in order, and logs each dropped index at WARNING. It raises nothing.\n- ANSWER_KEY, ACTION and _answer are removed.\n\n**Errors**\nModule hscaffold.module.adoption.inference.exception.inference_errors: class SEInferenceError(SEAdoptionError) first, then SEInferenceAgentUnavailableError, SEInferenceAnswerUnreadableError, SEInferenceRunFailedError and SEInferenceTimeoutError, each a subclass of SEInferenceError with EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and the constructor (cause: str, action: str). SEInferenceFolderChangedError and SEInferenceToolRefusedError are removed. The package hscaffold.module.adoption.inference.exception re-exports the five in a sorted __all__.\n\n**Removed package:** hscaffold.module.adoption.inference.request (InferenceRequest).\n\n**Models used**\n- InferenceAnswer of hscaffold.model.module.adoption.inference.answer.answer (conventions: List[JsonValue], required).\n- InferenceConfig of hscaffold.model.module.adoption.inference.config.config, InferredConvention of hscaffold.model.module.adoption.inference.convention.convention, ExtractedRule of hscaffold.model.module.adoption.rule.rule and ScanResult of hscaffold.model.module.adoption.scan.result.result.\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.\n- MachineThrottle of hscaffold.engine.orchestrator.limit.throttle.throttle, CreditCheck of hscaffold.engine.orchestrator.limit.credit.check and CallJournal(project, home=None) of hscaffold.engine.orchestrator.run.journal.call.call.\n- SEAgentAnswerInvalid, SEAgentNotDone, SEAgentOutputUnreadable, SEAgentTimeout and SEAgentUnavailable of hscaffold.engine.orchestrator.run.agent.exception.\n- SEAgentWriteRefused and SEScratchUnavailableError of hscaffold.engine.orchestrator.worktree.scratch.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.",
    "done_when": "`uv run pytest tests/module/adoption -n 2` and `uv run pytest tests/convention -n 2` pass, `uv run ruff check src/hscaffold/module/adoption/inference` and `uv run mypy src/hscaffold/module/adoption/inference` print no error, src/hscaffold/module/adoption/inference/request/ no longer exists, and `grep -rnE 'AgentTier|AgentTool|AgentRequest|AgentRunFactory|RETRIES' src/hscaffold/module/adoption/inference` prints nothing.",
    "interface": "**ConventionInference**\nModule hscaffold.module.adoption.inference.inference.inference (src/hscaffold/module/adoption/inference/inference/inference.py): class ConventionInference, with no base class.\n- KIND: ClassVar[AgentKind] = AgentKind.CONVENTION_ANALYST.\n- TASK_ID: ClassVar[str], the task id today's InferenceRequest gives the run.\n- def __init__(self, root: Path, adapter: AiToolAdapter, config: InferenceConfig, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: root, adapter (the tool InferenceToolChoice chose), config, routing, throttle, credit, journal, skip_reason: Optional[str] = None, incomplete: bool = False, logger.\n- async def infer(self, scan: Optional[ScanResult], rules: Sequence[ExtractedRule]) -> List[ExtractedRule]:\n  - It builds brief = InferenceBrief().build(scan, rules).\n  - It makes one call, OneShotAgentFactory(KIND, TASK_ID, brief, InferenceAnswer, harness, root, routing=..., throttle=..., credit=..., journal=...).create(). harness is the smallest valid HarnessConfig whose ai-tools lists adapter.ID. The routing is self.routing, else AgentRouting(harness, adapters={adapter.ID: adapter}).\n  - It maps the call's errors with AsyncCallGuard decorators: SEAgentUnavailable to SEInferenceAgentUnavailableError, SEAgentTimeout to SEInferenceTimeoutError, SEAgentNotDone to SEInferenceRunFailedError, and SEAgentOutputUnreadable and SEAgentAnswerInvalid to SEInferenceAnswerUnreadableError.\n  - It catches those of its own family to set skip_reason to today's sentence (name = adapter.DISPLAY_NAME): \"{name} is not available. Install {name} and sign in.\"; \"The run of {name} timed out.\" with incomplete = True; \"The run of {name} failed, so its output was discarded.\"; \"The answer of {name} was not structured data.\". It then returns list(rules).\n  - On an answer, it returns InferredRuleMaker(adapter.ID).make(EvidenceCheck(root).keep(InferenceAnswerReader().read(call.answer)), rules).\n  - Raises: SEAgentWriteRefused (passed unchanged) when the agent changed the project, and SEScratchUnavailableError or SEScratchFolderOutsideError from the call. It no longer raises SEInferenceFolderChangedError or SEInferenceToolRefusedError.\n- **Removed:** RETRIES, _ask, _check_unchanged, and every use of FolderDigest, AgentRequest, AgentRunFactory and AgentStatus.\n\n**InferenceAnswerReader**\nModule hscaffold.module.adoption.inference.answer.answer: class InferenceAnswerReader.\n- def __init__(self, logger: Optional[Logger] = None) -> None.\n- def read(self, answer: InferenceAnswer) -> List[InferredConvention]: returns the items of answer.conventions that InferredConvention.model_validate accepts, in order, and logs each dropped index at WARNING. It raises nothing.\n- ANSWER_KEY, ACTION and _answer are removed.\n\n**Errors**\nModule hscaffold.module.adoption.inference.exception.inference_errors: class SEInferenceError(SEAdoptionError) first, then SEInferenceAgentUnavailableError, SEInferenceAnswerUnreadableError, SEInferenceRunFailedError and SEInferenceTimeoutError, each a subclass of SEInferenceError with EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and the constructor (cause: str, action: str). SEInferenceFolderChangedError and SEInferenceToolRefusedError are removed. The package hscaffold.module.adoption.inference.exception re-exports the five in a sorted __all__.\n\n**Removed package:** hscaffold.module.adoption.inference.request (InferenceRequest).\n\n**Models used**\n- InferenceAnswer of hscaffold.model.module.adoption.inference.answer.answer (conventions: List[JsonValue], required).\n- InferenceConfig of hscaffold.model.module.adoption.inference.config.config, InferredConvention of hscaffold.model.module.adoption.inference.convention.convention, ExtractedRule of hscaffold.model.module.adoption.rule.rule and ScanResult of hscaffold.model.module.adoption.scan.result.result.\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.\n- MachineThrottle of hscaffold.engine.orchestrator.limit.throttle.throttle, CreditCheck of hscaffold.engine.orchestrator.limit.credit.check and CallJournal(project, home=None) of hscaffold.engine.orchestrator.run.journal.call.call.\n- SEAgentAnswerInvalid, SEAgentNotDone, SEAgentOutputUnreadable, SEAgentTimeout and SEAgentUnavailable of hscaffold.engine.orchestrator.run.agent.exception.\n- SEAgentWriteRefused and SEScratchUnavailableError of hscaffold.engine.orchestrator.worktree.scratch.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "PersonaAgent on the one-shot call",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/qa/persona/agent/agent.py",
      "src/hscaffold/module/qa/persona/flow.py"
    ],
    "brief": "Move `PersonaAgent` onto the one-shot call `OneShotAgentFactory` of T9.19 (REQ-T06-20 criteria 3 to 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21 criteria 1 and 7, kind `persona-writer`: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; REQ-T06-23 criterion 6: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).\n- The class keeps only its brief (`PROMPT`, asking for a structured result), its answer model (`PersonaAnswer`) and the AsyncCallGuard that maps the call's errors to `SEPersonaOutputInvalid` with today's report.\n- Its own retry loop, the YAML parsing, the retry prompt, `TIER`, `AgentRequest` and `AgentTool` go.\n- The roster still validates the records, and the denied reads are still logged at WARNING.\n- In `flow.py`, change only `_draw` and its call site, as the interface says. The flow keeps its constructor, its `_adapter_for` check and its messages and exit codes (acceptance criterion 4).\n\nNever log the prompt or the answer. Follow AGENT.md.\n\nInterface (the tests and the code meet on it): **PersonaAgent**\nModule hscaffold.module.qa.persona.agent.agent (src/hscaffold/module/qa/persona/agent/agent.py): class PersonaAgent, with no base class.\n- KIND: ClassVar[AgentKind] = AgentKind.PERSONA_WRITER.\n- TASK_ID: ClassVar[str] = \"qa-personas\".\n- INVALID_REPORT: ClassVar[str] = \"agent-output-invalid\".\n- ACTION: ClassVar[str] = \"Run the command again, and check the AI tool.\"\n- PROMPT: ClassVar[str]: the brief. It gives today's instructions, but its answer line reads \"Answer with one structured result and nothing else.\" and it names the keys \"personas\" and \"denied\" as today.\n- def __init__(self, roster: PersonaRoster, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: roster, routing, throttle, credit, journal, attempts: int = 0, logger.\n- async def draw(self, config: HarnessConfig, folder: Path) -> PersonaDraw:\n  - It makes one call, OneShotAgentFactory(KIND, TASK_ID, PROMPT, PersonaAnswer, config, folder, routing=..., throttle=..., credit=..., journal=...).create(), with the exported folder as the call's project.\n  - It sets attempts to call.attempts, after a failure too.\n  - It logs each answer.denied path at WARNING.\n  - It returns PersonaDraw(personas=valid, refusals=refusals, denied=answer.denied), where valid, refusals = roster.validate(answer.personas).\n  - Raises SEPersonaOutputInvalid(f\"{INVALID_REPORT}: no valid answer after {n} attempts.\", ACTION) from SEAgentNotDone or SEAgentAnswerInvalid, through an AsyncCallGuard, where n = RetryPolicyFile().policy(OneShotAgent.POLICY).attempts. SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable, SEAgentWriteRefused and SERoutingToolMissingError pass unchanged.\n- **Removed:** TIER, TIMEOUT_S, ATTEMPTS_MAX, PERSONAS_KEY, DENIED_KEY, RETRY, the adapter attribute and parameter, _invalid, _request and parse.\n- SEPersonaOutputInvalid comes from hscaffold.module.qa.persona.exception, unchanged.\n\n**Caller**\nPersonaFlow of hscaffold.module.qa.persona.flow keeps its constructor and its _adapter_for(config) check, which raises SEPersonaToolMissing. Its _draw(bundle: SpecBundle, config: HarnessConfig, roster: PersonaRoster) -> PersonaDraw exports the specifications as today and returns asyncio.run(PersonaAgent(roster, routing=routing, journal=CallJournal(self.root)).draw(config, export)). routing is AgentRouting(config, adapters={AgentRouting(config).tool_for(AgentKind.PERSONA_WRITER): self.adapter}) when self.adapter is given, else AgentRouting(config, lookup=self.lookup).\n\n**Models used:** PersonaAnswer of hscaffold.model.module.qa.persona.answer.answer (personas: List[Dict[str, JsonValue]] required; denied: List[str] = []), PersonaDraw of hscaffold.model.module.qa.persona.draw.draw and PersonaRoster of hscaffold.module.qa.persona.roster.roster.\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.\n- OneShotAgent.POLICY (\"agent.default\") of hscaffold.engine.orchestrator.run.agent.call.call.\n- RetryPolicyFile().policy(key) of hscaffold.core.call.policy.file, which returns a RetryPolicy with attempts.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.\n- MachineThrottle, CreditCheck and CallJournal(project, home=None).\n- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.",
    "done_when": "`uv run pytest tests/module/qa/persona -n 2` and `uv run pytest tests/convention -n 2` pass, `uv run ruff check src/hscaffold/module/qa/persona` and `uv run mypy src/hscaffold/module/qa/persona` print no error, and `grep -nE 'AgentTier|AgentTool|AgentRequest|AgentRunFactory|TIER|ATTEMPTS_MAX' src/hscaffold/module/qa/persona/agent/agent.py` prints nothing.",
    "interface": "**PersonaAgent**\nModule hscaffold.module.qa.persona.agent.agent (src/hscaffold/module/qa/persona/agent/agent.py): class PersonaAgent, with no base class.\n- KIND: ClassVar[AgentKind] = AgentKind.PERSONA_WRITER.\n- TASK_ID: ClassVar[str] = \"qa-personas\".\n- INVALID_REPORT: ClassVar[str] = \"agent-output-invalid\".\n- ACTION: ClassVar[str] = \"Run the command again, and check the AI tool.\"\n- PROMPT: ClassVar[str]: the brief. It gives today's instructions, but its answer line reads \"Answer with one structured result and nothing else.\" and it names the keys \"personas\" and \"denied\" as today.\n- def __init__(self, roster: PersonaRoster, routing: Optional[AgentRouting] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None. Attributes: roster, routing, throttle, credit, journal, attempts: int = 0, logger.\n- async def draw(self, config: HarnessConfig, folder: Path) -> PersonaDraw:\n  - It makes one call, OneShotAgentFactory(KIND, TASK_ID, PROMPT, PersonaAnswer, config, folder, routing=..., throttle=..., credit=..., journal=...).create(), with the exported folder as the call's project.\n  - It sets attempts to call.attempts, after a failure too.\n  - It logs each answer.denied path at WARNING.\n  - It returns PersonaDraw(personas=valid, refusals=refusals, denied=answer.denied), where valid, refusals = roster.validate(answer.personas).\n  - Raises SEPersonaOutputInvalid(f\"{INVALID_REPORT}: no valid answer after {n} attempts.\", ACTION) from SEAgentNotDone or SEAgentAnswerInvalid, through an AsyncCallGuard, where n = RetryPolicyFile().policy(OneShotAgent.POLICY).attempts. SEAgentUnavailable, SEAgentTimeout, SEAgentOutputUnreadable, SEAgentWriteRefused and SERoutingToolMissingError pass unchanged.\n- **Removed:** TIER, TIMEOUT_S, ATTEMPTS_MAX, PERSONAS_KEY, DENIED_KEY, RETRY, the adapter attribute and parameter, _invalid, _request and parse.\n- SEPersonaOutputInvalid comes from hscaffold.module.qa.persona.exception, unchanged.\n\n**Caller**\nPersonaFlow of hscaffold.module.qa.persona.flow keeps its constructor and its _adapter_for(config) check, which raises SEPersonaToolMissing. Its _draw(bundle: SpecBundle, config: HarnessConfig, roster: PersonaRoster) -> PersonaDraw exports the specifications as today and returns asyncio.run(PersonaAgent(roster, routing=routing, journal=CallJournal(self.root)).draw(config, export)). routing is AgentRouting(config, adapters={AgentRouting(config).tool_for(AgentKind.PERSONA_WRITER): self.adapter}) when self.adapter is given, else AgentRouting(config, lookup=self.lookup).\n\n**Models used:** PersonaAnswer of hscaffold.model.module.qa.persona.answer.answer (personas: List[Dict[str, JsonValue]] required; denied: List[str] = []), PersonaDraw of hscaffold.model.module.qa.persona.draw.draw and PersonaRoster of hscaffold.module.qa.persona.roster.roster.\n\n**Engine names used, from T9.19 and never redefined**\n- OneShotAgentFactory(kind, task, brief, answer, config, project, folder=None, ticket=None, command=None, routing=None, requests=None, throttle=None, credit=None, journal=None, logger=None) of hscaffold.engine.orchestrator.run.agent.call.factory.factory. Its .create() returns an OneShotAgent whose execute() leaves .answer and .attempts.\n- OneShotAgent.POLICY (\"agent.default\") of hscaffold.engine.orchestrator.run.agent.call.call.\n- RetryPolicyFile().policy(key) of hscaffold.core.call.policy.file, which returns a RetryPolicy with attempts.\n- AgentRouting(config, adapters=None, lookup=None) of hscaffold.engine.orchestrator.routing.routing.\n- MachineThrottle, CreditCheck and CallJournal(project, home=None).\n- SEAgentAnswerInvalid and SEAgentNotDone of hscaffold.engine.orchestrator.run.agent.exception.\n- AsyncCallGuard(target, policy=None, cause=None, action=None, mapped=(...)) of hscaffold.core.call.guard.coroutine.guard.",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "READMEs of the adoption module and its models",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/adoption/README.md",
      "src/hscaffold/model/module/adoption/README.md"
    ],
    "brief": "Update the two READMEs above the adoption code this ticket changed (TKT-29). Follow the `readme` skill of `.claude/skills/readme/`: the root README's header, the sections in order, prose on how it works, and a Mermaid diagram. Draw no graph, and do not touch any `.graphify/` folder.\n- **The module README:** the screen drawing and the convention inference now ask their agent through the one-shot call, with the kinds `screen-drawer` and `convention-analyst` (REQ-T06-20: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). Each keeps only its brief, its answer model and the decorator that maps the call's errors. The call's throwaway worktree and write check replace their own snapshot of the project (REQ-T06-23: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md). InferenceRequest is gone, and the inference errors have changed.\n- **The model README:** the new answer models `DrawingAnswer` (screen/answer/) and `InferenceAnswer` (inference/answer/).\n\nRead the code of K09, K10, K12 and K13 for the facts, and state nothing the code and the specifications do not state. Write plain British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption` print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K18",
    "title": "READMEs of the QA module and its models",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K14",
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/qa/README.md",
      "src/hscaffold/model/module/qa/README.md"
    ],
    "brief": "Update the two READMEs above the QA code this ticket changed (TKT-29). Follow the `readme` skill of `.claude/skills/readme/`: the root README's header, the sections in order, prose on how it works, and a Mermaid diagram. Draw no graph, and do not touch any `.graphify/` folder.\n- **The module README:** the personas, the scenario compiler and the triage now ask their agent through the one-shot call, with the kinds `persona-writer`, `scenario-writer` and `qa-triager` (REQ-T06-20: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-21: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md; D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md). Each keeps only its brief, its answer model and the decorator that maps the call's errors to its own family. The retries are the call's policy, and no class names a tier or a tool any more.\n- **The model README:** the new answer model `PersonaAnswer` (persona/answer/).\n\nRead the code of K11, K14, K15 and K16 for the facts, and state nothing the code and the specifications do not state. Write plain British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/qa` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/qa` print nothing.",
    "interface": "",
    "wave": 4
  }
]
```

</details>
