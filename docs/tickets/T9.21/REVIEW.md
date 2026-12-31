## Review of T9.21, round 2 (confirm fixes)

**Verdict:** approve. The one blocking finding of round 1 is resolved, and the fix added no blocking defect.

### What changed since round 1
- The QA README (`src/hscaffold/module/qa/README.md`) now describes the retry the code really does. Persona step 5 says the answer is one structured result checked against `PersonaAnswer`, not YAML. Persona step 6 and triage step 6 say the one-off call retries with the same brief under `agent.default`, two attempts in all, instead of a re-run that quotes the refusal in the prompt.
- Triage step 6 now says that `TriageAgent._checked` refuses an answer for another candidate, or one citing an unknown specification ID, after the call and with no retry. The candidate then becomes `triage-failed`.
- The check evidence was re-run. `tests-evidences/mypy.txt` now reads "Success: no issues found in 8547 source files", and `tests-evidences/verdict.json` has `passed: true`. Pytest still gives 55059 passed, 67 skipped, 44 xfailed.

### Acceptance criteria
They are unchanged since the full review of round 1. The fix only touched the README and the evidence. Every check in `docs/tickets/T9.21/tests-evidences/verdict.json` now passes (the mypy failure of round 1 is gone).

### What to look at first
- The README lines I re-read against the code:
  - persona steps 5 and 6 (about lines 370-379) against `src/hscaffold/module/qa/persona/agent/agent.py` (`PROMPT`, `_report`, `_answer`) and `agent.default` in `src/hscaffold/conf/app.yaml` (`attempts: 2`);
  - triage step 6 (about lines 290-297) against `src/hscaffold/module/qa/verdict/triage/agent/agent.py` (`ask`, `_checked`) and `qa-triager: {tier: mid, tools: read-only, timeout-s: 1800}`.

  Every statement holds.
- No identity, permission or data-isolation code changed in this round. Both agents still log neither the prompt nor the answer.

### Assumptions accepted
No new assumption was reported in this round.

### Follow-ups
- The README could add that the call also retries a timeout, an unreadable output or an unavailable tool, since `OneShotAgent.run` retries any `SEAgentRunError`. Only a run that did not end `done` and a refused answer become `SEPersonaOutputInvalid` or `SEVerdictTriageInvalid`; the other errors are raised as they are.
