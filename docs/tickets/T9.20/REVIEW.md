## Review of T9.20, round 2 (confirm fixes)

**Verdict:** approve. Both blocking findings from round 1 are fixed, and the fix diff adds no new blocking defect.

### What changed in this round
- `ai-tool.md` and the `ai` adapter README now give the real replacement for an adapter that cannot tell a rate-limit answer: the run ends as a failed run, and no hold is reported.
- Both say that the `CreditPolicy` back-off (30 s doubling to 600 s) applies only to a marked answer that gives no delay. Since the report to the credit check never carries a delay, every marked answer gets that back-off.
- The README's diagram and prose now follow `AgentOutputReader.read`. A matching answer returns an `AgentOutput` that holds only the rate-limit mark, with no exit-code check and no parse.
- The evidence was regenerated. `verdict.json` passes: ruff format covered 46 files, mypy found no issues, pytest passed with the earlier `SampleToolAdapter` contract failures gone, and the merge onto `origin/develop` is `db9ba4a8f`.

### Acceptance criteria
This round does not change them; they were checked in round 1. The evidence is in `docs/tickets/T9.20/tests-evidences/verdict.json`, `pytest.txt` and `mypy.txt`, and all of it passes.

### What to look at first
- `/home/guillaume/Documents/Projects/Others/harness-scaffold/docs/technical/interfaces/ai-tool.md`, lines 160-180. I read it against `src/hscaffold/engine/orchestrator/run/agent/call/call.py` lines 420-423 and `src/hscaffold/model/engine/orchestrator/limit/credit/policy/policy.py` lines 31-32, and it is accurate.
- `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/extension/adapter/ai/README.md`, lines 194-215. I read it against `src/hscaffold/extension/adapter/ai/output.py` lines 230-232, and it is accurate. `readmes.py check` reports nothing for this folder.
- This round touches no code. Nothing changes for identity, permissions or company data isolation.

### Assumptions accepted
- No delay field on the agent output, so the credit check's own back-off applies to a marked answer. This matches the code and the corrected pages.

### Follow-ups
None.
