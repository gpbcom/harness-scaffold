## 🔍 Review: T3.16, round 2 (confirm fixes)

**Verdict:** approve. The one blocking finding from round 1 is fixed, and the fix adds no new blocking defect.

### What changed since round 1
- `RunReader._read_journal` now treats a `result` event whose parsed result is a dict with `status == "failed"` as a failure of that agent. The detail is the result's `note`, then its `error`, then `failed`, cut to `BLOCKED_WIDTH`. The agent shows ❌ and the run keeps going: `failed` stays False and the heading stays ⏳.
- The keyed-event failure path is unchanged.
- The Failed row of the states table in `docs/harness/progress-report.md` names the failed result as evidence.
- The two convention failures in `test_milestone_section.py` (two classes in one file) are gone: `pytest-conventions.txt` shows 221 passed and `verdict.json` shows `passed: true`.

### Acceptance criteria
- AC2 (REQ-T06-13 criterion 2, one failed agent marks that agent, never the run): **met**.
  - Tests: `tests/harness/progress/live/test_run_reader.py::TestRunReader::test_an_agent_that_returns_a_failed_status_fails_and_the_run_goes_on` and `tests/harness/progress/report/sections/test_runs_section_states.py::TestRunsSectionStates::test_one_agent_returning_failed_marks_the_agent_and_never_the_run`.
  - Evidence: `docs/tickets/T3.16/tests-evidences/pytest-harness.txt` (2875 passed).
- The other criteria were met in round 1 and this diff does not touch them.

### What to look at first
- `.claude/scripts/bootstrap_harness/reports/progress/live/run_reader.py`, the `result` branch of `_read_journal`. `failures[key]` is set there, and `AgentState.state_of` checks `failed` before `done`, so ❌ wins over ✅. This is a harness-only path: it touches no identity, permissions or company data.

### Assumptions accepted
- None new.

### Follow-ups
- A key that fails and is later started again and succeeds stays ❌: clear `failures[key]` on a later `started` or a non-failed `result`.
- Check that the workflow's own `failedResult()` (`.claude/workflows/ticket-run.js`, line 362) reaches the journal's `result` event. If it does not, the doc should say that this case shows ❌ through "run ended without it".
