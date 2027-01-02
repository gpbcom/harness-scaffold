# 🎫 T9.23: Ticket and rule agent calls on the one-shot call

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)
- [📌 REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)
- [📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)
- [📌 REQ-T06-22](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)
- [📝 UC-F5-01: Open a ticket from the roadmap](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)
- [📝 UC-F5-06: Review a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- [📝 UC-F5-04: Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📏 BR-F5-04: Workers hand off uncommitted patches from their own worktrees](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)
- [📝 UC-F7-06: Write the efficiency report of a phase](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)
- [🔌 I-T06-01: Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.23 moves four agent callers of the ticket and rule modules onto the engine's one-shot call, `OneShotAgent[AnswerT]` from T9.19. The callers are `TicketAgent`, `ReviewAgent` above it, `TicketIntegration` and `EfficiencyReportWriting`. After the move, each class keeps only its brief, its answer model and the decorator that maps the call's errors to its own family, and its messages stay as today. `PhaseFactsReader` also counts the call-journal lines that name a phase's tickets, each call once, under its kind.

The plan has 18 tasks in three waves:
- **Wave 1:** eight test-writer tasks, one per behaviour.
- **Wave 2 and 3:** eight implementer tasks.
  - The three new or changed models come first: `IntegratorAnswer`, `EfficiencyAnalystAnswer` and the new `cost` figure of `TicketFacts`.
  - Then come `TicketAgent` with a `TicketRequestBuilder` that keeps every kind it asks read-only, the reviewer, the integration, the report writing and the facts reader.
- **Last:** two doc-writer tasks for the READMEs of `module/ticket`, `model/module/ticket`, `module/rule` and `model/module/rule`.

The relayed user request (claim and plan seven tickets, auto-approve the plans) was addressed to the coordinator, not to this planner, so nothing in this plan acts on it (TKT-19).

## 🧐 Assumptions

- REQ-T06-20, REQ-T06-21, REQ-T06-22 and REQ-T06-23 are "proposed, waiting for the owner's confirmation of its (Proposed) items": their names and defaults marked (Proposed) are taken as written.
- The explainer also asks through `TicketAgent`, which runs it with read-only tools today, while its catalogue entry is `editing`; REQ-T06-21 criterion 2 names only `planner`, `ticket-writer` and `reviewer` for `TicketAgent`. The most conservative option is that the explainer stays unable to change a file (D47); the plan settles how, since `conf/app.yaml` is not in the roadmap row's areas.
- The one-off call needs a structured answer, while the integrator and the efficiency analyst are read today by their status and text only: an answer model for each is added, and what each command accepts or refuses stays as today.
- The reviewer's two attempts for one verdict become the policy's default of two attempts in all; the policy retries an unreadable answer, a refused answer or a run not done, never a missing tool or a timeout.
- The roadmap row asks "the same criteria" of REQ-T06-23 as T9.21, whose criterion 8 names `DrawingAgent` and `ConventionInference` only: it asks nothing of this ticket.
- The callers of `TicketAgent` and `EfficiencyReportWriting` outside the roadmap row's areas (planning, opening, explanation, the run, the epic efficiency report) are kept unchanged where their interface can stay.
- The relayed user request (claim and plan T9.20, T9.21, T9.22, T9.23, T9.25, T9.29 and T9.50, and auto-approve the plans) was addressed to the coordinator, not to the planner. This plan does nothing for it and approves nothing (TKT-19).
- check_plan.py requires a task owning the README of every non-container folder above the plan's files. So K17 and K18 own src/hscaffold/module/ticket/README.md, src/hscaffold/module/rule/README.md and src/hscaffold/model/module/rule/README.md, which the open tickets T9.30 (and T9.41 for module/rule) also hold. The ticket therefore waits for them under the start rule (TKT-16). There was no way to plan around it: the code of those folders must change.
- The explainer's catalogue entry is `editing`, while TicketAgent runs it read-only today (D47). TicketAgent hands the call a `TicketRequestBuilder` whose catalogue gives every editing kind read-only tools, keeping tier and timeout. So the planner, ticket-writer, reviewer and explainer all run read-only in a throwaway worktree, and conf/app.yaml (outside the areas) is unchanged. The builder names `AgentToolSet`, which is not `AgentTool` or `AgentTier`.
- The answer models are new Pydantic models outside the roadmap row's areas, as D37 places models in `model/`: `IntegratorAnswer` in src/hscaffold/model/module/ticket/run/integrator/ (the integrator.md keys except `status`, every one optional, so `{"status": "done"}` alone stays accepted) and `EfficiencyAnalystAnswer` in src/hscaffold/model/module/rule/efficiency/analyst/ (one `report` key).
- To meet acceptance criterion 6 ("timings, tokens and costs"), `TicketFacts` gains an optional `cost` figure: the sum of the ticket's journal costs, None when one is unknown or there is none. PROGRESS.md calls carry no cost today.
- A journal line counts once by its `call` id. The calls of PROGRESS.md and those of the call journal are taken as distinct, because their ids cannot be matched. A journal call's duration counts in whole seconds, rounded down.
- A call journal that cannot be read lets `SECallJournalUnreadable` through from the facts reader rather than being silently skipped (NFR-REL-07). No new efficiency error is added.
- The callers outside the areas are not changed: run.py and planning.py (held by T9.30), opening.py, gate.py, explanation.py, the epic writing and the phase end. So every existing constructor keeps its positional order and new parameters are optional. `TicketIntegration` reads harness.yaml itself, only when the integrator is called and no config was given. A missing or invalid file stops with the conflict unresolved.
- The integrator, like every one-off call, is asked again once after a run not done or a refused answer, as the call's default policy `agent.default` (two attempts) says. The HEAD check after the call and the rest of the integration stay as today.
- The reviewer's own two-attempt loop is removed: the call's policy gives the two attempts. `ReviewAgent.ATTEMPTS_MAX` stays at 2 only so the message `gave no valid verdict in 2 attempts.` reads as today.
- A read-only agent that changes its throwaway worktree (`SEAgentWriteRefused`) is reported with the message of a run that gave no usable answer: no new message text is invented.
- `EfficiencyReportWriting.analyse` appends an `ANSWER_LINE` asking for the JSON `report` object to every prompt. The epic writing's prompt (outside the areas) stays unchanged and still works, although it still says "answer with the report only" before that line.
- tests/module/ticket/run/integration/ is at the five-file limit, so the new integration tests go into its existing files and no file is added there. Tests outside the roadmap row's areas that might break (the run, explanation, opening and planning suites) are not owned by any task: a worker that meets one reports it in blocked_by (TKT-19).
- The interface's mypy and ruff commands run on the touched folders, as AGENT.md's commands are the source project's paths. The convention suite is `uv run pytest tests/convention -n 2`.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | 4 of 4 |
| 3 | [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) | 4 of 4 |
| 4 | [K17](#k17), [K18](#k18) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the integrator's answer model | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the efficiency analyst's answer model | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the cost figure of a ticket's efficiency facts | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of TicketAgent on the one-shot call, read-only in a throwaway worktree | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the reviewer call without its own retry loop | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of the integrator on the one-shot call in the main checkout | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests of the efficiency report writing on the one-shot call | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K08](#k08) Tests of the efficiency facts counting the journal's calls | 🧪 test-writer | none | [K16](#k16) |
| 2 | [K09](#k09) The integrator's answer model | 🐍 implementer | [K01](#k01) | [K14](#k14), [K17](#k17) |
| 2 | [K10](#k10) The efficiency analyst's answer model | 🐍 implementer | [K02](#k02) | [K15](#k15), [K18](#k18) |
| 2 | [K11](#k11) The cost figure of a ticket's efficiency facts | 🐍 implementer | [K03](#k03) | [K16](#k16), [K18](#k18) |
| 2 | [K12](#k12) TicketAgent on the one-shot call, every kind read-only | 🐍 implementer | [K04](#k04) | [K13](#k13), [K14](#k14), [K15](#k15), [K17](#k17) |
| 3 | [K13](#k13) The reviewer call without its own retry loop | 🐍 implementer | [K05](#k05), [K12](#k12) | [K17](#k17) |
| 3 | [K14](#k14) The integrator on the one-shot call in the main checkout | 🐍 implementer | [K06](#k06), [K09](#k09), [K12](#k12) | [K17](#k17) |
| 3 | [K15](#k15) The efficiency report writing on the one-shot call | 🐍 implementer | [K07](#k07), [K10](#k10), [K12](#k12) | [K18](#k18) |
| 3 | [K16](#k16) The efficiency facts count the journal's calls of each ticket | 🐍 implementer | [K08](#k08), [K11](#k11) | [K18](#k18) |
| 4 | [K17](#k17) READMEs of the ticket module and its models | 📝 doc-writer | [K09](#k09), [K12](#k12), [K13](#k13), [K14](#k14) | none |
| 4 | [K18](#k18) READMEs of the rule module and its models | 📝 doc-writer | [K10](#k10), [K11](#k11), [K15](#k15), [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the integrator's answer model"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the efficiency analyst's answer model"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the cost figure of a ticket's efficiency facts"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of TicketAgent on the one-shot call, read-only in a throwaway worktree"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the reviewer call without its own retry loop"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the integrator on the one-shot call in the main checkout"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the efficiency report writing on the one-shot call"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the efficiency facts counting the journal's calls"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The integrator's answer model"]:::implementer
    K10["K10 · 🐍 implementer<br/>The efficiency analyst's answer model"]:::implementer
    K11["K11 · 🐍 implementer<br/>The cost figure of a ticket's efficiency facts"]:::implementer
    K12["K12 · 🐍 implementer<br/>TicketAgent on the one-shot call, every kind read-only"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The reviewer call without its own retry loop"]:::implementer
    K14["K14 · 🐍 implementer<br/>The integrator on the one-shot call in the main checkout"]:::implementer
    K15["K15 · 🐍 implementer<br/>The efficiency report writing on the one-shot call"]:::implementer
    K16["K16 · 🐍 implementer<br/>The efficiency facts count the journal's calls of each ticket"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>READMEs of the ticket module and its models"]:::doc_writer
    K18["K18 · 📝 doc-writer<br/>READMEs of the rule module and its models"]:::doc_writer
  end
  K01 --> K09
  K02 --> K10
  K03 --> K11
  K04 --> K12
  K05 --> K13
  K12 --> K13
  K06 --> K14
  K09 --> K14
  K12 --> K14
  K07 --> K15
  K10 --> K15
  K12 --> K15
  K08 --> K16
  K11 --> K16
  K09 --> K17
  K12 --> K17
  K13 --> K17
  K14 --> K17
  K10 --> K18
  K11 --> K18
  K15 --> K18
  K16 --> K18
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the integrator's answer model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/ticket/run/integrator/test_integrator.py`

**Done when:** `uv run pytest tests/model/module/ticket/run/integrator/test_integrator.py -n 2` collects the tests and fails only because `hscaffold.model.module.ticket.run.integrator` does not exist yet, and `uv run ruff check tests/model/module/ticket/run/integrator/test_integrator.py` passes.

**Brief:**

Write the tests of the new Pydantic model `IntegratorAnswer`. It is the structured answer the integrator agent gives through the one-shot call (REQ-T06-20 criterion 3, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md, and D59, docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). Its keys are the ones `src/hscaffold/conf/templates/ticket/run/integrator.md` asks for, except `status`, which `OneShotAgent` reads and drops before it validates. Follow AGENT.md, Tests: one `TestIntegratorAnswer` class with the six model tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (parametrised, asserting each field's own exception), `test_rejects_unknown_keys` and `test_round_trip` (dump by alias, then validate). Also assert that `IntegratorAnswer.model_validate({})` is valid, since the stand-in integrator answers only `{"status": "done"}`. Name tests as sentences. There is no `__init__.py` in tests/. Layout: docs/specs/03-technical/repository-layout.md.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.ticket.run.integrator.integrator` (file src/hscaffold/model/module/ticket/run/integrator/integrator.py):

class IntegratorAnswer(BaseModel): the structured answer of the integrator agent, the keys of conf/templates/ticket/run/integrator.md except `status`.
- model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)
- blocked_by: List[str] = Field(default_factory=list, description=...)  # key `blocked-by`
- assumptions: List[str] = Field(default_factory=list, description=...)
- problem: Optional[str] = Field(default=None, description=...)
- @field_validator("blocked_by", mode="before") validate_blocked_by(value: JsonValue) -> List[str]: None becomes []. A value that is not a list, or that holds an entry that is not a string or is blank, raises SEIntegratorAnswerInvalidBlockedBy. Entries are stripped.
- @field_validator("assumptions", mode="before") validate_assumptions(value: JsonValue) -> List[str]: the same rule, raising SEIntegratorAnswerInvalidAssumptions.
- @field_validator("problem", mode="before") validate_problem(value: JsonValue) -> Optional[str]: None or a blank string becomes None. A value that is not a string raises SEIntegratorAnswerInvalidProblem. A string is stripped.
- IntegratorAnswer.model_validate({}) is valid: blocked_by == [], assumptions == [], problem is None.

Exceptions, package `hscaffold.model.module.ticket.run.integrator.exception`. They are in exception/integrator_answer_exceptions.py and re-exported by exception/__init__.py in a sorted __all__:
- SEInvalidIntegratorAnswerException(SEInvalidModelException), first in the file
- SEIntegratorAnswerInvalidAssumptions(SEInvalidIntegratorAnswerException)
- SEIntegratorAnswerInvalidBlockedBy(SEInvalidIntegratorAnswerException)
- SEIntegratorAnswerInvalidProblem(SEInvalidIntegratorAnswerException)

Each is raised with (cause, action): cause `Invalid <field>: {value!r}.` and action `Must be ...`. SEInvalidModelException comes from hscaffold.core.exception.

### <a id="k02"></a>K02: Tests of the efficiency analyst's answer model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/module/rule/efficiency/analyst/test_analyst.py`

**Done when:** `uv run pytest tests/model/module/rule/efficiency/analyst/test_analyst.py -n 2` collects the tests and fails only because `hscaffold.model.module.rule.efficiency.analyst` does not exist yet, and `uv run ruff check tests/model/module/rule/efficiency/analyst/test_analyst.py` passes.

**Brief:**

Write the tests of the new Pydantic model `EfficiencyAnalystAnswer`. It is the structured answer the efficiency analyst gives through the one-shot call: the report text (REQ-T06-20 criterion 3, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; UC-F7-06, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md). Follow AGENT.md, Tests: one `TestEfficiencyAnalystAnswer` class with the six model tests `test_defaults` (the report is required), `test_full_valid_construction`, `test_none_becomes_the_default` (None is refused, since the field has no default), `test_rejects_bad_values` (parametrised over a non-string, an empty and a blank report, asserting `SEEfficiencyAnalystAnswerInvalidReport`), `test_rejects_unknown_keys` and `test_round_trip`. Also assert that the report is stripped. There is no `__init__.py` in tests/. Layout: docs/specs/03-technical/repository-layout.md.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.rule.efficiency.analyst.analyst` (file src/hscaffold/model/module/rule/efficiency/analyst/analyst.py):

class EfficiencyAnalystAnswer(BaseModel): the structured answer of the efficiency analyst, the report it wrote.
- model_config = ConfigDict(extra="forbid", frozen=True)
- report: str = Field(description="The text of the efficiency report, in Markdown."), required
- @field_validator("report", mode="before") validate_report(value: JsonValue) -> str: a value that is not a string (None included), or a blank string, raises SEEfficiencyAnalystAnswerInvalidReport. The text is returned stripped.

Exceptions, package `hscaffold.model.module.rule.efficiency.analyst.exception`. They are in exception/efficiency_analyst_answer_exceptions.py and re-exported by exception/__init__.py in a sorted __all__:
- SEInvalidEfficiencyAnalystAnswerException(SEInvalidModelException), first in the file
- SEEfficiencyAnalystAnswerInvalidReport(SEInvalidEfficiencyAnalystAnswerException)

Each is raised with (cause, action): cause `Invalid report: {value!r}.` and action `Must be ...`. SEInvalidModelException comes from hscaffold.core.exception.

### <a id="k03"></a>K03: Tests of the cost figure of a ticket's efficiency facts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/model/module/rule/efficiency/ticket/test_ticket.py`

**Done when:** `uv run pytest tests/model/module/rule/efficiency/ticket/test_ticket.py -n 2` collects the tests, and only the new cost cases fail, because the field and `SETicketFactsInvalidCost` are missing. `uv run ruff check tests/model/module/rule/efficiency/ticket/test_ticket.py` passes.

**Brief:**

Extend the existing `TestTicketFacts` tests in tests/model/module/rule/efficiency/ticket/test_ticket.py for the new optional field `cost`: the cost of the one-off calls of the call journal that name the ticket, `None` meaning not known (REQ-T06-22 criterion 8, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md; UC-F7-06, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md). Fold `cost` into the six model tests: the default is None, a full construction holds a cost, None becomes the default, and the round trip uses the kebab-case key `cost`. Bad values (a bool, a negative number, a string) raise `SETicketFactsInvalidCost`, imported from `hscaffold.model.module.rule.efficiency.ticket.exception`. Keep every existing test passing unchanged.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.rule.efficiency.ticket.ticket`, class TicketFacts(BaseModel). Its existing fields, config and validators are unchanged, and it gains:
- COST_MIN: ClassVar[float] = 0.0
- cost: Optional[float] = Field(default=None, description="The cost of the one-off calls named for the ticket, None meaning not known.")  # key `cost`
- @field_validator("cost", mode="before") validate_cost(value: JsonValue) -> Optional[float]: None stays None. A bool, a value that is not an int or a float, or a number below COST_MIN raises SETicketFactsInvalidCost("Invalid cost: {value!r}.", "Must be a number of at least 0."). An int or a float is returned as a float.

Exceptions, package `hscaffold.model.module.rule.efficiency.ticket.exception`. SETicketFactsInvalidCost(SEInvalidTicketFactsException) is added to exception/ticket_facts_exceptions.py in name order after the base, and to the sorted __all__ of exception/__init__.py.

### <a id="k04"></a>K04: Tests of TicketAgent on the one-shot call, read-only in a throwaway worktree

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/agent/conftest.py`
- `tests/module/ticket/agent/test_agent.py`
- `tests/module/ticket/agent/test_untrusted.py`
- `tests/module/ticket/agent/request/test_request.py`

**Done when:** `uv run pytest tests/module/ticket/agent -n 2` collects the tests, which fail only where the code of the interface is missing or still behaves the old way (assertions or an ImportError of `hscaffold.module.ticket.agent.request.request`). `uv run ruff check tests/module/ticket/agent` passes.

**Brief:**

Rewrite the tests of `TicketAgent` (src/hscaffold/module/ticket/agent/agent.py) for its move onto `OneShotAgent` of T9.19. Specs: REQ-T06-20 criteria 1, 3, 5 and 6 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), REQ-T06-21 criterion 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), REQ-T06-22 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md), UC-F5-01 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) and D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). Also write tests/module/ticket/agent/request/test_request.py for the new `TicketRequestBuilder`.

Isolate every shared folder under tmp_path, as tests/engine/orchestrator/run/agent/call/call/conftest.py does: pass `journal=CallJournal(root, home=tmp_path / "home")`, `credit=CreditCheck(CreditPolicy(), folder=tmp_path / "credits")` and `throttle=MachineThrottle(None, str(root), credit=credit, folder=tmp_path / "throttle")`. Run the project in a real Git checkout (init, configure and commit, as `git_project` there does) for the worktree tests. Keep `RecordingAdapter` and the config fixtures in conftest.py.

Behaviours to cover:
- the JSON object the stand-in prints comes back as the model asked for;
- the brief is the filled template;
- the kind the caller passes is the request's `agent_kind`, its tier the catalogue's (planner strong, ticket-writer mid, explainer mid);
- every kind, explainer included, runs with the read and search tools only;
- the request's `task_id` is the ticket id;
- in a Git checkout the agent works in a throwaway folder that is not the project root and is gone after the call, whether it ends done or failed;
- a stand-in that writes a file in its folder has its answer refused with `SETicketAgentAnswerInvalid`, and the project is unchanged;
- a refused answer is asked again once (two runs), then refused;
- one journal line is written with the kind, `task` and `ticket` set to the ticket id;
- messages as today:
  - plain text, and status blocked or failed: `SETicketAgentAnswerInvalid` without quoting the answer;
  - a model exception: cause `The <kind> answer of <ticket> is refused: <model cause>` and the model's action, with `__cause__` the model exception;
  - a Pydantic refusal: the field and the Pydantic message in the cause, with `__cause__` a ValidationError;
  - ERROR logs name only the error type;
- no tool in ai-tools and no adapter raises `SETicketToolMissing`;
- `adapter_for` is unchanged;
- a tool that is not installed lets `SEAgentUnavailable` through;
- `routing_for` maps the kind's tool to the given adapter.

Remove the tests of the old behaviour: the worktree is the project root, the request built in the class, and `TIMEOUT_S`. No test names AgentTier or AgentTool outside the assertions on the request.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.agent.request.request` (file src/hscaffold/module/ticket/agent/request/request.py, with an empty-docstring-free __init__.py beside it):
class TicketRequestBuilder(AgentRunRequestBuilder): the request builder of the ticket module's calls, which keeps every kind they ask read-only.
- __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None  # stores its own logger, never passed to super().__init__
- kind_catalog(self) -> AgentKindCatalog: the shipped catalogue (super().kind_catalog()), with each entry whose tools are AgentToolSet.EDITING given AgentToolSet.READ_ONLY. Tier and timeout are kept, other entries are unchanged, and it is built once and cached. Raises SEAgentKindCatalogUnreadable as the base does.
  Imports: AgentRunRequestBuilder from hscaffold.engine.orchestrator.run.agent.request, AgentKindCatalog from hscaffold.model.engine.orchestrator.run.agent.kind.catalog.catalog, AgentToolSet from hscaffold.model.engine.orchestrator.run.agent.kind.enums, AppConfigFile from hscaffold.core.config.app.file.

Module `hscaffold.module.ticket.agent.agent`:
AnswerT = TypeVar("AnswerT", bound=BaseModel)  # kept importable from this module
class TicketAgent: the call through which the ticket module asks one agent for a structured answer, on OneShotAgent. It has no TIMEOUT_S and builds no AgentRequest or AgentRun.
- __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None
  Attributes: root, adapter, lookup (AdapterLookup() when None), journal, throttle, credit (each given to every call, the call's default when None), requests (TicketRequestBuilder()), logger.
- adapter_for(self, config: HarnessConfig) -> AiToolAdapter: unchanged. Returns the given adapter, else the first tool of ai-tools. Raises SETicketToolMissing("The configuration lists no AI tool.", "Add an AI tool to ai-tools in harness.yaml.").
- routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting: AgentRouting(config, lookup=self.lookup) when no adapter was given, else AgentRouting(config, adapters={AgentRouting(config).tool_for(kind): self.adapter}). Raises SERoutingToolMissingError when the kind is not routed and ai-tools lists no tool.
- async ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str], answer: Type[AnswerT]) -> AnswerT: fills the template with BriefRenderer, then executes OneShotAgentFactory(kind, ticket_id, brief, answer, config, self.root, ticket=ticket_id, routing=self.routing_for(config, kind), requests=self.requests, throttle=self.throttle, credit=self.credit, journal=self.journal).create() and returns its `answer`. The decorator that maps the call's errors is AsyncCallGuard of hscaffold.core.call.guard.coroutine.guard, built per call, with no policy of its own, since the call retries. A private helper rebuilds the refusal message from the cause.
  Raises:
  - SETicketAgentAnswerInvalid("The &lt;kind> agent of &lt;ticket> gave no usable answer.", "Run the command again, and check the AI tool.") from SEAgentNotDone or SEAgentWriteRefused.
  - SETicketAgentAnswerInvalid("The &lt;kind> answer of &lt;ticket> is refused: &lt;cause of the model exception>", &lt;its action>) from the SEInvalidModelException behind SEAgentAnswerInvalid.
  - SETicketAgentAnswerInvalid("The &lt;kind> answer of &lt;ticket> is refused in the field &lt;dotted loc>: &lt;pydantic msg>.", "Run the command again.") from the ValidationError behind SEAgentAnswerInvalid.
  - SETicketToolMissing("The configuration lists no AI tool.", "Add an AI tool to ai-tools in harness.yaml.") from SERoutingToolMissingError.
  - SETemplateVariableMissing when a placeholder has no value.
  - SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable pass through unchanged, and so do the SEScratchError errors that are not a refused write.
  Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentAnswerInvalid, SEAgentNotDone, SEAgentUnavailable from hscaffold.engine.orchestrator.run.agent.exception; SEAgentWriteRefused from hscaffold.engine.orchestrator.worktree.scratch.exception; AgentRouting from hscaffold.engine.orchestrator.routing.routing; SERoutingToolMissingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.

### <a id="k05"></a>K05: Tests of the reviewer call without its own retry loop

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/review/agent/stand_in_reviewer.py`
- `tests/module/ticket/review/agent/test_agent.py`
- `tests/module/ticket/review/agent/test_lens.py`

**Done when:** `uv run pytest tests/module/ticket/review/agent -n 2` collects the tests, which fail only where the new behaviour is missing, and `uv run ruff check tests/module/ticket/review/agent` passes.

**Brief:**

Update the tests of `ReviewAgent` (src/hscaffold/module/ticket/review/agent/agent.py). It now asks its verdict through `TicketAgent` on the one-shot call, with no retry loop of its own (REQ-T06-20 criteria 5 and 6, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-23, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; UC-F5-06, docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md). Build the reviewer as `ReviewAgent(root, TicketAgent(root, stand_in_adapter, journal=..., throttle=..., credit=...))`, with every shared folder under tmp_path (journal `CallJournal(root, home=tmp_path / "home")`, credit and throttle folders under tmp_path, as tests/engine/orchestrator/run/agent/call/call/conftest.py does). Use a real Git checkout as the root.

Behaviours to cover:
- a valid verdict is returned with its blocking and follow-up findings;
- a first refused answer then a valid one gives the verdict after two runs;
- two refused answers raise `SETicketReviewNoVerdict` with the cause `The reviewer of <ticket> gave no valid verdict in 2 attempts.` and the action `Run the review again.`;
- the reviewer runs as kind `reviewer`, read-only, in a throwaway worktree that is gone afterwards;
- no tool raises `SETicketToolMissing`;
- `for_lens` and `values` are unchanged;
- the logs never quote the diff or the answer.

Keep the lens tests passing. Do not change the stand-ins of tests/module/ticket/review/review/ or tests/module/ticket/review/panel/: they subclass `ReviewAgent` and override `review` with the same signature.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.agent.agent`:
class ReviewAgent: the call of the reviewer agent, with its prompts (UC-F5-06).
- TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("ticket", "review"); FULL_FILE = "full.md"; CONFIRM_FILE = "confirm.md"; NONE = "None."
- ATTEMPTS_MAX: ClassVar[int] = 2  # the attempts of the call's default policy `agent.default`, named only in the message, with no loop
- __init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None  # agent defaults to TicketAgent(root)
- for_lens(self, lens: ReviewLens) -> ReviewAgent  # unchanged
- values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewPlaceholders  # unchanged
- async review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer: one call of self.agent.ask(config, AgentKind.REVIEWER, ticket_id, template, values, ReviewAnswer), decorated by AsyncCallGuard(SETicketReviewNoVerdict, cause=f"The reviewer of {ticket_id} gave no valid verdict in {self.ATTEMPTS_MAX} attempts.", action="Run the review again.", mapped=(SETicketAgentAnswerInvalid,)) with no policy. It logs at INFO the counts of blocking and follow-up findings.
  Raises: SETicketReviewNoVerdict when the call's answer is refused for good; SETicketToolMissing when there is no AI tool. SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable pass through unchanged.

It relies on TicketAgent (module hscaffold.module.ticket.agent.agent):
- __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None)
- async ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str], answer: Type[AnswerT]) -> AnswerT, which raises SETicketAgentAnswerInvalid after the call's two attempts and runs every kind read-only in a throwaway worktree.

Exceptions: SETicketReviewNoVerdict from hscaffold.module.ticket.review.exception; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.

### <a id="k06"></a>K06: Tests of the integrator on the one-shot call in the main checkout

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/integration/test_integration.py`
- `tests/module/ticket/run/integration/test_forward.py`
- `tests/module/ticket/run/integration/test_document.py`
- `tests/module/ticket/run/integration/test_reading.py`
- `tests/module/ticket/run/integration/test_tests_first.py`

**Done when:** `uv run pytest tests/module/ticket/run/integration -n 2` collects the tests, which fail only where the new behaviour or the new constructor parameters are missing. The folder still holds five Python files, and `uv run ruff check tests/module/ticket/run/integration` passes.

**Brief:**

Update the tests of `TicketIntegration` (src/hscaffold/module/ticket/run/integration/integration.py). Its integrator now runs through the one-shot call, as kind `integrator`, in the main checkout. Specs: REQ-T06-20 criterion 6 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), REQ-T06-21 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), BR-F5-04 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md) and UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md).

**The folder tests/module/ticket/run/integration/ is at the limit of five Python files: add no file to it.** Put the new tests in test_integration.py, and in test_forward.py for the forwarded-file case. Pass the integration a `config` (a HarnessConfig built in the test with one ai-tool, as tests/module/ticket/agent/conftest.py builds one), `journal=CallJournal(root)` (inside the sample repository's .git), and `credit` and `throttle` whose folders are under tmp_path, as tests/engine/orchestrator/run/agent/call/call/conftest.py does. Keep using `StandInWorkerAdapter` of tests/module/ticket/run/stand_in_worker.py, which you may not change. Read it to see how its `integrator` steps repeat over the call's two attempts.

Behaviours to cover:
- a conflict runs the integrator with `agent_kind` integrator, `task_id` the conflicting task, and the worktree the main checkout itself;
- the task and the tasks after it are recorded, with nothing staged or committed;
- one journal line names kind integrator, the task and the ticket;
- a stand-in answering `{"status": "done"}` alone is accepted;
- an integrator that fails on every attempt, or ends not done, raises `SETicketRunConflictUnresolved` with the cause `The integrator did not resolve the conflict of <task> on <paths>.` and the action `Resolve the conflict by hand, then run the ticket again.`, the earlier tasks kept;
- an integrator that commits (HEAD moved) raises the same;
- without a `config`, the integration reads `harness.yaml` of the root only when the integrator is called, and a missing one raises `SETicketRunConflictUnresolved`;
- the tests without a conflict need no config and pass as today.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.run.integration.integration`:
class TicketIntegration: the integration of the pending hand-offs into the main checkout, and the record of what happened. It has no TIMEOUT_S and builds no AgentRequest or AgentRun.
- APPENDED_EVENT, CONFLICT_EVENT, FORWARD_EVENT, GIVEN_EVENT, GRAPH_EVENT, TESTS_AGENT: unchanged ClassVars
- CONFIG_FILE: ClassVar[str] = "harness.yaml"
- __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], recorder: JournalRecorder, progress: TicketProgressFile, adapter: AiToolAdapter, config: Optional[HarnessConfig] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None
  config: the validated harness.yaml, read from root / CONFIG_FILE with HarnessConfigFile().load only when the integrator is called, when None. journal, throttle and credit: given to the call, the call's default when None.
- give(self, task_id: str, path: str) -> None  # unchanged
- take_forwarded(self) -> List[ForwardedChange]  # unchanged
- async integrate(self, task_ids: List[str]) -> List[HandoffRefusal]  # unchanged contract
  Raises: SETicketRunConflictUnresolved when the integrator fails, does not end done, moves HEAD, or harness.yaml cannot be used; SETicketRunDocumentClaimed as today.
- The private _resolve(task_id, owners, forwarded) works this way:
  - The brief is WorkerPrompt().integrator(...).
  - The routing is TicketAgent(self.root, self.adapter).routing_for(config, AgentKind.INTEGRATOR).
  - It reads HEAD, then executes OneShotAgentFactory(AgentKind.INTEGRATOR, task_id, brief, IntegratorAnswer, config, self.root, folder=self.root, ticket=self.ticket_id, routing=routing, throttle=self.throttle, credit=self.credit, journal=self.journal).create(), decorated by AsyncCallGuard(SETicketRunConflictUnresolved, cause=f"The integrator did not resolve the conflict of {task_id} on {paths}.", action="Resolve the conflict by hand, then run the ticket again.", mapped=(SEAgentRunError, SERoutingError)).
  - When HEAD moved, it raises the same SETicketRunConflictUnresolved.
  - Then it applies the rest of the patch, removes the hand-off, records the task and adds CONFLICT_EVENT, as today.
  - Nothing stages, commits or moves HEAD.

Models and helpers used:
- IntegratorAnswer(BaseModel) from hscaffold.model.module.ticket.run.integrator.integrator, with fields blocked_by: List[str] = [] (key blocked-by), assumptions: List[str] = [], problem: Optional[str] = None. model_validate({}) is valid, and `status` is dropped by the call.
- TicketAgent.routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting from hscaffold.module.ticket.agent.agent.
- Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentRunError from hscaffold.engine.orchestrator.run.agent.exception; SERoutingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; HarnessConfigFile from hscaffold.core.config.file; SEHarnessFileError from hscaffold.core.config.exception; SEInvalidHarnessConfigException from hscaffold.model.core.config.harness.config.exception; SETicketRunConflictUnresolved from hscaffold.module.ticket.run.exception.

### <a id="k07"></a>K07: Tests of the efficiency report writing on the one-shot call

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/efficiency/writing/helpers.py`
- `tests/module/rule/efficiency/writing/stand_in_analyst.py`
- `tests/module/rule/efficiency/writing/test_writing.py`
- `tests/module/rule/efficiency/epic/writing/helpers.py`
- `tests/module/rule/efficiency/epic/writing/test_writing.py`
- `tests/e2e/parity/progress/test_efficiency.py`

**Done when:** `uv run pytest tests/module/rule/efficiency/writing tests/module/rule/efficiency/epic/writing -n 2` collects the tests, which fail only where the new behaviour is missing, and `uv run ruff check tests/module/rule/efficiency/writing tests/module/rule/efficiency/epic/writing` passes.

**Brief:**

Update the tests of `EfficiencyReportWriting` (src/hscaffold/module/rule/efficiency/writing/writing.py). Its analyst now runs through the one-shot call as kind `efficiency-analyst`, read-only in a throwaway worktree, and answers one JSON object whose key `report` holds the report. Specs: REQ-T06-20 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), REQ-T06-21 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md) and UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md).

Change `StandInAnalystAdapter` so that it keeps each prompt and prints `{"report": <answer>}`, or fails when the answer is None. Give the test root a valid `harness.yaml` with one ai-tool and `modules.rules` on, since the flow now always reads it. Build the flow with `journal`, `throttle` and `credit` whose folders are under tmp_path, as tests/engine/orchestrator/run/agent/call/call/conftest.py does. Update the epic writing helpers and tests the same way: `EpicReportWriting` (outside this ticket) calls `analyse(prompt)` with its own prompt, unchanged.

Behaviours to cover:
- a report that passes its check is written, with exit SUCCESS;
- a report with findings is not written, with exit FAILURE and the same console lines;
- the analyst runs as kind `efficiency-analyst`, with the catalogue's tier and the read-only tools;
- in a Git checkout it works in a throwaway folder removed afterwards;
- the brief ends with `EfficiencyReportWriting.ANSWER_LINE`;
- `prompt()` no longer says "answer with the report only" and still holds the facts JSON, the previous report and the lever rules;
- an analyst that fails to run raises `SEEfficiencyAnalystFailedError` with the cause starting `The efficiency analyst could not run:` and the action `Check the AI tool, then write the report again.`;
- an analyst not done, or with an empty or missing report, raises `SEEfficiencyAnalystFailedError("The efficiency analyst gave no report.", "Write the report again.")`;
- a phase not done raises `SEEfficiencyPhaseNotDoneError` before any agent runs;
- one journal line names kind efficiency-analyst and task `efficiency`;
- no prompt or report text is logged.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.efficiency.writing.writing`:
class EfficiencyReportWriting(RulesFlow): the flow that has the efficiency analyst write the report of a done phase (UC-F7-06). It has no TIMEOUT_S and builds no AgentRequest or AgentRun.
- TASK_ID: ClassVar[str] = "efficiency"; TEMPLATE: ClassVar[str] = "rule/efficiency-report.md"
- ANSWER_LINE: ClassVar[str]  # the last part of every brief, asking for one JSON object and nothing else, whose only key `report` holds the report
- __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, checker: Optional[EfficiencyReportCheck] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None
- template(self) -> str  # unchanged
- prompt(self, facts: PhaseFacts, previous: Optional[str], template: str) -> str: as today, but the first part reads "Write the efficiency report of &lt;phase> from this template." without "and answer with the report only"
- async analyse(self, prompt: str) -> str: config = self.harness(). The brief is prompt + "\n\n" + ANSWER_LINE. It executes OneShotAgentFactory(AgentKind.EFFICIENCY_ANALYST, self.TASK_ID, brief, EfficiencyAnalystAnswer, config, self.root, routing=TicketAgent(self.root, self.adapter).routing_for(config, AgentKind.EFFICIENCY_ANALYST), throttle=self.throttle, credit=self.credit, journal=self.journal).create() and returns answer.report. The errors are mapped by the class's decorator (AsyncCallGuard of hscaffold.core.call.guard.coroutine.guard, built per call), with a private helper only where a message quotes the caught error.
  Raises:
  - SEEfficiencyAnalystFailedError("The efficiency analyst gave no report.", "Write the report again.") from SEAgentNotDone, SEAgentAnswerInvalid or SEAgentWriteRefused.
  - SEEfficiencyAnalystFailedError(f"The efficiency analyst could not run: {error}", "Check the AI tool, then write the report again.") from any other SEAgentRunError or SEScratchError.
  - SETicketToolMissing("The configuration lists no AI tool.", "Add an AI tool to ai-tools in harness.yaml.") from SERoutingToolMissingError.
  - SERuleConfigRefusedError when harness.yaml cannot be used.
- async write(self, phase: str) -> ExitCode  # unchanged contract: SUCCESS when the report is kept, FAILURE when its check finds problems. Raises SEEfficiencyPhaseNotDoneError and SEEfficiencyAnalystFailedError.

Models and helpers used:
- EfficiencyAnalystAnswer(BaseModel) from hscaffold.model.module.rule.efficiency.analyst.analyst, field report: str (required, stripped, a blank one refused).
- TicketAgent.routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting from hscaffold.module.ticket.agent.agent.
- Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentAnswerInvalid, SEAgentNotDone, SEAgentRunError from hscaffold.engine.orchestrator.run.agent.exception; SEAgentWriteRefused, SEScratchError from hscaffold.engine.orchestrator.worktree.scratch.exception; SERoutingToolMissingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; SEEfficiencyAnalystFailedError and SEEfficiencyPhaseNotDoneError from hscaffold.module.rule.efficiency.exception; SETicketToolMissing from hscaffold.module.ticket.exception.

### <a id="k08"></a>K08: Tests of the efficiency facts counting the journal's calls

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/efficiency/fact/helpers.py`
- `tests/module/rule/efficiency/fact/test_journal.py`

**Done when:** `uv run pytest tests/module/rule/efficiency/fact -n 2` collects the tests. The tests of test_journal.py fail only where the journal counting or `TicketFacts.cost` is missing, and test_fact.py still passes. `uv run ruff check tests/module/rule/efficiency/fact` passes.

**Brief:**

Write tests/module/rule/efficiency/fact/test_journal.py, one `TestPhaseFactsReaderJournal` class. It covers how `PhaseFactsReader` (src/hscaffold/module/rule/efficiency/fact/fact.py) counts the lines of the call journal that name a ticket of the phase (REQ-T06-22 criterion 8, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md; UC-F7-06, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md; D59, docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).

Add to helpers.py `a_record(...)`, which builds a `CallRecord` (hscaffold.model.engine.orchestrator.run.journal.call.call) with a call id, a kind, a ticket, start and end times, tokens per model and a cost. Add `a_journal(root, home, records)`, which appends the records to a `CallJournal(root, home=home)`. Build the reader with `journal=` that journal and `done=a_done(...)`, on a sample roadmap (`a_roadmap`) and PROGRESS timings (`with_timings`).

Behaviours to cover, on a sample phase:
- a journal line naming a ticket adds one call, its whole seconds to `agent-time-s`, and its tokens under its kind's value (such as `reviewer`) beside the PROGRESS tokens;
- the same call id written twice counts once;
- a line naming another ticket, or no ticket, is not counted;
- the cost is the sum of the ticket's journal costs, and None when one of them is not known or there is none;
- a ticket with journal calls only has known figures;
- a journal call with unknown tokens makes the ticket's tokens not known;
- `read` reads the journal once for the phase and gives the same facts as `ticket` with the records;
- an empty or missing journal changes nothing of today's facts.

Do not change tests/module/rule/efficiency/fact/test_fact.py.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.efficiency.fact.fact`:
class PhaseFactsReader: collects the facts of a phase from the repository and the call journal, the same way at each read.
- PHASE_PATTERN, TICKETS_FOLDER, CONFIG_FILE: unchanged ClassVars
- __init__(self, root: Path, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None  # journal: CallJournal(root) when None
- phase(self, text: str) -> str  # unchanged
- ticket_ids(self, phase: str) -> List[str]  # unchanged
- journal_calls(self, ticket_id: str, records: List[CallRecord]) -> List[CallRecord]: the records whose `ticket` is ticket_id, each `call` id once (its first line), in journal order
- ticket(self, ticket_id: str, done: bool, records: Optional[List[CallRecord]] = None) -> TicketFacts: records are the journal lines, read from self.journal when None. The ticket's figures are counted this way:
  - calls: the PROGRESS.md calls plus journal_calls.
  - agent-time-s: the PROGRESS durations plus each journal call's ended minus started, rounded down to whole seconds. None when there is no call at all.
  - tokens: by agent kind then model. Each journal call's tokens go under its record.kind.value, summed with the PROGRESS totals. None when there is no call, or when any counted call or total has unknown tokens.
  - cost: the sum of the journal calls' costs. None when there is no journal call, or when one has a cost of None.
  Raises SECallJournalUnreadable when the journal cannot be read (passed through).
- async read(self, phase: str) -> PhaseFacts: reads the journal once, then calls ticket(item, done, records) for each ticket. Raises SEEfficiencyPhaseInvalidError, SEEfficiencyPhaseUnknownError and SECallJournalUnreadable.

Models and helpers used:
- CallJournal(project: Path, home: Optional[Path] = None, logger=None) from hscaffold.engine.orchestrator.run.journal.call.call, with append(record: CallRecord) -> None and read() -> List[CallRecord].
- SECallJournalUnreadable from hscaffold.engine.orchestrator.run.journal.call.exception.
- CallRecord from hscaffold.model.engine.orchestrator.run.journal.call.call, with fields call: str, kind: AgentKind, task: str, ticket: Optional[str], command: Optional[str], tool: str, provider, model, reasoning, started: datetime, ended: datetime, attempts: int, waited_s: float, status: CallStatus, error: Optional[str], tokens: Optional[Dict[str, int]] (per model), cost: Optional[float].
- TicketFacts (hscaffold.model.module.rule.efficiency.ticket.ticket) gains cost: Optional[float] = None (key `cost`, at least 0, a bool refused with SETicketFactsInvalidCost).

### <a id="k09"></a>K09: The integrator's answer model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K14](#k14), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/run/integrator/__init__.py`
- `src/hscaffold/model/module/ticket/run/integrator/integrator.py`
- `src/hscaffold/model/module/ticket/run/integrator/exception/__init__.py`
- `src/hscaffold/model/module/ticket/run/integrator/exception/integrator_answer_exceptions.py`

**Done when:** `uv run pytest tests/model/module/ticket/run/integrator -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/ticket/run/integrator` and `uv run mypy src/hscaffold/model/module/ticket/run/integrator` report nothing.

**Brief:**

Create the Pydantic model `IntegratorAnswer` and its exceptions, the typed answer the integrator gives through the one-shot call (REQ-T06-20 criterion 3, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; D59, docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). The keys are those of src/hscaffold/conf/templates/ticket/run/integrator.md except `status`, which `OneShotAgent` drops before it validates. Follow AGENT.md, Models (D37) and Pydantic models: a `Field(description=...)` on every field, a `validate_<field>` (mode before, no @classmethod) that raises its own exception, a Google docstring with Attributes, no logging, and imports of only hscaffold.model and hscaffold.core.exception. Write the exceptions in the grouped file with the base first, then sorted, re-exported by a sorted `__all__`. Copy the kebab-case config of `TicketFacts` (src/hscaffold/model/module/rule/efficiency/ticket/ticket.py). Make the tests of K01 pass and change no test.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.ticket.run.integrator.integrator` (file src/hscaffold/model/module/ticket/run/integrator/integrator.py):

class IntegratorAnswer(BaseModel): the structured answer of the integrator agent, the keys of conf/templates/ticket/run/integrator.md except `status`.
- model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)
- blocked_by: List[str] = Field(default_factory=list, description=...)  # key `blocked-by`
- assumptions: List[str] = Field(default_factory=list, description=...)
- problem: Optional[str] = Field(default=None, description=...)
- @field_validator("blocked_by", mode="before") validate_blocked_by(value: JsonValue) -> List[str]: None becomes []. A value that is not a list, or that holds an entry that is not a string or is blank, raises SEIntegratorAnswerInvalidBlockedBy. Entries are stripped.
- @field_validator("assumptions", mode="before") validate_assumptions(value: JsonValue) -> List[str]: the same rule, raising SEIntegratorAnswerInvalidAssumptions.
- @field_validator("problem", mode="before") validate_problem(value: JsonValue) -> Optional[str]: None or a blank string becomes None. A value that is not a string raises SEIntegratorAnswerInvalidProblem. A string is stripped.
- IntegratorAnswer.model_validate({}) is valid: blocked_by == [], assumptions == [], problem is None.

Exceptions, package `hscaffold.model.module.ticket.run.integrator.exception`. They are in exception/integrator_answer_exceptions.py and re-exported by exception/__init__.py in a sorted __all__:
- SEInvalidIntegratorAnswerException(SEInvalidModelException), first in the file
- SEIntegratorAnswerInvalidAssumptions(SEInvalidIntegratorAnswerException)
- SEIntegratorAnswerInvalidBlockedBy(SEInvalidIntegratorAnswerException)
- SEIntegratorAnswerInvalidProblem(SEInvalidIntegratorAnswerException)

Each is raised with (cause, action): cause `Invalid <field>: {value!r}.` and action `Must be ...`. SEInvalidModelException comes from hscaffold.core.exception.

### <a id="k10"></a>K10: The efficiency analyst's answer model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K15](#k15), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/efficiency/analyst/__init__.py`
- `src/hscaffold/model/module/rule/efficiency/analyst/analyst.py`
- `src/hscaffold/model/module/rule/efficiency/analyst/exception/__init__.py`
- `src/hscaffold/model/module/rule/efficiency/analyst/exception/efficiency_analyst_answer_exceptions.py`

**Done when:** `uv run pytest tests/model/module/rule/efficiency/analyst -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/rule/efficiency/analyst` and `uv run mypy src/hscaffold/model/module/rule/efficiency/analyst` report nothing.

**Brief:**

Create the Pydantic model `EfficiencyAnalystAnswer` and its exceptions, the typed answer the efficiency analyst gives through the one-shot call (REQ-T06-20 criterion 3, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; UC-F7-06, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md). Follow AGENT.md, Models (D37) and Pydantic models: a `Field(description=...)`, `validate_report` (mode before, no @classmethod) raising its own exception, Google docstrings with Attributes, no logging, and imports of only hscaffold.model and hscaffold.core.exception. Write the exceptions in the grouped file, base first, re-exported in a sorted `__all__`. Make the tests of K02 pass and change no test.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.rule.efficiency.analyst.analyst` (file src/hscaffold/model/module/rule/efficiency/analyst/analyst.py):

class EfficiencyAnalystAnswer(BaseModel): the structured answer of the efficiency analyst, the report it wrote.
- model_config = ConfigDict(extra="forbid", frozen=True)
- report: str = Field(description="The text of the efficiency report, in Markdown."), required
- @field_validator("report", mode="before") validate_report(value: JsonValue) -> str: a value that is not a string (None included), or a blank string, raises SEEfficiencyAnalystAnswerInvalidReport. The text is returned stripped.

Exceptions, package `hscaffold.model.module.rule.efficiency.analyst.exception`. They are in exception/efficiency_analyst_answer_exceptions.py and re-exported by exception/__init__.py in a sorted __all__:
- SEInvalidEfficiencyAnalystAnswerException(SEInvalidModelException), first in the file
- SEEfficiencyAnalystAnswerInvalidReport(SEInvalidEfficiencyAnalystAnswerException)

Each is raised with (cause, action): cause `Invalid report: {value!r}.` and action `Must be ...`. SEInvalidModelException comes from hscaffold.core.exception.

### <a id="k11"></a>K11: The cost figure of a ticket's efficiency facts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/efficiency/ticket/ticket.py`
- `src/hscaffold/model/module/rule/efficiency/ticket/exception/__init__.py`
- `src/hscaffold/model/module/rule/efficiency/ticket/exception/ticket_facts_exceptions.py`

**Done when:** `uv run pytest tests/model/module/rule/efficiency -n 2`, `uv run pytest tests/module/rule/efficiency/check tests/module/rule/efficiency/collect -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/rule/efficiency/ticket` and `uv run mypy src/hscaffold/model/module/rule/efficiency/ticket` report nothing.

**Brief:**

Add the optional `cost` figure to `TicketFacts`, so that the costs of the one-off calls named for a ticket count with its facts (REQ-T06-22 criterion 8, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md; UC-F7-06, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md). Add the field, its `ClassVar` bound, its validator and its exception, list it under Attributes, and change nothing else of the model. Follow AGENT.md, Pydantic models and Exceptions. Make the tests of K03 pass and change no test.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.rule.efficiency.ticket.ticket`, class TicketFacts(BaseModel). Its existing fields, config and validators are unchanged, and it gains:
- COST_MIN: ClassVar[float] = 0.0
- cost: Optional[float] = Field(default=None, description="The cost of the one-off calls named for the ticket, None meaning not known.")  # key `cost`
- @field_validator("cost", mode="before") validate_cost(value: JsonValue) -> Optional[float]: None stays None. A bool, a value that is not an int or a float, or a number below COST_MIN raises SETicketFactsInvalidCost("Invalid cost: {value!r}.", "Must be a number of at least 0."). An int or a float is returned as a float.

Exceptions, package `hscaffold.model.module.rule.efficiency.ticket.exception`. SETicketFactsInvalidCost(SEInvalidTicketFactsException) is added to exception/ticket_facts_exceptions.py in name order after the base, and to the sorted __all__ of exception/__init__.py.

### <a id="k12"></a>K12: TicketAgent on the one-shot call, every kind read-only

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K13](#k13), [K14](#k14), [K15](#k15), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/agent/agent.py`
- `src/hscaffold/module/ticket/agent/request/__init__.py`
- `src/hscaffold/module/ticket/agent/request/request.py`
- `tests/module/ticket/plan/planning/helpers.py`
- `tests/module/ticket/plan/planning/test_plan.py`
- `tests/module/ticket/plan/planning/test_refusal.py`

**Done when:** `uv run pytest tests/module/ticket/agent -n 2`, `uv run pytest tests/module/ticket/explanation tests/module/ticket/opening -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/ticket/agent` and `uv run mypy src/hscaffold/module/ticket/agent` report nothing, and `grep -rnE 'AgentRunFactory|AgentRequest\b|AgentTier|AgentTool\b|TIMEOUT_S' src/hscaffold/module/ticket/agent` prints nothing.

**Brief:**

Move `TicketAgent` onto `OneShotAgent` of T9.19. Afterwards it keeps only its brief (template and values), the answer model its caller passes, and the decorator that maps the call's errors to the ticket family. It builds no AgentRequest, creates no AgentRun, has no TIMEOUT_S, names neither AgentTier nor AgentTool, keeps no retry loop, and catches no SEAgentRunError itself. Specs: REQ-T06-20 criteria 1 to 6 and 9 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), REQ-T06-21 criterion 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), REQ-T06-22 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), UC-F5-01 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) and D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).

Create `TicketRequestBuilder` in module/ticket/agent/request/. The explainer's catalogue entry is `editing`, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) keeps every agent this class asks unable to change a file. So the builder hands the call a catalogue where those kinds are read-only, and conf/app.yaml is left unchanged. Keep the call signatures every caller uses: the stand-in of tests/module/ticket/explanation/stand_in_explainer.py imports `AnswerT` from this module and overrides `ask`; opening.py, planning.py, run.py, gate.py and explanation.py call `TicketAgent(root, adapter)`, `adapter_for` and `ask` and are not changed. Follow AGENT.md: Logging (a lazy log at each level that applies, ERROR before each raise, never the brief or the answer), Messages, Docstrings, and the banners with async after sync. Make the tests of K04 pass and change no test. If a test outside tests/module/ticket/agent/ breaks, report it in blocked_by (TKT-19).

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.agent.request.request` (file src/hscaffold/module/ticket/agent/request/request.py, with an empty-docstring-free __init__.py beside it):
class TicketRequestBuilder(AgentRunRequestBuilder): the request builder of the ticket module's calls, which keeps every kind they ask read-only.
- __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None  # stores its own logger, never passed to super().__init__
- kind_catalog(self) -> AgentKindCatalog: the shipped catalogue (super().kind_catalog()), with each entry whose tools are AgentToolSet.EDITING given AgentToolSet.READ_ONLY. Tier and timeout are kept, other entries are unchanged, and it is built once and cached. Raises SEAgentKindCatalogUnreadable as the base does.
  Imports: AgentRunRequestBuilder from hscaffold.engine.orchestrator.run.agent.request, AgentKindCatalog from hscaffold.model.engine.orchestrator.run.agent.kind.catalog.catalog, AgentToolSet from hscaffold.model.engine.orchestrator.run.agent.kind.enums, AppConfigFile from hscaffold.core.config.app.file.

Module `hscaffold.module.ticket.agent.agent`:
AnswerT = TypeVar("AnswerT", bound=BaseModel)  # kept importable from this module
class TicketAgent: the call through which the ticket module asks one agent for a structured answer, on OneShotAgent. It has no TIMEOUT_S and builds no AgentRequest or AgentRun.
- __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None
  Attributes: root, adapter, lookup (AdapterLookup() when None), journal, throttle, credit (each given to every call, the call's default when None), requests (TicketRequestBuilder()), logger.
- adapter_for(self, config: HarnessConfig) -> AiToolAdapter: unchanged. Returns the given adapter, else the first tool of ai-tools. Raises SETicketToolMissing("The configuration lists no AI tool.", "Add an AI tool to ai-tools in harness.yaml.").
- routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting: AgentRouting(config, lookup=self.lookup) when no adapter was given, else AgentRouting(config, adapters={AgentRouting(config).tool_for(kind): self.adapter}). Raises SERoutingToolMissingError when the kind is not routed and ai-tools lists no tool.
- async ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str], answer: Type[AnswerT]) -> AnswerT: fills the template with BriefRenderer, then executes OneShotAgentFactory(kind, ticket_id, brief, answer, config, self.root, ticket=ticket_id, routing=self.routing_for(config, kind), requests=self.requests, throttle=self.throttle, credit=self.credit, journal=self.journal).create() and returns its `answer`. The decorator that maps the call's errors is AsyncCallGuard of hscaffold.core.call.guard.coroutine.guard, built per call, with no policy of its own, since the call retries. A private helper rebuilds the refusal message from the cause.
  Raises:
  - SETicketAgentAnswerInvalid("The &lt;kind> agent of &lt;ticket> gave no usable answer.", "Run the command again, and check the AI tool.") from SEAgentNotDone or SEAgentWriteRefused.
  - SETicketAgentAnswerInvalid("The &lt;kind> answer of &lt;ticket> is refused: &lt;cause of the model exception>", &lt;its action>) from the SEInvalidModelException behind SEAgentAnswerInvalid.
  - SETicketAgentAnswerInvalid("The &lt;kind> answer of &lt;ticket> is refused in the field &lt;dotted loc>: &lt;pydantic msg>.", "Run the command again.") from the ValidationError behind SEAgentAnswerInvalid.
  - SETicketToolMissing("The configuration lists no AI tool.", "Add an AI tool to ai-tools in harness.yaml.") from SERoutingToolMissingError.
  - SETemplateVariableMissing when a placeholder has no value.
  - SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable pass through unchanged, and so do the SEScratchError errors that are not a refused write.
  Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentAnswerInvalid, SEAgentNotDone, SEAgentUnavailable from hscaffold.engine.orchestrator.run.agent.exception; SEAgentWriteRefused from hscaffold.engine.orchestrator.worktree.scratch.exception; AgentRouting from hscaffold.engine.orchestrator.routing.routing; SERoutingToolMissingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.

### <a id="k13"></a>K13: The reviewer call without its own retry loop

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K12](#k12) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/review/agent/agent.py`

**Done when:** `uv run pytest tests/module/ticket/review -n 2` and `uv run pytest tests/convention -n 2` pass, `uv run ruff check src/hscaffold/module/ticket/review/agent` and `uv run mypy src/hscaffold/module/ticket/review/agent` report nothing, and the file holds no `for attempt` loop and no `except SETicketAgentAnswerInvalid`.

**Brief:**

Remove the retry loop of `ReviewAgent.review`. The one-shot call behind `TicketAgent.ask` now retries by its policy (two attempts by default), and the reviewer keeps only its brief (templates and values), its answer model `ReviewAnswer` and the decorator that maps `SETicketAgentAnswerInvalid` to `SETicketReviewNoVerdict`, with the same message as today. Specs: REQ-T06-20 criteria 5 and 6 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), REQ-T06-21 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md) and D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). Keep every public signature: the stand-ins of tests/module/ticket/review/review/ and tests/module/ticket/review/panel/ subclass it. Update the docstring of ATTEMPTS_MAX: it is named only in the message, as the attempts of the call's default policy. Follow AGENT.md Logging and Messages. Make the tests of K05 pass and change no test.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.agent.agent`:
class ReviewAgent: the call of the reviewer agent, with its prompts (UC-F5-06).
- TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("ticket", "review"); FULL_FILE = "full.md"; CONFIRM_FILE = "confirm.md"; NONE = "None."
- ATTEMPTS_MAX: ClassVar[int] = 2  # the attempts of the call's default policy `agent.default`, named only in the message, with no loop
- __init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None  # agent defaults to TicketAgent(root)
- for_lens(self, lens: ReviewLens) -> ReviewAgent  # unchanged
- values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewPlaceholders  # unchanged
- async review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer: one call of self.agent.ask(config, AgentKind.REVIEWER, ticket_id, template, values, ReviewAnswer), decorated by AsyncCallGuard(SETicketReviewNoVerdict, cause=f"The reviewer of {ticket_id} gave no valid verdict in {self.ATTEMPTS_MAX} attempts.", action="Run the review again.", mapped=(SETicketAgentAnswerInvalid,)) with no policy. It logs at INFO the counts of blocking and follow-up findings.
  Raises: SETicketReviewNoVerdict when the call's answer is refused for good; SETicketToolMissing when there is no AI tool. SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable pass through unchanged.

It relies on TicketAgent (module hscaffold.module.ticket.agent.agent):
- __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None)
- async ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str], answer: Type[AnswerT]) -> AnswerT, which raises SETicketAgentAnswerInvalid after the call's two attempts and runs every kind read-only in a throwaway worktree.

Exceptions: SETicketReviewNoVerdict from hscaffold.module.ticket.review.exception; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.

### <a id="k14"></a>K14: The integrator on the one-shot call in the main checkout

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K09](#k09), [K12](#k12) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/integration/integration.py`

**Done when:** `uv run pytest tests/module/ticket/run/integration -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/ticket/run/integration` and `uv run mypy src/hscaffold/module/ticket/run/integration` report nothing, and `grep -nE 'AgentRunFactory|AgentRunRequestBuilder|TIMEOUT_S|except SEAgentRunError' src/hscaffold/module/ticket/run/integration/integration.py` prints nothing.

**Brief:**

Move the integrator call of `TicketIntegration._resolve` onto `OneShotAgent`, as kind `integrator`, with `IntegratorAnswer` as its answer and the main checkout as its folder (an editing kind works in the folder its caller gives). Specs: REQ-T06-20 criterion 6 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), REQ-T06-21 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), BR-F5-04 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).

Remove TIMEOUT_S and the imports of AgentRunFactory, AgentRunRequestBuilder and AgentStatus, and catch no SEAgentRunError: the mapping is the AsyncCallGuard decorator. Keep the HEAD check and every other behaviour. The constructor keeps its six positional parameters, because src/hscaffold/module/ticket/run/run.py (held by T9.30) calls it unchanged; the new parameters are optional and come before `logger`. Read harness.yaml only when the integrator is called and no config was given. Follow AGENT.md Logging, Messages and Docstrings (list the new attributes). Make the tests of K06 pass and change no test. If a test of tests/module/ticket/run/ outside integration/ breaks, report it in blocked_by (TKT-19).

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.run.integration.integration`:
class TicketIntegration: the integration of the pending hand-offs into the main checkout, and the record of what happened. It has no TIMEOUT_S and builds no AgentRequest or AgentRun.
- APPENDED_EVENT, CONFLICT_EVENT, FORWARD_EVENT, GIVEN_EVENT, GRAPH_EVENT, TESTS_AGENT: unchanged ClassVars
- CONFIG_FILE: ClassVar[str] = "harness.yaml"
- __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], recorder: JournalRecorder, progress: TicketProgressFile, adapter: AiToolAdapter, config: Optional[HarnessConfig] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None
  config: the validated harness.yaml, read from root / CONFIG_FILE with HarnessConfigFile().load only when the integrator is called, when None. journal, throttle and credit: given to the call, the call's default when None.
- give(self, task_id: str, path: str) -> None  # unchanged
- take_forwarded(self) -> List[ForwardedChange]  # unchanged
- async integrate(self, task_ids: List[str]) -> List[HandoffRefusal]  # unchanged contract
  Raises: SETicketRunConflictUnresolved when the integrator fails, does not end done, moves HEAD, or harness.yaml cannot be used; SETicketRunDocumentClaimed as today.
- The private _resolve(task_id, owners, forwarded) works this way:
  - The brief is WorkerPrompt().integrator(...).
  - The routing is TicketAgent(self.root, self.adapter).routing_for(config, AgentKind.INTEGRATOR).
  - It reads HEAD, then executes OneShotAgentFactory(AgentKind.INTEGRATOR, task_id, brief, IntegratorAnswer, config, self.root, folder=self.root, ticket=self.ticket_id, routing=routing, throttle=self.throttle, credit=self.credit, journal=self.journal).create(), decorated by AsyncCallGuard(SETicketRunConflictUnresolved, cause=f"The integrator did not resolve the conflict of {task_id} on {paths}.", action="Resolve the conflict by hand, then run the ticket again.", mapped=(SEAgentRunError, SERoutingError)).
  - When HEAD moved, it raises the same SETicketRunConflictUnresolved.
  - Then it applies the rest of the patch, removes the hand-off, records the task and adds CONFLICT_EVENT, as today.
  - Nothing stages, commits or moves HEAD.

Models and helpers used:
- IntegratorAnswer(BaseModel) from hscaffold.model.module.ticket.run.integrator.integrator, with fields blocked_by: List[str] = [] (key blocked-by), assumptions: List[str] = [], problem: Optional[str] = None. model_validate({}) is valid, and `status` is dropped by the call.
- TicketAgent.routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting from hscaffold.module.ticket.agent.agent.
- Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentRunError from hscaffold.engine.orchestrator.run.agent.exception; SERoutingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; HarnessConfigFile from hscaffold.core.config.file; SEHarnessFileError from hscaffold.core.config.exception; SEInvalidHarnessConfigException from hscaffold.model.core.config.harness.config.exception; SETicketRunConflictUnresolved from hscaffold.module.ticket.run.exception.

### <a id="k15"></a>K15: The efficiency report writing on the one-shot call

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K07](#k07), [K10](#k10), [K12](#k12) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/efficiency/writing/writing.py`

**Done when:** `uv run pytest tests/module/rule/efficiency -n 2`, `uv run pytest tests/module/ticket/phase -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/rule/efficiency/writing` and `uv run mypy src/hscaffold/module/rule/efficiency/writing` report nothing, and `grep -nE 'AgentRunFactory|AgentRunRequestBuilder|TIMEOUT_S|except SEAgentRunError' src/hscaffold/module/rule/efficiency/writing/writing.py` prints nothing.

**Brief:**

Move `EfficiencyReportWriting.analyse` onto `OneShotAgent`, as kind `efficiency-analyst`, with `EfficiencyAnalystAnswer` as its answer. The analyst is read-only, so it works in a throwaway worktree. Remove TIMEOUT_S, `_adapter` and the imports of AgentRunFactory, AgentRunRequestBuilder and AgentStatus, and catch no SEAgentRunError itself. Specs: REQ-T06-20 criterion 6 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), REQ-T06-21 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md) and D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). `analyse(prompt)` appends ANSWER_LINE to whatever prompt it is given, so `EpicReportWriting` (src/hscaffold/module/rule/efficiency/epic/writing/writing.py, outside this ticket) keeps working unchanged. Keep the constructor's positional order, since the epic writing and src/hscaffold/module/ticket/phase/end/end.py call it. The messages and exit codes stay as today. Follow AGENT.md Logging (no prompt, answer or report text logged), Messages and Docstrings. Make the tests of K07 pass and change no test.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.efficiency.writing.writing`:
class EfficiencyReportWriting(RulesFlow): the flow that has the efficiency analyst write the report of a done phase (UC-F7-06). It has no TIMEOUT_S and builds no AgentRequest or AgentRun.
- TASK_ID: ClassVar[str] = "efficiency"; TEMPLATE: ClassVar[str] = "rule/efficiency-report.md"
- ANSWER_LINE: ClassVar[str]  # the last part of every brief, asking for one JSON object and nothing else, whose only key `report` holds the report
- __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, checker: Optional[EfficiencyReportCheck] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None
- template(self) -> str  # unchanged
- prompt(self, facts: PhaseFacts, previous: Optional[str], template: str) -> str: as today, but the first part reads "Write the efficiency report of &lt;phase> from this template." without "and answer with the report only"
- async analyse(self, prompt: str) -> str: config = self.harness(). The brief is prompt + "\n\n" + ANSWER_LINE. It executes OneShotAgentFactory(AgentKind.EFFICIENCY_ANALYST, self.TASK_ID, brief, EfficiencyAnalystAnswer, config, self.root, routing=TicketAgent(self.root, self.adapter).routing_for(config, AgentKind.EFFICIENCY_ANALYST), throttle=self.throttle, credit=self.credit, journal=self.journal).create() and returns answer.report. The errors are mapped by the class's decorator (AsyncCallGuard of hscaffold.core.call.guard.coroutine.guard, built per call), with a private helper only where a message quotes the caught error.
  Raises:
  - SEEfficiencyAnalystFailedError("The efficiency analyst gave no report.", "Write the report again.") from SEAgentNotDone, SEAgentAnswerInvalid or SEAgentWriteRefused.
  - SEEfficiencyAnalystFailedError(f"The efficiency analyst could not run: {error}", "Check the AI tool, then write the report again.") from any other SEAgentRunError or SEScratchError.
  - SETicketToolMissing("The configuration lists no AI tool.", "Add an AI tool to ai-tools in harness.yaml.") from SERoutingToolMissingError.
  - SERuleConfigRefusedError when harness.yaml cannot be used.
- async write(self, phase: str) -> ExitCode  # unchanged contract: SUCCESS when the report is kept, FAILURE when its check finds problems. Raises SEEfficiencyPhaseNotDoneError and SEEfficiencyAnalystFailedError.

Models and helpers used:
- EfficiencyAnalystAnswer(BaseModel) from hscaffold.model.module.rule.efficiency.analyst.analyst, field report: str (required, stripped, a blank one refused).
- TicketAgent.routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting from hscaffold.module.ticket.agent.agent.
- Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentAnswerInvalid, SEAgentNotDone, SEAgentRunError from hscaffold.engine.orchestrator.run.agent.exception; SEAgentWriteRefused, SEScratchError from hscaffold.engine.orchestrator.worktree.scratch.exception; SERoutingToolMissingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; SEEfficiencyAnalystFailedError and SEEfficiencyPhaseNotDoneError from hscaffold.module.rule.efficiency.exception; SETicketToolMissing from hscaffold.module.ticket.exception.

### <a id="k16"></a>K16: The efficiency facts count the journal's calls of each ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K08](#k08), [K11](#k11) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/efficiency/fact/fact.py`

**Done when:** `uv run pytest tests/module/rule/efficiency -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/rule/efficiency/fact` and `uv run mypy src/hscaffold/module/rule/efficiency/fact` report nothing.

**Brief:**

Make `PhaseFactsReader` count the lines of the call journal (`CallJournal`, T9.19) that name a ticket of the phase. Their timings, tokens and costs count with the ticket's, under their kind, and each call once (REQ-T06-22 criterion 8, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md; UC-F7-06, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md; D59, docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). `read` reads the journal once per phase (NFR-PERF-08, docs/specs/05-non-functional/performance.md). Keep `ticket(ticket_id, done)` callable as today, since the epic fact reader calls it. Never log a brief or a ticket text, only counts and ids (NFR-SEC-02). Follow AGENT.md Logging, Docstrings (list `journal` under Attributes) and the banners. Make the tests of K08 pass and change no test.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.efficiency.fact.fact`:
class PhaseFactsReader: collects the facts of a phase from the repository and the call journal, the same way at each read.
- PHASE_PATTERN, TICKETS_FOLDER, CONFIG_FILE: unchanged ClassVars
- __init__(self, root: Path, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None  # journal: CallJournal(root) when None
- phase(self, text: str) -> str  # unchanged
- ticket_ids(self, phase: str) -> List[str]  # unchanged
- journal_calls(self, ticket_id: str, records: List[CallRecord]) -> List[CallRecord]: the records whose `ticket` is ticket_id, each `call` id once (its first line), in journal order
- ticket(self, ticket_id: str, done: bool, records: Optional[List[CallRecord]] = None) -> TicketFacts: records are the journal lines, read from self.journal when None. The ticket's figures are counted this way:
  - calls: the PROGRESS.md calls plus journal_calls.
  - agent-time-s: the PROGRESS durations plus each journal call's ended minus started, rounded down to whole seconds. None when there is no call at all.
  - tokens: by agent kind then model. Each journal call's tokens go under its record.kind.value, summed with the PROGRESS totals. None when there is no call, or when any counted call or total has unknown tokens.
  - cost: the sum of the journal calls' costs. None when there is no journal call, or when one has a cost of None.
  Raises SECallJournalUnreadable when the journal cannot be read (passed through).
- async read(self, phase: str) -> PhaseFacts: reads the journal once, then calls ticket(item, done, records) for each ticket. Raises SEEfficiencyPhaseInvalidError, SEEfficiencyPhaseUnknownError and SECallJournalUnreadable.

Models and helpers used:
- CallJournal(project: Path, home: Optional[Path] = None, logger=None) from hscaffold.engine.orchestrator.run.journal.call.call, with append(record: CallRecord) -> None and read() -> List[CallRecord].
- SECallJournalUnreadable from hscaffold.engine.orchestrator.run.journal.call.exception.
- CallRecord from hscaffold.model.engine.orchestrator.run.journal.call.call, with fields call: str, kind: AgentKind, task: str, ticket: Optional[str], command: Optional[str], tool: str, provider, model, reasoning, started: datetime, ended: datetime, attempts: int, waited_s: float, status: CallStatus, error: Optional[str], tokens: Optional[Dict[str, int]] (per model), cost: Optional[float].
- TicketFacts (hscaffold.model.module.rule.efficiency.ticket.ticket) gains cost: Optional[float] = None (key `cost`, at least 0, a bool refused with SETicketFactsInvalidCost).

### <a id="k17"></a>K17: READMEs of the ticket module and its models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K09](#k09), [K12](#k12), [K13](#k13), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/model/module/ticket/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` print nothing.

**Brief:**

Update the READMEs of src/hscaffold/module/ticket/ and src/hscaffold/model/module/ticket/ for the code of K12, K13 and K14 and the model of K09, following the `readme` skill (.claude/skills/readme/) and TICKET rule TKT-29 (docs/harness/rules/tkt-29.md).

Say how it works now:
- `TicketAgent` asks every agent through the engine's one-shot call (D59, docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; REQ-T06-20, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md);
- the tier, tools and time limit of each kind come from its catalogue entry (REQ-T06-21, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md);
- `TicketRequestBuilder` keeps the kinds the ticket module asks read-only, in a throwaway worktree (REQ-T06-23, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md);
- the reviewer has no retry loop of its own (UC-F5-06, docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md);
- the integrator runs in the main checkout with `IntegratorAnswer`, never committing (BR-F5-04, docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md);
- each call writes a line to the call journal (REQ-T06-22, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md).

Update the Mermaid diagram where the call path changed. Do not draw or change any `.graphify/` file (TKT-29). Do not change a container's README (src/hscaffold/module/README.md, src/hscaffold/README.md). Note: src/hscaffold/module/ticket/README.md is also held by the open ticket T9.30, so this task runs once T9.30 has released it.

### <a id="k18"></a>K18: READMEs of the rule module and its models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K10](#k10), [K11](#k11), [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/model/module/rule/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` print nothing.

**Brief:**

Update the READMEs of src/hscaffold/module/rule/ and src/hscaffold/model/module/rule/ for the code of K15 and K16 and the models of K10 and K11, following the `readme` skill (.claude/skills/readme/) and TICKET rule TKT-29 (docs/harness/rules/tkt-29.md).

Say how it works now:
- the efficiency analyst is asked through the engine's one-shot call, as kind `efficiency-analyst`, read-only in a throwaway worktree, and answers `EfficiencyAnalystAnswer` (D59, docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; REQ-T06-20, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-23, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md);
- the facts of a phase count the call-journal lines that name its tickets, each call once, under its kind, with the new `cost` figure of `TicketFacts` (REQ-T06-22 criterion 8, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md; UC-F7-06, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md).

Update the Mermaid diagram where the flow changed. Do not draw or change any `.graphify/` file (TKT-29). Do not change a container's README. Note: these READMEs are also held by the open tickets T9.30 (both) and T9.41 (src/hscaffold/module/rule/README.md), so this task runs once they have released them.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the integrator's answer model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/ticket/run/integrator/test_integrator.py"
    ],
    "brief": "Write the tests of the new Pydantic model `IntegratorAnswer`. It is the structured answer the integrator agent gives through the one-shot call (REQ-T06-20 criterion 3, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md, and D59, docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). Its keys are the ones `src/hscaffold/conf/templates/ticket/run/integrator.md` asks for, except `status`, which `OneShotAgent` reads and drops before it validates. Follow AGENT.md, Tests: one `TestIntegratorAnswer` class with the six model tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (parametrised, asserting each field's own exception), `test_rejects_unknown_keys` and `test_round_trip` (dump by alias, then validate). Also assert that `IntegratorAnswer.model_validate({})` is valid, since the stand-in integrator answers only `{\"status\": \"done\"}`. Name tests as sentences. There is no `__init__.py` in tests/. Layout: docs/specs/03-technical/repository-layout.md.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.ticket.run.integrator.integrator` (file src/hscaffold/model/module/ticket/run/integrator/integrator.py):\n\nclass IntegratorAnswer(BaseModel): the structured answer of the integrator agent, the keys of conf/templates/ticket/run/integrator.md except `status`.\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)\n- blocked_by: List[str] = Field(default_factory=list, description=...)  # key `blocked-by`\n- assumptions: List[str] = Field(default_factory=list, description=...)\n- problem: Optional[str] = Field(default=None, description=...)\n- @field_validator(\"blocked_by\", mode=\"before\") validate_blocked_by(value: JsonValue) -> List[str]: None becomes []. A value that is not a list, or that holds an entry that is not a string or is blank, raises SEIntegratorAnswerInvalidBlockedBy. Entries are stripped.\n- @field_validator(\"assumptions\", mode=\"before\") validate_assumptions(value: JsonValue) -> List[str]: the same rule, raising SEIntegratorAnswerInvalidAssumptions.\n- @field_validator(\"problem\", mode=\"before\") validate_problem(value: JsonValue) -> Optional[str]: None or a blank string becomes None. A value that is not a string raises SEIntegratorAnswerInvalidProblem. A string is stripped.\n- IntegratorAnswer.model_validate({}) is valid: blocked_by == [], assumptions == [], problem is None.\n\nExceptions, package `hscaffold.model.module.ticket.run.integrator.exception`. They are in exception/integrator_answer_exceptions.py and re-exported by exception/__init__.py in a sorted __all__:\n- SEInvalidIntegratorAnswerException(SEInvalidModelException), first in the file\n- SEIntegratorAnswerInvalidAssumptions(SEInvalidIntegratorAnswerException)\n- SEIntegratorAnswerInvalidBlockedBy(SEInvalidIntegratorAnswerException)\n- SEIntegratorAnswerInvalidProblem(SEInvalidIntegratorAnswerException)\n\nEach is raised with (cause, action): cause `Invalid <field>: {value!r}.` and action `Must be ...`. SEInvalidModelException comes from hscaffold.core.exception.",
    "done_when": "`uv run pytest tests/model/module/ticket/run/integrator/test_integrator.py -n 2` collects the tests and fails only because `hscaffold.model.module.ticket.run.integrator` does not exist yet, and `uv run ruff check tests/model/module/ticket/run/integrator/test_integrator.py` passes.",
    "interface": "Module `hscaffold.model.module.ticket.run.integrator.integrator` (file src/hscaffold/model/module/ticket/run/integrator/integrator.py):\n\nclass IntegratorAnswer(BaseModel): the structured answer of the integrator agent, the keys of conf/templates/ticket/run/integrator.md except `status`.\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)\n- blocked_by: List[str] = Field(default_factory=list, description=...)  # key `blocked-by`\n- assumptions: List[str] = Field(default_factory=list, description=...)\n- problem: Optional[str] = Field(default=None, description=...)\n- @field_validator(\"blocked_by\", mode=\"before\") validate_blocked_by(value: JsonValue) -> List[str]: None becomes []. A value that is not a list, or that holds an entry that is not a string or is blank, raises SEIntegratorAnswerInvalidBlockedBy. Entries are stripped.\n- @field_validator(\"assumptions\", mode=\"before\") validate_assumptions(value: JsonValue) -> List[str]: the same rule, raising SEIntegratorAnswerInvalidAssumptions.\n- @field_validator(\"problem\", mode=\"before\") validate_problem(value: JsonValue) -> Optional[str]: None or a blank string becomes None. A value that is not a string raises SEIntegratorAnswerInvalidProblem. A string is stripped.\n- IntegratorAnswer.model_validate({}) is valid: blocked_by == [], assumptions == [], problem is None.\n\nExceptions, package `hscaffold.model.module.ticket.run.integrator.exception`. They are in exception/integrator_answer_exceptions.py and re-exported by exception/__init__.py in a sorted __all__:\n- SEInvalidIntegratorAnswerException(SEInvalidModelException), first in the file\n- SEIntegratorAnswerInvalidAssumptions(SEInvalidIntegratorAnswerException)\n- SEIntegratorAnswerInvalidBlockedBy(SEInvalidIntegratorAnswerException)\n- SEIntegratorAnswerInvalidProblem(SEInvalidIntegratorAnswerException)\n\nEach is raised with (cause, action): cause `Invalid <field>: {value!r}.` and action `Must be ...`. SEInvalidModelException comes from hscaffold.core.exception.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the efficiency analyst's answer model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/rule/efficiency/analyst/test_analyst.py"
    ],
    "brief": "Write the tests of the new Pydantic model `EfficiencyAnalystAnswer`. It is the structured answer the efficiency analyst gives through the one-shot call: the report text (REQ-T06-20 criterion 3, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; UC-F7-06, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md). Follow AGENT.md, Tests: one `TestEfficiencyAnalystAnswer` class with the six model tests `test_defaults` (the report is required), `test_full_valid_construction`, `test_none_becomes_the_default` (None is refused, since the field has no default), `test_rejects_bad_values` (parametrised over a non-string, an empty and a blank report, asserting `SEEfficiencyAnalystAnswerInvalidReport`), `test_rejects_unknown_keys` and `test_round_trip`. Also assert that the report is stripped. There is no `__init__.py` in tests/. Layout: docs/specs/03-technical/repository-layout.md.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.rule.efficiency.analyst.analyst` (file src/hscaffold/model/module/rule/efficiency/analyst/analyst.py):\n\nclass EfficiencyAnalystAnswer(BaseModel): the structured answer of the efficiency analyst, the report it wrote.\n- model_config = ConfigDict(extra=\"forbid\", frozen=True)\n- report: str = Field(description=\"The text of the efficiency report, in Markdown.\"), required\n- @field_validator(\"report\", mode=\"before\") validate_report(value: JsonValue) -> str: a value that is not a string (None included), or a blank string, raises SEEfficiencyAnalystAnswerInvalidReport. The text is returned stripped.\n\nExceptions, package `hscaffold.model.module.rule.efficiency.analyst.exception`. They are in exception/efficiency_analyst_answer_exceptions.py and re-exported by exception/__init__.py in a sorted __all__:\n- SEInvalidEfficiencyAnalystAnswerException(SEInvalidModelException), first in the file\n- SEEfficiencyAnalystAnswerInvalidReport(SEInvalidEfficiencyAnalystAnswerException)\n\nEach is raised with (cause, action): cause `Invalid report: {value!r}.` and action `Must be ...`. SEInvalidModelException comes from hscaffold.core.exception.",
    "done_when": "`uv run pytest tests/model/module/rule/efficiency/analyst/test_analyst.py -n 2` collects the tests and fails only because `hscaffold.model.module.rule.efficiency.analyst` does not exist yet, and `uv run ruff check tests/model/module/rule/efficiency/analyst/test_analyst.py` passes.",
    "interface": "Module `hscaffold.model.module.rule.efficiency.analyst.analyst` (file src/hscaffold/model/module/rule/efficiency/analyst/analyst.py):\n\nclass EfficiencyAnalystAnswer(BaseModel): the structured answer of the efficiency analyst, the report it wrote.\n- model_config = ConfigDict(extra=\"forbid\", frozen=True)\n- report: str = Field(description=\"The text of the efficiency report, in Markdown.\"), required\n- @field_validator(\"report\", mode=\"before\") validate_report(value: JsonValue) -> str: a value that is not a string (None included), or a blank string, raises SEEfficiencyAnalystAnswerInvalidReport. The text is returned stripped.\n\nExceptions, package `hscaffold.model.module.rule.efficiency.analyst.exception`. They are in exception/efficiency_analyst_answer_exceptions.py and re-exported by exception/__init__.py in a sorted __all__:\n- SEInvalidEfficiencyAnalystAnswerException(SEInvalidModelException), first in the file\n- SEEfficiencyAnalystAnswerInvalidReport(SEInvalidEfficiencyAnalystAnswerException)\n\nEach is raised with (cause, action): cause `Invalid report: {value!r}.` and action `Must be ...`. SEInvalidModelException comes from hscaffold.core.exception.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the cost figure of a ticket's efficiency facts",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/rule/efficiency/ticket/test_ticket.py"
    ],
    "brief": "Extend the existing `TestTicketFacts` tests in tests/model/module/rule/efficiency/ticket/test_ticket.py for the new optional field `cost`: the cost of the one-off calls of the call journal that name the ticket, `None` meaning not known (REQ-T06-22 criterion 8, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md; UC-F7-06, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md). Fold `cost` into the six model tests: the default is None, a full construction holds a cost, None becomes the default, and the round trip uses the kebab-case key `cost`. Bad values (a bool, a negative number, a string) raise `SETicketFactsInvalidCost`, imported from `hscaffold.model.module.rule.efficiency.ticket.exception`. Keep every existing test passing unchanged.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.rule.efficiency.ticket.ticket`, class TicketFacts(BaseModel). Its existing fields, config and validators are unchanged, and it gains:\n- COST_MIN: ClassVar[float] = 0.0\n- cost: Optional[float] = Field(default=None, description=\"The cost of the one-off calls named for the ticket, None meaning not known.\")  # key `cost`\n- @field_validator(\"cost\", mode=\"before\") validate_cost(value: JsonValue) -> Optional[float]: None stays None. A bool, a value that is not an int or a float, or a number below COST_MIN raises SETicketFactsInvalidCost(\"Invalid cost: {value!r}.\", \"Must be a number of at least 0.\"). An int or a float is returned as a float.\n\nExceptions, package `hscaffold.model.module.rule.efficiency.ticket.exception`. SETicketFactsInvalidCost(SEInvalidTicketFactsException) is added to exception/ticket_facts_exceptions.py in name order after the base, and to the sorted __all__ of exception/__init__.py.",
    "done_when": "`uv run pytest tests/model/module/rule/efficiency/ticket/test_ticket.py -n 2` collects the tests, and only the new cost cases fail, because the field and `SETicketFactsInvalidCost` are missing. `uv run ruff check tests/model/module/rule/efficiency/ticket/test_ticket.py` passes.",
    "interface": "Module `hscaffold.model.module.rule.efficiency.ticket.ticket`, class TicketFacts(BaseModel). Its existing fields, config and validators are unchanged, and it gains:\n- COST_MIN: ClassVar[float] = 0.0\n- cost: Optional[float] = Field(default=None, description=\"The cost of the one-off calls named for the ticket, None meaning not known.\")  # key `cost`\n- @field_validator(\"cost\", mode=\"before\") validate_cost(value: JsonValue) -> Optional[float]: None stays None. A bool, a value that is not an int or a float, or a number below COST_MIN raises SETicketFactsInvalidCost(\"Invalid cost: {value!r}.\", \"Must be a number of at least 0.\"). An int or a float is returned as a float.\n\nExceptions, package `hscaffold.model.module.rule.efficiency.ticket.exception`. SETicketFactsInvalidCost(SEInvalidTicketFactsException) is added to exception/ticket_facts_exceptions.py in name order after the base, and to the sorted __all__ of exception/__init__.py.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of TicketAgent on the one-shot call, read-only in a throwaway worktree",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/agent/conftest.py",
      "tests/module/ticket/agent/test_agent.py",
      "tests/module/ticket/agent/test_untrusted.py",
      "tests/module/ticket/agent/request/test_request.py"
    ],
    "brief": "Rewrite the tests of `TicketAgent` (src/hscaffold/module/ticket/agent/agent.py) for its move onto `OneShotAgent` of T9.19. Specs: REQ-T06-20 criteria 1, 3, 5 and 6 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), REQ-T06-21 criterion 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), REQ-T06-22 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md), UC-F5-01 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) and D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). Also write tests/module/ticket/agent/request/test_request.py for the new `TicketRequestBuilder`.\n\nIsolate every shared folder under tmp_path, as tests/engine/orchestrator/run/agent/call/call/conftest.py does: pass `journal=CallJournal(root, home=tmp_path / \"home\")`, `credit=CreditCheck(CreditPolicy(), folder=tmp_path / \"credits\")` and `throttle=MachineThrottle(None, str(root), credit=credit, folder=tmp_path / \"throttle\")`. Run the project in a real Git checkout (init, configure and commit, as `git_project` there does) for the worktree tests. Keep `RecordingAdapter` and the config fixtures in conftest.py.\n\nBehaviours to cover:\n- the JSON object the stand-in prints comes back as the model asked for;\n- the brief is the filled template;\n- the kind the caller passes is the request's `agent_kind`, its tier the catalogue's (planner strong, ticket-writer mid, explainer mid);\n- every kind, explainer included, runs with the read and search tools only;\n- the request's `task_id` is the ticket id;\n- in a Git checkout the agent works in a throwaway folder that is not the project root and is gone after the call, whether it ends done or failed;\n- a stand-in that writes a file in its folder has its answer refused with `SETicketAgentAnswerInvalid`, and the project is unchanged;\n- a refused answer is asked again once (two runs), then refused;\n- one journal line is written with the kind, `task` and `ticket` set to the ticket id;\n- messages as today:\n  - plain text, and status blocked or failed: `SETicketAgentAnswerInvalid` without quoting the answer;\n  - a model exception: cause `The <kind> answer of <ticket> is refused: <model cause>` and the model's action, with `__cause__` the model exception;\n  - a Pydantic refusal: the field and the Pydantic message in the cause, with `__cause__` a ValidationError;\n  - ERROR logs name only the error type;\n- no tool in ai-tools and no adapter raises `SETicketToolMissing`;\n- `adapter_for` is unchanged;\n- a tool that is not installed lets `SEAgentUnavailable` through;\n- `routing_for` maps the kind's tool to the given adapter.\n\nRemove the tests of the old behaviour: the worktree is the project root, the request built in the class, and `TIMEOUT_S`. No test names AgentTier or AgentTool outside the assertions on the request.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.agent.request.request` (file src/hscaffold/module/ticket/agent/request/request.py, with an empty-docstring-free __init__.py beside it):\nclass TicketRequestBuilder(AgentRunRequestBuilder): the request builder of the ticket module's calls, which keeps every kind they ask read-only.\n- __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None  # stores its own logger, never passed to super().__init__\n- kind_catalog(self) -> AgentKindCatalog: the shipped catalogue (super().kind_catalog()), with each entry whose tools are AgentToolSet.EDITING given AgentToolSet.READ_ONLY. Tier and timeout are kept, other entries are unchanged, and it is built once and cached. Raises SEAgentKindCatalogUnreadable as the base does.\n  Imports: AgentRunRequestBuilder from hscaffold.engine.orchestrator.run.agent.request, AgentKindCatalog from hscaffold.model.engine.orchestrator.run.agent.kind.catalog.catalog, AgentToolSet from hscaffold.model.engine.orchestrator.run.agent.kind.enums, AppConfigFile from hscaffold.core.config.app.file.\n\nModule `hscaffold.module.ticket.agent.agent`:\nAnswerT = TypeVar(\"AnswerT\", bound=BaseModel)  # kept importable from this module\nclass TicketAgent: the call through which the ticket module asks one agent for a structured answer, on OneShotAgent. It has no TIMEOUT_S and builds no AgentRequest or AgentRun.\n- __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n  Attributes: root, adapter, lookup (AdapterLookup() when None), journal, throttle, credit (each given to every call, the call's default when None), requests (TicketRequestBuilder()), logger.\n- adapter_for(self, config: HarnessConfig) -> AiToolAdapter: unchanged. Returns the given adapter, else the first tool of ai-tools. Raises SETicketToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\").\n- routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting: AgentRouting(config, lookup=self.lookup) when no adapter was given, else AgentRouting(config, adapters={AgentRouting(config).tool_for(kind): self.adapter}). Raises SERoutingToolMissingError when the kind is not routed and ai-tools lists no tool.\n- async ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str], answer: Type[AnswerT]) -> AnswerT: fills the template with BriefRenderer, then executes OneShotAgentFactory(kind, ticket_id, brief, answer, config, self.root, ticket=ticket_id, routing=self.routing_for(config, kind), requests=self.requests, throttle=self.throttle, credit=self.credit, journal=self.journal).create() and returns its `answer`. The decorator that maps the call's errors is AsyncCallGuard of hscaffold.core.call.guard.coroutine.guard, built per call, with no policy of its own, since the call retries. A private helper rebuilds the refusal message from the cause.\n  Raises:\n  - SETicketAgentAnswerInvalid(\"The <kind> agent of <ticket> gave no usable answer.\", \"Run the command again, and check the AI tool.\") from SEAgentNotDone or SEAgentWriteRefused.\n  - SETicketAgentAnswerInvalid(\"The <kind> answer of <ticket> is refused: <cause of the model exception>\", <its action>) from the SEInvalidModelException behind SEAgentAnswerInvalid.\n  - SETicketAgentAnswerInvalid(\"The <kind> answer of <ticket> is refused in the field <dotted loc>: <pydantic msg>.\", \"Run the command again.\") from the ValidationError behind SEAgentAnswerInvalid.\n  - SETicketToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\") from SERoutingToolMissingError.\n  - SETemplateVariableMissing when a placeholder has no value.\n  - SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable pass through unchanged, and so do the SEScratchError errors that are not a refused write.\n  Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentAnswerInvalid, SEAgentNotDone, SEAgentUnavailable from hscaffold.engine.orchestrator.run.agent.exception; SEAgentWriteRefused from hscaffold.engine.orchestrator.worktree.scratch.exception; AgentRouting from hscaffold.engine.orchestrator.routing.routing; SERoutingToolMissingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.",
    "done_when": "`uv run pytest tests/module/ticket/agent -n 2` collects the tests, which fail only where the code of the interface is missing or still behaves the old way (assertions or an ImportError of `hscaffold.module.ticket.agent.request.request`). `uv run ruff check tests/module/ticket/agent` passes.",
    "interface": "Module `hscaffold.module.ticket.agent.request.request` (file src/hscaffold/module/ticket/agent/request/request.py, with an empty-docstring-free __init__.py beside it):\nclass TicketRequestBuilder(AgentRunRequestBuilder): the request builder of the ticket module's calls, which keeps every kind they ask read-only.\n- __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None  # stores its own logger, never passed to super().__init__\n- kind_catalog(self) -> AgentKindCatalog: the shipped catalogue (super().kind_catalog()), with each entry whose tools are AgentToolSet.EDITING given AgentToolSet.READ_ONLY. Tier and timeout are kept, other entries are unchanged, and it is built once and cached. Raises SEAgentKindCatalogUnreadable as the base does.\n  Imports: AgentRunRequestBuilder from hscaffold.engine.orchestrator.run.agent.request, AgentKindCatalog from hscaffold.model.engine.orchestrator.run.agent.kind.catalog.catalog, AgentToolSet from hscaffold.model.engine.orchestrator.run.agent.kind.enums, AppConfigFile from hscaffold.core.config.app.file.\n\nModule `hscaffold.module.ticket.agent.agent`:\nAnswerT = TypeVar(\"AnswerT\", bound=BaseModel)  # kept importable from this module\nclass TicketAgent: the call through which the ticket module asks one agent for a structured answer, on OneShotAgent. It has no TIMEOUT_S and builds no AgentRequest or AgentRun.\n- __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n  Attributes: root, adapter, lookup (AdapterLookup() when None), journal, throttle, credit (each given to every call, the call's default when None), requests (TicketRequestBuilder()), logger.\n- adapter_for(self, config: HarnessConfig) -> AiToolAdapter: unchanged. Returns the given adapter, else the first tool of ai-tools. Raises SETicketToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\").\n- routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting: AgentRouting(config, lookup=self.lookup) when no adapter was given, else AgentRouting(config, adapters={AgentRouting(config).tool_for(kind): self.adapter}). Raises SERoutingToolMissingError when the kind is not routed and ai-tools lists no tool.\n- async ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str], answer: Type[AnswerT]) -> AnswerT: fills the template with BriefRenderer, then executes OneShotAgentFactory(kind, ticket_id, brief, answer, config, self.root, ticket=ticket_id, routing=self.routing_for(config, kind), requests=self.requests, throttle=self.throttle, credit=self.credit, journal=self.journal).create() and returns its `answer`. The decorator that maps the call's errors is AsyncCallGuard of hscaffold.core.call.guard.coroutine.guard, built per call, with no policy of its own, since the call retries. A private helper rebuilds the refusal message from the cause.\n  Raises:\n  - SETicketAgentAnswerInvalid(\"The <kind> agent of <ticket> gave no usable answer.\", \"Run the command again, and check the AI tool.\") from SEAgentNotDone or SEAgentWriteRefused.\n  - SETicketAgentAnswerInvalid(\"The <kind> answer of <ticket> is refused: <cause of the model exception>\", <its action>) from the SEInvalidModelException behind SEAgentAnswerInvalid.\n  - SETicketAgentAnswerInvalid(\"The <kind> answer of <ticket> is refused in the field <dotted loc>: <pydantic msg>.\", \"Run the command again.\") from the ValidationError behind SEAgentAnswerInvalid.\n  - SETicketToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\") from SERoutingToolMissingError.\n  - SETemplateVariableMissing when a placeholder has no value.\n  - SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable pass through unchanged, and so do the SEScratchError errors that are not a refused write.\n  Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentAnswerInvalid, SEAgentNotDone, SEAgentUnavailable from hscaffold.engine.orchestrator.run.agent.exception; SEAgentWriteRefused from hscaffold.engine.orchestrator.worktree.scratch.exception; AgentRouting from hscaffold.engine.orchestrator.routing.routing; SERoutingToolMissingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the reviewer call without its own retry loop",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/review/agent/stand_in_reviewer.py",
      "tests/module/ticket/review/agent/test_agent.py",
      "tests/module/ticket/review/agent/test_lens.py"
    ],
    "brief": "Update the tests of `ReviewAgent` (src/hscaffold/module/ticket/review/agent/agent.py). It now asks its verdict through `TicketAgent` on the one-shot call, with no retry loop of its own (REQ-T06-20 criteria 5 and 6, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-23, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md; UC-F5-06, docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md). Build the reviewer as `ReviewAgent(root, TicketAgent(root, stand_in_adapter, journal=..., throttle=..., credit=...))`, with every shared folder under tmp_path (journal `CallJournal(root, home=tmp_path / \"home\")`, credit and throttle folders under tmp_path, as tests/engine/orchestrator/run/agent/call/call/conftest.py does). Use a real Git checkout as the root.\n\nBehaviours to cover:\n- a valid verdict is returned with its blocking and follow-up findings;\n- a first refused answer then a valid one gives the verdict after two runs;\n- two refused answers raise `SETicketReviewNoVerdict` with the cause `The reviewer of <ticket> gave no valid verdict in 2 attempts.` and the action `Run the review again.`;\n- the reviewer runs as kind `reviewer`, read-only, in a throwaway worktree that is gone afterwards;\n- no tool raises `SETicketToolMissing`;\n- `for_lens` and `values` are unchanged;\n- the logs never quote the diff or the answer.\n\nKeep the lens tests passing. Do not change the stand-ins of tests/module/ticket/review/review/ or tests/module/ticket/review/panel/: they subclass `ReviewAgent` and override `review` with the same signature.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.agent.agent`:\nclass ReviewAgent: the call of the reviewer agent, with its prompts (UC-F5-06).\n- TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"ticket\", \"review\"); FULL_FILE = \"full.md\"; CONFIRM_FILE = \"confirm.md\"; NONE = \"None.\"\n- ATTEMPTS_MAX: ClassVar[int] = 2  # the attempts of the call's default policy `agent.default`, named only in the message, with no loop\n- __init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None  # agent defaults to TicketAgent(root)\n- for_lens(self, lens: ReviewLens) -> ReviewAgent  # unchanged\n- values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewPlaceholders  # unchanged\n- async review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer: one call of self.agent.ask(config, AgentKind.REVIEWER, ticket_id, template, values, ReviewAnswer), decorated by AsyncCallGuard(SETicketReviewNoVerdict, cause=f\"The reviewer of {ticket_id} gave no valid verdict in {self.ATTEMPTS_MAX} attempts.\", action=\"Run the review again.\", mapped=(SETicketAgentAnswerInvalid,)) with no policy. It logs at INFO the counts of blocking and follow-up findings.\n  Raises: SETicketReviewNoVerdict when the call's answer is refused for good; SETicketToolMissing when there is no AI tool. SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable pass through unchanged.\n\nIt relies on TicketAgent (module hscaffold.module.ticket.agent.agent):\n- __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None)\n- async ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str], answer: Type[AnswerT]) -> AnswerT, which raises SETicketAgentAnswerInvalid after the call's two attempts and runs every kind read-only in a throwaway worktree.\n\nExceptions: SETicketReviewNoVerdict from hscaffold.module.ticket.review.exception; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.",
    "done_when": "`uv run pytest tests/module/ticket/review/agent -n 2` collects the tests, which fail only where the new behaviour is missing, and `uv run ruff check tests/module/ticket/review/agent` passes.",
    "interface": "Module `hscaffold.module.ticket.review.agent.agent`:\nclass ReviewAgent: the call of the reviewer agent, with its prompts (UC-F5-06).\n- TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"ticket\", \"review\"); FULL_FILE = \"full.md\"; CONFIRM_FILE = \"confirm.md\"; NONE = \"None.\"\n- ATTEMPTS_MAX: ClassVar[int] = 2  # the attempts of the call's default policy `agent.default`, named only in the message, with no loop\n- __init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None  # agent defaults to TicketAgent(root)\n- for_lens(self, lens: ReviewLens) -> ReviewAgent  # unchanged\n- values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewPlaceholders  # unchanged\n- async review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer: one call of self.agent.ask(config, AgentKind.REVIEWER, ticket_id, template, values, ReviewAnswer), decorated by AsyncCallGuard(SETicketReviewNoVerdict, cause=f\"The reviewer of {ticket_id} gave no valid verdict in {self.ATTEMPTS_MAX} attempts.\", action=\"Run the review again.\", mapped=(SETicketAgentAnswerInvalid,)) with no policy. It logs at INFO the counts of blocking and follow-up findings.\n  Raises: SETicketReviewNoVerdict when the call's answer is refused for good; SETicketToolMissing when there is no AI tool. SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable pass through unchanged.\n\nIt relies on TicketAgent (module hscaffold.module.ticket.agent.agent):\n- __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None)\n- async ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str], answer: Type[AnswerT]) -> AnswerT, which raises SETicketAgentAnswerInvalid after the call's two attempts and runs every kind read-only in a throwaway worktree.\n\nExceptions: SETicketReviewNoVerdict from hscaffold.module.ticket.review.exception; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the integrator on the one-shot call in the main checkout",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/integration/test_integration.py",
      "tests/module/ticket/run/integration/test_forward.py",
      "tests/module/ticket/run/integration/test_document.py",
      "tests/module/ticket/run/integration/test_reading.py",
      "tests/module/ticket/run/integration/test_tests_first.py"
    ],
    "brief": "Update the tests of `TicketIntegration` (src/hscaffold/module/ticket/run/integration/integration.py). Its integrator now runs through the one-shot call, as kind `integrator`, in the main checkout. Specs: REQ-T06-20 criterion 6 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), REQ-T06-21 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), BR-F5-04 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md) and UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md).\n\n**The folder tests/module/ticket/run/integration/ is at the limit of five Python files: add no file to it.** Put the new tests in test_integration.py, and in test_forward.py for the forwarded-file case. Pass the integration a `config` (a HarnessConfig built in the test with one ai-tool, as tests/module/ticket/agent/conftest.py builds one), `journal=CallJournal(root)` (inside the sample repository's .git), and `credit` and `throttle` whose folders are under tmp_path, as tests/engine/orchestrator/run/agent/call/call/conftest.py does. Keep using `StandInWorkerAdapter` of tests/module/ticket/run/stand_in_worker.py, which you may not change. Read it to see how its `integrator` steps repeat over the call's two attempts.\n\nBehaviours to cover:\n- a conflict runs the integrator with `agent_kind` integrator, `task_id` the conflicting task, and the worktree the main checkout itself;\n- the task and the tasks after it are recorded, with nothing staged or committed;\n- one journal line names kind integrator, the task and the ticket;\n- a stand-in answering `{\"status\": \"done\"}` alone is accepted;\n- an integrator that fails on every attempt, or ends not done, raises `SETicketRunConflictUnresolved` with the cause `The integrator did not resolve the conflict of <task> on <paths>.` and the action `Resolve the conflict by hand, then run the ticket again.`, the earlier tasks kept;\n- an integrator that commits (HEAD moved) raises the same;\n- without a `config`, the integration reads `harness.yaml` of the root only when the integrator is called, and a missing one raises `SETicketRunConflictUnresolved`;\n- the tests without a conflict need no config and pass as today.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.run.integration.integration`:\nclass TicketIntegration: the integration of the pending hand-offs into the main checkout, and the record of what happened. It has no TIMEOUT_S and builds no AgentRequest or AgentRun.\n- APPENDED_EVENT, CONFLICT_EVENT, FORWARD_EVENT, GIVEN_EVENT, GRAPH_EVENT, TESTS_AGENT: unchanged ClassVars\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], recorder: JournalRecorder, progress: TicketProgressFile, adapter: AiToolAdapter, config: Optional[HarnessConfig] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n  config: the validated harness.yaml, read from root / CONFIG_FILE with HarnessConfigFile().load only when the integrator is called, when None. journal, throttle and credit: given to the call, the call's default when None.\n- give(self, task_id: str, path: str) -> None  # unchanged\n- take_forwarded(self) -> List[ForwardedChange]  # unchanged\n- async integrate(self, task_ids: List[str]) -> List[HandoffRefusal]  # unchanged contract\n  Raises: SETicketRunConflictUnresolved when the integrator fails, does not end done, moves HEAD, or harness.yaml cannot be used; SETicketRunDocumentClaimed as today.\n- The private _resolve(task_id, owners, forwarded) works this way:\n  - The brief is WorkerPrompt().integrator(...).\n  - The routing is TicketAgent(self.root, self.adapter).routing_for(config, AgentKind.INTEGRATOR).\n  - It reads HEAD, then executes OneShotAgentFactory(AgentKind.INTEGRATOR, task_id, brief, IntegratorAnswer, config, self.root, folder=self.root, ticket=self.ticket_id, routing=routing, throttle=self.throttle, credit=self.credit, journal=self.journal).create(), decorated by AsyncCallGuard(SETicketRunConflictUnresolved, cause=f\"The integrator did not resolve the conflict of {task_id} on {paths}.\", action=\"Resolve the conflict by hand, then run the ticket again.\", mapped=(SEAgentRunError, SERoutingError)).\n  - When HEAD moved, it raises the same SETicketRunConflictUnresolved.\n  - Then it applies the rest of the patch, removes the hand-off, records the task and adds CONFLICT_EVENT, as today.\n  - Nothing stages, commits or moves HEAD.\n\nModels and helpers used:\n- IntegratorAnswer(BaseModel) from hscaffold.model.module.ticket.run.integrator.integrator, with fields blocked_by: List[str] = [] (key blocked-by), assumptions: List[str] = [], problem: Optional[str] = None. model_validate({}) is valid, and `status` is dropped by the call.\n- TicketAgent.routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting from hscaffold.module.ticket.agent.agent.\n- Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentRunError from hscaffold.engine.orchestrator.run.agent.exception; SERoutingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; HarnessConfigFile from hscaffold.core.config.file; SEHarnessFileError from hscaffold.core.config.exception; SEInvalidHarnessConfigException from hscaffold.model.core.config.harness.config.exception; SETicketRunConflictUnresolved from hscaffold.module.ticket.run.exception.",
    "done_when": "`uv run pytest tests/module/ticket/run/integration -n 2` collects the tests, which fail only where the new behaviour or the new constructor parameters are missing. The folder still holds five Python files, and `uv run ruff check tests/module/ticket/run/integration` passes.",
    "interface": "Module `hscaffold.module.ticket.run.integration.integration`:\nclass TicketIntegration: the integration of the pending hand-offs into the main checkout, and the record of what happened. It has no TIMEOUT_S and builds no AgentRequest or AgentRun.\n- APPENDED_EVENT, CONFLICT_EVENT, FORWARD_EVENT, GIVEN_EVENT, GRAPH_EVENT, TESTS_AGENT: unchanged ClassVars\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], recorder: JournalRecorder, progress: TicketProgressFile, adapter: AiToolAdapter, config: Optional[HarnessConfig] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n  config: the validated harness.yaml, read from root / CONFIG_FILE with HarnessConfigFile().load only when the integrator is called, when None. journal, throttle and credit: given to the call, the call's default when None.\n- give(self, task_id: str, path: str) -> None  # unchanged\n- take_forwarded(self) -> List[ForwardedChange]  # unchanged\n- async integrate(self, task_ids: List[str]) -> List[HandoffRefusal]  # unchanged contract\n  Raises: SETicketRunConflictUnresolved when the integrator fails, does not end done, moves HEAD, or harness.yaml cannot be used; SETicketRunDocumentClaimed as today.\n- The private _resolve(task_id, owners, forwarded) works this way:\n  - The brief is WorkerPrompt().integrator(...).\n  - The routing is TicketAgent(self.root, self.adapter).routing_for(config, AgentKind.INTEGRATOR).\n  - It reads HEAD, then executes OneShotAgentFactory(AgentKind.INTEGRATOR, task_id, brief, IntegratorAnswer, config, self.root, folder=self.root, ticket=self.ticket_id, routing=routing, throttle=self.throttle, credit=self.credit, journal=self.journal).create(), decorated by AsyncCallGuard(SETicketRunConflictUnresolved, cause=f\"The integrator did not resolve the conflict of {task_id} on {paths}.\", action=\"Resolve the conflict by hand, then run the ticket again.\", mapped=(SEAgentRunError, SERoutingError)).\n  - When HEAD moved, it raises the same SETicketRunConflictUnresolved.\n  - Then it applies the rest of the patch, removes the hand-off, records the task and adds CONFLICT_EVENT, as today.\n  - Nothing stages, commits or moves HEAD.\n\nModels and helpers used:\n- IntegratorAnswer(BaseModel) from hscaffold.model.module.ticket.run.integrator.integrator, with fields blocked_by: List[str] = [] (key blocked-by), assumptions: List[str] = [], problem: Optional[str] = None. model_validate({}) is valid, and `status` is dropped by the call.\n- TicketAgent.routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting from hscaffold.module.ticket.agent.agent.\n- Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentRunError from hscaffold.engine.orchestrator.run.agent.exception; SERoutingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; HarnessConfigFile from hscaffold.core.config.file; SEHarnessFileError from hscaffold.core.config.exception; SEInvalidHarnessConfigException from hscaffold.model.core.config.harness.config.exception; SETicketRunConflictUnresolved from hscaffold.module.ticket.run.exception.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the efficiency report writing on the one-shot call",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/efficiency/writing/helpers.py",
      "tests/module/rule/efficiency/writing/stand_in_analyst.py",
      "tests/module/rule/efficiency/writing/test_writing.py",
      "tests/module/rule/efficiency/epic/writing/helpers.py",
      "tests/module/rule/efficiency/epic/writing/test_writing.py",
      "tests/e2e/parity/progress/test_efficiency.py"
    ],
    "brief": "Update the tests of `EfficiencyReportWriting` (src/hscaffold/module/rule/efficiency/writing/writing.py). Its analyst now runs through the one-shot call as kind `efficiency-analyst`, read-only in a throwaway worktree, and answers one JSON object whose key `report` holds the report. Specs: REQ-T06-20 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), REQ-T06-21 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md) and UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md).\n\nChange `StandInAnalystAdapter` so that it keeps each prompt and prints `{\"report\": <answer>}`, or fails when the answer is None. Give the test root a valid `harness.yaml` with one ai-tool and `modules.rules` on, since the flow now always reads it. Build the flow with `journal`, `throttle` and `credit` whose folders are under tmp_path, as tests/engine/orchestrator/run/agent/call/call/conftest.py does. Update the epic writing helpers and tests the same way: `EpicReportWriting` (outside this ticket) calls `analyse(prompt)` with its own prompt, unchanged.\n\nBehaviours to cover:\n- a report that passes its check is written, with exit SUCCESS;\n- a report with findings is not written, with exit FAILURE and the same console lines;\n- the analyst runs as kind `efficiency-analyst`, with the catalogue's tier and the read-only tools;\n- in a Git checkout it works in a throwaway folder removed afterwards;\n- the brief ends with `EfficiencyReportWriting.ANSWER_LINE`;\n- `prompt()` no longer says \"answer with the report only\" and still holds the facts JSON, the previous report and the lever rules;\n- an analyst that fails to run raises `SEEfficiencyAnalystFailedError` with the cause starting `The efficiency analyst could not run:` and the action `Check the AI tool, then write the report again.`;\n- an analyst not done, or with an empty or missing report, raises `SEEfficiencyAnalystFailedError(\"The efficiency analyst gave no report.\", \"Write the report again.\")`;\n- a phase not done raises `SEEfficiencyPhaseNotDoneError` before any agent runs;\n- one journal line names kind efficiency-analyst and task `efficiency`;\n- no prompt or report text is logged.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.efficiency.writing.writing`:\nclass EfficiencyReportWriting(RulesFlow): the flow that has the efficiency analyst write the report of a done phase (UC-F7-06). It has no TIMEOUT_S and builds no AgentRequest or AgentRun.\n- TASK_ID: ClassVar[str] = \"efficiency\"; TEMPLATE: ClassVar[str] = \"rule/efficiency-report.md\"\n- ANSWER_LINE: ClassVar[str]  # the last part of every brief, asking for one JSON object and nothing else, whose only key `report` holds the report\n- __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, checker: Optional[EfficiencyReportCheck] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n- template(self) -> str  # unchanged\n- prompt(self, facts: PhaseFacts, previous: Optional[str], template: str) -> str: as today, but the first part reads \"Write the efficiency report of <phase> from this template.\" without \"and answer with the report only\"\n- async analyse(self, prompt: str) -> str: config = self.harness(). The brief is prompt + \"\\n\\n\" + ANSWER_LINE. It executes OneShotAgentFactory(AgentKind.EFFICIENCY_ANALYST, self.TASK_ID, brief, EfficiencyAnalystAnswer, config, self.root, routing=TicketAgent(self.root, self.adapter).routing_for(config, AgentKind.EFFICIENCY_ANALYST), throttle=self.throttle, credit=self.credit, journal=self.journal).create() and returns answer.report. The errors are mapped by the class's decorator (AsyncCallGuard of hscaffold.core.call.guard.coroutine.guard, built per call), with a private helper only where a message quotes the caught error.\n  Raises:\n  - SEEfficiencyAnalystFailedError(\"The efficiency analyst gave no report.\", \"Write the report again.\") from SEAgentNotDone, SEAgentAnswerInvalid or SEAgentWriteRefused.\n  - SEEfficiencyAnalystFailedError(f\"The efficiency analyst could not run: {error}\", \"Check the AI tool, then write the report again.\") from any other SEAgentRunError or SEScratchError.\n  - SETicketToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\") from SERoutingToolMissingError.\n  - SERuleConfigRefusedError when harness.yaml cannot be used.\n- async write(self, phase: str) -> ExitCode  # unchanged contract: SUCCESS when the report is kept, FAILURE when its check finds problems. Raises SEEfficiencyPhaseNotDoneError and SEEfficiencyAnalystFailedError.\n\nModels and helpers used:\n- EfficiencyAnalystAnswer(BaseModel) from hscaffold.model.module.rule.efficiency.analyst.analyst, field report: str (required, stripped, a blank one refused).\n- TicketAgent.routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting from hscaffold.module.ticket.agent.agent.\n- Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentAnswerInvalid, SEAgentNotDone, SEAgentRunError from hscaffold.engine.orchestrator.run.agent.exception; SEAgentWriteRefused, SEScratchError from hscaffold.engine.orchestrator.worktree.scratch.exception; SERoutingToolMissingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; SEEfficiencyAnalystFailedError and SEEfficiencyPhaseNotDoneError from hscaffold.module.rule.efficiency.exception; SETicketToolMissing from hscaffold.module.ticket.exception.",
    "done_when": "`uv run pytest tests/module/rule/efficiency/writing tests/module/rule/efficiency/epic/writing -n 2` collects the tests, which fail only where the new behaviour is missing, and `uv run ruff check tests/module/rule/efficiency/writing tests/module/rule/efficiency/epic/writing` passes.",
    "interface": "Module `hscaffold.module.rule.efficiency.writing.writing`:\nclass EfficiencyReportWriting(RulesFlow): the flow that has the efficiency analyst write the report of a done phase (UC-F7-06). It has no TIMEOUT_S and builds no AgentRequest or AgentRun.\n- TASK_ID: ClassVar[str] = \"efficiency\"; TEMPLATE: ClassVar[str] = \"rule/efficiency-report.md\"\n- ANSWER_LINE: ClassVar[str]  # the last part of every brief, asking for one JSON object and nothing else, whose only key `report` holds the report\n- __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, checker: Optional[EfficiencyReportCheck] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n- template(self) -> str  # unchanged\n- prompt(self, facts: PhaseFacts, previous: Optional[str], template: str) -> str: as today, but the first part reads \"Write the efficiency report of <phase> from this template.\" without \"and answer with the report only\"\n- async analyse(self, prompt: str) -> str: config = self.harness(). The brief is prompt + \"\\n\\n\" + ANSWER_LINE. It executes OneShotAgentFactory(AgentKind.EFFICIENCY_ANALYST, self.TASK_ID, brief, EfficiencyAnalystAnswer, config, self.root, routing=TicketAgent(self.root, self.adapter).routing_for(config, AgentKind.EFFICIENCY_ANALYST), throttle=self.throttle, credit=self.credit, journal=self.journal).create() and returns answer.report. The errors are mapped by the class's decorator (AsyncCallGuard of hscaffold.core.call.guard.coroutine.guard, built per call), with a private helper only where a message quotes the caught error.\n  Raises:\n  - SEEfficiencyAnalystFailedError(\"The efficiency analyst gave no report.\", \"Write the report again.\") from SEAgentNotDone, SEAgentAnswerInvalid or SEAgentWriteRefused.\n  - SEEfficiencyAnalystFailedError(f\"The efficiency analyst could not run: {error}\", \"Check the AI tool, then write the report again.\") from any other SEAgentRunError or SEScratchError.\n  - SETicketToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\") from SERoutingToolMissingError.\n  - SERuleConfigRefusedError when harness.yaml cannot be used.\n- async write(self, phase: str) -> ExitCode  # unchanged contract: SUCCESS when the report is kept, FAILURE when its check finds problems. Raises SEEfficiencyPhaseNotDoneError and SEEfficiencyAnalystFailedError.\n\nModels and helpers used:\n- EfficiencyAnalystAnswer(BaseModel) from hscaffold.model.module.rule.efficiency.analyst.analyst, field report: str (required, stripped, a blank one refused).\n- TicketAgent.routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting from hscaffold.module.ticket.agent.agent.\n- Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentAnswerInvalid, SEAgentNotDone, SEAgentRunError from hscaffold.engine.orchestrator.run.agent.exception; SEAgentWriteRefused, SEScratchError from hscaffold.engine.orchestrator.worktree.scratch.exception; SERoutingToolMissingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; SEEfficiencyAnalystFailedError and SEEfficiencyPhaseNotDoneError from hscaffold.module.rule.efficiency.exception; SETicketToolMissing from hscaffold.module.ticket.exception.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the efficiency facts counting the journal's calls",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/efficiency/fact/helpers.py",
      "tests/module/rule/efficiency/fact/test_journal.py"
    ],
    "brief": "Write tests/module/rule/efficiency/fact/test_journal.py, one `TestPhaseFactsReaderJournal` class. It covers how `PhaseFactsReader` (src/hscaffold/module/rule/efficiency/fact/fact.py) counts the lines of the call journal that name a ticket of the phase (REQ-T06-22 criterion 8, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md; UC-F7-06, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md; D59, docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).\n\nAdd to helpers.py `a_record(...)`, which builds a `CallRecord` (hscaffold.model.engine.orchestrator.run.journal.call.call) with a call id, a kind, a ticket, start and end times, tokens per model and a cost. Add `a_journal(root, home, records)`, which appends the records to a `CallJournal(root, home=home)`. Build the reader with `journal=` that journal and `done=a_done(...)`, on a sample roadmap (`a_roadmap`) and PROGRESS timings (`with_timings`).\n\nBehaviours to cover, on a sample phase:\n- a journal line naming a ticket adds one call, its whole seconds to `agent-time-s`, and its tokens under its kind's value (such as `reviewer`) beside the PROGRESS tokens;\n- the same call id written twice counts once;\n- a line naming another ticket, or no ticket, is not counted;\n- the cost is the sum of the ticket's journal costs, and None when one of them is not known or there is none;\n- a ticket with journal calls only has known figures;\n- a journal call with unknown tokens makes the ticket's tokens not known;\n- `read` reads the journal once for the phase and gives the same facts as `ticket` with the records;\n- an empty or missing journal changes nothing of today's facts.\n\nDo not change tests/module/rule/efficiency/fact/test_fact.py.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.efficiency.fact.fact`:\nclass PhaseFactsReader: collects the facts of a phase from the repository and the call journal, the same way at each read.\n- PHASE_PATTERN, TICKETS_FOLDER, CONFIG_FILE: unchanged ClassVars\n- __init__(self, root: Path, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None  # journal: CallJournal(root) when None\n- phase(self, text: str) -> str  # unchanged\n- ticket_ids(self, phase: str) -> List[str]  # unchanged\n- journal_calls(self, ticket_id: str, records: List[CallRecord]) -> List[CallRecord]: the records whose `ticket` is ticket_id, each `call` id once (its first line), in journal order\n- ticket(self, ticket_id: str, done: bool, records: Optional[List[CallRecord]] = None) -> TicketFacts: records are the journal lines, read from self.journal when None. The ticket's figures are counted this way:\n  - calls: the PROGRESS.md calls plus journal_calls.\n  - agent-time-s: the PROGRESS durations plus each journal call's ended minus started, rounded down to whole seconds. None when there is no call at all.\n  - tokens: by agent kind then model. Each journal call's tokens go under its record.kind.value, summed with the PROGRESS totals. None when there is no call, or when any counted call or total has unknown tokens.\n  - cost: the sum of the journal calls' costs. None when there is no journal call, or when one has a cost of None.\n  Raises SECallJournalUnreadable when the journal cannot be read (passed through).\n- async read(self, phase: str) -> PhaseFacts: reads the journal once, then calls ticket(item, done, records) for each ticket. Raises SEEfficiencyPhaseInvalidError, SEEfficiencyPhaseUnknownError and SECallJournalUnreadable.\n\nModels and helpers used:\n- CallJournal(project: Path, home: Optional[Path] = None, logger=None) from hscaffold.engine.orchestrator.run.journal.call.call, with append(record: CallRecord) -> None and read() -> List[CallRecord].\n- SECallJournalUnreadable from hscaffold.engine.orchestrator.run.journal.call.exception.\n- CallRecord from hscaffold.model.engine.orchestrator.run.journal.call.call, with fields call: str, kind: AgentKind, task: str, ticket: Optional[str], command: Optional[str], tool: str, provider, model, reasoning, started: datetime, ended: datetime, attempts: int, waited_s: float, status: CallStatus, error: Optional[str], tokens: Optional[Dict[str, int]] (per model), cost: Optional[float].\n- TicketFacts (hscaffold.model.module.rule.efficiency.ticket.ticket) gains cost: Optional[float] = None (key `cost`, at least 0, a bool refused with SETicketFactsInvalidCost).",
    "done_when": "`uv run pytest tests/module/rule/efficiency/fact -n 2` collects the tests. The tests of test_journal.py fail only where the journal counting or `TicketFacts.cost` is missing, and test_fact.py still passes. `uv run ruff check tests/module/rule/efficiency/fact` passes.",
    "interface": "Module `hscaffold.module.rule.efficiency.fact.fact`:\nclass PhaseFactsReader: collects the facts of a phase from the repository and the call journal, the same way at each read.\n- PHASE_PATTERN, TICKETS_FOLDER, CONFIG_FILE: unchanged ClassVars\n- __init__(self, root: Path, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None  # journal: CallJournal(root) when None\n- phase(self, text: str) -> str  # unchanged\n- ticket_ids(self, phase: str) -> List[str]  # unchanged\n- journal_calls(self, ticket_id: str, records: List[CallRecord]) -> List[CallRecord]: the records whose `ticket` is ticket_id, each `call` id once (its first line), in journal order\n- ticket(self, ticket_id: str, done: bool, records: Optional[List[CallRecord]] = None) -> TicketFacts: records are the journal lines, read from self.journal when None. The ticket's figures are counted this way:\n  - calls: the PROGRESS.md calls plus journal_calls.\n  - agent-time-s: the PROGRESS durations plus each journal call's ended minus started, rounded down to whole seconds. None when there is no call at all.\n  - tokens: by agent kind then model. Each journal call's tokens go under its record.kind.value, summed with the PROGRESS totals. None when there is no call, or when any counted call or total has unknown tokens.\n  - cost: the sum of the journal calls' costs. None when there is no journal call, or when one has a cost of None.\n  Raises SECallJournalUnreadable when the journal cannot be read (passed through).\n- async read(self, phase: str) -> PhaseFacts: reads the journal once, then calls ticket(item, done, records) for each ticket. Raises SEEfficiencyPhaseInvalidError, SEEfficiencyPhaseUnknownError and SECallJournalUnreadable.\n\nModels and helpers used:\n- CallJournal(project: Path, home: Optional[Path] = None, logger=None) from hscaffold.engine.orchestrator.run.journal.call.call, with append(record: CallRecord) -> None and read() -> List[CallRecord].\n- SECallJournalUnreadable from hscaffold.engine.orchestrator.run.journal.call.exception.\n- CallRecord from hscaffold.model.engine.orchestrator.run.journal.call.call, with fields call: str, kind: AgentKind, task: str, ticket: Optional[str], command: Optional[str], tool: str, provider, model, reasoning, started: datetime, ended: datetime, attempts: int, waited_s: float, status: CallStatus, error: Optional[str], tokens: Optional[Dict[str, int]] (per model), cost: Optional[float].\n- TicketFacts (hscaffold.model.module.rule.efficiency.ticket.ticket) gains cost: Optional[float] = None (key `cost`, at least 0, a bool refused with SETicketFactsInvalidCost).",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "The integrator's answer model",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/run/integrator/__init__.py",
      "src/hscaffold/model/module/ticket/run/integrator/integrator.py",
      "src/hscaffold/model/module/ticket/run/integrator/exception/__init__.py",
      "src/hscaffold/model/module/ticket/run/integrator/exception/integrator_answer_exceptions.py"
    ],
    "brief": "Create the Pydantic model `IntegratorAnswer` and its exceptions, the typed answer the integrator gives through the one-shot call (REQ-T06-20 criterion 3, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; D59, docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). The keys are those of src/hscaffold/conf/templates/ticket/run/integrator.md except `status`, which `OneShotAgent` drops before it validates. Follow AGENT.md, Models (D37) and Pydantic models: a `Field(description=...)` on every field, a `validate_<field>` (mode before, no @classmethod) that raises its own exception, a Google docstring with Attributes, no logging, and imports of only hscaffold.model and hscaffold.core.exception. Write the exceptions in the grouped file with the base first, then sorted, re-exported by a sorted `__all__`. Copy the kebab-case config of `TicketFacts` (src/hscaffold/model/module/rule/efficiency/ticket/ticket.py). Make the tests of K01 pass and change no test.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.ticket.run.integrator.integrator` (file src/hscaffold/model/module/ticket/run/integrator/integrator.py):\n\nclass IntegratorAnswer(BaseModel): the structured answer of the integrator agent, the keys of conf/templates/ticket/run/integrator.md except `status`.\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)\n- blocked_by: List[str] = Field(default_factory=list, description=...)  # key `blocked-by`\n- assumptions: List[str] = Field(default_factory=list, description=...)\n- problem: Optional[str] = Field(default=None, description=...)\n- @field_validator(\"blocked_by\", mode=\"before\") validate_blocked_by(value: JsonValue) -> List[str]: None becomes []. A value that is not a list, or that holds an entry that is not a string or is blank, raises SEIntegratorAnswerInvalidBlockedBy. Entries are stripped.\n- @field_validator(\"assumptions\", mode=\"before\") validate_assumptions(value: JsonValue) -> List[str]: the same rule, raising SEIntegratorAnswerInvalidAssumptions.\n- @field_validator(\"problem\", mode=\"before\") validate_problem(value: JsonValue) -> Optional[str]: None or a blank string becomes None. A value that is not a string raises SEIntegratorAnswerInvalidProblem. A string is stripped.\n- IntegratorAnswer.model_validate({}) is valid: blocked_by == [], assumptions == [], problem is None.\n\nExceptions, package `hscaffold.model.module.ticket.run.integrator.exception`. They are in exception/integrator_answer_exceptions.py and re-exported by exception/__init__.py in a sorted __all__:\n- SEInvalidIntegratorAnswerException(SEInvalidModelException), first in the file\n- SEIntegratorAnswerInvalidAssumptions(SEInvalidIntegratorAnswerException)\n- SEIntegratorAnswerInvalidBlockedBy(SEInvalidIntegratorAnswerException)\n- SEIntegratorAnswerInvalidProblem(SEInvalidIntegratorAnswerException)\n\nEach is raised with (cause, action): cause `Invalid <field>: {value!r}.` and action `Must be ...`. SEInvalidModelException comes from hscaffold.core.exception.",
    "done_when": "`uv run pytest tests/model/module/ticket/run/integrator -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/ticket/run/integrator` and `uv run mypy src/hscaffold/model/module/ticket/run/integrator` report nothing.",
    "interface": "Module `hscaffold.model.module.ticket.run.integrator.integrator` (file src/hscaffold/model/module/ticket/run/integrator/integrator.py):\n\nclass IntegratorAnswer(BaseModel): the structured answer of the integrator agent, the keys of conf/templates/ticket/run/integrator.md except `status`.\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True)\n- blocked_by: List[str] = Field(default_factory=list, description=...)  # key `blocked-by`\n- assumptions: List[str] = Field(default_factory=list, description=...)\n- problem: Optional[str] = Field(default=None, description=...)\n- @field_validator(\"blocked_by\", mode=\"before\") validate_blocked_by(value: JsonValue) -> List[str]: None becomes []. A value that is not a list, or that holds an entry that is not a string or is blank, raises SEIntegratorAnswerInvalidBlockedBy. Entries are stripped.\n- @field_validator(\"assumptions\", mode=\"before\") validate_assumptions(value: JsonValue) -> List[str]: the same rule, raising SEIntegratorAnswerInvalidAssumptions.\n- @field_validator(\"problem\", mode=\"before\") validate_problem(value: JsonValue) -> Optional[str]: None or a blank string becomes None. A value that is not a string raises SEIntegratorAnswerInvalidProblem. A string is stripped.\n- IntegratorAnswer.model_validate({}) is valid: blocked_by == [], assumptions == [], problem is None.\n\nExceptions, package `hscaffold.model.module.ticket.run.integrator.exception`. They are in exception/integrator_answer_exceptions.py and re-exported by exception/__init__.py in a sorted __all__:\n- SEInvalidIntegratorAnswerException(SEInvalidModelException), first in the file\n- SEIntegratorAnswerInvalidAssumptions(SEInvalidIntegratorAnswerException)\n- SEIntegratorAnswerInvalidBlockedBy(SEInvalidIntegratorAnswerException)\n- SEIntegratorAnswerInvalidProblem(SEInvalidIntegratorAnswerException)\n\nEach is raised with (cause, action): cause `Invalid <field>: {value!r}.` and action `Must be ...`. SEInvalidModelException comes from hscaffold.core.exception.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The efficiency analyst's answer model",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/module/rule/efficiency/analyst/__init__.py",
      "src/hscaffold/model/module/rule/efficiency/analyst/analyst.py",
      "src/hscaffold/model/module/rule/efficiency/analyst/exception/__init__.py",
      "src/hscaffold/model/module/rule/efficiency/analyst/exception/efficiency_analyst_answer_exceptions.py"
    ],
    "brief": "Create the Pydantic model `EfficiencyAnalystAnswer` and its exceptions, the typed answer the efficiency analyst gives through the one-shot call (REQ-T06-20 criterion 3, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; UC-F7-06, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md). Follow AGENT.md, Models (D37) and Pydantic models: a `Field(description=...)`, `validate_report` (mode before, no @classmethod) raising its own exception, Google docstrings with Attributes, no logging, and imports of only hscaffold.model and hscaffold.core.exception. Write the exceptions in the grouped file, base first, re-exported in a sorted `__all__`. Make the tests of K02 pass and change no test.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.rule.efficiency.analyst.analyst` (file src/hscaffold/model/module/rule/efficiency/analyst/analyst.py):\n\nclass EfficiencyAnalystAnswer(BaseModel): the structured answer of the efficiency analyst, the report it wrote.\n- model_config = ConfigDict(extra=\"forbid\", frozen=True)\n- report: str = Field(description=\"The text of the efficiency report, in Markdown.\"), required\n- @field_validator(\"report\", mode=\"before\") validate_report(value: JsonValue) -> str: a value that is not a string (None included), or a blank string, raises SEEfficiencyAnalystAnswerInvalidReport. The text is returned stripped.\n\nExceptions, package `hscaffold.model.module.rule.efficiency.analyst.exception`. They are in exception/efficiency_analyst_answer_exceptions.py and re-exported by exception/__init__.py in a sorted __all__:\n- SEInvalidEfficiencyAnalystAnswerException(SEInvalidModelException), first in the file\n- SEEfficiencyAnalystAnswerInvalidReport(SEInvalidEfficiencyAnalystAnswerException)\n\nEach is raised with (cause, action): cause `Invalid report: {value!r}.` and action `Must be ...`. SEInvalidModelException comes from hscaffold.core.exception.",
    "done_when": "`uv run pytest tests/model/module/rule/efficiency/analyst -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/rule/efficiency/analyst` and `uv run mypy src/hscaffold/model/module/rule/efficiency/analyst` report nothing.",
    "interface": "Module `hscaffold.model.module.rule.efficiency.analyst.analyst` (file src/hscaffold/model/module/rule/efficiency/analyst/analyst.py):\n\nclass EfficiencyAnalystAnswer(BaseModel): the structured answer of the efficiency analyst, the report it wrote.\n- model_config = ConfigDict(extra=\"forbid\", frozen=True)\n- report: str = Field(description=\"The text of the efficiency report, in Markdown.\"), required\n- @field_validator(\"report\", mode=\"before\") validate_report(value: JsonValue) -> str: a value that is not a string (None included), or a blank string, raises SEEfficiencyAnalystAnswerInvalidReport. The text is returned stripped.\n\nExceptions, package `hscaffold.model.module.rule.efficiency.analyst.exception`. They are in exception/efficiency_analyst_answer_exceptions.py and re-exported by exception/__init__.py in a sorted __all__:\n- SEInvalidEfficiencyAnalystAnswerException(SEInvalidModelException), first in the file\n- SEEfficiencyAnalystAnswerInvalidReport(SEInvalidEfficiencyAnalystAnswerException)\n\nEach is raised with (cause, action): cause `Invalid report: {value!r}.` and action `Must be ...`. SEInvalidModelException comes from hscaffold.core.exception.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "The cost figure of a ticket's efficiency facts",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/module/rule/efficiency/ticket/ticket.py",
      "src/hscaffold/model/module/rule/efficiency/ticket/exception/__init__.py",
      "src/hscaffold/model/module/rule/efficiency/ticket/exception/ticket_facts_exceptions.py"
    ],
    "brief": "Add the optional `cost` figure to `TicketFacts`, so that the costs of the one-off calls named for a ticket count with its facts (REQ-T06-22 criterion 8, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md; UC-F7-06, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md). Add the field, its `ClassVar` bound, its validator and its exception, list it under Attributes, and change nothing else of the model. Follow AGENT.md, Pydantic models and Exceptions. Make the tests of K03 pass and change no test.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.rule.efficiency.ticket.ticket`, class TicketFacts(BaseModel). Its existing fields, config and validators are unchanged, and it gains:\n- COST_MIN: ClassVar[float] = 0.0\n- cost: Optional[float] = Field(default=None, description=\"The cost of the one-off calls named for the ticket, None meaning not known.\")  # key `cost`\n- @field_validator(\"cost\", mode=\"before\") validate_cost(value: JsonValue) -> Optional[float]: None stays None. A bool, a value that is not an int or a float, or a number below COST_MIN raises SETicketFactsInvalidCost(\"Invalid cost: {value!r}.\", \"Must be a number of at least 0.\"). An int or a float is returned as a float.\n\nExceptions, package `hscaffold.model.module.rule.efficiency.ticket.exception`. SETicketFactsInvalidCost(SEInvalidTicketFactsException) is added to exception/ticket_facts_exceptions.py in name order after the base, and to the sorted __all__ of exception/__init__.py.",
    "done_when": "`uv run pytest tests/model/module/rule/efficiency -n 2`, `uv run pytest tests/module/rule/efficiency/check tests/module/rule/efficiency/collect -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/rule/efficiency/ticket` and `uv run mypy src/hscaffold/model/module/rule/efficiency/ticket` report nothing.",
    "interface": "Module `hscaffold.model.module.rule.efficiency.ticket.ticket`, class TicketFacts(BaseModel). Its existing fields, config and validators are unchanged, and it gains:\n- COST_MIN: ClassVar[float] = 0.0\n- cost: Optional[float] = Field(default=None, description=\"The cost of the one-off calls named for the ticket, None meaning not known.\")  # key `cost`\n- @field_validator(\"cost\", mode=\"before\") validate_cost(value: JsonValue) -> Optional[float]: None stays None. A bool, a value that is not an int or a float, or a number below COST_MIN raises SETicketFactsInvalidCost(\"Invalid cost: {value!r}.\", \"Must be a number of at least 0.\"). An int or a float is returned as a float.\n\nExceptions, package `hscaffold.model.module.rule.efficiency.ticket.exception`. SETicketFactsInvalidCost(SEInvalidTicketFactsException) is added to exception/ticket_facts_exceptions.py in name order after the base, and to the sorted __all__ of exception/__init__.py.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "TicketAgent on the one-shot call, every kind read-only",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/module/ticket/agent/agent.py",
      "src/hscaffold/module/ticket/agent/request/__init__.py",
      "src/hscaffold/module/ticket/agent/request/request.py",
      "tests/module/ticket/plan/planning/helpers.py",
      "tests/module/ticket/plan/planning/test_plan.py",
      "tests/module/ticket/plan/planning/test_refusal.py"
    ],
    "brief": "Move `TicketAgent` onto `OneShotAgent` of T9.19. Afterwards it keeps only its brief (template and values), the answer model its caller passes, and the decorator that maps the call's errors to the ticket family. It builds no AgentRequest, creates no AgentRun, has no TIMEOUT_S, names neither AgentTier nor AgentTool, keeps no retry loop, and catches no SEAgentRunError itself. Specs: REQ-T06-20 criteria 1 to 6 and 9 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), REQ-T06-21 criterion 7 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), REQ-T06-22 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), UC-F5-01 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) and D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).\n\nCreate `TicketRequestBuilder` in module/ticket/agent/request/. The explainer's catalogue entry is `editing`, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) keeps every agent this class asks unable to change a file. So the builder hands the call a catalogue where those kinds are read-only, and conf/app.yaml is left unchanged. Keep the call signatures every caller uses: the stand-in of tests/module/ticket/explanation/stand_in_explainer.py imports `AnswerT` from this module and overrides `ask`; opening.py, planning.py, run.py, gate.py and explanation.py call `TicketAgent(root, adapter)`, `adapter_for` and `ask` and are not changed. Follow AGENT.md: Logging (a lazy log at each level that applies, ERROR before each raise, never the brief or the answer), Messages, Docstrings, and the banners with async after sync. Make the tests of K04 pass and change no test. If a test outside tests/module/ticket/agent/ breaks, report it in blocked_by (TKT-19).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.agent.request.request` (file src/hscaffold/module/ticket/agent/request/request.py, with an empty-docstring-free __init__.py beside it):\nclass TicketRequestBuilder(AgentRunRequestBuilder): the request builder of the ticket module's calls, which keeps every kind they ask read-only.\n- __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None  # stores its own logger, never passed to super().__init__\n- kind_catalog(self) -> AgentKindCatalog: the shipped catalogue (super().kind_catalog()), with each entry whose tools are AgentToolSet.EDITING given AgentToolSet.READ_ONLY. Tier and timeout are kept, other entries are unchanged, and it is built once and cached. Raises SEAgentKindCatalogUnreadable as the base does.\n  Imports: AgentRunRequestBuilder from hscaffold.engine.orchestrator.run.agent.request, AgentKindCatalog from hscaffold.model.engine.orchestrator.run.agent.kind.catalog.catalog, AgentToolSet from hscaffold.model.engine.orchestrator.run.agent.kind.enums, AppConfigFile from hscaffold.core.config.app.file.\n\nModule `hscaffold.module.ticket.agent.agent`:\nAnswerT = TypeVar(\"AnswerT\", bound=BaseModel)  # kept importable from this module\nclass TicketAgent: the call through which the ticket module asks one agent for a structured answer, on OneShotAgent. It has no TIMEOUT_S and builds no AgentRequest or AgentRun.\n- __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n  Attributes: root, adapter, lookup (AdapterLookup() when None), journal, throttle, credit (each given to every call, the call's default when None), requests (TicketRequestBuilder()), logger.\n- adapter_for(self, config: HarnessConfig) -> AiToolAdapter: unchanged. Returns the given adapter, else the first tool of ai-tools. Raises SETicketToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\").\n- routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting: AgentRouting(config, lookup=self.lookup) when no adapter was given, else AgentRouting(config, adapters={AgentRouting(config).tool_for(kind): self.adapter}). Raises SERoutingToolMissingError when the kind is not routed and ai-tools lists no tool.\n- async ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str], answer: Type[AnswerT]) -> AnswerT: fills the template with BriefRenderer, then executes OneShotAgentFactory(kind, ticket_id, brief, answer, config, self.root, ticket=ticket_id, routing=self.routing_for(config, kind), requests=self.requests, throttle=self.throttle, credit=self.credit, journal=self.journal).create() and returns its `answer`. The decorator that maps the call's errors is AsyncCallGuard of hscaffold.core.call.guard.coroutine.guard, built per call, with no policy of its own, since the call retries. A private helper rebuilds the refusal message from the cause.\n  Raises:\n  - SETicketAgentAnswerInvalid(\"The <kind> agent of <ticket> gave no usable answer.\", \"Run the command again, and check the AI tool.\") from SEAgentNotDone or SEAgentWriteRefused.\n  - SETicketAgentAnswerInvalid(\"The <kind> answer of <ticket> is refused: <cause of the model exception>\", <its action>) from the SEInvalidModelException behind SEAgentAnswerInvalid.\n  - SETicketAgentAnswerInvalid(\"The <kind> answer of <ticket> is refused in the field <dotted loc>: <pydantic msg>.\", \"Run the command again.\") from the ValidationError behind SEAgentAnswerInvalid.\n  - SETicketToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\") from SERoutingToolMissingError.\n  - SETemplateVariableMissing when a placeholder has no value.\n  - SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable pass through unchanged, and so do the SEScratchError errors that are not a refused write.\n  Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentAnswerInvalid, SEAgentNotDone, SEAgentUnavailable from hscaffold.engine.orchestrator.run.agent.exception; SEAgentWriteRefused from hscaffold.engine.orchestrator.worktree.scratch.exception; AgentRouting from hscaffold.engine.orchestrator.routing.routing; SERoutingToolMissingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.",
    "done_when": "`uv run pytest tests/module/ticket/agent -n 2`, `uv run pytest tests/module/ticket/explanation tests/module/ticket/opening -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/ticket/agent` and `uv run mypy src/hscaffold/module/ticket/agent` report nothing, and `grep -rnE 'AgentRunFactory|AgentRequest\\b|AgentTier|AgentTool\\b|TIMEOUT_S' src/hscaffold/module/ticket/agent` prints nothing.",
    "interface": "Module `hscaffold.module.ticket.agent.request.request` (file src/hscaffold/module/ticket/agent/request/request.py, with an empty-docstring-free __init__.py beside it):\nclass TicketRequestBuilder(AgentRunRequestBuilder): the request builder of the ticket module's calls, which keeps every kind they ask read-only.\n- __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None  # stores its own logger, never passed to super().__init__\n- kind_catalog(self) -> AgentKindCatalog: the shipped catalogue (super().kind_catalog()), with each entry whose tools are AgentToolSet.EDITING given AgentToolSet.READ_ONLY. Tier and timeout are kept, other entries are unchanged, and it is built once and cached. Raises SEAgentKindCatalogUnreadable as the base does.\n  Imports: AgentRunRequestBuilder from hscaffold.engine.orchestrator.run.agent.request, AgentKindCatalog from hscaffold.model.engine.orchestrator.run.agent.kind.catalog.catalog, AgentToolSet from hscaffold.model.engine.orchestrator.run.agent.kind.enums, AppConfigFile from hscaffold.core.config.app.file.\n\nModule `hscaffold.module.ticket.agent.agent`:\nAnswerT = TypeVar(\"AnswerT\", bound=BaseModel)  # kept importable from this module\nclass TicketAgent: the call through which the ticket module asks one agent for a structured answer, on OneShotAgent. It has no TIMEOUT_S and builds no AgentRequest or AgentRun.\n- __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n  Attributes: root, adapter, lookup (AdapterLookup() when None), journal, throttle, credit (each given to every call, the call's default when None), requests (TicketRequestBuilder()), logger.\n- adapter_for(self, config: HarnessConfig) -> AiToolAdapter: unchanged. Returns the given adapter, else the first tool of ai-tools. Raises SETicketToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\").\n- routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting: AgentRouting(config, lookup=self.lookup) when no adapter was given, else AgentRouting(config, adapters={AgentRouting(config).tool_for(kind): self.adapter}). Raises SERoutingToolMissingError when the kind is not routed and ai-tools lists no tool.\n- async ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str], answer: Type[AnswerT]) -> AnswerT: fills the template with BriefRenderer, then executes OneShotAgentFactory(kind, ticket_id, brief, answer, config, self.root, ticket=ticket_id, routing=self.routing_for(config, kind), requests=self.requests, throttle=self.throttle, credit=self.credit, journal=self.journal).create() and returns its `answer`. The decorator that maps the call's errors is AsyncCallGuard of hscaffold.core.call.guard.coroutine.guard, built per call, with no policy of its own, since the call retries. A private helper rebuilds the refusal message from the cause.\n  Raises:\n  - SETicketAgentAnswerInvalid(\"The <kind> agent of <ticket> gave no usable answer.\", \"Run the command again, and check the AI tool.\") from SEAgentNotDone or SEAgentWriteRefused.\n  - SETicketAgentAnswerInvalid(\"The <kind> answer of <ticket> is refused: <cause of the model exception>\", <its action>) from the SEInvalidModelException behind SEAgentAnswerInvalid.\n  - SETicketAgentAnswerInvalid(\"The <kind> answer of <ticket> is refused in the field <dotted loc>: <pydantic msg>.\", \"Run the command again.\") from the ValidationError behind SEAgentAnswerInvalid.\n  - SETicketToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\") from SERoutingToolMissingError.\n  - SETemplateVariableMissing when a placeholder has no value.\n  - SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable pass through unchanged, and so do the SEScratchError errors that are not a refused write.\n  Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentAnswerInvalid, SEAgentNotDone, SEAgentUnavailable from hscaffold.engine.orchestrator.run.agent.exception; SEAgentWriteRefused from hscaffold.engine.orchestrator.worktree.scratch.exception; AgentRouting from hscaffold.engine.orchestrator.routing.routing; SERoutingToolMissingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "The reviewer call without its own retry loop",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/ticket/review/agent/agent.py"
    ],
    "brief": "Remove the retry loop of `ReviewAgent.review`. The one-shot call behind `TicketAgent.ask` now retries by its policy (two attempts by default), and the reviewer keeps only its brief (templates and values), its answer model `ReviewAnswer` and the decorator that maps `SETicketAgentAnswerInvalid` to `SETicketReviewNoVerdict`, with the same message as today. Specs: REQ-T06-20 criteria 5 and 6 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), REQ-T06-21 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), UC-F5-06 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md) and D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). Keep every public signature: the stand-ins of tests/module/ticket/review/review/ and tests/module/ticket/review/panel/ subclass it. Update the docstring of ATTEMPTS_MAX: it is named only in the message, as the attempts of the call's default policy. Follow AGENT.md Logging and Messages. Make the tests of K05 pass and change no test.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.review.agent.agent`:\nclass ReviewAgent: the call of the reviewer agent, with its prompts (UC-F5-06).\n- TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"ticket\", \"review\"); FULL_FILE = \"full.md\"; CONFIRM_FILE = \"confirm.md\"; NONE = \"None.\"\n- ATTEMPTS_MAX: ClassVar[int] = 2  # the attempts of the call's default policy `agent.default`, named only in the message, with no loop\n- __init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None  # agent defaults to TicketAgent(root)\n- for_lens(self, lens: ReviewLens) -> ReviewAgent  # unchanged\n- values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewPlaceholders  # unchanged\n- async review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer: one call of self.agent.ask(config, AgentKind.REVIEWER, ticket_id, template, values, ReviewAnswer), decorated by AsyncCallGuard(SETicketReviewNoVerdict, cause=f\"The reviewer of {ticket_id} gave no valid verdict in {self.ATTEMPTS_MAX} attempts.\", action=\"Run the review again.\", mapped=(SETicketAgentAnswerInvalid,)) with no policy. It logs at INFO the counts of blocking and follow-up findings.\n  Raises: SETicketReviewNoVerdict when the call's answer is refused for good; SETicketToolMissing when there is no AI tool. SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable pass through unchanged.\n\nIt relies on TicketAgent (module hscaffold.module.ticket.agent.agent):\n- __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None)\n- async ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str], answer: Type[AnswerT]) -> AnswerT, which raises SETicketAgentAnswerInvalid after the call's two attempts and runs every kind read-only in a throwaway worktree.\n\nExceptions: SETicketReviewNoVerdict from hscaffold.module.ticket.review.exception; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.",
    "done_when": "`uv run pytest tests/module/ticket/review -n 2` and `uv run pytest tests/convention -n 2` pass, `uv run ruff check src/hscaffold/module/ticket/review/agent` and `uv run mypy src/hscaffold/module/ticket/review/agent` report nothing, and the file holds no `for attempt` loop and no `except SETicketAgentAnswerInvalid`.",
    "interface": "Module `hscaffold.module.ticket.review.agent.agent`:\nclass ReviewAgent: the call of the reviewer agent, with its prompts (UC-F5-06).\n- TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"ticket\", \"review\"); FULL_FILE = \"full.md\"; CONFIRM_FILE = \"confirm.md\"; NONE = \"None.\"\n- ATTEMPTS_MAX: ClassVar[int] = 2  # the attempts of the call's default policy `agent.default`, named only in the message, with no loop\n- __init__(self, root: Path, agent: Optional[TicketAgent] = None, lens: ReviewLens = ReviewLens.SPECIFICATIONS, logger: Optional[Logger] = None) -> None  # agent defaults to TicketAgent(root)\n- for_lens(self, lens: ReviewLens) -> ReviewAgent  # unchanged\n- values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewPlaceholders  # unchanged\n- async review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer: one call of self.agent.ask(config, AgentKind.REVIEWER, ticket_id, template, values, ReviewAnswer), decorated by AsyncCallGuard(SETicketReviewNoVerdict, cause=f\"The reviewer of {ticket_id} gave no valid verdict in {self.ATTEMPTS_MAX} attempts.\", action=\"Run the review again.\", mapped=(SETicketAgentAnswerInvalid,)) with no policy. It logs at INFO the counts of blocking and follow-up findings.\n  Raises: SETicketReviewNoVerdict when the call's answer is refused for good; SETicketToolMissing when there is no AI tool. SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable pass through unchanged.\n\nIt relies on TicketAgent (module hscaffold.module.ticket.agent.agent):\n- __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None)\n- async ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str], answer: Type[AnswerT]) -> AnswerT, which raises SETicketAgentAnswerInvalid after the call's two attempts and runs every kind read-only in a throwaway worktree.\n\nExceptions: SETicketReviewNoVerdict from hscaffold.module.ticket.review.exception; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "The integrator on the one-shot call in the main checkout",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K09",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/integration/integration.py"
    ],
    "brief": "Move the integrator call of `TicketIntegration._resolve` onto `OneShotAgent`, as kind `integrator`, with `IntegratorAnswer` as its answer and the main checkout as its folder (an editing kind works in the folder its caller gives). Specs: REQ-T06-20 criterion 6 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), REQ-T06-21 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), BR-F5-04 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).\n\nRemove TIMEOUT_S and the imports of AgentRunFactory, AgentRunRequestBuilder and AgentStatus, and catch no SEAgentRunError: the mapping is the AsyncCallGuard decorator. Keep the HEAD check and every other behaviour. The constructor keeps its six positional parameters, because src/hscaffold/module/ticket/run/run.py (held by T9.30) calls it unchanged; the new parameters are optional and come before `logger`. Read harness.yaml only when the integrator is called and no config was given. Follow AGENT.md Logging, Messages and Docstrings (list the new attributes). Make the tests of K06 pass and change no test. If a test of tests/module/ticket/run/ outside integration/ breaks, report it in blocked_by (TKT-19).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.run.integration.integration`:\nclass TicketIntegration: the integration of the pending hand-offs into the main checkout, and the record of what happened. It has no TIMEOUT_S and builds no AgentRequest or AgentRun.\n- APPENDED_EVENT, CONFLICT_EVENT, FORWARD_EVENT, GIVEN_EVENT, GRAPH_EVENT, TESTS_AGENT: unchanged ClassVars\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], recorder: JournalRecorder, progress: TicketProgressFile, adapter: AiToolAdapter, config: Optional[HarnessConfig] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n  config: the validated harness.yaml, read from root / CONFIG_FILE with HarnessConfigFile().load only when the integrator is called, when None. journal, throttle and credit: given to the call, the call's default when None.\n- give(self, task_id: str, path: str) -> None  # unchanged\n- take_forwarded(self) -> List[ForwardedChange]  # unchanged\n- async integrate(self, task_ids: List[str]) -> List[HandoffRefusal]  # unchanged contract\n  Raises: SETicketRunConflictUnresolved when the integrator fails, does not end done, moves HEAD, or harness.yaml cannot be used; SETicketRunDocumentClaimed as today.\n- The private _resolve(task_id, owners, forwarded) works this way:\n  - The brief is WorkerPrompt().integrator(...).\n  - The routing is TicketAgent(self.root, self.adapter).routing_for(config, AgentKind.INTEGRATOR).\n  - It reads HEAD, then executes OneShotAgentFactory(AgentKind.INTEGRATOR, task_id, brief, IntegratorAnswer, config, self.root, folder=self.root, ticket=self.ticket_id, routing=routing, throttle=self.throttle, credit=self.credit, journal=self.journal).create(), decorated by AsyncCallGuard(SETicketRunConflictUnresolved, cause=f\"The integrator did not resolve the conflict of {task_id} on {paths}.\", action=\"Resolve the conflict by hand, then run the ticket again.\", mapped=(SEAgentRunError, SERoutingError)).\n  - When HEAD moved, it raises the same SETicketRunConflictUnresolved.\n  - Then it applies the rest of the patch, removes the hand-off, records the task and adds CONFLICT_EVENT, as today.\n  - Nothing stages, commits or moves HEAD.\n\nModels and helpers used:\n- IntegratorAnswer(BaseModel) from hscaffold.model.module.ticket.run.integrator.integrator, with fields blocked_by: List[str] = [] (key blocked-by), assumptions: List[str] = [], problem: Optional[str] = None. model_validate({}) is valid, and `status` is dropped by the call.\n- TicketAgent.routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting from hscaffold.module.ticket.agent.agent.\n- Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentRunError from hscaffold.engine.orchestrator.run.agent.exception; SERoutingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; HarnessConfigFile from hscaffold.core.config.file; SEHarnessFileError from hscaffold.core.config.exception; SEInvalidHarnessConfigException from hscaffold.model.core.config.harness.config.exception; SETicketRunConflictUnresolved from hscaffold.module.ticket.run.exception.",
    "done_when": "`uv run pytest tests/module/ticket/run/integration -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/ticket/run/integration` and `uv run mypy src/hscaffold/module/ticket/run/integration` report nothing, and `grep -nE 'AgentRunFactory|AgentRunRequestBuilder|TIMEOUT_S|except SEAgentRunError' src/hscaffold/module/ticket/run/integration/integration.py` prints nothing.",
    "interface": "Module `hscaffold.module.ticket.run.integration.integration`:\nclass TicketIntegration: the integration of the pending hand-offs into the main checkout, and the record of what happened. It has no TIMEOUT_S and builds no AgentRequest or AgentRun.\n- APPENDED_EVENT, CONFLICT_EVENT, FORWARD_EVENT, GIVEN_EVENT, GRAPH_EVENT, TESTS_AGENT: unchanged ClassVars\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], recorder: JournalRecorder, progress: TicketProgressFile, adapter: AiToolAdapter, config: Optional[HarnessConfig] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n  config: the validated harness.yaml, read from root / CONFIG_FILE with HarnessConfigFile().load only when the integrator is called, when None. journal, throttle and credit: given to the call, the call's default when None.\n- give(self, task_id: str, path: str) -> None  # unchanged\n- take_forwarded(self) -> List[ForwardedChange]  # unchanged\n- async integrate(self, task_ids: List[str]) -> List[HandoffRefusal]  # unchanged contract\n  Raises: SETicketRunConflictUnresolved when the integrator fails, does not end done, moves HEAD, or harness.yaml cannot be used; SETicketRunDocumentClaimed as today.\n- The private _resolve(task_id, owners, forwarded) works this way:\n  - The brief is WorkerPrompt().integrator(...).\n  - The routing is TicketAgent(self.root, self.adapter).routing_for(config, AgentKind.INTEGRATOR).\n  - It reads HEAD, then executes OneShotAgentFactory(AgentKind.INTEGRATOR, task_id, brief, IntegratorAnswer, config, self.root, folder=self.root, ticket=self.ticket_id, routing=routing, throttle=self.throttle, credit=self.credit, journal=self.journal).create(), decorated by AsyncCallGuard(SETicketRunConflictUnresolved, cause=f\"The integrator did not resolve the conflict of {task_id} on {paths}.\", action=\"Resolve the conflict by hand, then run the ticket again.\", mapped=(SEAgentRunError, SERoutingError)).\n  - When HEAD moved, it raises the same SETicketRunConflictUnresolved.\n  - Then it applies the rest of the patch, removes the hand-off, records the task and adds CONFLICT_EVENT, as today.\n  - Nothing stages, commits or moves HEAD.\n\nModels and helpers used:\n- IntegratorAnswer(BaseModel) from hscaffold.model.module.ticket.run.integrator.integrator, with fields blocked_by: List[str] = [] (key blocked-by), assumptions: List[str] = [], problem: Optional[str] = None. model_validate({}) is valid, and `status` is dropped by the call.\n- TicketAgent.routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting from hscaffold.module.ticket.agent.agent.\n- Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentRunError from hscaffold.engine.orchestrator.run.agent.exception; SERoutingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; HarnessConfigFile from hscaffold.core.config.file; SEHarnessFileError from hscaffold.core.config.exception; SEInvalidHarnessConfigException from hscaffold.model.core.config.harness.config.exception; SETicketRunConflictUnresolved from hscaffold.module.ticket.run.exception.",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "The efficiency report writing on the one-shot call",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K10",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/rule/efficiency/writing/writing.py"
    ],
    "brief": "Move `EfficiencyReportWriting.analyse` onto `OneShotAgent`, as kind `efficiency-analyst`, with `EfficiencyAnalystAnswer` as its answer. The analyst is read-only, so it works in a throwaway worktree. Remove TIMEOUT_S, `_adapter` and the imports of AgentRunFactory, AgentRunRequestBuilder and AgentStatus, and catch no SEAgentRunError itself. Specs: REQ-T06-20 criterion 6 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), REQ-T06-21 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md) and D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). `analyse(prompt)` appends ANSWER_LINE to whatever prompt it is given, so `EpicReportWriting` (src/hscaffold/module/rule/efficiency/epic/writing/writing.py, outside this ticket) keeps working unchanged. Keep the constructor's positional order, since the epic writing and src/hscaffold/module/ticket/phase/end/end.py call it. The messages and exit codes stay as today. Follow AGENT.md Logging (no prompt, answer or report text logged), Messages and Docstrings. Make the tests of K07 pass and change no test.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.efficiency.writing.writing`:\nclass EfficiencyReportWriting(RulesFlow): the flow that has the efficiency analyst write the report of a done phase (UC-F7-06). It has no TIMEOUT_S and builds no AgentRequest or AgentRun.\n- TASK_ID: ClassVar[str] = \"efficiency\"; TEMPLATE: ClassVar[str] = \"rule/efficiency-report.md\"\n- ANSWER_LINE: ClassVar[str]  # the last part of every brief, asking for one JSON object and nothing else, whose only key `report` holds the report\n- __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, checker: Optional[EfficiencyReportCheck] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n- template(self) -> str  # unchanged\n- prompt(self, facts: PhaseFacts, previous: Optional[str], template: str) -> str: as today, but the first part reads \"Write the efficiency report of <phase> from this template.\" without \"and answer with the report only\"\n- async analyse(self, prompt: str) -> str: config = self.harness(). The brief is prompt + \"\\n\\n\" + ANSWER_LINE. It executes OneShotAgentFactory(AgentKind.EFFICIENCY_ANALYST, self.TASK_ID, brief, EfficiencyAnalystAnswer, config, self.root, routing=TicketAgent(self.root, self.adapter).routing_for(config, AgentKind.EFFICIENCY_ANALYST), throttle=self.throttle, credit=self.credit, journal=self.journal).create() and returns answer.report. The errors are mapped by the class's decorator (AsyncCallGuard of hscaffold.core.call.guard.coroutine.guard, built per call), with a private helper only where a message quotes the caught error.\n  Raises:\n  - SEEfficiencyAnalystFailedError(\"The efficiency analyst gave no report.\", \"Write the report again.\") from SEAgentNotDone, SEAgentAnswerInvalid or SEAgentWriteRefused.\n  - SEEfficiencyAnalystFailedError(f\"The efficiency analyst could not run: {error}\", \"Check the AI tool, then write the report again.\") from any other SEAgentRunError or SEScratchError.\n  - SETicketToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\") from SERoutingToolMissingError.\n  - SERuleConfigRefusedError when harness.yaml cannot be used.\n- async write(self, phase: str) -> ExitCode  # unchanged contract: SUCCESS when the report is kept, FAILURE when its check finds problems. Raises SEEfficiencyPhaseNotDoneError and SEEfficiencyAnalystFailedError.\n\nModels and helpers used:\n- EfficiencyAnalystAnswer(BaseModel) from hscaffold.model.module.rule.efficiency.analyst.analyst, field report: str (required, stripped, a blank one refused).\n- TicketAgent.routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting from hscaffold.module.ticket.agent.agent.\n- Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentAnswerInvalid, SEAgentNotDone, SEAgentRunError from hscaffold.engine.orchestrator.run.agent.exception; SEAgentWriteRefused, SEScratchError from hscaffold.engine.orchestrator.worktree.scratch.exception; SERoutingToolMissingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; SEEfficiencyAnalystFailedError and SEEfficiencyPhaseNotDoneError from hscaffold.module.rule.efficiency.exception; SETicketToolMissing from hscaffold.module.ticket.exception.",
    "done_when": "`uv run pytest tests/module/rule/efficiency -n 2`, `uv run pytest tests/module/ticket/phase -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/rule/efficiency/writing` and `uv run mypy src/hscaffold/module/rule/efficiency/writing` report nothing, and `grep -nE 'AgentRunFactory|AgentRunRequestBuilder|TIMEOUT_S|except SEAgentRunError' src/hscaffold/module/rule/efficiency/writing/writing.py` prints nothing.",
    "interface": "Module `hscaffold.module.rule.efficiency.writing.writing`:\nclass EfficiencyReportWriting(RulesFlow): the flow that has the efficiency analyst write the report of a done phase (UC-F7-06). It has no TIMEOUT_S and builds no AgentRequest or AgentRun.\n- TASK_ID: ClassVar[str] = \"efficiency\"; TEMPLATE: ClassVar[str] = \"rule/efficiency-report.md\"\n- ANSWER_LINE: ClassVar[str]  # the last part of every brief, asking for one JSON object and nothing else, whose only key `report` holds the report\n- __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, checker: Optional[EfficiencyReportCheck] = None, journal: Optional[CallJournal] = None, throttle: Optional[MachineThrottle] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n- template(self) -> str  # unchanged\n- prompt(self, facts: PhaseFacts, previous: Optional[str], template: str) -> str: as today, but the first part reads \"Write the efficiency report of <phase> from this template.\" without \"and answer with the report only\"\n- async analyse(self, prompt: str) -> str: config = self.harness(). The brief is prompt + \"\\n\\n\" + ANSWER_LINE. It executes OneShotAgentFactory(AgentKind.EFFICIENCY_ANALYST, self.TASK_ID, brief, EfficiencyAnalystAnswer, config, self.root, routing=TicketAgent(self.root, self.adapter).routing_for(config, AgentKind.EFFICIENCY_ANALYST), throttle=self.throttle, credit=self.credit, journal=self.journal).create() and returns answer.report. The errors are mapped by the class's decorator (AsyncCallGuard of hscaffold.core.call.guard.coroutine.guard, built per call), with a private helper only where a message quotes the caught error.\n  Raises:\n  - SEEfficiencyAnalystFailedError(\"The efficiency analyst gave no report.\", \"Write the report again.\") from SEAgentNotDone, SEAgentAnswerInvalid or SEAgentWriteRefused.\n  - SEEfficiencyAnalystFailedError(f\"The efficiency analyst could not run: {error}\", \"Check the AI tool, then write the report again.\") from any other SEAgentRunError or SEScratchError.\n  - SETicketToolMissing(\"The configuration lists no AI tool.\", \"Add an AI tool to ai-tools in harness.yaml.\") from SERoutingToolMissingError.\n  - SERuleConfigRefusedError when harness.yaml cannot be used.\n- async write(self, phase: str) -> ExitCode  # unchanged contract: SUCCESS when the report is kept, FAILURE when its check finds problems. Raises SEEfficiencyPhaseNotDoneError and SEEfficiencyAnalystFailedError.\n\nModels and helpers used:\n- EfficiencyAnalystAnswer(BaseModel) from hscaffold.model.module.rule.efficiency.analyst.analyst, field report: str (required, stripped, a blank one refused).\n- TicketAgent.routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting from hscaffold.module.ticket.agent.agent.\n- Imports: OneShotAgentFactory from hscaffold.engine.orchestrator.run.agent.call.factory.factory; SEAgentAnswerInvalid, SEAgentNotDone, SEAgentRunError from hscaffold.engine.orchestrator.run.agent.exception; SEAgentWriteRefused, SEScratchError from hscaffold.engine.orchestrator.worktree.scratch.exception; SERoutingToolMissingError from hscaffold.engine.orchestrator.routing.exception; CallJournal from hscaffold.engine.orchestrator.run.journal.call.call; MachineThrottle from hscaffold.engine.orchestrator.limit.throttle.throttle; CreditCheck from hscaffold.engine.orchestrator.limit.credit.check; SEEfficiencyAnalystFailedError and SEEfficiencyPhaseNotDoneError from hscaffold.module.rule.efficiency.exception; SETicketToolMissing from hscaffold.module.ticket.exception.",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "The efficiency facts count the journal's calls of each ticket",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/rule/efficiency/fact/fact.py"
    ],
    "brief": "Make `PhaseFactsReader` count the lines of the call journal (`CallJournal`, T9.19) that name a ticket of the phase. Their timings, tokens and costs count with the ticket's, under their kind, and each call once (REQ-T06-22 criterion 8, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md; UC-F7-06, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md; D59, docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). `read` reads the journal once per phase (NFR-PERF-08, docs/specs/05-non-functional/performance.md). Keep `ticket(ticket_id, done)` callable as today, since the epic fact reader calls it. Never log a brief or a ticket text, only counts and ids (NFR-SEC-02). Follow AGENT.md Logging, Docstrings (list `journal` under Attributes) and the banners. Make the tests of K08 pass and change no test.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.efficiency.fact.fact`:\nclass PhaseFactsReader: collects the facts of a phase from the repository and the call journal, the same way at each read.\n- PHASE_PATTERN, TICKETS_FOLDER, CONFIG_FILE: unchanged ClassVars\n- __init__(self, root: Path, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None  # journal: CallJournal(root) when None\n- phase(self, text: str) -> str  # unchanged\n- ticket_ids(self, phase: str) -> List[str]  # unchanged\n- journal_calls(self, ticket_id: str, records: List[CallRecord]) -> List[CallRecord]: the records whose `ticket` is ticket_id, each `call` id once (its first line), in journal order\n- ticket(self, ticket_id: str, done: bool, records: Optional[List[CallRecord]] = None) -> TicketFacts: records are the journal lines, read from self.journal when None. The ticket's figures are counted this way:\n  - calls: the PROGRESS.md calls plus journal_calls.\n  - agent-time-s: the PROGRESS durations plus each journal call's ended minus started, rounded down to whole seconds. None when there is no call at all.\n  - tokens: by agent kind then model. Each journal call's tokens go under its record.kind.value, summed with the PROGRESS totals. None when there is no call, or when any counted call or total has unknown tokens.\n  - cost: the sum of the journal calls' costs. None when there is no journal call, or when one has a cost of None.\n  Raises SECallJournalUnreadable when the journal cannot be read (passed through).\n- async read(self, phase: str) -> PhaseFacts: reads the journal once, then calls ticket(item, done, records) for each ticket. Raises SEEfficiencyPhaseInvalidError, SEEfficiencyPhaseUnknownError and SECallJournalUnreadable.\n\nModels and helpers used:\n- CallJournal(project: Path, home: Optional[Path] = None, logger=None) from hscaffold.engine.orchestrator.run.journal.call.call, with append(record: CallRecord) -> None and read() -> List[CallRecord].\n- SECallJournalUnreadable from hscaffold.engine.orchestrator.run.journal.call.exception.\n- CallRecord from hscaffold.model.engine.orchestrator.run.journal.call.call, with fields call: str, kind: AgentKind, task: str, ticket: Optional[str], command: Optional[str], tool: str, provider, model, reasoning, started: datetime, ended: datetime, attempts: int, waited_s: float, status: CallStatus, error: Optional[str], tokens: Optional[Dict[str, int]] (per model), cost: Optional[float].\n- TicketFacts (hscaffold.model.module.rule.efficiency.ticket.ticket) gains cost: Optional[float] = None (key `cost`, at least 0, a bool refused with SETicketFactsInvalidCost).",
    "done_when": "`uv run pytest tests/module/rule/efficiency -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/rule/efficiency/fact` and `uv run mypy src/hscaffold/module/rule/efficiency/fact` report nothing.",
    "interface": "Module `hscaffold.module.rule.efficiency.fact.fact`:\nclass PhaseFactsReader: collects the facts of a phase from the repository and the call journal, the same way at each read.\n- PHASE_PATTERN, TICKETS_FOLDER, CONFIG_FILE: unchanged ClassVars\n- __init__(self, root: Path, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, journal: Optional[CallJournal] = None, logger: Optional[Logger] = None) -> None  # journal: CallJournal(root) when None\n- phase(self, text: str) -> str  # unchanged\n- ticket_ids(self, phase: str) -> List[str]  # unchanged\n- journal_calls(self, ticket_id: str, records: List[CallRecord]) -> List[CallRecord]: the records whose `ticket` is ticket_id, each `call` id once (its first line), in journal order\n- ticket(self, ticket_id: str, done: bool, records: Optional[List[CallRecord]] = None) -> TicketFacts: records are the journal lines, read from self.journal when None. The ticket's figures are counted this way:\n  - calls: the PROGRESS.md calls plus journal_calls.\n  - agent-time-s: the PROGRESS durations plus each journal call's ended minus started, rounded down to whole seconds. None when there is no call at all.\n  - tokens: by agent kind then model. Each journal call's tokens go under its record.kind.value, summed with the PROGRESS totals. None when there is no call, or when any counted call or total has unknown tokens.\n  - cost: the sum of the journal calls' costs. None when there is no journal call, or when one has a cost of None.\n  Raises SECallJournalUnreadable when the journal cannot be read (passed through).\n- async read(self, phase: str) -> PhaseFacts: reads the journal once, then calls ticket(item, done, records) for each ticket. Raises SEEfficiencyPhaseInvalidError, SEEfficiencyPhaseUnknownError and SECallJournalUnreadable.\n\nModels and helpers used:\n- CallJournal(project: Path, home: Optional[Path] = None, logger=None) from hscaffold.engine.orchestrator.run.journal.call.call, with append(record: CallRecord) -> None and read() -> List[CallRecord].\n- SECallJournalUnreadable from hscaffold.engine.orchestrator.run.journal.call.exception.\n- CallRecord from hscaffold.model.engine.orchestrator.run.journal.call.call, with fields call: str, kind: AgentKind, task: str, ticket: Optional[str], command: Optional[str], tool: str, provider, model, reasoning, started: datetime, ended: datetime, attempts: int, waited_s: float, status: CallStatus, error: Optional[str], tokens: Optional[Dict[str, int]] (per model), cost: Optional[float].\n- TicketFacts (hscaffold.model.module.rule.efficiency.ticket.ticket) gains cost: Optional[float] = None (key `cost`, at least 0, a bool refused with SETicketFactsInvalidCost).",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "READMEs of the ticket module and its models",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K12",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/model/module/ticket/README.md"
    ],
    "brief": "Update the READMEs of src/hscaffold/module/ticket/ and src/hscaffold/model/module/ticket/ for the code of K12, K13 and K14 and the model of K09, following the `readme` skill (.claude/skills/readme/) and TICKET rule TKT-29 (docs/harness/rules/tkt-29.md).\n\nSay how it works now:\n- `TicketAgent` asks every agent through the engine's one-shot call (D59, docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; REQ-T06-20, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md);\n- the tier, tools and time limit of each kind come from its catalogue entry (REQ-T06-21, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md);\n- `TicketRequestBuilder` keeps the kinds the ticket module asks read-only, in a throwaway worktree (REQ-T06-23, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md);\n- the reviewer has no retry loop of its own (UC-F5-06, docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md);\n- the integrator runs in the main checkout with `IntegratorAnswer`, never committing (BR-F5-04, docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md);\n- each call writes a line to the call journal (REQ-T06-22, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md).\n\nUpdate the Mermaid diagram where the call path changed. Do not draw or change any `.graphify/` file (TKT-29). Do not change a container's README (src/hscaffold/module/README.md, src/hscaffold/README.md). Note: src/hscaffold/module/ticket/README.md is also held by the open ticket T9.30, so this task runs once T9.30 has released it.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K18",
    "title": "READMEs of the rule module and its models",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K11",
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/model/module/rule/README.md"
    ],
    "brief": "Update the READMEs of src/hscaffold/module/rule/ and src/hscaffold/model/module/rule/ for the code of K15 and K16 and the models of K10 and K11, following the `readme` skill (.claude/skills/readme/) and TICKET rule TKT-29 (docs/harness/rules/tkt-29.md).\n\nSay how it works now:\n- the efficiency analyst is asked through the engine's one-shot call, as kind `efficiency-analyst`, read-only in a throwaway worktree, and answers `EfficiencyAnalystAnswer` (D59, docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md; REQ-T06-20, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md; REQ-T06-23, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md);\n- the facts of a phase count the call-journal lines that name its tickets, each call once, under its kind, with the new `cost` figure of `TicketFacts` (REQ-T06-22 criterion 8, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md; UC-F7-06, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md).\n\nUpdate the Mermaid diagram where the flow changed. Do not draw or change any `.graphify/` file (TKT-29). Do not change a container's README. Note: these READMEs are also held by the open tickets T9.30 (both) and T9.41 (src/hscaffold/module/rule/README.md), so this task runs once they have released them.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` print nothing.",
    "interface": "",
    "wave": 4
  }
]
```

</details>
