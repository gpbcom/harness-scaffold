## 🔍 Review of T4.03, round 2 (confirm fixes)

**Verdict:** Approved. The one blocking finding from round 1 is fixed, and the fix adds no new blocking defect.

### What changed since round 1
- `Doctor._git_host_checks` now also catches `SEGitHostError`, after the unauthorized branch. An unreachable, rate-limited, refused or not-found host becomes one INFO `GIT_HOST` line, `not read: <cause>`, with the adapter's action as the fix. The rest of the report still prints, so `hscaffold doctor` works offline again, as it did before this ticket.
- The log line names only `type(error).__name__`, so no credential and no message text reaches the logs.
- `StandInHost` gains an `unreachable` scenario that raises `SEGitHostUnreachableError`. Its outcome type is widened to `SEGitHostError`.

### Acceptance criteria (only the one this fix touches)
- REQ-T08-05 criterion 4 (the scopes that cannot be read are reported as not read): **met**. Evidence: `TestGitAccess.test_an_unreachable_host_is_a_not_read_line_naming_the_cause` and `TestGitAccess.test_an_unreachable_host_still_leaves_the_other_sections_reported` in `/home/guillaume/Documents/Projects/Others/harness-scaffold/tests/lifecycle/doctor/git/test_git.py`. The ticket's checks pass: `/home/guillaume/Documents/Projects/Others/harness-scaffold/docs/tickets/T4.03/tests-evidences/verdict.json` records ruff, mypy and pytest as passed, with 11346 tests passed and 15 skipped.
- The other criteria were reviewed in round 1 and are unchanged by this diff.

### What to look at first
- `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/module/lifecycle/doctor/doctor.py`, lines 210 to 228. The order of the `except` branches matters: `SEGitHostUnauthorizedError` (FAIL) must stay before its base `SEGitHostError` (INFO). The detail holds `error.cause`, which the adapter writes without the token.

### Assumptions accepted
- Every Git host failure except a refused credential is reported as INFO `not read`, not WARN or FAIL. This is the conservative reading of REQ-T08-05 criterion 4: the doctor never claims the credential is wrong when it could not check it.

### Follow-ups
- The test of the other sections should name the exact sections it expects. `_sections` repeats the setup of `_diagnose`.
- The lifecycle README could add one sentence on how the doctor reports a Git host it cannot reach.
