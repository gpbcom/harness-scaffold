# 🎫 T5.25: Progress states, turn counts and what each step ran on

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md)
- [🖥️ S-F5-01](../../specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md)
- [📌 REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📌 REQ-T06-06 Progress report every two minutes](../../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md)
- [📌 REQ-T06-07 Timings, tokens and costs of each run](../../specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)
- [📝 UC-F5-10 Follow the progress of the runs](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)
- [Architecture](../../technical/architecture.md#managed-files-and-the-orchestrator)
- [Performance](../../specs/05-non-functional/performance.md)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📑 Summary

T5.25 is split into 17 tasks. Wave 1 is seven test-writer tasks. Then come the models, the engine, the console printer and the module code. Two doc-writer tasks come last.

**Progress states.** The journal's evidence comes in two new models, `AgentEvidence` and `RunEvidence`. `RunSnapshot` gets a `stopped` field. `AgentLineState` gets five new values: capped, deadlocked, failed, silent and stopped. A new `AgentStateJudge`, with a `DeadlockFinder` beside it, works out each agent's state from that evidence and a clock the tests can set. `ProgressReporter` reads the evidence through a new method on `ProgressSource`, `evidence()`. It returns `None` by default, so the existing stand-in source and T5.05's report stay unchanged (D47). `ProgressReportPrinter` maps the new states onto badges the theme already has, and adds `stopped` to the header of a run that is not live.

**What each step ran on.** A new `AgentStep` model and a new `TicketSteps` class write a `## Steps` table in PROGRESS.md. It holds provider, model, reasoning level and turns, each `not known` when it cannot be read. T5.12's Timings table and its pinned-format tests are left alone.

**Turn limit.** `AgentRunRequestBuilder.build` takes an optional `max_turns`. When it is set, the request carries it and the instructions end with a pinned turn-limit line. `turn_limit()` reads the limit from the provider's catalogue.

**Wiring.** `TaskWorker` passes that turn limit and records each step.

**READMEs.** Five folder READMEs that are not containers are updated by the doc-writer tasks.

## 🧐 Assumptions

- The roadmap row names REQ-T06-13, REQ-T06-18 and S-F5-01; UC-F5-10, REQ-T06-06, REQ-T06-07 and D47 are linked because those pages and the row state them for this report and its records.
- The specifications are Proposed, so the ticket keeps their wording as it stands until the owner confirms them.
- The silence limit `orchestrator.silent-after-s` and the command `hscaffold ticket status --stopped` are Proposed in REQ-T06-13 and not named in the roadmap row. The ticket builds the states the row names and treats those as conservative extras to settle in the plan.
- The comparison of each role at each level with the current pin and the protocol of one change at a time (REQ-T06-18, criteria 3 and 4) belong to the efficiency reports of T5.12, and the cost from the catalogue's prices to T5.16, so only the recording of the data is a criterion here.
- The row's "Where" lists no front end, so TKT-21 does not apply.
- The silence limit `orchestrator.silent-after-s` is Proposed in REQ-T06-13, and `src/hscaffold/conf/app.yaml` (which writes out every default) is held by T5.31. So the limit is the ClassVar `AgentStateJudge.SILENT_AFTER_S = 300` with a constructor override, and no configuration key is added. 300 seconds fits the S-F5-01 mock-up, which shows an agent silent for 6 minutes. The owner confirms the value.
- The command `hscaffold ticket status --stopped`, and the journal row of a stop made by hand (REQ-T06-13 criterion 5), are Proposed and outside the roadmap row, so they are not built. A run is stopped when the source's `RunEvidence.live` is False.
- No concrete `ProgressSource` exists in `src/` yet: the journal reader that fills the evidence belongs to the run that feeds the report. This ticket adds a non-abstract `ProgressSource.evidence()` that returns None by default, so T5.05's stand-in source and report stay unchanged (D47). The states are tested through stand-in sources, as REQ-T06-13's Tests section says.
- The new states reuse the theme's existing line kinds (capped to refused, deadlocked and failed to failed, silent to warning, stopped to skipped), because the icon catalogue is in `conf/app.yaml`, which T5.31 holds. Each state's doing text carries its word, so meaning is never carried by colour or icon alone (S-F5-01 Accessibility).
- Turns against the limit are shown only on a capped line (`capped, 80 of 80 turns`), as the S-F5-01 mock-up shows. Other lines keep T5.05's columns. The per-agent time from its first row (REQ-T06-13 criterion 3) is not a column of S-F5-01 and is not added.
- `ProgressReport.running_agents` keeps counting only RUNNING lines, so a silent or capped agent is not counted in 'Agents N of M'. This keeps T5.05's machine line unchanged.
- The step's provider, model, reasoning level and turns go in a new `## Steps` section of PROGRESS.md, written by `TicketSteps`, rather than new columns of T5.12's Timings table. The Timings table's pinned format and its tests stay unchanged (D47, REQ-T06-18 criterion 5).
- No AI tool adapter reads the turns an agent used yet (`AgentOutput` has no turns field), so the worker records turns as None (`not known`). Reading them per adapter is left to the adapters.
- The turn limit that ends an agent's instructions is the `turn-limit` of the provider catalogue's entry for the tier's model (T5.16). Every packaged entry is `not-known` today, so live prompts stay unchanged until a limit is set. The builder's test ties the rendered line to `AgentRequest.max_turns`, which the adapters pass through `TURN_ARGUMENTS`.
- Comparing each role and level with the current pin, and the cost from the catalogue's prices (REQ-T06-18 criteria 3 and 4), belong to T5.12's efficiency reports and T5.16's catalogue, as TICKET.md says. This ticket only records the data.
- The changes outside the ticket's two areas (`src/hscaffold/engine/orchestrator/run/agent/request.py`, `src/hscaffold/core/terminal/progress/report.py`, `src/hscaffold/module/ticket/run/worker/worker.py`, the progress models and their tests) are held by no open ticket, per the planner facts.
- The container READMEs (`src/hscaffold/engine/README.md`, `src/hscaffold/model/README.md`, `src/hscaffold/core/README.md`, `src/hscaffold/module/README.md`, `src/hscaffold/model/engine/orchestrator/README.md`) are left to the run, as the planner rules say.
- The relayed request held nothing addressed to the planner beyond the planning brief. Nothing was changed for it.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K12](#k12), [K13](#k13) | 3 of 3 |
| 3 | [K09](#k09), [K11](#k11), [K14](#k14) | 3 of 3 |
| 4 | [K10](#k10), [K15](#k15) | 2 of 2 |
| 5 | [K16](#k16), [K17](#k17) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the progress evidence models, the new agent states and the stopped snapshot | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of the agent state judge and the deadlock finder | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests of the report with each state, through the reporter and the printer | 🧪 test-writer | none | [K11](#k11), [K10](#k10) |
| 1 | [K04](#k04) Tests of the turn limit that ends each agent's instructions | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the AgentStep model | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of the Steps section of PROGRESS.md, through two adapters | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests of the worker recording its step and passing its turn limit | 🧪 test-writer | none | [K15](#k15) |
| 2 | [K08](#k08) Progress evidence models, new agent states and the stopped snapshot | 🐍 implementer | [K01](#k01) | [K09](#k09), [K11](#k11), [K10](#k10), [K16](#k16) |
| 2 | [K12](#k12) Each agent's instructions end with its turn limit | 🐍 implementer | [K04](#k04) | [K15](#k15), [K16](#k16) |
| 2 | [K13](#k13) AgentStep model | 🐍 implementer | [K05](#k05) | [K14](#k14), [K17](#k17) |
| 3 | [K09](#k09) Agent state judge and deadlock finder | 🐍 implementer | [K02](#k02), [K08](#k08) | [K10](#k10), [K16](#k16) |
| 3 | [K11](#k11) Printer shows the new states and a stopped run | 🐍 implementer | [K03](#k03), [K08](#k08) | [K16](#k16) |
| 3 | [K14](#k14) Steps section of PROGRESS.md | 🐍 implementer | [K06](#k06), [K13](#k13) | [K15](#k15), [K17](#k17) |
| 4 | [K10](#k10) Reporter reads the evidence and judges each agent | 🐍 implementer | [K03](#k03), [K08](#k08), [K09](#k09) | [K16](#k16) |
| 4 | [K15](#k15) Worker records each step and passes its turn limit | 🐍 implementer | [K07](#k07), [K12](#k12), [K14](#k14) | [K17](#k17) |
| 5 | [K16](#k16) READMEs of the orchestrator, the progress models and the terminal | 📝 doc-writer | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | none |
| 5 | [K17](#k17) READMEs of the ticket module and its models | 📝 doc-writer | [K13](#k13), [K14](#k14), [K15](#k15) | none |

## Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the progress evidence models, the new agent states and the stopped snapshot"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the agent state judge and the deadlock finder"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the report with each state, through the reporter and the printer"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the turn limit that ends each agent's instructions"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the AgentStep model"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the Steps section of PROGRESS.md, through two adapters"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the worker recording its step and passing its turn limit"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Progress evidence models, new agent states and the stopped snapshot"]:::implementer
    K12["K12 · 🐍 implementer<br/>Each agent's instructions end with its turn limit"]:::implementer
    K13["K13 · 🐍 implementer<br/>AgentStep model"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Agent state judge and deadlock finder"]:::implementer
    K11["K11 · 🐍 implementer<br/>Printer shows the new states and a stopped run"]:::implementer
    K14["K14 · 🐍 implementer<br/>Steps section of PROGRESS.md"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Reporter reads the evidence and judges each agent"]:::implementer
    K15["K15 · 🐍 implementer<br/>Worker records each step and passes its turn limit"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K16["K16 · 📝 doc-writer<br/>READMEs of the orchestrator, the progress models and the terminal"]:::doc_writer
    K17["K17 · 📝 doc-writer<br/>READMEs of the ticket module and its models"]:::doc_writer
  end
  K01 --> K08
  K04 --> K12
  K05 --> K13
  K02 --> K09
  K08 --> K09
  K03 --> K11
  K08 --> K11
  K06 --> K14
  K13 --> K14
  K03 --> K10
  K08 --> K10
  K09 --> K10
  K07 --> K15
  K12 --> K15
  K14 --> K15
  K08 --> K16
  K09 --> K16
  K10 --> K16
  K11 --> K16
  K12 --> K16
  K13 --> K17
  K14 --> K17
  K15 --> K17
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## Tasks

### <a id="k01"></a>K01: Tests of the progress evidence models, the new agent states and the stopped snapshot

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/orchestrator/run/progress/agent/line/test_enums.py`
- `tests/model/engine/orchestrator/run/progress/agent/evidence/test_evidence.py`
- `tests/model/engine/orchestrator/run/progress/run/evidence/test_evidence.py`
- `tests/model/engine/orchestrator/run/progress/run/snapshot/test_snapshot.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/run/progress -n 2` collects the new tests, and they fail only because `AgentEvidence`, `RunEvidence`, the new `AgentLineState` members and `RunSnapshot.stopped` do not exist yet. The existing snapshot tests still pass. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the model tests of the evidence the progress report reads, before the code (TKT-4).

Specifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

What to do:
- Update `tests/model/engine/orchestrator/run/progress/agent/line/test_enums.py`: its `TestEnums` class pins the seven members of `AgentLineState` in the interface's order. Keep the kebab-case, one-member-per-value, build-from-value and unknown-value tests.
- New `tests/model/engine/orchestrator/run/progress/agent/evidence/test_evidence.py`: one `TestAgentEvidence` class with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). `test_rejects_bad_values` is parametrised over every field and asserts each field's own exception: a naive datetime, a `bool` where an int is expected, a negative turn count, a turn limit of 0, a timeout of 0, a blank task id, a blank `blocked_by` item.
- New `tests/model/engine/orchestrator/run/progress/run/evidence/test_evidence.py`: one `TestRunEvidence` class with the same six tests. Add one that gives two agents with the same `task_id` and expects `SERunEvidenceDuplicateTask`, and one that builds the agents from dictionaries.
- Add tests to `tests/model/engine/orchestrator/run/progress/run/snapshot/test_snapshot.py`, keeping its existing tests unchanged: `stopped` defaults to `False`, `None` becomes `False`, a non-bool raises `SERunSnapshotInvalidStopped`, and it survives a round trip.

Rules: AGENT.md "Tests". No `__init__.py`, no `unittest.mock`, and test names that read as sentences. Assert the exception class, imported from its `exception` package.

Interface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.progress.agent.line.enums
- class AgentLineState(StrEnum), @unique, members in this order: RUNNING = "running", WAITING = "waiting", CAPPED = "capped", DEADLOCKED = "deadlocked", FAILED = "failed", SILENT = "silent", STOPPED = "stopped". Docstring Attributes lists all seven.

Module hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence
- class AgentEvidence(BaseModel): what the journal says of one agent beyond its line. model_config = ConfigDict(extra="forbid", frozen=True). Snake_case field names, no alias, each with Field(description=...) and a validate_&lt;field> mode="before" validator:
  - task_id: str, required: a non-empty string, stripped. Else SEAgentEvidenceInvalidTaskId.
  - last_row_at: Optional[datetime] = None: the time of the agent's last journal row, a timezone-aware datetime or None. Else SEAgentEvidenceInvalidLastRowAt.
  - call_started_at: Optional[datetime] = None: the start of the tool call still open, timezone-aware or None. Else SEAgentEvidenceInvalidCallStartedAt.
  - call_timeout_s: Optional[int] = None: the timeout of that call, an int >= 1 (bool refused) or None. Else SEAgentEvidenceInvalidCallTimeoutS.
  - turns: Optional[int] = None: the turns used, an int >= 0 (bool refused) or None. Else SEAgentEvidenceInvalidTurns.
  - turn_limit: Optional[int] = None: the agent's turn limit, an int >= 1 (bool refused) or None. Else SEAgentEvidenceInvalidTurnLimit.
  - failed: bool = False: only a bool, and None becomes False. Else SEAgentEvidenceInvalidFailed.
  - blocked_by: List[str] = []: the task ids the agent waits on, a list of non-empty strings stripped, and None becomes []. Else SEAgentEvidenceInvalidBlockedBy.

Module hscaffold.model.engine.orchestrator.run.progress.agent.evidence.exception (its __init__.py re-exports in a sorted __all__), from agent_evidence_exceptions.py:
- SEInvalidAgentEvidenceException(SEInvalidModelException) first (SEInvalidModelException from hscaffold.core.exception), then, sorted by name, each subclassing SEInvalidAgentEvidenceException: SEAgentEvidenceInvalidBlockedBy, SEAgentEvidenceInvalidCallStartedAt, SEAgentEvidenceInvalidCallTimeoutS, SEAgentEvidenceInvalidFailed, SEAgentEvidenceInvalidLastRowAt, SEAgentEvidenceInvalidTaskId, SEAgentEvidenceInvalidTurnLimit, SEAgentEvidenceInvalidTurns.

Module hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence
- class RunEvidence(BaseModel): what the journal says of a run beyond its snapshot. model_config = ConfigDict(extra="forbid", frozen=True).
  - live: bool = True: whether the run's process is live, only a bool, and None becomes True. Else SERunEvidenceInvalidLive.
  - agents: List[AgentEvidence] = []: AgentEvidence instances or dictionaries that make one, and None becomes []. Else SERunEvidenceInvalidAgents, raised from the item's error.
  - @model_validator(mode="after") validate_tasks: two agents with the same task_id raise SERunEvidenceDuplicateTask.

Module hscaffold.model.engine.orchestrator.run.progress.run.evidence.exception (sorted __all__), from run_evidence_exceptions.py:
- SEInvalidRunEvidenceException(SEInvalidModelException) first, then SERunEvidenceDuplicateTask, SERunEvidenceInvalidAgents and SERunEvidenceInvalidLive, each subclassing SEInvalidRunEvidenceException.

Module hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot
- class RunSnapshot(BaseModel) keeps every field and validator it has, and gains one field after tasks: stopped: bool = Field(default=False, description="Whether the run of an open ticket is not live."). validate_stopped (mode="before") turns None into False and raises SERunSnapshotInvalidStopped for a value that is not a bool.
- hscaffold.model.engine.orchestrator.run.progress.run.snapshot.exception gains SERunSnapshotInvalidStopped(SEInvalidRunSnapshotException), in run_snapshot_exceptions.py in name order and re-exported in the sorted __all__.

### <a id="k02"></a>K02: Tests of the agent state judge and the deadlock finder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/progress/state/test_state.py`
- `tests/engine/orchestrator/run/progress/deadlock/test_deadlock.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/progress/state tests/engine/orchestrator/run/progress/deadlock -n 2` collects the tests, and they fail only because `AgentStateJudge` and `DeadlockFinder` do not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the unit tests of the engine classes that tell each agent state apart from its own evidence, with a clock the test sets, before the code (TKT-4).

Specifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), criteria 1, 2, 4, 7, 8 and 9. S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), section States. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

What to do:
- `tests/engine/orchestrator/run/progress/deadlock/test_deadlock.py`, class `TestDeadlockFinder`:
  - two tasks blocking each other are each other's partners;
  - a cycle of three gives each task the other two, sorted;
  - a chain with no cycle gives no partner;
  - a task blocked by itself or by an unknown task gives no partner;
  - the result is the same whatever the order of the input.
- `tests/engine/orchestrator/run/progress/state/test_state.py`, class `TestAgentStateJudge`. Build `ProgressAgentLine`s and `AgentEvidence`s by hand, and set `now` to a fixed UTC datetime. Cover:
  - a running agent whose last row is older than the silence limit but whose open call is within its timeout stays RUNNING with its line unchanged (live, criterion 1);
  - the same agent once the call is past its timeout and the last row is older than the limit becomes SILENT, its doing `silent for N minutes` (`1 minute` for one);
  - a running agent with no row for longer than `silent_after_s` is SILENT, and one exactly at the limit is not;
  - an agent with `turns >= turn_limit` is CAPPED with doing `capped, 80 of 80 turns`;
  - an agent below its limit is unchanged;
  - agents blocking each other are DEADLOCKED with doing `deadlocked with K10`;
  - a failed agent is FAILED with doing `failed` while the other agents and the snapshot's `stopped` are unchanged (criterion 6);
  - a run that is not live gives `stopped=True` and turns its RUNNING agents into STOPPED with doing `stopped`;
  - a WAITING agent is never silent;
  - the precedence is failed, then capped, then deadlocked, then stopped, then live or silent;
  - `judge(snapshot, None)` returns a snapshot equal to the one given (D47);
  - evidence that shows no state gives a snapshot equal to the one given;
  - the default silence limit is `AgentStateJudge.SILENT_AFTER_S` (300).
  Use `pytest.mark.parametrize` for cases of the same behaviour. No real clock and no sleep, so the tests pass on Linux, macOS and Windows (NFR-PLAT-01).

Rules: AGENT.md "Tests". One `Test<Subject>` class per file, no `__init__.py`, no `unittest.mock`.

Interface (the tests and the code meet on it): Models used (built by another task): AgentLineState gains CAPPED "capped", DEADLOCKED "deadlocked", FAILED "failed", SILENT "silent" and STOPPED "stopped" beside RUNNING and WAITING (hscaffold.model.engine.orchestrator.run.progress.agent.line.enums). AgentEvidence(task_id: str, last_row_at: Optional[datetime]=None, call_started_at: Optional[datetime]=None, call_timeout_s: Optional[int]=None, turns: Optional[int]=None, turn_limit: Optional[int]=None, failed: bool=False, blocked_by: List[str]=[]) is in hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence. RunEvidence(live: bool=True, agents: List[AgentEvidence]=[]) is in hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence. RunSnapshot gains stopped: bool=False. ProgressAgentLine (task_id, agent, tier, state, doing, result, tokens) is unchanged.

Module hscaffold.engine.orchestrator.run.progress.deadlock.deadlock
- class DeadlockFinder: finds the tasks that block each other.
  - def __init__(self, logger: Optional[Logger] = None) -> None
  - def partners(self, blocked_by: Dict[str, List[str]]) -> Dict[str, List[str]]: maps each task that lies on a cycle of at least two tasks of blocked_by to the other tasks of its cycles, sorted and unique. Tasks on no cycle are absent. A task blocked only by itself, or by a task that is not a key, is on no cycle. Raises nothing.

Module hscaffold.engine.orchestrator.run.progress.state.state
- class AgentStateJudge: tells each agent state apart from its own evidence (REQ-T06-13).
  - SILENT_AFTER_S: ClassVar[int] = 300
  - CAPPED_TEXT: ClassVar[str] = "capped, {turns} of {turn_limit} turns"
  - DEADLOCKED_TEXT: ClassVar[str] = "deadlocked with {tasks}" (tasks joined by ", ")
  - SILENT_TEXT: ClassVar[str] = "silent for {minutes} minutes"; SILENT_ONE_TEXT: ClassVar[str] = "silent for 1 minute"
  - FAILED_TEXT: ClassVar[str] = "failed"; STOPPED_TEXT: ClassVar[str] = "stopped"
  - def __init__(self, silent_after_s: Optional[int] = None, now: Optional[Callable[[], datetime]] = None, finder: Optional[DeadlockFinder] = None, logger: Optional[Logger] = None) -> None. The defaults are SILENT_AFTER_S, lambda-free datetime.now(UTC) through a private method, and DeadlockFinder(). Attributes: silent_after_s (int), now (Callable[[], datetime]), finder, logger.
  - def silent_text(self, silent_s: float) -> str: SILENT_ONE_TEXT when int(silent_s // 60) is 1, else SILENT_TEXT with minutes = int(silent_s // 60).
  - def state(self, line: ProgressAgentLine, evidence: Optional[AgentEvidence], partners: List[str], live: bool, now: datetime) -> ProgressAgentLine. It returns a copy (model_copy) with state and doing changed, or the line itself. Rules in order:
    (1) evidence and evidence.failed: FAILED, doing FAILED_TEXT.
    (2) evidence with turns and turn_limit both known and turns >= turn_limit: CAPPED, doing CAPPED_TEXT.
    (3) partners not empty: DEADLOCKED, doing DEADLOCKED_TEXT.
    (4) line.state is not RUNNING: unchanged.
    (5) not live: STOPPED, doing STOPPED_TEXT.
    (6) evidence with call_started_at and call_timeout_s known and (now - call_started_at).total_seconds() &lt;= call_timeout_s: unchanged (live during a long tool call).
    (7) evidence with last_row_at known and (now - last_row_at).total_seconds() > silent_after_s: SILENT, doing silent_text of that duration.
    (8) otherwise unchanged.
  - def judge(self, snapshot: RunSnapshot, evidence: Optional[RunEvidence]) -> RunSnapshot. With evidence None it returns the snapshot given. Otherwise it reads now once, computes the partners with finder.partners({agent.task_id: agent.blocked_by for agent in evidence.agents}), and returns snapshot.model_copy(update={"agents": [state(line, the evidence of line.task_id or None, partners.get(line.task_id, []), evidence.live, now) for each line], "stopped": not evidence.live}). Raises nothing.
- Logs at DEBUG for each decision and at INFO for each judged snapshot (count of lines changed). Never logs ticket text.

### <a id="k03"></a>K03: Tests of the report with each state, through the reporter and the printer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/progress/test_reporter.py`
- `tests/engine/orchestrator/run/progress/evidence_stand_in.py`
- `tests/core/terminal/progress/test_report.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/progress tests/core/terminal/progress -n 2` collects the new tests, and they fail only because the evidence models, the judge, `ProgressSource.evidence`, the reporter's `judge` argument and the printer's new states do not exist yet. Every existing test there still passes. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the end-to-end report tests of the ticket's criteria 1 to 6 and 9 before the code (TKT-4). A report is built from journals of each state, with a clock set in the test and a stand-in source.

Specifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

What to do:
- New `tests/engine/orchestrator/run/progress/evidence_stand_in.py`: one class `EvidenceSourceStandIn(ProgressSourceStandIn)`, from `tests.engine.orchestrator.run.progress.source_stand_in`. `__init__(self, snapshot: Optional[RunSnapshot] = None, evidence: Optional[RunEvidence] = None, fail_evidence: bool = False)`. `evidence()` raises `SEProgressSourceError` when `fail_evidence` is set, else returns the evidence. Do not change `source_stand_in.py`.
- Add tests to the `TestProgressReporter` class of `tests/engine/orchestrator/run/progress/test_reporter.py`. **Every existing test stays exactly as it is** (criterion 9). Use the conftest fixtures (`plain_kit`, `machine_meter`, `listed_clock`, `four_agent_snapshot`) and a judge built as `AgentStateJudge(now=lambda: <fixed UTC datetime>)`. Cover:
  - an agent waiting on one long tool call within its timeout prints as running, its line identical to the report without evidence (criterion 1);
  - an agent with no row for longer than the silence limit prints `silent for` (criterion 2);
  - an agent at its turn limit prints `capped, 80 of 80 turns` (criterion 3);
  - two tasks blocking each other print `deadlocked with` the other (criterion 4);
  - `RunEvidence(live=False)` prints the header ending with `   stopped` (criterion 5);
  - one failed agent prints `failed` on its line, the header holds neither `failed` nor `stopped`, and the other agents' lines are unchanged (criterion 6);
  - evidence that shows no state prints lines identical to the source with no evidence (criterion 9);
  - a source whose `evidence()` raises still prints the report of the snapshot;
  - the plain `ProgressSourceStandIn` (no `evidence` override) prints the T5.05 report unchanged.
- Add tests to `tests/core/terminal/progress/test_report.py`, its existing tests unchanged:
  - each new state prints the badge of its `LineKind` of `STATE_KINDS` beside its doing text, in plain and in rich mode;
  - a snapshot with `stopped=True` ends its header with `   stopped`;
  - a snapshot with `stopped=False` keeps the T5.05 header.

Rules: AGENT.md "Tests". A coroutine runs through `asyncio.run` (async-test rule), and there is no sleep or real clock (NFR-PLAT-01).

Interface (the tests and the code meet on it): Models (built by another task): AgentLineState (hscaffold.model.engine.orchestrator.run.progress.agent.line.enums) has RUNNING, WAITING, CAPPED "capped", DEADLOCKED "deadlocked", FAILED "failed", SILENT "silent" and STOPPED "stopped". AgentEvidence(task_id: str, last_row_at: Optional[datetime]=None, call_started_at: Optional[datetime]=None, call_timeout_s: Optional[int]=None, turns: Optional[int]=None, turn_limit: Optional[int]=None, failed: bool=False, blocked_by: List[str]=[]) is in hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence. RunEvidence(live: bool=True, agents: List[AgentEvidence]=[]) is in hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence. RunSnapshot (hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot) gains stopped: bool=False.

Judge (built by another task): hscaffold.engine.orchestrator.run.progress.state.state.AgentStateJudge(silent_after_s: Optional[int]=None, now: Optional[Callable[[], datetime]]=None, finder: Optional[DeadlockFinder]=None, logger: Optional[Logger]=None).
- SILENT_AFTER_S = 300
- doing texts: CAPPED_TEXT "capped, {turns} of {turn_limit} turns", DEADLOCKED_TEXT "deadlocked with {tasks}", SILENT_TEXT "silent for {minutes} minutes", SILENT_ONE_TEXT "silent for 1 minute", FAILED_TEXT "failed", STOPPED_TEXT "stopped"
- judge(snapshot: RunSnapshot, evidence: Optional[RunEvidence]) -> RunSnapshot: None gives the snapshot back, and live=False sets stopped=True. A RUNNING agent within an open call's timeout stays RUNNING unchanged.

Module hscaffold.engine.orchestrator.run.progress.source.source
- class ProgressSource(ABC): keeps @abstractmethod read(self) -> RunSnapshot, and gains a concrete public method def evidence(self) -> Optional[RunEvidence]. Its default returns None, and its docstring says a source may raise SEProgressSourceError when the journal cannot be read.

Module hscaffold.engine.orchestrator.run.progress.progress
- class ProgressReporter: def __init__(self, source: ProgressSource, meter: MachineMeter, printer: ProgressReportPrinter, config: Optional[OrchestratorConfig] = None, clock: Optional[Callable[[], float]] = None, judge: Optional[AgentStateJudge] = None, logger: Optional[Logger] = None) -> None. New attribute judge (AgentStateJudge(), with no argument, when None). arm, report_now and tick are unchanged.
  - build_report(self) -> ProgressReport: reads the snapshot as before (SEProgressError: WARNING log and snapshot None). When the snapshot is not None, it calls self.source.evidence(); an SEProgressError there gives a WARNING with type(error).__name__ and evidence None. Then snapshot = self.judge.judge(snapshot, evidence). The rest is unchanged.

Module hscaffold.core.terminal.progress.report
- class ProgressReportPrinter: STATE_KINDS: ClassVar[Dict[AgentLineState, LineKind]] maps RUNNING to LineKind.RUNNING, WAITING to LineKind.WAITING, CAPPED to LineKind.REFUSED, DEADLOCKED to LineKind.FAILED, FAILED to LineKind.FAILED, SILENT to LineKind.WARNING and STOPPED to LineKind.SKIPPED (LineKind from hscaffold.core.terminal.output.theme.enums, unchanged).
  - New STOPPED_WORD: ClassVar[str] = "stopped". _header appends "   " + STOPPED_WORD after "report N" when snapshot.stopped is True. Every other line is unchanged, and lines(report) and print_report(report) keep their signatures.

Test helper tests/engine/orchestrator/run/progress/evidence_stand_in.py
- class EvidenceSourceStandIn(ProgressSourceStandIn): __init__(self, snapshot: Optional[RunSnapshot] = None, evidence: Optional[RunEvidence] = None, fail_evidence: bool = False) -> None; evidence(self) -> Optional[RunEvidence] raises SEProgressSourceError (hscaffold.engine.orchestrator.run.progress.exception) when fail_evidence, else returns evidence.

### <a id="k04"></a>K04: Tests of the turn limit that ends each agent's instructions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/agent/test_request.py`
- `tests/engine/orchestrator/run/agent/stand_in_catalog_tool.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/agent -n 2` collects the new tests, and they fail only because `max_turns`, `instruction`, `turn_limit` and `TURN_LIMIT_LINE` do not exist yet. The existing tests still pass. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests that tie each agent's rendered instructions to its turn-limit setting, before the code (TKT-4). This is ticket criterion 8.

Specifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criterion 2. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

What to do:
- New `tests/engine/orchestrator/run/agent/stand_in_catalog_tool.py`: one class `StandInCatalogToolAdapter`, subclassing the existing `StandInAiToolAdapter` of `tests.engine.orchestrator.run.agent.stand_in_ai_tool`. Its constructor takes `catalog: Optional[ProviderCatalog]`, and its `catalog()` returns that catalogue, so a test sets a known `turn-limit` for a tier's model. Read the existing stand-in first, and keep the folder at five Python files or fewer, conftest left out.
- Add tests to the existing test class of `tests/engine/orchestrator/run/agent/test_request.py`, its existing tests unchanged:
  - for every `AgentKind` (parametrised), `build(..., max_turns=N)` gives a request whose `max_turns` is N and whose prompt ends with `TURN_LIMIT_LINE.format(max_turns=request.max_turns)`. The test reads the limit from the request, the setting, and fails when the two differ;
  - `build` without `max_turns` keeps the prompt exactly as given and `max_turns` None (D47);
  - `instruction(prompt, None)` returns the prompt, and `instruction(prompt, 12)` ends with the line naming 12;
  - `turn_limit(adapter, tier)` gives the `turn_limit` of the catalogue entry of the tier's model;
  - `turn_limit` is None for an adapter with no catalogue, for a model whose limit is not known (the real `ClaudeCodeAdapter` of `hscaffold.extension.adapter.ai.claude.claude`, whose packaged limits are `not-known`), and for a tier the adapter has no model for.

Rules: AGENT.md "Tests". No `unittest.mock`, and the tests pass on the three systems.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.agent.request
- class AgentRunRequestBuilder: keeps KIND_TIERS, READ_ONLY_KINDS, READ_ONLY_TOOLS, EDITING_TOOLS, __init__(self, logger: Optional[Logger] = None), tier_for and tools_for unchanged.
  - New TURN_LIMIT_LINE: ClassVar[str] = "Turn limit: {max_turns} turns. Give your answer before you reach it."
  - def instruction(self, prompt: str, max_turns: Optional[int]) -> str: the prompt unchanged when max_turns is None, else prompt.rstrip() + "\n\n" + TURN_LIMIT_LINE.format(max_turns=max_turns). The result ends with the line.
  - def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]: the turn_limit of the ModelEntry of adapter.catalog().models whose name is adapter.model_for_tier(tier). It is None when catalog() is None, no entry has that name, or the limit is not known. It catches SECatalogError (hscaffold.extension.catalog.exception) and SEAdapterTierUnknown (hscaffold.model.extension.adapter.ai.exception) with a WARNING log of type(error).__name__ and returns None. Raises nothing.
  - def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest: as before, with prompt=self.instruction(prompt, max_turns) and max_turns=max_turns passed to AgentRequest. Existing callers that pass five arguments get the same request as before.
- AiToolAdapter is hscaffold.extension.adapter.ai.tool.AiToolAdapter. AgentTier and AgentKind are from hscaffold.model.extension.adapter.ai.run.enums. ProviderCatalog is from hscaffold.model.extension.catalog.provider.provider, and ModelEntry (name, turn_limit) from hscaffold.model.extension.catalog.entry.entry.

Test helper tests/engine/orchestrator/run/agent/stand_in_catalog_tool.py
- class StandInCatalogToolAdapter(StandInAiToolAdapter): __init__ takes catalog: Optional[ProviderCatalog] (plus what StandInAiToolAdapter needs); catalog(self) -> Optional[ProviderCatalog] returns it.

### <a id="k05"></a>K05: Tests of the AgentStep model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/model/module/ticket/timing/step/test_step.py`

**Done when:** `uv run pytest tests/model/module/ticket/timing/step -n 2` collects the tests, and they fail only because `AgentStep` does not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the model tests of one step's provider, model, reasoning level and turns, before the code (TKT-4).

Specifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criterion 1. REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md).

What to do: write a new `tests/model/module/ticket/timing/step/test_step.py` with one `TestAgentStep` class holding the six model tests of AGENT.md: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Build every step with `AgentStep.model_validate` and kebab-case keys (`call-id`), as `tests/model/module/ticket/timing/call/test_call.py` does for `AgentCall`, and check that the snake_case key `call_id` is refused. In `test_rejects_bad_values`, parametrise over the fields and assert each field's own exception: a blank string, a non-string, a `bool` or negative `turns`.

Rules: AGENT.md "Tests".

Interface (the tests and the code meet on it): Module hscaffold.model.module.ticket.timing.step.step
- class AgentStep(BaseModel): what one agent call ran on (REQ-T06-18). model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True), the same as AgentCall. Fields, each with Field(description=...) and a validate_&lt;field> mode="before" validator:
  - call_id: str, required (key "call-id"): a non-empty string, stripped. Else SEAgentStepInvalidCallId.
  - task: str, required: a non-empty string, stripped. Else SEAgentStepInvalidTask.
  - agent: str, required: a non-empty string, stripped. Else SEAgentStepInvalidAgent.
  - provider: Optional[str] = None: the provider id, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidProvider.
  - model: Optional[str] = None: the model name, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidModel.
  - reasoning: Optional[str] = None: the reasoning level, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidReasoning.
  - turns: Optional[int] = None: the turns used, None when not known; an int >= 0 otherwise, bool refused. Else SEAgentStepInvalidTurns.

Module hscaffold.model.module.ticket.timing.step.exception (its __init__.py re-exports in a sorted __all__), from agent_step_exceptions.py:
- SEInvalidAgentStepException(SEInvalidModelException) first (from hscaffold.core.exception), then, sorted by name, each subclassing SEInvalidAgentStepException: SEAgentStepInvalidAgent, SEAgentStepInvalidCallId, SEAgentStepInvalidModel, SEAgentStepInvalidProvider, SEAgentStepInvalidReasoning, SEAgentStepInvalidTask, SEAgentStepInvalidTurns.

### <a id="k06"></a>K06: Tests of the Steps section of PROGRESS.md, through two adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/timing/step/test_step.py`

**Done when:** `uv run pytest tests/module/ticket/timing/step -n 2` collects the tests, and they fail only because `TicketSteps` and `AgentStep` do not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the class that records, for each step, its provider, model, reasoning level and turns in the ticket's progress file, before the code (TKT-4). This is ticket criterion 7: a stand-in run through two adapters.

Specifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criteria 1 and 5. REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

What to do: write a new `tests/module/ticket/timing/step/test_step.py` with one `TestTicketSteps` class, in `tmp_path` folders. Cover:
- an absent file, or a file without the section, has no step;
- a recorded step is read back with its values;
- a step with every field unknown is written `not known` in each of the four cells and read back as None;
- the same call id recorded twice returns False and changes nothing;
- `section()` gives exactly the pinned format: heading, blank line, header, separator, one row per step in record order, and a final line feed;
- the other text of an existing PROGRESS.md is kept, including a `## Timings` section written by `TicketTimings`, whose `calls()` reads the same before and after (D47);
- the section is replaced in place before a later `## ` section;
- a heading written with an icon is found;
- a malformed row (wrong cell count, turns not a number) raises `SETicketTimingUnreadable`;
- `step()` through two real adapters, `ClaudeCodeAdapter` (`hscaffold.extension.adapter.ai.claude.claude`) and `CodexAdapter` (`hscaffold.extension.adapter.ai.codex.codex`), on the same request: each step names its own provider (`anthropic`, `openai`) and the model of the request's tier as `adapter.model_for_tier` gives it, the reasoning level's value when the request sets one (`not known` otherwise), and the turns given;
- `step()` with an adapter that has no catalogue, or no model for the tier, gives None for those fields and never raises;
- the class pins its constants.
Build `AgentCall` with `model_validate` and kebab-case keys, as `tests/module/ticket/timing/test_timing.py` does. Build `AgentRequest` directly.

Rules: AGENT.md "Tests". No `unittest.mock`, and the tests pass on Linux, macOS and Windows (`tmp_path`, `encoding="utf-8"`).

Interface (the tests and the code meet on it): Model used (built by another task): hscaffold.model.module.ticket.timing.step.step.AgentStep, kebab-case keys, fields call_id ("call-id"), task, agent: str; provider, model, reasoning: Optional[str]=None; turns: Optional[int]=None. Its exceptions are in hscaffold.model.module.ticket.timing.step.exception, base SEInvalidAgentStepException.

Module hscaffold.module.ticket.timing.step.step
- class TicketSteps: the Steps section of the PROGRESS.md of a ticket.
  - FILE_NAME: ClassVar[str] = "PROGRESS.md"
  - HEADING: ClassVar[str] = "## Steps"
  - NOT_KNOWN: ClassVar[str] = "not known"
  - HEADER: ClassVar[str] = "| Call | Task | Agent | Provider | Model | Reasoning | Turns |"
  - SEPARATOR: ClassVar[str] = "| --- | --- | --- | --- | --- | --- | --- |"
  - CELLS: ClassVar[int] = 7
  - def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None. Attributes: folder, path (folder / FILE_NAME), text_file (TextFile() of hscaffold.core.file.text.text when None), heading (DocumentHeading() of hscaffold.module.document.heading.heading), logger.
  - def steps(self) -> List[AgentStep]: the rows of the section in file order, empty when the file or the section is absent. A "not known" cell reads as None. Raises SETicketTimingUnreadable (hscaffold.module.ticket.timing.exception) when a row cannot be read back, with an ERROR log before.
  - def section(self, steps: Sequence[AgentStep]) -> str: the lines HEADING, "", HEADER, SEPARATOR, then one row per step in the order given, "| {call_id} | {task} | {agent} | {provider} | {model} | {reasoning} | {turns} |" with NOT_KNOWN for each None, joined by TextFile.LINE_END and ending with one TextFile.LINE_END.
  - def record(self, step: AgentStep) -> bool: False and the file unchanged when a recorded step has the same call_id. Otherwise it creates the file with TicketProgressFile(folder).create() (hscaffold.module.ticket.progress.progress) when absent, replaces the section in place or appends it at the end after one blank line, keeps every other line, and returns True.
  - def step(self, call: AgentCall, request: AgentRequest, adapter: AiToolAdapter, turns: Optional[int]) -> AgentStep: call_id, task and agent come from the call. provider is adapter.catalog().provider (None when catalog() is None). model is adapter.model_for_tier(request.tier). reasoning is request.reasoning.value, or None when the request has none. turns is the value given. It catches SECatalogError (hscaffold.extension.catalog.exception) and SEAdapterTierUnknown (hscaffold.model.extension.adapter.ai.exception), logs a WARNING with type(error).__name__ and leaves that field None. Raises nothing.
- AgentCall is from hscaffold.model.module.ticket.timing.call.call, AgentRequest from hscaffold.model.extension.adapter.ai.run.request.request, and AiToolAdapter from hscaffold.extension.adapter.ai.tool.
- No ticket text is logged, only counts and paths.

### <a id="k07"></a>K07: Tests of the worker recording its step and passing its turn limit

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/worker/test_worker.py`

**Done when:** `uv run pytest tests/module/ticket/run/worker -n 2` collects the new tests, and they fail only because `TaskWorker.request` and the step recording do not exist yet. The existing tests still pass. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests that a task worker records the provider, model, reasoning level and turns of its agent call in the ticket's PROGRESS.md, and passes its turn limit to the agent. Write them before the code (TKT-4).

Specifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criteria 1, 2 and 5. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

What to do: add tests to the existing `TestTaskWorker` class of `tests/module/ticket/run/worker/test_worker.py`, reusing its fixtures, its `StandInWorkerAdapter` and its helpers. **Every existing test stays unchanged.** Cover:
- after a run, `TicketSteps(<ticket folder>).steps()` holds one step whose `call_id`, `task` and `agent` equal those of `worker.call`, and whose provider, model, reasoning and turns are what the stand-in adapter gives (None, read as `not known`, where it gives nothing);
- `worker.request` is the request the agent ran with;
- an agent that fails to run (`SEAgentRunError`) still records its step;
- the Timings section is still written as before;
- with an adapter whose catalogue gives no turn limit, the request's `max_turns` is None and its prompt is the `WorkerPrompt` text unchanged (D47).
Coroutines run through `asyncio.run`.

Rules: AGENT.md "Tests". No `unittest.mock`.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.run.worker.worker
- class TaskWorker(AsyncRunnable): constructor, TIMEOUT_S, TESTS_AGENT, BLOCKED_KEY, ASSUMPTIONS_KEY, PROBLEM_KEY, initialize, run and close are unchanged in signature.
  - New attribute request: Optional[AgentRequest] = None (hscaffold.model.extension.adapter.ai.run.request.request), set by the private _agent before the run starts.
  - _agent builds the request with AgentRunRequestBuilder().build(task.id, AgentKind(task.agent), prompt, str(worktree.path), TIMEOUT_S, max_turns=AgentRunRequestBuilder().turn_limit(self.adapter, AgentRunRequestBuilder().tier_for(AgentKind(task.agent)))), using one builder instance.
  - run(): right after TicketTimings(folder).record(self.call), when self.request is not None, it calls TicketSteps(folder).record(TicketSteps(folder).step(self.call, self.request, self.adapter, None)), with one TicketSteps instance and turns None because no adapter reads turns yet. folder is self.root / TicketFlow.TICKETS_FOLDER / self.ticket_id. The step is recorded even when the agent failed to run.

Used (built by other tasks):
- hscaffold.engine.orchestrator.run.agent.request.AgentRunRequestBuilder: build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest; turn_limit(adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]; instruction(prompt: str, max_turns: Optional[int]) -> str; TURN_LIMIT_LINE = "Turn limit: {max_turns} turns. Give your answer before you reach it."
- hscaffold.module.ticket.timing.step.step.TicketSteps(folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None): steps() -> List[AgentStep]; record(step: AgentStep) -> bool; step(call: AgentCall, request: AgentRequest, adapter: AiToolAdapter, turns: Optional[int]) -> AgentStep (provider from adapter.catalog().provider, model from adapter.model_for_tier(request.tier), reasoning from request.reasoning.value, None when unknown, never raises).
- hscaffold.model.module.ticket.timing.step.step.AgentStep: call_id, task, agent: str; provider, model, reasoning: Optional[str]; turns: Optional[int].

### <a id="k08"></a>K08: Progress evidence models, new agent states and the stopped snapshot

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09), [K11](#k11), [K10](#k10), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/run/progress/agent/line/enums.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/agent/evidence/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/agent/evidence/evidence.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/agent/evidence/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/agent/evidence/exception/agent_evidence_exceptions.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/run/evidence/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/run/evidence/evidence.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/run/evidence/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/run/evidence/exception/run_evidence_exceptions.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/run/snapshot/snapshot.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/run/snapshot/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/run/progress/run/snapshot/exception/run_snapshot_exceptions.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/run/progress tests/engine/orchestrator/run/progress tests/core/terminal/progress -n 2` passes. The existing T5.05 tests are unchanged, and K02's and K03's tests may still fail only for their own missing code. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/engine/orchestrator/run/progress` and `uv run mypy src/hscaffold` pass.

**Brief:**

Build the Pydantic models of the evidence that tells each agent state apart, the five new agent states, and the run snapshot's `stopped` flag, so that K01's tests pass.

Specifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Decisions D37 (Pydantic models, no `@classmethod`) and D38 (kebab-case values).

What to do:
- Follow the shape of `ProgressAgentLine` and `RunSnapshot` beside them: a `Field(description=...)` and a `validate_<field>` (`mode="before"`, no `@classmethod`) on every field; `bool` refused where a number is expected; strings stripped and empty ones refused; `None` turned into the default; `extra="forbid"` and `frozen=True`.
- Exceptions live in `exception/<model>_exceptions.py`, the base first and the others sorted by name, re-exported by the package `__init__.py` in a sorted `__all__`.
- Models import only `hscaffold.model` and `hscaffold.core.exception`, and never log.
- Add `stopped` to `RunSnapshot` without changing any other field or validator, so T5.05's tests pass unchanged.
- Add the new members to `AgentLineState` and list them under `Attributes:`.

Rules: AGENT.md "Pydantic models", "File shape", "Exceptions", "Docstrings and comments" (Google style, British English), "Imports", "Typing". At most five Python files per folder.

Interface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.progress.agent.line.enums
- class AgentLineState(StrEnum), @unique, members in this order: RUNNING = "running", WAITING = "waiting", CAPPED = "capped", DEADLOCKED = "deadlocked", FAILED = "failed", SILENT = "silent", STOPPED = "stopped". Docstring Attributes lists all seven.

Module hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence
- class AgentEvidence(BaseModel): what the journal says of one agent beyond its line. model_config = ConfigDict(extra="forbid", frozen=True). Snake_case field names, no alias, each with Field(description=...) and a validate_&lt;field> mode="before" validator:
  - task_id: str, required: a non-empty string, stripped. Else SEAgentEvidenceInvalidTaskId.
  - last_row_at: Optional[datetime] = None: the time of the agent's last journal row, a timezone-aware datetime or None. Else SEAgentEvidenceInvalidLastRowAt.
  - call_started_at: Optional[datetime] = None: the start of the tool call still open, timezone-aware or None. Else SEAgentEvidenceInvalidCallStartedAt.
  - call_timeout_s: Optional[int] = None: the timeout of that call, an int >= 1 (bool refused) or None. Else SEAgentEvidenceInvalidCallTimeoutS.
  - turns: Optional[int] = None: the turns used, an int >= 0 (bool refused) or None. Else SEAgentEvidenceInvalidTurns.
  - turn_limit: Optional[int] = None: the agent's turn limit, an int >= 1 (bool refused) or None. Else SEAgentEvidenceInvalidTurnLimit.
  - failed: bool = False: only a bool, and None becomes False. Else SEAgentEvidenceInvalidFailed.
  - blocked_by: List[str] = []: the task ids the agent waits on, a list of non-empty strings stripped, and None becomes []. Else SEAgentEvidenceInvalidBlockedBy.

Module hscaffold.model.engine.orchestrator.run.progress.agent.evidence.exception (its __init__.py re-exports in a sorted __all__), from agent_evidence_exceptions.py:
- SEInvalidAgentEvidenceException(SEInvalidModelException) first (SEInvalidModelException from hscaffold.core.exception), then, sorted by name, each subclassing SEInvalidAgentEvidenceException: SEAgentEvidenceInvalidBlockedBy, SEAgentEvidenceInvalidCallStartedAt, SEAgentEvidenceInvalidCallTimeoutS, SEAgentEvidenceInvalidFailed, SEAgentEvidenceInvalidLastRowAt, SEAgentEvidenceInvalidTaskId, SEAgentEvidenceInvalidTurnLimit, SEAgentEvidenceInvalidTurns.

Module hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence
- class RunEvidence(BaseModel): what the journal says of a run beyond its snapshot. model_config = ConfigDict(extra="forbid", frozen=True).
  - live: bool = True: whether the run's process is live, only a bool, and None becomes True. Else SERunEvidenceInvalidLive.
  - agents: List[AgentEvidence] = []: AgentEvidence instances or dictionaries that make one, and None becomes []. Else SERunEvidenceInvalidAgents, raised from the item's error.
  - @model_validator(mode="after") validate_tasks: two agents with the same task_id raise SERunEvidenceDuplicateTask.

Module hscaffold.model.engine.orchestrator.run.progress.run.evidence.exception (sorted __all__), from run_evidence_exceptions.py:
- SEInvalidRunEvidenceException(SEInvalidModelException) first, then SERunEvidenceDuplicateTask, SERunEvidenceInvalidAgents and SERunEvidenceInvalidLive, each subclassing SEInvalidRunEvidenceException.

Module hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot
- class RunSnapshot(BaseModel) keeps every field and validator it has, and gains one field after tasks: stopped: bool = Field(default=False, description="Whether the run of an open ticket is not live."). validate_stopped (mode="before") turns None into False and raises SERunSnapshotInvalidStopped for a value that is not a bool.
- hscaffold.model.engine.orchestrator.run.progress.run.snapshot.exception gains SERunSnapshotInvalidStopped(SEInvalidRunSnapshotException), in run_snapshot_exceptions.py in name order and re-exported in the sorted __all__.

### <a id="k12"></a>K12: Each agent's instructions end with its turn limit

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/agent/request.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/agent tests/module/ticket tests/module/rule/efficiency tests/module/spec/mockup -n 2` passes, except K07's worker tests until K15 lands. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/agent` and `uv run mypy src/hscaffold` pass.

**Brief:**

Make the request builder end an agent's instructions with its turn limit when one is set, and carry the same limit in `AgentRequest.max_turns`, so that the rendered instructions and the setting cannot differ. Add the lookup of a tier's turn limit in the provider's catalogue. K04's tests must pass.

Specifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criterion 2. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a call with no `max_turns` builds exactly the request it built before, so the callers in `module/ticket`, `module/rule/efficiency` and `module/spec/mockup` stay unchanged.

What to do: add `TURN_LIMIT_LINE`, `instruction`, `turn_limit` and the optional `max_turns` argument of `build`, as pinned. Each method gets a Google docstring with `Args`, `Returns` and `Raises` where they apply. Logging: DEBUG for decisions, WARNING for an unreadable catalogue or an unknown tier, INFO in `build`.

Rules: AGENT.md "Layers" (engine may import extension, core and model), "Logging", "Docstrings and comments", "Typing".

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.agent.request
- class AgentRunRequestBuilder: keeps KIND_TIERS, READ_ONLY_KINDS, READ_ONLY_TOOLS, EDITING_TOOLS, __init__(self, logger: Optional[Logger] = None), tier_for and tools_for unchanged.
  - New TURN_LIMIT_LINE: ClassVar[str] = "Turn limit: {max_turns} turns. Give your answer before you reach it."
  - def instruction(self, prompt: str, max_turns: Optional[int]) -> str: the prompt unchanged when max_turns is None, else prompt.rstrip() + "\n\n" + TURN_LIMIT_LINE.format(max_turns=max_turns). The result ends with the line.
  - def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]: the turn_limit of the ModelEntry of adapter.catalog().models whose name is adapter.model_for_tier(tier). It is None when catalog() is None, no entry has that name, or the limit is not known. It catches SECatalogError (hscaffold.extension.catalog.exception) and SEAdapterTierUnknown (hscaffold.model.extension.adapter.ai.exception) with a WARNING log of type(error).__name__ and returns None. Raises nothing.
  - def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest: as before, with prompt=self.instruction(prompt, max_turns) and max_turns=max_turns passed to AgentRequest. Existing callers that pass five arguments get the same request as before.
- AiToolAdapter is hscaffold.extension.adapter.ai.tool.AiToolAdapter. AgentTier and AgentKind are from hscaffold.model.extension.adapter.ai.run.enums. ProviderCatalog is from hscaffold.model.extension.catalog.provider.provider, and ModelEntry (name, turn_limit) from hscaffold.model.extension.catalog.entry.entry.

Test helper tests/engine/orchestrator/run/agent/stand_in_catalog_tool.py
- class StandInCatalogToolAdapter(StandInAiToolAdapter): __init__ takes catalog: Optional[ProviderCatalog] (plus what StandInAiToolAdapter needs); catalog(self) -> Optional[ProviderCatalog] returns it.

### <a id="k13"></a>K13: AgentStep model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K14](#k14), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/timing/step/__init__.py`
- `src/hscaffold/model/module/ticket/timing/step/step.py`
- `src/hscaffold/model/module/ticket/timing/step/exception/__init__.py`
- `src/hscaffold/model/module/ticket/timing/step/exception/agent_step_exceptions.py`

**Done when:** `uv run pytest tests/model/module/ticket/timing -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/ticket/timing` and `uv run mypy src/hscaffold` pass.

**Brief:**

Build the Pydantic model of what one agent call ran on (provider, model, reasoning level, turns), next to `AgentCall`, so that K05's tests pass.

Specifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criterion 1. REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). Decisions D37 and D38 (kebab-case keys, as `AgentCall` reads them).

What to do:
- Follow `src/hscaffold/model/module/ticket/timing/call/call.py` for the config, the docstrings and the validators.
- Exceptions go in `exception/agent_step_exceptions.py`, the base first and the others sorted by name, re-exported by `exception/__init__.py` in a sorted `__all__`.
- The model never logs.

Rules: AGENT.md "Pydantic models", "File shape", "Exceptions", "Docstrings and comments", "Typing".

Interface (the tests and the code meet on it): Module hscaffold.model.module.ticket.timing.step.step
- class AgentStep(BaseModel): what one agent call ran on (REQ-T06-18). model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True), the same as AgentCall. Fields, each with Field(description=...) and a validate_&lt;field> mode="before" validator:
  - call_id: str, required (key "call-id"): a non-empty string, stripped. Else SEAgentStepInvalidCallId.
  - task: str, required: a non-empty string, stripped. Else SEAgentStepInvalidTask.
  - agent: str, required: a non-empty string, stripped. Else SEAgentStepInvalidAgent.
  - provider: Optional[str] = None: the provider id, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidProvider.
  - model: Optional[str] = None: the model name, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidModel.
  - reasoning: Optional[str] = None: the reasoning level, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidReasoning.
  - turns: Optional[int] = None: the turns used, None when not known; an int >= 0 otherwise, bool refused. Else SEAgentStepInvalidTurns.

Module hscaffold.model.module.ticket.timing.step.exception (its __init__.py re-exports in a sorted __all__), from agent_step_exceptions.py:
- SEInvalidAgentStepException(SEInvalidModelException) first (from hscaffold.core.exception), then, sorted by name, each subclassing SEInvalidAgentStepException: SEAgentStepInvalidAgent, SEAgentStepInvalidCallId, SEAgentStepInvalidModel, SEAgentStepInvalidProvider, SEAgentStepInvalidReasoning, SEAgentStepInvalidTask, SEAgentStepInvalidTurns.

### <a id="k09"></a>K09: Agent state judge and deadlock finder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K08](#k08) | [K10](#k10), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/progress/state/__init__.py`
- `src/hscaffold/engine/orchestrator/run/progress/state/state.py`
- `src/hscaffold/engine/orchestrator/run/progress/deadlock/__init__.py`
- `src/hscaffold/engine/orchestrator/run/progress/deadlock/deadlock.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/progress/state tests/engine/orchestrator/run/progress/deadlock -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/progress` and `uv run mypy src/hscaffold` pass.

**Brief:**

Build the engine classes that tell each agent state apart from its own evidence: live within a long tool call's timeout, silent, capped, deadlocked, stopped and failed. One agent's failure marks only that agent. K02's tests must pass.

Specifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and the orchestrator in docs/technical/architecture.md.

What to do:
- Write `DeadlockFinder` and `AgentStateJudge` exactly as the interface pins them.
- The silence limit is the ClassVar `SILENT_AFTER_S` with a constructor override. **Do not add `orchestrator.silent-after-s` to `OrchestratorConfig` or `conf/app.yaml`**: the key is Proposed in REQ-T06-13, and `src/hscaffold/conf/app.yaml` is held by T5.31.
- The default `now` is a private method returning `datetime.now(UTC)`. The judge holds no module-level code.

Rules: AGENT.md "Layers" (engine imports only engine, extension, core and model), "File shape", "Logging" (the logger is the last argument and stored by the class, lazy arguments, DEBUG for decisions, INFO for what was done), "Docstrings and comments", "Typing" (no `|`, no `Any`), and the method banners (sync before async).

Interface (the tests and the code meet on it): Models used (built by another task): AgentLineState gains CAPPED "capped", DEADLOCKED "deadlocked", FAILED "failed", SILENT "silent" and STOPPED "stopped" beside RUNNING and WAITING (hscaffold.model.engine.orchestrator.run.progress.agent.line.enums). AgentEvidence(task_id: str, last_row_at: Optional[datetime]=None, call_started_at: Optional[datetime]=None, call_timeout_s: Optional[int]=None, turns: Optional[int]=None, turn_limit: Optional[int]=None, failed: bool=False, blocked_by: List[str]=[]) is in hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence. RunEvidence(live: bool=True, agents: List[AgentEvidence]=[]) is in hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence. RunSnapshot gains stopped: bool=False. ProgressAgentLine (task_id, agent, tier, state, doing, result, tokens) is unchanged.

Module hscaffold.engine.orchestrator.run.progress.deadlock.deadlock
- class DeadlockFinder: finds the tasks that block each other.
  - def __init__(self, logger: Optional[Logger] = None) -> None
  - def partners(self, blocked_by: Dict[str, List[str]]) -> Dict[str, List[str]]: maps each task that lies on a cycle of at least two tasks of blocked_by to the other tasks of its cycles, sorted and unique. Tasks on no cycle are absent. A task blocked only by itself, or by a task that is not a key, is on no cycle. Raises nothing.

Module hscaffold.engine.orchestrator.run.progress.state.state
- class AgentStateJudge: tells each agent state apart from its own evidence (REQ-T06-13).
  - SILENT_AFTER_S: ClassVar[int] = 300
  - CAPPED_TEXT: ClassVar[str] = "capped, {turns} of {turn_limit} turns"
  - DEADLOCKED_TEXT: ClassVar[str] = "deadlocked with {tasks}" (tasks joined by ", ")
  - SILENT_TEXT: ClassVar[str] = "silent for {minutes} minutes"; SILENT_ONE_TEXT: ClassVar[str] = "silent for 1 minute"
  - FAILED_TEXT: ClassVar[str] = "failed"; STOPPED_TEXT: ClassVar[str] = "stopped"
  - def __init__(self, silent_after_s: Optional[int] = None, now: Optional[Callable[[], datetime]] = None, finder: Optional[DeadlockFinder] = None, logger: Optional[Logger] = None) -> None. The defaults are SILENT_AFTER_S, lambda-free datetime.now(UTC) through a private method, and DeadlockFinder(). Attributes: silent_after_s (int), now (Callable[[], datetime]), finder, logger.
  - def silent_text(self, silent_s: float) -> str: SILENT_ONE_TEXT when int(silent_s // 60) is 1, else SILENT_TEXT with minutes = int(silent_s // 60).
  - def state(self, line: ProgressAgentLine, evidence: Optional[AgentEvidence], partners: List[str], live: bool, now: datetime) -> ProgressAgentLine. It returns a copy (model_copy) with state and doing changed, or the line itself. Rules in order:
    (1) evidence and evidence.failed: FAILED, doing FAILED_TEXT.
    (2) evidence with turns and turn_limit both known and turns >= turn_limit: CAPPED, doing CAPPED_TEXT.
    (3) partners not empty: DEADLOCKED, doing DEADLOCKED_TEXT.
    (4) line.state is not RUNNING: unchanged.
    (5) not live: STOPPED, doing STOPPED_TEXT.
    (6) evidence with call_started_at and call_timeout_s known and (now - call_started_at).total_seconds() &lt;= call_timeout_s: unchanged (live during a long tool call).
    (7) evidence with last_row_at known and (now - last_row_at).total_seconds() > silent_after_s: SILENT, doing silent_text of that duration.
    (8) otherwise unchanged.
  - def judge(self, snapshot: RunSnapshot, evidence: Optional[RunEvidence]) -> RunSnapshot. With evidence None it returns the snapshot given. Otherwise it reads now once, computes the partners with finder.partners({agent.task_id: agent.blocked_by for agent in evidence.agents}), and returns snapshot.model_copy(update={"agents": [state(line, the evidence of line.task_id or None, partners.get(line.task_id, []), evidence.live, now) for each line], "stopped": not evidence.live}). Raises nothing.
- Logs at DEBUG for each decision and at INFO for each judged snapshot (count of lines changed). Never logs ticket text.

### <a id="k11"></a>K11: Printer shows the new states and a stopped run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K08](#k08) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/terminal/progress/report.py`

**Done when:** `uv run pytest tests/core/terminal/progress tests/engine/orchestrator/run/progress -n 2` passes for the printer tests, every T5.05 test unchanged. K10's reporter tests may still fail only if K10 has not landed. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/core/terminal/progress` and `uv run mypy src/hscaffold` pass.

**Brief:**

Teach `ProgressReportPrinter` the new agent states, each with the badge of an existing `LineKind`, and add `stopped` to the header of a run that is not live, so that K03's printer tests pass. A snapshot with no such state prints exactly as in T5.05 (criterion 9).

Specifications: S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md): States; Narrow terminals and plain output; Accessibility, where meaning is never carried by colour alone, and the doing text the judge writes carries the word. REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

What to do:
- Extend `STATE_KINDS` and add `STOPPED_WORD` as pinned.
- **Do not add a `LineKind` or an icon.** The theme's icons live in `src/hscaffold/conf/app.yaml`, which T5.31 holds, so reuse the existing kinds.
- Keep plain mode free of escapes, returns and box drawing.

Rules: AGENT.md "Layers" (core imports only core and model), "Logging", "Docstrings and comments", "Typing".

Interface (the tests and the code meet on it): Models (built by another task): AgentLineState (hscaffold.model.engine.orchestrator.run.progress.agent.line.enums) has RUNNING, WAITING, CAPPED "capped", DEADLOCKED "deadlocked", FAILED "failed", SILENT "silent" and STOPPED "stopped". AgentEvidence(task_id: str, last_row_at: Optional[datetime]=None, call_started_at: Optional[datetime]=None, call_timeout_s: Optional[int]=None, turns: Optional[int]=None, turn_limit: Optional[int]=None, failed: bool=False, blocked_by: List[str]=[]) is in hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence. RunEvidence(live: bool=True, agents: List[AgentEvidence]=[]) is in hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence. RunSnapshot (hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot) gains stopped: bool=False.

Judge (built by another task): hscaffold.engine.orchestrator.run.progress.state.state.AgentStateJudge(silent_after_s: Optional[int]=None, now: Optional[Callable[[], datetime]]=None, finder: Optional[DeadlockFinder]=None, logger: Optional[Logger]=None).
- SILENT_AFTER_S = 300
- doing texts: CAPPED_TEXT "capped, {turns} of {turn_limit} turns", DEADLOCKED_TEXT "deadlocked with {tasks}", SILENT_TEXT "silent for {minutes} minutes", SILENT_ONE_TEXT "silent for 1 minute", FAILED_TEXT "failed", STOPPED_TEXT "stopped"
- judge(snapshot: RunSnapshot, evidence: Optional[RunEvidence]) -> RunSnapshot: None gives the snapshot back, and live=False sets stopped=True. A RUNNING agent within an open call's timeout stays RUNNING unchanged.

Module hscaffold.engine.orchestrator.run.progress.source.source
- class ProgressSource(ABC): keeps @abstractmethod read(self) -> RunSnapshot, and gains a concrete public method def evidence(self) -> Optional[RunEvidence]. Its default returns None, and its docstring says a source may raise SEProgressSourceError when the journal cannot be read.

Module hscaffold.engine.orchestrator.run.progress.progress
- class ProgressReporter: def __init__(self, source: ProgressSource, meter: MachineMeter, printer: ProgressReportPrinter, config: Optional[OrchestratorConfig] = None, clock: Optional[Callable[[], float]] = None, judge: Optional[AgentStateJudge] = None, logger: Optional[Logger] = None) -> None. New attribute judge (AgentStateJudge(), with no argument, when None). arm, report_now and tick are unchanged.
  - build_report(self) -> ProgressReport: reads the snapshot as before (SEProgressError: WARNING log and snapshot None). When the snapshot is not None, it calls self.source.evidence(); an SEProgressError there gives a WARNING with type(error).__name__ and evidence None. Then snapshot = self.judge.judge(snapshot, evidence). The rest is unchanged.

Module hscaffold.core.terminal.progress.report
- class ProgressReportPrinter: STATE_KINDS: ClassVar[Dict[AgentLineState, LineKind]] maps RUNNING to LineKind.RUNNING, WAITING to LineKind.WAITING, CAPPED to LineKind.REFUSED, DEADLOCKED to LineKind.FAILED, FAILED to LineKind.FAILED, SILENT to LineKind.WARNING and STOPPED to LineKind.SKIPPED (LineKind from hscaffold.core.terminal.output.theme.enums, unchanged).
  - New STOPPED_WORD: ClassVar[str] = "stopped". _header appends "   " + STOPPED_WORD after "report N" when snapshot.stopped is True. Every other line is unchanged, and lines(report) and print_report(report) keep their signatures.

Test helper tests/engine/orchestrator/run/progress/evidence_stand_in.py
- class EvidenceSourceStandIn(ProgressSourceStandIn): __init__(self, snapshot: Optional[RunSnapshot] = None, evidence: Optional[RunEvidence] = None, fail_evidence: bool = False) -> None; evidence(self) -> Optional[RunEvidence] raises SEProgressSourceError (hscaffold.engine.orchestrator.run.progress.exception) when fail_evidence, else returns evidence.

### <a id="k14"></a>K14: Steps section of PROGRESS.md

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K13](#k13) | [K15](#k15), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/timing/step/__init__.py`
- `src/hscaffold/module/ticket/timing/step/step.py`

**Done when:** `uv run pytest tests/module/ticket/timing -n 2` passes, the T5.12 tests of `test_timing.py` unchanged. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/timing` and `uv run mypy src/hscaffold` pass.

**Brief:**

Build `TicketSteps`, the class that reads and writes the `## Steps` section of a ticket's PROGRESS.md, and builds each step from the call, the request and the adapter. Provider, model, reasoning level and turns are each `not known` when they cannot be read. K06's tests must pass.

Specifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criteria 1 and 5. REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): the `## Timings` section of T5.12 and its pinned format stay as they are, and `src/hscaffold/module/ticket/timing/timing.py` is not changed.

What to do:
- Write the class as pinned, following the shape of `TicketTimings` in `src/hscaffold/module/ticket/timing/timing.py`: section bounds by `DocumentHeading.same`, rows between the header and the first non-table line, the file created through `TicketProgressFile` when absent, every other line kept.
- Raise `SETicketTimingUnreadable` (existing, `hscaffold.module.ticket.timing.exception`) with a two-sentence message (exception-and-log-messages skill) and an ERROR log just before.
- No ticket text is logged.

Rules: AGENT.md "Layers" (module may import engine, extension, core and model), "File shape", "Logging", "Messages", "Docstrings and comments", "Typing", "Data and enums" (`encoding="utf-8"` through `TextFile`).

Interface (the tests and the code meet on it): Model used (built by another task): hscaffold.model.module.ticket.timing.step.step.AgentStep, kebab-case keys, fields call_id ("call-id"), task, agent: str; provider, model, reasoning: Optional[str]=None; turns: Optional[int]=None. Its exceptions are in hscaffold.model.module.ticket.timing.step.exception, base SEInvalidAgentStepException.

Module hscaffold.module.ticket.timing.step.step
- class TicketSteps: the Steps section of the PROGRESS.md of a ticket.
  - FILE_NAME: ClassVar[str] = "PROGRESS.md"
  - HEADING: ClassVar[str] = "## Steps"
  - NOT_KNOWN: ClassVar[str] = "not known"
  - HEADER: ClassVar[str] = "| Call | Task | Agent | Provider | Model | Reasoning | Turns |"
  - SEPARATOR: ClassVar[str] = "| --- | --- | --- | --- | --- | --- | --- |"
  - CELLS: ClassVar[int] = 7
  - def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None. Attributes: folder, path (folder / FILE_NAME), text_file (TextFile() of hscaffold.core.file.text.text when None), heading (DocumentHeading() of hscaffold.module.document.heading.heading), logger.
  - def steps(self) -> List[AgentStep]: the rows of the section in file order, empty when the file or the section is absent. A "not known" cell reads as None. Raises SETicketTimingUnreadable (hscaffold.module.ticket.timing.exception) when a row cannot be read back, with an ERROR log before.
  - def section(self, steps: Sequence[AgentStep]) -> str: the lines HEADING, "", HEADER, SEPARATOR, then one row per step in the order given, "| {call_id} | {task} | {agent} | {provider} | {model} | {reasoning} | {turns} |" with NOT_KNOWN for each None, joined by TextFile.LINE_END and ending with one TextFile.LINE_END.
  - def record(self, step: AgentStep) -> bool: False and the file unchanged when a recorded step has the same call_id. Otherwise it creates the file with TicketProgressFile(folder).create() (hscaffold.module.ticket.progress.progress) when absent, replaces the section in place or appends it at the end after one blank line, keeps every other line, and returns True.
  - def step(self, call: AgentCall, request: AgentRequest, adapter: AiToolAdapter, turns: Optional[int]) -> AgentStep: call_id, task and agent come from the call. provider is adapter.catalog().provider (None when catalog() is None). model is adapter.model_for_tier(request.tier). reasoning is request.reasoning.value, or None when the request has none. turns is the value given. It catches SECatalogError (hscaffold.extension.catalog.exception) and SEAdapterTierUnknown (hscaffold.model.extension.adapter.ai.exception), logs a WARNING with type(error).__name__ and leaves that field None. Raises nothing.
- AgentCall is from hscaffold.model.module.ticket.timing.call.call, AgentRequest from hscaffold.model.extension.adapter.ai.run.request.request, and AiToolAdapter from hscaffold.extension.adapter.ai.tool.
- No ticket text is logged, only counts and paths.

### <a id="k10"></a>K10: Reporter reads the evidence and judges each agent

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K08](#k08), [K09](#k09) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/progress/progress.py`
- `src/hscaffold/engine/orchestrator/run/progress/source/source.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/progress tests/core/terminal/progress -n 2` passes, every T5.05 test unchanged. K11's printer tests may still fail only if K11 has not landed. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/progress` and `uv run mypy src/hscaffold` pass.

**Brief:**

Wire the state judge into the progress report. The source gives its evidence through a new non-abstract `ProgressSource.evidence()`, and `ProgressReporter.build_report` judges the snapshot with it, so that K03's reporter tests pass. A source that gives no evidence prints the report of T5.05 unchanged (criterion 9).

Specifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), keeping NFR-PERF-07 (a report every 2 minutes, no model call). S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

What to do:
- Change only what the interface pins. Keep `arm`, `report_now`, `tick` and the order of the constructor arguments, with `judge` inserted before `logger`.
- `evidence()` must not be abstract, so `tests/engine/orchestrator/run/progress/source_stand_in.py` keeps working unchanged.
- Log a WARNING with `type(error).__name__` when the evidence cannot be read.

Rules: AGENT.md "Layers", "Logging", "Docstrings and comments", "Typing", and the method banners.

Interface (the tests and the code meet on it): Models (built by another task): AgentLineState (hscaffold.model.engine.orchestrator.run.progress.agent.line.enums) has RUNNING, WAITING, CAPPED "capped", DEADLOCKED "deadlocked", FAILED "failed", SILENT "silent" and STOPPED "stopped". AgentEvidence(task_id: str, last_row_at: Optional[datetime]=None, call_started_at: Optional[datetime]=None, call_timeout_s: Optional[int]=None, turns: Optional[int]=None, turn_limit: Optional[int]=None, failed: bool=False, blocked_by: List[str]=[]) is in hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence. RunEvidence(live: bool=True, agents: List[AgentEvidence]=[]) is in hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence. RunSnapshot (hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot) gains stopped: bool=False.

Judge (built by another task): hscaffold.engine.orchestrator.run.progress.state.state.AgentStateJudge(silent_after_s: Optional[int]=None, now: Optional[Callable[[], datetime]]=None, finder: Optional[DeadlockFinder]=None, logger: Optional[Logger]=None).
- SILENT_AFTER_S = 300
- doing texts: CAPPED_TEXT "capped, {turns} of {turn_limit} turns", DEADLOCKED_TEXT "deadlocked with {tasks}", SILENT_TEXT "silent for {minutes} minutes", SILENT_ONE_TEXT "silent for 1 minute", FAILED_TEXT "failed", STOPPED_TEXT "stopped"
- judge(snapshot: RunSnapshot, evidence: Optional[RunEvidence]) -> RunSnapshot: None gives the snapshot back, and live=False sets stopped=True. A RUNNING agent within an open call's timeout stays RUNNING unchanged.

Module hscaffold.engine.orchestrator.run.progress.source.source
- class ProgressSource(ABC): keeps @abstractmethod read(self) -> RunSnapshot, and gains a concrete public method def evidence(self) -> Optional[RunEvidence]. Its default returns None, and its docstring says a source may raise SEProgressSourceError when the journal cannot be read.

Module hscaffold.engine.orchestrator.run.progress.progress
- class ProgressReporter: def __init__(self, source: ProgressSource, meter: MachineMeter, printer: ProgressReportPrinter, config: Optional[OrchestratorConfig] = None, clock: Optional[Callable[[], float]] = None, judge: Optional[AgentStateJudge] = None, logger: Optional[Logger] = None) -> None. New attribute judge (AgentStateJudge(), with no argument, when None). arm, report_now and tick are unchanged.
  - build_report(self) -> ProgressReport: reads the snapshot as before (SEProgressError: WARNING log and snapshot None). When the snapshot is not None, it calls self.source.evidence(); an SEProgressError there gives a WARNING with type(error).__name__ and evidence None. Then snapshot = self.judge.judge(snapshot, evidence). The rest is unchanged.

Module hscaffold.core.terminal.progress.report
- class ProgressReportPrinter: STATE_KINDS: ClassVar[Dict[AgentLineState, LineKind]] maps RUNNING to LineKind.RUNNING, WAITING to LineKind.WAITING, CAPPED to LineKind.REFUSED, DEADLOCKED to LineKind.FAILED, FAILED to LineKind.FAILED, SILENT to LineKind.WARNING and STOPPED to LineKind.SKIPPED (LineKind from hscaffold.core.terminal.output.theme.enums, unchanged).
  - New STOPPED_WORD: ClassVar[str] = "stopped". _header appends "   " + STOPPED_WORD after "report N" when snapshot.stopped is True. Every other line is unchanged, and lines(report) and print_report(report) keep their signatures.

Test helper tests/engine/orchestrator/run/progress/evidence_stand_in.py
- class EvidenceSourceStandIn(ProgressSourceStandIn): __init__(self, snapshot: Optional[RunSnapshot] = None, evidence: Optional[RunEvidence] = None, fail_evidence: bool = False) -> None; evidence(self) -> Optional[RunEvidence] raises SEProgressSourceError (hscaffold.engine.orchestrator.run.progress.exception) when fail_evidence, else returns evidence.

### <a id="k15"></a>K15: Worker records each step and passes its turn limit

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K12](#k12), [K14](#k14) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/worker/worker.py`

**Done when:** `uv run pytest tests/module/ticket -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/run/worker` and `uv run mypy src/hscaffold` pass.

**Brief:**

Wire the step recording and the turn limit into `TaskWorker`. The worker keeps the request it ran with, passes the turn limit of its tier from the provider's catalogue to the request builder, and records the step after the timings, even when the agent failed to run. K07's tests must pass.

Specifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criteria 1, 2 and 5. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): every existing worker test passes unchanged, and while the packaged catalogues give no turn limit, the prompt stays the `WorkerPrompt` text.

What to do: change only what the interface pins. Add the `request` attribute in `__init__` with `Attributes:` docs, set it in `_agent` before the run, and record the step in `run()` right after `TicketTimings(...).record(self.call)`. Turns are recorded as None, because no adapter reads them yet. Log at DEBUG when the step is recorded.

Rules: AGENT.md "Layers", "Lifecycle and factories" (the worker stays an `AsyncRunnable` built by its factory, unchanged), "Logging", "Docstrings and comments", "Typing", and the banners (sync before async).

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.run.worker.worker
- class TaskWorker(AsyncRunnable): constructor, TIMEOUT_S, TESTS_AGENT, BLOCKED_KEY, ASSUMPTIONS_KEY, PROBLEM_KEY, initialize, run and close are unchanged in signature.
  - New attribute request: Optional[AgentRequest] = None (hscaffold.model.extension.adapter.ai.run.request.request), set by the private _agent before the run starts.
  - _agent builds the request with AgentRunRequestBuilder().build(task.id, AgentKind(task.agent), prompt, str(worktree.path), TIMEOUT_S, max_turns=AgentRunRequestBuilder().turn_limit(self.adapter, AgentRunRequestBuilder().tier_for(AgentKind(task.agent)))), using one builder instance.
  - run(): right after TicketTimings(folder).record(self.call), when self.request is not None, it calls TicketSteps(folder).record(TicketSteps(folder).step(self.call, self.request, self.adapter, None)), with one TicketSteps instance and turns None because no adapter reads turns yet. folder is self.root / TicketFlow.TICKETS_FOLDER / self.ticket_id. The step is recorded even when the agent failed to run.

Used (built by other tasks):
- hscaffold.engine.orchestrator.run.agent.request.AgentRunRequestBuilder: build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest; turn_limit(adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]; instruction(prompt: str, max_turns: Optional[int]) -> str; TURN_LIMIT_LINE = "Turn limit: {max_turns} turns. Give your answer before you reach it."
- hscaffold.module.ticket.timing.step.step.TicketSteps(folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None): steps() -> List[AgentStep]; record(step: AgentStep) -> bool; step(call: AgentCall, request: AgentRequest, adapter: AiToolAdapter, turns: Optional[int]) -> AgentStep (provider from adapter.catalog().provider, model from adapter.model_for_tier(request.tier), reasoning from request.reasoning.value, None when unknown, never raises).
- hscaffold.model.module.ticket.timing.step.step.AgentStep: call_id, task, agent: str; provider, model, reasoning: Optional[str]; turns: Optional[int].

### <a id="k16"></a>K16: READMEs of the orchestrator, the progress models and the terminal

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/README.md`
- `src/hscaffold/model/engine/orchestrator/run/progress/README.md`
- `src/hscaffold/core/terminal/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/run/progress` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/terminal` print nothing.

**Brief:**

Update the three READMEs of the folders whose code this ticket changes (TKT-29).

Specifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and docs/technical/architecture.md.

What to write:
- `src/hscaffold/engine/orchestrator/README.md`:
  - how the progress report tells each agent state apart (`AgentStateJudge`, `DeadlockFinder`, `ProgressSource.evidence`, `ProgressReporter`'s judge), its precedence (failed, capped, deadlocked, stopped, live within a call's timeout, silent) and the silence limit of 300 seconds;
  - that one agent's failure never marks the run;
  - that the report is unchanged when no state shows;
  - the turn-limit line `AgentRunRequestBuilder` appends.
  Update its Mermaid diagram to show the judge between the source and the printer.
- `src/hscaffold/model/engine/orchestrator/run/progress/README.md`: `AgentEvidence`, `RunEvidence`, the new `AgentLineState` members and `RunSnapshot.stopped`.
- `src/hscaffold/core/terminal/README.md`: the printer's new states, their badges and the `stopped` header word.

Follow the `readme` skill (`.claude/skills/readme/`): the root README's shape, the sections in order, and prose on how it works. **Do not draw or change any `.graphify/` folder**: graphs are drawn when the phase ends. Leave the container READMEs (`src/hscaffold/engine/README.md`, `src/hscaffold/model/README.md`, `src/hscaffold/core/README.md`, `src/hscaffold/model/engine/orchestrator/README.md`) alone. British English, no em dash.

### <a id="k17"></a>K17: READMEs of the ticket module and its models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K13](#k13), [K14](#k14), [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/model/module/ticket/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` print nothing.

**Brief:**

Update the two READMEs of the ticket folders whose code this ticket changes (TKT-29).

Specifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

What to write:
- `src/hscaffold/module/ticket/README.md`:
  - the new `## Steps` section of PROGRESS.md written by `TicketSteps` (provider, model, reasoning level, turns, each `not known` when it cannot be read), beside the unchanged `## Timings` section of T5.12;
  - how `TaskWorker` records the step after each call and passes its tier's turn limit from the provider's catalogue.
  Update its Mermaid diagram.
- `src/hscaffold/model/module/ticket/README.md`: the `AgentStep` model beside `AgentCall`.

Follow the `readme` skill (`.claude/skills/readme/`). **Do not draw or change any `.graphify/` folder.** Leave the container READMEs (`src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`) alone. British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the progress evidence models, the new agent states and the stopped snapshot",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/orchestrator/run/progress/agent/line/test_enums.py",
      "tests/model/engine/orchestrator/run/progress/agent/evidence/test_evidence.py",
      "tests/model/engine/orchestrator/run/progress/run/evidence/test_evidence.py",
      "tests/model/engine/orchestrator/run/progress/run/snapshot/test_snapshot.py"
    ],
    "brief": "Write the model tests of the evidence the progress report reads, before the code (TKT-4).\n\nSpecifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhat to do:\n- Update `tests/model/engine/orchestrator/run/progress/agent/line/test_enums.py`: its `TestEnums` class pins the seven members of `AgentLineState` in the interface's order. Keep the kebab-case, one-member-per-value, build-from-value and unknown-value tests.\n- New `tests/model/engine/orchestrator/run/progress/agent/evidence/test_evidence.py`: one `TestAgentEvidence` class with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). `test_rejects_bad_values` is parametrised over every field and asserts each field's own exception: a naive datetime, a `bool` where an int is expected, a negative turn count, a turn limit of 0, a timeout of 0, a blank task id, a blank `blocked_by` item.\n- New `tests/model/engine/orchestrator/run/progress/run/evidence/test_evidence.py`: one `TestRunEvidence` class with the same six tests. Add one that gives two agents with the same `task_id` and expects `SERunEvidenceDuplicateTask`, and one that builds the agents from dictionaries.\n- Add tests to `tests/model/engine/orchestrator/run/progress/run/snapshot/test_snapshot.py`, keeping its existing tests unchanged: `stopped` defaults to `False`, `None` becomes `False`, a non-bool raises `SERunSnapshotInvalidStopped`, and it survives a round trip.\n\nRules: AGENT.md \"Tests\". No `__init__.py`, no `unittest.mock`, and test names that read as sentences. Assert the exception class, imported from its `exception` package.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.progress.agent.line.enums\n- class AgentLineState(StrEnum), @unique, members in this order: RUNNING = \"running\", WAITING = \"waiting\", CAPPED = \"capped\", DEADLOCKED = \"deadlocked\", FAILED = \"failed\", SILENT = \"silent\", STOPPED = \"stopped\". Docstring Attributes lists all seven.\n\nModule hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence\n- class AgentEvidence(BaseModel): what the journal says of one agent beyond its line. model_config = ConfigDict(extra=\"forbid\", frozen=True). Snake_case field names, no alias, each with Field(description=...) and a validate_<field> mode=\"before\" validator:\n  - task_id: str, required: a non-empty string, stripped. Else SEAgentEvidenceInvalidTaskId.\n  - last_row_at: Optional[datetime] = None: the time of the agent's last journal row, a timezone-aware datetime or None. Else SEAgentEvidenceInvalidLastRowAt.\n  - call_started_at: Optional[datetime] = None: the start of the tool call still open, timezone-aware or None. Else SEAgentEvidenceInvalidCallStartedAt.\n  - call_timeout_s: Optional[int] = None: the timeout of that call, an int >= 1 (bool refused) or None. Else SEAgentEvidenceInvalidCallTimeoutS.\n  - turns: Optional[int] = None: the turns used, an int >= 0 (bool refused) or None. Else SEAgentEvidenceInvalidTurns.\n  - turn_limit: Optional[int] = None: the agent's turn limit, an int >= 1 (bool refused) or None. Else SEAgentEvidenceInvalidTurnLimit.\n  - failed: bool = False: only a bool, and None becomes False. Else SEAgentEvidenceInvalidFailed.\n  - blocked_by: List[str] = []: the task ids the agent waits on, a list of non-empty strings stripped, and None becomes []. Else SEAgentEvidenceInvalidBlockedBy.\n\nModule hscaffold.model.engine.orchestrator.run.progress.agent.evidence.exception (its __init__.py re-exports in a sorted __all__), from agent_evidence_exceptions.py:\n- SEInvalidAgentEvidenceException(SEInvalidModelException) first (SEInvalidModelException from hscaffold.core.exception), then, sorted by name, each subclassing SEInvalidAgentEvidenceException: SEAgentEvidenceInvalidBlockedBy, SEAgentEvidenceInvalidCallStartedAt, SEAgentEvidenceInvalidCallTimeoutS, SEAgentEvidenceInvalidFailed, SEAgentEvidenceInvalidLastRowAt, SEAgentEvidenceInvalidTaskId, SEAgentEvidenceInvalidTurnLimit, SEAgentEvidenceInvalidTurns.\n\nModule hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence\n- class RunEvidence(BaseModel): what the journal says of a run beyond its snapshot. model_config = ConfigDict(extra=\"forbid\", frozen=True).\n  - live: bool = True: whether the run's process is live, only a bool, and None becomes True. Else SERunEvidenceInvalidLive.\n  - agents: List[AgentEvidence] = []: AgentEvidence instances or dictionaries that make one, and None becomes []. Else SERunEvidenceInvalidAgents, raised from the item's error.\n  - @model_validator(mode=\"after\") validate_tasks: two agents with the same task_id raise SERunEvidenceDuplicateTask.\n\nModule hscaffold.model.engine.orchestrator.run.progress.run.evidence.exception (sorted __all__), from run_evidence_exceptions.py:\n- SEInvalidRunEvidenceException(SEInvalidModelException) first, then SERunEvidenceDuplicateTask, SERunEvidenceInvalidAgents and SERunEvidenceInvalidLive, each subclassing SEInvalidRunEvidenceException.\n\nModule hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot\n- class RunSnapshot(BaseModel) keeps every field and validator it has, and gains one field after tasks: stopped: bool = Field(default=False, description=\"Whether the run of an open ticket is not live.\"). validate_stopped (mode=\"before\") turns None into False and raises SERunSnapshotInvalidStopped for a value that is not a bool.\n- hscaffold.model.engine.orchestrator.run.progress.run.snapshot.exception gains SERunSnapshotInvalidStopped(SEInvalidRunSnapshotException), in run_snapshot_exceptions.py in name order and re-exported in the sorted __all__.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/run/progress -n 2` collects the new tests, and they fail only because `AgentEvidence`, `RunEvidence`, the new `AgentLineState` members and `RunSnapshot.stopped` do not exist yet. The existing snapshot tests still pass. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.model.engine.orchestrator.run.progress.agent.line.enums\n- class AgentLineState(StrEnum), @unique, members in this order: RUNNING = \"running\", WAITING = \"waiting\", CAPPED = \"capped\", DEADLOCKED = \"deadlocked\", FAILED = \"failed\", SILENT = \"silent\", STOPPED = \"stopped\". Docstring Attributes lists all seven.\n\nModule hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence\n- class AgentEvidence(BaseModel): what the journal says of one agent beyond its line. model_config = ConfigDict(extra=\"forbid\", frozen=True). Snake_case field names, no alias, each with Field(description=...) and a validate_<field> mode=\"before\" validator:\n  - task_id: str, required: a non-empty string, stripped. Else SEAgentEvidenceInvalidTaskId.\n  - last_row_at: Optional[datetime] = None: the time of the agent's last journal row, a timezone-aware datetime or None. Else SEAgentEvidenceInvalidLastRowAt.\n  - call_started_at: Optional[datetime] = None: the start of the tool call still open, timezone-aware or None. Else SEAgentEvidenceInvalidCallStartedAt.\n  - call_timeout_s: Optional[int] = None: the timeout of that call, an int >= 1 (bool refused) or None. Else SEAgentEvidenceInvalidCallTimeoutS.\n  - turns: Optional[int] = None: the turns used, an int >= 0 (bool refused) or None. Else SEAgentEvidenceInvalidTurns.\n  - turn_limit: Optional[int] = None: the agent's turn limit, an int >= 1 (bool refused) or None. Else SEAgentEvidenceInvalidTurnLimit.\n  - failed: bool = False: only a bool, and None becomes False. Else SEAgentEvidenceInvalidFailed.\n  - blocked_by: List[str] = []: the task ids the agent waits on, a list of non-empty strings stripped, and None becomes []. Else SEAgentEvidenceInvalidBlockedBy.\n\nModule hscaffold.model.engine.orchestrator.run.progress.agent.evidence.exception (its __init__.py re-exports in a sorted __all__), from agent_evidence_exceptions.py:\n- SEInvalidAgentEvidenceException(SEInvalidModelException) first (SEInvalidModelException from hscaffold.core.exception), then, sorted by name, each subclassing SEInvalidAgentEvidenceException: SEAgentEvidenceInvalidBlockedBy, SEAgentEvidenceInvalidCallStartedAt, SEAgentEvidenceInvalidCallTimeoutS, SEAgentEvidenceInvalidFailed, SEAgentEvidenceInvalidLastRowAt, SEAgentEvidenceInvalidTaskId, SEAgentEvidenceInvalidTurnLimit, SEAgentEvidenceInvalidTurns.\n\nModule hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence\n- class RunEvidence(BaseModel): what the journal says of a run beyond its snapshot. model_config = ConfigDict(extra=\"forbid\", frozen=True).\n  - live: bool = True: whether the run's process is live, only a bool, and None becomes True. Else SERunEvidenceInvalidLive.\n  - agents: List[AgentEvidence] = []: AgentEvidence instances or dictionaries that make one, and None becomes []. Else SERunEvidenceInvalidAgents, raised from the item's error.\n  - @model_validator(mode=\"after\") validate_tasks: two agents with the same task_id raise SERunEvidenceDuplicateTask.\n\nModule hscaffold.model.engine.orchestrator.run.progress.run.evidence.exception (sorted __all__), from run_evidence_exceptions.py:\n- SEInvalidRunEvidenceException(SEInvalidModelException) first, then SERunEvidenceDuplicateTask, SERunEvidenceInvalidAgents and SERunEvidenceInvalidLive, each subclassing SEInvalidRunEvidenceException.\n\nModule hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot\n- class RunSnapshot(BaseModel) keeps every field and validator it has, and gains one field after tasks: stopped: bool = Field(default=False, description=\"Whether the run of an open ticket is not live.\"). validate_stopped (mode=\"before\") turns None into False and raises SERunSnapshotInvalidStopped for a value that is not a bool.\n- hscaffold.model.engine.orchestrator.run.progress.run.snapshot.exception gains SERunSnapshotInvalidStopped(SEInvalidRunSnapshotException), in run_snapshot_exceptions.py in name order and re-exported in the sorted __all__.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the agent state judge and the deadlock finder",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/progress/state/test_state.py",
      "tests/engine/orchestrator/run/progress/deadlock/test_deadlock.py"
    ],
    "brief": "Write the unit tests of the engine classes that tell each agent state apart from its own evidence, with a clock the test sets, before the code (TKT-4).\n\nSpecifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), criteria 1, 2, 4, 7, 8 and 9. S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), section States. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhat to do:\n- `tests/engine/orchestrator/run/progress/deadlock/test_deadlock.py`, class `TestDeadlockFinder`:\n  - two tasks blocking each other are each other's partners;\n  - a cycle of three gives each task the other two, sorted;\n  - a chain with no cycle gives no partner;\n  - a task blocked by itself or by an unknown task gives no partner;\n  - the result is the same whatever the order of the input.\n- `tests/engine/orchestrator/run/progress/state/test_state.py`, class `TestAgentStateJudge`. Build `ProgressAgentLine`s and `AgentEvidence`s by hand, and set `now` to a fixed UTC datetime. Cover:\n  - a running agent whose last row is older than the silence limit but whose open call is within its timeout stays RUNNING with its line unchanged (live, criterion 1);\n  - the same agent once the call is past its timeout and the last row is older than the limit becomes SILENT, its doing `silent for N minutes` (`1 minute` for one);\n  - a running agent with no row for longer than `silent_after_s` is SILENT, and one exactly at the limit is not;\n  - an agent with `turns >= turn_limit` is CAPPED with doing `capped, 80 of 80 turns`;\n  - an agent below its limit is unchanged;\n  - agents blocking each other are DEADLOCKED with doing `deadlocked with K10`;\n  - a failed agent is FAILED with doing `failed` while the other agents and the snapshot's `stopped` are unchanged (criterion 6);\n  - a run that is not live gives `stopped=True` and turns its RUNNING agents into STOPPED with doing `stopped`;\n  - a WAITING agent is never silent;\n  - the precedence is failed, then capped, then deadlocked, then stopped, then live or silent;\n  - `judge(snapshot, None)` returns a snapshot equal to the one given (D47);\n  - evidence that shows no state gives a snapshot equal to the one given;\n  - the default silence limit is `AgentStateJudge.SILENT_AFTER_S` (300).\n  Use `pytest.mark.parametrize` for cases of the same behaviour. No real clock and no sleep, so the tests pass on Linux, macOS and Windows (NFR-PLAT-01).\n\nRules: AGENT.md \"Tests\". One `Test<Subject>` class per file, no `__init__.py`, no `unittest.mock`.\n\nInterface (the tests and the code meet on it): Models used (built by another task): AgentLineState gains CAPPED \"capped\", DEADLOCKED \"deadlocked\", FAILED \"failed\", SILENT \"silent\" and STOPPED \"stopped\" beside RUNNING and WAITING (hscaffold.model.engine.orchestrator.run.progress.agent.line.enums). AgentEvidence(task_id: str, last_row_at: Optional[datetime]=None, call_started_at: Optional[datetime]=None, call_timeout_s: Optional[int]=None, turns: Optional[int]=None, turn_limit: Optional[int]=None, failed: bool=False, blocked_by: List[str]=[]) is in hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence. RunEvidence(live: bool=True, agents: List[AgentEvidence]=[]) is in hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence. RunSnapshot gains stopped: bool=False. ProgressAgentLine (task_id, agent, tier, state, doing, result, tokens) is unchanged.\n\nModule hscaffold.engine.orchestrator.run.progress.deadlock.deadlock\n- class DeadlockFinder: finds the tasks that block each other.\n  - def __init__(self, logger: Optional[Logger] = None) -> None\n  - def partners(self, blocked_by: Dict[str, List[str]]) -> Dict[str, List[str]]: maps each task that lies on a cycle of at least two tasks of blocked_by to the other tasks of its cycles, sorted and unique. Tasks on no cycle are absent. A task blocked only by itself, or by a task that is not a key, is on no cycle. Raises nothing.\n\nModule hscaffold.engine.orchestrator.run.progress.state.state\n- class AgentStateJudge: tells each agent state apart from its own evidence (REQ-T06-13).\n  - SILENT_AFTER_S: ClassVar[int] = 300\n  - CAPPED_TEXT: ClassVar[str] = \"capped, {turns} of {turn_limit} turns\"\n  - DEADLOCKED_TEXT: ClassVar[str] = \"deadlocked with {tasks}\" (tasks joined by \", \")\n  - SILENT_TEXT: ClassVar[str] = \"silent for {minutes} minutes\"; SILENT_ONE_TEXT: ClassVar[str] = \"silent for 1 minute\"\n  - FAILED_TEXT: ClassVar[str] = \"failed\"; STOPPED_TEXT: ClassVar[str] = \"stopped\"\n  - def __init__(self, silent_after_s: Optional[int] = None, now: Optional[Callable[[], datetime]] = None, finder: Optional[DeadlockFinder] = None, logger: Optional[Logger] = None) -> None. The defaults are SILENT_AFTER_S, lambda-free datetime.now(UTC) through a private method, and DeadlockFinder(). Attributes: silent_after_s (int), now (Callable[[], datetime]), finder, logger.\n  - def silent_text(self, silent_s: float) -> str: SILENT_ONE_TEXT when int(silent_s // 60) is 1, else SILENT_TEXT with minutes = int(silent_s // 60).\n  - def state(self, line: ProgressAgentLine, evidence: Optional[AgentEvidence], partners: List[str], live: bool, now: datetime) -> ProgressAgentLine. It returns a copy (model_copy) with state and doing changed, or the line itself. Rules in order:\n    (1) evidence and evidence.failed: FAILED, doing FAILED_TEXT.\n    (2) evidence with turns and turn_limit both known and turns >= turn_limit: CAPPED, doing CAPPED_TEXT.\n    (3) partners not empty: DEADLOCKED, doing DEADLOCKED_TEXT.\n    (4) line.state is not RUNNING: unchanged.\n    (5) not live: STOPPED, doing STOPPED_TEXT.\n    (6) evidence with call_started_at and call_timeout_s known and (now - call_started_at).total_seconds() <= call_timeout_s: unchanged (live during a long tool call).\n    (7) evidence with last_row_at known and (now - last_row_at).total_seconds() > silent_after_s: SILENT, doing silent_text of that duration.\n    (8) otherwise unchanged.\n  - def judge(self, snapshot: RunSnapshot, evidence: Optional[RunEvidence]) -> RunSnapshot. With evidence None it returns the snapshot given. Otherwise it reads now once, computes the partners with finder.partners({agent.task_id: agent.blocked_by for agent in evidence.agents}), and returns snapshot.model_copy(update={\"agents\": [state(line, the evidence of line.task_id or None, partners.get(line.task_id, []), evidence.live, now) for each line], \"stopped\": not evidence.live}). Raises nothing.\n- Logs at DEBUG for each decision and at INFO for each judged snapshot (count of lines changed). Never logs ticket text.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/progress/state tests/engine/orchestrator/run/progress/deadlock -n 2` collects the tests, and they fail only because `AgentStateJudge` and `DeadlockFinder` do not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Models used (built by another task): AgentLineState gains CAPPED \"capped\", DEADLOCKED \"deadlocked\", FAILED \"failed\", SILENT \"silent\" and STOPPED \"stopped\" beside RUNNING and WAITING (hscaffold.model.engine.orchestrator.run.progress.agent.line.enums). AgentEvidence(task_id: str, last_row_at: Optional[datetime]=None, call_started_at: Optional[datetime]=None, call_timeout_s: Optional[int]=None, turns: Optional[int]=None, turn_limit: Optional[int]=None, failed: bool=False, blocked_by: List[str]=[]) is in hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence. RunEvidence(live: bool=True, agents: List[AgentEvidence]=[]) is in hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence. RunSnapshot gains stopped: bool=False. ProgressAgentLine (task_id, agent, tier, state, doing, result, tokens) is unchanged.\n\nModule hscaffold.engine.orchestrator.run.progress.deadlock.deadlock\n- class DeadlockFinder: finds the tasks that block each other.\n  - def __init__(self, logger: Optional[Logger] = None) -> None\n  - def partners(self, blocked_by: Dict[str, List[str]]) -> Dict[str, List[str]]: maps each task that lies on a cycle of at least two tasks of blocked_by to the other tasks of its cycles, sorted and unique. Tasks on no cycle are absent. A task blocked only by itself, or by a task that is not a key, is on no cycle. Raises nothing.\n\nModule hscaffold.engine.orchestrator.run.progress.state.state\n- class AgentStateJudge: tells each agent state apart from its own evidence (REQ-T06-13).\n  - SILENT_AFTER_S: ClassVar[int] = 300\n  - CAPPED_TEXT: ClassVar[str] = \"capped, {turns} of {turn_limit} turns\"\n  - DEADLOCKED_TEXT: ClassVar[str] = \"deadlocked with {tasks}\" (tasks joined by \", \")\n  - SILENT_TEXT: ClassVar[str] = \"silent for {minutes} minutes\"; SILENT_ONE_TEXT: ClassVar[str] = \"silent for 1 minute\"\n  - FAILED_TEXT: ClassVar[str] = \"failed\"; STOPPED_TEXT: ClassVar[str] = \"stopped\"\n  - def __init__(self, silent_after_s: Optional[int] = None, now: Optional[Callable[[], datetime]] = None, finder: Optional[DeadlockFinder] = None, logger: Optional[Logger] = None) -> None. The defaults are SILENT_AFTER_S, lambda-free datetime.now(UTC) through a private method, and DeadlockFinder(). Attributes: silent_after_s (int), now (Callable[[], datetime]), finder, logger.\n  - def silent_text(self, silent_s: float) -> str: SILENT_ONE_TEXT when int(silent_s // 60) is 1, else SILENT_TEXT with minutes = int(silent_s // 60).\n  - def state(self, line: ProgressAgentLine, evidence: Optional[AgentEvidence], partners: List[str], live: bool, now: datetime) -> ProgressAgentLine. It returns a copy (model_copy) with state and doing changed, or the line itself. Rules in order:\n    (1) evidence and evidence.failed: FAILED, doing FAILED_TEXT.\n    (2) evidence with turns and turn_limit both known and turns >= turn_limit: CAPPED, doing CAPPED_TEXT.\n    (3) partners not empty: DEADLOCKED, doing DEADLOCKED_TEXT.\n    (4) line.state is not RUNNING: unchanged.\n    (5) not live: STOPPED, doing STOPPED_TEXT.\n    (6) evidence with call_started_at and call_timeout_s known and (now - call_started_at).total_seconds() <= call_timeout_s: unchanged (live during a long tool call).\n    (7) evidence with last_row_at known and (now - last_row_at).total_seconds() > silent_after_s: SILENT, doing silent_text of that duration.\n    (8) otherwise unchanged.\n  - def judge(self, snapshot: RunSnapshot, evidence: Optional[RunEvidence]) -> RunSnapshot. With evidence None it returns the snapshot given. Otherwise it reads now once, computes the partners with finder.partners({agent.task_id: agent.blocked_by for agent in evidence.agents}), and returns snapshot.model_copy(update={\"agents\": [state(line, the evidence of line.task_id or None, partners.get(line.task_id, []), evidence.live, now) for each line], \"stopped\": not evidence.live}). Raises nothing.\n- Logs at DEBUG for each decision and at INFO for each judged snapshot (count of lines changed). Never logs ticket text.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the report with each state, through the reporter and the printer",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/progress/test_reporter.py",
      "tests/engine/orchestrator/run/progress/evidence_stand_in.py",
      "tests/core/terminal/progress/test_report.py"
    ],
    "brief": "Write the end-to-end report tests of the ticket's criteria 1 to 6 and 9 before the code (TKT-4). A report is built from journals of each state, with a clock set in the test and a stand-in source.\n\nSpecifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhat to do:\n- New `tests/engine/orchestrator/run/progress/evidence_stand_in.py`: one class `EvidenceSourceStandIn(ProgressSourceStandIn)`, from `tests.engine.orchestrator.run.progress.source_stand_in`. `__init__(self, snapshot: Optional[RunSnapshot] = None, evidence: Optional[RunEvidence] = None, fail_evidence: bool = False)`. `evidence()` raises `SEProgressSourceError` when `fail_evidence` is set, else returns the evidence. Do not change `source_stand_in.py`.\n- Add tests to the `TestProgressReporter` class of `tests/engine/orchestrator/run/progress/test_reporter.py`. **Every existing test stays exactly as it is** (criterion 9). Use the conftest fixtures (`plain_kit`, `machine_meter`, `listed_clock`, `four_agent_snapshot`) and a judge built as `AgentStateJudge(now=lambda: <fixed UTC datetime>)`. Cover:\n  - an agent waiting on one long tool call within its timeout prints as running, its line identical to the report without evidence (criterion 1);\n  - an agent with no row for longer than the silence limit prints `silent for` (criterion 2);\n  - an agent at its turn limit prints `capped, 80 of 80 turns` (criterion 3);\n  - two tasks blocking each other print `deadlocked with` the other (criterion 4);\n  - `RunEvidence(live=False)` prints the header ending with `   stopped` (criterion 5);\n  - one failed agent prints `failed` on its line, the header holds neither `failed` nor `stopped`, and the other agents' lines are unchanged (criterion 6);\n  - evidence that shows no state prints lines identical to the source with no evidence (criterion 9);\n  - a source whose `evidence()` raises still prints the report of the snapshot;\n  - the plain `ProgressSourceStandIn` (no `evidence` override) prints the T5.05 report unchanged.\n- Add tests to `tests/core/terminal/progress/test_report.py`, its existing tests unchanged:\n  - each new state prints the badge of its `LineKind` of `STATE_KINDS` beside its doing text, in plain and in rich mode;\n  - a snapshot with `stopped=True` ends its header with `   stopped`;\n  - a snapshot with `stopped=False` keeps the T5.05 header.\n\nRules: AGENT.md \"Tests\". A coroutine runs through `asyncio.run` (async-test rule), and there is no sleep or real clock (NFR-PLAT-01).\n\nInterface (the tests and the code meet on it): Models (built by another task): AgentLineState (hscaffold.model.engine.orchestrator.run.progress.agent.line.enums) has RUNNING, WAITING, CAPPED \"capped\", DEADLOCKED \"deadlocked\", FAILED \"failed\", SILENT \"silent\" and STOPPED \"stopped\". AgentEvidence(task_id: str, last_row_at: Optional[datetime]=None, call_started_at: Optional[datetime]=None, call_timeout_s: Optional[int]=None, turns: Optional[int]=None, turn_limit: Optional[int]=None, failed: bool=False, blocked_by: List[str]=[]) is in hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence. RunEvidence(live: bool=True, agents: List[AgentEvidence]=[]) is in hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence. RunSnapshot (hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot) gains stopped: bool=False.\n\nJudge (built by another task): hscaffold.engine.orchestrator.run.progress.state.state.AgentStateJudge(silent_after_s: Optional[int]=None, now: Optional[Callable[[], datetime]]=None, finder: Optional[DeadlockFinder]=None, logger: Optional[Logger]=None).\n- SILENT_AFTER_S = 300\n- doing texts: CAPPED_TEXT \"capped, {turns} of {turn_limit} turns\", DEADLOCKED_TEXT \"deadlocked with {tasks}\", SILENT_TEXT \"silent for {minutes} minutes\", SILENT_ONE_TEXT \"silent for 1 minute\", FAILED_TEXT \"failed\", STOPPED_TEXT \"stopped\"\n- judge(snapshot: RunSnapshot, evidence: Optional[RunEvidence]) -> RunSnapshot: None gives the snapshot back, and live=False sets stopped=True. A RUNNING agent within an open call's timeout stays RUNNING unchanged.\n\nModule hscaffold.engine.orchestrator.run.progress.source.source\n- class ProgressSource(ABC): keeps @abstractmethod read(self) -> RunSnapshot, and gains a concrete public method def evidence(self) -> Optional[RunEvidence]. Its default returns None, and its docstring says a source may raise SEProgressSourceError when the journal cannot be read.\n\nModule hscaffold.engine.orchestrator.run.progress.progress\n- class ProgressReporter: def __init__(self, source: ProgressSource, meter: MachineMeter, printer: ProgressReportPrinter, config: Optional[OrchestratorConfig] = None, clock: Optional[Callable[[], float]] = None, judge: Optional[AgentStateJudge] = None, logger: Optional[Logger] = None) -> None. New attribute judge (AgentStateJudge(), with no argument, when None). arm, report_now and tick are unchanged.\n  - build_report(self) -> ProgressReport: reads the snapshot as before (SEProgressError: WARNING log and snapshot None). When the snapshot is not None, it calls self.source.evidence(); an SEProgressError there gives a WARNING with type(error).__name__ and evidence None. Then snapshot = self.judge.judge(snapshot, evidence). The rest is unchanged.\n\nModule hscaffold.core.terminal.progress.report\n- class ProgressReportPrinter: STATE_KINDS: ClassVar[Dict[AgentLineState, LineKind]] maps RUNNING to LineKind.RUNNING, WAITING to LineKind.WAITING, CAPPED to LineKind.REFUSED, DEADLOCKED to LineKind.FAILED, FAILED to LineKind.FAILED, SILENT to LineKind.WARNING and STOPPED to LineKind.SKIPPED (LineKind from hscaffold.core.terminal.output.theme.enums, unchanged).\n  - New STOPPED_WORD: ClassVar[str] = \"stopped\". _header appends \"   \" + STOPPED_WORD after \"report N\" when snapshot.stopped is True. Every other line is unchanged, and lines(report) and print_report(report) keep their signatures.\n\nTest helper tests/engine/orchestrator/run/progress/evidence_stand_in.py\n- class EvidenceSourceStandIn(ProgressSourceStandIn): __init__(self, snapshot: Optional[RunSnapshot] = None, evidence: Optional[RunEvidence] = None, fail_evidence: bool = False) -> None; evidence(self) -> Optional[RunEvidence] raises SEProgressSourceError (hscaffold.engine.orchestrator.run.progress.exception) when fail_evidence, else returns evidence.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/progress tests/core/terminal/progress -n 2` collects the new tests, and they fail only because the evidence models, the judge, `ProgressSource.evidence`, the reporter's `judge` argument and the printer's new states do not exist yet. Every existing test there still passes. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Models (built by another task): AgentLineState (hscaffold.model.engine.orchestrator.run.progress.agent.line.enums) has RUNNING, WAITING, CAPPED \"capped\", DEADLOCKED \"deadlocked\", FAILED \"failed\", SILENT \"silent\" and STOPPED \"stopped\". AgentEvidence(task_id: str, last_row_at: Optional[datetime]=None, call_started_at: Optional[datetime]=None, call_timeout_s: Optional[int]=None, turns: Optional[int]=None, turn_limit: Optional[int]=None, failed: bool=False, blocked_by: List[str]=[]) is in hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence. RunEvidence(live: bool=True, agents: List[AgentEvidence]=[]) is in hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence. RunSnapshot (hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot) gains stopped: bool=False.\n\nJudge (built by another task): hscaffold.engine.orchestrator.run.progress.state.state.AgentStateJudge(silent_after_s: Optional[int]=None, now: Optional[Callable[[], datetime]]=None, finder: Optional[DeadlockFinder]=None, logger: Optional[Logger]=None).\n- SILENT_AFTER_S = 300\n- doing texts: CAPPED_TEXT \"capped, {turns} of {turn_limit} turns\", DEADLOCKED_TEXT \"deadlocked with {tasks}\", SILENT_TEXT \"silent for {minutes} minutes\", SILENT_ONE_TEXT \"silent for 1 minute\", FAILED_TEXT \"failed\", STOPPED_TEXT \"stopped\"\n- judge(snapshot: RunSnapshot, evidence: Optional[RunEvidence]) -> RunSnapshot: None gives the snapshot back, and live=False sets stopped=True. A RUNNING agent within an open call's timeout stays RUNNING unchanged.\n\nModule hscaffold.engine.orchestrator.run.progress.source.source\n- class ProgressSource(ABC): keeps @abstractmethod read(self) -> RunSnapshot, and gains a concrete public method def evidence(self) -> Optional[RunEvidence]. Its default returns None, and its docstring says a source may raise SEProgressSourceError when the journal cannot be read.\n\nModule hscaffold.engine.orchestrator.run.progress.progress\n- class ProgressReporter: def __init__(self, source: ProgressSource, meter: MachineMeter, printer: ProgressReportPrinter, config: Optional[OrchestratorConfig] = None, clock: Optional[Callable[[], float]] = None, judge: Optional[AgentStateJudge] = None, logger: Optional[Logger] = None) -> None. New attribute judge (AgentStateJudge(), with no argument, when None). arm, report_now and tick are unchanged.\n  - build_report(self) -> ProgressReport: reads the snapshot as before (SEProgressError: WARNING log and snapshot None). When the snapshot is not None, it calls self.source.evidence(); an SEProgressError there gives a WARNING with type(error).__name__ and evidence None. Then snapshot = self.judge.judge(snapshot, evidence). The rest is unchanged.\n\nModule hscaffold.core.terminal.progress.report\n- class ProgressReportPrinter: STATE_KINDS: ClassVar[Dict[AgentLineState, LineKind]] maps RUNNING to LineKind.RUNNING, WAITING to LineKind.WAITING, CAPPED to LineKind.REFUSED, DEADLOCKED to LineKind.FAILED, FAILED to LineKind.FAILED, SILENT to LineKind.WARNING and STOPPED to LineKind.SKIPPED (LineKind from hscaffold.core.terminal.output.theme.enums, unchanged).\n  - New STOPPED_WORD: ClassVar[str] = \"stopped\". _header appends \"   \" + STOPPED_WORD after \"report N\" when snapshot.stopped is True. Every other line is unchanged, and lines(report) and print_report(report) keep their signatures.\n\nTest helper tests/engine/orchestrator/run/progress/evidence_stand_in.py\n- class EvidenceSourceStandIn(ProgressSourceStandIn): __init__(self, snapshot: Optional[RunSnapshot] = None, evidence: Optional[RunEvidence] = None, fail_evidence: bool = False) -> None; evidence(self) -> Optional[RunEvidence] raises SEProgressSourceError (hscaffold.engine.orchestrator.run.progress.exception) when fail_evidence, else returns evidence.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the turn limit that ends each agent's instructions",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/agent/test_request.py",
      "tests/engine/orchestrator/run/agent/stand_in_catalog_tool.py"
    ],
    "brief": "Write the tests that tie each agent's rendered instructions to its turn-limit setting, before the code (TKT-4). This is ticket criterion 8.\n\nSpecifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criterion 2. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhat to do:\n- New `tests/engine/orchestrator/run/agent/stand_in_catalog_tool.py`: one class `StandInCatalogToolAdapter`, subclassing the existing `StandInAiToolAdapter` of `tests.engine.orchestrator.run.agent.stand_in_ai_tool`. Its constructor takes `catalog: Optional[ProviderCatalog]`, and its `catalog()` returns that catalogue, so a test sets a known `turn-limit` for a tier's model. Read the existing stand-in first, and keep the folder at five Python files or fewer, conftest left out.\n- Add tests to the existing test class of `tests/engine/orchestrator/run/agent/test_request.py`, its existing tests unchanged:\n  - for every `AgentKind` (parametrised), `build(..., max_turns=N)` gives a request whose `max_turns` is N and whose prompt ends with `TURN_LIMIT_LINE.format(max_turns=request.max_turns)`. The test reads the limit from the request, the setting, and fails when the two differ;\n  - `build` without `max_turns` keeps the prompt exactly as given and `max_turns` None (D47);\n  - `instruction(prompt, None)` returns the prompt, and `instruction(prompt, 12)` ends with the line naming 12;\n  - `turn_limit(adapter, tier)` gives the `turn_limit` of the catalogue entry of the tier's model;\n  - `turn_limit` is None for an adapter with no catalogue, for a model whose limit is not known (the real `ClaudeCodeAdapter` of `hscaffold.extension.adapter.ai.claude.claude`, whose packaged limits are `not-known`), and for a tier the adapter has no model for.\n\nRules: AGENT.md \"Tests\". No `unittest.mock`, and the tests pass on the three systems.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.agent.request\n- class AgentRunRequestBuilder: keeps KIND_TIERS, READ_ONLY_KINDS, READ_ONLY_TOOLS, EDITING_TOOLS, __init__(self, logger: Optional[Logger] = None), tier_for and tools_for unchanged.\n  - New TURN_LIMIT_LINE: ClassVar[str] = \"Turn limit: {max_turns} turns. Give your answer before you reach it.\"\n  - def instruction(self, prompt: str, max_turns: Optional[int]) -> str: the prompt unchanged when max_turns is None, else prompt.rstrip() + \"\\n\\n\" + TURN_LIMIT_LINE.format(max_turns=max_turns). The result ends with the line.\n  - def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]: the turn_limit of the ModelEntry of adapter.catalog().models whose name is adapter.model_for_tier(tier). It is None when catalog() is None, no entry has that name, or the limit is not known. It catches SECatalogError (hscaffold.extension.catalog.exception) and SEAdapterTierUnknown (hscaffold.model.extension.adapter.ai.exception) with a WARNING log of type(error).__name__ and returns None. Raises nothing.\n  - def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest: as before, with prompt=self.instruction(prompt, max_turns) and max_turns=max_turns passed to AgentRequest. Existing callers that pass five arguments get the same request as before.\n- AiToolAdapter is hscaffold.extension.adapter.ai.tool.AiToolAdapter. AgentTier and AgentKind are from hscaffold.model.extension.adapter.ai.run.enums. ProviderCatalog is from hscaffold.model.extension.catalog.provider.provider, and ModelEntry (name, turn_limit) from hscaffold.model.extension.catalog.entry.entry.\n\nTest helper tests/engine/orchestrator/run/agent/stand_in_catalog_tool.py\n- class StandInCatalogToolAdapter(StandInAiToolAdapter): __init__ takes catalog: Optional[ProviderCatalog] (plus what StandInAiToolAdapter needs); catalog(self) -> Optional[ProviderCatalog] returns it.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/agent -n 2` collects the new tests, and they fail only because `max_turns`, `instruction`, `turn_limit` and `TURN_LIMIT_LINE` do not exist yet. The existing tests still pass. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.engine.orchestrator.run.agent.request\n- class AgentRunRequestBuilder: keeps KIND_TIERS, READ_ONLY_KINDS, READ_ONLY_TOOLS, EDITING_TOOLS, __init__(self, logger: Optional[Logger] = None), tier_for and tools_for unchanged.\n  - New TURN_LIMIT_LINE: ClassVar[str] = \"Turn limit: {max_turns} turns. Give your answer before you reach it.\"\n  - def instruction(self, prompt: str, max_turns: Optional[int]) -> str: the prompt unchanged when max_turns is None, else prompt.rstrip() + \"\\n\\n\" + TURN_LIMIT_LINE.format(max_turns=max_turns). The result ends with the line.\n  - def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]: the turn_limit of the ModelEntry of adapter.catalog().models whose name is adapter.model_for_tier(tier). It is None when catalog() is None, no entry has that name, or the limit is not known. It catches SECatalogError (hscaffold.extension.catalog.exception) and SEAdapterTierUnknown (hscaffold.model.extension.adapter.ai.exception) with a WARNING log of type(error).__name__ and returns None. Raises nothing.\n  - def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest: as before, with prompt=self.instruction(prompt, max_turns) and max_turns=max_turns passed to AgentRequest. Existing callers that pass five arguments get the same request as before.\n- AiToolAdapter is hscaffold.extension.adapter.ai.tool.AiToolAdapter. AgentTier and AgentKind are from hscaffold.model.extension.adapter.ai.run.enums. ProviderCatalog is from hscaffold.model.extension.catalog.provider.provider, and ModelEntry (name, turn_limit) from hscaffold.model.extension.catalog.entry.entry.\n\nTest helper tests/engine/orchestrator/run/agent/stand_in_catalog_tool.py\n- class StandInCatalogToolAdapter(StandInAiToolAdapter): __init__ takes catalog: Optional[ProviderCatalog] (plus what StandInAiToolAdapter needs); catalog(self) -> Optional[ProviderCatalog] returns it.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the AgentStep model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/ticket/timing/step/test_step.py"
    ],
    "brief": "Write the model tests of one step's provider, model, reasoning level and turns, before the code (TKT-4).\n\nSpecifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criterion 1. REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md).\n\nWhat to do: write a new `tests/model/module/ticket/timing/step/test_step.py` with one `TestAgentStep` class holding the six model tests of AGENT.md: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Build every step with `AgentStep.model_validate` and kebab-case keys (`call-id`), as `tests/model/module/ticket/timing/call/test_call.py` does for `AgentCall`, and check that the snake_case key `call_id` is refused. In `test_rejects_bad_values`, parametrise over the fields and assert each field's own exception: a blank string, a non-string, a `bool` or negative `turns`.\n\nRules: AGENT.md \"Tests\".\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.ticket.timing.step.step\n- class AgentStep(BaseModel): what one agent call ran on (REQ-T06-18). model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True), the same as AgentCall. Fields, each with Field(description=...) and a validate_<field> mode=\"before\" validator:\n  - call_id: str, required (key \"call-id\"): a non-empty string, stripped. Else SEAgentStepInvalidCallId.\n  - task: str, required: a non-empty string, stripped. Else SEAgentStepInvalidTask.\n  - agent: str, required: a non-empty string, stripped. Else SEAgentStepInvalidAgent.\n  - provider: Optional[str] = None: the provider id, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidProvider.\n  - model: Optional[str] = None: the model name, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidModel.\n  - reasoning: Optional[str] = None: the reasoning level, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidReasoning.\n  - turns: Optional[int] = None: the turns used, None when not known; an int >= 0 otherwise, bool refused. Else SEAgentStepInvalidTurns.\n\nModule hscaffold.model.module.ticket.timing.step.exception (its __init__.py re-exports in a sorted __all__), from agent_step_exceptions.py:\n- SEInvalidAgentStepException(SEInvalidModelException) first (from hscaffold.core.exception), then, sorted by name, each subclassing SEInvalidAgentStepException: SEAgentStepInvalidAgent, SEAgentStepInvalidCallId, SEAgentStepInvalidModel, SEAgentStepInvalidProvider, SEAgentStepInvalidReasoning, SEAgentStepInvalidTask, SEAgentStepInvalidTurns.",
    "done_when": "`uv run pytest tests/model/module/ticket/timing/step -n 2` collects the tests, and they fail only because `AgentStep` does not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.model.module.ticket.timing.step.step\n- class AgentStep(BaseModel): what one agent call ran on (REQ-T06-18). model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True), the same as AgentCall. Fields, each with Field(description=...) and a validate_<field> mode=\"before\" validator:\n  - call_id: str, required (key \"call-id\"): a non-empty string, stripped. Else SEAgentStepInvalidCallId.\n  - task: str, required: a non-empty string, stripped. Else SEAgentStepInvalidTask.\n  - agent: str, required: a non-empty string, stripped. Else SEAgentStepInvalidAgent.\n  - provider: Optional[str] = None: the provider id, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidProvider.\n  - model: Optional[str] = None: the model name, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidModel.\n  - reasoning: Optional[str] = None: the reasoning level, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidReasoning.\n  - turns: Optional[int] = None: the turns used, None when not known; an int >= 0 otherwise, bool refused. Else SEAgentStepInvalidTurns.\n\nModule hscaffold.model.module.ticket.timing.step.exception (its __init__.py re-exports in a sorted __all__), from agent_step_exceptions.py:\n- SEInvalidAgentStepException(SEInvalidModelException) first (from hscaffold.core.exception), then, sorted by name, each subclassing SEInvalidAgentStepException: SEAgentStepInvalidAgent, SEAgentStepInvalidCallId, SEAgentStepInvalidModel, SEAgentStepInvalidProvider, SEAgentStepInvalidReasoning, SEAgentStepInvalidTask, SEAgentStepInvalidTurns.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the Steps section of PROGRESS.md, through two adapters",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/timing/step/test_step.py"
    ],
    "brief": "Write the tests of the class that records, for each step, its provider, model, reasoning level and turns in the ticket's progress file, before the code (TKT-4). This is ticket criterion 7: a stand-in run through two adapters.\n\nSpecifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criteria 1 and 5. REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhat to do: write a new `tests/module/ticket/timing/step/test_step.py` with one `TestTicketSteps` class, in `tmp_path` folders. Cover:\n- an absent file, or a file without the section, has no step;\n- a recorded step is read back with its values;\n- a step with every field unknown is written `not known` in each of the four cells and read back as None;\n- the same call id recorded twice returns False and changes nothing;\n- `section()` gives exactly the pinned format: heading, blank line, header, separator, one row per step in record order, and a final line feed;\n- the other text of an existing PROGRESS.md is kept, including a `## Timings` section written by `TicketTimings`, whose `calls()` reads the same before and after (D47);\n- the section is replaced in place before a later `## ` section;\n- a heading written with an icon is found;\n- a malformed row (wrong cell count, turns not a number) raises `SETicketTimingUnreadable`;\n- `step()` through two real adapters, `ClaudeCodeAdapter` (`hscaffold.extension.adapter.ai.claude.claude`) and `CodexAdapter` (`hscaffold.extension.adapter.ai.codex.codex`), on the same request: each step names its own provider (`anthropic`, `openai`) and the model of the request's tier as `adapter.model_for_tier` gives it, the reasoning level's value when the request sets one (`not known` otherwise), and the turns given;\n- `step()` with an adapter that has no catalogue, or no model for the tier, gives None for those fields and never raises;\n- the class pins its constants.\nBuild `AgentCall` with `model_validate` and kebab-case keys, as `tests/module/ticket/timing/test_timing.py` does. Build `AgentRequest` directly.\n\nRules: AGENT.md \"Tests\". No `unittest.mock`, and the tests pass on Linux, macOS and Windows (`tmp_path`, `encoding=\"utf-8\"`).\n\nInterface (the tests and the code meet on it): Model used (built by another task): hscaffold.model.module.ticket.timing.step.step.AgentStep, kebab-case keys, fields call_id (\"call-id\"), task, agent: str; provider, model, reasoning: Optional[str]=None; turns: Optional[int]=None. Its exceptions are in hscaffold.model.module.ticket.timing.step.exception, base SEInvalidAgentStepException.\n\nModule hscaffold.module.ticket.timing.step.step\n- class TicketSteps: the Steps section of the PROGRESS.md of a ticket.\n  - FILE_NAME: ClassVar[str] = \"PROGRESS.md\"\n  - HEADING: ClassVar[str] = \"## Steps\"\n  - NOT_KNOWN: ClassVar[str] = \"not known\"\n  - HEADER: ClassVar[str] = \"| Call | Task | Agent | Provider | Model | Reasoning | Turns |\"\n  - SEPARATOR: ClassVar[str] = \"| --- | --- | --- | --- | --- | --- | --- |\"\n  - CELLS: ClassVar[int] = 7\n  - def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None. Attributes: folder, path (folder / FILE_NAME), text_file (TextFile() of hscaffold.core.file.text.text when None), heading (DocumentHeading() of hscaffold.module.document.heading.heading), logger.\n  - def steps(self) -> List[AgentStep]: the rows of the section in file order, empty when the file or the section is absent. A \"not known\" cell reads as None. Raises SETicketTimingUnreadable (hscaffold.module.ticket.timing.exception) when a row cannot be read back, with an ERROR log before.\n  - def section(self, steps: Sequence[AgentStep]) -> str: the lines HEADING, \"\", HEADER, SEPARATOR, then one row per step in the order given, \"| {call_id} | {task} | {agent} | {provider} | {model} | {reasoning} | {turns} |\" with NOT_KNOWN for each None, joined by TextFile.LINE_END and ending with one TextFile.LINE_END.\n  - def record(self, step: AgentStep) -> bool: False and the file unchanged when a recorded step has the same call_id. Otherwise it creates the file with TicketProgressFile(folder).create() (hscaffold.module.ticket.progress.progress) when absent, replaces the section in place or appends it at the end after one blank line, keeps every other line, and returns True.\n  - def step(self, call: AgentCall, request: AgentRequest, adapter: AiToolAdapter, turns: Optional[int]) -> AgentStep: call_id, task and agent come from the call. provider is adapter.catalog().provider (None when catalog() is None). model is adapter.model_for_tier(request.tier). reasoning is request.reasoning.value, or None when the request has none. turns is the value given. It catches SECatalogError (hscaffold.extension.catalog.exception) and SEAdapterTierUnknown (hscaffold.model.extension.adapter.ai.exception), logs a WARNING with type(error).__name__ and leaves that field None. Raises nothing.\n- AgentCall is from hscaffold.model.module.ticket.timing.call.call, AgentRequest from hscaffold.model.extension.adapter.ai.run.request.request, and AiToolAdapter from hscaffold.extension.adapter.ai.tool.\n- No ticket text is logged, only counts and paths.",
    "done_when": "`uv run pytest tests/module/ticket/timing/step -n 2` collects the tests, and they fail only because `TicketSteps` and `AgentStep` do not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Model used (built by another task): hscaffold.model.module.ticket.timing.step.step.AgentStep, kebab-case keys, fields call_id (\"call-id\"), task, agent: str; provider, model, reasoning: Optional[str]=None; turns: Optional[int]=None. Its exceptions are in hscaffold.model.module.ticket.timing.step.exception, base SEInvalidAgentStepException.\n\nModule hscaffold.module.ticket.timing.step.step\n- class TicketSteps: the Steps section of the PROGRESS.md of a ticket.\n  - FILE_NAME: ClassVar[str] = \"PROGRESS.md\"\n  - HEADING: ClassVar[str] = \"## Steps\"\n  - NOT_KNOWN: ClassVar[str] = \"not known\"\n  - HEADER: ClassVar[str] = \"| Call | Task | Agent | Provider | Model | Reasoning | Turns |\"\n  - SEPARATOR: ClassVar[str] = \"| --- | --- | --- | --- | --- | --- | --- |\"\n  - CELLS: ClassVar[int] = 7\n  - def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None. Attributes: folder, path (folder / FILE_NAME), text_file (TextFile() of hscaffold.core.file.text.text when None), heading (DocumentHeading() of hscaffold.module.document.heading.heading), logger.\n  - def steps(self) -> List[AgentStep]: the rows of the section in file order, empty when the file or the section is absent. A \"not known\" cell reads as None. Raises SETicketTimingUnreadable (hscaffold.module.ticket.timing.exception) when a row cannot be read back, with an ERROR log before.\n  - def section(self, steps: Sequence[AgentStep]) -> str: the lines HEADING, \"\", HEADER, SEPARATOR, then one row per step in the order given, \"| {call_id} | {task} | {agent} | {provider} | {model} | {reasoning} | {turns} |\" with NOT_KNOWN for each None, joined by TextFile.LINE_END and ending with one TextFile.LINE_END.\n  - def record(self, step: AgentStep) -> bool: False and the file unchanged when a recorded step has the same call_id. Otherwise it creates the file with TicketProgressFile(folder).create() (hscaffold.module.ticket.progress.progress) when absent, replaces the section in place or appends it at the end after one blank line, keeps every other line, and returns True.\n  - def step(self, call: AgentCall, request: AgentRequest, adapter: AiToolAdapter, turns: Optional[int]) -> AgentStep: call_id, task and agent come from the call. provider is adapter.catalog().provider (None when catalog() is None). model is adapter.model_for_tier(request.tier). reasoning is request.reasoning.value, or None when the request has none. turns is the value given. It catches SECatalogError (hscaffold.extension.catalog.exception) and SEAdapterTierUnknown (hscaffold.model.extension.adapter.ai.exception), logs a WARNING with type(error).__name__ and leaves that field None. Raises nothing.\n- AgentCall is from hscaffold.model.module.ticket.timing.call.call, AgentRequest from hscaffold.model.extension.adapter.ai.run.request.request, and AiToolAdapter from hscaffold.extension.adapter.ai.tool.\n- No ticket text is logged, only counts and paths.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the worker recording its step and passing its turn limit",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/worker/test_worker.py"
    ],
    "brief": "Write the tests that a task worker records the provider, model, reasoning level and turns of its agent call in the ticket's PROGRESS.md, and passes its turn limit to the agent. Write them before the code (TKT-4).\n\nSpecifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criteria 1, 2 and 5. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhat to do: add tests to the existing `TestTaskWorker` class of `tests/module/ticket/run/worker/test_worker.py`, reusing its fixtures, its `StandInWorkerAdapter` and its helpers. **Every existing test stays unchanged.** Cover:\n- after a run, `TicketSteps(<ticket folder>).steps()` holds one step whose `call_id`, `task` and `agent` equal those of `worker.call`, and whose provider, model, reasoning and turns are what the stand-in adapter gives (None, read as `not known`, where it gives nothing);\n- `worker.request` is the request the agent ran with;\n- an agent that fails to run (`SEAgentRunError`) still records its step;\n- the Timings section is still written as before;\n- with an adapter whose catalogue gives no turn limit, the request's `max_turns` is None and its prompt is the `WorkerPrompt` text unchanged (D47).\nCoroutines run through `asyncio.run`.\n\nRules: AGENT.md \"Tests\". No `unittest.mock`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.run.worker.worker\n- class TaskWorker(AsyncRunnable): constructor, TIMEOUT_S, TESTS_AGENT, BLOCKED_KEY, ASSUMPTIONS_KEY, PROBLEM_KEY, initialize, run and close are unchanged in signature.\n  - New attribute request: Optional[AgentRequest] = None (hscaffold.model.extension.adapter.ai.run.request.request), set by the private _agent before the run starts.\n  - _agent builds the request with AgentRunRequestBuilder().build(task.id, AgentKind(task.agent), prompt, str(worktree.path), TIMEOUT_S, max_turns=AgentRunRequestBuilder().turn_limit(self.adapter, AgentRunRequestBuilder().tier_for(AgentKind(task.agent)))), using one builder instance.\n  - run(): right after TicketTimings(folder).record(self.call), when self.request is not None, it calls TicketSteps(folder).record(TicketSteps(folder).step(self.call, self.request, self.adapter, None)), with one TicketSteps instance and turns None because no adapter reads turns yet. folder is self.root / TicketFlow.TICKETS_FOLDER / self.ticket_id. The step is recorded even when the agent failed to run.\n\nUsed (built by other tasks):\n- hscaffold.engine.orchestrator.run.agent.request.AgentRunRequestBuilder: build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest; turn_limit(adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]; instruction(prompt: str, max_turns: Optional[int]) -> str; TURN_LIMIT_LINE = \"Turn limit: {max_turns} turns. Give your answer before you reach it.\"\n- hscaffold.module.ticket.timing.step.step.TicketSteps(folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None): steps() -> List[AgentStep]; record(step: AgentStep) -> bool; step(call: AgentCall, request: AgentRequest, adapter: AiToolAdapter, turns: Optional[int]) -> AgentStep (provider from adapter.catalog().provider, model from adapter.model_for_tier(request.tier), reasoning from request.reasoning.value, None when unknown, never raises).\n- hscaffold.model.module.ticket.timing.step.step.AgentStep: call_id, task, agent: str; provider, model, reasoning: Optional[str]; turns: Optional[int].",
    "done_when": "`uv run pytest tests/module/ticket/run/worker -n 2` collects the new tests, and they fail only because `TaskWorker.request` and the step recording do not exist yet. The existing tests still pass. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.ticket.run.worker.worker\n- class TaskWorker(AsyncRunnable): constructor, TIMEOUT_S, TESTS_AGENT, BLOCKED_KEY, ASSUMPTIONS_KEY, PROBLEM_KEY, initialize, run and close are unchanged in signature.\n  - New attribute request: Optional[AgentRequest] = None (hscaffold.model.extension.adapter.ai.run.request.request), set by the private _agent before the run starts.\n  - _agent builds the request with AgentRunRequestBuilder().build(task.id, AgentKind(task.agent), prompt, str(worktree.path), TIMEOUT_S, max_turns=AgentRunRequestBuilder().turn_limit(self.adapter, AgentRunRequestBuilder().tier_for(AgentKind(task.agent)))), using one builder instance.\n  - run(): right after TicketTimings(folder).record(self.call), when self.request is not None, it calls TicketSteps(folder).record(TicketSteps(folder).step(self.call, self.request, self.adapter, None)), with one TicketSteps instance and turns None because no adapter reads turns yet. folder is self.root / TicketFlow.TICKETS_FOLDER / self.ticket_id. The step is recorded even when the agent failed to run.\n\nUsed (built by other tasks):\n- hscaffold.engine.orchestrator.run.agent.request.AgentRunRequestBuilder: build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest; turn_limit(adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]; instruction(prompt: str, max_turns: Optional[int]) -> str; TURN_LIMIT_LINE = \"Turn limit: {max_turns} turns. Give your answer before you reach it.\"\n- hscaffold.module.ticket.timing.step.step.TicketSteps(folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None): steps() -> List[AgentStep]; record(step: AgentStep) -> bool; step(call: AgentCall, request: AgentRequest, adapter: AiToolAdapter, turns: Optional[int]) -> AgentStep (provider from adapter.catalog().provider, model from adapter.model_for_tier(request.tier), reasoning from request.reasoning.value, None when unknown, never raises).\n- hscaffold.model.module.ticket.timing.step.step.AgentStep: call_id, task, agent: str; provider, model, reasoning: Optional[str]; turns: Optional[int].",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Progress evidence models, new agent states and the stopped snapshot",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/run/progress/agent/line/enums.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/agent/evidence/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/agent/evidence/evidence.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/agent/evidence/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/agent/evidence/exception/agent_evidence_exceptions.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/run/evidence/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/run/evidence/evidence.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/run/evidence/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/run/evidence/exception/run_evidence_exceptions.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/run/snapshot/snapshot.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/run/snapshot/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/run/progress/run/snapshot/exception/run_snapshot_exceptions.py"
    ],
    "brief": "Build the Pydantic models of the evidence that tells each agent state apart, the five new agent states, and the run snapshot's `stopped` flag, so that K01's tests pass.\n\nSpecifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Decisions D37 (Pydantic models, no `@classmethod`) and D38 (kebab-case values).\n\nWhat to do:\n- Follow the shape of `ProgressAgentLine` and `RunSnapshot` beside them: a `Field(description=...)` and a `validate_<field>` (`mode=\"before\"`, no `@classmethod`) on every field; `bool` refused where a number is expected; strings stripped and empty ones refused; `None` turned into the default; `extra=\"forbid\"` and `frozen=True`.\n- Exceptions live in `exception/<model>_exceptions.py`, the base first and the others sorted by name, re-exported by the package `__init__.py` in a sorted `__all__`.\n- Models import only `hscaffold.model` and `hscaffold.core.exception`, and never log.\n- Add `stopped` to `RunSnapshot` without changing any other field or validator, so T5.05's tests pass unchanged.\n- Add the new members to `AgentLineState` and list them under `Attributes:`.\n\nRules: AGENT.md \"Pydantic models\", \"File shape\", \"Exceptions\", \"Docstrings and comments\" (Google style, British English), \"Imports\", \"Typing\". At most five Python files per folder.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.progress.agent.line.enums\n- class AgentLineState(StrEnum), @unique, members in this order: RUNNING = \"running\", WAITING = \"waiting\", CAPPED = \"capped\", DEADLOCKED = \"deadlocked\", FAILED = \"failed\", SILENT = \"silent\", STOPPED = \"stopped\". Docstring Attributes lists all seven.\n\nModule hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence\n- class AgentEvidence(BaseModel): what the journal says of one agent beyond its line. model_config = ConfigDict(extra=\"forbid\", frozen=True). Snake_case field names, no alias, each with Field(description=...) and a validate_<field> mode=\"before\" validator:\n  - task_id: str, required: a non-empty string, stripped. Else SEAgentEvidenceInvalidTaskId.\n  - last_row_at: Optional[datetime] = None: the time of the agent's last journal row, a timezone-aware datetime or None. Else SEAgentEvidenceInvalidLastRowAt.\n  - call_started_at: Optional[datetime] = None: the start of the tool call still open, timezone-aware or None. Else SEAgentEvidenceInvalidCallStartedAt.\n  - call_timeout_s: Optional[int] = None: the timeout of that call, an int >= 1 (bool refused) or None. Else SEAgentEvidenceInvalidCallTimeoutS.\n  - turns: Optional[int] = None: the turns used, an int >= 0 (bool refused) or None. Else SEAgentEvidenceInvalidTurns.\n  - turn_limit: Optional[int] = None: the agent's turn limit, an int >= 1 (bool refused) or None. Else SEAgentEvidenceInvalidTurnLimit.\n  - failed: bool = False: only a bool, and None becomes False. Else SEAgentEvidenceInvalidFailed.\n  - blocked_by: List[str] = []: the task ids the agent waits on, a list of non-empty strings stripped, and None becomes []. Else SEAgentEvidenceInvalidBlockedBy.\n\nModule hscaffold.model.engine.orchestrator.run.progress.agent.evidence.exception (its __init__.py re-exports in a sorted __all__), from agent_evidence_exceptions.py:\n- SEInvalidAgentEvidenceException(SEInvalidModelException) first (SEInvalidModelException from hscaffold.core.exception), then, sorted by name, each subclassing SEInvalidAgentEvidenceException: SEAgentEvidenceInvalidBlockedBy, SEAgentEvidenceInvalidCallStartedAt, SEAgentEvidenceInvalidCallTimeoutS, SEAgentEvidenceInvalidFailed, SEAgentEvidenceInvalidLastRowAt, SEAgentEvidenceInvalidTaskId, SEAgentEvidenceInvalidTurnLimit, SEAgentEvidenceInvalidTurns.\n\nModule hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence\n- class RunEvidence(BaseModel): what the journal says of a run beyond its snapshot. model_config = ConfigDict(extra=\"forbid\", frozen=True).\n  - live: bool = True: whether the run's process is live, only a bool, and None becomes True. Else SERunEvidenceInvalidLive.\n  - agents: List[AgentEvidence] = []: AgentEvidence instances or dictionaries that make one, and None becomes []. Else SERunEvidenceInvalidAgents, raised from the item's error.\n  - @model_validator(mode=\"after\") validate_tasks: two agents with the same task_id raise SERunEvidenceDuplicateTask.\n\nModule hscaffold.model.engine.orchestrator.run.progress.run.evidence.exception (sorted __all__), from run_evidence_exceptions.py:\n- SEInvalidRunEvidenceException(SEInvalidModelException) first, then SERunEvidenceDuplicateTask, SERunEvidenceInvalidAgents and SERunEvidenceInvalidLive, each subclassing SEInvalidRunEvidenceException.\n\nModule hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot\n- class RunSnapshot(BaseModel) keeps every field and validator it has, and gains one field after tasks: stopped: bool = Field(default=False, description=\"Whether the run of an open ticket is not live.\"). validate_stopped (mode=\"before\") turns None into False and raises SERunSnapshotInvalidStopped for a value that is not a bool.\n- hscaffold.model.engine.orchestrator.run.progress.run.snapshot.exception gains SERunSnapshotInvalidStopped(SEInvalidRunSnapshotException), in run_snapshot_exceptions.py in name order and re-exported in the sorted __all__.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/run/progress tests/engine/orchestrator/run/progress tests/core/terminal/progress -n 2` passes. The existing T5.05 tests are unchanged, and K02's and K03's tests may still fail only for their own missing code. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/engine/orchestrator/run/progress` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.model.engine.orchestrator.run.progress.agent.line.enums\n- class AgentLineState(StrEnum), @unique, members in this order: RUNNING = \"running\", WAITING = \"waiting\", CAPPED = \"capped\", DEADLOCKED = \"deadlocked\", FAILED = \"failed\", SILENT = \"silent\", STOPPED = \"stopped\". Docstring Attributes lists all seven.\n\nModule hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence\n- class AgentEvidence(BaseModel): what the journal says of one agent beyond its line. model_config = ConfigDict(extra=\"forbid\", frozen=True). Snake_case field names, no alias, each with Field(description=...) and a validate_<field> mode=\"before\" validator:\n  - task_id: str, required: a non-empty string, stripped. Else SEAgentEvidenceInvalidTaskId.\n  - last_row_at: Optional[datetime] = None: the time of the agent's last journal row, a timezone-aware datetime or None. Else SEAgentEvidenceInvalidLastRowAt.\n  - call_started_at: Optional[datetime] = None: the start of the tool call still open, timezone-aware or None. Else SEAgentEvidenceInvalidCallStartedAt.\n  - call_timeout_s: Optional[int] = None: the timeout of that call, an int >= 1 (bool refused) or None. Else SEAgentEvidenceInvalidCallTimeoutS.\n  - turns: Optional[int] = None: the turns used, an int >= 0 (bool refused) or None. Else SEAgentEvidenceInvalidTurns.\n  - turn_limit: Optional[int] = None: the agent's turn limit, an int >= 1 (bool refused) or None. Else SEAgentEvidenceInvalidTurnLimit.\n  - failed: bool = False: only a bool, and None becomes False. Else SEAgentEvidenceInvalidFailed.\n  - blocked_by: List[str] = []: the task ids the agent waits on, a list of non-empty strings stripped, and None becomes []. Else SEAgentEvidenceInvalidBlockedBy.\n\nModule hscaffold.model.engine.orchestrator.run.progress.agent.evidence.exception (its __init__.py re-exports in a sorted __all__), from agent_evidence_exceptions.py:\n- SEInvalidAgentEvidenceException(SEInvalidModelException) first (SEInvalidModelException from hscaffold.core.exception), then, sorted by name, each subclassing SEInvalidAgentEvidenceException: SEAgentEvidenceInvalidBlockedBy, SEAgentEvidenceInvalidCallStartedAt, SEAgentEvidenceInvalidCallTimeoutS, SEAgentEvidenceInvalidFailed, SEAgentEvidenceInvalidLastRowAt, SEAgentEvidenceInvalidTaskId, SEAgentEvidenceInvalidTurnLimit, SEAgentEvidenceInvalidTurns.\n\nModule hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence\n- class RunEvidence(BaseModel): what the journal says of a run beyond its snapshot. model_config = ConfigDict(extra=\"forbid\", frozen=True).\n  - live: bool = True: whether the run's process is live, only a bool, and None becomes True. Else SERunEvidenceInvalidLive.\n  - agents: List[AgentEvidence] = []: AgentEvidence instances or dictionaries that make one, and None becomes []. Else SERunEvidenceInvalidAgents, raised from the item's error.\n  - @model_validator(mode=\"after\") validate_tasks: two agents with the same task_id raise SERunEvidenceDuplicateTask.\n\nModule hscaffold.model.engine.orchestrator.run.progress.run.evidence.exception (sorted __all__), from run_evidence_exceptions.py:\n- SEInvalidRunEvidenceException(SEInvalidModelException) first, then SERunEvidenceDuplicateTask, SERunEvidenceInvalidAgents and SERunEvidenceInvalidLive, each subclassing SEInvalidRunEvidenceException.\n\nModule hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot\n- class RunSnapshot(BaseModel) keeps every field and validator it has, and gains one field after tasks: stopped: bool = Field(default=False, description=\"Whether the run of an open ticket is not live.\"). validate_stopped (mode=\"before\") turns None into False and raises SERunSnapshotInvalidStopped for a value that is not a bool.\n- hscaffold.model.engine.orchestrator.run.progress.run.snapshot.exception gains SERunSnapshotInvalidStopped(SEInvalidRunSnapshotException), in run_snapshot_exceptions.py in name order and re-exported in the sorted __all__.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "Each agent's instructions end with its turn limit",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/agent/request.py"
    ],
    "brief": "Make the request builder end an agent's instructions with its turn limit when one is set, and carry the same limit in `AgentRequest.max_turns`, so that the rendered instructions and the setting cannot differ. Add the lookup of a tier's turn limit in the provider's catalogue. K04's tests must pass.\n\nSpecifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criterion 2. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a call with no `max_turns` builds exactly the request it built before, so the callers in `module/ticket`, `module/rule/efficiency` and `module/spec/mockup` stay unchanged.\n\nWhat to do: add `TURN_LIMIT_LINE`, `instruction`, `turn_limit` and the optional `max_turns` argument of `build`, as pinned. Each method gets a Google docstring with `Args`, `Returns` and `Raises` where they apply. Logging: DEBUG for decisions, WARNING for an unreadable catalogue or an unknown tier, INFO in `build`.\n\nRules: AGENT.md \"Layers\" (engine may import extension, core and model), \"Logging\", \"Docstrings and comments\", \"Typing\".\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.run.agent.request\n- class AgentRunRequestBuilder: keeps KIND_TIERS, READ_ONLY_KINDS, READ_ONLY_TOOLS, EDITING_TOOLS, __init__(self, logger: Optional[Logger] = None), tier_for and tools_for unchanged.\n  - New TURN_LIMIT_LINE: ClassVar[str] = \"Turn limit: {max_turns} turns. Give your answer before you reach it.\"\n  - def instruction(self, prompt: str, max_turns: Optional[int]) -> str: the prompt unchanged when max_turns is None, else prompt.rstrip() + \"\\n\\n\" + TURN_LIMIT_LINE.format(max_turns=max_turns). The result ends with the line.\n  - def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]: the turn_limit of the ModelEntry of adapter.catalog().models whose name is adapter.model_for_tier(tier). It is None when catalog() is None, no entry has that name, or the limit is not known. It catches SECatalogError (hscaffold.extension.catalog.exception) and SEAdapterTierUnknown (hscaffold.model.extension.adapter.ai.exception) with a WARNING log of type(error).__name__ and returns None. Raises nothing.\n  - def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest: as before, with prompt=self.instruction(prompt, max_turns) and max_turns=max_turns passed to AgentRequest. Existing callers that pass five arguments get the same request as before.\n- AiToolAdapter is hscaffold.extension.adapter.ai.tool.AiToolAdapter. AgentTier and AgentKind are from hscaffold.model.extension.adapter.ai.run.enums. ProviderCatalog is from hscaffold.model.extension.catalog.provider.provider, and ModelEntry (name, turn_limit) from hscaffold.model.extension.catalog.entry.entry.\n\nTest helper tests/engine/orchestrator/run/agent/stand_in_catalog_tool.py\n- class StandInCatalogToolAdapter(StandInAiToolAdapter): __init__ takes catalog: Optional[ProviderCatalog] (plus what StandInAiToolAdapter needs); catalog(self) -> Optional[ProviderCatalog] returns it.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/agent tests/module/ticket tests/module/rule/efficiency tests/module/spec/mockup -n 2` passes, except K07's worker tests until K15 lands. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/agent` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.engine.orchestrator.run.agent.request\n- class AgentRunRequestBuilder: keeps KIND_TIERS, READ_ONLY_KINDS, READ_ONLY_TOOLS, EDITING_TOOLS, __init__(self, logger: Optional[Logger] = None), tier_for and tools_for unchanged.\n  - New TURN_LIMIT_LINE: ClassVar[str] = \"Turn limit: {max_turns} turns. Give your answer before you reach it.\"\n  - def instruction(self, prompt: str, max_turns: Optional[int]) -> str: the prompt unchanged when max_turns is None, else prompt.rstrip() + \"\\n\\n\" + TURN_LIMIT_LINE.format(max_turns=max_turns). The result ends with the line.\n  - def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]: the turn_limit of the ModelEntry of adapter.catalog().models whose name is adapter.model_for_tier(tier). It is None when catalog() is None, no entry has that name, or the limit is not known. It catches SECatalogError (hscaffold.extension.catalog.exception) and SEAdapterTierUnknown (hscaffold.model.extension.adapter.ai.exception) with a WARNING log of type(error).__name__ and returns None. Raises nothing.\n  - def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest: as before, with prompt=self.instruction(prompt, max_turns) and max_turns=max_turns passed to AgentRequest. Existing callers that pass five arguments get the same request as before.\n- AiToolAdapter is hscaffold.extension.adapter.ai.tool.AiToolAdapter. AgentTier and AgentKind are from hscaffold.model.extension.adapter.ai.run.enums. ProviderCatalog is from hscaffold.model.extension.catalog.provider.provider, and ModelEntry (name, turn_limit) from hscaffold.model.extension.catalog.entry.entry.\n\nTest helper tests/engine/orchestrator/run/agent/stand_in_catalog_tool.py\n- class StandInCatalogToolAdapter(StandInAiToolAdapter): __init__ takes catalog: Optional[ProviderCatalog] (plus what StandInAiToolAdapter needs); catalog(self) -> Optional[ProviderCatalog] returns it.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "AgentStep model",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/timing/step/__init__.py",
      "src/hscaffold/model/module/ticket/timing/step/step.py",
      "src/hscaffold/model/module/ticket/timing/step/exception/__init__.py",
      "src/hscaffold/model/module/ticket/timing/step/exception/agent_step_exceptions.py"
    ],
    "brief": "Build the Pydantic model of what one agent call ran on (provider, model, reasoning level, turns), next to `AgentCall`, so that K05's tests pass.\n\nSpecifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criterion 1. REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). Decisions D37 and D38 (kebab-case keys, as `AgentCall` reads them).\n\nWhat to do:\n- Follow `src/hscaffold/model/module/ticket/timing/call/call.py` for the config, the docstrings and the validators.\n- Exceptions go in `exception/agent_step_exceptions.py`, the base first and the others sorted by name, re-exported by `exception/__init__.py` in a sorted `__all__`.\n- The model never logs.\n\nRules: AGENT.md \"Pydantic models\", \"File shape\", \"Exceptions\", \"Docstrings and comments\", \"Typing\".\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.ticket.timing.step.step\n- class AgentStep(BaseModel): what one agent call ran on (REQ-T06-18). model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True), the same as AgentCall. Fields, each with Field(description=...) and a validate_<field> mode=\"before\" validator:\n  - call_id: str, required (key \"call-id\"): a non-empty string, stripped. Else SEAgentStepInvalidCallId.\n  - task: str, required: a non-empty string, stripped. Else SEAgentStepInvalidTask.\n  - agent: str, required: a non-empty string, stripped. Else SEAgentStepInvalidAgent.\n  - provider: Optional[str] = None: the provider id, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidProvider.\n  - model: Optional[str] = None: the model name, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidModel.\n  - reasoning: Optional[str] = None: the reasoning level, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidReasoning.\n  - turns: Optional[int] = None: the turns used, None when not known; an int >= 0 otherwise, bool refused. Else SEAgentStepInvalidTurns.\n\nModule hscaffold.model.module.ticket.timing.step.exception (its __init__.py re-exports in a sorted __all__), from agent_step_exceptions.py:\n- SEInvalidAgentStepException(SEInvalidModelException) first (from hscaffold.core.exception), then, sorted by name, each subclassing SEInvalidAgentStepException: SEAgentStepInvalidAgent, SEAgentStepInvalidCallId, SEAgentStepInvalidModel, SEAgentStepInvalidProvider, SEAgentStepInvalidReasoning, SEAgentStepInvalidTask, SEAgentStepInvalidTurns.",
    "done_when": "`uv run pytest tests/model/module/ticket/timing -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/ticket/timing` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.model.module.ticket.timing.step.step\n- class AgentStep(BaseModel): what one agent call ran on (REQ-T06-18). model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True), the same as AgentCall. Fields, each with Field(description=...) and a validate_<field> mode=\"before\" validator:\n  - call_id: str, required (key \"call-id\"): a non-empty string, stripped. Else SEAgentStepInvalidCallId.\n  - task: str, required: a non-empty string, stripped. Else SEAgentStepInvalidTask.\n  - agent: str, required: a non-empty string, stripped. Else SEAgentStepInvalidAgent.\n  - provider: Optional[str] = None: the provider id, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidProvider.\n  - model: Optional[str] = None: the model name, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidModel.\n  - reasoning: Optional[str] = None: the reasoning level, None when not known; a non-empty stripped string otherwise. Else SEAgentStepInvalidReasoning.\n  - turns: Optional[int] = None: the turns used, None when not known; an int >= 0 otherwise, bool refused. Else SEAgentStepInvalidTurns.\n\nModule hscaffold.model.module.ticket.timing.step.exception (its __init__.py re-exports in a sorted __all__), from agent_step_exceptions.py:\n- SEInvalidAgentStepException(SEInvalidModelException) first (from hscaffold.core.exception), then, sorted by name, each subclassing SEInvalidAgentStepException: SEAgentStepInvalidAgent, SEAgentStepInvalidCallId, SEAgentStepInvalidModel, SEAgentStepInvalidProvider, SEAgentStepInvalidReasoning, SEAgentStepInvalidTask, SEAgentStepInvalidTurns.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Agent state judge and deadlock finder",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K08"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/progress/state/__init__.py",
      "src/hscaffold/engine/orchestrator/run/progress/state/state.py",
      "src/hscaffold/engine/orchestrator/run/progress/deadlock/__init__.py",
      "src/hscaffold/engine/orchestrator/run/progress/deadlock/deadlock.py"
    ],
    "brief": "Build the engine classes that tell each agent state apart from its own evidence: live within a long tool call's timeout, silent, capped, deadlocked, stopped and failed. One agent's failure marks only that agent. K02's tests must pass.\n\nSpecifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and the orchestrator in docs/technical/architecture.md.\n\nWhat to do:\n- Write `DeadlockFinder` and `AgentStateJudge` exactly as the interface pins them.\n- The silence limit is the ClassVar `SILENT_AFTER_S` with a constructor override. **Do not add `orchestrator.silent-after-s` to `OrchestratorConfig` or `conf/app.yaml`**: the key is Proposed in REQ-T06-13, and `src/hscaffold/conf/app.yaml` is held by T5.31.\n- The default `now` is a private method returning `datetime.now(UTC)`. The judge holds no module-level code.\n\nRules: AGENT.md \"Layers\" (engine imports only engine, extension, core and model), \"File shape\", \"Logging\" (the logger is the last argument and stored by the class, lazy arguments, DEBUG for decisions, INFO for what was done), \"Docstrings and comments\", \"Typing\" (no `|`, no `Any`), and the method banners (sync before async).\n\nInterface (the tests and the code meet on it): Models used (built by another task): AgentLineState gains CAPPED \"capped\", DEADLOCKED \"deadlocked\", FAILED \"failed\", SILENT \"silent\" and STOPPED \"stopped\" beside RUNNING and WAITING (hscaffold.model.engine.orchestrator.run.progress.agent.line.enums). AgentEvidence(task_id: str, last_row_at: Optional[datetime]=None, call_started_at: Optional[datetime]=None, call_timeout_s: Optional[int]=None, turns: Optional[int]=None, turn_limit: Optional[int]=None, failed: bool=False, blocked_by: List[str]=[]) is in hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence. RunEvidence(live: bool=True, agents: List[AgentEvidence]=[]) is in hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence. RunSnapshot gains stopped: bool=False. ProgressAgentLine (task_id, agent, tier, state, doing, result, tokens) is unchanged.\n\nModule hscaffold.engine.orchestrator.run.progress.deadlock.deadlock\n- class DeadlockFinder: finds the tasks that block each other.\n  - def __init__(self, logger: Optional[Logger] = None) -> None\n  - def partners(self, blocked_by: Dict[str, List[str]]) -> Dict[str, List[str]]: maps each task that lies on a cycle of at least two tasks of blocked_by to the other tasks of its cycles, sorted and unique. Tasks on no cycle are absent. A task blocked only by itself, or by a task that is not a key, is on no cycle. Raises nothing.\n\nModule hscaffold.engine.orchestrator.run.progress.state.state\n- class AgentStateJudge: tells each agent state apart from its own evidence (REQ-T06-13).\n  - SILENT_AFTER_S: ClassVar[int] = 300\n  - CAPPED_TEXT: ClassVar[str] = \"capped, {turns} of {turn_limit} turns\"\n  - DEADLOCKED_TEXT: ClassVar[str] = \"deadlocked with {tasks}\" (tasks joined by \", \")\n  - SILENT_TEXT: ClassVar[str] = \"silent for {minutes} minutes\"; SILENT_ONE_TEXT: ClassVar[str] = \"silent for 1 minute\"\n  - FAILED_TEXT: ClassVar[str] = \"failed\"; STOPPED_TEXT: ClassVar[str] = \"stopped\"\n  - def __init__(self, silent_after_s: Optional[int] = None, now: Optional[Callable[[], datetime]] = None, finder: Optional[DeadlockFinder] = None, logger: Optional[Logger] = None) -> None. The defaults are SILENT_AFTER_S, lambda-free datetime.now(UTC) through a private method, and DeadlockFinder(). Attributes: silent_after_s (int), now (Callable[[], datetime]), finder, logger.\n  - def silent_text(self, silent_s: float) -> str: SILENT_ONE_TEXT when int(silent_s // 60) is 1, else SILENT_TEXT with minutes = int(silent_s // 60).\n  - def state(self, line: ProgressAgentLine, evidence: Optional[AgentEvidence], partners: List[str], live: bool, now: datetime) -> ProgressAgentLine. It returns a copy (model_copy) with state and doing changed, or the line itself. Rules in order:\n    (1) evidence and evidence.failed: FAILED, doing FAILED_TEXT.\n    (2) evidence with turns and turn_limit both known and turns >= turn_limit: CAPPED, doing CAPPED_TEXT.\n    (3) partners not empty: DEADLOCKED, doing DEADLOCKED_TEXT.\n    (4) line.state is not RUNNING: unchanged.\n    (5) not live: STOPPED, doing STOPPED_TEXT.\n    (6) evidence with call_started_at and call_timeout_s known and (now - call_started_at).total_seconds() <= call_timeout_s: unchanged (live during a long tool call).\n    (7) evidence with last_row_at known and (now - last_row_at).total_seconds() > silent_after_s: SILENT, doing silent_text of that duration.\n    (8) otherwise unchanged.\n  - def judge(self, snapshot: RunSnapshot, evidence: Optional[RunEvidence]) -> RunSnapshot. With evidence None it returns the snapshot given. Otherwise it reads now once, computes the partners with finder.partners({agent.task_id: agent.blocked_by for agent in evidence.agents}), and returns snapshot.model_copy(update={\"agents\": [state(line, the evidence of line.task_id or None, partners.get(line.task_id, []), evidence.live, now) for each line], \"stopped\": not evidence.live}). Raises nothing.\n- Logs at DEBUG for each decision and at INFO for each judged snapshot (count of lines changed). Never logs ticket text.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/progress/state tests/engine/orchestrator/run/progress/deadlock -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/progress` and `uv run mypy src/hscaffold` pass.",
    "interface": "Models used (built by another task): AgentLineState gains CAPPED \"capped\", DEADLOCKED \"deadlocked\", FAILED \"failed\", SILENT \"silent\" and STOPPED \"stopped\" beside RUNNING and WAITING (hscaffold.model.engine.orchestrator.run.progress.agent.line.enums). AgentEvidence(task_id: str, last_row_at: Optional[datetime]=None, call_started_at: Optional[datetime]=None, call_timeout_s: Optional[int]=None, turns: Optional[int]=None, turn_limit: Optional[int]=None, failed: bool=False, blocked_by: List[str]=[]) is in hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence. RunEvidence(live: bool=True, agents: List[AgentEvidence]=[]) is in hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence. RunSnapshot gains stopped: bool=False. ProgressAgentLine (task_id, agent, tier, state, doing, result, tokens) is unchanged.\n\nModule hscaffold.engine.orchestrator.run.progress.deadlock.deadlock\n- class DeadlockFinder: finds the tasks that block each other.\n  - def __init__(self, logger: Optional[Logger] = None) -> None\n  - def partners(self, blocked_by: Dict[str, List[str]]) -> Dict[str, List[str]]: maps each task that lies on a cycle of at least two tasks of blocked_by to the other tasks of its cycles, sorted and unique. Tasks on no cycle are absent. A task blocked only by itself, or by a task that is not a key, is on no cycle. Raises nothing.\n\nModule hscaffold.engine.orchestrator.run.progress.state.state\n- class AgentStateJudge: tells each agent state apart from its own evidence (REQ-T06-13).\n  - SILENT_AFTER_S: ClassVar[int] = 300\n  - CAPPED_TEXT: ClassVar[str] = \"capped, {turns} of {turn_limit} turns\"\n  - DEADLOCKED_TEXT: ClassVar[str] = \"deadlocked with {tasks}\" (tasks joined by \", \")\n  - SILENT_TEXT: ClassVar[str] = \"silent for {minutes} minutes\"; SILENT_ONE_TEXT: ClassVar[str] = \"silent for 1 minute\"\n  - FAILED_TEXT: ClassVar[str] = \"failed\"; STOPPED_TEXT: ClassVar[str] = \"stopped\"\n  - def __init__(self, silent_after_s: Optional[int] = None, now: Optional[Callable[[], datetime]] = None, finder: Optional[DeadlockFinder] = None, logger: Optional[Logger] = None) -> None. The defaults are SILENT_AFTER_S, lambda-free datetime.now(UTC) through a private method, and DeadlockFinder(). Attributes: silent_after_s (int), now (Callable[[], datetime]), finder, logger.\n  - def silent_text(self, silent_s: float) -> str: SILENT_ONE_TEXT when int(silent_s // 60) is 1, else SILENT_TEXT with minutes = int(silent_s // 60).\n  - def state(self, line: ProgressAgentLine, evidence: Optional[AgentEvidence], partners: List[str], live: bool, now: datetime) -> ProgressAgentLine. It returns a copy (model_copy) with state and doing changed, or the line itself. Rules in order:\n    (1) evidence and evidence.failed: FAILED, doing FAILED_TEXT.\n    (2) evidence with turns and turn_limit both known and turns >= turn_limit: CAPPED, doing CAPPED_TEXT.\n    (3) partners not empty: DEADLOCKED, doing DEADLOCKED_TEXT.\n    (4) line.state is not RUNNING: unchanged.\n    (5) not live: STOPPED, doing STOPPED_TEXT.\n    (6) evidence with call_started_at and call_timeout_s known and (now - call_started_at).total_seconds() <= call_timeout_s: unchanged (live during a long tool call).\n    (7) evidence with last_row_at known and (now - last_row_at).total_seconds() > silent_after_s: SILENT, doing silent_text of that duration.\n    (8) otherwise unchanged.\n  - def judge(self, snapshot: RunSnapshot, evidence: Optional[RunEvidence]) -> RunSnapshot. With evidence None it returns the snapshot given. Otherwise it reads now once, computes the partners with finder.partners({agent.task_id: agent.blocked_by for agent in evidence.agents}), and returns snapshot.model_copy(update={\"agents\": [state(line, the evidence of line.task_id or None, partners.get(line.task_id, []), evidence.live, now) for each line], \"stopped\": not evidence.live}). Raises nothing.\n- Logs at DEBUG for each decision and at INFO for each judged snapshot (count of lines changed). Never logs ticket text.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "Printer shows the new states and a stopped run",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K08"
    ],
    "files": [
      "src/hscaffold/core/terminal/progress/report.py"
    ],
    "brief": "Teach `ProgressReportPrinter` the new agent states, each with the badge of an existing `LineKind`, and add `stopped` to the header of a run that is not live, so that K03's printer tests pass. A snapshot with no such state prints exactly as in T5.05 (criterion 9).\n\nSpecifications: S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md): States; Narrow terminals and plain output; Accessibility, where meaning is never carried by colour alone, and the doing text the judge writes carries the word. REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhat to do:\n- Extend `STATE_KINDS` and add `STOPPED_WORD` as pinned.\n- **Do not add a `LineKind` or an icon.** The theme's icons live in `src/hscaffold/conf/app.yaml`, which T5.31 holds, so reuse the existing kinds.\n- Keep plain mode free of escapes, returns and box drawing.\n\nRules: AGENT.md \"Layers\" (core imports only core and model), \"Logging\", \"Docstrings and comments\", \"Typing\".\n\nInterface (the tests and the code meet on it): Models (built by another task): AgentLineState (hscaffold.model.engine.orchestrator.run.progress.agent.line.enums) has RUNNING, WAITING, CAPPED \"capped\", DEADLOCKED \"deadlocked\", FAILED \"failed\", SILENT \"silent\" and STOPPED \"stopped\". AgentEvidence(task_id: str, last_row_at: Optional[datetime]=None, call_started_at: Optional[datetime]=None, call_timeout_s: Optional[int]=None, turns: Optional[int]=None, turn_limit: Optional[int]=None, failed: bool=False, blocked_by: List[str]=[]) is in hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence. RunEvidence(live: bool=True, agents: List[AgentEvidence]=[]) is in hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence. RunSnapshot (hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot) gains stopped: bool=False.\n\nJudge (built by another task): hscaffold.engine.orchestrator.run.progress.state.state.AgentStateJudge(silent_after_s: Optional[int]=None, now: Optional[Callable[[], datetime]]=None, finder: Optional[DeadlockFinder]=None, logger: Optional[Logger]=None).\n- SILENT_AFTER_S = 300\n- doing texts: CAPPED_TEXT \"capped, {turns} of {turn_limit} turns\", DEADLOCKED_TEXT \"deadlocked with {tasks}\", SILENT_TEXT \"silent for {minutes} minutes\", SILENT_ONE_TEXT \"silent for 1 minute\", FAILED_TEXT \"failed\", STOPPED_TEXT \"stopped\"\n- judge(snapshot: RunSnapshot, evidence: Optional[RunEvidence]) -> RunSnapshot: None gives the snapshot back, and live=False sets stopped=True. A RUNNING agent within an open call's timeout stays RUNNING unchanged.\n\nModule hscaffold.engine.orchestrator.run.progress.source.source\n- class ProgressSource(ABC): keeps @abstractmethod read(self) -> RunSnapshot, and gains a concrete public method def evidence(self) -> Optional[RunEvidence]. Its default returns None, and its docstring says a source may raise SEProgressSourceError when the journal cannot be read.\n\nModule hscaffold.engine.orchestrator.run.progress.progress\n- class ProgressReporter: def __init__(self, source: ProgressSource, meter: MachineMeter, printer: ProgressReportPrinter, config: Optional[OrchestratorConfig] = None, clock: Optional[Callable[[], float]] = None, judge: Optional[AgentStateJudge] = None, logger: Optional[Logger] = None) -> None. New attribute judge (AgentStateJudge(), with no argument, when None). arm, report_now and tick are unchanged.\n  - build_report(self) -> ProgressReport: reads the snapshot as before (SEProgressError: WARNING log and snapshot None). When the snapshot is not None, it calls self.source.evidence(); an SEProgressError there gives a WARNING with type(error).__name__ and evidence None. Then snapshot = self.judge.judge(snapshot, evidence). The rest is unchanged.\n\nModule hscaffold.core.terminal.progress.report\n- class ProgressReportPrinter: STATE_KINDS: ClassVar[Dict[AgentLineState, LineKind]] maps RUNNING to LineKind.RUNNING, WAITING to LineKind.WAITING, CAPPED to LineKind.REFUSED, DEADLOCKED to LineKind.FAILED, FAILED to LineKind.FAILED, SILENT to LineKind.WARNING and STOPPED to LineKind.SKIPPED (LineKind from hscaffold.core.terminal.output.theme.enums, unchanged).\n  - New STOPPED_WORD: ClassVar[str] = \"stopped\". _header appends \"   \" + STOPPED_WORD after \"report N\" when snapshot.stopped is True. Every other line is unchanged, and lines(report) and print_report(report) keep their signatures.\n\nTest helper tests/engine/orchestrator/run/progress/evidence_stand_in.py\n- class EvidenceSourceStandIn(ProgressSourceStandIn): __init__(self, snapshot: Optional[RunSnapshot] = None, evidence: Optional[RunEvidence] = None, fail_evidence: bool = False) -> None; evidence(self) -> Optional[RunEvidence] raises SEProgressSourceError (hscaffold.engine.orchestrator.run.progress.exception) when fail_evidence, else returns evidence.",
    "done_when": "`uv run pytest tests/core/terminal/progress tests/engine/orchestrator/run/progress -n 2` passes for the printer tests, every T5.05 test unchanged. K10's reporter tests may still fail only if K10 has not landed. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/core/terminal/progress` and `uv run mypy src/hscaffold` pass.",
    "interface": "Models (built by another task): AgentLineState (hscaffold.model.engine.orchestrator.run.progress.agent.line.enums) has RUNNING, WAITING, CAPPED \"capped\", DEADLOCKED \"deadlocked\", FAILED \"failed\", SILENT \"silent\" and STOPPED \"stopped\". AgentEvidence(task_id: str, last_row_at: Optional[datetime]=None, call_started_at: Optional[datetime]=None, call_timeout_s: Optional[int]=None, turns: Optional[int]=None, turn_limit: Optional[int]=None, failed: bool=False, blocked_by: List[str]=[]) is in hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence. RunEvidence(live: bool=True, agents: List[AgentEvidence]=[]) is in hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence. RunSnapshot (hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot) gains stopped: bool=False.\n\nJudge (built by another task): hscaffold.engine.orchestrator.run.progress.state.state.AgentStateJudge(silent_after_s: Optional[int]=None, now: Optional[Callable[[], datetime]]=None, finder: Optional[DeadlockFinder]=None, logger: Optional[Logger]=None).\n- SILENT_AFTER_S = 300\n- doing texts: CAPPED_TEXT \"capped, {turns} of {turn_limit} turns\", DEADLOCKED_TEXT \"deadlocked with {tasks}\", SILENT_TEXT \"silent for {minutes} minutes\", SILENT_ONE_TEXT \"silent for 1 minute\", FAILED_TEXT \"failed\", STOPPED_TEXT \"stopped\"\n- judge(snapshot: RunSnapshot, evidence: Optional[RunEvidence]) -> RunSnapshot: None gives the snapshot back, and live=False sets stopped=True. A RUNNING agent within an open call's timeout stays RUNNING unchanged.\n\nModule hscaffold.engine.orchestrator.run.progress.source.source\n- class ProgressSource(ABC): keeps @abstractmethod read(self) -> RunSnapshot, and gains a concrete public method def evidence(self) -> Optional[RunEvidence]. Its default returns None, and its docstring says a source may raise SEProgressSourceError when the journal cannot be read.\n\nModule hscaffold.engine.orchestrator.run.progress.progress\n- class ProgressReporter: def __init__(self, source: ProgressSource, meter: MachineMeter, printer: ProgressReportPrinter, config: Optional[OrchestratorConfig] = None, clock: Optional[Callable[[], float]] = None, judge: Optional[AgentStateJudge] = None, logger: Optional[Logger] = None) -> None. New attribute judge (AgentStateJudge(), with no argument, when None). arm, report_now and tick are unchanged.\n  - build_report(self) -> ProgressReport: reads the snapshot as before (SEProgressError: WARNING log and snapshot None). When the snapshot is not None, it calls self.source.evidence(); an SEProgressError there gives a WARNING with type(error).__name__ and evidence None. Then snapshot = self.judge.judge(snapshot, evidence). The rest is unchanged.\n\nModule hscaffold.core.terminal.progress.report\n- class ProgressReportPrinter: STATE_KINDS: ClassVar[Dict[AgentLineState, LineKind]] maps RUNNING to LineKind.RUNNING, WAITING to LineKind.WAITING, CAPPED to LineKind.REFUSED, DEADLOCKED to LineKind.FAILED, FAILED to LineKind.FAILED, SILENT to LineKind.WARNING and STOPPED to LineKind.SKIPPED (LineKind from hscaffold.core.terminal.output.theme.enums, unchanged).\n  - New STOPPED_WORD: ClassVar[str] = \"stopped\". _header appends \"   \" + STOPPED_WORD after \"report N\" when snapshot.stopped is True. Every other line is unchanged, and lines(report) and print_report(report) keep their signatures.\n\nTest helper tests/engine/orchestrator/run/progress/evidence_stand_in.py\n- class EvidenceSourceStandIn(ProgressSourceStandIn): __init__(self, snapshot: Optional[RunSnapshot] = None, evidence: Optional[RunEvidence] = None, fail_evidence: bool = False) -> None; evidence(self) -> Optional[RunEvidence] raises SEProgressSourceError (hscaffold.engine.orchestrator.run.progress.exception) when fail_evidence, else returns evidence.",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "Steps section of PROGRESS.md",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/ticket/timing/step/__init__.py",
      "src/hscaffold/module/ticket/timing/step/step.py"
    ],
    "brief": "Build `TicketSteps`, the class that reads and writes the `## Steps` section of a ticket's PROGRESS.md, and builds each step from the call, the request and the adapter. Provider, model, reasoning level and turns are each `not known` when they cannot be read. K06's tests must pass.\n\nSpecifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criteria 1 and 5. REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): the `## Timings` section of T5.12 and its pinned format stay as they are, and `src/hscaffold/module/ticket/timing/timing.py` is not changed.\n\nWhat to do:\n- Write the class as pinned, following the shape of `TicketTimings` in `src/hscaffold/module/ticket/timing/timing.py`: section bounds by `DocumentHeading.same`, rows between the header and the first non-table line, the file created through `TicketProgressFile` when absent, every other line kept.\n- Raise `SETicketTimingUnreadable` (existing, `hscaffold.module.ticket.timing.exception`) with a two-sentence message (exception-and-log-messages skill) and an ERROR log just before.\n- No ticket text is logged.\n\nRules: AGENT.md \"Layers\" (module may import engine, extension, core and model), \"File shape\", \"Logging\", \"Messages\", \"Docstrings and comments\", \"Typing\", \"Data and enums\" (`encoding=\"utf-8\"` through `TextFile`).\n\nInterface (the tests and the code meet on it): Model used (built by another task): hscaffold.model.module.ticket.timing.step.step.AgentStep, kebab-case keys, fields call_id (\"call-id\"), task, agent: str; provider, model, reasoning: Optional[str]=None; turns: Optional[int]=None. Its exceptions are in hscaffold.model.module.ticket.timing.step.exception, base SEInvalidAgentStepException.\n\nModule hscaffold.module.ticket.timing.step.step\n- class TicketSteps: the Steps section of the PROGRESS.md of a ticket.\n  - FILE_NAME: ClassVar[str] = \"PROGRESS.md\"\n  - HEADING: ClassVar[str] = \"## Steps\"\n  - NOT_KNOWN: ClassVar[str] = \"not known\"\n  - HEADER: ClassVar[str] = \"| Call | Task | Agent | Provider | Model | Reasoning | Turns |\"\n  - SEPARATOR: ClassVar[str] = \"| --- | --- | --- | --- | --- | --- | --- |\"\n  - CELLS: ClassVar[int] = 7\n  - def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None. Attributes: folder, path (folder / FILE_NAME), text_file (TextFile() of hscaffold.core.file.text.text when None), heading (DocumentHeading() of hscaffold.module.document.heading.heading), logger.\n  - def steps(self) -> List[AgentStep]: the rows of the section in file order, empty when the file or the section is absent. A \"not known\" cell reads as None. Raises SETicketTimingUnreadable (hscaffold.module.ticket.timing.exception) when a row cannot be read back, with an ERROR log before.\n  - def section(self, steps: Sequence[AgentStep]) -> str: the lines HEADING, \"\", HEADER, SEPARATOR, then one row per step in the order given, \"| {call_id} | {task} | {agent} | {provider} | {model} | {reasoning} | {turns} |\" with NOT_KNOWN for each None, joined by TextFile.LINE_END and ending with one TextFile.LINE_END.\n  - def record(self, step: AgentStep) -> bool: False and the file unchanged when a recorded step has the same call_id. Otherwise it creates the file with TicketProgressFile(folder).create() (hscaffold.module.ticket.progress.progress) when absent, replaces the section in place or appends it at the end after one blank line, keeps every other line, and returns True.\n  - def step(self, call: AgentCall, request: AgentRequest, adapter: AiToolAdapter, turns: Optional[int]) -> AgentStep: call_id, task and agent come from the call. provider is adapter.catalog().provider (None when catalog() is None). model is adapter.model_for_tier(request.tier). reasoning is request.reasoning.value, or None when the request has none. turns is the value given. It catches SECatalogError (hscaffold.extension.catalog.exception) and SEAdapterTierUnknown (hscaffold.model.extension.adapter.ai.exception), logs a WARNING with type(error).__name__ and leaves that field None. Raises nothing.\n- AgentCall is from hscaffold.model.module.ticket.timing.call.call, AgentRequest from hscaffold.model.extension.adapter.ai.run.request.request, and AiToolAdapter from hscaffold.extension.adapter.ai.tool.\n- No ticket text is logged, only counts and paths.",
    "done_when": "`uv run pytest tests/module/ticket/timing -n 2` passes, the T5.12 tests of `test_timing.py` unchanged. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/timing` and `uv run mypy src/hscaffold` pass.",
    "interface": "Model used (built by another task): hscaffold.model.module.ticket.timing.step.step.AgentStep, kebab-case keys, fields call_id (\"call-id\"), task, agent: str; provider, model, reasoning: Optional[str]=None; turns: Optional[int]=None. Its exceptions are in hscaffold.model.module.ticket.timing.step.exception, base SEInvalidAgentStepException.\n\nModule hscaffold.module.ticket.timing.step.step\n- class TicketSteps: the Steps section of the PROGRESS.md of a ticket.\n  - FILE_NAME: ClassVar[str] = \"PROGRESS.md\"\n  - HEADING: ClassVar[str] = \"## Steps\"\n  - NOT_KNOWN: ClassVar[str] = \"not known\"\n  - HEADER: ClassVar[str] = \"| Call | Task | Agent | Provider | Model | Reasoning | Turns |\"\n  - SEPARATOR: ClassVar[str] = \"| --- | --- | --- | --- | --- | --- | --- |\"\n  - CELLS: ClassVar[int] = 7\n  - def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None. Attributes: folder, path (folder / FILE_NAME), text_file (TextFile() of hscaffold.core.file.text.text when None), heading (DocumentHeading() of hscaffold.module.document.heading.heading), logger.\n  - def steps(self) -> List[AgentStep]: the rows of the section in file order, empty when the file or the section is absent. A \"not known\" cell reads as None. Raises SETicketTimingUnreadable (hscaffold.module.ticket.timing.exception) when a row cannot be read back, with an ERROR log before.\n  - def section(self, steps: Sequence[AgentStep]) -> str: the lines HEADING, \"\", HEADER, SEPARATOR, then one row per step in the order given, \"| {call_id} | {task} | {agent} | {provider} | {model} | {reasoning} | {turns} |\" with NOT_KNOWN for each None, joined by TextFile.LINE_END and ending with one TextFile.LINE_END.\n  - def record(self, step: AgentStep) -> bool: False and the file unchanged when a recorded step has the same call_id. Otherwise it creates the file with TicketProgressFile(folder).create() (hscaffold.module.ticket.progress.progress) when absent, replaces the section in place or appends it at the end after one blank line, keeps every other line, and returns True.\n  - def step(self, call: AgentCall, request: AgentRequest, adapter: AiToolAdapter, turns: Optional[int]) -> AgentStep: call_id, task and agent come from the call. provider is adapter.catalog().provider (None when catalog() is None). model is adapter.model_for_tier(request.tier). reasoning is request.reasoning.value, or None when the request has none. turns is the value given. It catches SECatalogError (hscaffold.extension.catalog.exception) and SEAdapterTierUnknown (hscaffold.model.extension.adapter.ai.exception), logs a WARNING with type(error).__name__ and leaves that field None. Raises nothing.\n- AgentCall is from hscaffold.model.module.ticket.timing.call.call, AgentRequest from hscaffold.model.extension.adapter.ai.run.request.request, and AiToolAdapter from hscaffold.extension.adapter.ai.tool.\n- No ticket text is logged, only counts and paths.",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "Reporter reads the evidence and judges each agent",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K08",
      "K09"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/progress/progress.py",
      "src/hscaffold/engine/orchestrator/run/progress/source/source.py"
    ],
    "brief": "Wire the state judge into the progress report. The source gives its evidence through a new non-abstract `ProgressSource.evidence()`, and `ProgressReporter.build_report` judges the snapshot with it, so that K03's reporter tests pass. A source that gives no evidence prints the report of T5.05 unchanged (criterion 9).\n\nSpecifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), keeping NFR-PERF-07 (a report every 2 minutes, no model call). S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhat to do:\n- Change only what the interface pins. Keep `arm`, `report_now`, `tick` and the order of the constructor arguments, with `judge` inserted before `logger`.\n- `evidence()` must not be abstract, so `tests/engine/orchestrator/run/progress/source_stand_in.py` keeps working unchanged.\n- Log a WARNING with `type(error).__name__` when the evidence cannot be read.\n\nRules: AGENT.md \"Layers\", \"Logging\", \"Docstrings and comments\", \"Typing\", and the method banners.\n\nInterface (the tests and the code meet on it): Models (built by another task): AgentLineState (hscaffold.model.engine.orchestrator.run.progress.agent.line.enums) has RUNNING, WAITING, CAPPED \"capped\", DEADLOCKED \"deadlocked\", FAILED \"failed\", SILENT \"silent\" and STOPPED \"stopped\". AgentEvidence(task_id: str, last_row_at: Optional[datetime]=None, call_started_at: Optional[datetime]=None, call_timeout_s: Optional[int]=None, turns: Optional[int]=None, turn_limit: Optional[int]=None, failed: bool=False, blocked_by: List[str]=[]) is in hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence. RunEvidence(live: bool=True, agents: List[AgentEvidence]=[]) is in hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence. RunSnapshot (hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot) gains stopped: bool=False.\n\nJudge (built by another task): hscaffold.engine.orchestrator.run.progress.state.state.AgentStateJudge(silent_after_s: Optional[int]=None, now: Optional[Callable[[], datetime]]=None, finder: Optional[DeadlockFinder]=None, logger: Optional[Logger]=None).\n- SILENT_AFTER_S = 300\n- doing texts: CAPPED_TEXT \"capped, {turns} of {turn_limit} turns\", DEADLOCKED_TEXT \"deadlocked with {tasks}\", SILENT_TEXT \"silent for {minutes} minutes\", SILENT_ONE_TEXT \"silent for 1 minute\", FAILED_TEXT \"failed\", STOPPED_TEXT \"stopped\"\n- judge(snapshot: RunSnapshot, evidence: Optional[RunEvidence]) -> RunSnapshot: None gives the snapshot back, and live=False sets stopped=True. A RUNNING agent within an open call's timeout stays RUNNING unchanged.\n\nModule hscaffold.engine.orchestrator.run.progress.source.source\n- class ProgressSource(ABC): keeps @abstractmethod read(self) -> RunSnapshot, and gains a concrete public method def evidence(self) -> Optional[RunEvidence]. Its default returns None, and its docstring says a source may raise SEProgressSourceError when the journal cannot be read.\n\nModule hscaffold.engine.orchestrator.run.progress.progress\n- class ProgressReporter: def __init__(self, source: ProgressSource, meter: MachineMeter, printer: ProgressReportPrinter, config: Optional[OrchestratorConfig] = None, clock: Optional[Callable[[], float]] = None, judge: Optional[AgentStateJudge] = None, logger: Optional[Logger] = None) -> None. New attribute judge (AgentStateJudge(), with no argument, when None). arm, report_now and tick are unchanged.\n  - build_report(self) -> ProgressReport: reads the snapshot as before (SEProgressError: WARNING log and snapshot None). When the snapshot is not None, it calls self.source.evidence(); an SEProgressError there gives a WARNING with type(error).__name__ and evidence None. Then snapshot = self.judge.judge(snapshot, evidence). The rest is unchanged.\n\nModule hscaffold.core.terminal.progress.report\n- class ProgressReportPrinter: STATE_KINDS: ClassVar[Dict[AgentLineState, LineKind]] maps RUNNING to LineKind.RUNNING, WAITING to LineKind.WAITING, CAPPED to LineKind.REFUSED, DEADLOCKED to LineKind.FAILED, FAILED to LineKind.FAILED, SILENT to LineKind.WARNING and STOPPED to LineKind.SKIPPED (LineKind from hscaffold.core.terminal.output.theme.enums, unchanged).\n  - New STOPPED_WORD: ClassVar[str] = \"stopped\". _header appends \"   \" + STOPPED_WORD after \"report N\" when snapshot.stopped is True. Every other line is unchanged, and lines(report) and print_report(report) keep their signatures.\n\nTest helper tests/engine/orchestrator/run/progress/evidence_stand_in.py\n- class EvidenceSourceStandIn(ProgressSourceStandIn): __init__(self, snapshot: Optional[RunSnapshot] = None, evidence: Optional[RunEvidence] = None, fail_evidence: bool = False) -> None; evidence(self) -> Optional[RunEvidence] raises SEProgressSourceError (hscaffold.engine.orchestrator.run.progress.exception) when fail_evidence, else returns evidence.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/progress tests/core/terminal/progress -n 2` passes, every T5.05 test unchanged. K11's printer tests may still fail only if K11 has not landed. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/engine/orchestrator/run/progress` and `uv run mypy src/hscaffold` pass.",
    "interface": "Models (built by another task): AgentLineState (hscaffold.model.engine.orchestrator.run.progress.agent.line.enums) has RUNNING, WAITING, CAPPED \"capped\", DEADLOCKED \"deadlocked\", FAILED \"failed\", SILENT \"silent\" and STOPPED \"stopped\". AgentEvidence(task_id: str, last_row_at: Optional[datetime]=None, call_started_at: Optional[datetime]=None, call_timeout_s: Optional[int]=None, turns: Optional[int]=None, turn_limit: Optional[int]=None, failed: bool=False, blocked_by: List[str]=[]) is in hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence. RunEvidence(live: bool=True, agents: List[AgentEvidence]=[]) is in hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence. RunSnapshot (hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot) gains stopped: bool=False.\n\nJudge (built by another task): hscaffold.engine.orchestrator.run.progress.state.state.AgentStateJudge(silent_after_s: Optional[int]=None, now: Optional[Callable[[], datetime]]=None, finder: Optional[DeadlockFinder]=None, logger: Optional[Logger]=None).\n- SILENT_AFTER_S = 300\n- doing texts: CAPPED_TEXT \"capped, {turns} of {turn_limit} turns\", DEADLOCKED_TEXT \"deadlocked with {tasks}\", SILENT_TEXT \"silent for {minutes} minutes\", SILENT_ONE_TEXT \"silent for 1 minute\", FAILED_TEXT \"failed\", STOPPED_TEXT \"stopped\"\n- judge(snapshot: RunSnapshot, evidence: Optional[RunEvidence]) -> RunSnapshot: None gives the snapshot back, and live=False sets stopped=True. A RUNNING agent within an open call's timeout stays RUNNING unchanged.\n\nModule hscaffold.engine.orchestrator.run.progress.source.source\n- class ProgressSource(ABC): keeps @abstractmethod read(self) -> RunSnapshot, and gains a concrete public method def evidence(self) -> Optional[RunEvidence]. Its default returns None, and its docstring says a source may raise SEProgressSourceError when the journal cannot be read.\n\nModule hscaffold.engine.orchestrator.run.progress.progress\n- class ProgressReporter: def __init__(self, source: ProgressSource, meter: MachineMeter, printer: ProgressReportPrinter, config: Optional[OrchestratorConfig] = None, clock: Optional[Callable[[], float]] = None, judge: Optional[AgentStateJudge] = None, logger: Optional[Logger] = None) -> None. New attribute judge (AgentStateJudge(), with no argument, when None). arm, report_now and tick are unchanged.\n  - build_report(self) -> ProgressReport: reads the snapshot as before (SEProgressError: WARNING log and snapshot None). When the snapshot is not None, it calls self.source.evidence(); an SEProgressError there gives a WARNING with type(error).__name__ and evidence None. Then snapshot = self.judge.judge(snapshot, evidence). The rest is unchanged.\n\nModule hscaffold.core.terminal.progress.report\n- class ProgressReportPrinter: STATE_KINDS: ClassVar[Dict[AgentLineState, LineKind]] maps RUNNING to LineKind.RUNNING, WAITING to LineKind.WAITING, CAPPED to LineKind.REFUSED, DEADLOCKED to LineKind.FAILED, FAILED to LineKind.FAILED, SILENT to LineKind.WARNING and STOPPED to LineKind.SKIPPED (LineKind from hscaffold.core.terminal.output.theme.enums, unchanged).\n  - New STOPPED_WORD: ClassVar[str] = \"stopped\". _header appends \"   \" + STOPPED_WORD after \"report N\" when snapshot.stopped is True. Every other line is unchanged, and lines(report) and print_report(report) keep their signatures.\n\nTest helper tests/engine/orchestrator/run/progress/evidence_stand_in.py\n- class EvidenceSourceStandIn(ProgressSourceStandIn): __init__(self, snapshot: Optional[RunSnapshot] = None, evidence: Optional[RunEvidence] = None, fail_evidence: bool = False) -> None; evidence(self) -> Optional[RunEvidence] raises SEProgressSourceError (hscaffold.engine.orchestrator.run.progress.exception) when fail_evidence, else returns evidence.",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "Worker records each step and passes its turn limit",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K12",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/worker/worker.py"
    ],
    "brief": "Wire the step recording and the turn limit into `TaskWorker`. The worker keeps the request it ran with, passes the turn limit of its tier from the provider's catalogue to the request builder, and records the step after the timings, even when the agent failed to run. K07's tests must pass.\n\nSpecifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), criteria 1, 2 and 5. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): every existing worker test passes unchanged, and while the packaged catalogues give no turn limit, the prompt stays the `WorkerPrompt` text.\n\nWhat to do: change only what the interface pins. Add the `request` attribute in `__init__` with `Attributes:` docs, set it in `_agent` before the run, and record the step in `run()` right after `TicketTimings(...).record(self.call)`. Turns are recorded as None, because no adapter reads them yet. Log at DEBUG when the step is recorded.\n\nRules: AGENT.md \"Layers\", \"Lifecycle and factories\" (the worker stays an `AsyncRunnable` built by its factory, unchanged), \"Logging\", \"Docstrings and comments\", \"Typing\", and the banners (sync before async).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.run.worker.worker\n- class TaskWorker(AsyncRunnable): constructor, TIMEOUT_S, TESTS_AGENT, BLOCKED_KEY, ASSUMPTIONS_KEY, PROBLEM_KEY, initialize, run and close are unchanged in signature.\n  - New attribute request: Optional[AgentRequest] = None (hscaffold.model.extension.adapter.ai.run.request.request), set by the private _agent before the run starts.\n  - _agent builds the request with AgentRunRequestBuilder().build(task.id, AgentKind(task.agent), prompt, str(worktree.path), TIMEOUT_S, max_turns=AgentRunRequestBuilder().turn_limit(self.adapter, AgentRunRequestBuilder().tier_for(AgentKind(task.agent)))), using one builder instance.\n  - run(): right after TicketTimings(folder).record(self.call), when self.request is not None, it calls TicketSteps(folder).record(TicketSteps(folder).step(self.call, self.request, self.adapter, None)), with one TicketSteps instance and turns None because no adapter reads turns yet. folder is self.root / TicketFlow.TICKETS_FOLDER / self.ticket_id. The step is recorded even when the agent failed to run.\n\nUsed (built by other tasks):\n- hscaffold.engine.orchestrator.run.agent.request.AgentRunRequestBuilder: build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest; turn_limit(adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]; instruction(prompt: str, max_turns: Optional[int]) -> str; TURN_LIMIT_LINE = \"Turn limit: {max_turns} turns. Give your answer before you reach it.\"\n- hscaffold.module.ticket.timing.step.step.TicketSteps(folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None): steps() -> List[AgentStep]; record(step: AgentStep) -> bool; step(call: AgentCall, request: AgentRequest, adapter: AiToolAdapter, turns: Optional[int]) -> AgentStep (provider from adapter.catalog().provider, model from adapter.model_for_tier(request.tier), reasoning from request.reasoning.value, None when unknown, never raises).\n- hscaffold.model.module.ticket.timing.step.step.AgentStep: call_id, task, agent: str; provider, model, reasoning: Optional[str]; turns: Optional[int].",
    "done_when": "`uv run pytest tests/module/ticket -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/run/worker` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.module.ticket.run.worker.worker\n- class TaskWorker(AsyncRunnable): constructor, TIMEOUT_S, TESTS_AGENT, BLOCKED_KEY, ASSUMPTIONS_KEY, PROBLEM_KEY, initialize, run and close are unchanged in signature.\n  - New attribute request: Optional[AgentRequest] = None (hscaffold.model.extension.adapter.ai.run.request.request), set by the private _agent before the run starts.\n  - _agent builds the request with AgentRunRequestBuilder().build(task.id, AgentKind(task.agent), prompt, str(worktree.path), TIMEOUT_S, max_turns=AgentRunRequestBuilder().turn_limit(self.adapter, AgentRunRequestBuilder().tier_for(AgentKind(task.agent)))), using one builder instance.\n  - run(): right after TicketTimings(folder).record(self.call), when self.request is not None, it calls TicketSteps(folder).record(TicketSteps(folder).step(self.call, self.request, self.adapter, None)), with one TicketSteps instance and turns None because no adapter reads turns yet. folder is self.root / TicketFlow.TICKETS_FOLDER / self.ticket_id. The step is recorded even when the agent failed to run.\n\nUsed (built by other tasks):\n- hscaffold.engine.orchestrator.run.agent.request.AgentRunRequestBuilder: build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest; turn_limit(adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]; instruction(prompt: str, max_turns: Optional[int]) -> str; TURN_LIMIT_LINE = \"Turn limit: {max_turns} turns. Give your answer before you reach it.\"\n- hscaffold.module.ticket.timing.step.step.TicketSteps(folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None): steps() -> List[AgentStep]; record(step: AgentStep) -> bool; step(call: AgentCall, request: AgentRequest, adapter: AiToolAdapter, turns: Optional[int]) -> AgentStep (provider from adapter.catalog().provider, model from adapter.model_for_tier(request.tier), reasoning from request.reasoning.value, None when unknown, never raises).\n- hscaffold.model.module.ticket.timing.step.step.AgentStep: call_id, task, agent: str; provider, model, reasoning: Optional[str]; turns: Optional[int].",
    "wave": 4
  },
  {
    "id": "K16",
    "title": "READMEs of the orchestrator, the progress models and the terminal",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K09",
      "K10",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/README.md",
      "src/hscaffold/model/engine/orchestrator/run/progress/README.md",
      "src/hscaffold/core/terminal/README.md"
    ],
    "brief": "Update the three READMEs of the folders whose code this ticket changes (TKT-29).\n\nSpecifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), S-F5-01 (docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and docs/technical/architecture.md.\n\nWhat to write:\n- `src/hscaffold/engine/orchestrator/README.md`:\n  - how the progress report tells each agent state apart (`AgentStateJudge`, `DeadlockFinder`, `ProgressSource.evidence`, `ProgressReporter`'s judge), its precedence (failed, capped, deadlocked, stopped, live within a call's timeout, silent) and the silence limit of 300 seconds;\n  - that one agent's failure never marks the run;\n  - that the report is unchanged when no state shows;\n  - the turn-limit line `AgentRunRequestBuilder` appends.\n  Update its Mermaid diagram to show the judge between the source and the printer.\n- `src/hscaffold/model/engine/orchestrator/run/progress/README.md`: `AgentEvidence`, `RunEvidence`, the new `AgentLineState` members and `RunSnapshot.stopped`.\n- `src/hscaffold/core/terminal/README.md`: the printer's new states, their badges and the `stopped` header word.\n\nFollow the `readme` skill (`.claude/skills/readme/`): the root README's shape, the sections in order, and prose on how it works. **Do not draw or change any `.graphify/` folder**: graphs are drawn when the phase ends. Leave the container READMEs (`src/hscaffold/engine/README.md`, `src/hscaffold/model/README.md`, `src/hscaffold/core/README.md`, `src/hscaffold/model/engine/orchestrator/README.md`) alone. British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/run/progress` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/terminal` print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K17",
    "title": "READMEs of the ticket module and its models",
    "agent": "doc-writer",
    "depends_on": [
      "K13",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/model/module/ticket/README.md"
    ],
    "brief": "Update the two READMEs of the ticket folders whose code this ticket changes (TKT-29).\n\nSpecifications: REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), REQ-T06-07 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhat to write:\n- `src/hscaffold/module/ticket/README.md`:\n  - the new `## Steps` section of PROGRESS.md written by `TicketSteps` (provider, model, reasoning level, turns, each `not known` when it cannot be read), beside the unchanged `## Timings` section of T5.12;\n  - how `TaskWorker` records the step after each call and passes its tier's turn limit from the provider's catalogue.\n  Update its Mermaid diagram.\n- `src/hscaffold/model/module/ticket/README.md`: the `AgentStep` model beside `AgentCall`.\n\nFollow the `readme` skill (`.claude/skills/readme/`). **Do not draw or change any `.graphify/` folder.** Leave the container READMEs (`src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`) alone. British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` print nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
