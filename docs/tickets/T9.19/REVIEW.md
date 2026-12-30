## Review of T9.19, round 2 (confirm fixes)

**Verdict: approve.** Nothing is blocking and there are no follow-ups.

### What changed in this round
- Three README statements that were false about the call journal are fixed. The orchestrator README now says unknown tokens and cost are written as `not-known`, not `null`, and names the key `waited-s`, not `waited_s`.
- The call-record README and the `CallRecord` docstring and field description now say `waited_s` is the time waited for the credit share, not for a throttle slot. This matches REQ-T06-22 criterion 5 and plan task K16.
- The test evidences were run again on the ticket's own files.

### Acceptance criteria
This round changed no code behaviour, so the round-1 results still hold. The new evidence:
- `tests-evidences/pytest.txt`: 52968 passed, 61 skipped, 44 xfailed.
- `tests-evidences/mypy.txt`: no issues.
- `tests-evidences/ruff-check.txt`: all checks passed.
- `readmes.py check`: prints nothing.

### What to look at first
- In `src/hscaffold/engine/orchestrator/README.md`, lines 930 to 941 and step 2 at line 903, read against `CallRecord` in `src/hscaffold/model/engine/orchestrator/run/journal/call/call.py`:
  - `NOT_KNOWN` is at line 75, the alias generator at line 86 and `serialize_unknown` at line 466.
  - `OneShotAgent` adds to `waited_s` only around the credit-share wait (`src/hscaffold/engine/orchestrator/run/agent/call/call.py` line 379).
- The other places that say "throttle slot" are about the machine throttle the run takes. They do not describe `waited_s`, so they are correct.

### Assumptions accepted
None were reported in this round.

### Follow-ups
None.
