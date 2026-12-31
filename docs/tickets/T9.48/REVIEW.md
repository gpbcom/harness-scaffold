## Review: T9.48, round 2 (confirm fixes)

**Verdict:** approve. No blocking findings are left.

### What changed since round 1
- The fix rewrote one paragraph of the README in `src/hscaffold/core/config/`, under "Company level". It said the company repository's lock signs the company pin, and the code does not do that.
- Now it says the company lock is optional and pins the packs the company offers, each with its hash, read by `CompanyPins`.
- It also says the company pin and its signature live in the project's `hscaffold.lock`, and that the signature comes from the signed Git tag, checked by `PackSource`.
- The test evidence was run again: `verdict.json` now passes. `pytest.txt` shows 57517 passed, 0 failed. In round 1 it showed 3 failures in `tests/layout/documentation/manual/help/test_coverage.py`.

### Acceptance criteria
Round 1 checked every acceptance criterion. This fix changes only one README paragraph and the evidence files, so no result moves. The full evidence run passes: `docs/tickets/T9.48/tests-evidences/verdict.json` and `pytest.txt`.

### What to look at first
- `src/hscaffold/core/config/README.md`, the "Company level" paragraph. I checked each new sentence against the code:
  - `module/lifecycle/company/pin/pin.py`: the methods that list and install the company's pins skip pins of kind `company`, and they refuse a pack whose content does not match the hash in the company lock.
  - `extension/registry/source/source.py:358`: `PackSource` reads the tag's signature through its repository.
  - `core/config/company/company.py:111-130`: `CompanyLevelFile.pin` reads the single company pin from the project's lock and refuses it when it is unsigned.
- This fix does not touch identity, permissions or company data isolation.

### Assumptions accepted
None were raised in this round.

### Follow-ups
None new.