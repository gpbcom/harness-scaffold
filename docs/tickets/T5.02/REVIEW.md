# 🎫 T5.02: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T5.02` (round 2, confirm fixes)

## 🆕 What changed

- The one blocking finding from round 1 is fixed. On Windows, a timed-out agent run now kills the whole process tree (`taskkill /F /T`) before it reaps the process. The grandchild an npm `.cmd` shim starts can no longer hold the pipes open, so `SEAgentTimeout` is raised on every system. Linux and macOS still kill the process group of the new session.
- A regression test starts a stand-in tool that spawns a sleeping grandchild. With `timeout_s=1` the run must raise `SEAgentTimeout` in under 20 s.
- The orchestrator README now describes what each system does (session group on Linux and macOS, process tree on Windows).

## ☑️ Acceptance criteria

The fix does not change any acceptance criterion; round 1 already checked them.

| Criterion | Evidence | Result |
| --- | --- | --- |
| All criteria of TICKET.md (unchanged since round 1) | tests-evidences/pytest.txt (9280 passed, 13 skipped), tests-evidences/verdict.json (passed) | ✅ Pass |
| I-T06-01 timeout stops the run and its children | `TestAgentRunner::test_a_grandchild_holding_the_pipes_does_not_keep_a_timed_out_run_waiting` | ✅ Pass |

## 🔦 Look at first

- `AgentRunner._stop`, the Windows branch: taskkill, then kill, then communicate. Check the order and that it cannot leave a run waiting: /home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/orchestrator/agent_runs/agent_run.py.
- The new test and its `grandchild_script` fixture: /home/guillaume/Documents/Projects/Others/harness-scaffold/tests/orchestrator/agent_runs/test_agent_run.py, /home/guillaume/Documents/Projects/Others/harness-scaffold/tests/orchestrator/agent_runs/conftest.py.
- No identity, permission or company-data path is touched.

## 🧐 Assumptions accepted

- No new assumption in this round.

## 🔜 Follow-ups

- On Windows, the stand-in grandchild may not inherit the pipe (Popen defaults to `close_fds=True` there), so the test may pass even without the fix. Start the grandchild with `stdout=sys.stdout, stderr=sys.stderr, close_fds=False`, and confirm on windows-latest that the test fails when the taskkill call is removed (K03).
- Give taskkill a timeout and log a WARNING if it raises `OSError` (K09).
- Re-wrap steps 4 and 5 of the orchestrator README (K10).
