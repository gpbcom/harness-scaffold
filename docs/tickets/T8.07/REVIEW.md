## Review of T8.07, round 2 (confirm fixes)

**Verdict:** 🟢 Approve. The one blocking finding from round 1 is resolved. No new blocking defect. 3 follow-ups.

### What changed since round 1
- **A replay is refused unless `--local` is given.** Without it, `QaReplayRun.initialize` raises `SEReplayArgumentInvalid` (exit 2) before it builds a runner, creates `qa/runs/` or writes the ledger.
- **`--local` is the opt-in of BR-F8-04 and UC-F8-06 (Proposed).** With it, the script plays on the host as before, without the credential variables. A warning line is printed ("the script runs on this machine, outside the isolated runner") and a WARNING is logged.
- **The READMEs now match the code.** `command/`, `command/qa/` and `module/qa/` say a replay does not run isolated yet. They carry a WARNING admonition, the new branch in the Mermaid flow, and updated exit codes and usage lines.
- The gates now pass: mypy was fixed, and `verdict.json` has `passed: true` with 34128 tests passing.

### Acceptance criteria (only AC 8 was reopened)
| AC | Evidence | Result |
| --- | --- | --- |
| AC 8: uses the isolation of a run | `tests/command/qa/test_replay.py::test_without_local_the_replay_is_refused_and_the_script_is_not_played`, `tests/e2e/qa/replay/replay/test_usage.py::test_without_local_the_script_is_not_played_and_the_ledger_is_unchanged`, `tests/e2e/qa/replay/run/run/test_label.py::test_without_a_runner_or_local_the_script_is_not_played`, and the `--local` tests asserting the warning; `tests-evidences/pytest.txt` | ✅ Met through the BR-F8-04 exception: never silently unisolated |
| Others | Unchanged since round 1 | ✅ |

### What to look at first
- `src/hscaffold/module/qa/replay/run/run.py`, `_host_runner` and `initialize`. **Check that the refusal comes before any write.** `self.folder` is computed but not created, and the tests assert that `qa/runs/` does not exist and the ledger bytes have not changed.
- `src/hscaffold/command/qa/replay.py`: `--local` defaults to `False`, so the safe path is the default.
- **Decision for you:** this is the fallback, not real isolation. A replay on `--local` still runs as your user, with the project's files and the network. You should accept that isolated replay (T8.04's `RunnerContainer` with a mounted script) is left to a later ticket.

### Assumptions accepted
- No runner image can play one script yet, so replays run only under the `--local` exception of BR-F8-04, with a warning. This is the most conservative option of TKT-8. It is not yet written in PROGRESS.md (follow-up 1).

### Follow-ups
1. Record the `--local` assumption in `docs/tickets/T8.07/PROGRESS.md`, and fix the stale "--local left out" line in `PLAN.md`. The explainer gives the choice in IMPLEMENTATION.md.
2. Make the docstring of `SEReplayArgumentInvalid` (`replay_errors.py`) cover the missing `--local`, or add a dedicated exception.
3. Today the `--local` warning also prints when the finding is unknown or its script is missing. Print it only once the script is about to run.
