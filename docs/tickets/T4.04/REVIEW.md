# 🎫 T4.04: Review note (round 3, confirm fixes)

**Verdict:** ✅ Approved · **Branch:** `ticket/T4.04`

The relayed message "Yes" answered the coordinator's question about K15's files. It is not a task for the reviewer, and nothing was done about it here.

## 🆕 What changed

- `hscaffold doctor` checks the Git host token once, through `Doctor._git_host_checks`. The duplicate `HostAccessCheck` is removed, so the token is no longer reported twice with statuses that disagree.
- GitLab branch protection is changed in place: GET the protected branch, then PATCH only `allow_force_push`. A branch that is not protected yet is POSTed. Nothing is ever DELETEd, so access levels and code owner approval are kept, and a failed write leaves the existing protection in place.
- The documentation (lifecycle README, `docs/technical/adapters/gitlab.md`) now describes the lines the doctor actually prints and the PATCH/POST protection flow.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Contract suite against a recorded GitLab API | tests-evidences/pytest.txt (tests/contract/git/host/gitlab/) | ✅ Pass |
| 2. Merge request opened, same model as GitHub | tests/adapter/git/gitlab/gitlab/test_request.py | ✅ Pass |
| 3. Automerge: merge when the pipeline succeeds | tests/adapter/git/gitlab/gitlab/test_request.py | ✅ Pass |
| 4. Latest pipeline's jobs are the checks | tests/adapter/git/gitlab/gitlab/test_pipeline.py | ✅ Pass |
| 5. Branch protection fields, the missing ones degraded | tests/adapter/git/gitlab/gitlab/test_branch.py (now also patched, never deleted) | ✅ Pass |
| 6. Markdown issue templates, loss of form fields reported | tests/adapter/git/gitlab/gitlab/test_issue.py | ✅ Pass |
| 7. Calls go to git.site / git.repository with the stored token | tests/adapter/git/gitlab/api/test_client.py | ✅ Pass |
| 8. `hscaffold doctor` reports the needed token scopes | tests/lifecycle/doctor/host/test_access.py (TestDoctorGitHost, through Doctor.diagnose()) | ✅ Pass |
| 9. Each degradation documented and tested | tests/contract/git/host/gitlab/test_documentation.py | ✅ Pass |

All checks pass in tests-evidences/verdict.json: ruff, format, mypy, and pytest with 12660 passed.

## 🔦 Look at first

- **Permissions:** `src/hscaffold/adapter/git/gitlab/gitlab.py`, `set_branch_protection` (around lines 288-300). Check the try/except/else: a 404 POSTs, any other error raises before a write, and a protected branch is PATCHed with `{"allow_force_push": ...}` only.
- **Credential secrecy:** `src/hscaffold/module/lifecycle/doctor/doctor.py`, `_git_host_checks` (lines 189-280). A 401 gives one FAIL built from the error's cause and action, with no token value. Logs carry only `type(error).__name__`.

## 🧐 Assumptions accepted

- The Git host lines are in the Git host section under the subject `gitlab`: accepted, because a single check is the point and this section already existed.
- When the scopes are not given (404), the line is INFO 'not read' and nothing is guessed: accepted, as the conservative reading of REQ-T08-05.

## 🔜 Follow-ups

- `test_the_git_host_is_checked_once` does not count the calls. Assert one `GET /user` and one `GET personal_access_tokens/self` per diagnose.
- `config_for` in `tests/lifecycle/doctor/host/conftest.py` is now unused.
- `TestDoctorGitHost` sits in `doctor/host/test_access.py`, which mirrors a deleted source file. Move it to a name that mirrors `doctor.py`.
- `IMPLEMENTATION.md` should record the two review decisions (one doctor check; PATCH or POST, never DELETE), since PLAN.md still describes the old design.