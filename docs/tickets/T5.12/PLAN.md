# 🎫 T5.12: Timings, tokens and the efficiency report

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-07](../../specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)
- [📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)
- [🗃️ E-F7-03](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md)
- [📜 D57](../../specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md)
- [📏 BR-F5-05 One commit per ticket, with only its own files](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)
- [📏 BR-F5-08 The start rule](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)
- [⚙️ T6 Orchestrator](../../specs/03-technical/t06-orchestrator/README.md)
- [⏱️ Performance](../../specs/05-non-functional/performance.md)
<!-- /ticket:specs -->

## 📑 Summary

T5.12 plan: 26 tasks in four layers, kept clear of every file another open ticket holds.

- **Timings and tokens (REQ-T06-07).** A frozen `AgentCall` model in `model/module/ticket/timing/call/`. A `TicketTimings` class in `module/ticket/timing/` keeps one row per agent call, with its call id, in a Timings section of `PROGRESS.md`. It adds a totals table per agent. A call id already recorded is never written again. An agent's tokens read `not known` when any of its calls reported none, so no estimate is ever written. `TaskWorker` records its call after each agent run.
- **Efficiency report (UC-F7-06, E-F7-03).** The models `TicketFacts`, `PhaseFacts` and `EfficiencyFinding` and the enums `EfficiencySection` and `LeverPriority`. In `module/rule/efficiency/`:
  - a deterministic `PhaseFactsReader` that reads the facts of a phase;
  - `EfficiencyReportFile`, which reads and writes `EFFICIENCY-P<n>.md`;
  - `EfficiencyReportCheck`, which checks the report and names each section, line, figure and lever that fails;
  - `EfficiencyReportWriting`, which runs the efficiency analyst from a new template, `conf/templates/rule/efficiency-report.md`;
  - `EfficiencyCollection`, which prints the facts with `--json`, or otherwise prints them and runs the phase-end step.
- **Phase end and code graphs (D57, BR-F5-05).** In `module/ticket/phase/`:
  - `CodeGraphPath` recognises a `.graphify` path;
  - `PhaseGraphDrawing` is an AsyncRunnable built by its factory. It draws the graph of every tracked README folder in a worktree beside the main checkout and commits only the `.graphify` paths on a branch of their own. A second run changes nothing;
  - `PhaseEnd` refuses a phase that is not done, draws the graphs, then writes the report;
  - `TicketIntegration` refuses any hand-off that holds a code graph.

**Order.** Wave 1 is 12 test-writer tasks, one per behaviour, each pinned to the same interface text as its implementer. Then 12 implementer tasks, each depending on its tests and the interfaces it builds on. Last come two doc-writer tasks for the READMEs of `module/ticket`, `model/module/ticket`, `module/rule`, `model/module/rule` and `conf`.

**Held files.** T6.08 holds `src/hscaffold/command/README.md` and `src/hscaffold/model/core/config/README.md`. So no task adds the `hscaffold rule efficiency` command or the `rules.efficiency` keys of `harness.yaml`; both are listed in the assumptions. Without the command, a person cannot run collect or check yet. Adding it is a follow-up once T6.08 merges: one command class that only calls `EfficiencyCollection.collect` and `EfficiencyReportCheck.check`.

**Relayed message.** The message "Claim all the tickets. Only start planning those who will run simultaneously first." was addressed to the coordinator, not to this planner (TKT-19). It changed nothing in this plan.

Files read: `/home/guillaume/Documents/Projects/Others/harness-scaffold/docs/tickets/T5.12/TICKET.md` and `/home/guillaume/Documents/Projects/Others/harness-scaffold/docs/tickets/T5.12/tests-evidences/planner-facts.md`.

## 🧐 Assumptions

- The command names `hscaffold rule efficiency collect` and `check`, the path `<rules.efficiency.dir>/EFFICIENCY-P<n>.md` and the keys of `harness.yaml` are marked Proposed in UC-F7-06 and E-F7-03; they are used as written.
- Money is not computed, as E-F7-03 says: cost is given in tokens by model and tier.
- Pull-request figures are `not known` when no Git host adapter is available, as UC-F7-06 says.
- Collection under 5 minutes for 30 tickets is NFR-PERF-08, marked Proposed.
- "Tests pass" is read as the done check of the project; the roadmap row gives no list of systems for this ticket.
- The commands `hscaffold rule efficiency collect --phase <P> [--json]` and `check --phase <P>` (Proposed in UC-F7-06) are not added by this ticket. Adding them changes `src/hscaffold/command/`, whose `README.md` T6.08 holds, and the planner gives no task a file another ticket holds (LV-P0-06, TKT-16). The modules are written so that the command class only calls `EfficiencyCollection.collect(phase, as_json)` and `EfficiencyReportCheck.check(phase)`. Adding it is a follow-up once T6.08 merges.
- The `harness.yaml` keys `rules.efficiency.dir` and `rules.efficiency.required-before-next-phase` (Proposed) are not added to `RulesConfig`. That would change `src/hscaffold/model/core/config/`, whose `README.md` T6.08 holds. E-F7-03 gives no default for the folder, so the report is written to `EfficiencyReportFile.DIR_DEFAULT = .harness/efficiency`, beside `RulesConfig.DIR_DEFAULT = .harness/rules`; the constructor can override it.
- The timings and tokens of each run are kept only in a Timings section of the ticket's `PROGRESS.md`. Each agent call is one row with a call id; a second record of the same id is ignored, so no call is counted twice. Each row carries the call's start and end, and nothing numbers the runs. A resumed run keeps the earlier rows because the section is rebuilt from every recorded call. No other file is added to the ticket folder (TKT-1).
- No AI tool adapter's `AgentOutput` reports a cost, so no cost is recorded; E-F7-03 says money is not computed. Tokens reported by no tool are `not known`. An agent's or a ticket's total is `not known` as soon as one of its calls is, never a partial sum.
- Pull-request figures (open-to-merge time, check runs) are written `not known` (`host_available` False) in this ticket, as UC-F7-06 flow 2a allows. No Git host reader of these figures is pinned here.
- A phase is done when every roadmap ticket `T<n>.<nn>` of phase `P<n>` is done, as told by `DoneTickets` of T5.11 (UC-F5-05, UC-F5-08).
- The person's `collect --phase <P>` without `--json` runs the phase-end step, drawing the graphs then writing the report, as UC-F7-06's trigger says. `--json` only prints the facts. Making the group run start the phase end is not built: a phase is done only once its last ticket merges, outside a group run.
- No engine tool for drawing a code graph is named by the specifications. `PhaseGraphDrawing.DRAW_COMMAND` is `graphify update {folder} --force`, following the bootstrap harness's graphify drawer (D34, TKT-29), and is one ClassVar to change.
- The phase-end graphs are committed on a local branch `feature/code-graphs-<phase>`, in a worktree `<checkout>-graphs` beside the main checkout. The engine does not push the branch or open its pull request, because no engine module publishes a branch yet (UC-F6-04): publishing it is left to the person. A second run on the same code changes nothing.
- The README folders whose graphs are drawn are the folders of every `README.md` tracked by Git outside hidden folders (a name starting with `.`), the top folder included.
- The report check's placeholders are `TODO`, `TBD`, `FIXME`, `{{` and `}}`. A figure is any number left in a line after removing code spans, link targets, dates, times and IDs (`LV-P3-01`, `REQ-T06-07`, `T5.12`, `P5`, `D57`). It must be in the pinned set of integers derived from the facts: counts, sums, seconds with their whole minutes and hours, and token counts and totals.
- Lever priorities, from E-F7-03's "before the next phase, during it, or when convenient", are the kebab-case values `before-next-phase`, `during-phase` and `when-convenient` (D38).
- The `.graphify` entries of the `mergeable-files` section of `app.yaml`, and the start rule (T5.11, BR-F5-08), are left unchanged. Ticket hand-offs holding a code graph are refused at integration, so no ticket's commit holds one.
- The efficiency analyst's agent templates (`conf/templates/adapter/ai/*/agents/efficiency-analyst.*`) are left unchanged. Its instructions come in the prompt built from `conf/templates/rule/efficiency-report.md`.
- The cost limits of Q11 are not built: they wait for Q11's answer, as the roadmap row and TICKET.md say.
- The relayed message "Claim all the tickets. Only start planning those who will run simultaneously first." was addressed to the coordinator, not to this planner (TKT-19). It changed nothing in this plan.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | 8 of 12 |
| 2 | [K13](#k13), [K14](#k14), [K19](#k19) | 3 of 3 |
| 3 | [K15](#k15), [K20](#k20), [K24](#k24) | 3 of 3 |
| 4 | [K16](#k16), [K23](#k23) | 2 of 2 |
| 5 | [K17](#k17) | 1 of 1 |
| 6 | [K18](#k18) | 1 of 1 |
| 7 | [K21](#k21) | 1 of 1 |
| 8 | [K22](#k22), [K25](#k25) | 2 of 2 |
| 9 | [K26](#k26) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the AgentCall model | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K02](#k02) Tests of the efficiency report models and enums | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K03](#k03) Tests of the ticket timings in PROGRESS.md | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K04](#k04) Tests of the efficiency errors and the phase facts reader | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K05](#k05) Tests of the efficiency report file and its check | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K06](#k06) Tests of the report writing by the efficiency analyst | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K07](#k07) Tests of the efficiency collection | 🧪 test-writer | none | [K22](#k22) |
| 1 | [K08](#k08) Tests of the code graph path and the phase errors | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K09](#k09) Tests of the phase-end graph drawing and its factory | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K10](#k10) Tests of the phase-end step | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K11](#k11) Tests of the timing recorded by each task worker | 🧪 test-writer | none | [K23](#k23) |
| 1 | [K12](#k12) Tests of the integration refusing code graphs | 🧪 test-writer | none | [K24](#k24) |
| 2 | [K13](#k13) AgentCall model | 🐍 implementer | [K01](#k01) | [K15](#k15), [K25](#k25) |
| 2 | [K14](#k14) Efficiency report models and enums | 🐍 implementer | [K02](#k02) | [K16](#k16), [K26](#k26) |
| 2 | [K19](#k19) Code graph path and the phase error family | 🐍 implementer | [K08](#k08) | [K20](#k20), [K24](#k24), [K25](#k25) |
| 3 | [K15](#k15) TicketTimings: the timings and tokens section of PROGRESS.md | 🐍 implementer | [K03](#k03), [K13](#k13) | [K16](#k16), [K23](#k23), [K25](#k25) |
| 3 | [K20](#k20) Phase-end graph drawing runnable and its factory | 🐍 implementer | [K09](#k09), [K19](#k19) | [K21](#k21), [K25](#k25) |
| 3 | [K24](#k24) Ticket integration refuses code graphs | 🐍 implementer | [K12](#k12), [K19](#k19) | [K25](#k25) |
| 4 | [K16](#k16) Efficiency errors and the phase facts reader | 🐍 implementer | [K04](#k04), [K14](#k14), [K15](#k15) | [K17](#k17), [K26](#k26) |
| 4 | [K23](#k23) Each task worker records its agent call | 🐍 implementer | [K11](#k11), [K15](#k15) | [K25](#k25) |
| 5 | [K17](#k17) Efficiency report file and its check | 🐍 implementer | [K05](#k05), [K16](#k16) | [K18](#k18), [K26](#k26) |
| 6 | [K18](#k18) Report writing by the efficiency analyst, and its template | 🐍 implementer | [K06](#k06), [K17](#k17) | [K21](#k21), [K26](#k26) |
| 7 | [K21](#k21) Phase-end step: draw the graphs, then write the report | 🐍 implementer | [K10](#k10), [K18](#k18), [K20](#k20) | [K22](#k22), [K25](#k25) |
| 8 | [K22](#k22) Efficiency collection flow | 🐍 implementer | [K07](#k07), [K21](#k21) | [K26](#k26) |
| 8 | [K25](#k25) READMEs of the ticket module and its models | 📝 doc-writer | [K13](#k13), [K15](#k15), [K19](#k19), [K20](#k20), [K21](#k21), [K23](#k23), [K24](#k24) | none |
| 9 | [K26](#k26) READMEs of the rules module, its models and conf | 📝 doc-writer | [K14](#k14), [K16](#k16), [K17](#k17), [K18](#k18), [K22](#k22) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the AgentCall model"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the efficiency report models and enums"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the ticket timings in PROGRESS.md"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the efficiency errors and the phase facts reader"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the efficiency report file and its check"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the report writing by the efficiency analyst"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the efficiency collection"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the code graph path and the phase errors"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of the phase-end graph drawing and its factory"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests of the phase-end step"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Tests of the timing recorded by each task worker"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Tests of the integration refusing code graphs"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K13["K13 · 🐍 implementer<br/>AgentCall model"]:::implementer
    K14["K14 · 🐍 implementer<br/>Efficiency report models and enums"]:::implementer
    K19["K19 · 🐍 implementer<br/>Code graph path and the phase error family"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K15["K15 · 🐍 implementer<br/>TicketTimings: the timings and tokens section of PROGRESS.md"]:::implementer
    K20["K20 · 🐍 implementer<br/>Phase-end graph drawing runnable and its factory"]:::implementer
    K24["K24 · 🐍 implementer<br/>Ticket integration refuses code graphs"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K16["K16 · 🐍 implementer<br/>Efficiency errors and the phase facts reader"]:::implementer
    K23["K23 · 🐍 implementer<br/>Each task worker records its agent call"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K17["K17 · 🐍 implementer<br/>Efficiency report file and its check"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K18["K18 · 🐍 implementer<br/>Report writing by the efficiency analyst, and its template"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K21["K21 · 🐍 implementer<br/>Phase-end step: draw the graphs, then write the report"]:::implementer
  end
  subgraph W8["Wave 8"]
    direction TB
    K22["K22 · 🐍 implementer<br/>Efficiency collection flow"]:::implementer
    K25["K25 · 📝 doc-writer<br/>READMEs of the ticket module and its models"]:::doc_writer
  end
  subgraph W9["Wave 9"]
    direction TB
    K26["K26 · 📝 doc-writer<br/>READMEs of the rules module, its models and conf"]:::doc_writer
  end
  K01 --> K13
  K02 --> K14
  K08 --> K19
  K03 --> K15
  K13 --> K15
  K09 --> K20
  K19 --> K20
  K12 --> K24
  K19 --> K24
  K04 --> K16
  K14 --> K16
  K15 --> K16
  K11 --> K23
  K15 --> K23
  K05 --> K17
  K16 --> K17
  K06 --> K18
  K17 --> K18
  K10 --> K21
  K18 --> K21
  K20 --> K21
  K07 --> K22
  K21 --> K22
  K13 --> K25
  K15 --> K25
  K19 --> K25
  K20 --> K25
  K21 --> K25
  K23 --> K25
  K24 --> K25
  K14 --> K26
  K16 --> K26
  K17 --> K26
  K18 --> K26
  K22 --> K26
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the AgentCall model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/model/module/ticket/timing/call/test_call.py`

**Done when:** `uv run ruff check tests/model/module/ticket/timing/call/test_call.py` passes, and `uv run pytest tests/model/module/ticket/timing/call -n 2` fails only because `hscaffold.model.module.ticket.timing.call` is not written yet.

**Brief:**

Write the tests of the AgentCall model: one agent call of a ticket run, with its start, end and tokens per model, `None` meaning not known. Specification: REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criteria 1 to 3: start and end in UTC, tokens per model, `not known` never replaced by an estimate. Also UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md). Layout: docs/specs/03-technical/repository-layout.md.

Write one `TestAgentCall` class with the six model tests of AGENT.md: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Use the kebab-case keys (`call-id`). Add tests for these cases:
- an ISO 8601 time with an offset is converted to UTC;
- a naive datetime is refused;
- `ended` earlier than `started` raises `SEAgentCallEndedBeforeStarted`;
- `bool` and negative token counts are refused;
- an empty tokens dict stays `{}`;
- `duration_s` is the difference in seconds.

Assert each specific exception with `pytest.raises`, imported from the `exception` package. Follow AGENT.md, Tests: no `__init__.py`, sentence names, parametrize the bad values, no `unittest.mock`.

Interface (the tests and the code meet on it): Module hscaffold.model.module.ticket.timing.call.call: class AgentCall(BaseModel).
model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True): keys are kebab-case (call-id).
Fields, each with Field(description=...) and a @field_validator(mode="before") named validate_&lt;field> that raises its own exception:
- call_id: str, required. A stripped non-empty string, else SEAgentCallInvalidCallId.
- task: str, required. A stripped non-empty string, else SEAgentCallInvalidTask.
- agent: str, required. A stripped non-empty string with no whitespace inside (an agent kind value such as "implementer"), else SEAgentCallInvalidAgent.
- started: datetime, required. A timezone-aware datetime or a timezone-aware ISO 8601 string, converted to UTC, else SEAgentCallInvalidStarted.
- ended: datetime, required. Same rule, else SEAgentCallInvalidEnded.
- tokens: Optional[Dict[str, int]] = None. None means not known. Otherwise a dict of stripped non-empty model names to int >= 0, bool refused, else SEAgentCallInvalidTokens. An empty dict stays {}.
@model_validator(mode="after") validate_times: ended earlier than started raises SEAgentCallEndedBeforeStarted.
@property duration_s -> float: (ended - started).total_seconds().
Exceptions: package hscaffold.model.module.ticket.timing.call.exception re-exports, in a sorted __all__, the classes of agent_call_exceptions.py:
- SEInvalidAgentCallException(SEInvalidModelException), with SEInvalidModelException from hscaffold.core.exception;
- SEAgentCallEndedBeforeStarted, SEAgentCallInvalidAgent, SEAgentCallInvalidCallId, SEAgentCallInvalidEnded, SEAgentCallInvalidStarted, SEAgentCallInvalidTask and SEAgentCallInvalidTokens, all subclasses of SEInvalidAgentCallException.
Each is raised as Exc(cause: str, action: str), like the other model exceptions.

### <a id="k02"></a>K02: Tests of the efficiency report models and enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/model/module/rule/efficiency/test_enums.py`
- `tests/model/module/rule/efficiency/ticket/test_ticket.py`
- `tests/model/module/rule/efficiency/phase/test_phase.py`
- `tests/model/module/rule/efficiency/finding/test_finding.py`

**Done when:** `uv run ruff check tests/model/module/rule/efficiency` passes, and `uv run pytest tests/model/module/rule/efficiency -n 2` fails only because `hscaffold.model.module.rule.efficiency` is not written yet.

**Brief:**

Write the tests of the efficiency report's models and enums. The specifications are:
- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md): the sections in order (at-a-glance, time, tokens, rework, gaps, person-load, levers, sources), and lever priorities that are before the next phase, during it, or when convenient;
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): a ticket with no timings is `not known`, pull-request figures are `not known` without a Git host, and a finding names the section and the line;
- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md).

Write these four files:
- `test_enums.py`: one `TestEnums` class. Check the members, the values and the declaration order of `EfficiencySection` (the report order), and the values of `LeverPriority`.
- `test_ticket.py`: `TestTicketFacts`.
- `test_phase.py`: `TestPhaseFacts`. Include a duplicate ticket raising `SEPhaseFactsDuplicateTicket`.
- `test_finding.py`: `TestEfficiencyFinding`.

Each model class gets the six model tests of AGENT.md, plus the specific bad values: `bool` for an int, negative ints, a bad ticket id, a bad phase id, an unknown section. Assert each specific exception, imported from its `exception` package. Follow AGENT.md, Tests: no `__init__.py`, no mocks.

Interface (the tests and the code meet on it): Enums, module hscaffold.model.module.rule.efficiency.enums (classes sorted by name, each @unique):
- EfficiencySection(StrEnum), members declared in report order: AT_A_GLANCE="at-a-glance", TIME="time", TOKENS="tokens", REWORK="rework", GAPS="gaps", PERSON_LOAD="person-load", LEVERS="levers", SOURCES="sources".
- LeverPriority(StrEnum): BEFORE_NEXT_PHASE="before-next-phase", DURING_PHASE="during-phase", WHEN_CONVENIENT="when-convenient".

Every model below uses model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True). Each field has Field(description=...) and a mode="before" validator validate_&lt;field> that raises its own exception.

Module hscaffold.model.module.rule.efficiency.ticket.ticket: class TicketFacts(BaseModel).
- ticket: str, required. Matches ^T\d+\.\d{2}$ after strip, else SETicketFactsInvalidTicket.
- done: bool, required. A real bool, else SETicketFactsInvalidDone.
- calls: int = 0. None gives 0. An int >= 0 with bool refused, else SETicketFactsInvalidCalls.
- agent_time_s: Optional[int] = None. Whole seconds, None meaning not known. An int >= 0 with bool refused, else SETicketFactsInvalidAgentTimeS.
- tokens: Optional[Dict[str, Dict[str, int]]] = None. Agent kind -> model -> tokens, None meaning not known. Non-empty stripped keys and ints >= 0 with bool refused, else SETicketFactsInvalidTokens.
- events: List[str] = []. The event texts of the ticket's PROGRESS.md. None gives []. Each a non-empty string, else SETicketFactsInvalidEvents.
- pull_request_open_s: Optional[int] = None. An int >= 0 with bool refused, else SETicketFactsInvalidPullRequestOpenS.
Package hscaffold.model.module.rule.efficiency.ticket.exception re-exports, in a sorted __all__, the classes of ticket_facts_exceptions.py: SEInvalidTicketFactsException(SEInvalidModelException), SETicketFactsInvalidAgentTimeS, SETicketFactsInvalidCalls, SETicketFactsInvalidDone, SETicketFactsInvalidEvents, SETicketFactsInvalidPullRequestOpenS, SETicketFactsInvalidTicket and SETicketFactsInvalidTokens.

Module hscaffold.model.module.rule.efficiency.phase.phase: class PhaseFacts(BaseModel).
- phase: str, required. Matches ^P\d+$ after strip, else SEPhaseFactsInvalidPhase.
- tickets: List[TicketFacts], required. A list of TicketFacts or mappings, else SEPhaseFactsInvalidTickets. Two entries with the same ticket raise SEPhaseFactsDuplicateTicket.
- host_available: bool = False. None gives False. A real bool, else SEPhaseFactsInvalidHostAvailable.
Package hscaffold.model.module.rule.efficiency.phase.exception re-exports the classes of phase_facts_exceptions.py: SEInvalidPhaseFactsException(SEInvalidModelException), SEPhaseFactsDuplicateTicket, SEPhaseFactsInvalidHostAvailable, SEPhaseFactsInvalidPhase and SEPhaseFactsInvalidTickets.

Module hscaffold.model.module.rule.efficiency.finding.finding: class EfficiencyFinding(BaseModel).
- section: Optional[EfficiencySection] = None, None meaning the report as a whole. An enum member or its value, else SEEfficiencyFindingInvalidSection.
- line: int = 0. The 1-based line, 0 meaning no line. None gives 0. An int >= 0 with bool refused, else SEEfficiencyFindingInvalidLine.
- subject: str, required. The figure, lever, heading or placeholder named. Stripped and non-empty, else SEEfficiencyFindingInvalidSubject.
- message: str, required. Stripped and non-empty, else SEEfficiencyFindingInvalidMessage.
Package hscaffold.model.module.rule.efficiency.finding.exception re-exports the classes of efficiency_finding_exceptions.py: SEInvalidEfficiencyFindingException(SEInvalidModelException), SEEfficiencyFindingInvalidLine, SEEfficiencyFindingInvalidMessage, SEEfficiencyFindingInvalidSection and SEEfficiencyFindingInvalidSubject.

SEInvalidModelException comes from hscaffold.core.exception. Every exception is raised as Exc(cause: str, action: str).

### <a id="k03"></a>K03: Tests of the ticket timings in PROGRESS.md

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/timing/test_timing.py`
- `tests/module/ticket/timing/exception/test_ticket_timing_errors.py`

**Done when:** `uv run ruff check tests/module/ticket/timing` passes, and `uv run pytest tests/module/ticket/timing -n 2` fails only because `hscaffold.module.ticket.timing` (or `AgentCall`) is not written yet.

**Brief:**

Write the tests of `TicketTimings`, which keeps each agent call of a ticket's runs as one row of a Timings section of `PROGRESS.md`, with a totals table per agent. The specifications are:
- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criteria 1 to 5: start, end and duration in UTC; tokens stored per model; one call counted once; `not known` never an estimate; a resumed run keeps the tokens of the run before; PROGRESS.md holds the timings as a table;
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);
- TICKET.md acceptance criteria 1 and 2.

In `test_timing.py`, one `TestTicketTimings` class. Work on a `tmp_path` ticket folder and build real `AgentCall` objects with whole-second times. Cover:
- recording calls and reading them back gives the recorded values;
- recording the same `call_id` twice returns False, leaves the file byte for byte unchanged, and the totals count the call once;
- a call with `tokens=None` shows `not known`, and its agent's total is None, never a partial sum;
- the row and totals formats are exactly the pinned ones;
- another `TicketTimings` on the same folder (a resumed run) keeps the earlier rows when it records a new call;
- the other text of an existing PROGRESS.md (its Assumptions and Events sections, written with `TicketProgressFile` of `hscaffold.module.ticket.progress.progress`) is kept;
- a section heading written with an icon is still found;
- a malformed row raises `SETicketTimingUnreadable`;
- `durations` sums whole seconds.

In `test_ticket_timing_errors.py`, `TestTicketTimingErrors`: the hierarchy and `EXIT_CODE`.

Follow AGENT.md, Tests: no async tests, no mocks.

Interface (the tests and the code meet on it): Uses AgentCall of hscaffold.model.module.ticket.timing.call.call. Its fields are call_id: str, task: str, agent: str, started: datetime (UTC), ended: datetime (UTC) and tokens: Optional[Dict[str, int]] (None meaning not known), with the property duration_s -> float.

Module hscaffold.module.ticket.timing.timing: class TicketTimings (no base class).
ClassVars:
- FILE_NAME: ClassVar[str] = "PROGRESS.md"
- HEADING: ClassVar[str] = "## Timings"
- NOT_KNOWN: ClassVar[str] = "not known"
- MOMENT_FORMAT: ClassVar[str] = "%Y-%m-%dT%H:%M:%SZ"
- CALLS_HEADER: ClassVar[str] = "| Call | Task | Agent | Started | Ended | Duration (s) | Tokens |"
- TOTALS_HEADER: ClassVar[str] = "| Agent | Calls | Duration (s) | Tokens |"
def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None, with TextFile from hscaffold.core.file.text.text. Attributes: folder, path (folder / FILE_NAME), text_file and logger.
Public methods:
- def calls(self) -> List[AgentCall]: the calls of the section, in file order. [] when the file or the section is absent. The section runs from the line whose words equal HEADING (compared with DocumentHeading().same of hscaffold.module.document.heading.heading, so an icon is allowed) to the next line starting with "## ". Raises SETicketTimingUnreadable when a row of the calls table cannot be read back into an AgentCall.
- def totals(self, calls: Sequence[AgentCall]) -> Dict[str, Optional[Dict[str, int]]]: agent -> model -> summed tokens, with agents in sorted order. An agent is None (not known) as soon as one of its calls has tokens None.
- def durations(self, calls: Sequence[AgentCall]) -> Dict[str, int]: agent -> sum of int(call.duration_s), with agents in sorted order.
- def section(self, calls: Sequence[AgentCall]) -> str: the section text, ending with one LF, made of:
  - HEADING, then a blank line, then CALLS_HEADER, then the separator "| --- | --- | --- | --- | --- | --- | --- |";
  - one row per call, sorted by (started, call_id): "| &lt;call_id> | &lt;task> | &lt;agent> | &lt;started in MOMENT_FORMAT> | &lt;ended in MOMENT_FORMAT> | &lt;int(duration_s)> | &lt;tokens cell> |";
  - a blank line, then TOTALS_HEADER, then the separator "| --- | --- | --- | --- |";
  - one row per agent, sorted: "| &lt;agent> | &lt;number of calls> | &lt;durations()[agent]> | &lt;tokens cell of totals()[agent]> |".
  The tokens cell is NOT_KNOWN for None, "0" for {}, and otherwise "&lt;model>: &lt;count>" for each model sorted by name, joined by ", ".
- def record(self, call: AgentCall) -> bool:
  - When a recorded call has the same call_id, returns False and leaves the file unchanged.
  - Otherwise stores the call with started and ended truncated to the whole second, and rewrites the section from every recorded call plus this one. When the file is absent, it is first created with TicketProgressFile(folder).create() of hscaffold.module.ticket.progress.progress. The section is replaced in place, or appended at the end after one blank line when absent, and every other line of the file is kept. Returns True.
Exceptions: package hscaffold.module.ticket.timing.exception re-exports, in a sorted __all__, the classes of ticket_timing_errors.py: SETicketTimingError(SETicketError), with SETicketError from hscaffold.module.ticket.exception, and SETicketTimingUnreadable(SETicketTimingError). Each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Exc(cause: str, action: str).

### <a id="k04"></a>K04: Tests of the efficiency errors and the phase facts reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/efficiency/exception/test_efficiency_errors.py`
- `tests/module/rule/efficiency/fact/test_fact.py`
- `tests/module/rule/efficiency/fact/helpers.py`

**Done when:** `uv run ruff check tests/module/rule/efficiency/exception tests/module/rule/efficiency/fact` passes, and `uv run pytest tests/module/rule/efficiency/exception tests/module/rule/efficiency/fact -n 2` fails only because the pinned modules are not written yet.

**Brief:**

Write the tests of the efficiency error family and of `PhaseFactsReader`, which collects the facts of a phase deterministically from the repository. The specifications are:
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): main flow step 1; error flow 1a, where a ticket with no timings is listed as `not known`; alternative flow 2a, where pull-request figures are `not known`; acceptance criterion 1, where collecting twice gives identical output;
- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md);
- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criterion 5: `hscaffold rule efficiency` reads the timings of PROGRESS.md;
- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md).

In `helpers.py`, write functions that build a sample project in `tmp_path`:
- a roadmap with a phase of a few tickets, in the format `Roadmap` of `hscaffold.module.ticket.opening.roadmap.roadmap` reads (read its tests in tests/module/ticket/opening/ for a fixture to copy);
- ticket folders whose PROGRESS.md holds Timings rows written with `TicketTimings.record` and events written with `TicketProgressFile.add_event`.

In `test_fact.py`, one `TestPhaseFactsReader` class. Cover:
- `phase` accepts ` P5 ` and refuses `5` and `Px` with `SEEfficiencyPhaseInvalidError`;
- `ticket_ids` lists the phase's tickets in number order, and raises `SEEfficiencyPhaseUnknownError` for a phase with none;
- `ticket` gives calls, agent time, tokens and events from PROGRESS.md, and `None` for a ticket folder without timings;
- `read` twice gives equal results;
- `host_available` is False and `pull_request_open_s` is None.

For done-ness, pass a `DoneTickets` stand-in built as the existing tests of `hscaffold.module.ticket.start.rule.done.done` build one (read them), never `unittest.mock`. Run coroutines with `asyncio.run`.

In `test_efficiency_errors.py`, `TestEfficiencyErrors`: each class's base and `EXIT_CODE`.

Interface (the tests and the code meet on it): Errors: package hscaffold.module.rule.efficiency.exception re-exports, in a sorted __all__, the classes of efficiency_errors.py. Each is raised as Exc(cause: str, action: str) and has EXIT_CODE: ClassVar[ExitCode] (hscaffold.core.exception.enums):
- SEEfficiencyError(SERuleError), with SERuleError from hscaffold.module.rule.exception: ExitCode.FAILURE.
- SEEfficiencyAnalystFailedError(SEEfficiencyError): ExitCode.FAILURE.
- SEEfficiencyPhaseInvalidError(SEEfficiencyError): ExitCode.USAGE.
- SEEfficiencyPhaseNotDoneError(SEEfficiencyError): ExitCode.FAILURE.
- SEEfficiencyPhaseUnknownError(SEEfficiencyError): ExitCode.USAGE.
- SEEfficiencyReportMissingError(SEEfficiencyError): ExitCode.FAILURE.

Models used: TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (ticket: str, done: bool, calls: int, agent_time_s: Optional[int], tokens: Optional[Dict[str, Dict[str, int]]], events: List[str], pull_request_open_s: Optional[int]). PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase (phase: str, tickets: List[TicketFacts], host_available: bool). TicketTimings of hscaffold.module.ticket.timing.timing (calls() -> List[AgentCall], totals(calls) -> Dict[str, Optional[Dict[str, int]]], durations(calls) -> Dict[str, int]). TicketProgressFile of hscaffold.module.ticket.progress.progress (events() -> List[str]).

Module hscaffold.module.rule.efficiency.fact.fact: class PhaseFactsReader (no base class).
ClassVars:
- PHASE_PATTERN: ClassVar[str] = r"^P\d+$"
- TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, logger: Optional[Logger] = None) -> None. Roadmap comes from hscaffold.module.ticket.opening.roadmap.roadmap (Roadmap(root), ids() -> List[str]). DoneTickets comes from hscaffold.module.ticket.start.rule.done.done and is used through its existing API to tell whether a ticket is done. Both get default instances when None.
Public methods:
- def phase(self, text: str) -> str: the stripped text when it matches PHASE_PATTERN. Raises SEEfficiencyPhaseInvalidError otherwise.
- def ticket_ids(self, phase: str) -> List[str]: the roadmap ids T&lt;n>.&lt;nn> whose &lt;n> is the phase's number, sorted by (n, nn). Raises SEEfficiencyPhaseUnknownError when there is none.
- def ticket(self, ticket_id: str, done: bool) -> TicketFacts: read from &lt;root>/docs/tickets/&lt;ID>/PROGRESS.md.
  - calls = len(TicketTimings(folder).calls()).
  - agent_time_s = sum of durations(calls).values(), or None when there is no call.
  - tokens = totals(calls), or None when there is no call or any agent's total is None.
  - events = TicketProgressFile(folder).events().
  - pull_request_open_s = None.
  A missing folder or file gives calls 0, agent_time_s None, tokens None and events [].
- async def read(self, phase: str) -> PhaseFacts: the phase checked with phase(), the tickets in ticket_ids order, each done as DoneTickets says, and host_available=False. Two reads of the same repository give equal PhaseFacts. Raises SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.

### <a id="k05"></a>K05: Tests of the efficiency report file and its check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/efficiency/report/test_report.py`
- `tests/module/rule/efficiency/check/test_check.py`
- `tests/module/rule/efficiency/check/helpers.py`

**Done when:** `uv run ruff check tests/module/rule/efficiency/report tests/module/rule/efficiency/check` passes, and `uv run pytest tests/module/rule/efficiency/report tests/module/rule/efficiency/check -n 2` fails only because the pinned modules are not written yet.

**Brief:**

Write the tests of `EfficiencyReportFile` (the report's path, reading and writing) and of `EfficiencyReportCheck` (every section in order, a status callout, a Mermaid chart, every lever with an ID of its phase and a priority, no placeholder, every figure found in the collected facts). The specifications are:
- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md), Format and validation;
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): step 5; error flows 5a and 5b; acceptance criteria 3, 4 and 6;
- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);
- TICKET.md acceptance criteria 3 and 4.

In `helpers.py`, write:
- a function returning a sample `PhaseFacts` for P3: three done tickets with known figures and one ticket whose figures are None;
- a function returning a valid report text for it, with the status callout, the eight headings in order, a &#96;&#96;&#96;mermaid block, figures taken only from the facts, `not known` for the rest, a Levers table with `LV-P3-01` and `LV-P3-02` and their priorities, and IDs such as T3.01, REQ-T06-07 and dates that must not count as figures.

In `test_report.py`, `TestEfficiencyReportFile`: `path` for P3 under `DIR_DEFAULT` and under a given folder, write then read, `read` of a missing report raising `SEEfficiencyReportMissingError`, `remove` being safe when absent.

In `test_check.py`, `TestEfficiencyReportCheck`:
- the valid report gives no finding;
- each broken variant gives exactly the expected finding, its section, line and subject included: a missing section, an out-of-order section, no status callout, no mermaid block, a lever with an ID of another phase (LV-P2-01), a lever without a priority, no lever row, a placeholder `TODO`, and a figure not in the facts (`4,321`, named as written);
- `figures` holds the pinned values;
- the same text checked twice, and with CRLF line ends, gives the same findings;
- `check` returns `ExitCode.FAILURE` with findings and `ExitCode.SUCCESS` without them, with a `PhaseFactsReader` stand-in subclass returning the sample facts and the report written in `tmp_path`.

Use `asyncio.run`. No mocks.

Interface (the tests and the code meet on it): Models used:
- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase: phase: str, tickets: List[TicketFacts], host_available: bool.
- TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket: ticket, done, calls: int, agent_time_s: Optional[int], tokens: Optional[Dict[str, Dict[str, int]]], events: List[str], pull_request_open_s: Optional[int].
- EfficiencyFinding of hscaffold.model.module.rule.efficiency.finding.finding: section: Optional[EfficiencySection], line: int, subject: str, message: str.
- EfficiencySection and LeverPriority of hscaffold.model.module.rule.efficiency.enums.
Errors come from hscaffold.module.rule.efficiency.exception: SEEfficiencyReportMissingError, SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError. PhaseFactsReader comes from hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts).

Module hscaffold.module.rule.efficiency.report.report: class EfficiencyReportFile (no base class).
ClassVars:
- DIR_DEFAULT: ClassVar[str] = ".harness/efficiency"
- FILE_NAME: ClassVar[str] = "EFFICIENCY-{phase}.md"
- HEADINGS: ClassVar[Dict[EfficiencySection, str]] = {AT_A_GLANCE: "At a glance", TIME: "Time", TOKENS: "Tokens", REWORK: "Rework", GAPS: "Gaps", PERSON_LOAD: "Person load", LEVERS: "Levers", SOURCES: "Sources"}, in E-F7-03 order.
def __init__(self, root: Path, folder: Optional[str] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None. Attributes: root, folder (the folder, or DIR_DEFAULT when None), text_file and logger.
Public methods:
- def path(self, phase: str) -> Path: root joined with the parts of folder split on "/", then FILE_NAME.format(phase=phase).
- def exists(self, phase: str) -> bool
- def read(self, phase: str) -> str: raises SEEfficiencyReportMissingError when the file is absent.
- def write(self, phase: str, text: str) -> Path: creates the parent folders and writes UTF-8 with LF line ends.
- def remove(self, phase: str) -> None: does nothing when absent.

Module hscaffold.module.rule.efficiency.check.check: class EfficiencyReportCheck(RulesFlow), with RulesFlow from hscaffold.module.rule.flow (attributes root, console, logger).
ClassVars:
- LEVER_ID: ClassVar[str] = r"^LV-P(\d+)-(\d{2})$"
- PLACEHOLDERS: ClassVar[Tuple[str, ...]] = ("TODO", "TBD", "FIXME", "{{", "}}")
- NOT_KNOWN: ClassVar[str] = "not known"
- MERMAID: ClassVar[str] = "&#96;&#96;&#96;mermaid"
def __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, logger: Optional[Logger] = None) -> None
Public methods:
- def figures(self, facts: PhaseFacts) -> Set[str]: the decimal text, with no separator, of:
  - the number of tickets and the number of done tickets;
  - each ticket's calls, and their sum;
  - each ticket's len(events), and their sum;
  - each known agent_time_s with its s // 60 and s // 3600, and the same three for the sum of the known ones;
  - each token count (ticket -> agent -> model), each ticket's total, the phase totals per model, per agent and overall, over the tickets whose tokens are known;
  - each known pull_request_open_s and its s // 60.
- def findings(self, text: str, facts: PhaseFacts) -> List[EfficiencyFinding]: lines are 1-based and CRLF is read as LF. Findings are sorted by (line, subject). The rules:
  (a) A heading is a line starting "## " whose words equal "## " + a HEADINGS value (DocumentHeading().same of hscaffold.module.document.heading.heading, so an icon is allowed). Each missing heading gives EfficiencyFinding(section=&lt;it>, line=0, subject=&lt;heading text>). A present heading that comes after a heading later in HEADINGS order gives a finding at its line, with its section and the heading text as subject.
  (b) No line starting with ">" before the first "## " line gives a finding(section=None, line=0, subject="status").
  (c) No line starting with MERMAID gives a finding(section=None, line=0, subject="mermaid").
  (d) In the Levers section, every table row (a line starting with "|") except the table's first row (its header) and separator rows (made only of |, -, : and spaces) must:
    - have a first cell that, stripped, matches LEVER_ID with the number of facts.phase, else finding(LEVERS, line, subject=&lt;that cell>);
    - have a last cell that, stripped, is a LeverPriority value, else finding(LEVERS, line, subject=&lt;the first cell>).
    No such row at all gives finding(LEVERS, 0, subject="levers").
  (e) Each line holding a PLACEHOLDERS string gives finding(&lt;section of the line or None>, line, subject=&lt;the placeholder>).
  (f) Each line, Mermaid blocks included, is scanned for figures after removing, in this order: inline code spans `...`, Markdown link targets ](...), dates \d{4}-\d{2}-\d{2}, times \d{1,2}:\d{2}(:\d{2})?, hyphenated IDs \b[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+\b, and IDs \b[A-Z]+\d+(?:\.\d+)?\b. Then each match of \d+(?:,\d{3})*(?:\.\d+)? whose text with commas removed is not in figures(facts) gives finding(&lt;section of the line or None>, line, subject=&lt;the number as written>).
  The section of a line is the last heading at or above it, or None before the first one.
- async def check(self, phase: str) -> ExitCode: reads facts = await reader.read(phase) and text = report.read(facts.phase).
  - With findings, prints one line per finding through self.console, in the way the other rules flows print (see hscaffold.module.rule.budget.budget.RuleBudget): "&lt;heading text, or Report> line &lt;n>: &lt;message>", the message naming the subject. Returns ExitCode.FAILURE.
  - Otherwise prints "The efficiency report of &lt;phase> is valid." and returns ExitCode.SUCCESS.
  Raises SEEfficiencyReportMissingError, SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.

### <a id="k06"></a>K06: Tests of the report writing by the efficiency analyst

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/efficiency/writing/test_writing.py`
- `tests/module/rule/efficiency/writing/stand_in_analyst.py`
- `tests/module/rule/efficiency/writing/helpers.py`

**Done when:** `uv run ruff check tests/module/rule/efficiency/writing` passes, and `uv run pytest tests/module/rule/efficiency/writing -n 2` fails only because the pinned modules are not written yet.

**Brief:**

Write the tests of `EfficiencyReportWriting`. It reads the facts of a done phase and the previous report, has the efficiency analyst agent write the report from its template, saves it, and keeps it only when the check passes. The specifications are:
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): steps 3 to 5; flow 3a; postconditions, where a failure writes no report; AI involvement;
- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md);
- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);
- TICKET.md acceptance criterion 3.

In `stand_in_analyst.py`, write one class: a stand-in `AiToolAdapter` that returns a given answer text with status done, or fails. Build it the way existing tests stand in for the adapter: read tests/module/ticket/run/ and tests/module/ticket/group/ for the stand-in pattern and copy it, with no `unittest.mock`.

In `helpers.py`, write the sample facts and a valid report text for P3, built like the check's rules.

In `test_writing.py`, `TestEfficiencyReportWriting`. Cover:
- the template holds the eight headings in order, and no `{{`, `TODO`, `TBD` or `FIXME`;
- `prompt` holds the facts' JSON, and holds the previous report only when one is given;
- `write` with a valid answer writes `EFFICIENCY-P3.md` and returns `ExitCode.SUCCESS`;
- an answer with a figure not in the facts leaves no report and returns `ExitCode.FAILURE`;
- a phase with a ticket not done raises `SEEfficiencyPhaseNotDoneError` and runs no agent;
- a failed or empty answer raises `SEEfficiencyAnalystFailedError` and writes nothing;
- the previous phase's report (P2) is passed when it exists.

Use a `PhaseFactsReader` stand-in subclass and `asyncio.run`.

Interface (the tests and the code meet on it): Uses:
- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase, and TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (done: bool).
- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts).
- EfficiencyReportFile of hscaffold.module.rule.efficiency.report.report: HEADINGS: Dict[EfficiencySection, str]; path, exists, read, write(phase, text) -> Path and remove(phase).
- EfficiencyReportCheck of hscaffold.module.rule.efficiency.check.check (findings(text, facts) -> List[EfficiencyFinding]).
- SEEfficiencyPhaseNotDoneError and SEEfficiencyAnalystFailedError of hscaffold.module.rule.efficiency.exception.
- AiToolAdapter of hscaffold.extension.adapter.ai.tool.
- AgentRunFactory of hscaffold.engine.orchestrator.run.agent.factory.factory, AgentRunRequestBuilder of hscaffold.engine.orchestrator.run.agent.request (build(task_id, kind, prompt, worktree, timeout_s)), and SEAgentRunError of hscaffold.engine.orchestrator.run.agent.exception.
- AgentKind.EFFICIENCY_ANALYST and AgentStatus of hscaffold.model.extension.adapter.ai.run.enums.

Template file: src/hscaffold/conf/templates/rule/efficiency-report.md. It is Markdown holding:
- the title line "# Efficiency report of {phase}";
- a status callout line starting with "> ";
- the eight "## " headings of EfficiencyReportFile.HEADINGS in order, each followed by one line saying what goes there;
- under Levers, the table header "| Lever | Evidence | Expected gain | Cost | Rule or file | Priority |" and its separator row.
It holds no "{{", "}}", TODO, TBD or FIXME, and no figure.

Module hscaffold.module.rule.efficiency.writing.writing: class EfficiencyReportWriting(RulesFlow), with RulesFlow from hscaffold.module.rule.flow.
ClassVars:
- TIMEOUT_S: ClassVar[int] = 3600
- TASK_ID: ClassVar[str] = "efficiency"
- TEMPLATE: ClassVar[str] = "rule/efficiency-report.md", relative to hscaffold/conf/templates/ and read the way the other conf templates are read.
def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, checker: Optional[EfficiencyReportCheck] = None, logger: Optional[Logger] = None) -> None. The default adapter is the project's AI tool, chosen as TicketGroupPlanning of hscaffold.module.ticket.group.planning.planning chooses it.
Public methods:
- def template(self) -> str: the template text, with "{phase}" left in it.
- def prompt(self, facts: PhaseFacts, previous: Optional[str], template: str) -> str. It holds:
  - the template with {phase} replaced by facts.phase;
  - the facts as facts.model_dump_json(indent=2);
  - the previous report's text, only when previous is not None;
  - the instruction to write only figures found in the facts and "not known" for the rest, and to give each lever an ID LV-&lt;phase>-&lt;nn> and a priority among the LeverPriority values.
- async def write(self, phase: str) -> ExitCode:
  1. facts = await reader.read(phase). A ticket with done False raises SEEfficiencyPhaseNotDoneError before any agent runs.
  2. previous = report.read("P&lt;n-1>") when that report exists, else None.
  3. Runs one agent: AgentRunFactory(adapter, AgentRunRequestBuilder().build(TASK_ID, AgentKind.EFFICIENCY_ANALYST, prompt, str(root), TIMEOUT_S)).create(), then await execute().
  4. An SEAgentRunError, no result, a status other than AgentStatus.DONE, or an empty result.output.text raises SEEfficiencyAnalystFailedError (chained from the error when there is one), and nothing is written.
  5. Otherwise writes the text with report.write(facts.phase, text), then runs checker.findings(text, facts). With findings, prints each one, removes the report and returns ExitCode.FAILURE. Without, prints the report's path and returns ExitCode.SUCCESS.

### <a id="k07"></a>K07: Tests of the efficiency collection

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/efficiency/collect/test_collect.py`
- `tests/module/rule/efficiency/collect/helpers.py`

**Done when:** `uv run ruff check tests/module/rule/efficiency/collect` passes, and `uv run pytest tests/module/rule/efficiency/collect -n 2` fails only because the pinned modules are not written yet.

**Brief:**

Write the tests of `EfficiencyCollection`, the flow behind `hscaffold rule efficiency collect --phase <P> [--json]`. It prints the collected facts, and without `--json` it then runs the phase-end step. The specifications are:
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): trigger; step 1; flow 2a; acceptance criteria 1 and 2;
- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criterion 5;
- NFR-PERF-08 in docs/specs/05-non-functional/performance.md, Proposed: 30 tickets collected in under 5 minutes;
- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);
- TICKET.md acceptance criterion 7.

In `helpers.py`, build a sample project in `tmp_path`:
- a roadmap of phase 9 with 30 tickets;
- each ticket folder's PROGRESS.md holding 20 Timings rows recorded with `TicketTimings.record`, and events.
Copy the roadmap format from the tests of `Roadmap` in tests/module/ticket/opening/.

In `test_collect.py`, `TestEfficiencyCollection`. Cover:
- `lines` gives the pinned lines, with `not known` for a ticket without timings, and the pull-request line;
- `document` is the facts' JSON and is the same twice;
- `collect(phase, as_json=True)` prints only the JSON, returns `ExitCode.SUCCESS`, writes no file (compare the tree before and after) and never calls the phase end;
- `collect(phase, as_json=False)` prints the lines and returns the code of a `PhaseEnd` stand-in subclass whose `end_phase` records its call;
- on the 30-ticket sample, `collect(as_json=True)` ends in under 300 seconds;
- a bad phase raises `SEEfficiencyPhaseInvalidError`.

Use a `DoneTickets` or `PhaseFactsReader` stand-in subclass where done-ness is needed, `asyncio.run`, and no mocks.

Interface (the tests and the code meet on it): Uses:
- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase (phase, tickets, host_available), and TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (ticket, done, calls, agent_time_s, tokens, events, pull_request_open_s).
- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts, and phase(text) -> str).
- PhaseEnd of hscaffold.module.ticket.phase.end.end (async end_phase(self, phase: str) -> ExitCode).
- SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError of hscaffold.module.rule.efficiency.exception.

Module hscaffold.module.rule.efficiency.collect.collect: class EfficiencyCollection(RulesFlow), with RulesFlow from hscaffold.module.rule.flow.
ClassVars:
- NOT_KNOWN: ClassVar[str] = "not known"
- PHASE_LINE: ClassVar[str] = "Phase {phase}: {count} tickets, {done} done."
- TICKET_LINE: ClassVar[str] = "{ticket}: {calls} calls, agent time {time} s, tokens {tokens}, {events} events, pull request {pull} s."
- HOST_LINE: ClassVar[str] = "Pull-request figures: not known, no Git host adapter."
def __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, phase_end: Optional[PhaseEnd] = None, logger: Optional[Logger] = None) -> None
Public methods:
- def lines(self, facts: PhaseFacts) -> List[str]: deterministic. PHASE_LINE first, then one TICKET_LINE per ticket in facts order, then HOST_LINE when facts.host_available is False.
  - tokens is the sum of every count of the ticket's tokens.
  - events is len(events).
  - time, tokens and pull are NOT_KNOWN when None.
- def document(self, facts: PhaseFacts) -> str: facts.model_dump_json(indent=2).
- async def collect(self, phase: str, as_json: bool) -> ExitCode: facts = await reader.read(phase).
  - With as_json, prints document(facts) only, writes nothing, runs no phase end, and returns ExitCode.SUCCESS.
  - Otherwise prints each of lines(facts), then returns await phase_end.end_phase(facts.phase).
  Raises SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.
Printing goes through self.console, in the way the other rules flows print.

### <a id="k08"></a>K08: Tests of the code graph path and the phase errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/phase/graph/test_graph.py`
- `tests/module/ticket/phase/exception/test_ticket_phase_errors.py`

**Done when:** `uv run ruff check tests/module/ticket/phase/graph tests/module/ticket/phase/exception` passes, and `uv run pytest tests/module/ticket/phase/graph tests/module/ticket/phase/exception -n 2` fails only because the pinned modules are not written yet.

**Brief:**

Write the tests of `CodeGraphPath`, which tells a code graph path (a path under a `.graphify` folder) from the rest, and of the phase error family. The specifications are:
- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md): no ticket step draws, regenerates or commits a code graph;
- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md);
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);
- TICKET.md acceptance criterion 5.

In `test_graph.py`, `TestCodeGraphPath`, with parametrized cases:
- these are graphs: `.graphify/graph.svg`, `src/a/.graphify/graph.svg`, `.graphify`, and a Windows path `src\\a\\.graphify\\graph.svg`;
- these are not: `graphify.py`, `src/graphify/x.py`, `docs/.graphify-notes.md`;
- `graph_paths` keeps the order.

In `test_ticket_phase_errors.py`, `TestTicketPhaseErrors`: each class's base and `EXIT_CODE`.

Interface (the tests and the code meet on it): Errors: package hscaffold.module.ticket.phase.exception re-exports, in a sorted __all__, the classes of ticket_phase_errors.py. Each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Exc(cause: str, action: str):
- SETicketPhaseError(SETicketError), with SETicketError from hscaffold.module.ticket.exception;
- SETicketPhaseGraphFailed(SETicketPhaseError);
- SETicketPhaseNotDone(SETicketPhaseError);
- SETicketPhasePublishFailed(SETicketPhaseError).

Module hscaffold.module.ticket.phase.graph.graph: class CodeGraphPath (no base class).
ClassVars: FOLDER: ClassVar[str] = ".graphify".
def __init__(self, logger: Optional[Logger] = None) -> None
Public methods:
- def is_graph(self, path: str) -> bool: True when a segment of the path, split on "/" and "\\", equals FOLDER exactly.
- def graph_paths(self, paths: Sequence[str]) -> List[str]: the paths is_graph accepts, in their order.

### <a id="k09"></a>K09: Tests of the phase-end graph drawing and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/phase/drawing/test_drawing.py`
- `tests/module/ticket/phase/drawing/helpers.py`
- `tests/module/ticket/phase/drawing/stand_in_draw.py`
- `tests/module/ticket/phase/drawing/factory/test_factory.py`

**Done when:** `uv run ruff check tests/module/ticket/phase/drawing` passes, and `uv run pytest tests/module/ticket/phase/drawing -n 2` fails only because the pinned modules are not written yet.

**Brief:**

Write the tests of `PhaseGraphDrawing`, the AsyncRunnable that draws the code graph of every README folder once when a phase ends. It works in a worktree beside the main checkout and commits only the `.graphify` paths on a branch of their own. Also write the tests of its factory. The specifications are:
- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md), Choice: once a phase, in one pass, apart from the report and every ticket;
- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md);
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), Trigger;
- TICKET.md acceptance criterion 6: the graph of every README folder is drawn once, in a change of its own, and running the step again changes nothing.

Write these files:
- `stand_in_draw.py`: a script, run as a child process with `sys.executable`, that writes `<folder>/.graphify/graph.svg` from the names of the folder's files. It is deterministic, so a second run writes the same bytes. Load its helpers by path if any.
- `helpers.py`: a function that creates a real Git repository in `tmp_path/project`, with a `develop` branch, tracked README.md files in `.`, `src/a`, `src/b` and `.hidden/c`, and a source file; and the stand-in command tuple `(sys.executable, <stand_in_draw.py>, "{folder}")`.
- `test_drawing.py`, `TestPhaseGraphDrawing`, using `execute()` and `asyncio.run`. Cover:
  - `folders` is `['.', 'src/a', 'src/b']`;
  - one commit on `feature/code-graphs-p5` holds exactly the three `.graphify/graph.svg` files and nothing else;
  - the main checkout's branch, HEAD and status are unchanged;
  - the worktree folder is gone after `execute`, after a failure too;
  - a second run gives `changed` False and no new commit;
  - a failing draw command raises `SETicketPhaseGraphFailed`;
  - an unknown development branch raises `SETicketPhasePublishFailed`.
- `factory/test_factory.py`, `TestPhaseGraphDrawingFactory`: `create` gives a `PhaseGraphDrawing` with the given arguments, and `DRAW_COMMAND` when the command is None.

Use real Git, never mocks.

Interface (the tests and the code meet on it): Uses:
- CodeGraphPath of hscaffold.module.ticket.phase.graph.graph (is_graph(path) -> bool, graph_paths(paths) -> List[str]).
- SETicketPhaseGraphFailed and SETicketPhasePublishFailed of hscaffold.module.ticket.phase.exception.
- GitProcess of hscaffold.core.git.process.process (async call(arguments, cwd) -> str, raising SEGitError).
- AsyncRunnable of hscaffold.core.runnable.asynchronous (initialize, run, close, execute).
- RunnableFactory of hscaffold.core.runnable.factory.factory.

Module hscaffold.module.ticket.phase.drawing.drawing: class PhaseGraphDrawing(AsyncRunnable).
ClassVars:
- DRAW_COMMAND: ClassVar[Tuple[str, ...]] = ("graphify", "update", "{folder}", "--force")
- BRANCH: ClassVar[str] = "feature/code-graphs-{phase}", formatted with the phase lowercased, as in feature/code-graphs-p5.
- MESSAGE: ClassVar[str] = "{phase}: draw the code graphs"
- FOLDER_SUFFIX: ClassVar[str] = "-graphs"
- DRAW_TIMEOUT_S: ClassVar[int] = 600
def __init__(self, root: Path, phase: str, development_branch: str, command: Optional[Sequence[str]] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None.
Attributes:
- root, phase, development_branch and logger;
- command: Tuple[str, ...], which is DRAW_COMMAND when None;
- git;
- worktree: Optional[Path] = None;
- folders: List[str] = [];
- changed: bool = False;
- commit: Optional[str] = None.
Methods:
- async def initialize(self) -> None: adds a detached Git worktree at root.parent / (root.name + FOLDER_SUFFIX), at the branch BRANCH when it exists, else at development_branch. A Git failure raises SETicketPhasePublishFailed.
- async def run(self) -> None:
  1. folders = the folders of every README.md that git ls-files lists in the worktree, as POSIX paths relative to it ("." for the top), leaving out any under a folder whose name starts with ".". Sorted.
  2. Runs self.command once per folder, cwd the worktree, every "{folder}" item replaced by the folder. A missing executable, a non-zero exit or a time-out beyond DRAW_TIMEOUT_S raises SETicketPhaseGraphFailed.
  3. Reads git status --porcelain --untracked-files=all and keeps only the paths CodeGraphPath.is_graph accepts. With none, changed stays False and nothing is committed.
  4. Otherwise puts the worktree on BRANCH (created there when absent), stages exactly those paths, commits them with MESSAGE.format(phase=phase), and sets commit to the new HEAD and changed to True.
  Any Git failure raises SETicketPhasePublishFailed. It never pushes, and never changes the main checkout's branch, index or files.
- async def close(self) -> None: removes the worktree (git worktree remove --force) and sets worktree to None. Safe when none was created, and after a failure.

Module hscaffold.module.ticket.phase.drawing.factory.factory: class PhaseGraphDrawingFactory(RunnableFactory[PhaseGraphDrawing]).
def __init__(self, root: Path, phase: str, development_branch: str, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None
def create(self) -> PhaseGraphDrawing: builds it with these arguments, never passing a logger.

### <a id="k10"></a>K10: Tests of the phase-end step

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/phase/end/test_end.py`
- `tests/module/ticket/phase/end/helpers.py`

**Done when:** `uv run ruff check tests/module/ticket/phase/end` passes, and `uv run pytest tests/module/ticket/phase/end -n 2` fails only because the pinned modules are not written yet.

**Brief:**

Write the tests of `PhaseEnd`, the phase-end step. For a done phase it draws every code graph once, in a change of its own, then writes the efficiency report. A phase that is not done is refused. The specifications are:
- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md);
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): trigger, preconditions and postconditions;
- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md);
- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);
- TICKET.md acceptance criterion 6.

In `helpers.py`, build a real Git project in `tmp_path`, with a `harness.yaml` valid for `HarnessConfigFile` (copy a minimal one from existing tests of tests/module/ticket/) whose git development branch is `develop`, and tracked README folders. Add a stand-in draw script command, built as in the drawing tests: a small script in this folder is allowed through `helpers.py` writing it to `tmp_path`.

In `test_end.py`, `TestPhaseEnd`, with a `PhaseFactsReader` stand-in subclass and an `EfficiencyReportWriting` stand-in subclass that records its calls and returns a given code. Cover:
- a done phase draws the graphs (a commit on `feature/code-graphs-p5` holding only `.graphify` files), calls the writing once with `P5`, and returns its code;
- a second `end_phase` makes no new commit and still calls the writing;
- a phase with a ticket not done raises `SETicketPhaseNotDone`, with no commit and no writing call;
- a failing draw command raises `SETicketPhaseGraphFailed` before any writing call.

Use `asyncio.run`, real Git, and no mocks.

Interface (the tests and the code meet on it): Uses:
- TicketFlow of hscaffold.module.ticket.flow: root, console, harness() -> HarnessConfig, folder(ticket_id) -> Path.
- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts, whose tickets each have done: bool).
- EfficiencyReportWriting of hscaffold.module.rule.efficiency.writing.writing (async write(phase: str) -> ExitCode).
- PhaseGraphDrawingFactory of hscaffold.module.ticket.phase.drawing.factory.factory (PhaseGraphDrawingFactory(root, phase, development_branch, command).create() -> PhaseGraphDrawing, whose execute() draws and commits, with attributes folders: List[str], changed: bool, commit: Optional[str]; BRANCH = "feature/code-graphs-{phase}" with the phase lowercased).
- SETicketPhaseNotDone, SETicketPhaseGraphFailed and SETicketPhasePublishFailed of hscaffold.module.ticket.phase.exception.

Module hscaffold.module.ticket.phase.end.end: class PhaseEnd(TicketFlow).
ClassVars:
- DRAWN_LINE: ClassVar[str] = "Drew the code graphs of {count} folders on {branch}, commit {commit}."
- UNCHANGED_LINE: ClassVar[str] = "The code graphs of {phase} are up to date: nothing to commit."
def __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, writing: Optional[EfficiencyReportWriting] = None, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None. command is the draw command handed to the factory, PhaseGraphDrawing.DRAW_COMMAND when None.
Public methods:
- async def end_phase(self, phase: str) -> ExitCode:
  1. facts = await reader.read(phase). A ticket with done False raises SETicketPhaseNotDone, and nothing is drawn or written.
  2. config = self.harness(). drawing = PhaseGraphDrawingFactory(root, facts.phase, &lt;the development branch of config's git section>, command).create(), then await drawing.execute().
  3. Prints DRAWN_LINE when drawing.changed, else UNCHANGED_LINE.
  4. Returns await writing.write(facts.phase).
  SETicketPhaseGraphFailed and SETicketPhasePublishFailed propagate before the writing runs.

### <a id="k11"></a>K11: Tests of the timing recorded by each task worker

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/worker/test_worker.py`

**Done when:** `uv run ruff check tests/module/ticket/run/worker/test_worker.py` passes, and `uv run pytest tests/module/ticket/run/worker -n 2` fails only on the new tests, for want of `TaskWorker.call`, `AgentCall` and `TicketTimings`.

**Brief:**

Extend the tests of `TaskWorker`, in the existing `tests/module/ticket/run/worker/test_worker.py`, with the timing each worker now records. Each agent run leaves one row in the Timings section of the ticket's PROGRESS.md, with its start, end and tokens per model, or `not known` when the tool reports none. The specifications are:
- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criteria 1 to 4;
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);
- TICKET.md acceptance criteria 1 and 2.

Read the existing tests and their stand-ins first (tests/module/ticket/run/helpers.py and stand_in_worker.py), and reuse them without changing them. Add tests to the existing `TestTaskWorker` class:
- a done task with an adapter output of tokens `{"model-a": 120}` leaves one row whose tokens read `model-a: 120`, whose task and agent are the task's, and whose started is not after ended;
- an output without tokens leaves `not known`;
- a failed agent (`SEAgentRunError` or a failed status) still leaves one row with `not known`;
- two workers of the same task leave two rows with different call ids;
- `worker.call` equals the recorded call;
- a worker without a worktree records nothing.

Read the rows back with `TicketTimings(<root>/docs/tickets/<ID>).calls()`. Keep every existing test passing. Use `asyncio.run` and no mocks.

Interface (the tests and the code meet on it): Uses AgentCall of hscaffold.model.module.ticket.timing.call.call (call_id, task, agent, started, ended, tokens: Optional[Dict[str, int]], duration_s), and TicketTimings of hscaffold.module.ticket.timing.timing (TicketTimings(folder), record(call) -> bool, calls() -> List[AgentCall]). The ticket folder is root / "docs" / "tickets" / ticket_id, from TicketFlow.TICKETS_FOLDER of hscaffold.module.ticket.flow.

Change to hscaffold.module.ticket.run.worker.worker.TaskWorker: the constructor signature is unchanged.
- New attribute call: Optional[AgentCall], None in __init__.
- In async run(), when the worktree exists:
  - started = datetime.now(UTC) is taken just before the agent runs (_agent), and ended = datetime.now(UTC) just after it returns or raises SEAgentRunError.
  - Then self.call = AgentCall(call_id=f"{task.id}@{started:%Y%m%dT%H%M%S%fZ}", task=task.id, agent=task.agent, started=started.replace(microsecond=0), ended=ended.replace(microsecond=0), tokens=&lt;outcome.output.tokens when the agent gave a result, else None>).
  - The call is recorded with TicketTimings(&lt;ticket folder>).record(self.call) before the outcome is handled, so a done, blocked or failed task each leaves exactly one row.
- Without a worktree, no call is made or recorded. Every other behaviour of run(), initialize() and close() is unchanged.

### <a id="k12"></a>K12: Tests of the integration refusing code graphs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/integration/test_integration.py`

**Done when:** `uv run ruff check tests/module/ticket/run/integration/test_integration.py` passes, and `uv run pytest tests/module/ticket/run/integration -n 2` fails only on the new tests, for want of the graph refusal.

**Brief:**

Extend the tests of `TicketIntegration`, in the existing `tests/module/ticket/run/integration/test_integration.py`, so that a hand-off holding a code graph (a path under a `.graphify` folder) is refused, even when its task owns the path. No ticket step writes a code graph and no ticket's commit holds one. The specifications are:
- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md);
- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md);
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);
- TICKET.md acceptance criterion 5.

Read the existing tests and their fixtures first, and reuse them. Add tests to the existing `TestTicketIntegration` class:
- a task whose plan files and hand-off include `src/a/.graphify/graph.svg` is refused: `integrate` returns it with `['src/a/.graphify/graph.svg']`, its hand-off is removed, no `.graphify` file is written in the main checkout, and the events of PROGRESS.md hold the `GRAPH_EVENT` text;
- another task of the same call without a graph is integrated as before;
- a task with no hand-off is passed on unchanged.

Keep every existing test passing. Use `asyncio.run`, real Git, and no mocks.

Interface (the tests and the code meet on it): Uses CodeGraphPath of hscaffold.module.ticket.phase.graph.graph (FOLDER = ".graphify", is_graph(path: str) -> bool, graph_paths(paths: Sequence[str]) -> List[str]).

Change to hscaffold.module.ticket.run.integration.integration.TicketIntegration: the constructor signature is unchanged.
- New ClassVar GRAPH_EVENT: ClassVar[str] = "{task} handed off the code graphs {paths}, refused: no ticket step writes a code graph". paths is joined by ", ".
- New attribute graphs: CodeGraphPath, built in __init__ with no logger passed.
- async integrate(task_ids: List[str]) -> Dict[str, List[str]]: before the engine integrates, each pending task whose hand-off exists (await self.handoffs.load(task_id)) and whose files hold paths that graphs.is_graph accepts is refused:
  - it is left out of the tasks handed to self.handoffs.integrate;
  - refused[task_id] = graphs.graph_paths(files);
  - its hand-off is removed with await self.handoffs.remove(task_id);
  - progress.add_event(GRAPH_EVENT.format(...)) is written;
  - a WARNING is logged.
  A task with no hand-off, or none of whose files is a graph, goes on as before. The return value and every other behaviour are unchanged.

### <a id="k13"></a>K13: AgentCall model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K15](#k15), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/timing/__init__.py`
- `src/hscaffold/model/module/ticket/timing/call/__init__.py`
- `src/hscaffold/model/module/ticket/timing/call/call.py`
- `src/hscaffold/model/module/ticket/timing/call/exception/__init__.py`
- `src/hscaffold/model/module/ticket/timing/call/exception/agent_call_exceptions.py`

**Done when:** `uv run pytest tests/model/module/ticket/timing -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/ticket/timing` prints nothing.

**Brief:**

Write the Pydantic model `AgentCall` and its exceptions, exactly as the interface pins them, so that the tests of K01 (tests/model/module/ticket/timing/call/test_call.py) pass. The model is one agent call of a ticket run: start and end in UTC, and tokens per model with `None` meaning not known. Specification: REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criteria 1 to 3. Also UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md). Layout and layers (D54, D37): docs/specs/03-technical/repository-layout.md.

Model it on `JournalTask` of `src/hscaffold/model/engine/orchestrator/run/journal/task/task.py`: kebab-case aliases, time validators, an `after` model validator. Follow AGENT.md:
- a model never logs;
- it imports only `hscaffold.model` and `hscaffold.core.exception`;
- Google docstrings with every attribute listed;
- messages written as `Invalid <field>: {value!r}.` and `Must be ...`;
- the exceptions in one grouped file, its base first, re-exported by a sorted `__all__`.
Run `uv run ruff format` on the files you edit.

Interface (the tests and the code meet on it): Module hscaffold.model.module.ticket.timing.call.call: class AgentCall(BaseModel).
model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True): keys are kebab-case (call-id).
Fields, each with Field(description=...) and a @field_validator(mode="before") named validate_&lt;field> that raises its own exception:
- call_id: str, required. A stripped non-empty string, else SEAgentCallInvalidCallId.
- task: str, required. A stripped non-empty string, else SEAgentCallInvalidTask.
- agent: str, required. A stripped non-empty string with no whitespace inside (an agent kind value such as "implementer"), else SEAgentCallInvalidAgent.
- started: datetime, required. A timezone-aware datetime or a timezone-aware ISO 8601 string, converted to UTC, else SEAgentCallInvalidStarted.
- ended: datetime, required. Same rule, else SEAgentCallInvalidEnded.
- tokens: Optional[Dict[str, int]] = None. None means not known. Otherwise a dict of stripped non-empty model names to int >= 0, bool refused, else SEAgentCallInvalidTokens. An empty dict stays {}.
@model_validator(mode="after") validate_times: ended earlier than started raises SEAgentCallEndedBeforeStarted.
@property duration_s -> float: (ended - started).total_seconds().
Exceptions: package hscaffold.model.module.ticket.timing.call.exception re-exports, in a sorted __all__, the classes of agent_call_exceptions.py:
- SEInvalidAgentCallException(SEInvalidModelException), with SEInvalidModelException from hscaffold.core.exception;
- SEAgentCallEndedBeforeStarted, SEAgentCallInvalidAgent, SEAgentCallInvalidCallId, SEAgentCallInvalidEnded, SEAgentCallInvalidStarted, SEAgentCallInvalidTask and SEAgentCallInvalidTokens, all subclasses of SEInvalidAgentCallException.
Each is raised as Exc(cause: str, action: str), like the other model exceptions.

### <a id="k14"></a>K14: Efficiency report models and enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K16](#k16), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/efficiency/__init__.py`
- `src/hscaffold/model/module/rule/efficiency/enums.py`
- `src/hscaffold/model/module/rule/efficiency/ticket/__init__.py`
- `src/hscaffold/model/module/rule/efficiency/ticket/ticket.py`
- `src/hscaffold/model/module/rule/efficiency/ticket/exception/__init__.py`
- `src/hscaffold/model/module/rule/efficiency/ticket/exception/ticket_facts_exceptions.py`
- `src/hscaffold/model/module/rule/efficiency/phase/__init__.py`
- `src/hscaffold/model/module/rule/efficiency/phase/phase.py`
- `src/hscaffold/model/module/rule/efficiency/phase/exception/__init__.py`
- `src/hscaffold/model/module/rule/efficiency/phase/exception/phase_facts_exceptions.py`
- `src/hscaffold/model/module/rule/efficiency/finding/__init__.py`
- `src/hscaffold/model/module/rule/efficiency/finding/finding.py`
- `src/hscaffold/model/module/rule/efficiency/finding/exception/__init__.py`
- `src/hscaffold/model/module/rule/efficiency/finding/exception/efficiency_finding_exceptions.py`

**Done when:** `uv run pytest tests/model/module/rule/efficiency -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/rule/efficiency` prints nothing.

**Brief:**

Write the efficiency report's enums and models (`TicketFacts`, `PhaseFacts`, `EfficiencyFinding`) with their grouped exceptions, exactly as the interface pins them, so that the tests of K02 (tests/model/module/rule/efficiency/) pass. The specifications are:
- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md): the sections in order and the lever priorities;
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): `not known` facts, and findings naming the section and the line;
- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md).
Layout: docs/specs/03-technical/repository-layout.md.

Follow AGENT.md, Models (D37) and Data names (D38):
- the enum values are kebab-case;
- `@unique` on each enum, members listed under `Attributes:`;
- the classes of `enums.py` sorted by name;
- models never log and import only `hscaffold.model` and `hscaffold.core.exception`;
- each field validator raises its own exception;
- the exception files have their base first and are re-exported by a sorted `__all__`.
Run `uv run ruff format` on the files you edit.

Interface (the tests and the code meet on it): Enums, module hscaffold.model.module.rule.efficiency.enums (classes sorted by name, each @unique):
- EfficiencySection(StrEnum), members declared in report order: AT_A_GLANCE="at-a-glance", TIME="time", TOKENS="tokens", REWORK="rework", GAPS="gaps", PERSON_LOAD="person-load", LEVERS="levers", SOURCES="sources".
- LeverPriority(StrEnum): BEFORE_NEXT_PHASE="before-next-phase", DURING_PHASE="during-phase", WHEN_CONVENIENT="when-convenient".

Every model below uses model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True). Each field has Field(description=...) and a mode="before" validator validate_&lt;field> that raises its own exception.

Module hscaffold.model.module.rule.efficiency.ticket.ticket: class TicketFacts(BaseModel).
- ticket: str, required. Matches ^T\d+\.\d{2}$ after strip, else SETicketFactsInvalidTicket.
- done: bool, required. A real bool, else SETicketFactsInvalidDone.
- calls: int = 0. None gives 0. An int >= 0 with bool refused, else SETicketFactsInvalidCalls.
- agent_time_s: Optional[int] = None. Whole seconds, None meaning not known. An int >= 0 with bool refused, else SETicketFactsInvalidAgentTimeS.
- tokens: Optional[Dict[str, Dict[str, int]]] = None. Agent kind -> model -> tokens, None meaning not known. Non-empty stripped keys and ints >= 0 with bool refused, else SETicketFactsInvalidTokens.
- events: List[str] = []. The event texts of the ticket's PROGRESS.md. None gives []. Each a non-empty string, else SETicketFactsInvalidEvents.
- pull_request_open_s: Optional[int] = None. An int >= 0 with bool refused, else SETicketFactsInvalidPullRequestOpenS.
Package hscaffold.model.module.rule.efficiency.ticket.exception re-exports, in a sorted __all__, the classes of ticket_facts_exceptions.py: SEInvalidTicketFactsException(SEInvalidModelException), SETicketFactsInvalidAgentTimeS, SETicketFactsInvalidCalls, SETicketFactsInvalidDone, SETicketFactsInvalidEvents, SETicketFactsInvalidPullRequestOpenS, SETicketFactsInvalidTicket and SETicketFactsInvalidTokens.

Module hscaffold.model.module.rule.efficiency.phase.phase: class PhaseFacts(BaseModel).
- phase: str, required. Matches ^P\d+$ after strip, else SEPhaseFactsInvalidPhase.
- tickets: List[TicketFacts], required. A list of TicketFacts or mappings, else SEPhaseFactsInvalidTickets. Two entries with the same ticket raise SEPhaseFactsDuplicateTicket.
- host_available: bool = False. None gives False. A real bool, else SEPhaseFactsInvalidHostAvailable.
Package hscaffold.model.module.rule.efficiency.phase.exception re-exports the classes of phase_facts_exceptions.py: SEInvalidPhaseFactsException(SEInvalidModelException), SEPhaseFactsDuplicateTicket, SEPhaseFactsInvalidHostAvailable, SEPhaseFactsInvalidPhase and SEPhaseFactsInvalidTickets.

Module hscaffold.model.module.rule.efficiency.finding.finding: class EfficiencyFinding(BaseModel).
- section: Optional[EfficiencySection] = None, None meaning the report as a whole. An enum member or its value, else SEEfficiencyFindingInvalidSection.
- line: int = 0. The 1-based line, 0 meaning no line. None gives 0. An int >= 0 with bool refused, else SEEfficiencyFindingInvalidLine.
- subject: str, required. The figure, lever, heading or placeholder named. Stripped and non-empty, else SEEfficiencyFindingInvalidSubject.
- message: str, required. Stripped and non-empty, else SEEfficiencyFindingInvalidMessage.
Package hscaffold.model.module.rule.efficiency.finding.exception re-exports the classes of efficiency_finding_exceptions.py: SEInvalidEfficiencyFindingException(SEInvalidModelException), SEEfficiencyFindingInvalidLine, SEEfficiencyFindingInvalidMessage, SEEfficiencyFindingInvalidSection and SEEfficiencyFindingInvalidSubject.

SEInvalidModelException comes from hscaffold.core.exception. Every exception is raised as Exc(cause: str, action: str).

### <a id="k19"></a>K19: Code graph path and the phase error family

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K08](#k08) | [K20](#k20), [K24](#k24), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/phase/__init__.py`
- `src/hscaffold/module/ticket/phase/graph/__init__.py`
- `src/hscaffold/module/ticket/phase/graph/graph.py`
- `src/hscaffold/module/ticket/phase/exception/__init__.py`
- `src/hscaffold/module/ticket/phase/exception/ticket_phase_errors.py`

**Done when:** `uv run pytest tests/module/ticket/phase/graph tests/module/ticket/phase/exception -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/phase` prints nothing.

**Brief:**

Write `CodeGraphPath` and the phase error family, exactly as the interface pins them, so that the tests of K08 (tests/module/ticket/phase/graph/ and exception/) pass. `CodeGraphPath` tells a code graph path (any path with a `.graphify` segment, with POSIX or Windows separators) from the rest, so that no ticket step writes or commits a code graph. The specifications are:
- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md);
- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md);
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md).

Model the error file on src/hscaffold/module/ticket/group/exception/ticket_group_errors.py. Follow AGENT.md:
- one-line predicates stay silent, and other methods log at DEBUG;
- Google docstrings;
- banners.
Run `uv run ruff format` on the files you edit.

Interface (the tests and the code meet on it): Errors: package hscaffold.module.ticket.phase.exception re-exports, in a sorted __all__, the classes of ticket_phase_errors.py. Each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Exc(cause: str, action: str):
- SETicketPhaseError(SETicketError), with SETicketError from hscaffold.module.ticket.exception;
- SETicketPhaseGraphFailed(SETicketPhaseError);
- SETicketPhaseNotDone(SETicketPhaseError);
- SETicketPhasePublishFailed(SETicketPhaseError).

Module hscaffold.module.ticket.phase.graph.graph: class CodeGraphPath (no base class).
ClassVars: FOLDER: ClassVar[str] = ".graphify".
def __init__(self, logger: Optional[Logger] = None) -> None
Public methods:
- def is_graph(self, path: str) -> bool: True when a segment of the path, split on "/" and "\\", equals FOLDER exactly.
- def graph_paths(self, paths: Sequence[str]) -> List[str]: the paths is_graph accepts, in their order.

### <a id="k15"></a>K15: TicketTimings: the timings and tokens section of PROGRESS.md

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K13](#k13) | [K16](#k16), [K23](#k23), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/timing/__init__.py`
- `src/hscaffold/module/ticket/timing/timing.py`
- `src/hscaffold/module/ticket/timing/exception/__init__.py`
- `src/hscaffold/module/ticket/timing/exception/ticket_timing_errors.py`

**Done when:** `uv run pytest tests/module/ticket/timing -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/timing` prints nothing.

**Brief:**

Write `TicketTimings` and its error family, exactly as the interface pins them, so that the tests of K03 (tests/module/ticket/timing/) pass. It keeps each agent call of a ticket's runs as one row of a Timings section of PROGRESS.md, with a totals table per agent:
- a call id already recorded is never written again;
- `not known` is never replaced by an estimate;
- the rows of an earlier run are kept.

The specifications are:
- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criteria 1 to 5;
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);
- TICKET.md acceptance criteria 1 and 2.

Model the reading and writing of sections on `TicketProgressFile` of `src/hscaffold/module/ticket/progress/progress.py`: headings compared by words with `DocumentHeading`, and every other line kept. Do not change that file. Follow AGENT.md:
- the logger as last constructor argument;
- lazy log arguments, `ERROR` logged before each raise;
- no ticket text logged, only counts and paths;
- Google docstrings;
- banners, with sync methods before async ones.
Run `uv run ruff format` on the files you edit.

Interface (the tests and the code meet on it): Uses AgentCall of hscaffold.model.module.ticket.timing.call.call. Its fields are call_id: str, task: str, agent: str, started: datetime (UTC), ended: datetime (UTC) and tokens: Optional[Dict[str, int]] (None meaning not known), with the property duration_s -> float.

Module hscaffold.module.ticket.timing.timing: class TicketTimings (no base class).
ClassVars:
- FILE_NAME: ClassVar[str] = "PROGRESS.md"
- HEADING: ClassVar[str] = "## Timings"
- NOT_KNOWN: ClassVar[str] = "not known"
- MOMENT_FORMAT: ClassVar[str] = "%Y-%m-%dT%H:%M:%SZ"
- CALLS_HEADER: ClassVar[str] = "| Call | Task | Agent | Started | Ended | Duration (s) | Tokens |"
- TOTALS_HEADER: ClassVar[str] = "| Agent | Calls | Duration (s) | Tokens |"
def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None, with TextFile from hscaffold.core.file.text.text. Attributes: folder, path (folder / FILE_NAME), text_file and logger.
Public methods:
- def calls(self) -> List[AgentCall]: the calls of the section, in file order. [] when the file or the section is absent. The section runs from the line whose words equal HEADING (compared with DocumentHeading().same of hscaffold.module.document.heading.heading, so an icon is allowed) to the next line starting with "## ". Raises SETicketTimingUnreadable when a row of the calls table cannot be read back into an AgentCall.
- def totals(self, calls: Sequence[AgentCall]) -> Dict[str, Optional[Dict[str, int]]]: agent -> model -> summed tokens, with agents in sorted order. An agent is None (not known) as soon as one of its calls has tokens None.
- def durations(self, calls: Sequence[AgentCall]) -> Dict[str, int]: agent -> sum of int(call.duration_s), with agents in sorted order.
- def section(self, calls: Sequence[AgentCall]) -> str: the section text, ending with one LF, made of:
  - HEADING, then a blank line, then CALLS_HEADER, then the separator "| --- | --- | --- | --- | --- | --- | --- |";
  - one row per call, sorted by (started, call_id): "| &lt;call_id> | &lt;task> | &lt;agent> | &lt;started in MOMENT_FORMAT> | &lt;ended in MOMENT_FORMAT> | &lt;int(duration_s)> | &lt;tokens cell> |";
  - a blank line, then TOTALS_HEADER, then the separator "| --- | --- | --- | --- |";
  - one row per agent, sorted: "| &lt;agent> | &lt;number of calls> | &lt;durations()[agent]> | &lt;tokens cell of totals()[agent]> |".
  The tokens cell is NOT_KNOWN for None, "0" for {}, and otherwise "&lt;model>: &lt;count>" for each model sorted by name, joined by ", ".
- def record(self, call: AgentCall) -> bool:
  - When a recorded call has the same call_id, returns False and leaves the file unchanged.
  - Otherwise stores the call with started and ended truncated to the whole second, and rewrites the section from every recorded call plus this one. When the file is absent, it is first created with TicketProgressFile(folder).create() of hscaffold.module.ticket.progress.progress. The section is replaced in place, or appended at the end after one blank line when absent, and every other line of the file is kept. Returns True.
Exceptions: package hscaffold.module.ticket.timing.exception re-exports, in a sorted __all__, the classes of ticket_timing_errors.py: SETicketTimingError(SETicketError), with SETicketError from hscaffold.module.ticket.exception, and SETicketTimingUnreadable(SETicketTimingError). Each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Exc(cause: str, action: str).

### <a id="k20"></a>K20: Phase-end graph drawing runnable and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K09](#k09), [K19](#k19) | [K21](#k21), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/phase/drawing/__init__.py`
- `src/hscaffold/module/ticket/phase/drawing/drawing.py`
- `src/hscaffold/module/ticket/phase/drawing/factory/__init__.py`
- `src/hscaffold/module/ticket/phase/drawing/factory/factory.py`

**Done when:** `uv run pytest tests/module/ticket/phase/drawing -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/phase` prints nothing.

**Brief:**

Write `PhaseGraphDrawing` (an AsyncRunnable) and `PhaseGraphDrawingFactory`, exactly as the interface pins them, so that the tests of K09 (tests/module/ticket/phase/drawing/) pass. When a phase ends, the runnable draws the code graph of every tracked README folder once. It works in a worktree beside the main checkout and commits only the `.graphify` paths on a branch of their own. A second run changes nothing, and the main checkout is never touched. The specifications are:
- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md);
- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md);
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);
- TICKET.md acceptance criterion 6.
TKT-27 applies: the clean tree lives beside the main checkout, and is removed even after a failure.

Run Git through `GitProcess` (src/hscaffold/core/git/process/process.py). Start the draw command the way the other AsyncRunnables of the engine start a process: find how (search core/ and engine/ for `create_subprocess_exec`), and keep the `process-runnable`, `runnable-lifecycle` and `runnable-factory` convention rules. Model the factory on src/hscaffold/module/ticket/group/run/factory/factory.py.

Follow AGENT.md:
- `initialize`, `run` and `close` take no arguments;
- `close` is safe after a failed `initialize`;
- logging, with `ERROR` logged before each raise;
- Google docstrings.
Run `uv run ruff format` on the files you edit.

Interface (the tests and the code meet on it): Uses:
- CodeGraphPath of hscaffold.module.ticket.phase.graph.graph (is_graph(path) -> bool, graph_paths(paths) -> List[str]).
- SETicketPhaseGraphFailed and SETicketPhasePublishFailed of hscaffold.module.ticket.phase.exception.
- GitProcess of hscaffold.core.git.process.process (async call(arguments, cwd) -> str, raising SEGitError).
- AsyncRunnable of hscaffold.core.runnable.asynchronous (initialize, run, close, execute).
- RunnableFactory of hscaffold.core.runnable.factory.factory.

Module hscaffold.module.ticket.phase.drawing.drawing: class PhaseGraphDrawing(AsyncRunnable).
ClassVars:
- DRAW_COMMAND: ClassVar[Tuple[str, ...]] = ("graphify", "update", "{folder}", "--force")
- BRANCH: ClassVar[str] = "feature/code-graphs-{phase}", formatted with the phase lowercased, as in feature/code-graphs-p5.
- MESSAGE: ClassVar[str] = "{phase}: draw the code graphs"
- FOLDER_SUFFIX: ClassVar[str] = "-graphs"
- DRAW_TIMEOUT_S: ClassVar[int] = 600
def __init__(self, root: Path, phase: str, development_branch: str, command: Optional[Sequence[str]] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None.
Attributes:
- root, phase, development_branch and logger;
- command: Tuple[str, ...], which is DRAW_COMMAND when None;
- git;
- worktree: Optional[Path] = None;
- folders: List[str] = [];
- changed: bool = False;
- commit: Optional[str] = None.
Methods:
- async def initialize(self) -> None: adds a detached Git worktree at root.parent / (root.name + FOLDER_SUFFIX), at the branch BRANCH when it exists, else at development_branch. A Git failure raises SETicketPhasePublishFailed.
- async def run(self) -> None:
  1. folders = the folders of every README.md that git ls-files lists in the worktree, as POSIX paths relative to it ("." for the top), leaving out any under a folder whose name starts with ".". Sorted.
  2. Runs self.command once per folder, cwd the worktree, every "{folder}" item replaced by the folder. A missing executable, a non-zero exit or a time-out beyond DRAW_TIMEOUT_S raises SETicketPhaseGraphFailed.
  3. Reads git status --porcelain --untracked-files=all and keeps only the paths CodeGraphPath.is_graph accepts. With none, changed stays False and nothing is committed.
  4. Otherwise puts the worktree on BRANCH (created there when absent), stages exactly those paths, commits them with MESSAGE.format(phase=phase), and sets commit to the new HEAD and changed to True.
  Any Git failure raises SETicketPhasePublishFailed. It never pushes, and never changes the main checkout's branch, index or files.
- async def close(self) -> None: removes the worktree (git worktree remove --force) and sets worktree to None. Safe when none was created, and after a failure.

Module hscaffold.module.ticket.phase.drawing.factory.factory: class PhaseGraphDrawingFactory(RunnableFactory[PhaseGraphDrawing]).
def __init__(self, root: Path, phase: str, development_branch: str, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None
def create(self) -> PhaseGraphDrawing: builds it with these arguments, never passing a logger.

### <a id="k24"></a>K24: Ticket integration refuses code graphs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K12](#k12), [K19](#k19) | [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/integration/integration.py`

**Done when:** `uv run pytest tests/module/ticket/run -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/run/integration` prints nothing.

**Brief:**

Change `TicketIntegration` (src/hscaffold/module/ticket/run/integration/integration.py), exactly as the interface pins it, so that the tests of K12 (tests/module/ticket/run/integration/test_integration.py) pass. A hand-off holding a code graph is refused, even when its task owns the path. Its hand-off is removed, an event is written, and the other tasks integrate as before, so that no ticket step writes a code graph and no ticket's commit holds one. The specifications are:
- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md);
- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md);
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);
- TICKET.md acceptance criterion 5.

Keep the constructor and every other behaviour unchanged. Put the refusal in a private async helper under the Internal banner, after the sync helpers. List the new ClassVar and attribute under `Attributes:`. Log a WARNING per refused task with its id and the number of paths, never the paths' content. Follow AGENT.md.
Run `uv run ruff format` on the file.

Interface (the tests and the code meet on it): Uses CodeGraphPath of hscaffold.module.ticket.phase.graph.graph (FOLDER = ".graphify", is_graph(path: str) -> bool, graph_paths(paths: Sequence[str]) -> List[str]).

Change to hscaffold.module.ticket.run.integration.integration.TicketIntegration: the constructor signature is unchanged.
- New ClassVar GRAPH_EVENT: ClassVar[str] = "{task} handed off the code graphs {paths}, refused: no ticket step writes a code graph". paths is joined by ", ".
- New attribute graphs: CodeGraphPath, built in __init__ with no logger passed.
- async integrate(task_ids: List[str]) -> Dict[str, List[str]]: before the engine integrates, each pending task whose hand-off exists (await self.handoffs.load(task_id)) and whose files hold paths that graphs.is_graph accepts is refused:
  - it is left out of the tasks handed to self.handoffs.integrate;
  - refused[task_id] = graphs.graph_paths(files);
  - its hand-off is removed with await self.handoffs.remove(task_id);
  - progress.add_event(GRAPH_EVENT.format(...)) is written;
  - a WARNING is logged.
  A task with no hand-off, or none of whose files is a graph, goes on as before. The return value and every other behaviour are unchanged.

### <a id="k16"></a>K16: Efficiency errors and the phase facts reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K14](#k14), [K15](#k15) | [K17](#k17), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/efficiency/__init__.py`
- `src/hscaffold/module/rule/efficiency/exception/__init__.py`
- `src/hscaffold/module/rule/efficiency/exception/efficiency_errors.py`
- `src/hscaffold/module/rule/efficiency/fact/__init__.py`
- `src/hscaffold/module/rule/efficiency/fact/fact.py`

**Done when:** `uv run pytest tests/module/rule/efficiency/exception tests/module/rule/efficiency/fact -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/rule/efficiency` prints nothing.

**Brief:**

Write the efficiency error family and `PhaseFactsReader`, exactly as the interface pins them, so that the tests of K04 (tests/module/rule/efficiency/exception/ and fact/) pass. The reader collects the facts of a phase deterministically from the repository:
- the roadmap's tickets of the phase;
- each ticket's done-ness, by the one definition of done;
- each ticket's calls, agent time, tokens and events, read from its PROGRESS.md.
A ticket with no timings is `not known`. Pull-request figures are `not known`.

The specifications are:
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): step 1, flows 1a and 2a, acceptance criterion 1;
- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md);
- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criterion 5;
- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md).

Use `Roadmap` (src/hscaffold/module/ticket/opening/roadmap/roadmap.py) and `DoneTickets` (src/hscaffold/module/ticket/start/rule/done/done.py) as they are: read their code for the API, and change neither. Model the error file on src/hscaffold/module/rule/exception/rule_errors.py. Follow AGENT.md: logging, docstrings, banners, no ticket text logged.
Run `uv run ruff format` on the files you edit.

Interface (the tests and the code meet on it): Errors: package hscaffold.module.rule.efficiency.exception re-exports, in a sorted __all__, the classes of efficiency_errors.py. Each is raised as Exc(cause: str, action: str) and has EXIT_CODE: ClassVar[ExitCode] (hscaffold.core.exception.enums):
- SEEfficiencyError(SERuleError), with SERuleError from hscaffold.module.rule.exception: ExitCode.FAILURE.
- SEEfficiencyAnalystFailedError(SEEfficiencyError): ExitCode.FAILURE.
- SEEfficiencyPhaseInvalidError(SEEfficiencyError): ExitCode.USAGE.
- SEEfficiencyPhaseNotDoneError(SEEfficiencyError): ExitCode.FAILURE.
- SEEfficiencyPhaseUnknownError(SEEfficiencyError): ExitCode.USAGE.
- SEEfficiencyReportMissingError(SEEfficiencyError): ExitCode.FAILURE.

Models used: TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (ticket: str, done: bool, calls: int, agent_time_s: Optional[int], tokens: Optional[Dict[str, Dict[str, int]]], events: List[str], pull_request_open_s: Optional[int]). PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase (phase: str, tickets: List[TicketFacts], host_available: bool). TicketTimings of hscaffold.module.ticket.timing.timing (calls() -> List[AgentCall], totals(calls) -> Dict[str, Optional[Dict[str, int]]], durations(calls) -> Dict[str, int]). TicketProgressFile of hscaffold.module.ticket.progress.progress (events() -> List[str]).

Module hscaffold.module.rule.efficiency.fact.fact: class PhaseFactsReader (no base class).
ClassVars:
- PHASE_PATTERN: ClassVar[str] = r"^P\d+$"
- TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, logger: Optional[Logger] = None) -> None. Roadmap comes from hscaffold.module.ticket.opening.roadmap.roadmap (Roadmap(root), ids() -> List[str]). DoneTickets comes from hscaffold.module.ticket.start.rule.done.done and is used through its existing API to tell whether a ticket is done. Both get default instances when None.
Public methods:
- def phase(self, text: str) -> str: the stripped text when it matches PHASE_PATTERN. Raises SEEfficiencyPhaseInvalidError otherwise.
- def ticket_ids(self, phase: str) -> List[str]: the roadmap ids T&lt;n>.&lt;nn> whose &lt;n> is the phase's number, sorted by (n, nn). Raises SEEfficiencyPhaseUnknownError when there is none.
- def ticket(self, ticket_id: str, done: bool) -> TicketFacts: read from &lt;root>/docs/tickets/&lt;ID>/PROGRESS.md.
  - calls = len(TicketTimings(folder).calls()).
  - agent_time_s = sum of durations(calls).values(), or None when there is no call.
  - tokens = totals(calls), or None when there is no call or any agent's total is None.
  - events = TicketProgressFile(folder).events().
  - pull_request_open_s = None.
  A missing folder or file gives calls 0, agent_time_s None, tokens None and events [].
- async def read(self, phase: str) -> PhaseFacts: the phase checked with phase(), the tickets in ticket_ids order, each done as DoneTickets says, and host_available=False. Two reads of the same repository give equal PhaseFacts. Raises SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.

### <a id="k23"></a>K23: Each task worker records its agent call

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K11](#k11), [K15](#k15) | [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/worker/worker.py`

**Done when:** `uv run pytest tests/module/ticket/run -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/run/worker` prints nothing.

**Brief:**

Change `TaskWorker` (src/hscaffold/module/ticket/run/worker/worker.py), exactly as the interface pins it, so that the tests of K11 (tests/module/ticket/run/worker/test_worker.py) pass. Each agent run leaves one row in the Timings section of the ticket's PROGRESS.md, with its start, end and tokens per model, or `not known` when the tool reports none, whether the task ends done, blocked or failed. The specifications are:
- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criteria 1 to 4;
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);
- TICKET.md acceptance criteria 1 and 2.

Keep the constructor and every other behaviour unchanged. List the new attribute under `Attributes:`, and log the recording at DEBUG with the task id only. Follow AGENT.md: imports in their groups; no logger passed when creating `TicketTimings` or `AgentCall`.
Run `uv run ruff format` on the file.

Interface (the tests and the code meet on it): Uses AgentCall of hscaffold.model.module.ticket.timing.call.call (call_id, task, agent, started, ended, tokens: Optional[Dict[str, int]], duration_s), and TicketTimings of hscaffold.module.ticket.timing.timing (TicketTimings(folder), record(call) -> bool, calls() -> List[AgentCall]). The ticket folder is root / "docs" / "tickets" / ticket_id, from TicketFlow.TICKETS_FOLDER of hscaffold.module.ticket.flow.

Change to hscaffold.module.ticket.run.worker.worker.TaskWorker: the constructor signature is unchanged.
- New attribute call: Optional[AgentCall], None in __init__.
- In async run(), when the worktree exists:
  - started = datetime.now(UTC) is taken just before the agent runs (_agent), and ended = datetime.now(UTC) just after it returns or raises SEAgentRunError.
  - Then self.call = AgentCall(call_id=f"{task.id}@{started:%Y%m%dT%H%M%S%fZ}", task=task.id, agent=task.agent, started=started.replace(microsecond=0), ended=ended.replace(microsecond=0), tokens=&lt;outcome.output.tokens when the agent gave a result, else None>).
  - The call is recorded with TicketTimings(&lt;ticket folder>).record(self.call) before the outcome is handled, so a done, blocked or failed task each leaves exactly one row.
- Without a worktree, no call is made or recorded. Every other behaviour of run(), initialize() and close() is unchanged.

### <a id="k17"></a>K17: Efficiency report file and its check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K16](#k16) | [K18](#k18), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/efficiency/report/__init__.py`
- `src/hscaffold/module/rule/efficiency/report/report.py`
- `src/hscaffold/module/rule/efficiency/check/__init__.py`
- `src/hscaffold/module/rule/efficiency/check/check.py`

**Done when:** `uv run pytest tests/module/rule/efficiency/report tests/module/rule/efficiency/check -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/rule/efficiency` prints nothing.

**Brief:**

Write `EfficiencyReportFile` and `EfficiencyReportCheck`, exactly as the interface pins them, so that the tests of K05 (tests/module/rule/efficiency/report/ and check/) pass. The check fails on, and names the section and the line of:
- a missing or out-of-order section;
- no status callout;
- no Mermaid chart;
- a lever with an ID of another phase or without a priority;
- a placeholder;
- a figure not found in the collected facts.
The same text gives the same findings on every operating system.

The specifications are:
- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md), Format and validation;
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): step 5, error flows 5a and 5b, acceptance criteria 3, 4 and 6;
- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);
- TICKET.md acceptance criteria 3 and 4.

Reuse `RulesFlow` (src/hscaffold/module/rule/flow.py) and `DocumentHeading`, and print through the console as `RuleBudget` does. Compile the patterns once, as ClassVars. Follow AGENT.md: logging, docstrings, banners, and no report text logged, only counts, sections and lines.
Run `uv run ruff format` on the files you edit.

Interface (the tests and the code meet on it): Models used:
- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase: phase: str, tickets: List[TicketFacts], host_available: bool.
- TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket: ticket, done, calls: int, agent_time_s: Optional[int], tokens: Optional[Dict[str, Dict[str, int]]], events: List[str], pull_request_open_s: Optional[int].
- EfficiencyFinding of hscaffold.model.module.rule.efficiency.finding.finding: section: Optional[EfficiencySection], line: int, subject: str, message: str.
- EfficiencySection and LeverPriority of hscaffold.model.module.rule.efficiency.enums.
Errors come from hscaffold.module.rule.efficiency.exception: SEEfficiencyReportMissingError, SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError. PhaseFactsReader comes from hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts).

Module hscaffold.module.rule.efficiency.report.report: class EfficiencyReportFile (no base class).
ClassVars:
- DIR_DEFAULT: ClassVar[str] = ".harness/efficiency"
- FILE_NAME: ClassVar[str] = "EFFICIENCY-{phase}.md"
- HEADINGS: ClassVar[Dict[EfficiencySection, str]] = {AT_A_GLANCE: "At a glance", TIME: "Time", TOKENS: "Tokens", REWORK: "Rework", GAPS: "Gaps", PERSON_LOAD: "Person load", LEVERS: "Levers", SOURCES: "Sources"}, in E-F7-03 order.
def __init__(self, root: Path, folder: Optional[str] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None. Attributes: root, folder (the folder, or DIR_DEFAULT when None), text_file and logger.
Public methods:
- def path(self, phase: str) -> Path: root joined with the parts of folder split on "/", then FILE_NAME.format(phase=phase).
- def exists(self, phase: str) -> bool
- def read(self, phase: str) -> str: raises SEEfficiencyReportMissingError when the file is absent.
- def write(self, phase: str, text: str) -> Path: creates the parent folders and writes UTF-8 with LF line ends.
- def remove(self, phase: str) -> None: does nothing when absent.

Module hscaffold.module.rule.efficiency.check.check: class EfficiencyReportCheck(RulesFlow), with RulesFlow from hscaffold.module.rule.flow (attributes root, console, logger).
ClassVars:
- LEVER_ID: ClassVar[str] = r"^LV-P(\d+)-(\d{2})$"
- PLACEHOLDERS: ClassVar[Tuple[str, ...]] = ("TODO", "TBD", "FIXME", "{{", "}}")
- NOT_KNOWN: ClassVar[str] = "not known"
- MERMAID: ClassVar[str] = "&#96;&#96;&#96;mermaid"
def __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, logger: Optional[Logger] = None) -> None
Public methods:
- def figures(self, facts: PhaseFacts) -> Set[str]: the decimal text, with no separator, of:
  - the number of tickets and the number of done tickets;
  - each ticket's calls, and their sum;
  - each ticket's len(events), and their sum;
  - each known agent_time_s with its s // 60 and s // 3600, and the same three for the sum of the known ones;
  - each token count (ticket -> agent -> model), each ticket's total, the phase totals per model, per agent and overall, over the tickets whose tokens are known;
  - each known pull_request_open_s and its s // 60.
- def findings(self, text: str, facts: PhaseFacts) -> List[EfficiencyFinding]: lines are 1-based and CRLF is read as LF. Findings are sorted by (line, subject). The rules:
  (a) A heading is a line starting "## " whose words equal "## " + a HEADINGS value (DocumentHeading().same of hscaffold.module.document.heading.heading, so an icon is allowed). Each missing heading gives EfficiencyFinding(section=&lt;it>, line=0, subject=&lt;heading text>). A present heading that comes after a heading later in HEADINGS order gives a finding at its line, with its section and the heading text as subject.
  (b) No line starting with ">" before the first "## " line gives a finding(section=None, line=0, subject="status").
  (c) No line starting with MERMAID gives a finding(section=None, line=0, subject="mermaid").
  (d) In the Levers section, every table row (a line starting with "|") except the table's first row (its header) and separator rows (made only of |, -, : and spaces) must:
    - have a first cell that, stripped, matches LEVER_ID with the number of facts.phase, else finding(LEVERS, line, subject=&lt;that cell>);
    - have a last cell that, stripped, is a LeverPriority value, else finding(LEVERS, line, subject=&lt;the first cell>).
    No such row at all gives finding(LEVERS, 0, subject="levers").
  (e) Each line holding a PLACEHOLDERS string gives finding(&lt;section of the line or None>, line, subject=&lt;the placeholder>).
  (f) Each line, Mermaid blocks included, is scanned for figures after removing, in this order: inline code spans `...`, Markdown link targets ](...), dates \d{4}-\d{2}-\d{2}, times \d{1,2}:\d{2}(:\d{2})?, hyphenated IDs \b[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+\b, and IDs \b[A-Z]+\d+(?:\.\d+)?\b. Then each match of \d+(?:,\d{3})*(?:\.\d+)? whose text with commas removed is not in figures(facts) gives finding(&lt;section of the line or None>, line, subject=&lt;the number as written>).
  The section of a line is the last heading at or above it, or None before the first one.
- async def check(self, phase: str) -> ExitCode: reads facts = await reader.read(phase) and text = report.read(facts.phase).
  - With findings, prints one line per finding through self.console, in the way the other rules flows print (see hscaffold.module.rule.budget.budget.RuleBudget): "&lt;heading text, or Report> line &lt;n>: &lt;message>", the message naming the subject. Returns ExitCode.FAILURE.
  - Otherwise prints "The efficiency report of &lt;phase> is valid." and returns ExitCode.SUCCESS.
  Raises SEEfficiencyReportMissingError, SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.

### <a id="k18"></a>K18: Report writing by the efficiency analyst, and its template

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K06](#k06), [K17](#k17) | [K21](#k21), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/efficiency/writing/__init__.py`
- `src/hscaffold/module/rule/efficiency/writing/writing.py`
- `src/hscaffold/conf/templates/rule/efficiency-report.md`

**Done when:** `uv run pytest tests/module/rule/efficiency/writing -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/rule/efficiency` prints nothing.

**Brief:**

Write `EfficiencyReportWriting` and the report template `src/hscaffold/conf/templates/rule/efficiency-report.md`, exactly as the interface pins them, so that the tests of K06 (tests/module/rule/efficiency/writing/) pass. The flow:
1. reads the facts of a done phase and the previous phase's report;
2. has the efficiency analyst agent write the report from the template;
3. saves the report, then checks it;
4. keeps the report only when the check passes.
It never invents a figure.

The specifications are:
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): steps 3 to 5, flow 3a, postconditions, AI involvement (strongest tier, BR-F5-10);
- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md);
- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);
- TICKET.md acceptance criterion 3.

Run the agent the way `TaskWorker._agent` (src/hscaffold/module/ticket/run/worker/worker.py) does, with `AgentKind.EFFICIENCY_ANALYST`. Choose the default adapter as `TicketGroupPlanning` (src/hscaffold/module/ticket/group/planning/planning.py) does. Read the template the way the other templates of `conf/templates/` are read: find their reader by searching for `templates/ticket/planner.md`. The template is Markdown, which may live only in `conf/templates/<owner>/` (D38); its file name is kebab-case.

Follow AGENT.md: logging, with no prompt, answer or report text logged; `ERROR` logged before each raise; Google docstrings.
Run `uv run ruff format` on the Python files you edit.

Interface (the tests and the code meet on it): Uses:
- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase, and TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (done: bool).
- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts).
- EfficiencyReportFile of hscaffold.module.rule.efficiency.report.report: HEADINGS: Dict[EfficiencySection, str]; path, exists, read, write(phase, text) -> Path and remove(phase).
- EfficiencyReportCheck of hscaffold.module.rule.efficiency.check.check (findings(text, facts) -> List[EfficiencyFinding]).
- SEEfficiencyPhaseNotDoneError and SEEfficiencyAnalystFailedError of hscaffold.module.rule.efficiency.exception.
- AiToolAdapter of hscaffold.extension.adapter.ai.tool.
- AgentRunFactory of hscaffold.engine.orchestrator.run.agent.factory.factory, AgentRunRequestBuilder of hscaffold.engine.orchestrator.run.agent.request (build(task_id, kind, prompt, worktree, timeout_s)), and SEAgentRunError of hscaffold.engine.orchestrator.run.agent.exception.
- AgentKind.EFFICIENCY_ANALYST and AgentStatus of hscaffold.model.extension.adapter.ai.run.enums.

Template file: src/hscaffold/conf/templates/rule/efficiency-report.md. It is Markdown holding:
- the title line "# Efficiency report of {phase}";
- a status callout line starting with "> ";
- the eight "## " headings of EfficiencyReportFile.HEADINGS in order, each followed by one line saying what goes there;
- under Levers, the table header "| Lever | Evidence | Expected gain | Cost | Rule or file | Priority |" and its separator row.
It holds no "{{", "}}", TODO, TBD or FIXME, and no figure.

Module hscaffold.module.rule.efficiency.writing.writing: class EfficiencyReportWriting(RulesFlow), with RulesFlow from hscaffold.module.rule.flow.
ClassVars:
- TIMEOUT_S: ClassVar[int] = 3600
- TASK_ID: ClassVar[str] = "efficiency"
- TEMPLATE: ClassVar[str] = "rule/efficiency-report.md", relative to hscaffold/conf/templates/ and read the way the other conf templates are read.
def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, checker: Optional[EfficiencyReportCheck] = None, logger: Optional[Logger] = None) -> None. The default adapter is the project's AI tool, chosen as TicketGroupPlanning of hscaffold.module.ticket.group.planning.planning chooses it.
Public methods:
- def template(self) -> str: the template text, with "{phase}" left in it.
- def prompt(self, facts: PhaseFacts, previous: Optional[str], template: str) -> str. It holds:
  - the template with {phase} replaced by facts.phase;
  - the facts as facts.model_dump_json(indent=2);
  - the previous report's text, only when previous is not None;
  - the instruction to write only figures found in the facts and "not known" for the rest, and to give each lever an ID LV-&lt;phase>-&lt;nn> and a priority among the LeverPriority values.
- async def write(self, phase: str) -> ExitCode:
  1. facts = await reader.read(phase). A ticket with done False raises SEEfficiencyPhaseNotDoneError before any agent runs.
  2. previous = report.read("P&lt;n-1>") when that report exists, else None.
  3. Runs one agent: AgentRunFactory(adapter, AgentRunRequestBuilder().build(TASK_ID, AgentKind.EFFICIENCY_ANALYST, prompt, str(root), TIMEOUT_S)).create(), then await execute().
  4. An SEAgentRunError, no result, a status other than AgentStatus.DONE, or an empty result.output.text raises SEEfficiencyAnalystFailedError (chained from the error when there is one), and nothing is written.
  5. Otherwise writes the text with report.write(facts.phase, text), then runs checker.findings(text, facts). With findings, prints each one, removes the report and returns ExitCode.FAILURE. Without, prints the report's path and returns ExitCode.SUCCESS.

### <a id="k21"></a>K21: Phase-end step: draw the graphs, then write the report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K10](#k10), [K18](#k18), [K20](#k20) | [K22](#k22), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/phase/end/__init__.py`
- `src/hscaffold/module/ticket/phase/end/end.py`

**Done when:** `uv run pytest tests/module/ticket/phase -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/phase` prints nothing.

**Brief:**

Write `PhaseEnd`, exactly as the interface pins it, so that the tests of K10 (tests/module/ticket/phase/end/) pass. For a done phase it draws every code graph once, in a change of its own, then has the efficiency report written. A phase that is not done is refused before anything is drawn. The specifications are:
- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md): at the same moment as the efficiency report, and apart from it;
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): trigger, preconditions and postconditions;
- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md);
- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);
- TICKET.md acceptance criterion 6.

Subclass `TicketFlow` (src/hscaffold/module/ticket/flow.py), and read the development branch from the git section of the `HarnessConfig` that `harness()` returns (find its field in src/hscaffold/model/core/config/git/config.py, and do not change that file). Build the runnable only through `PhaseGraphDrawingFactory`. Follow AGENT.md: logging, Google docstrings, banners.
Run `uv run ruff format` on the files you edit.

Interface (the tests and the code meet on it): Uses:
- TicketFlow of hscaffold.module.ticket.flow: root, console, harness() -> HarnessConfig, folder(ticket_id) -> Path.
- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts, whose tickets each have done: bool).
- EfficiencyReportWriting of hscaffold.module.rule.efficiency.writing.writing (async write(phase: str) -> ExitCode).
- PhaseGraphDrawingFactory of hscaffold.module.ticket.phase.drawing.factory.factory (PhaseGraphDrawingFactory(root, phase, development_branch, command).create() -> PhaseGraphDrawing, whose execute() draws and commits, with attributes folders: List[str], changed: bool, commit: Optional[str]; BRANCH = "feature/code-graphs-{phase}" with the phase lowercased).
- SETicketPhaseNotDone, SETicketPhaseGraphFailed and SETicketPhasePublishFailed of hscaffold.module.ticket.phase.exception.

Module hscaffold.module.ticket.phase.end.end: class PhaseEnd(TicketFlow).
ClassVars:
- DRAWN_LINE: ClassVar[str] = "Drew the code graphs of {count} folders on {branch}, commit {commit}."
- UNCHANGED_LINE: ClassVar[str] = "The code graphs of {phase} are up to date: nothing to commit."
def __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, writing: Optional[EfficiencyReportWriting] = None, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None. command is the draw command handed to the factory, PhaseGraphDrawing.DRAW_COMMAND when None.
Public methods:
- async def end_phase(self, phase: str) -> ExitCode:
  1. facts = await reader.read(phase). A ticket with done False raises SETicketPhaseNotDone, and nothing is drawn or written.
  2. config = self.harness(). drawing = PhaseGraphDrawingFactory(root, facts.phase, &lt;the development branch of config's git section>, command).create(), then await drawing.execute().
  3. Prints DRAWN_LINE when drawing.changed, else UNCHANGED_LINE.
  4. Returns await writing.write(facts.phase).
  SETicketPhaseGraphFailed and SETicketPhasePublishFailed propagate before the writing runs.

### <a id="k22"></a>K22: Efficiency collection flow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 8 | [K07](#k07), [K21](#k21) | [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/efficiency/collect/__init__.py`
- `src/hscaffold/module/rule/efficiency/collect/collect.py`

**Done when:** `uv run pytest tests/module/rule/efficiency -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/rule/efficiency` prints nothing.

**Brief:**

Write `EfficiencyCollection`, exactly as the interface pins it, so that the tests of K07 (tests/module/rule/efficiency/collect/) pass. It is the flow behind `hscaffold rule efficiency collect --phase <P> [--json]`:
- it prints the collected facts as deterministic plain lines, or as JSON with `as_json`, writing nothing;
- without `as_json`, it then runs the phase-end step.
A future command class only has to call `collect(phase, as_json)`.

The specifications are:
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): trigger, step 1, flow 2a, acceptance criteria 1 and 2;
- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criterion 5;
- NFR-PERF-08 of docs/specs/05-non-functional/performance.md (Proposed: under 5 minutes for 30 tickets);
- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);
- TICKET.md acceptance criterion 7.

Subclass `RulesFlow` (src/hscaffold/module/rule/flow.py) and print through the console as `RuleBudget` does. Follow AGENT.md: logging, with counts and the phase only; Google docstrings; banners, with async methods after sync ones.
Run `uv run ruff format` on the files you edit.

Interface (the tests and the code meet on it): Uses:
- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase (phase, tickets, host_available), and TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (ticket, done, calls, agent_time_s, tokens, events, pull_request_open_s).
- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts, and phase(text) -> str).
- PhaseEnd of hscaffold.module.ticket.phase.end.end (async end_phase(self, phase: str) -> ExitCode).
- SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError of hscaffold.module.rule.efficiency.exception.

Module hscaffold.module.rule.efficiency.collect.collect: class EfficiencyCollection(RulesFlow), with RulesFlow from hscaffold.module.rule.flow.
ClassVars:
- NOT_KNOWN: ClassVar[str] = "not known"
- PHASE_LINE: ClassVar[str] = "Phase {phase}: {count} tickets, {done} done."
- TICKET_LINE: ClassVar[str] = "{ticket}: {calls} calls, agent time {time} s, tokens {tokens}, {events} events, pull request {pull} s."
- HOST_LINE: ClassVar[str] = "Pull-request figures: not known, no Git host adapter."
def __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, phase_end: Optional[PhaseEnd] = None, logger: Optional[Logger] = None) -> None
Public methods:
- def lines(self, facts: PhaseFacts) -> List[str]: deterministic. PHASE_LINE first, then one TICKET_LINE per ticket in facts order, then HOST_LINE when facts.host_available is False.
  - tokens is the sum of every count of the ticket's tokens.
  - events is len(events).
  - time, tokens and pull are NOT_KNOWN when None.
- def document(self, facts: PhaseFacts) -> str: facts.model_dump_json(indent=2).
- async def collect(self, phase: str, as_json: bool) -> ExitCode: facts = await reader.read(phase).
  - With as_json, prints document(facts) only, writes nothing, runs no phase end, and returns ExitCode.SUCCESS.
  - Otherwise prints each of lines(facts), then returns await phase_end.end_phase(facts.phase).
  Raises SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.
Printing goes through self.console, in the way the other rules flows print.

### <a id="k25"></a>K25: READMEs of the ticket module and its models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K13](#k13), [K15](#k15), [K19](#k19), [K20](#k20), [K21](#k21), [K23](#k23), [K24](#k24) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/model/module/ticket/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` print nothing.

**Brief:**

Update `src/hscaffold/module/ticket/README.md` and `src/hscaffold/model/module/ticket/README.md` for what this ticket adds (TKT-29, in the shape of the `readme` skill, `.claude/skills/readme/`):
- `timing/`: `TicketTimings`, the Timings section of PROGRESS.md, one row per agent call, calls counted once, `not known` never an estimate;
- `phase/`: `CodeGraphPath`; `PhaseGraphDrawing` and its factory, which draw every README folder's code graph once in a worktree beside the checkout and commit only `.graphify` paths on `feature/code-graphs-<phase>`; `PhaseEnd`, which draws then writes the efficiency report;
- the `TaskWorker` call recording;
- the integration's refusal of code graphs;
- in the models README, `AgentCall`.

Explain how they work in prose and update each Mermaid diagram. The specifications are:
- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md);
- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md);
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);
- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md).

Do not draw, change or reference a new `.graphify/` graph: graphs are drawn only when a phase ends (D57, TKT-29). Do not touch the container READMEs (`src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`). Write in British English with no em dash.

### <a id="k26"></a>K26: READMEs of the rules module, its models and conf

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 9 | [K14](#k14), [K16](#k16), [K17](#k17), [K18](#k18), [K22](#k22) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/model/module/rule/README.md`
- `src/hscaffold/conf/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.

**Brief:**

Update `src/hscaffold/module/rule/README.md`, `src/hscaffold/model/module/rule/README.md` and `src/hscaffold/conf/README.md` for what this ticket adds (TKT-29, in the shape of the `readme` skill, `.claude/skills/readme/`):
- `efficiency/`: `PhaseFactsReader`, which collects facts deterministically from the roadmap, the done check and each PROGRESS.md; `EfficiencyReportFile`, which writes `<dir>/EFFICIENCY-P<n>.md`, with `.harness/efficiency` by default; `EfficiencyReportCheck` and its rules (sections in order, status callout, Mermaid chart, lever IDs and priorities, placeholders, figures found in the facts); `EfficiencyReportWriting` with the efficiency analyst; `EfficiencyCollection`, which prints the facts or JSON and otherwise runs the phase end; the error family;
- in the models README, `TicketFacts`, `PhaseFacts`, `EfficiencyFinding`, `EfficiencySection` and `LeverPriority`;
- in the conf README, the new template `templates/rule/efficiency-report.md`.

Explain how they work in prose and update each Mermaid diagram. Say plainly that the `hscaffold rule efficiency` commands and the `rules.efficiency` keys of harness.yaml are not wired yet, as the assumptions of the plan record. The specifications are:
- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);
- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md);
- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md);
- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md).

Do not draw or change a `.graphify/` graph (D57, TKT-29). Do not touch the container READMEs. Write in British English with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the AgentCall model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/ticket/timing/call/test_call.py"
    ],
    "brief": "Write the tests of the AgentCall model: one agent call of a ticket run, with its start, end and tokens per model, `None` meaning not known. Specification: REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criteria 1 to 3: start and end in UTC, tokens per model, `not known` never replaced by an estimate. Also UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md). Layout: docs/specs/03-technical/repository-layout.md.\n\nWrite one `TestAgentCall` class with the six model tests of AGENT.md: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Use the kebab-case keys (`call-id`). Add tests for these cases:\n- an ISO 8601 time with an offset is converted to UTC;\n- a naive datetime is refused;\n- `ended` earlier than `started` raises `SEAgentCallEndedBeforeStarted`;\n- `bool` and negative token counts are refused;\n- an empty tokens dict stays `{}`;\n- `duration_s` is the difference in seconds.\n\nAssert each specific exception with `pytest.raises`, imported from the `exception` package. Follow AGENT.md, Tests: no `__init__.py`, sentence names, parametrize the bad values, no `unittest.mock`.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.ticket.timing.call.call: class AgentCall(BaseModel).\nmodel_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True): keys are kebab-case (call-id).\nFields, each with Field(description=...) and a @field_validator(mode=\"before\") named validate_<field> that raises its own exception:\n- call_id: str, required. A stripped non-empty string, else SEAgentCallInvalidCallId.\n- task: str, required. A stripped non-empty string, else SEAgentCallInvalidTask.\n- agent: str, required. A stripped non-empty string with no whitespace inside (an agent kind value such as \"implementer\"), else SEAgentCallInvalidAgent.\n- started: datetime, required. A timezone-aware datetime or a timezone-aware ISO 8601 string, converted to UTC, else SEAgentCallInvalidStarted.\n- ended: datetime, required. Same rule, else SEAgentCallInvalidEnded.\n- tokens: Optional[Dict[str, int]] = None. None means not known. Otherwise a dict of stripped non-empty model names to int >= 0, bool refused, else SEAgentCallInvalidTokens. An empty dict stays {}.\n@model_validator(mode=\"after\") validate_times: ended earlier than started raises SEAgentCallEndedBeforeStarted.\n@property duration_s -> float: (ended - started).total_seconds().\nExceptions: package hscaffold.model.module.ticket.timing.call.exception re-exports, in a sorted __all__, the classes of agent_call_exceptions.py:\n- SEInvalidAgentCallException(SEInvalidModelException), with SEInvalidModelException from hscaffold.core.exception;\n- SEAgentCallEndedBeforeStarted, SEAgentCallInvalidAgent, SEAgentCallInvalidCallId, SEAgentCallInvalidEnded, SEAgentCallInvalidStarted, SEAgentCallInvalidTask and SEAgentCallInvalidTokens, all subclasses of SEInvalidAgentCallException.\nEach is raised as Exc(cause: str, action: str), like the other model exceptions.",
    "done_when": "`uv run ruff check tests/model/module/ticket/timing/call/test_call.py` passes, and `uv run pytest tests/model/module/ticket/timing/call -n 2` fails only because `hscaffold.model.module.ticket.timing.call` is not written yet.",
    "interface": "Module hscaffold.model.module.ticket.timing.call.call: class AgentCall(BaseModel).\nmodel_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True): keys are kebab-case (call-id).\nFields, each with Field(description=...) and a @field_validator(mode=\"before\") named validate_<field> that raises its own exception:\n- call_id: str, required. A stripped non-empty string, else SEAgentCallInvalidCallId.\n- task: str, required. A stripped non-empty string, else SEAgentCallInvalidTask.\n- agent: str, required. A stripped non-empty string with no whitespace inside (an agent kind value such as \"implementer\"), else SEAgentCallInvalidAgent.\n- started: datetime, required. A timezone-aware datetime or a timezone-aware ISO 8601 string, converted to UTC, else SEAgentCallInvalidStarted.\n- ended: datetime, required. Same rule, else SEAgentCallInvalidEnded.\n- tokens: Optional[Dict[str, int]] = None. None means not known. Otherwise a dict of stripped non-empty model names to int >= 0, bool refused, else SEAgentCallInvalidTokens. An empty dict stays {}.\n@model_validator(mode=\"after\") validate_times: ended earlier than started raises SEAgentCallEndedBeforeStarted.\n@property duration_s -> float: (ended - started).total_seconds().\nExceptions: package hscaffold.model.module.ticket.timing.call.exception re-exports, in a sorted __all__, the classes of agent_call_exceptions.py:\n- SEInvalidAgentCallException(SEInvalidModelException), with SEInvalidModelException from hscaffold.core.exception;\n- SEAgentCallEndedBeforeStarted, SEAgentCallInvalidAgent, SEAgentCallInvalidCallId, SEAgentCallInvalidEnded, SEAgentCallInvalidStarted, SEAgentCallInvalidTask and SEAgentCallInvalidTokens, all subclasses of SEInvalidAgentCallException.\nEach is raised as Exc(cause: str, action: str), like the other model exceptions.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the efficiency report models and enums",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/rule/efficiency/test_enums.py",
      "tests/model/module/rule/efficiency/ticket/test_ticket.py",
      "tests/model/module/rule/efficiency/phase/test_phase.py",
      "tests/model/module/rule/efficiency/finding/test_finding.py"
    ],
    "brief": "Write the tests of the efficiency report's models and enums. The specifications are:\n- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md): the sections in order (at-a-glance, time, tokens, rework, gaps, person-load, levers, sources), and lever priorities that are before the next phase, during it, or when convenient;\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): a ticket with no timings is `not known`, pull-request figures are `not known` without a Git host, and a finding names the section and the line;\n- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md).\n\nWrite these four files:\n- `test_enums.py`: one `TestEnums` class. Check the members, the values and the declaration order of `EfficiencySection` (the report order), and the values of `LeverPriority`.\n- `test_ticket.py`: `TestTicketFacts`.\n- `test_phase.py`: `TestPhaseFacts`. Include a duplicate ticket raising `SEPhaseFactsDuplicateTicket`.\n- `test_finding.py`: `TestEfficiencyFinding`.\n\nEach model class gets the six model tests of AGENT.md, plus the specific bad values: `bool` for an int, negative ints, a bad ticket id, a bad phase id, an unknown section. Assert each specific exception, imported from its `exception` package. Follow AGENT.md, Tests: no `__init__.py`, no mocks.\n\nInterface (the tests and the code meet on it): Enums, module hscaffold.model.module.rule.efficiency.enums (classes sorted by name, each @unique):\n- EfficiencySection(StrEnum), members declared in report order: AT_A_GLANCE=\"at-a-glance\", TIME=\"time\", TOKENS=\"tokens\", REWORK=\"rework\", GAPS=\"gaps\", PERSON_LOAD=\"person-load\", LEVERS=\"levers\", SOURCES=\"sources\".\n- LeverPriority(StrEnum): BEFORE_NEXT_PHASE=\"before-next-phase\", DURING_PHASE=\"during-phase\", WHEN_CONVENIENT=\"when-convenient\".\n\nEvery model below uses model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True). Each field has Field(description=...) and a mode=\"before\" validator validate_<field> that raises its own exception.\n\nModule hscaffold.model.module.rule.efficiency.ticket.ticket: class TicketFacts(BaseModel).\n- ticket: str, required. Matches ^T\\d+\\.\\d{2}$ after strip, else SETicketFactsInvalidTicket.\n- done: bool, required. A real bool, else SETicketFactsInvalidDone.\n- calls: int = 0. None gives 0. An int >= 0 with bool refused, else SETicketFactsInvalidCalls.\n- agent_time_s: Optional[int] = None. Whole seconds, None meaning not known. An int >= 0 with bool refused, else SETicketFactsInvalidAgentTimeS.\n- tokens: Optional[Dict[str, Dict[str, int]]] = None. Agent kind -> model -> tokens, None meaning not known. Non-empty stripped keys and ints >= 0 with bool refused, else SETicketFactsInvalidTokens.\n- events: List[str] = []. The event texts of the ticket's PROGRESS.md. None gives []. Each a non-empty string, else SETicketFactsInvalidEvents.\n- pull_request_open_s: Optional[int] = None. An int >= 0 with bool refused, else SETicketFactsInvalidPullRequestOpenS.\nPackage hscaffold.model.module.rule.efficiency.ticket.exception re-exports, in a sorted __all__, the classes of ticket_facts_exceptions.py: SEInvalidTicketFactsException(SEInvalidModelException), SETicketFactsInvalidAgentTimeS, SETicketFactsInvalidCalls, SETicketFactsInvalidDone, SETicketFactsInvalidEvents, SETicketFactsInvalidPullRequestOpenS, SETicketFactsInvalidTicket and SETicketFactsInvalidTokens.\n\nModule hscaffold.model.module.rule.efficiency.phase.phase: class PhaseFacts(BaseModel).\n- phase: str, required. Matches ^P\\d+$ after strip, else SEPhaseFactsInvalidPhase.\n- tickets: List[TicketFacts], required. A list of TicketFacts or mappings, else SEPhaseFactsInvalidTickets. Two entries with the same ticket raise SEPhaseFactsDuplicateTicket.\n- host_available: bool = False. None gives False. A real bool, else SEPhaseFactsInvalidHostAvailable.\nPackage hscaffold.model.module.rule.efficiency.phase.exception re-exports the classes of phase_facts_exceptions.py: SEInvalidPhaseFactsException(SEInvalidModelException), SEPhaseFactsDuplicateTicket, SEPhaseFactsInvalidHostAvailable, SEPhaseFactsInvalidPhase and SEPhaseFactsInvalidTickets.\n\nModule hscaffold.model.module.rule.efficiency.finding.finding: class EfficiencyFinding(BaseModel).\n- section: Optional[EfficiencySection] = None, None meaning the report as a whole. An enum member or its value, else SEEfficiencyFindingInvalidSection.\n- line: int = 0. The 1-based line, 0 meaning no line. None gives 0. An int >= 0 with bool refused, else SEEfficiencyFindingInvalidLine.\n- subject: str, required. The figure, lever, heading or placeholder named. Stripped and non-empty, else SEEfficiencyFindingInvalidSubject.\n- message: str, required. Stripped and non-empty, else SEEfficiencyFindingInvalidMessage.\nPackage hscaffold.model.module.rule.efficiency.finding.exception re-exports the classes of efficiency_finding_exceptions.py: SEInvalidEfficiencyFindingException(SEInvalidModelException), SEEfficiencyFindingInvalidLine, SEEfficiencyFindingInvalidMessage, SEEfficiencyFindingInvalidSection and SEEfficiencyFindingInvalidSubject.\n\nSEInvalidModelException comes from hscaffold.core.exception. Every exception is raised as Exc(cause: str, action: str).",
    "done_when": "`uv run ruff check tests/model/module/rule/efficiency` passes, and `uv run pytest tests/model/module/rule/efficiency -n 2` fails only because `hscaffold.model.module.rule.efficiency` is not written yet.",
    "interface": "Enums, module hscaffold.model.module.rule.efficiency.enums (classes sorted by name, each @unique):\n- EfficiencySection(StrEnum), members declared in report order: AT_A_GLANCE=\"at-a-glance\", TIME=\"time\", TOKENS=\"tokens\", REWORK=\"rework\", GAPS=\"gaps\", PERSON_LOAD=\"person-load\", LEVERS=\"levers\", SOURCES=\"sources\".\n- LeverPriority(StrEnum): BEFORE_NEXT_PHASE=\"before-next-phase\", DURING_PHASE=\"during-phase\", WHEN_CONVENIENT=\"when-convenient\".\n\nEvery model below uses model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True). Each field has Field(description=...) and a mode=\"before\" validator validate_<field> that raises its own exception.\n\nModule hscaffold.model.module.rule.efficiency.ticket.ticket: class TicketFacts(BaseModel).\n- ticket: str, required. Matches ^T\\d+\\.\\d{2}$ after strip, else SETicketFactsInvalidTicket.\n- done: bool, required. A real bool, else SETicketFactsInvalidDone.\n- calls: int = 0. None gives 0. An int >= 0 with bool refused, else SETicketFactsInvalidCalls.\n- agent_time_s: Optional[int] = None. Whole seconds, None meaning not known. An int >= 0 with bool refused, else SETicketFactsInvalidAgentTimeS.\n- tokens: Optional[Dict[str, Dict[str, int]]] = None. Agent kind -> model -> tokens, None meaning not known. Non-empty stripped keys and ints >= 0 with bool refused, else SETicketFactsInvalidTokens.\n- events: List[str] = []. The event texts of the ticket's PROGRESS.md. None gives []. Each a non-empty string, else SETicketFactsInvalidEvents.\n- pull_request_open_s: Optional[int] = None. An int >= 0 with bool refused, else SETicketFactsInvalidPullRequestOpenS.\nPackage hscaffold.model.module.rule.efficiency.ticket.exception re-exports, in a sorted __all__, the classes of ticket_facts_exceptions.py: SEInvalidTicketFactsException(SEInvalidModelException), SETicketFactsInvalidAgentTimeS, SETicketFactsInvalidCalls, SETicketFactsInvalidDone, SETicketFactsInvalidEvents, SETicketFactsInvalidPullRequestOpenS, SETicketFactsInvalidTicket and SETicketFactsInvalidTokens.\n\nModule hscaffold.model.module.rule.efficiency.phase.phase: class PhaseFacts(BaseModel).\n- phase: str, required. Matches ^P\\d+$ after strip, else SEPhaseFactsInvalidPhase.\n- tickets: List[TicketFacts], required. A list of TicketFacts or mappings, else SEPhaseFactsInvalidTickets. Two entries with the same ticket raise SEPhaseFactsDuplicateTicket.\n- host_available: bool = False. None gives False. A real bool, else SEPhaseFactsInvalidHostAvailable.\nPackage hscaffold.model.module.rule.efficiency.phase.exception re-exports the classes of phase_facts_exceptions.py: SEInvalidPhaseFactsException(SEInvalidModelException), SEPhaseFactsDuplicateTicket, SEPhaseFactsInvalidHostAvailable, SEPhaseFactsInvalidPhase and SEPhaseFactsInvalidTickets.\n\nModule hscaffold.model.module.rule.efficiency.finding.finding: class EfficiencyFinding(BaseModel).\n- section: Optional[EfficiencySection] = None, None meaning the report as a whole. An enum member or its value, else SEEfficiencyFindingInvalidSection.\n- line: int = 0. The 1-based line, 0 meaning no line. None gives 0. An int >= 0 with bool refused, else SEEfficiencyFindingInvalidLine.\n- subject: str, required. The figure, lever, heading or placeholder named. Stripped and non-empty, else SEEfficiencyFindingInvalidSubject.\n- message: str, required. Stripped and non-empty, else SEEfficiencyFindingInvalidMessage.\nPackage hscaffold.model.module.rule.efficiency.finding.exception re-exports the classes of efficiency_finding_exceptions.py: SEInvalidEfficiencyFindingException(SEInvalidModelException), SEEfficiencyFindingInvalidLine, SEEfficiencyFindingInvalidMessage, SEEfficiencyFindingInvalidSection and SEEfficiencyFindingInvalidSubject.\n\nSEInvalidModelException comes from hscaffold.core.exception. Every exception is raised as Exc(cause: str, action: str).",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the ticket timings in PROGRESS.md",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/timing/test_timing.py",
      "tests/module/ticket/timing/exception/test_ticket_timing_errors.py"
    ],
    "brief": "Write the tests of `TicketTimings`, which keeps each agent call of a ticket's runs as one row of a Timings section of `PROGRESS.md`, with a totals table per agent. The specifications are:\n- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criteria 1 to 5: start, end and duration in UTC; tokens stored per model; one call counted once; `not known` never an estimate; a resumed run keeps the tokens of the run before; PROGRESS.md holds the timings as a table;\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);\n- TICKET.md acceptance criteria 1 and 2.\n\nIn `test_timing.py`, one `TestTicketTimings` class. Work on a `tmp_path` ticket folder and build real `AgentCall` objects with whole-second times. Cover:\n- recording calls and reading them back gives the recorded values;\n- recording the same `call_id` twice returns False, leaves the file byte for byte unchanged, and the totals count the call once;\n- a call with `tokens=None` shows `not known`, and its agent's total is None, never a partial sum;\n- the row and totals formats are exactly the pinned ones;\n- another `TicketTimings` on the same folder (a resumed run) keeps the earlier rows when it records a new call;\n- the other text of an existing PROGRESS.md (its Assumptions and Events sections, written with `TicketProgressFile` of `hscaffold.module.ticket.progress.progress`) is kept;\n- a section heading written with an icon is still found;\n- a malformed row raises `SETicketTimingUnreadable`;\n- `durations` sums whole seconds.\n\nIn `test_ticket_timing_errors.py`, `TestTicketTimingErrors`: the hierarchy and `EXIT_CODE`.\n\nFollow AGENT.md, Tests: no async tests, no mocks.\n\nInterface (the tests and the code meet on it): Uses AgentCall of hscaffold.model.module.ticket.timing.call.call. Its fields are call_id: str, task: str, agent: str, started: datetime (UTC), ended: datetime (UTC) and tokens: Optional[Dict[str, int]] (None meaning not known), with the property duration_s -> float.\n\nModule hscaffold.module.ticket.timing.timing: class TicketTimings (no base class).\nClassVars:\n- FILE_NAME: ClassVar[str] = \"PROGRESS.md\"\n- HEADING: ClassVar[str] = \"## Timings\"\n- NOT_KNOWN: ClassVar[str] = \"not known\"\n- MOMENT_FORMAT: ClassVar[str] = \"%Y-%m-%dT%H:%M:%SZ\"\n- CALLS_HEADER: ClassVar[str] = \"| Call | Task | Agent | Started | Ended | Duration (s) | Tokens |\"\n- TOTALS_HEADER: ClassVar[str] = \"| Agent | Calls | Duration (s) | Tokens |\"\ndef __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None, with TextFile from hscaffold.core.file.text.text. Attributes: folder, path (folder / FILE_NAME), text_file and logger.\nPublic methods:\n- def calls(self) -> List[AgentCall]: the calls of the section, in file order. [] when the file or the section is absent. The section runs from the line whose words equal HEADING (compared with DocumentHeading().same of hscaffold.module.document.heading.heading, so an icon is allowed) to the next line starting with \"## \". Raises SETicketTimingUnreadable when a row of the calls table cannot be read back into an AgentCall.\n- def totals(self, calls: Sequence[AgentCall]) -> Dict[str, Optional[Dict[str, int]]]: agent -> model -> summed tokens, with agents in sorted order. An agent is None (not known) as soon as one of its calls has tokens None.\n- def durations(self, calls: Sequence[AgentCall]) -> Dict[str, int]: agent -> sum of int(call.duration_s), with agents in sorted order.\n- def section(self, calls: Sequence[AgentCall]) -> str: the section text, ending with one LF, made of:\n  - HEADING, then a blank line, then CALLS_HEADER, then the separator \"| --- | --- | --- | --- | --- | --- | --- |\";\n  - one row per call, sorted by (started, call_id): \"| <call_id> | <task> | <agent> | <started in MOMENT_FORMAT> | <ended in MOMENT_FORMAT> | <int(duration_s)> | <tokens cell> |\";\n  - a blank line, then TOTALS_HEADER, then the separator \"| --- | --- | --- | --- |\";\n  - one row per agent, sorted: \"| <agent> | <number of calls> | <durations()[agent]> | <tokens cell of totals()[agent]> |\".\n  The tokens cell is NOT_KNOWN for None, \"0\" for {}, and otherwise \"<model>: <count>\" for each model sorted by name, joined by \", \".\n- def record(self, call: AgentCall) -> bool:\n  - When a recorded call has the same call_id, returns False and leaves the file unchanged.\n  - Otherwise stores the call with started and ended truncated to the whole second, and rewrites the section from every recorded call plus this one. When the file is absent, it is first created with TicketProgressFile(folder).create() of hscaffold.module.ticket.progress.progress. The section is replaced in place, or appended at the end after one blank line when absent, and every other line of the file is kept. Returns True.\nExceptions: package hscaffold.module.ticket.timing.exception re-exports, in a sorted __all__, the classes of ticket_timing_errors.py: SETicketTimingError(SETicketError), with SETicketError from hscaffold.module.ticket.exception, and SETicketTimingUnreadable(SETicketTimingError). Each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Exc(cause: str, action: str).",
    "done_when": "`uv run ruff check tests/module/ticket/timing` passes, and `uv run pytest tests/module/ticket/timing -n 2` fails only because `hscaffold.module.ticket.timing` (or `AgentCall`) is not written yet.",
    "interface": "Uses AgentCall of hscaffold.model.module.ticket.timing.call.call. Its fields are call_id: str, task: str, agent: str, started: datetime (UTC), ended: datetime (UTC) and tokens: Optional[Dict[str, int]] (None meaning not known), with the property duration_s -> float.\n\nModule hscaffold.module.ticket.timing.timing: class TicketTimings (no base class).\nClassVars:\n- FILE_NAME: ClassVar[str] = \"PROGRESS.md\"\n- HEADING: ClassVar[str] = \"## Timings\"\n- NOT_KNOWN: ClassVar[str] = \"not known\"\n- MOMENT_FORMAT: ClassVar[str] = \"%Y-%m-%dT%H:%M:%SZ\"\n- CALLS_HEADER: ClassVar[str] = \"| Call | Task | Agent | Started | Ended | Duration (s) | Tokens |\"\n- TOTALS_HEADER: ClassVar[str] = \"| Agent | Calls | Duration (s) | Tokens |\"\ndef __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None, with TextFile from hscaffold.core.file.text.text. Attributes: folder, path (folder / FILE_NAME), text_file and logger.\nPublic methods:\n- def calls(self) -> List[AgentCall]: the calls of the section, in file order. [] when the file or the section is absent. The section runs from the line whose words equal HEADING (compared with DocumentHeading().same of hscaffold.module.document.heading.heading, so an icon is allowed) to the next line starting with \"## \". Raises SETicketTimingUnreadable when a row of the calls table cannot be read back into an AgentCall.\n- def totals(self, calls: Sequence[AgentCall]) -> Dict[str, Optional[Dict[str, int]]]: agent -> model -> summed tokens, with agents in sorted order. An agent is None (not known) as soon as one of its calls has tokens None.\n- def durations(self, calls: Sequence[AgentCall]) -> Dict[str, int]: agent -> sum of int(call.duration_s), with agents in sorted order.\n- def section(self, calls: Sequence[AgentCall]) -> str: the section text, ending with one LF, made of:\n  - HEADING, then a blank line, then CALLS_HEADER, then the separator \"| --- | --- | --- | --- | --- | --- | --- |\";\n  - one row per call, sorted by (started, call_id): \"| <call_id> | <task> | <agent> | <started in MOMENT_FORMAT> | <ended in MOMENT_FORMAT> | <int(duration_s)> | <tokens cell> |\";\n  - a blank line, then TOTALS_HEADER, then the separator \"| --- | --- | --- | --- |\";\n  - one row per agent, sorted: \"| <agent> | <number of calls> | <durations()[agent]> | <tokens cell of totals()[agent]> |\".\n  The tokens cell is NOT_KNOWN for None, \"0\" for {}, and otherwise \"<model>: <count>\" for each model sorted by name, joined by \", \".\n- def record(self, call: AgentCall) -> bool:\n  - When a recorded call has the same call_id, returns False and leaves the file unchanged.\n  - Otherwise stores the call with started and ended truncated to the whole second, and rewrites the section from every recorded call plus this one. When the file is absent, it is first created with TicketProgressFile(folder).create() of hscaffold.module.ticket.progress.progress. The section is replaced in place, or appended at the end after one blank line when absent, and every other line of the file is kept. Returns True.\nExceptions: package hscaffold.module.ticket.timing.exception re-exports, in a sorted __all__, the classes of ticket_timing_errors.py: SETicketTimingError(SETicketError), with SETicketError from hscaffold.module.ticket.exception, and SETicketTimingUnreadable(SETicketTimingError). Each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Exc(cause: str, action: str).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the efficiency errors and the phase facts reader",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/efficiency/exception/test_efficiency_errors.py",
      "tests/module/rule/efficiency/fact/test_fact.py",
      "tests/module/rule/efficiency/fact/helpers.py"
    ],
    "brief": "Write the tests of the efficiency error family and of `PhaseFactsReader`, which collects the facts of a phase deterministically from the repository. The specifications are:\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): main flow step 1; error flow 1a, where a ticket with no timings is listed as `not known`; alternative flow 2a, where pull-request figures are `not known`; acceptance criterion 1, where collecting twice gives identical output;\n- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md);\n- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criterion 5: `hscaffold rule efficiency` reads the timings of PROGRESS.md;\n- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md).\n\nIn `helpers.py`, write functions that build a sample project in `tmp_path`:\n- a roadmap with a phase of a few tickets, in the format `Roadmap` of `hscaffold.module.ticket.opening.roadmap.roadmap` reads (read its tests in tests/module/ticket/opening/ for a fixture to copy);\n- ticket folders whose PROGRESS.md holds Timings rows written with `TicketTimings.record` and events written with `TicketProgressFile.add_event`.\n\nIn `test_fact.py`, one `TestPhaseFactsReader` class. Cover:\n- `phase` accepts ` P5 ` and refuses `5` and `Px` with `SEEfficiencyPhaseInvalidError`;\n- `ticket_ids` lists the phase's tickets in number order, and raises `SEEfficiencyPhaseUnknownError` for a phase with none;\n- `ticket` gives calls, agent time, tokens and events from PROGRESS.md, and `None` for a ticket folder without timings;\n- `read` twice gives equal results;\n- `host_available` is False and `pull_request_open_s` is None.\n\nFor done-ness, pass a `DoneTickets` stand-in built as the existing tests of `hscaffold.module.ticket.start.rule.done.done` build one (read them), never `unittest.mock`. Run coroutines with `asyncio.run`.\n\nIn `test_efficiency_errors.py`, `TestEfficiencyErrors`: each class's base and `EXIT_CODE`.\n\nInterface (the tests and the code meet on it): Errors: package hscaffold.module.rule.efficiency.exception re-exports, in a sorted __all__, the classes of efficiency_errors.py. Each is raised as Exc(cause: str, action: str) and has EXIT_CODE: ClassVar[ExitCode] (hscaffold.core.exception.enums):\n- SEEfficiencyError(SERuleError), with SERuleError from hscaffold.module.rule.exception: ExitCode.FAILURE.\n- SEEfficiencyAnalystFailedError(SEEfficiencyError): ExitCode.FAILURE.\n- SEEfficiencyPhaseInvalidError(SEEfficiencyError): ExitCode.USAGE.\n- SEEfficiencyPhaseNotDoneError(SEEfficiencyError): ExitCode.FAILURE.\n- SEEfficiencyPhaseUnknownError(SEEfficiencyError): ExitCode.USAGE.\n- SEEfficiencyReportMissingError(SEEfficiencyError): ExitCode.FAILURE.\n\nModels used: TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (ticket: str, done: bool, calls: int, agent_time_s: Optional[int], tokens: Optional[Dict[str, Dict[str, int]]], events: List[str], pull_request_open_s: Optional[int]). PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase (phase: str, tickets: List[TicketFacts], host_available: bool). TicketTimings of hscaffold.module.ticket.timing.timing (calls() -> List[AgentCall], totals(calls) -> Dict[str, Optional[Dict[str, int]]], durations(calls) -> Dict[str, int]). TicketProgressFile of hscaffold.module.ticket.progress.progress (events() -> List[str]).\n\nModule hscaffold.module.rule.efficiency.fact.fact: class PhaseFactsReader (no base class).\nClassVars:\n- PHASE_PATTERN: ClassVar[str] = r\"^P\\d+$\"\n- TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\ndef __init__(self, root: Path, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, logger: Optional[Logger] = None) -> None. Roadmap comes from hscaffold.module.ticket.opening.roadmap.roadmap (Roadmap(root), ids() -> List[str]). DoneTickets comes from hscaffold.module.ticket.start.rule.done.done and is used through its existing API to tell whether a ticket is done. Both get default instances when None.\nPublic methods:\n- def phase(self, text: str) -> str: the stripped text when it matches PHASE_PATTERN. Raises SEEfficiencyPhaseInvalidError otherwise.\n- def ticket_ids(self, phase: str) -> List[str]: the roadmap ids T<n>.<nn> whose <n> is the phase's number, sorted by (n, nn). Raises SEEfficiencyPhaseUnknownError when there is none.\n- def ticket(self, ticket_id: str, done: bool) -> TicketFacts: read from <root>/docs/tickets/<ID>/PROGRESS.md.\n  - calls = len(TicketTimings(folder).calls()).\n  - agent_time_s = sum of durations(calls).values(), or None when there is no call.\n  - tokens = totals(calls), or None when there is no call or any agent's total is None.\n  - events = TicketProgressFile(folder).events().\n  - pull_request_open_s = None.\n  A missing folder or file gives calls 0, agent_time_s None, tokens None and events [].\n- async def read(self, phase: str) -> PhaseFacts: the phase checked with phase(), the tickets in ticket_ids order, each done as DoneTickets says, and host_available=False. Two reads of the same repository give equal PhaseFacts. Raises SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.",
    "done_when": "`uv run ruff check tests/module/rule/efficiency/exception tests/module/rule/efficiency/fact` passes, and `uv run pytest tests/module/rule/efficiency/exception tests/module/rule/efficiency/fact -n 2` fails only because the pinned modules are not written yet.",
    "interface": "Errors: package hscaffold.module.rule.efficiency.exception re-exports, in a sorted __all__, the classes of efficiency_errors.py. Each is raised as Exc(cause: str, action: str) and has EXIT_CODE: ClassVar[ExitCode] (hscaffold.core.exception.enums):\n- SEEfficiencyError(SERuleError), with SERuleError from hscaffold.module.rule.exception: ExitCode.FAILURE.\n- SEEfficiencyAnalystFailedError(SEEfficiencyError): ExitCode.FAILURE.\n- SEEfficiencyPhaseInvalidError(SEEfficiencyError): ExitCode.USAGE.\n- SEEfficiencyPhaseNotDoneError(SEEfficiencyError): ExitCode.FAILURE.\n- SEEfficiencyPhaseUnknownError(SEEfficiencyError): ExitCode.USAGE.\n- SEEfficiencyReportMissingError(SEEfficiencyError): ExitCode.FAILURE.\n\nModels used: TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (ticket: str, done: bool, calls: int, agent_time_s: Optional[int], tokens: Optional[Dict[str, Dict[str, int]]], events: List[str], pull_request_open_s: Optional[int]). PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase (phase: str, tickets: List[TicketFacts], host_available: bool). TicketTimings of hscaffold.module.ticket.timing.timing (calls() -> List[AgentCall], totals(calls) -> Dict[str, Optional[Dict[str, int]]], durations(calls) -> Dict[str, int]). TicketProgressFile of hscaffold.module.ticket.progress.progress (events() -> List[str]).\n\nModule hscaffold.module.rule.efficiency.fact.fact: class PhaseFactsReader (no base class).\nClassVars:\n- PHASE_PATTERN: ClassVar[str] = r\"^P\\d+$\"\n- TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\ndef __init__(self, root: Path, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, logger: Optional[Logger] = None) -> None. Roadmap comes from hscaffold.module.ticket.opening.roadmap.roadmap (Roadmap(root), ids() -> List[str]). DoneTickets comes from hscaffold.module.ticket.start.rule.done.done and is used through its existing API to tell whether a ticket is done. Both get default instances when None.\nPublic methods:\n- def phase(self, text: str) -> str: the stripped text when it matches PHASE_PATTERN. Raises SEEfficiencyPhaseInvalidError otherwise.\n- def ticket_ids(self, phase: str) -> List[str]: the roadmap ids T<n>.<nn> whose <n> is the phase's number, sorted by (n, nn). Raises SEEfficiencyPhaseUnknownError when there is none.\n- def ticket(self, ticket_id: str, done: bool) -> TicketFacts: read from <root>/docs/tickets/<ID>/PROGRESS.md.\n  - calls = len(TicketTimings(folder).calls()).\n  - agent_time_s = sum of durations(calls).values(), or None when there is no call.\n  - tokens = totals(calls), or None when there is no call or any agent's total is None.\n  - events = TicketProgressFile(folder).events().\n  - pull_request_open_s = None.\n  A missing folder or file gives calls 0, agent_time_s None, tokens None and events [].\n- async def read(self, phase: str) -> PhaseFacts: the phase checked with phase(), the tickets in ticket_ids order, each done as DoneTickets says, and host_available=False. Two reads of the same repository give equal PhaseFacts. Raises SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the efficiency report file and its check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/efficiency/report/test_report.py",
      "tests/module/rule/efficiency/check/test_check.py",
      "tests/module/rule/efficiency/check/helpers.py"
    ],
    "brief": "Write the tests of `EfficiencyReportFile` (the report's path, reading and writing) and of `EfficiencyReportCheck` (every section in order, a status callout, a Mermaid chart, every lever with an ID of its phase and a priority, no placeholder, every figure found in the collected facts). The specifications are:\n- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md), Format and validation;\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): step 5; error flows 5a and 5b; acceptance criteria 3, 4 and 6;\n- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);\n- TICKET.md acceptance criteria 3 and 4.\n\nIn `helpers.py`, write:\n- a function returning a sample `PhaseFacts` for P3: three done tickets with known figures and one ticket whose figures are None;\n- a function returning a valid report text for it, with the status callout, the eight headings in order, a ```mermaid block, figures taken only from the facts, `not known` for the rest, a Levers table with `LV-P3-01` and `LV-P3-02` and their priorities, and IDs such as T3.01, REQ-T06-07 and dates that must not count as figures.\n\nIn `test_report.py`, `TestEfficiencyReportFile`: `path` for P3 under `DIR_DEFAULT` and under a given folder, write then read, `read` of a missing report raising `SEEfficiencyReportMissingError`, `remove` being safe when absent.\n\nIn `test_check.py`, `TestEfficiencyReportCheck`:\n- the valid report gives no finding;\n- each broken variant gives exactly the expected finding, its section, line and subject included: a missing section, an out-of-order section, no status callout, no mermaid block, a lever with an ID of another phase (LV-P2-01), a lever without a priority, no lever row, a placeholder `TODO`, and a figure not in the facts (`4,321`, named as written);\n- `figures` holds the pinned values;\n- the same text checked twice, and with CRLF line ends, gives the same findings;\n- `check` returns `ExitCode.FAILURE` with findings and `ExitCode.SUCCESS` without them, with a `PhaseFactsReader` stand-in subclass returning the sample facts and the report written in `tmp_path`.\n\nUse `asyncio.run`. No mocks.\n\nInterface (the tests and the code meet on it): Models used:\n- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase: phase: str, tickets: List[TicketFacts], host_available: bool.\n- TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket: ticket, done, calls: int, agent_time_s: Optional[int], tokens: Optional[Dict[str, Dict[str, int]]], events: List[str], pull_request_open_s: Optional[int].\n- EfficiencyFinding of hscaffold.model.module.rule.efficiency.finding.finding: section: Optional[EfficiencySection], line: int, subject: str, message: str.\n- EfficiencySection and LeverPriority of hscaffold.model.module.rule.efficiency.enums.\nErrors come from hscaffold.module.rule.efficiency.exception: SEEfficiencyReportMissingError, SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError. PhaseFactsReader comes from hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts).\n\nModule hscaffold.module.rule.efficiency.report.report: class EfficiencyReportFile (no base class).\nClassVars:\n- DIR_DEFAULT: ClassVar[str] = \".harness/efficiency\"\n- FILE_NAME: ClassVar[str] = \"EFFICIENCY-{phase}.md\"\n- HEADINGS: ClassVar[Dict[EfficiencySection, str]] = {AT_A_GLANCE: \"At a glance\", TIME: \"Time\", TOKENS: \"Tokens\", REWORK: \"Rework\", GAPS: \"Gaps\", PERSON_LOAD: \"Person load\", LEVERS: \"Levers\", SOURCES: \"Sources\"}, in E-F7-03 order.\ndef __init__(self, root: Path, folder: Optional[str] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None. Attributes: root, folder (the folder, or DIR_DEFAULT when None), text_file and logger.\nPublic methods:\n- def path(self, phase: str) -> Path: root joined with the parts of folder split on \"/\", then FILE_NAME.format(phase=phase).\n- def exists(self, phase: str) -> bool\n- def read(self, phase: str) -> str: raises SEEfficiencyReportMissingError when the file is absent.\n- def write(self, phase: str, text: str) -> Path: creates the parent folders and writes UTF-8 with LF line ends.\n- def remove(self, phase: str) -> None: does nothing when absent.\n\nModule hscaffold.module.rule.efficiency.check.check: class EfficiencyReportCheck(RulesFlow), with RulesFlow from hscaffold.module.rule.flow (attributes root, console, logger).\nClassVars:\n- LEVER_ID: ClassVar[str] = r\"^LV-P(\\d+)-(\\d{2})$\"\n- PLACEHOLDERS: ClassVar[Tuple[str, ...]] = (\"TODO\", \"TBD\", \"FIXME\", \"{{\", \"}}\")\n- NOT_KNOWN: ClassVar[str] = \"not known\"\n- MERMAID: ClassVar[str] = \"```mermaid\"\ndef __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, logger: Optional[Logger] = None) -> None\nPublic methods:\n- def figures(self, facts: PhaseFacts) -> Set[str]: the decimal text, with no separator, of:\n  - the number of tickets and the number of done tickets;\n  - each ticket's calls, and their sum;\n  - each ticket's len(events), and their sum;\n  - each known agent_time_s with its s // 60 and s // 3600, and the same three for the sum of the known ones;\n  - each token count (ticket -> agent -> model), each ticket's total, the phase totals per model, per agent and overall, over the tickets whose tokens are known;\n  - each known pull_request_open_s and its s // 60.\n- def findings(self, text: str, facts: PhaseFacts) -> List[EfficiencyFinding]: lines are 1-based and CRLF is read as LF. Findings are sorted by (line, subject). The rules:\n  (a) A heading is a line starting \"## \" whose words equal \"## \" + a HEADINGS value (DocumentHeading().same of hscaffold.module.document.heading.heading, so an icon is allowed). Each missing heading gives EfficiencyFinding(section=<it>, line=0, subject=<heading text>). A present heading that comes after a heading later in HEADINGS order gives a finding at its line, with its section and the heading text as subject.\n  (b) No line starting with \">\" before the first \"## \" line gives a finding(section=None, line=0, subject=\"status\").\n  (c) No line starting with MERMAID gives a finding(section=None, line=0, subject=\"mermaid\").\n  (d) In the Levers section, every table row (a line starting with \"|\") except the table's first row (its header) and separator rows (made only of |, -, : and spaces) must:\n    - have a first cell that, stripped, matches LEVER_ID with the number of facts.phase, else finding(LEVERS, line, subject=<that cell>);\n    - have a last cell that, stripped, is a LeverPriority value, else finding(LEVERS, line, subject=<the first cell>).\n    No such row at all gives finding(LEVERS, 0, subject=\"levers\").\n  (e) Each line holding a PLACEHOLDERS string gives finding(<section of the line or None>, line, subject=<the placeholder>).\n  (f) Each line, Mermaid blocks included, is scanned for figures after removing, in this order: inline code spans `...`, Markdown link targets ](...), dates \\d{4}-\\d{2}-\\d{2}, times \\d{1,2}:\\d{2}(:\\d{2})?, hyphenated IDs \\b[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+\\b, and IDs \\b[A-Z]+\\d+(?:\\.\\d+)?\\b. Then each match of \\d+(?:,\\d{3})*(?:\\.\\d+)? whose text with commas removed is not in figures(facts) gives finding(<section of the line or None>, line, subject=<the number as written>).\n  The section of a line is the last heading at or above it, or None before the first one.\n- async def check(self, phase: str) -> ExitCode: reads facts = await reader.read(phase) and text = report.read(facts.phase).\n  - With findings, prints one line per finding through self.console, in the way the other rules flows print (see hscaffold.module.rule.budget.budget.RuleBudget): \"<heading text, or Report> line <n>: <message>\", the message naming the subject. Returns ExitCode.FAILURE.\n  - Otherwise prints \"The efficiency report of <phase> is valid.\" and returns ExitCode.SUCCESS.\n  Raises SEEfficiencyReportMissingError, SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.",
    "done_when": "`uv run ruff check tests/module/rule/efficiency/report tests/module/rule/efficiency/check` passes, and `uv run pytest tests/module/rule/efficiency/report tests/module/rule/efficiency/check -n 2` fails only because the pinned modules are not written yet.",
    "interface": "Models used:\n- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase: phase: str, tickets: List[TicketFacts], host_available: bool.\n- TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket: ticket, done, calls: int, agent_time_s: Optional[int], tokens: Optional[Dict[str, Dict[str, int]]], events: List[str], pull_request_open_s: Optional[int].\n- EfficiencyFinding of hscaffold.model.module.rule.efficiency.finding.finding: section: Optional[EfficiencySection], line: int, subject: str, message: str.\n- EfficiencySection and LeverPriority of hscaffold.model.module.rule.efficiency.enums.\nErrors come from hscaffold.module.rule.efficiency.exception: SEEfficiencyReportMissingError, SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError. PhaseFactsReader comes from hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts).\n\nModule hscaffold.module.rule.efficiency.report.report: class EfficiencyReportFile (no base class).\nClassVars:\n- DIR_DEFAULT: ClassVar[str] = \".harness/efficiency\"\n- FILE_NAME: ClassVar[str] = \"EFFICIENCY-{phase}.md\"\n- HEADINGS: ClassVar[Dict[EfficiencySection, str]] = {AT_A_GLANCE: \"At a glance\", TIME: \"Time\", TOKENS: \"Tokens\", REWORK: \"Rework\", GAPS: \"Gaps\", PERSON_LOAD: \"Person load\", LEVERS: \"Levers\", SOURCES: \"Sources\"}, in E-F7-03 order.\ndef __init__(self, root: Path, folder: Optional[str] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None. Attributes: root, folder (the folder, or DIR_DEFAULT when None), text_file and logger.\nPublic methods:\n- def path(self, phase: str) -> Path: root joined with the parts of folder split on \"/\", then FILE_NAME.format(phase=phase).\n- def exists(self, phase: str) -> bool\n- def read(self, phase: str) -> str: raises SEEfficiencyReportMissingError when the file is absent.\n- def write(self, phase: str, text: str) -> Path: creates the parent folders and writes UTF-8 with LF line ends.\n- def remove(self, phase: str) -> None: does nothing when absent.\n\nModule hscaffold.module.rule.efficiency.check.check: class EfficiencyReportCheck(RulesFlow), with RulesFlow from hscaffold.module.rule.flow (attributes root, console, logger).\nClassVars:\n- LEVER_ID: ClassVar[str] = r\"^LV-P(\\d+)-(\\d{2})$\"\n- PLACEHOLDERS: ClassVar[Tuple[str, ...]] = (\"TODO\", \"TBD\", \"FIXME\", \"{{\", \"}}\")\n- NOT_KNOWN: ClassVar[str] = \"not known\"\n- MERMAID: ClassVar[str] = \"```mermaid\"\ndef __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, logger: Optional[Logger] = None) -> None\nPublic methods:\n- def figures(self, facts: PhaseFacts) -> Set[str]: the decimal text, with no separator, of:\n  - the number of tickets and the number of done tickets;\n  - each ticket's calls, and their sum;\n  - each ticket's len(events), and their sum;\n  - each known agent_time_s with its s // 60 and s // 3600, and the same three for the sum of the known ones;\n  - each token count (ticket -> agent -> model), each ticket's total, the phase totals per model, per agent and overall, over the tickets whose tokens are known;\n  - each known pull_request_open_s and its s // 60.\n- def findings(self, text: str, facts: PhaseFacts) -> List[EfficiencyFinding]: lines are 1-based and CRLF is read as LF. Findings are sorted by (line, subject). The rules:\n  (a) A heading is a line starting \"## \" whose words equal \"## \" + a HEADINGS value (DocumentHeading().same of hscaffold.module.document.heading.heading, so an icon is allowed). Each missing heading gives EfficiencyFinding(section=<it>, line=0, subject=<heading text>). A present heading that comes after a heading later in HEADINGS order gives a finding at its line, with its section and the heading text as subject.\n  (b) No line starting with \">\" before the first \"## \" line gives a finding(section=None, line=0, subject=\"status\").\n  (c) No line starting with MERMAID gives a finding(section=None, line=0, subject=\"mermaid\").\n  (d) In the Levers section, every table row (a line starting with \"|\") except the table's first row (its header) and separator rows (made only of |, -, : and spaces) must:\n    - have a first cell that, stripped, matches LEVER_ID with the number of facts.phase, else finding(LEVERS, line, subject=<that cell>);\n    - have a last cell that, stripped, is a LeverPriority value, else finding(LEVERS, line, subject=<the first cell>).\n    No such row at all gives finding(LEVERS, 0, subject=\"levers\").\n  (e) Each line holding a PLACEHOLDERS string gives finding(<section of the line or None>, line, subject=<the placeholder>).\n  (f) Each line, Mermaid blocks included, is scanned for figures after removing, in this order: inline code spans `...`, Markdown link targets ](...), dates \\d{4}-\\d{2}-\\d{2}, times \\d{1,2}:\\d{2}(:\\d{2})?, hyphenated IDs \\b[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+\\b, and IDs \\b[A-Z]+\\d+(?:\\.\\d+)?\\b. Then each match of \\d+(?:,\\d{3})*(?:\\.\\d+)? whose text with commas removed is not in figures(facts) gives finding(<section of the line or None>, line, subject=<the number as written>).\n  The section of a line is the last heading at or above it, or None before the first one.\n- async def check(self, phase: str) -> ExitCode: reads facts = await reader.read(phase) and text = report.read(facts.phase).\n  - With findings, prints one line per finding through self.console, in the way the other rules flows print (see hscaffold.module.rule.budget.budget.RuleBudget): \"<heading text, or Report> line <n>: <message>\", the message naming the subject. Returns ExitCode.FAILURE.\n  - Otherwise prints \"The efficiency report of <phase> is valid.\" and returns ExitCode.SUCCESS.\n  Raises SEEfficiencyReportMissingError, SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the report writing by the efficiency analyst",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/efficiency/writing/test_writing.py",
      "tests/module/rule/efficiency/writing/stand_in_analyst.py",
      "tests/module/rule/efficiency/writing/helpers.py"
    ],
    "brief": "Write the tests of `EfficiencyReportWriting`. It reads the facts of a done phase and the previous report, has the efficiency analyst agent write the report from its template, saves it, and keeps it only when the check passes. The specifications are:\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): steps 3 to 5; flow 3a; postconditions, where a failure writes no report; AI involvement;\n- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md);\n- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);\n- TICKET.md acceptance criterion 3.\n\nIn `stand_in_analyst.py`, write one class: a stand-in `AiToolAdapter` that returns a given answer text with status done, or fails. Build it the way existing tests stand in for the adapter: read tests/module/ticket/run/ and tests/module/ticket/group/ for the stand-in pattern and copy it, with no `unittest.mock`.\n\nIn `helpers.py`, write the sample facts and a valid report text for P3, built like the check's rules.\n\nIn `test_writing.py`, `TestEfficiencyReportWriting`. Cover:\n- the template holds the eight headings in order, and no `{{`, `TODO`, `TBD` or `FIXME`;\n- `prompt` holds the facts' JSON, and holds the previous report only when one is given;\n- `write` with a valid answer writes `EFFICIENCY-P3.md` and returns `ExitCode.SUCCESS`;\n- an answer with a figure not in the facts leaves no report and returns `ExitCode.FAILURE`;\n- a phase with a ticket not done raises `SEEfficiencyPhaseNotDoneError` and runs no agent;\n- a failed or empty answer raises `SEEfficiencyAnalystFailedError` and writes nothing;\n- the previous phase's report (P2) is passed when it exists.\n\nUse a `PhaseFactsReader` stand-in subclass and `asyncio.run`.\n\nInterface (the tests and the code meet on it): Uses:\n- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase, and TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (done: bool).\n- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts).\n- EfficiencyReportFile of hscaffold.module.rule.efficiency.report.report: HEADINGS: Dict[EfficiencySection, str]; path, exists, read, write(phase, text) -> Path and remove(phase).\n- EfficiencyReportCheck of hscaffold.module.rule.efficiency.check.check (findings(text, facts) -> List[EfficiencyFinding]).\n- SEEfficiencyPhaseNotDoneError and SEEfficiencyAnalystFailedError of hscaffold.module.rule.efficiency.exception.\n- AiToolAdapter of hscaffold.extension.adapter.ai.tool.\n- AgentRunFactory of hscaffold.engine.orchestrator.run.agent.factory.factory, AgentRunRequestBuilder of hscaffold.engine.orchestrator.run.agent.request (build(task_id, kind, prompt, worktree, timeout_s)), and SEAgentRunError of hscaffold.engine.orchestrator.run.agent.exception.\n- AgentKind.EFFICIENCY_ANALYST and AgentStatus of hscaffold.model.extension.adapter.ai.run.enums.\n\nTemplate file: src/hscaffold/conf/templates/rule/efficiency-report.md. It is Markdown holding:\n- the title line \"# Efficiency report of {phase}\";\n- a status callout line starting with \"> \";\n- the eight \"## \" headings of EfficiencyReportFile.HEADINGS in order, each followed by one line saying what goes there;\n- under Levers, the table header \"| Lever | Evidence | Expected gain | Cost | Rule or file | Priority |\" and its separator row.\nIt holds no \"{{\", \"}}\", TODO, TBD or FIXME, and no figure.\n\nModule hscaffold.module.rule.efficiency.writing.writing: class EfficiencyReportWriting(RulesFlow), with RulesFlow from hscaffold.module.rule.flow.\nClassVars:\n- TIMEOUT_S: ClassVar[int] = 3600\n- TASK_ID: ClassVar[str] = \"efficiency\"\n- TEMPLATE: ClassVar[str] = \"rule/efficiency-report.md\", relative to hscaffold/conf/templates/ and read the way the other conf templates are read.\ndef __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, checker: Optional[EfficiencyReportCheck] = None, logger: Optional[Logger] = None) -> None. The default adapter is the project's AI tool, chosen as TicketGroupPlanning of hscaffold.module.ticket.group.planning.planning chooses it.\nPublic methods:\n- def template(self) -> str: the template text, with \"{phase}\" left in it.\n- def prompt(self, facts: PhaseFacts, previous: Optional[str], template: str) -> str. It holds:\n  - the template with {phase} replaced by facts.phase;\n  - the facts as facts.model_dump_json(indent=2);\n  - the previous report's text, only when previous is not None;\n  - the instruction to write only figures found in the facts and \"not known\" for the rest, and to give each lever an ID LV-<phase>-<nn> and a priority among the LeverPriority values.\n- async def write(self, phase: str) -> ExitCode:\n  1. facts = await reader.read(phase). A ticket with done False raises SEEfficiencyPhaseNotDoneError before any agent runs.\n  2. previous = report.read(\"P<n-1>\") when that report exists, else None.\n  3. Runs one agent: AgentRunFactory(adapter, AgentRunRequestBuilder().build(TASK_ID, AgentKind.EFFICIENCY_ANALYST, prompt, str(root), TIMEOUT_S)).create(), then await execute().\n  4. An SEAgentRunError, no result, a status other than AgentStatus.DONE, or an empty result.output.text raises SEEfficiencyAnalystFailedError (chained from the error when there is one), and nothing is written.\n  5. Otherwise writes the text with report.write(facts.phase, text), then runs checker.findings(text, facts). With findings, prints each one, removes the report and returns ExitCode.FAILURE. Without, prints the report's path and returns ExitCode.SUCCESS.",
    "done_when": "`uv run ruff check tests/module/rule/efficiency/writing` passes, and `uv run pytest tests/module/rule/efficiency/writing -n 2` fails only because the pinned modules are not written yet.",
    "interface": "Uses:\n- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase, and TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (done: bool).\n- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts).\n- EfficiencyReportFile of hscaffold.module.rule.efficiency.report.report: HEADINGS: Dict[EfficiencySection, str]; path, exists, read, write(phase, text) -> Path and remove(phase).\n- EfficiencyReportCheck of hscaffold.module.rule.efficiency.check.check (findings(text, facts) -> List[EfficiencyFinding]).\n- SEEfficiencyPhaseNotDoneError and SEEfficiencyAnalystFailedError of hscaffold.module.rule.efficiency.exception.\n- AiToolAdapter of hscaffold.extension.adapter.ai.tool.\n- AgentRunFactory of hscaffold.engine.orchestrator.run.agent.factory.factory, AgentRunRequestBuilder of hscaffold.engine.orchestrator.run.agent.request (build(task_id, kind, prompt, worktree, timeout_s)), and SEAgentRunError of hscaffold.engine.orchestrator.run.agent.exception.\n- AgentKind.EFFICIENCY_ANALYST and AgentStatus of hscaffold.model.extension.adapter.ai.run.enums.\n\nTemplate file: src/hscaffold/conf/templates/rule/efficiency-report.md. It is Markdown holding:\n- the title line \"# Efficiency report of {phase}\";\n- a status callout line starting with \"> \";\n- the eight \"## \" headings of EfficiencyReportFile.HEADINGS in order, each followed by one line saying what goes there;\n- under Levers, the table header \"| Lever | Evidence | Expected gain | Cost | Rule or file | Priority |\" and its separator row.\nIt holds no \"{{\", \"}}\", TODO, TBD or FIXME, and no figure.\n\nModule hscaffold.module.rule.efficiency.writing.writing: class EfficiencyReportWriting(RulesFlow), with RulesFlow from hscaffold.module.rule.flow.\nClassVars:\n- TIMEOUT_S: ClassVar[int] = 3600\n- TASK_ID: ClassVar[str] = \"efficiency\"\n- TEMPLATE: ClassVar[str] = \"rule/efficiency-report.md\", relative to hscaffold/conf/templates/ and read the way the other conf templates are read.\ndef __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, checker: Optional[EfficiencyReportCheck] = None, logger: Optional[Logger] = None) -> None. The default adapter is the project's AI tool, chosen as TicketGroupPlanning of hscaffold.module.ticket.group.planning.planning chooses it.\nPublic methods:\n- def template(self) -> str: the template text, with \"{phase}\" left in it.\n- def prompt(self, facts: PhaseFacts, previous: Optional[str], template: str) -> str. It holds:\n  - the template with {phase} replaced by facts.phase;\n  - the facts as facts.model_dump_json(indent=2);\n  - the previous report's text, only when previous is not None;\n  - the instruction to write only figures found in the facts and \"not known\" for the rest, and to give each lever an ID LV-<phase>-<nn> and a priority among the LeverPriority values.\n- async def write(self, phase: str) -> ExitCode:\n  1. facts = await reader.read(phase). A ticket with done False raises SEEfficiencyPhaseNotDoneError before any agent runs.\n  2. previous = report.read(\"P<n-1>\") when that report exists, else None.\n  3. Runs one agent: AgentRunFactory(adapter, AgentRunRequestBuilder().build(TASK_ID, AgentKind.EFFICIENCY_ANALYST, prompt, str(root), TIMEOUT_S)).create(), then await execute().\n  4. An SEAgentRunError, no result, a status other than AgentStatus.DONE, or an empty result.output.text raises SEEfficiencyAnalystFailedError (chained from the error when there is one), and nothing is written.\n  5. Otherwise writes the text with report.write(facts.phase, text), then runs checker.findings(text, facts). With findings, prints each one, removes the report and returns ExitCode.FAILURE. Without, prints the report's path and returns ExitCode.SUCCESS.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the efficiency collection",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/efficiency/collect/test_collect.py",
      "tests/module/rule/efficiency/collect/helpers.py"
    ],
    "brief": "Write the tests of `EfficiencyCollection`, the flow behind `hscaffold rule efficiency collect --phase <P> [--json]`. It prints the collected facts, and without `--json` it then runs the phase-end step. The specifications are:\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): trigger; step 1; flow 2a; acceptance criteria 1 and 2;\n- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criterion 5;\n- NFR-PERF-08 in docs/specs/05-non-functional/performance.md, Proposed: 30 tickets collected in under 5 minutes;\n- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);\n- TICKET.md acceptance criterion 7.\n\nIn `helpers.py`, build a sample project in `tmp_path`:\n- a roadmap of phase 9 with 30 tickets;\n- each ticket folder's PROGRESS.md holding 20 Timings rows recorded with `TicketTimings.record`, and events.\nCopy the roadmap format from the tests of `Roadmap` in tests/module/ticket/opening/.\n\nIn `test_collect.py`, `TestEfficiencyCollection`. Cover:\n- `lines` gives the pinned lines, with `not known` for a ticket without timings, and the pull-request line;\n- `document` is the facts' JSON and is the same twice;\n- `collect(phase, as_json=True)` prints only the JSON, returns `ExitCode.SUCCESS`, writes no file (compare the tree before and after) and never calls the phase end;\n- `collect(phase, as_json=False)` prints the lines and returns the code of a `PhaseEnd` stand-in subclass whose `end_phase` records its call;\n- on the 30-ticket sample, `collect(as_json=True)` ends in under 300 seconds;\n- a bad phase raises `SEEfficiencyPhaseInvalidError`.\n\nUse a `DoneTickets` or `PhaseFactsReader` stand-in subclass where done-ness is needed, `asyncio.run`, and no mocks.\n\nInterface (the tests and the code meet on it): Uses:\n- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase (phase, tickets, host_available), and TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (ticket, done, calls, agent_time_s, tokens, events, pull_request_open_s).\n- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts, and phase(text) -> str).\n- PhaseEnd of hscaffold.module.ticket.phase.end.end (async end_phase(self, phase: str) -> ExitCode).\n- SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError of hscaffold.module.rule.efficiency.exception.\n\nModule hscaffold.module.rule.efficiency.collect.collect: class EfficiencyCollection(RulesFlow), with RulesFlow from hscaffold.module.rule.flow.\nClassVars:\n- NOT_KNOWN: ClassVar[str] = \"not known\"\n- PHASE_LINE: ClassVar[str] = \"Phase {phase}: {count} tickets, {done} done.\"\n- TICKET_LINE: ClassVar[str] = \"{ticket}: {calls} calls, agent time {time} s, tokens {tokens}, {events} events, pull request {pull} s.\"\n- HOST_LINE: ClassVar[str] = \"Pull-request figures: not known, no Git host adapter.\"\ndef __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, phase_end: Optional[PhaseEnd] = None, logger: Optional[Logger] = None) -> None\nPublic methods:\n- def lines(self, facts: PhaseFacts) -> List[str]: deterministic. PHASE_LINE first, then one TICKET_LINE per ticket in facts order, then HOST_LINE when facts.host_available is False.\n  - tokens is the sum of every count of the ticket's tokens.\n  - events is len(events).\n  - time, tokens and pull are NOT_KNOWN when None.\n- def document(self, facts: PhaseFacts) -> str: facts.model_dump_json(indent=2).\n- async def collect(self, phase: str, as_json: bool) -> ExitCode: facts = await reader.read(phase).\n  - With as_json, prints document(facts) only, writes nothing, runs no phase end, and returns ExitCode.SUCCESS.\n  - Otherwise prints each of lines(facts), then returns await phase_end.end_phase(facts.phase).\n  Raises SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.\nPrinting goes through self.console, in the way the other rules flows print.",
    "done_when": "`uv run ruff check tests/module/rule/efficiency/collect` passes, and `uv run pytest tests/module/rule/efficiency/collect -n 2` fails only because the pinned modules are not written yet.",
    "interface": "Uses:\n- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase (phase, tickets, host_available), and TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (ticket, done, calls, agent_time_s, tokens, events, pull_request_open_s).\n- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts, and phase(text) -> str).\n- PhaseEnd of hscaffold.module.ticket.phase.end.end (async end_phase(self, phase: str) -> ExitCode).\n- SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError of hscaffold.module.rule.efficiency.exception.\n\nModule hscaffold.module.rule.efficiency.collect.collect: class EfficiencyCollection(RulesFlow), with RulesFlow from hscaffold.module.rule.flow.\nClassVars:\n- NOT_KNOWN: ClassVar[str] = \"not known\"\n- PHASE_LINE: ClassVar[str] = \"Phase {phase}: {count} tickets, {done} done.\"\n- TICKET_LINE: ClassVar[str] = \"{ticket}: {calls} calls, agent time {time} s, tokens {tokens}, {events} events, pull request {pull} s.\"\n- HOST_LINE: ClassVar[str] = \"Pull-request figures: not known, no Git host adapter.\"\ndef __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, phase_end: Optional[PhaseEnd] = None, logger: Optional[Logger] = None) -> None\nPublic methods:\n- def lines(self, facts: PhaseFacts) -> List[str]: deterministic. PHASE_LINE first, then one TICKET_LINE per ticket in facts order, then HOST_LINE when facts.host_available is False.\n  - tokens is the sum of every count of the ticket's tokens.\n  - events is len(events).\n  - time, tokens and pull are NOT_KNOWN when None.\n- def document(self, facts: PhaseFacts) -> str: facts.model_dump_json(indent=2).\n- async def collect(self, phase: str, as_json: bool) -> ExitCode: facts = await reader.read(phase).\n  - With as_json, prints document(facts) only, writes nothing, runs no phase end, and returns ExitCode.SUCCESS.\n  - Otherwise prints each of lines(facts), then returns await phase_end.end_phase(facts.phase).\n  Raises SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.\nPrinting goes through self.console, in the way the other rules flows print.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the code graph path and the phase errors",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/phase/graph/test_graph.py",
      "tests/module/ticket/phase/exception/test_ticket_phase_errors.py"
    ],
    "brief": "Write the tests of `CodeGraphPath`, which tells a code graph path (a path under a `.graphify` folder) from the rest, and of the phase error family. The specifications are:\n- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md): no ticket step draws, regenerates or commits a code graph;\n- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md);\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);\n- TICKET.md acceptance criterion 5.\n\nIn `test_graph.py`, `TestCodeGraphPath`, with parametrized cases:\n- these are graphs: `.graphify/graph.svg`, `src/a/.graphify/graph.svg`, `.graphify`, and a Windows path `src\\\\a\\\\.graphify\\\\graph.svg`;\n- these are not: `graphify.py`, `src/graphify/x.py`, `docs/.graphify-notes.md`;\n- `graph_paths` keeps the order.\n\nIn `test_ticket_phase_errors.py`, `TestTicketPhaseErrors`: each class's base and `EXIT_CODE`.\n\nInterface (the tests and the code meet on it): Errors: package hscaffold.module.ticket.phase.exception re-exports, in a sorted __all__, the classes of ticket_phase_errors.py. Each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Exc(cause: str, action: str):\n- SETicketPhaseError(SETicketError), with SETicketError from hscaffold.module.ticket.exception;\n- SETicketPhaseGraphFailed(SETicketPhaseError);\n- SETicketPhaseNotDone(SETicketPhaseError);\n- SETicketPhasePublishFailed(SETicketPhaseError).\n\nModule hscaffold.module.ticket.phase.graph.graph: class CodeGraphPath (no base class).\nClassVars: FOLDER: ClassVar[str] = \".graphify\".\ndef __init__(self, logger: Optional[Logger] = None) -> None\nPublic methods:\n- def is_graph(self, path: str) -> bool: True when a segment of the path, split on \"/\" and \"\\\\\", equals FOLDER exactly.\n- def graph_paths(self, paths: Sequence[str]) -> List[str]: the paths is_graph accepts, in their order.",
    "done_when": "`uv run ruff check tests/module/ticket/phase/graph tests/module/ticket/phase/exception` passes, and `uv run pytest tests/module/ticket/phase/graph tests/module/ticket/phase/exception -n 2` fails only because the pinned modules are not written yet.",
    "interface": "Errors: package hscaffold.module.ticket.phase.exception re-exports, in a sorted __all__, the classes of ticket_phase_errors.py. Each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Exc(cause: str, action: str):\n- SETicketPhaseError(SETicketError), with SETicketError from hscaffold.module.ticket.exception;\n- SETicketPhaseGraphFailed(SETicketPhaseError);\n- SETicketPhaseNotDone(SETicketPhaseError);\n- SETicketPhasePublishFailed(SETicketPhaseError).\n\nModule hscaffold.module.ticket.phase.graph.graph: class CodeGraphPath (no base class).\nClassVars: FOLDER: ClassVar[str] = \".graphify\".\ndef __init__(self, logger: Optional[Logger] = None) -> None\nPublic methods:\n- def is_graph(self, path: str) -> bool: True when a segment of the path, split on \"/\" and \"\\\\\", equals FOLDER exactly.\n- def graph_paths(self, paths: Sequence[str]) -> List[str]: the paths is_graph accepts, in their order.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of the phase-end graph drawing and its factory",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/phase/drawing/test_drawing.py",
      "tests/module/ticket/phase/drawing/helpers.py",
      "tests/module/ticket/phase/drawing/stand_in_draw.py",
      "tests/module/ticket/phase/drawing/factory/test_factory.py"
    ],
    "brief": "Write the tests of `PhaseGraphDrawing`, the AsyncRunnable that draws the code graph of every README folder once when a phase ends. It works in a worktree beside the main checkout and commits only the `.graphify` paths on a branch of their own. Also write the tests of its factory. The specifications are:\n- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md), Choice: once a phase, in one pass, apart from the report and every ticket;\n- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md);\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), Trigger;\n- TICKET.md acceptance criterion 6: the graph of every README folder is drawn once, in a change of its own, and running the step again changes nothing.\n\nWrite these files:\n- `stand_in_draw.py`: a script, run as a child process with `sys.executable`, that writes `<folder>/.graphify/graph.svg` from the names of the folder's files. It is deterministic, so a second run writes the same bytes. Load its helpers by path if any.\n- `helpers.py`: a function that creates a real Git repository in `tmp_path/project`, with a `develop` branch, tracked README.md files in `.`, `src/a`, `src/b` and `.hidden/c`, and a source file; and the stand-in command tuple `(sys.executable, <stand_in_draw.py>, \"{folder}\")`.\n- `test_drawing.py`, `TestPhaseGraphDrawing`, using `execute()` and `asyncio.run`. Cover:\n  - `folders` is `['.', 'src/a', 'src/b']`;\n  - one commit on `feature/code-graphs-p5` holds exactly the three `.graphify/graph.svg` files and nothing else;\n  - the main checkout's branch, HEAD and status are unchanged;\n  - the worktree folder is gone after `execute`, after a failure too;\n  - a second run gives `changed` False and no new commit;\n  - a failing draw command raises `SETicketPhaseGraphFailed`;\n  - an unknown development branch raises `SETicketPhasePublishFailed`.\n- `factory/test_factory.py`, `TestPhaseGraphDrawingFactory`: `create` gives a `PhaseGraphDrawing` with the given arguments, and `DRAW_COMMAND` when the command is None.\n\nUse real Git, never mocks.\n\nInterface (the tests and the code meet on it): Uses:\n- CodeGraphPath of hscaffold.module.ticket.phase.graph.graph (is_graph(path) -> bool, graph_paths(paths) -> List[str]).\n- SETicketPhaseGraphFailed and SETicketPhasePublishFailed of hscaffold.module.ticket.phase.exception.\n- GitProcess of hscaffold.core.git.process.process (async call(arguments, cwd) -> str, raising SEGitError).\n- AsyncRunnable of hscaffold.core.runnable.asynchronous (initialize, run, close, execute).\n- RunnableFactory of hscaffold.core.runnable.factory.factory.\n\nModule hscaffold.module.ticket.phase.drawing.drawing: class PhaseGraphDrawing(AsyncRunnable).\nClassVars:\n- DRAW_COMMAND: ClassVar[Tuple[str, ...]] = (\"graphify\", \"update\", \"{folder}\", \"--force\")\n- BRANCH: ClassVar[str] = \"feature/code-graphs-{phase}\", formatted with the phase lowercased, as in feature/code-graphs-p5.\n- MESSAGE: ClassVar[str] = \"{phase}: draw the code graphs\"\n- FOLDER_SUFFIX: ClassVar[str] = \"-graphs\"\n- DRAW_TIMEOUT_S: ClassVar[int] = 600\ndef __init__(self, root: Path, phase: str, development_branch: str, command: Optional[Sequence[str]] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None.\nAttributes:\n- root, phase, development_branch and logger;\n- command: Tuple[str, ...], which is DRAW_COMMAND when None;\n- git;\n- worktree: Optional[Path] = None;\n- folders: List[str] = [];\n- changed: bool = False;\n- commit: Optional[str] = None.\nMethods:\n- async def initialize(self) -> None: adds a detached Git worktree at root.parent / (root.name + FOLDER_SUFFIX), at the branch BRANCH when it exists, else at development_branch. A Git failure raises SETicketPhasePublishFailed.\n- async def run(self) -> None:\n  1. folders = the folders of every README.md that git ls-files lists in the worktree, as POSIX paths relative to it (\".\" for the top), leaving out any under a folder whose name starts with \".\". Sorted.\n  2. Runs self.command once per folder, cwd the worktree, every \"{folder}\" item replaced by the folder. A missing executable, a non-zero exit or a time-out beyond DRAW_TIMEOUT_S raises SETicketPhaseGraphFailed.\n  3. Reads git status --porcelain --untracked-files=all and keeps only the paths CodeGraphPath.is_graph accepts. With none, changed stays False and nothing is committed.\n  4. Otherwise puts the worktree on BRANCH (created there when absent), stages exactly those paths, commits them with MESSAGE.format(phase=phase), and sets commit to the new HEAD and changed to True.\n  Any Git failure raises SETicketPhasePublishFailed. It never pushes, and never changes the main checkout's branch, index or files.\n- async def close(self) -> None: removes the worktree (git worktree remove --force) and sets worktree to None. Safe when none was created, and after a failure.\n\nModule hscaffold.module.ticket.phase.drawing.factory.factory: class PhaseGraphDrawingFactory(RunnableFactory[PhaseGraphDrawing]).\ndef __init__(self, root: Path, phase: str, development_branch: str, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\ndef create(self) -> PhaseGraphDrawing: builds it with these arguments, never passing a logger.",
    "done_when": "`uv run ruff check tests/module/ticket/phase/drawing` passes, and `uv run pytest tests/module/ticket/phase/drawing -n 2` fails only because the pinned modules are not written yet.",
    "interface": "Uses:\n- CodeGraphPath of hscaffold.module.ticket.phase.graph.graph (is_graph(path) -> bool, graph_paths(paths) -> List[str]).\n- SETicketPhaseGraphFailed and SETicketPhasePublishFailed of hscaffold.module.ticket.phase.exception.\n- GitProcess of hscaffold.core.git.process.process (async call(arguments, cwd) -> str, raising SEGitError).\n- AsyncRunnable of hscaffold.core.runnable.asynchronous (initialize, run, close, execute).\n- RunnableFactory of hscaffold.core.runnable.factory.factory.\n\nModule hscaffold.module.ticket.phase.drawing.drawing: class PhaseGraphDrawing(AsyncRunnable).\nClassVars:\n- DRAW_COMMAND: ClassVar[Tuple[str, ...]] = (\"graphify\", \"update\", \"{folder}\", \"--force\")\n- BRANCH: ClassVar[str] = \"feature/code-graphs-{phase}\", formatted with the phase lowercased, as in feature/code-graphs-p5.\n- MESSAGE: ClassVar[str] = \"{phase}: draw the code graphs\"\n- FOLDER_SUFFIX: ClassVar[str] = \"-graphs\"\n- DRAW_TIMEOUT_S: ClassVar[int] = 600\ndef __init__(self, root: Path, phase: str, development_branch: str, command: Optional[Sequence[str]] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None.\nAttributes:\n- root, phase, development_branch and logger;\n- command: Tuple[str, ...], which is DRAW_COMMAND when None;\n- git;\n- worktree: Optional[Path] = None;\n- folders: List[str] = [];\n- changed: bool = False;\n- commit: Optional[str] = None.\nMethods:\n- async def initialize(self) -> None: adds a detached Git worktree at root.parent / (root.name + FOLDER_SUFFIX), at the branch BRANCH when it exists, else at development_branch. A Git failure raises SETicketPhasePublishFailed.\n- async def run(self) -> None:\n  1. folders = the folders of every README.md that git ls-files lists in the worktree, as POSIX paths relative to it (\".\" for the top), leaving out any under a folder whose name starts with \".\". Sorted.\n  2. Runs self.command once per folder, cwd the worktree, every \"{folder}\" item replaced by the folder. A missing executable, a non-zero exit or a time-out beyond DRAW_TIMEOUT_S raises SETicketPhaseGraphFailed.\n  3. Reads git status --porcelain --untracked-files=all and keeps only the paths CodeGraphPath.is_graph accepts. With none, changed stays False and nothing is committed.\n  4. Otherwise puts the worktree on BRANCH (created there when absent), stages exactly those paths, commits them with MESSAGE.format(phase=phase), and sets commit to the new HEAD and changed to True.\n  Any Git failure raises SETicketPhasePublishFailed. It never pushes, and never changes the main checkout's branch, index or files.\n- async def close(self) -> None: removes the worktree (git worktree remove --force) and sets worktree to None. Safe when none was created, and after a failure.\n\nModule hscaffold.module.ticket.phase.drawing.factory.factory: class PhaseGraphDrawingFactory(RunnableFactory[PhaseGraphDrawing]).\ndef __init__(self, root: Path, phase: str, development_branch: str, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\ndef create(self) -> PhaseGraphDrawing: builds it with these arguments, never passing a logger.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests of the phase-end step",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/phase/end/test_end.py",
      "tests/module/ticket/phase/end/helpers.py"
    ],
    "brief": "Write the tests of `PhaseEnd`, the phase-end step. For a done phase it draws every code graph once, in a change of its own, then writes the efficiency report. A phase that is not done is refused. The specifications are:\n- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md);\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): trigger, preconditions and postconditions;\n- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md);\n- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);\n- TICKET.md acceptance criterion 6.\n\nIn `helpers.py`, build a real Git project in `tmp_path`, with a `harness.yaml` valid for `HarnessConfigFile` (copy a minimal one from existing tests of tests/module/ticket/) whose git development branch is `develop`, and tracked README folders. Add a stand-in draw script command, built as in the drawing tests: a small script in this folder is allowed through `helpers.py` writing it to `tmp_path`.\n\nIn `test_end.py`, `TestPhaseEnd`, with a `PhaseFactsReader` stand-in subclass and an `EfficiencyReportWriting` stand-in subclass that records its calls and returns a given code. Cover:\n- a done phase draws the graphs (a commit on `feature/code-graphs-p5` holding only `.graphify` files), calls the writing once with `P5`, and returns its code;\n- a second `end_phase` makes no new commit and still calls the writing;\n- a phase with a ticket not done raises `SETicketPhaseNotDone`, with no commit and no writing call;\n- a failing draw command raises `SETicketPhaseGraphFailed` before any writing call.\n\nUse `asyncio.run`, real Git, and no mocks.\n\nInterface (the tests and the code meet on it): Uses:\n- TicketFlow of hscaffold.module.ticket.flow: root, console, harness() -> HarnessConfig, folder(ticket_id) -> Path.\n- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts, whose tickets each have done: bool).\n- EfficiencyReportWriting of hscaffold.module.rule.efficiency.writing.writing (async write(phase: str) -> ExitCode).\n- PhaseGraphDrawingFactory of hscaffold.module.ticket.phase.drawing.factory.factory (PhaseGraphDrawingFactory(root, phase, development_branch, command).create() -> PhaseGraphDrawing, whose execute() draws and commits, with attributes folders: List[str], changed: bool, commit: Optional[str]; BRANCH = \"feature/code-graphs-{phase}\" with the phase lowercased).\n- SETicketPhaseNotDone, SETicketPhaseGraphFailed and SETicketPhasePublishFailed of hscaffold.module.ticket.phase.exception.\n\nModule hscaffold.module.ticket.phase.end.end: class PhaseEnd(TicketFlow).\nClassVars:\n- DRAWN_LINE: ClassVar[str] = \"Drew the code graphs of {count} folders on {branch}, commit {commit}.\"\n- UNCHANGED_LINE: ClassVar[str] = \"The code graphs of {phase} are up to date: nothing to commit.\"\ndef __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, writing: Optional[EfficiencyReportWriting] = None, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None. command is the draw command handed to the factory, PhaseGraphDrawing.DRAW_COMMAND when None.\nPublic methods:\n- async def end_phase(self, phase: str) -> ExitCode:\n  1. facts = await reader.read(phase). A ticket with done False raises SETicketPhaseNotDone, and nothing is drawn or written.\n  2. config = self.harness(). drawing = PhaseGraphDrawingFactory(root, facts.phase, <the development branch of config's git section>, command).create(), then await drawing.execute().\n  3. Prints DRAWN_LINE when drawing.changed, else UNCHANGED_LINE.\n  4. Returns await writing.write(facts.phase).\n  SETicketPhaseGraphFailed and SETicketPhasePublishFailed propagate before the writing runs.",
    "done_when": "`uv run ruff check tests/module/ticket/phase/end` passes, and `uv run pytest tests/module/ticket/phase/end -n 2` fails only because the pinned modules are not written yet.",
    "interface": "Uses:\n- TicketFlow of hscaffold.module.ticket.flow: root, console, harness() -> HarnessConfig, folder(ticket_id) -> Path.\n- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts, whose tickets each have done: bool).\n- EfficiencyReportWriting of hscaffold.module.rule.efficiency.writing.writing (async write(phase: str) -> ExitCode).\n- PhaseGraphDrawingFactory of hscaffold.module.ticket.phase.drawing.factory.factory (PhaseGraphDrawingFactory(root, phase, development_branch, command).create() -> PhaseGraphDrawing, whose execute() draws and commits, with attributes folders: List[str], changed: bool, commit: Optional[str]; BRANCH = \"feature/code-graphs-{phase}\" with the phase lowercased).\n- SETicketPhaseNotDone, SETicketPhaseGraphFailed and SETicketPhasePublishFailed of hscaffold.module.ticket.phase.exception.\n\nModule hscaffold.module.ticket.phase.end.end: class PhaseEnd(TicketFlow).\nClassVars:\n- DRAWN_LINE: ClassVar[str] = \"Drew the code graphs of {count} folders on {branch}, commit {commit}.\"\n- UNCHANGED_LINE: ClassVar[str] = \"The code graphs of {phase} are up to date: nothing to commit.\"\ndef __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, writing: Optional[EfficiencyReportWriting] = None, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None. command is the draw command handed to the factory, PhaseGraphDrawing.DRAW_COMMAND when None.\nPublic methods:\n- async def end_phase(self, phase: str) -> ExitCode:\n  1. facts = await reader.read(phase). A ticket with done False raises SETicketPhaseNotDone, and nothing is drawn or written.\n  2. config = self.harness(). drawing = PhaseGraphDrawingFactory(root, facts.phase, <the development branch of config's git section>, command).create(), then await drawing.execute().\n  3. Prints DRAWN_LINE when drawing.changed, else UNCHANGED_LINE.\n  4. Returns await writing.write(facts.phase).\n  SETicketPhaseGraphFailed and SETicketPhasePublishFailed propagate before the writing runs.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Tests of the timing recorded by each task worker",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/worker/test_worker.py"
    ],
    "brief": "Extend the tests of `TaskWorker`, in the existing `tests/module/ticket/run/worker/test_worker.py`, with the timing each worker now records. Each agent run leaves one row in the Timings section of the ticket's PROGRESS.md, with its start, end and tokens per model, or `not known` when the tool reports none. The specifications are:\n- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criteria 1 to 4;\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);\n- TICKET.md acceptance criteria 1 and 2.\n\nRead the existing tests and their stand-ins first (tests/module/ticket/run/helpers.py and stand_in_worker.py), and reuse them without changing them. Add tests to the existing `TestTaskWorker` class:\n- a done task with an adapter output of tokens `{\"model-a\": 120}` leaves one row whose tokens read `model-a: 120`, whose task and agent are the task's, and whose started is not after ended;\n- an output without tokens leaves `not known`;\n- a failed agent (`SEAgentRunError` or a failed status) still leaves one row with `not known`;\n- two workers of the same task leave two rows with different call ids;\n- `worker.call` equals the recorded call;\n- a worker without a worktree records nothing.\n\nRead the rows back with `TicketTimings(<root>/docs/tickets/<ID>).calls()`. Keep every existing test passing. Use `asyncio.run` and no mocks.\n\nInterface (the tests and the code meet on it): Uses AgentCall of hscaffold.model.module.ticket.timing.call.call (call_id, task, agent, started, ended, tokens: Optional[Dict[str, int]], duration_s), and TicketTimings of hscaffold.module.ticket.timing.timing (TicketTimings(folder), record(call) -> bool, calls() -> List[AgentCall]). The ticket folder is root / \"docs\" / \"tickets\" / ticket_id, from TicketFlow.TICKETS_FOLDER of hscaffold.module.ticket.flow.\n\nChange to hscaffold.module.ticket.run.worker.worker.TaskWorker: the constructor signature is unchanged.\n- New attribute call: Optional[AgentCall], None in __init__.\n- In async run(), when the worktree exists:\n  - started = datetime.now(UTC) is taken just before the agent runs (_agent), and ended = datetime.now(UTC) just after it returns or raises SEAgentRunError.\n  - Then self.call = AgentCall(call_id=f\"{task.id}@{started:%Y%m%dT%H%M%S%fZ}\", task=task.id, agent=task.agent, started=started.replace(microsecond=0), ended=ended.replace(microsecond=0), tokens=<outcome.output.tokens when the agent gave a result, else None>).\n  - The call is recorded with TicketTimings(<ticket folder>).record(self.call) before the outcome is handled, so a done, blocked or failed task each leaves exactly one row.\n- Without a worktree, no call is made or recorded. Every other behaviour of run(), initialize() and close() is unchanged.",
    "done_when": "`uv run ruff check tests/module/ticket/run/worker/test_worker.py` passes, and `uv run pytest tests/module/ticket/run/worker -n 2` fails only on the new tests, for want of `TaskWorker.call`, `AgentCall` and `TicketTimings`.",
    "interface": "Uses AgentCall of hscaffold.model.module.ticket.timing.call.call (call_id, task, agent, started, ended, tokens: Optional[Dict[str, int]], duration_s), and TicketTimings of hscaffold.module.ticket.timing.timing (TicketTimings(folder), record(call) -> bool, calls() -> List[AgentCall]). The ticket folder is root / \"docs\" / \"tickets\" / ticket_id, from TicketFlow.TICKETS_FOLDER of hscaffold.module.ticket.flow.\n\nChange to hscaffold.module.ticket.run.worker.worker.TaskWorker: the constructor signature is unchanged.\n- New attribute call: Optional[AgentCall], None in __init__.\n- In async run(), when the worktree exists:\n  - started = datetime.now(UTC) is taken just before the agent runs (_agent), and ended = datetime.now(UTC) just after it returns or raises SEAgentRunError.\n  - Then self.call = AgentCall(call_id=f\"{task.id}@{started:%Y%m%dT%H%M%S%fZ}\", task=task.id, agent=task.agent, started=started.replace(microsecond=0), ended=ended.replace(microsecond=0), tokens=<outcome.output.tokens when the agent gave a result, else None>).\n  - The call is recorded with TicketTimings(<ticket folder>).record(self.call) before the outcome is handled, so a done, blocked or failed task each leaves exactly one row.\n- Without a worktree, no call is made or recorded. Every other behaviour of run(), initialize() and close() is unchanged.",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Tests of the integration refusing code graphs",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/integration/test_integration.py"
    ],
    "brief": "Extend the tests of `TicketIntegration`, in the existing `tests/module/ticket/run/integration/test_integration.py`, so that a hand-off holding a code graph (a path under a `.graphify` folder) is refused, even when its task owns the path. No ticket step writes a code graph and no ticket's commit holds one. The specifications are:\n- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md);\n- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md);\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);\n- TICKET.md acceptance criterion 5.\n\nRead the existing tests and their fixtures first, and reuse them. Add tests to the existing `TestTicketIntegration` class:\n- a task whose plan files and hand-off include `src/a/.graphify/graph.svg` is refused: `integrate` returns it with `['src/a/.graphify/graph.svg']`, its hand-off is removed, no `.graphify` file is written in the main checkout, and the events of PROGRESS.md hold the `GRAPH_EVENT` text;\n- another task of the same call without a graph is integrated as before;\n- a task with no hand-off is passed on unchanged.\n\nKeep every existing test passing. Use `asyncio.run`, real Git, and no mocks.\n\nInterface (the tests and the code meet on it): Uses CodeGraphPath of hscaffold.module.ticket.phase.graph.graph (FOLDER = \".graphify\", is_graph(path: str) -> bool, graph_paths(paths: Sequence[str]) -> List[str]).\n\nChange to hscaffold.module.ticket.run.integration.integration.TicketIntegration: the constructor signature is unchanged.\n- New ClassVar GRAPH_EVENT: ClassVar[str] = \"{task} handed off the code graphs {paths}, refused: no ticket step writes a code graph\". paths is joined by \", \".\n- New attribute graphs: CodeGraphPath, built in __init__ with no logger passed.\n- async integrate(task_ids: List[str]) -> Dict[str, List[str]]: before the engine integrates, each pending task whose hand-off exists (await self.handoffs.load(task_id)) and whose files hold paths that graphs.is_graph accepts is refused:\n  - it is left out of the tasks handed to self.handoffs.integrate;\n  - refused[task_id] = graphs.graph_paths(files);\n  - its hand-off is removed with await self.handoffs.remove(task_id);\n  - progress.add_event(GRAPH_EVENT.format(...)) is written;\n  - a WARNING is logged.\n  A task with no hand-off, or none of whose files is a graph, goes on as before. The return value and every other behaviour are unchanged.",
    "done_when": "`uv run ruff check tests/module/ticket/run/integration/test_integration.py` passes, and `uv run pytest tests/module/ticket/run/integration -n 2` fails only on the new tests, for want of the graph refusal.",
    "interface": "Uses CodeGraphPath of hscaffold.module.ticket.phase.graph.graph (FOLDER = \".graphify\", is_graph(path: str) -> bool, graph_paths(paths: Sequence[str]) -> List[str]).\n\nChange to hscaffold.module.ticket.run.integration.integration.TicketIntegration: the constructor signature is unchanged.\n- New ClassVar GRAPH_EVENT: ClassVar[str] = \"{task} handed off the code graphs {paths}, refused: no ticket step writes a code graph\". paths is joined by \", \".\n- New attribute graphs: CodeGraphPath, built in __init__ with no logger passed.\n- async integrate(task_ids: List[str]) -> Dict[str, List[str]]: before the engine integrates, each pending task whose hand-off exists (await self.handoffs.load(task_id)) and whose files hold paths that graphs.is_graph accepts is refused:\n  - it is left out of the tasks handed to self.handoffs.integrate;\n  - refused[task_id] = graphs.graph_paths(files);\n  - its hand-off is removed with await self.handoffs.remove(task_id);\n  - progress.add_event(GRAPH_EVENT.format(...)) is written;\n  - a WARNING is logged.\n  A task with no hand-off, or none of whose files is a graph, goes on as before. The return value and every other behaviour are unchanged.",
    "wave": 1
  },
  {
    "id": "K13",
    "title": "AgentCall model",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/timing/__init__.py",
      "src/hscaffold/model/module/ticket/timing/call/__init__.py",
      "src/hscaffold/model/module/ticket/timing/call/call.py",
      "src/hscaffold/model/module/ticket/timing/call/exception/__init__.py",
      "src/hscaffold/model/module/ticket/timing/call/exception/agent_call_exceptions.py"
    ],
    "brief": "Write the Pydantic model `AgentCall` and its exceptions, exactly as the interface pins them, so that the tests of K01 (tests/model/module/ticket/timing/call/test_call.py) pass. The model is one agent call of a ticket run: start and end in UTC, and tokens per model with `None` meaning not known. Specification: REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criteria 1 to 3. Also UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md). Layout and layers (D54, D37): docs/specs/03-technical/repository-layout.md.\n\nModel it on `JournalTask` of `src/hscaffold/model/engine/orchestrator/run/journal/task/task.py`: kebab-case aliases, time validators, an `after` model validator. Follow AGENT.md:\n- a model never logs;\n- it imports only `hscaffold.model` and `hscaffold.core.exception`;\n- Google docstrings with every attribute listed;\n- messages written as `Invalid <field>: {value!r}.` and `Must be ...`;\n- the exceptions in one grouped file, its base first, re-exported by a sorted `__all__`.\nRun `uv run ruff format` on the files you edit.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.ticket.timing.call.call: class AgentCall(BaseModel).\nmodel_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True): keys are kebab-case (call-id).\nFields, each with Field(description=...) and a @field_validator(mode=\"before\") named validate_<field> that raises its own exception:\n- call_id: str, required. A stripped non-empty string, else SEAgentCallInvalidCallId.\n- task: str, required. A stripped non-empty string, else SEAgentCallInvalidTask.\n- agent: str, required. A stripped non-empty string with no whitespace inside (an agent kind value such as \"implementer\"), else SEAgentCallInvalidAgent.\n- started: datetime, required. A timezone-aware datetime or a timezone-aware ISO 8601 string, converted to UTC, else SEAgentCallInvalidStarted.\n- ended: datetime, required. Same rule, else SEAgentCallInvalidEnded.\n- tokens: Optional[Dict[str, int]] = None. None means not known. Otherwise a dict of stripped non-empty model names to int >= 0, bool refused, else SEAgentCallInvalidTokens. An empty dict stays {}.\n@model_validator(mode=\"after\") validate_times: ended earlier than started raises SEAgentCallEndedBeforeStarted.\n@property duration_s -> float: (ended - started).total_seconds().\nExceptions: package hscaffold.model.module.ticket.timing.call.exception re-exports, in a sorted __all__, the classes of agent_call_exceptions.py:\n- SEInvalidAgentCallException(SEInvalidModelException), with SEInvalidModelException from hscaffold.core.exception;\n- SEAgentCallEndedBeforeStarted, SEAgentCallInvalidAgent, SEAgentCallInvalidCallId, SEAgentCallInvalidEnded, SEAgentCallInvalidStarted, SEAgentCallInvalidTask and SEAgentCallInvalidTokens, all subclasses of SEInvalidAgentCallException.\nEach is raised as Exc(cause: str, action: str), like the other model exceptions.",
    "done_when": "`uv run pytest tests/model/module/ticket/timing -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/ticket/timing` prints nothing.",
    "interface": "Module hscaffold.model.module.ticket.timing.call.call: class AgentCall(BaseModel).\nmodel_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True): keys are kebab-case (call-id).\nFields, each with Field(description=...) and a @field_validator(mode=\"before\") named validate_<field> that raises its own exception:\n- call_id: str, required. A stripped non-empty string, else SEAgentCallInvalidCallId.\n- task: str, required. A stripped non-empty string, else SEAgentCallInvalidTask.\n- agent: str, required. A stripped non-empty string with no whitespace inside (an agent kind value such as \"implementer\"), else SEAgentCallInvalidAgent.\n- started: datetime, required. A timezone-aware datetime or a timezone-aware ISO 8601 string, converted to UTC, else SEAgentCallInvalidStarted.\n- ended: datetime, required. Same rule, else SEAgentCallInvalidEnded.\n- tokens: Optional[Dict[str, int]] = None. None means not known. Otherwise a dict of stripped non-empty model names to int >= 0, bool refused, else SEAgentCallInvalidTokens. An empty dict stays {}.\n@model_validator(mode=\"after\") validate_times: ended earlier than started raises SEAgentCallEndedBeforeStarted.\n@property duration_s -> float: (ended - started).total_seconds().\nExceptions: package hscaffold.model.module.ticket.timing.call.exception re-exports, in a sorted __all__, the classes of agent_call_exceptions.py:\n- SEInvalidAgentCallException(SEInvalidModelException), with SEInvalidModelException from hscaffold.core.exception;\n- SEAgentCallEndedBeforeStarted, SEAgentCallInvalidAgent, SEAgentCallInvalidCallId, SEAgentCallInvalidEnded, SEAgentCallInvalidStarted, SEAgentCallInvalidTask and SEAgentCallInvalidTokens, all subclasses of SEInvalidAgentCallException.\nEach is raised as Exc(cause: str, action: str), like the other model exceptions.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "Efficiency report models and enums",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/module/rule/efficiency/__init__.py",
      "src/hscaffold/model/module/rule/efficiency/enums.py",
      "src/hscaffold/model/module/rule/efficiency/ticket/__init__.py",
      "src/hscaffold/model/module/rule/efficiency/ticket/ticket.py",
      "src/hscaffold/model/module/rule/efficiency/ticket/exception/__init__.py",
      "src/hscaffold/model/module/rule/efficiency/ticket/exception/ticket_facts_exceptions.py",
      "src/hscaffold/model/module/rule/efficiency/phase/__init__.py",
      "src/hscaffold/model/module/rule/efficiency/phase/phase.py",
      "src/hscaffold/model/module/rule/efficiency/phase/exception/__init__.py",
      "src/hscaffold/model/module/rule/efficiency/phase/exception/phase_facts_exceptions.py",
      "src/hscaffold/model/module/rule/efficiency/finding/__init__.py",
      "src/hscaffold/model/module/rule/efficiency/finding/finding.py",
      "src/hscaffold/model/module/rule/efficiency/finding/exception/__init__.py",
      "src/hscaffold/model/module/rule/efficiency/finding/exception/efficiency_finding_exceptions.py"
    ],
    "brief": "Write the efficiency report's enums and models (`TicketFacts`, `PhaseFacts`, `EfficiencyFinding`) with their grouped exceptions, exactly as the interface pins them, so that the tests of K02 (tests/model/module/rule/efficiency/) pass. The specifications are:\n- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md): the sections in order and the lever priorities;\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): `not known` facts, and findings naming the section and the line;\n- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md).\nLayout: docs/specs/03-technical/repository-layout.md.\n\nFollow AGENT.md, Models (D37) and Data names (D38):\n- the enum values are kebab-case;\n- `@unique` on each enum, members listed under `Attributes:`;\n- the classes of `enums.py` sorted by name;\n- models never log and import only `hscaffold.model` and `hscaffold.core.exception`;\n- each field validator raises its own exception;\n- the exception files have their base first and are re-exported by a sorted `__all__`.\nRun `uv run ruff format` on the files you edit.\n\nInterface (the tests and the code meet on it): Enums, module hscaffold.model.module.rule.efficiency.enums (classes sorted by name, each @unique):\n- EfficiencySection(StrEnum), members declared in report order: AT_A_GLANCE=\"at-a-glance\", TIME=\"time\", TOKENS=\"tokens\", REWORK=\"rework\", GAPS=\"gaps\", PERSON_LOAD=\"person-load\", LEVERS=\"levers\", SOURCES=\"sources\".\n- LeverPriority(StrEnum): BEFORE_NEXT_PHASE=\"before-next-phase\", DURING_PHASE=\"during-phase\", WHEN_CONVENIENT=\"when-convenient\".\n\nEvery model below uses model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True). Each field has Field(description=...) and a mode=\"before\" validator validate_<field> that raises its own exception.\n\nModule hscaffold.model.module.rule.efficiency.ticket.ticket: class TicketFacts(BaseModel).\n- ticket: str, required. Matches ^T\\d+\\.\\d{2}$ after strip, else SETicketFactsInvalidTicket.\n- done: bool, required. A real bool, else SETicketFactsInvalidDone.\n- calls: int = 0. None gives 0. An int >= 0 with bool refused, else SETicketFactsInvalidCalls.\n- agent_time_s: Optional[int] = None. Whole seconds, None meaning not known. An int >= 0 with bool refused, else SETicketFactsInvalidAgentTimeS.\n- tokens: Optional[Dict[str, Dict[str, int]]] = None. Agent kind -> model -> tokens, None meaning not known. Non-empty stripped keys and ints >= 0 with bool refused, else SETicketFactsInvalidTokens.\n- events: List[str] = []. The event texts of the ticket's PROGRESS.md. None gives []. Each a non-empty string, else SETicketFactsInvalidEvents.\n- pull_request_open_s: Optional[int] = None. An int >= 0 with bool refused, else SETicketFactsInvalidPullRequestOpenS.\nPackage hscaffold.model.module.rule.efficiency.ticket.exception re-exports, in a sorted __all__, the classes of ticket_facts_exceptions.py: SEInvalidTicketFactsException(SEInvalidModelException), SETicketFactsInvalidAgentTimeS, SETicketFactsInvalidCalls, SETicketFactsInvalidDone, SETicketFactsInvalidEvents, SETicketFactsInvalidPullRequestOpenS, SETicketFactsInvalidTicket and SETicketFactsInvalidTokens.\n\nModule hscaffold.model.module.rule.efficiency.phase.phase: class PhaseFacts(BaseModel).\n- phase: str, required. Matches ^P\\d+$ after strip, else SEPhaseFactsInvalidPhase.\n- tickets: List[TicketFacts], required. A list of TicketFacts or mappings, else SEPhaseFactsInvalidTickets. Two entries with the same ticket raise SEPhaseFactsDuplicateTicket.\n- host_available: bool = False. None gives False. A real bool, else SEPhaseFactsInvalidHostAvailable.\nPackage hscaffold.model.module.rule.efficiency.phase.exception re-exports the classes of phase_facts_exceptions.py: SEInvalidPhaseFactsException(SEInvalidModelException), SEPhaseFactsDuplicateTicket, SEPhaseFactsInvalidHostAvailable, SEPhaseFactsInvalidPhase and SEPhaseFactsInvalidTickets.\n\nModule hscaffold.model.module.rule.efficiency.finding.finding: class EfficiencyFinding(BaseModel).\n- section: Optional[EfficiencySection] = None, None meaning the report as a whole. An enum member or its value, else SEEfficiencyFindingInvalidSection.\n- line: int = 0. The 1-based line, 0 meaning no line. None gives 0. An int >= 0 with bool refused, else SEEfficiencyFindingInvalidLine.\n- subject: str, required. The figure, lever, heading or placeholder named. Stripped and non-empty, else SEEfficiencyFindingInvalidSubject.\n- message: str, required. Stripped and non-empty, else SEEfficiencyFindingInvalidMessage.\nPackage hscaffold.model.module.rule.efficiency.finding.exception re-exports the classes of efficiency_finding_exceptions.py: SEInvalidEfficiencyFindingException(SEInvalidModelException), SEEfficiencyFindingInvalidLine, SEEfficiencyFindingInvalidMessage, SEEfficiencyFindingInvalidSection and SEEfficiencyFindingInvalidSubject.\n\nSEInvalidModelException comes from hscaffold.core.exception. Every exception is raised as Exc(cause: str, action: str).",
    "done_when": "`uv run pytest tests/model/module/rule/efficiency -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/rule/efficiency` prints nothing.",
    "interface": "Enums, module hscaffold.model.module.rule.efficiency.enums (classes sorted by name, each @unique):\n- EfficiencySection(StrEnum), members declared in report order: AT_A_GLANCE=\"at-a-glance\", TIME=\"time\", TOKENS=\"tokens\", REWORK=\"rework\", GAPS=\"gaps\", PERSON_LOAD=\"person-load\", LEVERS=\"levers\", SOURCES=\"sources\".\n- LeverPriority(StrEnum): BEFORE_NEXT_PHASE=\"before-next-phase\", DURING_PHASE=\"during-phase\", WHEN_CONVENIENT=\"when-convenient\".\n\nEvery model below uses model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True). Each field has Field(description=...) and a mode=\"before\" validator validate_<field> that raises its own exception.\n\nModule hscaffold.model.module.rule.efficiency.ticket.ticket: class TicketFacts(BaseModel).\n- ticket: str, required. Matches ^T\\d+\\.\\d{2}$ after strip, else SETicketFactsInvalidTicket.\n- done: bool, required. A real bool, else SETicketFactsInvalidDone.\n- calls: int = 0. None gives 0. An int >= 0 with bool refused, else SETicketFactsInvalidCalls.\n- agent_time_s: Optional[int] = None. Whole seconds, None meaning not known. An int >= 0 with bool refused, else SETicketFactsInvalidAgentTimeS.\n- tokens: Optional[Dict[str, Dict[str, int]]] = None. Agent kind -> model -> tokens, None meaning not known. Non-empty stripped keys and ints >= 0 with bool refused, else SETicketFactsInvalidTokens.\n- events: List[str] = []. The event texts of the ticket's PROGRESS.md. None gives []. Each a non-empty string, else SETicketFactsInvalidEvents.\n- pull_request_open_s: Optional[int] = None. An int >= 0 with bool refused, else SETicketFactsInvalidPullRequestOpenS.\nPackage hscaffold.model.module.rule.efficiency.ticket.exception re-exports, in a sorted __all__, the classes of ticket_facts_exceptions.py: SEInvalidTicketFactsException(SEInvalidModelException), SETicketFactsInvalidAgentTimeS, SETicketFactsInvalidCalls, SETicketFactsInvalidDone, SETicketFactsInvalidEvents, SETicketFactsInvalidPullRequestOpenS, SETicketFactsInvalidTicket and SETicketFactsInvalidTokens.\n\nModule hscaffold.model.module.rule.efficiency.phase.phase: class PhaseFacts(BaseModel).\n- phase: str, required. Matches ^P\\d+$ after strip, else SEPhaseFactsInvalidPhase.\n- tickets: List[TicketFacts], required. A list of TicketFacts or mappings, else SEPhaseFactsInvalidTickets. Two entries with the same ticket raise SEPhaseFactsDuplicateTicket.\n- host_available: bool = False. None gives False. A real bool, else SEPhaseFactsInvalidHostAvailable.\nPackage hscaffold.model.module.rule.efficiency.phase.exception re-exports the classes of phase_facts_exceptions.py: SEInvalidPhaseFactsException(SEInvalidModelException), SEPhaseFactsDuplicateTicket, SEPhaseFactsInvalidHostAvailable, SEPhaseFactsInvalidPhase and SEPhaseFactsInvalidTickets.\n\nModule hscaffold.model.module.rule.efficiency.finding.finding: class EfficiencyFinding(BaseModel).\n- section: Optional[EfficiencySection] = None, None meaning the report as a whole. An enum member or its value, else SEEfficiencyFindingInvalidSection.\n- line: int = 0. The 1-based line, 0 meaning no line. None gives 0. An int >= 0 with bool refused, else SEEfficiencyFindingInvalidLine.\n- subject: str, required. The figure, lever, heading or placeholder named. Stripped and non-empty, else SEEfficiencyFindingInvalidSubject.\n- message: str, required. Stripped and non-empty, else SEEfficiencyFindingInvalidMessage.\nPackage hscaffold.model.module.rule.efficiency.finding.exception re-exports the classes of efficiency_finding_exceptions.py: SEInvalidEfficiencyFindingException(SEInvalidModelException), SEEfficiencyFindingInvalidLine, SEEfficiencyFindingInvalidMessage, SEEfficiencyFindingInvalidSection and SEEfficiencyFindingInvalidSubject.\n\nSEInvalidModelException comes from hscaffold.core.exception. Every exception is raised as Exc(cause: str, action: str).",
    "wave": 2
  },
  {
    "id": "K19",
    "title": "Code graph path and the phase error family",
    "agent": "implementer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "src/hscaffold/module/ticket/phase/__init__.py",
      "src/hscaffold/module/ticket/phase/graph/__init__.py",
      "src/hscaffold/module/ticket/phase/graph/graph.py",
      "src/hscaffold/module/ticket/phase/exception/__init__.py",
      "src/hscaffold/module/ticket/phase/exception/ticket_phase_errors.py"
    ],
    "brief": "Write `CodeGraphPath` and the phase error family, exactly as the interface pins them, so that the tests of K08 (tests/module/ticket/phase/graph/ and exception/) pass. `CodeGraphPath` tells a code graph path (any path with a `.graphify` segment, with POSIX or Windows separators) from the rest, so that no ticket step writes or commits a code graph. The specifications are:\n- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md);\n- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md);\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md).\n\nModel the error file on src/hscaffold/module/ticket/group/exception/ticket_group_errors.py. Follow AGENT.md:\n- one-line predicates stay silent, and other methods log at DEBUG;\n- Google docstrings;\n- banners.\nRun `uv run ruff format` on the files you edit.\n\nInterface (the tests and the code meet on it): Errors: package hscaffold.module.ticket.phase.exception re-exports, in a sorted __all__, the classes of ticket_phase_errors.py. Each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Exc(cause: str, action: str):\n- SETicketPhaseError(SETicketError), with SETicketError from hscaffold.module.ticket.exception;\n- SETicketPhaseGraphFailed(SETicketPhaseError);\n- SETicketPhaseNotDone(SETicketPhaseError);\n- SETicketPhasePublishFailed(SETicketPhaseError).\n\nModule hscaffold.module.ticket.phase.graph.graph: class CodeGraphPath (no base class).\nClassVars: FOLDER: ClassVar[str] = \".graphify\".\ndef __init__(self, logger: Optional[Logger] = None) -> None\nPublic methods:\n- def is_graph(self, path: str) -> bool: True when a segment of the path, split on \"/\" and \"\\\\\", equals FOLDER exactly.\n- def graph_paths(self, paths: Sequence[str]) -> List[str]: the paths is_graph accepts, in their order.",
    "done_when": "`uv run pytest tests/module/ticket/phase/graph tests/module/ticket/phase/exception -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/phase` prints nothing.",
    "interface": "Errors: package hscaffold.module.ticket.phase.exception re-exports, in a sorted __all__, the classes of ticket_phase_errors.py. Each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Exc(cause: str, action: str):\n- SETicketPhaseError(SETicketError), with SETicketError from hscaffold.module.ticket.exception;\n- SETicketPhaseGraphFailed(SETicketPhaseError);\n- SETicketPhaseNotDone(SETicketPhaseError);\n- SETicketPhasePublishFailed(SETicketPhaseError).\n\nModule hscaffold.module.ticket.phase.graph.graph: class CodeGraphPath (no base class).\nClassVars: FOLDER: ClassVar[str] = \".graphify\".\ndef __init__(self, logger: Optional[Logger] = None) -> None\nPublic methods:\n- def is_graph(self, path: str) -> bool: True when a segment of the path, split on \"/\" and \"\\\\\", equals FOLDER exactly.\n- def graph_paths(self, paths: Sequence[str]) -> List[str]: the paths is_graph accepts, in their order.",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "TicketTimings: the timings and tokens section of PROGRESS.md",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/ticket/timing/__init__.py",
      "src/hscaffold/module/ticket/timing/timing.py",
      "src/hscaffold/module/ticket/timing/exception/__init__.py",
      "src/hscaffold/module/ticket/timing/exception/ticket_timing_errors.py"
    ],
    "brief": "Write `TicketTimings` and its error family, exactly as the interface pins them, so that the tests of K03 (tests/module/ticket/timing/) pass. It keeps each agent call of a ticket's runs as one row of a Timings section of PROGRESS.md, with a totals table per agent:\n- a call id already recorded is never written again;\n- `not known` is never replaced by an estimate;\n- the rows of an earlier run are kept.\n\nThe specifications are:\n- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criteria 1 to 5;\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);\n- TICKET.md acceptance criteria 1 and 2.\n\nModel the reading and writing of sections on `TicketProgressFile` of `src/hscaffold/module/ticket/progress/progress.py`: headings compared by words with `DocumentHeading`, and every other line kept. Do not change that file. Follow AGENT.md:\n- the logger as last constructor argument;\n- lazy log arguments, `ERROR` logged before each raise;\n- no ticket text logged, only counts and paths;\n- Google docstrings;\n- banners, with sync methods before async ones.\nRun `uv run ruff format` on the files you edit.\n\nInterface (the tests and the code meet on it): Uses AgentCall of hscaffold.model.module.ticket.timing.call.call. Its fields are call_id: str, task: str, agent: str, started: datetime (UTC), ended: datetime (UTC) and tokens: Optional[Dict[str, int]] (None meaning not known), with the property duration_s -> float.\n\nModule hscaffold.module.ticket.timing.timing: class TicketTimings (no base class).\nClassVars:\n- FILE_NAME: ClassVar[str] = \"PROGRESS.md\"\n- HEADING: ClassVar[str] = \"## Timings\"\n- NOT_KNOWN: ClassVar[str] = \"not known\"\n- MOMENT_FORMAT: ClassVar[str] = \"%Y-%m-%dT%H:%M:%SZ\"\n- CALLS_HEADER: ClassVar[str] = \"| Call | Task | Agent | Started | Ended | Duration (s) | Tokens |\"\n- TOTALS_HEADER: ClassVar[str] = \"| Agent | Calls | Duration (s) | Tokens |\"\ndef __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None, with TextFile from hscaffold.core.file.text.text. Attributes: folder, path (folder / FILE_NAME), text_file and logger.\nPublic methods:\n- def calls(self) -> List[AgentCall]: the calls of the section, in file order. [] when the file or the section is absent. The section runs from the line whose words equal HEADING (compared with DocumentHeading().same of hscaffold.module.document.heading.heading, so an icon is allowed) to the next line starting with \"## \". Raises SETicketTimingUnreadable when a row of the calls table cannot be read back into an AgentCall.\n- def totals(self, calls: Sequence[AgentCall]) -> Dict[str, Optional[Dict[str, int]]]: agent -> model -> summed tokens, with agents in sorted order. An agent is None (not known) as soon as one of its calls has tokens None.\n- def durations(self, calls: Sequence[AgentCall]) -> Dict[str, int]: agent -> sum of int(call.duration_s), with agents in sorted order.\n- def section(self, calls: Sequence[AgentCall]) -> str: the section text, ending with one LF, made of:\n  - HEADING, then a blank line, then CALLS_HEADER, then the separator \"| --- | --- | --- | --- | --- | --- | --- |\";\n  - one row per call, sorted by (started, call_id): \"| <call_id> | <task> | <agent> | <started in MOMENT_FORMAT> | <ended in MOMENT_FORMAT> | <int(duration_s)> | <tokens cell> |\";\n  - a blank line, then TOTALS_HEADER, then the separator \"| --- | --- | --- | --- |\";\n  - one row per agent, sorted: \"| <agent> | <number of calls> | <durations()[agent]> | <tokens cell of totals()[agent]> |\".\n  The tokens cell is NOT_KNOWN for None, \"0\" for {}, and otherwise \"<model>: <count>\" for each model sorted by name, joined by \", \".\n- def record(self, call: AgentCall) -> bool:\n  - When a recorded call has the same call_id, returns False and leaves the file unchanged.\n  - Otherwise stores the call with started and ended truncated to the whole second, and rewrites the section from every recorded call plus this one. When the file is absent, it is first created with TicketProgressFile(folder).create() of hscaffold.module.ticket.progress.progress. The section is replaced in place, or appended at the end after one blank line when absent, and every other line of the file is kept. Returns True.\nExceptions: package hscaffold.module.ticket.timing.exception re-exports, in a sorted __all__, the classes of ticket_timing_errors.py: SETicketTimingError(SETicketError), with SETicketError from hscaffold.module.ticket.exception, and SETicketTimingUnreadable(SETicketTimingError). Each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Exc(cause: str, action: str).",
    "done_when": "`uv run pytest tests/module/ticket/timing -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/timing` prints nothing.",
    "interface": "Uses AgentCall of hscaffold.model.module.ticket.timing.call.call. Its fields are call_id: str, task: str, agent: str, started: datetime (UTC), ended: datetime (UTC) and tokens: Optional[Dict[str, int]] (None meaning not known), with the property duration_s -> float.\n\nModule hscaffold.module.ticket.timing.timing: class TicketTimings (no base class).\nClassVars:\n- FILE_NAME: ClassVar[str] = \"PROGRESS.md\"\n- HEADING: ClassVar[str] = \"## Timings\"\n- NOT_KNOWN: ClassVar[str] = \"not known\"\n- MOMENT_FORMAT: ClassVar[str] = \"%Y-%m-%dT%H:%M:%SZ\"\n- CALLS_HEADER: ClassVar[str] = \"| Call | Task | Agent | Started | Ended | Duration (s) | Tokens |\"\n- TOTALS_HEADER: ClassVar[str] = \"| Agent | Calls | Duration (s) | Tokens |\"\ndef __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None, with TextFile from hscaffold.core.file.text.text. Attributes: folder, path (folder / FILE_NAME), text_file and logger.\nPublic methods:\n- def calls(self) -> List[AgentCall]: the calls of the section, in file order. [] when the file or the section is absent. The section runs from the line whose words equal HEADING (compared with DocumentHeading().same of hscaffold.module.document.heading.heading, so an icon is allowed) to the next line starting with \"## \". Raises SETicketTimingUnreadable when a row of the calls table cannot be read back into an AgentCall.\n- def totals(self, calls: Sequence[AgentCall]) -> Dict[str, Optional[Dict[str, int]]]: agent -> model -> summed tokens, with agents in sorted order. An agent is None (not known) as soon as one of its calls has tokens None.\n- def durations(self, calls: Sequence[AgentCall]) -> Dict[str, int]: agent -> sum of int(call.duration_s), with agents in sorted order.\n- def section(self, calls: Sequence[AgentCall]) -> str: the section text, ending with one LF, made of:\n  - HEADING, then a blank line, then CALLS_HEADER, then the separator \"| --- | --- | --- | --- | --- | --- | --- |\";\n  - one row per call, sorted by (started, call_id): \"| <call_id> | <task> | <agent> | <started in MOMENT_FORMAT> | <ended in MOMENT_FORMAT> | <int(duration_s)> | <tokens cell> |\";\n  - a blank line, then TOTALS_HEADER, then the separator \"| --- | --- | --- | --- |\";\n  - one row per agent, sorted: \"| <agent> | <number of calls> | <durations()[agent]> | <tokens cell of totals()[agent]> |\".\n  The tokens cell is NOT_KNOWN for None, \"0\" for {}, and otherwise \"<model>: <count>\" for each model sorted by name, joined by \", \".\n- def record(self, call: AgentCall) -> bool:\n  - When a recorded call has the same call_id, returns False and leaves the file unchanged.\n  - Otherwise stores the call with started and ended truncated to the whole second, and rewrites the section from every recorded call plus this one. When the file is absent, it is first created with TicketProgressFile(folder).create() of hscaffold.module.ticket.progress.progress. The section is replaced in place, or appended at the end after one blank line when absent, and every other line of the file is kept. Returns True.\nExceptions: package hscaffold.module.ticket.timing.exception re-exports, in a sorted __all__, the classes of ticket_timing_errors.py: SETicketTimingError(SETicketError), with SETicketError from hscaffold.module.ticket.exception, and SETicketTimingUnreadable(SETicketTimingError). Each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Exc(cause: str, action: str).",
    "wave": 3
  },
  {
    "id": "K20",
    "title": "Phase-end graph drawing runnable and its factory",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/ticket/phase/drawing/__init__.py",
      "src/hscaffold/module/ticket/phase/drawing/drawing.py",
      "src/hscaffold/module/ticket/phase/drawing/factory/__init__.py",
      "src/hscaffold/module/ticket/phase/drawing/factory/factory.py"
    ],
    "brief": "Write `PhaseGraphDrawing` (an AsyncRunnable) and `PhaseGraphDrawingFactory`, exactly as the interface pins them, so that the tests of K09 (tests/module/ticket/phase/drawing/) pass. When a phase ends, the runnable draws the code graph of every tracked README folder once. It works in a worktree beside the main checkout and commits only the `.graphify` paths on a branch of their own. A second run changes nothing, and the main checkout is never touched. The specifications are:\n- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md);\n- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md);\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);\n- TICKET.md acceptance criterion 6.\nTKT-27 applies: the clean tree lives beside the main checkout, and is removed even after a failure.\n\nRun Git through `GitProcess` (src/hscaffold/core/git/process/process.py). Start the draw command the way the other AsyncRunnables of the engine start a process: find how (search core/ and engine/ for `create_subprocess_exec`), and keep the `process-runnable`, `runnable-lifecycle` and `runnable-factory` convention rules. Model the factory on src/hscaffold/module/ticket/group/run/factory/factory.py.\n\nFollow AGENT.md:\n- `initialize`, `run` and `close` take no arguments;\n- `close` is safe after a failed `initialize`;\n- logging, with `ERROR` logged before each raise;\n- Google docstrings.\nRun `uv run ruff format` on the files you edit.\n\nInterface (the tests and the code meet on it): Uses:\n- CodeGraphPath of hscaffold.module.ticket.phase.graph.graph (is_graph(path) -> bool, graph_paths(paths) -> List[str]).\n- SETicketPhaseGraphFailed and SETicketPhasePublishFailed of hscaffold.module.ticket.phase.exception.\n- GitProcess of hscaffold.core.git.process.process (async call(arguments, cwd) -> str, raising SEGitError).\n- AsyncRunnable of hscaffold.core.runnable.asynchronous (initialize, run, close, execute).\n- RunnableFactory of hscaffold.core.runnable.factory.factory.\n\nModule hscaffold.module.ticket.phase.drawing.drawing: class PhaseGraphDrawing(AsyncRunnable).\nClassVars:\n- DRAW_COMMAND: ClassVar[Tuple[str, ...]] = (\"graphify\", \"update\", \"{folder}\", \"--force\")\n- BRANCH: ClassVar[str] = \"feature/code-graphs-{phase}\", formatted with the phase lowercased, as in feature/code-graphs-p5.\n- MESSAGE: ClassVar[str] = \"{phase}: draw the code graphs\"\n- FOLDER_SUFFIX: ClassVar[str] = \"-graphs\"\n- DRAW_TIMEOUT_S: ClassVar[int] = 600\ndef __init__(self, root: Path, phase: str, development_branch: str, command: Optional[Sequence[str]] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None.\nAttributes:\n- root, phase, development_branch and logger;\n- command: Tuple[str, ...], which is DRAW_COMMAND when None;\n- git;\n- worktree: Optional[Path] = None;\n- folders: List[str] = [];\n- changed: bool = False;\n- commit: Optional[str] = None.\nMethods:\n- async def initialize(self) -> None: adds a detached Git worktree at root.parent / (root.name + FOLDER_SUFFIX), at the branch BRANCH when it exists, else at development_branch. A Git failure raises SETicketPhasePublishFailed.\n- async def run(self) -> None:\n  1. folders = the folders of every README.md that git ls-files lists in the worktree, as POSIX paths relative to it (\".\" for the top), leaving out any under a folder whose name starts with \".\". Sorted.\n  2. Runs self.command once per folder, cwd the worktree, every \"{folder}\" item replaced by the folder. A missing executable, a non-zero exit or a time-out beyond DRAW_TIMEOUT_S raises SETicketPhaseGraphFailed.\n  3. Reads git status --porcelain --untracked-files=all and keeps only the paths CodeGraphPath.is_graph accepts. With none, changed stays False and nothing is committed.\n  4. Otherwise puts the worktree on BRANCH (created there when absent), stages exactly those paths, commits them with MESSAGE.format(phase=phase), and sets commit to the new HEAD and changed to True.\n  Any Git failure raises SETicketPhasePublishFailed. It never pushes, and never changes the main checkout's branch, index or files.\n- async def close(self) -> None: removes the worktree (git worktree remove --force) and sets worktree to None. Safe when none was created, and after a failure.\n\nModule hscaffold.module.ticket.phase.drawing.factory.factory: class PhaseGraphDrawingFactory(RunnableFactory[PhaseGraphDrawing]).\ndef __init__(self, root: Path, phase: str, development_branch: str, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\ndef create(self) -> PhaseGraphDrawing: builds it with these arguments, never passing a logger.",
    "done_when": "`uv run pytest tests/module/ticket/phase/drawing -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/phase` prints nothing.",
    "interface": "Uses:\n- CodeGraphPath of hscaffold.module.ticket.phase.graph.graph (is_graph(path) -> bool, graph_paths(paths) -> List[str]).\n- SETicketPhaseGraphFailed and SETicketPhasePublishFailed of hscaffold.module.ticket.phase.exception.\n- GitProcess of hscaffold.core.git.process.process (async call(arguments, cwd) -> str, raising SEGitError).\n- AsyncRunnable of hscaffold.core.runnable.asynchronous (initialize, run, close, execute).\n- RunnableFactory of hscaffold.core.runnable.factory.factory.\n\nModule hscaffold.module.ticket.phase.drawing.drawing: class PhaseGraphDrawing(AsyncRunnable).\nClassVars:\n- DRAW_COMMAND: ClassVar[Tuple[str, ...]] = (\"graphify\", \"update\", \"{folder}\", \"--force\")\n- BRANCH: ClassVar[str] = \"feature/code-graphs-{phase}\", formatted with the phase lowercased, as in feature/code-graphs-p5.\n- MESSAGE: ClassVar[str] = \"{phase}: draw the code graphs\"\n- FOLDER_SUFFIX: ClassVar[str] = \"-graphs\"\n- DRAW_TIMEOUT_S: ClassVar[int] = 600\ndef __init__(self, root: Path, phase: str, development_branch: str, command: Optional[Sequence[str]] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None.\nAttributes:\n- root, phase, development_branch and logger;\n- command: Tuple[str, ...], which is DRAW_COMMAND when None;\n- git;\n- worktree: Optional[Path] = None;\n- folders: List[str] = [];\n- changed: bool = False;\n- commit: Optional[str] = None.\nMethods:\n- async def initialize(self) -> None: adds a detached Git worktree at root.parent / (root.name + FOLDER_SUFFIX), at the branch BRANCH when it exists, else at development_branch. A Git failure raises SETicketPhasePublishFailed.\n- async def run(self) -> None:\n  1. folders = the folders of every README.md that git ls-files lists in the worktree, as POSIX paths relative to it (\".\" for the top), leaving out any under a folder whose name starts with \".\". Sorted.\n  2. Runs self.command once per folder, cwd the worktree, every \"{folder}\" item replaced by the folder. A missing executable, a non-zero exit or a time-out beyond DRAW_TIMEOUT_S raises SETicketPhaseGraphFailed.\n  3. Reads git status --porcelain --untracked-files=all and keeps only the paths CodeGraphPath.is_graph accepts. With none, changed stays False and nothing is committed.\n  4. Otherwise puts the worktree on BRANCH (created there when absent), stages exactly those paths, commits them with MESSAGE.format(phase=phase), and sets commit to the new HEAD and changed to True.\n  Any Git failure raises SETicketPhasePublishFailed. It never pushes, and never changes the main checkout's branch, index or files.\n- async def close(self) -> None: removes the worktree (git worktree remove --force) and sets worktree to None. Safe when none was created, and after a failure.\n\nModule hscaffold.module.ticket.phase.drawing.factory.factory: class PhaseGraphDrawingFactory(RunnableFactory[PhaseGraphDrawing]).\ndef __init__(self, root: Path, phase: str, development_branch: str, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\ndef create(self) -> PhaseGraphDrawing: builds it with these arguments, never passing a logger.",
    "wave": 3
  },
  {
    "id": "K24",
    "title": "Ticket integration refuses code graphs",
    "agent": "implementer",
    "depends_on": [
      "K12",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/integration/integration.py"
    ],
    "brief": "Change `TicketIntegration` (src/hscaffold/module/ticket/run/integration/integration.py), exactly as the interface pins it, so that the tests of K12 (tests/module/ticket/run/integration/test_integration.py) pass. A hand-off holding a code graph is refused, even when its task owns the path. Its hand-off is removed, an event is written, and the other tasks integrate as before, so that no ticket step writes a code graph and no ticket's commit holds one. The specifications are:\n- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md);\n- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md);\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);\n- TICKET.md acceptance criterion 5.\n\nKeep the constructor and every other behaviour unchanged. Put the refusal in a private async helper under the Internal banner, after the sync helpers. List the new ClassVar and attribute under `Attributes:`. Log a WARNING per refused task with its id and the number of paths, never the paths' content. Follow AGENT.md.\nRun `uv run ruff format` on the file.\n\nInterface (the tests and the code meet on it): Uses CodeGraphPath of hscaffold.module.ticket.phase.graph.graph (FOLDER = \".graphify\", is_graph(path: str) -> bool, graph_paths(paths: Sequence[str]) -> List[str]).\n\nChange to hscaffold.module.ticket.run.integration.integration.TicketIntegration: the constructor signature is unchanged.\n- New ClassVar GRAPH_EVENT: ClassVar[str] = \"{task} handed off the code graphs {paths}, refused: no ticket step writes a code graph\". paths is joined by \", \".\n- New attribute graphs: CodeGraphPath, built in __init__ with no logger passed.\n- async integrate(task_ids: List[str]) -> Dict[str, List[str]]: before the engine integrates, each pending task whose hand-off exists (await self.handoffs.load(task_id)) and whose files hold paths that graphs.is_graph accepts is refused:\n  - it is left out of the tasks handed to self.handoffs.integrate;\n  - refused[task_id] = graphs.graph_paths(files);\n  - its hand-off is removed with await self.handoffs.remove(task_id);\n  - progress.add_event(GRAPH_EVENT.format(...)) is written;\n  - a WARNING is logged.\n  A task with no hand-off, or none of whose files is a graph, goes on as before. The return value and every other behaviour are unchanged.",
    "done_when": "`uv run pytest tests/module/ticket/run -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/run/integration` prints nothing.",
    "interface": "Uses CodeGraphPath of hscaffold.module.ticket.phase.graph.graph (FOLDER = \".graphify\", is_graph(path: str) -> bool, graph_paths(paths: Sequence[str]) -> List[str]).\n\nChange to hscaffold.module.ticket.run.integration.integration.TicketIntegration: the constructor signature is unchanged.\n- New ClassVar GRAPH_EVENT: ClassVar[str] = \"{task} handed off the code graphs {paths}, refused: no ticket step writes a code graph\". paths is joined by \", \".\n- New attribute graphs: CodeGraphPath, built in __init__ with no logger passed.\n- async integrate(task_ids: List[str]) -> Dict[str, List[str]]: before the engine integrates, each pending task whose hand-off exists (await self.handoffs.load(task_id)) and whose files hold paths that graphs.is_graph accepts is refused:\n  - it is left out of the tasks handed to self.handoffs.integrate;\n  - refused[task_id] = graphs.graph_paths(files);\n  - its hand-off is removed with await self.handoffs.remove(task_id);\n  - progress.add_event(GRAPH_EVENT.format(...)) is written;\n  - a WARNING is logged.\n  A task with no hand-off, or none of whose files is a graph, goes on as before. The return value and every other behaviour are unchanged.",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "Efficiency errors and the phase facts reader",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/rule/efficiency/__init__.py",
      "src/hscaffold/module/rule/efficiency/exception/__init__.py",
      "src/hscaffold/module/rule/efficiency/exception/efficiency_errors.py",
      "src/hscaffold/module/rule/efficiency/fact/__init__.py",
      "src/hscaffold/module/rule/efficiency/fact/fact.py"
    ],
    "brief": "Write the efficiency error family and `PhaseFactsReader`, exactly as the interface pins them, so that the tests of K04 (tests/module/rule/efficiency/exception/ and fact/) pass. The reader collects the facts of a phase deterministically from the repository:\n- the roadmap's tickets of the phase;\n- each ticket's done-ness, by the one definition of done;\n- each ticket's calls, agent time, tokens and events, read from its PROGRESS.md.\nA ticket with no timings is `not known`. Pull-request figures are `not known`.\n\nThe specifications are:\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): step 1, flows 1a and 2a, acceptance criterion 1;\n- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md);\n- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criterion 5;\n- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md).\n\nUse `Roadmap` (src/hscaffold/module/ticket/opening/roadmap/roadmap.py) and `DoneTickets` (src/hscaffold/module/ticket/start/rule/done/done.py) as they are: read their code for the API, and change neither. Model the error file on src/hscaffold/module/rule/exception/rule_errors.py. Follow AGENT.md: logging, docstrings, banners, no ticket text logged.\nRun `uv run ruff format` on the files you edit.\n\nInterface (the tests and the code meet on it): Errors: package hscaffold.module.rule.efficiency.exception re-exports, in a sorted __all__, the classes of efficiency_errors.py. Each is raised as Exc(cause: str, action: str) and has EXIT_CODE: ClassVar[ExitCode] (hscaffold.core.exception.enums):\n- SEEfficiencyError(SERuleError), with SERuleError from hscaffold.module.rule.exception: ExitCode.FAILURE.\n- SEEfficiencyAnalystFailedError(SEEfficiencyError): ExitCode.FAILURE.\n- SEEfficiencyPhaseInvalidError(SEEfficiencyError): ExitCode.USAGE.\n- SEEfficiencyPhaseNotDoneError(SEEfficiencyError): ExitCode.FAILURE.\n- SEEfficiencyPhaseUnknownError(SEEfficiencyError): ExitCode.USAGE.\n- SEEfficiencyReportMissingError(SEEfficiencyError): ExitCode.FAILURE.\n\nModels used: TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (ticket: str, done: bool, calls: int, agent_time_s: Optional[int], tokens: Optional[Dict[str, Dict[str, int]]], events: List[str], pull_request_open_s: Optional[int]). PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase (phase: str, tickets: List[TicketFacts], host_available: bool). TicketTimings of hscaffold.module.ticket.timing.timing (calls() -> List[AgentCall], totals(calls) -> Dict[str, Optional[Dict[str, int]]], durations(calls) -> Dict[str, int]). TicketProgressFile of hscaffold.module.ticket.progress.progress (events() -> List[str]).\n\nModule hscaffold.module.rule.efficiency.fact.fact: class PhaseFactsReader (no base class).\nClassVars:\n- PHASE_PATTERN: ClassVar[str] = r\"^P\\d+$\"\n- TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\ndef __init__(self, root: Path, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, logger: Optional[Logger] = None) -> None. Roadmap comes from hscaffold.module.ticket.opening.roadmap.roadmap (Roadmap(root), ids() -> List[str]). DoneTickets comes from hscaffold.module.ticket.start.rule.done.done and is used through its existing API to tell whether a ticket is done. Both get default instances when None.\nPublic methods:\n- def phase(self, text: str) -> str: the stripped text when it matches PHASE_PATTERN. Raises SEEfficiencyPhaseInvalidError otherwise.\n- def ticket_ids(self, phase: str) -> List[str]: the roadmap ids T<n>.<nn> whose <n> is the phase's number, sorted by (n, nn). Raises SEEfficiencyPhaseUnknownError when there is none.\n- def ticket(self, ticket_id: str, done: bool) -> TicketFacts: read from <root>/docs/tickets/<ID>/PROGRESS.md.\n  - calls = len(TicketTimings(folder).calls()).\n  - agent_time_s = sum of durations(calls).values(), or None when there is no call.\n  - tokens = totals(calls), or None when there is no call or any agent's total is None.\n  - events = TicketProgressFile(folder).events().\n  - pull_request_open_s = None.\n  A missing folder or file gives calls 0, agent_time_s None, tokens None and events [].\n- async def read(self, phase: str) -> PhaseFacts: the phase checked with phase(), the tickets in ticket_ids order, each done as DoneTickets says, and host_available=False. Two reads of the same repository give equal PhaseFacts. Raises SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.",
    "done_when": "`uv run pytest tests/module/rule/efficiency/exception tests/module/rule/efficiency/fact -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/rule/efficiency` prints nothing.",
    "interface": "Errors: package hscaffold.module.rule.efficiency.exception re-exports, in a sorted __all__, the classes of efficiency_errors.py. Each is raised as Exc(cause: str, action: str) and has EXIT_CODE: ClassVar[ExitCode] (hscaffold.core.exception.enums):\n- SEEfficiencyError(SERuleError), with SERuleError from hscaffold.module.rule.exception: ExitCode.FAILURE.\n- SEEfficiencyAnalystFailedError(SEEfficiencyError): ExitCode.FAILURE.\n- SEEfficiencyPhaseInvalidError(SEEfficiencyError): ExitCode.USAGE.\n- SEEfficiencyPhaseNotDoneError(SEEfficiencyError): ExitCode.FAILURE.\n- SEEfficiencyPhaseUnknownError(SEEfficiencyError): ExitCode.USAGE.\n- SEEfficiencyReportMissingError(SEEfficiencyError): ExitCode.FAILURE.\n\nModels used: TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (ticket: str, done: bool, calls: int, agent_time_s: Optional[int], tokens: Optional[Dict[str, Dict[str, int]]], events: List[str], pull_request_open_s: Optional[int]). PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase (phase: str, tickets: List[TicketFacts], host_available: bool). TicketTimings of hscaffold.module.ticket.timing.timing (calls() -> List[AgentCall], totals(calls) -> Dict[str, Optional[Dict[str, int]]], durations(calls) -> Dict[str, int]). TicketProgressFile of hscaffold.module.ticket.progress.progress (events() -> List[str]).\n\nModule hscaffold.module.rule.efficiency.fact.fact: class PhaseFactsReader (no base class).\nClassVars:\n- PHASE_PATTERN: ClassVar[str] = r\"^P\\d+$\"\n- TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\ndef __init__(self, root: Path, roadmap: Optional[Roadmap] = None, done: Optional[DoneTickets] = None, logger: Optional[Logger] = None) -> None. Roadmap comes from hscaffold.module.ticket.opening.roadmap.roadmap (Roadmap(root), ids() -> List[str]). DoneTickets comes from hscaffold.module.ticket.start.rule.done.done and is used through its existing API to tell whether a ticket is done. Both get default instances when None.\nPublic methods:\n- def phase(self, text: str) -> str: the stripped text when it matches PHASE_PATTERN. Raises SEEfficiencyPhaseInvalidError otherwise.\n- def ticket_ids(self, phase: str) -> List[str]: the roadmap ids T<n>.<nn> whose <n> is the phase's number, sorted by (n, nn). Raises SEEfficiencyPhaseUnknownError when there is none.\n- def ticket(self, ticket_id: str, done: bool) -> TicketFacts: read from <root>/docs/tickets/<ID>/PROGRESS.md.\n  - calls = len(TicketTimings(folder).calls()).\n  - agent_time_s = sum of durations(calls).values(), or None when there is no call.\n  - tokens = totals(calls), or None when there is no call or any agent's total is None.\n  - events = TicketProgressFile(folder).events().\n  - pull_request_open_s = None.\n  A missing folder or file gives calls 0, agent_time_s None, tokens None and events [].\n- async def read(self, phase: str) -> PhaseFacts: the phase checked with phase(), the tickets in ticket_ids order, each done as DoneTickets says, and host_available=False. Two reads of the same repository give equal PhaseFacts. Raises SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.",
    "wave": 4
  },
  {
    "id": "K23",
    "title": "Each task worker records its agent call",
    "agent": "implementer",
    "depends_on": [
      "K11",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/worker/worker.py"
    ],
    "brief": "Change `TaskWorker` (src/hscaffold/module/ticket/run/worker/worker.py), exactly as the interface pins it, so that the tests of K11 (tests/module/ticket/run/worker/test_worker.py) pass. Each agent run leaves one row in the Timings section of the ticket's PROGRESS.md, with its start, end and tokens per model, or `not known` when the tool reports none, whether the task ends done, blocked or failed. The specifications are:\n- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criteria 1 to 4;\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);\n- TICKET.md acceptance criteria 1 and 2.\n\nKeep the constructor and every other behaviour unchanged. List the new attribute under `Attributes:`, and log the recording at DEBUG with the task id only. Follow AGENT.md: imports in their groups; no logger passed when creating `TicketTimings` or `AgentCall`.\nRun `uv run ruff format` on the file.\n\nInterface (the tests and the code meet on it): Uses AgentCall of hscaffold.model.module.ticket.timing.call.call (call_id, task, agent, started, ended, tokens: Optional[Dict[str, int]], duration_s), and TicketTimings of hscaffold.module.ticket.timing.timing (TicketTimings(folder), record(call) -> bool, calls() -> List[AgentCall]). The ticket folder is root / \"docs\" / \"tickets\" / ticket_id, from TicketFlow.TICKETS_FOLDER of hscaffold.module.ticket.flow.\n\nChange to hscaffold.module.ticket.run.worker.worker.TaskWorker: the constructor signature is unchanged.\n- New attribute call: Optional[AgentCall], None in __init__.\n- In async run(), when the worktree exists:\n  - started = datetime.now(UTC) is taken just before the agent runs (_agent), and ended = datetime.now(UTC) just after it returns or raises SEAgentRunError.\n  - Then self.call = AgentCall(call_id=f\"{task.id}@{started:%Y%m%dT%H%M%S%fZ}\", task=task.id, agent=task.agent, started=started.replace(microsecond=0), ended=ended.replace(microsecond=0), tokens=<outcome.output.tokens when the agent gave a result, else None>).\n  - The call is recorded with TicketTimings(<ticket folder>).record(self.call) before the outcome is handled, so a done, blocked or failed task each leaves exactly one row.\n- Without a worktree, no call is made or recorded. Every other behaviour of run(), initialize() and close() is unchanged.",
    "done_when": "`uv run pytest tests/module/ticket/run -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/run/worker` prints nothing.",
    "interface": "Uses AgentCall of hscaffold.model.module.ticket.timing.call.call (call_id, task, agent, started, ended, tokens: Optional[Dict[str, int]], duration_s), and TicketTimings of hscaffold.module.ticket.timing.timing (TicketTimings(folder), record(call) -> bool, calls() -> List[AgentCall]). The ticket folder is root / \"docs\" / \"tickets\" / ticket_id, from TicketFlow.TICKETS_FOLDER of hscaffold.module.ticket.flow.\n\nChange to hscaffold.module.ticket.run.worker.worker.TaskWorker: the constructor signature is unchanged.\n- New attribute call: Optional[AgentCall], None in __init__.\n- In async run(), when the worktree exists:\n  - started = datetime.now(UTC) is taken just before the agent runs (_agent), and ended = datetime.now(UTC) just after it returns or raises SEAgentRunError.\n  - Then self.call = AgentCall(call_id=f\"{task.id}@{started:%Y%m%dT%H%M%S%fZ}\", task=task.id, agent=task.agent, started=started.replace(microsecond=0), ended=ended.replace(microsecond=0), tokens=<outcome.output.tokens when the agent gave a result, else None>).\n  - The call is recorded with TicketTimings(<ticket folder>).record(self.call) before the outcome is handled, so a done, blocked or failed task each leaves exactly one row.\n- Without a worktree, no call is made or recorded. Every other behaviour of run(), initialize() and close() is unchanged.",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "Efficiency report file and its check",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/rule/efficiency/report/__init__.py",
      "src/hscaffold/module/rule/efficiency/report/report.py",
      "src/hscaffold/module/rule/efficiency/check/__init__.py",
      "src/hscaffold/module/rule/efficiency/check/check.py"
    ],
    "brief": "Write `EfficiencyReportFile` and `EfficiencyReportCheck`, exactly as the interface pins them, so that the tests of K05 (tests/module/rule/efficiency/report/ and check/) pass. The check fails on, and names the section and the line of:\n- a missing or out-of-order section;\n- no status callout;\n- no Mermaid chart;\n- a lever with an ID of another phase or without a priority;\n- a placeholder;\n- a figure not found in the collected facts.\nThe same text gives the same findings on every operating system.\n\nThe specifications are:\n- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md), Format and validation;\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): step 5, error flows 5a and 5b, acceptance criteria 3, 4 and 6;\n- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);\n- TICKET.md acceptance criteria 3 and 4.\n\nReuse `RulesFlow` (src/hscaffold/module/rule/flow.py) and `DocumentHeading`, and print through the console as `RuleBudget` does. Compile the patterns once, as ClassVars. Follow AGENT.md: logging, docstrings, banners, and no report text logged, only counts, sections and lines.\nRun `uv run ruff format` on the files you edit.\n\nInterface (the tests and the code meet on it): Models used:\n- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase: phase: str, tickets: List[TicketFacts], host_available: bool.\n- TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket: ticket, done, calls: int, agent_time_s: Optional[int], tokens: Optional[Dict[str, Dict[str, int]]], events: List[str], pull_request_open_s: Optional[int].\n- EfficiencyFinding of hscaffold.model.module.rule.efficiency.finding.finding: section: Optional[EfficiencySection], line: int, subject: str, message: str.\n- EfficiencySection and LeverPriority of hscaffold.model.module.rule.efficiency.enums.\nErrors come from hscaffold.module.rule.efficiency.exception: SEEfficiencyReportMissingError, SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError. PhaseFactsReader comes from hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts).\n\nModule hscaffold.module.rule.efficiency.report.report: class EfficiencyReportFile (no base class).\nClassVars:\n- DIR_DEFAULT: ClassVar[str] = \".harness/efficiency\"\n- FILE_NAME: ClassVar[str] = \"EFFICIENCY-{phase}.md\"\n- HEADINGS: ClassVar[Dict[EfficiencySection, str]] = {AT_A_GLANCE: \"At a glance\", TIME: \"Time\", TOKENS: \"Tokens\", REWORK: \"Rework\", GAPS: \"Gaps\", PERSON_LOAD: \"Person load\", LEVERS: \"Levers\", SOURCES: \"Sources\"}, in E-F7-03 order.\ndef __init__(self, root: Path, folder: Optional[str] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None. Attributes: root, folder (the folder, or DIR_DEFAULT when None), text_file and logger.\nPublic methods:\n- def path(self, phase: str) -> Path: root joined with the parts of folder split on \"/\", then FILE_NAME.format(phase=phase).\n- def exists(self, phase: str) -> bool\n- def read(self, phase: str) -> str: raises SEEfficiencyReportMissingError when the file is absent.\n- def write(self, phase: str, text: str) -> Path: creates the parent folders and writes UTF-8 with LF line ends.\n- def remove(self, phase: str) -> None: does nothing when absent.\n\nModule hscaffold.module.rule.efficiency.check.check: class EfficiencyReportCheck(RulesFlow), with RulesFlow from hscaffold.module.rule.flow (attributes root, console, logger).\nClassVars:\n- LEVER_ID: ClassVar[str] = r\"^LV-P(\\d+)-(\\d{2})$\"\n- PLACEHOLDERS: ClassVar[Tuple[str, ...]] = (\"TODO\", \"TBD\", \"FIXME\", \"{{\", \"}}\")\n- NOT_KNOWN: ClassVar[str] = \"not known\"\n- MERMAID: ClassVar[str] = \"```mermaid\"\ndef __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, logger: Optional[Logger] = None) -> None\nPublic methods:\n- def figures(self, facts: PhaseFacts) -> Set[str]: the decimal text, with no separator, of:\n  - the number of tickets and the number of done tickets;\n  - each ticket's calls, and their sum;\n  - each ticket's len(events), and their sum;\n  - each known agent_time_s with its s // 60 and s // 3600, and the same three for the sum of the known ones;\n  - each token count (ticket -> agent -> model), each ticket's total, the phase totals per model, per agent and overall, over the tickets whose tokens are known;\n  - each known pull_request_open_s and its s // 60.\n- def findings(self, text: str, facts: PhaseFacts) -> List[EfficiencyFinding]: lines are 1-based and CRLF is read as LF. Findings are sorted by (line, subject). The rules:\n  (a) A heading is a line starting \"## \" whose words equal \"## \" + a HEADINGS value (DocumentHeading().same of hscaffold.module.document.heading.heading, so an icon is allowed). Each missing heading gives EfficiencyFinding(section=<it>, line=0, subject=<heading text>). A present heading that comes after a heading later in HEADINGS order gives a finding at its line, with its section and the heading text as subject.\n  (b) No line starting with \">\" before the first \"## \" line gives a finding(section=None, line=0, subject=\"status\").\n  (c) No line starting with MERMAID gives a finding(section=None, line=0, subject=\"mermaid\").\n  (d) In the Levers section, every table row (a line starting with \"|\") except the table's first row (its header) and separator rows (made only of |, -, : and spaces) must:\n    - have a first cell that, stripped, matches LEVER_ID with the number of facts.phase, else finding(LEVERS, line, subject=<that cell>);\n    - have a last cell that, stripped, is a LeverPriority value, else finding(LEVERS, line, subject=<the first cell>).\n    No such row at all gives finding(LEVERS, 0, subject=\"levers\").\n  (e) Each line holding a PLACEHOLDERS string gives finding(<section of the line or None>, line, subject=<the placeholder>).\n  (f) Each line, Mermaid blocks included, is scanned for figures after removing, in this order: inline code spans `...`, Markdown link targets ](...), dates \\d{4}-\\d{2}-\\d{2}, times \\d{1,2}:\\d{2}(:\\d{2})?, hyphenated IDs \\b[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+\\b, and IDs \\b[A-Z]+\\d+(?:\\.\\d+)?\\b. Then each match of \\d+(?:,\\d{3})*(?:\\.\\d+)? whose text with commas removed is not in figures(facts) gives finding(<section of the line or None>, line, subject=<the number as written>).\n  The section of a line is the last heading at or above it, or None before the first one.\n- async def check(self, phase: str) -> ExitCode: reads facts = await reader.read(phase) and text = report.read(facts.phase).\n  - With findings, prints one line per finding through self.console, in the way the other rules flows print (see hscaffold.module.rule.budget.budget.RuleBudget): \"<heading text, or Report> line <n>: <message>\", the message naming the subject. Returns ExitCode.FAILURE.\n  - Otherwise prints \"The efficiency report of <phase> is valid.\" and returns ExitCode.SUCCESS.\n  Raises SEEfficiencyReportMissingError, SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.",
    "done_when": "`uv run pytest tests/module/rule/efficiency/report tests/module/rule/efficiency/check -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/rule/efficiency` prints nothing.",
    "interface": "Models used:\n- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase: phase: str, tickets: List[TicketFacts], host_available: bool.\n- TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket: ticket, done, calls: int, agent_time_s: Optional[int], tokens: Optional[Dict[str, Dict[str, int]]], events: List[str], pull_request_open_s: Optional[int].\n- EfficiencyFinding of hscaffold.model.module.rule.efficiency.finding.finding: section: Optional[EfficiencySection], line: int, subject: str, message: str.\n- EfficiencySection and LeverPriority of hscaffold.model.module.rule.efficiency.enums.\nErrors come from hscaffold.module.rule.efficiency.exception: SEEfficiencyReportMissingError, SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError. PhaseFactsReader comes from hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts).\n\nModule hscaffold.module.rule.efficiency.report.report: class EfficiencyReportFile (no base class).\nClassVars:\n- DIR_DEFAULT: ClassVar[str] = \".harness/efficiency\"\n- FILE_NAME: ClassVar[str] = \"EFFICIENCY-{phase}.md\"\n- HEADINGS: ClassVar[Dict[EfficiencySection, str]] = {AT_A_GLANCE: \"At a glance\", TIME: \"Time\", TOKENS: \"Tokens\", REWORK: \"Rework\", GAPS: \"Gaps\", PERSON_LOAD: \"Person load\", LEVERS: \"Levers\", SOURCES: \"Sources\"}, in E-F7-03 order.\ndef __init__(self, root: Path, folder: Optional[str] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None. Attributes: root, folder (the folder, or DIR_DEFAULT when None), text_file and logger.\nPublic methods:\n- def path(self, phase: str) -> Path: root joined with the parts of folder split on \"/\", then FILE_NAME.format(phase=phase).\n- def exists(self, phase: str) -> bool\n- def read(self, phase: str) -> str: raises SEEfficiencyReportMissingError when the file is absent.\n- def write(self, phase: str, text: str) -> Path: creates the parent folders and writes UTF-8 with LF line ends.\n- def remove(self, phase: str) -> None: does nothing when absent.\n\nModule hscaffold.module.rule.efficiency.check.check: class EfficiencyReportCheck(RulesFlow), with RulesFlow from hscaffold.module.rule.flow (attributes root, console, logger).\nClassVars:\n- LEVER_ID: ClassVar[str] = r\"^LV-P(\\d+)-(\\d{2})$\"\n- PLACEHOLDERS: ClassVar[Tuple[str, ...]] = (\"TODO\", \"TBD\", \"FIXME\", \"{{\", \"}}\")\n- NOT_KNOWN: ClassVar[str] = \"not known\"\n- MERMAID: ClassVar[str] = \"```mermaid\"\ndef __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, logger: Optional[Logger] = None) -> None\nPublic methods:\n- def figures(self, facts: PhaseFacts) -> Set[str]: the decimal text, with no separator, of:\n  - the number of tickets and the number of done tickets;\n  - each ticket's calls, and their sum;\n  - each ticket's len(events), and their sum;\n  - each known agent_time_s with its s // 60 and s // 3600, and the same three for the sum of the known ones;\n  - each token count (ticket -> agent -> model), each ticket's total, the phase totals per model, per agent and overall, over the tickets whose tokens are known;\n  - each known pull_request_open_s and its s // 60.\n- def findings(self, text: str, facts: PhaseFacts) -> List[EfficiencyFinding]: lines are 1-based and CRLF is read as LF. Findings are sorted by (line, subject). The rules:\n  (a) A heading is a line starting \"## \" whose words equal \"## \" + a HEADINGS value (DocumentHeading().same of hscaffold.module.document.heading.heading, so an icon is allowed). Each missing heading gives EfficiencyFinding(section=<it>, line=0, subject=<heading text>). A present heading that comes after a heading later in HEADINGS order gives a finding at its line, with its section and the heading text as subject.\n  (b) No line starting with \">\" before the first \"## \" line gives a finding(section=None, line=0, subject=\"status\").\n  (c) No line starting with MERMAID gives a finding(section=None, line=0, subject=\"mermaid\").\n  (d) In the Levers section, every table row (a line starting with \"|\") except the table's first row (its header) and separator rows (made only of |, -, : and spaces) must:\n    - have a first cell that, stripped, matches LEVER_ID with the number of facts.phase, else finding(LEVERS, line, subject=<that cell>);\n    - have a last cell that, stripped, is a LeverPriority value, else finding(LEVERS, line, subject=<the first cell>).\n    No such row at all gives finding(LEVERS, 0, subject=\"levers\").\n  (e) Each line holding a PLACEHOLDERS string gives finding(<section of the line or None>, line, subject=<the placeholder>).\n  (f) Each line, Mermaid blocks included, is scanned for figures after removing, in this order: inline code spans `...`, Markdown link targets ](...), dates \\d{4}-\\d{2}-\\d{2}, times \\d{1,2}:\\d{2}(:\\d{2})?, hyphenated IDs \\b[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+\\b, and IDs \\b[A-Z]+\\d+(?:\\.\\d+)?\\b. Then each match of \\d+(?:,\\d{3})*(?:\\.\\d+)? whose text with commas removed is not in figures(facts) gives finding(<section of the line or None>, line, subject=<the number as written>).\n  The section of a line is the last heading at or above it, or None before the first one.\n- async def check(self, phase: str) -> ExitCode: reads facts = await reader.read(phase) and text = report.read(facts.phase).\n  - With findings, prints one line per finding through self.console, in the way the other rules flows print (see hscaffold.module.rule.budget.budget.RuleBudget): \"<heading text, or Report> line <n>: <message>\", the message naming the subject. Returns ExitCode.FAILURE.\n  - Otherwise prints \"The efficiency report of <phase> is valid.\" and returns ExitCode.SUCCESS.\n  Raises SEEfficiencyReportMissingError, SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.",
    "wave": 5
  },
  {
    "id": "K18",
    "title": "Report writing by the efficiency analyst, and its template",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/rule/efficiency/writing/__init__.py",
      "src/hscaffold/module/rule/efficiency/writing/writing.py",
      "src/hscaffold/conf/templates/rule/efficiency-report.md"
    ],
    "brief": "Write `EfficiencyReportWriting` and the report template `src/hscaffold/conf/templates/rule/efficiency-report.md`, exactly as the interface pins them, so that the tests of K06 (tests/module/rule/efficiency/writing/) pass. The flow:\n1. reads the facts of a done phase and the previous phase's report;\n2. has the efficiency analyst agent write the report from the template;\n3. saves the report, then checks it;\n4. keeps the report only when the check passes.\nIt never invents a figure.\n\nThe specifications are:\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): steps 3 to 5, flow 3a, postconditions, AI involvement (strongest tier, BR-F5-10);\n- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md);\n- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);\n- TICKET.md acceptance criterion 3.\n\nRun the agent the way `TaskWorker._agent` (src/hscaffold/module/ticket/run/worker/worker.py) does, with `AgentKind.EFFICIENCY_ANALYST`. Choose the default adapter as `TicketGroupPlanning` (src/hscaffold/module/ticket/group/planning/planning.py) does. Read the template the way the other templates of `conf/templates/` are read: find their reader by searching for `templates/ticket/planner.md`. The template is Markdown, which may live only in `conf/templates/<owner>/` (D38); its file name is kebab-case.\n\nFollow AGENT.md: logging, with no prompt, answer or report text logged; `ERROR` logged before each raise; Google docstrings.\nRun `uv run ruff format` on the Python files you edit.\n\nInterface (the tests and the code meet on it): Uses:\n- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase, and TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (done: bool).\n- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts).\n- EfficiencyReportFile of hscaffold.module.rule.efficiency.report.report: HEADINGS: Dict[EfficiencySection, str]; path, exists, read, write(phase, text) -> Path and remove(phase).\n- EfficiencyReportCheck of hscaffold.module.rule.efficiency.check.check (findings(text, facts) -> List[EfficiencyFinding]).\n- SEEfficiencyPhaseNotDoneError and SEEfficiencyAnalystFailedError of hscaffold.module.rule.efficiency.exception.\n- AiToolAdapter of hscaffold.extension.adapter.ai.tool.\n- AgentRunFactory of hscaffold.engine.orchestrator.run.agent.factory.factory, AgentRunRequestBuilder of hscaffold.engine.orchestrator.run.agent.request (build(task_id, kind, prompt, worktree, timeout_s)), and SEAgentRunError of hscaffold.engine.orchestrator.run.agent.exception.\n- AgentKind.EFFICIENCY_ANALYST and AgentStatus of hscaffold.model.extension.adapter.ai.run.enums.\n\nTemplate file: src/hscaffold/conf/templates/rule/efficiency-report.md. It is Markdown holding:\n- the title line \"# Efficiency report of {phase}\";\n- a status callout line starting with \"> \";\n- the eight \"## \" headings of EfficiencyReportFile.HEADINGS in order, each followed by one line saying what goes there;\n- under Levers, the table header \"| Lever | Evidence | Expected gain | Cost | Rule or file | Priority |\" and its separator row.\nIt holds no \"{{\", \"}}\", TODO, TBD or FIXME, and no figure.\n\nModule hscaffold.module.rule.efficiency.writing.writing: class EfficiencyReportWriting(RulesFlow), with RulesFlow from hscaffold.module.rule.flow.\nClassVars:\n- TIMEOUT_S: ClassVar[int] = 3600\n- TASK_ID: ClassVar[str] = \"efficiency\"\n- TEMPLATE: ClassVar[str] = \"rule/efficiency-report.md\", relative to hscaffold/conf/templates/ and read the way the other conf templates are read.\ndef __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, checker: Optional[EfficiencyReportCheck] = None, logger: Optional[Logger] = None) -> None. The default adapter is the project's AI tool, chosen as TicketGroupPlanning of hscaffold.module.ticket.group.planning.planning chooses it.\nPublic methods:\n- def template(self) -> str: the template text, with \"{phase}\" left in it.\n- def prompt(self, facts: PhaseFacts, previous: Optional[str], template: str) -> str. It holds:\n  - the template with {phase} replaced by facts.phase;\n  - the facts as facts.model_dump_json(indent=2);\n  - the previous report's text, only when previous is not None;\n  - the instruction to write only figures found in the facts and \"not known\" for the rest, and to give each lever an ID LV-<phase>-<nn> and a priority among the LeverPriority values.\n- async def write(self, phase: str) -> ExitCode:\n  1. facts = await reader.read(phase). A ticket with done False raises SEEfficiencyPhaseNotDoneError before any agent runs.\n  2. previous = report.read(\"P<n-1>\") when that report exists, else None.\n  3. Runs one agent: AgentRunFactory(adapter, AgentRunRequestBuilder().build(TASK_ID, AgentKind.EFFICIENCY_ANALYST, prompt, str(root), TIMEOUT_S)).create(), then await execute().\n  4. An SEAgentRunError, no result, a status other than AgentStatus.DONE, or an empty result.output.text raises SEEfficiencyAnalystFailedError (chained from the error when there is one), and nothing is written.\n  5. Otherwise writes the text with report.write(facts.phase, text), then runs checker.findings(text, facts). With findings, prints each one, removes the report and returns ExitCode.FAILURE. Without, prints the report's path and returns ExitCode.SUCCESS.",
    "done_when": "`uv run pytest tests/module/rule/efficiency/writing -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/rule/efficiency` prints nothing.",
    "interface": "Uses:\n- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase, and TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (done: bool).\n- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts).\n- EfficiencyReportFile of hscaffold.module.rule.efficiency.report.report: HEADINGS: Dict[EfficiencySection, str]; path, exists, read, write(phase, text) -> Path and remove(phase).\n- EfficiencyReportCheck of hscaffold.module.rule.efficiency.check.check (findings(text, facts) -> List[EfficiencyFinding]).\n- SEEfficiencyPhaseNotDoneError and SEEfficiencyAnalystFailedError of hscaffold.module.rule.efficiency.exception.\n- AiToolAdapter of hscaffold.extension.adapter.ai.tool.\n- AgentRunFactory of hscaffold.engine.orchestrator.run.agent.factory.factory, AgentRunRequestBuilder of hscaffold.engine.orchestrator.run.agent.request (build(task_id, kind, prompt, worktree, timeout_s)), and SEAgentRunError of hscaffold.engine.orchestrator.run.agent.exception.\n- AgentKind.EFFICIENCY_ANALYST and AgentStatus of hscaffold.model.extension.adapter.ai.run.enums.\n\nTemplate file: src/hscaffold/conf/templates/rule/efficiency-report.md. It is Markdown holding:\n- the title line \"# Efficiency report of {phase}\";\n- a status callout line starting with \"> \";\n- the eight \"## \" headings of EfficiencyReportFile.HEADINGS in order, each followed by one line saying what goes there;\n- under Levers, the table header \"| Lever | Evidence | Expected gain | Cost | Rule or file | Priority |\" and its separator row.\nIt holds no \"{{\", \"}}\", TODO, TBD or FIXME, and no figure.\n\nModule hscaffold.module.rule.efficiency.writing.writing: class EfficiencyReportWriting(RulesFlow), with RulesFlow from hscaffold.module.rule.flow.\nClassVars:\n- TIMEOUT_S: ClassVar[int] = 3600\n- TASK_ID: ClassVar[str] = \"efficiency\"\n- TEMPLATE: ClassVar[str] = \"rule/efficiency-report.md\", relative to hscaffold/conf/templates/ and read the way the other conf templates are read.\ndef __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, reader: Optional[PhaseFactsReader] = None, report: Optional[EfficiencyReportFile] = None, checker: Optional[EfficiencyReportCheck] = None, logger: Optional[Logger] = None) -> None. The default adapter is the project's AI tool, chosen as TicketGroupPlanning of hscaffold.module.ticket.group.planning.planning chooses it.\nPublic methods:\n- def template(self) -> str: the template text, with \"{phase}\" left in it.\n- def prompt(self, facts: PhaseFacts, previous: Optional[str], template: str) -> str. It holds:\n  - the template with {phase} replaced by facts.phase;\n  - the facts as facts.model_dump_json(indent=2);\n  - the previous report's text, only when previous is not None;\n  - the instruction to write only figures found in the facts and \"not known\" for the rest, and to give each lever an ID LV-<phase>-<nn> and a priority among the LeverPriority values.\n- async def write(self, phase: str) -> ExitCode:\n  1. facts = await reader.read(phase). A ticket with done False raises SEEfficiencyPhaseNotDoneError before any agent runs.\n  2. previous = report.read(\"P<n-1>\") when that report exists, else None.\n  3. Runs one agent: AgentRunFactory(adapter, AgentRunRequestBuilder().build(TASK_ID, AgentKind.EFFICIENCY_ANALYST, prompt, str(root), TIMEOUT_S)).create(), then await execute().\n  4. An SEAgentRunError, no result, a status other than AgentStatus.DONE, or an empty result.output.text raises SEEfficiencyAnalystFailedError (chained from the error when there is one), and nothing is written.\n  5. Otherwise writes the text with report.write(facts.phase, text), then runs checker.findings(text, facts). With findings, prints each one, removes the report and returns ExitCode.FAILURE. Without, prints the report's path and returns ExitCode.SUCCESS.",
    "wave": 6
  },
  {
    "id": "K21",
    "title": "Phase-end step: draw the graphs, then write the report",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K18",
      "K20"
    ],
    "files": [
      "src/hscaffold/module/ticket/phase/end/__init__.py",
      "src/hscaffold/module/ticket/phase/end/end.py"
    ],
    "brief": "Write `PhaseEnd`, exactly as the interface pins it, so that the tests of K10 (tests/module/ticket/phase/end/) pass. For a done phase it draws every code graph once, in a change of its own, then has the efficiency report written. A phase that is not done is refused before anything is drawn. The specifications are:\n- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md): at the same moment as the efficiency report, and apart from it;\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): trigger, preconditions and postconditions;\n- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md);\n- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);\n- TICKET.md acceptance criterion 6.\n\nSubclass `TicketFlow` (src/hscaffold/module/ticket/flow.py), and read the development branch from the git section of the `HarnessConfig` that `harness()` returns (find its field in src/hscaffold/model/core/config/git/config.py, and do not change that file). Build the runnable only through `PhaseGraphDrawingFactory`. Follow AGENT.md: logging, Google docstrings, banners.\nRun `uv run ruff format` on the files you edit.\n\nInterface (the tests and the code meet on it): Uses:\n- TicketFlow of hscaffold.module.ticket.flow: root, console, harness() -> HarnessConfig, folder(ticket_id) -> Path.\n- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts, whose tickets each have done: bool).\n- EfficiencyReportWriting of hscaffold.module.rule.efficiency.writing.writing (async write(phase: str) -> ExitCode).\n- PhaseGraphDrawingFactory of hscaffold.module.ticket.phase.drawing.factory.factory (PhaseGraphDrawingFactory(root, phase, development_branch, command).create() -> PhaseGraphDrawing, whose execute() draws and commits, with attributes folders: List[str], changed: bool, commit: Optional[str]; BRANCH = \"feature/code-graphs-{phase}\" with the phase lowercased).\n- SETicketPhaseNotDone, SETicketPhaseGraphFailed and SETicketPhasePublishFailed of hscaffold.module.ticket.phase.exception.\n\nModule hscaffold.module.ticket.phase.end.end: class PhaseEnd(TicketFlow).\nClassVars:\n- DRAWN_LINE: ClassVar[str] = \"Drew the code graphs of {count} folders on {branch}, commit {commit}.\"\n- UNCHANGED_LINE: ClassVar[str] = \"The code graphs of {phase} are up to date: nothing to commit.\"\ndef __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, writing: Optional[EfficiencyReportWriting] = None, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None. command is the draw command handed to the factory, PhaseGraphDrawing.DRAW_COMMAND when None.\nPublic methods:\n- async def end_phase(self, phase: str) -> ExitCode:\n  1. facts = await reader.read(phase). A ticket with done False raises SETicketPhaseNotDone, and nothing is drawn or written.\n  2. config = self.harness(). drawing = PhaseGraphDrawingFactory(root, facts.phase, <the development branch of config's git section>, command).create(), then await drawing.execute().\n  3. Prints DRAWN_LINE when drawing.changed, else UNCHANGED_LINE.\n  4. Returns await writing.write(facts.phase).\n  SETicketPhaseGraphFailed and SETicketPhasePublishFailed propagate before the writing runs.",
    "done_when": "`uv run pytest tests/module/ticket/phase -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/phase` prints nothing.",
    "interface": "Uses:\n- TicketFlow of hscaffold.module.ticket.flow: root, console, harness() -> HarnessConfig, folder(ticket_id) -> Path.\n- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts, whose tickets each have done: bool).\n- EfficiencyReportWriting of hscaffold.module.rule.efficiency.writing.writing (async write(phase: str) -> ExitCode).\n- PhaseGraphDrawingFactory of hscaffold.module.ticket.phase.drawing.factory.factory (PhaseGraphDrawingFactory(root, phase, development_branch, command).create() -> PhaseGraphDrawing, whose execute() draws and commits, with attributes folders: List[str], changed: bool, commit: Optional[str]; BRANCH = \"feature/code-graphs-{phase}\" with the phase lowercased).\n- SETicketPhaseNotDone, SETicketPhaseGraphFailed and SETicketPhasePublishFailed of hscaffold.module.ticket.phase.exception.\n\nModule hscaffold.module.ticket.phase.end.end: class PhaseEnd(TicketFlow).\nClassVars:\n- DRAWN_LINE: ClassVar[str] = \"Drew the code graphs of {count} folders on {branch}, commit {commit}.\"\n- UNCHANGED_LINE: ClassVar[str] = \"The code graphs of {phase} are up to date: nothing to commit.\"\ndef __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, writing: Optional[EfficiencyReportWriting] = None, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None. command is the draw command handed to the factory, PhaseGraphDrawing.DRAW_COMMAND when None.\nPublic methods:\n- async def end_phase(self, phase: str) -> ExitCode:\n  1. facts = await reader.read(phase). A ticket with done False raises SETicketPhaseNotDone, and nothing is drawn or written.\n  2. config = self.harness(). drawing = PhaseGraphDrawingFactory(root, facts.phase, <the development branch of config's git section>, command).create(), then await drawing.execute().\n  3. Prints DRAWN_LINE when drawing.changed, else UNCHANGED_LINE.\n  4. Returns await writing.write(facts.phase).\n  SETicketPhaseGraphFailed and SETicketPhasePublishFailed propagate before the writing runs.",
    "wave": 7
  },
  {
    "id": "K22",
    "title": "Efficiency collection flow",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/rule/efficiency/collect/__init__.py",
      "src/hscaffold/module/rule/efficiency/collect/collect.py"
    ],
    "brief": "Write `EfficiencyCollection`, exactly as the interface pins it, so that the tests of K07 (tests/module/rule/efficiency/collect/) pass. It is the flow behind `hscaffold rule efficiency collect --phase <P> [--json]`:\n- it prints the collected facts as deterministic plain lines, or as JSON with `as_json`, writing nothing;\n- without `as_json`, it then runs the phase-end step.\nA future command class only has to call `collect(phase, as_json)`.\n\nThe specifications are:\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): trigger, step 1, flow 2a, acceptance criteria 1 and 2;\n- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), criterion 5;\n- NFR-PERF-08 of docs/specs/05-non-functional/performance.md (Proposed: under 5 minutes for 30 tickets);\n- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md);\n- TICKET.md acceptance criterion 7.\n\nSubclass `RulesFlow` (src/hscaffold/module/rule/flow.py) and print through the console as `RuleBudget` does. Follow AGENT.md: logging, with counts and the phase only; Google docstrings; banners, with async methods after sync ones.\nRun `uv run ruff format` on the files you edit.\n\nInterface (the tests and the code meet on it): Uses:\n- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase (phase, tickets, host_available), and TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (ticket, done, calls, agent_time_s, tokens, events, pull_request_open_s).\n- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts, and phase(text) -> str).\n- PhaseEnd of hscaffold.module.ticket.phase.end.end (async end_phase(self, phase: str) -> ExitCode).\n- SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError of hscaffold.module.rule.efficiency.exception.\n\nModule hscaffold.module.rule.efficiency.collect.collect: class EfficiencyCollection(RulesFlow), with RulesFlow from hscaffold.module.rule.flow.\nClassVars:\n- NOT_KNOWN: ClassVar[str] = \"not known\"\n- PHASE_LINE: ClassVar[str] = \"Phase {phase}: {count} tickets, {done} done.\"\n- TICKET_LINE: ClassVar[str] = \"{ticket}: {calls} calls, agent time {time} s, tokens {tokens}, {events} events, pull request {pull} s.\"\n- HOST_LINE: ClassVar[str] = \"Pull-request figures: not known, no Git host adapter.\"\ndef __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, phase_end: Optional[PhaseEnd] = None, logger: Optional[Logger] = None) -> None\nPublic methods:\n- def lines(self, facts: PhaseFacts) -> List[str]: deterministic. PHASE_LINE first, then one TICKET_LINE per ticket in facts order, then HOST_LINE when facts.host_available is False.\n  - tokens is the sum of every count of the ticket's tokens.\n  - events is len(events).\n  - time, tokens and pull are NOT_KNOWN when None.\n- def document(self, facts: PhaseFacts) -> str: facts.model_dump_json(indent=2).\n- async def collect(self, phase: str, as_json: bool) -> ExitCode: facts = await reader.read(phase).\n  - With as_json, prints document(facts) only, writes nothing, runs no phase end, and returns ExitCode.SUCCESS.\n  - Otherwise prints each of lines(facts), then returns await phase_end.end_phase(facts.phase).\n  Raises SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.\nPrinting goes through self.console, in the way the other rules flows print.",
    "done_when": "`uv run pytest tests/module/rule/efficiency -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/rule/efficiency` prints nothing.",
    "interface": "Uses:\n- PhaseFacts of hscaffold.model.module.rule.efficiency.phase.phase (phase, tickets, host_available), and TicketFacts of hscaffold.model.module.rule.efficiency.ticket.ticket (ticket, done, calls, agent_time_s, tokens, events, pull_request_open_s).\n- PhaseFactsReader of hscaffold.module.rule.efficiency.fact.fact (async read(phase: str) -> PhaseFacts, and phase(text) -> str).\n- PhaseEnd of hscaffold.module.ticket.phase.end.end (async end_phase(self, phase: str) -> ExitCode).\n- SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError of hscaffold.module.rule.efficiency.exception.\n\nModule hscaffold.module.rule.efficiency.collect.collect: class EfficiencyCollection(RulesFlow), with RulesFlow from hscaffold.module.rule.flow.\nClassVars:\n- NOT_KNOWN: ClassVar[str] = \"not known\"\n- PHASE_LINE: ClassVar[str] = \"Phase {phase}: {count} tickets, {done} done.\"\n- TICKET_LINE: ClassVar[str] = \"{ticket}: {calls} calls, agent time {time} s, tokens {tokens}, {events} events, pull request {pull} s.\"\n- HOST_LINE: ClassVar[str] = \"Pull-request figures: not known, no Git host adapter.\"\ndef __init__(self, root: Path, console: Optional[TerminalConsole] = None, reader: Optional[PhaseFactsReader] = None, phase_end: Optional[PhaseEnd] = None, logger: Optional[Logger] = None) -> None\nPublic methods:\n- def lines(self, facts: PhaseFacts) -> List[str]: deterministic. PHASE_LINE first, then one TICKET_LINE per ticket in facts order, then HOST_LINE when facts.host_available is False.\n  - tokens is the sum of every count of the ticket's tokens.\n  - events is len(events).\n  - time, tokens and pull are NOT_KNOWN when None.\n- def document(self, facts: PhaseFacts) -> str: facts.model_dump_json(indent=2).\n- async def collect(self, phase: str, as_json: bool) -> ExitCode: facts = await reader.read(phase).\n  - With as_json, prints document(facts) only, writes nothing, runs no phase end, and returns ExitCode.SUCCESS.\n  - Otherwise prints each of lines(facts), then returns await phase_end.end_phase(facts.phase).\n  Raises SEEfficiencyPhaseInvalidError and SEEfficiencyPhaseUnknownError.\nPrinting goes through self.console, in the way the other rules flows print.",
    "wave": 8
  },
  {
    "id": "K25",
    "title": "READMEs of the ticket module and its models",
    "agent": "doc-writer",
    "depends_on": [
      "K13",
      "K15",
      "K19",
      "K20",
      "K21",
      "K23",
      "K24"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/model/module/ticket/README.md"
    ],
    "brief": "Update `src/hscaffold/module/ticket/README.md` and `src/hscaffold/model/module/ticket/README.md` for what this ticket adds (TKT-29, in the shape of the `readme` skill, `.claude/skills/readme/`):\n- `timing/`: `TicketTimings`, the Timings section of PROGRESS.md, one row per agent call, calls counted once, `not known` never an estimate;\n- `phase/`: `CodeGraphPath`; `PhaseGraphDrawing` and its factory, which draw every README folder's code graph once in a worktree beside the checkout and commit only `.graphify` paths on `feature/code-graphs-<phase>`; `PhaseEnd`, which draws then writes the efficiency report;\n- the `TaskWorker` call recording;\n- the integration's refusal of code graphs;\n- in the models README, `AgentCall`.\n\nExplain how they work in prose and update each Mermaid diagram. The specifications are:\n- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md);\n- D57 (docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md);\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);\n- BR-F5-05 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md).\n\nDo not draw, change or reference a new `.graphify/` graph: graphs are drawn only when a phase ends (D57, TKT-29). Do not touch the container READMEs (`src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`). Write in British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` print nothing.",
    "interface": "",
    "wave": 8
  },
  {
    "id": "K26",
    "title": "READMEs of the rules module, its models and conf",
    "agent": "doc-writer",
    "depends_on": [
      "K14",
      "K16",
      "K17",
      "K18",
      "K22"
    ],
    "files": [
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/model/module/rule/README.md",
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Update `src/hscaffold/module/rule/README.md`, `src/hscaffold/model/module/rule/README.md` and `src/hscaffold/conf/README.md` for what this ticket adds (TKT-29, in the shape of the `readme` skill, `.claude/skills/readme/`):\n- `efficiency/`: `PhaseFactsReader`, which collects facts deterministically from the roadmap, the done check and each PROGRESS.md; `EfficiencyReportFile`, which writes `<dir>/EFFICIENCY-P<n>.md`, with `.harness/efficiency` by default; `EfficiencyReportCheck` and its rules (sections in order, status callout, Mermaid chart, lever IDs and priorities, placeholders, figures found in the facts); `EfficiencyReportWriting` with the efficiency analyst; `EfficiencyCollection`, which prints the facts or JSON and otherwise runs the phase end; the error family;\n- in the models README, `TicketFacts`, `PhaseFacts`, `EfficiencyFinding`, `EfficiencySection` and `LeverPriority`;\n- in the conf README, the new template `templates/rule/efficiency-report.md`.\n\nExplain how they work in prose and update each Mermaid diagram. Say plainly that the `hscaffold rule efficiency` commands and the `rules.efficiency` keys of harness.yaml are not wired yet, as the assumptions of the plan record. The specifications are:\n- UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md);\n- E-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md);\n- REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md);\n- BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md).\n\nDo not draw or change a `.graphify/` graph (D57, TKT-29). Do not touch the container READMEs. Write in British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.",
    "interface": "",
    "wave": 9
  }
]
```

</details>
