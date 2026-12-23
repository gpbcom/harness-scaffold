# 🎫 T5.21: Review lenses in parallel

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-17](../../specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)
- [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [🔀 FL-F5-02 Run a ticket](../../specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md)
- [📏 BR-F5-06 A ticket states nothing the specifications and the roadmap do not state](../../specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)
- [📏 BR-F5-07 A person reviews the code before the push](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
- [📏 BR-F5-10 Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [📏 BR-F5-12 No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
- [📜 D43 Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- [📜 D46 The scope of V2 and the head-to-head](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)
- [🔌 I-T06-01 Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [Configuration](../../technical/configuration.md#orchestrator)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Maintainability](../../specs/05-non-functional/maintainability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📑 Summary

T5.21 makes the ticket review run as parallel lenses set by the workflow pack. It builds on T5.15's `WorkflowStep` and `WorkflowPackChoice`, and on T5.09's `ReviewAgent`, `TicketReview` and `ReviewFinding` (whose `lens` field already exists).

The review step of a pack gets an optional `lenses` key. Its values come from the new `ReviewLens` enum: specifications, tests, security, performance, readability. An absent key means the specifications lens alone, so the shipped `default` pack in `app.yaml` is left unchanged (D47).

Each `ReviewAgent` carries its lens, and `for_lens` makes a sibling reviewer for another lens. A new `ReviewLensChoice` reads the lenses from the project's pack. A new `ReviewPanel` runs one read-only reviewer per lens at once, never more than `orchestrator.max-agents` together. It merges their findings into one list, each finding set to its reviewer's lens. In confirm rounds it runs only the lenses that still have open blocking findings, each given only its own findings.

`TicketReview` asks the panel instead of the single agent. Its flow, events, fix rounds and the person's push approval stay the same, so the T5.09 and T5.15 tests pass unchanged (NFR-MAINT-10).

The plan has 12 tasks:
- 5 test-writer tasks in wave 1, one per behaviour.
- 5 implementer tasks, one per layer or class.
- 2 doc-writer tasks, for the READMEs of `model/engine/orchestrator/pack` and `module/ticket`.

The plan touches no file another ticket holds and no folder at the file limit. The new `TicketReview` tests go in a sub-folder, `tests/module/ticket/review/review/lensed/`, because `tests/module/ticket/review/review/` is already at 5 of 5. `ReviewLensChoice` lives in `src/hscaffold/module/ticket/review/choice/`, because the `folder-names` rule judges `lens` plural.

**Decision for the person:** the review prompt templates in `src/hscaffold/conf/templates/ticket/review/` stay unchanged, because every change under `conf/` needs `src/hscaffold/conf/README.md`, which T6.16 holds. For now, every lens's reviewer gets today's specifications prompt, and the engine records the lens on each finding. If the prompts must name their lens in this ticket, change the plan so that it waits for T6.16 and adds a `{{lens}}` template task and a `conf/README.md` task.

## 🧐 Assumptions

- The key that lists the lenses in a workflow pack, and its format, are not stated. It is taken as a kebab-case key of the review step (D38), optional, and absent means the specifications lens alone.
- A pack may list only the five lenses that REQ-T06-17 and UC-F5-06 name, since no page allows another.
- The specifications give each lens its name and no further instructions. Each prompt stays limited to its name and to the checks UC-F5-06 states.
- The roadmap row names only `src/hscaffold/module/ticket/review/` and its tests. Since the pack sets the lenses, the ticket also changes the pack's step model, the pack data and the review templates where needed.
- The specifications say nothing about two lenses reporting the same problem. Every finding is kept with its own lens.
- Which reviewers run a confirming round is not stated. The most conservative reading is taken: one per lens that has an open blocking finding.
- A lens whose reviewer returns no structured verdict is asked once more, then the whole review stops without approving, as UC-F5-06 states for a reviewer.
- REQ-T06-17, UC-F5-06, FL-F5-02 and BR-F5-12 are marked proposed, waiting for the owner's confirmation of their "(Proposed)" items.
- The key that lists the lenses in a workflow pack, and its format, are not stated. It is taken as a kebab-case key of the review step (D38), optional, and absent means the specifications lens alone.
- A pack may list only the five lenses that REQ-T06-17 and UC-F5-06 name, since no page allows another.
- The specifications give each lens its name and no further instructions. Each prompt stays limited to its name and to the checks UC-F5-06 states.
- The roadmap row names only `src/hscaffold/module/ticket/review/` and its tests. Since the pack sets the lenses, the ticket also changes the pack's step model, the pack data and the review templates where needed.
- The specifications say nothing about two lenses reporting the same problem. Every finding is kept with its own lens.
- Which reviewers run a confirming round is not stated. The most conservative reading is taken: one per lens that has an open blocking finding.
- A lens whose reviewer returns no structured verdict is asked once more, then the whole review stops without approving, as UC-F5-06 states for a reviewer.
- REQ-T06-17, UC-F5-06, FL-F5-02 and BR-F5-12 are marked proposed, waiting for the owner's confirmation of their "(Proposed)" items.
- The key that lists a pack's review lenses is `lenses`, an optional kebab-case key of the review step (D38). It is allowed only on a `run-agent` step whose agent kind is `reviewer`, and an absent or empty key means the specifications lens alone (from TICKET.md's assumptions).
- A pack may list only the five lenses REQ-T06-17 and UC-F5-06 name, held in a new `ReviewLens` StrEnum in `model/engine/orchestrator/pack/enums.py`. It sits beside `StepKind` because the pack sets the lenses, and so that `model/engine` never imports `model/module` (D54 layers).
- The shipped `default` pack in `src/hscaffold/conf/app.yaml` is left unchanged: its review step has no `lenses` key, which means today's single specifications review (D47). This way the T5.15 tests (`test_flow`, `test_parity`, round trips) pass unchanged (NFR-MAINT-10).
- `WorkflowStep` leaves an empty `lenses` out of its dump (a wrap serialiser like `OrchestratorConfig.serialize_section`), so the T5.15 round-trip test, which compares the whole dump, passes unchanged. `AGENT_FIELDS` is not changed for the same reason.
- The review prompt templates (`src/hscaffold/conf/templates/ticket/review/full.md` and `confirm.md`) are not changed. Any change under `src/hscaffold/conf/` needs its README, `src/hscaffold/conf/README.md`, which T6.16 holds, and this plan gives no task a file another ticket holds. So every lens's reviewer gets today's prompt, and the engine sets each finding's lens to its reviewer's lens. Naming the lens in the prompt (a `{{lens}}` placeholder) and documenting the `lenses` key in `conf/README.md` are follow-ups once T6.16 releases that README. If the person wants them in this ticket, the plan must be changed so that it waits for T6.16.
- `ReviewAgent.values()` keeps exactly its five keys, because a T5.09 test checks that set, so the lens is not passed as a template value.
- `ReviewFinding.lens` stays a free string (the T5.09 model is unchanged). A saved finding whose lens names no `ReviewLens` is confirmed by the first lens of the pack.
- Every finding is kept with its own lens, including two lenses that report the same problem (from TICKET.md's assumptions).
- A confirming round runs one reviewer per lens that has an open blocking finding, each given only its own findings. This is the most conservative reading, from TICKET.md's assumptions.
- A lens whose reviewer gives no structured verdict is asked once more (inside `ReviewAgent`, as today). Then the whole review stops with `SETicketReviewNoVerdict` once every other lens has finished, and nothing is approved (UC-F5-06, error flow 3).
- Being counted against `orchestrator.max-agents` means the panel never runs more reviewers at once than `max-agents`, 8 when the section is absent (NFR-PERF-07). No other agent of the ticket runs during its review.
- No new progress event is added: the review's events stay exactly as in T5.09, and the lenses are only logged, so the T5.09 tests of events pass unchanged.
- `TicketRun` (`src/hscaffold/module/ticket/run/run.py`) is not changed: `TicketReview` reads the lenses itself, and `ReviewAgent.for_lens` reuses the `TicketAgent` that `TicketRun` already builds with its adapter.
- The new `TicketReview` tests go in `tests/module/ticket/review/review/lensed/`, because `tests/module/ticket/review/review/` is at its limit of five Python files (planner facts). `ReviewLensChoice` goes in `src/hscaffold/module/ticket/review/choice/choice.py`, tested in `tests/module/ticket/review/choice/test_choice.py`. Neither folder is named `lens`, because the `folder-names` rule (`FolderWord` of `tests/convention/scanner/name/word.py`) reads a name ending in `s` as a plural, and `lens` is not in its `UNCOUNTABLE` list.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05) | 5 of 5 |
| 2 | [K06](#k06) | 1 of 1 |
| 3 | [K07](#k07), [K08](#k08), [K11](#k11) | 3 of 3 |
| 4 | [K09](#k09) | 1 of 1 |
| 5 | [K10](#k10) | 1 of 1 |
| 6 | [K12](#k12) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the ReviewLens enum and the lenses key of a workflow step | 🧪 test-writer | none | [K06](#k06) |
| 1 | [K02](#k02) Tests: a reviewer agent that carries its lens | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K03](#k03) Tests: the lenses of a project's workflow pack | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K04](#k04) Tests: the panel that runs one reviewer per lens at once and merges their findings | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K05](#k05) Tests: the ticket review with several lenses, full and confirm rounds | 🧪 test-writer | none | [K10](#k10) |
| 2 | [K06](#k06) Model: ReviewLens and the lenses key of a workflow step | 🐍 implementer | [K01](#k01) | [K07](#k07), [K08](#k08), [K11](#k11) |
| 3 | [K07](#k07) Module: the reviewer agent carries its lens | 🐍 implementer | [K02](#k02), [K06](#k06) | [K09](#k09), [K12](#k12) |
| 3 | [K08](#k08) Module: the lenses of the project's workflow pack | 🐍 implementer | [K03](#k03), [K06](#k06) | [K10](#k10), [K12](#k12) |
| 3 | [K11](#k11) README: the lenses key of the workflow pack models | 📝 doc-writer | [K06](#k06) | none |
| 4 | [K09](#k09) Module: the review panel, one reviewer per lens at once, findings merged | 🐍 implementer | [K04](#k04), [K07](#k07) | [K10](#k10), [K12](#k12) |
| 5 | [K10](#k10) Module: the ticket review asks every lens of the pack | 🐍 implementer | [K05](#k05), [K08](#k08), [K09](#k09) | [K12](#k12) |
| 6 | [K12](#k12) README: review lenses in the ticket module | 📝 doc-writer | [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the ReviewLens enum and the lenses key of a workflow step"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: a reviewer agent that carries its lens"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the lenses of a project's workflow pack"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the panel that runs one reviewer per lens at once and merges their findings"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: the ticket review with several lenses, full and confirm rounds"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K06["K06 · 🐍 implementer<br/>Model: ReviewLens and the lenses key of a workflow step"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K07["K07 · 🐍 implementer<br/>Module: the reviewer agent carries its lens"]:::implementer
    K08["K08 · 🐍 implementer<br/>Module: the lenses of the project's workflow pack"]:::implementer
    K11["K11 · 📝 doc-writer<br/>README: the lenses key of the workflow pack models"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Module: the review panel, one reviewer per lens at once, findings merged"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Module: the ticket review asks every lens of the pack"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K12["K12 · 📝 doc-writer<br/>README: review lenses in the ticket module"]:::doc_writer
  end
  K01 --> K06
  K02 --> K07
  K06 --> K07
  K03 --> K08
  K06 --> K08
  K06 --> K11
  K04 --> K09
  K07 --> K09
  K05 --> K10
  K08 --> K10
  K09 --> K10
  K07 --> K12
  K08 --> K12
  K09 --> K12
  K10 --> K12
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the ReviewLens enum and the lenses key of a workflow step

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/orchestrator/pack/test_enums.py`
- `tests/model/engine/orchestrator/pack/step/test_lens.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/pack/step/test_lens.py tests/model/engine/orchestrator/pack/test_enums.py --collect-only -q` collects the new tests. They fail only because `ReviewLens`, `SEWorkflowStepInvalidLenses` and the `lenses` field do not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests for the review lenses of a workflow pack step, before the code (TKT-4). Specifications: REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), the layout (docs/specs/03-technical/repository-layout.md).

1. In the existing `tests/model/engine/orchestrator/pack/test_enums.py`, add methods to the one existing `TestEnums` class and leave its two current tests as they are. The new tests check that `ReviewLens` is exactly the five members, in the order of the interface, and that every value is kebab-case.
2. Create `tests/model/engine/orchestrator/pack/step/test_lens.py` with one class, `TestWorkflowStepLens`. It covers:
   - `lenses` defaults to `[]`, and `None` becomes `[]`.
   - A reviewer `run-agent` step accepts any distinct subset of the five lenses, in the given order.
   - `review_lenses()` gives the lenses, or `[ReviewLens.SPECIFICATIONS]` when there are none.
   - Bad values raise `SEWorkflowStepInvalidLenses`, with a message that starts with `Invalid lenses: ` (parametrise them): a string, an unknown lens such as `style`, a non-string item, a repeated lens.
   - `lenses` on a step of another kind, or on a `run-agent` step whose agent kind is not `reviewer` (such as `planner`, or no agent kind), raises `SEWorkflowStepFieldMisplaced`, whose message names `lenses`.
   - The dump of a step without lenses has no `lenses` key, so the existing round trip of `test_step.py` stays true.
   - The dump of a step with lenses holds `"lenses": [values]` and validates back to an equal step.
   - `SEWorkflowStepInvalidLenses` is a subclass of `SEInvalidWorkflowStepException`.

Do not change `tests/model/engine/orchestrator/pack/step/test_step.py`: the T5.15 tests must pass unchanged (NFR-MAINT-10, docs/specs/05-non-functional/maintainability.md).

Follow AGENT.md, Tests: `test_<subject>.py`, one `Test<Subject>` class per file, test names written as sentences, `pytest.raises` on the precise exception, `parametrize` for cases of the same behaviour, no `__init__.py`, no mocks.

Interface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.pack.enums` (existing file, `StepKind` unchanged):
- `@unique class ReviewLens(StrEnum)`, written before `StepKind` because enums are sorted by name. Members in this order: `SPECIFICATIONS = "specifications"`, `TESTS = "tests"`, `SECURITY = "security"`, `PERFORMANCE = "performance"`, `READABILITY = "readability"`.

Module `hscaffold.model.engine.orchestrator.pack.step.exception.workflow_step_exceptions` (existing file), re-exported in the sorted `__all__` of `hscaffold.model.engine.orchestrator.pack.step.exception`:
- `class SEWorkflowStepInvalidLenses(SEInvalidWorkflowStepException)`, docstring "Exception raised when an invalid ``lenses`` is provided."

Module `hscaffold.model.engine.orchestrator.pack.step.step`, `class WorkflowStep(BaseModel)` (existing). Every current field, ClassVar, validator and message stays unchanged, and `AGENT_FIELDS` is still exactly `("agent_kind", "tier", "reasoning", "max_turns", "max_agents", "tests_first", "tools", "capabilities")`. New members:
- Field `lenses: List[ReviewLens] = Field(default_factory=list, description="The review lenses the step runs, the specifications lens alone when empty.")`, read and written under the key `lenses`.
- `@field_validator("lenses", mode="before") def validate_lenses(cls, value: JsonValue) -> List[ReviewLens]`:
  - `None` gives `[]`.
  - A list of distinct known values gives the members in the given order.
  - Anything else raises `SEWorkflowStepInvalidLenses`: no list, an unknown value such as `"style"`, a non-string item, a repeated value. The message reads `Invalid lenses: {value!r}.`, then `Must be a list of distinct values among specifications, tests, security, performance, readability.`
- The existing `@model_validator(mode="after") def validate_step(self) -> WorkflowStep` keeps its current check first. It then raises `SEWorkflowStepFieldMisplaced` when `lenses` is non-empty and the step's `kind` is not `StepKind.RUN_AGENT`, or its `agent_kind` is not `AgentKind.REVIEWER`. The message names `lenses` and the step's name.
- `@model_serializer(mode="wrap") def serialize_step(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`: the default dump, without the `lenses` key while `lenses` is empty. Non-empty lenses are dumped as their string values.
- `def review_lenses(self) -> List[ReviewLens]`: `list(self.lenses)`, or `[ReviewLens.SPECIFICATIONS]` when it is empty (D47).

`AgentKind` is `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`. `StepKind` is `hscaffold.model.engine.orchestrator.pack.enums.StepKind`.

### <a id="k02"></a>K02: Tests: a reviewer agent that carries its lens

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/review/agent/test_lens.py`

**Done when:** `uv run pytest tests/module/ticket/review/agent/test_lens.py --collect-only -q` collects the new tests. They fail only because `ReviewLens`, `ReviewAgent.lens` and `ReviewAgent.for_lens` do not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the lens of `ReviewAgent`, before the code (TKT-4). Specifications: REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Create `tests/module/ticket/review/agent/test_lens.py` with one class, `TestReviewAgentLens`. It covers:
- `ReviewAgent(tmp_path).lens` is `ReviewLens.SPECIFICATIONS`, and a lens given to the constructor is kept.
- `for_lens` with the agent's own lens returns the same object (`is`).
- `for_lens` with another lens returns a `ReviewAgent` with that lens, the same root, and the same `TicketAgent` object (`is`). The original agent's lens is unchanged.
- `values()` of a reviewer of another lens still returns exactly the keys `ticket`, `ticket-file`, `diff`, `assumptions` and `findings` (the prompt templates are unchanged).

Pass a real `TicketAgent(tmp_path)` where the tests need one, and call no AI tool.

Do not change `tests/module/ticket/review/agent/test_agent.py` or `stand_in_reviewer.py`: the T5.09 tests must pass unchanged (NFR-MAINT-10, docs/specs/05-non-functional/maintainability.md).

Follow AGENT.md, Tests: one `Test<Subject>` class per file, no async test (a coroutine runs through `asyncio.run`), no mocks, test names written as sentences.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.agent.agent`, `class ReviewAgent` (existing, no base class). Its ClassVars, `values()` and `review()` stay unchanged, and `values()` still returns exactly the keys `ticket`, `ticket-file`, `diff`, `assumptions` and `findings`.
- `def __init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`. It keeps `root`, `agent` (`TicketAgent(root)` when `None`), `logger` and a new attribute `lens: ReviewLens`.
- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` when `lens is self.lens`. Otherwise a new `ReviewAgent(self.root, self.agent, lens)`, which shares the same `TicketAgent` object and root. It never changes `self`.
- `def values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> Dict[str, str]`: unchanged.
- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`: unchanged. Raises `SETicketReviewNoVerdict` and `SETicketToolMissing`.

`ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, a `StrEnum` with these members in order: `SPECIFICATIONS = "specifications"`, `TESTS = "tests"`, `SECURITY = "security"`, `PERFORMANCE = "performance"`, `READABILITY = "readability"`. `TicketAgent` is `hscaffold.module.ticket.agent.agent.TicketAgent`. `ReviewMode`, `ReviewFinding` and `ReviewAnswer` come from `hscaffold.model.module.ticket.review` (`enums`, `finding.finding`, `answer.answer`).

### <a id="k03"></a>K03: Tests: the lenses of a project's workflow pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/review/choice/test_choice.py`

**Done when:** `uv run pytest tests/module/ticket/review/choice/test_choice.py --collect-only -q` collects the new tests. They fail only because `hscaffold.module.ticket.review.choice.choice` does not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `ReviewLensChoice`, which reads the review lenses from the project's workflow pack, before the code (TKT-4). Specifications: REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), and the configuration page's orchestrator section (docs/technical/configuration.md#orchestrator, read only).

Create `tests/module/ticket/review/choice/test_choice.py` with one class, `TestReviewLensChoice`. The folder is `choice/`, never `lens/`: the `folder-names` rule judges `lens` plural. It covers:
- `ReviewLensChoice().lenses(None)` and `lenses(OrchestratorConfig())` both give `[ReviewLens.SPECIFICATIONS]`: the shipped `default` pack is today's single review.
- A pack named in `OrchestratorConfig(workflow="lensed")`, whose review step lists `lenses: [specifications, tests, security]`, gives those three lenses in order.
- A pack with no step of agent kind `reviewer` gives `[ReviewLens.SPECIFICATIONS]`. Skip this case if no valid pack can lack one; the pack model's controls decide.
- A pack name that does not exist raises `SEWorkflowPackMissing`, unchanged.

To build a test pack:
1. Take `WorkflowPackFile().read("default").model_dump(mode="json")`.
2. Rename it and add `lenses` to its `review` step.
3. Write it with `yaml.safe_dump` to `tmp_path / "lensed.yaml"`, opened with `encoding="utf-8"`.
4. Read it with `ReviewLensChoice(WorkflowPackChoice(WorkflowPackFile(folder=tmp_path, version=<a version inside the pack's engine range, such as "0.1.0">)))`.

Write no YAML file in the repository: YAML lives only in `src/hscaffold/conf/`.

Follow AGENT.md, Tests: one `Test<Subject>` class per file, no mocks, test names written as sentences.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.choice.choice`, `class ReviewLensChoice` (no base class):
- `def __init__(self, packs: Optional[WorkflowPackChoice] = None, logger: Optional[Logger] = None) -> None`. Attributes: `packs: WorkflowPackChoice` (`WorkflowPackChoice()` when `None`) and `logger: Logger`.
- `def lenses(self, orchestrator: Optional[OrchestratorConfig]) -> List[ReviewLens]`: calls `self.packs.choose(orchestrator)` and returns `review_lenses()` of the pack's first step whose `agent_kind` is `AgentKind.REVIEWER`. Returns `[ReviewLens.SPECIFICATIONS]` when the pack has no such step. It raises, unchanged, the errors of `WorkflowPackChoice.choose` (from `hscaffold.engine.orchestrator.pack.exception`): `SEWorkflowPackMissing`, `SEWorkflowPackUnreadable`, `SEWorkflowPackStepKindUnknown`, `SEWorkflowPackInvalid`, `SEWorkflowPackEngineExcluded`.

Built on:
- `hscaffold.engine.orchestrator.pack.choice.choice.WorkflowPackChoice(packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None)`, with `choose(config: Optional[OrchestratorConfig]) -> WorkflowPack`. It gives the `default` pack when the config or its `workflow` is `None`.
- `hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None)`, with `read(name: str) -> WorkflowPack`. It reads `<folder>/<name>.yaml` when a folder is given, else the `workflow-pack` section of `app.yaml`.
- `hscaffold.model.core.config.orchestrator.config.OrchestratorConfig`, with `workflow: Optional[str]` and `max_agents: int` (default 8).
- `hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep`, with `agent_kind: Optional[AgentKind]`, `lenses: List[ReviewLens]` and `review_lenses() -> List[ReviewLens]` (the lenses, or `[ReviewLens.SPECIFICATIONS]` when empty).
- `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = "specifications"`, `TESTS = "tests"`, `SECURITY = "security"`, `PERFORMANCE = "performance"`, `READABILITY = "readability"`.
- `hscaffold.model.extension.adapter.ai.run.enums.AgentKind` (`REVIEWER`).

### <a id="k04"></a>K04: Tests: the panel that runs one reviewer per lens at once and merges their findings

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/review/panel/panel/stand_in_lens_reviewer.py`
- `tests/module/ticket/review/panel/panel/helpers.py`
- `tests/module/ticket/review/panel/panel/test_assignment.py`
- `tests/module/ticket/review/panel/panel/test_verdict.py`
- `tests/module/ticket/review/panel/panel/test_limit.py`

**Done when:** `uv run pytest tests/module/ticket/review/panel --collect-only -q` collects the new tests. They fail only because `hscaffold.module.ticket.review.panel.panel` and the lens of `ReviewAgent` do not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `ReviewPanel`, before the code (TKT-4). Specifications: REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md, alternative flow 4, error flow 3), BR-F5-06 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), NFR-PERF-07 (docs/specs/05-non-functional/performance.md#measure, at most 8 agents at once).

`panel.py` needs several test classes, so its tests share the folder `tests/module/ticket/review/panel/panel/`, five Python files at most:
- `stand_in_lens_reviewer.py`: one class, `StandInLensReviewer(ReviewAgent)`. It is built with `(root, script: Dict[ReviewLens, Union[ReviewAnswer, SETicketReviewError]], lens: ReviewLens = ReviewLens.SPECIFICATIONS, shared: Optional[<a record object>] = None)` and calls `super().__init__(root, None, lens)`.
  - It overrides `for_lens` to return a sibling stand-in of that lens, sharing the script and the record.
  - It overrides `async review(...)` with the exact `ReviewAgent.review` signature. That method records `(lens, mode, findings)`, keeps a running count and its peak, waits `await asyncio.sleep(0.02)`, then returns or raises its lens's scripted entry.
  - Write the shared record as plain attributes on the stand-in, or as a small class of its own file. One class per file.
- `helpers.py`: shared functions, such as building a `HarnessConfig` whose `orchestrator` is `None` or an `OrchestratorConfig(max_agents=n)`, and findings of a given lens and severity. Copy the way the existing tests build a valid `HarnessConfig`, for example `tests/module/ticket/review/review/helpers.py` with `SampleRepository` and `TicketFlow.harness()`, or `model_copy(update=...)` of a validated one.
- `test_assignment.py`, `TestReviewPanelAssignment`:
  - In full mode there is one pair per lens, in order.
  - In confirm mode, findings are grouped by their lens. Only lenses with findings get a pair, and the order of each lens's findings is kept.
  - A finding whose lens string names no `ReviewLens` (such as `safety`) goes to the first lens given.
  - No finding gives `[]`.
- `test_verdict.py`, `TestReviewPanelVerdict`:
  - With three lenses, the reviewer of each lens is called once with its own findings.
  - The answer merges the findings in assignment order, each set to its reviewer's lens even when the reviewer wrote another lens.
  - Two lenses that report the same text keep both findings.
  - The verdict is `changes` when any merged finding is blocking, else `approve`, and follow-ups alone approve.
  - A lens that raises `SETicketReviewNoVerdict` makes `verdict` raise that same exception object, after every other lens has finished (every lens was called).
  - When several lenses fail, the first in assignment order wins.
  - Confirm mode with no findings approves without calling any reviewer.
- `test_limit.py`, `TestReviewPanelLimit`:
  - `limit` is `orchestrator.max_agents`, and 8 when the section is absent.
  - Three lenses with the default limit reach a peak of 3 reviewers at once.
  - Three lenses with `max_agents=2` never exceed 2.

Run coroutines through `asyncio.run` inside sync tests: there are no async tests (`async-test` convention). No mocks. Test names are written as sentences, one `Test<Subject>` class per file, no `__init__.py`.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.panel.panel`, `class ReviewPanel` (no base class):
- `def __init__(self, reviewer: ReviewAgent, logger: Optional[Logger] = None) -> None`. Attributes: `reviewer: ReviewAgent` and `logger: Logger`.
- `def assignments(self, lenses: List[ReviewLens], mode: ReviewMode, findings: List[ReviewFinding]) -> List[Tuple[ReviewLens, List[ReviewFinding]]]`:
  - `ReviewMode.FULL`: one pair per lens of `lenses`, in that order, each with `list(findings)`.
  - `ReviewMode.CONFIRM`: pairs only for the lenses that receive at least one finding. A finding goes to the `ReviewLens` whose value equals its `lens` string, else to `lenses[0]`. The pairs follow the order of `lenses` first, then the other `ReviewLens` members in enum order, and each pair's findings keep their given order. No finding gives `[]`.
- `def limit(self, config: HarnessConfig) -> int`: `config.orchestrator.max_agents`, or `OrchestratorConfig().max_agents` (8) when `config.orchestrator` is `None`.
- `async def verdict(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding], lenses: List[ReviewLens]) -> ReviewAnswer`:
  - For each pair `(lens, own)` of `self.assignments(lenses, mode, findings)`, it awaits `self.reviewer.for_lens(lens).review(config, ticket_id, mode, diff, assumptions, own)`.
  - The calls run concurrently, never more than `self.limit(config)` at once (`asyncio.Semaphore`), and all are awaited (`asyncio.gather(..., return_exceptions=True)`).
  - If any lens raised, it logs at ERROR and re-raises, unchanged, the exception of the first failing lens in assignment order. Its `Raises:` lists `SETicketReviewNoVerdict` and `SETicketToolMissing`.
  - Otherwise it returns `ReviewAnswer(verdict=ReviewDecision.CHANGES if any merged finding is blocking else ReviewDecision.APPROVE, findings=merged)`. `merged` is each lens's answer findings in assignment order, each as `finding.model_copy(update={"lens": lens.value})`, with duplicates across lenses kept.
  - With no pair, it returns `ReviewAnswer(verdict=ReviewDecision.APPROVE, findings=[])` and calls no reviewer.

Built on `hscaffold.module.ticket.review.agent.agent.ReviewAgent` (existing, no base class):
- `__init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`, with attribute `lens: ReviewLens`.
- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` when `lens is self.lens`, else `ReviewAgent(self.root, self.agent, lens)`.
- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`, which raises `SETicketReviewNoVerdict` and `SETicketToolMissing`.

Other types:
- `ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = "specifications"`, `TESTS = "tests"`, `SECURITY = "security"`, `PERFORMANCE = "performance"`, `READABILITY = "readability"`.
- `ReviewMode` (`FULL`, `CONFIRM`), `ReviewDecision` (`APPROVE`, `CHANGES`) and `FindingSeverity` come from `hscaffold.model.module.ticket.review.enums`.
- `ReviewFinding(lens: str = "specifications", severity, file, line, text)`, with property `blocking`, is in `hscaffold.model.module.ticket.review.finding.finding`.
- `ReviewAnswer(verdict, findings)`, with properties `blocking` and `follow_ups`, is in `hscaffold.model.module.ticket.review.answer.answer`.
- `SETicketReviewNoVerdict` and `SETicketReviewError` are in `hscaffold.module.ticket.review.exception`.
- `HarnessConfig` is in `hscaffold.model.core.config.harness.config.config` (field `orchestrator: Optional[OrchestratorConfig]`).
- `OrchestratorConfig` is in `hscaffold.model.core.config.orchestrator.config` (field `max_agents: int`, default 8).

### <a id="k05"></a>K05: Tests: the ticket review with several lenses, full and confirm rounds

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/review/review/lensed/helpers.py`
- `tests/module/ticket/review/review/lensed/stand_in_lens_choice.py`
- `tests/module/ticket/review/review/lensed/stand_in_lens_agent.py`
- `tests/module/ticket/review/review/lensed/test_full.py`
- `tests/module/ticket/review/review/lensed/test_confirm.py`
- `tests/module/ticket/review/review/lensed/choice/stand_in_lens_choice.py`

**Done when:** `uv run pytest tests/module/ticket/review/review/lensed --collect-only -q` collects the new tests. They fail only because the `lenses` argument of `TicketReview`, `ReviewLensChoice`, `ReviewPanel` and `ReviewAgent.for_lens` do not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `TicketReview` with lenses, before the code (TKT-4). They prove the acceptance criteria of T5.21 (docs/tickets/T5.21/TICKET.md). Specifications:
- REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)
- UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md)
- BR-F5-06 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)
- BR-F5-07 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- NFR-MAINT-10 (docs/specs/05-non-functional/maintainability.md#measure)

`tests/module/ticket/review/review/` is at its limit of five Python files, so these tests go in the sub-folder `tests/module/ticket/review/review/lensed/` (never `lens/`, which the `folder-names` rule judges plural). Do not change any existing file of `tests/module/ticket/review/review/`. You may import from it by full path, for example `from tests.module.ticket.review.review.helpers import a_repository, ticket_folder, StandInFixer, TICKET, OWN_FILES, record_file`.

Files:
- `stand_in_lens_choice.py`: `StandInLensChoice(ReviewLensChoice)`, built with fixed lenses. Its `lenses(orchestrator)` returns them.
- `stand_in_lens_agent.py`: `StandInLensAgent(ReviewAgent)`.
  - It holds a per-lens script of answers, a list `ReviewLens -> List[Union[ReviewAnswer, SETicketReviewError]]` shared across siblings.
  - Its `for_lens(lens)` returns a sibling sharing the script and one call record.
  - Its `async review(...)`, with the exact `ReviewAgent.review` signature, records `(lens, mode, findings)`, counts the reviewers running at once and their peak, awaits `asyncio.sleep(0.02)`, and pops its lens's next entry, raising it when it is an error.
  - It calls `super().__init__(root, None, lens)`.
- `helpers.py`: shared builders, such as `a_lensed_review(root, lenses, script, fixer=None) -> Tuple[TicketReview, StandInLensAgent, StandInFixer]` and findings of a given lens.
- `test_full.py`, `TestLensedFullReview`:
  - With three lenses (specifications, tests, security), the full review calls each lens once in `full` mode, at once (peak 3).
  - The approved record merges the follow-ups of every lens, each naming its lens.
  - `REVIEW.md` is written, and the follow-ups are in `PROGRESS.md`.
  - Blocking findings of two lenses go to the fixer together in one fix round.
  - A lens without a verdict (`SETicketReviewNoVerdict`) makes `review()` raise it, with no `REVIEW.md` written.
  - With the real `ReviewLensChoice()` and the shipped `default` pack, exactly one reviewer runs, with the specifications lens (D47).
  - After an approval of every lens, no commit is made: `git rev-list --count HEAD` is unchanged, and `PROGRESS.md` holds no push approval (BR-F5-07).
- `test_confirm.py`, `TestLensedConfirmReview`:
  - After a fix round, the confirm round runs only the lenses that had a blocking finding, each in `confirm` mode with only its own findings.
  - A re-run with a saved record holding blocking findings of two lenses runs a confirm-only review of exactly those lenses and no full review.
  - Blocking findings left after `TicketReview.FIX_ROUNDS_MAX` fix rounds raise `SETicketReviewBlocked`, and the saved record keeps each finding's lens.
  - Follow-ups never hold the approval.

Run coroutines through `asyncio.run` in sync tests: there are no async tests. No mocks. One `Test<Subject>` class per file, test names written as sentences, no `__init__.py`.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.review`, `class TicketReview(TicketFlow)` (existing). Its ClassVars (`FIX_ROUNDS_MAX = 2`, `FULL_EVENT`, `CONFIRM_EVENT`, `APPROVED_EVENT`, `STOPPED_EVENT`) and events stay unchanged.
- `def __init__(self, root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, lenses: Optional[ReviewLensChoice] = None, logger: Optional[Logger] = None) -> None`. New attributes: `lenses: ReviewLensChoice` (`ReviewLensChoice()` when `None`) and `panel: ReviewPanel` (`ReviewPanel(self.agent)`).
- `async def review(self) -> ReviewRecord`. The flow is today's, with these differences:
  - The lenses are read once per call, as `self.lenses.lenses(config.orchestrator)`, where `config` is `self.harness()`.
  - Every ask of the reviewers calls `self.panel.verdict(config, ticket, mode, diff, assumptions, open_blocking_findings, lenses)`: `[]` in a full review, the open blocking findings in a confirm review.
  - The full review runs every lens once, at once. Each fix round gets every merged blocking finding.
  - Each confirm round runs only the lenses with an open blocking finding, each with only its own findings.
  - Follow-ups of every lens are merged and never hold the approval.
  - It commits and pushes nothing.
  - It raises what it raises today (`SETicketIdInvalid`, `SETicketConfigRefused`, `SETicketModuleOff`, `SETicketReviewBlocked`, `SETicketReviewFixFailed`, `SETicketReviewNoVerdict`) and the `SEWorkflowPack*` errors of `ReviewLensChoice.lenses`.

Module `hscaffold.module.ticket.review.choice.choice`, `class ReviewLensChoice`:
- `__init__(self, packs: Optional[WorkflowPackChoice] = None, logger: Optional[Logger] = None) -> None`.
- `def lenses(self, orchestrator: Optional[OrchestratorConfig]) -> List[ReviewLens]`: the `review_lenses()` of the first `reviewer` step of `WorkflowPackChoice.choose(orchestrator)`, or `[ReviewLens.SPECIFICATIONS]` when the pack has none.

Module `hscaffold.module.ticket.review.panel.panel`, `class ReviewPanel`:
- `__init__(self, reviewer: ReviewAgent, logger: Optional[Logger] = None) -> None`.
- `def assignments(self, lenses: List[ReviewLens], mode: ReviewMode, findings: List[ReviewFinding]) -> List[Tuple[ReviewLens, List[ReviewFinding]]]`. In full mode, one pair per lens with all findings. In confirm mode, only the lenses with findings: a finding goes to the lens its `lens` string names, else to `lenses[0]`.
- `def limit(self, config: HarnessConfig) -> int`: `orchestrator.max_agents`, 8 when the section is absent.
- `async def verdict(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding], lenses: List[ReviewLens]) -> ReviewAnswer`. It runs `self.reviewer.for_lens(lens).review(config, ticket_id, mode, diff, assumptions, own)` per pair, at once, at most `limit` together. It re-raises unchanged the error of the first failing lens after every lens has finished. Otherwise it returns the merged findings, each set to its lens's value, with verdict `changes` if any is blocking, else `approve`.

Module `hscaffold.module.ticket.review.agent.agent`, `class ReviewAgent`:
- `__init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`, with attribute `lens: ReviewLens`.
- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` for its own lens, else `ReviewAgent(self.root, self.agent, lens)`.
- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`: unchanged.

Other types:
- `ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = "specifications"`, `TESTS = "tests"`, `SECURITY = "security"`, `PERFORMANCE = "performance"`, `READABILITY = "readability"`.
- `ReviewRecord(ticket, mode, rounds, tree, blocking, follow_ups)` is in `hscaffold.model.module.ticket.review.record.record`.
- `ReviewRecordFile(folder)`, with `read()` and `write(record)`, is in `hscaffold.module.ticket.review.record.record`.
- `SETicketReviewBlocked`, `SETicketReviewNoVerdict` and `SETicketReviewError` are in `hscaffold.module.ticket.review.exception`.

### <a id="k06"></a>K06: Model: ReviewLens and the lenses key of a workflow step

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K07](#k07), [K08](#k08), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/pack/enums.py`
- `src/hscaffold/model/engine/orchestrator/pack/step/step.py`
- `src/hscaffold/model/engine/orchestrator/pack/step/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/pack/step/exception/workflow_step_exceptions.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/pack tests/engine/orchestrator/pack -n 2` passes, with every T5.15 test unchanged. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/engine/orchestrator/pack` and `uv run mypy src/hscaffold/model/engine/orchestrator/pack` report nothing.

**Brief:**

Add the review lenses to the workflow pack's step model, so that a pack sets the review lenses as data. Specifications:
- REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)
- UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
- The layout (docs/specs/03-technical/repository-layout.md)

Make the tests of K01 pass: `tests/model/engine/orchestrator/pack/step/test_lens.py` and the new tests of `tests/model/engine/orchestrator/pack/test_enums.py`.

The key is `lenses` (kebab-case, D38). It is optional, and absent or empty means the specifications lens alone. It is allowed only on a `run-agent` step whose agent kind is `reviewer`.

Do not change `AGENT_FIELDS`, any current field, validator or message, or `src/hscaffold/conf/app.yaml`: the shipped `default` pack keeps no `lenses` key. Every test of T5.15 must pass unchanged (NFR-MAINT-10), and that is why `serialize_step` leaves out an empty `lenses`.

Follow AGENT.md's Pydantic and model rules:
- `Field(description=...)` on the field.
- A `validate_lenses` validator, `mode="before"`, with no `@classmethod`.
- The exception goes in the grouped `workflow_step_exceptions.py`, sorted by name, and is re-exported in the sorted `__all__`.
- A message reads `Invalid lenses: {value!r}.` then `Must be ...`, one sentence per line, the first ending with `# noqa: E501` when there are two lines.
- The model never logs.
- Google docstrings, with `Attributes:` updated.
- `ReviewLens` uses `@unique`, its members are listed under `Attributes:`, and it is written before `StepKind`.

Interface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.pack.enums` (existing file, `StepKind` unchanged):
- `@unique class ReviewLens(StrEnum)`, written before `StepKind` because enums are sorted by name. Members in this order: `SPECIFICATIONS = "specifications"`, `TESTS = "tests"`, `SECURITY = "security"`, `PERFORMANCE = "performance"`, `READABILITY = "readability"`.

Module `hscaffold.model.engine.orchestrator.pack.step.exception.workflow_step_exceptions` (existing file), re-exported in the sorted `__all__` of `hscaffold.model.engine.orchestrator.pack.step.exception`:
- `class SEWorkflowStepInvalidLenses(SEInvalidWorkflowStepException)`, docstring "Exception raised when an invalid ``lenses`` is provided."

Module `hscaffold.model.engine.orchestrator.pack.step.step`, `class WorkflowStep(BaseModel)` (existing). Every current field, ClassVar, validator and message stays unchanged, and `AGENT_FIELDS` is still exactly `("agent_kind", "tier", "reasoning", "max_turns", "max_agents", "tests_first", "tools", "capabilities")`. New members:
- Field `lenses: List[ReviewLens] = Field(default_factory=list, description="The review lenses the step runs, the specifications lens alone when empty.")`, read and written under the key `lenses`.
- `@field_validator("lenses", mode="before") def validate_lenses(cls, value: JsonValue) -> List[ReviewLens]`:
  - `None` gives `[]`.
  - A list of distinct known values gives the members in the given order.
  - Anything else raises `SEWorkflowStepInvalidLenses`: no list, an unknown value such as `"style"`, a non-string item, a repeated value. The message reads `Invalid lenses: {value!r}.`, then `Must be a list of distinct values among specifications, tests, security, performance, readability.`
- The existing `@model_validator(mode="after") def validate_step(self) -> WorkflowStep` keeps its current check first. It then raises `SEWorkflowStepFieldMisplaced` when `lenses` is non-empty and the step's `kind` is not `StepKind.RUN_AGENT`, or its `agent_kind` is not `AgentKind.REVIEWER`. The message names `lenses` and the step's name.
- `@model_serializer(mode="wrap") def serialize_step(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`: the default dump, without the `lenses` key while `lenses` is empty. Non-empty lenses are dumped as their string values.
- `def review_lenses(self) -> List[ReviewLens]`: `list(self.lenses)`, or `[ReviewLens.SPECIFICATIONS]` when it is empty (D47).

`AgentKind` is `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`. `StepKind` is `hscaffold.model.engine.orchestrator.pack.enums.StepKind`.

### <a id="k07"></a>K07: Module: the reviewer agent carries its lens

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K06](#k06) | [K09](#k09), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/review/agent/agent.py`

**Done when:** `uv run pytest tests/module/ticket/review/agent -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/review/agent` reports nothing.

**Brief:**

Give `ReviewAgent` a lens and a `for_lens` method, so that one reviewer per lens can run on the same AI tool call. Specifications:
- REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)
- UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

Make `tests/module/ticket/review/agent/test_lens.py` (K02) pass.

Keep `values()`, `review()`, the templates and the read-only tools of `TicketAgent` exactly as they are: the prompt templates in `src/hscaffold/conf/templates/ticket/review/` are not changed by this ticket. Add the lens to the debug and info logs of `review()`, never the prompt or the answer.

`for_lens` logs at DEBUG and creates the sibling without passing a logger (`logger-not-passed`). The logger stays the last constructor argument. Update the class docstring's `Attributes:` with `lens`, and add `Args:` and `Returns:` to the new method.

Every T5.09 test in `tests/module/ticket/review/agent/` must pass unchanged.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.agent.agent`, `class ReviewAgent` (existing, no base class). Its ClassVars, `values()` and `review()` stay unchanged, and `values()` still returns exactly the keys `ticket`, `ticket-file`, `diff`, `assumptions` and `findings`.
- `def __init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`. It keeps `root`, `agent` (`TicketAgent(root)` when `None`), `logger` and a new attribute `lens: ReviewLens`.
- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` when `lens is self.lens`. Otherwise a new `ReviewAgent(self.root, self.agent, lens)`, which shares the same `TicketAgent` object and root. It never changes `self`.
- `def values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> Dict[str, str]`: unchanged.
- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`: unchanged. Raises `SETicketReviewNoVerdict` and `SETicketToolMissing`.

`ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, a `StrEnum` with these members in order: `SPECIFICATIONS = "specifications"`, `TESTS = "tests"`, `SECURITY = "security"`, `PERFORMANCE = "performance"`, `READABILITY = "readability"`. `TicketAgent` is `hscaffold.module.ticket.agent.agent.TicketAgent`. `ReviewMode`, `ReviewFinding` and `ReviewAnswer` come from `hscaffold.model.module.ticket.review` (`enums`, `finding.finding`, `answer.answer`).

### <a id="k08"></a>K08: Module: the lenses of the project's workflow pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K06](#k06) | [K10](#k10), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/review/choice/__init__.py`
- `src/hscaffold/module/ticket/review/choice/choice.py`

**Done when:** `uv run pytest tests/module/ticket/review/choice -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/review/choice` reports nothing.

**Brief:**

Create `ReviewLensChoice`, which reads the review lenses from the workflow pack the project names in `orchestrator.workflow`, and the specifications lens alone for the `default` pack. Specifications:
- REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)
- UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
- The layout (docs/specs/03-technical/repository-layout.md): `module` may import `engine` and `model`.

Make `tests/module/ticket/review/choice/test_choice.py` (K03) pass.

The new package `src/hscaffold/module/ticket/review/choice/` holds an empty `__init__.py` and `choice.py`, like its siblings. The folder is `choice/`, never `lens/`: the `folder-names` rule judges `lens` plural.

Follow AGENT.md:
- The logger is the last constructor argument, stored as `self.logger = logger if logger else getLogger(__name__)`.
- Log at DEBUG which pack and lenses were found, and at INFO the lenses chosen.
- Let the errors of `WorkflowPackChoice.choose` propagate. They are logged where they are raised, and `Raises:` lists them.
- Banners, Google docstrings, `List` and `Optional` from `typing`, the import groups.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.choice.choice`, `class ReviewLensChoice` (no base class):
- `def __init__(self, packs: Optional[WorkflowPackChoice] = None, logger: Optional[Logger] = None) -> None`. Attributes: `packs: WorkflowPackChoice` (`WorkflowPackChoice()` when `None`) and `logger: Logger`.
- `def lenses(self, orchestrator: Optional[OrchestratorConfig]) -> List[ReviewLens]`: calls `self.packs.choose(orchestrator)` and returns `review_lenses()` of the pack's first step whose `agent_kind` is `AgentKind.REVIEWER`. Returns `[ReviewLens.SPECIFICATIONS]` when the pack has no such step. It raises, unchanged, the errors of `WorkflowPackChoice.choose` (from `hscaffold.engine.orchestrator.pack.exception`): `SEWorkflowPackMissing`, `SEWorkflowPackUnreadable`, `SEWorkflowPackStepKindUnknown`, `SEWorkflowPackInvalid`, `SEWorkflowPackEngineExcluded`.

Built on:
- `hscaffold.engine.orchestrator.pack.choice.choice.WorkflowPackChoice(packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None)`, with `choose(config: Optional[OrchestratorConfig]) -> WorkflowPack`. It gives the `default` pack when the config or its `workflow` is `None`.
- `hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None)`, with `read(name: str) -> WorkflowPack`. It reads `<folder>/<name>.yaml` when a folder is given, else the `workflow-pack` section of `app.yaml`.
- `hscaffold.model.core.config.orchestrator.config.OrchestratorConfig`, with `workflow: Optional[str]` and `max_agents: int` (default 8).
- `hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep`, with `agent_kind: Optional[AgentKind]`, `lenses: List[ReviewLens]` and `review_lenses() -> List[ReviewLens]` (the lenses, or `[ReviewLens.SPECIFICATIONS]` when empty).
- `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = "specifications"`, `TESTS = "tests"`, `SECURITY = "security"`, `PERFORMANCE = "performance"`, `READABILITY = "readability"`.
- `hscaffold.model.extension.adapter.ai.run.enums.AgentKind` (`REVIEWER`).

### <a id="k11"></a>K11: README: the lenses key of the workflow pack models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K06](#k06) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/pack/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/pack` prints nothing.

**Brief:**

Update `src/hscaffold/model/engine/orchestrator/pack/README.md` for the code K06 changed (TKT-29), following the `readme` skill (`.claude/skills/readme/`). Specifications: REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md).

Describe:
- The `ReviewLens` enum and its five values.
- The optional `lenses` key of a step: allowed only on a `run-agent` step whose agent kind is `reviewer`, absent or empty meaning the specifications lens alone, which is the `default` pack's single review.
- `review_lenses()`.
- `SEWorkflowStepInvalidLenses`, and the misplaced-key refusal.
- That an empty `lenses` is left out of a dump.

Add the new field and method to the Mermaid class diagram where the README draws `WorkflowStep`. British English, no em dash.

Do not draw or change any `.graphify/` folder: graphs are drawn when the phase ends. Do not change `src/hscaffold/conf/README.md` (held by T6.16), any other README, or `docs/specs/`.

### <a id="k09"></a>K09: Module: the review panel, one reviewer per lens at once, findings merged

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K07](#k07) | [K10](#k10), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/review/panel/__init__.py`
- `src/hscaffold/module/ticket/review/panel/panel.py`

**Done when:** `uv run pytest tests/module/ticket/review/panel -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/review/panel` reports nothing.

**Brief:**

Create `ReviewPanel`. It runs one read-only reviewer per lens at once, never more than `orchestrator.max-agents` together, and merges their findings into one list, each finding naming its lens. Specifications:
- REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)
- UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): main flow 1 and 3, alternative flow 4, error flow 3
- BR-F5-06 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)
- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- NFR-PERF-07 (docs/specs/05-non-functional/performance.md#measure)
- The same behaviour on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md)

Make the tests of K04 in `tests/module/ticket/review/panel/panel/` pass. The new package holds an empty `__init__.py` and `panel.py`.

Use `asyncio.Semaphore` and `asyncio.gather(..., return_exceptions=True)` only: no thread, no process. The panel is no runnable, since it starts no process; each reviewer's agent run goes through `TicketAgent`, as today.

Keep the findings of every lens, duplicates included. Set each finding's lens with `model_copy(update={"lens": lens.value})`.

Follow AGENT.md:
- The logger is the last constructor argument.
- Log the lenses, the mode and the counts at DEBUG and INFO, never a finding's text, the prompt or the answer.
- Log at ERROR just before re-raising a lens's error.
- Banners: the sync methods first, then `verdict`, under the public banner.
- `Raises:` in the docstring of `verdict`.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.panel.panel`, `class ReviewPanel` (no base class):
- `def __init__(self, reviewer: ReviewAgent, logger: Optional[Logger] = None) -> None`. Attributes: `reviewer: ReviewAgent` and `logger: Logger`.
- `def assignments(self, lenses: List[ReviewLens], mode: ReviewMode, findings: List[ReviewFinding]) -> List[Tuple[ReviewLens, List[ReviewFinding]]]`:
  - `ReviewMode.FULL`: one pair per lens of `lenses`, in that order, each with `list(findings)`.
  - `ReviewMode.CONFIRM`: pairs only for the lenses that receive at least one finding. A finding goes to the `ReviewLens` whose value equals its `lens` string, else to `lenses[0]`. The pairs follow the order of `lenses` first, then the other `ReviewLens` members in enum order, and each pair's findings keep their given order. No finding gives `[]`.
- `def limit(self, config: HarnessConfig) -> int`: `config.orchestrator.max_agents`, or `OrchestratorConfig().max_agents` (8) when `config.orchestrator` is `None`.
- `async def verdict(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding], lenses: List[ReviewLens]) -> ReviewAnswer`:
  - For each pair `(lens, own)` of `self.assignments(lenses, mode, findings)`, it awaits `self.reviewer.for_lens(lens).review(config, ticket_id, mode, diff, assumptions, own)`.
  - The calls run concurrently, never more than `self.limit(config)` at once (`asyncio.Semaphore`), and all are awaited (`asyncio.gather(..., return_exceptions=True)`).
  - If any lens raised, it logs at ERROR and re-raises, unchanged, the exception of the first failing lens in assignment order. Its `Raises:` lists `SETicketReviewNoVerdict` and `SETicketToolMissing`.
  - Otherwise it returns `ReviewAnswer(verdict=ReviewDecision.CHANGES if any merged finding is blocking else ReviewDecision.APPROVE, findings=merged)`. `merged` is each lens's answer findings in assignment order, each as `finding.model_copy(update={"lens": lens.value})`, with duplicates across lenses kept.
  - With no pair, it returns `ReviewAnswer(verdict=ReviewDecision.APPROVE, findings=[])` and calls no reviewer.

Built on `hscaffold.module.ticket.review.agent.agent.ReviewAgent` (existing, no base class):
- `__init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`, with attribute `lens: ReviewLens`.
- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` when `lens is self.lens`, else `ReviewAgent(self.root, self.agent, lens)`.
- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`, which raises `SETicketReviewNoVerdict` and `SETicketToolMissing`.

Other types:
- `ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = "specifications"`, `TESTS = "tests"`, `SECURITY = "security"`, `PERFORMANCE = "performance"`, `READABILITY = "readability"`.
- `ReviewMode` (`FULL`, `CONFIRM`), `ReviewDecision` (`APPROVE`, `CHANGES`) and `FindingSeverity` come from `hscaffold.model.module.ticket.review.enums`.
- `ReviewFinding(lens: str = "specifications", severity, file, line, text)`, with property `blocking`, is in `hscaffold.model.module.ticket.review.finding.finding`.
- `ReviewAnswer(verdict, findings)`, with properties `blocking` and `follow_ups`, is in `hscaffold.model.module.ticket.review.answer.answer`.
- `SETicketReviewNoVerdict` and `SETicketReviewError` are in `hscaffold.module.ticket.review.exception`.
- `HarnessConfig` is in `hscaffold.model.core.config.harness.config.config` (field `orchestrator: Optional[OrchestratorConfig]`).
- `OrchestratorConfig` is in `hscaffold.model.core.config.orchestrator.config` (field `max_agents: int`, default 8).

### <a id="k10"></a>K10: Module: the ticket review asks every lens of the pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K08](#k08), [K09](#k09) | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/review/review.py`

**Done when:** `uv run pytest tests/module/ticket -n 2` passes, with every T5.09 test unchanged. `uv run pytest tests/engine/orchestrator/pack tests/model/engine/orchestrator/pack -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/review` and `uv run mypy src/hscaffold/module/ticket/review` report nothing.

**Brief:**

Wire the lenses into `TicketReview`: read the lenses of the project's pack once per review, and ask them through `ReviewPanel` instead of the single `ReviewAgent`. Specifications:
- REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)
- UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md): "Review, one reviewer per lens of the pack"
- BR-F5-06 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)
- BR-F5-07 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- NFR-PERF-07 (docs/specs/05-non-functional/performance.md#measure)
- NFR-MAINT-10 (docs/specs/05-non-functional/maintainability.md#measure)

Make the tests of K05 in `tests/module/ticket/review/review/lensed/` pass. Every T5.09 test of `tests/module/ticket/` must pass unchanged, including `tests/module/ticket/review/review/` and `tests/module/ticket/run/`, which build `TicketReview(root, id, own, fixer, console, reviewer)` positionally.

Keep the events, the ClassVars, the `ReviewRecord` written and the fix-round loop as they are. Only `_ask` changes: it goes through `self.panel.verdict(...)` with the lenses read once in `review()`. Do not change `src/hscaffold/module/ticket/run/run.py`.

Log the lenses at INFO, never a finding's text. Update the class and `__init__` docstrings (`Attributes:`, `Args:`) and `Raises:` of `review()`.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.review`, `class TicketReview(TicketFlow)` (existing). Its ClassVars (`FIX_ROUNDS_MAX = 2`, `FULL_EVENT`, `CONFIRM_EVENT`, `APPROVED_EVENT`, `STOPPED_EVENT`) and events stay unchanged.
- `def __init__(self, root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, lenses: Optional[ReviewLensChoice] = None, logger: Optional[Logger] = None) -> None`. New attributes: `lenses: ReviewLensChoice` (`ReviewLensChoice()` when `None`) and `panel: ReviewPanel` (`ReviewPanel(self.agent)`).
- `async def review(self) -> ReviewRecord`. The flow is today's, with these differences:
  - The lenses are read once per call, as `self.lenses.lenses(config.orchestrator)`, where `config` is `self.harness()`.
  - Every ask of the reviewers calls `self.panel.verdict(config, ticket, mode, diff, assumptions, open_blocking_findings, lenses)`: `[]` in a full review, the open blocking findings in a confirm review.
  - The full review runs every lens once, at once. Each fix round gets every merged blocking finding.
  - Each confirm round runs only the lenses with an open blocking finding, each with only its own findings.
  - Follow-ups of every lens are merged and never hold the approval.
  - It commits and pushes nothing.
  - It raises what it raises today (`SETicketIdInvalid`, `SETicketConfigRefused`, `SETicketModuleOff`, `SETicketReviewBlocked`, `SETicketReviewFixFailed`, `SETicketReviewNoVerdict`) and the `SEWorkflowPack*` errors of `ReviewLensChoice.lenses`.

Module `hscaffold.module.ticket.review.choice.choice`, `class ReviewLensChoice`:
- `__init__(self, packs: Optional[WorkflowPackChoice] = None, logger: Optional[Logger] = None) -> None`.
- `def lenses(self, orchestrator: Optional[OrchestratorConfig]) -> List[ReviewLens]`: the `review_lenses()` of the first `reviewer` step of `WorkflowPackChoice.choose(orchestrator)`, or `[ReviewLens.SPECIFICATIONS]` when the pack has none.

Module `hscaffold.module.ticket.review.panel.panel`, `class ReviewPanel`:
- `__init__(self, reviewer: ReviewAgent, logger: Optional[Logger] = None) -> None`.
- `def assignments(self, lenses: List[ReviewLens], mode: ReviewMode, findings: List[ReviewFinding]) -> List[Tuple[ReviewLens, List[ReviewFinding]]]`. In full mode, one pair per lens with all findings. In confirm mode, only the lenses with findings: a finding goes to the lens its `lens` string names, else to `lenses[0]`.
- `def limit(self, config: HarnessConfig) -> int`: `orchestrator.max_agents`, 8 when the section is absent.
- `async def verdict(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding], lenses: List[ReviewLens]) -> ReviewAnswer`. It runs `self.reviewer.for_lens(lens).review(config, ticket_id, mode, diff, assumptions, own)` per pair, at once, at most `limit` together. It re-raises unchanged the error of the first failing lens after every lens has finished. Otherwise it returns the merged findings, each set to its lens's value, with verdict `changes` if any is blocking, else `approve`.

Module `hscaffold.module.ticket.review.agent.agent`, `class ReviewAgent`:
- `__init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`, with attribute `lens: ReviewLens`.
- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` for its own lens, else `ReviewAgent(self.root, self.agent, lens)`.
- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`: unchanged.

Other types:
- `ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = "specifications"`, `TESTS = "tests"`, `SECURITY = "security"`, `PERFORMANCE = "performance"`, `READABILITY = "readability"`.
- `ReviewRecord(ticket, mode, rounds, tree, blocking, follow_ups)` is in `hscaffold.model.module.ticket.review.record.record`.
- `ReviewRecordFile(folder)`, with `read()` and `write(record)`, is in `hscaffold.module.ticket.review.record.record`.
- `SETicketReviewBlocked`, `SETicketReviewNoVerdict` and `SETicketReviewError` are in `hscaffold.module.ticket.review.exception`.

### <a id="k12"></a>K12: README: review lenses in the ticket module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.

**Brief:**

Update `src/hscaffold/module/ticket/README.md` for the review lenses (TKT-29), following the `readme` skill (`.claude/skills/readme/`). Specifications:
- REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)
- UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md)
- BR-F5-07 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

In the review section, explain how it works:
- `ReviewLensChoice` reads the lenses of the project's pack, the specifications lens alone for `default`.
- `ReviewPanel` runs one read-only reviewer per lens at once, at most `orchestrator.max-agents` together, and merges the findings, each set to its reviewer's lens.
- `ReviewAgent.for_lens` makes a sibling reviewer for another lens.
- A confirm round runs only the lenses with open blocking findings, each with only its own findings.
- A lens with no verdict stops the review without approving.
- The person's code review still comes after the reviewers' approval.
- For now, every lens gets today's prompt templates, and the engine records each finding's lens itself.

Update the Mermaid diagram of the review and the file tree with `choice/choice.py` and `panel/panel.py`. British English, no em dash.

Do not draw or change any `.graphify/` folder. Do not change `src/hscaffold/conf/README.md` (held by T6.16), `src/hscaffold/module/README.md` (a container), or `docs/specs/`.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the ReviewLens enum and the lenses key of a workflow step",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/orchestrator/pack/test_enums.py",
      "tests/model/engine/orchestrator/pack/step/test_lens.py"
    ],
    "brief": "Write the tests for the review lenses of a workflow pack step, before the code (TKT-4). Specifications: REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), the layout (docs/specs/03-technical/repository-layout.md).\n\n1. In the existing `tests/model/engine/orchestrator/pack/test_enums.py`, add methods to the one existing `TestEnums` class and leave its two current tests as they are. The new tests check that `ReviewLens` is exactly the five members, in the order of the interface, and that every value is kebab-case.\n2. Create `tests/model/engine/orchestrator/pack/step/test_lens.py` with one class, `TestWorkflowStepLens`. It covers:\n   - `lenses` defaults to `[]`, and `None` becomes `[]`.\n   - A reviewer `run-agent` step accepts any distinct subset of the five lenses, in the given order.\n   - `review_lenses()` gives the lenses, or `[ReviewLens.SPECIFICATIONS]` when there are none.\n   - Bad values raise `SEWorkflowStepInvalidLenses`, with a message that starts with `Invalid lenses: ` (parametrise them): a string, an unknown lens such as `style`, a non-string item, a repeated lens.\n   - `lenses` on a step of another kind, or on a `run-agent` step whose agent kind is not `reviewer` (such as `planner`, or no agent kind), raises `SEWorkflowStepFieldMisplaced`, whose message names `lenses`.\n   - The dump of a step without lenses has no `lenses` key, so the existing round trip of `test_step.py` stays true.\n   - The dump of a step with lenses holds `\"lenses\": [values]` and validates back to an equal step.\n   - `SEWorkflowStepInvalidLenses` is a subclass of `SEInvalidWorkflowStepException`.\n\nDo not change `tests/model/engine/orchestrator/pack/step/test_step.py`: the T5.15 tests must pass unchanged (NFR-MAINT-10, docs/specs/05-non-functional/maintainability.md).\n\nFollow AGENT.md, Tests: `test_<subject>.py`, one `Test<Subject>` class per file, test names written as sentences, `pytest.raises` on the precise exception, `parametrize` for cases of the same behaviour, no `__init__.py`, no mocks.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.pack.enums` (existing file, `StepKind` unchanged):\n- `@unique class ReviewLens(StrEnum)`, written before `StepKind` because enums are sorted by name. Members in this order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`.\n\nModule `hscaffold.model.engine.orchestrator.pack.step.exception.workflow_step_exceptions` (existing file), re-exported in the sorted `__all__` of `hscaffold.model.engine.orchestrator.pack.step.exception`:\n- `class SEWorkflowStepInvalidLenses(SEInvalidWorkflowStepException)`, docstring \"Exception raised when an invalid ``lenses`` is provided.\"\n\nModule `hscaffold.model.engine.orchestrator.pack.step.step`, `class WorkflowStep(BaseModel)` (existing). Every current field, ClassVar, validator and message stays unchanged, and `AGENT_FIELDS` is still exactly `(\"agent_kind\", \"tier\", \"reasoning\", \"max_turns\", \"max_agents\", \"tests_first\", \"tools\", \"capabilities\")`. New members:\n- Field `lenses: List[ReviewLens] = Field(default_factory=list, description=\"The review lenses the step runs, the specifications lens alone when empty.\")`, read and written under the key `lenses`.\n- `@field_validator(\"lenses\", mode=\"before\") def validate_lenses(cls, value: JsonValue) -> List[ReviewLens]`:\n  - `None` gives `[]`.\n  - A list of distinct known values gives the members in the given order.\n  - Anything else raises `SEWorkflowStepInvalidLenses`: no list, an unknown value such as `\"style\"`, a non-string item, a repeated value. The message reads `Invalid lenses: {value!r}.`, then `Must be a list of distinct values among specifications, tests, security, performance, readability.`\n- The existing `@model_validator(mode=\"after\") def validate_step(self) -> WorkflowStep` keeps its current check first. It then raises `SEWorkflowStepFieldMisplaced` when `lenses` is non-empty and the step's `kind` is not `StepKind.RUN_AGENT`, or its `agent_kind` is not `AgentKind.REVIEWER`. The message names `lenses` and the step's name.\n- `@model_serializer(mode=\"wrap\") def serialize_step(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`: the default dump, without the `lenses` key while `lenses` is empty. Non-empty lenses are dumped as their string values.\n- `def review_lenses(self) -> List[ReviewLens]`: `list(self.lenses)`, or `[ReviewLens.SPECIFICATIONS]` when it is empty (D47).\n\n`AgentKind` is `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`. `StepKind` is `hscaffold.model.engine.orchestrator.pack.enums.StepKind`.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/pack/step/test_lens.py tests/model/engine/orchestrator/pack/test_enums.py --collect-only -q` collects the new tests. They fail only because `ReviewLens`, `SEWorkflowStepInvalidLenses` and the `lenses` field do not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.model.engine.orchestrator.pack.enums` (existing file, `StepKind` unchanged):\n- `@unique class ReviewLens(StrEnum)`, written before `StepKind` because enums are sorted by name. Members in this order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`.\n\nModule `hscaffold.model.engine.orchestrator.pack.step.exception.workflow_step_exceptions` (existing file), re-exported in the sorted `__all__` of `hscaffold.model.engine.orchestrator.pack.step.exception`:\n- `class SEWorkflowStepInvalidLenses(SEInvalidWorkflowStepException)`, docstring \"Exception raised when an invalid ``lenses`` is provided.\"\n\nModule `hscaffold.model.engine.orchestrator.pack.step.step`, `class WorkflowStep(BaseModel)` (existing). Every current field, ClassVar, validator and message stays unchanged, and `AGENT_FIELDS` is still exactly `(\"agent_kind\", \"tier\", \"reasoning\", \"max_turns\", \"max_agents\", \"tests_first\", \"tools\", \"capabilities\")`. New members:\n- Field `lenses: List[ReviewLens] = Field(default_factory=list, description=\"The review lenses the step runs, the specifications lens alone when empty.\")`, read and written under the key `lenses`.\n- `@field_validator(\"lenses\", mode=\"before\") def validate_lenses(cls, value: JsonValue) -> List[ReviewLens]`:\n  - `None` gives `[]`.\n  - A list of distinct known values gives the members in the given order.\n  - Anything else raises `SEWorkflowStepInvalidLenses`: no list, an unknown value such as `\"style\"`, a non-string item, a repeated value. The message reads `Invalid lenses: {value!r}.`, then `Must be a list of distinct values among specifications, tests, security, performance, readability.`\n- The existing `@model_validator(mode=\"after\") def validate_step(self) -> WorkflowStep` keeps its current check first. It then raises `SEWorkflowStepFieldMisplaced` when `lenses` is non-empty and the step's `kind` is not `StepKind.RUN_AGENT`, or its `agent_kind` is not `AgentKind.REVIEWER`. The message names `lenses` and the step's name.\n- `@model_serializer(mode=\"wrap\") def serialize_step(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`: the default dump, without the `lenses` key while `lenses` is empty. Non-empty lenses are dumped as their string values.\n- `def review_lenses(self) -> List[ReviewLens]`: `list(self.lenses)`, or `[ReviewLens.SPECIFICATIONS]` when it is empty (D47).\n\n`AgentKind` is `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`. `StepKind` is `hscaffold.model.engine.orchestrator.pack.enums.StepKind`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: a reviewer agent that carries its lens",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/review/agent/test_lens.py"
    ],
    "brief": "Write the tests of the lens of `ReviewAgent`, before the code (TKT-4). Specifications: REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nCreate `tests/module/ticket/review/agent/test_lens.py` with one class, `TestReviewAgentLens`. It covers:\n- `ReviewAgent(tmp_path).lens` is `ReviewLens.SPECIFICATIONS`, and a lens given to the constructor is kept.\n- `for_lens` with the agent's own lens returns the same object (`is`).\n- `for_lens` with another lens returns a `ReviewAgent` with that lens, the same root, and the same `TicketAgent` object (`is`). The original agent's lens is unchanged.\n- `values()` of a reviewer of another lens still returns exactly the keys `ticket`, `ticket-file`, `diff`, `assumptions` and `findings` (the prompt templates are unchanged).\n\nPass a real `TicketAgent(tmp_path)` where the tests need one, and call no AI tool.\n\nDo not change `tests/module/ticket/review/agent/test_agent.py` or `stand_in_reviewer.py`: the T5.09 tests must pass unchanged (NFR-MAINT-10, docs/specs/05-non-functional/maintainability.md).\n\nFollow AGENT.md, Tests: one `Test<Subject>` class per file, no async test (a coroutine runs through `asyncio.run`), no mocks, test names written as sentences.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.agent.agent`, `class ReviewAgent` (existing, no base class). Its ClassVars, `values()` and `review()` stay unchanged, and `values()` still returns exactly the keys `ticket`, `ticket-file`, `diff`, `assumptions` and `findings`.\n- `def __init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`. It keeps `root`, `agent` (`TicketAgent(root)` when `None`), `logger` and a new attribute `lens: ReviewLens`.\n- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` when `lens is self.lens`. Otherwise a new `ReviewAgent(self.root, self.agent, lens)`, which shares the same `TicketAgent` object and root. It never changes `self`.\n- `def values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> Dict[str, str]`: unchanged.\n- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`: unchanged. Raises `SETicketReviewNoVerdict` and `SETicketToolMissing`.\n\n`ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, a `StrEnum` with these members in order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`. `TicketAgent` is `hscaffold.module.ticket.agent.agent.TicketAgent`. `ReviewMode`, `ReviewFinding` and `ReviewAnswer` come from `hscaffold.model.module.ticket.review` (`enums`, `finding.finding`, `answer.answer`).",
    "done_when": "`uv run pytest tests/module/ticket/review/agent/test_lens.py --collect-only -q` collects the new tests. They fail only because `ReviewLens`, `ReviewAgent.lens` and `ReviewAgent.for_lens` do not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.ticket.review.agent.agent`, `class ReviewAgent` (existing, no base class). Its ClassVars, `values()` and `review()` stay unchanged, and `values()` still returns exactly the keys `ticket`, `ticket-file`, `diff`, `assumptions` and `findings`.\n- `def __init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`. It keeps `root`, `agent` (`TicketAgent(root)` when `None`), `logger` and a new attribute `lens: ReviewLens`.\n- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` when `lens is self.lens`. Otherwise a new `ReviewAgent(self.root, self.agent, lens)`, which shares the same `TicketAgent` object and root. It never changes `self`.\n- `def values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> Dict[str, str]`: unchanged.\n- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`: unchanged. Raises `SETicketReviewNoVerdict` and `SETicketToolMissing`.\n\n`ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, a `StrEnum` with these members in order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`. `TicketAgent` is `hscaffold.module.ticket.agent.agent.TicketAgent`. `ReviewMode`, `ReviewFinding` and `ReviewAnswer` come from `hscaffold.model.module.ticket.review` (`enums`, `finding.finding`, `answer.answer`).",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the lenses of a project's workflow pack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/review/choice/test_choice.py"
    ],
    "brief": "Write the tests of `ReviewLensChoice`, which reads the review lenses from the project's workflow pack, before the code (TKT-4). Specifications: REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), and the configuration page's orchestrator section (docs/technical/configuration.md#orchestrator, read only).\n\nCreate `tests/module/ticket/review/choice/test_choice.py` with one class, `TestReviewLensChoice`. The folder is `choice/`, never `lens/`: the `folder-names` rule judges `lens` plural. It covers:\n- `ReviewLensChoice().lenses(None)` and `lenses(OrchestratorConfig())` both give `[ReviewLens.SPECIFICATIONS]`: the shipped `default` pack is today's single review.\n- A pack named in `OrchestratorConfig(workflow=\"lensed\")`, whose review step lists `lenses: [specifications, tests, security]`, gives those three lenses in order.\n- A pack with no step of agent kind `reviewer` gives `[ReviewLens.SPECIFICATIONS]`. Skip this case if no valid pack can lack one; the pack model's controls decide.\n- A pack name that does not exist raises `SEWorkflowPackMissing`, unchanged.\n\nTo build a test pack:\n1. Take `WorkflowPackFile().read(\"default\").model_dump(mode=\"json\")`.\n2. Rename it and add `lenses` to its `review` step.\n3. Write it with `yaml.safe_dump` to `tmp_path / \"lensed.yaml\"`, opened with `encoding=\"utf-8\"`.\n4. Read it with `ReviewLensChoice(WorkflowPackChoice(WorkflowPackFile(folder=tmp_path, version=<a version inside the pack's engine range, such as \"0.1.0\">)))`.\n\nWrite no YAML file in the repository: YAML lives only in `src/hscaffold/conf/`.\n\nFollow AGENT.md, Tests: one `Test<Subject>` class per file, no mocks, test names written as sentences.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.choice.choice`, `class ReviewLensChoice` (no base class):\n- `def __init__(self, packs: Optional[WorkflowPackChoice] = None, logger: Optional[Logger] = None) -> None`. Attributes: `packs: WorkflowPackChoice` (`WorkflowPackChoice()` when `None`) and `logger: Logger`.\n- `def lenses(self, orchestrator: Optional[OrchestratorConfig]) -> List[ReviewLens]`: calls `self.packs.choose(orchestrator)` and returns `review_lenses()` of the pack's first step whose `agent_kind` is `AgentKind.REVIEWER`. Returns `[ReviewLens.SPECIFICATIONS]` when the pack has no such step. It raises, unchanged, the errors of `WorkflowPackChoice.choose` (from `hscaffold.engine.orchestrator.pack.exception`): `SEWorkflowPackMissing`, `SEWorkflowPackUnreadable`, `SEWorkflowPackStepKindUnknown`, `SEWorkflowPackInvalid`, `SEWorkflowPackEngineExcluded`.\n\nBuilt on:\n- `hscaffold.engine.orchestrator.pack.choice.choice.WorkflowPackChoice(packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None)`, with `choose(config: Optional[OrchestratorConfig]) -> WorkflowPack`. It gives the `default` pack when the config or its `workflow` is `None`.\n- `hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None)`, with `read(name: str) -> WorkflowPack`. It reads `<folder>/<name>.yaml` when a folder is given, else the `workflow-pack` section of `app.yaml`.\n- `hscaffold.model.core.config.orchestrator.config.OrchestratorConfig`, with `workflow: Optional[str]` and `max_agents: int` (default 8).\n- `hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep`, with `agent_kind: Optional[AgentKind]`, `lenses: List[ReviewLens]` and `review_lenses() -> List[ReviewLens]` (the lenses, or `[ReviewLens.SPECIFICATIONS]` when empty).\n- `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`.\n- `hscaffold.model.extension.adapter.ai.run.enums.AgentKind` (`REVIEWER`).",
    "done_when": "`uv run pytest tests/module/ticket/review/choice/test_choice.py --collect-only -q` collects the new tests. They fail only because `hscaffold.module.ticket.review.choice.choice` does not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.ticket.review.choice.choice`, `class ReviewLensChoice` (no base class):\n- `def __init__(self, packs: Optional[WorkflowPackChoice] = None, logger: Optional[Logger] = None) -> None`. Attributes: `packs: WorkflowPackChoice` (`WorkflowPackChoice()` when `None`) and `logger: Logger`.\n- `def lenses(self, orchestrator: Optional[OrchestratorConfig]) -> List[ReviewLens]`: calls `self.packs.choose(orchestrator)` and returns `review_lenses()` of the pack's first step whose `agent_kind` is `AgentKind.REVIEWER`. Returns `[ReviewLens.SPECIFICATIONS]` when the pack has no such step. It raises, unchanged, the errors of `WorkflowPackChoice.choose` (from `hscaffold.engine.orchestrator.pack.exception`): `SEWorkflowPackMissing`, `SEWorkflowPackUnreadable`, `SEWorkflowPackStepKindUnknown`, `SEWorkflowPackInvalid`, `SEWorkflowPackEngineExcluded`.\n\nBuilt on:\n- `hscaffold.engine.orchestrator.pack.choice.choice.WorkflowPackChoice(packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None)`, with `choose(config: Optional[OrchestratorConfig]) -> WorkflowPack`. It gives the `default` pack when the config or its `workflow` is `None`.\n- `hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None)`, with `read(name: str) -> WorkflowPack`. It reads `<folder>/<name>.yaml` when a folder is given, else the `workflow-pack` section of `app.yaml`.\n- `hscaffold.model.core.config.orchestrator.config.OrchestratorConfig`, with `workflow: Optional[str]` and `max_agents: int` (default 8).\n- `hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep`, with `agent_kind: Optional[AgentKind]`, `lenses: List[ReviewLens]` and `review_lenses() -> List[ReviewLens]` (the lenses, or `[ReviewLens.SPECIFICATIONS]` when empty).\n- `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`.\n- `hscaffold.model.extension.adapter.ai.run.enums.AgentKind` (`REVIEWER`).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the panel that runs one reviewer per lens at once and merges their findings",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/review/panel/panel/stand_in_lens_reviewer.py",
      "tests/module/ticket/review/panel/panel/helpers.py",
      "tests/module/ticket/review/panel/panel/test_assignment.py",
      "tests/module/ticket/review/panel/panel/test_verdict.py",
      "tests/module/ticket/review/panel/panel/test_limit.py"
    ],
    "brief": "Write the tests of `ReviewPanel`, before the code (TKT-4). Specifications: REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md, alternative flow 4, error flow 3), BR-F5-06 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), NFR-PERF-07 (docs/specs/05-non-functional/performance.md#measure, at most 8 agents at once).\n\n`panel.py` needs several test classes, so its tests share the folder `tests/module/ticket/review/panel/panel/`, five Python files at most:\n- `stand_in_lens_reviewer.py`: one class, `StandInLensReviewer(ReviewAgent)`. It is built with `(root, script: Dict[ReviewLens, Union[ReviewAnswer, SETicketReviewError]], lens: ReviewLens = ReviewLens.SPECIFICATIONS, shared: Optional[<a record object>] = None)` and calls `super().__init__(root, None, lens)`.\n  - It overrides `for_lens` to return a sibling stand-in of that lens, sharing the script and the record.\n  - It overrides `async review(...)` with the exact `ReviewAgent.review` signature. That method records `(lens, mode, findings)`, keeps a running count and its peak, waits `await asyncio.sleep(0.02)`, then returns or raises its lens's scripted entry.\n  - Write the shared record as plain attributes on the stand-in, or as a small class of its own file. One class per file.\n- `helpers.py`: shared functions, such as building a `HarnessConfig` whose `orchestrator` is `None` or an `OrchestratorConfig(max_agents=n)`, and findings of a given lens and severity. Copy the way the existing tests build a valid `HarnessConfig`, for example `tests/module/ticket/review/review/helpers.py` with `SampleRepository` and `TicketFlow.harness()`, or `model_copy(update=...)` of a validated one.\n- `test_assignment.py`, `TestReviewPanelAssignment`:\n  - In full mode there is one pair per lens, in order.\n  - In confirm mode, findings are grouped by their lens. Only lenses with findings get a pair, and the order of each lens's findings is kept.\n  - A finding whose lens string names no `ReviewLens` (such as `safety`) goes to the first lens given.\n  - No finding gives `[]`.\n- `test_verdict.py`, `TestReviewPanelVerdict`:\n  - With three lenses, the reviewer of each lens is called once with its own findings.\n  - The answer merges the findings in assignment order, each set to its reviewer's lens even when the reviewer wrote another lens.\n  - Two lenses that report the same text keep both findings.\n  - The verdict is `changes` when any merged finding is blocking, else `approve`, and follow-ups alone approve.\n  - A lens that raises `SETicketReviewNoVerdict` makes `verdict` raise that same exception object, after every other lens has finished (every lens was called).\n  - When several lenses fail, the first in assignment order wins.\n  - Confirm mode with no findings approves without calling any reviewer.\n- `test_limit.py`, `TestReviewPanelLimit`:\n  - `limit` is `orchestrator.max_agents`, and 8 when the section is absent.\n  - Three lenses with the default limit reach a peak of 3 reviewers at once.\n  - Three lenses with `max_agents=2` never exceed 2.\n\nRun coroutines through `asyncio.run` inside sync tests: there are no async tests (`async-test` convention). No mocks. Test names are written as sentences, one `Test<Subject>` class per file, no `__init__.py`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.panel.panel`, `class ReviewPanel` (no base class):\n- `def __init__(self, reviewer: ReviewAgent, logger: Optional[Logger] = None) -> None`. Attributes: `reviewer: ReviewAgent` and `logger: Logger`.\n- `def assignments(self, lenses: List[ReviewLens], mode: ReviewMode, findings: List[ReviewFinding]) -> List[Tuple[ReviewLens, List[ReviewFinding]]]`:\n  - `ReviewMode.FULL`: one pair per lens of `lenses`, in that order, each with `list(findings)`.\n  - `ReviewMode.CONFIRM`: pairs only for the lenses that receive at least one finding. A finding goes to the `ReviewLens` whose value equals its `lens` string, else to `lenses[0]`. The pairs follow the order of `lenses` first, then the other `ReviewLens` members in enum order, and each pair's findings keep their given order. No finding gives `[]`.\n- `def limit(self, config: HarnessConfig) -> int`: `config.orchestrator.max_agents`, or `OrchestratorConfig().max_agents` (8) when `config.orchestrator` is `None`.\n- `async def verdict(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding], lenses: List[ReviewLens]) -> ReviewAnswer`:\n  - For each pair `(lens, own)` of `self.assignments(lenses, mode, findings)`, it awaits `self.reviewer.for_lens(lens).review(config, ticket_id, mode, diff, assumptions, own)`.\n  - The calls run concurrently, never more than `self.limit(config)` at once (`asyncio.Semaphore`), and all are awaited (`asyncio.gather(..., return_exceptions=True)`).\n  - If any lens raised, it logs at ERROR and re-raises, unchanged, the exception of the first failing lens in assignment order. Its `Raises:` lists `SETicketReviewNoVerdict` and `SETicketToolMissing`.\n  - Otherwise it returns `ReviewAnswer(verdict=ReviewDecision.CHANGES if any merged finding is blocking else ReviewDecision.APPROVE, findings=merged)`. `merged` is each lens's answer findings in assignment order, each as `finding.model_copy(update={\"lens\": lens.value})`, with duplicates across lenses kept.\n  - With no pair, it returns `ReviewAnswer(verdict=ReviewDecision.APPROVE, findings=[])` and calls no reviewer.\n\nBuilt on `hscaffold.module.ticket.review.agent.agent.ReviewAgent` (existing, no base class):\n- `__init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`, with attribute `lens: ReviewLens`.\n- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` when `lens is self.lens`, else `ReviewAgent(self.root, self.agent, lens)`.\n- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`, which raises `SETicketReviewNoVerdict` and `SETicketToolMissing`.\n\nOther types:\n- `ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`.\n- `ReviewMode` (`FULL`, `CONFIRM`), `ReviewDecision` (`APPROVE`, `CHANGES`) and `FindingSeverity` come from `hscaffold.model.module.ticket.review.enums`.\n- `ReviewFinding(lens: str = \"specifications\", severity, file, line, text)`, with property `blocking`, is in `hscaffold.model.module.ticket.review.finding.finding`.\n- `ReviewAnswer(verdict, findings)`, with properties `blocking` and `follow_ups`, is in `hscaffold.model.module.ticket.review.answer.answer`.\n- `SETicketReviewNoVerdict` and `SETicketReviewError` are in `hscaffold.module.ticket.review.exception`.\n- `HarnessConfig` is in `hscaffold.model.core.config.harness.config.config` (field `orchestrator: Optional[OrchestratorConfig]`).\n- `OrchestratorConfig` is in `hscaffold.model.core.config.orchestrator.config` (field `max_agents: int`, default 8).",
    "done_when": "`uv run pytest tests/module/ticket/review/panel --collect-only -q` collects the new tests. They fail only because `hscaffold.module.ticket.review.panel.panel` and the lens of `ReviewAgent` do not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.ticket.review.panel.panel`, `class ReviewPanel` (no base class):\n- `def __init__(self, reviewer: ReviewAgent, logger: Optional[Logger] = None) -> None`. Attributes: `reviewer: ReviewAgent` and `logger: Logger`.\n- `def assignments(self, lenses: List[ReviewLens], mode: ReviewMode, findings: List[ReviewFinding]) -> List[Tuple[ReviewLens, List[ReviewFinding]]]`:\n  - `ReviewMode.FULL`: one pair per lens of `lenses`, in that order, each with `list(findings)`.\n  - `ReviewMode.CONFIRM`: pairs only for the lenses that receive at least one finding. A finding goes to the `ReviewLens` whose value equals its `lens` string, else to `lenses[0]`. The pairs follow the order of `lenses` first, then the other `ReviewLens` members in enum order, and each pair's findings keep their given order. No finding gives `[]`.\n- `def limit(self, config: HarnessConfig) -> int`: `config.orchestrator.max_agents`, or `OrchestratorConfig().max_agents` (8) when `config.orchestrator` is `None`.\n- `async def verdict(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding], lenses: List[ReviewLens]) -> ReviewAnswer`:\n  - For each pair `(lens, own)` of `self.assignments(lenses, mode, findings)`, it awaits `self.reviewer.for_lens(lens).review(config, ticket_id, mode, diff, assumptions, own)`.\n  - The calls run concurrently, never more than `self.limit(config)` at once (`asyncio.Semaphore`), and all are awaited (`asyncio.gather(..., return_exceptions=True)`).\n  - If any lens raised, it logs at ERROR and re-raises, unchanged, the exception of the first failing lens in assignment order. Its `Raises:` lists `SETicketReviewNoVerdict` and `SETicketToolMissing`.\n  - Otherwise it returns `ReviewAnswer(verdict=ReviewDecision.CHANGES if any merged finding is blocking else ReviewDecision.APPROVE, findings=merged)`. `merged` is each lens's answer findings in assignment order, each as `finding.model_copy(update={\"lens\": lens.value})`, with duplicates across lenses kept.\n  - With no pair, it returns `ReviewAnswer(verdict=ReviewDecision.APPROVE, findings=[])` and calls no reviewer.\n\nBuilt on `hscaffold.module.ticket.review.agent.agent.ReviewAgent` (existing, no base class):\n- `__init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`, with attribute `lens: ReviewLens`.\n- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` when `lens is self.lens`, else `ReviewAgent(self.root, self.agent, lens)`.\n- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`, which raises `SETicketReviewNoVerdict` and `SETicketToolMissing`.\n\nOther types:\n- `ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`.\n- `ReviewMode` (`FULL`, `CONFIRM`), `ReviewDecision` (`APPROVE`, `CHANGES`) and `FindingSeverity` come from `hscaffold.model.module.ticket.review.enums`.\n- `ReviewFinding(lens: str = \"specifications\", severity, file, line, text)`, with property `blocking`, is in `hscaffold.model.module.ticket.review.finding.finding`.\n- `ReviewAnswer(verdict, findings)`, with properties `blocking` and `follow_ups`, is in `hscaffold.model.module.ticket.review.answer.answer`.\n- `SETicketReviewNoVerdict` and `SETicketReviewError` are in `hscaffold.module.ticket.review.exception`.\n- `HarnessConfig` is in `hscaffold.model.core.config.harness.config.config` (field `orchestrator: Optional[OrchestratorConfig]`).\n- `OrchestratorConfig` is in `hscaffold.model.core.config.orchestrator.config` (field `max_agents: int`, default 8).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: the ticket review with several lenses, full and confirm rounds",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/review/review/lensed/helpers.py",
      "tests/module/ticket/review/review/lensed/stand_in_lens_choice.py",
      "tests/module/ticket/review/review/lensed/stand_in_lens_agent.py",
      "tests/module/ticket/review/review/lensed/test_full.py",
      "tests/module/ticket/review/review/lensed/test_confirm.py",
      "tests/module/ticket/review/review/lensed/choice/stand_in_lens_choice.py"
    ],
    "brief": "Write the tests of `TicketReview` with lenses, before the code (TKT-4). They prove the acceptance criteria of T5.21 (docs/tickets/T5.21/TICKET.md). Specifications:\n- REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)\n- UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)\n- FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md)\n- BR-F5-06 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)\n- BR-F5-07 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)\n- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)\n- BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)\n- NFR-MAINT-10 (docs/specs/05-non-functional/maintainability.md#measure)\n\n`tests/module/ticket/review/review/` is at its limit of five Python files, so these tests go in the sub-folder `tests/module/ticket/review/review/lensed/` (never `lens/`, which the `folder-names` rule judges plural). Do not change any existing file of `tests/module/ticket/review/review/`. You may import from it by full path, for example `from tests.module.ticket.review.review.helpers import a_repository, ticket_folder, StandInFixer, TICKET, OWN_FILES, record_file`.\n\nFiles:\n- `stand_in_lens_choice.py`: `StandInLensChoice(ReviewLensChoice)`, built with fixed lenses. Its `lenses(orchestrator)` returns them.\n- `stand_in_lens_agent.py`: `StandInLensAgent(ReviewAgent)`.\n  - It holds a per-lens script of answers, a list `ReviewLens -> List[Union[ReviewAnswer, SETicketReviewError]]` shared across siblings.\n  - Its `for_lens(lens)` returns a sibling sharing the script and one call record.\n  - Its `async review(...)`, with the exact `ReviewAgent.review` signature, records `(lens, mode, findings)`, counts the reviewers running at once and their peak, awaits `asyncio.sleep(0.02)`, and pops its lens's next entry, raising it when it is an error.\n  - It calls `super().__init__(root, None, lens)`.\n- `helpers.py`: shared builders, such as `a_lensed_review(root, lenses, script, fixer=None) -> Tuple[TicketReview, StandInLensAgent, StandInFixer]` and findings of a given lens.\n- `test_full.py`, `TestLensedFullReview`:\n  - With three lenses (specifications, tests, security), the full review calls each lens once in `full` mode, at once (peak 3).\n  - The approved record merges the follow-ups of every lens, each naming its lens.\n  - `REVIEW.md` is written, and the follow-ups are in `PROGRESS.md`.\n  - Blocking findings of two lenses go to the fixer together in one fix round.\n  - A lens without a verdict (`SETicketReviewNoVerdict`) makes `review()` raise it, with no `REVIEW.md` written.\n  - With the real `ReviewLensChoice()` and the shipped `default` pack, exactly one reviewer runs, with the specifications lens (D47).\n  - After an approval of every lens, no commit is made: `git rev-list --count HEAD` is unchanged, and `PROGRESS.md` holds no push approval (BR-F5-07).\n- `test_confirm.py`, `TestLensedConfirmReview`:\n  - After a fix round, the confirm round runs only the lenses that had a blocking finding, each in `confirm` mode with only its own findings.\n  - A re-run with a saved record holding blocking findings of two lenses runs a confirm-only review of exactly those lenses and no full review.\n  - Blocking findings left after `TicketReview.FIX_ROUNDS_MAX` fix rounds raise `SETicketReviewBlocked`, and the saved record keeps each finding's lens.\n  - Follow-ups never hold the approval.\n\nRun coroutines through `asyncio.run` in sync tests: there are no async tests. No mocks. One `Test<Subject>` class per file, test names written as sentences, no `__init__.py`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.review`, `class TicketReview(TicketFlow)` (existing). Its ClassVars (`FIX_ROUNDS_MAX = 2`, `FULL_EVENT`, `CONFIRM_EVENT`, `APPROVED_EVENT`, `STOPPED_EVENT`) and events stay unchanged.\n- `def __init__(self, root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, lenses: Optional[ReviewLensChoice] = None, logger: Optional[Logger] = None) -> None`. New attributes: `lenses: ReviewLensChoice` (`ReviewLensChoice()` when `None`) and `panel: ReviewPanel` (`ReviewPanel(self.agent)`).\n- `async def review(self) -> ReviewRecord`. The flow is today's, with these differences:\n  - The lenses are read once per call, as `self.lenses.lenses(config.orchestrator)`, where `config` is `self.harness()`.\n  - Every ask of the reviewers calls `self.panel.verdict(config, ticket, mode, diff, assumptions, open_blocking_findings, lenses)`: `[]` in a full review, the open blocking findings in a confirm review.\n  - The full review runs every lens once, at once. Each fix round gets every merged blocking finding.\n  - Each confirm round runs only the lenses with an open blocking finding, each with only its own findings.\n  - Follow-ups of every lens are merged and never hold the approval.\n  - It commits and pushes nothing.\n  - It raises what it raises today (`SETicketIdInvalid`, `SETicketConfigRefused`, `SETicketModuleOff`, `SETicketReviewBlocked`, `SETicketReviewFixFailed`, `SETicketReviewNoVerdict`) and the `SEWorkflowPack*` errors of `ReviewLensChoice.lenses`.\n\nModule `hscaffold.module.ticket.review.choice.choice`, `class ReviewLensChoice`:\n- `__init__(self, packs: Optional[WorkflowPackChoice] = None, logger: Optional[Logger] = None) -> None`.\n- `def lenses(self, orchestrator: Optional[OrchestratorConfig]) -> List[ReviewLens]`: the `review_lenses()` of the first `reviewer` step of `WorkflowPackChoice.choose(orchestrator)`, or `[ReviewLens.SPECIFICATIONS]` when the pack has none.\n\nModule `hscaffold.module.ticket.review.panel.panel`, `class ReviewPanel`:\n- `__init__(self, reviewer: ReviewAgent, logger: Optional[Logger] = None) -> None`.\n- `def assignments(self, lenses: List[ReviewLens], mode: ReviewMode, findings: List[ReviewFinding]) -> List[Tuple[ReviewLens, List[ReviewFinding]]]`. In full mode, one pair per lens with all findings. In confirm mode, only the lenses with findings: a finding goes to the lens its `lens` string names, else to `lenses[0]`.\n- `def limit(self, config: HarnessConfig) -> int`: `orchestrator.max_agents`, 8 when the section is absent.\n- `async def verdict(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding], lenses: List[ReviewLens]) -> ReviewAnswer`. It runs `self.reviewer.for_lens(lens).review(config, ticket_id, mode, diff, assumptions, own)` per pair, at once, at most `limit` together. It re-raises unchanged the error of the first failing lens after every lens has finished. Otherwise it returns the merged findings, each set to its lens's value, with verdict `changes` if any is blocking, else `approve`.\n\nModule `hscaffold.module.ticket.review.agent.agent`, `class ReviewAgent`:\n- `__init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`, with attribute `lens: ReviewLens`.\n- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` for its own lens, else `ReviewAgent(self.root, self.agent, lens)`.\n- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`: unchanged.\n\nOther types:\n- `ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`.\n- `ReviewRecord(ticket, mode, rounds, tree, blocking, follow_ups)` is in `hscaffold.model.module.ticket.review.record.record`.\n- `ReviewRecordFile(folder)`, with `read()` and `write(record)`, is in `hscaffold.module.ticket.review.record.record`.\n- `SETicketReviewBlocked`, `SETicketReviewNoVerdict` and `SETicketReviewError` are in `hscaffold.module.ticket.review.exception`.",
    "done_when": "`uv run pytest tests/module/ticket/review/review/lensed --collect-only -q` collects the new tests. They fail only because the `lenses` argument of `TicketReview`, `ReviewLensChoice`, `ReviewPanel` and `ReviewAgent.for_lens` do not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.ticket.review.review`, `class TicketReview(TicketFlow)` (existing). Its ClassVars (`FIX_ROUNDS_MAX = 2`, `FULL_EVENT`, `CONFIRM_EVENT`, `APPROVED_EVENT`, `STOPPED_EVENT`) and events stay unchanged.\n- `def __init__(self, root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, lenses: Optional[ReviewLensChoice] = None, logger: Optional[Logger] = None) -> None`. New attributes: `lenses: ReviewLensChoice` (`ReviewLensChoice()` when `None`) and `panel: ReviewPanel` (`ReviewPanel(self.agent)`).\n- `async def review(self) -> ReviewRecord`. The flow is today's, with these differences:\n  - The lenses are read once per call, as `self.lenses.lenses(config.orchestrator)`, where `config` is `self.harness()`.\n  - Every ask of the reviewers calls `self.panel.verdict(config, ticket, mode, diff, assumptions, open_blocking_findings, lenses)`: `[]` in a full review, the open blocking findings in a confirm review.\n  - The full review runs every lens once, at once. Each fix round gets every merged blocking finding.\n  - Each confirm round runs only the lenses with an open blocking finding, each with only its own findings.\n  - Follow-ups of every lens are merged and never hold the approval.\n  - It commits and pushes nothing.\n  - It raises what it raises today (`SETicketIdInvalid`, `SETicketConfigRefused`, `SETicketModuleOff`, `SETicketReviewBlocked`, `SETicketReviewFixFailed`, `SETicketReviewNoVerdict`) and the `SEWorkflowPack*` errors of `ReviewLensChoice.lenses`.\n\nModule `hscaffold.module.ticket.review.choice.choice`, `class ReviewLensChoice`:\n- `__init__(self, packs: Optional[WorkflowPackChoice] = None, logger: Optional[Logger] = None) -> None`.\n- `def lenses(self, orchestrator: Optional[OrchestratorConfig]) -> List[ReviewLens]`: the `review_lenses()` of the first `reviewer` step of `WorkflowPackChoice.choose(orchestrator)`, or `[ReviewLens.SPECIFICATIONS]` when the pack has none.\n\nModule `hscaffold.module.ticket.review.panel.panel`, `class ReviewPanel`:\n- `__init__(self, reviewer: ReviewAgent, logger: Optional[Logger] = None) -> None`.\n- `def assignments(self, lenses: List[ReviewLens], mode: ReviewMode, findings: List[ReviewFinding]) -> List[Tuple[ReviewLens, List[ReviewFinding]]]`. In full mode, one pair per lens with all findings. In confirm mode, only the lenses with findings: a finding goes to the lens its `lens` string names, else to `lenses[0]`.\n- `def limit(self, config: HarnessConfig) -> int`: `orchestrator.max_agents`, 8 when the section is absent.\n- `async def verdict(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding], lenses: List[ReviewLens]) -> ReviewAnswer`. It runs `self.reviewer.for_lens(lens).review(config, ticket_id, mode, diff, assumptions, own)` per pair, at once, at most `limit` together. It re-raises unchanged the error of the first failing lens after every lens has finished. Otherwise it returns the merged findings, each set to its lens's value, with verdict `changes` if any is blocking, else `approve`.\n\nModule `hscaffold.module.ticket.review.agent.agent`, `class ReviewAgent`:\n- `__init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`, with attribute `lens: ReviewLens`.\n- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` for its own lens, else `ReviewAgent(self.root, self.agent, lens)`.\n- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`: unchanged.\n\nOther types:\n- `ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`.\n- `ReviewRecord(ticket, mode, rounds, tree, blocking, follow_ups)` is in `hscaffold.model.module.ticket.review.record.record`.\n- `ReviewRecordFile(folder)`, with `read()` and `write(record)`, is in `hscaffold.module.ticket.review.record.record`.\n- `SETicketReviewBlocked`, `SETicketReviewNoVerdict` and `SETicketReviewError` are in `hscaffold.module.ticket.review.exception`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Model: ReviewLens and the lenses key of a workflow step",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/pack/enums.py",
      "src/hscaffold/model/engine/orchestrator/pack/step/step.py",
      "src/hscaffold/model/engine/orchestrator/pack/step/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/pack/step/exception/workflow_step_exceptions.py"
    ],
    "brief": "Add the review lenses to the workflow pack's step model, so that a pack sets the review lenses as data. Specifications:\n- REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)\n- UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)\n- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)\n- BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)\n- The layout (docs/specs/03-technical/repository-layout.md)\n\nMake the tests of K01 pass: `tests/model/engine/orchestrator/pack/step/test_lens.py` and the new tests of `tests/model/engine/orchestrator/pack/test_enums.py`.\n\nThe key is `lenses` (kebab-case, D38). It is optional, and absent or empty means the specifications lens alone. It is allowed only on a `run-agent` step whose agent kind is `reviewer`.\n\nDo not change `AGENT_FIELDS`, any current field, validator or message, or `src/hscaffold/conf/app.yaml`: the shipped `default` pack keeps no `lenses` key. Every test of T5.15 must pass unchanged (NFR-MAINT-10), and that is why `serialize_step` leaves out an empty `lenses`.\n\nFollow AGENT.md's Pydantic and model rules:\n- `Field(description=...)` on the field.\n- A `validate_lenses` validator, `mode=\"before\"`, with no `@classmethod`.\n- The exception goes in the grouped `workflow_step_exceptions.py`, sorted by name, and is re-exported in the sorted `__all__`.\n- A message reads `Invalid lenses: {value!r}.` then `Must be ...`, one sentence per line, the first ending with `# noqa: E501` when there are two lines.\n- The model never logs.\n- Google docstrings, with `Attributes:` updated.\n- `ReviewLens` uses `@unique`, its members are listed under `Attributes:`, and it is written before `StepKind`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.pack.enums` (existing file, `StepKind` unchanged):\n- `@unique class ReviewLens(StrEnum)`, written before `StepKind` because enums are sorted by name. Members in this order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`.\n\nModule `hscaffold.model.engine.orchestrator.pack.step.exception.workflow_step_exceptions` (existing file), re-exported in the sorted `__all__` of `hscaffold.model.engine.orchestrator.pack.step.exception`:\n- `class SEWorkflowStepInvalidLenses(SEInvalidWorkflowStepException)`, docstring \"Exception raised when an invalid ``lenses`` is provided.\"\n\nModule `hscaffold.model.engine.orchestrator.pack.step.step`, `class WorkflowStep(BaseModel)` (existing). Every current field, ClassVar, validator and message stays unchanged, and `AGENT_FIELDS` is still exactly `(\"agent_kind\", \"tier\", \"reasoning\", \"max_turns\", \"max_agents\", \"tests_first\", \"tools\", \"capabilities\")`. New members:\n- Field `lenses: List[ReviewLens] = Field(default_factory=list, description=\"The review lenses the step runs, the specifications lens alone when empty.\")`, read and written under the key `lenses`.\n- `@field_validator(\"lenses\", mode=\"before\") def validate_lenses(cls, value: JsonValue) -> List[ReviewLens]`:\n  - `None` gives `[]`.\n  - A list of distinct known values gives the members in the given order.\n  - Anything else raises `SEWorkflowStepInvalidLenses`: no list, an unknown value such as `\"style\"`, a non-string item, a repeated value. The message reads `Invalid lenses: {value!r}.`, then `Must be a list of distinct values among specifications, tests, security, performance, readability.`\n- The existing `@model_validator(mode=\"after\") def validate_step(self) -> WorkflowStep` keeps its current check first. It then raises `SEWorkflowStepFieldMisplaced` when `lenses` is non-empty and the step's `kind` is not `StepKind.RUN_AGENT`, or its `agent_kind` is not `AgentKind.REVIEWER`. The message names `lenses` and the step's name.\n- `@model_serializer(mode=\"wrap\") def serialize_step(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`: the default dump, without the `lenses` key while `lenses` is empty. Non-empty lenses are dumped as their string values.\n- `def review_lenses(self) -> List[ReviewLens]`: `list(self.lenses)`, or `[ReviewLens.SPECIFICATIONS]` when it is empty (D47).\n\n`AgentKind` is `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`. `StepKind` is `hscaffold.model.engine.orchestrator.pack.enums.StepKind`.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/pack tests/engine/orchestrator/pack -n 2` passes, with every T5.15 test unchanged. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/engine/orchestrator/pack` and `uv run mypy src/hscaffold/model/engine/orchestrator/pack` report nothing.",
    "interface": "Module `hscaffold.model.engine.orchestrator.pack.enums` (existing file, `StepKind` unchanged):\n- `@unique class ReviewLens(StrEnum)`, written before `StepKind` because enums are sorted by name. Members in this order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`.\n\nModule `hscaffold.model.engine.orchestrator.pack.step.exception.workflow_step_exceptions` (existing file), re-exported in the sorted `__all__` of `hscaffold.model.engine.orchestrator.pack.step.exception`:\n- `class SEWorkflowStepInvalidLenses(SEInvalidWorkflowStepException)`, docstring \"Exception raised when an invalid ``lenses`` is provided.\"\n\nModule `hscaffold.model.engine.orchestrator.pack.step.step`, `class WorkflowStep(BaseModel)` (existing). Every current field, ClassVar, validator and message stays unchanged, and `AGENT_FIELDS` is still exactly `(\"agent_kind\", \"tier\", \"reasoning\", \"max_turns\", \"max_agents\", \"tests_first\", \"tools\", \"capabilities\")`. New members:\n- Field `lenses: List[ReviewLens] = Field(default_factory=list, description=\"The review lenses the step runs, the specifications lens alone when empty.\")`, read and written under the key `lenses`.\n- `@field_validator(\"lenses\", mode=\"before\") def validate_lenses(cls, value: JsonValue) -> List[ReviewLens]`:\n  - `None` gives `[]`.\n  - A list of distinct known values gives the members in the given order.\n  - Anything else raises `SEWorkflowStepInvalidLenses`: no list, an unknown value such as `\"style\"`, a non-string item, a repeated value. The message reads `Invalid lenses: {value!r}.`, then `Must be a list of distinct values among specifications, tests, security, performance, readability.`\n- The existing `@model_validator(mode=\"after\") def validate_step(self) -> WorkflowStep` keeps its current check first. It then raises `SEWorkflowStepFieldMisplaced` when `lenses` is non-empty and the step's `kind` is not `StepKind.RUN_AGENT`, or its `agent_kind` is not `AgentKind.REVIEWER`. The message names `lenses` and the step's name.\n- `@model_serializer(mode=\"wrap\") def serialize_step(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`: the default dump, without the `lenses` key while `lenses` is empty. Non-empty lenses are dumped as their string values.\n- `def review_lenses(self) -> List[ReviewLens]`: `list(self.lenses)`, or `[ReviewLens.SPECIFICATIONS]` when it is empty (D47).\n\n`AgentKind` is `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`. `StepKind` is `hscaffold.model.engine.orchestrator.pack.enums.StepKind`.",
    "wave": 2
  },
  {
    "id": "K07",
    "title": "Module: the reviewer agent carries its lens",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K06"
    ],
    "files": [
      "src/hscaffold/module/ticket/review/agent/agent.py"
    ],
    "brief": "Give `ReviewAgent` a lens and a `for_lens` method, so that one reviewer per lens can run on the same AI tool call. Specifications:\n- REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)\n- UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)\n- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)\n- I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)\n\nMake `tests/module/ticket/review/agent/test_lens.py` (K02) pass.\n\nKeep `values()`, `review()`, the templates and the read-only tools of `TicketAgent` exactly as they are: the prompt templates in `src/hscaffold/conf/templates/ticket/review/` are not changed by this ticket. Add the lens to the debug and info logs of `review()`, never the prompt or the answer.\n\n`for_lens` logs at DEBUG and creates the sibling without passing a logger (`logger-not-passed`). The logger stays the last constructor argument. Update the class docstring's `Attributes:` with `lens`, and add `Args:` and `Returns:` to the new method.\n\nEvery T5.09 test in `tests/module/ticket/review/agent/` must pass unchanged.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.agent.agent`, `class ReviewAgent` (existing, no base class). Its ClassVars, `values()` and `review()` stay unchanged, and `values()` still returns exactly the keys `ticket`, `ticket-file`, `diff`, `assumptions` and `findings`.\n- `def __init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`. It keeps `root`, `agent` (`TicketAgent(root)` when `None`), `logger` and a new attribute `lens: ReviewLens`.\n- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` when `lens is self.lens`. Otherwise a new `ReviewAgent(self.root, self.agent, lens)`, which shares the same `TicketAgent` object and root. It never changes `self`.\n- `def values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> Dict[str, str]`: unchanged.\n- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`: unchanged. Raises `SETicketReviewNoVerdict` and `SETicketToolMissing`.\n\n`ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, a `StrEnum` with these members in order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`. `TicketAgent` is `hscaffold.module.ticket.agent.agent.TicketAgent`. `ReviewMode`, `ReviewFinding` and `ReviewAnswer` come from `hscaffold.model.module.ticket.review` (`enums`, `finding.finding`, `answer.answer`).",
    "done_when": "`uv run pytest tests/module/ticket/review/agent -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/review/agent` reports nothing.",
    "interface": "Module `hscaffold.module.ticket.review.agent.agent`, `class ReviewAgent` (existing, no base class). Its ClassVars, `values()` and `review()` stay unchanged, and `values()` still returns exactly the keys `ticket`, `ticket-file`, `diff`, `assumptions` and `findings`.\n- `def __init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`. It keeps `root`, `agent` (`TicketAgent(root)` when `None`), `logger` and a new attribute `lens: ReviewLens`.\n- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` when `lens is self.lens`. Otherwise a new `ReviewAgent(self.root, self.agent, lens)`, which shares the same `TicketAgent` object and root. It never changes `self`.\n- `def values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> Dict[str, str]`: unchanged.\n- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`: unchanged. Raises `SETicketReviewNoVerdict` and `SETicketToolMissing`.\n\n`ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, a `StrEnum` with these members in order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`. `TicketAgent` is `hscaffold.module.ticket.agent.agent.TicketAgent`. `ReviewMode`, `ReviewFinding` and `ReviewAnswer` come from `hscaffold.model.module.ticket.review` (`enums`, `finding.finding`, `answer.answer`).",
    "wave": 3
  },
  {
    "id": "K08",
    "title": "Module: the lenses of the project's workflow pack",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K06"
    ],
    "files": [
      "src/hscaffold/module/ticket/review/choice/__init__.py",
      "src/hscaffold/module/ticket/review/choice/choice.py"
    ],
    "brief": "Create `ReviewLensChoice`, which reads the review lenses from the workflow pack the project names in `orchestrator.workflow`, and the specifications lens alone for the `default` pack. Specifications:\n- REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)\n- UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)\n- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)\n- BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)\n- The layout (docs/specs/03-technical/repository-layout.md): `module` may import `engine` and `model`.\n\nMake `tests/module/ticket/review/choice/test_choice.py` (K03) pass.\n\nThe new package `src/hscaffold/module/ticket/review/choice/` holds an empty `__init__.py` and `choice.py`, like its siblings. The folder is `choice/`, never `lens/`: the `folder-names` rule judges `lens` plural.\n\nFollow AGENT.md:\n- The logger is the last constructor argument, stored as `self.logger = logger if logger else getLogger(__name__)`.\n- Log at DEBUG which pack and lenses were found, and at INFO the lenses chosen.\n- Let the errors of `WorkflowPackChoice.choose` propagate. They are logged where they are raised, and `Raises:` lists them.\n- Banners, Google docstrings, `List` and `Optional` from `typing`, the import groups.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.choice.choice`, `class ReviewLensChoice` (no base class):\n- `def __init__(self, packs: Optional[WorkflowPackChoice] = None, logger: Optional[Logger] = None) -> None`. Attributes: `packs: WorkflowPackChoice` (`WorkflowPackChoice()` when `None`) and `logger: Logger`.\n- `def lenses(self, orchestrator: Optional[OrchestratorConfig]) -> List[ReviewLens]`: calls `self.packs.choose(orchestrator)` and returns `review_lenses()` of the pack's first step whose `agent_kind` is `AgentKind.REVIEWER`. Returns `[ReviewLens.SPECIFICATIONS]` when the pack has no such step. It raises, unchanged, the errors of `WorkflowPackChoice.choose` (from `hscaffold.engine.orchestrator.pack.exception`): `SEWorkflowPackMissing`, `SEWorkflowPackUnreadable`, `SEWorkflowPackStepKindUnknown`, `SEWorkflowPackInvalid`, `SEWorkflowPackEngineExcluded`.\n\nBuilt on:\n- `hscaffold.engine.orchestrator.pack.choice.choice.WorkflowPackChoice(packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None)`, with `choose(config: Optional[OrchestratorConfig]) -> WorkflowPack`. It gives the `default` pack when the config or its `workflow` is `None`.\n- `hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None)`, with `read(name: str) -> WorkflowPack`. It reads `<folder>/<name>.yaml` when a folder is given, else the `workflow-pack` section of `app.yaml`.\n- `hscaffold.model.core.config.orchestrator.config.OrchestratorConfig`, with `workflow: Optional[str]` and `max_agents: int` (default 8).\n- `hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep`, with `agent_kind: Optional[AgentKind]`, `lenses: List[ReviewLens]` and `review_lenses() -> List[ReviewLens]` (the lenses, or `[ReviewLens.SPECIFICATIONS]` when empty).\n- `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`.\n- `hscaffold.model.extension.adapter.ai.run.enums.AgentKind` (`REVIEWER`).",
    "done_when": "`uv run pytest tests/module/ticket/review/choice -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/review/choice` reports nothing.",
    "interface": "Module `hscaffold.module.ticket.review.choice.choice`, `class ReviewLensChoice` (no base class):\n- `def __init__(self, packs: Optional[WorkflowPackChoice] = None, logger: Optional[Logger] = None) -> None`. Attributes: `packs: WorkflowPackChoice` (`WorkflowPackChoice()` when `None`) and `logger: Logger`.\n- `def lenses(self, orchestrator: Optional[OrchestratorConfig]) -> List[ReviewLens]`: calls `self.packs.choose(orchestrator)` and returns `review_lenses()` of the pack's first step whose `agent_kind` is `AgentKind.REVIEWER`. Returns `[ReviewLens.SPECIFICATIONS]` when the pack has no such step. It raises, unchanged, the errors of `WorkflowPackChoice.choose` (from `hscaffold.engine.orchestrator.pack.exception`): `SEWorkflowPackMissing`, `SEWorkflowPackUnreadable`, `SEWorkflowPackStepKindUnknown`, `SEWorkflowPackInvalid`, `SEWorkflowPackEngineExcluded`.\n\nBuilt on:\n- `hscaffold.engine.orchestrator.pack.choice.choice.WorkflowPackChoice(packs: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None)`, with `choose(config: Optional[OrchestratorConfig]) -> WorkflowPack`. It gives the `default` pack when the config or its `workflow` is `None`.\n- `hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile(folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None)`, with `read(name: str) -> WorkflowPack`. It reads `<folder>/<name>.yaml` when a folder is given, else the `workflow-pack` section of `app.yaml`.\n- `hscaffold.model.core.config.orchestrator.config.OrchestratorConfig`, with `workflow: Optional[str]` and `max_agents: int` (default 8).\n- `hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep`, with `agent_kind: Optional[AgentKind]`, `lenses: List[ReviewLens]` and `review_lenses() -> List[ReviewLens]` (the lenses, or `[ReviewLens.SPECIFICATIONS]` when empty).\n- `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`.\n- `hscaffold.model.extension.adapter.ai.run.enums.AgentKind` (`REVIEWER`).",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "README: the lenses key of the workflow pack models",
    "agent": "doc-writer",
    "depends_on": [
      "K06"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/pack/README.md"
    ],
    "brief": "Update `src/hscaffold/model/engine/orchestrator/pack/README.md` for the code K06 changed (TKT-29), following the `readme` skill (`.claude/skills/readme/`). Specifications: REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md).\n\nDescribe:\n- The `ReviewLens` enum and its five values.\n- The optional `lenses` key of a step: allowed only on a `run-agent` step whose agent kind is `reviewer`, absent or empty meaning the specifications lens alone, which is the `default` pack's single review.\n- `review_lenses()`.\n- `SEWorkflowStepInvalidLenses`, and the misplaced-key refusal.\n- That an empty `lenses` is left out of a dump.\n\nAdd the new field and method to the Mermaid class diagram where the README draws `WorkflowStep`. British English, no em dash.\n\nDo not draw or change any `.graphify/` folder: graphs are drawn when the phase ends. Do not change `src/hscaffold/conf/README.md` (held by T6.16), any other README, or `docs/specs/`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/pack` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K09",
    "title": "Module: the review panel, one reviewer per lens at once, findings merged",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K07"
    ],
    "files": [
      "src/hscaffold/module/ticket/review/panel/__init__.py",
      "src/hscaffold/module/ticket/review/panel/panel.py"
    ],
    "brief": "Create `ReviewPanel`. It runs one read-only reviewer per lens at once, never more than `orchestrator.max-agents` together, and merges their findings into one list, each finding naming its lens. Specifications:\n- REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)\n- UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): main flow 1 and 3, alternative flow 4, error flow 3\n- BR-F5-06 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)\n- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)\n- NFR-PERF-07 (docs/specs/05-non-functional/performance.md#measure)\n- The same behaviour on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md)\n\nMake the tests of K04 in `tests/module/ticket/review/panel/panel/` pass. The new package holds an empty `__init__.py` and `panel.py`.\n\nUse `asyncio.Semaphore` and `asyncio.gather(..., return_exceptions=True)` only: no thread, no process. The panel is no runnable, since it starts no process; each reviewer's agent run goes through `TicketAgent`, as today.\n\nKeep the findings of every lens, duplicates included. Set each finding's lens with `model_copy(update={\"lens\": lens.value})`.\n\nFollow AGENT.md:\n- The logger is the last constructor argument.\n- Log the lenses, the mode and the counts at DEBUG and INFO, never a finding's text, the prompt or the answer.\n- Log at ERROR just before re-raising a lens's error.\n- Banners: the sync methods first, then `verdict`, under the public banner.\n- `Raises:` in the docstring of `verdict`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.panel.panel`, `class ReviewPanel` (no base class):\n- `def __init__(self, reviewer: ReviewAgent, logger: Optional[Logger] = None) -> None`. Attributes: `reviewer: ReviewAgent` and `logger: Logger`.\n- `def assignments(self, lenses: List[ReviewLens], mode: ReviewMode, findings: List[ReviewFinding]) -> List[Tuple[ReviewLens, List[ReviewFinding]]]`:\n  - `ReviewMode.FULL`: one pair per lens of `lenses`, in that order, each with `list(findings)`.\n  - `ReviewMode.CONFIRM`: pairs only for the lenses that receive at least one finding. A finding goes to the `ReviewLens` whose value equals its `lens` string, else to `lenses[0]`. The pairs follow the order of `lenses` first, then the other `ReviewLens` members in enum order, and each pair's findings keep their given order. No finding gives `[]`.\n- `def limit(self, config: HarnessConfig) -> int`: `config.orchestrator.max_agents`, or `OrchestratorConfig().max_agents` (8) when `config.orchestrator` is `None`.\n- `async def verdict(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding], lenses: List[ReviewLens]) -> ReviewAnswer`:\n  - For each pair `(lens, own)` of `self.assignments(lenses, mode, findings)`, it awaits `self.reviewer.for_lens(lens).review(config, ticket_id, mode, diff, assumptions, own)`.\n  - The calls run concurrently, never more than `self.limit(config)` at once (`asyncio.Semaphore`), and all are awaited (`asyncio.gather(..., return_exceptions=True)`).\n  - If any lens raised, it logs at ERROR and re-raises, unchanged, the exception of the first failing lens in assignment order. Its `Raises:` lists `SETicketReviewNoVerdict` and `SETicketToolMissing`.\n  - Otherwise it returns `ReviewAnswer(verdict=ReviewDecision.CHANGES if any merged finding is blocking else ReviewDecision.APPROVE, findings=merged)`. `merged` is each lens's answer findings in assignment order, each as `finding.model_copy(update={\"lens\": lens.value})`, with duplicates across lenses kept.\n  - With no pair, it returns `ReviewAnswer(verdict=ReviewDecision.APPROVE, findings=[])` and calls no reviewer.\n\nBuilt on `hscaffold.module.ticket.review.agent.agent.ReviewAgent` (existing, no base class):\n- `__init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`, with attribute `lens: ReviewLens`.\n- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` when `lens is self.lens`, else `ReviewAgent(self.root, self.agent, lens)`.\n- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`, which raises `SETicketReviewNoVerdict` and `SETicketToolMissing`.\n\nOther types:\n- `ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`.\n- `ReviewMode` (`FULL`, `CONFIRM`), `ReviewDecision` (`APPROVE`, `CHANGES`) and `FindingSeverity` come from `hscaffold.model.module.ticket.review.enums`.\n- `ReviewFinding(lens: str = \"specifications\", severity, file, line, text)`, with property `blocking`, is in `hscaffold.model.module.ticket.review.finding.finding`.\n- `ReviewAnswer(verdict, findings)`, with properties `blocking` and `follow_ups`, is in `hscaffold.model.module.ticket.review.answer.answer`.\n- `SETicketReviewNoVerdict` and `SETicketReviewError` are in `hscaffold.module.ticket.review.exception`.\n- `HarnessConfig` is in `hscaffold.model.core.config.harness.config.config` (field `orchestrator: Optional[OrchestratorConfig]`).\n- `OrchestratorConfig` is in `hscaffold.model.core.config.orchestrator.config` (field `max_agents: int`, default 8).",
    "done_when": "`uv run pytest tests/module/ticket/review/panel -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/review/panel` reports nothing.",
    "interface": "Module `hscaffold.module.ticket.review.panel.panel`, `class ReviewPanel` (no base class):\n- `def __init__(self, reviewer: ReviewAgent, logger: Optional[Logger] = None) -> None`. Attributes: `reviewer: ReviewAgent` and `logger: Logger`.\n- `def assignments(self, lenses: List[ReviewLens], mode: ReviewMode, findings: List[ReviewFinding]) -> List[Tuple[ReviewLens, List[ReviewFinding]]]`:\n  - `ReviewMode.FULL`: one pair per lens of `lenses`, in that order, each with `list(findings)`.\n  - `ReviewMode.CONFIRM`: pairs only for the lenses that receive at least one finding. A finding goes to the `ReviewLens` whose value equals its `lens` string, else to `lenses[0]`. The pairs follow the order of `lenses` first, then the other `ReviewLens` members in enum order, and each pair's findings keep their given order. No finding gives `[]`.\n- `def limit(self, config: HarnessConfig) -> int`: `config.orchestrator.max_agents`, or `OrchestratorConfig().max_agents` (8) when `config.orchestrator` is `None`.\n- `async def verdict(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding], lenses: List[ReviewLens]) -> ReviewAnswer`:\n  - For each pair `(lens, own)` of `self.assignments(lenses, mode, findings)`, it awaits `self.reviewer.for_lens(lens).review(config, ticket_id, mode, diff, assumptions, own)`.\n  - The calls run concurrently, never more than `self.limit(config)` at once (`asyncio.Semaphore`), and all are awaited (`asyncio.gather(..., return_exceptions=True)`).\n  - If any lens raised, it logs at ERROR and re-raises, unchanged, the exception of the first failing lens in assignment order. Its `Raises:` lists `SETicketReviewNoVerdict` and `SETicketToolMissing`.\n  - Otherwise it returns `ReviewAnswer(verdict=ReviewDecision.CHANGES if any merged finding is blocking else ReviewDecision.APPROVE, findings=merged)`. `merged` is each lens's answer findings in assignment order, each as `finding.model_copy(update={\"lens\": lens.value})`, with duplicates across lenses kept.\n  - With no pair, it returns `ReviewAnswer(verdict=ReviewDecision.APPROVE, findings=[])` and calls no reviewer.\n\nBuilt on `hscaffold.module.ticket.review.agent.agent.ReviewAgent` (existing, no base class):\n- `__init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`, with attribute `lens: ReviewLens`.\n- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` when `lens is self.lens`, else `ReviewAgent(self.root, self.agent, lens)`.\n- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`, which raises `SETicketReviewNoVerdict` and `SETicketToolMissing`.\n\nOther types:\n- `ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`.\n- `ReviewMode` (`FULL`, `CONFIRM`), `ReviewDecision` (`APPROVE`, `CHANGES`) and `FindingSeverity` come from `hscaffold.model.module.ticket.review.enums`.\n- `ReviewFinding(lens: str = \"specifications\", severity, file, line, text)`, with property `blocking`, is in `hscaffold.model.module.ticket.review.finding.finding`.\n- `ReviewAnswer(verdict, findings)`, with properties `blocking` and `follow_ups`, is in `hscaffold.model.module.ticket.review.answer.answer`.\n- `SETicketReviewNoVerdict` and `SETicketReviewError` are in `hscaffold.module.ticket.review.exception`.\n- `HarnessConfig` is in `hscaffold.model.core.config.harness.config.config` (field `orchestrator: Optional[OrchestratorConfig]`).\n- `OrchestratorConfig` is in `hscaffold.model.core.config.orchestrator.config` (field `max_agents: int`, default 8).",
    "wave": 4
  },
  {
    "id": "K10",
    "title": "Module: the ticket review asks every lens of the pack",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K08",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/ticket/review/review.py"
    ],
    "brief": "Wire the lenses into `TicketReview`: read the lenses of the project's pack once per review, and ask them through `ReviewPanel` instead of the single `ReviewAgent`. Specifications:\n- REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)\n- UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)\n- FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md): \"Review, one reviewer per lens of the pack\"\n- BR-F5-06 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)\n- BR-F5-07 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)\n- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)\n- BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)\n- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)\n- D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)\n- NFR-PERF-07 (docs/specs/05-non-functional/performance.md#measure)\n- NFR-MAINT-10 (docs/specs/05-non-functional/maintainability.md#measure)\n\nMake the tests of K05 in `tests/module/ticket/review/review/lensed/` pass. Every T5.09 test of `tests/module/ticket/` must pass unchanged, including `tests/module/ticket/review/review/` and `tests/module/ticket/run/`, which build `TicketReview(root, id, own, fixer, console, reviewer)` positionally.\n\nKeep the events, the ClassVars, the `ReviewRecord` written and the fix-round loop as they are. Only `_ask` changes: it goes through `self.panel.verdict(...)` with the lenses read once in `review()`. Do not change `src/hscaffold/module/ticket/run/run.py`.\n\nLog the lenses at INFO, never a finding's text. Update the class and `__init__` docstrings (`Attributes:`, `Args:`) and `Raises:` of `review()`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.review`, `class TicketReview(TicketFlow)` (existing). Its ClassVars (`FIX_ROUNDS_MAX = 2`, `FULL_EVENT`, `CONFIRM_EVENT`, `APPROVED_EVENT`, `STOPPED_EVENT`) and events stay unchanged.\n- `def __init__(self, root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, lenses: Optional[ReviewLensChoice] = None, logger: Optional[Logger] = None) -> None`. New attributes: `lenses: ReviewLensChoice` (`ReviewLensChoice()` when `None`) and `panel: ReviewPanel` (`ReviewPanel(self.agent)`).\n- `async def review(self) -> ReviewRecord`. The flow is today's, with these differences:\n  - The lenses are read once per call, as `self.lenses.lenses(config.orchestrator)`, where `config` is `self.harness()`.\n  - Every ask of the reviewers calls `self.panel.verdict(config, ticket, mode, diff, assumptions, open_blocking_findings, lenses)`: `[]` in a full review, the open blocking findings in a confirm review.\n  - The full review runs every lens once, at once. Each fix round gets every merged blocking finding.\n  - Each confirm round runs only the lenses with an open blocking finding, each with only its own findings.\n  - Follow-ups of every lens are merged and never hold the approval.\n  - It commits and pushes nothing.\n  - It raises what it raises today (`SETicketIdInvalid`, `SETicketConfigRefused`, `SETicketModuleOff`, `SETicketReviewBlocked`, `SETicketReviewFixFailed`, `SETicketReviewNoVerdict`) and the `SEWorkflowPack*` errors of `ReviewLensChoice.lenses`.\n\nModule `hscaffold.module.ticket.review.choice.choice`, `class ReviewLensChoice`:\n- `__init__(self, packs: Optional[WorkflowPackChoice] = None, logger: Optional[Logger] = None) -> None`.\n- `def lenses(self, orchestrator: Optional[OrchestratorConfig]) -> List[ReviewLens]`: the `review_lenses()` of the first `reviewer` step of `WorkflowPackChoice.choose(orchestrator)`, or `[ReviewLens.SPECIFICATIONS]` when the pack has none.\n\nModule `hscaffold.module.ticket.review.panel.panel`, `class ReviewPanel`:\n- `__init__(self, reviewer: ReviewAgent, logger: Optional[Logger] = None) -> None`.\n- `def assignments(self, lenses: List[ReviewLens], mode: ReviewMode, findings: List[ReviewFinding]) -> List[Tuple[ReviewLens, List[ReviewFinding]]]`. In full mode, one pair per lens with all findings. In confirm mode, only the lenses with findings: a finding goes to the lens its `lens` string names, else to `lenses[0]`.\n- `def limit(self, config: HarnessConfig) -> int`: `orchestrator.max_agents`, 8 when the section is absent.\n- `async def verdict(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding], lenses: List[ReviewLens]) -> ReviewAnswer`. It runs `self.reviewer.for_lens(lens).review(config, ticket_id, mode, diff, assumptions, own)` per pair, at once, at most `limit` together. It re-raises unchanged the error of the first failing lens after every lens has finished. Otherwise it returns the merged findings, each set to its lens's value, with verdict `changes` if any is blocking, else `approve`.\n\nModule `hscaffold.module.ticket.review.agent.agent`, `class ReviewAgent`:\n- `__init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`, with attribute `lens: ReviewLens`.\n- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` for its own lens, else `ReviewAgent(self.root, self.agent, lens)`.\n- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`: unchanged.\n\nOther types:\n- `ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`.\n- `ReviewRecord(ticket, mode, rounds, tree, blocking, follow_ups)` is in `hscaffold.model.module.ticket.review.record.record`.\n- `ReviewRecordFile(folder)`, with `read()` and `write(record)`, is in `hscaffold.module.ticket.review.record.record`.\n- `SETicketReviewBlocked`, `SETicketReviewNoVerdict` and `SETicketReviewError` are in `hscaffold.module.ticket.review.exception`.",
    "done_when": "`uv run pytest tests/module/ticket -n 2` passes, with every T5.09 test unchanged. `uv run pytest tests/engine/orchestrator/pack tests/model/engine/orchestrator/pack -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/ticket/review` and `uv run mypy src/hscaffold/module/ticket/review` report nothing.",
    "interface": "Module `hscaffold.module.ticket.review.review`, `class TicketReview(TicketFlow)` (existing). Its ClassVars (`FIX_ROUNDS_MAX = 2`, `FULL_EVENT`, `CONFIRM_EVENT`, `APPROVED_EVENT`, `STOPPED_EVENT`) and events stay unchanged.\n- `def __init__(self, root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, lenses: Optional[ReviewLensChoice] = None, logger: Optional[Logger] = None) -> None`. New attributes: `lenses: ReviewLensChoice` (`ReviewLensChoice()` when `None`) and `panel: ReviewPanel` (`ReviewPanel(self.agent)`).\n- `async def review(self) -> ReviewRecord`. The flow is today's, with these differences:\n  - The lenses are read once per call, as `self.lenses.lenses(config.orchestrator)`, where `config` is `self.harness()`.\n  - Every ask of the reviewers calls `self.panel.verdict(config, ticket, mode, diff, assumptions, open_blocking_findings, lenses)`: `[]` in a full review, the open blocking findings in a confirm review.\n  - The full review runs every lens once, at once. Each fix round gets every merged blocking finding.\n  - Each confirm round runs only the lenses with an open blocking finding, each with only its own findings.\n  - Follow-ups of every lens are merged and never hold the approval.\n  - It commits and pushes nothing.\n  - It raises what it raises today (`SETicketIdInvalid`, `SETicketConfigRefused`, `SETicketModuleOff`, `SETicketReviewBlocked`, `SETicketReviewFixFailed`, `SETicketReviewNoVerdict`) and the `SEWorkflowPack*` errors of `ReviewLensChoice.lenses`.\n\nModule `hscaffold.module.ticket.review.choice.choice`, `class ReviewLensChoice`:\n- `__init__(self, packs: Optional[WorkflowPackChoice] = None, logger: Optional[Logger] = None) -> None`.\n- `def lenses(self, orchestrator: Optional[OrchestratorConfig]) -> List[ReviewLens]`: the `review_lenses()` of the first `reviewer` step of `WorkflowPackChoice.choose(orchestrator)`, or `[ReviewLens.SPECIFICATIONS]` when the pack has none.\n\nModule `hscaffold.module.ticket.review.panel.panel`, `class ReviewPanel`:\n- `__init__(self, reviewer: ReviewAgent, logger: Optional[Logger] = None) -> None`.\n- `def assignments(self, lenses: List[ReviewLens], mode: ReviewMode, findings: List[ReviewFinding]) -> List[Tuple[ReviewLens, List[ReviewFinding]]]`. In full mode, one pair per lens with all findings. In confirm mode, only the lenses with findings: a finding goes to the lens its `lens` string names, else to `lenses[0]`.\n- `def limit(self, config: HarnessConfig) -> int`: `orchestrator.max_agents`, 8 when the section is absent.\n- `async def verdict(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding], lenses: List[ReviewLens]) -> ReviewAnswer`. It runs `self.reviewer.for_lens(lens).review(config, ticket_id, mode, diff, assumptions, own)` per pair, at once, at most `limit` together. It re-raises unchanged the error of the first failing lens after every lens has finished. Otherwise it returns the merged findings, each set to its lens's value, with verdict `changes` if any is blocking, else `approve`.\n\nModule `hscaffold.module.ticket.review.agent.agent`, `class ReviewAgent`:\n- `__init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None`, with attribute `lens: ReviewLens`.\n- `def for_lens(self, lens: ReviewLens) -> ReviewAgent`: `self` for its own lens, else `ReviewAgent(self.root, self.agent, lens)`.\n- `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`: unchanged.\n\nOther types:\n- `ReviewLens` is `hscaffold.model.engine.orchestrator.pack.enums.ReviewLens`, with these members in order: `SPECIFICATIONS = \"specifications\"`, `TESTS = \"tests\"`, `SECURITY = \"security\"`, `PERFORMANCE = \"performance\"`, `READABILITY = \"readability\"`.\n- `ReviewRecord(ticket, mode, rounds, tree, blocking, follow_ups)` is in `hscaffold.model.module.ticket.review.record.record`.\n- `ReviewRecordFile(folder)`, with `read()` and `write(record)`, is in `hscaffold.module.ticket.review.record.record`.\n- `SETicketReviewBlocked`, `SETicketReviewNoVerdict` and `SETicketReviewError` are in `hscaffold.module.ticket.review.exception`.",
    "wave": 5
  },
  {
    "id": "K12",
    "title": "README: review lenses in the ticket module",
    "agent": "doc-writer",
    "depends_on": [
      "K07",
      "K08",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md"
    ],
    "brief": "Update `src/hscaffold/module/ticket/README.md` for the review lenses (TKT-29), following the `readme` skill (`.claude/skills/readme/`). Specifications:\n- REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)\n- UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)\n- FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md)\n- BR-F5-07 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)\n- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)\n\nIn the review section, explain how it works:\n- `ReviewLensChoice` reads the lenses of the project's pack, the specifications lens alone for `default`.\n- `ReviewPanel` runs one read-only reviewer per lens at once, at most `orchestrator.max-agents` together, and merges the findings, each set to its reviewer's lens.\n- `ReviewAgent.for_lens` makes a sibling reviewer for another lens.\n- A confirm round runs only the lenses with open blocking findings, each with only its own findings.\n- A lens with no verdict stops the review without approving.\n- The person's code review still comes after the reviewers' approval.\n- For now, every lens gets today's prompt templates, and the engine records each finding's lens itself.\n\nUpdate the Mermaid diagram of the review and the file tree with `choice/choice.py` and `panel/panel.py`. British English, no em dash.\n\nDo not draw or change any `.graphify/` folder. Do not change `src/hscaffold/conf/README.md` (held by T6.16), `src/hscaffold/module/README.md` (a container), or `docs/specs/`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
