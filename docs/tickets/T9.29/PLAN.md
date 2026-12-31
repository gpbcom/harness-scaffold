# 🎫 T9.29: Every agent of a ticket wave takes its credit share

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)
- [📌 REQ-T06-22](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)
- [📌 REQ-T06-16: Agent kinds routed to several AI coding tools](../../specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)
- [📜 D41: One credit check shared by every session](../../specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md)
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)
- [🔌 I-T06-01: Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [🖥️ S-F5-01: Progress report](../../specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.29 makes every agent a ticket wave starts wait for its credit share before it starts. The share is one request and no tokens, taken from the provider its kind is routed to. The share is given back whatever the outcome, and an agent waiting for credit shows in the progress report with its provider and why (REQ-T06-09 criteria 1, 2, 5 and 6; REQ-T06-22 criteria 1 and 2; D41; D59).

The plan has 11 tasks:
- Wave 1, five test-writers: the journal task's new `credit_wait` field; `JournalRecorder.task_waiting`; the progress source line; the new `WaveCredit` class of `module/ticket/run/wave/credit/`; and the wave behaviour (share taken and given back, two sessions on one budget, a stand-in provider limited to half the load with no 429).
- Then one implementer per layer: model, recorder, progress source, `WaveCredit`, then `TicketWave`.
- Last, one doc-writer owns the three non-container READMEs above the changed code.

The new test files avoid the full folder `tests/module/ticket/run/wave` by going into `credit/` and `credit/share/`. They also avoid `test_journal.py`, which T9.30 holds, by adding a separate `test_credit.py`.

**File lock:** `src/hscaffold/module/ticket/README.md` and `src/hscaffold/engine/orchestrator/README.md` are held by T9.30. But `check_plan.py` refuses a plan in which no task owns the README of a non-container folder whose code it changes. So K11 owns them, and the start rule will hold this ticket until T9.30 is done.

The relayed user request (claim and plan seven tickets, auto-approve) was addressed to the coordinator. I did not act on it and changed nothing for it (TKT-19).

## 🧐 Assumptions

- REQ-T06-22 is "proposed, waiting for the owner's confirmation of its (Proposed) items": its share of one request and no tokens is taken as written for wave agents too, since the roadmap says they wait as the one-off calls do.
- The roadmap row names only the credit share: whether a wave agent also takes a slot of the machine throttle (REQ-T06-28) is not stated, although T9.53 is a prerequisite. The conservative option is to add no throttle slot unless the credit check cannot be taken without it.
- The row lists REQ-T06-09 criteria 1, 2, 5 and 6 and not criterion 3 (reporting a rate-limit answer). Whether a wave agent's own 429 is reported to the check, which criterion 6 and the "no 429" measure may need, is not stated: the plan adds only what these criteria and the done-when need, and never stops a running agent.
- An agent "a wave starts" is read as a task worker of a wave, including each time it runs again; whether each attempt of the waves' own retry (inside `run/worker/`) takes its own share is not stated, and `run/worker/` and the review fixer are outside the row's areas.
- The row's areas (`module/ticket/run/wave/`, `module/ticket/run/factory/`, `tests/module/ticket/run/wave/`) do not list the progress report's code: if showing the waiting state (criterion 4) needs a change there, the plan states it rather than widening the areas silently.
- The progress report reads only the run journal (`JournalProgressSource`), and the credit check keeps its waits in memory. So criterion 4 adds an optional `credit_wait` field (key `credit-wait`) to `JournalTask`, a `JournalRecorder.task_waiting` method, and a change to the progress source's agent line. These three are outside the row's areas (`module/ticket/run/wave/`, `module/ticket/run/factory/`, `tests/module/ticket/run/wave/`), as TICKET.md's last assumption asks the plan to state.
- `src/hscaffold/module/ticket/README.md` and `src/hscaffold/engine/orchestrator/README.md` are held by open ticket T9.30. `check_plan.py` refuses a plan in which no task owns the README of a non-container folder whose code changes. So K11 owns them, and the start rule (TKT-16) holds T9.29 until T9.30 is done. K11 changes only this ticket's parts of them.
- `src/hscaffold/module/ticket/run/run.py` is held by T9.30, so `TicketRun` and `TicketRunFactory` are not changed. When no check is passed, the wave builds its credit check itself from `orchestrator.credit` of `<root>/harness.yaml`. When that file is missing, the check has no budget, which is today's behaviour (criterion 5). A future ticket may pass the check down from the factory.
- No machine-throttle slot is added to a wave agent, and a wave agent's own rate-limit answer is not reported to the check (TICKET.md assumptions 2 and 3). The plan delivers only criteria 1, 2, 5 and 6 of REQ-T06-09 for the waves, and never stops a running agent.
- Each start of a wave worker takes its own share, including when a task runs again and when an integrated owner runs again to fix files for a blocked task. The worker's internal retry inside `run/worker/` is not changed (TICKET.md assumption 4).
- The credit share is taken before the wave's local limit slot. This matches the one-off call, which takes its credit share before the throttle slot of its agent run (REQ-T06-22).
- With no routing, a wave agent draws on the provider `adapter.CATALOG_PROVIDER`, or `adapter.ID` when that is None. This is the rule `AgentRouting.provider_for` applies.
- `tests/module/ticket/run/wave` already holds 5 Python files, so the new wave tests go into `tests/module/ticket/run/wave/credit/` and `credit/share/` instead of moving the existing files.
- S-F5-01 is a terminal report, not a front end, so no Playwright task applies (TKT-21 is dormant here).
- The relayed user request (claim, plan and auto-approve seven tickets) was addressed to the coordinator. This planner did not act on it and changed nothing for it (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05) | 5 of 5 |
| 2 | [K06](#k06) | 1 of 1 |
| 3 | [K07](#k07), [K08](#k08) | 2 of 2 |
| 4 | [K09](#k09) | 1 of 1 |
| 5 | [K10](#k10) | 1 of 1 |
| 6 | [K11](#k11) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: a journal task holds the credit wait of its agent | 🧪 test-writer | none | [K06](#k06) |
| 1 | [K02](#k02) Tests: the journal records and clears the credit wait of a task | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K03](#k03) Tests: the progress report shows an agent waiting for credit, with its provider and why | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K04](#k04) Tests: the credit share of a wave agent, taken, waited for and given back | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K05](#k05) Tests: every agent of a ticket wave takes its credit share, across two sessions, without a 429 | 🧪 test-writer | none | [K10](#k10) |
| 2 | [K06](#k06) The journal task model holds the credit wait of its agent | 🐍 implementer | [K01](#k01) | [K07](#k07), [K08](#k08), [K11](#k11) |
| 3 | [K07](#k07) The journal recorder records and clears the credit wait of a task | 🐍 implementer | [K02](#k02), [K06](#k06) | [K09](#k09), [K11](#k11) |
| 3 | [K08](#k08) The progress source shows an agent waiting for credit, with its provider and why | 🐍 implementer | [K03](#k03), [K06](#k06) | [K11](#k11) |
| 4 | [K09](#k09) WaveCredit: the credit share of one wave agent | 🐍 implementer | [K04](#k04), [K07](#k07) | [K10](#k10), [K11](#k11) |
| 5 | [K10](#k10) Every agent a ticket wave starts waits for its credit share and gives it back | 🐍 implementer | [K05](#k05), [K09](#k09) | [K11](#k11) |
| 6 | [K11](#k11) READMEs: the wave's credit share, the journal's credit wait and the report line | 📝 doc-writer | [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: a journal task holds the credit wait of its agent"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the journal records and clears the credit wait of a task"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the progress report shows an agent waiting for credit, with its provider and why"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the credit share of a wave agent, taken, waited for and given back"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: every agent of a ticket wave takes its credit share, across two sessions, without a 429"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K06["K06 · 🐍 implementer<br/>The journal task model holds the credit wait of its agent"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K07["K07 · 🐍 implementer<br/>The journal recorder records and clears the credit wait of a task"]:::implementer
    K08["K08 · 🐍 implementer<br/>The progress source shows an agent waiting for credit, with its provider and why"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K09["K09 · 🐍 implementer<br/>WaveCredit: the credit share of one wave agent"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Every agent a ticket wave starts waits for its credit share and gives it back"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K11["K11 · 📝 doc-writer<br/>READMEs: the wave's credit share, the journal's credit wait and the report line"]:::doc_writer
  end
  K01 --> K06
  K02 --> K07
  K06 --> K07
  K03 --> K08
  K06 --> K08
  K04 --> K09
  K07 --> K09
  K05 --> K10
  K09 --> K10
  K06 --> K11
  K07 --> K11
  K08 --> K11
  K09 --> K11
  K10 --> K11
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: a journal task holds the credit wait of its agent

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/orchestrator/run/journal/task/test_credit.py`

**Done when:** tests/model/engine/orchestrator/run/journal/task/test_credit.py exists, holds one class TestJournalTaskCredit, and `uv run pytest tests/model/engine/orchestrator/run/journal/task/test_credit.py -n 2` fails only because the field and the exception do not exist yet (collection or assertion errors on `credit_wait` / `SEJournalTaskInvalidCreditWait`); `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the new optional field `credit_wait` of `JournalTask`, the model of one task of the run journal `state.json`. The progress report reads only the journal, so the journal must say which agent waits for credit, its provider and why (REQ-T06-09 criterion 5, D41: "The progress report shows an agent that waits for credit and why").

Specifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09), docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41), docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md (S-F5-01), docs/specs/03-technical/repository-layout.md (repository layout), docs/specs/05-non-functional/platforms.md (the tests run on Windows, macOS and Linux).

Write one class `TestJournalTaskCredit` in tests/model/engine/orchestrator/run/journal/task/test_credit.py. Follow AGENT.md "Tests": no unittest.mock, sentence names, `pytest.raises` on the precise exception, `pytest.mark.parametrize` for the cases of one behaviour. Read the existing tests beside it (test_task.py, test_tool.py, test_shaping.py) to build a valid `JournalTask` (id, digest `sha256:` plus 64 hex characters, state).

Cover:
- the default is `None`;
- a `CreditWait` is kept as it is;
- a mapping with kebab-case keys (`task`, `provider`, `reason`, `until`) is validated into a `CreditWait`;
- each of the three reasons is accepted (`rate-limited` with an `until` time);
- the key is written as `credit-wait` by `model_dump(mode="json", by_alias=True)` and read back the same (round trip), and left out by `exclude_none=True` when `None`;
- a bad value raises `SEJournalTaskInvalidCreditWait`: a string, a number, a bool, a mapping with an unknown key, a bad provider, or a rate-limited wait without `until`;
- the exception is re-exported by `hscaffold.model.engine.orchestrator.run.journal.task.exception` and is a subclass of `SEInvalidJournalTaskException`.

The tests fail until K06 adds the field.

Interface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.task.task`, class `JournalTask(BaseModel)` (existing, `extra="forbid"`, `frozen=True`, `validate_default=True`, kebab-case aliases through its alias generator, `validate_by_alias=True`, `validate_by_name=False`, `serialize_by_alias=True`). New field, after `shaping`:

    credit_wait: Optional[CreditWait] = Field(default=None, description="The credit the agent of the task waits for, with its provider and why, None when it waits for none.")

Its key in `state.json` is `credit-wait`. `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait` (fields `task: str`, `provider: str`, `reason: CreditWaitReason`, `until: Optional[datetime]`, property `summary -> str`), its reasons in `hscaffold.model.engine.orchestrator.limit.credit.wait.enums.CreditWaitReason` (`RATE_LIMITED` = `rate-limited`, `REQUESTS_SPENT`, `TOKENS_SPENT`).

New validator:

    @field_validator("credit_wait", mode="before")
    def validate_credit_wait(cls, value: JsonValue) -> Optional[CreditWait]

- `None` gives `None`; a `CreditWait` is returned as it is.
- A mapping is validated with `CreditWait.model_validate`.
- Raises `SEJournalTaskInvalidCreditWait`, from the cause when there is one: any other type (a bool, number or string included), or a mapping that `CreditWait` refuses (a `SEInvalidModelException` or a pydantic `ValidationError`).
- Message: `Invalid credit wait: {value!r}.` then `Must be a credit wait with its task, provider and reason.`

New exception in `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`:

    class SEJournalTaskInvalidCreditWait(SEInvalidJournalTaskException)

It is built like its siblings, with two positional strings (cause, action), and placed in name order after `SEInvalidJournalTaskException`. It is re-exported in the sorted `__all__` of `hscaffold.model.engine.orchestrator.run.journal.task.exception`.

### <a id="k02"></a>K02: Tests: the journal records and clears the credit wait of a task

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/journal/journal/test_credit.py`

**Done when:** tests/engine/orchestrator/run/journal/journal/test_credit.py exists with one class TestJournalRecorderCredit, and `uv run pytest tests/engine/orchestrator/run/journal/journal/test_credit.py -n 2` fails only because `task_waiting` or `credit_wait` does not exist yet; `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the new method `JournalRecorder.task_waiting`. It records in the run journal that the agent of a task that does not run waits for credit, with its provider and why, so that a watch in another process can show it (REQ-T06-09 criterion 5, D41, S-F5-01). The method also clears the wait.

Specifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09), docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41), docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md (S-F5-01), docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-07, a failure is never silent), docs/specs/03-technical/repository-layout.md.

Write one class `TestJournalRecorderCredit` in tests/engine/orchestrator/run/journal/journal/test_credit.py. The folder is the folder of `journal.py`, which already holds test_shaping.py. Read tests/engine/orchestrator/run/journal/test_recorder.py and journal/test_shaping.py to build a recorder on a temporary git folder and `begin` a journal with tasks. Use a real recorder: no mocks.

Cover:
- a pending task records a `CreditWait`, and `journal()` reads it back on that task with its other fields unchanged (state, digest, tool, started, ended, handoff, definition);
- `None` clears it;
- a blocked, handed-off or failed task may wait too;
- `task_started` and `task_ended` write a task with no credit wait, so starting the task clears it;
- a running task is refused with `SEJournalTransitionRefused`;
- an integrated task is refused with `SEJournalTaskIntegrated`;
- an unknown id raises `SEJournalUnknownTask`;
- no journal raises `SEJournalMissing`;
- the file on disk holds the key `credit-wait`.

The tests fail until K07 is done (K06 adds the model field).

Interface (the tests and the code meet on it): Model (from K06): `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask` gains `credit_wait: Optional[CreditWait] = Field(default=None, ...)`, key `credit-wait`. Its validator `validate_credit_wait(cls, value: JsonValue) -> Optional[CreditWait]` raises `SEJournalTaskInvalidCreditWait(SEInvalidJournalTaskException)`, re-exported by `hscaffold.model.engine.orchestrator.run.journal.task.exception`. `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait` (`task`, `provider`, `reason: CreditWaitReason`, `until: Optional[datetime]`, property `summary`).

Module `hscaffold.engine.orchestrator.run.journal.journal`, class `JournalRecorder` (existing). New public method, after `task_ended` and before `task_integrated`:

    def task_waiting(self, task_id: str, wait: Optional[CreditWait]) -> RunJournal

- Records `wait` as the `credit_wait` of a task that is not running and not integrated, or clears it when `wait` is `None`.
- Keeps every other field of the task: state, digest, started, ended, handoff, tool, definition, shaping.
- Saves the journal and returns the saved journal.
- Logs at INFO what it recorded, and at ERROR before each raise.

Raises, all from `hscaffold.engine.orchestrator.run.journal.exception`:
- `SEJournalMissing`: there is no journal.
- `SEJournalUnknownTask`: the id is not in the journal.
- `SEJournalTaskIntegrated`: the task is integrated.
- `SEJournalTransitionRefused`: the task is running.
- `SEJournalUnreadable` / `SEJournalUnwritable`: the journal cannot be read or written.

`task_started(task_id, tool=None)` and `task_ended(task_id, state, handoff=None, shaping=None)` keep their signatures. The task they write holds no credit wait (`credit_wait` is `None`).

### <a id="k03"></a>K03: Tests: the progress report shows an agent waiting for credit, with its provider and why

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/progress/source/journal/test_credit.py`

**Done when:** tests/engine/orchestrator/run/progress/source/journal/test_credit.py exists with one class TestJournalProgressSourceCredit, and `uv run pytest tests/engine/orchestrator/run/progress/source/journal/test_credit.py -n 2` fails only because the credit wait is not shown yet (or `credit_wait` does not exist yet); `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the progress source of a run's journal, `JournalProgressSource`, for an agent that waits for credit. Acceptance criterion 4 of T9.29 (REQ-T06-09 criterion 5, D41, S-F5-01): when a wave agent waits for credit and the progress report is printed, it shows the agent as waiting, with the provider and why.

Specifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09), docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41), docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md (S-F5-01), docs/specs/03-technical/repository-layout.md.

Write one class `TestJournalProgressSourceCredit` in tests/engine/orchestrator/run/progress/source/journal/test_credit.py. **Do not change test_journal.py of that folder: ticket T9.30 holds it.** You may import, but not change, the helpers of tests/engine/orchestrator/run/progress/source/journal/helpers.py. Build the journal through a real `JournalRecorder` and its `task_waiting` method, or by writing a `state.json` that holds the `credit-wait` key of a task. Read the snapshot through `JournalProgressSource.read()`, as test_journal.py does.

Cover, for a task of the open wave that is pending (and, parametrised, blocked or handed off) with a credit wait:
- its `ProgressAgentLine` has state `AgentLineState.WAITING` and `doing` equal to the wait's `summary`;
- the three reasons, so the provider and why both show: `waiting for credit: <provider>, requests per minute spent`, `waiting for credit: <provider>, tokens per minute spent` and `waiting for credit: <provider>, rate limited until HH:MM:SS UTC`.

Also cover:
- a task with no credit wait still shows `waiting`, unchanged;
- a running task shows its title even if an old journal holds a wait;
- a failed task shows `failed`.

Interface (the tests and the code meet on it): Model (from K06): `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask` gains `credit_wait: Optional[CreditWait] = None` (key `credit-wait`), where `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait`, whose property `summary -> str` gives one of:
- `waiting for credit: {provider}, rate limited until {until:%H:%M:%S} UTC`
- `waiting for credit: {provider}, requests per minute spent`
- `waiting for credit: {provider}, tokens per minute spent`

Recorder (from K07): `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder.task_waiting(self, task_id: str, wait: Optional[CreditWait]) -> RunJournal` records or clears the wait of a task that is not running.

Module `hscaffold.engine.orchestrator.run.progress.source.journal.journal`, class `JournalProgressSource(ProgressSource)` (existing, public `read() -> RunSnapshot`, `evidence()`, `status()`, unchanged signatures). Change to the line of a task's agent (private `_line(self, journal: RunJournal, task: PlanTask) -> ProgressAgentLine`):
- state `running`: `AgentLineState.RUNNING`, `doing` = the task's title (unchanged).
- state `failed`: `AgentLineState.FAILED`, `doing` = `FAILED_TEXT` (`failed`), unchanged.
- any other state whose journal entry holds a `credit_wait`: `AgentLineState.WAITING`, `doing` = `entry.credit_wait.summary`.
- any other state with no credit wait: `AgentLineState.WAITING`, `doing` = `WAITING_TEXT` (`waiting`), unchanged.

The `task_id`, `agent`, `tier` and `result` of the line are unchanged.

### <a id="k04"></a>K04: Tests: the credit share of a wave agent, taken, waited for and given back

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/wave/credit/test_credit.py`

**Done when:** tests/module/ticket/run/wave/credit/test_credit.py exists with one class TestWaveCredit, and `uv run pytest tests/module/ticket/run/wave/credit/test_credit.py -n 2` fails only because `hscaffold.module.ticket.run.wave.credit.credit` does not exist yet; `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the unit tests of the new class `WaveCredit`. It takes the credit share of one agent a ticket wave starts, from the shared credit check of T5.14. The share is one request and no tokens, as the one-off calls take theirs. It records the wait in the run journal and gives the share back.

Specifications:
- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09, criteria 1, 2, 5 and 6)
- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md (REQ-T06-22, criteria 1 and 2: "The share is one request and no tokens")
- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md (REQ-T06-16: each provider has its own budget)
- docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41)
- docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md (D59)
- docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-07)
- docs/specs/05-non-functional/platforms.md
- docs/specs/03-technical/repository-layout.md

Write one class `TestWaveCredit` in tests/module/ticket/run/wave/credit/test_credit.py. The folder tests/module/ticket/run/wave already holds 5 Python files, so the new tests go into this sub-folder. Use real things:
- a real `CreditCheck(policy, folder=tmp_path / "credits", poll_interval_s=0.01)`;
- a real `JournalRecorder` begun with the tasks (see tests/module/ticket/run/helpers.py and tests/engine/orchestrator/run/journal/test_recorder.py);
- a stand-in adapter of tests/module/ticket/run/tool/;
- an `AgentRouting` as tests/module/ticket/run/wave/test_routing.py builds it.

Async code runs through `asyncio.run` (no async test).

Cover:
- `provider_for` gives `routing.provider_for(kind)` with a routing, else the adapter's `CATALOG_PROVIDER` or, when that is `None`, its `ID`;
- `take` asks exactly `CreditShare(requests_per_minute=1, tokens_per_minute=0)`, and returns a grant of that provider and task;
- with no budget for the provider (`CreditPolicy()`) and no hold, `take` grants at once and writes nothing to the journal or the credit folder (criterion 5);
- with a budget of one request per minute and one live share, `take` waits: while it waits, the journal task holds the `CreditWait` with reason `requests-spent` and the provider; once the first share is given back, the grant comes and the journal wait is cleared;
- with an active hold written by `report_rate_limit`, the wait shows reason `rate-limited`;
- `record=False` takes the share but writes nothing to the journal;
- `give_back` frees the share for the next `take`, and never raises when the share cannot be given back (it logs a warning);
- with no `credit` given, `credit_check()` builds the check once from `orchestrator.credit` of `<root>/harness.yaml`, with no budget when the file is missing or has no `credit` key;
- a cancelled `take` clears the wait it recorded.

Interface (the tests and the code meet on it): New package `hscaffold.module.ticket.run.wave.credit` (`src/hscaffold/module/ticket/run/wave/credit/__init__.py`, empty but for `from __future__ import annotations`). New module `hscaffold.module.ticket.run.wave.credit.credit`, class `WaveCredit` (no base class; no runnable).

    SHARE: ClassVar[CreditShare] = CreditShare(requests_per_minute=1, tokens_per_minute=0)

    def __init__(self, root: Path, recorder: JournalRecorder, adapter: AiToolAdapter, routing: Optional[AgentRouting] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None

Attributes: `root`, `recorder`, `adapter`, `routing`, `credit: Optional[CreditCheck]` (the given check, else built at first use), `logger`.

Public methods, sync first, then async:

    def provider_for(self, kind: AgentKind) -> str

Gives `self.routing.provider_for(kind)` when there is a routing, else `adapter.CATALOG_PROVIDER or adapter.ID`.

    def credit_check(self) -> CreditCheck

- Gives the given check, else builds one once and keeps it: `CreditCheck(config.orchestrator.credit)` where `config = TicketFlow(self.root).harness()`, or `CreditCheck(CreditPolicy())` when `<root>/harness.yaml` does not exist or its `orchestrator` section has no `credit`.
- Raises `SETicketConfigRefused` and `SETicketModuleOff` (of `hscaffold.module.ticket.exception`) as `TicketFlow.harness` does, for a file that exists but cannot be used.

    def give_back(self, grant: CreditGrant) -> None

Gives the share back with `credit_check().give_back(grant)`. A `SEError` is logged at WARNING and never raised.

    async def take(self, task_id: str, kind: AgentKind, record: bool = True) -> CreditGrant

- Waits until `credit_check().try_take(self.provider_for(kind), task_id, self.SHARE)` gives a `CreditGrant`, sleeping `credit_check().poll_interval_s` between tries.
- When `record` is true, each new `CreditWait` (one that differs from the last one recorded) is written with `self.recorder.task_waiting(task_id, wait)`. The wait is cleared with `self.recorder.task_waiting(task_id, None)` once granted, or when the wait is cancelled; the cancellation is then raised again.
- A `SEJournalError` while recording is logged at WARNING and does not stop the wait.
- Raises `SECreditGrantInvalidProvider` (of `hscaffold.model.engine.orchestrator.limit.credit.grant.exception`) when the provider is no provider id, and `SETicketConfigRefused` / `SETicketModuleOff` from `credit_check()`.

Imports it builds on:
- `hscaffold.engine.orchestrator.limit.credit.check.CreditCheck` (`try_take`, `give_back`, `poll_interval_s`)
- `hscaffold.model.engine.orchestrator.limit.credit.share.share.CreditShare`
- `hscaffold.model.engine.orchestrator.limit.credit.grant.grant.CreditGrant`
- `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait`
- `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy`
- `hscaffold.engine.orchestrator.routing.routing.AgentRouting`
- `hscaffold.extension.adapter.ai.tool.AiToolAdapter`
- `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder`, whose new method from K07 is `task_waiting(task_id: str, wait: Optional[CreditWait]) -> RunJournal`
- `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`
- `hscaffold.module.ticket.flow.TicketFlow`

### <a id="k05"></a>K05: Tests: every agent of a ticket wave takes its credit share, across two sessions, without a 429

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/wave/credit/share/test_share.py`
- `tests/module/ticket/run/wave/credit/share/test_session.py`
- `tests/module/ticket/run/wave/credit/share/test_limit.py`
- `tests/module/ticket/run/wave/credit/share/limited_tool.py`

**Done when:** The four files exist, each test file with one Test class, and `uv run pytest tests/module/ticket/run/wave/credit/share -n 2` fails only because `TicketWave` takes no `credit` argument yet or starts agents without a share; `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the behaviour tests of `TicketWave` with the credit check. They cover acceptance criteria 1, 2, 3, 5 and 6 of T9.29.

Specifications:
- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09 criteria 1, 2, 5, 6)
- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md (REQ-T06-22 criteria 1, 2)
- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md (REQ-T06-16)
- docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41)
- docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md (D59: "The waves of a ticket keep their own retry")
- docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md (I-T06-01)
- docs/specs/05-non-functional/platforms.md
- docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-07)
- docs/specs/03-technical/repository-layout.md

The folder tests/module/ticket/run/wave holds 5 files already, so everything goes into tests/module/ticket/run/wave/credit/share/. Build the waves as tests/module/ticket/run/wave/test_routing.py and test_wave.py do (tests/module/ticket/run/helpers.py, stand_in_worker.py, tool/). Pass `credit=CreditCheck(policy, folder=<shared tmp folder>, poll_interval_s=0.01)` to `TicketWave`. Use no mocks, and run async code through `asyncio.run`.

Files:
- test_share.py, class `TestWaveShare`:
  - every worker the wave starts asks a share of the provider its kind is routed to before it starts: no worker starts while the provider's budget is spent;
  - the share is given back when the worker ends, whatever the outcome: done, blocked, failed or raising (the credit folder holds no live share after `complete`, see `CreditCheck.shares`);
  - with `CreditPolicy()` (no `orchestrator.credit`), the wave runs as before and writes nothing in the credit folder (criterion 5);
  - the journal task shows the `credit-wait` while it waits and none once it runs.
- test_session.py, class `TestWaveSession`: two waves of two tickets (two roots), each with its own `CreditCheck` on the same credit folder and the same budget, run at once (`asyncio.gather`). They never hold more live shares together than the budget allows, so both draw on one budget held in lock files (criterion 3).
- limited_tool.py: one class, a stand-in AI tool adapter or worker that counts the agents running at once across every instance (a shared counter in a file or class of the test). It answers with `rate_limited=True` when more run than its limit. Build it on the stand-ins of tests/module/ticket/run/.
- test_limit.py, class `TestWaveLimit`: given the stand-in limited to half the load of two tickets at once (for example two waves of two tasks each and a limit of two), and a budget of that limit in requests per minute, when both tickets run their waves, then no agent meets a rate-limit answer (criterion 6).

The tests fail until K10 is done.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.run.wave.wave`, class `TicketWave` (existing, no base). Constructor, with one new keyword argument `credit` before `logger`:

    def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, routing: Optional[AgentRouting] = None, claims: Optional[TicketClaims] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None

New attribute: `credit: WaveCredit = WaveCredit(root, recorder, adapter, routing, credit)`.

`async def complete(self, wave: List[PlanTask]) -> None` keeps its signature and its raises: `SETicketRunRebuildNeeded`, `SETicketRunPlanChangeNeeded`, `SETicketRunTaskFailed`.

Behaviour of the private `_worker(task, instruction, record)`:
- First `grant = await self.credit.take(task.id, AgentKind(task.agent), record)`, before the limit slot (`_slot`).
- Then the slot and the worker as today.
- `self.credit.give_back(grant)` runs in a `finally` once the worker ends, whatever the outcome: a hand-off, a block, a failure, an exception or a cancellation.
- The fix run of an integrated owner (`record=False`) takes and gives back a share too, but writes no journal wait.

`WaveCredit` is the class of `hscaffold.module.ticket.run.wave.credit.credit`:
- `SHARE: ClassVar[CreditShare] = CreditShare(requests_per_minute=1, tokens_per_minute=0)`
- `__init__(self, root: Path, recorder: JournalRecorder, adapter: AiToolAdapter, routing: Optional[AgentRouting] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None`
- `provider_for(self, kind: AgentKind) -> str`: the routing's `provider_for(kind)`, else `adapter.CATALOG_PROVIDER or adapter.ID`.
- `credit_check(self) -> CreditCheck`: the given check, else one built once from `orchestrator.credit` of `<root>/harness.yaml`, with no budget when that file is missing or has no `credit` key.
- `give_back(self, grant: CreditGrant) -> None`: never raises a `SEError`.
- `async take(self, task_id: str, kind: AgentKind, record: bool = True) -> CreditGrant`: waits for a grant and records each new `CreditWait` with `JournalRecorder.task_waiting(task_id, wait)`, cleared with `None` once granted.

`CreditCheck` is `hscaffold.engine.orchestrator.limit.credit.check.CreditCheck(policy: CreditPolicy, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None)`, with `try_take`, `take`, `give_back`, `shares(provider) -> List[CreditGrant]`, `report_rate_limit` and `waiting`.

`CreditPolicy` is `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy` (`budgets: Dict[str, CreditBudget]`, `CreditBudget` with `requests_per_minute: Optional[int]` and `tokens_per_minute: Optional[int]`).

The journal task's `credit_wait: Optional[CreditWait]` (key `credit-wait`) is the field of `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask`.

### <a id="k06"></a>K06: The journal task model holds the credit wait of its agent

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K07](#k07), [K08](#k08), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/run/journal/task/task.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py`
- `src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/run/journal -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/model/engine/orchestrator/run/journal` and `uv run ruff check src/hscaffold/model/engine/orchestrator/run/journal` report nothing.

**Brief:**

Add the optional field `credit_wait` to the journal task model `JournalTask`, with its validator and its exception. The run journal can then say that the agent of a task waits for credit, with its provider and why, for the progress report (REQ-T06-09 criterion 5, D41, S-F5-01).

Specifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09), docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41), docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md (S-F5-01), docs/specs/03-technical/repository-layout.md.

Follow AGENT.md "Pydantic models" and "Exceptions":
- the model imports only `hscaffold.model` and `hscaffold.core.exception` and never logs;
- the field has a `Field(description=...)`;
- the validator is `validate_credit_wait`, `mode="before"`, with no `@classmethod`;
- the new exception goes in name order in `journal_task_exceptions.py` and in the sorted `__all__` of the package;
- list the field under `Attributes:` of the class docstring;
- the message has one sentence per line, the first ending with `# noqa: E501`.

The tests are tests/model/engine/orchestrator/run/journal/task/test_credit.py (K01). Every existing test of the journal must keep passing, so `credit_wait` defaults to `None` and is left out when dumped with `exclude_none`.

Interface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.task.task`, class `JournalTask(BaseModel)` (existing, `extra="forbid"`, `frozen=True`, `validate_default=True`, kebab-case aliases through its alias generator, `validate_by_alias=True`, `validate_by_name=False`, `serialize_by_alias=True`). New field, after `shaping`:

    credit_wait: Optional[CreditWait] = Field(default=None, description="The credit the agent of the task waits for, with its provider and why, None when it waits for none.")

Its key in `state.json` is `credit-wait`. `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait` (fields `task: str`, `provider: str`, `reason: CreditWaitReason`, `until: Optional[datetime]`, property `summary -> str`), its reasons in `hscaffold.model.engine.orchestrator.limit.credit.wait.enums.CreditWaitReason` (`RATE_LIMITED` = `rate-limited`, `REQUESTS_SPENT`, `TOKENS_SPENT`).

New validator:

    @field_validator("credit_wait", mode="before")
    def validate_credit_wait(cls, value: JsonValue) -> Optional[CreditWait]

- `None` gives `None`; a `CreditWait` is returned as it is.
- A mapping is validated with `CreditWait.model_validate`.
- Raises `SEJournalTaskInvalidCreditWait`, from the cause when there is one: any other type (a bool, number or string included), or a mapping that `CreditWait` refuses (a `SEInvalidModelException` or a pydantic `ValidationError`).
- Message: `Invalid credit wait: {value!r}.` then `Must be a credit wait with its task, provider and reason.`

New exception in `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`:

    class SEJournalTaskInvalidCreditWait(SEInvalidJournalTaskException)

It is built like its siblings, with two positional strings (cause, action), and placed in name order after `SEInvalidJournalTaskException`. It is re-exported in the sorted `__all__` of `hscaffold.model.engine.orchestrator.run.journal.task.exception`.

### <a id="k07"></a>K07: The journal recorder records and clears the credit wait of a task

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K06](#k06) | [K09](#k09), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/journal/journal.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/journal -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/engine/orchestrator/run/journal` and `uv run ruff check src/hscaffold/engine/orchestrator/run/journal` report nothing.

**Brief:**

Add `JournalRecorder.task_waiting` to the run journal recorder. It records, or clears, the credit wait of a task whose agent waits for its credit share before it starts. Make the task that `task_started` and `task_ended` write hold no credit wait. A watch in another process then shows the wait from `state.json` (REQ-T06-09 criterion 5, D41, S-F5-01).

Specifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09), docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41), docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md (S-F5-01), docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-07), docs/specs/03-technical/repository-layout.md.

Reuse the private helpers of the class (`_load`, `_find`, `_refuse_integrated`, `_refuse`, `_commit`, `_build_task`). If `_build_task` needs a `credit_wait` argument, add it as an optional keyword defaulting to `None`.

Follow AGENT.md:
- Google docstring with `Args:`, `Returns:`, `Raises:`;
- INFO for what was recorded, ERROR just before each raise;
- lazy log arguments;
- the new public method goes under "Publicly Exposed Methods", after `task_ended`.

The tests are tests/engine/orchestrator/run/journal/journal/test_credit.py (K02). Every existing test of tests/engine/orchestrator/run/journal must keep passing.

Interface (the tests and the code meet on it): Model (from K06): `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask` gains `credit_wait: Optional[CreditWait] = Field(default=None, ...)`, key `credit-wait`. Its validator `validate_credit_wait(cls, value: JsonValue) -> Optional[CreditWait]` raises `SEJournalTaskInvalidCreditWait(SEInvalidJournalTaskException)`, re-exported by `hscaffold.model.engine.orchestrator.run.journal.task.exception`. `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait` (`task`, `provider`, `reason: CreditWaitReason`, `until: Optional[datetime]`, property `summary`).

Module `hscaffold.engine.orchestrator.run.journal.journal`, class `JournalRecorder` (existing). New public method, after `task_ended` and before `task_integrated`:

    def task_waiting(self, task_id: str, wait: Optional[CreditWait]) -> RunJournal

- Records `wait` as the `credit_wait` of a task that is not running and not integrated, or clears it when `wait` is `None`.
- Keeps every other field of the task: state, digest, started, ended, handoff, tool, definition, shaping.
- Saves the journal and returns the saved journal.
- Logs at INFO what it recorded, and at ERROR before each raise.

Raises, all from `hscaffold.engine.orchestrator.run.journal.exception`:
- `SEJournalMissing`: there is no journal.
- `SEJournalUnknownTask`: the id is not in the journal.
- `SEJournalTaskIntegrated`: the task is integrated.
- `SEJournalTransitionRefused`: the task is running.
- `SEJournalUnreadable` / `SEJournalUnwritable`: the journal cannot be read or written.

`task_started(task_id, tool=None)` and `task_ended(task_id, state, handoff=None, shaping=None)` keep their signatures. The task they write holds no credit wait (`credit_wait` is `None`).

### <a id="k08"></a>K08: The progress source shows an agent waiting for credit, with its provider and why

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K06](#k06) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/progress -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/engine/orchestrator/run/progress` and `uv run ruff check src/hscaffold/engine/orchestrator/run/progress` report nothing.

**Brief:**

Change the progress source of a run's journal, `JournalProgressSource`. When the line of an agent whose task is not running and has not failed holds a credit wait in the journal, the line shows `waiting` state with the wait's summary as what it does. The progress report then shows a wave agent waiting for credit, with its provider and why: acceptance criterion 4 (REQ-T06-09 criterion 5, D41, S-F5-01).

Specifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09), docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41), docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md (S-F5-01), docs/specs/03-technical/repository-layout.md.

Keep the `match` on the task state. Read the entry with `journal.task(task.id)`. Add a DEBUG log of the decision, and update the docstrings: say under `Notes:` of the class that a waiting agent shows its credit wait. The source still reads only the journal and costs no model call.

The tests are tests/engine/orchestrator/run/progress/source/journal/test_credit.py (K03). The existing tests of that folder (test_journal.py, held by T9.30, unchanged here) must keep passing.

Interface (the tests and the code meet on it): Model (from K06): `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask` gains `credit_wait: Optional[CreditWait] = None` (key `credit-wait`), where `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait`, whose property `summary -> str` gives one of:
- `waiting for credit: {provider}, rate limited until {until:%H:%M:%S} UTC`
- `waiting for credit: {provider}, requests per minute spent`
- `waiting for credit: {provider}, tokens per minute spent`

Recorder (from K07): `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder.task_waiting(self, task_id: str, wait: Optional[CreditWait]) -> RunJournal` records or clears the wait of a task that is not running.

Module `hscaffold.engine.orchestrator.run.progress.source.journal.journal`, class `JournalProgressSource(ProgressSource)` (existing, public `read() -> RunSnapshot`, `evidence()`, `status()`, unchanged signatures). Change to the line of a task's agent (private `_line(self, journal: RunJournal, task: PlanTask) -> ProgressAgentLine`):
- state `running`: `AgentLineState.RUNNING`, `doing` = the task's title (unchanged).
- state `failed`: `AgentLineState.FAILED`, `doing` = `FAILED_TEXT` (`failed`), unchanged.
- any other state whose journal entry holds a `credit_wait`: `AgentLineState.WAITING`, `doing` = `entry.credit_wait.summary`.
- any other state with no credit wait: `AgentLineState.WAITING`, `doing` = `WAITING_TEXT` (`waiting`), unchanged.

The `task_id`, `agent`, `tier` and `result` of the line are unchanged.

### <a id="k09"></a>K09: WaveCredit: the credit share of one wave agent

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K07](#k07) | [K10](#k10), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/wave/credit/__init__.py`
- `src/hscaffold/module/ticket/run/wave/credit/credit.py`

**Done when:** `uv run pytest tests/module/ticket/run/wave/credit/test_credit.py -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/module/ticket/run/wave` and `uv run ruff check src/hscaffold/module/ticket/run/wave` report nothing.

**Brief:**

Create the class `WaveCredit` in the new package `hscaffold.module.ticket.run.wave.credit`. It takes the credit share of an agent a ticket wave is about to start, from the one credit check every session of the machine shares (T5.14, `CreditCheck`). It gives the share back, and records in the run journal that the agent waits for credit, with its provider and why.

Specifications:
- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09 criteria 1, 2, 5, 6)
- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md (REQ-T06-22 criteria 1, 2: the share is one request and no tokens, taken as the one-off call `OneShotAgent._ask` takes its share)
- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md (REQ-T06-16: each provider has its own budget)
- docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41)
- docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md (D59)
- docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-07: a failure is never silent)
- docs/specs/03-technical/repository-layout.md

Model it on `OneShotAgent._ask` and `_give_back` of src/hscaffold/engine/orchestrator/run/agent/call/call.py.
- **A running agent is never stopped.**
- No throttle slot is taken: the TICKET assumption is no machine-throttle slot.
- No rate-limit answer is reported.
- Build the check lazily, never in `__init__` (no I/O in a constructor).

Follow AGENT.md:
- one class in the file;
- `ClassVar` constants above `__init__`;
- the two banners with sync methods before async ones;
- Google docstrings with `Attributes:` listing `SHARE` and every attribute;
- the logger last and stored by the class;
- lazy logs (DEBUG for each wait, INFO for a grant, WARNING for a recovered failure, ERROR before a raise);
- `Optional`/`Union` from `typing`, never `|`, `Any` or `object`;
- `match`/`case` on the outcome of `try_take` (`CreditGrant()` / `CreditWait()`).

The tests are tests/module/ticket/run/wave/credit/test_credit.py (K04).

Interface (the tests and the code meet on it): New package `hscaffold.module.ticket.run.wave.credit` (`src/hscaffold/module/ticket/run/wave/credit/__init__.py`, empty but for `from __future__ import annotations`). New module `hscaffold.module.ticket.run.wave.credit.credit`, class `WaveCredit` (no base class; no runnable).

    SHARE: ClassVar[CreditShare] = CreditShare(requests_per_minute=1, tokens_per_minute=0)

    def __init__(self, root: Path, recorder: JournalRecorder, adapter: AiToolAdapter, routing: Optional[AgentRouting] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None

Attributes: `root`, `recorder`, `adapter`, `routing`, `credit: Optional[CreditCheck]` (the given check, else built at first use), `logger`.

Public methods, sync first, then async:

    def provider_for(self, kind: AgentKind) -> str

Gives `self.routing.provider_for(kind)` when there is a routing, else `adapter.CATALOG_PROVIDER or adapter.ID`.

    def credit_check(self) -> CreditCheck

- Gives the given check, else builds one once and keeps it: `CreditCheck(config.orchestrator.credit)` where `config = TicketFlow(self.root).harness()`, or `CreditCheck(CreditPolicy())` when `<root>/harness.yaml` does not exist or its `orchestrator` section has no `credit`.
- Raises `SETicketConfigRefused` and `SETicketModuleOff` (of `hscaffold.module.ticket.exception`) as `TicketFlow.harness` does, for a file that exists but cannot be used.

    def give_back(self, grant: CreditGrant) -> None

Gives the share back with `credit_check().give_back(grant)`. A `SEError` is logged at WARNING and never raised.

    async def take(self, task_id: str, kind: AgentKind, record: bool = True) -> CreditGrant

- Waits until `credit_check().try_take(self.provider_for(kind), task_id, self.SHARE)` gives a `CreditGrant`, sleeping `credit_check().poll_interval_s` between tries.
- When `record` is true, each new `CreditWait` (one that differs from the last one recorded) is written with `self.recorder.task_waiting(task_id, wait)`. The wait is cleared with `self.recorder.task_waiting(task_id, None)` once granted, or when the wait is cancelled; the cancellation is then raised again.
- A `SEJournalError` while recording is logged at WARNING and does not stop the wait.
- Raises `SECreditGrantInvalidProvider` (of `hscaffold.model.engine.orchestrator.limit.credit.grant.exception`) when the provider is no provider id, and `SETicketConfigRefused` / `SETicketModuleOff` from `credit_check()`.

Imports it builds on:
- `hscaffold.engine.orchestrator.limit.credit.check.CreditCheck` (`try_take`, `give_back`, `poll_interval_s`)
- `hscaffold.model.engine.orchestrator.limit.credit.share.share.CreditShare`
- `hscaffold.model.engine.orchestrator.limit.credit.grant.grant.CreditGrant`
- `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait`
- `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy`
- `hscaffold.engine.orchestrator.routing.routing.AgentRouting`
- `hscaffold.extension.adapter.ai.tool.AiToolAdapter`
- `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder`, whose new method from K07 is `task_waiting(task_id: str, wait: Optional[CreditWait]) -> RunJournal`
- `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`
- `hscaffold.module.ticket.flow.TicketFlow`

### <a id="k10"></a>K10: Every agent a ticket wave starts waits for its credit share and gives it back

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K09](#k09) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/wave/wave.py`

**Done when:** `uv run pytest tests/module/ticket/run -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/module/ticket/run` and `uv run ruff check src/hscaffold/module/ticket/run` report nothing.

**Brief:**

Make `TicketWave` take the credit share of each agent before it starts and give it back once the agent ends, whatever the outcome, through `WaveCredit` (K09). This delivers acceptance criteria 1, 2, 3, 5 and 6 of T9.29.

Specifications:
- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09 criteria 1, 2, 5, 6)
- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md (REQ-T06-22 criteria 1, 2)
- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md (REQ-T06-16)
- docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41)
- docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md (D59: the waves keep their own retry)
- docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md (I-T06-01)
- docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-07)
- docs/specs/03-technical/repository-layout.md

Constraints:
- `TicketRun` (src/hscaffold/module/ticket/run/run.py) is held by ticket T9.30 and is not changed. It keeps building `TicketWave` with its ten positional arguments, so `credit` is a keyword argument with a default, and the wave builds its check from `harness.yaml` when none is given.
- Leave `run/worker/` and the review fixer unchanged.
- Keep the rule of the class's `Notes:`: the count of running workers is read and raised with no `await` between.
- Document the new argument and attribute, and the order (credit share, then the slot) under `Notes:`.

The tests are tests/module/ticket/run/wave/credit/share/ (K05). Every existing test of tests/module/ticket/run must keep passing unchanged: with no budget, the check grants at once without touching the disk.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.run.wave.wave`, class `TicketWave` (existing, no base). Constructor, with one new keyword argument `credit` before `logger`:

    def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, routing: Optional[AgentRouting] = None, claims: Optional[TicketClaims] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None

New attribute: `credit: WaveCredit = WaveCredit(root, recorder, adapter, routing, credit)`.

`async def complete(self, wave: List[PlanTask]) -> None` keeps its signature and its raises: `SETicketRunRebuildNeeded`, `SETicketRunPlanChangeNeeded`, `SETicketRunTaskFailed`.

Behaviour of the private `_worker(task, instruction, record)`:
- First `grant = await self.credit.take(task.id, AgentKind(task.agent), record)`, before the limit slot (`_slot`).
- Then the slot and the worker as today.
- `self.credit.give_back(grant)` runs in a `finally` once the worker ends, whatever the outcome: a hand-off, a block, a failure, an exception or a cancellation.
- The fix run of an integrated owner (`record=False`) takes and gives back a share too, but writes no journal wait.

`WaveCredit` is the class of `hscaffold.module.ticket.run.wave.credit.credit`:
- `SHARE: ClassVar[CreditShare] = CreditShare(requests_per_minute=1, tokens_per_minute=0)`
- `__init__(self, root: Path, recorder: JournalRecorder, adapter: AiToolAdapter, routing: Optional[AgentRouting] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None`
- `provider_for(self, kind: AgentKind) -> str`: the routing's `provider_for(kind)`, else `adapter.CATALOG_PROVIDER or adapter.ID`.
- `credit_check(self) -> CreditCheck`: the given check, else one built once from `orchestrator.credit` of `<root>/harness.yaml`, with no budget when that file is missing or has no `credit` key.
- `give_back(self, grant: CreditGrant) -> None`: never raises a `SEError`.
- `async take(self, task_id: str, kind: AgentKind, record: bool = True) -> CreditGrant`: waits for a grant and records each new `CreditWait` with `JournalRecorder.task_waiting(task_id, wait)`, cleared with `None` once granted.

`CreditCheck` is `hscaffold.engine.orchestrator.limit.credit.check.CreditCheck(policy: CreditPolicy, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None)`, with `try_take`, `take`, `give_back`, `shares(provider) -> List[CreditGrant]`, `report_rate_limit` and `waiting`.

`CreditPolicy` is `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy` (`budgets: Dict[str, CreditBudget]`, `CreditBudget` with `requests_per_minute: Optional[int]` and `tokens_per_minute: Optional[int]`).

The journal task's `credit_wait: Optional[CreditWait]` (key `credit-wait`) is the field of `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask`.

### <a id="k11"></a>K11: READMEs: the wave's credit share, the journal's credit wait and the report line

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/engine/orchestrator/README.md`
- `src/hscaffold/model/engine/orchestrator/run/journal/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/run/journal` print nothing.

**Brief:**

Update the READMEs of the folders whose code T9.29 changes (TKT-29), following the `readme` skill (.claude/skills/readme/): the root README's shape, prose on how it works, and the Mermaid diagram updated. **Draw no graph and touch no `.graphify/` folder.**

Specifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md (REQ-T06-22), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md (REQ-T06-16), docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41), docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md (D59), docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md (S-F5-01), docs/specs/03-technical/repository-layout.md.

What each README says:
- src/hscaffold/module/ticket/README.md: a wave takes the credit share of each agent (one request, no tokens, from the provider its kind is routed to) through `WaveCredit` of `run/wave/credit/credit.py`, before the limit slot. It gives the share back whatever the outcome. Without `orchestrator.credit` nothing changes until a rate-limit hold. Two sessions draw on one budget held in lock files.
- src/hscaffold/engine/orchestrator/README.md: `JournalRecorder.task_waiting` records the credit wait in `state.json` (`credit-wait`), and the journal progress source shows `waiting for credit: <provider>, <why>` on the line of a waiting agent.
- src/hscaffold/model/engine/orchestrator/run/journal/README.md: the new `credit_wait` field of `JournalTask` and its exception `SEJournalTaskInvalidCreditWait`.

The first two READMEs are also held by open ticket T9.30. Change only the parts about this ticket, so the two tickets' edits merge.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: a journal task holds the credit wait of its agent",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/orchestrator/run/journal/task/test_credit.py"
    ],
    "brief": "Write the tests of the new optional field `credit_wait` of `JournalTask`, the model of one task of the run journal `state.json`. The progress report reads only the journal, so the journal must say which agent waits for credit, its provider and why (REQ-T06-09 criterion 5, D41: \"The progress report shows an agent that waits for credit and why\").\n\nSpecifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09), docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41), docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md (S-F5-01), docs/specs/03-technical/repository-layout.md (repository layout), docs/specs/05-non-functional/platforms.md (the tests run on Windows, macOS and Linux).\n\nWrite one class `TestJournalTaskCredit` in tests/model/engine/orchestrator/run/journal/task/test_credit.py. Follow AGENT.md \"Tests\": no unittest.mock, sentence names, `pytest.raises` on the precise exception, `pytest.mark.parametrize` for the cases of one behaviour. Read the existing tests beside it (test_task.py, test_tool.py, test_shaping.py) to build a valid `JournalTask` (id, digest `sha256:` plus 64 hex characters, state).\n\nCover:\n- the default is `None`;\n- a `CreditWait` is kept as it is;\n- a mapping with kebab-case keys (`task`, `provider`, `reason`, `until`) is validated into a `CreditWait`;\n- each of the three reasons is accepted (`rate-limited` with an `until` time);\n- the key is written as `credit-wait` by `model_dump(mode=\"json\", by_alias=True)` and read back the same (round trip), and left out by `exclude_none=True` when `None`;\n- a bad value raises `SEJournalTaskInvalidCreditWait`: a string, a number, a bool, a mapping with an unknown key, a bad provider, or a rate-limited wait without `until`;\n- the exception is re-exported by `hscaffold.model.engine.orchestrator.run.journal.task.exception` and is a subclass of `SEInvalidJournalTaskException`.\n\nThe tests fail until K06 adds the field.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.task.task`, class `JournalTask(BaseModel)` (existing, `extra=\"forbid\"`, `frozen=True`, `validate_default=True`, kebab-case aliases through its alias generator, `validate_by_alias=True`, `validate_by_name=False`, `serialize_by_alias=True`). New field, after `shaping`:\n\n    credit_wait: Optional[CreditWait] = Field(default=None, description=\"The credit the agent of the task waits for, with its provider and why, None when it waits for none.\")\n\nIts key in `state.json` is `credit-wait`. `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait` (fields `task: str`, `provider: str`, `reason: CreditWaitReason`, `until: Optional[datetime]`, property `summary -> str`), its reasons in `hscaffold.model.engine.orchestrator.limit.credit.wait.enums.CreditWaitReason` (`RATE_LIMITED` = `rate-limited`, `REQUESTS_SPENT`, `TOKENS_SPENT`).\n\nNew validator:\n\n    @field_validator(\"credit_wait\", mode=\"before\")\n    def validate_credit_wait(cls, value: JsonValue) -> Optional[CreditWait]\n\n- `None` gives `None`; a `CreditWait` is returned as it is.\n- A mapping is validated with `CreditWait.model_validate`.\n- Raises `SEJournalTaskInvalidCreditWait`, from the cause when there is one: any other type (a bool, number or string included), or a mapping that `CreditWait` refuses (a `SEInvalidModelException` or a pydantic `ValidationError`).\n- Message: `Invalid credit wait: {value!r}.` then `Must be a credit wait with its task, provider and reason.`\n\nNew exception in `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`:\n\n    class SEJournalTaskInvalidCreditWait(SEInvalidJournalTaskException)\n\nIt is built like its siblings, with two positional strings (cause, action), and placed in name order after `SEInvalidJournalTaskException`. It is re-exported in the sorted `__all__` of `hscaffold.model.engine.orchestrator.run.journal.task.exception`.",
    "done_when": "tests/model/engine/orchestrator/run/journal/task/test_credit.py exists, holds one class TestJournalTaskCredit, and `uv run pytest tests/model/engine/orchestrator/run/journal/task/test_credit.py -n 2` fails only because the field and the exception do not exist yet (collection or assertion errors on `credit_wait` / `SEJournalTaskInvalidCreditWait`); `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.model.engine.orchestrator.run.journal.task.task`, class `JournalTask(BaseModel)` (existing, `extra=\"forbid\"`, `frozen=True`, `validate_default=True`, kebab-case aliases through its alias generator, `validate_by_alias=True`, `validate_by_name=False`, `serialize_by_alias=True`). New field, after `shaping`:\n\n    credit_wait: Optional[CreditWait] = Field(default=None, description=\"The credit the agent of the task waits for, with its provider and why, None when it waits for none.\")\n\nIts key in `state.json` is `credit-wait`. `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait` (fields `task: str`, `provider: str`, `reason: CreditWaitReason`, `until: Optional[datetime]`, property `summary -> str`), its reasons in `hscaffold.model.engine.orchestrator.limit.credit.wait.enums.CreditWaitReason` (`RATE_LIMITED` = `rate-limited`, `REQUESTS_SPENT`, `TOKENS_SPENT`).\n\nNew validator:\n\n    @field_validator(\"credit_wait\", mode=\"before\")\n    def validate_credit_wait(cls, value: JsonValue) -> Optional[CreditWait]\n\n- `None` gives `None`; a `CreditWait` is returned as it is.\n- A mapping is validated with `CreditWait.model_validate`.\n- Raises `SEJournalTaskInvalidCreditWait`, from the cause when there is one: any other type (a bool, number or string included), or a mapping that `CreditWait` refuses (a `SEInvalidModelException` or a pydantic `ValidationError`).\n- Message: `Invalid credit wait: {value!r}.` then `Must be a credit wait with its task, provider and reason.`\n\nNew exception in `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`:\n\n    class SEJournalTaskInvalidCreditWait(SEInvalidJournalTaskException)\n\nIt is built like its siblings, with two positional strings (cause, action), and placed in name order after `SEInvalidJournalTaskException`. It is re-exported in the sorted `__all__` of `hscaffold.model.engine.orchestrator.run.journal.task.exception`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the journal records and clears the credit wait of a task",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/journal/journal/test_credit.py"
    ],
    "brief": "Write the tests of the new method `JournalRecorder.task_waiting`. It records in the run journal that the agent of a task that does not run waits for credit, with its provider and why, so that a watch in another process can show it (REQ-T06-09 criterion 5, D41, S-F5-01). The method also clears the wait.\n\nSpecifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09), docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41), docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md (S-F5-01), docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-07, a failure is never silent), docs/specs/03-technical/repository-layout.md.\n\nWrite one class `TestJournalRecorderCredit` in tests/engine/orchestrator/run/journal/journal/test_credit.py. The folder is the folder of `journal.py`, which already holds test_shaping.py. Read tests/engine/orchestrator/run/journal/test_recorder.py and journal/test_shaping.py to build a recorder on a temporary git folder and `begin` a journal with tasks. Use a real recorder: no mocks.\n\nCover:\n- a pending task records a `CreditWait`, and `journal()` reads it back on that task with its other fields unchanged (state, digest, tool, started, ended, handoff, definition);\n- `None` clears it;\n- a blocked, handed-off or failed task may wait too;\n- `task_started` and `task_ended` write a task with no credit wait, so starting the task clears it;\n- a running task is refused with `SEJournalTransitionRefused`;\n- an integrated task is refused with `SEJournalTaskIntegrated`;\n- an unknown id raises `SEJournalUnknownTask`;\n- no journal raises `SEJournalMissing`;\n- the file on disk holds the key `credit-wait`.\n\nThe tests fail until K07 is done (K06 adds the model field).\n\nInterface (the tests and the code meet on it): Model (from K06): `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask` gains `credit_wait: Optional[CreditWait] = Field(default=None, ...)`, key `credit-wait`. Its validator `validate_credit_wait(cls, value: JsonValue) -> Optional[CreditWait]` raises `SEJournalTaskInvalidCreditWait(SEInvalidJournalTaskException)`, re-exported by `hscaffold.model.engine.orchestrator.run.journal.task.exception`. `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait` (`task`, `provider`, `reason: CreditWaitReason`, `until: Optional[datetime]`, property `summary`).\n\nModule `hscaffold.engine.orchestrator.run.journal.journal`, class `JournalRecorder` (existing). New public method, after `task_ended` and before `task_integrated`:\n\n    def task_waiting(self, task_id: str, wait: Optional[CreditWait]) -> RunJournal\n\n- Records `wait` as the `credit_wait` of a task that is not running and not integrated, or clears it when `wait` is `None`.\n- Keeps every other field of the task: state, digest, started, ended, handoff, tool, definition, shaping.\n- Saves the journal and returns the saved journal.\n- Logs at INFO what it recorded, and at ERROR before each raise.\n\nRaises, all from `hscaffold.engine.orchestrator.run.journal.exception`:\n- `SEJournalMissing`: there is no journal.\n- `SEJournalUnknownTask`: the id is not in the journal.\n- `SEJournalTaskIntegrated`: the task is integrated.\n- `SEJournalTransitionRefused`: the task is running.\n- `SEJournalUnreadable` / `SEJournalUnwritable`: the journal cannot be read or written.\n\n`task_started(task_id, tool=None)` and `task_ended(task_id, state, handoff=None, shaping=None)` keep their signatures. The task they write holds no credit wait (`credit_wait` is `None`).",
    "done_when": "tests/engine/orchestrator/run/journal/journal/test_credit.py exists with one class TestJournalRecorderCredit, and `uv run pytest tests/engine/orchestrator/run/journal/journal/test_credit.py -n 2` fails only because `task_waiting` or `credit_wait` does not exist yet; `uv run pytest tests/convention -n 2` passes.",
    "interface": "Model (from K06): `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask` gains `credit_wait: Optional[CreditWait] = Field(default=None, ...)`, key `credit-wait`. Its validator `validate_credit_wait(cls, value: JsonValue) -> Optional[CreditWait]` raises `SEJournalTaskInvalidCreditWait(SEInvalidJournalTaskException)`, re-exported by `hscaffold.model.engine.orchestrator.run.journal.task.exception`. `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait` (`task`, `provider`, `reason: CreditWaitReason`, `until: Optional[datetime]`, property `summary`).\n\nModule `hscaffold.engine.orchestrator.run.journal.journal`, class `JournalRecorder` (existing). New public method, after `task_ended` and before `task_integrated`:\n\n    def task_waiting(self, task_id: str, wait: Optional[CreditWait]) -> RunJournal\n\n- Records `wait` as the `credit_wait` of a task that is not running and not integrated, or clears it when `wait` is `None`.\n- Keeps every other field of the task: state, digest, started, ended, handoff, tool, definition, shaping.\n- Saves the journal and returns the saved journal.\n- Logs at INFO what it recorded, and at ERROR before each raise.\n\nRaises, all from `hscaffold.engine.orchestrator.run.journal.exception`:\n- `SEJournalMissing`: there is no journal.\n- `SEJournalUnknownTask`: the id is not in the journal.\n- `SEJournalTaskIntegrated`: the task is integrated.\n- `SEJournalTransitionRefused`: the task is running.\n- `SEJournalUnreadable` / `SEJournalUnwritable`: the journal cannot be read or written.\n\n`task_started(task_id, tool=None)` and `task_ended(task_id, state, handoff=None, shaping=None)` keep their signatures. The task they write holds no credit wait (`credit_wait` is `None`).",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the progress report shows an agent waiting for credit, with its provider and why",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/progress/source/journal/test_credit.py"
    ],
    "brief": "Write the tests of the progress source of a run's journal, `JournalProgressSource`, for an agent that waits for credit. Acceptance criterion 4 of T9.29 (REQ-T06-09 criterion 5, D41, S-F5-01): when a wave agent waits for credit and the progress report is printed, it shows the agent as waiting, with the provider and why.\n\nSpecifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09), docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41), docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md (S-F5-01), docs/specs/03-technical/repository-layout.md.\n\nWrite one class `TestJournalProgressSourceCredit` in tests/engine/orchestrator/run/progress/source/journal/test_credit.py. **Do not change test_journal.py of that folder: ticket T9.30 holds it.** You may import, but not change, the helpers of tests/engine/orchestrator/run/progress/source/journal/helpers.py. Build the journal through a real `JournalRecorder` and its `task_waiting` method, or by writing a `state.json` that holds the `credit-wait` key of a task. Read the snapshot through `JournalProgressSource.read()`, as test_journal.py does.\n\nCover, for a task of the open wave that is pending (and, parametrised, blocked or handed off) with a credit wait:\n- its `ProgressAgentLine` has state `AgentLineState.WAITING` and `doing` equal to the wait's `summary`;\n- the three reasons, so the provider and why both show: `waiting for credit: <provider>, requests per minute spent`, `waiting for credit: <provider>, tokens per minute spent` and `waiting for credit: <provider>, rate limited until HH:MM:SS UTC`.\n\nAlso cover:\n- a task with no credit wait still shows `waiting`, unchanged;\n- a running task shows its title even if an old journal holds a wait;\n- a failed task shows `failed`.\n\nInterface (the tests and the code meet on it): Model (from K06): `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask` gains `credit_wait: Optional[CreditWait] = None` (key `credit-wait`), where `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait`, whose property `summary -> str` gives one of:\n- `waiting for credit: {provider}, rate limited until {until:%H:%M:%S} UTC`\n- `waiting for credit: {provider}, requests per minute spent`\n- `waiting for credit: {provider}, tokens per minute spent`\n\nRecorder (from K07): `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder.task_waiting(self, task_id: str, wait: Optional[CreditWait]) -> RunJournal` records or clears the wait of a task that is not running.\n\nModule `hscaffold.engine.orchestrator.run.progress.source.journal.journal`, class `JournalProgressSource(ProgressSource)` (existing, public `read() -> RunSnapshot`, `evidence()`, `status()`, unchanged signatures). Change to the line of a task's agent (private `_line(self, journal: RunJournal, task: PlanTask) -> ProgressAgentLine`):\n- state `running`: `AgentLineState.RUNNING`, `doing` = the task's title (unchanged).\n- state `failed`: `AgentLineState.FAILED`, `doing` = `FAILED_TEXT` (`failed`), unchanged.\n- any other state whose journal entry holds a `credit_wait`: `AgentLineState.WAITING`, `doing` = `entry.credit_wait.summary`.\n- any other state with no credit wait: `AgentLineState.WAITING`, `doing` = `WAITING_TEXT` (`waiting`), unchanged.\n\nThe `task_id`, `agent`, `tier` and `result` of the line are unchanged.",
    "done_when": "tests/engine/orchestrator/run/progress/source/journal/test_credit.py exists with one class TestJournalProgressSourceCredit, and `uv run pytest tests/engine/orchestrator/run/progress/source/journal/test_credit.py -n 2` fails only because the credit wait is not shown yet (or `credit_wait` does not exist yet); `uv run pytest tests/convention -n 2` passes.",
    "interface": "Model (from K06): `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask` gains `credit_wait: Optional[CreditWait] = None` (key `credit-wait`), where `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait`, whose property `summary -> str` gives one of:\n- `waiting for credit: {provider}, rate limited until {until:%H:%M:%S} UTC`\n- `waiting for credit: {provider}, requests per minute spent`\n- `waiting for credit: {provider}, tokens per minute spent`\n\nRecorder (from K07): `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder.task_waiting(self, task_id: str, wait: Optional[CreditWait]) -> RunJournal` records or clears the wait of a task that is not running.\n\nModule `hscaffold.engine.orchestrator.run.progress.source.journal.journal`, class `JournalProgressSource(ProgressSource)` (existing, public `read() -> RunSnapshot`, `evidence()`, `status()`, unchanged signatures). Change to the line of a task's agent (private `_line(self, journal: RunJournal, task: PlanTask) -> ProgressAgentLine`):\n- state `running`: `AgentLineState.RUNNING`, `doing` = the task's title (unchanged).\n- state `failed`: `AgentLineState.FAILED`, `doing` = `FAILED_TEXT` (`failed`), unchanged.\n- any other state whose journal entry holds a `credit_wait`: `AgentLineState.WAITING`, `doing` = `entry.credit_wait.summary`.\n- any other state with no credit wait: `AgentLineState.WAITING`, `doing` = `WAITING_TEXT` (`waiting`), unchanged.\n\nThe `task_id`, `agent`, `tier` and `result` of the line are unchanged.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the credit share of a wave agent, taken, waited for and given back",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/wave/credit/test_credit.py"
    ],
    "brief": "Write the unit tests of the new class `WaveCredit`. It takes the credit share of one agent a ticket wave starts, from the shared credit check of T5.14. The share is one request and no tokens, as the one-off calls take theirs. It records the wait in the run journal and gives the share back.\n\nSpecifications:\n- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09, criteria 1, 2, 5 and 6)\n- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md (REQ-T06-22, criteria 1 and 2: \"The share is one request and no tokens\")\n- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md (REQ-T06-16: each provider has its own budget)\n- docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41)\n- docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md (D59)\n- docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-07)\n- docs/specs/05-non-functional/platforms.md\n- docs/specs/03-technical/repository-layout.md\n\nWrite one class `TestWaveCredit` in tests/module/ticket/run/wave/credit/test_credit.py. The folder tests/module/ticket/run/wave already holds 5 Python files, so the new tests go into this sub-folder. Use real things:\n- a real `CreditCheck(policy, folder=tmp_path / \"credits\", poll_interval_s=0.01)`;\n- a real `JournalRecorder` begun with the tasks (see tests/module/ticket/run/helpers.py and tests/engine/orchestrator/run/journal/test_recorder.py);\n- a stand-in adapter of tests/module/ticket/run/tool/;\n- an `AgentRouting` as tests/module/ticket/run/wave/test_routing.py builds it.\n\nAsync code runs through `asyncio.run` (no async test).\n\nCover:\n- `provider_for` gives `routing.provider_for(kind)` with a routing, else the adapter's `CATALOG_PROVIDER` or, when that is `None`, its `ID`;\n- `take` asks exactly `CreditShare(requests_per_minute=1, tokens_per_minute=0)`, and returns a grant of that provider and task;\n- with no budget for the provider (`CreditPolicy()`) and no hold, `take` grants at once and writes nothing to the journal or the credit folder (criterion 5);\n- with a budget of one request per minute and one live share, `take` waits: while it waits, the journal task holds the `CreditWait` with reason `requests-spent` and the provider; once the first share is given back, the grant comes and the journal wait is cleared;\n- with an active hold written by `report_rate_limit`, the wait shows reason `rate-limited`;\n- `record=False` takes the share but writes nothing to the journal;\n- `give_back` frees the share for the next `take`, and never raises when the share cannot be given back (it logs a warning);\n- with no `credit` given, `credit_check()` builds the check once from `orchestrator.credit` of `<root>/harness.yaml`, with no budget when the file is missing or has no `credit` key;\n- a cancelled `take` clears the wait it recorded.\n\nInterface (the tests and the code meet on it): New package `hscaffold.module.ticket.run.wave.credit` (`src/hscaffold/module/ticket/run/wave/credit/__init__.py`, empty but for `from __future__ import annotations`). New module `hscaffold.module.ticket.run.wave.credit.credit`, class `WaveCredit` (no base class; no runnable).\n\n    SHARE: ClassVar[CreditShare] = CreditShare(requests_per_minute=1, tokens_per_minute=0)\n\n    def __init__(self, root: Path, recorder: JournalRecorder, adapter: AiToolAdapter, routing: Optional[AgentRouting] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n\nAttributes: `root`, `recorder`, `adapter`, `routing`, `credit: Optional[CreditCheck]` (the given check, else built at first use), `logger`.\n\nPublic methods, sync first, then async:\n\n    def provider_for(self, kind: AgentKind) -> str\n\nGives `self.routing.provider_for(kind)` when there is a routing, else `adapter.CATALOG_PROVIDER or adapter.ID`.\n\n    def credit_check(self) -> CreditCheck\n\n- Gives the given check, else builds one once and keeps it: `CreditCheck(config.orchestrator.credit)` where `config = TicketFlow(self.root).harness()`, or `CreditCheck(CreditPolicy())` when `<root>/harness.yaml` does not exist or its `orchestrator` section has no `credit`.\n- Raises `SETicketConfigRefused` and `SETicketModuleOff` (of `hscaffold.module.ticket.exception`) as `TicketFlow.harness` does, for a file that exists but cannot be used.\n\n    def give_back(self, grant: CreditGrant) -> None\n\nGives the share back with `credit_check().give_back(grant)`. A `SEError` is logged at WARNING and never raised.\n\n    async def take(self, task_id: str, kind: AgentKind, record: bool = True) -> CreditGrant\n\n- Waits until `credit_check().try_take(self.provider_for(kind), task_id, self.SHARE)` gives a `CreditGrant`, sleeping `credit_check().poll_interval_s` between tries.\n- When `record` is true, each new `CreditWait` (one that differs from the last one recorded) is written with `self.recorder.task_waiting(task_id, wait)`. The wait is cleared with `self.recorder.task_waiting(task_id, None)` once granted, or when the wait is cancelled; the cancellation is then raised again.\n- A `SEJournalError` while recording is logged at WARNING and does not stop the wait.\n- Raises `SECreditGrantInvalidProvider` (of `hscaffold.model.engine.orchestrator.limit.credit.grant.exception`) when the provider is no provider id, and `SETicketConfigRefused` / `SETicketModuleOff` from `credit_check()`.\n\nImports it builds on:\n- `hscaffold.engine.orchestrator.limit.credit.check.CreditCheck` (`try_take`, `give_back`, `poll_interval_s`)\n- `hscaffold.model.engine.orchestrator.limit.credit.share.share.CreditShare`\n- `hscaffold.model.engine.orchestrator.limit.credit.grant.grant.CreditGrant`\n- `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait`\n- `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy`\n- `hscaffold.engine.orchestrator.routing.routing.AgentRouting`\n- `hscaffold.extension.adapter.ai.tool.AiToolAdapter`\n- `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder`, whose new method from K07 is `task_waiting(task_id: str, wait: Optional[CreditWait]) -> RunJournal`\n- `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`\n- `hscaffold.module.ticket.flow.TicketFlow`",
    "done_when": "tests/module/ticket/run/wave/credit/test_credit.py exists with one class TestWaveCredit, and `uv run pytest tests/module/ticket/run/wave/credit/test_credit.py -n 2` fails only because `hscaffold.module.ticket.run.wave.credit.credit` does not exist yet; `uv run pytest tests/convention -n 2` passes.",
    "interface": "New package `hscaffold.module.ticket.run.wave.credit` (`src/hscaffold/module/ticket/run/wave/credit/__init__.py`, empty but for `from __future__ import annotations`). New module `hscaffold.module.ticket.run.wave.credit.credit`, class `WaveCredit` (no base class; no runnable).\n\n    SHARE: ClassVar[CreditShare] = CreditShare(requests_per_minute=1, tokens_per_minute=0)\n\n    def __init__(self, root: Path, recorder: JournalRecorder, adapter: AiToolAdapter, routing: Optional[AgentRouting] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n\nAttributes: `root`, `recorder`, `adapter`, `routing`, `credit: Optional[CreditCheck]` (the given check, else built at first use), `logger`.\n\nPublic methods, sync first, then async:\n\n    def provider_for(self, kind: AgentKind) -> str\n\nGives `self.routing.provider_for(kind)` when there is a routing, else `adapter.CATALOG_PROVIDER or adapter.ID`.\n\n    def credit_check(self) -> CreditCheck\n\n- Gives the given check, else builds one once and keeps it: `CreditCheck(config.orchestrator.credit)` where `config = TicketFlow(self.root).harness()`, or `CreditCheck(CreditPolicy())` when `<root>/harness.yaml` does not exist or its `orchestrator` section has no `credit`.\n- Raises `SETicketConfigRefused` and `SETicketModuleOff` (of `hscaffold.module.ticket.exception`) as `TicketFlow.harness` does, for a file that exists but cannot be used.\n\n    def give_back(self, grant: CreditGrant) -> None\n\nGives the share back with `credit_check().give_back(grant)`. A `SEError` is logged at WARNING and never raised.\n\n    async def take(self, task_id: str, kind: AgentKind, record: bool = True) -> CreditGrant\n\n- Waits until `credit_check().try_take(self.provider_for(kind), task_id, self.SHARE)` gives a `CreditGrant`, sleeping `credit_check().poll_interval_s` between tries.\n- When `record` is true, each new `CreditWait` (one that differs from the last one recorded) is written with `self.recorder.task_waiting(task_id, wait)`. The wait is cleared with `self.recorder.task_waiting(task_id, None)` once granted, or when the wait is cancelled; the cancellation is then raised again.\n- A `SEJournalError` while recording is logged at WARNING and does not stop the wait.\n- Raises `SECreditGrantInvalidProvider` (of `hscaffold.model.engine.orchestrator.limit.credit.grant.exception`) when the provider is no provider id, and `SETicketConfigRefused` / `SETicketModuleOff` from `credit_check()`.\n\nImports it builds on:\n- `hscaffold.engine.orchestrator.limit.credit.check.CreditCheck` (`try_take`, `give_back`, `poll_interval_s`)\n- `hscaffold.model.engine.orchestrator.limit.credit.share.share.CreditShare`\n- `hscaffold.model.engine.orchestrator.limit.credit.grant.grant.CreditGrant`\n- `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait`\n- `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy`\n- `hscaffold.engine.orchestrator.routing.routing.AgentRouting`\n- `hscaffold.extension.adapter.ai.tool.AiToolAdapter`\n- `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder`, whose new method from K07 is `task_waiting(task_id: str, wait: Optional[CreditWait]) -> RunJournal`\n- `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`\n- `hscaffold.module.ticket.flow.TicketFlow`",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: every agent of a ticket wave takes its credit share, across two sessions, without a 429",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/wave/credit/share/test_share.py",
      "tests/module/ticket/run/wave/credit/share/test_session.py",
      "tests/module/ticket/run/wave/credit/share/test_limit.py",
      "tests/module/ticket/run/wave/credit/share/limited_tool.py"
    ],
    "brief": "Write the behaviour tests of `TicketWave` with the credit check. They cover acceptance criteria 1, 2, 3, 5 and 6 of T9.29.\n\nSpecifications:\n- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09 criteria 1, 2, 5, 6)\n- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md (REQ-T06-22 criteria 1, 2)\n- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md (REQ-T06-16)\n- docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41)\n- docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md (D59: \"The waves of a ticket keep their own retry\")\n- docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md (I-T06-01)\n- docs/specs/05-non-functional/platforms.md\n- docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-07)\n- docs/specs/03-technical/repository-layout.md\n\nThe folder tests/module/ticket/run/wave holds 5 files already, so everything goes into tests/module/ticket/run/wave/credit/share/. Build the waves as tests/module/ticket/run/wave/test_routing.py and test_wave.py do (tests/module/ticket/run/helpers.py, stand_in_worker.py, tool/). Pass `credit=CreditCheck(policy, folder=<shared tmp folder>, poll_interval_s=0.01)` to `TicketWave`. Use no mocks, and run async code through `asyncio.run`.\n\nFiles:\n- test_share.py, class `TestWaveShare`:\n  - every worker the wave starts asks a share of the provider its kind is routed to before it starts: no worker starts while the provider's budget is spent;\n  - the share is given back when the worker ends, whatever the outcome: done, blocked, failed or raising (the credit folder holds no live share after `complete`, see `CreditCheck.shares`);\n  - with `CreditPolicy()` (no `orchestrator.credit`), the wave runs as before and writes nothing in the credit folder (criterion 5);\n  - the journal task shows the `credit-wait` while it waits and none once it runs.\n- test_session.py, class `TestWaveSession`: two waves of two tickets (two roots), each with its own `CreditCheck` on the same credit folder and the same budget, run at once (`asyncio.gather`). They never hold more live shares together than the budget allows, so both draw on one budget held in lock files (criterion 3).\n- limited_tool.py: one class, a stand-in AI tool adapter or worker that counts the agents running at once across every instance (a shared counter in a file or class of the test). It answers with `rate_limited=True` when more run than its limit. Build it on the stand-ins of tests/module/ticket/run/.\n- test_limit.py, class `TestWaveLimit`: given the stand-in limited to half the load of two tickets at once (for example two waves of two tasks each and a limit of two), and a budget of that limit in requests per minute, when both tickets run their waves, then no agent meets a rate-limit answer (criterion 6).\n\nThe tests fail until K10 is done.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.run.wave.wave`, class `TicketWave` (existing, no base). Constructor, with one new keyword argument `credit` before `logger`:\n\n    def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, routing: Optional[AgentRouting] = None, claims: Optional[TicketClaims] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n\nNew attribute: `credit: WaveCredit = WaveCredit(root, recorder, adapter, routing, credit)`.\n\n`async def complete(self, wave: List[PlanTask]) -> None` keeps its signature and its raises: `SETicketRunRebuildNeeded`, `SETicketRunPlanChangeNeeded`, `SETicketRunTaskFailed`.\n\nBehaviour of the private `_worker(task, instruction, record)`:\n- First `grant = await self.credit.take(task.id, AgentKind(task.agent), record)`, before the limit slot (`_slot`).\n- Then the slot and the worker as today.\n- `self.credit.give_back(grant)` runs in a `finally` once the worker ends, whatever the outcome: a hand-off, a block, a failure, an exception or a cancellation.\n- The fix run of an integrated owner (`record=False`) takes and gives back a share too, but writes no journal wait.\n\n`WaveCredit` is the class of `hscaffold.module.ticket.run.wave.credit.credit`:\n- `SHARE: ClassVar[CreditShare] = CreditShare(requests_per_minute=1, tokens_per_minute=0)`\n- `__init__(self, root: Path, recorder: JournalRecorder, adapter: AiToolAdapter, routing: Optional[AgentRouting] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None`\n- `provider_for(self, kind: AgentKind) -> str`: the routing's `provider_for(kind)`, else `adapter.CATALOG_PROVIDER or adapter.ID`.\n- `credit_check(self) -> CreditCheck`: the given check, else one built once from `orchestrator.credit` of `<root>/harness.yaml`, with no budget when that file is missing or has no `credit` key.\n- `give_back(self, grant: CreditGrant) -> None`: never raises a `SEError`.\n- `async take(self, task_id: str, kind: AgentKind, record: bool = True) -> CreditGrant`: waits for a grant and records each new `CreditWait` with `JournalRecorder.task_waiting(task_id, wait)`, cleared with `None` once granted.\n\n`CreditCheck` is `hscaffold.engine.orchestrator.limit.credit.check.CreditCheck(policy: CreditPolicy, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None)`, with `try_take`, `take`, `give_back`, `shares(provider) -> List[CreditGrant]`, `report_rate_limit` and `waiting`.\n\n`CreditPolicy` is `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy` (`budgets: Dict[str, CreditBudget]`, `CreditBudget` with `requests_per_minute: Optional[int]` and `tokens_per_minute: Optional[int]`).\n\nThe journal task's `credit_wait: Optional[CreditWait]` (key `credit-wait`) is the field of `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask`.",
    "done_when": "The four files exist, each test file with one Test class, and `uv run pytest tests/module/ticket/run/wave/credit/share -n 2` fails only because `TicketWave` takes no `credit` argument yet or starts agents without a share; `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.ticket.run.wave.wave`, class `TicketWave` (existing, no base). Constructor, with one new keyword argument `credit` before `logger`:\n\n    def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, routing: Optional[AgentRouting] = None, claims: Optional[TicketClaims] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n\nNew attribute: `credit: WaveCredit = WaveCredit(root, recorder, adapter, routing, credit)`.\n\n`async def complete(self, wave: List[PlanTask]) -> None` keeps its signature and its raises: `SETicketRunRebuildNeeded`, `SETicketRunPlanChangeNeeded`, `SETicketRunTaskFailed`.\n\nBehaviour of the private `_worker(task, instruction, record)`:\n- First `grant = await self.credit.take(task.id, AgentKind(task.agent), record)`, before the limit slot (`_slot`).\n- Then the slot and the worker as today.\n- `self.credit.give_back(grant)` runs in a `finally` once the worker ends, whatever the outcome: a hand-off, a block, a failure, an exception or a cancellation.\n- The fix run of an integrated owner (`record=False`) takes and gives back a share too, but writes no journal wait.\n\n`WaveCredit` is the class of `hscaffold.module.ticket.run.wave.credit.credit`:\n- `SHARE: ClassVar[CreditShare] = CreditShare(requests_per_minute=1, tokens_per_minute=0)`\n- `__init__(self, root: Path, recorder: JournalRecorder, adapter: AiToolAdapter, routing: Optional[AgentRouting] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None`\n- `provider_for(self, kind: AgentKind) -> str`: the routing's `provider_for(kind)`, else `adapter.CATALOG_PROVIDER or adapter.ID`.\n- `credit_check(self) -> CreditCheck`: the given check, else one built once from `orchestrator.credit` of `<root>/harness.yaml`, with no budget when that file is missing or has no `credit` key.\n- `give_back(self, grant: CreditGrant) -> None`: never raises a `SEError`.\n- `async take(self, task_id: str, kind: AgentKind, record: bool = True) -> CreditGrant`: waits for a grant and records each new `CreditWait` with `JournalRecorder.task_waiting(task_id, wait)`, cleared with `None` once granted.\n\n`CreditCheck` is `hscaffold.engine.orchestrator.limit.credit.check.CreditCheck(policy: CreditPolicy, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None)`, with `try_take`, `take`, `give_back`, `shares(provider) -> List[CreditGrant]`, `report_rate_limit` and `waiting`.\n\n`CreditPolicy` is `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy` (`budgets: Dict[str, CreditBudget]`, `CreditBudget` with `requests_per_minute: Optional[int]` and `tokens_per_minute: Optional[int]`).\n\nThe journal task's `credit_wait: Optional[CreditWait]` (key `credit-wait`) is the field of `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "The journal task model holds the credit wait of its agent",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/run/journal/task/task.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py",
      "src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py"
    ],
    "brief": "Add the optional field `credit_wait` to the journal task model `JournalTask`, with its validator and its exception. The run journal can then say that the agent of a task waits for credit, with its provider and why, for the progress report (REQ-T06-09 criterion 5, D41, S-F5-01).\n\nSpecifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09), docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41), docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md (S-F5-01), docs/specs/03-technical/repository-layout.md.\n\nFollow AGENT.md \"Pydantic models\" and \"Exceptions\":\n- the model imports only `hscaffold.model` and `hscaffold.core.exception` and never logs;\n- the field has a `Field(description=...)`;\n- the validator is `validate_credit_wait`, `mode=\"before\"`, with no `@classmethod`;\n- the new exception goes in name order in `journal_task_exceptions.py` and in the sorted `__all__` of the package;\n- list the field under `Attributes:` of the class docstring;\n- the message has one sentence per line, the first ending with `# noqa: E501`.\n\nThe tests are tests/model/engine/orchestrator/run/journal/task/test_credit.py (K01). Every existing test of the journal must keep passing, so `credit_wait` defaults to `None` and is left out when dumped with `exclude_none`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.run.journal.task.task`, class `JournalTask(BaseModel)` (existing, `extra=\"forbid\"`, `frozen=True`, `validate_default=True`, kebab-case aliases through its alias generator, `validate_by_alias=True`, `validate_by_name=False`, `serialize_by_alias=True`). New field, after `shaping`:\n\n    credit_wait: Optional[CreditWait] = Field(default=None, description=\"The credit the agent of the task waits for, with its provider and why, None when it waits for none.\")\n\nIts key in `state.json` is `credit-wait`. `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait` (fields `task: str`, `provider: str`, `reason: CreditWaitReason`, `until: Optional[datetime]`, property `summary -> str`), its reasons in `hscaffold.model.engine.orchestrator.limit.credit.wait.enums.CreditWaitReason` (`RATE_LIMITED` = `rate-limited`, `REQUESTS_SPENT`, `TOKENS_SPENT`).\n\nNew validator:\n\n    @field_validator(\"credit_wait\", mode=\"before\")\n    def validate_credit_wait(cls, value: JsonValue) -> Optional[CreditWait]\n\n- `None` gives `None`; a `CreditWait` is returned as it is.\n- A mapping is validated with `CreditWait.model_validate`.\n- Raises `SEJournalTaskInvalidCreditWait`, from the cause when there is one: any other type (a bool, number or string included), or a mapping that `CreditWait` refuses (a `SEInvalidModelException` or a pydantic `ValidationError`).\n- Message: `Invalid credit wait: {value!r}.` then `Must be a credit wait with its task, provider and reason.`\n\nNew exception in `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`:\n\n    class SEJournalTaskInvalidCreditWait(SEInvalidJournalTaskException)\n\nIt is built like its siblings, with two positional strings (cause, action), and placed in name order after `SEInvalidJournalTaskException`. It is re-exported in the sorted `__all__` of `hscaffold.model.engine.orchestrator.run.journal.task.exception`.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/run/journal -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/model/engine/orchestrator/run/journal` and `uv run ruff check src/hscaffold/model/engine/orchestrator/run/journal` report nothing.",
    "interface": "Module `hscaffold.model.engine.orchestrator.run.journal.task.task`, class `JournalTask(BaseModel)` (existing, `extra=\"forbid\"`, `frozen=True`, `validate_default=True`, kebab-case aliases through its alias generator, `validate_by_alias=True`, `validate_by_name=False`, `serialize_by_alias=True`). New field, after `shaping`:\n\n    credit_wait: Optional[CreditWait] = Field(default=None, description=\"The credit the agent of the task waits for, with its provider and why, None when it waits for none.\")\n\nIts key in `state.json` is `credit-wait`. `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait` (fields `task: str`, `provider: str`, `reason: CreditWaitReason`, `until: Optional[datetime]`, property `summary -> str`), its reasons in `hscaffold.model.engine.orchestrator.limit.credit.wait.enums.CreditWaitReason` (`RATE_LIMITED` = `rate-limited`, `REQUESTS_SPENT`, `TOKENS_SPENT`).\n\nNew validator:\n\n    @field_validator(\"credit_wait\", mode=\"before\")\n    def validate_credit_wait(cls, value: JsonValue) -> Optional[CreditWait]\n\n- `None` gives `None`; a `CreditWait` is returned as it is.\n- A mapping is validated with `CreditWait.model_validate`.\n- Raises `SEJournalTaskInvalidCreditWait`, from the cause when there is one: any other type (a bool, number or string included), or a mapping that `CreditWait` refuses (a `SEInvalidModelException` or a pydantic `ValidationError`).\n- Message: `Invalid credit wait: {value!r}.` then `Must be a credit wait with its task, provider and reason.`\n\nNew exception in `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`:\n\n    class SEJournalTaskInvalidCreditWait(SEInvalidJournalTaskException)\n\nIt is built like its siblings, with two positional strings (cause, action), and placed in name order after `SEInvalidJournalTaskException`. It is re-exported in the sorted `__all__` of `hscaffold.model.engine.orchestrator.run.journal.task.exception`.",
    "wave": 2
  },
  {
    "id": "K07",
    "title": "The journal recorder records and clears the credit wait of a task",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K06"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/journal/journal.py"
    ],
    "brief": "Add `JournalRecorder.task_waiting` to the run journal recorder. It records, or clears, the credit wait of a task whose agent waits for its credit share before it starts. Make the task that `task_started` and `task_ended` write hold no credit wait. A watch in another process then shows the wait from `state.json` (REQ-T06-09 criterion 5, D41, S-F5-01).\n\nSpecifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09), docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41), docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md (S-F5-01), docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-07), docs/specs/03-technical/repository-layout.md.\n\nReuse the private helpers of the class (`_load`, `_find`, `_refuse_integrated`, `_refuse`, `_commit`, `_build_task`). If `_build_task` needs a `credit_wait` argument, add it as an optional keyword defaulting to `None`.\n\nFollow AGENT.md:\n- Google docstring with `Args:`, `Returns:`, `Raises:`;\n- INFO for what was recorded, ERROR just before each raise;\n- lazy log arguments;\n- the new public method goes under \"Publicly Exposed Methods\", after `task_ended`.\n\nThe tests are tests/engine/orchestrator/run/journal/journal/test_credit.py (K02). Every existing test of tests/engine/orchestrator/run/journal must keep passing.\n\nInterface (the tests and the code meet on it): Model (from K06): `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask` gains `credit_wait: Optional[CreditWait] = Field(default=None, ...)`, key `credit-wait`. Its validator `validate_credit_wait(cls, value: JsonValue) -> Optional[CreditWait]` raises `SEJournalTaskInvalidCreditWait(SEInvalidJournalTaskException)`, re-exported by `hscaffold.model.engine.orchestrator.run.journal.task.exception`. `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait` (`task`, `provider`, `reason: CreditWaitReason`, `until: Optional[datetime]`, property `summary`).\n\nModule `hscaffold.engine.orchestrator.run.journal.journal`, class `JournalRecorder` (existing). New public method, after `task_ended` and before `task_integrated`:\n\n    def task_waiting(self, task_id: str, wait: Optional[CreditWait]) -> RunJournal\n\n- Records `wait` as the `credit_wait` of a task that is not running and not integrated, or clears it when `wait` is `None`.\n- Keeps every other field of the task: state, digest, started, ended, handoff, tool, definition, shaping.\n- Saves the journal and returns the saved journal.\n- Logs at INFO what it recorded, and at ERROR before each raise.\n\nRaises, all from `hscaffold.engine.orchestrator.run.journal.exception`:\n- `SEJournalMissing`: there is no journal.\n- `SEJournalUnknownTask`: the id is not in the journal.\n- `SEJournalTaskIntegrated`: the task is integrated.\n- `SEJournalTransitionRefused`: the task is running.\n- `SEJournalUnreadable` / `SEJournalUnwritable`: the journal cannot be read or written.\n\n`task_started(task_id, tool=None)` and `task_ended(task_id, state, handoff=None, shaping=None)` keep their signatures. The task they write holds no credit wait (`credit_wait` is `None`).",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/journal -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/engine/orchestrator/run/journal` and `uv run ruff check src/hscaffold/engine/orchestrator/run/journal` report nothing.",
    "interface": "Model (from K06): `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask` gains `credit_wait: Optional[CreditWait] = Field(default=None, ...)`, key `credit-wait`. Its validator `validate_credit_wait(cls, value: JsonValue) -> Optional[CreditWait]` raises `SEJournalTaskInvalidCreditWait(SEInvalidJournalTaskException)`, re-exported by `hscaffold.model.engine.orchestrator.run.journal.task.exception`. `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait` (`task`, `provider`, `reason: CreditWaitReason`, `until: Optional[datetime]`, property `summary`).\n\nModule `hscaffold.engine.orchestrator.run.journal.journal`, class `JournalRecorder` (existing). New public method, after `task_ended` and before `task_integrated`:\n\n    def task_waiting(self, task_id: str, wait: Optional[CreditWait]) -> RunJournal\n\n- Records `wait` as the `credit_wait` of a task that is not running and not integrated, or clears it when `wait` is `None`.\n- Keeps every other field of the task: state, digest, started, ended, handoff, tool, definition, shaping.\n- Saves the journal and returns the saved journal.\n- Logs at INFO what it recorded, and at ERROR before each raise.\n\nRaises, all from `hscaffold.engine.orchestrator.run.journal.exception`:\n- `SEJournalMissing`: there is no journal.\n- `SEJournalUnknownTask`: the id is not in the journal.\n- `SEJournalTaskIntegrated`: the task is integrated.\n- `SEJournalTransitionRefused`: the task is running.\n- `SEJournalUnreadable` / `SEJournalUnwritable`: the journal cannot be read or written.\n\n`task_started(task_id, tool=None)` and `task_ended(task_id, state, handoff=None, shaping=None)` keep their signatures. The task they write holds no credit wait (`credit_wait` is `None`).",
    "wave": 3
  },
  {
    "id": "K08",
    "title": "The progress source shows an agent waiting for credit, with its provider and why",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K06"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py"
    ],
    "brief": "Change the progress source of a run's journal, `JournalProgressSource`. When the line of an agent whose task is not running and has not failed holds a credit wait in the journal, the line shows `waiting` state with the wait's summary as what it does. The progress report then shows a wave agent waiting for credit, with its provider and why: acceptance criterion 4 (REQ-T06-09 criterion 5, D41, S-F5-01).\n\nSpecifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09), docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41), docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md (S-F5-01), docs/specs/03-technical/repository-layout.md.\n\nKeep the `match` on the task state. Read the entry with `journal.task(task.id)`. Add a DEBUG log of the decision, and update the docstrings: say under `Notes:` of the class that a waiting agent shows its credit wait. The source still reads only the journal and costs no model call.\n\nThe tests are tests/engine/orchestrator/run/progress/source/journal/test_credit.py (K03). The existing tests of that folder (test_journal.py, held by T9.30, unchanged here) must keep passing.\n\nInterface (the tests and the code meet on it): Model (from K06): `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask` gains `credit_wait: Optional[CreditWait] = None` (key `credit-wait`), where `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait`, whose property `summary -> str` gives one of:\n- `waiting for credit: {provider}, rate limited until {until:%H:%M:%S} UTC`\n- `waiting for credit: {provider}, requests per minute spent`\n- `waiting for credit: {provider}, tokens per minute spent`\n\nRecorder (from K07): `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder.task_waiting(self, task_id: str, wait: Optional[CreditWait]) -> RunJournal` records or clears the wait of a task that is not running.\n\nModule `hscaffold.engine.orchestrator.run.progress.source.journal.journal`, class `JournalProgressSource(ProgressSource)` (existing, public `read() -> RunSnapshot`, `evidence()`, `status()`, unchanged signatures). Change to the line of a task's agent (private `_line(self, journal: RunJournal, task: PlanTask) -> ProgressAgentLine`):\n- state `running`: `AgentLineState.RUNNING`, `doing` = the task's title (unchanged).\n- state `failed`: `AgentLineState.FAILED`, `doing` = `FAILED_TEXT` (`failed`), unchanged.\n- any other state whose journal entry holds a `credit_wait`: `AgentLineState.WAITING`, `doing` = `entry.credit_wait.summary`.\n- any other state with no credit wait: `AgentLineState.WAITING`, `doing` = `WAITING_TEXT` (`waiting`), unchanged.\n\nThe `task_id`, `agent`, `tier` and `result` of the line are unchanged.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/progress -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/engine/orchestrator/run/progress` and `uv run ruff check src/hscaffold/engine/orchestrator/run/progress` report nothing.",
    "interface": "Model (from K06): `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask` gains `credit_wait: Optional[CreditWait] = None` (key `credit-wait`), where `CreditWait` is `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait`, whose property `summary -> str` gives one of:\n- `waiting for credit: {provider}, rate limited until {until:%H:%M:%S} UTC`\n- `waiting for credit: {provider}, requests per minute spent`\n- `waiting for credit: {provider}, tokens per minute spent`\n\nRecorder (from K07): `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder.task_waiting(self, task_id: str, wait: Optional[CreditWait]) -> RunJournal` records or clears the wait of a task that is not running.\n\nModule `hscaffold.engine.orchestrator.run.progress.source.journal.journal`, class `JournalProgressSource(ProgressSource)` (existing, public `read() -> RunSnapshot`, `evidence()`, `status()`, unchanged signatures). Change to the line of a task's agent (private `_line(self, journal: RunJournal, task: PlanTask) -> ProgressAgentLine`):\n- state `running`: `AgentLineState.RUNNING`, `doing` = the task's title (unchanged).\n- state `failed`: `AgentLineState.FAILED`, `doing` = `FAILED_TEXT` (`failed`), unchanged.\n- any other state whose journal entry holds a `credit_wait`: `AgentLineState.WAITING`, `doing` = `entry.credit_wait.summary`.\n- any other state with no credit wait: `AgentLineState.WAITING`, `doing` = `WAITING_TEXT` (`waiting`), unchanged.\n\nThe `task_id`, `agent`, `tier` and `result` of the line are unchanged.",
    "wave": 3
  },
  {
    "id": "K09",
    "title": "WaveCredit: the credit share of one wave agent",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K07"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/wave/credit/__init__.py",
      "src/hscaffold/module/ticket/run/wave/credit/credit.py"
    ],
    "brief": "Create the class `WaveCredit` in the new package `hscaffold.module.ticket.run.wave.credit`. It takes the credit share of an agent a ticket wave is about to start, from the one credit check every session of the machine shares (T5.14, `CreditCheck`). It gives the share back, and records in the run journal that the agent waits for credit, with its provider and why.\n\nSpecifications:\n- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09 criteria 1, 2, 5, 6)\n- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md (REQ-T06-22 criteria 1, 2: the share is one request and no tokens, taken as the one-off call `OneShotAgent._ask` takes its share)\n- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md (REQ-T06-16: each provider has its own budget)\n- docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41)\n- docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md (D59)\n- docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-07: a failure is never silent)\n- docs/specs/03-technical/repository-layout.md\n\nModel it on `OneShotAgent._ask` and `_give_back` of src/hscaffold/engine/orchestrator/run/agent/call/call.py.\n- **A running agent is never stopped.**\n- No throttle slot is taken: the TICKET assumption is no machine-throttle slot.\n- No rate-limit answer is reported.\n- Build the check lazily, never in `__init__` (no I/O in a constructor).\n\nFollow AGENT.md:\n- one class in the file;\n- `ClassVar` constants above `__init__`;\n- the two banners with sync methods before async ones;\n- Google docstrings with `Attributes:` listing `SHARE` and every attribute;\n- the logger last and stored by the class;\n- lazy logs (DEBUG for each wait, INFO for a grant, WARNING for a recovered failure, ERROR before a raise);\n- `Optional`/`Union` from `typing`, never `|`, `Any` or `object`;\n- `match`/`case` on the outcome of `try_take` (`CreditGrant()` / `CreditWait()`).\n\nThe tests are tests/module/ticket/run/wave/credit/test_credit.py (K04).\n\nInterface (the tests and the code meet on it): New package `hscaffold.module.ticket.run.wave.credit` (`src/hscaffold/module/ticket/run/wave/credit/__init__.py`, empty but for `from __future__ import annotations`). New module `hscaffold.module.ticket.run.wave.credit.credit`, class `WaveCredit` (no base class; no runnable).\n\n    SHARE: ClassVar[CreditShare] = CreditShare(requests_per_minute=1, tokens_per_minute=0)\n\n    def __init__(self, root: Path, recorder: JournalRecorder, adapter: AiToolAdapter, routing: Optional[AgentRouting] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n\nAttributes: `root`, `recorder`, `adapter`, `routing`, `credit: Optional[CreditCheck]` (the given check, else built at first use), `logger`.\n\nPublic methods, sync first, then async:\n\n    def provider_for(self, kind: AgentKind) -> str\n\nGives `self.routing.provider_for(kind)` when there is a routing, else `adapter.CATALOG_PROVIDER or adapter.ID`.\n\n    def credit_check(self) -> CreditCheck\n\n- Gives the given check, else builds one once and keeps it: `CreditCheck(config.orchestrator.credit)` where `config = TicketFlow(self.root).harness()`, or `CreditCheck(CreditPolicy())` when `<root>/harness.yaml` does not exist or its `orchestrator` section has no `credit`.\n- Raises `SETicketConfigRefused` and `SETicketModuleOff` (of `hscaffold.module.ticket.exception`) as `TicketFlow.harness` does, for a file that exists but cannot be used.\n\n    def give_back(self, grant: CreditGrant) -> None\n\nGives the share back with `credit_check().give_back(grant)`. A `SEError` is logged at WARNING and never raised.\n\n    async def take(self, task_id: str, kind: AgentKind, record: bool = True) -> CreditGrant\n\n- Waits until `credit_check().try_take(self.provider_for(kind), task_id, self.SHARE)` gives a `CreditGrant`, sleeping `credit_check().poll_interval_s` between tries.\n- When `record` is true, each new `CreditWait` (one that differs from the last one recorded) is written with `self.recorder.task_waiting(task_id, wait)`. The wait is cleared with `self.recorder.task_waiting(task_id, None)` once granted, or when the wait is cancelled; the cancellation is then raised again.\n- A `SEJournalError` while recording is logged at WARNING and does not stop the wait.\n- Raises `SECreditGrantInvalidProvider` (of `hscaffold.model.engine.orchestrator.limit.credit.grant.exception`) when the provider is no provider id, and `SETicketConfigRefused` / `SETicketModuleOff` from `credit_check()`.\n\nImports it builds on:\n- `hscaffold.engine.orchestrator.limit.credit.check.CreditCheck` (`try_take`, `give_back`, `poll_interval_s`)\n- `hscaffold.model.engine.orchestrator.limit.credit.share.share.CreditShare`\n- `hscaffold.model.engine.orchestrator.limit.credit.grant.grant.CreditGrant`\n- `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait`\n- `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy`\n- `hscaffold.engine.orchestrator.routing.routing.AgentRouting`\n- `hscaffold.extension.adapter.ai.tool.AiToolAdapter`\n- `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder`, whose new method from K07 is `task_waiting(task_id: str, wait: Optional[CreditWait]) -> RunJournal`\n- `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`\n- `hscaffold.module.ticket.flow.TicketFlow`",
    "done_when": "`uv run pytest tests/module/ticket/run/wave/credit/test_credit.py -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/module/ticket/run/wave` and `uv run ruff check src/hscaffold/module/ticket/run/wave` report nothing.",
    "interface": "New package `hscaffold.module.ticket.run.wave.credit` (`src/hscaffold/module/ticket/run/wave/credit/__init__.py`, empty but for `from __future__ import annotations`). New module `hscaffold.module.ticket.run.wave.credit.credit`, class `WaveCredit` (no base class; no runnable).\n\n    SHARE: ClassVar[CreditShare] = CreditShare(requests_per_minute=1, tokens_per_minute=0)\n\n    def __init__(self, root: Path, recorder: JournalRecorder, adapter: AiToolAdapter, routing: Optional[AgentRouting] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n\nAttributes: `root`, `recorder`, `adapter`, `routing`, `credit: Optional[CreditCheck]` (the given check, else built at first use), `logger`.\n\nPublic methods, sync first, then async:\n\n    def provider_for(self, kind: AgentKind) -> str\n\nGives `self.routing.provider_for(kind)` when there is a routing, else `adapter.CATALOG_PROVIDER or adapter.ID`.\n\n    def credit_check(self) -> CreditCheck\n\n- Gives the given check, else builds one once and keeps it: `CreditCheck(config.orchestrator.credit)` where `config = TicketFlow(self.root).harness()`, or `CreditCheck(CreditPolicy())` when `<root>/harness.yaml` does not exist or its `orchestrator` section has no `credit`.\n- Raises `SETicketConfigRefused` and `SETicketModuleOff` (of `hscaffold.module.ticket.exception`) as `TicketFlow.harness` does, for a file that exists but cannot be used.\n\n    def give_back(self, grant: CreditGrant) -> None\n\nGives the share back with `credit_check().give_back(grant)`. A `SEError` is logged at WARNING and never raised.\n\n    async def take(self, task_id: str, kind: AgentKind, record: bool = True) -> CreditGrant\n\n- Waits until `credit_check().try_take(self.provider_for(kind), task_id, self.SHARE)` gives a `CreditGrant`, sleeping `credit_check().poll_interval_s` between tries.\n- When `record` is true, each new `CreditWait` (one that differs from the last one recorded) is written with `self.recorder.task_waiting(task_id, wait)`. The wait is cleared with `self.recorder.task_waiting(task_id, None)` once granted, or when the wait is cancelled; the cancellation is then raised again.\n- A `SEJournalError` while recording is logged at WARNING and does not stop the wait.\n- Raises `SECreditGrantInvalidProvider` (of `hscaffold.model.engine.orchestrator.limit.credit.grant.exception`) when the provider is no provider id, and `SETicketConfigRefused` / `SETicketModuleOff` from `credit_check()`.\n\nImports it builds on:\n- `hscaffold.engine.orchestrator.limit.credit.check.CreditCheck` (`try_take`, `give_back`, `poll_interval_s`)\n- `hscaffold.model.engine.orchestrator.limit.credit.share.share.CreditShare`\n- `hscaffold.model.engine.orchestrator.limit.credit.grant.grant.CreditGrant`\n- `hscaffold.model.engine.orchestrator.limit.credit.wait.wait.CreditWait`\n- `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy`\n- `hscaffold.engine.orchestrator.routing.routing.AgentRouting`\n- `hscaffold.extension.adapter.ai.tool.AiToolAdapter`\n- `hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder`, whose new method from K07 is `task_waiting(task_id: str, wait: Optional[CreditWait]) -> RunJournal`\n- `hscaffold.model.extension.adapter.ai.run.enums.AgentKind`\n- `hscaffold.module.ticket.flow.TicketFlow`",
    "wave": 4
  },
  {
    "id": "K10",
    "title": "Every agent a ticket wave starts waits for its credit share and gives it back",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/wave/wave.py"
    ],
    "brief": "Make `TicketWave` take the credit share of each agent before it starts and give it back once the agent ends, whatever the outcome, through `WaveCredit` (K09). This delivers acceptance criteria 1, 2, 3, 5 and 6 of T9.29.\n\nSpecifications:\n- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09 criteria 1, 2, 5, 6)\n- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md (REQ-T06-22 criteria 1, 2)\n- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md (REQ-T06-16)\n- docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41)\n- docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md (D59: the waves keep their own retry)\n- docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md (I-T06-01)\n- docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-07)\n- docs/specs/03-technical/repository-layout.md\n\nConstraints:\n- `TicketRun` (src/hscaffold/module/ticket/run/run.py) is held by ticket T9.30 and is not changed. It keeps building `TicketWave` with its ten positional arguments, so `credit` is a keyword argument with a default, and the wave builds its check from `harness.yaml` when none is given.\n- Leave `run/worker/` and the review fixer unchanged.\n- Keep the rule of the class's `Notes:`: the count of running workers is read and raised with no `await` between.\n- Document the new argument and attribute, and the order (credit share, then the slot) under `Notes:`.\n\nThe tests are tests/module/ticket/run/wave/credit/share/ (K05). Every existing test of tests/module/ticket/run must keep passing unchanged: with no budget, the check grants at once without touching the disk.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.run.wave.wave`, class `TicketWave` (existing, no base). Constructor, with one new keyword argument `credit` before `logger`:\n\n    def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, routing: Optional[AgentRouting] = None, claims: Optional[TicketClaims] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n\nNew attribute: `credit: WaveCredit = WaveCredit(root, recorder, adapter, routing, credit)`.\n\n`async def complete(self, wave: List[PlanTask]) -> None` keeps its signature and its raises: `SETicketRunRebuildNeeded`, `SETicketRunPlanChangeNeeded`, `SETicketRunTaskFailed`.\n\nBehaviour of the private `_worker(task, instruction, record)`:\n- First `grant = await self.credit.take(task.id, AgentKind(task.agent), record)`, before the limit slot (`_slot`).\n- Then the slot and the worker as today.\n- `self.credit.give_back(grant)` runs in a `finally` once the worker ends, whatever the outcome: a hand-off, a block, a failure, an exception or a cancellation.\n- The fix run of an integrated owner (`record=False`) takes and gives back a share too, but writes no journal wait.\n\n`WaveCredit` is the class of `hscaffold.module.ticket.run.wave.credit.credit`:\n- `SHARE: ClassVar[CreditShare] = CreditShare(requests_per_minute=1, tokens_per_minute=0)`\n- `__init__(self, root: Path, recorder: JournalRecorder, adapter: AiToolAdapter, routing: Optional[AgentRouting] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None`\n- `provider_for(self, kind: AgentKind) -> str`: the routing's `provider_for(kind)`, else `adapter.CATALOG_PROVIDER or adapter.ID`.\n- `credit_check(self) -> CreditCheck`: the given check, else one built once from `orchestrator.credit` of `<root>/harness.yaml`, with no budget when that file is missing or has no `credit` key.\n- `give_back(self, grant: CreditGrant) -> None`: never raises a `SEError`.\n- `async take(self, task_id: str, kind: AgentKind, record: bool = True) -> CreditGrant`: waits for a grant and records each new `CreditWait` with `JournalRecorder.task_waiting(task_id, wait)`, cleared with `None` once granted.\n\n`CreditCheck` is `hscaffold.engine.orchestrator.limit.credit.check.CreditCheck(policy: CreditPolicy, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None)`, with `try_take`, `take`, `give_back`, `shares(provider) -> List[CreditGrant]`, `report_rate_limit` and `waiting`.\n\n`CreditPolicy` is `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy` (`budgets: Dict[str, CreditBudget]`, `CreditBudget` with `requests_per_minute: Optional[int]` and `tokens_per_minute: Optional[int]`).\n\nThe journal task's `credit_wait: Optional[CreditWait]` (key `credit-wait`) is the field of `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask`.",
    "done_when": "`uv run pytest tests/module/ticket/run -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/module/ticket/run` and `uv run ruff check src/hscaffold/module/ticket/run` report nothing.",
    "interface": "Module `hscaffold.module.ticket.run.wave.wave`, class `TicketWave` (existing, no base). Constructor, with one new keyword argument `credit` before `logger`:\n\n    def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, routing: Optional[AgentRouting] = None, claims: Optional[TicketClaims] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None\n\nNew attribute: `credit: WaveCredit = WaveCredit(root, recorder, adapter, routing, credit)`.\n\n`async def complete(self, wave: List[PlanTask]) -> None` keeps its signature and its raises: `SETicketRunRebuildNeeded`, `SETicketRunPlanChangeNeeded`, `SETicketRunTaskFailed`.\n\nBehaviour of the private `_worker(task, instruction, record)`:\n- First `grant = await self.credit.take(task.id, AgentKind(task.agent), record)`, before the limit slot (`_slot`).\n- Then the slot and the worker as today.\n- `self.credit.give_back(grant)` runs in a `finally` once the worker ends, whatever the outcome: a hand-off, a block, a failure, an exception or a cancellation.\n- The fix run of an integrated owner (`record=False`) takes and gives back a share too, but writes no journal wait.\n\n`WaveCredit` is the class of `hscaffold.module.ticket.run.wave.credit.credit`:\n- `SHARE: ClassVar[CreditShare] = CreditShare(requests_per_minute=1, tokens_per_minute=0)`\n- `__init__(self, root: Path, recorder: JournalRecorder, adapter: AiToolAdapter, routing: Optional[AgentRouting] = None, credit: Optional[CreditCheck] = None, logger: Optional[Logger] = None) -> None`\n- `provider_for(self, kind: AgentKind) -> str`: the routing's `provider_for(kind)`, else `adapter.CATALOG_PROVIDER or adapter.ID`.\n- `credit_check(self) -> CreditCheck`: the given check, else one built once from `orchestrator.credit` of `<root>/harness.yaml`, with no budget when that file is missing or has no `credit` key.\n- `give_back(self, grant: CreditGrant) -> None`: never raises a `SEError`.\n- `async take(self, task_id: str, kind: AgentKind, record: bool = True) -> CreditGrant`: waits for a grant and records each new `CreditWait` with `JournalRecorder.task_waiting(task_id, wait)`, cleared with `None` once granted.\n\n`CreditCheck` is `hscaffold.engine.orchestrator.limit.credit.check.CreditCheck(policy: CreditPolicy, folder: Optional[Path] = None, clock: Optional[Callable[[], datetime]] = None, poll_interval_s: Optional[float] = None, logger: Optional[Logger] = None)`, with `try_take`, `take`, `give_back`, `shares(provider) -> List[CreditGrant]`, `report_rate_limit` and `waiting`.\n\n`CreditPolicy` is `hscaffold.model.engine.orchestrator.limit.credit.policy.policy.CreditPolicy` (`budgets: Dict[str, CreditBudget]`, `CreditBudget` with `requests_per_minute: Optional[int]` and `tokens_per_minute: Optional[int]`).\n\nThe journal task's `credit_wait: Optional[CreditWait]` (key `credit-wait`) is the field of `hscaffold.model.engine.orchestrator.run.journal.task.task.JournalTask`.",
    "wave": 5
  },
  {
    "id": "K11",
    "title": "READMEs: the wave's credit share, the journal's credit wait and the report line",
    "agent": "doc-writer",
    "depends_on": [
      "K06",
      "K07",
      "K08",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/engine/orchestrator/README.md",
      "src/hscaffold/model/engine/orchestrator/run/journal/README.md"
    ],
    "brief": "Update the READMEs of the folders whose code T9.29 changes (TKT-29), following the `readme` skill (.claude/skills/readme/): the root README's shape, prose on how it works, and the Mermaid diagram updated. **Draw no graph and touch no `.graphify/` folder.**\n\nSpecifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md (REQ-T06-09), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md (REQ-T06-22), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md (REQ-T06-16), docs/specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md (D41), docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md (D59), docs/specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md (S-F5-01), docs/specs/03-technical/repository-layout.md.\n\nWhat each README says:\n- src/hscaffold/module/ticket/README.md: a wave takes the credit share of each agent (one request, no tokens, from the provider its kind is routed to) through `WaveCredit` of `run/wave/credit/credit.py`, before the limit slot. It gives the share back whatever the outcome. Without `orchestrator.credit` nothing changes until a rate-limit hold. Two sessions draw on one budget held in lock files.\n- src/hscaffold/engine/orchestrator/README.md: `JournalRecorder.task_waiting` records the credit wait in `state.json` (`credit-wait`), and the journal progress source shows `waiting for credit: <provider>, <why>` on the line of a waiting agent.\n- src/hscaffold/model/engine/orchestrator/run/journal/README.md: the new `credit_wait` field of `JournalTask` and its exception `SEJournalTaskInvalidCreditWait`.\n\nThe first two READMEs are also held by open ticket T9.30. Change only the parts about this ticket, so the two tickets' edits merge.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/run/journal` print nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
