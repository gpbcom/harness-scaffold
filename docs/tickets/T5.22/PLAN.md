# 🎫 T5.22: Plan questions: `covers`, the data model and the Compose file

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🗃️ E-F5-02](../../specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)
- [📏 BR-F5-14](../../specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📝 UC-F5-02 Plan a ticket as a task graph](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-03 Approve a plan](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)
- [📏 BR-F5-01 Nothing is built before a person approves the plan](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)
- [📌 REQ-T06-01 Task graph run in waves with file ownership](../../specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md)
<!-- /ticket:specs -->

## 📑 Summary

T5.22 makes the plan check ask about what a plan seems to miss: a requirement no task covers, a storage change with no data model page, and an image or chart change with no Compose file. Each is a clarification question, with the recommended option first, printed under the plan view. With no terminal it is a warning and the exit code does not change.

`PlanTask` already has the optional `covers` field, so only its wording changes. The new code is:
- `TaskGraph.uncovered`
- two models: the question and its catalogue
- a `plan-questions` section in `app.yaml`
- four classes in `module/ticket/plan/question/`: detection, view, task prompt and review
- one call in `TicketPlanning`

The plan has 21 tasks in 6 waves: 8 test tasks first, then 9 code tasks and 4 README tasks. An answer is applied only after a confirmation that defaults to No, and the plan stays awaiting approval.

The ticket needs some files that T5.07, T5.08 and T5.28 still hold, so it starts after them.

## 🧐 Assumptions

- The roadmap row names BR-F5-14, E-F5-02 and D47; UC-F5-02, UC-F5-03 and BR-F5-01 are linked because BR-F5-14 lists the first two as where it applies and BR-F5-01 as the approval its answers keep.
- BR-F5-14, E-F5-02 and the use cases are Proposed, so the ticket keeps their wording until the owner confirms them.
- The switch `tickets.plan-questions` of BR-F5-14 is Proposed and is not a criterion here.
- The roadmap row names no code that detects a storage, image or chart change, so how a plan is judged to change one is left to the plan, from the files the tasks own.
- The roadmap row names no requirement page of a technical capability for the questions; REQ-T06-01 is linked only for the task graph.
- The ticket builds terminal output with no front end, so TKT-21 does not apply.
- The ticket touches no budget: neither the roadmap row nor BR-F5-14 gives it a measure.
- The ticket waits for T5.07, T5.08 and T5.28, because it needs files they hold. `src/hscaffold/module/ticket/README.md` and its graph are held by all three. `src/hscaffold/model/module/ticket/README.md` and its graph are held by T5.08. `planning.py`, `app.yaml`, `planner.md` and the README and graph of `conf/` are held by T5.28. `check_plan.py` requires an owner for each of these READMEs, and the questions can only be shown from `planning.py`, so no plan avoids the wait. `gate.py`, `document.py` and `command/ticket/ticket.py`, held by T5.07, are not touched.
- The new code goes beyond the two source folders of the roadmap row. The models go to `src/hscaffold/model/module/ticket/plan/`, as D37 and AGENT.md ask, the patterns go to `app.yaml`, and `planning.py` gets the call that shows the questions.
- `PlanTask.covers` already exists, optional and validated, so a plan with no `covers` is already valid. Only its description changes, from acceptance criteria to requirements of the ticket.
- The specifications do not say which IDs of `TICKET.md` are its requirements. The plan takes the BR, NFR, REQ and UC IDs it cites outside its "Out of scope" and "Assumptions" sections. Entities, decisions, screens, flows, interfaces and open questions are left out. The list is data in `app.yaml`.
- There is one question per uncovered requirement, since BR-F11-04 makes each question a single decision. A plan with no `covers` at all is therefore valid, but gets one question for each requirement of its ticket.
- How a plan is judged to change storage, an image or a chart is not specified. It is read from the files owned by the tasks of code agents, against path patterns in `app.yaml`. A test-writer's or doc-writer's files never raise a question. A folder named `model` or `models` counts as storage, so a model that stores nothing may raise a question, which the person can answer with keep.
- The storage question is asked only when the project has at least one data model page under `docs/`, as the exception of BR-F4-12 says. Data model pages are the entity pages of `docs/specs/` and the pages of `docs/technical/data/`. BR-F5-14 gives no such exception for the Compose file, so that question is asked even when the project has none.
- The recommended option of an uncovered requirement is "add a task", because BR-F5-14 lists it first. The person types every field of the added task, so the engine invents none.
- Keeping the plan as it is takes a reason, recorded as an event in `PROGRESS.md` after a confirmation, and that question is not raised again. BR-F5-14 does not say where the reason goes. A free answer changes nothing, as in the scan of skills.
- The questions are printed right after the plan view of `hscaffold ticket plan`, not written into `PLAN.md`. BR-F5-14 also names "the report", but no report of the plan check exists yet, so the warnings appear in the terminal output only.
- If the input ends while a question is being asked, the questions left become warnings and the command still succeeds, because D47 forbids a new check from changing an exit code.
- The switch `tickets.plan-questions` is Proposed and is not built, as `TICKET.md` says. The options `--check`, `--render` and `--replace` of `ticket plan` are Proposed too and are not added.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | 5 of 5 |
| 3 | [K14](#k14), [K15](#k15), [K18](#k18), [K19](#k19), [K20](#k20) | 5 of 5 |
| 4 | [K16](#k16) | 1 of 1 |
| 5 | [K17](#k17) | 1 of 1 |
| 6 | [K21](#k21) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the question model: PlanQuestion, PlanQuestionKind and PlanQuestionAnswer | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the catalogue model: PlanQuestionCatalog | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of TaskGraph.uncovered: the requirements no task covers | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of PlanQuestionDetection: which questions a plan raises | 🧪 test-writer | none | [K12](#k12), [K14](#k14) |
| 1 | [K05](#k05) Tests of PlanQuestionView, and the terminal fixture of the question tests | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K06](#k06) Tests of PlanTaskPrompt: the person describes a task to add | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K07](#k07) Tests of PlanQuestionReview: warn, ask, and apply only what the person confirms | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K08](#k08) Tests of the questions shown by hscaffold ticket plan | 🧪 test-writer | none | [K12](#k12), [K17](#k17) |
| 2 | [K09](#k09) Implement the question model: PlanQuestion, its enums and exceptions | 🐍 implementer | [K01](#k01) | [K14](#k14), [K15](#k15), [K19](#k19) |
| 2 | [K10](#k10) Implement the catalogue model: PlanQuestionCatalog and its exceptions | 🐍 implementer | [K02](#k02) | [K14](#k14), [K19](#k19) |
| 2 | [K11](#k11) Implement TaskGraph.uncovered and say what covers holds | 🐍 implementer | [K03](#k03) | [K14](#k14), [K18](#k18) |
| 2 | [K12](#k12) Add the plan-questions section to app.yaml and ask the planner for covers | 🐍 implementer | [K04](#k04), [K08](#k08) | [K14](#k14), [K20](#k20), [K17](#k17) |
| 2 | [K13](#k13) Implement PlanTaskPrompt: the person describes a task to add | 🐍 implementer | [K06](#k06) | [K14](#k14), [K15](#k15), [K16](#k16) |
| 3 | [K14](#k14) Implement PlanQuestionDetection: which questions a plan raises | 🐍 implementer | [K04](#k04), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | [K16](#k16), [K21](#k21) |
| 3 | [K15](#k15) Implement PlanQuestionView: a question, or one warning line | 🐍 implementer | [K05](#k05), [K09](#k09), [K13](#k13) | [K16](#k16), [K21](#k21) |
| 3 | [K18](#k18) README and graph of engine/orchestrator: the uncovered requirements | 📝 doc-writer | [K11](#k11) | none |
| 3 | [K19](#k19) README and graph of model/module/ticket: the question and its catalogue | 📝 doc-writer | [K09](#k09), [K10](#k10) | none |
| 3 | [K20](#k20) README and graph of conf: the plan-questions section | 📝 doc-writer | [K12](#k12) | none |
| 4 | [K16](#k16) Implement PlanQuestionReview: warn, ask, and apply only what the person confirms | 🐍 implementer | [K07](#k07), [K13](#k13), [K14](#k14), [K15](#k15) | [K17](#k17), [K21](#k21) |
| 5 | [K17](#k17) Show the questions beside the plan view in TicketPlanning | 🐍 implementer | [K08](#k08), [K12](#k12), [K16](#k16) | [K21](#k21) |
| 6 | [K21](#k21) README and graph of module/ticket: the plan questions | 📝 doc-writer | [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the question model: PlanQuestion, PlanQuestionKind and PlanQuestionAnswer"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the catalogue model: PlanQuestionCatalog"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of TaskGraph.uncovered: the requirements no task covers"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of PlanQuestionDetection: which questions a plan raises"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of PlanQuestionView, and the terminal fixture of the question tests"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of PlanTaskPrompt: the person describes a task to add"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of PlanQuestionReview: warn, ask, and apply only what the person confirms"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the questions shown by hscaffold ticket plan"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Implement the question model: PlanQuestion, its enums and exceptions"]:::implementer
    K10["K10 · 🐍 implementer<br/>Implement the catalogue model: PlanQuestionCatalog and its exceptions"]:::implementer
    K11["K11 · 🐍 implementer<br/>Implement TaskGraph.uncovered and say what covers holds"]:::implementer
    K12["K12 · 🐍 implementer<br/>Add the plan-questions section to app.yaml and ask the planner for covers"]:::implementer
    K13["K13 · 🐍 implementer<br/>Implement PlanTaskPrompt: the person describes a task to add"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Implement PlanQuestionDetection: which questions a plan raises"]:::implementer
    K15["K15 · 🐍 implementer<br/>Implement PlanQuestionView: a question, or one warning line"]:::implementer
    K18["K18 · 📝 doc-writer<br/>README and graph of engine/orchestrator: the uncovered requirements"]:::doc_writer
    K19["K19 · 📝 doc-writer<br/>README and graph of model/module/ticket: the question and its catalogue"]:::doc_writer
    K20["K20 · 📝 doc-writer<br/>README and graph of conf: the plan-questions section"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K16["K16 · 🐍 implementer<br/>Implement PlanQuestionReview: warn, ask, and apply only what the person confirms"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K17["K17 · 🐍 implementer<br/>Show the questions beside the plan view in TicketPlanning"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K21["K21 · 📝 doc-writer<br/>README and graph of module/ticket: the plan questions"]:::doc_writer
  end
  K01 --> K09
  K02 --> K10
  K03 --> K11
  K04 --> K12
  K08 --> K12
  K06 --> K13
  K04 --> K14
  K09 --> K14
  K10 --> K14
  K11 --> K14
  K12 --> K14
  K13 --> K14
  K05 --> K15
  K09 --> K15
  K13 --> K15
  K11 --> K18
  K09 --> K19
  K10 --> K19
  K12 --> K20
  K07 --> K16
  K13 --> K16
  K14 --> K16
  K15 --> K16
  K08 --> K17
  K12 --> K17
  K16 --> K17
  K14 --> K21
  K15 --> K21
  K16 --> K21
  K17 --> K21
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the question model: PlanQuestion, PlanQuestionKind and PlanQuestionAnswer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/ticket/plan/question/test_enums.py`
- `tests/model/module/ticket/plan/question/test_question.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/model/module/ticket/plan/question` fails only on the import of hscaffold.model.module.ticket.plan.question, and `uv run ruff check tests/model/module/ticket/plan/question` passes.

**Brief:**

Write the tests of the model of one plan question, before the code exists, against the pinned interface only.

Specifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and BR-F11-04 for the shape of a question (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md). Follow AGENT.md, sections Tests and Pydantic models. Use tests/model/engine/orchestrator/run/graph/task/test_task.py as the example of style.

- test_enums.py: one class TestEnums, which pins the values of both enums.
- test_question.py: one class TestPlanQuestion with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys and test_round_trip. Add: the recommended option is the first one, the key is the kind and the subject, the model is frozen, the dump writes kebab-case keys (task-ids), and every field exception derives from SEInvalidPlanQuestionException and SEInvalidModelException.

Assert the specific exception of each bad value.

Interface (the tests and the code meet on it): Module hscaffold.model.module.ticket.plan.question.enums (StrEnum, @unique, sorted by name):
- class PlanQuestionAnswer(StrEnum): ADD_COVERS = "add-covers"; ADD_TASK = "add-task"; CHANGE_FILE = "change-file"; KEEP = "keep"; OTHER = "other"
- class PlanQuestionKind(StrEnum): COMPOSE_FILE = "compose-file"; DATA_MODEL = "data-model"; REQUIREMENT = "requirement"

Module hscaffold.model.module.ticket.plan.question.question:
- class PlanQuestion(BaseModel), model_config: extra="forbid", frozen=True, validate_default=True, kebab-case aliases, validate_by_alias=True, validate_by_name=True, serialize_by_alias=True (as PlanTask)
  - OPTIONS_MIN: ClassVar[int] = 2; OPTIONS_MAX: ClassVar[int] = 4
  - kind: PlanQuestionKind, required
  - subject: str, required, stripped, non-empty: the requirement ID, or the changed paths joined with ", "
  - finding: str, required, stripped, non-empty: one sentence
  - options: List[PlanQuestionAnswer], required: OPTIONS_MIN to OPTIONS_MAX distinct answers (members or their values) that hold KEEP and OTHER, the recommended one first
  - task_ids: List[str], default []: distinct non-empty strings, stripped; None gives []
  - target: Optional[str], default None: the path proposed for the edit; stripped, non-empty when given
  - @property recommended -> PlanQuestionAnswer: options[0]
  - @property key -> str: f"{kind.value} {subject}", such as "requirement REQ-T01-02"

Package hscaffold.model.module.ticket.plan.question.exception (file plan_question_exceptions.py, re-exported with a sorted __all__), each built with two texts (cause, action):
- SEInvalidPlanQuestionException(SEInvalidModelException), then its subclasses SEPlanQuestionInvalidFinding, SEPlanQuestionInvalidKind, SEPlanQuestionInvalidOptions, SEPlanQuestionInvalidSubject, SEPlanQuestionInvalidTarget, SEPlanQuestionInvalidTaskIds
- Each validator (validate_&lt;field>, mode="before") raises the exception of its field. An unknown key raises pydantic's ValidationError.

### <a id="k02"></a>K02: Tests of the catalogue model: PlanQuestionCatalog

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/module/ticket/plan/catalog/test_catalog.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/model/module/ticket/plan/catalog` fails only on the import of hscaffold.model.module.ticket.plan.catalog, and `uv run ruff check tests/model/module/ticket/plan/catalog` passes.

**Brief:**

Write the tests of the model that holds the path patterns and the requirement prefixes of the plan questions, before the code exists, against the pinned interface only.

Specifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) and BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md). Follow AGENT.md, sections Tests and Pydantic models. Use tests/model/engine/orchestrator/run/graph/task/test_task.py as the example of style.

One class TestPlanQuestionCatalog with the six tests test_defaults (every field is required, so assert is_required), test_full_valid_construction, test_none_becomes_the_default (no field has a default, so None is refused with the exception of the field), test_rejects_bad_values, test_rejects_unknown_keys and test_round_trip. Add: the model is frozen, the key data-model is read and written in kebab-case, and every exception derives from SEInvalidPlanQuestionCatalogException. Do not read app.yaml here.

Interface (the tests and the code meet on it): Module hscaffold.model.module.ticket.plan.catalog.catalog:
- class PlanQuestionCatalog(BaseModel), model_config: extra="forbid", frozen=True, validate_default=True, kebab-case aliases, validate_by_alias=True, validate_by_name=True, serialize_by_alias=True (as PlanTask)
  - compose: List[str], required: the patterns of a Compose file
  - data_model: List[str], required (key data-model): the patterns of a data model page
  - image: List[str], required: the patterns of an image or a chart
  - requirements: List[str], required: the prefixes of the specification IDs that are requirements, as "REQ"
  - storage: List[str], required: the patterns of a migration or a storage model
  - Every field is a non-empty list of distinct non-empty strings, stripped, in the order given. None is refused.
  - compose, data_model, image and storage share one validator, validate_patterns. requirements has validate_requirements, which also refuses an item that is not only the letters A to Z in capitals.

Package hscaffold.model.module.ticket.plan.catalog.exception (file plan_question_catalog_exceptions.py, re-exported with a sorted __all__), each built with two texts (cause, action):
- SEInvalidPlanQuestionCatalogException(SEInvalidModelException), then its subclasses SEPlanQuestionCatalogInvalidPatterns and SEPlanQuestionCatalogInvalidRequirements

### <a id="k03"></a>K03: Tests of TaskGraph.uncovered: the requirements no task covers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/graph/test_coverage.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/engine/orchestrator/run/graph/test_coverage.py` collects every test with no error, and the tests fail only because TaskGraph has no attribute uncovered.

**Brief:**

Write the tests of the new method TaskGraph.uncovered, before it exists, in one class TestTaskGraphCoverage.

Specifications: E-F5-02, field covers (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) and REQ-T06-01 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md).

Use AGENT_ROLES and a_task of tests/engine/orchestrator/run/graph/helpers.py without changing that file. a_task has no covers argument, so give it with task.model_copy(update={"covers": [...]}).

Cases: a requirement listed by one task is covered; one listed by no task is returned; the order given is kept and a repeated ID is returned once; with no covers on any task, every requirement is returned, and validate() and waves() still accept the plan (acceptance criterion 3 of the ticket); no requirement gives an empty list; a plan whose every requirement is covered gives an empty list; an invalid graph (a cycle) still answers, since uncovered does not validate.

This folder then holds five Python files, the limit: add no other file to it.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.graph.graph, class TaskGraph (it exists, and its constructor TaskGraph(tasks: List[PlanTask], agent_roles: Dict[str, AgentRole], logger: Optional[Logger] = None), validate() and waves() do not change). One new public method:
- def uncovered(self, requirements: List[str]) -> List[str]: the given requirement IDs that no task lists in covers, once each, in the order given. The comparison is exact. It does not validate the graph, raises nothing and refuses nothing.

Module hscaffold.model.engine.orchestrator.run.graph.task.task, class PlanTask: the field covers: List[str] exists already (default [], None gives []). Its type, its default and its validator do not change. Only its description and docstring now say that it holds the requirements of the ticket that the task meets.

### <a id="k04"></a>K04: Tests of PlanQuestionDetection: which questions a plan raises

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/question/detection/test_catalog.py`
- `tests/module/ticket/plan/question/detection/test_detection.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/ticket/plan/question/detection` fails only on the imports of code not written yet that the interface names, and `uv run ruff check tests/module/ticket/plan/question/detection` passes.

**Brief:**

Write the tests of the class that turns a ticket page and its tasks into plan questions, before the code exists, against the pinned interface only.

Specifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), BR-F4-12, whose exception says that a project with no data model page is not asked (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) and E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md).

Build tasks with a_task of tests/module/ticket/plan/helpers.py, without changing it, and covers with model_copy(update={"covers": [...]}). Write the project's files in tmp_path.

test_detection.py, class TestPlanQuestionDetection, with a PlanQuestionCatalog given to the constructor:
- A plan with one uncovered requirement, a storage change with no data model page and an image change with no Compose file gives exactly three questions in the order requirement, data model, Compose file, each with its pinned options and the recommended one first (acceptance criterion 1).
- A plan whose every requirement is covered, with neither change, gives no question (criterion 4).
- One question per uncovered requirement.
- An ID cited only under "## Out of scope" or "## Assumptions" is no requirement, nor is an ID whose prefix is not in the catalogue.
- The data model page or the Compose file in the files of any other task ends its question.
- With no data model page under docs/, the storage question is not asked.
- A storage path owned only by a test-writer or a doc-writer raises nothing.
- A path at the root of the project, with capitals (Dockerfile) or with backslashes matches.
- A chart raises the Compose question as an image does.
- target is the only existing page or file, and None when there are none or several.

test_catalog.py, class TestPlanQuestionCatalogSection: the shipped section of app.yaml loads as a PlanQuestionCatalog; its requirements are BR, NFR, REQ and UC; with the shipped catalogue, migrations/0001.sql and src/shop/models/order.py are storage, Dockerfile, charts/shop/Chart.yaml and infra/helm/values.yaml are an image or a chart, compose.yaml and docker-compose.yml are a Compose file, and docs/specs/02-functional/f01-shop/data/e-f1-01-order.md and docs/technical/data/data-model.md are data model pages.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.question.detection.detection:
- class PlanQuestionDetection
  - SECTION: ClassVar[str] = "plan-questions", the section of app.yaml
  - DOCS_FOLDER: ClassVar[str] = "docs", where the existing data model pages are looked for
  - LEFT_OUT: ClassVar[Tuple[str, ...]] = ("## Out of scope", "## Assumptions"), the sections of TICKET.md that state no requirement
  - OPTIONS: ClassVar[Dict[PlanQuestionKind, List[PlanQuestionAnswer]]]: REQUIREMENT gives [ADD_TASK, ADD_COVERS, KEEP, OTHER]; DATA_MODEL and COMPOSE_FILE give [CHANGE_FILE, KEEP, OTHER]
  - FINDINGS: ClassVar[Dict[PlanQuestionKind, str]]:
    REQUIREMENT: "No task covers {subject}."
    DATA_MODEL: "{tasks} changes storage ({subject}) and no task changes the data model page."
    COMPOSE_FILE: "{tasks} changes an image or a chart ({subject}) and no task changes the Compose file."
    {tasks} is the task IDs joined with ", ".
  - def __init__(self, root: Path, catalog: Optional[PlanQuestionCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None: with no catalog, it is read with read_catalog()
  - def read_catalog(self) -> PlanQuestionCatalog: the section SECTION of app.yaml, validated
  - def matches(self, path: str, patterns: List[str]) -> bool: fnmatchcase of "/" + the path, with / for every backslash and in lower case, against any pattern (* also matches /)
  - def requirements(self, ticket: str) -> List[str]: the IDs that TicketCheck.cited finds in the text of TICKET.md without its LEFT_OUT sections (each from its heading to the next "## " heading), kept when the part before the first "-" is in catalog.requirements, in order of first citation
  - def questions(self, ticket: str, tasks: List[PlanTask]) -> List[PlanQuestion]: one REQUIREMENT question per ID of TaskGraph(tasks, PlanArrangement.AGENT_ROLES).uncovered(requirements), then at most one DATA_MODEL question, then at most one COMPOSE_FILE question. It refuses nothing.
- Rules: a task changes storage, an image or a chart only when its agent has the role AgentRole.CODE and one of its files matches. The data model page or the Compose file counts in the files of any task. subject is the requirement ID, or the matching paths sorted and joined with ", ". task_ids are the tasks that own them, in plan order, and [] for a requirement. DATA_MODEL is asked only when at least one Markdown file below root/docs matches catalog.data_model. target is, for DATA_MODEL, the only such existing page, for COMPOSE_FILE the only file directly in root that matches catalog.compose, as a path relative to root written with /, and None when there are none or several; it is None for a requirement.

Used models:
- hscaffold.model.module.ticket.plan.question.enums: PlanQuestionAnswer (ADD_COVERS "add-covers", ADD_TASK "add-task", CHANGE_FILE "change-file", KEEP "keep", OTHER "other"); PlanQuestionKind (COMPOSE_FILE "compose-file", DATA_MODEL "data-model", REQUIREMENT "requirement")
- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject: str, finding: str, options: List[PlanQuestionAnswer], task_ids: List[str] = [], target: Optional[str] = None), with the properties recommended and key (f"{kind.value} {subject}")
- hscaffold.model.module.ticket.plan.catalog.catalog.PlanQuestionCatalog(compose, data_model, image, requirements, storage), each a List[str]

### <a id="k05"></a>K05: Tests of PlanQuestionView, and the terminal fixture of the question tests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/question/conftest.py`
- `tests/module/ticket/plan/question/view/test_view.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/ticket/plan/question/view` fails only on the imports of code not written yet that the interface names, and `uv run ruff check tests/module/ticket/plan/question/conftest.py tests/module/ticket/plan/question/view` passes.

**Brief:**

Write the tests of the view that prints one plan question, before the code exists, against the pinned interface only, and the fixture terminal that the other tests of this folder use.

Specifications: D47, section "What a question looks like" (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) and BR-F11-04 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md).

conftest.py holds the fixture terminal, written as the one of tests/engine/managed/generation/scan/test_review.py but with COLUMNS at 400, so that no line wraps. Import nothing there that is not written yet, since it would break the collection of the whole folder.

test_view.py, class TestPlanQuestionView: for each kind, display prints the finding, then the options numbered in their order with (Recommended) on the first only; display_warning prints one warning line with the finding and the options, (recommended) after the first only; every answer of every kind's options has a label; the view is a TerminalView.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.question.view.view:
- class PlanQuestionView(TerminalView[PlanQuestion])
  - LABELS: ClassVar[Dict[PlanQuestionKind, Dict[PlanQuestionAnswer, str]]]:
    REQUIREMENT: ADD_TASK "Add a task that covers it", ADD_COVERS "Add it to the covers of a task", KEEP "Leave it out, with a reason", OTHER "Another answer (type it)"
    DATA_MODEL: CHANGE_FILE "Change the data model page in this plan", KEEP "Keep the plan as it is, and say why", OTHER "Another answer (type it)"
    COMPOSE_FILE: CHANGE_FILE "Change the one Compose file in this plan", KEEP "Keep the plan as it is, and say why", OTHER "Another answer (type it)"
  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
  - def display(self, question: PlanQuestion) -> None: prints with console.text "Clarification (plan): {finding}", then one line per option, "  {number}. (Recommended) {label}" for number 1 and "  {number}. {label}" for the others
  - def display_warning(self, question: PlanQuestion) -> None: prints one console.line(LineKind.WARNING, "clarification (plan) {finding} Options: {label} (recommended), {label}, {label}.")

Used models:
- hscaffold.model.module.ticket.plan.question.enums: PlanQuestionAnswer (ADD_COVERS "add-covers", ADD_TASK "add-task", CHANGE_FILE "change-file", KEEP "keep", OTHER "other"); PlanQuestionKind (COMPOSE_FILE "compose-file", DATA_MODEL "data-model", REQUIREMENT "requirement")
- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject: str, finding: str, options: List[PlanQuestionAnswer], task_ids: List[str] = [], target: Optional[str] = None)

Test fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines, each ended by a line break, whose output is the StringIO, with both streams' isatty patched to True, the environment {"TERM": "xterm-256color", "COLUMNS": "400", "NO_COLOR": "1"} and ModeProbe(non_interactive=not interactive).

### <a id="k06"></a>K06: Tests of PlanTaskPrompt: the person describes a task to add

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/question/task/test_task.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/ticket/plan/question/task` fails only on the import of hscaffold.module.ticket.plan.question.task, and `uv run ruff check tests/module/ticket/plan/question/task` passes.

**Brief:**

Write the tests of the class that asks the person for the fields of a task to add to the plan, before the code exists, against the pinned interface only. It is how the option "add a task" of BR-F5-14 is applied: every text comes from the person and none from the engine.

Specifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), E-F5-02 for the fields (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Use the fixture terminal of tests/module/ticket/plan/question/conftest.py, described in the interface. Another task writes that file, so do not create it: until it is there, only running the tests fails, not collecting them. Build tasks with a_task of tests/module/ticket/plan/helpers.py, without changing it.

Class TestPlanTaskPrompt: the answers typed in order give a PlanTask with the next free ID and the requirement in covers; an empty dependency line gives no dependency; files and dependencies are split on commas and stripped; a backslash in a path becomes /; the ID after K09 is K10, and gaps are not filled; an agent the plan may not use is asked again; a dependency that is no task ID raises SEPlanTaskInvalidDependsOn; input that ends raises SETerminalNonInteractiveError; nothing typed is in the logs (caplog at DEBUG).

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.question.task.task:
- class PlanTaskPrompt
  - ANSWER_FROM: ClassVar[str] = "a terminal"
  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
  - def draft(self, tasks: List[PlanTask], requirement: str) -> PlanTask: asks, in this order, with TextPrompt but for the agent: "Title of the task"; "Agent" (a ChoicePrompt of sorted(PlanArrangement.AGENT_ROLES)); "Tasks it depends on, separated by commas" (default "", so an empty line gives none); "Files it owns, separated by commas"; "What the task does"; "How it is accepted". It returns PlanTask(id, title, agent, depends_on, files, brief, done_when, covers=[requirement]), with the id "K" and the highest number of tasks plus one on two digits at least. It writes nothing and changes none of the tasks.
  - Raises: SEInvalidPlanTaskException (its field subclasses, as SEPlanTaskInvalidDependsOn) when PlanTask refuses a value, SETerminalNonInteractiveError when the input ends before the last answer. Both are raised by the model and the prompts and go through unchanged.
  - What the person types is never logged.

Existing classes used:
- hscaffold.model.engine.orchestrator.run.graph.task.task.PlanTask and its exceptions in hscaffold.model.engine.orchestrator.run.graph.task.exception
- hscaffold.module.ticket.plan.arrangement.arrangement.PlanArrangement.AGENT_ROLES
- hscaffold.core.terminal.prompt.text.TextPrompt(console, question, answer_from, default=None), hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt(console, question, answer_from, choices)
- hscaffold.core.terminal.exception.SETerminalNonInteractiveError

Test fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.

### <a id="k07"></a>K07: Tests of PlanQuestionReview: warn, ask, and apply only what the person confirms

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/question/review/helpers.py`
- `tests/module/ticket/plan/question/review/test_answer.py`
- `tests/module/ticket/plan/question/review/test_unattended.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/ticket/plan/question/review` fails only on the imports of code not written yet that the interface names, and `uv run ruff check tests/module/ticket/plan/question/review` passes.

**Brief:**

Write the tests of the flow that shows the plan questions, asks them and applies an answer, before the code exists, against the pinned interface only.

Specifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), UC-F5-03 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md) and BR-F5-01 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md).

helpers.py builds a sample project in a folder: a TICKET.md that cites one requirement, a PLAN.md written by TicketPlanFile.write, and a data model page. Use a_task of tests/module/ticket/plan/helpers.py without changing it. Use the fixture terminal described in the interface. Another task writes its file, so do not create it. Pass a PlanQuestionDetection with a PlanQuestionCatalog built in helpers.py, so that the tests do not depend on app.yaml.

test_unattended.py, class TestPlanQuestionReviewUnattended: with no terminal, each question is one warning line, review returns False, PLAN.md and PROGRESS.md keep their bytes and nothing is read from the input (acceptance criterion 2); a plan with nothing to ask prints nothing; an approved plan only gets warnings and is never edited, even with a terminal; input that ends in the middle raises nothing, writes nothing more, and gives a warning for each question left.

test_answer.py, class TestPlanQuestionReviewAnswer (criterion 5): add-covers then the task then yes writes the requirement into covers, the plan's first line is still the awaiting one, the view is current and review returns True; the same with no, or an empty line, leaves PLAN.md unchanged; add-task adds the task the person describes; an added code task that depends on no tests task is refused with a warning and the plan is unchanged; change-file adds the path to the files of the task, and a file shared in one wave moves the later task; with several tasks at cause the person chooses one; keep with a reason and yes records the reason in PROGRESS.md, returns False, and the question is not raised again by a second review; keep with no records nothing; other changes nothing and says so; the typed reason is not in the logs (caplog at DEBUG).

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.question.review.review:
- class PlanQuestionReview
  - TICKET_FILE: ClassVar[str] = "TICKET.md"
  - ANSWER_FROM: ClassVar[str] = "a terminal"
  - QUESTION: ClassVar[str] = "Your answer"
  - CONFIRM: ClassVar[str] = "Apply this answer?"
  - UNCHANGED: ClassVar[str] = "The plan is unchanged."
  - APPLIED_EVENT: ClassVar[str] = "Plan question applied: {key}: {edit}"
  - KEPT_EVENT: ClassVar[str] = "Plan question kept: {key}: {reason}"
  - def __init__(self, root: Path, folder: Path, console: Optional[TerminalConsole] = None, detection: Optional[PlanQuestionDetection] = None, logger: Optional[Logger] = None) -> None: folder is the ticket's folder, which holds TICKET.md and PLAN.md
  - def questions(self) -> List[PlanQuestion]: the questions of detection.questions(text of TICKET.md, TicketPlanFile(folder).tasks()), without those whose key has a KEPT_EVENT in TicketProgressFile(folder).events()
  - def review(self, title: str) -> bool: True only when PLAN.md was written again. title is the title of the ticket, given to TicketPlanFile.write
- Behaviour of review:
  1. No question: nothing is printed, False.
  2. No terminal (console.probe.is_interactive() is False) or an approved plan: PlanQuestionView.display_warning for each question, nothing read or written, False.
  3. Else, one question at a time, in order, skipping one whose key is no longer in questions(): PlanQuestionView.display, then ChoicePrompt(console, QUESTION, ANSWER_FROM, the values of its options).
     - add-covers: ChoicePrompt "Task that covers it" among the IDs of the plan. Edit text "{task} covers {subject}."
     - add-task: PlanTaskPrompt(console).draft(tasks, subject). Edit text "{task} is added and covers {subject}."
     - change-file: the task is the only one of question.task_ids, or a ChoicePrompt "Task that changes it" among them; then TextPrompt "File to change" with question.target as default. Edit text "{task} also changes {path}.", the path written with /
     - keep: TextPrompt "Reason". Edit text "The plan is kept as it is, and the reason goes to PROGRESS.md."
     - other: TextPrompt QUESTION, then console.line(LineKind.INFORMATION, UNCHANGED), and nothing is written
  4. A changed task list goes through PlanArrangement().arrange. SEGraphError or SEInvalidPlanTaskException is caught: console.line(LineKind.WARNING, "The answer cannot be applied: {error.cause} {UNCHANGED}") and the next question follows.
  5. The edit text and each move are printed with console.text, then ConfirmPrompt(console, CONFIRM, ANSWER_FROM, default=False). Only ConfirmAnswer.YES writes: the plan with TicketPlanFile.write, so that its status is the awaiting one, then APPLIED_EVENT; or KEPT_EVENT alone for keep. Any other answer prints UNCHANGED.
  6. SETerminalNonInteractiveError is caught: the question being asked and those left are printed with display_warning, and review returns whether the plan was already written.
- It raises nothing of its own, never writes the approval line and never logs what the person typed.

Used classes:
- hscaffold.module.ticket.plan.question.detection.detection.PlanQuestionDetection(root: Path, catalog: Optional[PlanQuestionCatalog] = None, app_config=None, logger=None), with questions(ticket: str, tasks: List[PlanTask]) -> List[PlanQuestion]. Options: requirement [add-task, add-covers, keep, other]; data-model and compose-file [change-file, keep, other]
- hscaffold.module.ticket.plan.question.view.view.PlanQuestionView(console), with display(question) ("Clarification (plan): {finding}" then the numbered options) and display_warning(question) (one warning line that starts with "clarification (plan) {finding}")
- hscaffold.module.ticket.plan.question.task.task.PlanTaskPrompt(console), with draft(tasks: List[PlanTask], requirement: str) -> PlanTask, which asks in order: title, agent, dependencies, files, what it does, how it is accepted
- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject, finding, options, task_ids=[], target=None), key = f"{kind.value} {subject}"; enums PlanQuestionAnswer and PlanQuestionKind in hscaffold.model.module.ticket.plan.question.enums
- hscaffold.model.module.ticket.plan.catalog.catalog.PlanQuestionCatalog(compose, data_model, image, requirements, storage), each a List[str]; patterns are matched with fnmatchcase against "/" + the path in lower case
- Existing: TicketPlanFile, TicketProgressFile, PlanArrangement

Test fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.

### <a id="k08"></a>K08: Tests of the questions shown by hscaffold ticket plan

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/question/test_planning.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/ticket/plan/question/test_planning.py` collects every test with no error but imports of code not written yet that the interface names, and `uv run ruff check tests/module/ticket/plan/question/test_planning.py` passes.

**Brief:**

Write the tests of the plan questions inside the flow of `hscaffold ticket plan`, before they are wired, in one class TestPlanningQuestions.

Specifications: UC-F5-02, steps 7 and 8 and criterion 10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), S-F5-02 (docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Use the helpers of tests/module/ticket/plan/planning/helpers.py (project, adapter, an_answer, a_task, valid_tasks, planning, prompts, TICKET) without changing them. Its sample ticket cites UC-F5-01, which none of its tasks covers. For a terminal, use the fixture terminal described in the interface: another task writes its file, so do not create it.

Cases:
- With no terminal, the uncovered UC-F5-01 is a warning printed after the plan view, PLAN.md is written awaiting approval and the exit code is ExitCode.SUCCESS.
- A plan that covers UC-F5-01 prints no "clarification (plan)".
- A plan with an uncovered requirement, a storage change with a data model page in the project, and a Dockerfile with no Compose file prints three warnings and returns SUCCESS.
- With a terminal, answering add-covers, a task and yes rewrites the plan, which is shown again and still awaits approval.
- Planning again while the plan awaits approval raises the question again, with no agent started.
- A question kept with a reason is not raised by the next call.
- The prompt the planner receives asks for the requirement IDs in covers: it holds the sentence of the interface.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.planning, class TicketPlanning(TicketFlow). Its constructor, its class variables and async def plan(self, ticket_id: str) -> ExitCode do not change, nor does any exit code or exception. One new private helper:
- def _present(self, row: RoadmapTicketRow, folder: Path, plan: TicketPlanFile) -> None: calls _show(row, folder, plan), then PlanQuestionReview(self.root, folder, self.console).review(row.title), and calls _show again when that returns True. plan() calls _present in the two places where it called _show: for a plan already awaiting approval, and after the plan and its progress are written.

Used class, hscaffold.module.ticket.plan.question.review.review.PlanQuestionReview(root: Path, folder: Path, console: Optional[TerminalConsole] = None, detection=None, logger=None), with review(title: str) -> bool, True only when PLAN.md was written again. With no terminal it prints one warning line per question, which holds "clarification (plan) {finding}". With a terminal it asks one question at a time: the answer is the value of an option (add-task, add-covers, change-file, keep, other), add-covers then asks for a task ID, keep asks for a reason, and "Apply this answer?" is confirmed with yes. Findings: "No task covers {ID}.", "{tasks} changes storage ({paths}) and no task changes the data model page.", "{tasks} changes an image or a chart ({paths}) and no task changes the Compose file."

Prompt of the planner, src/hscaffold/conf/templates/ticket/planner.md, holds one new rule: "- List in `covers` the IDs of the requirements of the ticket page that the task meets, so that each one is covered by a task."

Test fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.

### <a id="k09"></a>K09: Implement the question model: PlanQuestion, its enums and exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K14](#k14), [K15](#k15), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/plan/question/__init__.py`
- `src/hscaffold/model/module/ticket/plan/question/enums.py`
- `src/hscaffold/model/module/ticket/plan/question/question.py`
- `src/hscaffold/model/module/ticket/plan/question/exception/__init__.py`
- `src/hscaffold/model/module/ticket/plan/question/exception/plan_question_exceptions.py`

**Done when:** `uv run pytest tests/model/module/ticket/plan/question tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Write the model of one plan question, with its two enums and its exceptions, so that the tests of tests/model/module/ticket/plan/question/ pass.

Specifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), BR-F11-04 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md) and the layout (docs/specs/03-technical/repository-layout.md).

Follow AGENT.md: a model imports only hscaffold.model and hscaffold.core.exception, never logs, has no @classmethod, gives every field a Field(description=...) and a validator. src/hscaffold/model/engine/managed/safety/scan/question/question.py is the closest example. The __init__.py of the folder stays empty.

Interface (the tests and the code meet on it): Module hscaffold.model.module.ticket.plan.question.enums (StrEnum, @unique, sorted by name):
- class PlanQuestionAnswer(StrEnum): ADD_COVERS = "add-covers"; ADD_TASK = "add-task"; CHANGE_FILE = "change-file"; KEEP = "keep"; OTHER = "other"
- class PlanQuestionKind(StrEnum): COMPOSE_FILE = "compose-file"; DATA_MODEL = "data-model"; REQUIREMENT = "requirement"

Module hscaffold.model.module.ticket.plan.question.question:
- class PlanQuestion(BaseModel), model_config: extra="forbid", frozen=True, validate_default=True, kebab-case aliases, validate_by_alias=True, validate_by_name=True, serialize_by_alias=True (as PlanTask)
  - OPTIONS_MIN: ClassVar[int] = 2; OPTIONS_MAX: ClassVar[int] = 4
  - kind: PlanQuestionKind, required
  - subject: str, required, stripped, non-empty: the requirement ID, or the changed paths joined with ", "
  - finding: str, required, stripped, non-empty: one sentence
  - options: List[PlanQuestionAnswer], required: OPTIONS_MIN to OPTIONS_MAX distinct answers (members or their values) that hold KEEP and OTHER, the recommended one first
  - task_ids: List[str], default []: distinct non-empty strings, stripped; None gives []
  - target: Optional[str], default None: the path proposed for the edit; stripped, non-empty when given
  - @property recommended -> PlanQuestionAnswer: options[0]
  - @property key -> str: f"{kind.value} {subject}", such as "requirement REQ-T01-02"

Package hscaffold.model.module.ticket.plan.question.exception (file plan_question_exceptions.py, re-exported with a sorted __all__), each built with two texts (cause, action):
- SEInvalidPlanQuestionException(SEInvalidModelException), then its subclasses SEPlanQuestionInvalidFinding, SEPlanQuestionInvalidKind, SEPlanQuestionInvalidOptions, SEPlanQuestionInvalidSubject, SEPlanQuestionInvalidTarget, SEPlanQuestionInvalidTaskIds
- Each validator (validate_&lt;field>, mode="before") raises the exception of its field. An unknown key raises pydantic's ValidationError.

### <a id="k10"></a>K10: Implement the catalogue model: PlanQuestionCatalog and its exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K14](#k14), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/plan/catalog/__init__.py`
- `src/hscaffold/model/module/ticket/plan/catalog/catalog.py`
- `src/hscaffold/model/module/ticket/plan/catalog/exception/__init__.py`
- `src/hscaffold/model/module/ticket/plan/catalog/exception/plan_question_catalog_exceptions.py`

**Done when:** `uv run pytest tests/model/module/ticket/plan/catalog tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Write the model of the plan-questions section of app.yaml, with its exceptions, so that the tests of tests/model/module/ticket/plan/catalog/ pass. It holds the path patterns that say what is storage, a data model page, an image or chart and a Compose file, and the prefixes of the IDs that are requirements. Another task writes the section itself.

Specifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md) and the layout (docs/specs/03-technical/repository-layout.md).

Follow AGENT.md: a model imports only hscaffold.model and hscaffold.core.exception, never logs and has no @classmethod. The __init__.py of the folder stays empty.

Interface (the tests and the code meet on it): Module hscaffold.model.module.ticket.plan.catalog.catalog:
- class PlanQuestionCatalog(BaseModel), model_config: extra="forbid", frozen=True, validate_default=True, kebab-case aliases, validate_by_alias=True, validate_by_name=True, serialize_by_alias=True (as PlanTask)
  - compose: List[str], required: the patterns of a Compose file
  - data_model: List[str], required (key data-model): the patterns of a data model page
  - image: List[str], required: the patterns of an image or a chart
  - requirements: List[str], required: the prefixes of the specification IDs that are requirements, as "REQ"
  - storage: List[str], required: the patterns of a migration or a storage model
  - Every field is a non-empty list of distinct non-empty strings, stripped, in the order given. None is refused.
  - compose, data_model, image and storage share one validator, validate_patterns. requirements has validate_requirements, which also refuses an item that is not only the letters A to Z in capitals.

Package hscaffold.model.module.ticket.plan.catalog.exception (file plan_question_catalog_exceptions.py, re-exported with a sorted __all__), each built with two texts (cause, action):
- SEInvalidPlanQuestionCatalogException(SEInvalidModelException), then its subclasses SEPlanQuestionCatalogInvalidPatterns and SEPlanQuestionCatalogInvalidRequirements

### <a id="k11"></a>K11: Implement TaskGraph.uncovered and say what covers holds

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K14](#k14), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/graph/graph.py`
- `src/hscaffold/model/engine/orchestrator/run/graph/task/task.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run tests/model/engine/orchestrator/run/graph tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass, with no existing test changed.

**Brief:**

Add the public method uncovered to TaskGraph, so that the tests of tests/engine/orchestrator/run/graph/test_coverage.py pass.

Specifications: E-F5-02, field covers (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), REQ-T06-01 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md) and D47: the seven checks of validate() and their order do not change (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

PlanTask.covers exists already, optional, so in task.py change only its wording: its line under Attributes and its Field description say "The requirements of the ticket the task meets" in place of the acceptance criteria. Change no behaviour of the model, and no existing test.

The method logs at DEBUG, as AGENT.md asks, and goes under the Public banner.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.graph.graph, class TaskGraph (it exists, and its constructor TaskGraph(tasks: List[PlanTask], agent_roles: Dict[str, AgentRole], logger: Optional[Logger] = None), validate() and waves() do not change). One new public method:
- def uncovered(self, requirements: List[str]) -> List[str]: the given requirement IDs that no task lists in covers, once each, in the order given. The comparison is exact. It does not validate the graph, raises nothing and refuses nothing.

Module hscaffold.model.engine.orchestrator.run.graph.task.task, class PlanTask: the field covers: List[str] exists already (default [], None gives []). Its type, its default and its validator do not change. Only its description and docstring now say that it holds the requirements of the ticket that the task meets.

### <a id="k12"></a>K12: Add the plan-questions section to app.yaml and ask the planner for covers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04), [K08](#k08) | [K14](#k14), [K20](#k20), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/app.yaml`
- `src/hscaffold/conf/templates/ticket/planner.md`

**Done when:** `uv run python -c "from hscaffold.core.config.app.file import AppConfigFile; print(sorted(AppConfigFile().section('plan-questions')))"` prints ['compose', 'data-model', 'image', 'requirements', 'storage'], and `uv run pytest tests/core/config/app tests/module/ticket/plan/planning tests/convention -n 2` passes.

**Brief:**

Add the data of the plan questions, and the rule that makes the planner fill covers. No Python file changes.

Specifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md), E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) and UC-F5-02, step 5 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md).

1. In app.yaml, add one top-level section plan-questions after proposal-markers, with a one-line comment that says what it is for (PlanQuestionDetection). Change no other section. Each pattern is matched with fnmatchcase against "/" + the path in lower case, where * also matches /. The section holds exactly these keys:
   - requirements: BR, NFR, REQ, UC
   - storage: '*.sql', '*.prisma', '*/migrations/*', '*/migration/*', '*/alembic/*', '*/models/*', '*/model/*', '*/models.py', '*/model.py'
   - data-model: '*/docs/specs/*/data/e-*.md', '*/docs/technical/data/*.md'
   - image: '*/dockerfile', '*/dockerfile.*', '*.dockerfile', '*/containerfile', '*/chart.yaml', '*/charts/*', '*/helm/*'
   - compose: '*/compose.yaml', '*/compose.yml', '*/compose.*.yaml', '*/compose.*.yml', '*/docker-compose.yaml', '*/docker-compose.yml'
2. In planner.md, add to the list under "Rules:", after the rule about briefs, exactly: "- List in `covers` the IDs of the requirements of the ticket page that the task meets, so that each one is covered by a task." Change nothing else. Do not write the word "cycle" there: an existing test checks that it is absent.

### <a id="k13"></a>K13: Implement PlanTaskPrompt: the person describes a task to add

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K06](#k06) | [K14](#k14), [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/question/__init__.py`
- `src/hscaffold/module/ticket/plan/question/task/__init__.py`
- `src/hscaffold/module/ticket/plan/question/task/task.py`

**Done when:** `uv run pytest tests/module/ticket/plan/question/task tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Write the class that asks the person for each field of a task to add to the plan, so that the tests of tests/module/ticket/plan/question/task/ pass. It is how the option "add a task" is applied: the engine invents no title, brief or file.

Specifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Follow AGENT.md: a Google docstring on every method, lazy logs with no typed value, the logger as the last argument. Both __init__.py files stay empty. The fixture terminal comes from tests/module/ticket/plan/question/conftest.py: if that file is missing in your worktree, report it in blocked_by and do not write it.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.question.task.task:
- class PlanTaskPrompt
  - ANSWER_FROM: ClassVar[str] = "a terminal"
  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
  - def draft(self, tasks: List[PlanTask], requirement: str) -> PlanTask: asks, in this order, with TextPrompt but for the agent: "Title of the task"; "Agent" (a ChoicePrompt of sorted(PlanArrangement.AGENT_ROLES)); "Tasks it depends on, separated by commas" (default "", so an empty line gives none); "Files it owns, separated by commas"; "What the task does"; "How it is accepted". It returns PlanTask(id, title, agent, depends_on, files, brief, done_when, covers=[requirement]), with the id "K" and the highest number of tasks plus one on two digits at least. It writes nothing and changes none of the tasks.
  - Raises: SEInvalidPlanTaskException (its field subclasses, as SEPlanTaskInvalidDependsOn) when PlanTask refuses a value, SETerminalNonInteractiveError when the input ends before the last answer. Both are raised by the model and the prompts and go through unchanged.
  - What the person types is never logged.

Existing classes used:
- hscaffold.model.engine.orchestrator.run.graph.task.task.PlanTask and its exceptions in hscaffold.model.engine.orchestrator.run.graph.task.exception
- hscaffold.module.ticket.plan.arrangement.arrangement.PlanArrangement.AGENT_ROLES
- hscaffold.core.terminal.prompt.text.TextPrompt(console, question, answer_from, default=None), hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt(console, question, answer_from, choices)
- hscaffold.core.terminal.exception.SETerminalNonInteractiveError

Test fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.

### <a id="k14"></a>K14: Implement PlanQuestionDetection: which questions a plan raises

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | [K16](#k16), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/question/detection/__init__.py`
- `src/hscaffold/module/ticket/plan/question/detection/detection.py`

**Done when:** `uv run pytest tests/module/ticket/plan/question/detection tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Write the class that turns a ticket page and the tasks of its plan into plan questions, so that the tests of tests/module/ticket/plan/question/detection/ pass. It only reads, and it refuses nothing.

Specifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), BR-F4-12 and its exception (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md), E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Find the IDs with TicketCheck.cited of hscaffold.module.ticket.opening.check.check, built on root / docs / specs (TicketFlow.SPECS_FOLDER), and never write its pattern again. The patterns come from the section plan-questions of app.yaml, through AppConfigFile.section: hard-code none. The code must run on Python 3.11, so use fnmatch and not PurePath.full_match. The __init__.py stays empty. Follow AGENT.md for docstrings and logs.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.question.detection.detection:
- class PlanQuestionDetection
  - SECTION: ClassVar[str] = "plan-questions", the section of app.yaml
  - DOCS_FOLDER: ClassVar[str] = "docs", where the existing data model pages are looked for
  - LEFT_OUT: ClassVar[Tuple[str, ...]] = ("## Out of scope", "## Assumptions"), the sections of TICKET.md that state no requirement
  - OPTIONS: ClassVar[Dict[PlanQuestionKind, List[PlanQuestionAnswer]]]: REQUIREMENT gives [ADD_TASK, ADD_COVERS, KEEP, OTHER]; DATA_MODEL and COMPOSE_FILE give [CHANGE_FILE, KEEP, OTHER]
  - FINDINGS: ClassVar[Dict[PlanQuestionKind, str]]:
    REQUIREMENT: "No task covers {subject}."
    DATA_MODEL: "{tasks} changes storage ({subject}) and no task changes the data model page."
    COMPOSE_FILE: "{tasks} changes an image or a chart ({subject}) and no task changes the Compose file."
    {tasks} is the task IDs joined with ", ".
  - def __init__(self, root: Path, catalog: Optional[PlanQuestionCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None: with no catalog, it is read with read_catalog()
  - def read_catalog(self) -> PlanQuestionCatalog: the section SECTION of app.yaml, validated
  - def matches(self, path: str, patterns: List[str]) -> bool: fnmatchcase of "/" + the path, with / for every backslash and in lower case, against any pattern (* also matches /)
  - def requirements(self, ticket: str) -> List[str]: the IDs that TicketCheck.cited finds in the text of TICKET.md without its LEFT_OUT sections (each from its heading to the next "## " heading), kept when the part before the first "-" is in catalog.requirements, in order of first citation
  - def questions(self, ticket: str, tasks: List[PlanTask]) -> List[PlanQuestion]: one REQUIREMENT question per ID of TaskGraph(tasks, PlanArrangement.AGENT_ROLES).uncovered(requirements), then at most one DATA_MODEL question, then at most one COMPOSE_FILE question. It refuses nothing.
- Rules: a task changes storage, an image or a chart only when its agent has the role AgentRole.CODE and one of its files matches. The data model page or the Compose file counts in the files of any task. subject is the requirement ID, or the matching paths sorted and joined with ", ". task_ids are the tasks that own them, in plan order, and [] for a requirement. DATA_MODEL is asked only when at least one Markdown file below root/docs matches catalog.data_model. target is, for DATA_MODEL, the only such existing page, for COMPOSE_FILE the only file directly in root that matches catalog.compose, as a path relative to root written with /, and None when there are none or several; it is None for a requirement.

Used models:
- hscaffold.model.module.ticket.plan.question.enums: PlanQuestionAnswer (ADD_COVERS "add-covers", ADD_TASK "add-task", CHANGE_FILE "change-file", KEEP "keep", OTHER "other"); PlanQuestionKind (COMPOSE_FILE "compose-file", DATA_MODEL "data-model", REQUIREMENT "requirement")
- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject: str, finding: str, options: List[PlanQuestionAnswer], task_ids: List[str] = [], target: Optional[str] = None), with the properties recommended and key (f"{kind.value} {subject}")
- hscaffold.model.module.ticket.plan.catalog.catalog.PlanQuestionCatalog(compose, data_model, image, requirements, storage), each a List[str]

### <a id="k15"></a>K15: Implement PlanQuestionView: a question, or one warning line

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K09](#k09), [K13](#k13) | [K16](#k16), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/question/view/__init__.py`
- `src/hscaffold/module/ticket/plan/question/view/view.py`

**Done when:** `uv run pytest tests/module/ticket/plan/question/view tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Write the view that prints one plan question, in a terminal as a question with its options and without one as a single warning line, so that the tests of tests/module/ticket/plan/question/view/ pass.

Specifications: D47, section "What a question looks like" (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) and BR-F11-04 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md).

It subclasses TerminalView of hscaffold.core.terminal.output.view.view and prints only through the console. The display and display_warning methods of src/hscaffold/engine/managed/generation/scan/scan.py are the example. The __init__.py stays empty. The fixture terminal is in tests/module/ticket/plan/question/conftest.py. Do not change it.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.question.view.view:
- class PlanQuestionView(TerminalView[PlanQuestion])
  - LABELS: ClassVar[Dict[PlanQuestionKind, Dict[PlanQuestionAnswer, str]]]:
    REQUIREMENT: ADD_TASK "Add a task that covers it", ADD_COVERS "Add it to the covers of a task", KEEP "Leave it out, with a reason", OTHER "Another answer (type it)"
    DATA_MODEL: CHANGE_FILE "Change the data model page in this plan", KEEP "Keep the plan as it is, and say why", OTHER "Another answer (type it)"
    COMPOSE_FILE: CHANGE_FILE "Change the one Compose file in this plan", KEEP "Keep the plan as it is, and say why", OTHER "Another answer (type it)"
  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
  - def display(self, question: PlanQuestion) -> None: prints with console.text "Clarification (plan): {finding}", then one line per option, "  {number}. (Recommended) {label}" for number 1 and "  {number}. {label}" for the others
  - def display_warning(self, question: PlanQuestion) -> None: prints one console.line(LineKind.WARNING, "clarification (plan) {finding} Options: {label} (recommended), {label}, {label}.")

Used models:
- hscaffold.model.module.ticket.plan.question.enums: PlanQuestionAnswer (ADD_COVERS "add-covers", ADD_TASK "add-task", CHANGE_FILE "change-file", KEEP "keep", OTHER "other"); PlanQuestionKind (COMPOSE_FILE "compose-file", DATA_MODEL "data-model", REQUIREMENT "requirement")
- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject: str, finding: str, options: List[PlanQuestionAnswer], task_ids: List[str] = [], target: Optional[str] = None)

Test fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines, each ended by a line break, whose output is the StringIO, with both streams' isatty patched to True, the environment {"TERM": "xterm-256color", "COLUMNS": "400", "NO_COLOR": "1"} and ModeProbe(non_interactive=not interactive).

### <a id="k18"></a>K18: README and graph of engine/orchestrator: the uncovered requirements

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/README.md`
- `src/hscaffold/engine/orchestrator/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` prints nothing.

**Brief:**

Update the README of src/hscaffold/engine/orchestrator for the new method TaskGraph.uncovered (run/graph/graph.py), with the readme skill (.claude/skills/readme/) and rule TKT-29 (docs/harness/rules/tkt-29.md).

Where the README explains TaskGraph, say that uncovered gives the requirements of a ticket that no task lists in covers, that it validates and refuses nothing, and that the tickets module turns them into questions. Update the line of graph.py in the structure. Link E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) and BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md). Read the code before you write and state only what it does.

Then redraw the graph: `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/engine/orchestrator`.

### <a id="k19"></a>K19: README and graph of model/module/ticket: the question and its catalogue

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K09](#k09), [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/README.md`
- `src/hscaffold/model/module/ticket/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` prints nothing.

**Brief:**

Update the README of src/hscaffold/model/module/ticket for the two new models, with the readme skill (.claude/skills/readme/) and rule TKT-29 (docs/harness/rules/tkt-29.md).

Add PlanQuestion with its enums (plan/question/) and PlanQuestionCatalog (plan/catalog/) to the table of models, the fields, the exceptions and the structure: what each holds, its rules, and that the recommended option is always the first. Link BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) and BR-F11-04 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md). Keep what other tickets wrote there. Read the code before you write and state only what it does.

Then redraw the graph: `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/ticket`.

### <a id="k20"></a>K20: README and graph of conf: the plan-questions section

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/README.md`
- `src/hscaffold/conf/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` prints nothing.

**Brief:**

Update the README of src/hscaffold/conf for the new section plan-questions of app.yaml, with the readme skill (.claude/skills/readme/) and rule TKT-29 (docs/harness/rules/tkt-29.md).

Add one row to the table of sections: the section holds the path patterns that say what is storage, a data model page, an image or chart and a Compose file, and the prefixes of the IDs that are requirements. It is read by src/hscaffold/module/ticket/plan/question/detection/detection.py (PlanQuestionDetection), which another task of this ticket writes at that path. Say that a pattern is matched against the path in lower case after a first /, and that * also matches /. Link BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md). If the README describes the planner's prompt, say that it now asks for covers.

Then redraw the graph, or keep the README's "No code graph" line if it has one: `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/conf`.

### <a id="k16"></a>K16: Implement PlanQuestionReview: warn, ask, and apply only what the person confirms

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K13](#k13), [K14](#k14), [K15](#k15) | [K17](#k17), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/question/review/__init__.py`
- `src/hscaffold/module/ticket/plan/question/review/review.py`

**Done when:** `uv run pytest tests/module/ticket/plan/question/review tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.

**Brief:**

Write the flow that shows the plan questions, asks them one at a time when there is a terminal, and applies an answer only once the person confirms it, so that the tests of tests/module/ticket/plan/question/review/ pass.

Specifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), BR-F5-01 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), UC-F5-03 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md) and BR-F11-04 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md).

Write the plan only with TicketPlanFile.write and the events only with TicketProgressFile.add_event. Branch on the answer with match/case, one small private helper per answer. Tasks are frozen: change one with model_copy(update=...). Do not add a covers entry or a file the task already lists. Follow AGENT.md for docstrings and logs, and never log what the person typed. The __init__.py stays empty.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.question.review.review:
- class PlanQuestionReview
  - TICKET_FILE: ClassVar[str] = "TICKET.md"
  - ANSWER_FROM: ClassVar[str] = "a terminal"
  - QUESTION: ClassVar[str] = "Your answer"
  - CONFIRM: ClassVar[str] = "Apply this answer?"
  - UNCHANGED: ClassVar[str] = "The plan is unchanged."
  - APPLIED_EVENT: ClassVar[str] = "Plan question applied: {key}: {edit}"
  - KEPT_EVENT: ClassVar[str] = "Plan question kept: {key}: {reason}"
  - def __init__(self, root: Path, folder: Path, console: Optional[TerminalConsole] = None, detection: Optional[PlanQuestionDetection] = None, logger: Optional[Logger] = None) -> None: folder is the ticket's folder, which holds TICKET.md and PLAN.md
  - def questions(self) -> List[PlanQuestion]: the questions of detection.questions(text of TICKET.md, TicketPlanFile(folder).tasks()), without those whose key has a KEPT_EVENT in TicketProgressFile(folder).events()
  - def review(self, title: str) -> bool: True only when PLAN.md was written again. title is the title of the ticket, given to TicketPlanFile.write
- Behaviour of review:
  1. No question: nothing is printed, False.
  2. No terminal (console.probe.is_interactive() is False) or an approved plan: PlanQuestionView.display_warning for each question, nothing read or written, False.
  3. Else, one question at a time, in order, skipping one whose key is no longer in questions(): PlanQuestionView.display, then ChoicePrompt(console, QUESTION, ANSWER_FROM, the values of its options).
     - add-covers: ChoicePrompt "Task that covers it" among the IDs of the plan. Edit text "{task} covers {subject}."
     - add-task: PlanTaskPrompt(console).draft(tasks, subject). Edit text "{task} is added and covers {subject}."
     - change-file: the task is the only one of question.task_ids, or a ChoicePrompt "Task that changes it" among them; then TextPrompt "File to change" with question.target as default. Edit text "{task} also changes {path}.", the path written with /
     - keep: TextPrompt "Reason". Edit text "The plan is kept as it is, and the reason goes to PROGRESS.md."
     - other: TextPrompt QUESTION, then console.line(LineKind.INFORMATION, UNCHANGED), and nothing is written
  4. A changed task list goes through PlanArrangement().arrange. SEGraphError or SEInvalidPlanTaskException is caught: console.line(LineKind.WARNING, "The answer cannot be applied: {error.cause} {UNCHANGED}") and the next question follows.
  5. The edit text and each move are printed with console.text, then ConfirmPrompt(console, CONFIRM, ANSWER_FROM, default=False). Only ConfirmAnswer.YES writes: the plan with TicketPlanFile.write, so that its status is the awaiting one, then APPLIED_EVENT; or KEPT_EVENT alone for keep. Any other answer prints UNCHANGED.
  6. SETerminalNonInteractiveError is caught: the question being asked and those left are printed with display_warning, and review returns whether the plan was already written.
- It raises nothing of its own, never writes the approval line and never logs what the person typed.

Used classes:
- hscaffold.module.ticket.plan.question.detection.detection.PlanQuestionDetection(root: Path, catalog: Optional[PlanQuestionCatalog] = None, app_config=None, logger=None), with questions(ticket: str, tasks: List[PlanTask]) -> List[PlanQuestion]. Options: requirement [add-task, add-covers, keep, other]; data-model and compose-file [change-file, keep, other]
- hscaffold.module.ticket.plan.question.view.view.PlanQuestionView(console), with display(question) ("Clarification (plan): {finding}" then the numbered options) and display_warning(question) (one warning line that starts with "clarification (plan) {finding}")
- hscaffold.module.ticket.plan.question.task.task.PlanTaskPrompt(console), with draft(tasks: List[PlanTask], requirement: str) -> PlanTask, which asks in order: title, agent, dependencies, files, what it does, how it is accepted
- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject, finding, options, task_ids=[], target=None), key = f"{kind.value} {subject}"; enums PlanQuestionAnswer and PlanQuestionKind in hscaffold.model.module.ticket.plan.question.enums
- hscaffold.model.module.ticket.plan.catalog.catalog.PlanQuestionCatalog(compose, data_model, image, requirements, storage), each a List[str]; patterns are matched with fnmatchcase against "/" + the path in lower case
- Existing: TicketPlanFile, TicketProgressFile, PlanArrangement

Test fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.

### <a id="k17"></a>K17: Show the questions beside the plan view in TicketPlanning

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K08](#k08), [K12](#k12), [K16](#k16) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/planning.py`

**Done when:** `uv run pytest tests/module/ticket tests/command/ticket tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass, with no existing test changed.

**Brief:**

Call PlanQuestionReview after the plan view in the flow of `hscaffold ticket plan`, so that the tests of tests/module/ticket/plan/question/test_planning.py pass and every existing test passes unchanged.

Specifications: UC-F5-02, steps 7 and 8 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), S-F5-02 (docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Add the private helper _present among the sync helpers and call it in the two places where plan() calls _show. Update the Notes of the class: the questions come after the view, never refuse and never change the exit code. Change nothing else: not the retry of the planner, not the messages, not TicketPlanFile, the gate or the command.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.planning, class TicketPlanning(TicketFlow). Its constructor, its class variables and async def plan(self, ticket_id: str) -> ExitCode do not change, nor does any exit code or exception. One new private helper:
- def _present(self, row: RoadmapTicketRow, folder: Path, plan: TicketPlanFile) -> None: calls _show(row, folder, plan), then PlanQuestionReview(self.root, folder, self.console).review(row.title), and calls _show again when that returns True. plan() calls _present in the two places where it called _show: for a plan already awaiting approval, and after the plan and its progress are written.

Used class, hscaffold.module.ticket.plan.question.review.review.PlanQuestionReview(root: Path, folder: Path, console: Optional[TerminalConsole] = None, detection=None, logger=None), with review(title: str) -> bool, True only when PLAN.md was written again. With no terminal it prints one warning line per question, which holds "clarification (plan) {finding}". With a terminal it asks one question at a time: the answer is the value of an option (add-task, add-covers, change-file, keep, other), add-covers then asks for a task ID, keep asks for a reason, and "Apply this answer?" is confirmed with yes. Findings: "No task covers {ID}.", "{tasks} changes storage ({paths}) and no task changes the data model page.", "{tasks} changes an image or a chart ({paths}) and no task changes the Compose file."

Prompt of the planner, src/hscaffold/conf/templates/ticket/planner.md, holds one new rule: "- List in `covers` the IDs of the requirements of the ticket page that the task meets, so that each one is covered by a task."

Test fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.

### <a id="k21"></a>K21: README and graph of module/ticket: the plan questions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/module/ticket/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.

**Brief:**

Update the README of src/hscaffold/module/ticket for the plan questions, with the readme skill (.claude/skills/readme/) and rule TKT-29 (docs/harness/rules/tkt-29.md).

- Status note: the questions a plan raises are built. Remove them from what comes next.
- Overview table and business logic: a plan that seems to miss something is asked about, never refused, and the exit code does not change.
- Planning a ticket: a step after the view. Say how the requirements of the ticket are found, what counts as a change of storage or of an image or chart, when the data model question is not asked, what each answer does, that nothing is written without a confirmation that defaults to No, that the plan stays awaiting approval, that a kept question is recorded in PROGRESS.md and not raised again, and that without a terminal each question is a warning. Add the step to the Mermaid diagram.
- Structure, files each class owns, public methods and configuration: plan/question/ with detection, view, task and review, and the section plan-questions of app.yaml.

Link BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) and UC-F5-03 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md). Keep what other tickets wrote there. Read the code before you write and state only what it does.

Then redraw the graph: `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/ticket`.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the question model: PlanQuestion, PlanQuestionKind and PlanQuestionAnswer",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/ticket/plan/question/test_enums.py",
      "tests/model/module/ticket/plan/question/test_question.py"
    ],
    "brief": "Write the tests of the model of one plan question, before the code exists, against the pinned interface only.\n\nSpecifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and BR-F11-04 for the shape of a question (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md). Follow AGENT.md, sections Tests and Pydantic models. Use tests/model/engine/orchestrator/run/graph/task/test_task.py as the example of style.\n\n- test_enums.py: one class TestEnums, which pins the values of both enums.\n- test_question.py: one class TestPlanQuestion with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys and test_round_trip. Add: the recommended option is the first one, the key is the kind and the subject, the model is frozen, the dump writes kebab-case keys (task-ids), and every field exception derives from SEInvalidPlanQuestionException and SEInvalidModelException.\n\nAssert the specific exception of each bad value.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.ticket.plan.question.enums (StrEnum, @unique, sorted by name):\n- class PlanQuestionAnswer(StrEnum): ADD_COVERS = \"add-covers\"; ADD_TASK = \"add-task\"; CHANGE_FILE = \"change-file\"; KEEP = \"keep\"; OTHER = \"other\"\n- class PlanQuestionKind(StrEnum): COMPOSE_FILE = \"compose-file\"; DATA_MODEL = \"data-model\"; REQUIREMENT = \"requirement\"\n\nModule hscaffold.model.module.ticket.plan.question.question:\n- class PlanQuestion(BaseModel), model_config: extra=\"forbid\", frozen=True, validate_default=True, kebab-case aliases, validate_by_alias=True, validate_by_name=True, serialize_by_alias=True (as PlanTask)\n  - OPTIONS_MIN: ClassVar[int] = 2; OPTIONS_MAX: ClassVar[int] = 4\n  - kind: PlanQuestionKind, required\n  - subject: str, required, stripped, non-empty: the requirement ID, or the changed paths joined with \", \"\n  - finding: str, required, stripped, non-empty: one sentence\n  - options: List[PlanQuestionAnswer], required: OPTIONS_MIN to OPTIONS_MAX distinct answers (members or their values) that hold KEEP and OTHER, the recommended one first\n  - task_ids: List[str], default []: distinct non-empty strings, stripped; None gives []\n  - target: Optional[str], default None: the path proposed for the edit; stripped, non-empty when given\n  - @property recommended -> PlanQuestionAnswer: options[0]\n  - @property key -> str: f\"{kind.value} {subject}\", such as \"requirement REQ-T01-02\"\n\nPackage hscaffold.model.module.ticket.plan.question.exception (file plan_question_exceptions.py, re-exported with a sorted __all__), each built with two texts (cause, action):\n- SEInvalidPlanQuestionException(SEInvalidModelException), then its subclasses SEPlanQuestionInvalidFinding, SEPlanQuestionInvalidKind, SEPlanQuestionInvalidOptions, SEPlanQuestionInvalidSubject, SEPlanQuestionInvalidTarget, SEPlanQuestionInvalidTaskIds\n- Each validator (validate_<field>, mode=\"before\") raises the exception of its field. An unknown key raises pydantic's ValidationError.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/model/module/ticket/plan/question` fails only on the import of hscaffold.model.module.ticket.plan.question, and `uv run ruff check tests/model/module/ticket/plan/question` passes.",
    "interface": "Module hscaffold.model.module.ticket.plan.question.enums (StrEnum, @unique, sorted by name):\n- class PlanQuestionAnswer(StrEnum): ADD_COVERS = \"add-covers\"; ADD_TASK = \"add-task\"; CHANGE_FILE = \"change-file\"; KEEP = \"keep\"; OTHER = \"other\"\n- class PlanQuestionKind(StrEnum): COMPOSE_FILE = \"compose-file\"; DATA_MODEL = \"data-model\"; REQUIREMENT = \"requirement\"\n\nModule hscaffold.model.module.ticket.plan.question.question:\n- class PlanQuestion(BaseModel), model_config: extra=\"forbid\", frozen=True, validate_default=True, kebab-case aliases, validate_by_alias=True, validate_by_name=True, serialize_by_alias=True (as PlanTask)\n  - OPTIONS_MIN: ClassVar[int] = 2; OPTIONS_MAX: ClassVar[int] = 4\n  - kind: PlanQuestionKind, required\n  - subject: str, required, stripped, non-empty: the requirement ID, or the changed paths joined with \", \"\n  - finding: str, required, stripped, non-empty: one sentence\n  - options: List[PlanQuestionAnswer], required: OPTIONS_MIN to OPTIONS_MAX distinct answers (members or their values) that hold KEEP and OTHER, the recommended one first\n  - task_ids: List[str], default []: distinct non-empty strings, stripped; None gives []\n  - target: Optional[str], default None: the path proposed for the edit; stripped, non-empty when given\n  - @property recommended -> PlanQuestionAnswer: options[0]\n  - @property key -> str: f\"{kind.value} {subject}\", such as \"requirement REQ-T01-02\"\n\nPackage hscaffold.model.module.ticket.plan.question.exception (file plan_question_exceptions.py, re-exported with a sorted __all__), each built with two texts (cause, action):\n- SEInvalidPlanQuestionException(SEInvalidModelException), then its subclasses SEPlanQuestionInvalidFinding, SEPlanQuestionInvalidKind, SEPlanQuestionInvalidOptions, SEPlanQuestionInvalidSubject, SEPlanQuestionInvalidTarget, SEPlanQuestionInvalidTaskIds\n- Each validator (validate_<field>, mode=\"before\") raises the exception of its field. An unknown key raises pydantic's ValidationError.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the catalogue model: PlanQuestionCatalog",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/ticket/plan/catalog/test_catalog.py"
    ],
    "brief": "Write the tests of the model that holds the path patterns and the requirement prefixes of the plan questions, before the code exists, against the pinned interface only.\n\nSpecifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) and BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md). Follow AGENT.md, sections Tests and Pydantic models. Use tests/model/engine/orchestrator/run/graph/task/test_task.py as the example of style.\n\nOne class TestPlanQuestionCatalog with the six tests test_defaults (every field is required, so assert is_required), test_full_valid_construction, test_none_becomes_the_default (no field has a default, so None is refused with the exception of the field), test_rejects_bad_values, test_rejects_unknown_keys and test_round_trip. Add: the model is frozen, the key data-model is read and written in kebab-case, and every exception derives from SEInvalidPlanQuestionCatalogException. Do not read app.yaml here.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.ticket.plan.catalog.catalog:\n- class PlanQuestionCatalog(BaseModel), model_config: extra=\"forbid\", frozen=True, validate_default=True, kebab-case aliases, validate_by_alias=True, validate_by_name=True, serialize_by_alias=True (as PlanTask)\n  - compose: List[str], required: the patterns of a Compose file\n  - data_model: List[str], required (key data-model): the patterns of a data model page\n  - image: List[str], required: the patterns of an image or a chart\n  - requirements: List[str], required: the prefixes of the specification IDs that are requirements, as \"REQ\"\n  - storage: List[str], required: the patterns of a migration or a storage model\n  - Every field is a non-empty list of distinct non-empty strings, stripped, in the order given. None is refused.\n  - compose, data_model, image and storage share one validator, validate_patterns. requirements has validate_requirements, which also refuses an item that is not only the letters A to Z in capitals.\n\nPackage hscaffold.model.module.ticket.plan.catalog.exception (file plan_question_catalog_exceptions.py, re-exported with a sorted __all__), each built with two texts (cause, action):\n- SEInvalidPlanQuestionCatalogException(SEInvalidModelException), then its subclasses SEPlanQuestionCatalogInvalidPatterns and SEPlanQuestionCatalogInvalidRequirements",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/model/module/ticket/plan/catalog` fails only on the import of hscaffold.model.module.ticket.plan.catalog, and `uv run ruff check tests/model/module/ticket/plan/catalog` passes.",
    "interface": "Module hscaffold.model.module.ticket.plan.catalog.catalog:\n- class PlanQuestionCatalog(BaseModel), model_config: extra=\"forbid\", frozen=True, validate_default=True, kebab-case aliases, validate_by_alias=True, validate_by_name=True, serialize_by_alias=True (as PlanTask)\n  - compose: List[str], required: the patterns of a Compose file\n  - data_model: List[str], required (key data-model): the patterns of a data model page\n  - image: List[str], required: the patterns of an image or a chart\n  - requirements: List[str], required: the prefixes of the specification IDs that are requirements, as \"REQ\"\n  - storage: List[str], required: the patterns of a migration or a storage model\n  - Every field is a non-empty list of distinct non-empty strings, stripped, in the order given. None is refused.\n  - compose, data_model, image and storage share one validator, validate_patterns. requirements has validate_requirements, which also refuses an item that is not only the letters A to Z in capitals.\n\nPackage hscaffold.model.module.ticket.plan.catalog.exception (file plan_question_catalog_exceptions.py, re-exported with a sorted __all__), each built with two texts (cause, action):\n- SEInvalidPlanQuestionCatalogException(SEInvalidModelException), then its subclasses SEPlanQuestionCatalogInvalidPatterns and SEPlanQuestionCatalogInvalidRequirements",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of TaskGraph.uncovered: the requirements no task covers",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/graph/test_coverage.py"
    ],
    "brief": "Write the tests of the new method TaskGraph.uncovered, before it exists, in one class TestTaskGraphCoverage.\n\nSpecifications: E-F5-02, field covers (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) and REQ-T06-01 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md).\n\nUse AGENT_ROLES and a_task of tests/engine/orchestrator/run/graph/helpers.py without changing that file. a_task has no covers argument, so give it with task.model_copy(update={\"covers\": [...]}).\n\nCases: a requirement listed by one task is covered; one listed by no task is returned; the order given is kept and a repeated ID is returned once; with no covers on any task, every requirement is returned, and validate() and waves() still accept the plan (acceptance criterion 3 of the ticket); no requirement gives an empty list; a plan whose every requirement is covered gives an empty list; an invalid graph (a cycle) still answers, since uncovered does not validate.\n\nThis folder then holds five Python files, the limit: add no other file to it.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.graph.graph, class TaskGraph (it exists, and its constructor TaskGraph(tasks: List[PlanTask], agent_roles: Dict[str, AgentRole], logger: Optional[Logger] = None), validate() and waves() do not change). One new public method:\n- def uncovered(self, requirements: List[str]) -> List[str]: the given requirement IDs that no task lists in covers, once each, in the order given. The comparison is exact. It does not validate the graph, raises nothing and refuses nothing.\n\nModule hscaffold.model.engine.orchestrator.run.graph.task.task, class PlanTask: the field covers: List[str] exists already (default [], None gives []). Its type, its default and its validator do not change. Only its description and docstring now say that it holds the requirements of the ticket that the task meets.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/engine/orchestrator/run/graph/test_coverage.py` collects every test with no error, and the tests fail only because TaskGraph has no attribute uncovered.",
    "interface": "Module hscaffold.engine.orchestrator.run.graph.graph, class TaskGraph (it exists, and its constructor TaskGraph(tasks: List[PlanTask], agent_roles: Dict[str, AgentRole], logger: Optional[Logger] = None), validate() and waves() do not change). One new public method:\n- def uncovered(self, requirements: List[str]) -> List[str]: the given requirement IDs that no task lists in covers, once each, in the order given. The comparison is exact. It does not validate the graph, raises nothing and refuses nothing.\n\nModule hscaffold.model.engine.orchestrator.run.graph.task.task, class PlanTask: the field covers: List[str] exists already (default [], None gives []). Its type, its default and its validator do not change. Only its description and docstring now say that it holds the requirements of the ticket that the task meets.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of PlanQuestionDetection: which questions a plan raises",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/question/detection/test_catalog.py",
      "tests/module/ticket/plan/question/detection/test_detection.py"
    ],
    "brief": "Write the tests of the class that turns a ticket page and its tasks into plan questions, before the code exists, against the pinned interface only.\n\nSpecifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), BR-F4-12, whose exception says that a project with no data model page is not asked (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) and E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md).\n\nBuild tasks with a_task of tests/module/ticket/plan/helpers.py, without changing it, and covers with model_copy(update={\"covers\": [...]}). Write the project's files in tmp_path.\n\ntest_detection.py, class TestPlanQuestionDetection, with a PlanQuestionCatalog given to the constructor:\n- A plan with one uncovered requirement, a storage change with no data model page and an image change with no Compose file gives exactly three questions in the order requirement, data model, Compose file, each with its pinned options and the recommended one first (acceptance criterion 1).\n- A plan whose every requirement is covered, with neither change, gives no question (criterion 4).\n- One question per uncovered requirement.\n- An ID cited only under \"## Out of scope\" or \"## Assumptions\" is no requirement, nor is an ID whose prefix is not in the catalogue.\n- The data model page or the Compose file in the files of any other task ends its question.\n- With no data model page under docs/, the storage question is not asked.\n- A storage path owned only by a test-writer or a doc-writer raises nothing.\n- A path at the root of the project, with capitals (Dockerfile) or with backslashes matches.\n- A chart raises the Compose question as an image does.\n- target is the only existing page or file, and None when there are none or several.\n\ntest_catalog.py, class TestPlanQuestionCatalogSection: the shipped section of app.yaml loads as a PlanQuestionCatalog; its requirements are BR, NFR, REQ and UC; with the shipped catalogue, migrations/0001.sql and src/shop/models/order.py are storage, Dockerfile, charts/shop/Chart.yaml and infra/helm/values.yaml are an image or a chart, compose.yaml and docker-compose.yml are a Compose file, and docs/specs/02-functional/f01-shop/data/e-f1-01-order.md and docs/technical/data/data-model.md are data model pages.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.question.detection.detection:\n- class PlanQuestionDetection\n  - SECTION: ClassVar[str] = \"plan-questions\", the section of app.yaml\n  - DOCS_FOLDER: ClassVar[str] = \"docs\", where the existing data model pages are looked for\n  - LEFT_OUT: ClassVar[Tuple[str, ...]] = (\"## Out of scope\", \"## Assumptions\"), the sections of TICKET.md that state no requirement\n  - OPTIONS: ClassVar[Dict[PlanQuestionKind, List[PlanQuestionAnswer]]]: REQUIREMENT gives [ADD_TASK, ADD_COVERS, KEEP, OTHER]; DATA_MODEL and COMPOSE_FILE give [CHANGE_FILE, KEEP, OTHER]\n  - FINDINGS: ClassVar[Dict[PlanQuestionKind, str]]:\n    REQUIREMENT: \"No task covers {subject}.\"\n    DATA_MODEL: \"{tasks} changes storage ({subject}) and no task changes the data model page.\"\n    COMPOSE_FILE: \"{tasks} changes an image or a chart ({subject}) and no task changes the Compose file.\"\n    {tasks} is the task IDs joined with \", \".\n  - def __init__(self, root: Path, catalog: Optional[PlanQuestionCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None: with no catalog, it is read with read_catalog()\n  - def read_catalog(self) -> PlanQuestionCatalog: the section SECTION of app.yaml, validated\n  - def matches(self, path: str, patterns: List[str]) -> bool: fnmatchcase of \"/\" + the path, with / for every backslash and in lower case, against any pattern (* also matches /)\n  - def requirements(self, ticket: str) -> List[str]: the IDs that TicketCheck.cited finds in the text of TICKET.md without its LEFT_OUT sections (each from its heading to the next \"## \" heading), kept when the part before the first \"-\" is in catalog.requirements, in order of first citation\n  - def questions(self, ticket: str, tasks: List[PlanTask]) -> List[PlanQuestion]: one REQUIREMENT question per ID of TaskGraph(tasks, PlanArrangement.AGENT_ROLES).uncovered(requirements), then at most one DATA_MODEL question, then at most one COMPOSE_FILE question. It refuses nothing.\n- Rules: a task changes storage, an image or a chart only when its agent has the role AgentRole.CODE and one of its files matches. The data model page or the Compose file counts in the files of any task. subject is the requirement ID, or the matching paths sorted and joined with \", \". task_ids are the tasks that own them, in plan order, and [] for a requirement. DATA_MODEL is asked only when at least one Markdown file below root/docs matches catalog.data_model. target is, for DATA_MODEL, the only such existing page, for COMPOSE_FILE the only file directly in root that matches catalog.compose, as a path relative to root written with /, and None when there are none or several; it is None for a requirement.\n\nUsed models:\n- hscaffold.model.module.ticket.plan.question.enums: PlanQuestionAnswer (ADD_COVERS \"add-covers\", ADD_TASK \"add-task\", CHANGE_FILE \"change-file\", KEEP \"keep\", OTHER \"other\"); PlanQuestionKind (COMPOSE_FILE \"compose-file\", DATA_MODEL \"data-model\", REQUIREMENT \"requirement\")\n- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject: str, finding: str, options: List[PlanQuestionAnswer], task_ids: List[str] = [], target: Optional[str] = None), with the properties recommended and key (f\"{kind.value} {subject}\")\n- hscaffold.model.module.ticket.plan.catalog.catalog.PlanQuestionCatalog(compose, data_model, image, requirements, storage), each a List[str]",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/ticket/plan/question/detection` fails only on the imports of code not written yet that the interface names, and `uv run ruff check tests/module/ticket/plan/question/detection` passes.",
    "interface": "Module hscaffold.module.ticket.plan.question.detection.detection:\n- class PlanQuestionDetection\n  - SECTION: ClassVar[str] = \"plan-questions\", the section of app.yaml\n  - DOCS_FOLDER: ClassVar[str] = \"docs\", where the existing data model pages are looked for\n  - LEFT_OUT: ClassVar[Tuple[str, ...]] = (\"## Out of scope\", \"## Assumptions\"), the sections of TICKET.md that state no requirement\n  - OPTIONS: ClassVar[Dict[PlanQuestionKind, List[PlanQuestionAnswer]]]: REQUIREMENT gives [ADD_TASK, ADD_COVERS, KEEP, OTHER]; DATA_MODEL and COMPOSE_FILE give [CHANGE_FILE, KEEP, OTHER]\n  - FINDINGS: ClassVar[Dict[PlanQuestionKind, str]]:\n    REQUIREMENT: \"No task covers {subject}.\"\n    DATA_MODEL: \"{tasks} changes storage ({subject}) and no task changes the data model page.\"\n    COMPOSE_FILE: \"{tasks} changes an image or a chart ({subject}) and no task changes the Compose file.\"\n    {tasks} is the task IDs joined with \", \".\n  - def __init__(self, root: Path, catalog: Optional[PlanQuestionCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None: with no catalog, it is read with read_catalog()\n  - def read_catalog(self) -> PlanQuestionCatalog: the section SECTION of app.yaml, validated\n  - def matches(self, path: str, patterns: List[str]) -> bool: fnmatchcase of \"/\" + the path, with / for every backslash and in lower case, against any pattern (* also matches /)\n  - def requirements(self, ticket: str) -> List[str]: the IDs that TicketCheck.cited finds in the text of TICKET.md without its LEFT_OUT sections (each from its heading to the next \"## \" heading), kept when the part before the first \"-\" is in catalog.requirements, in order of first citation\n  - def questions(self, ticket: str, tasks: List[PlanTask]) -> List[PlanQuestion]: one REQUIREMENT question per ID of TaskGraph(tasks, PlanArrangement.AGENT_ROLES).uncovered(requirements), then at most one DATA_MODEL question, then at most one COMPOSE_FILE question. It refuses nothing.\n- Rules: a task changes storage, an image or a chart only when its agent has the role AgentRole.CODE and one of its files matches. The data model page or the Compose file counts in the files of any task. subject is the requirement ID, or the matching paths sorted and joined with \", \". task_ids are the tasks that own them, in plan order, and [] for a requirement. DATA_MODEL is asked only when at least one Markdown file below root/docs matches catalog.data_model. target is, for DATA_MODEL, the only such existing page, for COMPOSE_FILE the only file directly in root that matches catalog.compose, as a path relative to root written with /, and None when there are none or several; it is None for a requirement.\n\nUsed models:\n- hscaffold.model.module.ticket.plan.question.enums: PlanQuestionAnswer (ADD_COVERS \"add-covers\", ADD_TASK \"add-task\", CHANGE_FILE \"change-file\", KEEP \"keep\", OTHER \"other\"); PlanQuestionKind (COMPOSE_FILE \"compose-file\", DATA_MODEL \"data-model\", REQUIREMENT \"requirement\")\n- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject: str, finding: str, options: List[PlanQuestionAnswer], task_ids: List[str] = [], target: Optional[str] = None), with the properties recommended and key (f\"{kind.value} {subject}\")\n- hscaffold.model.module.ticket.plan.catalog.catalog.PlanQuestionCatalog(compose, data_model, image, requirements, storage), each a List[str]",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of PlanQuestionView, and the terminal fixture of the question tests",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/question/conftest.py",
      "tests/module/ticket/plan/question/view/test_view.py"
    ],
    "brief": "Write the tests of the view that prints one plan question, before the code exists, against the pinned interface only, and the fixture terminal that the other tests of this folder use.\n\nSpecifications: D47, section \"What a question looks like\" (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) and BR-F11-04 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md).\n\nconftest.py holds the fixture terminal, written as the one of tests/engine/managed/generation/scan/test_review.py but with COLUMNS at 400, so that no line wraps. Import nothing there that is not written yet, since it would break the collection of the whole folder.\n\ntest_view.py, class TestPlanQuestionView: for each kind, display prints the finding, then the options numbered in their order with (Recommended) on the first only; display_warning prints one warning line with the finding and the options, (recommended) after the first only; every answer of every kind's options has a label; the view is a TerminalView.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.question.view.view:\n- class PlanQuestionView(TerminalView[PlanQuestion])\n  - LABELS: ClassVar[Dict[PlanQuestionKind, Dict[PlanQuestionAnswer, str]]]:\n    REQUIREMENT: ADD_TASK \"Add a task that covers it\", ADD_COVERS \"Add it to the covers of a task\", KEEP \"Leave it out, with a reason\", OTHER \"Another answer (type it)\"\n    DATA_MODEL: CHANGE_FILE \"Change the data model page in this plan\", KEEP \"Keep the plan as it is, and say why\", OTHER \"Another answer (type it)\"\n    COMPOSE_FILE: CHANGE_FILE \"Change the one Compose file in this plan\", KEEP \"Keep the plan as it is, and say why\", OTHER \"Another answer (type it)\"\n  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - def display(self, question: PlanQuestion) -> None: prints with console.text \"Clarification (plan): {finding}\", then one line per option, \"  {number}. (Recommended) {label}\" for number 1 and \"  {number}. {label}\" for the others\n  - def display_warning(self, question: PlanQuestion) -> None: prints one console.line(LineKind.WARNING, \"clarification (plan) {finding} Options: {label} (recommended), {label}, {label}.\")\n\nUsed models:\n- hscaffold.model.module.ticket.plan.question.enums: PlanQuestionAnswer (ADD_COVERS \"add-covers\", ADD_TASK \"add-task\", CHANGE_FILE \"change-file\", KEEP \"keep\", OTHER \"other\"); PlanQuestionKind (COMPOSE_FILE \"compose-file\", DATA_MODEL \"data-model\", REQUIREMENT \"requirement\")\n- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject: str, finding: str, options: List[PlanQuestionAnswer], task_ids: List[str] = [], target: Optional[str] = None)\n\nTest fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines, each ended by a line break, whose output is the StringIO, with both streams' isatty patched to True, the environment {\"TERM\": \"xterm-256color\", \"COLUMNS\": \"400\", \"NO_COLOR\": \"1\"} and ModeProbe(non_interactive=not interactive).",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/ticket/plan/question/view` fails only on the imports of code not written yet that the interface names, and `uv run ruff check tests/module/ticket/plan/question/conftest.py tests/module/ticket/plan/question/view` passes.",
    "interface": "Module hscaffold.module.ticket.plan.question.view.view:\n- class PlanQuestionView(TerminalView[PlanQuestion])\n  - LABELS: ClassVar[Dict[PlanQuestionKind, Dict[PlanQuestionAnswer, str]]]:\n    REQUIREMENT: ADD_TASK \"Add a task that covers it\", ADD_COVERS \"Add it to the covers of a task\", KEEP \"Leave it out, with a reason\", OTHER \"Another answer (type it)\"\n    DATA_MODEL: CHANGE_FILE \"Change the data model page in this plan\", KEEP \"Keep the plan as it is, and say why\", OTHER \"Another answer (type it)\"\n    COMPOSE_FILE: CHANGE_FILE \"Change the one Compose file in this plan\", KEEP \"Keep the plan as it is, and say why\", OTHER \"Another answer (type it)\"\n  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - def display(self, question: PlanQuestion) -> None: prints with console.text \"Clarification (plan): {finding}\", then one line per option, \"  {number}. (Recommended) {label}\" for number 1 and \"  {number}. {label}\" for the others\n  - def display_warning(self, question: PlanQuestion) -> None: prints one console.line(LineKind.WARNING, \"clarification (plan) {finding} Options: {label} (recommended), {label}, {label}.\")\n\nUsed models:\n- hscaffold.model.module.ticket.plan.question.enums: PlanQuestionAnswer (ADD_COVERS \"add-covers\", ADD_TASK \"add-task\", CHANGE_FILE \"change-file\", KEEP \"keep\", OTHER \"other\"); PlanQuestionKind (COMPOSE_FILE \"compose-file\", DATA_MODEL \"data-model\", REQUIREMENT \"requirement\")\n- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject: str, finding: str, options: List[PlanQuestionAnswer], task_ids: List[str] = [], target: Optional[str] = None)\n\nTest fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines, each ended by a line break, whose output is the StringIO, with both streams' isatty patched to True, the environment {\"TERM\": \"xterm-256color\", \"COLUMNS\": \"400\", \"NO_COLOR\": \"1\"} and ModeProbe(non_interactive=not interactive).",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of PlanTaskPrompt: the person describes a task to add",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/question/task/test_task.py"
    ],
    "brief": "Write the tests of the class that asks the person for the fields of a task to add to the plan, before the code exists, against the pinned interface only. It is how the option \"add a task\" of BR-F5-14 is applied: every text comes from the person and none from the engine.\n\nSpecifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), E-F5-02 for the fields (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nUse the fixture terminal of tests/module/ticket/plan/question/conftest.py, described in the interface. Another task writes that file, so do not create it: until it is there, only running the tests fails, not collecting them. Build tasks with a_task of tests/module/ticket/plan/helpers.py, without changing it.\n\nClass TestPlanTaskPrompt: the answers typed in order give a PlanTask with the next free ID and the requirement in covers; an empty dependency line gives no dependency; files and dependencies are split on commas and stripped; a backslash in a path becomes /; the ID after K09 is K10, and gaps are not filled; an agent the plan may not use is asked again; a dependency that is no task ID raises SEPlanTaskInvalidDependsOn; input that ends raises SETerminalNonInteractiveError; nothing typed is in the logs (caplog at DEBUG).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.question.task.task:\n- class PlanTaskPrompt\n  - ANSWER_FROM: ClassVar[str] = \"a terminal\"\n  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - def draft(self, tasks: List[PlanTask], requirement: str) -> PlanTask: asks, in this order, with TextPrompt but for the agent: \"Title of the task\"; \"Agent\" (a ChoicePrompt of sorted(PlanArrangement.AGENT_ROLES)); \"Tasks it depends on, separated by commas\" (default \"\", so an empty line gives none); \"Files it owns, separated by commas\"; \"What the task does\"; \"How it is accepted\". It returns PlanTask(id, title, agent, depends_on, files, brief, done_when, covers=[requirement]), with the id \"K\" and the highest number of tasks plus one on two digits at least. It writes nothing and changes none of the tasks.\n  - Raises: SEInvalidPlanTaskException (its field subclasses, as SEPlanTaskInvalidDependsOn) when PlanTask refuses a value, SETerminalNonInteractiveError when the input ends before the last answer. Both are raised by the model and the prompts and go through unchanged.\n  - What the person types is never logged.\n\nExisting classes used:\n- hscaffold.model.engine.orchestrator.run.graph.task.task.PlanTask and its exceptions in hscaffold.model.engine.orchestrator.run.graph.task.exception\n- hscaffold.module.ticket.plan.arrangement.arrangement.PlanArrangement.AGENT_ROLES\n- hscaffold.core.terminal.prompt.text.TextPrompt(console, question, answer_from, default=None), hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt(console, question, answer_from, choices)\n- hscaffold.core.terminal.exception.SETerminalNonInteractiveError\n\nTest fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/ticket/plan/question/task` fails only on the import of hscaffold.module.ticket.plan.question.task, and `uv run ruff check tests/module/ticket/plan/question/task` passes.",
    "interface": "Module hscaffold.module.ticket.plan.question.task.task:\n- class PlanTaskPrompt\n  - ANSWER_FROM: ClassVar[str] = \"a terminal\"\n  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - def draft(self, tasks: List[PlanTask], requirement: str) -> PlanTask: asks, in this order, with TextPrompt but for the agent: \"Title of the task\"; \"Agent\" (a ChoicePrompt of sorted(PlanArrangement.AGENT_ROLES)); \"Tasks it depends on, separated by commas\" (default \"\", so an empty line gives none); \"Files it owns, separated by commas\"; \"What the task does\"; \"How it is accepted\". It returns PlanTask(id, title, agent, depends_on, files, brief, done_when, covers=[requirement]), with the id \"K\" and the highest number of tasks plus one on two digits at least. It writes nothing and changes none of the tasks.\n  - Raises: SEInvalidPlanTaskException (its field subclasses, as SEPlanTaskInvalidDependsOn) when PlanTask refuses a value, SETerminalNonInteractiveError when the input ends before the last answer. Both are raised by the model and the prompts and go through unchanged.\n  - What the person types is never logged.\n\nExisting classes used:\n- hscaffold.model.engine.orchestrator.run.graph.task.task.PlanTask and its exceptions in hscaffold.model.engine.orchestrator.run.graph.task.exception\n- hscaffold.module.ticket.plan.arrangement.arrangement.PlanArrangement.AGENT_ROLES\n- hscaffold.core.terminal.prompt.text.TextPrompt(console, question, answer_from, default=None), hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt(console, question, answer_from, choices)\n- hscaffold.core.terminal.exception.SETerminalNonInteractiveError\n\nTest fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of PlanQuestionReview: warn, ask, and apply only what the person confirms",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/question/review/helpers.py",
      "tests/module/ticket/plan/question/review/test_answer.py",
      "tests/module/ticket/plan/question/review/test_unattended.py"
    ],
    "brief": "Write the tests of the flow that shows the plan questions, asks them and applies an answer, before the code exists, against the pinned interface only.\n\nSpecifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), UC-F5-03 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md) and BR-F5-01 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md).\n\nhelpers.py builds a sample project in a folder: a TICKET.md that cites one requirement, a PLAN.md written by TicketPlanFile.write, and a data model page. Use a_task of tests/module/ticket/plan/helpers.py without changing it. Use the fixture terminal described in the interface. Another task writes its file, so do not create it. Pass a PlanQuestionDetection with a PlanQuestionCatalog built in helpers.py, so that the tests do not depend on app.yaml.\n\ntest_unattended.py, class TestPlanQuestionReviewUnattended: with no terminal, each question is one warning line, review returns False, PLAN.md and PROGRESS.md keep their bytes and nothing is read from the input (acceptance criterion 2); a plan with nothing to ask prints nothing; an approved plan only gets warnings and is never edited, even with a terminal; input that ends in the middle raises nothing, writes nothing more, and gives a warning for each question left.\n\ntest_answer.py, class TestPlanQuestionReviewAnswer (criterion 5): add-covers then the task then yes writes the requirement into covers, the plan's first line is still the awaiting one, the view is current and review returns True; the same with no, or an empty line, leaves PLAN.md unchanged; add-task adds the task the person describes; an added code task that depends on no tests task is refused with a warning and the plan is unchanged; change-file adds the path to the files of the task, and a file shared in one wave moves the later task; with several tasks at cause the person chooses one; keep with a reason and yes records the reason in PROGRESS.md, returns False, and the question is not raised again by a second review; keep with no records nothing; other changes nothing and says so; the typed reason is not in the logs (caplog at DEBUG).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.question.review.review:\n- class PlanQuestionReview\n  - TICKET_FILE: ClassVar[str] = \"TICKET.md\"\n  - ANSWER_FROM: ClassVar[str] = \"a terminal\"\n  - QUESTION: ClassVar[str] = \"Your answer\"\n  - CONFIRM: ClassVar[str] = \"Apply this answer?\"\n  - UNCHANGED: ClassVar[str] = \"The plan is unchanged.\"\n  - APPLIED_EVENT: ClassVar[str] = \"Plan question applied: {key}: {edit}\"\n  - KEPT_EVENT: ClassVar[str] = \"Plan question kept: {key}: {reason}\"\n  - def __init__(self, root: Path, folder: Path, console: Optional[TerminalConsole] = None, detection: Optional[PlanQuestionDetection] = None, logger: Optional[Logger] = None) -> None: folder is the ticket's folder, which holds TICKET.md and PLAN.md\n  - def questions(self) -> List[PlanQuestion]: the questions of detection.questions(text of TICKET.md, TicketPlanFile(folder).tasks()), without those whose key has a KEPT_EVENT in TicketProgressFile(folder).events()\n  - def review(self, title: str) -> bool: True only when PLAN.md was written again. title is the title of the ticket, given to TicketPlanFile.write\n- Behaviour of review:\n  1. No question: nothing is printed, False.\n  2. No terminal (console.probe.is_interactive() is False) or an approved plan: PlanQuestionView.display_warning for each question, nothing read or written, False.\n  3. Else, one question at a time, in order, skipping one whose key is no longer in questions(): PlanQuestionView.display, then ChoicePrompt(console, QUESTION, ANSWER_FROM, the values of its options).\n     - add-covers: ChoicePrompt \"Task that covers it\" among the IDs of the plan. Edit text \"{task} covers {subject}.\"\n     - add-task: PlanTaskPrompt(console).draft(tasks, subject). Edit text \"{task} is added and covers {subject}.\"\n     - change-file: the task is the only one of question.task_ids, or a ChoicePrompt \"Task that changes it\" among them; then TextPrompt \"File to change\" with question.target as default. Edit text \"{task} also changes {path}.\", the path written with /\n     - keep: TextPrompt \"Reason\". Edit text \"The plan is kept as it is, and the reason goes to PROGRESS.md.\"\n     - other: TextPrompt QUESTION, then console.line(LineKind.INFORMATION, UNCHANGED), and nothing is written\n  4. A changed task list goes through PlanArrangement().arrange. SEGraphError or SEInvalidPlanTaskException is caught: console.line(LineKind.WARNING, \"The answer cannot be applied: {error.cause} {UNCHANGED}\") and the next question follows.\n  5. The edit text and each move are printed with console.text, then ConfirmPrompt(console, CONFIRM, ANSWER_FROM, default=False). Only ConfirmAnswer.YES writes: the plan with TicketPlanFile.write, so that its status is the awaiting one, then APPLIED_EVENT; or KEPT_EVENT alone for keep. Any other answer prints UNCHANGED.\n  6. SETerminalNonInteractiveError is caught: the question being asked and those left are printed with display_warning, and review returns whether the plan was already written.\n- It raises nothing of its own, never writes the approval line and never logs what the person typed.\n\nUsed classes:\n- hscaffold.module.ticket.plan.question.detection.detection.PlanQuestionDetection(root: Path, catalog: Optional[PlanQuestionCatalog] = None, app_config=None, logger=None), with questions(ticket: str, tasks: List[PlanTask]) -> List[PlanQuestion]. Options: requirement [add-task, add-covers, keep, other]; data-model and compose-file [change-file, keep, other]\n- hscaffold.module.ticket.plan.question.view.view.PlanQuestionView(console), with display(question) (\"Clarification (plan): {finding}\" then the numbered options) and display_warning(question) (one warning line that starts with \"clarification (plan) {finding}\")\n- hscaffold.module.ticket.plan.question.task.task.PlanTaskPrompt(console), with draft(tasks: List[PlanTask], requirement: str) -> PlanTask, which asks in order: title, agent, dependencies, files, what it does, how it is accepted\n- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject, finding, options, task_ids=[], target=None), key = f\"{kind.value} {subject}\"; enums PlanQuestionAnswer and PlanQuestionKind in hscaffold.model.module.ticket.plan.question.enums\n- hscaffold.model.module.ticket.plan.catalog.catalog.PlanQuestionCatalog(compose, data_model, image, requirements, storage), each a List[str]; patterns are matched with fnmatchcase against \"/\" + the path in lower case\n- Existing: TicketPlanFile, TicketProgressFile, PlanArrangement\n\nTest fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/ticket/plan/question/review` fails only on the imports of code not written yet that the interface names, and `uv run ruff check tests/module/ticket/plan/question/review` passes.",
    "interface": "Module hscaffold.module.ticket.plan.question.review.review:\n- class PlanQuestionReview\n  - TICKET_FILE: ClassVar[str] = \"TICKET.md\"\n  - ANSWER_FROM: ClassVar[str] = \"a terminal\"\n  - QUESTION: ClassVar[str] = \"Your answer\"\n  - CONFIRM: ClassVar[str] = \"Apply this answer?\"\n  - UNCHANGED: ClassVar[str] = \"The plan is unchanged.\"\n  - APPLIED_EVENT: ClassVar[str] = \"Plan question applied: {key}: {edit}\"\n  - KEPT_EVENT: ClassVar[str] = \"Plan question kept: {key}: {reason}\"\n  - def __init__(self, root: Path, folder: Path, console: Optional[TerminalConsole] = None, detection: Optional[PlanQuestionDetection] = None, logger: Optional[Logger] = None) -> None: folder is the ticket's folder, which holds TICKET.md and PLAN.md\n  - def questions(self) -> List[PlanQuestion]: the questions of detection.questions(text of TICKET.md, TicketPlanFile(folder).tasks()), without those whose key has a KEPT_EVENT in TicketProgressFile(folder).events()\n  - def review(self, title: str) -> bool: True only when PLAN.md was written again. title is the title of the ticket, given to TicketPlanFile.write\n- Behaviour of review:\n  1. No question: nothing is printed, False.\n  2. No terminal (console.probe.is_interactive() is False) or an approved plan: PlanQuestionView.display_warning for each question, nothing read or written, False.\n  3. Else, one question at a time, in order, skipping one whose key is no longer in questions(): PlanQuestionView.display, then ChoicePrompt(console, QUESTION, ANSWER_FROM, the values of its options).\n     - add-covers: ChoicePrompt \"Task that covers it\" among the IDs of the plan. Edit text \"{task} covers {subject}.\"\n     - add-task: PlanTaskPrompt(console).draft(tasks, subject). Edit text \"{task} is added and covers {subject}.\"\n     - change-file: the task is the only one of question.task_ids, or a ChoicePrompt \"Task that changes it\" among them; then TextPrompt \"File to change\" with question.target as default. Edit text \"{task} also changes {path}.\", the path written with /\n     - keep: TextPrompt \"Reason\". Edit text \"The plan is kept as it is, and the reason goes to PROGRESS.md.\"\n     - other: TextPrompt QUESTION, then console.line(LineKind.INFORMATION, UNCHANGED), and nothing is written\n  4. A changed task list goes through PlanArrangement().arrange. SEGraphError or SEInvalidPlanTaskException is caught: console.line(LineKind.WARNING, \"The answer cannot be applied: {error.cause} {UNCHANGED}\") and the next question follows.\n  5. The edit text and each move are printed with console.text, then ConfirmPrompt(console, CONFIRM, ANSWER_FROM, default=False). Only ConfirmAnswer.YES writes: the plan with TicketPlanFile.write, so that its status is the awaiting one, then APPLIED_EVENT; or KEPT_EVENT alone for keep. Any other answer prints UNCHANGED.\n  6. SETerminalNonInteractiveError is caught: the question being asked and those left are printed with display_warning, and review returns whether the plan was already written.\n- It raises nothing of its own, never writes the approval line and never logs what the person typed.\n\nUsed classes:\n- hscaffold.module.ticket.plan.question.detection.detection.PlanQuestionDetection(root: Path, catalog: Optional[PlanQuestionCatalog] = None, app_config=None, logger=None), with questions(ticket: str, tasks: List[PlanTask]) -> List[PlanQuestion]. Options: requirement [add-task, add-covers, keep, other]; data-model and compose-file [change-file, keep, other]\n- hscaffold.module.ticket.plan.question.view.view.PlanQuestionView(console), with display(question) (\"Clarification (plan): {finding}\" then the numbered options) and display_warning(question) (one warning line that starts with \"clarification (plan) {finding}\")\n- hscaffold.module.ticket.plan.question.task.task.PlanTaskPrompt(console), with draft(tasks: List[PlanTask], requirement: str) -> PlanTask, which asks in order: title, agent, dependencies, files, what it does, how it is accepted\n- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject, finding, options, task_ids=[], target=None), key = f\"{kind.value} {subject}\"; enums PlanQuestionAnswer and PlanQuestionKind in hscaffold.model.module.ticket.plan.question.enums\n- hscaffold.model.module.ticket.plan.catalog.catalog.PlanQuestionCatalog(compose, data_model, image, requirements, storage), each a List[str]; patterns are matched with fnmatchcase against \"/\" + the path in lower case\n- Existing: TicketPlanFile, TicketProgressFile, PlanArrangement\n\nTest fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the questions shown by hscaffold ticket plan",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/question/test_planning.py"
    ],
    "brief": "Write the tests of the plan questions inside the flow of `hscaffold ticket plan`, before they are wired, in one class TestPlanningQuestions.\n\nSpecifications: UC-F5-02, steps 7 and 8 and criterion 10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), S-F5-02 (docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nUse the helpers of tests/module/ticket/plan/planning/helpers.py (project, adapter, an_answer, a_task, valid_tasks, planning, prompts, TICKET) without changing them. Its sample ticket cites UC-F5-01, which none of its tasks covers. For a terminal, use the fixture terminal described in the interface: another task writes its file, so do not create it.\n\nCases:\n- With no terminal, the uncovered UC-F5-01 is a warning printed after the plan view, PLAN.md is written awaiting approval and the exit code is ExitCode.SUCCESS.\n- A plan that covers UC-F5-01 prints no \"clarification (plan)\".\n- A plan with an uncovered requirement, a storage change with a data model page in the project, and a Dockerfile with no Compose file prints three warnings and returns SUCCESS.\n- With a terminal, answering add-covers, a task and yes rewrites the plan, which is shown again and still awaits approval.\n- Planning again while the plan awaits approval raises the question again, with no agent started.\n- A question kept with a reason is not raised by the next call.\n- The prompt the planner receives asks for the requirement IDs in covers: it holds the sentence of the interface.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.planning, class TicketPlanning(TicketFlow). Its constructor, its class variables and async def plan(self, ticket_id: str) -> ExitCode do not change, nor does any exit code or exception. One new private helper:\n- def _present(self, row: RoadmapTicketRow, folder: Path, plan: TicketPlanFile) -> None: calls _show(row, folder, plan), then PlanQuestionReview(self.root, folder, self.console).review(row.title), and calls _show again when that returns True. plan() calls _present in the two places where it called _show: for a plan already awaiting approval, and after the plan and its progress are written.\n\nUsed class, hscaffold.module.ticket.plan.question.review.review.PlanQuestionReview(root: Path, folder: Path, console: Optional[TerminalConsole] = None, detection=None, logger=None), with review(title: str) -> bool, True only when PLAN.md was written again. With no terminal it prints one warning line per question, which holds \"clarification (plan) {finding}\". With a terminal it asks one question at a time: the answer is the value of an option (add-task, add-covers, change-file, keep, other), add-covers then asks for a task ID, keep asks for a reason, and \"Apply this answer?\" is confirmed with yes. Findings: \"No task covers {ID}.\", \"{tasks} changes storage ({paths}) and no task changes the data model page.\", \"{tasks} changes an image or a chart ({paths}) and no task changes the Compose file.\"\n\nPrompt of the planner, src/hscaffold/conf/templates/ticket/planner.md, holds one new rule: \"- List in `covers` the IDs of the requirements of the ticket page that the task meets, so that each one is covered by a task.\"\n\nTest fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/ticket/plan/question/test_planning.py` collects every test with no error but imports of code not written yet that the interface names, and `uv run ruff check tests/module/ticket/plan/question/test_planning.py` passes.",
    "interface": "Module hscaffold.module.ticket.plan.planning, class TicketPlanning(TicketFlow). Its constructor, its class variables and async def plan(self, ticket_id: str) -> ExitCode do not change, nor does any exit code or exception. One new private helper:\n- def _present(self, row: RoadmapTicketRow, folder: Path, plan: TicketPlanFile) -> None: calls _show(row, folder, plan), then PlanQuestionReview(self.root, folder, self.console).review(row.title), and calls _show again when that returns True. plan() calls _present in the two places where it called _show: for a plan already awaiting approval, and after the plan and its progress are written.\n\nUsed class, hscaffold.module.ticket.plan.question.review.review.PlanQuestionReview(root: Path, folder: Path, console: Optional[TerminalConsole] = None, detection=None, logger=None), with review(title: str) -> bool, True only when PLAN.md was written again. With no terminal it prints one warning line per question, which holds \"clarification (plan) {finding}\". With a terminal it asks one question at a time: the answer is the value of an option (add-task, add-covers, change-file, keep, other), add-covers then asks for a task ID, keep asks for a reason, and \"Apply this answer?\" is confirmed with yes. Findings: \"No task covers {ID}.\", \"{tasks} changes storage ({paths}) and no task changes the data model page.\", \"{tasks} changes an image or a chart ({paths}) and no task changes the Compose file.\"\n\nPrompt of the planner, src/hscaffold/conf/templates/ticket/planner.md, holds one new rule: \"- List in `covers` the IDs of the requirements of the ticket page that the task meets, so that each one is covered by a task.\"\n\nTest fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Implement the question model: PlanQuestion, its enums and exceptions",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/plan/question/__init__.py",
      "src/hscaffold/model/module/ticket/plan/question/enums.py",
      "src/hscaffold/model/module/ticket/plan/question/question.py",
      "src/hscaffold/model/module/ticket/plan/question/exception/__init__.py",
      "src/hscaffold/model/module/ticket/plan/question/exception/plan_question_exceptions.py"
    ],
    "brief": "Write the model of one plan question, with its two enums and its exceptions, so that the tests of tests/model/module/ticket/plan/question/ pass.\n\nSpecifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), BR-F11-04 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md) and the layout (docs/specs/03-technical/repository-layout.md).\n\nFollow AGENT.md: a model imports only hscaffold.model and hscaffold.core.exception, never logs, has no @classmethod, gives every field a Field(description=...) and a validator. src/hscaffold/model/engine/managed/safety/scan/question/question.py is the closest example. The __init__.py of the folder stays empty.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.ticket.plan.question.enums (StrEnum, @unique, sorted by name):\n- class PlanQuestionAnswer(StrEnum): ADD_COVERS = \"add-covers\"; ADD_TASK = \"add-task\"; CHANGE_FILE = \"change-file\"; KEEP = \"keep\"; OTHER = \"other\"\n- class PlanQuestionKind(StrEnum): COMPOSE_FILE = \"compose-file\"; DATA_MODEL = \"data-model\"; REQUIREMENT = \"requirement\"\n\nModule hscaffold.model.module.ticket.plan.question.question:\n- class PlanQuestion(BaseModel), model_config: extra=\"forbid\", frozen=True, validate_default=True, kebab-case aliases, validate_by_alias=True, validate_by_name=True, serialize_by_alias=True (as PlanTask)\n  - OPTIONS_MIN: ClassVar[int] = 2; OPTIONS_MAX: ClassVar[int] = 4\n  - kind: PlanQuestionKind, required\n  - subject: str, required, stripped, non-empty: the requirement ID, or the changed paths joined with \", \"\n  - finding: str, required, stripped, non-empty: one sentence\n  - options: List[PlanQuestionAnswer], required: OPTIONS_MIN to OPTIONS_MAX distinct answers (members or their values) that hold KEEP and OTHER, the recommended one first\n  - task_ids: List[str], default []: distinct non-empty strings, stripped; None gives []\n  - target: Optional[str], default None: the path proposed for the edit; stripped, non-empty when given\n  - @property recommended -> PlanQuestionAnswer: options[0]\n  - @property key -> str: f\"{kind.value} {subject}\", such as \"requirement REQ-T01-02\"\n\nPackage hscaffold.model.module.ticket.plan.question.exception (file plan_question_exceptions.py, re-exported with a sorted __all__), each built with two texts (cause, action):\n- SEInvalidPlanQuestionException(SEInvalidModelException), then its subclasses SEPlanQuestionInvalidFinding, SEPlanQuestionInvalidKind, SEPlanQuestionInvalidOptions, SEPlanQuestionInvalidSubject, SEPlanQuestionInvalidTarget, SEPlanQuestionInvalidTaskIds\n- Each validator (validate_<field>, mode=\"before\") raises the exception of its field. An unknown key raises pydantic's ValidationError.",
    "done_when": "`uv run pytest tests/model/module/ticket/plan/question tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Module hscaffold.model.module.ticket.plan.question.enums (StrEnum, @unique, sorted by name):\n- class PlanQuestionAnswer(StrEnum): ADD_COVERS = \"add-covers\"; ADD_TASK = \"add-task\"; CHANGE_FILE = \"change-file\"; KEEP = \"keep\"; OTHER = \"other\"\n- class PlanQuestionKind(StrEnum): COMPOSE_FILE = \"compose-file\"; DATA_MODEL = \"data-model\"; REQUIREMENT = \"requirement\"\n\nModule hscaffold.model.module.ticket.plan.question.question:\n- class PlanQuestion(BaseModel), model_config: extra=\"forbid\", frozen=True, validate_default=True, kebab-case aliases, validate_by_alias=True, validate_by_name=True, serialize_by_alias=True (as PlanTask)\n  - OPTIONS_MIN: ClassVar[int] = 2; OPTIONS_MAX: ClassVar[int] = 4\n  - kind: PlanQuestionKind, required\n  - subject: str, required, stripped, non-empty: the requirement ID, or the changed paths joined with \", \"\n  - finding: str, required, stripped, non-empty: one sentence\n  - options: List[PlanQuestionAnswer], required: OPTIONS_MIN to OPTIONS_MAX distinct answers (members or their values) that hold KEEP and OTHER, the recommended one first\n  - task_ids: List[str], default []: distinct non-empty strings, stripped; None gives []\n  - target: Optional[str], default None: the path proposed for the edit; stripped, non-empty when given\n  - @property recommended -> PlanQuestionAnswer: options[0]\n  - @property key -> str: f\"{kind.value} {subject}\", such as \"requirement REQ-T01-02\"\n\nPackage hscaffold.model.module.ticket.plan.question.exception (file plan_question_exceptions.py, re-exported with a sorted __all__), each built with two texts (cause, action):\n- SEInvalidPlanQuestionException(SEInvalidModelException), then its subclasses SEPlanQuestionInvalidFinding, SEPlanQuestionInvalidKind, SEPlanQuestionInvalidOptions, SEPlanQuestionInvalidSubject, SEPlanQuestionInvalidTarget, SEPlanQuestionInvalidTaskIds\n- Each validator (validate_<field>, mode=\"before\") raises the exception of its field. An unknown key raises pydantic's ValidationError.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Implement the catalogue model: PlanQuestionCatalog and its exceptions",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/plan/catalog/__init__.py",
      "src/hscaffold/model/module/ticket/plan/catalog/catalog.py",
      "src/hscaffold/model/module/ticket/plan/catalog/exception/__init__.py",
      "src/hscaffold/model/module/ticket/plan/catalog/exception/plan_question_catalog_exceptions.py"
    ],
    "brief": "Write the model of the plan-questions section of app.yaml, with its exceptions, so that the tests of tests/model/module/ticket/plan/catalog/ pass. It holds the path patterns that say what is storage, a data model page, an image or chart and a Compose file, and the prefixes of the IDs that are requirements. Another task writes the section itself.\n\nSpecifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md) and the layout (docs/specs/03-technical/repository-layout.md).\n\nFollow AGENT.md: a model imports only hscaffold.model and hscaffold.core.exception, never logs and has no @classmethod. The __init__.py of the folder stays empty.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.ticket.plan.catalog.catalog:\n- class PlanQuestionCatalog(BaseModel), model_config: extra=\"forbid\", frozen=True, validate_default=True, kebab-case aliases, validate_by_alias=True, validate_by_name=True, serialize_by_alias=True (as PlanTask)\n  - compose: List[str], required: the patterns of a Compose file\n  - data_model: List[str], required (key data-model): the patterns of a data model page\n  - image: List[str], required: the patterns of an image or a chart\n  - requirements: List[str], required: the prefixes of the specification IDs that are requirements, as \"REQ\"\n  - storage: List[str], required: the patterns of a migration or a storage model\n  - Every field is a non-empty list of distinct non-empty strings, stripped, in the order given. None is refused.\n  - compose, data_model, image and storage share one validator, validate_patterns. requirements has validate_requirements, which also refuses an item that is not only the letters A to Z in capitals.\n\nPackage hscaffold.model.module.ticket.plan.catalog.exception (file plan_question_catalog_exceptions.py, re-exported with a sorted __all__), each built with two texts (cause, action):\n- SEInvalidPlanQuestionCatalogException(SEInvalidModelException), then its subclasses SEPlanQuestionCatalogInvalidPatterns and SEPlanQuestionCatalogInvalidRequirements",
    "done_when": "`uv run pytest tests/model/module/ticket/plan/catalog tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Module hscaffold.model.module.ticket.plan.catalog.catalog:\n- class PlanQuestionCatalog(BaseModel), model_config: extra=\"forbid\", frozen=True, validate_default=True, kebab-case aliases, validate_by_alias=True, validate_by_name=True, serialize_by_alias=True (as PlanTask)\n  - compose: List[str], required: the patterns of a Compose file\n  - data_model: List[str], required (key data-model): the patterns of a data model page\n  - image: List[str], required: the patterns of an image or a chart\n  - requirements: List[str], required: the prefixes of the specification IDs that are requirements, as \"REQ\"\n  - storage: List[str], required: the patterns of a migration or a storage model\n  - Every field is a non-empty list of distinct non-empty strings, stripped, in the order given. None is refused.\n  - compose, data_model, image and storage share one validator, validate_patterns. requirements has validate_requirements, which also refuses an item that is not only the letters A to Z in capitals.\n\nPackage hscaffold.model.module.ticket.plan.catalog.exception (file plan_question_catalog_exceptions.py, re-exported with a sorted __all__), each built with two texts (cause, action):\n- SEInvalidPlanQuestionCatalogException(SEInvalidModelException), then its subclasses SEPlanQuestionCatalogInvalidPatterns and SEPlanQuestionCatalogInvalidRequirements",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Implement TaskGraph.uncovered and say what covers holds",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/graph/graph.py",
      "src/hscaffold/model/engine/orchestrator/run/graph/task/task.py"
    ],
    "brief": "Add the public method uncovered to TaskGraph, so that the tests of tests/engine/orchestrator/run/graph/test_coverage.py pass.\n\nSpecifications: E-F5-02, field covers (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), REQ-T06-01 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md) and D47: the seven checks of validate() and their order do not change (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nPlanTask.covers exists already, optional, so in task.py change only its wording: its line under Attributes and its Field description say \"The requirements of the ticket the task meets\" in place of the acceptance criteria. Change no behaviour of the model, and no existing test.\n\nThe method logs at DEBUG, as AGENT.md asks, and goes under the Public banner.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.graph.graph, class TaskGraph (it exists, and its constructor TaskGraph(tasks: List[PlanTask], agent_roles: Dict[str, AgentRole], logger: Optional[Logger] = None), validate() and waves() do not change). One new public method:\n- def uncovered(self, requirements: List[str]) -> List[str]: the given requirement IDs that no task lists in covers, once each, in the order given. The comparison is exact. It does not validate the graph, raises nothing and refuses nothing.\n\nModule hscaffold.model.engine.orchestrator.run.graph.task.task, class PlanTask: the field covers: List[str] exists already (default [], None gives []). Its type, its default and its validator do not change. Only its description and docstring now say that it holds the requirements of the ticket that the task meets.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run tests/model/engine/orchestrator/run/graph tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass, with no existing test changed.",
    "interface": "Module hscaffold.engine.orchestrator.run.graph.graph, class TaskGraph (it exists, and its constructor TaskGraph(tasks: List[PlanTask], agent_roles: Dict[str, AgentRole], logger: Optional[Logger] = None), validate() and waves() do not change). One new public method:\n- def uncovered(self, requirements: List[str]) -> List[str]: the given requirement IDs that no task lists in covers, once each, in the order given. The comparison is exact. It does not validate the graph, raises nothing and refuses nothing.\n\nModule hscaffold.model.engine.orchestrator.run.graph.task.task, class PlanTask: the field covers: List[str] exists already (default [], None gives []). Its type, its default and its validator do not change. Only its description and docstring now say that it holds the requirements of the ticket that the task meets.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "Add the plan-questions section to app.yaml and ask the planner for covers",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K08"
    ],
    "files": [
      "src/hscaffold/conf/app.yaml",
      "src/hscaffold/conf/templates/ticket/planner.md"
    ],
    "brief": "Add the data of the plan questions, and the rule that makes the planner fill covers. No Python file changes.\n\nSpecifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md), E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) and UC-F5-02, step 5 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md).\n\n1. In app.yaml, add one top-level section plan-questions after proposal-markers, with a one-line comment that says what it is for (PlanQuestionDetection). Change no other section. Each pattern is matched with fnmatchcase against \"/\" + the path in lower case, where * also matches /. The section holds exactly these keys:\n   - requirements: BR, NFR, REQ, UC\n   - storage: '*.sql', '*.prisma', '*/migrations/*', '*/migration/*', '*/alembic/*', '*/models/*', '*/model/*', '*/models.py', '*/model.py'\n   - data-model: '*/docs/specs/*/data/e-*.md', '*/docs/technical/data/*.md'\n   - image: '*/dockerfile', '*/dockerfile.*', '*.dockerfile', '*/containerfile', '*/chart.yaml', '*/charts/*', '*/helm/*'\n   - compose: '*/compose.yaml', '*/compose.yml', '*/compose.*.yaml', '*/compose.*.yml', '*/docker-compose.yaml', '*/docker-compose.yml'\n2. In planner.md, add to the list under \"Rules:\", after the rule about briefs, exactly: \"- List in `covers` the IDs of the requirements of the ticket page that the task meets, so that each one is covered by a task.\" Change nothing else. Do not write the word \"cycle\" there: an existing test checks that it is absent.",
    "done_when": "`uv run python -c \"from hscaffold.core.config.app.file import AppConfigFile; print(sorted(AppConfigFile().section('plan-questions')))\"` prints ['compose', 'data-model', 'image', 'requirements', 'storage'], and `uv run pytest tests/core/config/app tests/module/ticket/plan/planning tests/convention -n 2` passes.",
    "interface": "",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "Implement PlanTaskPrompt: the person describes a task to add",
    "agent": "implementer",
    "depends_on": [
      "K06"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/question/__init__.py",
      "src/hscaffold/module/ticket/plan/question/task/__init__.py",
      "src/hscaffold/module/ticket/plan/question/task/task.py"
    ],
    "brief": "Write the class that asks the person for each field of a task to add to the plan, so that the tests of tests/module/ticket/plan/question/task/ pass. It is how the option \"add a task\" is applied: the engine invents no title, brief or file.\n\nSpecifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nFollow AGENT.md: a Google docstring on every method, lazy logs with no typed value, the logger as the last argument. Both __init__.py files stay empty. The fixture terminal comes from tests/module/ticket/plan/question/conftest.py: if that file is missing in your worktree, report it in blocked_by and do not write it.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.question.task.task:\n- class PlanTaskPrompt\n  - ANSWER_FROM: ClassVar[str] = \"a terminal\"\n  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - def draft(self, tasks: List[PlanTask], requirement: str) -> PlanTask: asks, in this order, with TextPrompt but for the agent: \"Title of the task\"; \"Agent\" (a ChoicePrompt of sorted(PlanArrangement.AGENT_ROLES)); \"Tasks it depends on, separated by commas\" (default \"\", so an empty line gives none); \"Files it owns, separated by commas\"; \"What the task does\"; \"How it is accepted\". It returns PlanTask(id, title, agent, depends_on, files, brief, done_when, covers=[requirement]), with the id \"K\" and the highest number of tasks plus one on two digits at least. It writes nothing and changes none of the tasks.\n  - Raises: SEInvalidPlanTaskException (its field subclasses, as SEPlanTaskInvalidDependsOn) when PlanTask refuses a value, SETerminalNonInteractiveError when the input ends before the last answer. Both are raised by the model and the prompts and go through unchanged.\n  - What the person types is never logged.\n\nExisting classes used:\n- hscaffold.model.engine.orchestrator.run.graph.task.task.PlanTask and its exceptions in hscaffold.model.engine.orchestrator.run.graph.task.exception\n- hscaffold.module.ticket.plan.arrangement.arrangement.PlanArrangement.AGENT_ROLES\n- hscaffold.core.terminal.prompt.text.TextPrompt(console, question, answer_from, default=None), hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt(console, question, answer_from, choices)\n- hscaffold.core.terminal.exception.SETerminalNonInteractiveError\n\nTest fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.",
    "done_when": "`uv run pytest tests/module/ticket/plan/question/task tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Module hscaffold.module.ticket.plan.question.task.task:\n- class PlanTaskPrompt\n  - ANSWER_FROM: ClassVar[str] = \"a terminal\"\n  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - def draft(self, tasks: List[PlanTask], requirement: str) -> PlanTask: asks, in this order, with TextPrompt but for the agent: \"Title of the task\"; \"Agent\" (a ChoicePrompt of sorted(PlanArrangement.AGENT_ROLES)); \"Tasks it depends on, separated by commas\" (default \"\", so an empty line gives none); \"Files it owns, separated by commas\"; \"What the task does\"; \"How it is accepted\". It returns PlanTask(id, title, agent, depends_on, files, brief, done_when, covers=[requirement]), with the id \"K\" and the highest number of tasks plus one on two digits at least. It writes nothing and changes none of the tasks.\n  - Raises: SEInvalidPlanTaskException (its field subclasses, as SEPlanTaskInvalidDependsOn) when PlanTask refuses a value, SETerminalNonInteractiveError when the input ends before the last answer. Both are raised by the model and the prompts and go through unchanged.\n  - What the person types is never logged.\n\nExisting classes used:\n- hscaffold.model.engine.orchestrator.run.graph.task.task.PlanTask and its exceptions in hscaffold.model.engine.orchestrator.run.graph.task.exception\n- hscaffold.module.ticket.plan.arrangement.arrangement.PlanArrangement.AGENT_ROLES\n- hscaffold.core.terminal.prompt.text.TextPrompt(console, question, answer_from, default=None), hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt(console, question, answer_from, choices)\n- hscaffold.core.terminal.exception.SETerminalNonInteractiveError\n\nTest fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "Implement PlanQuestionDetection: which questions a plan raises",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09",
      "K10",
      "K11",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/question/detection/__init__.py",
      "src/hscaffold/module/ticket/plan/question/detection/detection.py"
    ],
    "brief": "Write the class that turns a ticket page and the tasks of its plan into plan questions, so that the tests of tests/module/ticket/plan/question/detection/ pass. It only reads, and it refuses nothing.\n\nSpecifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), BR-F4-12 and its exception (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md), E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nFind the IDs with TicketCheck.cited of hscaffold.module.ticket.opening.check.check, built on root / docs / specs (TicketFlow.SPECS_FOLDER), and never write its pattern again. The patterns come from the section plan-questions of app.yaml, through AppConfigFile.section: hard-code none. The code must run on Python 3.11, so use fnmatch and not PurePath.full_match. The __init__.py stays empty. Follow AGENT.md for docstrings and logs.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.question.detection.detection:\n- class PlanQuestionDetection\n  - SECTION: ClassVar[str] = \"plan-questions\", the section of app.yaml\n  - DOCS_FOLDER: ClassVar[str] = \"docs\", where the existing data model pages are looked for\n  - LEFT_OUT: ClassVar[Tuple[str, ...]] = (\"## Out of scope\", \"## Assumptions\"), the sections of TICKET.md that state no requirement\n  - OPTIONS: ClassVar[Dict[PlanQuestionKind, List[PlanQuestionAnswer]]]: REQUIREMENT gives [ADD_TASK, ADD_COVERS, KEEP, OTHER]; DATA_MODEL and COMPOSE_FILE give [CHANGE_FILE, KEEP, OTHER]\n  - FINDINGS: ClassVar[Dict[PlanQuestionKind, str]]:\n    REQUIREMENT: \"No task covers {subject}.\"\n    DATA_MODEL: \"{tasks} changes storage ({subject}) and no task changes the data model page.\"\n    COMPOSE_FILE: \"{tasks} changes an image or a chart ({subject}) and no task changes the Compose file.\"\n    {tasks} is the task IDs joined with \", \".\n  - def __init__(self, root: Path, catalog: Optional[PlanQuestionCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None: with no catalog, it is read with read_catalog()\n  - def read_catalog(self) -> PlanQuestionCatalog: the section SECTION of app.yaml, validated\n  - def matches(self, path: str, patterns: List[str]) -> bool: fnmatchcase of \"/\" + the path, with / for every backslash and in lower case, against any pattern (* also matches /)\n  - def requirements(self, ticket: str) -> List[str]: the IDs that TicketCheck.cited finds in the text of TICKET.md without its LEFT_OUT sections (each from its heading to the next \"## \" heading), kept when the part before the first \"-\" is in catalog.requirements, in order of first citation\n  - def questions(self, ticket: str, tasks: List[PlanTask]) -> List[PlanQuestion]: one REQUIREMENT question per ID of TaskGraph(tasks, PlanArrangement.AGENT_ROLES).uncovered(requirements), then at most one DATA_MODEL question, then at most one COMPOSE_FILE question. It refuses nothing.\n- Rules: a task changes storage, an image or a chart only when its agent has the role AgentRole.CODE and one of its files matches. The data model page or the Compose file counts in the files of any task. subject is the requirement ID, or the matching paths sorted and joined with \", \". task_ids are the tasks that own them, in plan order, and [] for a requirement. DATA_MODEL is asked only when at least one Markdown file below root/docs matches catalog.data_model. target is, for DATA_MODEL, the only such existing page, for COMPOSE_FILE the only file directly in root that matches catalog.compose, as a path relative to root written with /, and None when there are none or several; it is None for a requirement.\n\nUsed models:\n- hscaffold.model.module.ticket.plan.question.enums: PlanQuestionAnswer (ADD_COVERS \"add-covers\", ADD_TASK \"add-task\", CHANGE_FILE \"change-file\", KEEP \"keep\", OTHER \"other\"); PlanQuestionKind (COMPOSE_FILE \"compose-file\", DATA_MODEL \"data-model\", REQUIREMENT \"requirement\")\n- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject: str, finding: str, options: List[PlanQuestionAnswer], task_ids: List[str] = [], target: Optional[str] = None), with the properties recommended and key (f\"{kind.value} {subject}\")\n- hscaffold.model.module.ticket.plan.catalog.catalog.PlanQuestionCatalog(compose, data_model, image, requirements, storage), each a List[str]",
    "done_when": "`uv run pytest tests/module/ticket/plan/question/detection tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Module hscaffold.module.ticket.plan.question.detection.detection:\n- class PlanQuestionDetection\n  - SECTION: ClassVar[str] = \"plan-questions\", the section of app.yaml\n  - DOCS_FOLDER: ClassVar[str] = \"docs\", where the existing data model pages are looked for\n  - LEFT_OUT: ClassVar[Tuple[str, ...]] = (\"## Out of scope\", \"## Assumptions\"), the sections of TICKET.md that state no requirement\n  - OPTIONS: ClassVar[Dict[PlanQuestionKind, List[PlanQuestionAnswer]]]: REQUIREMENT gives [ADD_TASK, ADD_COVERS, KEEP, OTHER]; DATA_MODEL and COMPOSE_FILE give [CHANGE_FILE, KEEP, OTHER]\n  - FINDINGS: ClassVar[Dict[PlanQuestionKind, str]]:\n    REQUIREMENT: \"No task covers {subject}.\"\n    DATA_MODEL: \"{tasks} changes storage ({subject}) and no task changes the data model page.\"\n    COMPOSE_FILE: \"{tasks} changes an image or a chart ({subject}) and no task changes the Compose file.\"\n    {tasks} is the task IDs joined with \", \".\n  - def __init__(self, root: Path, catalog: Optional[PlanQuestionCatalog] = None, app_config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None: with no catalog, it is read with read_catalog()\n  - def read_catalog(self) -> PlanQuestionCatalog: the section SECTION of app.yaml, validated\n  - def matches(self, path: str, patterns: List[str]) -> bool: fnmatchcase of \"/\" + the path, with / for every backslash and in lower case, against any pattern (* also matches /)\n  - def requirements(self, ticket: str) -> List[str]: the IDs that TicketCheck.cited finds in the text of TICKET.md without its LEFT_OUT sections (each from its heading to the next \"## \" heading), kept when the part before the first \"-\" is in catalog.requirements, in order of first citation\n  - def questions(self, ticket: str, tasks: List[PlanTask]) -> List[PlanQuestion]: one REQUIREMENT question per ID of TaskGraph(tasks, PlanArrangement.AGENT_ROLES).uncovered(requirements), then at most one DATA_MODEL question, then at most one COMPOSE_FILE question. It refuses nothing.\n- Rules: a task changes storage, an image or a chart only when its agent has the role AgentRole.CODE and one of its files matches. The data model page or the Compose file counts in the files of any task. subject is the requirement ID, or the matching paths sorted and joined with \", \". task_ids are the tasks that own them, in plan order, and [] for a requirement. DATA_MODEL is asked only when at least one Markdown file below root/docs matches catalog.data_model. target is, for DATA_MODEL, the only such existing page, for COMPOSE_FILE the only file directly in root that matches catalog.compose, as a path relative to root written with /, and None when there are none or several; it is None for a requirement.\n\nUsed models:\n- hscaffold.model.module.ticket.plan.question.enums: PlanQuestionAnswer (ADD_COVERS \"add-covers\", ADD_TASK \"add-task\", CHANGE_FILE \"change-file\", KEEP \"keep\", OTHER \"other\"); PlanQuestionKind (COMPOSE_FILE \"compose-file\", DATA_MODEL \"data-model\", REQUIREMENT \"requirement\")\n- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject: str, finding: str, options: List[PlanQuestionAnswer], task_ids: List[str] = [], target: Optional[str] = None), with the properties recommended and key (f\"{kind.value} {subject}\")\n- hscaffold.model.module.ticket.plan.catalog.catalog.PlanQuestionCatalog(compose, data_model, image, requirements, storage), each a List[str]",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "Implement PlanQuestionView: a question, or one warning line",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/question/view/__init__.py",
      "src/hscaffold/module/ticket/plan/question/view/view.py"
    ],
    "brief": "Write the view that prints one plan question, in a terminal as a question with its options and without one as a single warning line, so that the tests of tests/module/ticket/plan/question/view/ pass.\n\nSpecifications: D47, section \"What a question looks like\" (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) and BR-F11-04 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md).\n\nIt subclasses TerminalView of hscaffold.core.terminal.output.view.view and prints only through the console. The display and display_warning methods of src/hscaffold/engine/managed/generation/scan/scan.py are the example. The __init__.py stays empty. The fixture terminal is in tests/module/ticket/plan/question/conftest.py. Do not change it.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.question.view.view:\n- class PlanQuestionView(TerminalView[PlanQuestion])\n  - LABELS: ClassVar[Dict[PlanQuestionKind, Dict[PlanQuestionAnswer, str]]]:\n    REQUIREMENT: ADD_TASK \"Add a task that covers it\", ADD_COVERS \"Add it to the covers of a task\", KEEP \"Leave it out, with a reason\", OTHER \"Another answer (type it)\"\n    DATA_MODEL: CHANGE_FILE \"Change the data model page in this plan\", KEEP \"Keep the plan as it is, and say why\", OTHER \"Another answer (type it)\"\n    COMPOSE_FILE: CHANGE_FILE \"Change the one Compose file in this plan\", KEEP \"Keep the plan as it is, and say why\", OTHER \"Another answer (type it)\"\n  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - def display(self, question: PlanQuestion) -> None: prints with console.text \"Clarification (plan): {finding}\", then one line per option, \"  {number}. (Recommended) {label}\" for number 1 and \"  {number}. {label}\" for the others\n  - def display_warning(self, question: PlanQuestion) -> None: prints one console.line(LineKind.WARNING, \"clarification (plan) {finding} Options: {label} (recommended), {label}, {label}.\")\n\nUsed models:\n- hscaffold.model.module.ticket.plan.question.enums: PlanQuestionAnswer (ADD_COVERS \"add-covers\", ADD_TASK \"add-task\", CHANGE_FILE \"change-file\", KEEP \"keep\", OTHER \"other\"); PlanQuestionKind (COMPOSE_FILE \"compose-file\", DATA_MODEL \"data-model\", REQUIREMENT \"requirement\")\n- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject: str, finding: str, options: List[PlanQuestionAnswer], task_ids: List[str] = [], target: Optional[str] = None)\n\nTest fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines, each ended by a line break, whose output is the StringIO, with both streams' isatty patched to True, the environment {\"TERM\": \"xterm-256color\", \"COLUMNS\": \"400\", \"NO_COLOR\": \"1\"} and ModeProbe(non_interactive=not interactive).",
    "done_when": "`uv run pytest tests/module/ticket/plan/question/view tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Module hscaffold.module.ticket.plan.question.view.view:\n- class PlanQuestionView(TerminalView[PlanQuestion])\n  - LABELS: ClassVar[Dict[PlanQuestionKind, Dict[PlanQuestionAnswer, str]]]:\n    REQUIREMENT: ADD_TASK \"Add a task that covers it\", ADD_COVERS \"Add it to the covers of a task\", KEEP \"Leave it out, with a reason\", OTHER \"Another answer (type it)\"\n    DATA_MODEL: CHANGE_FILE \"Change the data model page in this plan\", KEEP \"Keep the plan as it is, and say why\", OTHER \"Another answer (type it)\"\n    COMPOSE_FILE: CHANGE_FILE \"Change the one Compose file in this plan\", KEEP \"Keep the plan as it is, and say why\", OTHER \"Another answer (type it)\"\n  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  - def display(self, question: PlanQuestion) -> None: prints with console.text \"Clarification (plan): {finding}\", then one line per option, \"  {number}. (Recommended) {label}\" for number 1 and \"  {number}. {label}\" for the others\n  - def display_warning(self, question: PlanQuestion) -> None: prints one console.line(LineKind.WARNING, \"clarification (plan) {finding} Options: {label} (recommended), {label}, {label}.\")\n\nUsed models:\n- hscaffold.model.module.ticket.plan.question.enums: PlanQuestionAnswer (ADD_COVERS \"add-covers\", ADD_TASK \"add-task\", CHANGE_FILE \"change-file\", KEEP \"keep\", OTHER \"other\"); PlanQuestionKind (COMPOSE_FILE \"compose-file\", DATA_MODEL \"data-model\", REQUIREMENT \"requirement\")\n- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject: str, finding: str, options: List[PlanQuestionAnswer], task_ids: List[str] = [], target: Optional[str] = None)\n\nTest fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines, each ended by a line break, whose output is the StringIO, with both streams' isatty patched to True, the environment {\"TERM\": \"xterm-256color\", \"COLUMNS\": \"400\", \"NO_COLOR\": \"1\"} and ModeProbe(non_interactive=not interactive).",
    "wave": 3
  },
  {
    "id": "K18",
    "title": "README and graph of engine/orchestrator: the uncovered requirements",
    "agent": "doc-writer",
    "depends_on": [
      "K11"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/README.md",
      "src/hscaffold/engine/orchestrator/.graphify/"
    ],
    "brief": "Update the README of src/hscaffold/engine/orchestrator for the new method TaskGraph.uncovered (run/graph/graph.py), with the readme skill (.claude/skills/readme/) and rule TKT-29 (docs/harness/rules/tkt-29.md).\n\nWhere the README explains TaskGraph, say that uncovered gives the requirements of a ticket that no task lists in covers, that it validates and refuses nothing, and that the tickets module turns them into questions. Update the line of graph.py in the structure. Link E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) and BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md). Read the code before you write and state only what it does.\n\nThen redraw the graph: `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/engine/orchestrator`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K19",
    "title": "README and graph of model/module/ticket: the question and its catalogue",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/README.md",
      "src/hscaffold/model/module/ticket/.graphify/"
    ],
    "brief": "Update the README of src/hscaffold/model/module/ticket for the two new models, with the readme skill (.claude/skills/readme/) and rule TKT-29 (docs/harness/rules/tkt-29.md).\n\nAdd PlanQuestion with its enums (plan/question/) and PlanQuestionCatalog (plan/catalog/) to the table of models, the fields, the exceptions and the structure: what each holds, its rules, and that the recommended option is always the first. Link BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) and BR-F11-04 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md). Keep what other tickets wrote there. Read the code before you write and state only what it does.\n\nThen redraw the graph: `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/ticket`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K20",
    "title": "README and graph of conf: the plan-questions section",
    "agent": "doc-writer",
    "depends_on": [
      "K12"
    ],
    "files": [
      "src/hscaffold/conf/README.md",
      "src/hscaffold/conf/.graphify/"
    ],
    "brief": "Update the README of src/hscaffold/conf for the new section plan-questions of app.yaml, with the readme skill (.claude/skills/readme/) and rule TKT-29 (docs/harness/rules/tkt-29.md).\n\nAdd one row to the table of sections: the section holds the path patterns that say what is storage, a data model page, an image or chart and a Compose file, and the prefixes of the IDs that are requirements. It is read by src/hscaffold/module/ticket/plan/question/detection/detection.py (PlanQuestionDetection), which another task of this ticket writes at that path. Say that a pattern is matched against the path in lower case after a first /, and that * also matches /. Link BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md). If the README describes the planner's prompt, say that it now asks for covers.\n\nThen redraw the graph, or keep the README's \"No code graph\" line if it has one: `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/conf`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "Implement PlanQuestionReview: warn, ask, and apply only what the person confirms",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K13",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/question/review/__init__.py",
      "src/hscaffold/module/ticket/plan/question/review/review.py"
    ],
    "brief": "Write the flow that shows the plan questions, asks them one at a time when there is a terminal, and applies an answer only once the person confirms it, so that the tests of tests/module/ticket/plan/question/review/ pass.\n\nSpecifications: BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), BR-F5-01 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), UC-F5-03 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md) and BR-F11-04 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md).\n\nWrite the plan only with TicketPlanFile.write and the events only with TicketProgressFile.add_event. Branch on the answer with match/case, one small private helper per answer. Tasks are frozen: change one with model_copy(update=...). Do not add a covers entry or a file the task already lists. Follow AGENT.md for docstrings and logs, and never log what the person typed. The __init__.py stays empty.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.question.review.review:\n- class PlanQuestionReview\n  - TICKET_FILE: ClassVar[str] = \"TICKET.md\"\n  - ANSWER_FROM: ClassVar[str] = \"a terminal\"\n  - QUESTION: ClassVar[str] = \"Your answer\"\n  - CONFIRM: ClassVar[str] = \"Apply this answer?\"\n  - UNCHANGED: ClassVar[str] = \"The plan is unchanged.\"\n  - APPLIED_EVENT: ClassVar[str] = \"Plan question applied: {key}: {edit}\"\n  - KEPT_EVENT: ClassVar[str] = \"Plan question kept: {key}: {reason}\"\n  - def __init__(self, root: Path, folder: Path, console: Optional[TerminalConsole] = None, detection: Optional[PlanQuestionDetection] = None, logger: Optional[Logger] = None) -> None: folder is the ticket's folder, which holds TICKET.md and PLAN.md\n  - def questions(self) -> List[PlanQuestion]: the questions of detection.questions(text of TICKET.md, TicketPlanFile(folder).tasks()), without those whose key has a KEPT_EVENT in TicketProgressFile(folder).events()\n  - def review(self, title: str) -> bool: True only when PLAN.md was written again. title is the title of the ticket, given to TicketPlanFile.write\n- Behaviour of review:\n  1. No question: nothing is printed, False.\n  2. No terminal (console.probe.is_interactive() is False) or an approved plan: PlanQuestionView.display_warning for each question, nothing read or written, False.\n  3. Else, one question at a time, in order, skipping one whose key is no longer in questions(): PlanQuestionView.display, then ChoicePrompt(console, QUESTION, ANSWER_FROM, the values of its options).\n     - add-covers: ChoicePrompt \"Task that covers it\" among the IDs of the plan. Edit text \"{task} covers {subject}.\"\n     - add-task: PlanTaskPrompt(console).draft(tasks, subject). Edit text \"{task} is added and covers {subject}.\"\n     - change-file: the task is the only one of question.task_ids, or a ChoicePrompt \"Task that changes it\" among them; then TextPrompt \"File to change\" with question.target as default. Edit text \"{task} also changes {path}.\", the path written with /\n     - keep: TextPrompt \"Reason\". Edit text \"The plan is kept as it is, and the reason goes to PROGRESS.md.\"\n     - other: TextPrompt QUESTION, then console.line(LineKind.INFORMATION, UNCHANGED), and nothing is written\n  4. A changed task list goes through PlanArrangement().arrange. SEGraphError or SEInvalidPlanTaskException is caught: console.line(LineKind.WARNING, \"The answer cannot be applied: {error.cause} {UNCHANGED}\") and the next question follows.\n  5. The edit text and each move are printed with console.text, then ConfirmPrompt(console, CONFIRM, ANSWER_FROM, default=False). Only ConfirmAnswer.YES writes: the plan with TicketPlanFile.write, so that its status is the awaiting one, then APPLIED_EVENT; or KEPT_EVENT alone for keep. Any other answer prints UNCHANGED.\n  6. SETerminalNonInteractiveError is caught: the question being asked and those left are printed with display_warning, and review returns whether the plan was already written.\n- It raises nothing of its own, never writes the approval line and never logs what the person typed.\n\nUsed classes:\n- hscaffold.module.ticket.plan.question.detection.detection.PlanQuestionDetection(root: Path, catalog: Optional[PlanQuestionCatalog] = None, app_config=None, logger=None), with questions(ticket: str, tasks: List[PlanTask]) -> List[PlanQuestion]. Options: requirement [add-task, add-covers, keep, other]; data-model and compose-file [change-file, keep, other]\n- hscaffold.module.ticket.plan.question.view.view.PlanQuestionView(console), with display(question) (\"Clarification (plan): {finding}\" then the numbered options) and display_warning(question) (one warning line that starts with \"clarification (plan) {finding}\")\n- hscaffold.module.ticket.plan.question.task.task.PlanTaskPrompt(console), with draft(tasks: List[PlanTask], requirement: str) -> PlanTask, which asks in order: title, agent, dependencies, files, what it does, how it is accepted\n- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject, finding, options, task_ids=[], target=None), key = f\"{kind.value} {subject}\"; enums PlanQuestionAnswer and PlanQuestionKind in hscaffold.model.module.ticket.plan.question.enums\n- hscaffold.model.module.ticket.plan.catalog.catalog.PlanQuestionCatalog(compose, data_model, image, requirements, storage), each a List[str]; patterns are matched with fnmatchcase against \"/\" + the path in lower case\n- Existing: TicketPlanFile, TicketProgressFile, PlanArrangement\n\nTest fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.",
    "done_when": "`uv run pytest tests/module/ticket/plan/question/review tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass.",
    "interface": "Module hscaffold.module.ticket.plan.question.review.review:\n- class PlanQuestionReview\n  - TICKET_FILE: ClassVar[str] = \"TICKET.md\"\n  - ANSWER_FROM: ClassVar[str] = \"a terminal\"\n  - QUESTION: ClassVar[str] = \"Your answer\"\n  - CONFIRM: ClassVar[str] = \"Apply this answer?\"\n  - UNCHANGED: ClassVar[str] = \"The plan is unchanged.\"\n  - APPLIED_EVENT: ClassVar[str] = \"Plan question applied: {key}: {edit}\"\n  - KEPT_EVENT: ClassVar[str] = \"Plan question kept: {key}: {reason}\"\n  - def __init__(self, root: Path, folder: Path, console: Optional[TerminalConsole] = None, detection: Optional[PlanQuestionDetection] = None, logger: Optional[Logger] = None) -> None: folder is the ticket's folder, which holds TICKET.md and PLAN.md\n  - def questions(self) -> List[PlanQuestion]: the questions of detection.questions(text of TICKET.md, TicketPlanFile(folder).tasks()), without those whose key has a KEPT_EVENT in TicketProgressFile(folder).events()\n  - def review(self, title: str) -> bool: True only when PLAN.md was written again. title is the title of the ticket, given to TicketPlanFile.write\n- Behaviour of review:\n  1. No question: nothing is printed, False.\n  2. No terminal (console.probe.is_interactive() is False) or an approved plan: PlanQuestionView.display_warning for each question, nothing read or written, False.\n  3. Else, one question at a time, in order, skipping one whose key is no longer in questions(): PlanQuestionView.display, then ChoicePrompt(console, QUESTION, ANSWER_FROM, the values of its options).\n     - add-covers: ChoicePrompt \"Task that covers it\" among the IDs of the plan. Edit text \"{task} covers {subject}.\"\n     - add-task: PlanTaskPrompt(console).draft(tasks, subject). Edit text \"{task} is added and covers {subject}.\"\n     - change-file: the task is the only one of question.task_ids, or a ChoicePrompt \"Task that changes it\" among them; then TextPrompt \"File to change\" with question.target as default. Edit text \"{task} also changes {path}.\", the path written with /\n     - keep: TextPrompt \"Reason\". Edit text \"The plan is kept as it is, and the reason goes to PROGRESS.md.\"\n     - other: TextPrompt QUESTION, then console.line(LineKind.INFORMATION, UNCHANGED), and nothing is written\n  4. A changed task list goes through PlanArrangement().arrange. SEGraphError or SEInvalidPlanTaskException is caught: console.line(LineKind.WARNING, \"The answer cannot be applied: {error.cause} {UNCHANGED}\") and the next question follows.\n  5. The edit text and each move are printed with console.text, then ConfirmPrompt(console, CONFIRM, ANSWER_FROM, default=False). Only ConfirmAnswer.YES writes: the plan with TicketPlanFile.write, so that its status is the awaiting one, then APPLIED_EVENT; or KEPT_EVENT alone for keep. Any other answer prints UNCHANGED.\n  6. SETerminalNonInteractiveError is caught: the question being asked and those left are printed with display_warning, and review returns whether the plan was already written.\n- It raises nothing of its own, never writes the approval line and never logs what the person typed.\n\nUsed classes:\n- hscaffold.module.ticket.plan.question.detection.detection.PlanQuestionDetection(root: Path, catalog: Optional[PlanQuestionCatalog] = None, app_config=None, logger=None), with questions(ticket: str, tasks: List[PlanTask]) -> List[PlanQuestion]. Options: requirement [add-task, add-covers, keep, other]; data-model and compose-file [change-file, keep, other]\n- hscaffold.module.ticket.plan.question.view.view.PlanQuestionView(console), with display(question) (\"Clarification (plan): {finding}\" then the numbered options) and display_warning(question) (one warning line that starts with \"clarification (plan) {finding}\")\n- hscaffold.module.ticket.plan.question.task.task.PlanTaskPrompt(console), with draft(tasks: List[PlanTask], requirement: str) -> PlanTask, which asks in order: title, agent, dependencies, files, what it does, how it is accepted\n- hscaffold.model.module.ticket.plan.question.question.PlanQuestion(kind, subject, finding, options, task_ids=[], target=None), key = f\"{kind.value} {subject}\"; enums PlanQuestionAnswer and PlanQuestionKind in hscaffold.model.module.ticket.plan.question.enums\n- hscaffold.model.module.ticket.plan.catalog.catalog.PlanQuestionCatalog(compose, data_model, image, requirements, storage), each a List[str]; patterns are matched with fnmatchcase against \"/\" + the path in lower case\n- Existing: TicketPlanFile, TicketProgressFile, PlanArrangement\n\nTest fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "Show the questions beside the plan view in TicketPlanning",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K12",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/planning.py"
    ],
    "brief": "Call PlanQuestionReview after the plan view in the flow of `hscaffold ticket plan`, so that the tests of tests/module/ticket/plan/question/test_planning.py pass and every existing test passes unchanged.\n\nSpecifications: UC-F5-02, steps 7 and 8 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), S-F5-02 (docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nAdd the private helper _present among the sync helpers and call it in the two places where plan() calls _show. Update the Notes of the class: the questions come after the view, never refuse and never change the exit code. Change nothing else: not the retry of the planner, not the messages, not TicketPlanFile, the gate or the command.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.planning, class TicketPlanning(TicketFlow). Its constructor, its class variables and async def plan(self, ticket_id: str) -> ExitCode do not change, nor does any exit code or exception. One new private helper:\n- def _present(self, row: RoadmapTicketRow, folder: Path, plan: TicketPlanFile) -> None: calls _show(row, folder, plan), then PlanQuestionReview(self.root, folder, self.console).review(row.title), and calls _show again when that returns True. plan() calls _present in the two places where it called _show: for a plan already awaiting approval, and after the plan and its progress are written.\n\nUsed class, hscaffold.module.ticket.plan.question.review.review.PlanQuestionReview(root: Path, folder: Path, console: Optional[TerminalConsole] = None, detection=None, logger=None), with review(title: str) -> bool, True only when PLAN.md was written again. With no terminal it prints one warning line per question, which holds \"clarification (plan) {finding}\". With a terminal it asks one question at a time: the answer is the value of an option (add-task, add-covers, change-file, keep, other), add-covers then asks for a task ID, keep asks for a reason, and \"Apply this answer?\" is confirmed with yes. Findings: \"No task covers {ID}.\", \"{tasks} changes storage ({paths}) and no task changes the data model page.\", \"{tasks} changes an image or a chart ({paths}) and no task changes the Compose file.\"\n\nPrompt of the planner, src/hscaffold/conf/templates/ticket/planner.md, holds one new rule: \"- List in `covers` the IDs of the requirements of the ticket page that the task meets, so that each one is covered by a task.\"\n\nTest fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.",
    "done_when": "`uv run pytest tests/module/ticket tests/command/ticket tests/convention -n 2`, `uv run mypy src` and `uv run ruff check src` pass, with no existing test changed.",
    "interface": "Module hscaffold.module.ticket.plan.planning, class TicketPlanning(TicketFlow). Its constructor, its class variables and async def plan(self, ticket_id: str) -> ExitCode do not change, nor does any exit code or exception. One new private helper:\n- def _present(self, row: RoadmapTicketRow, folder: Path, plan: TicketPlanFile) -> None: calls _show(row, folder, plan), then PlanQuestionReview(self.root, folder, self.console).review(row.title), and calls _show again when that returns True. plan() calls _present in the two places where it called _show: for a plan already awaiting approval, and after the plan and its progress are written.\n\nUsed class, hscaffold.module.ticket.plan.question.review.review.PlanQuestionReview(root: Path, folder: Path, console: Optional[TerminalConsole] = None, detection=None, logger=None), with review(title: str) -> bool, True only when PLAN.md was written again. With no terminal it prints one warning line per question, which holds \"clarification (plan) {finding}\". With a terminal it asks one question at a time: the answer is the value of an option (add-task, add-covers, change-file, keep, other), add-covers then asks for a task ID, keep asks for a reason, and \"Apply this answer?\" is confirmed with yes. Findings: \"No task covers {ID}.\", \"{tasks} changes storage ({paths}) and no task changes the data model page.\", \"{tasks} changes an image or a chart ({paths}) and no task changes the Compose file.\"\n\nPrompt of the planner, src/hscaffold/conf/templates/ticket/planner.md, holds one new rule: \"- List in `covers` the IDs of the requirements of the ticket page that the task meets, so that each one is covered by a task.\"\n\nTest fixture terminal, in tests/module/ticket/plan/question/conftest.py: a function terminal(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO] that gives a console whose input is the lines and whose output is the StringIO, 400 columns wide.",
    "wave": 5
  },
  {
    "id": "K21",
    "title": "README and graph of module/ticket: the plan questions",
    "agent": "doc-writer",
    "depends_on": [
      "K14",
      "K15",
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/module/ticket/.graphify/"
    ],
    "brief": "Update the README of src/hscaffold/module/ticket for the plan questions, with the readme skill (.claude/skills/readme/) and rule TKT-29 (docs/harness/rules/tkt-29.md).\n\n- Status note: the questions a plan raises are built. Remove them from what comes next.\n- Overview table and business logic: a plan that seems to miss something is asked about, never refused, and the exit code does not change.\n- Planning a ticket: a step after the view. Say how the requirements of the ticket are found, what counts as a change of storage or of an image or chart, when the data model question is not asked, what each answer does, that nothing is written without a confirmation that defaults to No, that the plan stays awaiting approval, that a kept question is recorded in PROGRESS.md and not raised again, and that without a terminal each question is a warning. Add the step to the Mermaid diagram.\n- Structure, files each class owns, public methods and configuration: plan/question/ with detection, view, task and review, and the section plan-questions of app.yaml.\n\nLink BR-F5-14 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), UC-F5-02 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) and UC-F5-03 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md). Keep what other tickets wrote there. Read the code before you write and state only what it does.\n\nThen redraw the graph: `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/ticket`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
