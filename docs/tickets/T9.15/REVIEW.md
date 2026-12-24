## Review of T9.15, round 2 (confirm fixes)

**Verdict:** approve. The one blocking finding from round 1 is fixed, and the fix adds no blocking defect.

### What changed since tree 0f7e70c72
- `src/hscaffold/conf/README.md` is now one of the ticket's own files. It lists the `head-to-head` section of `app.yaml` with all its keys and the fields of a criterion. It names the section's reader as the test-side catalogue `tests/e2e/benchmark/catalog/catalog.py`, not an engine module (D47).
- The same README no longer says that the engine reads every section of `app.yaml`. A new paragraph says the section is data for the benchmark only and that the engine's behaviour does not change with it.
- `tests/e2e/README.md` now lists the `catalog/`, `claim/` and `run/` folders of `benchmark/` in its tree, and gives the command for the claim tests.
- The evidence files of `tests-evidences/` were written again by the new run of checks.py.

### Acceptance criteria
In this mode only the earlier blocking finding is checked. The results of round 1 for each criterion still hold. For the README criterion (TKT-29), the evidence is the diff of `src/hscaffold/conf/README.md` (lines 37 to 39, 119, 126 and 439). Result: met.

### What to look at first
- `src/hscaffold/conf/README.md` line 119: the `head-to-head` row. Its keys match the section added to `src/hscaffold/conf/app.yaml`.
- `src/hscaffold/conf/README.md` line 126: the statement that the engine's behaviour does not change with this section. That is true: only `tests/e2e/benchmark/catalog/catalog.py` reads it.
- This ticket touches no identity, permission or company data.

### Assumptions accepted
None were reported in this round.

### Follow-ups
- `src/hscaffold/conf/README.md` line 38 uses 'catalog' in prose; it should be 'catalogue'. The new paragraph at line 126 is not wrapped like the rest of the page.
- `src/hscaffold/conf/README.md` line 127: this was there before the ticket. The `qa-runner` row sits outside the sections table, and the `qa-runner` keys table has no blank line before it, so neither renders as a table.
