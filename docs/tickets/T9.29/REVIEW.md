# 🎫 T9.29: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T9.29`

## 🆕 What changed

- Each wave worker now waits for a credit share before it starts: one request and no tokens, from the provider its agent kind is routed to (otherwise the adapter's catalogue provider or ID). The share is given back in a `finally`, whatever the outcome (`WaveCredit`).
- The share is taken before the machine slot, so an agent that waits for credit holds no slot. The trade-off is that an agent waiting for a slot holds a share.
- The run journal gains `credit-wait` on a task that has not started. `JournalRecorder.task_waiting` records a wait or clears it, and refuses running or integrated tasks. A start or an end clears the wait. A new wait is written once and cleared on every exit of `take`, cancellation included.
- The progress report's journal source shows `waiting for credit: <provider>, <why>` instead of `waiting` when the journal holds a wait. Running and failed lines ignore an old one.
- With no `orchestrator.credit`, the grant is immediate and nothing is written on disk. Only a rate-limit hold, reported by another caller, holds new agents.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. With `orchestrator.credit`, an agent starts only when its share of the routed provider is free | `TestWaveShare::test_a_worker_waits_for_the_provider_of_its_kind_and_the_journal_shows_the_wait`, `TestWaveCredit::test_a_spent_budget_records_the_wait_until_a_share_is_given_back`, `test_with_a_routing_the_provider_is_the_one_of_the_routed_tool`, `test_the_share_is_one_request_and_no_tokens` | ✅ Pass |
| 2. The share is given back whatever the outcome | `TestWaveShare::test_the_share_is_given_back_whatever_the_outcome` (done, blocked, failed), `test_the_share_is_given_back_when_the_worker_raises`, `TestWaveCredit::test_a_cancelled_take_clears_the_wait_it_recorded` | ✅ Pass |
| 3. Two sessions draw on one budget held in lock files | `TestWaveSession::test_two_sessions_never_hold_more_shares_together_than_the_budget`. Release of the locks when a process dies is the existing ledger of T5.14 | ✅ Pass |
| 4. The report shows a waiting agent with its provider and why | `tests/engine/orchestrator/run/progress/source/journal/test_credit.py::test_an_agent_waiting_for_credit_shows_its_provider_and_why`, `TestWaveCredit::test_an_active_hold_records_a_rate_limited_wait` | ✅ Pass |
| 5. With no `orchestrator.credit`, no budget is taken and agents are held only after a rate-limit answer | `TestWaveShare::test_with_no_credit_section_the_wave_runs_and_writes_nothing_in_the_credit_folder`, `TestWaveCredit::test_with_no_budget_and_no_hold_the_grant_is_immediate_and_nothing_is_written`, `test_an_active_hold_records_a_rate_limited_wait` | ✅ Pass |
| 6. A stand-in provider limited to half the load of two tickets: no 429 | `TestWaveLimit::test_two_tickets_within_the_budget_of_a_limited_provider_meet_no_rate_limit`, with the control test `test_the_stand_in_answers_with_a_rate_limit_when_no_budget_holds_the_agents` | ✅ Pass |

Gate: `tests-evidences/verdict.json` passed (ruff, mypy, pytest: 55115 passed, structure, refs, plan view).

## 🔦 Look at first

- The ordering and cleanup in `_worker`: the share first, then the slot, with two nested `finally` blocks, so the running count is lowered only when it was raised and the share is always given back. See `src/hscaffold/module/ticket/run/wave/wave.py` (around line 431).
- The wait loop of `WaveCredit.take`: each new wait is recorded once, journal errors are swallowed at WARNING, and one `finally` clears the wait. A failed give-back is a WARNING and never raised. See `src/hscaffold/module/ticket/run/wave/credit/credit.py`.
- The journal transition `task_waiting` and the fact that `adopt_plan` keeps an old wait. See `src/hscaffold/engine/orchestrator/run/journal/journal.py`.
- The progress line: `src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py` (`_line`).
- Security: no secret is involved. Logs carry only task ids, providers, reasons and exception type names.

## 🧐 Assumptions accepted

- Every agent assumption, K01 to K11, is accepted (see the structured list). The key points:
- K10, `AgentKind(task.agent)` for every worker: accepted, because the worker and the run already convert it.
- K02, refusing a running or integrated task even when clearing: accepted, because the caller catches every journal error.
- The ticket's own assumptions (no throttle slot, a wave agent's own 429 not reported): accepted as the conservative options.

## 🔜 Follow-ups

- The share is held while waiting for the machine slot, which costs other sessions budget. Decide whether to take the slot first, or record the trade-off (`wave.py`, K10).
- The control test and the mtime test depend on timing and may flake on the Windows and macOS runners (`test_limit.py`, `test_credit.py`).
- No wave-level test cancels a worker that holds a share while it waits for its slot (`test_share.py`).
- `adopt_plan` keeping an old credit wait is untested (`journal.py`, journal `test_credit.py`).
- `CreditCheck.waits` keeps the entry of a cancelled take (`credit.py`).
