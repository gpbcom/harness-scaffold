## Review of T9.71, round 2 (confirm fixes)

**Verdict:** approve. The one blocking finding from round 1 is resolved, and the fix adds no new blocking defect.

### What changed since round 1
- Seven source files had been edited after the last verification, outside any task's scope. Those edits are reverted. Each file now keeps only its dictionary-field conversion: `_settings_of`, the routing entry loop, the header tuples, `part.model_dump()["data"]`, `serialize_fields`, and the `TextEntry`/`OverrideTarget` lists.
- `checks.py` ran again on the tree that will be committed. All seven files were last changed at 20:24:10 and the evidence was written from 20:24:31 on.
- The plan gained a wave 7 (K67 to K69). These three tasks make the tests type-check against the converted models and own only `tests/` files.

### Acceptance criteria
Round 2 checks only the earlier fix. The round 1 results for each criterion still hold, now backed by fresh evidence:
- `tests-evidences/ruff-format.txt`: 567 files already formatted, the seven files included. Pass.
- `tests-evidences/ruff-check.txt`: all checks passed. Pass.
- `tests-evidences/mypy.txt`: no issues in 9488 source files. Pass.
- `tests-evidences/pytest.txt`: 63139 passed, 88 skipped, 38 xfailed. Pass.
- `tests-evidences/pytest-harness.txt`: 4810 passed, 2 skipped. Pass.
- `tests-evidences/verdict.json`: `passed: true`, full mode.

### What to look at first
- `src/hscaffold/core/config/file.py`: `_settings_of` rebuilds the company settings map, and the credential check and the overlay use that map. Check that the company-level credential refusal still sees every key.
- `src/hscaffold/engine/managed/layer/merge/merge.py`: the APPEND filter now keeps entry models rather than a dict. This is the subtlest change of the conversion.
- `src/hscaffold/core/http/exchange/exchange.py`: the headers are sent as a list of tuples built from the entry models.

### Assumptions accepted
None new in this round.

### Follow-ups
- `docs/tickets/T9.71/PLAN.md`: wave 7 was added after the plan was approved, and the approval line was left as it was. It only touches tests, but the person should confirm it (TKT-11).
