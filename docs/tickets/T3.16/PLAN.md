# 🎫 T3.16: Progress report states and turn counts: plan

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md)
- [📌 REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)
- [📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)
- [📝 UC-F5-10 Follow the progress of the runs](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)
- [📌 REQ-T06-06 Progress report every two minutes](../../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md)
- [📜 D34 A bootstrap harness copied from the source project's](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.16 makes the bootstrap harness's 2-minute progress report (`progress.py watch/once`, `.claude/scripts/bootstrap_harness/reports/progress/`) tell every agent and run state apart, each from its own evidence (REQ-T06-13). A run waiting on a long tool call stays live within the call's timeout. A failed agent is marked failed without failing its run. A working agent's time runs from its first transcript row. A hand stop is recorded in the run's journal with `progress.py stop` (and its `progress-stop` skill) and shows as stopped. An open ticket with no live run shows as stopped in the Milestone. Agents blocked by each other's PLAN.md files show as deadlocked. An agent at the maxTurns of its definition shows as capped, and one with no row for 20 minutes and no call within its timeout shows as silent. The pull request line appears only with a pull request number. A run with none of this new evidence prints exactly today's report (D47).

Wave 1 holds six test-writer tasks: agent activity and turn limits, the AgentState rules, the hand stop, RunReader on journals of each state with an injected clock, the Live runs section and plan_file_owners, and the Milestone section. Five implementer tasks follow on the pinned interfaces: AgentActivity, TranscriptReader.agent_activity and TurnLimits; AgentState; RunJournal and the stop sub-command; RunReader, RunAgent and LiveRun; RunsSection and ProgressBars; and MilestoneSection. Then a doc-writer writes the progress-stop skill and its command-skills.json entry, and another updates docs/harness/progress-report.md.

## 🧐 Assumptions

- The roadmap row names REQ-T06-13 only; REQ-T06-06, REQ-T06-18, REQ-T06-10 and UC-F5-10 are linked because REQ-T06-13 refers to them.
- REQ-T06-13 is Proposed: `hscaffold ticket status --stopped` and `orchestrator.silent-after-s` are engine items; the ticket fixes no name for the bootstrap harness equivalents.
- The silence threshold has no value in the specifications; the plan picks the most conservative one and records it.
- No screen and no front end is touched, and no budget of docs/specs/05-non-functional/ is given to the ticket.
- The links were written by hand and check_ticket.py was not run (no shell was available); the workflow's check must confirm them.
- The tests-evidences folder holds an empty .gitkeep so that it exists.
- REQ-T06-13's `hscaffold ticket status --stopped` is a Proposed engine command. Until the engine exists, the bootstrap harness records a hand stop with `progress.py stop --run <run id> [--reason <text>]`, which appends a `stopped-by-hand` event to the run's journal.jsonl, and the person calls it through the `progress-stop` skill (TKT-34).
- The silence threshold (the Proposed `orchestrator.silent-after-s`) is 20 minutes, the longest quiet the harness already allows a run (LiveWorkflows.RUN_STALLED_S).
- A pending tool call with no timeout is given 600 s, Bash's longest default, and no call is waited on longer than one hour (CALL_TIMEOUT_MAX_S).
- An agent's turn limit is the `maxTurns` of the front matter of its definition `.claude/agents/<type>.md`, its type read from `agentType` in agent-<id>.meta.json. An agent with no known type or limit is never capped.
- A journal event keyed to a started agent that is not a `started` or `result` event marks that agent failed, and never the run (REQ-T06-13 measure).
- Deadlocked agents are found among the agents shown blocked (⛔) whose tasks own, in the approved PLAN.md, each other's blocking files, in a cycle.
- An open (running) ticket with no live `ticket-run` workflow is shown as ⏹️ stopped in the Milestone section. Liveness comes from the unchanged LiveWorkflows.live_tickets.
- The pull request text of a ticket in review is shown only when it carries a pull request number. GroupReport in tickets/group stays unchanged, and the filter lives in MilestoneSection, so that the ticket's code stays in reports/progress.
- D47: a run, an agent or a ticket with none of the new evidence prints exactly today's report text.
- The new skill's entry in command-skills.json is written with `"confirmed": false`, as the person has not confirmed it yet.
- K05's test file imports tests.harness.progress.live.helpers, which K04 writes in the same wave. K05's brief pins the helper signatures K04's interface fixes, so that the two meet once both are integrated.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06) | 6 of 6 |
| 2 | [K07](#k07), [K09](#k09), [K12](#k12) | 3 of 3 |
| 3 | [K08](#k08), [K14](#k14) | 2 of 2 |
| 4 | [K10](#k10) | 1 of 1 |
| 5 | [K11](#k11) | 1 of 1 |
| 6 | [K13](#k13) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: agent activity from a transcript and turn limits from the agent definitions | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K02](#k02) Tests: the state rules of an agent (failed, capped, blocked, stopped, working within a call's timeout, silent) and deadlock cycles | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K03](#k03) Tests: a hand stop recorded in the run's journal and the progress.py stop command | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K04](#k04) Tests: RunReader builds each agent and run state from journals of each state, with an injected clock | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K05](#k05) Tests: the Live runs section shows a long call live, a hand stop, a failed agent, capped, silent and deadlocked agents, and is unchanged otherwise | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K06](#k06) Tests: the Milestone shows an open ticket with no live run as stopped and a pull request line only with a number | 🧪 test-writer | none | [K12](#k12) |
| 2 | [K07](#k07) Implement AgentActivity, TranscriptReader.agent_activity and TurnLimits | 🐍 implementer | [K01](#k01) | [K08](#k08), [K10](#k10) |
| 2 | [K09](#k09) Implement RunJournal and the progress.py stop sub-command | 🐍 implementer | [K03](#k03) | [K14](#k14), [K10](#k10), [K13](#k13) |
| 2 | [K12](#k12) Implement the stopped open ticket and the numbered pull request line in the Milestone section | 🐍 implementer | [K06](#k06) | [K13](#k13) |
| 3 | [K08](#k08) Implement AgentState: the state rules and the deadlock cycles | 🐍 implementer | [K02](#k02), [K07](#k07) | [K10](#k10) |
| 3 | [K14](#k14) The progress-stop skill for the hand stop (TKT-34) | 📝 doc-writer | [K09](#k09) | [K13](#k13) |
| 4 | [K10](#k10) Implement the states in RunReader, RunAgent and LiveRun | 🐍 implementer | [K04](#k04), [K07](#k07), [K08](#k08), [K09](#k09) | [K11](#k11) |
| 5 | [K11](#k11) Implement the states in the Live runs section and ProgressBars.plan_file_owners | 🐍 implementer | [K05](#k05), [K10](#k10) | [K13](#k13) |
| 6 | [K13](#k13) Document the agent and run states in the progress report page | 📝 doc-writer | [K09](#k09), [K11](#k11), [K12](#k12), [K14](#k14) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: agent activity from a transcript and turn limits from the agent definitions"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the state rules of an agent (failed, capped, blocked, stopped, working within a call's timeout, silent) and deadlock cycles"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: a hand stop recorded in the run's journal and the progress.py stop command"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: RunReader builds each agent and run state from journals of each state, with an injected clock"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: the Live runs section shows a long call live, a hand stop, a failed agent, capped, silent and deadlocked agents, and is unchanged otherwise"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: the Milestone shows an open ticket with no live run as stopped and a pull request line only with a number"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K07["K07 · 🐍 implementer<br/>Implement AgentActivity, TranscriptReader.agent_activity and TurnLimits"]:::implementer
    K09["K09 · 🐍 implementer<br/>Implement RunJournal and the progress.py stop sub-command"]:::implementer
    K12["K12 · 🐍 implementer<br/>Implement the stopped open ticket and the numbered pull request line in the Milestone section"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Implement AgentState: the state rules and the deadlock cycles"]:::implementer
    K14["K14 · 📝 doc-writer<br/>The progress-stop skill for the hand stop (TKT-34)"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Implement the states in RunReader, RunAgent and LiveRun"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Implement the states in the Live runs section and ProgressBars.plan_file_owners"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K13["K13 · 📝 doc-writer<br/>Document the agent and run states in the progress report page"]:::doc_writer
  end
  K01 --> K07
  K03 --> K09
  K06 --> K12
  K02 --> K08
  K07 --> K08
  K09 --> K14
  K04 --> K10
  K07 --> K10
  K08 --> K10
  K09 --> K10
  K05 --> K11
  K10 --> K11
  K09 --> K13
  K11 --> K13
  K12 --> K13
  K14 --> K13
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: agent activity from a transcript and turn limits from the agent definitions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/harness/progress/transcripts/test_agent_activity.py`
- `tests/harness/progress/live/test_turn_limits.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/harness/progress/transcripts/test_agent_activity.py tests/harness/progress/live/test_turn_limits.py` fails only on the import of the not-yet-written `agent_activity`/`turn_limits` modules or the missing `agent_activity` method, and `uv run ruff check tests/harness/progress` passes.

**Brief:**

Write the tests, before the code, of the evidence the progress report reads from an agent's own files: its rows, its turns, its pending tool call, its type, and the turn limit of its type.

Specifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) criteria 1, 3, 7 and 8. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md): turns are counted against the limit. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md): bootstrap harness only.

Files:
- tests/harness/progress/transcripts/test_agent_activity.py, one class TestAgentActivity, on TranscriptReader().agent_activity(run, agent_id). This is a new folder, with no __init__.py.
- tests/harness/progress/live/test_turn_limits.py, one class TestTurnLimits.

Build each run folder in tmp_path: agent-&lt;id>.jsonl rows and an optional agent-&lt;id>.meta.json.
- A row is {"timestamp": "&lt;ISO local time>", "message": {"id": ..., "model": ..., "usage": {...}, "content": [...]}}.
- A tool_use block is {"type": "tool_use", "id": "toolu_1", "name": "Bash", "input": {"command": "x", "timeout": 1800000}}.
- A tool_result block is {"type": "tool_result", "tool_use_id": "toolu_1"}.

Cases for TestAgentActivity:
- No transcript and no meta: agent_type "", every moment None, turns 0, pending_tool "".
- first_row_at and last_row_at are the earliest and latest stamps.
- Two rows with one message id are one turn, and three ids are three turns.
- A tool_use with no later tool_result is pending, with its name, the stamp of its row and a timeout of 1800.0.
- A tool_use answered by a later tool_result is not pending.
- A missing timeout, or a bool timeout, gives pending_timeout_s None.
- The last unanswered tool_use wins.
- agentType of the meta file gives agent_type.
- Malformed rows (a content that is not a list, a line that is not JSON) raise nothing.

Cases for TestTurnLimits:
- A tmp agents folder with implementer.md whose front matter holds "maxTurns: 80" gives 80.
- A missing file gives None.
- A front matter without maxTurns gives None.
- An empty type gives None.
- A maxTurns line below the front matter is ignored.
- TurnLimits().limit_of("planner") is 40, read from the repository's own .claude/agents/planner.md, which proves AGENTS_FOLDER.

Rules: AGENT.md "Tests" (one Test&lt;Subject> class per file, sentence names, pytest.mark.parametrize, no mocks, no __init__.py). Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`: the only allowed collection error is the import of the pinned modules not written yet (TKT-4, docs/harness/rules/tkt-4.md).

Interface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only, data holders are NamedTuple or @dataclass(frozen=True).

1. bootstrap_harness.reports.progress.models.transcripts.agent_activity (file .claude/scripts/bootstrap_harness/reports/progress/models/transcripts/agent_activity.py)
class AgentActivity(NamedTuple):  # what an agent's transcript and meta file tell of its activity
    agent_type: str                     # "agentType" of agent-&lt;id>.meta.json, "" when the file or the key is missing
    first_row_at: Optional[float]       # seconds since the epoch of its earliest timestamped transcript row, None without one
    last_row_at: Optional[float]        # of its latest timestamped row, None without one
    turns: int                          # its API calls, each message id counted once: len(TranscriptReader.api_calls(rows))
    pending_tool: str                   # "name" of its last tool_use block that no later tool_result answers, "" when none
    pending_since: Optional[float]      # timestamp of the row holding that tool_use, None when none
    pending_timeout_s: Optional[float]  # that tool_use's input["timeout"] (milliseconds) / 1000; None when absent, not an int or float, or a bool

2. bootstrap_harness.reports.progress.transcripts.transcript_reader.TranscriptReader (existing class, every existing member unchanged), new public method:
    def agent_activity(self, run: Path, agent_id: str) -> AgentActivity
      - reads &lt;run>/agent-&lt;agent_id>.jsonl (missing file: no rows) and &lt;run>/agent-&lt;agent_id>.meta.json (missing: agent_type "")
      - moments come from stamp_of(row), turns from api_calls(rows)
      - a tool_use block is {"type": "tool_use", "id": str, "name": str, "input": dict} inside row["message"]["content"] when that is a list; a tool_result block is {"type": "tool_result", "tool_use_id": str} in a later row's row["message"]["content"]; a row whose content is not a list holds no block
      - never raises on a malformed row

3. bootstrap_harness.reports.progress.live.turn_limits (file .claude/scripts/bootstrap_harness/reports/progress/live/turn_limits.py)
class TurnLimits:
    AGENTS_FOLDER: ClassVar[Path] = Path(__file__).resolve().parents[5] / "agents"   # .claude/agents
    MAX_TURNS: ClassVar[re.Pattern[str]]   # a front-matter line "maxTurns: &lt;int>"
    def __init__(self, agents: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # self.agents = agents or AGENTS_FOLDER; self.logger as AGENT.md says
    def limit_of(self, agent_type: str) -> Optional[int]
      - the maxTurns of the front matter (between the first two "---" lines) of &lt;agents>/&lt;agent_type>.md
      - None for an empty agent_type, a missing or unreadable file, or no maxTurns line in the front matter; never raises

### <a id="k02"></a>K02: Tests: the state rules of an agent (failed, capped, blocked, stopped, working within a call's timeout, silent) and deadlock cycles

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/harness/progress/live/test_agent_state.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/harness/progress/live/test_agent_state.py` fails only on the import of the not-yet-written `agent_state`/`agent_activity` modules, and `uv run ruff check tests/harness/progress/live/test_agent_state.py` passes.

**Brief:**

Write the tests, before the code, of AgentState. This pure class decides an agent's state from its evidence, the deadline of its pending tool call, whether it is capped, and which blocked tasks deadlock.

Specifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md): every state from its own evidence, criteria 1, 2, 7 and 8. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md): capped at the turn limit. REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md): agents that block each other. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): an agent with no new evidence keeps today's ✅, ⛔, ❌ or 🔄.

File: tests/harness/progress/live/test_agent_state.py, one class TestAgentState. Build AgentActivity values by keyword with a fixed `now` (an injected clock).

Cases, parametrized where they are the same behaviour:
- The precedence of state_of, row by row as the interface lists it: failed beats everything; a done agent is capped, then blocked, then done; an agent not done in an ended run is stopped when hand_stopped, else failed; a live agent is capped, then working within its call's deadline, then silent, then working.
- Silence: SILENT_AFTER_S + 1 seconds since last_row_at is silent, SILENT_AFTER_S - 1 is working. An agent with no row (last_row_at None) is working. A pending call within its deadline keeps a quiet agent working.
- call_deadline: None without a pending call; since + timeout; since + CALL_TIMEOUT_DEFAULT_S without a timeout; capped at since + CALL_TIMEOUT_MAX_S.
- capped: False for a None limit, True at turns == limit.
- deadlocked: a 2-cycle K01&lt;->K02 gives {K01, K02}; a 3-cycle gives the three tasks; a task blocked by a file of a cycle member but outside the cycle is not deadlocked; a one-way block gives an empty set; a task's own file and a file no task owns add no edge.
- The constants have the pinned values.

Rules: AGENT.md "Tests". Prove the file loads with `uv run --all-packages pytest --collect-only -q <file>`: the only allowed error is the import of the pinned modules not written yet (TKT-4, docs/harness/rules/tkt-4.md).

Interface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.

1. bootstrap_harness.reports.progress.models.transcripts.agent_activity (file .claude/scripts/bootstrap_harness/reports/progress/models/transcripts/agent_activity.py)
class AgentActivity(NamedTuple):
    agent_type: str                     # "agentType" of agent-&lt;id>.meta.json, "" when missing
    first_row_at: Optional[float]       # earliest timestamped transcript row, seconds since the epoch, None without one
    last_row_at: Optional[float]        # latest timestamped row, None without one
    turns: int                          # API calls, each message id counted once
    pending_tool: str                   # name of the last unanswered tool_use, "" when none
    pending_since: Optional[float]      # timestamp of the row holding it, None when none
    pending_timeout_s: Optional[float]  # its input timeout in seconds, None when not given

2. bootstrap_harness.reports.progress.live.agent_state (file .claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py)
class AgentState:
    DONE: ClassVar[str] = "✅"
    WORKING: ClassVar[str] = "🔄"
    BLOCKED: ClassVar[str] = "⛔"
    FAILED: ClassVar[str] = "❌"
    STOPPED: ClassVar[str] = "⏹️"
    CAPPED: ClassVar[str] = "🧢"
    SILENT: ClassVar[str] = "🔇"
    DEADLOCKED: ClassVar[str] = "🪢"
    SILENT_AFTER_S: ClassVar[int] = 20 * 60
    CALL_TIMEOUT_DEFAULT_S: ClassVar[int] = 600
    CALL_TIMEOUT_MAX_S: ClassVar[int] = 60 * 60
    def __init__(self, logger: Optional[Logger] = None) -> None
    def call_deadline(self, activity: AgentActivity) -> Optional[float]
      - None when activity.pending_tool is "" or activity.pending_since is None
      - else pending_since + min(pending_timeout_s if not None else CALL_TIMEOUT_DEFAULT_S, CALL_TIMEOUT_MAX_S)
    def capped(self, activity: AgentActivity, limit: Optional[int]) -> bool
      - limit is not None and activity.turns >= limit
    def state_of(self, done: bool, failed: bool, blocked: bool, run_ended: bool, hand_stopped: bool, activity: AgentActivity, limit: Optional[int], now: float) -> str
      - the first rule that holds wins:
        1. failed -> FAILED
        2. done and capped(activity, limit) -> CAPPED
        3. done and blocked -> BLOCKED
        4. done -> DONE
        5. run_ended and hand_stopped -> STOPPED
        6. run_ended -> FAILED
        7. capped(activity, limit) -> CAPPED
        8. call_deadline(activity) is not None and now &lt;= call_deadline(activity) -> WORKING
        9. activity.last_row_at is not None and now - activity.last_row_at > SILENT_AFTER_S -> SILENT
        10. otherwise WORKING
    def deadlocked(self, blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str]
      - blocked maps a task ID ("K01") to the files it is blocked by; owners maps a file to the task ID owning it in PLAN.md
      - an edge task -> owners[file] for each blocking file whose owner is known and is not the task itself
      - returns the tasks that lie on a cycle of these edges (a task only pointing into a cycle is not returned); empty set when there is no cycle
      - never raises

### <a id="k03"></a>K03: Tests: a hand stop recorded in the run's journal and the progress.py stop command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/harness/progress/records/test_run_journal.py`
- `tests/harness/progress/test_progress_stop.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/harness/progress/records/test_run_journal.py tests/harness/progress/test_progress_stop.py` fails only on the import of the not-yet-written `run_journal` module, and `uv run ruff check tests/harness/progress` passes.

**Brief:**

Write the tests, before the code, of the hand stop. The person records that a run was stopped by hand, the run's journal holds the stop, and the command can run twice and does nothing the second time (TKT-23, docs/harness/rules/tkt-23.md).

Specifications: REQ-T06-13 criterion 5 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md). Its `hscaffold ticket status --stopped` is a Proposed engine command: the bootstrap harness records the stop with `progress.py stop` (assumption). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).

Files:
- tests/harness/progress/records/test_run_journal.py, class TestRunJournal, on RunJournal against a tmp run folder holding a journal.jsonl.
  - record_stop appends exactly one JSON line with type "stopped-by-hand", "at" in YYYY-MM-DDTHH:MM:SS local time of the given `at`, and the reason. The default reason is DEFAULT_REASON.
  - It returns True the first time. A second call returns False and leaves the file byte for byte the same.
  - stopped_by_hand is False before and True after.
  - The lines already in the journal are kept.
- tests/harness/progress/test_progress_stop.py, class TestProgressStop. Run .claude/scripts/reports/progress.py as a child process, as tests/harness/progress/test_progress.py does: same environment, CLAUDE_CONFIG_DIR, and a run laid out by tests.harness.progress.report.helpers.a_repository and a_ticket_run.
  - `stop` without --run exits 2 with STOP_USAGE on stderr.
  - `stop --run wf_unknown` exits 1 and prints the ⚠️ line.
  - `stop --run <RUN_ID> --reason "person stopped it"` exits 0 and prints "recorded the stop of run &lt;RUN_ID>". The run's journal.jsonl then ends with the stopped-by-hand event and its reason.
  - The same command again exits 0, prints "already recorded" and adds nothing.

Do not test the report's rendering of the stop here: another task does.

Rules: AGENT.md "Tests". Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`: the only allowed error is the import of the pinned run_journal module not written yet (TKT-4).

Interface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.

1. bootstrap_harness.reports.progress.live.run_journal (file .claude/scripts/bootstrap_harness/reports/progress/live/run_journal.py)
class RunJournal:
    HAND_STOP_TYPE: ClassVar[str] = "stopped-by-hand"
    DEFAULT_REASON: ClassVar[str] = "stopped by the person"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def stopped_by_hand(self, run: Path) -> bool
      - True when &lt;run>/journal.jsonl holds a JSON line whose "type" is HAND_STOP_TYPE; False otherwise, a missing journal included
    def record_stop(self, run: Path, reason: str = "", at: Optional[float] = None) -> bool
      - when stopped_by_hand(run): writes nothing and returns False (TKT-23)
      - else appends one line json.dumps({"type": HAND_STOP_TYPE, "at": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(at if at is not None else time.time())), "reason": reason or DEFAULT_REASON}) + "\n" to &lt;run>/journal.jsonl (encoding="utf-8", append mode), logs it at INFO and returns True

2. bootstrap_harness.reports.progress.commands.progress_command.ProgressCommand (existing; every existing sub-command unchanged; the command file .claude/scripts/reports/progress.py unchanged)
    STOP_USAGE: ClassVar[str] = "usage: progress.py stop --run &lt;run id> [--reason &lt;text>]"
    handle(["stop", "--run", &lt;run id>, optionally "--reason", &lt;text>]) -> int:
      - no value after --run: prints STOP_USAGE to stderr, returns 2
      - self.paths.find_run(run_id) is None: prints "⚠️ No workflow run &lt;run id> found for this project." to stdout, returns 1
      - else RunJournal(self.logger).record_stop(run, reason); prints "recorded the stop of run &lt;run id>" when it returned True, "already recorded" when False; returns 0
    USAGE gains the line "python3 .claude/scripts/reports/progress.py stop --run &lt;run id> [--reason &lt;text>]" with one paragraph on it, and its Legend gains: ⏹️ stopped by hand · 🧢 capped at its turn limit · 🔇 silent · 🪢 deadlocked.

### <a id="k04"></a>K04: Tests: RunReader builds each agent and run state from journals of each state, with an injected clock

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/harness/progress/live/helpers.py`
- `tests/harness/progress/live/test_run_reader.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/harness/progress/live/helpers.py tests/harness/progress/live/test_run_reader.py` fails only on imports of the not-yet-written pinned modules (agent_state, turn_limits, run_journal, agent_activity), and `uv run ruff check tests/harness/progress/live` passes.

**Brief:**

Write the shared fixtures of a run in each state, and the tests of RunReader.read on them, before the code.

Specifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md): its tests are a report built from journals of each state, with an injected clock and a stand-in runner. Criteria 1, 2, 3, 5, 7, 8 and 9. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md). REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md). REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Files:
- tests/harness/progress/live/helpers.py: the helpers of the interface, exactly as pinned. They are reused by tests/harness/progress/report/sections/test_runs_section_states.py, written in the same wave on these exact signatures. Build on tests.harness.progress.report.helpers (a_ticket_run's layout, RUN_ID, started, returned, TICKET), which you read but do not change.
- tests/harness/progress/live/test_run_reader.py, one class TestRunReader. Use RunReader(limits=TurnLimits(agent_limits(tmp_path, {...})), clock=lambda: now), with now = time.time() taken at the start of the test, and every stamp relative to it. No sessions folder exists, so the session check answers unknown and the run lives.

Cases:
- Long tool call: an agent whose last row holds a Bash tool_use with a 30-minute timeout, started 25 minutes ago, is 🔄. Its result holds "⏳ Bash call running for". The run has not ended and waiting_until equals the call's deadline.
- Silent: a working agent whose last row is 21 minutes old, with no pending call, is 🔇 with "🔇 silent for". At 19 minutes it is 🔄.
- Agent failure: a journal event {"type": "error", "key": "a1", "error": "API overloaded"} after a1 started marks a1 ❌ with "❌ failed: API overloaded". The run's ended is "" and failed is False, and another working agent stays 🔄.
- Working time: an agent with rows at now-600 and now-60 has duration_s 600.0. A returned agent keeps first-to-last.
- Hand stop: a {"type": "stopped-by-hand", ...} event gives ended "stopped-by-hand", stopped True and failed False. The agents still working show ⏹️ with "⏹️ stopped by hand".
- Capped: an agent of type implementer with a limit of 3 and three distinct message ids is 🧢 with "🧢 capped at 3/3 turns", turns 3 and turn_limit 3. Two turns is not capped.
- Task and blocked files: the label "T9.01 K01 implementer" returning blocked_by tests/test_a.py gives task "K01" and blocked_files ("tests/test_a.py",).
- Unchanged (D47): gate_done_verify_running() on today's fixture gives states ["✅", "🔄"], the gate runner's result "status: done", stopped False and waiting_until None.

Rules: AGENT.md "Tests" (helpers.py holds the shared functions, imported by full path, with no mocks). Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`: the only allowed error is the import of the pinned modules not written yet (TKT-4).

Interface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only; data holders @dataclass(frozen=True) or NamedTuple.

1. bootstrap_harness.reports.progress.models.transcripts.agent_activity.AgentActivity(NamedTuple): agent_type: str; first_row_at: Optional[float]; last_row_at: Optional[float]; turns: int (API calls, each message id once); pending_tool: str ("" when none); pending_since: Optional[float]; pending_timeout_s: Optional[float]. TranscriptReader.agent_activity(self, run: Path, agent_id: str) -> AgentActivity reads agent-&lt;id>.jsonl and agent-&lt;id>.meta.json ("agentType").

2. bootstrap_harness.reports.progress.live.turn_limits.TurnLimits(agents: Optional[Path] = None, logger: Optional[Logger] = None); limit_of(self, agent_type: str) -> Optional[int]: the front-matter maxTurns of &lt;agents>/&lt;agent_type>.md, None when unknown.

3. bootstrap_harness.reports.progress.live.agent_state.AgentState(logger: Optional[Logger] = None) with DONE "✅", WORKING "🔄", BLOCKED "⛔", FAILED "❌", STOPPED "⏹️", CAPPED "🧢", SILENT "🔇", DEADLOCKED "🪢", SILENT_AFTER_S = 1200, CALL_TIMEOUT_DEFAULT_S = 600, CALL_TIMEOUT_MAX_S = 3600; call_deadline(activity) -> Optional[float]; capped(activity, limit) -> bool; state_of(done: bool, failed: bool, blocked: bool, run_ended: bool, hand_stopped: bool, activity: AgentActivity, limit: Optional[int], now: float) -> str; deadlocked(blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str].

4. bootstrap_harness.reports.progress.live.run_journal.RunJournal.HAND_STOP_TYPE: ClassVar[str] = "stopped-by-hand".

5. bootstrap_harness.reports.progress.models.report.run_agent.RunAgent (@dataclass(frozen=True)): the existing fields state, label, phase, model, duration_s, tokens, result unchanged and in that order, then new fields with defaults: task: str = "" (the K&lt;nn> of its label); blocked_files: Tuple[str, ...] = () (the "file" of each dict item of its result's blocked_by); turns: int = 0; turn_limit: Optional[int] = None.

6. bootstrap_harness.reports.progress.models.report.live_run.LiveRun (@dataclass(frozen=True)): the existing fields unchanged and in order, then stopped: bool = False (ended by a hand stop) and waiting_until: Optional[float] = None (the latest call deadline of its agents still working while it has not ended). The tokens property is unchanged.

7. bootstrap_harness.reports.progress.live.run_reader.RunReader (existing; RUNNING_TYPES, QUIET_END_S, FAILED_WORDS, SESSION_EXITED, TICKET_ID, BLOCKED_WIDTH, started_at, last_change unchanged)
    TASK_ID: ClassVar[re.Pattern[str]] = re.compile(r"\bK\d{2}\b")
    def __init__(self, paths: Optional[ProgressPaths] = None, reader: Optional[TranscriptReader] = None, formatter: Optional[ProgressFormat] = None, sessions: Optional[SessionProcesses] = None, states: Optional[AgentState] = None, limits: Optional[TurnLimits] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None
      public attributes: paths, reader, formatter, sessions, states (AgentState), limits (TurnLimits), clock (default time.time), logger
    def now(self) -> float   # returns self.clock()
    def read(self, run: Path) -> LiveRun   # every time.time() of today's read becomes self.now()
      Journal: "launched", "started" and "result" as today. An event of type RunJournal.HAND_STOP_TYPE ends the run: ended "stopped-by-hand", stopped True. Any other event whose "key" is a started agent's key marks that agent failed (detail = str(event.get("error") or event.get("result") or event["type"])[:BLOCKED_WIDTH]) and does not end the run. Any other event ends the run as today. A failed agent counts as returned for the QUIET_END_S completion. SESSION_EXITED is as today.
      Per agent: stats = reader.agent_stats(...) (model, tokens as today); activity = reader.agent_activity(...); limit = limits.limit_of(activity.agent_type); blocked reasons as today for a returned agent; state = states.state_of(done, failed, bool(reasons), bool(ended), stopped, activity, limit, now).
      duration_s: now - activity.first_row_at for a WORKING or SILENT agent with a first row, else stats.duration as today.
      result: these parts joined by " · ", in this order, each only when it applies: "❌ failed: &lt;detail>" (failed agent); "🧢 capped at &lt;turns>/&lt;limit> turns" (CAPPED); "⏹️ stopped by hand" (STOPPED); "⏳ &lt;pending_tool> call running for &lt;formatter.short(now - pending_since)>, timeout &lt;formatter.short(deadline - pending_since)>" (WORKING with a deadline not passed); "🔇 silent for &lt;formatter.short(now - last_row_at)>" (SILENT); then today's "⛔ blocked by ..." reasons and summary of a returned agent. An agent with none of the new evidence keeps today's text exactly.
      LiveRun: failed = bool(ended) and not stopped and any FAILED_WORDS word in ended; stopped; waiting_until = max(states.call_deadline(activity)) over agents not returned and not failed when the run has not ended, else None; the rest as today.

8. tests/harness/progress/live/helpers.py (module tests.harness.progress.live.helpers), functions:
    def stamp(at: float) -> str   # datetime.fromtimestamp(at).isoformat(timespec="seconds")
    def a_row(at: float, ident: str, content: Optional[List[JsonTypes.Object]] = None) -> JsonTypes.Object   # {"timestamp": stamp(at), "message": {"id": ident, "model": "claude-sonnet-5", "usage": {"input_tokens": 1000, "output_tokens": 1000}, "content": content or []}}
    def a_tool_use(ident: str, name: str, timeout_ms: Optional[int] = None) -> JsonTypes.Object
    def a_tool_result(ident: str) -> JsonTypes.Object
    def agent_limits(base: Path, limits: Dict[str, int]) -> Path   # writes &lt;base>/agents/&lt;type>.md with front matter "maxTurns: &lt;n>", returns &lt;base>/agents
    def a_state_run(config: Path, main: Path, events: List[JsonTypes.Object], transcripts: Dict[str, List[JsonTypes.Object]], agent_types: Optional[Dict[str, str]] = None, age_s: float = 0) -> Path   # the run of tests.harness.progress.report.helpers.a_ticket_run (same RUN_ID, session and workflow script) with these journal events, then agent-&lt;id>.jsonl per key of transcripts and agent-&lt;id>.meta.json {"model": "claude-sonnet-5", "agentType": agent_types.get(id, "")}; every file's mtime set to time.time() - age_s; returns the run folder

### <a id="k05"></a>K05: Tests: the Live runs section shows a long call live, a hand stop, a failed agent, capped, silent and deadlocked agents, and is unchanged otherwise

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/harness/progress/report/sections/test_runs_section_states.py`
- `tests/harness/progress/report/test_progress_bars.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/harness/progress/report/sections/test_runs_section_states.py tests/harness/progress/report/test_progress_bars.py` collects or fails only on imports of the not-yet-written pinned modules and of tests.harness.progress.live.helpers (written in the same wave), the existing tests of test_progress_bars.py are unchanged, and `uv run ruff check tests/harness/progress/report` passes.

**Brief:**

Write the tests, before the code, of the 👥 Live runs section on runs of each state, and of ProgressBars.plan_file_owners.

Specifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) criteria 1, 2, 5, 7, 8 and 9. REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md): agents that block each other. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md). REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Files:
- tests/harness/progress/report/sections/test_runs_section_states.py: a new folder with no __init__.py, one class TestRunsSectionStates.
  - Use tests.harness.progress.live.helpers, which another task of this same wave writes. Import it by its full path and call only these pinned signatures, never anything else of that module:
    - stamp(at: float) -> str: datetime.fromtimestamp(at).isoformat(timespec="seconds")
    - a_row(at: float, ident: str, content: Optional[List[JsonTypes.Object]] = None) -> JsonTypes.Object: {"timestamp": stamp(at), "message": {"id": ident, "model": "claude-sonnet-5", "usage": {"input_tokens": 1000, "output_tokens": 1000}, "content": content or []}}
    - a_tool_use(ident: str, name: str, timeout_ms: Optional[int] = None) -> JsonTypes.Object
    - a_tool_result(ident: str) -> JsonTypes.Object
    - agent_limits(base: Path, limits: Dict[str, int]) -> Path: writes &lt;base>/agents/&lt;type>.md with front matter "maxTurns: &lt;n>" and returns &lt;base>/agents
    - a_state_run(config: Path, main: Path, events: List[JsonTypes.Object], transcripts: Dict[str, List[JsonTypes.Object]], agent_types: Optional[Dict[str, str]] = None, age_s: float = 0) -> Path: the run of tests.harness.progress.report.helpers.a_ticket_run (same RUN_ID, session and workflow script) with these journal events, then agent-&lt;id>.jsonl per key of transcripts and agent-&lt;id>.meta.json {"model": "claude-sonnet-5", "agentType": agent_types.get(id, "")}, every file's mtime set to time.time() - age_s. It returns the run folder.
  - Use tests.harness.progress.report.helpers (a_repository, running_ticket, started, returned, TICKET) and tests.harness.tickets.helpers as the existing tests/harness/progress/report/test_runs_section.py does.
  - Text = "\n".join(section.lines(main, section.live_runs(main, None))) with section = RunsSection(runs=RunReader(limits=TurnLimits(...), clock=lambda: now)).
- tests/harness/progress/report/test_progress_bars.py: add one test to the existing TestProgressBars, and change none of its tests. A PLAN.md whose json block has K01 with files [src/a.py] and K02 with files [src/b.py, src/a.py] gives {"src/a.py": "K01", "src/b.py": "K02"}. A missing plan gives {}.

Cases of TestRunsSectionStates:
- Long call: a run whose files are 30 minutes old (age_s=1800), with an agent whose Bash tool_use started 30 minutes ago with a 45-minute timeout, is listed with "### ⏳". The same run without the pending call gives "no workflow run is live".
- Hand stop: a run whose journal ends with a stopped-by-hand event is listed with "### ⏹️" and "ended: stopped-by-hand", its working agent row starts "| ⏹️ |", and the count line holds "· ⏹️ 1 stopped".
- Agent failure: an error event keyed to one agent gives the heading "### ⏳" (never ❌), the row "| ❌ |" and "· ❌ 1 failed".
- Deadlock: a ticket with an approved PLAN.md where K01 owns src/a.py and K02 owns src/b.py. K01 returned blocked_by src/b.py and K02 returned blocked_by src/a.py. The result is the rows "| 🪢 | T9.01 K01" and "| 🪢 | T9.01 K02", "🪢 deadlocked with K02", "· 🪢 2 deadlocked" and "⛔ 0 blocked". A one-way block stays "| ⛔ |" with no 🪢.
- Capped and silent agents add "· 🧢 1 capped" and "· 🔇 1 silent".
- Unchanged (D47): a run with one returned and one working agent and none of the new evidence has exactly the line "- 👥 Agents: ✅ 1 done · 🔄 1 working · ⛔ 0 blocked" and no 🪢, 🧢, 🔇 or ⏹️.

Rules: AGENT.md "Tests". Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`: the only allowed errors are the imports of the pinned modules not written yet and of tests.harness.progress.live.helpers, written in this same wave (TKT-4).

Interface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.

Used, from the run reader: RunReader(paths=None, reader=None, formatter=None, sessions=None, states: Optional[AgentState] = None, limits: Optional[TurnLimits] = None, clock: Optional[Callable[[], float]] = None, logger=None) with public attributes states (AgentState) and limits, now() -> float, read(run) -> LiveRun. RunAgent gains task: str = "", blocked_files: Tuple[str, ...] = (), turns: int = 0, turn_limit: Optional[int] = None. LiveRun gains stopped: bool = False, waiting_until: Optional[float] = None. AgentState: DONE "✅", WORKING "🔄", BLOCKED "⛔", FAILED "❌", STOPPED "⏹️", CAPPED "🧢", SILENT "🔇", DEADLOCKED "🪢", CALL_TIMEOUT_MAX_S = 3600, deadlocked(blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str]. TurnLimits(agents: Optional[Path] = None, logger=None).

1. bootstrap_harness.reports.progress.report.progress_bars.ProgressBars (existing, every member unchanged), new public method:
    def plan_file_owners(self, plan: Path) -> Dict[str, str]
      - maps each path of each task's "files" in the json block of PLAN.md (the block plan_task_ids reads) to that task's "id"; the first task listing a file wins
      - {} when the plan is missing or its block does not parse; never raises

2. bootstrap_harness.reports.progress.report.sections.runs_section.RunsSection (existing; constructor, RECENT_END_S, TABLE_HEAD and the public signatures live_runs(self, main: Path, target: Optional[Path]) -> List[LiveRun] and lines(self, main: Path, runs: List[LiveRun]) -> List[str] unchanged)
    - the current time is self.runs.now(), never time.time()
    - live_runs: a journal folder is skipped unread only when now - self.runs.last_change(folder) > max(self.workflows.RUN_STALLED_S, AgentState.CALL_TIMEOUT_MAX_S)
    - a run that has not ended is listed when now - run.last_change &lt;= self.workflows.RUN_STALLED_S, or when run.waiting_until is not None and now &lt;= run.waiting_until; an ended run is listed as today (not failed and changed within RECENT_END_S), so a hand-stopped run (not failed) is listed for RECENT_END_S after its stop
    - heading icon: "⏹️" when run.stopped, else today's ("❌"/"🏁" when ended, "⏳" live); the rest of the heading as today, " · ended: &lt;run.ended>" included
    - deadlock: when the run names one ticket, owners = self.bars.plan_file_owners(&lt;ledger folder of the ticket>/PLAN.md); blocked = {agent.task: agent.blocked_files for each agent whose state is AgentState.BLOCKED and whose task is not ""}; dead = self.runs.states.deadlocked(blocked, owners); each agent whose task is in dead is shown with state "🪢" and its result prefixed "🪢 deadlocked with &lt;the other tasks of dead, sorted, joined by ', '> · "
    - the count line: "- 👥 Agents: ✅ {done} done · 🔄 {working} working · ⛔ {blocked} blocked" (counted after the deadlock pass), then, in this order and only when the count is above 0: " · ❌ {n} failed", " · ⏹️ {n} stopped", " · 🧢 {n} capped", " · 🔇 {n} silent", " · 🪢 {n} deadlocked"
    - the agent table rows and the tokens-by-model line as today

### <a id="k06"></a>K06: Tests: the Milestone shows an open ticket with no live run as stopped and a pull request line only with a number

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/harness/progress/report/sections/test_milestone_section.py`
- `tests/harness/progress/report/sections/fixed_pull_request.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/harness/progress/report/sections/test_milestone_section.py` collects without error, its stopped and `#null` tests fail on today's code, and `uv run ruff check tests/harness/progress/report/sections` passes.

**Brief:**

Write the tests, before the code, of two milestone rules of the progress report. An open (running) ticket whose run is not live shows ⏹️ stopped. The pull request line of a ticket in review shows only when it carries a pull request number.

Specifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) criteria 4, 6 and 9. REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

File: tests/harness/progress/report/sections/test_milestone_section.py, one class TestMilestoneSection. The folder is new and has no __init__.py. Another task of this wave adds a second file to it.

Cases:
- Stopped: with tests.harness.progress.report.helpers a_repository and running_ticket (the ticket open, state.json written) and no run, the milestone lines of the phase PHASE (tests.harness.tickets.helpers) hold "- ⏹️ T9.01" and "stopped: open, but no run of it is live".
- Live: with a live a_ticket_run(..., gate_done_verify_running()) the line is "- 🔄 T9.01" with "running", as today.
- Pull request line: a GroupFacts built by hand with one GroupRow in state "review" (read tickets/group/models/group_row.py and reports/progress/models/report/group_facts.py for their fields), and a MilestoneSection given a stand-in GroupReport subclass whose pull_request_line returns a fixed text. Hand-written stand-ins, no unittest.mock.
  - " · #null ✅0 ❌0 ⏳0 ⏭️0" (gh's answer for a branch with no pull request) leaves no "#null" and no "✅0" in the line.
  - "" adds nothing.
  - " · #12 ✅3 ❌0 ⏳1 ⏭️0" is kept whole.

Rules: AGENT.md "Tests". Prove the file loads with `uv run --all-packages pytest --collect-only -q <file>` (TKT-4). The module exists already, so it must collect cleanly.

Interface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.

bootstrap_harness.reports.progress.report.sections.milestone_section.MilestoneSection (existing; constructor MilestoneSection(groups: Optional[TicketGroups] = None, group_report: Optional[GroupReport] = None, bars: Optional[ProgressBars] = None, logger: Optional[Logger] = None) and the public signatures facts(main, refs) -> GroupFacts, usage_line() -> str, milestone_lines(self, main: Path, facts: GroupFacts) -> List[str], waiting_lines(self, main: Path, facts: GroupFacts) -> List[str] unchanged)
    STOPPED_ICON: ClassVar[str] = "⏹️"
    STOPPED_LABEL: ClassVar[str] = "stopped: open, but no run of it is live"
    PULL_REQUEST_NUMBER: ClassVar[re.Pattern[str]] = re.compile(r"^ · #\d+ ")
    - milestone_lines reads once live = self.groups.workflows.live_tickets(main, "ticket-run") (LiveWorkflows of bootstrap_harness.tickets.start.live_workflows, unchanged). A row of state "running" whose ticket is not in live is written "- ⏹️ &lt;ticket>  &lt;title> · stopped: open, but no run of it is live" followed by the rest of today's line (🧩 tasks, 📄 files, ⛓️, ▶️, 🗂️). A "running" row whose ticket is live, and every other state, are unchanged. waiting_lines is unchanged.
    - a row of state "review": the text of self.group_report.pull_request_line(main, row.ticket) is appended only when PULL_REQUEST_NUMBER matches it; "" and " · #null ..." add nothing.
    - bootstrap_harness.tickets.group.group_report.GroupReport is unchanged.

### <a id="k07"></a>K07: Implement AgentActivity, TranscriptReader.agent_activity and TurnLimits

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K08](#k08), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/reports/progress/models/transcripts/agent_activity.py`
- `.claude/scripts/bootstrap_harness/reports/progress/transcripts/transcript_reader.py`
- `.claude/scripts/bootstrap_harness/reports/progress/live/turn_limits.py`

**Done when:** `uv run pytest tests/harness/progress/transcripts tests/harness/progress/live/test_turn_limits.py tests/harness/progress/test_progress_tokens.py -n 2` passes, `uv run ruff check .claude/scripts/bootstrap_harness/reports/progress` and `uv run ruff format --check` on the three files pass, and `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Implement the evidence readers of the agent states: the AgentActivity data holder, TranscriptReader.agent_activity (rows, turns, the pending tool call, the agent's type) and TurnLimits (the maxTurns of .claude/agents/&lt;type>.md).

Specifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md): each state from its own evidence. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md): turns against the limit. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): change no existing method of TranscriptReader.

Rules:
- AGENT.md "Harness code" and TKT-33 (docs/harness/rules/tkt-33.md): standard library only, NamedTuple data holder, no module docstring, a Google docstring on every class and method with Attributes listing constants, the two banners with async after sync, the logger as last argument stored by the class, `Optional`/`List` from typing and never `|`, never Any or object (use JsonTypes of bootstrap_harness.models.json_types), British English.
- TranscriptReader is silent by design (its Notes), so agent_activity follows its per-row helpers' "Runs for every event" note, or logs one DEBUG line like agent_stats.
- The tests are tests/harness/progress/transcripts/test_agent_activity.py and tests/harness/progress/live/test_turn_limits.py, written by K01. If a test contradicts the pinned interface, report it in blocked_by and do not change the test (TKT-19).

Interface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only, data holders are NamedTuple or @dataclass(frozen=True).

1. bootstrap_harness.reports.progress.models.transcripts.agent_activity (file .claude/scripts/bootstrap_harness/reports/progress/models/transcripts/agent_activity.py)
class AgentActivity(NamedTuple):  # what an agent's transcript and meta file tell of its activity
    agent_type: str                     # "agentType" of agent-&lt;id>.meta.json, "" when the file or the key is missing
    first_row_at: Optional[float]       # seconds since the epoch of its earliest timestamped transcript row, None without one
    last_row_at: Optional[float]        # of its latest timestamped row, None without one
    turns: int                          # its API calls, each message id counted once: len(TranscriptReader.api_calls(rows))
    pending_tool: str                   # "name" of its last tool_use block that no later tool_result answers, "" when none
    pending_since: Optional[float]      # timestamp of the row holding that tool_use, None when none
    pending_timeout_s: Optional[float]  # that tool_use's input["timeout"] (milliseconds) / 1000; None when absent, not an int or float, or a bool

2. bootstrap_harness.reports.progress.transcripts.transcript_reader.TranscriptReader (existing class, every existing member unchanged), new public method:
    def agent_activity(self, run: Path, agent_id: str) -> AgentActivity
      - reads &lt;run>/agent-&lt;agent_id>.jsonl (missing file: no rows) and &lt;run>/agent-&lt;agent_id>.meta.json (missing: agent_type "")
      - moments come from stamp_of(row), turns from api_calls(rows)
      - a tool_use block is {"type": "tool_use", "id": str, "name": str, "input": dict} inside row["message"]["content"] when that is a list; a tool_result block is {"type": "tool_result", "tool_use_id": str} in a later row's row["message"]["content"]; a row whose content is not a list holds no block
      - never raises on a malformed row

3. bootstrap_harness.reports.progress.live.turn_limits (file .claude/scripts/bootstrap_harness/reports/progress/live/turn_limits.py)
class TurnLimits:
    AGENTS_FOLDER: ClassVar[Path] = Path(__file__).resolve().parents[5] / "agents"   # .claude/agents
    MAX_TURNS: ClassVar[re.Pattern[str]]   # a front-matter line "maxTurns: &lt;int>"
    def __init__(self, agents: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # self.agents = agents or AGENTS_FOLDER; self.logger as AGENT.md says
    def limit_of(self, agent_type: str) -> Optional[int]
      - the maxTurns of the front matter (between the first two "---" lines) of &lt;agents>/&lt;agent_type>.md
      - None for an empty agent_type, a missing or unreadable file, or no maxTurns line in the front matter; never raises

### <a id="k09"></a>K09: Implement RunJournal and the progress.py stop sub-command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K14](#k14), [K10](#k10), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/reports/progress/live/run_journal.py`
- `.claude/scripts/bootstrap_harness/reports/progress/commands/progress_command.py`

**Done when:** `uv run pytest tests/harness/progress/records tests/harness/progress/test_progress_stop.py tests/harness/progress/test_progress.py -n 2` passes, `uv run ruff check` and `uv run ruff format --check` on the two files pass, and `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Implement the hand stop. RunJournal appends a `stopped-by-hand` event to a run's journal.jsonl once, and `progress.py stop --run <run id> [--reason <text>]` lets the person record it. The command can run twice and does nothing the second time (TKT-23, docs/harness/rules/tkt-23.md).

Specifications: REQ-T06-13 criterion 5 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md). Its Proposed `hscaffold ticket status --stopped` is the engine's, and the bootstrap harness records the stop with this sub-command. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): every existing sub-command, exit code and printed text stays as it is.

In ProgressCommand:
- Route "stop" in handle.
- Add STOP_USAGE.
- Add the stop paragraph and the new legend icons to USAGE and to the class docstring's usage Notes.
- Update the handle docstring.

The command file .claude/scripts/reports/progress.py does not change.

Rules: AGENT.md "Harness code" and TKT-33 (docs/harness/rules/tkt-33.md): standard library only, Google docstrings, banners, the logger as last argument, INFO for what was done, a refusal the command prints itself logged at INFO, lazy log arguments, `encoding="utf-8"`, no `|`. The tests are tests/harness/progress/records/test_run_journal.py and tests/harness/progress/test_progress_stop.py (K03). Report any contradiction with the pinned interface in blocked_by (TKT-19).

Interface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.

1. bootstrap_harness.reports.progress.live.run_journal (file .claude/scripts/bootstrap_harness/reports/progress/live/run_journal.py)
class RunJournal:
    HAND_STOP_TYPE: ClassVar[str] = "stopped-by-hand"
    DEFAULT_REASON: ClassVar[str] = "stopped by the person"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def stopped_by_hand(self, run: Path) -> bool
      - True when &lt;run>/journal.jsonl holds a JSON line whose "type" is HAND_STOP_TYPE; False otherwise, a missing journal included
    def record_stop(self, run: Path, reason: str = "", at: Optional[float] = None) -> bool
      - when stopped_by_hand(run): writes nothing and returns False (TKT-23)
      - else appends one line json.dumps({"type": HAND_STOP_TYPE, "at": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(at if at is not None else time.time())), "reason": reason or DEFAULT_REASON}) + "\n" to &lt;run>/journal.jsonl (encoding="utf-8", append mode), logs it at INFO and returns True

2. bootstrap_harness.reports.progress.commands.progress_command.ProgressCommand (existing; every existing sub-command unchanged; the command file .claude/scripts/reports/progress.py unchanged)
    STOP_USAGE: ClassVar[str] = "usage: progress.py stop --run &lt;run id> [--reason &lt;text>]"
    handle(["stop", "--run", &lt;run id>, optionally "--reason", &lt;text>]) -> int:
      - no value after --run: prints STOP_USAGE to stderr, returns 2
      - self.paths.find_run(run_id) is None: prints "⚠️ No workflow run &lt;run id> found for this project." to stdout, returns 1
      - else RunJournal(self.logger).record_stop(run, reason); prints "recorded the stop of run &lt;run id>" when it returned True, "already recorded" when False; returns 0
    USAGE gains the line "python3 .claude/scripts/reports/progress.py stop --run &lt;run id> [--reason &lt;text>]" with one paragraph on it, and its Legend gains: ⏹️ stopped by hand · 🧢 capped at its turn limit · 🔇 silent · 🪢 deadlocked.

### <a id="k12"></a>K12: Implement the stopped open ticket and the numbered pull request line in the Milestone section

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K06](#k06) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/reports/progress/report/sections/milestone_section.py`

**Done when:** `uv run pytest tests/harness/progress/report/sections/test_milestone_section.py tests/harness/progress/report/test_progress_report.py tests/harness/tickets -n 2` passes, `uv run ruff check` and `uv run ruff format --check` on milestone_section.py pass, and `uv run pytest tests/conventions -n 2` passes.

**Brief:**

In MilestoneSection, write an open (running) ticket whose run is not live as ⏹️ stopped. The liveness comes from LiveWorkflows.live_tickets(main, "ticket-run"), read once per milestone_lines. Append the pull request text of a ticket in review only when it carries a pull request number: gh answers "null null" for a branch with no pull request, which today gives "#null". GroupReport (tickets/group) stays unchanged, so that the ticket's code stays in reports/progress. That is an assumption of the plan.

Specifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) criteria 4, 6 and 9 and its measure: no open ticket without a live run shown as live. REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): every other line is unchanged.

Pass the live set to the private _detail. waiting_lines (approved rows) needs no live set: approved tickets are never "running". Update the class docstring's Attributes and Notes.

Rules: AGENT.md "Harness code" and TKT-33 (docs/harness/rules/tkt-33.md): Google docstrings, banners, DEBUG for decisions, no `|`, British English. The tests are tests/harness/progress/report/sections/test_milestone_section.py (K06). Every existing test of tests/harness/progress and tests/harness/tickets (tickets.py watch prints the same template) must pass unchanged. If an existing test expects 🔄 for an open ticket with no live run, report it in blocked_by and do not change it (TKT-19).

Interface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.

bootstrap_harness.reports.progress.report.sections.milestone_section.MilestoneSection (existing; constructor MilestoneSection(groups: Optional[TicketGroups] = None, group_report: Optional[GroupReport] = None, bars: Optional[ProgressBars] = None, logger: Optional[Logger] = None) and the public signatures facts(main, refs) -> GroupFacts, usage_line() -> str, milestone_lines(self, main: Path, facts: GroupFacts) -> List[str], waiting_lines(self, main: Path, facts: GroupFacts) -> List[str] unchanged)
    STOPPED_ICON: ClassVar[str] = "⏹️"
    STOPPED_LABEL: ClassVar[str] = "stopped: open, but no run of it is live"
    PULL_REQUEST_NUMBER: ClassVar[re.Pattern[str]] = re.compile(r"^ · #\d+ ")
    - milestone_lines reads once live = self.groups.workflows.live_tickets(main, "ticket-run") (LiveWorkflows of bootstrap_harness.tickets.start.live_workflows, unchanged). A row of state "running" whose ticket is not in live is written "- ⏹️ &lt;ticket>  &lt;title> · stopped: open, but no run of it is live" followed by the rest of today's line (🧩 tasks, 📄 files, ⛓️, ▶️, 🗂️). A "running" row whose ticket is live, and every other state, are unchanged. waiting_lines is unchanged.
    - a row of state "review": the text of self.group_report.pull_request_line(main, row.ticket) is appended only when PULL_REQUEST_NUMBER matches it; "" and " · #null ..." add nothing.
    - bootstrap_harness.tickets.group.group_report.GroupReport is unchanged.

### <a id="k08"></a>K08: Implement AgentState: the state rules and the deadlock cycles

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K07](#k07) | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py`

**Done when:** `uv run pytest tests/harness/progress/live/test_agent_state.py -n 2` passes, `uv run ruff check` and `uv run ruff format --check` on agent_state.py pass, and `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Implement AgentState, the one place that decides an agent's state from its evidence. It also gives the deadline of a pending tool call, whether the agent is capped at its turn limit, and which blocked tasks deadlock.

Specifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md): live, working, stopped, deadlocked, silent, capped and failed, each from its own evidence. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md). REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

The constants are the plan's assumptions:
- SILENT_AFTER_S is 20 minutes, the longest quiet the harness already allows a run (LiveWorkflows.RUN_STALLED_S). It stands for the Proposed `orchestrator.silent-after-s`.
- A call with no timeout gets 600 s, Bash's longest.
- No call is waited on longer than one hour.

Write them under the class docstring's Notes.

Rules: AGENT.md "Harness code" and TKT-33 (docs/harness/rules/tkt-33.md): standard library only, Google docstrings with every constant under Attributes, banners, the logger as last argument, DEBUG for decisions, typing generics, no `|`, British English. The tests are tests/harness/progress/live/test_agent_state.py (K02). Report any contradiction with the pinned interface in blocked_by (TKT-19).

Interface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.

1. bootstrap_harness.reports.progress.models.transcripts.agent_activity (file .claude/scripts/bootstrap_harness/reports/progress/models/transcripts/agent_activity.py)
class AgentActivity(NamedTuple):
    agent_type: str                     # "agentType" of agent-&lt;id>.meta.json, "" when missing
    first_row_at: Optional[float]       # earliest timestamped transcript row, seconds since the epoch, None without one
    last_row_at: Optional[float]        # latest timestamped row, None without one
    turns: int                          # API calls, each message id counted once
    pending_tool: str                   # name of the last unanswered tool_use, "" when none
    pending_since: Optional[float]      # timestamp of the row holding it, None when none
    pending_timeout_s: Optional[float]  # its input timeout in seconds, None when not given

2. bootstrap_harness.reports.progress.live.agent_state (file .claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py)
class AgentState:
    DONE: ClassVar[str] = "✅"
    WORKING: ClassVar[str] = "🔄"
    BLOCKED: ClassVar[str] = "⛔"
    FAILED: ClassVar[str] = "❌"
    STOPPED: ClassVar[str] = "⏹️"
    CAPPED: ClassVar[str] = "🧢"
    SILENT: ClassVar[str] = "🔇"
    DEADLOCKED: ClassVar[str] = "🪢"
    SILENT_AFTER_S: ClassVar[int] = 20 * 60
    CALL_TIMEOUT_DEFAULT_S: ClassVar[int] = 600
    CALL_TIMEOUT_MAX_S: ClassVar[int] = 60 * 60
    def __init__(self, logger: Optional[Logger] = None) -> None
    def call_deadline(self, activity: AgentActivity) -> Optional[float]
      - None when activity.pending_tool is "" or activity.pending_since is None
      - else pending_since + min(pending_timeout_s if not None else CALL_TIMEOUT_DEFAULT_S, CALL_TIMEOUT_MAX_S)
    def capped(self, activity: AgentActivity, limit: Optional[int]) -> bool
      - limit is not None and activity.turns >= limit
    def state_of(self, done: bool, failed: bool, blocked: bool, run_ended: bool, hand_stopped: bool, activity: AgentActivity, limit: Optional[int], now: float) -> str
      - the first rule that holds wins:
        1. failed -> FAILED
        2. done and capped(activity, limit) -> CAPPED
        3. done and blocked -> BLOCKED
        4. done -> DONE
        5. run_ended and hand_stopped -> STOPPED
        6. run_ended -> FAILED
        7. capped(activity, limit) -> CAPPED
        8. call_deadline(activity) is not None and now &lt;= call_deadline(activity) -> WORKING
        9. activity.last_row_at is not None and now - activity.last_row_at > SILENT_AFTER_S -> SILENT
        10. otherwise WORKING
    def deadlocked(self, blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str]
      - blocked maps a task ID ("K01") to the files it is blocked by; owners maps a file to the task ID owning it in PLAN.md
      - an edge task -> owners[file] for each blocking file whose owner is known and is not the task itself
      - returns the tasks that lie on a cycle of these edges (a task only pointing into a cycle is not returned); empty set when there is no cycle
      - never raises

### <a id="k14"></a>K14: The progress-stop skill for the hand stop (TKT-34)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K09](#k09) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `.claude/skills/progress-stop/SKILL.md`
- `.claude/rules/command-skills.json`

**Done when:** `uv run pytest tests/harness/command_skills -n 2` passes, and .claude/rules/command-skills.json lists progress-stop with its SKILL.md naming the command.

**Brief:**

Every command the person runs is a skill (TKT-34, docs/harness/rules/tkt-34.md, D40). The person records a hand stop (REQ-T06-13 criterion 5, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md; UC-F5-10, docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), so `python3 .claude/scripts/reports/progress.py stop --run <run id> [--reason <text>]` needs its skill.

Files:
- .claude/skills/progress-stop/SKILL.md, written exactly in the shape of .claude/skills/progress-review/SKILL.md:
  - its front matter: name progress-stop, and a description that names the command and says when to use it (the person says a run was stopped by hand, or types /progress-stop --run &lt;run id>);
  - the three steps: run the command with the arguments unchanged, relay the output in full, say so when the exit code is not 0;
  - "Add no behaviour of your own".
- .claude/rules/command-skills.json: one entry {"skill": "progress-stop", "command": "python3 .claude/scripts/reports/progress.py stop", "arguments": "--run &lt;run id> [--reason &lt;text>]", "confirmed": false}, placed beside the progress-review entry. Change no other entry.

Write plain British English with no em dash.

### <a id="k10"></a>K10: Implement the states in RunReader, RunAgent and LiveRun

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K07](#k07), [K08](#k08), [K09](#k09) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/reports/progress/live/run_reader.py`
- `.claude/scripts/bootstrap_harness/reports/progress/models/report/run_agent.py`
- `.claude/scripts/bootstrap_harness/reports/progress/models/report/live_run.py`

**Done when:** `uv run pytest tests/harness/progress/live tests/harness/progress/transcripts tests/harness/progress/report/test_runs_section.py tests/harness/progress/report/test_progress_report.py tests/harness/progress/test_progress.py -n 2` passes, `uv run ruff check` and `uv run ruff format --check` on the three files pass, and `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Make RunReader.read build every agent's and every run's state from its own evidence through AgentState, TranscriptReader.agent_activity, TurnLimits and RunJournal.HAND_STOP_TYPE. It also takes an injected clock. RunAgent and LiveRun gain the pinned fields, with defaults so that every existing caller still works.

The behaviours:
- A run waiting on a long call is live within the call's timeout.
- One agent's failure marks that agent and never the run.
- A working agent's time runs from its first row.
- A hand stop shows.
- An agent is capped at its turn limit, or silent.
- A run with none of this new evidence reads exactly as today.

Specifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) criteria 1, 2, 3, 5, 7, 8 and 9, and its measure: no run marked failed for one agent's failure. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md). REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md). REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

The callers construct RunReader positionally with three arguments (ProgressReport) or with keywords. Keep the logger last and update the class docstring's Attributes and Notes.

Rules: AGENT.md "Harness code" and TKT-33 (docs/harness/rules/tkt-33.md): @dataclass(frozen=True) with defaulted fields after the existing ones, Google docstrings listing the new attributes, banners, DEBUG for decisions, `Callable`/`Optional` from typing, no `|`, British English. The tests are tests/harness/progress/live/test_run_reader.py with tests/harness/progress/live/helpers.py (K04), and every existing test of tests/harness/progress must still pass unchanged. Report any contradiction in blocked_by (TKT-19).

Interface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only; data holders @dataclass(frozen=True) or NamedTuple.

1. bootstrap_harness.reports.progress.models.transcripts.agent_activity.AgentActivity(NamedTuple): agent_type: str; first_row_at: Optional[float]; last_row_at: Optional[float]; turns: int (API calls, each message id once); pending_tool: str ("" when none); pending_since: Optional[float]; pending_timeout_s: Optional[float]. TranscriptReader.agent_activity(self, run: Path, agent_id: str) -> AgentActivity reads agent-&lt;id>.jsonl and agent-&lt;id>.meta.json ("agentType").

2. bootstrap_harness.reports.progress.live.turn_limits.TurnLimits(agents: Optional[Path] = None, logger: Optional[Logger] = None); limit_of(self, agent_type: str) -> Optional[int]: the front-matter maxTurns of &lt;agents>/&lt;agent_type>.md, None when unknown.

3. bootstrap_harness.reports.progress.live.agent_state.AgentState(logger: Optional[Logger] = None) with DONE "✅", WORKING "🔄", BLOCKED "⛔", FAILED "❌", STOPPED "⏹️", CAPPED "🧢", SILENT "🔇", DEADLOCKED "🪢", SILENT_AFTER_S = 1200, CALL_TIMEOUT_DEFAULT_S = 600, CALL_TIMEOUT_MAX_S = 3600; call_deadline(activity) -> Optional[float]; capped(activity, limit) -> bool; state_of(done: bool, failed: bool, blocked: bool, run_ended: bool, hand_stopped: bool, activity: AgentActivity, limit: Optional[int], now: float) -> str; deadlocked(blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str].

4. bootstrap_harness.reports.progress.live.run_journal.RunJournal.HAND_STOP_TYPE: ClassVar[str] = "stopped-by-hand".

5. bootstrap_harness.reports.progress.models.report.run_agent.RunAgent (@dataclass(frozen=True)): the existing fields state, label, phase, model, duration_s, tokens, result unchanged and in that order, then new fields with defaults: task: str = "" (the K&lt;nn> of its label); blocked_files: Tuple[str, ...] = () (the "file" of each dict item of its result's blocked_by); turns: int = 0; turn_limit: Optional[int] = None.

6. bootstrap_harness.reports.progress.models.report.live_run.LiveRun (@dataclass(frozen=True)): the existing fields unchanged and in order, then stopped: bool = False (ended by a hand stop) and waiting_until: Optional[float] = None (the latest call deadline of its agents still working while it has not ended). The tokens property is unchanged.

7. bootstrap_harness.reports.progress.live.run_reader.RunReader (existing; RUNNING_TYPES, QUIET_END_S, FAILED_WORDS, SESSION_EXITED, TICKET_ID, BLOCKED_WIDTH, started_at, last_change unchanged)
    TASK_ID: ClassVar[re.Pattern[str]] = re.compile(r"\bK\d{2}\b")
    def __init__(self, paths: Optional[ProgressPaths] = None, reader: Optional[TranscriptReader] = None, formatter: Optional[ProgressFormat] = None, sessions: Optional[SessionProcesses] = None, states: Optional[AgentState] = None, limits: Optional[TurnLimits] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None
      public attributes: paths, reader, formatter, sessions, states (AgentState), limits (TurnLimits), clock (default time.time), logger
    def now(self) -> float   # returns self.clock()
    def read(self, run: Path) -> LiveRun   # every time.time() of today's read becomes self.now()
      Journal: "launched", "started" and "result" as today. An event of type RunJournal.HAND_STOP_TYPE ends the run: ended "stopped-by-hand", stopped True. Any other event whose "key" is a started agent's key marks that agent failed (detail = str(event.get("error") or event.get("result") or event["type"])[:BLOCKED_WIDTH]) and does not end the run. Any other event ends the run as today. A failed agent counts as returned for the QUIET_END_S completion. SESSION_EXITED is as today.
      Per agent: stats = reader.agent_stats(...) (model, tokens as today); activity = reader.agent_activity(...); limit = limits.limit_of(activity.agent_type); blocked reasons as today for a returned agent; state = states.state_of(done, failed, bool(reasons), bool(ended), stopped, activity, limit, now).
      duration_s: now - activity.first_row_at for a WORKING or SILENT agent with a first row, else stats.duration as today.
      result: these parts joined by " · ", in this order, each only when it applies: "❌ failed: &lt;detail>" (failed agent); "🧢 capped at &lt;turns>/&lt;limit> turns" (CAPPED); "⏹️ stopped by hand" (STOPPED); "⏳ &lt;pending_tool> call running for &lt;formatter.short(now - pending_since)>, timeout &lt;formatter.short(deadline - pending_since)>" (WORKING with a deadline not passed); "🔇 silent for &lt;formatter.short(now - last_row_at)>" (SILENT); then today's "⛔ blocked by ..." reasons and summary of a returned agent. An agent with none of the new evidence keeps today's text exactly.
      LiveRun: failed = bool(ended) and not stopped and any FAILED_WORDS word in ended; stopped; waiting_until = max(states.call_deadline(activity)) over agents not returned and not failed when the run has not ended, else None; the rest as today.

8. tests/harness/progress/live/helpers.py (module tests.harness.progress.live.helpers), functions:
    def stamp(at: float) -> str   # datetime.fromtimestamp(at).isoformat(timespec="seconds")
    def a_row(at: float, ident: str, content: Optional[List[JsonTypes.Object]] = None) -> JsonTypes.Object   # {"timestamp": stamp(at), "message": {"id": ident, "model": "claude-sonnet-5", "usage": {"input_tokens": 1000, "output_tokens": 1000}, "content": content or []}}
    def a_tool_use(ident: str, name: str, timeout_ms: Optional[int] = None) -> JsonTypes.Object
    def a_tool_result(ident: str) -> JsonTypes.Object
    def agent_limits(base: Path, limits: Dict[str, int]) -> Path   # writes &lt;base>/agents/&lt;type>.md with front matter "maxTurns: &lt;n>", returns &lt;base>/agents
    def a_state_run(config: Path, main: Path, events: List[JsonTypes.Object], transcripts: Dict[str, List[JsonTypes.Object]], agent_types: Optional[Dict[str, str]] = None, age_s: float = 0) -> Path   # the run of tests.harness.progress.report.helpers.a_ticket_run (same RUN_ID, session and workflow script) with these journal events, then agent-&lt;id>.jsonl per key of transcripts and agent-&lt;id>.meta.json {"model": "claude-sonnet-5", "agentType": agent_types.get(id, "")}; every file's mtime set to time.time() - age_s; returns the run folder

### <a id="k11"></a>K11: Implement the states in the Live runs section and ProgressBars.plan_file_owners

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K10](#k10) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/reports/progress/report/sections/runs_section.py`
- `.claude/scripts/bootstrap_harness/reports/progress/report/progress_bars.py`

**Done when:** `uv run pytest tests/harness/progress/report/sections/test_runs_section_states.py tests/harness/progress/report/test_progress_bars.py tests/harness/progress/report/test_runs_section.py tests/harness/progress/report/test_progress_report.py tests/harness/progress/live -n 2` passes, `uv run ruff check` and `uv run ruff format --check` on the two files pass, and `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Make the 👥 Live runs section show the new states.

- A run waiting on a call within its timeout stays listed live.
- A hand-stopped run is listed with ⏹️.
- Deadlocked agents show 🪢. Their tasks own each other's blocking files, read from PLAN.md through the new ProgressBars.plan_file_owners.
- The count line adds failed, stopped, capped, silent and deadlocked counts only when they are above 0.
- A run with none of these states prints exactly today's section.

Specifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) criteria 1, 2, 5, 7, 8 and 9 and its measure. REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md). REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md). REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Update the class docstring's Notes: the run listing rule with the call deadline, the hand stop, the deadlock. ProgressReport does not change: RunsSection's constructor stays as it is.

Rules: AGENT.md "Harness code" and TKT-33 (docs/harness/rules/tkt-33.md): Google docstrings, banners, DEBUG for decisions, dataclasses.replace on the frozen RunAgent, no `|`, `encoding="utf-8"`, British English. The tests are tests/harness/progress/report/sections/test_runs_section_states.py and the new test of tests/harness/progress/report/test_progress_bars.py (K05). The existing tests/harness/progress/report/test_runs_section.py and test_progress_report.py must pass unchanged. Report any contradiction in blocked_by (TKT-19).

Interface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.

Used, from the run reader: RunReader(paths=None, reader=None, formatter=None, sessions=None, states: Optional[AgentState] = None, limits: Optional[TurnLimits] = None, clock: Optional[Callable[[], float]] = None, logger=None) with public attributes states (AgentState) and limits, now() -> float, read(run) -> LiveRun. RunAgent gains task: str = "", blocked_files: Tuple[str, ...] = (), turns: int = 0, turn_limit: Optional[int] = None. LiveRun gains stopped: bool = False, waiting_until: Optional[float] = None. AgentState: DONE "✅", WORKING "🔄", BLOCKED "⛔", FAILED "❌", STOPPED "⏹️", CAPPED "🧢", SILENT "🔇", DEADLOCKED "🪢", CALL_TIMEOUT_MAX_S = 3600, deadlocked(blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str]. TurnLimits(agents: Optional[Path] = None, logger=None).

1. bootstrap_harness.reports.progress.report.progress_bars.ProgressBars (existing, every member unchanged), new public method:
    def plan_file_owners(self, plan: Path) -> Dict[str, str]
      - maps each path of each task's "files" in the json block of PLAN.md (the block plan_task_ids reads) to that task's "id"; the first task listing a file wins
      - {} when the plan is missing or its block does not parse; never raises

2. bootstrap_harness.reports.progress.report.sections.runs_section.RunsSection (existing; constructor, RECENT_END_S, TABLE_HEAD and the public signatures live_runs(self, main: Path, target: Optional[Path]) -> List[LiveRun] and lines(self, main: Path, runs: List[LiveRun]) -> List[str] unchanged)
    - the current time is self.runs.now(), never time.time()
    - live_runs: a journal folder is skipped unread only when now - self.runs.last_change(folder) > max(self.workflows.RUN_STALLED_S, AgentState.CALL_TIMEOUT_MAX_S)
    - a run that has not ended is listed when now - run.last_change &lt;= self.workflows.RUN_STALLED_S, or when run.waiting_until is not None and now &lt;= run.waiting_until; an ended run is listed as today (not failed and changed within RECENT_END_S), so a hand-stopped run (not failed) is listed for RECENT_END_S after its stop
    - heading icon: "⏹️" when run.stopped, else today's ("❌"/"🏁" when ended, "⏳" live); the rest of the heading as today, " · ended: &lt;run.ended>" included
    - deadlock: when the run names one ticket, owners = self.bars.plan_file_owners(&lt;ledger folder of the ticket>/PLAN.md); blocked = {agent.task: agent.blocked_files for each agent whose state is AgentState.BLOCKED and whose task is not ""}; dead = self.runs.states.deadlocked(blocked, owners); each agent whose task is in dead is shown with state "🪢" and its result prefixed "🪢 deadlocked with &lt;the other tasks of dead, sorted, joined by ', '> · "
    - the count line: "- 👥 Agents: ✅ {done} done · 🔄 {working} working · ⛔ {blocked} blocked" (counted after the deadlock pass), then, in this order and only when the count is above 0: " · ❌ {n} failed", " · ⏹️ {n} stopped", " · 🧢 {n} capped", " · 🔇 {n} silent", " · 🪢 {n} deadlocked"
    - the agent table rows and the tokens-by-model line as today

### <a id="k13"></a>K13: Document the agent and run states in the progress report page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K09](#k09), [K11](#k11), [K12](#k12), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `docs/harness/progress-report.md`

**Done when:** docs/harness/progress-report.md lists the eight agent states with their evidence, the ⏹️ run heading and the ⏹️ stopped open ticket, the `/progress-stop` skill, the pull request rule and the thresholds, with working relative links to the six pages, and `uv run pytest tests/harness/progress tests/harness/command_skills -n 2` passes.

**Brief:**

Update docs/harness/progress-report.md, the page of the 2-minute progress report, with what this ticket delivered. Read the code first: .claude/scripts/bootstrap_harness/reports/progress/live/ (agent_state.py, run_reader.py, run_journal.py, turn_limits.py), report/sections/runs_section.py, report/sections/milestone_section.py and commands/progress_command.py.

What the page must say:
- **The states and their evidence (a table):**
  - live run: within RUN_STALLED_S, or waiting on a tool call within its timeout;
  - ✅ done, 🔄 working (its time from its first row), ⛔ blocked;
  - 🪢 deadlocked: tasks blocked by each other's PLAN.md files;
  - ❌ failed: a journal event keyed to the agent, which never fails the run;
  - ⏹️ stopped by hand: the `stopped-by-hand` journal event;
  - 🧢 capped: turns reach the maxTurns of .claude/agents/&lt;type>.md;
  - 🔇 silent: no row for 20 minutes and no call within its timeout.
- **Values:** the timeouts (600 s default, one hour at most) and the 20-minute silence threshold, as the plan's assumptions.
- **Milestone:** ⏹️ for an open ticket with no live run, and the pull request line only with a number.
- **Count line:** the new counts.
- **Hand stop:** recorded through the `/progress-stop` skill, which runs `progress.py stop --run <run id> [--reason <text>]`. Never tell the person to type the command (TKT-34, docs/harness/rules/tkt-34.md).
- **Example and legend:** update both.
- **D47:** a run with none of these states prints exactly the report of before.

Link, by relative path, REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md), UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Write plain British English with no em dash, and change no specification of docs/specs/.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: agent activity from a transcript and turn limits from the agent definitions",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/progress/transcripts/test_agent_activity.py",
      "tests/harness/progress/live/test_turn_limits.py"
    ],
    "brief": "Write the tests, before the code, of the evidence the progress report reads from an agent's own files: its rows, its turns, its pending tool call, its type, and the turn limit of its type.\n\nSpecifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) criteria 1, 3, 7 and 8. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md): turns are counted against the limit. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md): bootstrap harness only.\n\nFiles:\n- tests/harness/progress/transcripts/test_agent_activity.py, one class TestAgentActivity, on TranscriptReader().agent_activity(run, agent_id). This is a new folder, with no __init__.py.\n- tests/harness/progress/live/test_turn_limits.py, one class TestTurnLimits.\n\nBuild each run folder in tmp_path: agent-<id>.jsonl rows and an optional agent-<id>.meta.json.\n- A row is {\"timestamp\": \"<ISO local time>\", \"message\": {\"id\": ..., \"model\": ..., \"usage\": {...}, \"content\": [...]}}.\n- A tool_use block is {\"type\": \"tool_use\", \"id\": \"toolu_1\", \"name\": \"Bash\", \"input\": {\"command\": \"x\", \"timeout\": 1800000}}.\n- A tool_result block is {\"type\": \"tool_result\", \"tool_use_id\": \"toolu_1\"}.\n\nCases for TestAgentActivity:\n- No transcript and no meta: agent_type \"\", every moment None, turns 0, pending_tool \"\".\n- first_row_at and last_row_at are the earliest and latest stamps.\n- Two rows with one message id are one turn, and three ids are three turns.\n- A tool_use with no later tool_result is pending, with its name, the stamp of its row and a timeout of 1800.0.\n- A tool_use answered by a later tool_result is not pending.\n- A missing timeout, or a bool timeout, gives pending_timeout_s None.\n- The last unanswered tool_use wins.\n- agentType of the meta file gives agent_type.\n- Malformed rows (a content that is not a list, a line that is not JSON) raise nothing.\n\nCases for TestTurnLimits:\n- A tmp agents folder with implementer.md whose front matter holds \"maxTurns: 80\" gives 80.\n- A missing file gives None.\n- A front matter without maxTurns gives None.\n- An empty type gives None.\n- A maxTurns line below the front matter is ignored.\n- TurnLimits().limit_of(\"planner\") is 40, read from the repository's own .claude/agents/planner.md, which proves AGENTS_FOLDER.\n\nRules: AGENT.md \"Tests\" (one Test<Subject> class per file, sentence names, pytest.mark.parametrize, no mocks, no __init__.py). Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`: the only allowed collection error is the import of the pinned modules not written yet (TKT-4, docs/harness/rules/tkt-4.md).\n\nInterface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only, data holders are NamedTuple or @dataclass(frozen=True).\n\n1. bootstrap_harness.reports.progress.models.transcripts.agent_activity (file .claude/scripts/bootstrap_harness/reports/progress/models/transcripts/agent_activity.py)\nclass AgentActivity(NamedTuple):  # what an agent's transcript and meta file tell of its activity\n    agent_type: str                     # \"agentType\" of agent-<id>.meta.json, \"\" when the file or the key is missing\n    first_row_at: Optional[float]       # seconds since the epoch of its earliest timestamped transcript row, None without one\n    last_row_at: Optional[float]        # of its latest timestamped row, None without one\n    turns: int                          # its API calls, each message id counted once: len(TranscriptReader.api_calls(rows))\n    pending_tool: str                   # \"name\" of its last tool_use block that no later tool_result answers, \"\" when none\n    pending_since: Optional[float]      # timestamp of the row holding that tool_use, None when none\n    pending_timeout_s: Optional[float]  # that tool_use's input[\"timeout\"] (milliseconds) / 1000; None when absent, not an int or float, or a bool\n\n2. bootstrap_harness.reports.progress.transcripts.transcript_reader.TranscriptReader (existing class, every existing member unchanged), new public method:\n    def agent_activity(self, run: Path, agent_id: str) -> AgentActivity\n      - reads <run>/agent-<agent_id>.jsonl (missing file: no rows) and <run>/agent-<agent_id>.meta.json (missing: agent_type \"\")\n      - moments come from stamp_of(row), turns from api_calls(rows)\n      - a tool_use block is {\"type\": \"tool_use\", \"id\": str, \"name\": str, \"input\": dict} inside row[\"message\"][\"content\"] when that is a list; a tool_result block is {\"type\": \"tool_result\", \"tool_use_id\": str} in a later row's row[\"message\"][\"content\"]; a row whose content is not a list holds no block\n      - never raises on a malformed row\n\n3. bootstrap_harness.reports.progress.live.turn_limits (file .claude/scripts/bootstrap_harness/reports/progress/live/turn_limits.py)\nclass TurnLimits:\n    AGENTS_FOLDER: ClassVar[Path] = Path(__file__).resolve().parents[5] / \"agents\"   # .claude/agents\n    MAX_TURNS: ClassVar[re.Pattern[str]]   # a front-matter line \"maxTurns: <int>\"\n    def __init__(self, agents: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # self.agents = agents or AGENTS_FOLDER; self.logger as AGENT.md says\n    def limit_of(self, agent_type: str) -> Optional[int]\n      - the maxTurns of the front matter (between the first two \"---\" lines) of <agents>/<agent_type>.md\n      - None for an empty agent_type, a missing or unreadable file, or no maxTurns line in the front matter; never raises",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/harness/progress/transcripts/test_agent_activity.py tests/harness/progress/live/test_turn_limits.py` fails only on the import of the not-yet-written `agent_activity`/`turn_limits` modules or the missing `agent_activity` method, and `uv run ruff check tests/harness/progress` passes.",
    "interface": "Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only, data holders are NamedTuple or @dataclass(frozen=True).\n\n1. bootstrap_harness.reports.progress.models.transcripts.agent_activity (file .claude/scripts/bootstrap_harness/reports/progress/models/transcripts/agent_activity.py)\nclass AgentActivity(NamedTuple):  # what an agent's transcript and meta file tell of its activity\n    agent_type: str                     # \"agentType\" of agent-<id>.meta.json, \"\" when the file or the key is missing\n    first_row_at: Optional[float]       # seconds since the epoch of its earliest timestamped transcript row, None without one\n    last_row_at: Optional[float]        # of its latest timestamped row, None without one\n    turns: int                          # its API calls, each message id counted once: len(TranscriptReader.api_calls(rows))\n    pending_tool: str                   # \"name\" of its last tool_use block that no later tool_result answers, \"\" when none\n    pending_since: Optional[float]      # timestamp of the row holding that tool_use, None when none\n    pending_timeout_s: Optional[float]  # that tool_use's input[\"timeout\"] (milliseconds) / 1000; None when absent, not an int or float, or a bool\n\n2. bootstrap_harness.reports.progress.transcripts.transcript_reader.TranscriptReader (existing class, every existing member unchanged), new public method:\n    def agent_activity(self, run: Path, agent_id: str) -> AgentActivity\n      - reads <run>/agent-<agent_id>.jsonl (missing file: no rows) and <run>/agent-<agent_id>.meta.json (missing: agent_type \"\")\n      - moments come from stamp_of(row), turns from api_calls(rows)\n      - a tool_use block is {\"type\": \"tool_use\", \"id\": str, \"name\": str, \"input\": dict} inside row[\"message\"][\"content\"] when that is a list; a tool_result block is {\"type\": \"tool_result\", \"tool_use_id\": str} in a later row's row[\"message\"][\"content\"]; a row whose content is not a list holds no block\n      - never raises on a malformed row\n\n3. bootstrap_harness.reports.progress.live.turn_limits (file .claude/scripts/bootstrap_harness/reports/progress/live/turn_limits.py)\nclass TurnLimits:\n    AGENTS_FOLDER: ClassVar[Path] = Path(__file__).resolve().parents[5] / \"agents\"   # .claude/agents\n    MAX_TURNS: ClassVar[re.Pattern[str]]   # a front-matter line \"maxTurns: <int>\"\n    def __init__(self, agents: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # self.agents = agents or AGENTS_FOLDER; self.logger as AGENT.md says\n    def limit_of(self, agent_type: str) -> Optional[int]\n      - the maxTurns of the front matter (between the first two \"---\" lines) of <agents>/<agent_type>.md\n      - None for an empty agent_type, a missing or unreadable file, or no maxTurns line in the front matter; never raises",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the state rules of an agent (failed, capped, blocked, stopped, working within a call's timeout, silent) and deadlock cycles",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/progress/live/test_agent_state.py"
    ],
    "brief": "Write the tests, before the code, of AgentState. This pure class decides an agent's state from its evidence, the deadline of its pending tool call, whether it is capped, and which blocked tasks deadlock.\n\nSpecifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md): every state from its own evidence, criteria 1, 2, 7 and 8. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md): capped at the turn limit. REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md): agents that block each other. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): an agent with no new evidence keeps today's ✅, ⛔, ❌ or 🔄.\n\nFile: tests/harness/progress/live/test_agent_state.py, one class TestAgentState. Build AgentActivity values by keyword with a fixed `now` (an injected clock).\n\nCases, parametrized where they are the same behaviour:\n- The precedence of state_of, row by row as the interface lists it: failed beats everything; a done agent is capped, then blocked, then done; an agent not done in an ended run is stopped when hand_stopped, else failed; a live agent is capped, then working within its call's deadline, then silent, then working.\n- Silence: SILENT_AFTER_S + 1 seconds since last_row_at is silent, SILENT_AFTER_S - 1 is working. An agent with no row (last_row_at None) is working. A pending call within its deadline keeps a quiet agent working.\n- call_deadline: None without a pending call; since + timeout; since + CALL_TIMEOUT_DEFAULT_S without a timeout; capped at since + CALL_TIMEOUT_MAX_S.\n- capped: False for a None limit, True at turns == limit.\n- deadlocked: a 2-cycle K01<->K02 gives {K01, K02}; a 3-cycle gives the three tasks; a task blocked by a file of a cycle member but outside the cycle is not deadlocked; a one-way block gives an empty set; a task's own file and a file no task owns add no edge.\n- The constants have the pinned values.\n\nRules: AGENT.md \"Tests\". Prove the file loads with `uv run --all-packages pytest --collect-only -q <file>`: the only allowed error is the import of the pinned modules not written yet (TKT-4, docs/harness/rules/tkt-4.md).\n\nInterface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.\n\n1. bootstrap_harness.reports.progress.models.transcripts.agent_activity (file .claude/scripts/bootstrap_harness/reports/progress/models/transcripts/agent_activity.py)\nclass AgentActivity(NamedTuple):\n    agent_type: str                     # \"agentType\" of agent-<id>.meta.json, \"\" when missing\n    first_row_at: Optional[float]       # earliest timestamped transcript row, seconds since the epoch, None without one\n    last_row_at: Optional[float]        # latest timestamped row, None without one\n    turns: int                          # API calls, each message id counted once\n    pending_tool: str                   # name of the last unanswered tool_use, \"\" when none\n    pending_since: Optional[float]      # timestamp of the row holding it, None when none\n    pending_timeout_s: Optional[float]  # its input timeout in seconds, None when not given\n\n2. bootstrap_harness.reports.progress.live.agent_state (file .claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py)\nclass AgentState:\n    DONE: ClassVar[str] = \"✅\"\n    WORKING: ClassVar[str] = \"🔄\"\n    BLOCKED: ClassVar[str] = \"⛔\"\n    FAILED: ClassVar[str] = \"❌\"\n    STOPPED: ClassVar[str] = \"⏹️\"\n    CAPPED: ClassVar[str] = \"🧢\"\n    SILENT: ClassVar[str] = \"🔇\"\n    DEADLOCKED: ClassVar[str] = \"🪢\"\n    SILENT_AFTER_S: ClassVar[int] = 20 * 60\n    CALL_TIMEOUT_DEFAULT_S: ClassVar[int] = 600\n    CALL_TIMEOUT_MAX_S: ClassVar[int] = 60 * 60\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def call_deadline(self, activity: AgentActivity) -> Optional[float]\n      - None when activity.pending_tool is \"\" or activity.pending_since is None\n      - else pending_since + min(pending_timeout_s if not None else CALL_TIMEOUT_DEFAULT_S, CALL_TIMEOUT_MAX_S)\n    def capped(self, activity: AgentActivity, limit: Optional[int]) -> bool\n      - limit is not None and activity.turns >= limit\n    def state_of(self, done: bool, failed: bool, blocked: bool, run_ended: bool, hand_stopped: bool, activity: AgentActivity, limit: Optional[int], now: float) -> str\n      - the first rule that holds wins:\n        1. failed -> FAILED\n        2. done and capped(activity, limit) -> CAPPED\n        3. done and blocked -> BLOCKED\n        4. done -> DONE\n        5. run_ended and hand_stopped -> STOPPED\n        6. run_ended -> FAILED\n        7. capped(activity, limit) -> CAPPED\n        8. call_deadline(activity) is not None and now <= call_deadline(activity) -> WORKING\n        9. activity.last_row_at is not None and now - activity.last_row_at > SILENT_AFTER_S -> SILENT\n        10. otherwise WORKING\n    def deadlocked(self, blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str]\n      - blocked maps a task ID (\"K01\") to the files it is blocked by; owners maps a file to the task ID owning it in PLAN.md\n      - an edge task -> owners[file] for each blocking file whose owner is known and is not the task itself\n      - returns the tasks that lie on a cycle of these edges (a task only pointing into a cycle is not returned); empty set when there is no cycle\n      - never raises",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/harness/progress/live/test_agent_state.py` fails only on the import of the not-yet-written `agent_state`/`agent_activity` modules, and `uv run ruff check tests/harness/progress/live/test_agent_state.py` passes.",
    "interface": "Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.\n\n1. bootstrap_harness.reports.progress.models.transcripts.agent_activity (file .claude/scripts/bootstrap_harness/reports/progress/models/transcripts/agent_activity.py)\nclass AgentActivity(NamedTuple):\n    agent_type: str                     # \"agentType\" of agent-<id>.meta.json, \"\" when missing\n    first_row_at: Optional[float]       # earliest timestamped transcript row, seconds since the epoch, None without one\n    last_row_at: Optional[float]        # latest timestamped row, None without one\n    turns: int                          # API calls, each message id counted once\n    pending_tool: str                   # name of the last unanswered tool_use, \"\" when none\n    pending_since: Optional[float]      # timestamp of the row holding it, None when none\n    pending_timeout_s: Optional[float]  # its input timeout in seconds, None when not given\n\n2. bootstrap_harness.reports.progress.live.agent_state (file .claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py)\nclass AgentState:\n    DONE: ClassVar[str] = \"✅\"\n    WORKING: ClassVar[str] = \"🔄\"\n    BLOCKED: ClassVar[str] = \"⛔\"\n    FAILED: ClassVar[str] = \"❌\"\n    STOPPED: ClassVar[str] = \"⏹️\"\n    CAPPED: ClassVar[str] = \"🧢\"\n    SILENT: ClassVar[str] = \"🔇\"\n    DEADLOCKED: ClassVar[str] = \"🪢\"\n    SILENT_AFTER_S: ClassVar[int] = 20 * 60\n    CALL_TIMEOUT_DEFAULT_S: ClassVar[int] = 600\n    CALL_TIMEOUT_MAX_S: ClassVar[int] = 60 * 60\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def call_deadline(self, activity: AgentActivity) -> Optional[float]\n      - None when activity.pending_tool is \"\" or activity.pending_since is None\n      - else pending_since + min(pending_timeout_s if not None else CALL_TIMEOUT_DEFAULT_S, CALL_TIMEOUT_MAX_S)\n    def capped(self, activity: AgentActivity, limit: Optional[int]) -> bool\n      - limit is not None and activity.turns >= limit\n    def state_of(self, done: bool, failed: bool, blocked: bool, run_ended: bool, hand_stopped: bool, activity: AgentActivity, limit: Optional[int], now: float) -> str\n      - the first rule that holds wins:\n        1. failed -> FAILED\n        2. done and capped(activity, limit) -> CAPPED\n        3. done and blocked -> BLOCKED\n        4. done -> DONE\n        5. run_ended and hand_stopped -> STOPPED\n        6. run_ended -> FAILED\n        7. capped(activity, limit) -> CAPPED\n        8. call_deadline(activity) is not None and now <= call_deadline(activity) -> WORKING\n        9. activity.last_row_at is not None and now - activity.last_row_at > SILENT_AFTER_S -> SILENT\n        10. otherwise WORKING\n    def deadlocked(self, blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str]\n      - blocked maps a task ID (\"K01\") to the files it is blocked by; owners maps a file to the task ID owning it in PLAN.md\n      - an edge task -> owners[file] for each blocking file whose owner is known and is not the task itself\n      - returns the tasks that lie on a cycle of these edges (a task only pointing into a cycle is not returned); empty set when there is no cycle\n      - never raises",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: a hand stop recorded in the run's journal and the progress.py stop command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/progress/records/test_run_journal.py",
      "tests/harness/progress/test_progress_stop.py"
    ],
    "brief": "Write the tests, before the code, of the hand stop. The person records that a run was stopped by hand, the run's journal holds the stop, and the command can run twice and does nothing the second time (TKT-23, docs/harness/rules/tkt-23.md).\n\nSpecifications: REQ-T06-13 criterion 5 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md). Its `hscaffold ticket status --stopped` is a Proposed engine command: the bootstrap harness records the stop with `progress.py stop` (assumption). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).\n\nFiles:\n- tests/harness/progress/records/test_run_journal.py, class TestRunJournal, on RunJournal against a tmp run folder holding a journal.jsonl.\n  - record_stop appends exactly one JSON line with type \"stopped-by-hand\", \"at\" in YYYY-MM-DDTHH:MM:SS local time of the given `at`, and the reason. The default reason is DEFAULT_REASON.\n  - It returns True the first time. A second call returns False and leaves the file byte for byte the same.\n  - stopped_by_hand is False before and True after.\n  - The lines already in the journal are kept.\n- tests/harness/progress/test_progress_stop.py, class TestProgressStop. Run .claude/scripts/reports/progress.py as a child process, as tests/harness/progress/test_progress.py does: same environment, CLAUDE_CONFIG_DIR, and a run laid out by tests.harness.progress.report.helpers.a_repository and a_ticket_run.\n  - `stop` without --run exits 2 with STOP_USAGE on stderr.\n  - `stop --run wf_unknown` exits 1 and prints the ⚠️ line.\n  - `stop --run <RUN_ID> --reason \"person stopped it\"` exits 0 and prints \"recorded the stop of run <RUN_ID>\". The run's journal.jsonl then ends with the stopped-by-hand event and its reason.\n  - The same command again exits 0, prints \"already recorded\" and adds nothing.\n\nDo not test the report's rendering of the stop here: another task does.\n\nRules: AGENT.md \"Tests\". Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`: the only allowed error is the import of the pinned run_journal module not written yet (TKT-4).\n\nInterface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.\n\n1. bootstrap_harness.reports.progress.live.run_journal (file .claude/scripts/bootstrap_harness/reports/progress/live/run_journal.py)\nclass RunJournal:\n    HAND_STOP_TYPE: ClassVar[str] = \"stopped-by-hand\"\n    DEFAULT_REASON: ClassVar[str] = \"stopped by the person\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def stopped_by_hand(self, run: Path) -> bool\n      - True when <run>/journal.jsonl holds a JSON line whose \"type\" is HAND_STOP_TYPE; False otherwise, a missing journal included\n    def record_stop(self, run: Path, reason: str = \"\", at: Optional[float] = None) -> bool\n      - when stopped_by_hand(run): writes nothing and returns False (TKT-23)\n      - else appends one line json.dumps({\"type\": HAND_STOP_TYPE, \"at\": time.strftime(\"%Y-%m-%dT%H:%M:%S\", time.localtime(at if at is not None else time.time())), \"reason\": reason or DEFAULT_REASON}) + \"\\n\" to <run>/journal.jsonl (encoding=\"utf-8\", append mode), logs it at INFO and returns True\n\n2. bootstrap_harness.reports.progress.commands.progress_command.ProgressCommand (existing; every existing sub-command unchanged; the command file .claude/scripts/reports/progress.py unchanged)\n    STOP_USAGE: ClassVar[str] = \"usage: progress.py stop --run <run id> [--reason <text>]\"\n    handle([\"stop\", \"--run\", <run id>, optionally \"--reason\", <text>]) -> int:\n      - no value after --run: prints STOP_USAGE to stderr, returns 2\n      - self.paths.find_run(run_id) is None: prints \"⚠️ No workflow run <run id> found for this project.\" to stdout, returns 1\n      - else RunJournal(self.logger).record_stop(run, reason); prints \"recorded the stop of run <run id>\" when it returned True, \"already recorded\" when False; returns 0\n    USAGE gains the line \"python3 .claude/scripts/reports/progress.py stop --run <run id> [--reason <text>]\" with one paragraph on it, and its Legend gains: ⏹️ stopped by hand · 🧢 capped at its turn limit · 🔇 silent · 🪢 deadlocked.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/harness/progress/records/test_run_journal.py tests/harness/progress/test_progress_stop.py` fails only on the import of the not-yet-written `run_journal` module, and `uv run ruff check tests/harness/progress` passes.",
    "interface": "Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.\n\n1. bootstrap_harness.reports.progress.live.run_journal (file .claude/scripts/bootstrap_harness/reports/progress/live/run_journal.py)\nclass RunJournal:\n    HAND_STOP_TYPE: ClassVar[str] = \"stopped-by-hand\"\n    DEFAULT_REASON: ClassVar[str] = \"stopped by the person\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def stopped_by_hand(self, run: Path) -> bool\n      - True when <run>/journal.jsonl holds a JSON line whose \"type\" is HAND_STOP_TYPE; False otherwise, a missing journal included\n    def record_stop(self, run: Path, reason: str = \"\", at: Optional[float] = None) -> bool\n      - when stopped_by_hand(run): writes nothing and returns False (TKT-23)\n      - else appends one line json.dumps({\"type\": HAND_STOP_TYPE, \"at\": time.strftime(\"%Y-%m-%dT%H:%M:%S\", time.localtime(at if at is not None else time.time())), \"reason\": reason or DEFAULT_REASON}) + \"\\n\" to <run>/journal.jsonl (encoding=\"utf-8\", append mode), logs it at INFO and returns True\n\n2. bootstrap_harness.reports.progress.commands.progress_command.ProgressCommand (existing; every existing sub-command unchanged; the command file .claude/scripts/reports/progress.py unchanged)\n    STOP_USAGE: ClassVar[str] = \"usage: progress.py stop --run <run id> [--reason <text>]\"\n    handle([\"stop\", \"--run\", <run id>, optionally \"--reason\", <text>]) -> int:\n      - no value after --run: prints STOP_USAGE to stderr, returns 2\n      - self.paths.find_run(run_id) is None: prints \"⚠️ No workflow run <run id> found for this project.\" to stdout, returns 1\n      - else RunJournal(self.logger).record_stop(run, reason); prints \"recorded the stop of run <run id>\" when it returned True, \"already recorded\" when False; returns 0\n    USAGE gains the line \"python3 .claude/scripts/reports/progress.py stop --run <run id> [--reason <text>]\" with one paragraph on it, and its Legend gains: ⏹️ stopped by hand · 🧢 capped at its turn limit · 🔇 silent · 🪢 deadlocked.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: RunReader builds each agent and run state from journals of each state, with an injected clock",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/progress/live/helpers.py",
      "tests/harness/progress/live/test_run_reader.py"
    ],
    "brief": "Write the shared fixtures of a run in each state, and the tests of RunReader.read on them, before the code.\n\nSpecifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md): its tests are a report built from journals of each state, with an injected clock and a stand-in runner. Criteria 1, 2, 3, 5, 7, 8 and 9. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md). REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md). REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nFiles:\n- tests/harness/progress/live/helpers.py: the helpers of the interface, exactly as pinned. They are reused by tests/harness/progress/report/sections/test_runs_section_states.py, written in the same wave on these exact signatures. Build on tests.harness.progress.report.helpers (a_ticket_run's layout, RUN_ID, started, returned, TICKET), which you read but do not change.\n- tests/harness/progress/live/test_run_reader.py, one class TestRunReader. Use RunReader(limits=TurnLimits(agent_limits(tmp_path, {...})), clock=lambda: now), with now = time.time() taken at the start of the test, and every stamp relative to it. No sessions folder exists, so the session check answers unknown and the run lives.\n\nCases:\n- Long tool call: an agent whose last row holds a Bash tool_use with a 30-minute timeout, started 25 minutes ago, is 🔄. Its result holds \"⏳ Bash call running for\". The run has not ended and waiting_until equals the call's deadline.\n- Silent: a working agent whose last row is 21 minutes old, with no pending call, is 🔇 with \"🔇 silent for\". At 19 minutes it is 🔄.\n- Agent failure: a journal event {\"type\": \"error\", \"key\": \"a1\", \"error\": \"API overloaded\"} after a1 started marks a1 ❌ with \"❌ failed: API overloaded\". The run's ended is \"\" and failed is False, and another working agent stays 🔄.\n- Working time: an agent with rows at now-600 and now-60 has duration_s 600.0. A returned agent keeps first-to-last.\n- Hand stop: a {\"type\": \"stopped-by-hand\", ...} event gives ended \"stopped-by-hand\", stopped True and failed False. The agents still working show ⏹️ with \"⏹️ stopped by hand\".\n- Capped: an agent of type implementer with a limit of 3 and three distinct message ids is 🧢 with \"🧢 capped at 3/3 turns\", turns 3 and turn_limit 3. Two turns is not capped.\n- Task and blocked files: the label \"T9.01 K01 implementer\" returning blocked_by tests/test_a.py gives task \"K01\" and blocked_files (\"tests/test_a.py\",).\n- Unchanged (D47): gate_done_verify_running() on today's fixture gives states [\"✅\", \"🔄\"], the gate runner's result \"status: done\", stopped False and waiting_until None.\n\nRules: AGENT.md \"Tests\" (helpers.py holds the shared functions, imported by full path, with no mocks). Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`: the only allowed error is the import of the pinned modules not written yet (TKT-4).\n\nInterface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only; data holders @dataclass(frozen=True) or NamedTuple.\n\n1. bootstrap_harness.reports.progress.models.transcripts.agent_activity.AgentActivity(NamedTuple): agent_type: str; first_row_at: Optional[float]; last_row_at: Optional[float]; turns: int (API calls, each message id once); pending_tool: str (\"\" when none); pending_since: Optional[float]; pending_timeout_s: Optional[float]. TranscriptReader.agent_activity(self, run: Path, agent_id: str) -> AgentActivity reads agent-<id>.jsonl and agent-<id>.meta.json (\"agentType\").\n\n2. bootstrap_harness.reports.progress.live.turn_limits.TurnLimits(agents: Optional[Path] = None, logger: Optional[Logger] = None); limit_of(self, agent_type: str) -> Optional[int]: the front-matter maxTurns of <agents>/<agent_type>.md, None when unknown.\n\n3. bootstrap_harness.reports.progress.live.agent_state.AgentState(logger: Optional[Logger] = None) with DONE \"✅\", WORKING \"🔄\", BLOCKED \"⛔\", FAILED \"❌\", STOPPED \"⏹️\", CAPPED \"🧢\", SILENT \"🔇\", DEADLOCKED \"🪢\", SILENT_AFTER_S = 1200, CALL_TIMEOUT_DEFAULT_S = 600, CALL_TIMEOUT_MAX_S = 3600; call_deadline(activity) -> Optional[float]; capped(activity, limit) -> bool; state_of(done: bool, failed: bool, blocked: bool, run_ended: bool, hand_stopped: bool, activity: AgentActivity, limit: Optional[int], now: float) -> str; deadlocked(blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str].\n\n4. bootstrap_harness.reports.progress.live.run_journal.RunJournal.HAND_STOP_TYPE: ClassVar[str] = \"stopped-by-hand\".\n\n5. bootstrap_harness.reports.progress.models.report.run_agent.RunAgent (@dataclass(frozen=True)): the existing fields state, label, phase, model, duration_s, tokens, result unchanged and in that order, then new fields with defaults: task: str = \"\" (the K<nn> of its label); blocked_files: Tuple[str, ...] = () (the \"file\" of each dict item of its result's blocked_by); turns: int = 0; turn_limit: Optional[int] = None.\n\n6. bootstrap_harness.reports.progress.models.report.live_run.LiveRun (@dataclass(frozen=True)): the existing fields unchanged and in order, then stopped: bool = False (ended by a hand stop) and waiting_until: Optional[float] = None (the latest call deadline of its agents still working while it has not ended). The tokens property is unchanged.\n\n7. bootstrap_harness.reports.progress.live.run_reader.RunReader (existing; RUNNING_TYPES, QUIET_END_S, FAILED_WORDS, SESSION_EXITED, TICKET_ID, BLOCKED_WIDTH, started_at, last_change unchanged)\n    TASK_ID: ClassVar[re.Pattern[str]] = re.compile(r\"\\bK\\d{2}\\b\")\n    def __init__(self, paths: Optional[ProgressPaths] = None, reader: Optional[TranscriptReader] = None, formatter: Optional[ProgressFormat] = None, sessions: Optional[SessionProcesses] = None, states: Optional[AgentState] = None, limits: Optional[TurnLimits] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None\n      public attributes: paths, reader, formatter, sessions, states (AgentState), limits (TurnLimits), clock (default time.time), logger\n    def now(self) -> float   # returns self.clock()\n    def read(self, run: Path) -> LiveRun   # every time.time() of today's read becomes self.now()\n      Journal: \"launched\", \"started\" and \"result\" as today. An event of type RunJournal.HAND_STOP_TYPE ends the run: ended \"stopped-by-hand\", stopped True. Any other event whose \"key\" is a started agent's key marks that agent failed (detail = str(event.get(\"error\") or event.get(\"result\") or event[\"type\"])[:BLOCKED_WIDTH]) and does not end the run. Any other event ends the run as today. A failed agent counts as returned for the QUIET_END_S completion. SESSION_EXITED is as today.\n      Per agent: stats = reader.agent_stats(...) (model, tokens as today); activity = reader.agent_activity(...); limit = limits.limit_of(activity.agent_type); blocked reasons as today for a returned agent; state = states.state_of(done, failed, bool(reasons), bool(ended), stopped, activity, limit, now).\n      duration_s: now - activity.first_row_at for a WORKING or SILENT agent with a first row, else stats.duration as today.\n      result: these parts joined by \" · \", in this order, each only when it applies: \"❌ failed: <detail>\" (failed agent); \"🧢 capped at <turns>/<limit> turns\" (CAPPED); \"⏹️ stopped by hand\" (STOPPED); \"⏳ <pending_tool> call running for <formatter.short(now - pending_since)>, timeout <formatter.short(deadline - pending_since)>\" (WORKING with a deadline not passed); \"🔇 silent for <formatter.short(now - last_row_at)>\" (SILENT); then today's \"⛔ blocked by ...\" reasons and summary of a returned agent. An agent with none of the new evidence keeps today's text exactly.\n      LiveRun: failed = bool(ended) and not stopped and any FAILED_WORDS word in ended; stopped; waiting_until = max(states.call_deadline(activity)) over agents not returned and not failed when the run has not ended, else None; the rest as today.\n\n8. tests/harness/progress/live/helpers.py (module tests.harness.progress.live.helpers), functions:\n    def stamp(at: float) -> str   # datetime.fromtimestamp(at).isoformat(timespec=\"seconds\")\n    def a_row(at: float, ident: str, content: Optional[List[JsonTypes.Object]] = None) -> JsonTypes.Object   # {\"timestamp\": stamp(at), \"message\": {\"id\": ident, \"model\": \"claude-sonnet-5\", \"usage\": {\"input_tokens\": 1000, \"output_tokens\": 1000}, \"content\": content or []}}\n    def a_tool_use(ident: str, name: str, timeout_ms: Optional[int] = None) -> JsonTypes.Object\n    def a_tool_result(ident: str) -> JsonTypes.Object\n    def agent_limits(base: Path, limits: Dict[str, int]) -> Path   # writes <base>/agents/<type>.md with front matter \"maxTurns: <n>\", returns <base>/agents\n    def a_state_run(config: Path, main: Path, events: List[JsonTypes.Object], transcripts: Dict[str, List[JsonTypes.Object]], agent_types: Optional[Dict[str, str]] = None, age_s: float = 0) -> Path   # the run of tests.harness.progress.report.helpers.a_ticket_run (same RUN_ID, session and workflow script) with these journal events, then agent-<id>.jsonl per key of transcripts and agent-<id>.meta.json {\"model\": \"claude-sonnet-5\", \"agentType\": agent_types.get(id, \"\")}; every file's mtime set to time.time() - age_s; returns the run folder",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/harness/progress/live/helpers.py tests/harness/progress/live/test_run_reader.py` fails only on imports of the not-yet-written pinned modules (agent_state, turn_limits, run_journal, agent_activity), and `uv run ruff check tests/harness/progress/live` passes.",
    "interface": "Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only; data holders @dataclass(frozen=True) or NamedTuple.\n\n1. bootstrap_harness.reports.progress.models.transcripts.agent_activity.AgentActivity(NamedTuple): agent_type: str; first_row_at: Optional[float]; last_row_at: Optional[float]; turns: int (API calls, each message id once); pending_tool: str (\"\" when none); pending_since: Optional[float]; pending_timeout_s: Optional[float]. TranscriptReader.agent_activity(self, run: Path, agent_id: str) -> AgentActivity reads agent-<id>.jsonl and agent-<id>.meta.json (\"agentType\").\n\n2. bootstrap_harness.reports.progress.live.turn_limits.TurnLimits(agents: Optional[Path] = None, logger: Optional[Logger] = None); limit_of(self, agent_type: str) -> Optional[int]: the front-matter maxTurns of <agents>/<agent_type>.md, None when unknown.\n\n3. bootstrap_harness.reports.progress.live.agent_state.AgentState(logger: Optional[Logger] = None) with DONE \"✅\", WORKING \"🔄\", BLOCKED \"⛔\", FAILED \"❌\", STOPPED \"⏹️\", CAPPED \"🧢\", SILENT \"🔇\", DEADLOCKED \"🪢\", SILENT_AFTER_S = 1200, CALL_TIMEOUT_DEFAULT_S = 600, CALL_TIMEOUT_MAX_S = 3600; call_deadline(activity) -> Optional[float]; capped(activity, limit) -> bool; state_of(done: bool, failed: bool, blocked: bool, run_ended: bool, hand_stopped: bool, activity: AgentActivity, limit: Optional[int], now: float) -> str; deadlocked(blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str].\n\n4. bootstrap_harness.reports.progress.live.run_journal.RunJournal.HAND_STOP_TYPE: ClassVar[str] = \"stopped-by-hand\".\n\n5. bootstrap_harness.reports.progress.models.report.run_agent.RunAgent (@dataclass(frozen=True)): the existing fields state, label, phase, model, duration_s, tokens, result unchanged and in that order, then new fields with defaults: task: str = \"\" (the K<nn> of its label); blocked_files: Tuple[str, ...] = () (the \"file\" of each dict item of its result's blocked_by); turns: int = 0; turn_limit: Optional[int] = None.\n\n6. bootstrap_harness.reports.progress.models.report.live_run.LiveRun (@dataclass(frozen=True)): the existing fields unchanged and in order, then stopped: bool = False (ended by a hand stop) and waiting_until: Optional[float] = None (the latest call deadline of its agents still working while it has not ended). The tokens property is unchanged.\n\n7. bootstrap_harness.reports.progress.live.run_reader.RunReader (existing; RUNNING_TYPES, QUIET_END_S, FAILED_WORDS, SESSION_EXITED, TICKET_ID, BLOCKED_WIDTH, started_at, last_change unchanged)\n    TASK_ID: ClassVar[re.Pattern[str]] = re.compile(r\"\\bK\\d{2}\\b\")\n    def __init__(self, paths: Optional[ProgressPaths] = None, reader: Optional[TranscriptReader] = None, formatter: Optional[ProgressFormat] = None, sessions: Optional[SessionProcesses] = None, states: Optional[AgentState] = None, limits: Optional[TurnLimits] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None\n      public attributes: paths, reader, formatter, sessions, states (AgentState), limits (TurnLimits), clock (default time.time), logger\n    def now(self) -> float   # returns self.clock()\n    def read(self, run: Path) -> LiveRun   # every time.time() of today's read becomes self.now()\n      Journal: \"launched\", \"started\" and \"result\" as today. An event of type RunJournal.HAND_STOP_TYPE ends the run: ended \"stopped-by-hand\", stopped True. Any other event whose \"key\" is a started agent's key marks that agent failed (detail = str(event.get(\"error\") or event.get(\"result\") or event[\"type\"])[:BLOCKED_WIDTH]) and does not end the run. Any other event ends the run as today. A failed agent counts as returned for the QUIET_END_S completion. SESSION_EXITED is as today.\n      Per agent: stats = reader.agent_stats(...) (model, tokens as today); activity = reader.agent_activity(...); limit = limits.limit_of(activity.agent_type); blocked reasons as today for a returned agent; state = states.state_of(done, failed, bool(reasons), bool(ended), stopped, activity, limit, now).\n      duration_s: now - activity.first_row_at for a WORKING or SILENT agent with a first row, else stats.duration as today.\n      result: these parts joined by \" · \", in this order, each only when it applies: \"❌ failed: <detail>\" (failed agent); \"🧢 capped at <turns>/<limit> turns\" (CAPPED); \"⏹️ stopped by hand\" (STOPPED); \"⏳ <pending_tool> call running for <formatter.short(now - pending_since)>, timeout <formatter.short(deadline - pending_since)>\" (WORKING with a deadline not passed); \"🔇 silent for <formatter.short(now - last_row_at)>\" (SILENT); then today's \"⛔ blocked by ...\" reasons and summary of a returned agent. An agent with none of the new evidence keeps today's text exactly.\n      LiveRun: failed = bool(ended) and not stopped and any FAILED_WORDS word in ended; stopped; waiting_until = max(states.call_deadline(activity)) over agents not returned and not failed when the run has not ended, else None; the rest as today.\n\n8. tests/harness/progress/live/helpers.py (module tests.harness.progress.live.helpers), functions:\n    def stamp(at: float) -> str   # datetime.fromtimestamp(at).isoformat(timespec=\"seconds\")\n    def a_row(at: float, ident: str, content: Optional[List[JsonTypes.Object]] = None) -> JsonTypes.Object   # {\"timestamp\": stamp(at), \"message\": {\"id\": ident, \"model\": \"claude-sonnet-5\", \"usage\": {\"input_tokens\": 1000, \"output_tokens\": 1000}, \"content\": content or []}}\n    def a_tool_use(ident: str, name: str, timeout_ms: Optional[int] = None) -> JsonTypes.Object\n    def a_tool_result(ident: str) -> JsonTypes.Object\n    def agent_limits(base: Path, limits: Dict[str, int]) -> Path   # writes <base>/agents/<type>.md with front matter \"maxTurns: <n>\", returns <base>/agents\n    def a_state_run(config: Path, main: Path, events: List[JsonTypes.Object], transcripts: Dict[str, List[JsonTypes.Object]], agent_types: Optional[Dict[str, str]] = None, age_s: float = 0) -> Path   # the run of tests.harness.progress.report.helpers.a_ticket_run (same RUN_ID, session and workflow script) with these journal events, then agent-<id>.jsonl per key of transcripts and agent-<id>.meta.json {\"model\": \"claude-sonnet-5\", \"agentType\": agent_types.get(id, \"\")}; every file's mtime set to time.time() - age_s; returns the run folder",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: the Live runs section shows a long call live, a hand stop, a failed agent, capped, silent and deadlocked agents, and is unchanged otherwise",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/progress/report/sections/test_runs_section_states.py",
      "tests/harness/progress/report/test_progress_bars.py"
    ],
    "brief": "Write the tests, before the code, of the 👥 Live runs section on runs of each state, and of ProgressBars.plan_file_owners.\n\nSpecifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) criteria 1, 2, 5, 7, 8 and 9. REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md): agents that block each other. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md). REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nFiles:\n- tests/harness/progress/report/sections/test_runs_section_states.py: a new folder with no __init__.py, one class TestRunsSectionStates.\n  - Use tests.harness.progress.live.helpers, which another task of this same wave writes. Import it by its full path and call only these pinned signatures, never anything else of that module:\n    - stamp(at: float) -> str: datetime.fromtimestamp(at).isoformat(timespec=\"seconds\")\n    - a_row(at: float, ident: str, content: Optional[List[JsonTypes.Object]] = None) -> JsonTypes.Object: {\"timestamp\": stamp(at), \"message\": {\"id\": ident, \"model\": \"claude-sonnet-5\", \"usage\": {\"input_tokens\": 1000, \"output_tokens\": 1000}, \"content\": content or []}}\n    - a_tool_use(ident: str, name: str, timeout_ms: Optional[int] = None) -> JsonTypes.Object\n    - a_tool_result(ident: str) -> JsonTypes.Object\n    - agent_limits(base: Path, limits: Dict[str, int]) -> Path: writes <base>/agents/<type>.md with front matter \"maxTurns: <n>\" and returns <base>/agents\n    - a_state_run(config: Path, main: Path, events: List[JsonTypes.Object], transcripts: Dict[str, List[JsonTypes.Object]], agent_types: Optional[Dict[str, str]] = None, age_s: float = 0) -> Path: the run of tests.harness.progress.report.helpers.a_ticket_run (same RUN_ID, session and workflow script) with these journal events, then agent-<id>.jsonl per key of transcripts and agent-<id>.meta.json {\"model\": \"claude-sonnet-5\", \"agentType\": agent_types.get(id, \"\")}, every file's mtime set to time.time() - age_s. It returns the run folder.\n  - Use tests.harness.progress.report.helpers (a_repository, running_ticket, started, returned, TICKET) and tests.harness.tickets.helpers as the existing tests/harness/progress/report/test_runs_section.py does.\n  - Text = \"\\n\".join(section.lines(main, section.live_runs(main, None))) with section = RunsSection(runs=RunReader(limits=TurnLimits(...), clock=lambda: now)).\n- tests/harness/progress/report/test_progress_bars.py: add one test to the existing TestProgressBars, and change none of its tests. A PLAN.md whose json block has K01 with files [src/a.py] and K02 with files [src/b.py, src/a.py] gives {\"src/a.py\": \"K01\", \"src/b.py\": \"K02\"}. A missing plan gives {}.\n\nCases of TestRunsSectionStates:\n- Long call: a run whose files are 30 minutes old (age_s=1800), with an agent whose Bash tool_use started 30 minutes ago with a 45-minute timeout, is listed with \"### ⏳\". The same run without the pending call gives \"no workflow run is live\".\n- Hand stop: a run whose journal ends with a stopped-by-hand event is listed with \"### ⏹️\" and \"ended: stopped-by-hand\", its working agent row starts \"| ⏹️ |\", and the count line holds \"· ⏹️ 1 stopped\".\n- Agent failure: an error event keyed to one agent gives the heading \"### ⏳\" (never ❌), the row \"| ❌ |\" and \"· ❌ 1 failed\".\n- Deadlock: a ticket with an approved PLAN.md where K01 owns src/a.py and K02 owns src/b.py. K01 returned blocked_by src/b.py and K02 returned blocked_by src/a.py. The result is the rows \"| 🪢 | T9.01 K01\" and \"| 🪢 | T9.01 K02\", \"🪢 deadlocked with K02\", \"· 🪢 2 deadlocked\" and \"⛔ 0 blocked\". A one-way block stays \"| ⛔ |\" with no 🪢.\n- Capped and silent agents add \"· 🧢 1 capped\" and \"· 🔇 1 silent\".\n- Unchanged (D47): a run with one returned and one working agent and none of the new evidence has exactly the line \"- 👥 Agents: ✅ 1 done · 🔄 1 working · ⛔ 0 blocked\" and no 🪢, 🧢, 🔇 or ⏹️.\n\nRules: AGENT.md \"Tests\". Prove the files load with `uv run --all-packages pytest --collect-only -q <files>`: the only allowed errors are the imports of the pinned modules not written yet and of tests.harness.progress.live.helpers, written in this same wave (TKT-4).\n\nInterface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.\n\nUsed, from the run reader: RunReader(paths=None, reader=None, formatter=None, sessions=None, states: Optional[AgentState] = None, limits: Optional[TurnLimits] = None, clock: Optional[Callable[[], float]] = None, logger=None) with public attributes states (AgentState) and limits, now() -> float, read(run) -> LiveRun. RunAgent gains task: str = \"\", blocked_files: Tuple[str, ...] = (), turns: int = 0, turn_limit: Optional[int] = None. LiveRun gains stopped: bool = False, waiting_until: Optional[float] = None. AgentState: DONE \"✅\", WORKING \"🔄\", BLOCKED \"⛔\", FAILED \"❌\", STOPPED \"⏹️\", CAPPED \"🧢\", SILENT \"🔇\", DEADLOCKED \"🪢\", CALL_TIMEOUT_MAX_S = 3600, deadlocked(blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str]. TurnLimits(agents: Optional[Path] = None, logger=None).\n\n1. bootstrap_harness.reports.progress.report.progress_bars.ProgressBars (existing, every member unchanged), new public method:\n    def plan_file_owners(self, plan: Path) -> Dict[str, str]\n      - maps each path of each task's \"files\" in the json block of PLAN.md (the block plan_task_ids reads) to that task's \"id\"; the first task listing a file wins\n      - {} when the plan is missing or its block does not parse; never raises\n\n2. bootstrap_harness.reports.progress.report.sections.runs_section.RunsSection (existing; constructor, RECENT_END_S, TABLE_HEAD and the public signatures live_runs(self, main: Path, target: Optional[Path]) -> List[LiveRun] and lines(self, main: Path, runs: List[LiveRun]) -> List[str] unchanged)\n    - the current time is self.runs.now(), never time.time()\n    - live_runs: a journal folder is skipped unread only when now - self.runs.last_change(folder) > max(self.workflows.RUN_STALLED_S, AgentState.CALL_TIMEOUT_MAX_S)\n    - a run that has not ended is listed when now - run.last_change <= self.workflows.RUN_STALLED_S, or when run.waiting_until is not None and now <= run.waiting_until; an ended run is listed as today (not failed and changed within RECENT_END_S), so a hand-stopped run (not failed) is listed for RECENT_END_S after its stop\n    - heading icon: \"⏹️\" when run.stopped, else today's (\"❌\"/\"🏁\" when ended, \"⏳\" live); the rest of the heading as today, \" · ended: <run.ended>\" included\n    - deadlock: when the run names one ticket, owners = self.bars.plan_file_owners(<ledger folder of the ticket>/PLAN.md); blocked = {agent.task: agent.blocked_files for each agent whose state is AgentState.BLOCKED and whose task is not \"\"}; dead = self.runs.states.deadlocked(blocked, owners); each agent whose task is in dead is shown with state \"🪢\" and its result prefixed \"🪢 deadlocked with <the other tasks of dead, sorted, joined by ', '> · \"\n    - the count line: \"- 👥 Agents: ✅ {done} done · 🔄 {working} working · ⛔ {blocked} blocked\" (counted after the deadlock pass), then, in this order and only when the count is above 0: \" · ❌ {n} failed\", \" · ⏹️ {n} stopped\", \" · 🧢 {n} capped\", \" · 🔇 {n} silent\", \" · 🪢 {n} deadlocked\"\n    - the agent table rows and the tokens-by-model line as today",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/harness/progress/report/sections/test_runs_section_states.py tests/harness/progress/report/test_progress_bars.py` collects or fails only on imports of the not-yet-written pinned modules and of tests.harness.progress.live.helpers (written in the same wave), the existing tests of test_progress_bars.py are unchanged, and `uv run ruff check tests/harness/progress/report` passes.",
    "interface": "Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.\n\nUsed, from the run reader: RunReader(paths=None, reader=None, formatter=None, sessions=None, states: Optional[AgentState] = None, limits: Optional[TurnLimits] = None, clock: Optional[Callable[[], float]] = None, logger=None) with public attributes states (AgentState) and limits, now() -> float, read(run) -> LiveRun. RunAgent gains task: str = \"\", blocked_files: Tuple[str, ...] = (), turns: int = 0, turn_limit: Optional[int] = None. LiveRun gains stopped: bool = False, waiting_until: Optional[float] = None. AgentState: DONE \"✅\", WORKING \"🔄\", BLOCKED \"⛔\", FAILED \"❌\", STOPPED \"⏹️\", CAPPED \"🧢\", SILENT \"🔇\", DEADLOCKED \"🪢\", CALL_TIMEOUT_MAX_S = 3600, deadlocked(blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str]. TurnLimits(agents: Optional[Path] = None, logger=None).\n\n1. bootstrap_harness.reports.progress.report.progress_bars.ProgressBars (existing, every member unchanged), new public method:\n    def plan_file_owners(self, plan: Path) -> Dict[str, str]\n      - maps each path of each task's \"files\" in the json block of PLAN.md (the block plan_task_ids reads) to that task's \"id\"; the first task listing a file wins\n      - {} when the plan is missing or its block does not parse; never raises\n\n2. bootstrap_harness.reports.progress.report.sections.runs_section.RunsSection (existing; constructor, RECENT_END_S, TABLE_HEAD and the public signatures live_runs(self, main: Path, target: Optional[Path]) -> List[LiveRun] and lines(self, main: Path, runs: List[LiveRun]) -> List[str] unchanged)\n    - the current time is self.runs.now(), never time.time()\n    - live_runs: a journal folder is skipped unread only when now - self.runs.last_change(folder) > max(self.workflows.RUN_STALLED_S, AgentState.CALL_TIMEOUT_MAX_S)\n    - a run that has not ended is listed when now - run.last_change <= self.workflows.RUN_STALLED_S, or when run.waiting_until is not None and now <= run.waiting_until; an ended run is listed as today (not failed and changed within RECENT_END_S), so a hand-stopped run (not failed) is listed for RECENT_END_S after its stop\n    - heading icon: \"⏹️\" when run.stopped, else today's (\"❌\"/\"🏁\" when ended, \"⏳\" live); the rest of the heading as today, \" · ended: <run.ended>\" included\n    - deadlock: when the run names one ticket, owners = self.bars.plan_file_owners(<ledger folder of the ticket>/PLAN.md); blocked = {agent.task: agent.blocked_files for each agent whose state is AgentState.BLOCKED and whose task is not \"\"}; dead = self.runs.states.deadlocked(blocked, owners); each agent whose task is in dead is shown with state \"🪢\" and its result prefixed \"🪢 deadlocked with <the other tasks of dead, sorted, joined by ', '> · \"\n    - the count line: \"- 👥 Agents: ✅ {done} done · 🔄 {working} working · ⛔ {blocked} blocked\" (counted after the deadlock pass), then, in this order and only when the count is above 0: \" · ❌ {n} failed\", \" · ⏹️ {n} stopped\", \" · 🧢 {n} capped\", \" · 🔇 {n} silent\", \" · 🪢 {n} deadlocked\"\n    - the agent table rows and the tokens-by-model line as today",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: the Milestone shows an open ticket with no live run as stopped and a pull request line only with a number",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/progress/report/sections/test_milestone_section.py",
      "tests/harness/progress/report/sections/fixed_pull_request.py"
    ],
    "brief": "Write the tests, before the code, of two milestone rules of the progress report. An open (running) ticket whose run is not live shows ⏹️ stopped. The pull request line of a ticket in review shows only when it carries a pull request number.\n\nSpecifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) criteria 4, 6 and 9. REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nFile: tests/harness/progress/report/sections/test_milestone_section.py, one class TestMilestoneSection. The folder is new and has no __init__.py. Another task of this wave adds a second file to it.\n\nCases:\n- Stopped: with tests.harness.progress.report.helpers a_repository and running_ticket (the ticket open, state.json written) and no run, the milestone lines of the phase PHASE (tests.harness.tickets.helpers) hold \"- ⏹️ T9.01\" and \"stopped: open, but no run of it is live\".\n- Live: with a live a_ticket_run(..., gate_done_verify_running()) the line is \"- 🔄 T9.01\" with \"running\", as today.\n- Pull request line: a GroupFacts built by hand with one GroupRow in state \"review\" (read tickets/group/models/group_row.py and reports/progress/models/report/group_facts.py for their fields), and a MilestoneSection given a stand-in GroupReport subclass whose pull_request_line returns a fixed text. Hand-written stand-ins, no unittest.mock.\n  - \" · #null ✅0 ❌0 ⏳0 ⏭️0\" (gh's answer for a branch with no pull request) leaves no \"#null\" and no \"✅0\" in the line.\n  - \"\" adds nothing.\n  - \" · #12 ✅3 ❌0 ⏳1 ⏭️0\" is kept whole.\n\nRules: AGENT.md \"Tests\". Prove the file loads with `uv run --all-packages pytest --collect-only -q <file>` (TKT-4). The module exists already, so it must collect cleanly.\n\nInterface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.\n\nbootstrap_harness.reports.progress.report.sections.milestone_section.MilestoneSection (existing; constructor MilestoneSection(groups: Optional[TicketGroups] = None, group_report: Optional[GroupReport] = None, bars: Optional[ProgressBars] = None, logger: Optional[Logger] = None) and the public signatures facts(main, refs) -> GroupFacts, usage_line() -> str, milestone_lines(self, main: Path, facts: GroupFacts) -> List[str], waiting_lines(self, main: Path, facts: GroupFacts) -> List[str] unchanged)\n    STOPPED_ICON: ClassVar[str] = \"⏹️\"\n    STOPPED_LABEL: ClassVar[str] = \"stopped: open, but no run of it is live\"\n    PULL_REQUEST_NUMBER: ClassVar[re.Pattern[str]] = re.compile(r\"^ · #\\d+ \")\n    - milestone_lines reads once live = self.groups.workflows.live_tickets(main, \"ticket-run\") (LiveWorkflows of bootstrap_harness.tickets.start.live_workflows, unchanged). A row of state \"running\" whose ticket is not in live is written \"- ⏹️ <ticket>  <title> · stopped: open, but no run of it is live\" followed by the rest of today's line (🧩 tasks, 📄 files, ⛓️, ▶️, 🗂️). A \"running\" row whose ticket is live, and every other state, are unchanged. waiting_lines is unchanged.\n    - a row of state \"review\": the text of self.group_report.pull_request_line(main, row.ticket) is appended only when PULL_REQUEST_NUMBER matches it; \"\" and \" · #null ...\" add nothing.\n    - bootstrap_harness.tickets.group.group_report.GroupReport is unchanged.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/harness/progress/report/sections/test_milestone_section.py` collects without error, its stopped and `#null` tests fail on today's code, and `uv run ruff check tests/harness/progress/report/sections` passes.",
    "interface": "Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.\n\nbootstrap_harness.reports.progress.report.sections.milestone_section.MilestoneSection (existing; constructor MilestoneSection(groups: Optional[TicketGroups] = None, group_report: Optional[GroupReport] = None, bars: Optional[ProgressBars] = None, logger: Optional[Logger] = None) and the public signatures facts(main, refs) -> GroupFacts, usage_line() -> str, milestone_lines(self, main: Path, facts: GroupFacts) -> List[str], waiting_lines(self, main: Path, facts: GroupFacts) -> List[str] unchanged)\n    STOPPED_ICON: ClassVar[str] = \"⏹️\"\n    STOPPED_LABEL: ClassVar[str] = \"stopped: open, but no run of it is live\"\n    PULL_REQUEST_NUMBER: ClassVar[re.Pattern[str]] = re.compile(r\"^ · #\\d+ \")\n    - milestone_lines reads once live = self.groups.workflows.live_tickets(main, \"ticket-run\") (LiveWorkflows of bootstrap_harness.tickets.start.live_workflows, unchanged). A row of state \"running\" whose ticket is not in live is written \"- ⏹️ <ticket>  <title> · stopped: open, but no run of it is live\" followed by the rest of today's line (🧩 tasks, 📄 files, ⛓️, ▶️, 🗂️). A \"running\" row whose ticket is live, and every other state, are unchanged. waiting_lines is unchanged.\n    - a row of state \"review\": the text of self.group_report.pull_request_line(main, row.ticket) is appended only when PULL_REQUEST_NUMBER matches it; \"\" and \" · #null ...\" add nothing.\n    - bootstrap_harness.tickets.group.group_report.GroupReport is unchanged.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Implement AgentActivity, TranscriptReader.agent_activity and TurnLimits",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/reports/progress/models/transcripts/agent_activity.py",
      ".claude/scripts/bootstrap_harness/reports/progress/transcripts/transcript_reader.py",
      ".claude/scripts/bootstrap_harness/reports/progress/live/turn_limits.py"
    ],
    "brief": "Implement the evidence readers of the agent states: the AgentActivity data holder, TranscriptReader.agent_activity (rows, turns, the pending tool call, the agent's type) and TurnLimits (the maxTurns of .claude/agents/<type>.md).\n\nSpecifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md): each state from its own evidence. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md): turns against the limit. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): change no existing method of TranscriptReader.\n\nRules:\n- AGENT.md \"Harness code\" and TKT-33 (docs/harness/rules/tkt-33.md): standard library only, NamedTuple data holder, no module docstring, a Google docstring on every class and method with Attributes listing constants, the two banners with async after sync, the logger as last argument stored by the class, `Optional`/`List` from typing and never `|`, never Any or object (use JsonTypes of bootstrap_harness.models.json_types), British English.\n- TranscriptReader is silent by design (its Notes), so agent_activity follows its per-row helpers' \"Runs for every event\" note, or logs one DEBUG line like agent_stats.\n- The tests are tests/harness/progress/transcripts/test_agent_activity.py and tests/harness/progress/live/test_turn_limits.py, written by K01. If a test contradicts the pinned interface, report it in blocked_by and do not change the test (TKT-19).\n\nInterface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only, data holders are NamedTuple or @dataclass(frozen=True).\n\n1. bootstrap_harness.reports.progress.models.transcripts.agent_activity (file .claude/scripts/bootstrap_harness/reports/progress/models/transcripts/agent_activity.py)\nclass AgentActivity(NamedTuple):  # what an agent's transcript and meta file tell of its activity\n    agent_type: str                     # \"agentType\" of agent-<id>.meta.json, \"\" when the file or the key is missing\n    first_row_at: Optional[float]       # seconds since the epoch of its earliest timestamped transcript row, None without one\n    last_row_at: Optional[float]        # of its latest timestamped row, None without one\n    turns: int                          # its API calls, each message id counted once: len(TranscriptReader.api_calls(rows))\n    pending_tool: str                   # \"name\" of its last tool_use block that no later tool_result answers, \"\" when none\n    pending_since: Optional[float]      # timestamp of the row holding that tool_use, None when none\n    pending_timeout_s: Optional[float]  # that tool_use's input[\"timeout\"] (milliseconds) / 1000; None when absent, not an int or float, or a bool\n\n2. bootstrap_harness.reports.progress.transcripts.transcript_reader.TranscriptReader (existing class, every existing member unchanged), new public method:\n    def agent_activity(self, run: Path, agent_id: str) -> AgentActivity\n      - reads <run>/agent-<agent_id>.jsonl (missing file: no rows) and <run>/agent-<agent_id>.meta.json (missing: agent_type \"\")\n      - moments come from stamp_of(row), turns from api_calls(rows)\n      - a tool_use block is {\"type\": \"tool_use\", \"id\": str, \"name\": str, \"input\": dict} inside row[\"message\"][\"content\"] when that is a list; a tool_result block is {\"type\": \"tool_result\", \"tool_use_id\": str} in a later row's row[\"message\"][\"content\"]; a row whose content is not a list holds no block\n      - never raises on a malformed row\n\n3. bootstrap_harness.reports.progress.live.turn_limits (file .claude/scripts/bootstrap_harness/reports/progress/live/turn_limits.py)\nclass TurnLimits:\n    AGENTS_FOLDER: ClassVar[Path] = Path(__file__).resolve().parents[5] / \"agents\"   # .claude/agents\n    MAX_TURNS: ClassVar[re.Pattern[str]]   # a front-matter line \"maxTurns: <int>\"\n    def __init__(self, agents: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # self.agents = agents or AGENTS_FOLDER; self.logger as AGENT.md says\n    def limit_of(self, agent_type: str) -> Optional[int]\n      - the maxTurns of the front matter (between the first two \"---\" lines) of <agents>/<agent_type>.md\n      - None for an empty agent_type, a missing or unreadable file, or no maxTurns line in the front matter; never raises",
    "done_when": "`uv run pytest tests/harness/progress/transcripts tests/harness/progress/live/test_turn_limits.py tests/harness/progress/test_progress_tokens.py -n 2` passes, `uv run ruff check .claude/scripts/bootstrap_harness/reports/progress` and `uv run ruff format --check` on the three files pass, and `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only, data holders are NamedTuple or @dataclass(frozen=True).\n\n1. bootstrap_harness.reports.progress.models.transcripts.agent_activity (file .claude/scripts/bootstrap_harness/reports/progress/models/transcripts/agent_activity.py)\nclass AgentActivity(NamedTuple):  # what an agent's transcript and meta file tell of its activity\n    agent_type: str                     # \"agentType\" of agent-<id>.meta.json, \"\" when the file or the key is missing\n    first_row_at: Optional[float]       # seconds since the epoch of its earliest timestamped transcript row, None without one\n    last_row_at: Optional[float]        # of its latest timestamped row, None without one\n    turns: int                          # its API calls, each message id counted once: len(TranscriptReader.api_calls(rows))\n    pending_tool: str                   # \"name\" of its last tool_use block that no later tool_result answers, \"\" when none\n    pending_since: Optional[float]      # timestamp of the row holding that tool_use, None when none\n    pending_timeout_s: Optional[float]  # that tool_use's input[\"timeout\"] (milliseconds) / 1000; None when absent, not an int or float, or a bool\n\n2. bootstrap_harness.reports.progress.transcripts.transcript_reader.TranscriptReader (existing class, every existing member unchanged), new public method:\n    def agent_activity(self, run: Path, agent_id: str) -> AgentActivity\n      - reads <run>/agent-<agent_id>.jsonl (missing file: no rows) and <run>/agent-<agent_id>.meta.json (missing: agent_type \"\")\n      - moments come from stamp_of(row), turns from api_calls(rows)\n      - a tool_use block is {\"type\": \"tool_use\", \"id\": str, \"name\": str, \"input\": dict} inside row[\"message\"][\"content\"] when that is a list; a tool_result block is {\"type\": \"tool_result\", \"tool_use_id\": str} in a later row's row[\"message\"][\"content\"]; a row whose content is not a list holds no block\n      - never raises on a malformed row\n\n3. bootstrap_harness.reports.progress.live.turn_limits (file .claude/scripts/bootstrap_harness/reports/progress/live/turn_limits.py)\nclass TurnLimits:\n    AGENTS_FOLDER: ClassVar[Path] = Path(__file__).resolve().parents[5] / \"agents\"   # .claude/agents\n    MAX_TURNS: ClassVar[re.Pattern[str]]   # a front-matter line \"maxTurns: <int>\"\n    def __init__(self, agents: Optional[Path] = None, logger: Optional[Logger] = None) -> None   # self.agents = agents or AGENTS_FOLDER; self.logger as AGENT.md says\n    def limit_of(self, agent_type: str) -> Optional[int]\n      - the maxTurns of the front matter (between the first two \"---\" lines) of <agents>/<agent_type>.md\n      - None for an empty agent_type, a missing or unreadable file, or no maxTurns line in the front matter; never raises",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Implement RunJournal and the progress.py stop sub-command",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/reports/progress/live/run_journal.py",
      ".claude/scripts/bootstrap_harness/reports/progress/commands/progress_command.py"
    ],
    "brief": "Implement the hand stop. RunJournal appends a `stopped-by-hand` event to a run's journal.jsonl once, and `progress.py stop --run <run id> [--reason <text>]` lets the person record it. The command can run twice and does nothing the second time (TKT-23, docs/harness/rules/tkt-23.md).\n\nSpecifications: REQ-T06-13 criterion 5 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md). Its Proposed `hscaffold ticket status --stopped` is the engine's, and the bootstrap harness records the stop with this sub-command. UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D34 (docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): every existing sub-command, exit code and printed text stays as it is.\n\nIn ProgressCommand:\n- Route \"stop\" in handle.\n- Add STOP_USAGE.\n- Add the stop paragraph and the new legend icons to USAGE and to the class docstring's usage Notes.\n- Update the handle docstring.\n\nThe command file .claude/scripts/reports/progress.py does not change.\n\nRules: AGENT.md \"Harness code\" and TKT-33 (docs/harness/rules/tkt-33.md): standard library only, Google docstrings, banners, the logger as last argument, INFO for what was done, a refusal the command prints itself logged at INFO, lazy log arguments, `encoding=\"utf-8\"`, no `|`. The tests are tests/harness/progress/records/test_run_journal.py and tests/harness/progress/test_progress_stop.py (K03). Report any contradiction with the pinned interface in blocked_by (TKT-19).\n\nInterface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.\n\n1. bootstrap_harness.reports.progress.live.run_journal (file .claude/scripts/bootstrap_harness/reports/progress/live/run_journal.py)\nclass RunJournal:\n    HAND_STOP_TYPE: ClassVar[str] = \"stopped-by-hand\"\n    DEFAULT_REASON: ClassVar[str] = \"stopped by the person\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def stopped_by_hand(self, run: Path) -> bool\n      - True when <run>/journal.jsonl holds a JSON line whose \"type\" is HAND_STOP_TYPE; False otherwise, a missing journal included\n    def record_stop(self, run: Path, reason: str = \"\", at: Optional[float] = None) -> bool\n      - when stopped_by_hand(run): writes nothing and returns False (TKT-23)\n      - else appends one line json.dumps({\"type\": HAND_STOP_TYPE, \"at\": time.strftime(\"%Y-%m-%dT%H:%M:%S\", time.localtime(at if at is not None else time.time())), \"reason\": reason or DEFAULT_REASON}) + \"\\n\" to <run>/journal.jsonl (encoding=\"utf-8\", append mode), logs it at INFO and returns True\n\n2. bootstrap_harness.reports.progress.commands.progress_command.ProgressCommand (existing; every existing sub-command unchanged; the command file .claude/scripts/reports/progress.py unchanged)\n    STOP_USAGE: ClassVar[str] = \"usage: progress.py stop --run <run id> [--reason <text>]\"\n    handle([\"stop\", \"--run\", <run id>, optionally \"--reason\", <text>]) -> int:\n      - no value after --run: prints STOP_USAGE to stderr, returns 2\n      - self.paths.find_run(run_id) is None: prints \"⚠️ No workflow run <run id> found for this project.\" to stdout, returns 1\n      - else RunJournal(self.logger).record_stop(run, reason); prints \"recorded the stop of run <run id>\" when it returned True, \"already recorded\" when False; returns 0\n    USAGE gains the line \"python3 .claude/scripts/reports/progress.py stop --run <run id> [--reason <text>]\" with one paragraph on it, and its Legend gains: ⏹️ stopped by hand · 🧢 capped at its turn limit · 🔇 silent · 🪢 deadlocked.",
    "done_when": "`uv run pytest tests/harness/progress/records tests/harness/progress/test_progress_stop.py tests/harness/progress/test_progress.py -n 2` passes, `uv run ruff check` and `uv run ruff format --check` on the two files pass, and `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.\n\n1. bootstrap_harness.reports.progress.live.run_journal (file .claude/scripts/bootstrap_harness/reports/progress/live/run_journal.py)\nclass RunJournal:\n    HAND_STOP_TYPE: ClassVar[str] = \"stopped-by-hand\"\n    DEFAULT_REASON: ClassVar[str] = \"stopped by the person\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def stopped_by_hand(self, run: Path) -> bool\n      - True when <run>/journal.jsonl holds a JSON line whose \"type\" is HAND_STOP_TYPE; False otherwise, a missing journal included\n    def record_stop(self, run: Path, reason: str = \"\", at: Optional[float] = None) -> bool\n      - when stopped_by_hand(run): writes nothing and returns False (TKT-23)\n      - else appends one line json.dumps({\"type\": HAND_STOP_TYPE, \"at\": time.strftime(\"%Y-%m-%dT%H:%M:%S\", time.localtime(at if at is not None else time.time())), \"reason\": reason or DEFAULT_REASON}) + \"\\n\" to <run>/journal.jsonl (encoding=\"utf-8\", append mode), logs it at INFO and returns True\n\n2. bootstrap_harness.reports.progress.commands.progress_command.ProgressCommand (existing; every existing sub-command unchanged; the command file .claude/scripts/reports/progress.py unchanged)\n    STOP_USAGE: ClassVar[str] = \"usage: progress.py stop --run <run id> [--reason <text>]\"\n    handle([\"stop\", \"--run\", <run id>, optionally \"--reason\", <text>]) -> int:\n      - no value after --run: prints STOP_USAGE to stderr, returns 2\n      - self.paths.find_run(run_id) is None: prints \"⚠️ No workflow run <run id> found for this project.\" to stdout, returns 1\n      - else RunJournal(self.logger).record_stop(run, reason); prints \"recorded the stop of run <run id>\" when it returned True, \"already recorded\" when False; returns 0\n    USAGE gains the line \"python3 .claude/scripts/reports/progress.py stop --run <run id> [--reason <text>]\" with one paragraph on it, and its Legend gains: ⏹️ stopped by hand · 🧢 capped at its turn limit · 🔇 silent · 🪢 deadlocked.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "Implement the stopped open ticket and the numbered pull request line in the Milestone section",
    "agent": "implementer",
    "depends_on": [
      "K06"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/reports/progress/report/sections/milestone_section.py"
    ],
    "brief": "In MilestoneSection, write an open (running) ticket whose run is not live as ⏹️ stopped. The liveness comes from LiveWorkflows.live_tickets(main, \"ticket-run\"), read once per milestone_lines. Append the pull request text of a ticket in review only when it carries a pull request number: gh answers \"null null\" for a branch with no pull request, which today gives \"#null\". GroupReport (tickets/group) stays unchanged, so that the ticket's code stays in reports/progress. That is an assumption of the plan.\n\nSpecifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) criteria 4, 6 and 9 and its measure: no open ticket without a live run shown as live. REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): every other line is unchanged.\n\nPass the live set to the private _detail. waiting_lines (approved rows) needs no live set: approved tickets are never \"running\". Update the class docstring's Attributes and Notes.\n\nRules: AGENT.md \"Harness code\" and TKT-33 (docs/harness/rules/tkt-33.md): Google docstrings, banners, DEBUG for decisions, no `|`, British English. The tests are tests/harness/progress/report/sections/test_milestone_section.py (K06). Every existing test of tests/harness/progress and tests/harness/tickets (tickets.py watch prints the same template) must pass unchanged. If an existing test expects 🔄 for an open ticket with no live run, report it in blocked_by and do not change it (TKT-19).\n\nInterface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.\n\nbootstrap_harness.reports.progress.report.sections.milestone_section.MilestoneSection (existing; constructor MilestoneSection(groups: Optional[TicketGroups] = None, group_report: Optional[GroupReport] = None, bars: Optional[ProgressBars] = None, logger: Optional[Logger] = None) and the public signatures facts(main, refs) -> GroupFacts, usage_line() -> str, milestone_lines(self, main: Path, facts: GroupFacts) -> List[str], waiting_lines(self, main: Path, facts: GroupFacts) -> List[str] unchanged)\n    STOPPED_ICON: ClassVar[str] = \"⏹️\"\n    STOPPED_LABEL: ClassVar[str] = \"stopped: open, but no run of it is live\"\n    PULL_REQUEST_NUMBER: ClassVar[re.Pattern[str]] = re.compile(r\"^ · #\\d+ \")\n    - milestone_lines reads once live = self.groups.workflows.live_tickets(main, \"ticket-run\") (LiveWorkflows of bootstrap_harness.tickets.start.live_workflows, unchanged). A row of state \"running\" whose ticket is not in live is written \"- ⏹️ <ticket>  <title> · stopped: open, but no run of it is live\" followed by the rest of today's line (🧩 tasks, 📄 files, ⛓️, ▶️, 🗂️). A \"running\" row whose ticket is live, and every other state, are unchanged. waiting_lines is unchanged.\n    - a row of state \"review\": the text of self.group_report.pull_request_line(main, row.ticket) is appended only when PULL_REQUEST_NUMBER matches it; \"\" and \" · #null ...\" add nothing.\n    - bootstrap_harness.tickets.group.group_report.GroupReport is unchanged.",
    "done_when": "`uv run pytest tests/harness/progress/report/sections/test_milestone_section.py tests/harness/progress/report/test_progress_report.py tests/harness/tickets -n 2` passes, `uv run ruff check` and `uv run ruff format --check` on milestone_section.py pass, and `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.\n\nbootstrap_harness.reports.progress.report.sections.milestone_section.MilestoneSection (existing; constructor MilestoneSection(groups: Optional[TicketGroups] = None, group_report: Optional[GroupReport] = None, bars: Optional[ProgressBars] = None, logger: Optional[Logger] = None) and the public signatures facts(main, refs) -> GroupFacts, usage_line() -> str, milestone_lines(self, main: Path, facts: GroupFacts) -> List[str], waiting_lines(self, main: Path, facts: GroupFacts) -> List[str] unchanged)\n    STOPPED_ICON: ClassVar[str] = \"⏹️\"\n    STOPPED_LABEL: ClassVar[str] = \"stopped: open, but no run of it is live\"\n    PULL_REQUEST_NUMBER: ClassVar[re.Pattern[str]] = re.compile(r\"^ · #\\d+ \")\n    - milestone_lines reads once live = self.groups.workflows.live_tickets(main, \"ticket-run\") (LiveWorkflows of bootstrap_harness.tickets.start.live_workflows, unchanged). A row of state \"running\" whose ticket is not in live is written \"- ⏹️ <ticket>  <title> · stopped: open, but no run of it is live\" followed by the rest of today's line (🧩 tasks, 📄 files, ⛓️, ▶️, 🗂️). A \"running\" row whose ticket is live, and every other state, are unchanged. waiting_lines is unchanged.\n    - a row of state \"review\": the text of self.group_report.pull_request_line(main, row.ticket) is appended only when PULL_REQUEST_NUMBER matches it; \"\" and \" · #null ...\" add nothing.\n    - bootstrap_harness.tickets.group.group_report.GroupReport is unchanged.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "Implement AgentState: the state rules and the deadlock cycles",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K07"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py"
    ],
    "brief": "Implement AgentState, the one place that decides an agent's state from its evidence. It also gives the deadline of a pending tool call, whether the agent is capped at its turn limit, and which blocked tasks deadlock.\n\nSpecifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md): live, working, stopped, deadlocked, silent, capped and failed, each from its own evidence. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md). REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nThe constants are the plan's assumptions:\n- SILENT_AFTER_S is 20 minutes, the longest quiet the harness already allows a run (LiveWorkflows.RUN_STALLED_S). It stands for the Proposed `orchestrator.silent-after-s`.\n- A call with no timeout gets 600 s, Bash's longest.\n- No call is waited on longer than one hour.\n\nWrite them under the class docstring's Notes.\n\nRules: AGENT.md \"Harness code\" and TKT-33 (docs/harness/rules/tkt-33.md): standard library only, Google docstrings with every constant under Attributes, banners, the logger as last argument, DEBUG for decisions, typing generics, no `|`, British English. The tests are tests/harness/progress/live/test_agent_state.py (K02). Report any contradiction with the pinned interface in blocked_by (TKT-19).\n\nInterface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.\n\n1. bootstrap_harness.reports.progress.models.transcripts.agent_activity (file .claude/scripts/bootstrap_harness/reports/progress/models/transcripts/agent_activity.py)\nclass AgentActivity(NamedTuple):\n    agent_type: str                     # \"agentType\" of agent-<id>.meta.json, \"\" when missing\n    first_row_at: Optional[float]       # earliest timestamped transcript row, seconds since the epoch, None without one\n    last_row_at: Optional[float]        # latest timestamped row, None without one\n    turns: int                          # API calls, each message id counted once\n    pending_tool: str                   # name of the last unanswered tool_use, \"\" when none\n    pending_since: Optional[float]      # timestamp of the row holding it, None when none\n    pending_timeout_s: Optional[float]  # its input timeout in seconds, None when not given\n\n2. bootstrap_harness.reports.progress.live.agent_state (file .claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py)\nclass AgentState:\n    DONE: ClassVar[str] = \"✅\"\n    WORKING: ClassVar[str] = \"🔄\"\n    BLOCKED: ClassVar[str] = \"⛔\"\n    FAILED: ClassVar[str] = \"❌\"\n    STOPPED: ClassVar[str] = \"⏹️\"\n    CAPPED: ClassVar[str] = \"🧢\"\n    SILENT: ClassVar[str] = \"🔇\"\n    DEADLOCKED: ClassVar[str] = \"🪢\"\n    SILENT_AFTER_S: ClassVar[int] = 20 * 60\n    CALL_TIMEOUT_DEFAULT_S: ClassVar[int] = 600\n    CALL_TIMEOUT_MAX_S: ClassVar[int] = 60 * 60\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def call_deadline(self, activity: AgentActivity) -> Optional[float]\n      - None when activity.pending_tool is \"\" or activity.pending_since is None\n      - else pending_since + min(pending_timeout_s if not None else CALL_TIMEOUT_DEFAULT_S, CALL_TIMEOUT_MAX_S)\n    def capped(self, activity: AgentActivity, limit: Optional[int]) -> bool\n      - limit is not None and activity.turns >= limit\n    def state_of(self, done: bool, failed: bool, blocked: bool, run_ended: bool, hand_stopped: bool, activity: AgentActivity, limit: Optional[int], now: float) -> str\n      - the first rule that holds wins:\n        1. failed -> FAILED\n        2. done and capped(activity, limit) -> CAPPED\n        3. done and blocked -> BLOCKED\n        4. done -> DONE\n        5. run_ended and hand_stopped -> STOPPED\n        6. run_ended -> FAILED\n        7. capped(activity, limit) -> CAPPED\n        8. call_deadline(activity) is not None and now <= call_deadline(activity) -> WORKING\n        9. activity.last_row_at is not None and now - activity.last_row_at > SILENT_AFTER_S -> SILENT\n        10. otherwise WORKING\n    def deadlocked(self, blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str]\n      - blocked maps a task ID (\"K01\") to the files it is blocked by; owners maps a file to the task ID owning it in PLAN.md\n      - an edge task -> owners[file] for each blocking file whose owner is known and is not the task itself\n      - returns the tasks that lie on a cycle of these edges (a task only pointing into a cycle is not returned); empty set when there is no cycle\n      - never raises",
    "done_when": "`uv run pytest tests/harness/progress/live/test_agent_state.py -n 2` passes, `uv run ruff check` and `uv run ruff format --check` on agent_state.py pass, and `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.\n\n1. bootstrap_harness.reports.progress.models.transcripts.agent_activity (file .claude/scripts/bootstrap_harness/reports/progress/models/transcripts/agent_activity.py)\nclass AgentActivity(NamedTuple):\n    agent_type: str                     # \"agentType\" of agent-<id>.meta.json, \"\" when missing\n    first_row_at: Optional[float]       # earliest timestamped transcript row, seconds since the epoch, None without one\n    last_row_at: Optional[float]        # latest timestamped row, None without one\n    turns: int                          # API calls, each message id counted once\n    pending_tool: str                   # name of the last unanswered tool_use, \"\" when none\n    pending_since: Optional[float]      # timestamp of the row holding it, None when none\n    pending_timeout_s: Optional[float]  # its input timeout in seconds, None when not given\n\n2. bootstrap_harness.reports.progress.live.agent_state (file .claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py)\nclass AgentState:\n    DONE: ClassVar[str] = \"✅\"\n    WORKING: ClassVar[str] = \"🔄\"\n    BLOCKED: ClassVar[str] = \"⛔\"\n    FAILED: ClassVar[str] = \"❌\"\n    STOPPED: ClassVar[str] = \"⏹️\"\n    CAPPED: ClassVar[str] = \"🧢\"\n    SILENT: ClassVar[str] = \"🔇\"\n    DEADLOCKED: ClassVar[str] = \"🪢\"\n    SILENT_AFTER_S: ClassVar[int] = 20 * 60\n    CALL_TIMEOUT_DEFAULT_S: ClassVar[int] = 600\n    CALL_TIMEOUT_MAX_S: ClassVar[int] = 60 * 60\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def call_deadline(self, activity: AgentActivity) -> Optional[float]\n      - None when activity.pending_tool is \"\" or activity.pending_since is None\n      - else pending_since + min(pending_timeout_s if not None else CALL_TIMEOUT_DEFAULT_S, CALL_TIMEOUT_MAX_S)\n    def capped(self, activity: AgentActivity, limit: Optional[int]) -> bool\n      - limit is not None and activity.turns >= limit\n    def state_of(self, done: bool, failed: bool, blocked: bool, run_ended: bool, hand_stopped: bool, activity: AgentActivity, limit: Optional[int], now: float) -> str\n      - the first rule that holds wins:\n        1. failed -> FAILED\n        2. done and capped(activity, limit) -> CAPPED\n        3. done and blocked -> BLOCKED\n        4. done -> DONE\n        5. run_ended and hand_stopped -> STOPPED\n        6. run_ended -> FAILED\n        7. capped(activity, limit) -> CAPPED\n        8. call_deadline(activity) is not None and now <= call_deadline(activity) -> WORKING\n        9. activity.last_row_at is not None and now - activity.last_row_at > SILENT_AFTER_S -> SILENT\n        10. otherwise WORKING\n    def deadlocked(self, blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str]\n      - blocked maps a task ID (\"K01\") to the files it is blocked by; owners maps a file to the task ID owning it in PLAN.md\n      - an edge task -> owners[file] for each blocking file whose owner is known and is not the task itself\n      - returns the tasks that lie on a cycle of these edges (a task only pointing into a cycle is not returned); empty set when there is no cycle\n      - never raises",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "The progress-stop skill for the hand stop (TKT-34)",
    "agent": "doc-writer",
    "depends_on": [
      "K09"
    ],
    "files": [
      ".claude/skills/progress-stop/SKILL.md",
      ".claude/rules/command-skills.json"
    ],
    "brief": "Every command the person runs is a skill (TKT-34, docs/harness/rules/tkt-34.md, D40). The person records a hand stop (REQ-T06-13 criterion 5, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md; UC-F5-10, docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), so `python3 .claude/scripts/reports/progress.py stop --run <run id> [--reason <text>]` needs its skill.\n\nFiles:\n- .claude/skills/progress-stop/SKILL.md, written exactly in the shape of .claude/skills/progress-review/SKILL.md:\n  - its front matter: name progress-stop, and a description that names the command and says when to use it (the person says a run was stopped by hand, or types /progress-stop --run <run id>);\n  - the three steps: run the command with the arguments unchanged, relay the output in full, say so when the exit code is not 0;\n  - \"Add no behaviour of your own\".\n- .claude/rules/command-skills.json: one entry {\"skill\": \"progress-stop\", \"command\": \"python3 .claude/scripts/reports/progress.py stop\", \"arguments\": \"--run <run id> [--reason <text>]\", \"confirmed\": false}, placed beside the progress-review entry. Change no other entry.\n\nWrite plain British English with no em dash.",
    "done_when": "`uv run pytest tests/harness/command_skills -n 2` passes, and .claude/rules/command-skills.json lists progress-stop with its SKILL.md naming the command.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "Implement the states in RunReader, RunAgent and LiveRun",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K07",
      "K08",
      "K09"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/reports/progress/live/run_reader.py",
      ".claude/scripts/bootstrap_harness/reports/progress/models/report/run_agent.py",
      ".claude/scripts/bootstrap_harness/reports/progress/models/report/live_run.py"
    ],
    "brief": "Make RunReader.read build every agent's and every run's state from its own evidence through AgentState, TranscriptReader.agent_activity, TurnLimits and RunJournal.HAND_STOP_TYPE. It also takes an injected clock. RunAgent and LiveRun gain the pinned fields, with defaults so that every existing caller still works.\n\nThe behaviours:\n- A run waiting on a long call is live within the call's timeout.\n- One agent's failure marks that agent and never the run.\n- A working agent's time runs from its first row.\n- A hand stop shows.\n- An agent is capped at its turn limit, or silent.\n- A run with none of this new evidence reads exactly as today.\n\nSpecifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) criteria 1, 2, 3, 5, 7, 8 and 9, and its measure: no run marked failed for one agent's failure. REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md). REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md). REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nThe callers construct RunReader positionally with three arguments (ProgressReport) or with keywords. Keep the logger last and update the class docstring's Attributes and Notes.\n\nRules: AGENT.md \"Harness code\" and TKT-33 (docs/harness/rules/tkt-33.md): @dataclass(frozen=True) with defaulted fields after the existing ones, Google docstrings listing the new attributes, banners, DEBUG for decisions, `Callable`/`Optional` from typing, no `|`, British English. The tests are tests/harness/progress/live/test_run_reader.py with tests/harness/progress/live/helpers.py (K04), and every existing test of tests/harness/progress must still pass unchanged. Report any contradiction in blocked_by (TKT-19).\n\nInterface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only; data holders @dataclass(frozen=True) or NamedTuple.\n\n1. bootstrap_harness.reports.progress.models.transcripts.agent_activity.AgentActivity(NamedTuple): agent_type: str; first_row_at: Optional[float]; last_row_at: Optional[float]; turns: int (API calls, each message id once); pending_tool: str (\"\" when none); pending_since: Optional[float]; pending_timeout_s: Optional[float]. TranscriptReader.agent_activity(self, run: Path, agent_id: str) -> AgentActivity reads agent-<id>.jsonl and agent-<id>.meta.json (\"agentType\").\n\n2. bootstrap_harness.reports.progress.live.turn_limits.TurnLimits(agents: Optional[Path] = None, logger: Optional[Logger] = None); limit_of(self, agent_type: str) -> Optional[int]: the front-matter maxTurns of <agents>/<agent_type>.md, None when unknown.\n\n3. bootstrap_harness.reports.progress.live.agent_state.AgentState(logger: Optional[Logger] = None) with DONE \"✅\", WORKING \"🔄\", BLOCKED \"⛔\", FAILED \"❌\", STOPPED \"⏹️\", CAPPED \"🧢\", SILENT \"🔇\", DEADLOCKED \"🪢\", SILENT_AFTER_S = 1200, CALL_TIMEOUT_DEFAULT_S = 600, CALL_TIMEOUT_MAX_S = 3600; call_deadline(activity) -> Optional[float]; capped(activity, limit) -> bool; state_of(done: bool, failed: bool, blocked: bool, run_ended: bool, hand_stopped: bool, activity: AgentActivity, limit: Optional[int], now: float) -> str; deadlocked(blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str].\n\n4. bootstrap_harness.reports.progress.live.run_journal.RunJournal.HAND_STOP_TYPE: ClassVar[str] = \"stopped-by-hand\".\n\n5. bootstrap_harness.reports.progress.models.report.run_agent.RunAgent (@dataclass(frozen=True)): the existing fields state, label, phase, model, duration_s, tokens, result unchanged and in that order, then new fields with defaults: task: str = \"\" (the K<nn> of its label); blocked_files: Tuple[str, ...] = () (the \"file\" of each dict item of its result's blocked_by); turns: int = 0; turn_limit: Optional[int] = None.\n\n6. bootstrap_harness.reports.progress.models.report.live_run.LiveRun (@dataclass(frozen=True)): the existing fields unchanged and in order, then stopped: bool = False (ended by a hand stop) and waiting_until: Optional[float] = None (the latest call deadline of its agents still working while it has not ended). The tokens property is unchanged.\n\n7. bootstrap_harness.reports.progress.live.run_reader.RunReader (existing; RUNNING_TYPES, QUIET_END_S, FAILED_WORDS, SESSION_EXITED, TICKET_ID, BLOCKED_WIDTH, started_at, last_change unchanged)\n    TASK_ID: ClassVar[re.Pattern[str]] = re.compile(r\"\\bK\\d{2}\\b\")\n    def __init__(self, paths: Optional[ProgressPaths] = None, reader: Optional[TranscriptReader] = None, formatter: Optional[ProgressFormat] = None, sessions: Optional[SessionProcesses] = None, states: Optional[AgentState] = None, limits: Optional[TurnLimits] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None\n      public attributes: paths, reader, formatter, sessions, states (AgentState), limits (TurnLimits), clock (default time.time), logger\n    def now(self) -> float   # returns self.clock()\n    def read(self, run: Path) -> LiveRun   # every time.time() of today's read becomes self.now()\n      Journal: \"launched\", \"started\" and \"result\" as today. An event of type RunJournal.HAND_STOP_TYPE ends the run: ended \"stopped-by-hand\", stopped True. Any other event whose \"key\" is a started agent's key marks that agent failed (detail = str(event.get(\"error\") or event.get(\"result\") or event[\"type\"])[:BLOCKED_WIDTH]) and does not end the run. Any other event ends the run as today. A failed agent counts as returned for the QUIET_END_S completion. SESSION_EXITED is as today.\n      Per agent: stats = reader.agent_stats(...) (model, tokens as today); activity = reader.agent_activity(...); limit = limits.limit_of(activity.agent_type); blocked reasons as today for a returned agent; state = states.state_of(done, failed, bool(reasons), bool(ended), stopped, activity, limit, now).\n      duration_s: now - activity.first_row_at for a WORKING or SILENT agent with a first row, else stats.duration as today.\n      result: these parts joined by \" · \", in this order, each only when it applies: \"❌ failed: <detail>\" (failed agent); \"🧢 capped at <turns>/<limit> turns\" (CAPPED); \"⏹️ stopped by hand\" (STOPPED); \"⏳ <pending_tool> call running for <formatter.short(now - pending_since)>, timeout <formatter.short(deadline - pending_since)>\" (WORKING with a deadline not passed); \"🔇 silent for <formatter.short(now - last_row_at)>\" (SILENT); then today's \"⛔ blocked by ...\" reasons and summary of a returned agent. An agent with none of the new evidence keeps today's text exactly.\n      LiveRun: failed = bool(ended) and not stopped and any FAILED_WORDS word in ended; stopped; waiting_until = max(states.call_deadline(activity)) over agents not returned and not failed when the run has not ended, else None; the rest as today.\n\n8. tests/harness/progress/live/helpers.py (module tests.harness.progress.live.helpers), functions:\n    def stamp(at: float) -> str   # datetime.fromtimestamp(at).isoformat(timespec=\"seconds\")\n    def a_row(at: float, ident: str, content: Optional[List[JsonTypes.Object]] = None) -> JsonTypes.Object   # {\"timestamp\": stamp(at), \"message\": {\"id\": ident, \"model\": \"claude-sonnet-5\", \"usage\": {\"input_tokens\": 1000, \"output_tokens\": 1000}, \"content\": content or []}}\n    def a_tool_use(ident: str, name: str, timeout_ms: Optional[int] = None) -> JsonTypes.Object\n    def a_tool_result(ident: str) -> JsonTypes.Object\n    def agent_limits(base: Path, limits: Dict[str, int]) -> Path   # writes <base>/agents/<type>.md with front matter \"maxTurns: <n>\", returns <base>/agents\n    def a_state_run(config: Path, main: Path, events: List[JsonTypes.Object], transcripts: Dict[str, List[JsonTypes.Object]], agent_types: Optional[Dict[str, str]] = None, age_s: float = 0) -> Path   # the run of tests.harness.progress.report.helpers.a_ticket_run (same RUN_ID, session and workflow script) with these journal events, then agent-<id>.jsonl per key of transcripts and agent-<id>.meta.json {\"model\": \"claude-sonnet-5\", \"agentType\": agent_types.get(id, \"\")}; every file's mtime set to time.time() - age_s; returns the run folder",
    "done_when": "`uv run pytest tests/harness/progress/live tests/harness/progress/transcripts tests/harness/progress/report/test_runs_section.py tests/harness/progress/report/test_progress_report.py tests/harness/progress/test_progress.py -n 2` passes, `uv run ruff check` and `uv run ruff format --check` on the three files pass, and `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only; data holders @dataclass(frozen=True) or NamedTuple.\n\n1. bootstrap_harness.reports.progress.models.transcripts.agent_activity.AgentActivity(NamedTuple): agent_type: str; first_row_at: Optional[float]; last_row_at: Optional[float]; turns: int (API calls, each message id once); pending_tool: str (\"\" when none); pending_since: Optional[float]; pending_timeout_s: Optional[float]. TranscriptReader.agent_activity(self, run: Path, agent_id: str) -> AgentActivity reads agent-<id>.jsonl and agent-<id>.meta.json (\"agentType\").\n\n2. bootstrap_harness.reports.progress.live.turn_limits.TurnLimits(agents: Optional[Path] = None, logger: Optional[Logger] = None); limit_of(self, agent_type: str) -> Optional[int]: the front-matter maxTurns of <agents>/<agent_type>.md, None when unknown.\n\n3. bootstrap_harness.reports.progress.live.agent_state.AgentState(logger: Optional[Logger] = None) with DONE \"✅\", WORKING \"🔄\", BLOCKED \"⛔\", FAILED \"❌\", STOPPED \"⏹️\", CAPPED \"🧢\", SILENT \"🔇\", DEADLOCKED \"🪢\", SILENT_AFTER_S = 1200, CALL_TIMEOUT_DEFAULT_S = 600, CALL_TIMEOUT_MAX_S = 3600; call_deadline(activity) -> Optional[float]; capped(activity, limit) -> bool; state_of(done: bool, failed: bool, blocked: bool, run_ended: bool, hand_stopped: bool, activity: AgentActivity, limit: Optional[int], now: float) -> str; deadlocked(blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str].\n\n4. bootstrap_harness.reports.progress.live.run_journal.RunJournal.HAND_STOP_TYPE: ClassVar[str] = \"stopped-by-hand\".\n\n5. bootstrap_harness.reports.progress.models.report.run_agent.RunAgent (@dataclass(frozen=True)): the existing fields state, label, phase, model, duration_s, tokens, result unchanged and in that order, then new fields with defaults: task: str = \"\" (the K<nn> of its label); blocked_files: Tuple[str, ...] = () (the \"file\" of each dict item of its result's blocked_by); turns: int = 0; turn_limit: Optional[int] = None.\n\n6. bootstrap_harness.reports.progress.models.report.live_run.LiveRun (@dataclass(frozen=True)): the existing fields unchanged and in order, then stopped: bool = False (ended by a hand stop) and waiting_until: Optional[float] = None (the latest call deadline of its agents still working while it has not ended). The tokens property is unchanged.\n\n7. bootstrap_harness.reports.progress.live.run_reader.RunReader (existing; RUNNING_TYPES, QUIET_END_S, FAILED_WORDS, SESSION_EXITED, TICKET_ID, BLOCKED_WIDTH, started_at, last_change unchanged)\n    TASK_ID: ClassVar[re.Pattern[str]] = re.compile(r\"\\bK\\d{2}\\b\")\n    def __init__(self, paths: Optional[ProgressPaths] = None, reader: Optional[TranscriptReader] = None, formatter: Optional[ProgressFormat] = None, sessions: Optional[SessionProcesses] = None, states: Optional[AgentState] = None, limits: Optional[TurnLimits] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None\n      public attributes: paths, reader, formatter, sessions, states (AgentState), limits (TurnLimits), clock (default time.time), logger\n    def now(self) -> float   # returns self.clock()\n    def read(self, run: Path) -> LiveRun   # every time.time() of today's read becomes self.now()\n      Journal: \"launched\", \"started\" and \"result\" as today. An event of type RunJournal.HAND_STOP_TYPE ends the run: ended \"stopped-by-hand\", stopped True. Any other event whose \"key\" is a started agent's key marks that agent failed (detail = str(event.get(\"error\") or event.get(\"result\") or event[\"type\"])[:BLOCKED_WIDTH]) and does not end the run. Any other event ends the run as today. A failed agent counts as returned for the QUIET_END_S completion. SESSION_EXITED is as today.\n      Per agent: stats = reader.agent_stats(...) (model, tokens as today); activity = reader.agent_activity(...); limit = limits.limit_of(activity.agent_type); blocked reasons as today for a returned agent; state = states.state_of(done, failed, bool(reasons), bool(ended), stopped, activity, limit, now).\n      duration_s: now - activity.first_row_at for a WORKING or SILENT agent with a first row, else stats.duration as today.\n      result: these parts joined by \" · \", in this order, each only when it applies: \"❌ failed: <detail>\" (failed agent); \"🧢 capped at <turns>/<limit> turns\" (CAPPED); \"⏹️ stopped by hand\" (STOPPED); \"⏳ <pending_tool> call running for <formatter.short(now - pending_since)>, timeout <formatter.short(deadline - pending_since)>\" (WORKING with a deadline not passed); \"🔇 silent for <formatter.short(now - last_row_at)>\" (SILENT); then today's \"⛔ blocked by ...\" reasons and summary of a returned agent. An agent with none of the new evidence keeps today's text exactly.\n      LiveRun: failed = bool(ended) and not stopped and any FAILED_WORDS word in ended; stopped; waiting_until = max(states.call_deadline(activity)) over agents not returned and not failed when the run has not ended, else None; the rest as today.\n\n8. tests/harness/progress/live/helpers.py (module tests.harness.progress.live.helpers), functions:\n    def stamp(at: float) -> str   # datetime.fromtimestamp(at).isoformat(timespec=\"seconds\")\n    def a_row(at: float, ident: str, content: Optional[List[JsonTypes.Object]] = None) -> JsonTypes.Object   # {\"timestamp\": stamp(at), \"message\": {\"id\": ident, \"model\": \"claude-sonnet-5\", \"usage\": {\"input_tokens\": 1000, \"output_tokens\": 1000}, \"content\": content or []}}\n    def a_tool_use(ident: str, name: str, timeout_ms: Optional[int] = None) -> JsonTypes.Object\n    def a_tool_result(ident: str) -> JsonTypes.Object\n    def agent_limits(base: Path, limits: Dict[str, int]) -> Path   # writes <base>/agents/<type>.md with front matter \"maxTurns: <n>\", returns <base>/agents\n    def a_state_run(config: Path, main: Path, events: List[JsonTypes.Object], transcripts: Dict[str, List[JsonTypes.Object]], agent_types: Optional[Dict[str, str]] = None, age_s: float = 0) -> Path   # the run of tests.harness.progress.report.helpers.a_ticket_run (same RUN_ID, session and workflow script) with these journal events, then agent-<id>.jsonl per key of transcripts and agent-<id>.meta.json {\"model\": \"claude-sonnet-5\", \"agentType\": agent_types.get(id, \"\")}; every file's mtime set to time.time() - age_s; returns the run folder",
    "wave": 4
  },
  {
    "id": "K11",
    "title": "Implement the states in the Live runs section and ProgressBars.plan_file_owners",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/reports/progress/report/sections/runs_section.py",
      ".claude/scripts/bootstrap_harness/reports/progress/report/progress_bars.py"
    ],
    "brief": "Make the 👥 Live runs section show the new states.\n\n- A run waiting on a call within its timeout stays listed live.\n- A hand-stopped run is listed with ⏹️.\n- Deadlocked agents show 🪢. Their tasks own each other's blocking files, read from PLAN.md through the new ProgressBars.plan_file_owners.\n- The count line adds failed, stopped, capped, silent and deadlocked counts only when they are above 0.\n- A run with none of these states prints exactly today's section.\n\nSpecifications: REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) criteria 1, 2, 5, 7, 8 and 9 and its measure. REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md). REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md). REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md). UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nUpdate the class docstring's Notes: the run listing rule with the call deadline, the hand stop, the deadlock. ProgressReport does not change: RunsSection's constructor stays as it is.\n\nRules: AGENT.md \"Harness code\" and TKT-33 (docs/harness/rules/tkt-33.md): Google docstrings, banners, DEBUG for decisions, dataclasses.replace on the frozen RunAgent, no `|`, `encoding=\"utf-8\"`, British English. The tests are tests/harness/progress/report/sections/test_runs_section_states.py and the new test of tests/harness/progress/report/test_progress_bars.py (K05). The existing tests/harness/progress/report/test_runs_section.py and test_progress_report.py must pass unchanged. Report any contradiction in blocked_by (TKT-19).\n\nInterface (the tests and the code meet on it): Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.\n\nUsed, from the run reader: RunReader(paths=None, reader=None, formatter=None, sessions=None, states: Optional[AgentState] = None, limits: Optional[TurnLimits] = None, clock: Optional[Callable[[], float]] = None, logger=None) with public attributes states (AgentState) and limits, now() -> float, read(run) -> LiveRun. RunAgent gains task: str = \"\", blocked_files: Tuple[str, ...] = (), turns: int = 0, turn_limit: Optional[int] = None. LiveRun gains stopped: bool = False, waiting_until: Optional[float] = None. AgentState: DONE \"✅\", WORKING \"🔄\", BLOCKED \"⛔\", FAILED \"❌\", STOPPED \"⏹️\", CAPPED \"🧢\", SILENT \"🔇\", DEADLOCKED \"🪢\", CALL_TIMEOUT_MAX_S = 3600, deadlocked(blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str]. TurnLimits(agents: Optional[Path] = None, logger=None).\n\n1. bootstrap_harness.reports.progress.report.progress_bars.ProgressBars (existing, every member unchanged), new public method:\n    def plan_file_owners(self, plan: Path) -> Dict[str, str]\n      - maps each path of each task's \"files\" in the json block of PLAN.md (the block plan_task_ids reads) to that task's \"id\"; the first task listing a file wins\n      - {} when the plan is missing or its block does not parse; never raises\n\n2. bootstrap_harness.reports.progress.report.sections.runs_section.RunsSection (existing; constructor, RECENT_END_S, TABLE_HEAD and the public signatures live_runs(self, main: Path, target: Optional[Path]) -> List[LiveRun] and lines(self, main: Path, runs: List[LiveRun]) -> List[str] unchanged)\n    - the current time is self.runs.now(), never time.time()\n    - live_runs: a journal folder is skipped unread only when now - self.runs.last_change(folder) > max(self.workflows.RUN_STALLED_S, AgentState.CALL_TIMEOUT_MAX_S)\n    - a run that has not ended is listed when now - run.last_change <= self.workflows.RUN_STALLED_S, or when run.waiting_until is not None and now <= run.waiting_until; an ended run is listed as today (not failed and changed within RECENT_END_S), so a hand-stopped run (not failed) is listed for RECENT_END_S after its stop\n    - heading icon: \"⏹️\" when run.stopped, else today's (\"❌\"/\"🏁\" when ended, \"⏳\" live); the rest of the heading as today, \" · ended: <run.ended>\" included\n    - deadlock: when the run names one ticket, owners = self.bars.plan_file_owners(<ledger folder of the ticket>/PLAN.md); blocked = {agent.task: agent.blocked_files for each agent whose state is AgentState.BLOCKED and whose task is not \"\"}; dead = self.runs.states.deadlocked(blocked, owners); each agent whose task is in dead is shown with state \"🪢\" and its result prefixed \"🪢 deadlocked with <the other tasks of dead, sorted, joined by ', '> · \"\n    - the count line: \"- 👥 Agents: ✅ {done} done · 🔄 {working} working · ⛔ {blocked} blocked\" (counted after the deadlock pass), then, in this order and only when the count is above 0: \" · ❌ {n} failed\", \" · ⏹️ {n} stopped\", \" · 🧢 {n} capped\", \" · 🔇 {n} silent\", \" · 🪢 {n} deadlocked\"\n    - the agent table rows and the tokens-by-model line as today",
    "done_when": "`uv run pytest tests/harness/progress/report/sections/test_runs_section_states.py tests/harness/progress/report/test_progress_bars.py tests/harness/progress/report/test_runs_section.py tests/harness/progress/report/test_progress_report.py tests/harness/progress/live -n 2` passes, `uv run ruff check` and `uv run ruff format --check` on the two files pass, and `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Package root: .claude/scripts (on pytest's pythonpath), package bootstrap_harness. Harness code: standard library only.\n\nUsed, from the run reader: RunReader(paths=None, reader=None, formatter=None, sessions=None, states: Optional[AgentState] = None, limits: Optional[TurnLimits] = None, clock: Optional[Callable[[], float]] = None, logger=None) with public attributes states (AgentState) and limits, now() -> float, read(run) -> LiveRun. RunAgent gains task: str = \"\", blocked_files: Tuple[str, ...] = (), turns: int = 0, turn_limit: Optional[int] = None. LiveRun gains stopped: bool = False, waiting_until: Optional[float] = None. AgentState: DONE \"✅\", WORKING \"🔄\", BLOCKED \"⛔\", FAILED \"❌\", STOPPED \"⏹️\", CAPPED \"🧢\", SILENT \"🔇\", DEADLOCKED \"🪢\", CALL_TIMEOUT_MAX_S = 3600, deadlocked(blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str]. TurnLimits(agents: Optional[Path] = None, logger=None).\n\n1. bootstrap_harness.reports.progress.report.progress_bars.ProgressBars (existing, every member unchanged), new public method:\n    def plan_file_owners(self, plan: Path) -> Dict[str, str]\n      - maps each path of each task's \"files\" in the json block of PLAN.md (the block plan_task_ids reads) to that task's \"id\"; the first task listing a file wins\n      - {} when the plan is missing or its block does not parse; never raises\n\n2. bootstrap_harness.reports.progress.report.sections.runs_section.RunsSection (existing; constructor, RECENT_END_S, TABLE_HEAD and the public signatures live_runs(self, main: Path, target: Optional[Path]) -> List[LiveRun] and lines(self, main: Path, runs: List[LiveRun]) -> List[str] unchanged)\n    - the current time is self.runs.now(), never time.time()\n    - live_runs: a journal folder is skipped unread only when now - self.runs.last_change(folder) > max(self.workflows.RUN_STALLED_S, AgentState.CALL_TIMEOUT_MAX_S)\n    - a run that has not ended is listed when now - run.last_change <= self.workflows.RUN_STALLED_S, or when run.waiting_until is not None and now <= run.waiting_until; an ended run is listed as today (not failed and changed within RECENT_END_S), so a hand-stopped run (not failed) is listed for RECENT_END_S after its stop\n    - heading icon: \"⏹️\" when run.stopped, else today's (\"❌\"/\"🏁\" when ended, \"⏳\" live); the rest of the heading as today, \" · ended: <run.ended>\" included\n    - deadlock: when the run names one ticket, owners = self.bars.plan_file_owners(<ledger folder of the ticket>/PLAN.md); blocked = {agent.task: agent.blocked_files for each agent whose state is AgentState.BLOCKED and whose task is not \"\"}; dead = self.runs.states.deadlocked(blocked, owners); each agent whose task is in dead is shown with state \"🪢\" and its result prefixed \"🪢 deadlocked with <the other tasks of dead, sorted, joined by ', '> · \"\n    - the count line: \"- 👥 Agents: ✅ {done} done · 🔄 {working} working · ⛔ {blocked} blocked\" (counted after the deadlock pass), then, in this order and only when the count is above 0: \" · ❌ {n} failed\", \" · ⏹️ {n} stopped\", \" · 🧢 {n} capped\", \" · 🔇 {n} silent\", \" · 🪢 {n} deadlocked\"\n    - the agent table rows and the tokens-by-model line as today",
    "wave": 5
  },
  {
    "id": "K13",
    "title": "Document the agent and run states in the progress report page",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K11",
      "K12",
      "K14"
    ],
    "files": [
      "docs/harness/progress-report.md"
    ],
    "brief": "Update docs/harness/progress-report.md, the page of the 2-minute progress report, with what this ticket delivered. Read the code first: .claude/scripts/bootstrap_harness/reports/progress/live/ (agent_state.py, run_reader.py, run_journal.py, turn_limits.py), report/sections/runs_section.py, report/sections/milestone_section.py and commands/progress_command.py.\n\nWhat the page must say:\n- **The states and their evidence (a table):**\n  - live run: within RUN_STALLED_S, or waiting on a tool call within its timeout;\n  - ✅ done, 🔄 working (its time from its first row), ⛔ blocked;\n  - 🪢 deadlocked: tasks blocked by each other's PLAN.md files;\n  - ❌ failed: a journal event keyed to the agent, which never fails the run;\n  - ⏹️ stopped by hand: the `stopped-by-hand` journal event;\n  - 🧢 capped: turns reach the maxTurns of .claude/agents/<type>.md;\n  - 🔇 silent: no row for 20 minutes and no call within its timeout.\n- **Values:** the timeouts (600 s default, one hour at most) and the 20-minute silence threshold, as the plan's assumptions.\n- **Milestone:** ⏹️ for an open ticket with no live run, and the pull request line only with a number.\n- **Count line:** the new counts.\n- **Hand stop:** recorded through the `/progress-stop` skill, which runs `progress.py stop --run <run id> [--reason <text>]`. Never tell the person to type the command (TKT-34, docs/harness/rules/tkt-34.md).\n- **Example and legend:** update both.\n- **D47:** a run with none of these states prints exactly the report of before.\n\nLink, by relative path, REQ-T06-13 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), REQ-T06-06 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), REQ-T06-18 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), REQ-T06-10 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md), UC-F5-10 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWrite plain British English with no em dash, and change no specification of docs/specs/.",
    "done_when": "docs/harness/progress-report.md lists the eight agent states with their evidence, the ⏹️ run heading and the ⏹️ stopped open ticket, the `/progress-stop` skill, the pull request rule and the thresholds, with working relative links to the six pages, and `uv run pytest tests/harness/progress tests/harness/command_skills -n 2` passes.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
