## Review of T5.26, round 2 (confirm fixes)

**Verdict:** approve. The one blocking finding is fixed, and the fix adds no new blocking defect.

### What changed since round 1
- The OpenCode adapter README no longer says that a provider is read from `ai-tools[].id` or `conf/`. It now says the provider is only a constructor argument, that no `harness.yaml` key sets it yet (`catalogues` is still Proposed, REQ-T05-10), and that an installed run therefore uses the model OpenCode is set up with and reports every tier as a lack.
- The checks were run again on the ticket's own files and `verdict.json` passes. The earlier failure in `tests/extension/catalog/provider/test_file.py` is now covered: that file is in the ticket's ruff file list and pytest passes on it. 43366 tests pass outside the harness and 4240 in the harness and CI suites.

### Acceptance criteria
Round 1 checked these and this round did not change the code. Evidence: `docs/tickets/T5.26/tests-evidences/verdict.json` (passed: true), `pytest.txt`, `pytest-harness.txt`, `ruff-check.txt` and `ruff-format.txt`.

### What to look at first
- `src/hscaffold/extension/adapter/ai/opencode/README.md`, the Overview (lines 47 to 50), "Which provider and which model" (lines 97 to 101) and Configuration (lines 145 to 150). I checked these against `opencode.py`: the provider is stripped to `None` at line 160, `catalog()` falls back to `CATALOG_PROVIDER` (`opencode`) at line 235, and `lacks_for` reports the tier lack when no provider is named at line 253. The README now matches the code.
- The REQ-T05-10 link and the `conf/` link point to files that exist.
- This fix does not touch identity, permissions or company data isolation.

### Assumptions accepted
None in this round.

### Follow-ups
- Line 389 of the OpenCode README runs past the 120-character wrap. Wrap it like the lines around it.