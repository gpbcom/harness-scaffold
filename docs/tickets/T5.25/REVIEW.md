# 🎫 T5.25: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T5.25`

## 🆕 What changed

- The progress report now tells apart five more agent states: capped, deadlocked, failed, silent and stopped. A new `AgentStateJudge` works each one out from what the source reports about the run and its agents (`RunEvidence` / `AgentEvidence`), against a clock the tests can set. It checks them in a fixed order: failed, capped, deadlocked, stopped, then silent. An agent inside a tool call that has not passed its timeout stays live.
- `DeadlockFinder` finds tasks that wait on each other, directly or through other tasks, and names each task's partners in its line.
- A run that is not live gets `stopped` at the end of the report header. One agent's failure marks only that agent's line, never the run.
- Before the agent runs, `TaskWorker` reads the turn limit for the tier's model from the provider catalogue. The request carries `max_turns`, and the instructions end with a fixed turn-limit line.
- After each call, `TaskWorker` writes one row to a new `## Steps` section of PROGRESS.md: provider, model, reasoning level and turns, each `not known` when it cannot be read. T5.12's Timings section is left as it was.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. A long tool call within its timeout stays live | `test_an_agent_in_a_long_call_within_its_timeout_stays_live`, `test_an_agent_on_a_long_tool_call_within_its_timeout_prints_as_running`, tests-evidences/pytest.txt | ✅ Pass |
| 2. No row for longer than the silence limit shows silent | `test_an_agent_with_no_row_for_longer_than_the_limit_is_silent`, `test_an_agent_with_no_row_past_the_silence_limit_prints_as_silent` | ✅ Pass |
| 3. At its turn limit, turns are counted against the limit and the agent shows capped | `test_an_agent_that_reached_its_turn_limit_is_capped`, `test_an_agent_at_its_turn_limit_prints_as_capped_with_its_turns` | ✅ Pass |
| 4. Tasks that block each other show deadlocked | `test_agents_that_block_each_other_are_deadlocked`, `test_two_tasks_blocking_each_other_print_as_deadlocked_with_the_other`, tests/engine/orchestrator/run/progress/deadlock/test_deadlock.py | ✅ Pass |
| 5. A run that is not live shows stopped | `test_a_run_that_is_not_live_is_stopped_and_so_are_its_running_agents`, `test_a_run_that_is_not_live_prints_a_header_that_ends_with_stopped` | ✅ Pass |
| 6. One failed agent is marked failed and the run is not | `test_a_failed_agent_marks_that_agent_and_never_the_run`, `test_one_failed_agent_marks_its_line_and_never_the_run` | ✅ Pass |
| 7. A step's provider, model, reasoning and turns reach the progress file, each `not known` when unreadable | tests/module/ticket/timing/step/test_step.py (`test_a_run_through_two_adapters_records_one_step_each`, `test_a_step_with_every_field_unknown_is_written_not_known_and_read_back_as_none`), `test_a_run_records_one_step_of_its_call_with_what_the_adapter_gives` | ✅ Pass |
| 8. The instructions end with the turn limit of their setting, and the test fails when the two differ | `test_the_turn_limit_of_the_catalogue_is_passed_to_the_agent` (worker, full flow), `test_every_agent_kind_is_told_the_turn_limit_of_its_setting`, `test_the_turn_limit_is_that_of_the_catalogue_entry_of_the_tiers_model` | ✅ Pass |
| 9. With none of these states, T5.05's report is unchanged and its tests pass unchanged | `test_evidence_that_shows_no_state_leaves_the_report_unchanged`, `test_a_source_without_evidence_prints_the_report_unchanged`. The existing tests in test_report.py and test_reporter.py only gained new tests; tests-evidences/pytest.txt: 33889 passed | ✅ Pass |

Checks: tests-evidences/verdict.json passed ruff, ruff format, mypy, pytest, the structure check against open tickets, ticket refs and plan view, run on the ticket's changes merged onto origin/develop 4eb46f2f5. `readmes.py check` is not in the verdict and was not run in this review.

## 🔦 Look at first

- **The order the judge checks states in, and the silent rule**: `src/hscaffold/engine/orchestrator/run/progress/state/state.py` (`state`, `_running`, `judge`). Only a RUNNING line can become stopped or silent. An agent that has never written a row (`last_row_at` None) is never silent. The judge sets `stopped` from `evidence.live` alone, so a snapshot already marked stopped is reset when the evidence says live (follow-up).
- **Where the evidence is read in the reporter**: `src/hscaffold/engine/orchestrator/run/progress/progress.py`. If the evidence cannot be read, it logs a warning with only the exception type and prints the snapshot as it came from the journal.
- **The turn-limit lookup and the line added to the prompt**: `src/hscaffold/engine/orchestrator/run/agent/request.py` (`turn_limit`, `instruction`) and `src/hscaffold/module/ticket/run/worker/worker.py` lines 165-169 and 223-229. Only TaskWorker is wired (follow-up).
- **The Steps section of PROGRESS.md**: `src/hscaffold/module/ticket/timing/step/step.py`. It is found by its heading and ends at the next `## ` line, the same way `TicketTimings` finds its section, so neither overwrites the other. A call id already recorded is not written again, and the logs hold only counts and paths.
- No identity, permissions, company data or secrets are involved: these are local engine files and logs.

## 🧐 Assumptions accepted

- Silence limit is a ClassVar of 300 s with a constructor override, and no app.yaml key: accepted. The key is Proposed and app.yaml is held by T5.31; the owner confirms the value.
- `ticket status --stopped` and the stop recorded by hand are not built: accepted. They are Proposed and outside the roadmap row.
- `ProgressSource.evidence()` returns None by default: accepted. D47 keeps T5.05's report unchanged.
- The new states reuse the theme's line kinds, and each line's text carries the state's word: accepted. The icon catalogue is held by T5.31, and colour is never the only signal.
- Turns are shown only on a capped line, and there is no per-agent time column: accepted. This follows the S-F5-01 mock-up.
- Steps go in their own `## Steps` section and the Timings table is left alone: accepted under D47.
- Turns are recorded as `not known` until an adapter reports them, and the turn limit comes from the catalogue, where every entry is `not-known` today: accepted.
- Comparison with the pin and the cost from prices go to T5.12 and T5.16, and the container READMEs and graphs to the end of the phase: accepted.
- The two FIX assumptions (ticket refs check passes, PROGRESS.md left as sync wrote it) and the decision to use sync rather than hand edits: accepted.

## 🔜 Follow-ups

- Give the ticket agent, the integrator, spec generation and the efficiency writer their catalogue turn limit, record their steps, and test each one, before any catalogue entry gets a real turn-limit.
- Progress models README: turn_limit is at least 1, not 0 or more.
- Decide whether `snapshot.stopped` or `evidence.live` wins in `AgentStateJudge.judge`, and pin it with a test.
- Give AgentEvidence and RunEvidence kebab-case aliases (D38) once T5.07 reads them from the journal.
