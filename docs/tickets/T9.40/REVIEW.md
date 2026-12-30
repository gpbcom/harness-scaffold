## Review: T9.40, round 2 (confirm fixes)

**Verdict:** approve. The one blocking finding from round 1 is fixed. The fix adds no blocking defect.

### What changed since round 1
- The capture adapter README no longer says the engine checks whether a driver supports `inspect`. It now says the mock-up render calls `inspect` on the chosen driver, and a driver without it is refused with `SECaptureUnsupportedInterfaceError`.
- The README no longer says an unknown driver name is refused when `gui.capture` is read. It now says only the name's pattern is checked on read, and an unregistered name is refused with `SECaptureDriverUnknownError` when a command resolves the driver.
- The evidence files were re-run. `tests-evidences/verdict.json` now shows `passed: true`: onto develop, ruff format, ruff check, pytest and pytest harness all pass.

### Acceptance criteria
This round changes no code, so the criteria stand as reviewed in round 1. The evidence is `docs/tickets/T9.40/tests-evidences/verdict.json` (passed), `pytest.txt` and `pytest-harness.txt` (4453 passed).

### What to look at first
- `src/hscaffold/extension/adapter/capture/README.md`, the "Versions" paragraph and "How it works" steps 1 and 6. I re-read each changed line against the code:
  - `MockupBrowser.run` in `src/hscaffold/module/spec/mockup/browser/browser.py:72` calls `inspect` with no capability check.
  - `Capture.inspect` in `src/hscaffold/extension/adapter/capture/capture.py:127-144` logs at ERROR and raises `SECaptureUnsupportedInterfaceError`.
  - `CaptureDriver.resolve` in `src/hscaffold/module/spec/capture/driver/driver.py` raises `SECaptureDriverUnknownError`.
  
  Every new statement matches what the code does. No identity, permission or company-data path is touched.

### Assumptions accepted
None new in this round.

### Follow-ups
- Re-wrap the two rewritten README lines, which run past the file's 120-character width.
- Step 6's heading "`inspect` is optional" could say plainly that only the mock-up render needs it.
