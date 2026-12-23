## Review of T7.09, confirm fixes, round 3

**Verdict:** 🟢 Approve. The one blocking finding from round 2 is fixed, and the fix adds no new blocking defect.

### What changed in this round

- Step 2 of the capture section in `src/hscaffold/module/adoption/README.md` now describes the code as it is. The account guard checks the accounts declared in `gui.adopt.accounts` of `harness.yaml`, not the accounts of the screen inventory. It refuses before the application is started.
- The README now marks T7.09 as built:
  - The status note lists the capture step as built. Only T7.05, T7.07 and T7.10 are still to come.
  - The T7.09 row of the roadmap table now says "test accounts only".
  - The D28 row says T7.08 and T7.09 are built and T7.10 is not.
- The evidence files were written again from a fresh `checks.py` run on the shared branch's commit `a3a057f68ab1`, which holds `origin/develop`. Pytest: 35607 passed, 58 skipped.

### Acceptance criteria

No code changed in this round, so the criteria and the evidence accepted in rounds 1 and 2 still stand (`docs/tickets/T7.09/tests-evidences/pytest.txt`, `verdict.json`).

### What to look at first

- Lines 298 to 304 of `src/hscaffold/module/adoption/README.md`, read against `src/hscaffold/module/adoption/capture/step/step.py`, lines 186 to 193:
  - `perform` calls `CaptureAccountGuard().refuse_real(source.accounts())` before `_plan` and `_capture`. So the refusal comes before `application.initialize()`.
  - `SEAdoptionCaptureRealAccountError` maps to `ExitCode.USAGE`.
  - `CaptureSource.accounts()` (`capture/source/source.py`, lines 131 to 147) reads only `gui.adopt.accounts`.

### Assumptions accepted

None were reported in this round.

### Follow-ups

None new in this round.