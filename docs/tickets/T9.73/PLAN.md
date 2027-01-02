# 🎫 T9.73: The queues of a run, measured

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-33](../../specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md)
- [📌 REQ-T06-12: The done check writes one verdict file](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md)
- [📌 REQ-T06-31: Heavy checks never wait on themselves and keep their temporary files with their run](../../specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)
- [📌 REQ-T06-28: Running agents and starts per minute are capped across every session of the machine](../../specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md)
- [📌 REQ-T06-05: Journal and resume](../../specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md)
- [📌 REQ-T01-03: Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [📏 BR-F5-08: The start rule](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)
- [📝 UC-F7-06: Write the efficiency report of a phase](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)
- [🗃️ E-F5-03: Run journal](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md)
- [📜 D67: Faster tickets with the same gates](../../specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)
- [📜 D47: v2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [Architecture](../../technical/architecture.md#managed-files-and-the-orchestrator)
- [Parity](../../technical/parity.md#speed-ups-still-to-build)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)
- [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
<!-- /ticket:specs -->

## 📑 Summary

T9.73 measures the queues of a run. It adds optional fields and events only, and leaves every step, verdict and exit code as they are today (D47). The plan has 19 tasks in three waves. Wave 1 has 7 test-writers, one per behaviour. Wave 2 has 9 implementers, one layer each. The last wave has 3 doc-writers. The five criteria are covered this way:
(1) DoneVerdict gains started, ended, duration-s and slot-wait-s. HeavySlot measures its wait (waited_s), and DoneGate stamps every verdict with a clock it is given.
(2) CheckTouchedHook records a slot-give-up event in the run's journal (state.json). It finds the ticket and task from the worktree folder name, `<ticket>-<task>`.
(3) JournalEvent gains task and waited-s, and JournalEventKind gains slot-give-up and throttle-wait. ThrottleSlot gains waited-s and wait-reason. MachineThrottle.take writes a throttle-wait event through an optional JournalRecorder, and AgentCall's default throttle is wired to the run's journal in `.git`.
(4) A new StartQueueLog, in `module/ticket/start/rule/queue/queue.py`, writes one PROGRESS.md event per distinct reason the start rule holds an approved ticket, and a 'Build run started' event. StartRule exposes these to the group run, and judge() writes nothing.
(5) TicketFacts gains approval-to-start-s and held-reasons, filled by PhaseFactsReader from stamped PROGRESS.md events. EfficiencyCollection prints them, with `not known` when a time is missing.
Every implementer depends on its tests. The READMEs of every folder whose code changes, and the 'speed-ups still to build' entry of docs/technical/parity.md, are updated last. No `changes` entry is needed: every signature change adds an optional argument, so no caller has to follow.

## 🧐 Assumptions

- REQ-T06-33 is still proposed, waiting for the owner's confirmation of its "(Proposed)" items, so the definition of a distinct refusal reason in criterion 4 is taken as written.
- REQ-T06-31, which sets when a hand-back check gives up, is also proposed, with `orchestrator.hand-back-wait-s` at its default of 1,200.
- The roadmap row names only REQ-T06-33 and D67: the other requirements, the business rule, the use cases and the entity are those the requirement builds on.
- The names and formats of the new fields, events and journal entries are not specified: the most conservative option is to add them and change no existing field, step, verdict or exit code.
- "The start of its first build run" is read as the first run that builds the ticket's plan after its approval, not a planning run.
- The change is made in the engine only: no page asks this ticket to change the bootstrap harness.
- T9.71 is a prerequisite of T9.73 (it is listed among the prerequisites' interfaces), so T9.73 cannot start until it is done. The plan gives tasks the files T9.71 holds that this ticket must change: call.py (K12), the TicketFacts model and its tests (K15, K07), and the READMEs of module/ticket, module/rule, engine/orchestrator, model/module/ticket, model/module/rule and model/engine/orchestrator/run/journal (K17, K18). Each goes to one task only. This adds no wait beyond the prerequisite's.
- The run's journal is state.json in the Git directory of the main checkout (E-F5-03), so AgentCall's default throttle records into JournalRecorder(project / '.git', ticket), and only when the call names a ticket. A call outside a begun run writes nothing.
- The wait of the done gate's one take of the heavy slot in initialize() is charged to the first heavy step run, since every step runs inside that one slot. An end-to-end step also counts its wait for the end-to-end lock, which is taken with the slot. Every other step waited 0.0.
- Checks that are not applicable get started = ended = the moment they were judged, a duration of 0.0 and a slot wait of 0.0, so that no check of a verdict lacks its times (REQ-T06-33 Measure).
- The hand-back hook finds its run from the name of its worktree folder, '<ticket>-<task>', as WorktreeFolder.worktree_path names it, and the journal from the common Git directory. When neither is found, nothing is recorded and the decision is unchanged.
- A start-rule reason is distinct by its exact text. The rule's reasons name only the rule, tickets and files, and no time or count (the (Proposed) item of REQ-T06-33 criterion 4, taken as written). Only refusals of tickets whose plan is approved are recorded, and judge() writes nothing, because the board's views call it.
- The start of a ticket's first build run is marked by a new PROGRESS.md event, 'Build run started', written by the group run when it starts a ticket. The approval is the existing 'Plan approved' event. This follows TICKET.md's reading that the first build run is the first run that builds the approved plan.
- The names and formats of the new fields, events and journal entries are not specified. They are added as optional fields and new enum members, and no existing field, step, verdict or exit code changes (D47).
- The new test folders tests/engine/orchestrator/limit/throttle/throttle/ and tests/module/ticket/start/rule/rule/queue/ are sub-folders because their parents are at the five-file limit. tests/engine/orchestrator/run/journal/journal/ and tests/module/ticket/progress/progress/ follow the rule that the test classes of one source file share a folder named after it.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K21](#k21) | 8 of 8 |
| 2 | [K08](#k08), [K10](#k10), [K11](#k11), [K14](#k14), [K15](#k15) | 5 of 5 |
| 3 | [K09](#k09), [K12](#k12), [K13](#k13), [K16](#k16), [K17](#k17) | 5 of 5 |
| 4 | [K18](#k18), [K19](#k19), [K20](#k20) | 3 of 3 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: each check of the verdict file holds its times | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests: the done gate times each check and its slot wait | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests: journal events name a task and the time it waited | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Tests: the throttle keeps each agent's wait in the run's journal | 🧪 test-writer | none | [K11](#k11), [K12](#k12) |
| 1 | [K05](#k05) Tests: a hand-back check that gives up records an event of the run | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests: the start rule's refusals are recorded once per reason | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests: the facts of a phase give the time from approval to the first build run | 🧪 test-writer | none | [K15](#k15), [K16](#k16) |
| 2 | [K08](#k08) DoneVerdict holds each check's times | 🐍 implementer | [K01](#k01) | [K09](#k09), [K17](#k17) |
| 2 | [K10](#k10) Journal events name a task and the time it waited | 🐍 implementer | [K03](#k03) | [K12](#k12), [K13](#k13), [K17](#k17) |
| 2 | [K11](#k11) ThrottleSlot holds the time its agent waited and why | 🐍 implementer | [K04](#k04) | [K12](#k12), [K17](#k17) |
| 2 | [K14](#k14) The start rule records its refusals and the first build run's start | 🐍 implementer | [K06](#k06) | [K18](#k18), [K19](#k19) |
| 2 | [K15](#k15) TicketFacts holds the time from approval to the first build run | 🐍 implementer | [K07](#k07) | [K16](#k16), [K17](#k17) |
| 3 | [K09](#k09) The done gate times each check and measures its slot wait | 🐍 implementer | [K02](#k02), [K08](#k08) | [K18](#k18), [K19](#k19) |
| 3 | [K12](#k12) The throttle writes each agent's wait to the run's journal | 🐍 implementer | [K04](#k04), [K10](#k10), [K11](#k11) | [K18](#k18), [K19](#k19), [K20](#k20) |
| 3 | [K13](#k13) The hand-back check records giving up on a slot as an event of the run | 🐍 implementer | [K05](#k05), [K10](#k10) | [K18](#k18), [K19](#k19) |
| 3 | [K16](#k16) The collector reads the time from approval to the first build run | 🐍 implementer | [K07](#k07), [K15](#k15) | [K18](#k18), [K19](#k19) |
| 3 | [K17](#k17) READMEs of the model folders | 📝 doc-writer | [K08](#k08), [K10](#k10), [K11](#k11), [K15](#k15) | none |
| 4 | [K18](#k18) READMEs of the module and engine folders | 📝 doc-writer | [K09](#k09), [K12](#k12), [K13](#k13), [K14](#k14), [K16](#k16) | none |
| 4 | [K19](#k19) Parity page: the queues of a run are measured | 📝 doc-writer | [K09](#k09), [K12](#k12), [K13](#k13), [K14](#k14), [K16](#k16) | none |
| 1 | [K21](#k21) Tests: a wave worker's throttle wait is written to the run's journal | 🧪 test-writer | none | [K20](#k20) |
| 4 | [K20](#k20) A wave worker's throttle writes its wait to the run's journal | 🐍 implementer | [K21](#k21), [K12](#k12) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: each check of the verdict file holds its times"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the done gate times each check and its slot wait"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: journal events name a task and the time it waited"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the throttle keeps each agent's wait in the run's journal"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: a hand-back check that gives up records an event of the run"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: the start rule's refusals are recorded once per reason"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: the facts of a phase give the time from approval to the first build run"]:::test_writer
    K21["K21 · 🧪 test-writer<br/>Tests: a wave worker's throttle wait is written to the run's journal"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>DoneVerdict holds each check's times"]:::implementer
    K10["K10 · 🐍 implementer<br/>Journal events name a task and the time it waited"]:::implementer
    K11["K11 · 🐍 implementer<br/>ThrottleSlot holds the time its agent waited and why"]:::implementer
    K14["K14 · 🐍 implementer<br/>The start rule records its refusals and the first build run's start"]:::implementer
    K15["K15 · 🐍 implementer<br/>TicketFacts holds the time from approval to the first build run"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The done gate times each check and measures its slot wait"]:::implementer
    K12["K12 · 🐍 implementer<br/>The throttle writes each agent's wait to the run's journal"]:::implementer
    K13["K13 · 🐍 implementer<br/>The hand-back check records giving up on a slot as an event of the run"]:::implementer
    K16["K16 · 🐍 implementer<br/>The collector reads the time from approval to the first build run"]:::implementer
    K17["K17 · 📝 doc-writer<br/>READMEs of the model folders"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K18["K18 · 📝 doc-writer<br/>READMEs of the module and engine folders"]:::doc_writer
    K19["K19 · 📝 doc-writer<br/>Parity page: the queues of a run are measured"]:::doc_writer
    K20["K20 · 🐍 implementer<br/>A wave worker's throttle writes its wait to the run's journal"]:::implementer
  end
  K01 --> K08
  K03 --> K10
  K04 --> K11
  K06 --> K14
  K07 --> K15
  K02 --> K09
  K08 --> K09
  K04 --> K12
  K10 --> K12
  K11 --> K12
  K05 --> K13
  K10 --> K13
  K07 --> K16
  K15 --> K16
  K08 --> K17
  K10 --> K17
  K11 --> K17
  K15 --> K17
  K09 --> K18
  K12 --> K18
  K13 --> K18
  K14 --> K18
  K16 --> K18
  K09 --> K19
  K12 --> K19
  K13 --> K19
  K14 --> K19
  K16 --> K19
  K21 --> K20
  K12 --> K20
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: each check of the verdict file holds its times

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/module/ticket/done/verdict/test_verdict.py`

**Done when:** uv run pytest tests/model/module/ticket/done/verdict/test_verdict.py -n 2 collects the new tests, and they fail only because the new fields and exceptions are missing.

**Brief:**

Extend the TestDoneVerdict class of tests/model/module/ticket/done/verdict/test_verdict.py. It covers the four new fields of DoneVerdict, which hold each check's start, end, duration and wait for a heavy-work slot in the verdict file. Specifications: criterion 1 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Keep the six model tests (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip) and extend them for the new fields. Add tests for these cases:
- A verdict without the new keys still loads, so verdict files written before this ticket stay readable (D47).
- The kebab-case keys started, ended, duration-s and slot-wait-s are read and written.
- A naive time, a bool, a negative duration or a negative wait is refused with its own exception.
- An end before the start is refused with SEDoneVerdictEndedBeforeStarted.
- None becomes 0.0 for slot-wait-s.
- A not-applicable verdict with its times still needs its reason.

Use parametrize for the bad values. No mocks. The tests fail until the implementation of the interface below exists. Rules: AGENT.md Tests, D37 models.

Interface (the tests and the code meet on it): Module hscaffold.model.module.ticket.done.verdict.verdict
class DoneVerdict(BaseModel)
  The existing fields are unchanged: name, status, exit_code, evidence, reason, failures (keys in kebab-case; frozen; extra forbidden).
  New ClassVars: DURATION_S_MIN: ClassVar[float] = 0.0, SLOT_WAIT_S_MIN: ClassVar[float] = 0.0
  New fields:
    started: Optional[datetime] = None. Key "started". A timezone-aware datetime or ISO 8601 string, converted to UTC. A naive time or a non-time raises SEDoneVerdictInvalidStarted.
    ended: Optional[datetime] = None. Key "ended". Same rule, raises SEDoneVerdictInvalidEnded.
    duration_s: Optional[float] = None. Key "duration-s". An int or float >= DURATION_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEDoneVerdictInvalidDuration.
    slot_wait_s: float = 0.0. Key "slot-wait-s". None becomes 0.0. An int or float >= SLOT_WAIT_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEDoneVerdictInvalidSlotWait.
  Validators: validate_started, validate_ended, validate_duration_s, validate_slot_wait_s, all mode="before". The model validator validate_status_and_reason also raises SEDoneVerdictEndedBeforeStarted when started and ended are both set and ended &lt; started.
Exceptions: hscaffold.model.module.ticket.done.verdict.exception re-exports these in a sorted __all__. They are defined in done_verdict_exceptions.py as subclasses of SEInvalidDoneVerdictException, sorted by name after the base: SEDoneVerdictEndedBeforeStarted, SEDoneVerdictInvalidDuration, SEDoneVerdictInvalidEnded, SEDoneVerdictInvalidSlotWait, SEDoneVerdictInvalidStarted.
A verdict dictionary without the four keys validates as today, with started=None, ended=None, duration_s=None and slot_wait_s=0.0.

### <a id="k02"></a>K02: Tests: the done gate times each check and its slot wait

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/done/check/gate/test_time.py`
- `tests/module/ticket/done/check/slot/test_wait.py`

**Done when:** uv run pytest tests/module/ticket/done/check/slot/test_wait.py tests/module/ticket/done/check/gate/test_time.py -n 2 collects the tests, and they fail only because waited_s, slot_wait_s, the clock argument and the verdict times are missing.

**Brief:**

Write the tests of two things. First, the wait HeavySlot measures, in tests/module/ticket/done/check/slot/test_wait.py, class TestWait. Second, the times DoneGate writes on each verdict, in tests/module/ticket/done/check/gate/test_time.py, class TestTime. Specifications: criteria 1 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Follow REQ-T06-33's Tests section: a stand-in run with two checks sharing one slot. Build a HeavySlot with slots=1 and a small poll_interval_s. Hold its lock from another HeavySlot instance, then release it, and assert that waited_s is above zero for the waiter and 0.0 for an immediate take. Also assert that take_within sets waited_s when it gives up.

For the gate, reuse the helpers of tests/module/ticket/done/check/gate/helpers.py. Import them by their full path and do not change that file. Give a fixed UTC clock, and cover these cases:
- Every verdict has started, ended, a duration_s >= 0 and a slot_wait_s.
- The first heavy step carries the wait of initialize(), and the other steps carry 0.0.
- A not-applicable step has started == ended, duration_s 0.0 and slot_wait_s 0.0.
- A timed-out step has its times.
- Statuses, exit codes, evidence and step order are as before.

Run coroutines through asyncio.run, with no async test. No mocks: use real commands such as the Python interpreter. Rules: AGENT.md Tests.

Interface (the tests and the code meet on it): Builds on DoneVerdict of hscaffold.model.module.ticket.done.verdict.verdict, whose new fields are started: Optional[datetime], ended: Optional[datetime], duration_s: Optional[float] and slot_wait_s: float = 0.0.

Module hscaffold.module.ticket.done.check.slot.slot
class HeavySlot (the constructor is unchanged: folder: Path, slots: int = 2, poll_interval_s: float = 2.0, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None)
  New attribute waited_s: float. It is 0.0 after __init__. Each call of take() and take_within(wait_s) sets it to the monotonic seconds that call spent waiting before it held a slot. It is 0.0 when try_take() succeeds at once or when parent_held is true. take_within also sets it when it gives up, to the seconds it waited. try_take, release, apply and held are unchanged.

Module hscaffold.module.ticket.done.check.gate.gate
class DoneGate(AsyncRunnable)
  __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None. The clock gives timezone-aware UTC times and defaults to datetime.now(UTC).
  New attributes: clock: Callable[[], datetime]. slot_wait_s: float, which is 0.0 until initialize() and then slot.waited_s after it took the heavy slot (0.0 when no step is heavy).
  async run() -> None: every verdict appended to self.verdicts carries:
    - started = clock() just before the command runs (after any lock) and ended = clock() after it ends or times out, with duration_s = (ended - started).total_seconds().
    - slot_wait_s: the first step run with step.heavy true gets self.slot_wait_s. An end-to-end step adds the monotonic seconds spent in lock.take(self.slot). Every other step gets 0.0.
    - A not-applicable step gets started = ended = clock(), duration_s = 0.0 and slot_wait_s = 0.0.
  Names, statuses, exit codes, evidence, reasons, failures, step order and the raised SETicketToolMissing are unchanged (D47).

### <a id="k03"></a>K03: Tests: journal events name a task and the time it waited

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/orchestrator/run/journal/event/test_event.py`
- `tests/model/engine/orchestrator/run/journal/event/test_enums.py`
- `tests/engine/orchestrator/run/journal/journal/test_wait.py`
- `tests/model/engine/orchestrator/run/journal/event/exception/test_journal_event_exceptions.py`

**Done when:** uv run pytest tests/model/engine/orchestrator/run/journal/event tests/engine/orchestrator/run/journal/journal/test_wait.py -n 2 collects the tests, and they fail only because the new members, fields and keyword arguments are missing.

**Brief:**

Write the tests of the two new event kinds and the two new fields of the run's journal events, and of JournalRecorder.record_event writing them. Specifications: criteria 2, 3 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Files:
- tests/model/engine/orchestrator/run/journal/event/test_event.py, class TestJournalEvent. Extend it if it exists, else create it with the six model tests. Cover task and waited-s, the refusals of each with its own exception, and an event without them loading and serialising exactly as today.
- tests/model/engine/orchestrator/run/journal/event/test_enums.py, class TestEnums. Cover the members and their kebab-case values.
- tests/engine/orchestrator/run/journal/journal/test_wait.py, class TestWait. Begin a real journal in a temporary git dir with JournalRecorder.begin and a one-task plan. Record a throttle-wait and a slot-give-up event with task and waited_s, read the events back, and check that they survive adopt_plan. Check that record_event without a journal still raises SEJournalMissing.

No mocks, no async tests. Rules: AGENT.md Tests.

Interface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.journal.event.enums
class JournalEventKind(StrEnum), @unique, members sorted by name: END = "end", LAUNCH = "launch", SLOT_GIVE_UP = "slot-give-up", START = "start", STOP = "stop", THROTTLE_WAIT = "throttle-wait".

Module hscaffold.model.engine.orchestrator.run.journal.event.event
class JournalEvent(BaseModel). The existing fields time, kind, by, reason and pid are unchanged (keys kebab-case, frozen, extra forbidden, validate_by_name=False).
  New ClassVar WAITED_S_MIN: ClassVar[float] = 0.0
  New fields:
    task: Optional[str] = None. Key "task". A non-empty string, stripped, or None. Anything else raises SEJournalEventInvalidTask.
    waited_s: Optional[float] = None. Key "waited-s". An int or float >= WAITED_S_MIN, returned as float, or None. A bool, a non-number or a value below the minimum raises SEJournalEventInvalidWaited.
  Validators validate_task and validate_waited_s, mode="before".
Exceptions: hscaffold.model.engine.orchestrator.run.journal.event.exception re-exports these in a sorted __all__. They are defined in journal_event_exceptions.py as subclasses of SEInvalidJournalEventException: SEJournalEventInvalidTask, SEJournalEventInvalidWaited.

Module hscaffold.engine.orchestrator.run.journal.journal
class JournalRecorder
  def record_event(self, kind: JournalEventKind, by: str = "engine", reason: Optional[str] = None, pid: Optional[int] = None, task: Optional[str] = None, waited_s: Optional[float] = None) -> RunJournal. It records one event stamped by the clock, with task and waited_s when given. It raises as today: SEJournalMissing, SEJournalTransitionRefused, SEJournalUnreadable, SEJournalUnwritable.
  Events are kept through every transition and adopt_plan. An event without task or waited_s is written as today, since exclude_none applies.

### <a id="k04"></a>K04: Tests: the throttle keeps each agent's wait in the run's journal

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/limit/throttle/throttle/test_wait.py`
- `tests/model/engine/orchestrator/limit/throttle/slot/test_slot.py`

**Done when:** uv run pytest tests/engine/orchestrator/limit/throttle/throttle/test_wait.py tests/model/engine/orchestrator/limit/throttle/slot/test_slot.py -n 2 collects the tests, and they fail only because the recorder argument and the slot's new fields are missing.

**Brief:**

Write the tests of the throttle's recorded waits. The folder tests/engine/orchestrator/limit/throttle is at its limit of 5 Python files, so put the new tests in its sub-folder tests/engine/orchestrator/limit/throttle/throttle/test_wait.py, class TestWait. Also extend TestThrottleSlot in tests/model/engine/orchestrator/limit/throttle/slot/test_slot.py: keep the six model tests and cover the two new fields. Specifications: criteria 3 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Follow REQ-T06-28's Tests: agents held by each cap and by a hold. Use a real temporary throttle folder, a small poll_interval_s and a real JournalRecorder whose journal was begun in a temporary git dir. Cover these cases:
- Running-full: max_running reached by a slot of another task, then given back.
- Starts-spent: max_starts_per_minute reached, with an injected clock moving on.
- Rate-limited: a CreditCheck hold on the provider, lifted.
- A forced start past wait_limit_s.
Each ends with one throttle-wait event in the journal naming the task, waited-s > 0 and the reason value, and a slot whose waited_s and wait_reason match. Also cover these:
- An agent let through at once writes no event and has waited_s 0.0.
- A missing journal or an unwritable one never raises and never changes the slot.
- Without a recorder, nothing is written.

Run coroutines through asyncio.run. No mocks. Rules: AGENT.md Tests.

Interface (the tests and the code meet on it): Builds on JournalEventKind.THROTTLE_WAIT = "throttle-wait" and JournalEvent.task / JournalEvent.waited_s (key "waited-s") of hscaffold.model.engine.orchestrator.run.journal.event, and on JournalRecorder.record_event(kind, by="engine", reason=None, pid=None, task=None, waited_s=None) -> RunJournal of hscaffold.engine.orchestrator.run.journal.journal, which raises SEJournalError subclasses (hscaffold.engine.orchestrator.run.journal.exception).

Module hscaffold.model.engine.orchestrator.limit.throttle.slot.slot
class ThrottleSlot(BaseModel). The existing fields are unchanged.
  New ClassVar WAITED_S_MIN: ClassVar[float] = 0.0
  New fields:
    waited_s: float = 0.0. Key "waited-s". None becomes 0.0. An int or float >= WAITED_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEThrottleSlotInvalidWaited.
    wait_reason: Optional[ThrottleWaitReason] = None. Key "wait-reason". A ThrottleWaitReason member or its value (hscaffold.model.engine.orchestrator.limit.throttle.wait.enums), or None. Anything else raises SEThrottleSlotInvalidWaitReason.
Exceptions: hscaffold.model.engine.orchestrator.limit.throttle.slot.exception re-exports these in a sorted __all__. They are defined in throttle_slot_exceptions.py after the file's existing base exception, as its subclasses: SEThrottleSlotInvalidWaitReason, SEThrottleSlotInvalidWaited.

Module hscaffold.engine.orchestrator.limit.throttle.throttle
class MachineThrottle
  __init__(self, config: Optional[OrchestratorThrottleConfig], repository: str, run: Optional[str] = None, credit: Optional[CreditCheck] = None, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, recorder: Optional[JournalRecorder] = None, logger: Optional[Logger] = None) -> None
  New attribute recorder: Optional[JournalRecorder]
  async def take(self, task: str, provider: Optional[str] = None) -> ThrottleSlot. Its decisions are unchanged.
    - When at least one try returned a ThrottleWait, the slot returned (granted or forced) carries waited_s = monotonic seconds since the first try and wait_reason = the reason of the last wait.
    - Then, when recorder is not None, it calls recorder.record_event(JournalEventKind.THROTTLE_WAIT, reason=&lt;wait_reason.value>, task=task, waited_s=&lt;waited_s>).
    - A slot granted at the first try has waited_s 0.0 and wait_reason None, and nothing is recorded.
    - A SEJournalError from the recorder is logged at WARNING and never raised, and the slot is unchanged.
  try_take, give_back, give_back_run, settings, state and waiting are unchanged.

Module hscaffold.engine.orchestrator.run.agent.call.call: when no throttle is given, AgentCall's default throttle is MachineThrottle(section.throttle if section else None, str(project.resolve()), run=ticket, credit=self.credit, recorder=JournalRecorder(project / ".git", ticket) if ticket else None).

### <a id="k05"></a>K05: Tests: a hand-back check that gives up records an event of the run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/check/test_wait.py`
- `tests/module/rule/hook/check/wait/test_wait.py`

**Done when:** uv run pytest tests/module/rule/hook/check/test_wait.py -n 2 collects the tests, and they fail only because run_of, record_give_up and the recorded event are missing.

**Brief:**

Write tests/module/rule/hook/check/test_wait.py, class TestWait. When CheckTouchedHook gives up waiting for a heavy-work slot and lets the worker go, an event of the run's journal must name the task and the time waited. Specifications: criteria 2 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-31 criterion 3 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Follow the Tests section of REQ-T06-33: a hand-back check held past its wait. Use a real git repository with a linked worktree folder named `<ticket>-<task>` (for example T1.01-K03), and a run journal begun for the ticket in the common git dir with JournalRecorder. Use a HeavySlot of one slot held by another instance, hand_back_wait_s=1, and a HookSet with one heavy check. Follow the way the neighbouring test_slot.py builds these, but do not change it. Assert these things:
- The decision stays ALLOW, with the same note as today.
- One slot-give-up event names the task, waited-s >= 1 and by check-touched.
- run_of parses `<ticket>-<task>` and gives None for a folder that does not match.
- record_give_up returns False and writes nothing when there is no journal or no run in the name.
- A check that got its slot records nothing.

Run coroutines through asyncio.run. No mocks. Rules: AGENT.md Tests.

Interface (the tests and the code meet on it): Builds on JournalEventKind.SLOT_GIVE_UP = "slot-give-up" and JournalEvent.task / JournalEvent.waited_s of hscaffold.model.engine.orchestrator.run.journal.event, on JournalRecorder(git_dir: Path, ticket: str).record_event(kind, by="engine", reason=None, pid=None, task=None, waited_s=None) -> RunJournal of hscaffold.engine.orchestrator.run.journal.journal (it raises SEJournalError subclasses), and on HeavySlot.waited_s: float of hscaffold.module.ticket.done.check.slot.slot (the seconds the last take_within waited, also when it gave up).

Module hscaffold.module.rule.hook.check.check
class CheckTouchedHook(Hook). The constructor is unchanged.
  New ClassVars:
    GIVE_UP_REASON: ClassVar[str] = "No heavy-work slot within {wait_s} s: {checks} left to the done check."
    WORKTREE_PATTERN: ClassVar[str] = r"^(?P&lt;ticket>.+)-(?P&lt;task>[^-]+)$". A task's worktree folder is named "&lt;ticket>-&lt;task>" (WorktreeFolder.worktree_path).
    BY: ClassVar[str] = "check-touched"
  def run_of(self, top: Path) -> Optional[Tuple[str, str]]: the (ticket, task) that top.name names, or None when it does not match WORKTREE_PATTERN.
  def record_give_up(self, common: Path, top: Path, waited_s: float, checks: List[str]) -> bool. When run_of(top) names a run, it calls JournalRecorder(common, ticket).record_event(JournalEventKind.SLOT_GIVE_UP, by=BY, reason=GIVE_UP_REASON.format(wait_s=&lt;int seconds waited>, checks=", ".join(checks)), task=task, waited_s=waited_s) and returns True. It returns False when no run is named, or when the journal is missing or cannot be written (a SEJournalError, logged at WARNING and never raised).
  async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision. When a heavy check was left because no slot came within the wait, it calls record_give_up once per decision with slot.waited_s and the names of the heavy checks left. The returned decision (verdict and messages) is exactly that of today (D47).

### <a id="k06"></a>K06: Tests: the start rule's refusals are recorded once per reason

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/start/rule/queue/test_queue.py`
- `tests/module/ticket/start/rule/rule/queue/test_record.py`
- `tests/module/ticket/group/run/test_queue.py`

**Done when:** uv run pytest tests/module/ticket/start/rule/queue tests/module/ticket/start/rule/rule/queue tests/module/ticket/group/run/test_queue.py -n 2 collects the tests, and they fail only because StartQueueLog, record_refusal, record_start and the group run's calls are missing.

**Brief:**

Write the tests of how the start rule's refusals of an approved ticket, and the start of its first build run, are recorded in its PROGRESS.md. Specifications: criteria 4 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Files:
- tests/module/ticket/start/rule/queue/test_queue.py, class TestStartQueueLog. Follow the Tests section of REQ-T06-33: a ticket refused twice for one reason, then for another. Only the first refusal and the new reason are written, and the same verdict again changes no byte of PROGRESS.md. Also cover these cases:
  - A verdict of a ticket whose plan is not approved writes nothing, and neither does a READY, DONE or REVIEW verdict.
  - record_start writes one "Build run started" event.
  - recorded() reads the reasons back in order.
- tests/module/ticket/start/rule/rule/queue/test_record.py, class TestRecord. It goes in a sub-folder because tests/module/ticket/start/rule/rule is at its limit of 5 files. Check that StartRule.record_refusal and StartRule.record_start delegate with the approval read from PLAN.md, and that judge() itself writes no file. Reuse tests/module/ticket/start/rule/rule/helpers.py by its full path, without changing it.
- tests/module/ticket/group/run/test_queue.py, class TestQueue. Check that the group run records the refusal of a held approved ticket, once, and the start of the build run of a ticket it starts. Use the stand-ins the neighbouring tests of tests/module/ticket/group/run use, without changing them.

Use real temporary folders and files, no mocks, and asyncio.run for coroutines. Rules: AGENT.md Tests.

Interface (the tests and the code meet on it): Builds on StartVerdict (hscaffold.model.module.ticket.start.verdict.verdict: ticket, state: StartState, reasons: List[str]), StartState (hscaffold.model.module.ticket.start.enums: DONE, REVIEW, HELD, READY) and TicketProgressFile (hscaffold.module.ticket.progress.progress: create(), events(), add_event(text, moment=None)).

New module hscaffold.module.ticket.start.rule.queue.queue
class StartQueueLog
  Attributes: REFUSED_EVENT: ClassVar[str] = "Held by the start rule: {reason}", STARTED_EVENT: ClassVar[str] = "Build run started", TICKETS_FOLDER: ClassVar[str] = "docs/tickets", root: Path, logger: Logger
  __init__(self, root: Path, logger: Optional[Logger] = None) -> None
  def recorded(self, ticket_id: str) -> List[str]: the reasons already recorded in docs/tickets/&lt;ticket_id>/PROGRESS.md (the text after "Held by the start rule: " of each event), oldest first, each once. It is empty when the file is absent.
  def record_refusal(self, verdict: StartVerdict, approved: bool) -> List[str]. When verdict.state is StartState.HELD and approved is true, it adds one PROGRESS.md event REFUSED_EVENT.format(reason=reason) per reason of the verdict not in recorded(), creating the file when needed, and returns the reasons written in verdict order. Otherwise, and for a verdict with no new reason, it writes nothing and returns []. A reason is distinct by its exact text.
  def record_start(self, ticket_id: str) -> None: adds the PROGRESS.md event STARTED_EVENT, stamped now, creating the file when needed.

Module hscaffold.module.ticket.start.rule.rule
class StartRule
  __init__ gains queue: Optional[StartQueueLog] = None, placed just before logger (StartQueueLog(root) when None). New attribute queue: StartQueueLog.
  def record_refusal(self, verdict: StartVerdict) -> List[str]: self.queue.record_refusal(verdict, approved), where approved is true when docs/tickets/&lt;verdict.ticket>/PLAN.md exists and TicketPlanFile(...).approved().
  def record_start(self, ticket_id: str) -> None: self.queue.record_start(ticket_id).
  judge, force, paths, conflicts, shared and unforceable are unchanged. judge writes no file.

Module hscaffold.module.ticket.group.run.run: the group run calls rule.record_refusal(verdict) for each HELD verdict it acts on, and rule.record_start(row.id) when it starts a ticket's build run. Its verdicts, starts and exit codes are unchanged (D47).

### <a id="k07"></a>K07: Tests: the facts of a phase give the time from approval to the first build run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/efficiency/fact/test_queue.py`
- `tests/module/rule/efficiency/collect/test_queue.py`
- `tests/model/module/rule/efficiency/ticket/test_ticket.py`
- `tests/module/ticket/progress/progress/test_stamped.py`

**Done when:** uv run pytest tests/module/ticket/progress/progress/test_stamped.py tests/model/module/rule/efficiency/ticket/test_ticket.py tests/module/rule/efficiency/fact/test_queue.py tests/module/rule/efficiency/collect/test_queue.py -n 2 collects the tests, and they fail only because stamped, the new TicketFacts fields and their collection are missing.

**Brief:**

Write the tests of the new figures of a phase's facts. For each ticket, the collector gives the time from the approval of its plan to the start of its first build run, with the reasons recorded between the two, and `not known` when either time is missing. Specifications: criteria 5 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).

Files:
- tests/module/ticket/progress/progress/test_stamped.py, class TestStamped. Cover TicketProgressFile.stamped.
- tests/model/module/rule/efficiency/ticket/test_ticket.py, class TestTicketFacts. Keep its six model tests and cover approval-to-start-s and held-reasons, their refusals and their defaults.
- tests/module/rule/efficiency/fact/test_queue.py, class TestQueue. Use a sample phase in a temporary repository, following the fixtures of tests/module/rule/efficiency/fact/test_fact.py and reusing its helpers by their full path without changing them. Cover these cases:
  - The seconds from the first "Plan approved" event to the first "Build run started" event at or after it.
  - The reasons of the "Held by the start rule: " events between the two, in order, each once.
  - None when either event is missing.
  - The same read twice gives the same facts.
- tests/module/rule/efficiency/collect/test_queue.py, class TestQueue. Check that each ticket's line gives the figure in seconds or `not known`, and the held reasons. Follow tests/module/rule/efficiency/collect/helpers.py, without changing it.

No mocks. Rules: AGENT.md Tests.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.progress.progress
class TicketProgressFile
  New method def stamped(self, prefix: str) -> List[Tuple[datetime, str]]: the UTC time and the text (after the time) of each event whose text starts with prefix, oldest first. An event whose time cannot be read is skipped with a WARNING, as moments() does. It is empty when the file or the section is absent. The other methods are unchanged.

Module hscaffold.model.module.rule.efficiency.ticket.ticket
class TicketFacts(BaseModel). The existing fields are unchanged.
  New ClassVar APPROVAL_TO_START_S_MIN: ClassVar[int] = 0
  New fields:
    approval_to_start_s: Optional[int] = None. Key "approval-to-start-s". An int >= APPROVAL_TO_START_S_MIN, or None for not known. A bool, a non-int or a negative value raises SETicketFactsInvalidApprovalToStart.
    held_reasons: List[str] = []. Key "held-reasons". A list of non-empty strings, stripped. None becomes []. Anything else raises SETicketFactsInvalidHeldReasons.
Exceptions: the TicketFacts exception package re-exports these in a sorted __all__, after the model's existing base exception and as its subclasses: SETicketFactsInvalidApprovalToStart, SETicketFactsInvalidHeldReasons.

Module hscaffold.module.rule.efficiency.fact.fact
class PhaseFactsReader
  New ClassVars: APPROVED_EVENT: ClassVar[str] = "Plan approved", STARTED_EVENT: ClassVar[str] = "Build run started", HELD_EVENT: ClassVar[str] = "Held by the start rule: "
  def ticket(self, ticket_id: str, done: bool, records: Optional[List[CallRecord]] = None) -> TicketFacts. The signature is unchanged. It also fills these:
    - approval_to_start_s: int seconds from the earliest APPROVED_EVENT to the earliest STARTED_EVENT at or after it, or None when either is missing.
    - held_reasons: the text after HELD_EVENT of each held event at or after that approval and before that start (or any time after the approval when there is no start), in order, each once. It is [] without an approval.

Module hscaffold.module.rule.efficiency.collect.collect
class EfficiencyCollection: each ticket's line of the collected facts adds "approval to first build run {n} s", or "approval to first build run not known" (NOT_KNOWN) when the figure is None, and "held by: {reasons joined with '; '}" when held_reasons is not empty. The other lines are unchanged.

### <a id="k08"></a>K08: DoneVerdict holds each check's times

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/done/verdict/verdict.py`
- `src/hscaffold/model/module/ticket/done/verdict/exception/done_verdict_exceptions.py`
- `src/hscaffold/model/module/ticket/done/verdict/exception/__init__.py`

**Done when:** uv run pytest tests/model/module/ticket/done tests/convention -n 2 passes, and uv run ruff check src/hscaffold/model/module/ticket/done prints nothing.

**Brief:**

Add started, ended, duration_s and slot_wait_s to DoneVerdict, with their validators and exceptions, exactly as the interface below says. Each check of the verdict file then holds its start, its end, its duration and its wait for a heavy-work slot. Specifications: criterion 1 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). A verdict file written before this ticket must still load.

Rules: AGENT.md Pydantic models (Field(description=...), mode="before" validators named validate_&lt;field>, bool refused, None becoming the default), Exceptions (grouped file, base first then sorted, sorted __all__), Messages ("Invalid &lt;field>: {value!r}." then "Must be ..."), D37 (no logging in model/). The tests of K01 are in tests/model/module/ticket/done/verdict/test_verdict.py.

Interface (the tests and the code meet on it): Module hscaffold.model.module.ticket.done.verdict.verdict
class DoneVerdict(BaseModel)
  The existing fields are unchanged: name, status, exit_code, evidence, reason, failures (keys in kebab-case; frozen; extra forbidden).
  New ClassVars: DURATION_S_MIN: ClassVar[float] = 0.0, SLOT_WAIT_S_MIN: ClassVar[float] = 0.0
  New fields:
    started: Optional[datetime] = None. Key "started". A timezone-aware datetime or ISO 8601 string, converted to UTC. A naive time or a non-time raises SEDoneVerdictInvalidStarted.
    ended: Optional[datetime] = None. Key "ended". Same rule, raises SEDoneVerdictInvalidEnded.
    duration_s: Optional[float] = None. Key "duration-s". An int or float >= DURATION_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEDoneVerdictInvalidDuration.
    slot_wait_s: float = 0.0. Key "slot-wait-s". None becomes 0.0. An int or float >= SLOT_WAIT_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEDoneVerdictInvalidSlotWait.
  Validators: validate_started, validate_ended, validate_duration_s, validate_slot_wait_s, all mode="before". The model validator validate_status_and_reason also raises SEDoneVerdictEndedBeforeStarted when started and ended are both set and ended &lt; started.
Exceptions: hscaffold.model.module.ticket.done.verdict.exception re-exports these in a sorted __all__. They are defined in done_verdict_exceptions.py as subclasses of SEInvalidDoneVerdictException, sorted by name after the base: SEDoneVerdictEndedBeforeStarted, SEDoneVerdictInvalidDuration, SEDoneVerdictInvalidEnded, SEDoneVerdictInvalidSlotWait, SEDoneVerdictInvalidStarted.
A verdict dictionary without the four keys validates as today, with started=None, ended=None, duration_s=None and slot_wait_s=0.0.

### <a id="k10"></a>K10: Journal events name a task and the time it waited

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K12](#k12), [K13](#k13), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/run/journal/event/enums.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/event/event.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/event/exception/journal_event_exceptions.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/event/exception/__init__.py`
- `src/hscaffold/engine/orchestrator/run/journal/journal.py`

**Done when:** uv run pytest tests/model/engine/orchestrator/run/journal tests/engine/orchestrator/run/journal -n 2 and uv run pytest tests/convention -n 2 pass.

**Brief:**

Add the event kinds slot-give-up and throttle-wait, and the fields task and waited-s of JournalEvent with their exceptions. Extend JournalRecorder.record_event (and its private _build_event) with the keyword arguments task and waited_s, as the interface below says. Specifications: criteria 2, 3 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

An existing state.json must load, and an event without the new fields must serialise byte for byte as today. The new arguments are optional, so no caller changes. Never log an event's reason. Rules: AGENT.md Pydantic models, Data and enums (kebab-case values, sorted, @unique, Attributes listed), Exceptions, Messages, D37. The tests of K03 are in tests/model/engine/orchestrator/run/journal/event/ and tests/engine/orchestrator/run/journal/journal/test_wait.py.

Interface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.journal.event.enums
class JournalEventKind(StrEnum), @unique, members sorted by name: END = "end", LAUNCH = "launch", SLOT_GIVE_UP = "slot-give-up", START = "start", STOP = "stop", THROTTLE_WAIT = "throttle-wait".

Module hscaffold.model.engine.orchestrator.run.journal.event.event
class JournalEvent(BaseModel). The existing fields time, kind, by, reason and pid are unchanged (keys kebab-case, frozen, extra forbidden, validate_by_name=False).
  New ClassVar WAITED_S_MIN: ClassVar[float] = 0.0
  New fields:
    task: Optional[str] = None. Key "task". A non-empty string, stripped, or None. Anything else raises SEJournalEventInvalidTask.
    waited_s: Optional[float] = None. Key "waited-s". An int or float >= WAITED_S_MIN, returned as float, or None. A bool, a non-number or a value below the minimum raises SEJournalEventInvalidWaited.
  Validators validate_task and validate_waited_s, mode="before".
Exceptions: hscaffold.model.engine.orchestrator.run.journal.event.exception re-exports these in a sorted __all__. They are defined in journal_event_exceptions.py as subclasses of SEInvalidJournalEventException: SEJournalEventInvalidTask, SEJournalEventInvalidWaited.

Module hscaffold.engine.orchestrator.run.journal.journal
class JournalRecorder
  def record_event(self, kind: JournalEventKind, by: str = "engine", reason: Optional[str] = None, pid: Optional[int] = None, task: Optional[str] = None, waited_s: Optional[float] = None) -> RunJournal. It records one event stamped by the clock, with task and waited_s when given. It raises as today: SEJournalMissing, SEJournalTransitionRefused, SEJournalUnreadable, SEJournalUnwritable.
  Events are kept through every transition and adopt_plan. An event without task or waited_s is written as today, since exclude_none applies.

### <a id="k11"></a>K11: ThrottleSlot holds the time its agent waited and why

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K12](#k12), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/limit/throttle/slot/slot.py`
- `src/hscaffold/model/engine/orchestrator/limit/throttle/slot/exception/throttle_slot_exceptions.py`
- `src/hscaffold/model/engine/orchestrator/limit/throttle/slot/exception/__init__.py`

**Done when:** uv run pytest tests/model/engine/orchestrator/limit/throttle -n 2 and uv run pytest tests/convention -n 2 pass.

**Brief:**

Add waited_s and wait_reason to the ThrottleSlot model, with their validators and exceptions, exactly as the ThrottleSlot part of the interface below says. The MachineThrottle part is for task K12: leave it alone. Specifications: criterion 3 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Slot files that the throttle ledger wrote before this ticket must still load. Rules: AGENT.md Pydantic models, Exceptions, Messages, D37 (model/ imports only hscaffold.model and hscaffold.core.exception, and never logs). The tests of K04 are in tests/model/engine/orchestrator/limit/throttle/slot/test_slot.py.

Interface (the tests and the code meet on it): Builds on JournalEventKind.THROTTLE_WAIT = "throttle-wait" and JournalEvent.task / JournalEvent.waited_s (key "waited-s") of hscaffold.model.engine.orchestrator.run.journal.event, and on JournalRecorder.record_event(kind, by="engine", reason=None, pid=None, task=None, waited_s=None) -> RunJournal of hscaffold.engine.orchestrator.run.journal.journal, which raises SEJournalError subclasses (hscaffold.engine.orchestrator.run.journal.exception).

Module hscaffold.model.engine.orchestrator.limit.throttle.slot.slot
class ThrottleSlot(BaseModel). The existing fields are unchanged.
  New ClassVar WAITED_S_MIN: ClassVar[float] = 0.0
  New fields:
    waited_s: float = 0.0. Key "waited-s". None becomes 0.0. An int or float >= WAITED_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEThrottleSlotInvalidWaited.
    wait_reason: Optional[ThrottleWaitReason] = None. Key "wait-reason". A ThrottleWaitReason member or its value (hscaffold.model.engine.orchestrator.limit.throttle.wait.enums), or None. Anything else raises SEThrottleSlotInvalidWaitReason.
Exceptions: hscaffold.model.engine.orchestrator.limit.throttle.slot.exception re-exports these in a sorted __all__. They are defined in throttle_slot_exceptions.py after the file's existing base exception, as its subclasses: SEThrottleSlotInvalidWaitReason, SEThrottleSlotInvalidWaited.

Module hscaffold.engine.orchestrator.limit.throttle.throttle
class MachineThrottle
  __init__(self, config: Optional[OrchestratorThrottleConfig], repository: str, run: Optional[str] = None, credit: Optional[CreditCheck] = None, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, recorder: Optional[JournalRecorder] = None, logger: Optional[Logger] = None) -> None
  New attribute recorder: Optional[JournalRecorder]
  async def take(self, task: str, provider: Optional[str] = None) -> ThrottleSlot. Its decisions are unchanged.
    - When at least one try returned a ThrottleWait, the slot returned (granted or forced) carries waited_s = monotonic seconds since the first try and wait_reason = the reason of the last wait.
    - Then, when recorder is not None, it calls recorder.record_event(JournalEventKind.THROTTLE_WAIT, reason=&lt;wait_reason.value>, task=task, waited_s=&lt;waited_s>).
    - A slot granted at the first try has waited_s 0.0 and wait_reason None, and nothing is recorded.
    - A SEJournalError from the recorder is logged at WARNING and never raised, and the slot is unchanged.
  try_take, give_back, give_back_run, settings, state and waiting are unchanged.

Module hscaffold.engine.orchestrator.run.agent.call.call: when no throttle is given, AgentCall's default throttle is MachineThrottle(section.throttle if section else None, str(project.resolve()), run=ticket, credit=self.credit, recorder=JournalRecorder(project / ".git", ticket) if ticket else None).

### <a id="k14"></a>K14: The start rule records its refusals and the first build run's start

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K06](#k06) | [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/start/rule/queue/__init__.py`
- `src/hscaffold/module/ticket/start/rule/queue/queue.py`
- `src/hscaffold/module/ticket/start/rule/rule.py`
- `src/hscaffold/module/ticket/group/run/run.py`

**Done when:** uv run pytest tests/module/ticket/start tests/module/ticket/group -n 2 and uv run pytest tests/convention -n 2 pass.

**Brief:**

Create StartQueueLog, which writes to a ticket's PROGRESS.md one event per distinct reason the start rule holds an approved ticket, and the start of its build run. Expose it through StartRule.record_refusal and StartRule.record_start, and call them from the group run, as the interface below says. Specifications: criteria 4 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

judge() must write nothing, because the board's views call it too. **The same refusal again must change no byte of PROGRESS.md.** The group run's verdicts, starts and exit codes are unchanged. Write no event text to the logs, only counts. Rules: AGENT.md One class per file, File names, Logging, Docstrings (list the ClassVars). The tests of K06 are in tests/module/ticket/start/rule/queue/, tests/module/ticket/start/rule/rule/queue/ and tests/module/ticket/group/run/test_queue.py. The existing tests of tests/module/ticket/start and tests/module/ticket/group must still pass.

Interface (the tests and the code meet on it): Builds on StartVerdict (hscaffold.model.module.ticket.start.verdict.verdict: ticket, state: StartState, reasons: List[str]), StartState (hscaffold.model.module.ticket.start.enums: DONE, REVIEW, HELD, READY) and TicketProgressFile (hscaffold.module.ticket.progress.progress: create(), events(), add_event(text, moment=None)).

New module hscaffold.module.ticket.start.rule.queue.queue
class StartQueueLog
  Attributes: REFUSED_EVENT: ClassVar[str] = "Held by the start rule: {reason}", STARTED_EVENT: ClassVar[str] = "Build run started", TICKETS_FOLDER: ClassVar[str] = "docs/tickets", root: Path, logger: Logger
  __init__(self, root: Path, logger: Optional[Logger] = None) -> None
  def recorded(self, ticket_id: str) -> List[str]: the reasons already recorded in docs/tickets/&lt;ticket_id>/PROGRESS.md (the text after "Held by the start rule: " of each event), oldest first, each once. It is empty when the file is absent.
  def record_refusal(self, verdict: StartVerdict, approved: bool) -> List[str]. When verdict.state is StartState.HELD and approved is true, it adds one PROGRESS.md event REFUSED_EVENT.format(reason=reason) per reason of the verdict not in recorded(), creating the file when needed, and returns the reasons written in verdict order. Otherwise, and for a verdict with no new reason, it writes nothing and returns []. A reason is distinct by its exact text.
  def record_start(self, ticket_id: str) -> None: adds the PROGRESS.md event STARTED_EVENT, stamped now, creating the file when needed.

Module hscaffold.module.ticket.start.rule.rule
class StartRule
  __init__ gains queue: Optional[StartQueueLog] = None, placed just before logger (StartQueueLog(root) when None). New attribute queue: StartQueueLog.
  def record_refusal(self, verdict: StartVerdict) -> List[str]: self.queue.record_refusal(verdict, approved), where approved is true when docs/tickets/&lt;verdict.ticket>/PLAN.md exists and TicketPlanFile(...).approved().
  def record_start(self, ticket_id: str) -> None: self.queue.record_start(ticket_id).
  judge, force, paths, conflicts, shared and unforceable are unchanged. judge writes no file.

Module hscaffold.module.ticket.group.run.run: the group run calls rule.record_refusal(verdict) for each HELD verdict it acts on, and rule.record_start(row.id) when it starts a ticket's build run. Its verdicts, starts and exit codes are unchanged (D47).

### <a id="k15"></a>K15: TicketFacts holds the time from approval to the first build run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K07](#k07) | [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/efficiency/ticket/ticket.py`
- `src/hscaffold/model/module/rule/efficiency/ticket/exception/__init__.py`
- `src/hscaffold/model/module/rule/efficiency/ticket/exception/ticket_facts_exceptions.py`

**Done when:** uv run pytest tests/model/module/rule/efficiency -n 2 and uv run pytest tests/convention -n 2 pass.

**Brief:**

Add approval_to_start_s and held_reasons to the TicketFacts model, with their validators and exceptions, exactly as the TicketFacts part of the interface below says. The other parts are for tasks K16 and K07: leave them alone. If the model's exception package already exists under another file name, put the two exceptions in its existing grouped file instead, after its base exception, and report the file you changed. Specifications: criterion 5 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Facts written before this ticket must still load. Rules: AGENT.md Pydantic models, Exceptions, Messages, D37, D66 (no dictionary field). The tests of K07 are in tests/model/module/rule/efficiency/ticket/test_ticket.py.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.progress.progress
class TicketProgressFile
  New method def stamped(self, prefix: str) -> List[Tuple[datetime, str]]: the UTC time and the text (after the time) of each event whose text starts with prefix, oldest first. An event whose time cannot be read is skipped with a WARNING, as moments() does. It is empty when the file or the section is absent. The other methods are unchanged.

Module hscaffold.model.module.rule.efficiency.ticket.ticket
class TicketFacts(BaseModel). The existing fields are unchanged.
  New ClassVar APPROVAL_TO_START_S_MIN: ClassVar[int] = 0
  New fields:
    approval_to_start_s: Optional[int] = None. Key "approval-to-start-s". An int >= APPROVAL_TO_START_S_MIN, or None for not known. A bool, a non-int or a negative value raises SETicketFactsInvalidApprovalToStart.
    held_reasons: List[str] = []. Key "held-reasons". A list of non-empty strings, stripped. None becomes []. Anything else raises SETicketFactsInvalidHeldReasons.
Exceptions: the TicketFacts exception package re-exports these in a sorted __all__, after the model's existing base exception and as its subclasses: SETicketFactsInvalidApprovalToStart, SETicketFactsInvalidHeldReasons.

Module hscaffold.module.rule.efficiency.fact.fact
class PhaseFactsReader
  New ClassVars: APPROVED_EVENT: ClassVar[str] = "Plan approved", STARTED_EVENT: ClassVar[str] = "Build run started", HELD_EVENT: ClassVar[str] = "Held by the start rule: "
  def ticket(self, ticket_id: str, done: bool, records: Optional[List[CallRecord]] = None) -> TicketFacts. The signature is unchanged. It also fills these:
    - approval_to_start_s: int seconds from the earliest APPROVED_EVENT to the earliest STARTED_EVENT at or after it, or None when either is missing.
    - held_reasons: the text after HELD_EVENT of each held event at or after that approval and before that start (or any time after the approval when there is no start), in order, each once. It is [] without an approval.

Module hscaffold.module.rule.efficiency.collect.collect
class EfficiencyCollection: each ticket's line of the collected facts adds "approval to first build run {n} s", or "approval to first build run not known" (NOT_KNOWN) when the figure is None, and "held by: {reasons joined with '; '}" when held_reasons is not empty. The other lines are unchanged.

### <a id="k09"></a>K09: The done gate times each check and measures its slot wait

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K08](#k08) | [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/done/check/slot/slot.py`
- `src/hscaffold/module/ticket/done/check/gate/gate.py`

**Done when:** uv run pytest tests/module/ticket/done tests/module/rule/hook/check -n 2 and uv run pytest tests/convention -n 2 pass.

**Brief:**

Make HeavySlot measure how long each take() and take_within() waited (waited_s). Make DoneGate stamp every verdict with started, ended, duration_s and slot_wait_s from an injectable UTC clock, as the interface below says. Specifications: criteria 1 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Statuses, exit codes, evidence, failures, step order and the raised exceptions must not change. DoneGateFactory keeps building the gate without a clock, so the default clock applies: do not change the factory. Measure waits with time.monotonic, and stamp times with the clock. Rules: AGENT.md Lifecycle (AsyncRunnable, no new runnable outside a factory), Logging (DEBUG for the wait measured, no output logged), Typing, Docstrings (list the new attributes). The tests of K02 are in tests/module/ticket/done/check/slot/test_wait.py and tests/module/ticket/done/check/gate/test_time.py.

Interface (the tests and the code meet on it): Builds on DoneVerdict of hscaffold.model.module.ticket.done.verdict.verdict, whose new fields are started: Optional[datetime], ended: Optional[datetime], duration_s: Optional[float] and slot_wait_s: float = 0.0.

Module hscaffold.module.ticket.done.check.slot.slot
class HeavySlot (the constructor is unchanged: folder: Path, slots: int = 2, poll_interval_s: float = 2.0, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None)
  New attribute waited_s: float. It is 0.0 after __init__. Each call of take() and take_within(wait_s) sets it to the monotonic seconds that call spent waiting before it held a slot. It is 0.0 when try_take() succeeds at once or when parent_held is true. take_within also sets it when it gives up, to the seconds it waited. try_take, release, apply and held are unchanged.

Module hscaffold.module.ticket.done.check.gate.gate
class DoneGate(AsyncRunnable)
  __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None. The clock gives timezone-aware UTC times and defaults to datetime.now(UTC).
  New attributes: clock: Callable[[], datetime]. slot_wait_s: float, which is 0.0 until initialize() and then slot.waited_s after it took the heavy slot (0.0 when no step is heavy).
  async run() -> None: every verdict appended to self.verdicts carries:
    - started = clock() just before the command runs (after any lock) and ended = clock() after it ends or times out, with duration_s = (ended - started).total_seconds().
    - slot_wait_s: the first step run with step.heavy true gets self.slot_wait_s. An end-to-end step adds the monotonic seconds spent in lock.take(self.slot). Every other step gets 0.0.
    - A not-applicable step gets started = ended = clock(), duration_s = 0.0 and slot_wait_s = 0.0.
  Names, statuses, exit codes, evidence, reasons, failures, step order and the raised SETicketToolMissing are unchanged (D47).

### <a id="k12"></a>K12: The throttle writes each agent's wait to the run's journal

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K10](#k10), [K11](#k11) | [K18](#k18), [K19](#k19), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/limit/throttle/throttle.py`
- `src/hscaffold/engine/orchestrator/run/agent/call/call.py`

**Done when:** uv run pytest tests/engine/orchestrator/limit tests/engine/orchestrator/run/agent -n 2 and uv run pytest tests/convention -n 2 pass.

**Brief:**

Give MachineThrottle an optional JournalRecorder. Make take() stamp the returned slot with its wait and record one throttle-wait event in the run's journal after a wait. In call.py, wire AgentCall's default throttle to the run's journal in the project's .git folder, where E-F5-03 keeps state.json. All of this is as the interface below says. Specifications: criteria 3 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

The throttle's decisions, the forced starts and their warnings must not change. **A journal that is missing or cannot be written must never block an agent.** Catch SEJournalError and log it at WARNING. A call made outside a run, with no journal begun, writes nothing. The recorder argument is optional, so the other constructors of MachineThrottle (run/agent/factory/factory.py, the README's example) stay as they are. Rules: AGENT.md Layers (engine imports engine, extension, core, model only), Logging (lazy, no reason text logged), the async-sleep and process-runnable convention rules. The tests of K04 are in tests/engine/orchestrator/limit/throttle/throttle/test_wait.py. The existing tests of tests/engine/orchestrator/limit/throttle and tests/engine/orchestrator/run/agent/call must still pass.

Interface (the tests and the code meet on it): Builds on JournalEventKind.THROTTLE_WAIT = "throttle-wait" and JournalEvent.task / JournalEvent.waited_s (key "waited-s") of hscaffold.model.engine.orchestrator.run.journal.event, and on JournalRecorder.record_event(kind, by="engine", reason=None, pid=None, task=None, waited_s=None) -> RunJournal of hscaffold.engine.orchestrator.run.journal.journal, which raises SEJournalError subclasses (hscaffold.engine.orchestrator.run.journal.exception).

Module hscaffold.model.engine.orchestrator.limit.throttle.slot.slot
class ThrottleSlot(BaseModel). The existing fields are unchanged.
  New ClassVar WAITED_S_MIN: ClassVar[float] = 0.0
  New fields:
    waited_s: float = 0.0. Key "waited-s". None becomes 0.0. An int or float >= WAITED_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEThrottleSlotInvalidWaited.
    wait_reason: Optional[ThrottleWaitReason] = None. Key "wait-reason". A ThrottleWaitReason member or its value (hscaffold.model.engine.orchestrator.limit.throttle.wait.enums), or None. Anything else raises SEThrottleSlotInvalidWaitReason.
Exceptions: hscaffold.model.engine.orchestrator.limit.throttle.slot.exception re-exports these in a sorted __all__. They are defined in throttle_slot_exceptions.py after the file's existing base exception, as its subclasses: SEThrottleSlotInvalidWaitReason, SEThrottleSlotInvalidWaited.

Module hscaffold.engine.orchestrator.limit.throttle.throttle
class MachineThrottle
  __init__(self, config: Optional[OrchestratorThrottleConfig], repository: str, run: Optional[str] = None, credit: Optional[CreditCheck] = None, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, recorder: Optional[JournalRecorder] = None, logger: Optional[Logger] = None) -> None
  New attribute recorder: Optional[JournalRecorder]
  async def take(self, task: str, provider: Optional[str] = None) -> ThrottleSlot. Its decisions are unchanged.
    - When at least one try returned a ThrottleWait, the slot returned (granted or forced) carries waited_s = monotonic seconds since the first try and wait_reason = the reason of the last wait.
    - Then, when recorder is not None, it calls recorder.record_event(JournalEventKind.THROTTLE_WAIT, reason=&lt;wait_reason.value>, task=task, waited_s=&lt;waited_s>).
    - A slot granted at the first try has waited_s 0.0 and wait_reason None, and nothing is recorded.
    - A SEJournalError from the recorder is logged at WARNING and never raised, and the slot is unchanged.
  try_take, give_back, give_back_run, settings, state and waiting are unchanged.

Module hscaffold.engine.orchestrator.run.agent.call.call: when no throttle is given, AgentCall's default throttle is MachineThrottle(section.throttle if section else None, str(project.resolve()), run=ticket, credit=self.credit, recorder=JournalRecorder(project / ".git", ticket) if ticket else None).

### <a id="k13"></a>K13: The hand-back check records giving up on a slot as an event of the run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K10](#k10) | [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/check/check.py`

**Done when:** uv run pytest tests/module/rule/hook -n 2 and uv run pytest tests/convention -n 2 pass.

**Brief:**

When CheckTouchedHook gives up waiting for a heavy-work slot, it must record one slot-give-up event in the run's journal (state.json in the common git dir) naming the task and the seconds waited. It finds the run from the worktree folder's name, `<ticket>-<task>`. Do this as the interface below says. Specifications: criteria 2 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-31 criterion 3 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

**The decision the hook returns must not change**: same verdict, same messages, same notes. A journal that is missing or cannot be written is logged at WARNING and never raised. Private helpers such as _run_all may return what the decision needs, for example whether the slot was given up and which heavy checks were left. Never log a changed path or a command output. Rules: AGENT.md Layers (module imports engine), Logging, Messages. The tests of K05 are in tests/module/rule/hook/check/test_wait.py. The existing tests of tests/module/rule/hook must still pass.

Interface (the tests and the code meet on it): Builds on JournalEventKind.SLOT_GIVE_UP = "slot-give-up" and JournalEvent.task / JournalEvent.waited_s of hscaffold.model.engine.orchestrator.run.journal.event, on JournalRecorder(git_dir: Path, ticket: str).record_event(kind, by="engine", reason=None, pid=None, task=None, waited_s=None) -> RunJournal of hscaffold.engine.orchestrator.run.journal.journal (it raises SEJournalError subclasses), and on HeavySlot.waited_s: float of hscaffold.module.ticket.done.check.slot.slot (the seconds the last take_within waited, also when it gave up).

Module hscaffold.module.rule.hook.check.check
class CheckTouchedHook(Hook). The constructor is unchanged.
  New ClassVars:
    GIVE_UP_REASON: ClassVar[str] = "No heavy-work slot within {wait_s} s: {checks} left to the done check."
    WORKTREE_PATTERN: ClassVar[str] = r"^(?P&lt;ticket>.+)-(?P&lt;task>[^-]+)$". A task's worktree folder is named "&lt;ticket>-&lt;task>" (WorktreeFolder.worktree_path).
    BY: ClassVar[str] = "check-touched"
  def run_of(self, top: Path) -> Optional[Tuple[str, str]]: the (ticket, task) that top.name names, or None when it does not match WORKTREE_PATTERN.
  def record_give_up(self, common: Path, top: Path, waited_s: float, checks: List[str]) -> bool. When run_of(top) names a run, it calls JournalRecorder(common, ticket).record_event(JournalEventKind.SLOT_GIVE_UP, by=BY, reason=GIVE_UP_REASON.format(wait_s=&lt;int seconds waited>, checks=", ".join(checks)), task=task, waited_s=waited_s) and returns True. It returns False when no run is named, or when the journal is missing or cannot be written (a SEJournalError, logged at WARNING and never raised).
  async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision. When a heavy check was left because no slot came within the wait, it calls record_give_up once per decision with slot.waited_s and the names of the heavy checks left. The returned decision (verdict and messages) is exactly that of today (D47).

### <a id="k16"></a>K16: The collector reads the time from approval to the first build run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K07](#k07), [K15](#k15) | [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/progress/progress.py`
- `src/hscaffold/module/rule/efficiency/fact/fact.py`
- `src/hscaffold/module/rule/efficiency/collect/collect.py`
- `tests/module/rule/efficiency/collect/test_collect.py`
- `tests/module/rule/efficiency/epic/collect/test_collect.py`

**Done when:** uv run pytest tests/module/rule/efficiency tests/module/ticket/progress -n 2 and uv run pytest tests/convention -n 2 pass.

**Brief:**

Add TicketProgressFile.stamped. Make PhaseFactsReader.ticket fill approval_to_start_s and held_reasons from the stamped PROGRESS.md events. Make EfficiencyCollection print them, writing `not known` for a missing figure. Do this as the interface below says; the TicketFacts model is task K15's. Specifications: criteria 5 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

The read is deterministic: the same repository gives the same facts (UC-F7-06). No event text is logged. Rules: AGENT.md Logging, Typing (no raw dictionary returned, D66), Docstrings. The tests of K07 are in tests/module/ticket/progress/progress/test_stamped.py, tests/module/rule/efficiency/fact/test_queue.py and tests/module/rule/efficiency/collect/test_queue.py. The existing tests of tests/module/rule/efficiency, tests/module/ticket/progress and tests/e2e/parity/progress must still pass.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.progress.progress
class TicketProgressFile
  New method def stamped(self, prefix: str) -> List[Tuple[datetime, str]]: the UTC time and the text (after the time) of each event whose text starts with prefix, oldest first. An event whose time cannot be read is skipped with a WARNING, as moments() does. It is empty when the file or the section is absent. The other methods are unchanged.

Module hscaffold.model.module.rule.efficiency.ticket.ticket
class TicketFacts(BaseModel). The existing fields are unchanged.
  New ClassVar APPROVAL_TO_START_S_MIN: ClassVar[int] = 0
  New fields:
    approval_to_start_s: Optional[int] = None. Key "approval-to-start-s". An int >= APPROVAL_TO_START_S_MIN, or None for not known. A bool, a non-int or a negative value raises SETicketFactsInvalidApprovalToStart.
    held_reasons: List[str] = []. Key "held-reasons". A list of non-empty strings, stripped. None becomes []. Anything else raises SETicketFactsInvalidHeldReasons.
Exceptions: the TicketFacts exception package re-exports these in a sorted __all__, after the model's existing base exception and as its subclasses: SETicketFactsInvalidApprovalToStart, SETicketFactsInvalidHeldReasons.

Module hscaffold.module.rule.efficiency.fact.fact
class PhaseFactsReader
  New ClassVars: APPROVED_EVENT: ClassVar[str] = "Plan approved", STARTED_EVENT: ClassVar[str] = "Build run started", HELD_EVENT: ClassVar[str] = "Held by the start rule: "
  def ticket(self, ticket_id: str, done: bool, records: Optional[List[CallRecord]] = None) -> TicketFacts. The signature is unchanged. It also fills these:
    - approval_to_start_s: int seconds from the earliest APPROVED_EVENT to the earliest STARTED_EVENT at or after it, or None when either is missing.
    - held_reasons: the text after HELD_EVENT of each held event at or after that approval and before that start (or any time after the approval when there is no start), in order, each once. It is [] without an approval.

Module hscaffold.module.rule.efficiency.collect.collect
class EfficiencyCollection: each ticket's line of the collected facts adds "approval to first build run {n} s", or "approval to first build run not known" (NOT_KNOWN) when the figure is None, and "held by: {reasons joined with '; '}" when held_reasons is not empty. The other lines are unchanged.

### <a id="k17"></a>K17: READMEs of the model folders

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K08](#k08), [K10](#k10), [K11](#k11), [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/README.md`
- `src/hscaffold/model/module/rule/README.md`
- `src/hscaffold/model/engine/orchestrator/run/journal/README.md`
- `src/hscaffold/model/engine/orchestrator/limit/throttle/README.md`

**Done when:** python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket, --folder src/hscaffold/model/module/rule, --folder src/hscaffold/model/engine/orchestrator/run/journal and --folder src/hscaffold/model/engine/orchestrator/limit/throttle each print nothing.

**Brief:**

Update the READMEs of the model folders whose code changed (TKT-29), following the readme skill (.claude/skills/readme/). In the sections, the Mermaid diagram and the prose of how it works, describe:
- DoneVerdict's started, ended, duration-s and slot-wait-s.
- JournalEvent's task and waited-s, and the slot-give-up and throttle-wait kinds.
- ThrottleSlot's waited-s and wait-reason.
- TicketFacts' approval-to-start-s and held-reasons.
Say that older files still load (D47). Draw no graph and touch no .graphify/ folder. Specifications: REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and the repository layout (docs/specs/03-technical/repository-layout.md). Write in British English, with no em dash.

### <a id="k18"></a>K18: READMEs of the module and engine folders

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K09](#k09), [K12](#k12), [K13](#k13), [K14](#k14), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/engine/orchestrator/README.md`

**Done when:** python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket, --folder src/hscaffold/module/rule and --folder src/hscaffold/engine/orchestrator each print nothing.

**Brief:**

Update the READMEs of the module and engine folders whose code changed (TKT-29), following the readme skill (.claude/skills/readme/). In the sections, the Mermaid diagram and the prose of how it works, describe:
- In src/hscaffold/module/ticket/README.md: DoneGate timing each check and HeavySlot.waited_s; StartQueueLog, StartRule.record_refusal and record_start, and the group run calling them.
- In src/hscaffold/module/rule/README.md: CheckTouchedHook recording a slot-give-up event; PhaseFactsReader and EfficiencyCollection giving approval to first build run.
- In src/hscaffold/engine/orchestrator/README.md: MachineThrottle's recorder and throttle-wait events; JournalRecorder.record_event's task and waited_s; AgentCall's default throttle writing to the run's journal.
State that steps, verdicts and exit codes are unchanged (D47). Draw no graph and touch no .graphify/ folder. Specifications: REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-31 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Write in British English, with no em dash.

### <a id="k19"></a>K19: Parity page: the queues of a run are measured

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K09](#k09), [K12](#k12), [K13](#k13), [K14](#k14), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `docs/technical/parity.md`

**Done when:** docs/technical/parity.md no longer lists T9.73 among the speed-ups still to build and describes the five records with working links, and python3 .claude/scripts/docs/readmes.py check prints no gap for docs/technical/parity.md.

**Brief:**

In docs/technical/parity.md, move "The queues of a run are measured: T9.73" out of the speed-ups still to build (section #speed-ups-still-to-build), as TICKET.md's technical pages say. Say in one or two sentences what is now recorded:
- each check's times and slot wait in the verdict file;
- a hand-back check's give-up as an event of the run;
- each agent's throttle wait in the run's journal;
- each distinct start-rule refusal in PROGRESS.md;
- the time from approval to the first build run in a phase's facts.
Link REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md) with paths relative to docs/technical/. Keep the page's shape, and change no other entry. Write in British English, with no em dash.

### <a id="k21"></a>K21: Tests: a wave worker's throttle wait is written to the run's journal

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/agent/factory/test_factory.py`
- `tests/engine/orchestrator/run/agent/retry/factory/test_factory.py`
- `tests/module/ticket/run/worker/test_worker.py`

**Done when:** uv run pytest tests/engine/orchestrator/run/agent/factory/test_factory.py tests/engine/orchestrator/run/agent/retry/factory/test_factory.py tests/module/ticket/run/worker/test_worker.py --collect-only -q exits 0, and the new tests fail before K20.

**Brief:**

Write the failing tests first for the open review finding of T9.73 (docs/tickets/T9.73/REVIEW.md, acceptance criterion 3, REQ-T06-33: each agent's throttle wait is an event of the run's journal). Today AgentRetry.run builds AgentRunFactory(self.adapter, self.request).create() with no throttle, and AgentRunFactory.create() then builds a MachineThrottle with no recorder, so the workers TicketWorker starts through AgentRetryFactory write no throttle-wait event. The interface the tests pin: AgentRunFactory(adapter, request, throttle=None, recorder=None), AgentRetryFactory(adapter, request, worktree=None, recorder=None) and AgentRetry(adapter, request, worktree=None, recorder=None): a recorder given to the retry reaches the MachineThrottle that AgentRunFactory.create() builds, so its wait is a throttle-wait event of the run's journal. In tests/engine/orchestrator/run/agent/factory/test_factory.py: a factory given a recorder and no throttle builds a run whose throttle holds that recorder; with a throttle given, the throttle is kept as it is; with neither, the throttle has no recorder (today's behaviour). In tests/engine/orchestrator/run/agent/retry/factory/test_factory.py: the recorder given to AgentRetryFactory is the one of the AgentRetry it creates. In tests/module/ticket/run/worker/test_worker.py: a worker of a ticket passes the retry a JournalRecorder of the run's repository (project / '.git', the ticket id), as AgentCall does at call.py:157. Use real objects and the stand-ins already in these folders, no unittest.mock, and asyncio.run for coroutines. The tests fail until K20 lands, and load (collect) without error. Specifications: REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

### <a id="k20"></a>K20: A wave worker's throttle writes its wait to the run's journal

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K21](#k21), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/agent/factory/factory.py`
- `src/hscaffold/engine/orchestrator/run/agent/retry/factory/factory.py`
- `src/hscaffold/engine/orchestrator/run/agent/retry/retry.py`
- `src/hscaffold/module/ticket/run/worker/worker.py`

**Done when:** K21's tests pass: uv run pytest tests/engine/orchestrator/run/agent tests/module/ticket/run/worker -n 2, and uv run pytest tests/convention -n 2 passes.

**Brief:**

Close the open review finding of T9.73 (docs/tickets/T9.73/REVIEW.md, acceptance criterion 3, REQ-T06-33) so that K21's tests pass. Implement: AgentRunFactory(adapter, request, throttle=None, recorder=None), AgentRetryFactory(adapter, request, worktree=None, recorder=None) and AgentRetry(adapter, request, worktree=None, recorder=None): a recorder given to the retry reaches the MachineThrottle that AgentRunFactory.create() builds, so its wait is a throttle-wait event of the run's journal. AgentRunFactory keeps a throttle it is given as it is; when it builds one in create(), it passes its recorder to MachineThrottle (recorder=...). AgentRetryFactory stores the recorder and hands it to AgentRetry; AgentRetry passes it to AgentRunFactory at retry.py:152. TicketWorker (module/ticket/run/worker/worker.py:198) gives AgentRetryFactory a JournalRecorder of the run's repository and ticket, built as AgentCall builds it (call.py:157: JournalRecorder(project / '.git', ticket)). No other behaviour changes: steps, verdicts and exit codes are unchanged (D47), and a run with no ticket records nothing. Follow AGENT.md: Google docstrings with every new parameter under Args:, the logger last and stored by the class, no Any or object, Optional from typing. Then the sentences of docs/technical/parity.md:179 and src/hscaffold/engine/orchestrator/README.md:671-674 about each agent's throttle wait become true: change neither file. Specifications: REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: each check of the verdict file holds its times",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/ticket/done/verdict/test_verdict.py"
    ],
    "brief": "Extend the TestDoneVerdict class of tests/model/module/ticket/done/verdict/test_verdict.py. It covers the four new fields of DoneVerdict, which hold each check's start, end, duration and wait for a heavy-work slot in the verdict file. Specifications: criterion 1 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nKeep the six model tests (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip) and extend them for the new fields. Add tests for these cases:\n- A verdict without the new keys still loads, so verdict files written before this ticket stay readable (D47).\n- The kebab-case keys started, ended, duration-s and slot-wait-s are read and written.\n- A naive time, a bool, a negative duration or a negative wait is refused with its own exception.\n- An end before the start is refused with SEDoneVerdictEndedBeforeStarted.\n- None becomes 0.0 for slot-wait-s.\n- A not-applicable verdict with its times still needs its reason.\n\nUse parametrize for the bad values. No mocks. The tests fail until the implementation of the interface below exists. Rules: AGENT.md Tests, D37 models.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.ticket.done.verdict.verdict\nclass DoneVerdict(BaseModel)\n  The existing fields are unchanged: name, status, exit_code, evidence, reason, failures (keys in kebab-case; frozen; extra forbidden).\n  New ClassVars: DURATION_S_MIN: ClassVar[float] = 0.0, SLOT_WAIT_S_MIN: ClassVar[float] = 0.0\n  New fields:\n    started: Optional[datetime] = None. Key \"started\". A timezone-aware datetime or ISO 8601 string, converted to UTC. A naive time or a non-time raises SEDoneVerdictInvalidStarted.\n    ended: Optional[datetime] = None. Key \"ended\". Same rule, raises SEDoneVerdictInvalidEnded.\n    duration_s: Optional[float] = None. Key \"duration-s\". An int or float >= DURATION_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEDoneVerdictInvalidDuration.\n    slot_wait_s: float = 0.0. Key \"slot-wait-s\". None becomes 0.0. An int or float >= SLOT_WAIT_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEDoneVerdictInvalidSlotWait.\n  Validators: validate_started, validate_ended, validate_duration_s, validate_slot_wait_s, all mode=\"before\". The model validator validate_status_and_reason also raises SEDoneVerdictEndedBeforeStarted when started and ended are both set and ended < started.\nExceptions: hscaffold.model.module.ticket.done.verdict.exception re-exports these in a sorted __all__. They are defined in done_verdict_exceptions.py as subclasses of SEInvalidDoneVerdictException, sorted by name after the base: SEDoneVerdictEndedBeforeStarted, SEDoneVerdictInvalidDuration, SEDoneVerdictInvalidEnded, SEDoneVerdictInvalidSlotWait, SEDoneVerdictInvalidStarted.\nA verdict dictionary without the four keys validates as today, with started=None, ended=None, duration_s=None and slot_wait_s=0.0.",
    "done_when": "uv run pytest tests/model/module/ticket/done/verdict/test_verdict.py -n 2 collects the new tests, and they fail only because the new fields and exceptions are missing.",
    "interface": "Module hscaffold.model.module.ticket.done.verdict.verdict\nclass DoneVerdict(BaseModel)\n  The existing fields are unchanged: name, status, exit_code, evidence, reason, failures (keys in kebab-case; frozen; extra forbidden).\n  New ClassVars: DURATION_S_MIN: ClassVar[float] = 0.0, SLOT_WAIT_S_MIN: ClassVar[float] = 0.0\n  New fields:\n    started: Optional[datetime] = None. Key \"started\". A timezone-aware datetime or ISO 8601 string, converted to UTC. A naive time or a non-time raises SEDoneVerdictInvalidStarted.\n    ended: Optional[datetime] = None. Key \"ended\". Same rule, raises SEDoneVerdictInvalidEnded.\n    duration_s: Optional[float] = None. Key \"duration-s\". An int or float >= DURATION_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEDoneVerdictInvalidDuration.\n    slot_wait_s: float = 0.0. Key \"slot-wait-s\". None becomes 0.0. An int or float >= SLOT_WAIT_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEDoneVerdictInvalidSlotWait.\n  Validators: validate_started, validate_ended, validate_duration_s, validate_slot_wait_s, all mode=\"before\". The model validator validate_status_and_reason also raises SEDoneVerdictEndedBeforeStarted when started and ended are both set and ended < started.\nExceptions: hscaffold.model.module.ticket.done.verdict.exception re-exports these in a sorted __all__. They are defined in done_verdict_exceptions.py as subclasses of SEInvalidDoneVerdictException, sorted by name after the base: SEDoneVerdictEndedBeforeStarted, SEDoneVerdictInvalidDuration, SEDoneVerdictInvalidEnded, SEDoneVerdictInvalidSlotWait, SEDoneVerdictInvalidStarted.\nA verdict dictionary without the four keys validates as today, with started=None, ended=None, duration_s=None and slot_wait_s=0.0.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the done gate times each check and its slot wait",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/done/check/gate/test_time.py",
      "tests/module/ticket/done/check/slot/test_wait.py"
    ],
    "brief": "Write the tests of two things. First, the wait HeavySlot measures, in tests/module/ticket/done/check/slot/test_wait.py, class TestWait. Second, the times DoneGate writes on each verdict, in tests/module/ticket/done/check/gate/test_time.py, class TestTime. Specifications: criteria 1 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nFollow REQ-T06-33's Tests section: a stand-in run with two checks sharing one slot. Build a HeavySlot with slots=1 and a small poll_interval_s. Hold its lock from another HeavySlot instance, then release it, and assert that waited_s is above zero for the waiter and 0.0 for an immediate take. Also assert that take_within sets waited_s when it gives up.\n\nFor the gate, reuse the helpers of tests/module/ticket/done/check/gate/helpers.py. Import them by their full path and do not change that file. Give a fixed UTC clock, and cover these cases:\n- Every verdict has started, ended, a duration_s >= 0 and a slot_wait_s.\n- The first heavy step carries the wait of initialize(), and the other steps carry 0.0.\n- A not-applicable step has started == ended, duration_s 0.0 and slot_wait_s 0.0.\n- A timed-out step has its times.\n- Statuses, exit codes, evidence and step order are as before.\n\nRun coroutines through asyncio.run, with no async test. No mocks: use real commands such as the Python interpreter. Rules: AGENT.md Tests.\n\nInterface (the tests and the code meet on it): Builds on DoneVerdict of hscaffold.model.module.ticket.done.verdict.verdict, whose new fields are started: Optional[datetime], ended: Optional[datetime], duration_s: Optional[float] and slot_wait_s: float = 0.0.\n\nModule hscaffold.module.ticket.done.check.slot.slot\nclass HeavySlot (the constructor is unchanged: folder: Path, slots: int = 2, poll_interval_s: float = 2.0, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None)\n  New attribute waited_s: float. It is 0.0 after __init__. Each call of take() and take_within(wait_s) sets it to the monotonic seconds that call spent waiting before it held a slot. It is 0.0 when try_take() succeeds at once or when parent_held is true. take_within also sets it when it gives up, to the seconds it waited. try_take, release, apply and held are unchanged.\n\nModule hscaffold.module.ticket.done.check.gate.gate\nclass DoneGate(AsyncRunnable)\n  __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None. The clock gives timezone-aware UTC times and defaults to datetime.now(UTC).\n  New attributes: clock: Callable[[], datetime]. slot_wait_s: float, which is 0.0 until initialize() and then slot.waited_s after it took the heavy slot (0.0 when no step is heavy).\n  async run() -> None: every verdict appended to self.verdicts carries:\n    - started = clock() just before the command runs (after any lock) and ended = clock() after it ends or times out, with duration_s = (ended - started).total_seconds().\n    - slot_wait_s: the first step run with step.heavy true gets self.slot_wait_s. An end-to-end step adds the monotonic seconds spent in lock.take(self.slot). Every other step gets 0.0.\n    - A not-applicable step gets started = ended = clock(), duration_s = 0.0 and slot_wait_s = 0.0.\n  Names, statuses, exit codes, evidence, reasons, failures, step order and the raised SETicketToolMissing are unchanged (D47).",
    "done_when": "uv run pytest tests/module/ticket/done/check/slot/test_wait.py tests/module/ticket/done/check/gate/test_time.py -n 2 collects the tests, and they fail only because waited_s, slot_wait_s, the clock argument and the verdict times are missing.",
    "interface": "Builds on DoneVerdict of hscaffold.model.module.ticket.done.verdict.verdict, whose new fields are started: Optional[datetime], ended: Optional[datetime], duration_s: Optional[float] and slot_wait_s: float = 0.0.\n\nModule hscaffold.module.ticket.done.check.slot.slot\nclass HeavySlot (the constructor is unchanged: folder: Path, slots: int = 2, poll_interval_s: float = 2.0, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None)\n  New attribute waited_s: float. It is 0.0 after __init__. Each call of take() and take_within(wait_s) sets it to the monotonic seconds that call spent waiting before it held a slot. It is 0.0 when try_take() succeeds at once or when parent_held is true. take_within also sets it when it gives up, to the seconds it waited. try_take, release, apply and held are unchanged.\n\nModule hscaffold.module.ticket.done.check.gate.gate\nclass DoneGate(AsyncRunnable)\n  __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None. The clock gives timezone-aware UTC times and defaults to datetime.now(UTC).\n  New attributes: clock: Callable[[], datetime]. slot_wait_s: float, which is 0.0 until initialize() and then slot.waited_s after it took the heavy slot (0.0 when no step is heavy).\n  async run() -> None: every verdict appended to self.verdicts carries:\n    - started = clock() just before the command runs (after any lock) and ended = clock() after it ends or times out, with duration_s = (ended - started).total_seconds().\n    - slot_wait_s: the first step run with step.heavy true gets self.slot_wait_s. An end-to-end step adds the monotonic seconds spent in lock.take(self.slot). Every other step gets 0.0.\n    - A not-applicable step gets started = ended = clock(), duration_s = 0.0 and slot_wait_s = 0.0.\n  Names, statuses, exit codes, evidence, reasons, failures, step order and the raised SETicketToolMissing are unchanged (D47).",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: journal events name a task and the time it waited",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/orchestrator/run/journal/event/test_event.py",
      "tests/model/engine/orchestrator/run/journal/event/test_enums.py",
      "tests/engine/orchestrator/run/journal/journal/test_wait.py",
      "tests/model/engine/orchestrator/run/journal/event/exception/test_journal_event_exceptions.py"
    ],
    "brief": "Write the tests of the two new event kinds and the two new fields of the run's journal events, and of JournalRecorder.record_event writing them. Specifications: criteria 2, 3 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nFiles:\n- tests/model/engine/orchestrator/run/journal/event/test_event.py, class TestJournalEvent. Extend it if it exists, else create it with the six model tests. Cover task and waited-s, the refusals of each with its own exception, and an event without them loading and serialising exactly as today.\n- tests/model/engine/orchestrator/run/journal/event/test_enums.py, class TestEnums. Cover the members and their kebab-case values.\n- tests/engine/orchestrator/run/journal/journal/test_wait.py, class TestWait. Begin a real journal in a temporary git dir with JournalRecorder.begin and a one-task plan. Record a throttle-wait and a slot-give-up event with task and waited_s, read the events back, and check that they survive adopt_plan. Check that record_event without a journal still raises SEJournalMissing.\n\nNo mocks, no async tests. Rules: AGENT.md Tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.journal.event.enums\nclass JournalEventKind(StrEnum), @unique, members sorted by name: END = \"end\", LAUNCH = \"launch\", SLOT_GIVE_UP = \"slot-give-up\", START = \"start\", STOP = \"stop\", THROTTLE_WAIT = \"throttle-wait\".\n\nModule hscaffold.model.engine.orchestrator.run.journal.event.event\nclass JournalEvent(BaseModel). The existing fields time, kind, by, reason and pid are unchanged (keys kebab-case, frozen, extra forbidden, validate_by_name=False).\n  New ClassVar WAITED_S_MIN: ClassVar[float] = 0.0\n  New fields:\n    task: Optional[str] = None. Key \"task\". A non-empty string, stripped, or None. Anything else raises SEJournalEventInvalidTask.\n    waited_s: Optional[float] = None. Key \"waited-s\". An int or float >= WAITED_S_MIN, returned as float, or None. A bool, a non-number or a value below the minimum raises SEJournalEventInvalidWaited.\n  Validators validate_task and validate_waited_s, mode=\"before\".\nExceptions: hscaffold.model.engine.orchestrator.run.journal.event.exception re-exports these in a sorted __all__. They are defined in journal_event_exceptions.py as subclasses of SEInvalidJournalEventException: SEJournalEventInvalidTask, SEJournalEventInvalidWaited.\n\nModule hscaffold.engine.orchestrator.run.journal.journal\nclass JournalRecorder\n  def record_event(self, kind: JournalEventKind, by: str = \"engine\", reason: Optional[str] = None, pid: Optional[int] = None, task: Optional[str] = None, waited_s: Optional[float] = None) -> RunJournal. It records one event stamped by the clock, with task and waited_s when given. It raises as today: SEJournalMissing, SEJournalTransitionRefused, SEJournalUnreadable, SEJournalUnwritable.\n  Events are kept through every transition and adopt_plan. An event without task or waited_s is written as today, since exclude_none applies.",
    "done_when": "uv run pytest tests/model/engine/orchestrator/run/journal/event tests/engine/orchestrator/run/journal/journal/test_wait.py -n 2 collects the tests, and they fail only because the new members, fields and keyword arguments are missing.",
    "interface": "Module hscaffold.model.engine.orchestrator.run.journal.event.enums\nclass JournalEventKind(StrEnum), @unique, members sorted by name: END = \"end\", LAUNCH = \"launch\", SLOT_GIVE_UP = \"slot-give-up\", START = \"start\", STOP = \"stop\", THROTTLE_WAIT = \"throttle-wait\".\n\nModule hscaffold.model.engine.orchestrator.run.journal.event.event\nclass JournalEvent(BaseModel). The existing fields time, kind, by, reason and pid are unchanged (keys kebab-case, frozen, extra forbidden, validate_by_name=False).\n  New ClassVar WAITED_S_MIN: ClassVar[float] = 0.0\n  New fields:\n    task: Optional[str] = None. Key \"task\". A non-empty string, stripped, or None. Anything else raises SEJournalEventInvalidTask.\n    waited_s: Optional[float] = None. Key \"waited-s\". An int or float >= WAITED_S_MIN, returned as float, or None. A bool, a non-number or a value below the minimum raises SEJournalEventInvalidWaited.\n  Validators validate_task and validate_waited_s, mode=\"before\".\nExceptions: hscaffold.model.engine.orchestrator.run.journal.event.exception re-exports these in a sorted __all__. They are defined in journal_event_exceptions.py as subclasses of SEInvalidJournalEventException: SEJournalEventInvalidTask, SEJournalEventInvalidWaited.\n\nModule hscaffold.engine.orchestrator.run.journal.journal\nclass JournalRecorder\n  def record_event(self, kind: JournalEventKind, by: str = \"engine\", reason: Optional[str] = None, pid: Optional[int] = None, task: Optional[str] = None, waited_s: Optional[float] = None) -> RunJournal. It records one event stamped by the clock, with task and waited_s when given. It raises as today: SEJournalMissing, SEJournalTransitionRefused, SEJournalUnreadable, SEJournalUnwritable.\n  Events are kept through every transition and adopt_plan. An event without task or waited_s is written as today, since exclude_none applies.",
    "changes": [],
    "wave": 1,
    "adopted": [
      "tests/model/engine/orchestrator/run/journal/event/exception/test_journal_event_exceptions.py"
    ]
  },
  {
    "id": "K04",
    "title": "Tests: the throttle keeps each agent's wait in the run's journal",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/limit/throttle/throttle/test_wait.py",
      "tests/model/engine/orchestrator/limit/throttle/slot/test_slot.py"
    ],
    "brief": "Write the tests of the throttle's recorded waits. The folder tests/engine/orchestrator/limit/throttle is at its limit of 5 Python files, so put the new tests in its sub-folder tests/engine/orchestrator/limit/throttle/throttle/test_wait.py, class TestWait. Also extend TestThrottleSlot in tests/model/engine/orchestrator/limit/throttle/slot/test_slot.py: keep the six model tests and cover the two new fields. Specifications: criteria 3 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nFollow REQ-T06-28's Tests: agents held by each cap and by a hold. Use a real temporary throttle folder, a small poll_interval_s and a real JournalRecorder whose journal was begun in a temporary git dir. Cover these cases:\n- Running-full: max_running reached by a slot of another task, then given back.\n- Starts-spent: max_starts_per_minute reached, with an injected clock moving on.\n- Rate-limited: a CreditCheck hold on the provider, lifted.\n- A forced start past wait_limit_s.\nEach ends with one throttle-wait event in the journal naming the task, waited-s > 0 and the reason value, and a slot whose waited_s and wait_reason match. Also cover these:\n- An agent let through at once writes no event and has waited_s 0.0.\n- A missing journal or an unwritable one never raises and never changes the slot.\n- Without a recorder, nothing is written.\n\nRun coroutines through asyncio.run. No mocks. Rules: AGENT.md Tests.\n\nInterface (the tests and the code meet on it): Builds on JournalEventKind.THROTTLE_WAIT = \"throttle-wait\" and JournalEvent.task / JournalEvent.waited_s (key \"waited-s\") of hscaffold.model.engine.orchestrator.run.journal.event, and on JournalRecorder.record_event(kind, by=\"engine\", reason=None, pid=None, task=None, waited_s=None) -> RunJournal of hscaffold.engine.orchestrator.run.journal.journal, which raises SEJournalError subclasses (hscaffold.engine.orchestrator.run.journal.exception).\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.slot.slot\nclass ThrottleSlot(BaseModel). The existing fields are unchanged.\n  New ClassVar WAITED_S_MIN: ClassVar[float] = 0.0\n  New fields:\n    waited_s: float = 0.0. Key \"waited-s\". None becomes 0.0. An int or float >= WAITED_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEThrottleSlotInvalidWaited.\n    wait_reason: Optional[ThrottleWaitReason] = None. Key \"wait-reason\". A ThrottleWaitReason member or its value (hscaffold.model.engine.orchestrator.limit.throttle.wait.enums), or None. Anything else raises SEThrottleSlotInvalidWaitReason.\nExceptions: hscaffold.model.engine.orchestrator.limit.throttle.slot.exception re-exports these in a sorted __all__. They are defined in throttle_slot_exceptions.py after the file's existing base exception, as its subclasses: SEThrottleSlotInvalidWaitReason, SEThrottleSlotInvalidWaited.\n\nModule hscaffold.engine.orchestrator.limit.throttle.throttle\nclass MachineThrottle\n  __init__(self, config: Optional[OrchestratorThrottleConfig], repository: str, run: Optional[str] = None, credit: Optional[CreditCheck] = None, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, recorder: Optional[JournalRecorder] = None, logger: Optional[Logger] = None) -> None\n  New attribute recorder: Optional[JournalRecorder]\n  async def take(self, task: str, provider: Optional[str] = None) -> ThrottleSlot. Its decisions are unchanged.\n    - When at least one try returned a ThrottleWait, the slot returned (granted or forced) carries waited_s = monotonic seconds since the first try and wait_reason = the reason of the last wait.\n    - Then, when recorder is not None, it calls recorder.record_event(JournalEventKind.THROTTLE_WAIT, reason=<wait_reason.value>, task=task, waited_s=<waited_s>).\n    - A slot granted at the first try has waited_s 0.0 and wait_reason None, and nothing is recorded.\n    - A SEJournalError from the recorder is logged at WARNING and never raised, and the slot is unchanged.\n  try_take, give_back, give_back_run, settings, state and waiting are unchanged.\n\nModule hscaffold.engine.orchestrator.run.agent.call.call: when no throttle is given, AgentCall's default throttle is MachineThrottle(section.throttle if section else None, str(project.resolve()), run=ticket, credit=self.credit, recorder=JournalRecorder(project / \".git\", ticket) if ticket else None).",
    "done_when": "uv run pytest tests/engine/orchestrator/limit/throttle/throttle/test_wait.py tests/model/engine/orchestrator/limit/throttle/slot/test_slot.py -n 2 collects the tests, and they fail only because the recorder argument and the slot's new fields are missing.",
    "interface": "Builds on JournalEventKind.THROTTLE_WAIT = \"throttle-wait\" and JournalEvent.task / JournalEvent.waited_s (key \"waited-s\") of hscaffold.model.engine.orchestrator.run.journal.event, and on JournalRecorder.record_event(kind, by=\"engine\", reason=None, pid=None, task=None, waited_s=None) -> RunJournal of hscaffold.engine.orchestrator.run.journal.journal, which raises SEJournalError subclasses (hscaffold.engine.orchestrator.run.journal.exception).\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.slot.slot\nclass ThrottleSlot(BaseModel). The existing fields are unchanged.\n  New ClassVar WAITED_S_MIN: ClassVar[float] = 0.0\n  New fields:\n    waited_s: float = 0.0. Key \"waited-s\". None becomes 0.0. An int or float >= WAITED_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEThrottleSlotInvalidWaited.\n    wait_reason: Optional[ThrottleWaitReason] = None. Key \"wait-reason\". A ThrottleWaitReason member or its value (hscaffold.model.engine.orchestrator.limit.throttle.wait.enums), or None. Anything else raises SEThrottleSlotInvalidWaitReason.\nExceptions: hscaffold.model.engine.orchestrator.limit.throttle.slot.exception re-exports these in a sorted __all__. They are defined in throttle_slot_exceptions.py after the file's existing base exception, as its subclasses: SEThrottleSlotInvalidWaitReason, SEThrottleSlotInvalidWaited.\n\nModule hscaffold.engine.orchestrator.limit.throttle.throttle\nclass MachineThrottle\n  __init__(self, config: Optional[OrchestratorThrottleConfig], repository: str, run: Optional[str] = None, credit: Optional[CreditCheck] = None, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, recorder: Optional[JournalRecorder] = None, logger: Optional[Logger] = None) -> None\n  New attribute recorder: Optional[JournalRecorder]\n  async def take(self, task: str, provider: Optional[str] = None) -> ThrottleSlot. Its decisions are unchanged.\n    - When at least one try returned a ThrottleWait, the slot returned (granted or forced) carries waited_s = monotonic seconds since the first try and wait_reason = the reason of the last wait.\n    - Then, when recorder is not None, it calls recorder.record_event(JournalEventKind.THROTTLE_WAIT, reason=<wait_reason.value>, task=task, waited_s=<waited_s>).\n    - A slot granted at the first try has waited_s 0.0 and wait_reason None, and nothing is recorded.\n    - A SEJournalError from the recorder is logged at WARNING and never raised, and the slot is unchanged.\n  try_take, give_back, give_back_run, settings, state and waiting are unchanged.\n\nModule hscaffold.engine.orchestrator.run.agent.call.call: when no throttle is given, AgentCall's default throttle is MachineThrottle(section.throttle if section else None, str(project.resolve()), run=ticket, credit=self.credit, recorder=JournalRecorder(project / \".git\", ticket) if ticket else None).",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: a hand-back check that gives up records an event of the run",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/check/test_wait.py",
      "tests/module/rule/hook/check/wait/test_wait.py"
    ],
    "brief": "Write tests/module/rule/hook/check/test_wait.py, class TestWait. When CheckTouchedHook gives up waiting for a heavy-work slot and lets the worker go, an event of the run's journal must name the task and the time waited. Specifications: criteria 2 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-31 criterion 3 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nFollow the Tests section of REQ-T06-33: a hand-back check held past its wait. Use a real git repository with a linked worktree folder named `<ticket>-<task>` (for example T1.01-K03), and a run journal begun for the ticket in the common git dir with JournalRecorder. Use a HeavySlot of one slot held by another instance, hand_back_wait_s=1, and a HookSet with one heavy check. Follow the way the neighbouring test_slot.py builds these, but do not change it. Assert these things:\n- The decision stays ALLOW, with the same note as today.\n- One slot-give-up event names the task, waited-s >= 1 and by check-touched.\n- run_of parses `<ticket>-<task>` and gives None for a folder that does not match.\n- record_give_up returns False and writes nothing when there is no journal or no run in the name.\n- A check that got its slot records nothing.\n\nRun coroutines through asyncio.run. No mocks. Rules: AGENT.md Tests.\n\nInterface (the tests and the code meet on it): Builds on JournalEventKind.SLOT_GIVE_UP = \"slot-give-up\" and JournalEvent.task / JournalEvent.waited_s of hscaffold.model.engine.orchestrator.run.journal.event, on JournalRecorder(git_dir: Path, ticket: str).record_event(kind, by=\"engine\", reason=None, pid=None, task=None, waited_s=None) -> RunJournal of hscaffold.engine.orchestrator.run.journal.journal (it raises SEJournalError subclasses), and on HeavySlot.waited_s: float of hscaffold.module.ticket.done.check.slot.slot (the seconds the last take_within waited, also when it gave up).\n\nModule hscaffold.module.rule.hook.check.check\nclass CheckTouchedHook(Hook). The constructor is unchanged.\n  New ClassVars:\n    GIVE_UP_REASON: ClassVar[str] = \"No heavy-work slot within {wait_s} s: {checks} left to the done check.\"\n    WORKTREE_PATTERN: ClassVar[str] = r\"^(?P<ticket>.+)-(?P<task>[^-]+)$\". A task's worktree folder is named \"<ticket>-<task>\" (WorktreeFolder.worktree_path).\n    BY: ClassVar[str] = \"check-touched\"\n  def run_of(self, top: Path) -> Optional[Tuple[str, str]]: the (ticket, task) that top.name names, or None when it does not match WORKTREE_PATTERN.\n  def record_give_up(self, common: Path, top: Path, waited_s: float, checks: List[str]) -> bool. When run_of(top) names a run, it calls JournalRecorder(common, ticket).record_event(JournalEventKind.SLOT_GIVE_UP, by=BY, reason=GIVE_UP_REASON.format(wait_s=<int seconds waited>, checks=\", \".join(checks)), task=task, waited_s=waited_s) and returns True. It returns False when no run is named, or when the journal is missing or cannot be written (a SEJournalError, logged at WARNING and never raised).\n  async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision. When a heavy check was left because no slot came within the wait, it calls record_give_up once per decision with slot.waited_s and the names of the heavy checks left. The returned decision (verdict and messages) is exactly that of today (D47).",
    "done_when": "uv run pytest tests/module/rule/hook/check/test_wait.py -n 2 collects the tests, and they fail only because run_of, record_give_up and the recorded event are missing.",
    "interface": "Builds on JournalEventKind.SLOT_GIVE_UP = \"slot-give-up\" and JournalEvent.task / JournalEvent.waited_s of hscaffold.model.engine.orchestrator.run.journal.event, on JournalRecorder(git_dir: Path, ticket: str).record_event(kind, by=\"engine\", reason=None, pid=None, task=None, waited_s=None) -> RunJournal of hscaffold.engine.orchestrator.run.journal.journal (it raises SEJournalError subclasses), and on HeavySlot.waited_s: float of hscaffold.module.ticket.done.check.slot.slot (the seconds the last take_within waited, also when it gave up).\n\nModule hscaffold.module.rule.hook.check.check\nclass CheckTouchedHook(Hook). The constructor is unchanged.\n  New ClassVars:\n    GIVE_UP_REASON: ClassVar[str] = \"No heavy-work slot within {wait_s} s: {checks} left to the done check.\"\n    WORKTREE_PATTERN: ClassVar[str] = r\"^(?P<ticket>.+)-(?P<task>[^-]+)$\". A task's worktree folder is named \"<ticket>-<task>\" (WorktreeFolder.worktree_path).\n    BY: ClassVar[str] = \"check-touched\"\n  def run_of(self, top: Path) -> Optional[Tuple[str, str]]: the (ticket, task) that top.name names, or None when it does not match WORKTREE_PATTERN.\n  def record_give_up(self, common: Path, top: Path, waited_s: float, checks: List[str]) -> bool. When run_of(top) names a run, it calls JournalRecorder(common, ticket).record_event(JournalEventKind.SLOT_GIVE_UP, by=BY, reason=GIVE_UP_REASON.format(wait_s=<int seconds waited>, checks=\", \".join(checks)), task=task, waited_s=waited_s) and returns True. It returns False when no run is named, or when the journal is missing or cannot be written (a SEJournalError, logged at WARNING and never raised).\n  async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision. When a heavy check was left because no slot came within the wait, it calls record_give_up once per decision with slot.waited_s and the names of the heavy checks left. The returned decision (verdict and messages) is exactly that of today (D47).",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: the start rule's refusals are recorded once per reason",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/start/rule/queue/test_queue.py",
      "tests/module/ticket/start/rule/rule/queue/test_record.py",
      "tests/module/ticket/group/run/test_queue.py"
    ],
    "brief": "Write the tests of how the start rule's refusals of an approved ticket, and the start of its first build run, are recorded in its PROGRESS.md. Specifications: criteria 4 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nFiles:\n- tests/module/ticket/start/rule/queue/test_queue.py, class TestStartQueueLog. Follow the Tests section of REQ-T06-33: a ticket refused twice for one reason, then for another. Only the first refusal and the new reason are written, and the same verdict again changes no byte of PROGRESS.md. Also cover these cases:\n  - A verdict of a ticket whose plan is not approved writes nothing, and neither does a READY, DONE or REVIEW verdict.\n  - record_start writes one \"Build run started\" event.\n  - recorded() reads the reasons back in order.\n- tests/module/ticket/start/rule/rule/queue/test_record.py, class TestRecord. It goes in a sub-folder because tests/module/ticket/start/rule/rule is at its limit of 5 files. Check that StartRule.record_refusal and StartRule.record_start delegate with the approval read from PLAN.md, and that judge() itself writes no file. Reuse tests/module/ticket/start/rule/rule/helpers.py by its full path, without changing it.\n- tests/module/ticket/group/run/test_queue.py, class TestQueue. Check that the group run records the refusal of a held approved ticket, once, and the start of the build run of a ticket it starts. Use the stand-ins the neighbouring tests of tests/module/ticket/group/run use, without changing them.\n\nUse real temporary folders and files, no mocks, and asyncio.run for coroutines. Rules: AGENT.md Tests.\n\nInterface (the tests and the code meet on it): Builds on StartVerdict (hscaffold.model.module.ticket.start.verdict.verdict: ticket, state: StartState, reasons: List[str]), StartState (hscaffold.model.module.ticket.start.enums: DONE, REVIEW, HELD, READY) and TicketProgressFile (hscaffold.module.ticket.progress.progress: create(), events(), add_event(text, moment=None)).\n\nNew module hscaffold.module.ticket.start.rule.queue.queue\nclass StartQueueLog\n  Attributes: REFUSED_EVENT: ClassVar[str] = \"Held by the start rule: {reason}\", STARTED_EVENT: ClassVar[str] = \"Build run started\", TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\", root: Path, logger: Logger\n  __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  def recorded(self, ticket_id: str) -> List[str]: the reasons already recorded in docs/tickets/<ticket_id>/PROGRESS.md (the text after \"Held by the start rule: \" of each event), oldest first, each once. It is empty when the file is absent.\n  def record_refusal(self, verdict: StartVerdict, approved: bool) -> List[str]. When verdict.state is StartState.HELD and approved is true, it adds one PROGRESS.md event REFUSED_EVENT.format(reason=reason) per reason of the verdict not in recorded(), creating the file when needed, and returns the reasons written in verdict order. Otherwise, and for a verdict with no new reason, it writes nothing and returns []. A reason is distinct by its exact text.\n  def record_start(self, ticket_id: str) -> None: adds the PROGRESS.md event STARTED_EVENT, stamped now, creating the file when needed.\n\nModule hscaffold.module.ticket.start.rule.rule\nclass StartRule\n  __init__ gains queue: Optional[StartQueueLog] = None, placed just before logger (StartQueueLog(root) when None). New attribute queue: StartQueueLog.\n  def record_refusal(self, verdict: StartVerdict) -> List[str]: self.queue.record_refusal(verdict, approved), where approved is true when docs/tickets/<verdict.ticket>/PLAN.md exists and TicketPlanFile(...).approved().\n  def record_start(self, ticket_id: str) -> None: self.queue.record_start(ticket_id).\n  judge, force, paths, conflicts, shared and unforceable are unchanged. judge writes no file.\n\nModule hscaffold.module.ticket.group.run.run: the group run calls rule.record_refusal(verdict) for each HELD verdict it acts on, and rule.record_start(row.id) when it starts a ticket's build run. Its verdicts, starts and exit codes are unchanged (D47).",
    "done_when": "uv run pytest tests/module/ticket/start/rule/queue tests/module/ticket/start/rule/rule/queue tests/module/ticket/group/run/test_queue.py -n 2 collects the tests, and they fail only because StartQueueLog, record_refusal, record_start and the group run's calls are missing.",
    "interface": "Builds on StartVerdict (hscaffold.model.module.ticket.start.verdict.verdict: ticket, state: StartState, reasons: List[str]), StartState (hscaffold.model.module.ticket.start.enums: DONE, REVIEW, HELD, READY) and TicketProgressFile (hscaffold.module.ticket.progress.progress: create(), events(), add_event(text, moment=None)).\n\nNew module hscaffold.module.ticket.start.rule.queue.queue\nclass StartQueueLog\n  Attributes: REFUSED_EVENT: ClassVar[str] = \"Held by the start rule: {reason}\", STARTED_EVENT: ClassVar[str] = \"Build run started\", TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\", root: Path, logger: Logger\n  __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  def recorded(self, ticket_id: str) -> List[str]: the reasons already recorded in docs/tickets/<ticket_id>/PROGRESS.md (the text after \"Held by the start rule: \" of each event), oldest first, each once. It is empty when the file is absent.\n  def record_refusal(self, verdict: StartVerdict, approved: bool) -> List[str]. When verdict.state is StartState.HELD and approved is true, it adds one PROGRESS.md event REFUSED_EVENT.format(reason=reason) per reason of the verdict not in recorded(), creating the file when needed, and returns the reasons written in verdict order. Otherwise, and for a verdict with no new reason, it writes nothing and returns []. A reason is distinct by its exact text.\n  def record_start(self, ticket_id: str) -> None: adds the PROGRESS.md event STARTED_EVENT, stamped now, creating the file when needed.\n\nModule hscaffold.module.ticket.start.rule.rule\nclass StartRule\n  __init__ gains queue: Optional[StartQueueLog] = None, placed just before logger (StartQueueLog(root) when None). New attribute queue: StartQueueLog.\n  def record_refusal(self, verdict: StartVerdict) -> List[str]: self.queue.record_refusal(verdict, approved), where approved is true when docs/tickets/<verdict.ticket>/PLAN.md exists and TicketPlanFile(...).approved().\n  def record_start(self, ticket_id: str) -> None: self.queue.record_start(ticket_id).\n  judge, force, paths, conflicts, shared and unforceable are unchanged. judge writes no file.\n\nModule hscaffold.module.ticket.group.run.run: the group run calls rule.record_refusal(verdict) for each HELD verdict it acts on, and rule.record_start(row.id) when it starts a ticket's build run. Its verdicts, starts and exit codes are unchanged (D47).",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: the facts of a phase give the time from approval to the first build run",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/efficiency/fact/test_queue.py",
      "tests/module/rule/efficiency/collect/test_queue.py",
      "tests/model/module/rule/efficiency/ticket/test_ticket.py",
      "tests/module/ticket/progress/progress/test_stamped.py"
    ],
    "brief": "Write the tests of the new figures of a phase's facts. For each ticket, the collector gives the time from the approval of its plan to the start of its first build run, with the reasons recorded between the two, and `not known` when either time is missing. Specifications: criteria 5 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md).\n\nFiles:\n- tests/module/ticket/progress/progress/test_stamped.py, class TestStamped. Cover TicketProgressFile.stamped.\n- tests/model/module/rule/efficiency/ticket/test_ticket.py, class TestTicketFacts. Keep its six model tests and cover approval-to-start-s and held-reasons, their refusals and their defaults.\n- tests/module/rule/efficiency/fact/test_queue.py, class TestQueue. Use a sample phase in a temporary repository, following the fixtures of tests/module/rule/efficiency/fact/test_fact.py and reusing its helpers by their full path without changing them. Cover these cases:\n  - The seconds from the first \"Plan approved\" event to the first \"Build run started\" event at or after it.\n  - The reasons of the \"Held by the start rule: \" events between the two, in order, each once.\n  - None when either event is missing.\n  - The same read twice gives the same facts.\n- tests/module/rule/efficiency/collect/test_queue.py, class TestQueue. Check that each ticket's line gives the figure in seconds or `not known`, and the held reasons. Follow tests/module/rule/efficiency/collect/helpers.py, without changing it.\n\nNo mocks. Rules: AGENT.md Tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.progress.progress\nclass TicketProgressFile\n  New method def stamped(self, prefix: str) -> List[Tuple[datetime, str]]: the UTC time and the text (after the time) of each event whose text starts with prefix, oldest first. An event whose time cannot be read is skipped with a WARNING, as moments() does. It is empty when the file or the section is absent. The other methods are unchanged.\n\nModule hscaffold.model.module.rule.efficiency.ticket.ticket\nclass TicketFacts(BaseModel). The existing fields are unchanged.\n  New ClassVar APPROVAL_TO_START_S_MIN: ClassVar[int] = 0\n  New fields:\n    approval_to_start_s: Optional[int] = None. Key \"approval-to-start-s\". An int >= APPROVAL_TO_START_S_MIN, or None for not known. A bool, a non-int or a negative value raises SETicketFactsInvalidApprovalToStart.\n    held_reasons: List[str] = []. Key \"held-reasons\". A list of non-empty strings, stripped. None becomes []. Anything else raises SETicketFactsInvalidHeldReasons.\nExceptions: the TicketFacts exception package re-exports these in a sorted __all__, after the model's existing base exception and as its subclasses: SETicketFactsInvalidApprovalToStart, SETicketFactsInvalidHeldReasons.\n\nModule hscaffold.module.rule.efficiency.fact.fact\nclass PhaseFactsReader\n  New ClassVars: APPROVED_EVENT: ClassVar[str] = \"Plan approved\", STARTED_EVENT: ClassVar[str] = \"Build run started\", HELD_EVENT: ClassVar[str] = \"Held by the start rule: \"\n  def ticket(self, ticket_id: str, done: bool, records: Optional[List[CallRecord]] = None) -> TicketFacts. The signature is unchanged. It also fills these:\n    - approval_to_start_s: int seconds from the earliest APPROVED_EVENT to the earliest STARTED_EVENT at or after it, or None when either is missing.\n    - held_reasons: the text after HELD_EVENT of each held event at or after that approval and before that start (or any time after the approval when there is no start), in order, each once. It is [] without an approval.\n\nModule hscaffold.module.rule.efficiency.collect.collect\nclass EfficiencyCollection: each ticket's line of the collected facts adds \"approval to first build run {n} s\", or \"approval to first build run not known\" (NOT_KNOWN) when the figure is None, and \"held by: {reasons joined with '; '}\" when held_reasons is not empty. The other lines are unchanged.",
    "done_when": "uv run pytest tests/module/ticket/progress/progress/test_stamped.py tests/model/module/rule/efficiency/ticket/test_ticket.py tests/module/rule/efficiency/fact/test_queue.py tests/module/rule/efficiency/collect/test_queue.py -n 2 collects the tests, and they fail only because stamped, the new TicketFacts fields and their collection are missing.",
    "interface": "Module hscaffold.module.ticket.progress.progress\nclass TicketProgressFile\n  New method def stamped(self, prefix: str) -> List[Tuple[datetime, str]]: the UTC time and the text (after the time) of each event whose text starts with prefix, oldest first. An event whose time cannot be read is skipped with a WARNING, as moments() does. It is empty when the file or the section is absent. The other methods are unchanged.\n\nModule hscaffold.model.module.rule.efficiency.ticket.ticket\nclass TicketFacts(BaseModel). The existing fields are unchanged.\n  New ClassVar APPROVAL_TO_START_S_MIN: ClassVar[int] = 0\n  New fields:\n    approval_to_start_s: Optional[int] = None. Key \"approval-to-start-s\". An int >= APPROVAL_TO_START_S_MIN, or None for not known. A bool, a non-int or a negative value raises SETicketFactsInvalidApprovalToStart.\n    held_reasons: List[str] = []. Key \"held-reasons\". A list of non-empty strings, stripped. None becomes []. Anything else raises SETicketFactsInvalidHeldReasons.\nExceptions: the TicketFacts exception package re-exports these in a sorted __all__, after the model's existing base exception and as its subclasses: SETicketFactsInvalidApprovalToStart, SETicketFactsInvalidHeldReasons.\n\nModule hscaffold.module.rule.efficiency.fact.fact\nclass PhaseFactsReader\n  New ClassVars: APPROVED_EVENT: ClassVar[str] = \"Plan approved\", STARTED_EVENT: ClassVar[str] = \"Build run started\", HELD_EVENT: ClassVar[str] = \"Held by the start rule: \"\n  def ticket(self, ticket_id: str, done: bool, records: Optional[List[CallRecord]] = None) -> TicketFacts. The signature is unchanged. It also fills these:\n    - approval_to_start_s: int seconds from the earliest APPROVED_EVENT to the earliest STARTED_EVENT at or after it, or None when either is missing.\n    - held_reasons: the text after HELD_EVENT of each held event at or after that approval and before that start (or any time after the approval when there is no start), in order, each once. It is [] without an approval.\n\nModule hscaffold.module.rule.efficiency.collect.collect\nclass EfficiencyCollection: each ticket's line of the collected facts adds \"approval to first build run {n} s\", or \"approval to first build run not known\" (NOT_KNOWN) when the figure is None, and \"held by: {reasons joined with '; '}\" when held_reasons is not empty. The other lines are unchanged.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K08",
    "title": "DoneVerdict holds each check's times",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/done/verdict/verdict.py",
      "src/hscaffold/model/module/ticket/done/verdict/exception/done_verdict_exceptions.py",
      "src/hscaffold/model/module/ticket/done/verdict/exception/__init__.py"
    ],
    "brief": "Add started, ended, duration_s and slot_wait_s to DoneVerdict, with their validators and exceptions, exactly as the interface below says. Each check of the verdict file then holds its start, its end, its duration and its wait for a heavy-work slot. Specifications: criterion 1 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). A verdict file written before this ticket must still load.\n\nRules: AGENT.md Pydantic models (Field(description=...), mode=\"before\" validators named validate_<field>, bool refused, None becoming the default), Exceptions (grouped file, base first then sorted, sorted __all__), Messages (\"Invalid <field>: {value!r}.\" then \"Must be ...\"), D37 (no logging in model/). The tests of K01 are in tests/model/module/ticket/done/verdict/test_verdict.py.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.ticket.done.verdict.verdict\nclass DoneVerdict(BaseModel)\n  The existing fields are unchanged: name, status, exit_code, evidence, reason, failures (keys in kebab-case; frozen; extra forbidden).\n  New ClassVars: DURATION_S_MIN: ClassVar[float] = 0.0, SLOT_WAIT_S_MIN: ClassVar[float] = 0.0\n  New fields:\n    started: Optional[datetime] = None. Key \"started\". A timezone-aware datetime or ISO 8601 string, converted to UTC. A naive time or a non-time raises SEDoneVerdictInvalidStarted.\n    ended: Optional[datetime] = None. Key \"ended\". Same rule, raises SEDoneVerdictInvalidEnded.\n    duration_s: Optional[float] = None. Key \"duration-s\". An int or float >= DURATION_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEDoneVerdictInvalidDuration.\n    slot_wait_s: float = 0.0. Key \"slot-wait-s\". None becomes 0.0. An int or float >= SLOT_WAIT_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEDoneVerdictInvalidSlotWait.\n  Validators: validate_started, validate_ended, validate_duration_s, validate_slot_wait_s, all mode=\"before\". The model validator validate_status_and_reason also raises SEDoneVerdictEndedBeforeStarted when started and ended are both set and ended < started.\nExceptions: hscaffold.model.module.ticket.done.verdict.exception re-exports these in a sorted __all__. They are defined in done_verdict_exceptions.py as subclasses of SEInvalidDoneVerdictException, sorted by name after the base: SEDoneVerdictEndedBeforeStarted, SEDoneVerdictInvalidDuration, SEDoneVerdictInvalidEnded, SEDoneVerdictInvalidSlotWait, SEDoneVerdictInvalidStarted.\nA verdict dictionary without the four keys validates as today, with started=None, ended=None, duration_s=None and slot_wait_s=0.0.",
    "done_when": "uv run pytest tests/model/module/ticket/done tests/convention -n 2 passes, and uv run ruff check src/hscaffold/model/module/ticket/done prints nothing.",
    "interface": "Module hscaffold.model.module.ticket.done.verdict.verdict\nclass DoneVerdict(BaseModel)\n  The existing fields are unchanged: name, status, exit_code, evidence, reason, failures (keys in kebab-case; frozen; extra forbidden).\n  New ClassVars: DURATION_S_MIN: ClassVar[float] = 0.0, SLOT_WAIT_S_MIN: ClassVar[float] = 0.0\n  New fields:\n    started: Optional[datetime] = None. Key \"started\". A timezone-aware datetime or ISO 8601 string, converted to UTC. A naive time or a non-time raises SEDoneVerdictInvalidStarted.\n    ended: Optional[datetime] = None. Key \"ended\". Same rule, raises SEDoneVerdictInvalidEnded.\n    duration_s: Optional[float] = None. Key \"duration-s\". An int or float >= DURATION_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEDoneVerdictInvalidDuration.\n    slot_wait_s: float = 0.0. Key \"slot-wait-s\". None becomes 0.0. An int or float >= SLOT_WAIT_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEDoneVerdictInvalidSlotWait.\n  Validators: validate_started, validate_ended, validate_duration_s, validate_slot_wait_s, all mode=\"before\". The model validator validate_status_and_reason also raises SEDoneVerdictEndedBeforeStarted when started and ended are both set and ended < started.\nExceptions: hscaffold.model.module.ticket.done.verdict.exception re-exports these in a sorted __all__. They are defined in done_verdict_exceptions.py as subclasses of SEInvalidDoneVerdictException, sorted by name after the base: SEDoneVerdictEndedBeforeStarted, SEDoneVerdictInvalidDuration, SEDoneVerdictInvalidEnded, SEDoneVerdictInvalidSlotWait, SEDoneVerdictInvalidStarted.\nA verdict dictionary without the four keys validates as today, with started=None, ended=None, duration_s=None and slot_wait_s=0.0.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Journal events name a task and the time it waited",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/run/journal/event/enums.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/event/event.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/event/exception/journal_event_exceptions.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/event/exception/__init__.py",
      "src/hscaffold/engine/orchestrator/run/journal/journal.py"
    ],
    "brief": "Add the event kinds slot-give-up and throttle-wait, and the fields task and waited-s of JournalEvent with their exceptions. Extend JournalRecorder.record_event (and its private _build_event) with the keyword arguments task and waited_s, as the interface below says. Specifications: criteria 2, 3 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nAn existing state.json must load, and an event without the new fields must serialise byte for byte as today. The new arguments are optional, so no caller changes. Never log an event's reason. Rules: AGENT.md Pydantic models, Data and enums (kebab-case values, sorted, @unique, Attributes listed), Exceptions, Messages, D37. The tests of K03 are in tests/model/engine/orchestrator/run/journal/event/ and tests/engine/orchestrator/run/journal/journal/test_wait.py.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.run.journal.event.enums\nclass JournalEventKind(StrEnum), @unique, members sorted by name: END = \"end\", LAUNCH = \"launch\", SLOT_GIVE_UP = \"slot-give-up\", START = \"start\", STOP = \"stop\", THROTTLE_WAIT = \"throttle-wait\".\n\nModule hscaffold.model.engine.orchestrator.run.journal.event.event\nclass JournalEvent(BaseModel). The existing fields time, kind, by, reason and pid are unchanged (keys kebab-case, frozen, extra forbidden, validate_by_name=False).\n  New ClassVar WAITED_S_MIN: ClassVar[float] = 0.0\n  New fields:\n    task: Optional[str] = None. Key \"task\". A non-empty string, stripped, or None. Anything else raises SEJournalEventInvalidTask.\n    waited_s: Optional[float] = None. Key \"waited-s\". An int or float >= WAITED_S_MIN, returned as float, or None. A bool, a non-number or a value below the minimum raises SEJournalEventInvalidWaited.\n  Validators validate_task and validate_waited_s, mode=\"before\".\nExceptions: hscaffold.model.engine.orchestrator.run.journal.event.exception re-exports these in a sorted __all__. They are defined in journal_event_exceptions.py as subclasses of SEInvalidJournalEventException: SEJournalEventInvalidTask, SEJournalEventInvalidWaited.\n\nModule hscaffold.engine.orchestrator.run.journal.journal\nclass JournalRecorder\n  def record_event(self, kind: JournalEventKind, by: str = \"engine\", reason: Optional[str] = None, pid: Optional[int] = None, task: Optional[str] = None, waited_s: Optional[float] = None) -> RunJournal. It records one event stamped by the clock, with task and waited_s when given. It raises as today: SEJournalMissing, SEJournalTransitionRefused, SEJournalUnreadable, SEJournalUnwritable.\n  Events are kept through every transition and adopt_plan. An event without task or waited_s is written as today, since exclude_none applies.",
    "done_when": "uv run pytest tests/model/engine/orchestrator/run/journal tests/engine/orchestrator/run/journal -n 2 and uv run pytest tests/convention -n 2 pass.",
    "interface": "Module hscaffold.model.engine.orchestrator.run.journal.event.enums\nclass JournalEventKind(StrEnum), @unique, members sorted by name: END = \"end\", LAUNCH = \"launch\", SLOT_GIVE_UP = \"slot-give-up\", START = \"start\", STOP = \"stop\", THROTTLE_WAIT = \"throttle-wait\".\n\nModule hscaffold.model.engine.orchestrator.run.journal.event.event\nclass JournalEvent(BaseModel). The existing fields time, kind, by, reason and pid are unchanged (keys kebab-case, frozen, extra forbidden, validate_by_name=False).\n  New ClassVar WAITED_S_MIN: ClassVar[float] = 0.0\n  New fields:\n    task: Optional[str] = None. Key \"task\". A non-empty string, stripped, or None. Anything else raises SEJournalEventInvalidTask.\n    waited_s: Optional[float] = None. Key \"waited-s\". An int or float >= WAITED_S_MIN, returned as float, or None. A bool, a non-number or a value below the minimum raises SEJournalEventInvalidWaited.\n  Validators validate_task and validate_waited_s, mode=\"before\".\nExceptions: hscaffold.model.engine.orchestrator.run.journal.event.exception re-exports these in a sorted __all__. They are defined in journal_event_exceptions.py as subclasses of SEInvalidJournalEventException: SEJournalEventInvalidTask, SEJournalEventInvalidWaited.\n\nModule hscaffold.engine.orchestrator.run.journal.journal\nclass JournalRecorder\n  def record_event(self, kind: JournalEventKind, by: str = \"engine\", reason: Optional[str] = None, pid: Optional[int] = None, task: Optional[str] = None, waited_s: Optional[float] = None) -> RunJournal. It records one event stamped by the clock, with task and waited_s when given. It raises as today: SEJournalMissing, SEJournalTransitionRefused, SEJournalUnreadable, SEJournalUnwritable.\n  Events are kept through every transition and adopt_plan. An event without task or waited_s is written as today, since exclude_none applies.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K11",
    "title": "ThrottleSlot holds the time its agent waited and why",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/limit/throttle/slot/slot.py",
      "src/hscaffold/model/engine/orchestrator/limit/throttle/slot/exception/throttle_slot_exceptions.py",
      "src/hscaffold/model/engine/orchestrator/limit/throttle/slot/exception/__init__.py"
    ],
    "brief": "Add waited_s and wait_reason to the ThrottleSlot model, with their validators and exceptions, exactly as the ThrottleSlot part of the interface below says. The MachineThrottle part is for task K12: leave it alone. Specifications: criterion 3 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nSlot files that the throttle ledger wrote before this ticket must still load. Rules: AGENT.md Pydantic models, Exceptions, Messages, D37 (model/ imports only hscaffold.model and hscaffold.core.exception, and never logs). The tests of K04 are in tests/model/engine/orchestrator/limit/throttle/slot/test_slot.py.\n\nInterface (the tests and the code meet on it): Builds on JournalEventKind.THROTTLE_WAIT = \"throttle-wait\" and JournalEvent.task / JournalEvent.waited_s (key \"waited-s\") of hscaffold.model.engine.orchestrator.run.journal.event, and on JournalRecorder.record_event(kind, by=\"engine\", reason=None, pid=None, task=None, waited_s=None) -> RunJournal of hscaffold.engine.orchestrator.run.journal.journal, which raises SEJournalError subclasses (hscaffold.engine.orchestrator.run.journal.exception).\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.slot.slot\nclass ThrottleSlot(BaseModel). The existing fields are unchanged.\n  New ClassVar WAITED_S_MIN: ClassVar[float] = 0.0\n  New fields:\n    waited_s: float = 0.0. Key \"waited-s\". None becomes 0.0. An int or float >= WAITED_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEThrottleSlotInvalidWaited.\n    wait_reason: Optional[ThrottleWaitReason] = None. Key \"wait-reason\". A ThrottleWaitReason member or its value (hscaffold.model.engine.orchestrator.limit.throttle.wait.enums), or None. Anything else raises SEThrottleSlotInvalidWaitReason.\nExceptions: hscaffold.model.engine.orchestrator.limit.throttle.slot.exception re-exports these in a sorted __all__. They are defined in throttle_slot_exceptions.py after the file's existing base exception, as its subclasses: SEThrottleSlotInvalidWaitReason, SEThrottleSlotInvalidWaited.\n\nModule hscaffold.engine.orchestrator.limit.throttle.throttle\nclass MachineThrottle\n  __init__(self, config: Optional[OrchestratorThrottleConfig], repository: str, run: Optional[str] = None, credit: Optional[CreditCheck] = None, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, recorder: Optional[JournalRecorder] = None, logger: Optional[Logger] = None) -> None\n  New attribute recorder: Optional[JournalRecorder]\n  async def take(self, task: str, provider: Optional[str] = None) -> ThrottleSlot. Its decisions are unchanged.\n    - When at least one try returned a ThrottleWait, the slot returned (granted or forced) carries waited_s = monotonic seconds since the first try and wait_reason = the reason of the last wait.\n    - Then, when recorder is not None, it calls recorder.record_event(JournalEventKind.THROTTLE_WAIT, reason=<wait_reason.value>, task=task, waited_s=<waited_s>).\n    - A slot granted at the first try has waited_s 0.0 and wait_reason None, and nothing is recorded.\n    - A SEJournalError from the recorder is logged at WARNING and never raised, and the slot is unchanged.\n  try_take, give_back, give_back_run, settings, state and waiting are unchanged.\n\nModule hscaffold.engine.orchestrator.run.agent.call.call: when no throttle is given, AgentCall's default throttle is MachineThrottle(section.throttle if section else None, str(project.resolve()), run=ticket, credit=self.credit, recorder=JournalRecorder(project / \".git\", ticket) if ticket else None).",
    "done_when": "uv run pytest tests/model/engine/orchestrator/limit/throttle -n 2 and uv run pytest tests/convention -n 2 pass.",
    "interface": "Builds on JournalEventKind.THROTTLE_WAIT = \"throttle-wait\" and JournalEvent.task / JournalEvent.waited_s (key \"waited-s\") of hscaffold.model.engine.orchestrator.run.journal.event, and on JournalRecorder.record_event(kind, by=\"engine\", reason=None, pid=None, task=None, waited_s=None) -> RunJournal of hscaffold.engine.orchestrator.run.journal.journal, which raises SEJournalError subclasses (hscaffold.engine.orchestrator.run.journal.exception).\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.slot.slot\nclass ThrottleSlot(BaseModel). The existing fields are unchanged.\n  New ClassVar WAITED_S_MIN: ClassVar[float] = 0.0\n  New fields:\n    waited_s: float = 0.0. Key \"waited-s\". None becomes 0.0. An int or float >= WAITED_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEThrottleSlotInvalidWaited.\n    wait_reason: Optional[ThrottleWaitReason] = None. Key \"wait-reason\". A ThrottleWaitReason member or its value (hscaffold.model.engine.orchestrator.limit.throttle.wait.enums), or None. Anything else raises SEThrottleSlotInvalidWaitReason.\nExceptions: hscaffold.model.engine.orchestrator.limit.throttle.slot.exception re-exports these in a sorted __all__. They are defined in throttle_slot_exceptions.py after the file's existing base exception, as its subclasses: SEThrottleSlotInvalidWaitReason, SEThrottleSlotInvalidWaited.\n\nModule hscaffold.engine.orchestrator.limit.throttle.throttle\nclass MachineThrottle\n  __init__(self, config: Optional[OrchestratorThrottleConfig], repository: str, run: Optional[str] = None, credit: Optional[CreditCheck] = None, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, recorder: Optional[JournalRecorder] = None, logger: Optional[Logger] = None) -> None\n  New attribute recorder: Optional[JournalRecorder]\n  async def take(self, task: str, provider: Optional[str] = None) -> ThrottleSlot. Its decisions are unchanged.\n    - When at least one try returned a ThrottleWait, the slot returned (granted or forced) carries waited_s = monotonic seconds since the first try and wait_reason = the reason of the last wait.\n    - Then, when recorder is not None, it calls recorder.record_event(JournalEventKind.THROTTLE_WAIT, reason=<wait_reason.value>, task=task, waited_s=<waited_s>).\n    - A slot granted at the first try has waited_s 0.0 and wait_reason None, and nothing is recorded.\n    - A SEJournalError from the recorder is logged at WARNING and never raised, and the slot is unchanged.\n  try_take, give_back, give_back_run, settings, state and waiting are unchanged.\n\nModule hscaffold.engine.orchestrator.run.agent.call.call: when no throttle is given, AgentCall's default throttle is MachineThrottle(section.throttle if section else None, str(project.resolve()), run=ticket, credit=self.credit, recorder=JournalRecorder(project / \".git\", ticket) if ticket else None).",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K14",
    "title": "The start rule records its refusals and the first build run's start",
    "agent": "implementer",
    "depends_on": [
      "K06"
    ],
    "files": [
      "src/hscaffold/module/ticket/start/rule/queue/__init__.py",
      "src/hscaffold/module/ticket/start/rule/queue/queue.py",
      "src/hscaffold/module/ticket/start/rule/rule.py",
      "src/hscaffold/module/ticket/group/run/run.py"
    ],
    "brief": "Create StartQueueLog, which writes to a ticket's PROGRESS.md one event per distinct reason the start rule holds an approved ticket, and the start of its build run. Expose it through StartRule.record_refusal and StartRule.record_start, and call them from the group run, as the interface below says. Specifications: criteria 4 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\njudge() must write nothing, because the board's views call it too. **The same refusal again must change no byte of PROGRESS.md.** The group run's verdicts, starts and exit codes are unchanged. Write no event text to the logs, only counts. Rules: AGENT.md One class per file, File names, Logging, Docstrings (list the ClassVars). The tests of K06 are in tests/module/ticket/start/rule/queue/, tests/module/ticket/start/rule/rule/queue/ and tests/module/ticket/group/run/test_queue.py. The existing tests of tests/module/ticket/start and tests/module/ticket/group must still pass.\n\nInterface (the tests and the code meet on it): Builds on StartVerdict (hscaffold.model.module.ticket.start.verdict.verdict: ticket, state: StartState, reasons: List[str]), StartState (hscaffold.model.module.ticket.start.enums: DONE, REVIEW, HELD, READY) and TicketProgressFile (hscaffold.module.ticket.progress.progress: create(), events(), add_event(text, moment=None)).\n\nNew module hscaffold.module.ticket.start.rule.queue.queue\nclass StartQueueLog\n  Attributes: REFUSED_EVENT: ClassVar[str] = \"Held by the start rule: {reason}\", STARTED_EVENT: ClassVar[str] = \"Build run started\", TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\", root: Path, logger: Logger\n  __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  def recorded(self, ticket_id: str) -> List[str]: the reasons already recorded in docs/tickets/<ticket_id>/PROGRESS.md (the text after \"Held by the start rule: \" of each event), oldest first, each once. It is empty when the file is absent.\n  def record_refusal(self, verdict: StartVerdict, approved: bool) -> List[str]. When verdict.state is StartState.HELD and approved is true, it adds one PROGRESS.md event REFUSED_EVENT.format(reason=reason) per reason of the verdict not in recorded(), creating the file when needed, and returns the reasons written in verdict order. Otherwise, and for a verdict with no new reason, it writes nothing and returns []. A reason is distinct by its exact text.\n  def record_start(self, ticket_id: str) -> None: adds the PROGRESS.md event STARTED_EVENT, stamped now, creating the file when needed.\n\nModule hscaffold.module.ticket.start.rule.rule\nclass StartRule\n  __init__ gains queue: Optional[StartQueueLog] = None, placed just before logger (StartQueueLog(root) when None). New attribute queue: StartQueueLog.\n  def record_refusal(self, verdict: StartVerdict) -> List[str]: self.queue.record_refusal(verdict, approved), where approved is true when docs/tickets/<verdict.ticket>/PLAN.md exists and TicketPlanFile(...).approved().\n  def record_start(self, ticket_id: str) -> None: self.queue.record_start(ticket_id).\n  judge, force, paths, conflicts, shared and unforceable are unchanged. judge writes no file.\n\nModule hscaffold.module.ticket.group.run.run: the group run calls rule.record_refusal(verdict) for each HELD verdict it acts on, and rule.record_start(row.id) when it starts a ticket's build run. Its verdicts, starts and exit codes are unchanged (D47).",
    "done_when": "uv run pytest tests/module/ticket/start tests/module/ticket/group -n 2 and uv run pytest tests/convention -n 2 pass.",
    "interface": "Builds on StartVerdict (hscaffold.model.module.ticket.start.verdict.verdict: ticket, state: StartState, reasons: List[str]), StartState (hscaffold.model.module.ticket.start.enums: DONE, REVIEW, HELD, READY) and TicketProgressFile (hscaffold.module.ticket.progress.progress: create(), events(), add_event(text, moment=None)).\n\nNew module hscaffold.module.ticket.start.rule.queue.queue\nclass StartQueueLog\n  Attributes: REFUSED_EVENT: ClassVar[str] = \"Held by the start rule: {reason}\", STARTED_EVENT: ClassVar[str] = \"Build run started\", TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\", root: Path, logger: Logger\n  __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  def recorded(self, ticket_id: str) -> List[str]: the reasons already recorded in docs/tickets/<ticket_id>/PROGRESS.md (the text after \"Held by the start rule: \" of each event), oldest first, each once. It is empty when the file is absent.\n  def record_refusal(self, verdict: StartVerdict, approved: bool) -> List[str]. When verdict.state is StartState.HELD and approved is true, it adds one PROGRESS.md event REFUSED_EVENT.format(reason=reason) per reason of the verdict not in recorded(), creating the file when needed, and returns the reasons written in verdict order. Otherwise, and for a verdict with no new reason, it writes nothing and returns []. A reason is distinct by its exact text.\n  def record_start(self, ticket_id: str) -> None: adds the PROGRESS.md event STARTED_EVENT, stamped now, creating the file when needed.\n\nModule hscaffold.module.ticket.start.rule.rule\nclass StartRule\n  __init__ gains queue: Optional[StartQueueLog] = None, placed just before logger (StartQueueLog(root) when None). New attribute queue: StartQueueLog.\n  def record_refusal(self, verdict: StartVerdict) -> List[str]: self.queue.record_refusal(verdict, approved), where approved is true when docs/tickets/<verdict.ticket>/PLAN.md exists and TicketPlanFile(...).approved().\n  def record_start(self, ticket_id: str) -> None: self.queue.record_start(ticket_id).\n  judge, force, paths, conflicts, shared and unforceable are unchanged. judge writes no file.\n\nModule hscaffold.module.ticket.group.run.run: the group run calls rule.record_refusal(verdict) for each HELD verdict it acts on, and rule.record_start(row.id) when it starts a ticket's build run. Its verdicts, starts and exit codes are unchanged (D47).",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K15",
    "title": "TicketFacts holds the time from approval to the first build run",
    "agent": "implementer",
    "depends_on": [
      "K07"
    ],
    "files": [
      "src/hscaffold/model/module/rule/efficiency/ticket/ticket.py",
      "src/hscaffold/model/module/rule/efficiency/ticket/exception/__init__.py",
      "src/hscaffold/model/module/rule/efficiency/ticket/exception/ticket_facts_exceptions.py"
    ],
    "brief": "Add approval_to_start_s and held_reasons to the TicketFacts model, with their validators and exceptions, exactly as the TicketFacts part of the interface below says. The other parts are for tasks K16 and K07: leave them alone. If the model's exception package already exists under another file name, put the two exceptions in its existing grouped file instead, after its base exception, and report the file you changed. Specifications: criterion 5 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nFacts written before this ticket must still load. Rules: AGENT.md Pydantic models, Exceptions, Messages, D37, D66 (no dictionary field). The tests of K07 are in tests/model/module/rule/efficiency/ticket/test_ticket.py.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.progress.progress\nclass TicketProgressFile\n  New method def stamped(self, prefix: str) -> List[Tuple[datetime, str]]: the UTC time and the text (after the time) of each event whose text starts with prefix, oldest first. An event whose time cannot be read is skipped with a WARNING, as moments() does. It is empty when the file or the section is absent. The other methods are unchanged.\n\nModule hscaffold.model.module.rule.efficiency.ticket.ticket\nclass TicketFacts(BaseModel). The existing fields are unchanged.\n  New ClassVar APPROVAL_TO_START_S_MIN: ClassVar[int] = 0\n  New fields:\n    approval_to_start_s: Optional[int] = None. Key \"approval-to-start-s\". An int >= APPROVAL_TO_START_S_MIN, or None for not known. A bool, a non-int or a negative value raises SETicketFactsInvalidApprovalToStart.\n    held_reasons: List[str] = []. Key \"held-reasons\". A list of non-empty strings, stripped. None becomes []. Anything else raises SETicketFactsInvalidHeldReasons.\nExceptions: the TicketFacts exception package re-exports these in a sorted __all__, after the model's existing base exception and as its subclasses: SETicketFactsInvalidApprovalToStart, SETicketFactsInvalidHeldReasons.\n\nModule hscaffold.module.rule.efficiency.fact.fact\nclass PhaseFactsReader\n  New ClassVars: APPROVED_EVENT: ClassVar[str] = \"Plan approved\", STARTED_EVENT: ClassVar[str] = \"Build run started\", HELD_EVENT: ClassVar[str] = \"Held by the start rule: \"\n  def ticket(self, ticket_id: str, done: bool, records: Optional[List[CallRecord]] = None) -> TicketFacts. The signature is unchanged. It also fills these:\n    - approval_to_start_s: int seconds from the earliest APPROVED_EVENT to the earliest STARTED_EVENT at or after it, or None when either is missing.\n    - held_reasons: the text after HELD_EVENT of each held event at or after that approval and before that start (or any time after the approval when there is no start), in order, each once. It is [] without an approval.\n\nModule hscaffold.module.rule.efficiency.collect.collect\nclass EfficiencyCollection: each ticket's line of the collected facts adds \"approval to first build run {n} s\", or \"approval to first build run not known\" (NOT_KNOWN) when the figure is None, and \"held by: {reasons joined with '; '}\" when held_reasons is not empty. The other lines are unchanged.",
    "done_when": "uv run pytest tests/model/module/rule/efficiency -n 2 and uv run pytest tests/convention -n 2 pass.",
    "interface": "Module hscaffold.module.ticket.progress.progress\nclass TicketProgressFile\n  New method def stamped(self, prefix: str) -> List[Tuple[datetime, str]]: the UTC time and the text (after the time) of each event whose text starts with prefix, oldest first. An event whose time cannot be read is skipped with a WARNING, as moments() does. It is empty when the file or the section is absent. The other methods are unchanged.\n\nModule hscaffold.model.module.rule.efficiency.ticket.ticket\nclass TicketFacts(BaseModel). The existing fields are unchanged.\n  New ClassVar APPROVAL_TO_START_S_MIN: ClassVar[int] = 0\n  New fields:\n    approval_to_start_s: Optional[int] = None. Key \"approval-to-start-s\". An int >= APPROVAL_TO_START_S_MIN, or None for not known. A bool, a non-int or a negative value raises SETicketFactsInvalidApprovalToStart.\n    held_reasons: List[str] = []. Key \"held-reasons\". A list of non-empty strings, stripped. None becomes []. Anything else raises SETicketFactsInvalidHeldReasons.\nExceptions: the TicketFacts exception package re-exports these in a sorted __all__, after the model's existing base exception and as its subclasses: SETicketFactsInvalidApprovalToStart, SETicketFactsInvalidHeldReasons.\n\nModule hscaffold.module.rule.efficiency.fact.fact\nclass PhaseFactsReader\n  New ClassVars: APPROVED_EVENT: ClassVar[str] = \"Plan approved\", STARTED_EVENT: ClassVar[str] = \"Build run started\", HELD_EVENT: ClassVar[str] = \"Held by the start rule: \"\n  def ticket(self, ticket_id: str, done: bool, records: Optional[List[CallRecord]] = None) -> TicketFacts. The signature is unchanged. It also fills these:\n    - approval_to_start_s: int seconds from the earliest APPROVED_EVENT to the earliest STARTED_EVENT at or after it, or None when either is missing.\n    - held_reasons: the text after HELD_EVENT of each held event at or after that approval and before that start (or any time after the approval when there is no start), in order, each once. It is [] without an approval.\n\nModule hscaffold.module.rule.efficiency.collect.collect\nclass EfficiencyCollection: each ticket's line of the collected facts adds \"approval to first build run {n} s\", or \"approval to first build run not known\" (NOT_KNOWN) when the figure is None, and \"held by: {reasons joined with '; '}\" when held_reasons is not empty. The other lines are unchanged.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K09",
    "title": "The done gate times each check and measures its slot wait",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/ticket/done/check/slot/slot.py",
      "src/hscaffold/module/ticket/done/check/gate/gate.py"
    ],
    "brief": "Make HeavySlot measure how long each take() and take_within() waited (waited_s). Make DoneGate stamp every verdict with started, ended, duration_s and slot_wait_s from an injectable UTC clock, as the interface below says. Specifications: criteria 1 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), UC-F5-05 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nStatuses, exit codes, evidence, failures, step order and the raised exceptions must not change. DoneGateFactory keeps building the gate without a clock, so the default clock applies: do not change the factory. Measure waits with time.monotonic, and stamp times with the clock. Rules: AGENT.md Lifecycle (AsyncRunnable, no new runnable outside a factory), Logging (DEBUG for the wait measured, no output logged), Typing, Docstrings (list the new attributes). The tests of K02 are in tests/module/ticket/done/check/slot/test_wait.py and tests/module/ticket/done/check/gate/test_time.py.\n\nInterface (the tests and the code meet on it): Builds on DoneVerdict of hscaffold.model.module.ticket.done.verdict.verdict, whose new fields are started: Optional[datetime], ended: Optional[datetime], duration_s: Optional[float] and slot_wait_s: float = 0.0.\n\nModule hscaffold.module.ticket.done.check.slot.slot\nclass HeavySlot (the constructor is unchanged: folder: Path, slots: int = 2, poll_interval_s: float = 2.0, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None)\n  New attribute waited_s: float. It is 0.0 after __init__. Each call of take() and take_within(wait_s) sets it to the monotonic seconds that call spent waiting before it held a slot. It is 0.0 when try_take() succeeds at once or when parent_held is true. take_within also sets it when it gives up, to the seconds it waited. try_take, release, apply and held are unchanged.\n\nModule hscaffold.module.ticket.done.check.gate.gate\nclass DoneGate(AsyncRunnable)\n  __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None. The clock gives timezone-aware UTC times and defaults to datetime.now(UTC).\n  New attributes: clock: Callable[[], datetime]. slot_wait_s: float, which is 0.0 until initialize() and then slot.waited_s after it took the heavy slot (0.0 when no step is heavy).\n  async run() -> None: every verdict appended to self.verdicts carries:\n    - started = clock() just before the command runs (after any lock) and ended = clock() after it ends or times out, with duration_s = (ended - started).total_seconds().\n    - slot_wait_s: the first step run with step.heavy true gets self.slot_wait_s. An end-to-end step adds the monotonic seconds spent in lock.take(self.slot). Every other step gets 0.0.\n    - A not-applicable step gets started = ended = clock(), duration_s = 0.0 and slot_wait_s = 0.0.\n  Names, statuses, exit codes, evidence, reasons, failures, step order and the raised SETicketToolMissing are unchanged (D47).",
    "done_when": "uv run pytest tests/module/ticket/done tests/module/rule/hook/check -n 2 and uv run pytest tests/convention -n 2 pass.",
    "interface": "Builds on DoneVerdict of hscaffold.model.module.ticket.done.verdict.verdict, whose new fields are started: Optional[datetime], ended: Optional[datetime], duration_s: Optional[float] and slot_wait_s: float = 0.0.\n\nModule hscaffold.module.ticket.done.check.slot.slot\nclass HeavySlot (the constructor is unchanged: folder: Path, slots: int = 2, poll_interval_s: float = 2.0, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None)\n  New attribute waited_s: float. It is 0.0 after __init__. Each call of take() and take_within(wait_s) sets it to the monotonic seconds that call spent waiting before it held a slot. It is 0.0 when try_take() succeeds at once or when parent_held is true. take_within also sets it when it gives up, to the seconds it waited. try_take, release, apply and held are unchanged.\n\nModule hscaffold.module.ticket.done.check.gate.gate\nclass DoneGate(AsyncRunnable)\n  __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, lock: Optional[EndToEndLock] = None, scratch: Optional[ScratchFolder] = None, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None. The clock gives timezone-aware UTC times and defaults to datetime.now(UTC).\n  New attributes: clock: Callable[[], datetime]. slot_wait_s: float, which is 0.0 until initialize() and then slot.waited_s after it took the heavy slot (0.0 when no step is heavy).\n  async run() -> None: every verdict appended to self.verdicts carries:\n    - started = clock() just before the command runs (after any lock) and ended = clock() after it ends or times out, with duration_s = (ended - started).total_seconds().\n    - slot_wait_s: the first step run with step.heavy true gets self.slot_wait_s. An end-to-end step adds the monotonic seconds spent in lock.take(self.slot). Every other step gets 0.0.\n    - A not-applicable step gets started = ended = clock(), duration_s = 0.0 and slot_wait_s = 0.0.\n  Names, statuses, exit codes, evidence, reasons, failures, step order and the raised SETicketToolMissing are unchanged (D47).",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K12",
    "title": "The throttle writes each agent's wait to the run's journal",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/limit/throttle/throttle.py",
      "src/hscaffold/engine/orchestrator/run/agent/call/call.py"
    ],
    "brief": "Give MachineThrottle an optional JournalRecorder. Make take() stamp the returned slot with its wait and record one throttle-wait event in the run's journal after a wait. In call.py, wire AgentCall's default throttle to the run's journal in the project's .git folder, where E-F5-03 keeps state.json. All of this is as the interface below says. Specifications: criteria 3 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nThe throttle's decisions, the forced starts and their warnings must not change. **A journal that is missing or cannot be written must never block an agent.** Catch SEJournalError and log it at WARNING. A call made outside a run, with no journal begun, writes nothing. The recorder argument is optional, so the other constructors of MachineThrottle (run/agent/factory/factory.py, the README's example) stay as they are. Rules: AGENT.md Layers (engine imports engine, extension, core, model only), Logging (lazy, no reason text logged), the async-sleep and process-runnable convention rules. The tests of K04 are in tests/engine/orchestrator/limit/throttle/throttle/test_wait.py. The existing tests of tests/engine/orchestrator/limit/throttle and tests/engine/orchestrator/run/agent/call must still pass.\n\nInterface (the tests and the code meet on it): Builds on JournalEventKind.THROTTLE_WAIT = \"throttle-wait\" and JournalEvent.task / JournalEvent.waited_s (key \"waited-s\") of hscaffold.model.engine.orchestrator.run.journal.event, and on JournalRecorder.record_event(kind, by=\"engine\", reason=None, pid=None, task=None, waited_s=None) -> RunJournal of hscaffold.engine.orchestrator.run.journal.journal, which raises SEJournalError subclasses (hscaffold.engine.orchestrator.run.journal.exception).\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.slot.slot\nclass ThrottleSlot(BaseModel). The existing fields are unchanged.\n  New ClassVar WAITED_S_MIN: ClassVar[float] = 0.0\n  New fields:\n    waited_s: float = 0.0. Key \"waited-s\". None becomes 0.0. An int or float >= WAITED_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEThrottleSlotInvalidWaited.\n    wait_reason: Optional[ThrottleWaitReason] = None. Key \"wait-reason\". A ThrottleWaitReason member or its value (hscaffold.model.engine.orchestrator.limit.throttle.wait.enums), or None. Anything else raises SEThrottleSlotInvalidWaitReason.\nExceptions: hscaffold.model.engine.orchestrator.limit.throttle.slot.exception re-exports these in a sorted __all__. They are defined in throttle_slot_exceptions.py after the file's existing base exception, as its subclasses: SEThrottleSlotInvalidWaitReason, SEThrottleSlotInvalidWaited.\n\nModule hscaffold.engine.orchestrator.limit.throttle.throttle\nclass MachineThrottle\n  __init__(self, config: Optional[OrchestratorThrottleConfig], repository: str, run: Optional[str] = None, credit: Optional[CreditCheck] = None, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, recorder: Optional[JournalRecorder] = None, logger: Optional[Logger] = None) -> None\n  New attribute recorder: Optional[JournalRecorder]\n  async def take(self, task: str, provider: Optional[str] = None) -> ThrottleSlot. Its decisions are unchanged.\n    - When at least one try returned a ThrottleWait, the slot returned (granted or forced) carries waited_s = monotonic seconds since the first try and wait_reason = the reason of the last wait.\n    - Then, when recorder is not None, it calls recorder.record_event(JournalEventKind.THROTTLE_WAIT, reason=<wait_reason.value>, task=task, waited_s=<waited_s>).\n    - A slot granted at the first try has waited_s 0.0 and wait_reason None, and nothing is recorded.\n    - A SEJournalError from the recorder is logged at WARNING and never raised, and the slot is unchanged.\n  try_take, give_back, give_back_run, settings, state and waiting are unchanged.\n\nModule hscaffold.engine.orchestrator.run.agent.call.call: when no throttle is given, AgentCall's default throttle is MachineThrottle(section.throttle if section else None, str(project.resolve()), run=ticket, credit=self.credit, recorder=JournalRecorder(project / \".git\", ticket) if ticket else None).",
    "done_when": "uv run pytest tests/engine/orchestrator/limit tests/engine/orchestrator/run/agent -n 2 and uv run pytest tests/convention -n 2 pass.",
    "interface": "Builds on JournalEventKind.THROTTLE_WAIT = \"throttle-wait\" and JournalEvent.task / JournalEvent.waited_s (key \"waited-s\") of hscaffold.model.engine.orchestrator.run.journal.event, and on JournalRecorder.record_event(kind, by=\"engine\", reason=None, pid=None, task=None, waited_s=None) -> RunJournal of hscaffold.engine.orchestrator.run.journal.journal, which raises SEJournalError subclasses (hscaffold.engine.orchestrator.run.journal.exception).\n\nModule hscaffold.model.engine.orchestrator.limit.throttle.slot.slot\nclass ThrottleSlot(BaseModel). The existing fields are unchanged.\n  New ClassVar WAITED_S_MIN: ClassVar[float] = 0.0\n  New fields:\n    waited_s: float = 0.0. Key \"waited-s\". None becomes 0.0. An int or float >= WAITED_S_MIN, returned as float. A bool, a non-number or a value below the minimum raises SEThrottleSlotInvalidWaited.\n    wait_reason: Optional[ThrottleWaitReason] = None. Key \"wait-reason\". A ThrottleWaitReason member or its value (hscaffold.model.engine.orchestrator.limit.throttle.wait.enums), or None. Anything else raises SEThrottleSlotInvalidWaitReason.\nExceptions: hscaffold.model.engine.orchestrator.limit.throttle.slot.exception re-exports these in a sorted __all__. They are defined in throttle_slot_exceptions.py after the file's existing base exception, as its subclasses: SEThrottleSlotInvalidWaitReason, SEThrottleSlotInvalidWaited.\n\nModule hscaffold.engine.orchestrator.limit.throttle.throttle\nclass MachineThrottle\n  __init__(self, config: Optional[OrchestratorThrottleConfig], repository: str, run: Optional[str] = None, credit: Optional[CreditCheck] = None, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, recorder: Optional[JournalRecorder] = None, logger: Optional[Logger] = None) -> None\n  New attribute recorder: Optional[JournalRecorder]\n  async def take(self, task: str, provider: Optional[str] = None) -> ThrottleSlot. Its decisions are unchanged.\n    - When at least one try returned a ThrottleWait, the slot returned (granted or forced) carries waited_s = monotonic seconds since the first try and wait_reason = the reason of the last wait.\n    - Then, when recorder is not None, it calls recorder.record_event(JournalEventKind.THROTTLE_WAIT, reason=<wait_reason.value>, task=task, waited_s=<waited_s>).\n    - A slot granted at the first try has waited_s 0.0 and wait_reason None, and nothing is recorded.\n    - A SEJournalError from the recorder is logged at WARNING and never raised, and the slot is unchanged.\n  try_take, give_back, give_back_run, settings, state and waiting are unchanged.\n\nModule hscaffold.engine.orchestrator.run.agent.call.call: when no throttle is given, AgentCall's default throttle is MachineThrottle(section.throttle if section else None, str(project.resolve()), run=ticket, credit=self.credit, recorder=JournalRecorder(project / \".git\", ticket) if ticket else None).",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K13",
    "title": "The hand-back check records giving up on a slot as an event of the run",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/check/check.py"
    ],
    "brief": "When CheckTouchedHook gives up waiting for a heavy-work slot, it must record one slot-give-up event in the run's journal (state.json in the common git dir) naming the task and the seconds waited. It finds the run from the worktree folder's name, `<ticket>-<task>`. Do this as the interface below says. Specifications: criteria 2 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-31 criterion 3 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), UC-F5-04 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n**The decision the hook returns must not change**: same verdict, same messages, same notes. A journal that is missing or cannot be written is logged at WARNING and never raised. Private helpers such as _run_all may return what the decision needs, for example whether the slot was given up and which heavy checks were left. Never log a changed path or a command output. Rules: AGENT.md Layers (module imports engine), Logging, Messages. The tests of K05 are in tests/module/rule/hook/check/test_wait.py. The existing tests of tests/module/rule/hook must still pass.\n\nInterface (the tests and the code meet on it): Builds on JournalEventKind.SLOT_GIVE_UP = \"slot-give-up\" and JournalEvent.task / JournalEvent.waited_s of hscaffold.model.engine.orchestrator.run.journal.event, on JournalRecorder(git_dir: Path, ticket: str).record_event(kind, by=\"engine\", reason=None, pid=None, task=None, waited_s=None) -> RunJournal of hscaffold.engine.orchestrator.run.journal.journal (it raises SEJournalError subclasses), and on HeavySlot.waited_s: float of hscaffold.module.ticket.done.check.slot.slot (the seconds the last take_within waited, also when it gave up).\n\nModule hscaffold.module.rule.hook.check.check\nclass CheckTouchedHook(Hook). The constructor is unchanged.\n  New ClassVars:\n    GIVE_UP_REASON: ClassVar[str] = \"No heavy-work slot within {wait_s} s: {checks} left to the done check.\"\n    WORKTREE_PATTERN: ClassVar[str] = r\"^(?P<ticket>.+)-(?P<task>[^-]+)$\". A task's worktree folder is named \"<ticket>-<task>\" (WorktreeFolder.worktree_path).\n    BY: ClassVar[str] = \"check-touched\"\n  def run_of(self, top: Path) -> Optional[Tuple[str, str]]: the (ticket, task) that top.name names, or None when it does not match WORKTREE_PATTERN.\n  def record_give_up(self, common: Path, top: Path, waited_s: float, checks: List[str]) -> bool. When run_of(top) names a run, it calls JournalRecorder(common, ticket).record_event(JournalEventKind.SLOT_GIVE_UP, by=BY, reason=GIVE_UP_REASON.format(wait_s=<int seconds waited>, checks=\", \".join(checks)), task=task, waited_s=waited_s) and returns True. It returns False when no run is named, or when the journal is missing or cannot be written (a SEJournalError, logged at WARNING and never raised).\n  async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision. When a heavy check was left because no slot came within the wait, it calls record_give_up once per decision with slot.waited_s and the names of the heavy checks left. The returned decision (verdict and messages) is exactly that of today (D47).",
    "done_when": "uv run pytest tests/module/rule/hook -n 2 and uv run pytest tests/convention -n 2 pass.",
    "interface": "Builds on JournalEventKind.SLOT_GIVE_UP = \"slot-give-up\" and JournalEvent.task / JournalEvent.waited_s of hscaffold.model.engine.orchestrator.run.journal.event, on JournalRecorder(git_dir: Path, ticket: str).record_event(kind, by=\"engine\", reason=None, pid=None, task=None, waited_s=None) -> RunJournal of hscaffold.engine.orchestrator.run.journal.journal (it raises SEJournalError subclasses), and on HeavySlot.waited_s: float of hscaffold.module.ticket.done.check.slot.slot (the seconds the last take_within waited, also when it gave up).\n\nModule hscaffold.module.rule.hook.check.check\nclass CheckTouchedHook(Hook). The constructor is unchanged.\n  New ClassVars:\n    GIVE_UP_REASON: ClassVar[str] = \"No heavy-work slot within {wait_s} s: {checks} left to the done check.\"\n    WORKTREE_PATTERN: ClassVar[str] = r\"^(?P<ticket>.+)-(?P<task>[^-]+)$\". A task's worktree folder is named \"<ticket>-<task>\" (WorktreeFolder.worktree_path).\n    BY: ClassVar[str] = \"check-touched\"\n  def run_of(self, top: Path) -> Optional[Tuple[str, str]]: the (ticket, task) that top.name names, or None when it does not match WORKTREE_PATTERN.\n  def record_give_up(self, common: Path, top: Path, waited_s: float, checks: List[str]) -> bool. When run_of(top) names a run, it calls JournalRecorder(common, ticket).record_event(JournalEventKind.SLOT_GIVE_UP, by=BY, reason=GIVE_UP_REASON.format(wait_s=<int seconds waited>, checks=\", \".join(checks)), task=task, waited_s=waited_s) and returns True. It returns False when no run is named, or when the journal is missing or cannot be written (a SEJournalError, logged at WARNING and never raised).\n  async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision. When a heavy check was left because no slot came within the wait, it calls record_give_up once per decision with slot.waited_s and the names of the heavy checks left. The returned decision (verdict and messages) is exactly that of today (D47).",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K16",
    "title": "The collector reads the time from approval to the first build run",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/ticket/progress/progress.py",
      "src/hscaffold/module/rule/efficiency/fact/fact.py",
      "src/hscaffold/module/rule/efficiency/collect/collect.py",
      "tests/module/rule/efficiency/collect/test_collect.py",
      "tests/module/rule/efficiency/epic/collect/test_collect.py"
    ],
    "brief": "Add TicketProgressFile.stamped. Make PhaseFactsReader.ticket fill approval_to_start_s and held_reasons from the stamped PROGRESS.md events. Make EfficiencyCollection print them, writing `not known` for a missing figure. Do this as the interface below says; the TicketFacts model is task K15's. Specifications: criteria 5 and 6 of REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nThe read is deterministic: the same repository gives the same facts (UC-F7-06). No event text is logged. Rules: AGENT.md Logging, Typing (no raw dictionary returned, D66), Docstrings. The tests of K07 are in tests/module/ticket/progress/progress/test_stamped.py, tests/module/rule/efficiency/fact/test_queue.py and tests/module/rule/efficiency/collect/test_queue.py. The existing tests of tests/module/rule/efficiency, tests/module/ticket/progress and tests/e2e/parity/progress must still pass.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.progress.progress\nclass TicketProgressFile\n  New method def stamped(self, prefix: str) -> List[Tuple[datetime, str]]: the UTC time and the text (after the time) of each event whose text starts with prefix, oldest first. An event whose time cannot be read is skipped with a WARNING, as moments() does. It is empty when the file or the section is absent. The other methods are unchanged.\n\nModule hscaffold.model.module.rule.efficiency.ticket.ticket\nclass TicketFacts(BaseModel). The existing fields are unchanged.\n  New ClassVar APPROVAL_TO_START_S_MIN: ClassVar[int] = 0\n  New fields:\n    approval_to_start_s: Optional[int] = None. Key \"approval-to-start-s\". An int >= APPROVAL_TO_START_S_MIN, or None for not known. A bool, a non-int or a negative value raises SETicketFactsInvalidApprovalToStart.\n    held_reasons: List[str] = []. Key \"held-reasons\". A list of non-empty strings, stripped. None becomes []. Anything else raises SETicketFactsInvalidHeldReasons.\nExceptions: the TicketFacts exception package re-exports these in a sorted __all__, after the model's existing base exception and as its subclasses: SETicketFactsInvalidApprovalToStart, SETicketFactsInvalidHeldReasons.\n\nModule hscaffold.module.rule.efficiency.fact.fact\nclass PhaseFactsReader\n  New ClassVars: APPROVED_EVENT: ClassVar[str] = \"Plan approved\", STARTED_EVENT: ClassVar[str] = \"Build run started\", HELD_EVENT: ClassVar[str] = \"Held by the start rule: \"\n  def ticket(self, ticket_id: str, done: bool, records: Optional[List[CallRecord]] = None) -> TicketFacts. The signature is unchanged. It also fills these:\n    - approval_to_start_s: int seconds from the earliest APPROVED_EVENT to the earliest STARTED_EVENT at or after it, or None when either is missing.\n    - held_reasons: the text after HELD_EVENT of each held event at or after that approval and before that start (or any time after the approval when there is no start), in order, each once. It is [] without an approval.\n\nModule hscaffold.module.rule.efficiency.collect.collect\nclass EfficiencyCollection: each ticket's line of the collected facts adds \"approval to first build run {n} s\", or \"approval to first build run not known\" (NOT_KNOWN) when the figure is None, and \"held by: {reasons joined with '; '}\" when held_reasons is not empty. The other lines are unchanged.",
    "done_when": "uv run pytest tests/module/rule/efficiency tests/module/ticket/progress -n 2 and uv run pytest tests/convention -n 2 pass.",
    "interface": "Module hscaffold.module.ticket.progress.progress\nclass TicketProgressFile\n  New method def stamped(self, prefix: str) -> List[Tuple[datetime, str]]: the UTC time and the text (after the time) of each event whose text starts with prefix, oldest first. An event whose time cannot be read is skipped with a WARNING, as moments() does. It is empty when the file or the section is absent. The other methods are unchanged.\n\nModule hscaffold.model.module.rule.efficiency.ticket.ticket\nclass TicketFacts(BaseModel). The existing fields are unchanged.\n  New ClassVar APPROVAL_TO_START_S_MIN: ClassVar[int] = 0\n  New fields:\n    approval_to_start_s: Optional[int] = None. Key \"approval-to-start-s\". An int >= APPROVAL_TO_START_S_MIN, or None for not known. A bool, a non-int or a negative value raises SETicketFactsInvalidApprovalToStart.\n    held_reasons: List[str] = []. Key \"held-reasons\". A list of non-empty strings, stripped. None becomes []. Anything else raises SETicketFactsInvalidHeldReasons.\nExceptions: the TicketFacts exception package re-exports these in a sorted __all__, after the model's existing base exception and as its subclasses: SETicketFactsInvalidApprovalToStart, SETicketFactsInvalidHeldReasons.\n\nModule hscaffold.module.rule.efficiency.fact.fact\nclass PhaseFactsReader\n  New ClassVars: APPROVED_EVENT: ClassVar[str] = \"Plan approved\", STARTED_EVENT: ClassVar[str] = \"Build run started\", HELD_EVENT: ClassVar[str] = \"Held by the start rule: \"\n  def ticket(self, ticket_id: str, done: bool, records: Optional[List[CallRecord]] = None) -> TicketFacts. The signature is unchanged. It also fills these:\n    - approval_to_start_s: int seconds from the earliest APPROVED_EVENT to the earliest STARTED_EVENT at or after it, or None when either is missing.\n    - held_reasons: the text after HELD_EVENT of each held event at or after that approval and before that start (or any time after the approval when there is no start), in order, each once. It is [] without an approval.\n\nModule hscaffold.module.rule.efficiency.collect.collect\nclass EfficiencyCollection: each ticket's line of the collected facts adds \"approval to first build run {n} s\", or \"approval to first build run not known\" (NOT_KNOWN) when the figure is None, and \"held by: {reasons joined with '; '}\" when held_reasons is not empty. The other lines are unchanged.",
    "changes": [],
    "wave": 3,
    "adopted": [
      "tests/module/rule/efficiency/collect/test_collect.py",
      "tests/module/rule/efficiency/epic/collect/test_collect.py"
    ]
  },
  {
    "id": "K17",
    "title": "READMEs of the model folders",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K10",
      "K11",
      "K15"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/README.md",
      "src/hscaffold/model/module/rule/README.md",
      "src/hscaffold/model/engine/orchestrator/run/journal/README.md",
      "src/hscaffold/model/engine/orchestrator/limit/throttle/README.md"
    ],
    "brief": "Update the READMEs of the model folders whose code changed (TKT-29), following the readme skill (.claude/skills/readme/). In the sections, the Mermaid diagram and the prose of how it works, describe:\n- DoneVerdict's started, ended, duration-s and slot-wait-s.\n- JournalEvent's task and waited-s, and the slot-give-up and throttle-wait kinds.\n- ThrottleSlot's waited-s and wait-reason.\n- TicketFacts' approval-to-start-s and held-reasons.\nSay that older files still load (D47). Draw no graph and touch no .graphify/ folder. Specifications: REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-12 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md), REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), E-F5-03 (docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md), UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and the repository layout (docs/specs/03-technical/repository-layout.md). Write in British English, with no em dash.",
    "done_when": "python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket, --folder src/hscaffold/model/module/rule, --folder src/hscaffold/model/engine/orchestrator/run/journal and --folder src/hscaffold/model/engine/orchestrator/limit/throttle each print nothing.",
    "interface": "",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K18",
    "title": "READMEs of the module and engine folders",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K12",
      "K13",
      "K14",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/engine/orchestrator/README.md"
    ],
    "brief": "Update the READMEs of the module and engine folders whose code changed (TKT-29), following the readme skill (.claude/skills/readme/). In the sections, the Mermaid diagram and the prose of how it works, describe:\n- In src/hscaffold/module/ticket/README.md: DoneGate timing each check and HeavySlot.waited_s; StartQueueLog, StartRule.record_refusal and record_start, and the group run calling them.\n- In src/hscaffold/module/rule/README.md: CheckTouchedHook recording a slot-give-up event; PhaseFactsReader and EfficiencyCollection giving approval to first build run.\n- In src/hscaffold/engine/orchestrator/README.md: MachineThrottle's recorder and throttle-wait events; JournalRecorder.record_event's task and waited_s; AgentCall's default throttle writing to the run's journal.\nState that steps, verdicts and exit codes are unchanged (D47). Draw no graph and touch no .graphify/ folder. Specifications: REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-31 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), BR-F5-08 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), UC-F7-06 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Write in British English, with no em dash.",
    "done_when": "python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket, --folder src/hscaffold/module/rule and --folder src/hscaffold/engine/orchestrator each print nothing.",
    "interface": "",
    "changes": [],
    "wave": 4
  },
  {
    "id": "K19",
    "title": "Parity page: the queues of a run are measured",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K12",
      "K13",
      "K14",
      "K16"
    ],
    "files": [
      "docs/technical/parity.md"
    ],
    "brief": "In docs/technical/parity.md, move \"The queues of a run are measured: T9.73\" out of the speed-ups still to build (section #speed-ups-still-to-build), as TICKET.md's technical pages say. Say in one or two sentences what is now recorded:\n- each check's times and slot wait in the verdict file;\n- a hand-back check's give-up as an event of the run;\n- each agent's throttle wait in the run's journal;\n- each distinct start-rule refusal in PROGRESS.md;\n- the time from approval to the first build run in a phase's facts.\nLink REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md) and D67 (docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md) with paths relative to docs/technical/. Keep the page's shape, and change no other entry. Write in British English, with no em dash.",
    "done_when": "docs/technical/parity.md no longer lists T9.73 among the speed-ups still to build and describes the five records with working links, and python3 .claude/scripts/docs/readmes.py check prints no gap for docs/technical/parity.md.",
    "interface": "",
    "changes": [],
    "wave": 4
  },
  {
    "id": "K21",
    "title": "Tests: a wave worker's throttle wait is written to the run's journal",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/agent/factory/test_factory.py",
      "tests/engine/orchestrator/run/agent/retry/factory/test_factory.py",
      "tests/module/ticket/run/worker/test_worker.py"
    ],
    "brief": "Write the failing tests first for the open review finding of T9.73 (docs/tickets/T9.73/REVIEW.md, acceptance criterion 3, REQ-T06-33: each agent's throttle wait is an event of the run's journal). Today AgentRetry.run builds AgentRunFactory(self.adapter, self.request).create() with no throttle, and AgentRunFactory.create() then builds a MachineThrottle with no recorder, so the workers TicketWorker starts through AgentRetryFactory write no throttle-wait event. The interface the tests pin: AgentRunFactory(adapter, request, throttle=None, recorder=None), AgentRetryFactory(adapter, request, worktree=None, recorder=None) and AgentRetry(adapter, request, worktree=None, recorder=None): a recorder given to the retry reaches the MachineThrottle that AgentRunFactory.create() builds, so its wait is a throttle-wait event of the run's journal. In tests/engine/orchestrator/run/agent/factory/test_factory.py: a factory given a recorder and no throttle builds a run whose throttle holds that recorder; with a throttle given, the throttle is kept as it is; with neither, the throttle has no recorder (today's behaviour). In tests/engine/orchestrator/run/agent/retry/factory/test_factory.py: the recorder given to AgentRetryFactory is the one of the AgentRetry it creates. In tests/module/ticket/run/worker/test_worker.py: a worker of a ticket passes the retry a JournalRecorder of the run's repository (project / '.git', the ticket id), as AgentCall does at call.py:157. Use real objects and the stand-ins already in these folders, no unittest.mock, and asyncio.run for coroutines. The tests fail until K20 lands, and load (collect) without error. Specifications: REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).",
    "done_when": "uv run pytest tests/engine/orchestrator/run/agent/factory/test_factory.py tests/engine/orchestrator/run/agent/retry/factory/test_factory.py tests/module/ticket/run/worker/test_worker.py --collect-only -q exits 0, and the new tests fail before K20.",
    "interface": "AgentRunFactory(adapter, request, throttle=None, recorder=None), AgentRetryFactory(adapter, request, worktree=None, recorder=None) and AgentRetry(adapter, request, worktree=None, recorder=None): a recorder given to the retry reaches the MachineThrottle that AgentRunFactory.create() builds, so its wait is a throttle-wait event of the run's journal",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K20",
    "title": "A wave worker's throttle writes its wait to the run's journal",
    "agent": "implementer",
    "depends_on": [
      "K21",
      "K12"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/agent/factory/factory.py",
      "src/hscaffold/engine/orchestrator/run/agent/retry/factory/factory.py",
      "src/hscaffold/engine/orchestrator/run/agent/retry/retry.py",
      "src/hscaffold/module/ticket/run/worker/worker.py"
    ],
    "brief": "Close the open review finding of T9.73 (docs/tickets/T9.73/REVIEW.md, acceptance criterion 3, REQ-T06-33) so that K21's tests pass. Implement: AgentRunFactory(adapter, request, throttle=None, recorder=None), AgentRetryFactory(adapter, request, worktree=None, recorder=None) and AgentRetry(adapter, request, worktree=None, recorder=None): a recorder given to the retry reaches the MachineThrottle that AgentRunFactory.create() builds, so its wait is a throttle-wait event of the run's journal. AgentRunFactory keeps a throttle it is given as it is; when it builds one in create(), it passes its recorder to MachineThrottle (recorder=...). AgentRetryFactory stores the recorder and hands it to AgentRetry; AgentRetry passes it to AgentRunFactory at retry.py:152. TicketWorker (module/ticket/run/worker/worker.py:198) gives AgentRetryFactory a JournalRecorder of the run's repository and ticket, built as AgentCall builds it (call.py:157: JournalRecorder(project / '.git', ticket)). No other behaviour changes: steps, verdicts and exit codes are unchanged (D47), and a run with no ticket records nothing. Follow AGENT.md: Google docstrings with every new parameter under Args:, the logger last and stored by the class, no Any or object, Optional from typing. Then the sentences of docs/technical/parity.md:179 and src/hscaffold/engine/orchestrator/README.md:671-674 about each agent's throttle wait become true: change neither file. Specifications: REQ-T06-33 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md), REQ-T06-28 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), REQ-T06-05 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).",
    "done_when": "K21's tests pass: uv run pytest tests/engine/orchestrator/run/agent tests/module/ticket/run/worker -n 2, and uv run pytest tests/convention -n 2 passes.",
    "interface": "AgentRunFactory(adapter, request, throttle=None, recorder=None), AgentRetryFactory(adapter, request, worktree=None, recorder=None) and AgentRetry(adapter, request, worktree=None, recorder=None): a recorder given to the retry reaches the MachineThrottle that AgentRunFactory.create() builds, so its wait is a throttle-wait event of the run's journal",
    "changes": [],
    "wave": 4
  }
]
```

</details>
