# 🎫 T5.14: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets`

## 🆕 What changed

- There is now one credit check per provider, shared by every session and run of the machine. Its state is kept in `~/.hscaffold/credits/<provider>/`: `ledger.lock`, `hold.json`, and one `shares/<id>.json` per share with its own `.lock`. The OS locks (`flock`, or `msvcrt.locking` on Windows) are released when the process that holds them dies.
- An agent is granted credit only when its share fits under the provider's requests and tokens per minute, counting the live shares of every session. Otherwise it gets a `CreditWait` with its reason. A share larger than the whole budget is refused at once.
- `report_rate_limit` writes a hold that every session reads. The hold uses the provider's delay, or a back-off that doubles from 30 s up to 10 min. It never moves earlier, and it never touches a running agent's grant.
- The credit state is held in Pydantic models in `model/credit/` (budget, policy, share, grant, hold, wait), as D37 requires. `CreditWait.summary` is the text the progress report will show.
- **Added by the person:** the whole layout moved to one singular word per folder (`models/` to `model/`, `git_hosts` to `git/host`, and so on). The move comes with a new `folder-names` convention rule and its fixture, and with fixed paths in the harness, CI, AGENT.md, the READMEs and the specifications.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. An agent starts only when its share of the budget is free, and waits otherwise | `test_three_tries_are_granted_and_the_fourth_waits_for_requests`, `test_a_token_bound_budget_waits_for_tokens`, `test_giving_one_grant_back_lets_the_next_try_through` (tests-evidences/pytest.txt) | ✅ Pass |
| 2. Two stand-in runs share the budget and no agent fails | `test_two_runs_sharing_one_credit_check_are_never_refused_by_the_provider`: 2 child processes × 3 agents against a provider limited to half the load, 0 rejected, peak ≤ 30 | ✅ Pass |
| 3. A 429 met by one run holds the other run's agent for the given delay | `test_a_rate_limit_met_by_one_run_holds_back_the_next_run`, `test_a_rate_limit_report_holds_the_other_check_until_the_delay_ends` | ✅ Pass |
| 4. A running agent is never stopped | `test_running_agents_keep_their_shares_after_the_budget_is_spent`, `..._after_a_rate_limit_report` | ✅ Pass |
| 5. The lock of a killed holder is released | `test_the_system_releases_the_lock_when_its_holder_is_killed`, `test_the_share_of_a_killed_process_is_dropped`, `test_the_share_of_a_killed_holder_is_released_for_the_next_agent` | ✅ Pass |
| 6. The report shows the waiting agent, its provider and why | `test_waiting_holds_the_wait_of_a_task_until_it_is_granted`, `test_every_summary_holds_waiting_and_the_provider` (the state is supplied, and the report wiring is the run's job, as the approved assumption says) | ✅ Pass, under the assumption |
| 7. The tests pass on Windows, macOS and Linux | tests-evidences/pytest.txt (Linux: 9959 passed), pytest-harness.txt (3347 passed). Windows and macOS run only with the `full-matrix` label (D42) | ⚠️ Linux only so far: label the PR `full-matrix` |

## 🔦 Look at first

- **Windows lock path:** `src/hscaffold/orchestrator/credit/lock/lock.py` (`_lock`, `_unlock`). Nothing has run it yet, so the `full-matrix` run is the proof.
- **How a dead holder is detected:** `src/hscaffold/orchestrator/credit/ledger/ledger.py`, in `live_shares` and `_is_dead`. A share counts as live while its `.lock` is held, and the check relies on each open file handle getting its own lock.
- **The decision made under the lock:** `src/hscaffold/orchestrator/credit/check.py`, in `_decide`, `give_back` (the back-off reset) and `report_rate_limit` (the hold never moves earlier).
- **The layout move:** `pyproject.toml` (the entry points now point to `hscaffold.adapter.ai.claude.code` and others), `.github/workflows/ci.yml` (renamed test paths; you merge this pull request yourself, as with #304), and `tests/convention/scanner/name/folder.py`.
- **Data isolation and secrets:** there is no company data here. The credit files hold only provider ids, task ids, shares and times, with no secret.

## 🧐 Assumptions accepted

- All the assumptions of TICKET.md and PLAN.md are accepted. They are the conservative readings of the Proposed items of REQ-T06-09: share sizes given by the caller, `~/.hscaffold/credits/`, standard-library OS locks, the back-off details, refusing a share above the whole budget, and the report wiring left to the run.
- The person's layout change, with LESSONS.md (including the person's uncommitted lessons) and the `credential/store.py` docstring edit, is accepted as scope: PLAN.md records it.
- The relayed "Yes do that." was addressed to the coordinator. I acted on nothing for it.

## 🔜 Follow-ups

- Label the pull request `full-matrix` so that AC7 is shown on Windows and macOS.
- Ledger: check whether a share's holder is dead before reading its file, so a corrupt share file cannot block the provider. Also clean up an orphan `.lock`, and decide what to do with a corrupt `hold.json`.
- The async `take()` waits on the file lock with `time.sleep`. Move that wait off the event loop.
- The orchestrator README describes the order of the hold and the above-budget refusal the wrong way round.
- Wire `CreditWait` into the progress report as a WAITING line when T5.07 runs agents, and test it.
- Record the folder layout rule as a decision page in `06-decisions`.
- Redraw the stale `.graphify` graphs, and rename `tests/e2e/head_to_head/` in the P9 specifications.
