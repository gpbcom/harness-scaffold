## 🔍 Review of T5.05: round 2 (confirm fixes)

**Verdict:** approve. The one blocking finding from round 1 is fixed. The fix adds no new blocking defect.

**Relayed request:** the message relayed as the user request ("The PR is merged.") was addressed to the coordinator and concerns #304 (T4.01). It is not part of this review, and I did nothing because of it.

### What changed since tree 6baf5347
- The READMEs no longer claim that something reads the run journal. `ProgressSource` is described as an abstract contract. No source backed by the journal exists yet; the plan leaves that to T5.07, and the only source today is the test stand-in.
- The orchestrator README now says the gate logs an unknown CPU or memory figure at `WARNING`, which is what `LimitGate.over_machine_limit` does (gate.py:56 and :65).
- The checks evidence was refreshed: mypy now passes on 1568 files (the 6 errors in the test files are gone), and `verdict.json` reads `passed: true`. pytest shows 9697 passed and 15 skipped; the harness suite shows 3347 passed.

### Acceptance criteria
They were reviewed in full in round 1 and the code has not changed since. Only the documentation and the evidence did. Evidence is in `docs/tickets/T5.05/tests-evidences/` (`verdict.json`, `pytest.txt`, `mypy.txt`, `ruff-check.txt`), and every check passes.

### What to look at first
- `src/hscaffold/orchestrator/README.md`, lines 311-320: the Progress report section, as it now reads.
- `src/hscaffold/models/progress/README.md`, lines 17-23 and 133-136: the status note and step 1.

### Assumptions accepted
None new in this round.

### Follow-ups
- `src/hscaffold/orchestrator/README.md:327`: the Mermaid node is still labelled `ProgressSource: journal`. Relabel it to match the prose (K15).
- `src/hscaffold/models/progress/README.md:21`: the line is over the usual width. Re-wrap it (K18).
