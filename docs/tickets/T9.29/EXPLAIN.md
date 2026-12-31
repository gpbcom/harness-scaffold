# 🎫 T9.29: Every agent of a ticket wave takes its credit share

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Every agent that a ticket wave starts now waits for its share of the provider's budget (one request, no tokens) before it starts, and gives it back when it ends, whatever the outcome.
- Two sessions on the same machine draw on the same budget, so together they do not go past it.
- While an agent waits, the progress report shows `waiting for credit: <provider>, <why>` instead of `waiting`.
- With no `orchestrator.credit` in `harness.yaml`, no budget is taken and nothing is written for credit. Only a rate-limit hold reported by another caller holds new agents.

## 🏗️ How it works

1. **The wave builds its credit helper:** `TicketWave` accepts an optional `CreditCheck` and creates one `WaveCredit` for its agents, in [`src/hscaffold/module/ticket/run/wave/wave.py:146`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L146).
2. **A worker asks for its share before its slot:** `_worker` reads the agent kind of the task and awaits `take`, in [`src/hscaffold/module/ticket/run/wave/wave.py:439-440`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L439-L440).
3. **The check is built at first use:** with no check given, the policy comes from `orchestrator.credit` of `harness.yaml`, else it has no budget, in [`src/hscaffold/module/ticket/run/wave/credit/credit.py:109-131`](../../../src/hscaffold/module/ticket/run/wave/credit/credit.py#L109-L131).
4. **The provider is chosen:** the routed tool's provider, else the adapter's catalogue provider or its ID, in [`src/hscaffold/module/ticket/run/wave/credit/credit.py:94-107`](../../../src/hscaffold/module/ticket/run/wave/credit/credit.py#L94-L107).
5. **The agent waits:** `take` tries for the share, records each new wait, sleeps for the check's poll interval and tries again, in [`src/hscaffold/module/ticket/run/wave/credit/credit.py:168-183`](../../../src/hscaffold/module/ticket/run/wave/credit/credit.py#L168-L183). A provider with no budget and no hold is granted without touching the disk, in [`src/hscaffold/engine/orchestrator/limit/credit/check.py:235-238`](../../../src/hscaffold/engine/orchestrator/limit/credit/check.py#L235-L238).
6. **The wait reaches the journal:** `task_waiting` writes it as `credit-wait` in `state.json`, and refuses a running or integrated task, in [`src/hscaffold/engine/orchestrator/run/journal/journal.py:789`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L789). A journal that cannot be written is only a `WARNING`, in [`src/hscaffold/module/ticket/run/wave/credit/credit.py:83-88`](../../../src/hscaffold/module/ticket/run/wave/credit/credit.py#L83-L88).
7. **The report reads it:** for a task that neither runs nor failed, the journal progress source shows the wait's summary, in [`src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py:245-250`](../../../src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py#L245-L250). The text itself comes from [`src/hscaffold/model/engine/orchestrator/limit/credit/wait/wait.py:168`](../../../src/hscaffold/model/engine/orchestrator/limit/credit/wait/wait.py#L168).
8. **The wait is cleared:** a `finally` in `take` clears a recorded wait on a grant, an error or a cancellation, in [`src/hscaffold/module/ticket/run/wave/credit/credit.py:184-186`](../../../src/hscaffold/module/ticket/run/wave/credit/credit.py#L184-L186).
9. **The agent takes a slot and runs:** then the existing limit of agents applies, and the worker runs, in [`src/hscaffold/module/ticket/run/wave/wave.py:441-456`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L441-L456).
10. **The share goes back:** the outer `finally` calls `give_back`, in [`src/hscaffold/module/ticket/run/wave/wave.py:457-458`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L457-L458). A share that cannot be given back is a `WARNING` and never raised, in [`src/hscaffold/module/ticket/run/wave/credit/credit.py:133-147`](../../../src/hscaffold/module/ticket/run/wave/credit/credit.py#L133-L147).

```mermaid
sequenceDiagram
  participant W as TicketWave
  participant C as WaveCredit
  participant K as CreditCheck
  participant J as JournalRecorder
  participant R as Progress report
  W->>C: take(task, kind)
  loop until granted
    C->>K: try_take(provider, task, share)
    K-->>C: CreditWait
    C->>J: task_waiting(task, wait), once per new wait
    R->>J: reads credit-wait
  end
  K-->>C: CreditGrant
  C->>J: task_waiting(task, None), if a wait was recorded
  W->>W: take a slot, run the worker
  W->>C: give_back(grant)
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/engine/orchestrator/README.md`](../../../src/hscaffold/engine/orchestrator/README.md) | Modified | [395](../../../src/hscaffold/engine/orchestrator/README.md#L395), [401-405](../../../src/hscaffold/engine/orchestrator/README.md#L401) | +6 | −0 |
| [`src/hscaffold/engine/orchestrator/run/journal/journal.py`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py) | Modified | [26](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L26), [62-63](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L62), [247](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L247), [261](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L261), [282-283](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L282), [354](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L354), [444](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L444), [789-836](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L789) | +57 | −1 |
| [`src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py`](../../../src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py) | Modified | [33](../../../src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py#L33), [50](../../../src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py#L50), [247-250](../../../src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py#L247) | +6 | −1 |
| [`src/hscaffold/model/engine/orchestrator/run/journal/README.md`](../../../src/hscaffold/model/engine/orchestrator/run/journal/README.md) | Modified | [217](../../../src/hscaffold/model/engine/orchestrator/run/journal/README.md#L217), [251](../../../src/hscaffold/model/engine/orchestrator/run/journal/README.md#L251) | +2 | −0 |
| [`src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py) | Modified | [6](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py#L6), [23](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py#L23) | +2 | −0 |
| [`src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py) | Modified | [15-18](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py#L15) | +4 | −0 |
| [`src/hscaffold/model/engine/orchestrator/run/journal/task/task.py`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py) | Modified | [4](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L4), [13-14](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L13), [18](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L18), [53-54](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L53), [86-90](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L86), [292-317](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L292) | +37 | −0 |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | Modified | [587-591](../../../src/hscaffold/module/ticket/README.md#L587), [1640](../../../src/hscaffold/module/ticket/README.md#L1640) | +6 | −1 |
| [`src/hscaffold/module/ticket/run/wave/credit/__init__.py`](../../../src/hscaffold/module/ticket/run/wave/credit/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/run/wave/credit/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/run/wave/credit/credit.py`](../../../src/hscaffold/module/ticket/run/wave/credit/credit.py) | Added | [1-186](../../../src/hscaffold/module/ticket/run/wave/credit/credit.py#L1) | +186 | −0 |
| [`src/hscaffold/module/ticket/run/wave/wave.py`](../../../src/hscaffold/module/ticket/run/wave/wave.py) | Modified | [10](../../../src/hscaffold/module/ticket/run/wave/wave.py#L10), [38](../../../src/hscaffold/module/ticket/run/wave/wave.py#L38), [71](../../../src/hscaffold/module/ticket/run/wave/wave.py#L71), [84](../../../src/hscaffold/module/ticket/run/wave/wave.py#L84), [116](../../../src/hscaffold/module/ticket/run/wave/wave.py#L116), [133](../../../src/hscaffold/module/ticket/run/wave/wave.py#L133), [146](../../../src/hscaffold/module/ticket/run/wave/wave.py#L146), [420](../../../src/hscaffold/module/ticket/run/wave/wave.py#L420), [432-437](../../../src/hscaffold/module/ticket/run/wave/wave.py#L432), [439-440](../../../src/hscaffold/module/ticket/run/wave/wave.py#L439), [442-456](../../../src/hscaffold/module/ticket/run/wave/wave.py#L442), [458](../../../src/hscaffold/module/ticket/run/wave/wave.py#L458) | +32 | −15 |
| [`tests/engine/orchestrator/run/journal/journal/test_credit.py`](../../../tests/engine/orchestrator/run/journal/journal/test_credit.py) | Added | [1-188](../../../tests/engine/orchestrator/run/journal/journal/test_credit.py#L1) | +188 | −0 |
| [`tests/engine/orchestrator/run/progress/source/journal/test_credit.py`](../../../tests/engine/orchestrator/run/progress/source/journal/test_credit.py) | Added | [1-100](../../../tests/engine/orchestrator/run/progress/source/journal/test_credit.py#L1) | +100 | −0 |
| [`tests/model/engine/orchestrator/run/journal/task/test_credit.py`](../../../tests/model/engine/orchestrator/run/journal/task/test_credit.py) | Added | [1-106](../../../tests/model/engine/orchestrator/run/journal/task/test_credit.py#L1) | +106 | −0 |
| [`tests/module/ticket/run/wave/credit/share/limited_tool.py`](../../../tests/module/ticket/run/wave/credit/share/limited_tool.py) | Added | [1-80](../../../tests/module/ticket/run/wave/credit/share/limited_tool.py#L1) | +80 | −0 |
| [`tests/module/ticket/run/wave/credit/share/test_limit.py`](../../../tests/module/ticket/run/wave/credit/share/test_limit.py) | Added | [1-82](../../../tests/module/ticket/run/wave/credit/share/test_limit.py#L1) | +82 | −0 |
| [`tests/module/ticket/run/wave/credit/share/test_session.py`](../../../tests/module/ticket/run/wave/credit/share/test_session.py) | Added | [1-83](../../../tests/module/ticket/run/wave/credit/share/test_session.py#L1) | +83 | −0 |
| [`tests/module/ticket/run/wave/credit/share/test_share.py`](../../../tests/module/ticket/run/wave/credit/share/test_share.py) | Added | [1-207](../../../tests/module/ticket/run/wave/credit/share/test_share.py#L1) | +207 | −0 |
| [`tests/module/ticket/run/wave/credit/test_credit.py`](../../../tests/module/ticket/run/wave/credit/test_credit.py) | Added | [1-318](../../../tests/module/ticket/run/wave/credit/test_credit.py#L1) | +318 | −0 |
| **19 files** | | | **+1503** | **−18** |
<!-- /changes -->

- [`src/hscaffold/engine/orchestrator/README.md`](../../../src/hscaffold/engine/orchestrator/README.md): the `task_waiting` row ([`src/hscaffold/engine/orchestrator/README.md:395`](../../../src/hscaffold/engine/orchestrator/README.md#L395)) and the "credit wait" paragraph ([`src/hscaffold/engine/orchestrator/README.md:401-404`](../../../src/hscaffold/engine/orchestrator/README.md#L401-L404)).
- [`src/hscaffold/engine/orchestrator/run/journal/journal.py`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py): the new transition `task_waiting` ([`src/hscaffold/engine/orchestrator/run/journal/journal.py:789-825`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L789-L825)). The task builder takes `credit_wait`, and a task kept when a plan is adopted again keeps its wait ([`src/hscaffold/engine/orchestrator/run/journal/journal.py:354`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L354)). A start or an end builds the task without it.
- [`src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py`](../../../src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py): the waiting line shows the credit wait ([`src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py:245-250`](../../../src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py#L245-L250)).
- [`src/hscaffold/model/engine/orchestrator/run/journal/README.md`](../../../src/hscaffold/model/engine/orchestrator/run/journal/README.md): the field ([`src/hscaffold/model/engine/orchestrator/run/journal/README.md:217`](../../../src/hscaffold/model/engine/orchestrator/run/journal/README.md#L217)) and its refusal ([`src/hscaffold/model/engine/orchestrator/run/journal/README.md:251`](../../../src/hscaffold/model/engine/orchestrator/run/journal/README.md#L251)).
- [`src/hscaffold/model/engine/orchestrator/run/journal/task/task.py`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py): the optional `credit_wait` field ([`src/hscaffold/model/engine/orchestrator/run/journal/task/task.py:86-90`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L86-L90)) and its validator ([`src/hscaffold/model/engine/orchestrator/run/journal/task/task.py:292-317`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L292-L317)). Journals written before this ticket still read.
- [`src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py) and [`src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py): the new `SEJournalTaskInvalidCreditWait`, exported.
- [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md): the waves step ([`src/hscaffold/module/ticket/README.md:587-591`](../../../src/hscaffold/module/ticket/README.md#L587-L591)) and the tree entry ([`src/hscaffold/module/ticket/README.md:1611`](../../../src/hscaffold/module/ticket/README.md#L1611)).
- [`src/hscaffold/module/ticket/run/wave/credit/credit.py`](../../../src/hscaffold/module/ticket/run/wave/credit/credit.py), with its package [`src/hscaffold/module/ticket/run/wave/credit/__init__.py`](../../../src/hscaffold/module/ticket/run/wave/credit/__init__.py): the new `WaveCredit` class.
- [`src/hscaffold/module/ticket/run/wave/wave.py`](../../../src/hscaffold/module/ticket/run/wave/wave.py): the optional `credit` argument and the helper ([`src/hscaffold/module/ticket/run/wave/wave.py:146`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L146)), and the new order and cleanup of `_worker` ([`src/hscaffold/module/ticket/run/wave/wave.py:439-458`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L439-L458)).
- Tests of the model and the journal: [`tests/model/engine/orchestrator/run/journal/task/test_credit.py`](../../../tests/model/engine/orchestrator/run/journal/task/test_credit.py), [`tests/engine/orchestrator/run/journal/journal/test_credit.py`](../../../tests/engine/orchestrator/run/journal/journal/test_credit.py) and [`tests/engine/orchestrator/run/progress/source/journal/test_credit.py`](../../../tests/engine/orchestrator/run/progress/source/journal/test_credit.py).
- Tests of the wave: [`tests/module/ticket/run/wave/credit/test_credit.py`](../../../tests/module/ticket/run/wave/credit/test_credit.py) for `WaveCredit`, [`tests/module/ticket/run/wave/credit/share/test_share.py`](../../../tests/module/ticket/run/wave/credit/share/test_share.py) for the wave's take and give back, [`tests/module/ticket/run/wave/credit/share/test_session.py`](../../../tests/module/ticket/run/wave/credit/share/test_session.py) for two sessions, [`tests/module/ticket/run/wave/credit/share/test_limit.py`](../../../tests/module/ticket/run/wave/credit/share/test_limit.py) for the limited provider, and its stand-in [`tests/module/ticket/run/wave/credit/share/limited_tool.py`](../../../tests/module/ticket/run/wave/credit/share/limited_tool.py).

## 🧪 How to test it

```bash
uv run pytest tests/model/engine/orchestrator/run/journal/task/test_credit.py
uv run pytest tests/engine/orchestrator/run/journal/journal/test_credit.py
uv run pytest tests/engine/orchestrator/run/progress/source/journal/test_credit.py
uv run pytest tests/module/ticket/run/wave/credit -n 2
```

The first three show the new journal field, the recorder transition and the report line. The last shows the share taken, waited for and given back, two sessions on one budget, and two tickets on a limited stand-in provider without a rate-limit answer.

## 🧾 Evidence

- [Verdict of every check](tests-evidences/verdict.json): passed.
- [Merge onto develop](tests-evidences/onto-develop.txt): the checks ran on the ticket's own changes merged onto `origin/develop`.
- [ruff format](tests-evidences/ruff-format.txt): passed.
- [ruff check](tests-evidences/ruff-check.txt): passed.
- [mypy](tests-evidences/mypy.txt): no issues found.
- [pytest](tests-evidences/pytest.txt): 55115 passed, 67 skipped, 44 xfailed.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit.
- [Ticket references](tests-evidences/ticket-refs.txt): passed.
- [Plan view](tests-evidences/plan-view.txt): passed.
- [Review findings](tests-evidences/review-findings.json) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- K01: an explicit `credit-wait` of null reads as `None`, as the pinned interface says.
- K02: a running or integrated task is refused even when the wait is `None`. This matches the pinned Raises list, and `WaveCredit` catches every `SEJournalError` and logs it at `WARNING`, so a stale running entry after a killed run never stops a wave.
- K02: a refused call leaves `state.json` unchanged, because the refusal comes before the commit.
- K02: a cleared wait leaves no `credit-wait` key on disk. Journals written before this ticket still read.
- K03: the waiting task under test is K02 of wave 1. This concerns the fixture only.
- K03: the model adds no consistency rule against a wait on a running or failed task. The progress source ignores it there, and `task_started` and `task_ended` rebuild the task without it.
- K04: the journal wait is read as `JournalTask.credit_wait`, as pinned.
- K04: a live share counts against the requests-per-minute budget until it is given back. This is the existing behaviour of `CreditCheck` (T5.14), which this ticket does not change.
- K05: `JournalTask.credit_wait` is an attribute pinned by K06, not an invented interface.
- K05: the stand-in adapters set no `CATALOG_PROVIDER`, so their provider is their ID. This matches `provider_for`.
- K05: a rate-limit answer in the stand-in becomes `AgentOutput.rate_limited=True` and the test counts those answers. Reporting a wave agent's own 429 is out of scope (T9.20).
- K07: `task_waiting` does not check that `wait.task` equals `task_id`. Neither the brief nor the interface asks for it, and the only caller passes its own task.
- K07: clearing an absent wait writes nothing new.
- K09: the wait is cleared on every exit of `take`, the conservative choice, so that no stale wait stays in the journal.
- K09: `CreditCheck.waits` is left as it is on cancellation (follow-up raised).
- K10: `AgentKind(task.agent)` is now read for every worker. This adds no failure mode, because `TaskWorker` and `TicketRun` already convert `task.agent` to `AgentKind`.
- K10: the README was left to K11, which updated it.
- K11: the wait is cleared once the agent has its share or gives up. The code does this in the `finally` of `WaveCredit.take`, and the README says so correctly.
- K11: the README rows follow the field description and the existing refusal table.
- TICKET.md: no throttle slot is added and no wave-agent 429 is reported. Both are the conservative options, and both are recorded.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/ticket/run/wave/wave.py`](../../../src/hscaffold/module/ticket/run/wave/wave.py) | `_worker` takes the credit share before the machine slot (pinned by the approved plan, K10). Each agent that waits for a slot therefore holds a share, and that share counts against the budget of every other session. Either take the slot first and the share second, or record the trade-off in IMPLEMENTATION.md and in the `WaveCredit` Notes so the next phase can decide. No deadlock is possible: whoever holds a slot already holds its share. Owner: K10. |
| [`tests/module/ticket/run/wave/credit/share/test_limit.py`](../../../tests/module/ticket/run/wave/credit/share/test_limit.py), [`tests/module/ticket/run/wave/credit/test_credit.py`](../../../tests/module/ticket/run/wave/credit/test_credit.py) | The control test needs the 1.5 s agent sleeps of two tickets to overlap. `test_a_spent_budget_records_the_wait_until_a_share_is_given_back` compares `st_mtime_ns` over 0.1 s. Both can flake on a slow Windows or macOS runner. Wait on an event or a marker instead of a sleep, and count journal writes rather than comparing timestamps. Owners: K05, K04. |
| [`tests/module/ticket/run/wave/credit/share/test_share.py`](../../../tests/module/ticket/run/wave/credit/share/test_share.py) | The outcomes done, blocked, failed and raising are covered at wave level, and the cancellation of `take` is covered in the `WaveCredit` tests. No test cancels a worker that holds a share while it waits for its slot (the outer `finally` of `_worker`). Add one. Owner: K05. |
| [`src/hscaffold/engine/orchestrator/run/journal/journal.py`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py), [`tests/engine/orchestrator/run/journal/journal/test_credit.py`](../../../tests/engine/orchestrator/run/journal/journal/test_credit.py) | `adopt_plan` keeps `old.credit_wait` (decision K07), so a wait that is out of date can survive a re-approved plan until the task starts. Pin it with a test, or drop the wait on `adopt_plan`, since a live wave rewrites it at its next poll. Owner: K07. |
| [`src/hscaffold/module/ticket/run/wave/credit/credit.py`](../../../src/hscaffold/module/ticket/run/wave/credit/credit.py) | A cancelled `take` leaves the task's entry in `CreditCheck.waits` (assumption K09). Only this wave's check reads it, so nothing is visible today. Pop it in the `finally`, through a public `CreditCheck` method, so that `CreditCheck.waiting` never lists an agent that has stopped waiting. Owner: K09. |
