**Verdict:** 🟢 Approved (confirm fixes, round 1 of this run, continuing round 3 of the previous run)

## What changed since the previous review

- The person approved a plan change (PROGRESS.md, 2027-01-02 03:18). It adds K21, which writes the tests first, and K20, the implementer task. The doc-writer K18 no longer owns any code.
- A wave worker's agent wait is now written to the run's journal. `TaskWorker` builds a `JournalRecorder` for the ticket and passes it through `AgentRetryFactory` and `AgentRetry` to `AgentRunFactory`. `AgentRunFactory.create()` gives it to the `MachineThrottle` it builds.
- A throttle that is passed in keeps its own recorder. A factory given no recorder behaves as before and records nothing (D47).

## Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 3. Each agent's throttle wait is an event of the run's journal (REQ-T06-33) | `tests/module/ticket/run/worker/test_worker.py::test_the_throttle_wait_of_the_agent_is_written_to_the_journal_of_the_run`; `tests/engine/orchestrator/run/agent/factory/test_factory.py` (3 new tests); `tests/engine/orchestrator/run/agent/retry/factory/test_factory.py` (2 new tests); `tests-evidences/pytest.txt` (63731 passed) | 🟢 Met |
| Other criteria | unchanged since round 2; `tests-evidences/verdict.json` passed | 🟢 as reported |

## Look at first

- `src/hscaffold/module/ticket/run/worker/worker.py:199`: this builds the recorder from `root / ".git"`. The run's own journal is in the common Git directory (`module/ticket/run/run.py:372`). The two are the same while root is the main checkout.
- `src/hscaffold/engine/orchestrator/run/agent/factory/factory.py:66-71`: a recorder is attached only to a throttle the factory builds itself. A throttle that is passed in is left as it is.
- `src/hscaffold/engine/orchestrator/run/agent/retry/retry.py:157`: each attempt builds its own run with the same recorder, so a retried agent records each wait it really had.

## Assumptions accepted

- The recorder is built from `root / ".git"`, as AgentCall builds it. K20's approved brief asks for this, and TaskWorker documents root as the main checkout.

## Follow-ups

- Resolve the common Git directory for the worker's and AgentCall's recorders, so that a linked-worktree root still records (K20, K12).
- Say in the orchestrator README and in the module/ticket README that a wave worker's wait goes to the journal through AgentRetry and AgentRunFactory (K18).
- The worker test waits a real second before the forced start. Inject a clock if MachineThrottle takes one (K21).
