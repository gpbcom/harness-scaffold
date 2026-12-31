## Review: T9.41, round 2 (confirm fixes)

**Verdict:** approve. The one blocking finding from round 1 is fixed, and the fix adds no blocking defect.

### What changed since round 1
- The licence paragraph of the registry README now says only what the code does. The preview shows the manifest's licence and homepage. The lock records the licence and never the homepage. An index entry's licence and homepage are validated when the index is read, and nothing more is done with them.
- The `PackLicence` entry in the model README says the same thing.
- The evidence files were written again by `checks.py`, this time on the ticket's own changes merged onto `origin/develop` 39c96be54303:
  - `verdict.json` now says `passed: true`.
  - The two mypy errors from round 1 are gone. They came from the shared main checkout, and the fix changed no test file.

### Acceptance criteria
This round does not change the round-1 results. The latest evidence:
- `tests-evidences/verdict.json`: every check passed.
- `tests-evidences/pytest.txt`: 54540 passed, 67 skipped, 44 xfailed.
- `tests-evidences/mypy.txt`: no issues.
- `tests-evidences/ruff-check.txt`, `tests-evidences/ruff-format.txt`: clean.
- `readmes.py check` prints nothing.

### What to look at first
- `src/hscaffold/extension/registry/README.md:72`, read next to `src/hscaffold/extension/registry/source/source.py:222-242`.
- `src/hscaffold/model/README.md:1034`, read next to `src/hscaffold/model/extension/registry/source/pin/pin.py:73` and `src/hscaffold/model/extension/registry/source/index/entry/entry.py:52-55`.

No identity, permission or data-isolation code changed in this round.

### Assumptions accepted
None new.

### Follow-ups
- `PackIndexEntry.licence` and `.homepage` are validated but nothing in `src/` reads them. A later ticket could show them in the preview, or drop them from the entry. No criterion of T9.41 asks for either.
