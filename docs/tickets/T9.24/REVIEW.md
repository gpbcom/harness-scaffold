## Review: T9.24 (round 2, confirm fixes)

**Verdict:** 🟢 Approve. All five blocking findings from round 1 are fixed. The fix diff changes only READMEs, PLAN.md, PROGRESS.md and tests-evidences, and it adds no new blocking defect.

### What changed since round 1
- Five READMEs now describe the wiring this ticket built. Four callers use HttpExchange: HttpClient, ScreenLinks, RunningApplication and PackageIndex. HttpClient retries under AdapterCallGuard, and `wait_s` is set by `HttpClient._limited`.
- K22 now owns `src/hscaffold/extension/adapter/README.md`. The plan change is in PLAN.md and recorded as an event in PROGRESS.md, since T9.39 has merged and the file is free.
- The section of `.github/workflows/README.md` on the test-index job (section 11) no longer says that the job which holds `id-token: write` installs nothing.
- In the checks, mypy now passes, so `verdict.json` says `passed: true`. The full run on origin/develop 0422dace687b gives 52175 passed and 4453 harness tests passed.

### Acceptance criteria
These were checked in round 1 and are not re-examined here. The evidence is in `docs/tickets/T9.24/tests-evidences/` (`verdict.json`, `pytest.txt`, `mypy.txt`), and every check now passes.

### What to look at first
- `src/hscaffold/extension/adapter/README.md`, steps 3 and 4: I read them line by line against `extension/adapter/http/client.py` (`_policy`, `_limited`, `_attempt`, `_send_async`, `_send`), and every statement holds.
- `.github/workflows/README.md`, section 11: the safety claim about `id-token: write` now matches `package-pypi.yml:178`.

### Assumptions accepted
None new in this round.

### Follow-ups
- `.github/workflows/README.md`, section 12 (job `pypi`): add the same sentence about the locked runtime dependencies that section 11 now has.
- `src/hscaffold/module/board/README.md`: optionally say that `BoardSync` runs its alignment and closing through `asyncio.to_thread`.
