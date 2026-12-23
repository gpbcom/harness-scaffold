# 🎫 T4.04: GitLab adapter

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Lets the engine use GitLab as a Git host, on gitlab.com or a self-managed instance: merge requests stand for pull requests, with labels, merge when the pipeline succeeds, pipeline jobs as checks and protected branches.
- Runs the contract suite of T4.02 against a recorded GitLab API.
- Says plainly what GitLab cannot do (issue forms, pipeline template, required checks) as degradations.
- Makes `hscaffold doctor` report the token scopes the adapter needs, and documents them.

## 🏗️ How it works

1. **Registration:** the adapter is a `hscaffold.git_hosts` entry point named `gitlab`, in [`pyproject.toml:24`](../../../pyproject.toml#L24), so the host resolver finds it by name.
2. **Calls:** every request goes through `GitLabApi`, [`src/hscaffold/adapter/git/gitlab/api/client.py:31`](../../../src/hscaffold/adapter/git/gitlab/api/client.py#L31). `_send` ([line 302](../../../src/hscaffold/adapter/git/gitlab/api/client.py#L302)) sends a request with the stored token and retries after a rate limit, `_failure` ([line 195](../../../src/hscaffold/adapter/git/gitlab/api/client.py#L195)) turns an HTTP error into a typed Git host error, and `get`, `post`, `put`, `patch`, `delete` and `get_all` ([lines 394-464](../../../src/hscaffold/adapter/git/gitlab/api/client.py#L394-L464)) are the public surface.
3. **The adapter:** `GitLabAdapter` ([`src/hscaffold/adapter/git/gitlab/gitlab.py:44`](../../../src/hscaffold/adapter/git/gitlab/gitlab.py#L44)) implements the Git host interface on those calls and reads the GitLab answers through small readers: accounts ([`account.py:15`](../../../src/hscaffold/adapter/git/gitlab/account/account.py#L15)), merge requests ([`request.py:20`](../../../src/hscaffold/adapter/git/gitlab/merge/request.py#L20)), pipeline jobs ([`job.py:17`](../../../src/hscaffold/adapter/git/gitlab/pipeline/job.py#L17)) and protected branches ([`protection.py:14`](../../../src/hscaffold/adapter/git/gitlab/protection/protection.py#L14)).
4. **Access:** `check_access` ([`gitlab.py:376`](../../../src/hscaffold/adapter/git/gitlab/gitlab.py#L376)) reads `/user` then `/personal_access_tokens/self`. A 404 on the second gives a degradation, never a guessed scope.
5. **Merge requests and automerge:** `open_pull_request` ([line 457](../../../src/hscaffold/adapter/git/gitlab/gitlab.py#L457)) opens the merge request, `enable_automerge` ([line 567](../../../src/hscaffold/adapter/git/gitlab/gitlab.py#L567)) sets `merge_when_pipeline_succeeds`.
6. **Checks and approvals:** `check_status` ([line 588](../../../src/hscaffold/adapter/git/gitlab/gitlab.py#L588)) reads the jobs of the latest pipeline as checks. Approvals are replayed from the merge request's system notes by `to_approvals` ([`request.py:168`](../../../src/hscaffold/adapter/git/gitlab/merge/request.py#L168)).
7. **Branch protection:** `_set_branch_protection` ([`gitlab.py:278`](../../../src/hscaffold/adapter/git/gitlab/gitlab.py#L278)) reads the protected branch. A not-found answer gives a POST, a protected branch gets a PATCH of `allow_force_push` only. Nothing is deleted. It returns a degradation for the required checks, approvals and signed commits GitLab does not set this way.
8. **Degradations:** `degradations` ([line 352](../../../src/hscaffold/adapter/git/gitlab/gitlab.py#L352)) lists the three standing ones. `issue_form_files` ([line 708](../../../src/hscaffold/adapter/git/gitlab/gitlab.py#L708)) gives the Markdown templates [`bug.md`](../../../src/hscaffold/adapter/git/gitlab/templates/issue/bug.md) and [`feature.md`](../../../src/hscaffold/adapter/git/gitlab/templates/issue/feature.md). `pipeline_files` ([line 720](../../../src/hscaffold/adapter/git/gitlab/gitlab.py#L720)) reports no pipeline template yet.
9. **Doctor:** `hscaffold doctor` calls `_git_host_checks` once ([`doctor.py:380`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L380), defined at [line 189](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L189)), which asks the adapter through the resolver and prints OK, WARN, INFO or FAIL lines with no token value.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/technical/README.md`](../../../docs/technical/README.md) | Modified | [13-14](../../../docs/technical/README.md#L13), [75-76](../../../docs/technical/README.md#L75), [83](../../../docs/technical/README.md#L83) | +5 | −3 |
| [`docs/technical/adapters/gitlab.md`](../../../docs/technical/adapters/gitlab.md) | Added | [1-130](../../../docs/technical/adapters/gitlab.md#L1) | +130 | −0 |
| [`docs/technical/index.md`](../../../docs/technical/index.md) | Modified | [8](../../../docs/technical/index.md#L8) | +1 | −0 |
| [`mkdocs.yml`](../../../mkdocs.yml) | Modified | [56](../../../mkdocs.yml#L56) | +1 | −0 |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [24](../../../pyproject.toml#L24) | +1 | −0 |
| [`src/hscaffold/adapter/git/gitlab/README.md`](../../../src/hscaffold/adapter/git/gitlab/README.md) | Modified | [1-3](../../../src/hscaffold/adapter/git/gitlab/README.md#L1), [5-10](../../../src/hscaffold/adapter/git/gitlab/README.md#L5), [12-191](../../../src/hscaffold/adapter/git/gitlab/README.md#L12) | +189 | −3 |
| [`src/hscaffold/adapter/git/gitlab/account/__init__.py`](../../../src/hscaffold/adapter/git/gitlab/account/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/git/gitlab/account/account.py`](../../../src/hscaffold/adapter/git/gitlab/account/account.py) | Added | [1-51](../../../src/hscaffold/adapter/git/gitlab/account/account.py#L1) | +51 | −0 |
| [`src/hscaffold/adapter/git/gitlab/api/__init__.py`](../../../src/hscaffold/adapter/git/gitlab/api/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/git/gitlab/api/client.py`](../../../src/hscaffold/adapter/git/gitlab/api/client.py) | Added | [1-484](../../../src/hscaffold/adapter/git/gitlab/api/client.py#L1) | +484 | −0 |
| [`src/hscaffold/adapter/git/gitlab/gitlab.py`](../../../src/hscaffold/adapter/git/gitlab/gitlab.py) | Added | [1-743](../../../src/hscaffold/adapter/git/gitlab/gitlab.py#L1) | +743 | −0 |
| [`src/hscaffold/adapter/git/gitlab/merge/__init__.py`](../../../src/hscaffold/adapter/git/gitlab/merge/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/git/gitlab/merge/request.py`](../../../src/hscaffold/adapter/git/gitlab/merge/request.py) | Added | [1-190](../../../src/hscaffold/adapter/git/gitlab/merge/request.py#L1) | +190 | −0 |
| [`src/hscaffold/adapter/git/gitlab/pipeline/__init__.py`](../../../src/hscaffold/adapter/git/gitlab/pipeline/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/git/gitlab/pipeline/job.py`](../../../src/hscaffold/adapter/git/gitlab/pipeline/job.py) | Added | [1-141](../../../src/hscaffold/adapter/git/gitlab/pipeline/job.py#L1) | +141 | −0 |
| [`src/hscaffold/adapter/git/gitlab/protection/__init__.py`](../../../src/hscaffold/adapter/git/gitlab/protection/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/git/gitlab/protection/protection.py`](../../../src/hscaffold/adapter/git/gitlab/protection/protection.py) | Added | [1-135](../../../src/hscaffold/adapter/git/gitlab/protection/protection.py#L1) | +135 | −0 |
| [`src/hscaffold/adapter/git/gitlab/templates/issue/bug.md`](../../../src/hscaffold/adapter/git/gitlab/templates/issue/bug.md) | Added | [1-29](../../../src/hscaffold/adapter/git/gitlab/templates/issue/bug.md#L1) | +29 | −0 |
| [`src/hscaffold/adapter/git/gitlab/templates/issue/feature.md`](../../../src/hscaffold/adapter/git/gitlab/templates/issue/feature.md) | Added | [1-22](../../../src/hscaffold/adapter/git/gitlab/templates/issue/feature.md#L1) | +22 | −0 |
| [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) | Modified | [196-205](../../../src/hscaffold/module/lifecycle/README.md#L196) | +10 | −0 |
| [`tests/adapter/git/gitlab/account/test_account.py`](../../../tests/adapter/git/gitlab/account/test_account.py) | Added | [1-55](../../../tests/adapter/git/gitlab/account/test_account.py#L1) | +55 | −0 |
| [`tests/adapter/git/gitlab/api/cassette/client.yaml`](../../../tests/adapter/git/gitlab/api/cassette/client.yaml) | Added | [1-54](../../../tests/adapter/git/gitlab/api/cassette/client.yaml#L1) | +54 | −0 |
| [`tests/adapter/git/gitlab/api/cassette/failure.yaml`](../../../tests/adapter/git/gitlab/api/cassette/failure.yaml) | Added | [1-80](../../../tests/adapter/git/gitlab/api/cassette/failure.yaml#L1) | +80 | −0 |
| [`tests/adapter/git/gitlab/api/conftest.py`](../../../tests/adapter/git/gitlab/api/conftest.py) | Added | [1-57](../../../tests/adapter/git/gitlab/api/conftest.py#L1) | +57 | −0 |
| [`tests/adapter/git/gitlab/api/test_client.py`](../../../tests/adapter/git/gitlab/api/test_client.py) | Added | [1-242](../../../tests/adapter/git/gitlab/api/test_client.py#L1) | +242 | −0 |
| [`tests/adapter/git/gitlab/gitlab/cassette/access.yaml`](../../../tests/adapter/git/gitlab/gitlab/cassette/access.yaml) | Added | [1-26](../../../tests/adapter/git/gitlab/gitlab/cassette/access.yaml#L1) | +26 | −0 |
| [`tests/adapter/git/gitlab/gitlab/cassette/branch.yaml`](../../../tests/adapter/git/gitlab/gitlab/cassette/branch.yaml) | Added | [1-89](../../../tests/adapter/git/gitlab/gitlab/cassette/branch.yaml#L1) | +89 | −0 |
| [`tests/adapter/git/gitlab/gitlab/cassette/issue.yaml`](../../../tests/adapter/git/gitlab/gitlab/cassette/issue.yaml) | Added | [1-52](../../../tests/adapter/git/gitlab/gitlab/cassette/issue.yaml#L1) | +52 | −0 |
| [`tests/adapter/git/gitlab/gitlab/cassette/pipeline.yaml`](../../../tests/adapter/git/gitlab/gitlab/cassette/pipeline.yaml) | Added | [1-58](../../../tests/adapter/git/gitlab/gitlab/cassette/pipeline.yaml#L1) | +58 | −0 |
| [`tests/adapter/git/gitlab/gitlab/cassette/request.yaml`](../../../tests/adapter/git/gitlab/gitlab/cassette/request.yaml) | Added | [1-112](../../../tests/adapter/git/gitlab/gitlab/cassette/request.yaml#L1) | +112 | −0 |
| [`tests/adapter/git/gitlab/gitlab/conftest.py`](../../../tests/adapter/git/gitlab/gitlab/conftest.py) | Added | [1-71](../../../tests/adapter/git/gitlab/gitlab/conftest.py#L1) | +71 | −0 |
| [`tests/adapter/git/gitlab/gitlab/test_access.py`](../../../tests/adapter/git/gitlab/gitlab/test_access.py) | Added | [1-89](../../../tests/adapter/git/gitlab/gitlab/test_access.py#L1) | +89 | −0 |
| [`tests/adapter/git/gitlab/gitlab/test_branch.py`](../../../tests/adapter/git/gitlab/gitlab/test_branch.py) | Added | [1-273](../../../tests/adapter/git/gitlab/gitlab/test_branch.py#L1) | +273 | −0 |
| [`tests/adapter/git/gitlab/gitlab/test_issue.py`](../../../tests/adapter/git/gitlab/gitlab/test_issue.py) | Added | [1-142](../../../tests/adapter/git/gitlab/gitlab/test_issue.py#L1) | +142 | −0 |
| [`tests/adapter/git/gitlab/gitlab/test_pipeline.py`](../../../tests/adapter/git/gitlab/gitlab/test_pipeline.py) | Added | [1-144](../../../tests/adapter/git/gitlab/gitlab/test_pipeline.py#L1) | +144 | −0 |
| [`tests/adapter/git/gitlab/gitlab/test_request.py`](../../../tests/adapter/git/gitlab/gitlab/test_request.py) | Added | [1-289](../../../tests/adapter/git/gitlab/gitlab/test_request.py#L1) | +289 | −0 |
| [`tests/adapter/git/gitlab/merge/test_request.py`](../../../tests/adapter/git/gitlab/merge/test_request.py) | Added | [1-251](../../../tests/adapter/git/gitlab/merge/test_request.py#L1) | +251 | −0 |
| [`tests/adapter/git/gitlab/pipeline/test_job.py`](../../../tests/adapter/git/gitlab/pipeline/test_job.py) | Added | [1-113](../../../tests/adapter/git/gitlab/pipeline/test_job.py#L1) | +113 | −0 |
| [`tests/adapter/git/gitlab/protection/test_protection.py`](../../../tests/adapter/git/gitlab/protection/test_protection.py) | Added | [1-135](../../../tests/adapter/git/gitlab/protection/test_protection.py#L1) | +135 | −0 |
| [`tests/contract/.graphify/GRAPH_REPORT.md`](../../../tests/contract/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +74 | −42 |
| [`tests/contract/.graphify/graph.svg`](../../../tests/contract/.graphify/graph.svg) | Modified | 🔄 generated | +18369 | −14854 |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Modified | [381-382](../../../tests/contract/README.md#L381) | +2 | −1 |
| [`tests/contract/git/host/gitlab/cassette/contract.yaml`](../../../tests/contract/git/host/gitlab/cassette/contract.yaml) | Added | [1-152](../../../tests/contract/git/host/gitlab/cassette/contract.yaml#L1) | +152 | −0 |
| [`tests/contract/git/host/gitlab/conftest.py`](../../../tests/contract/git/host/gitlab/conftest.py) | Added | [1-32](../../../tests/contract/git/host/gitlab/conftest.py#L1) | +32 | −0 |
| [`tests/contract/git/host/gitlab/recorded/cassette/sample.yaml`](../../../tests/contract/git/host/gitlab/recorded/cassette/sample.yaml) | Added | [1-20](../../../tests/contract/git/host/gitlab/recorded/cassette/sample.yaml#L1) | +20 | −0 |
| [`tests/contract/git/host/gitlab/recorded/handler.py`](../../../tests/contract/git/host/gitlab/recorded/handler.py) | Added | [1-37](../../../tests/contract/git/host/gitlab/recorded/handler.py#L1) | +37 | −0 |
| [`tests/contract/git/host/gitlab/recorded/server.py`](../../../tests/contract/git/host/gitlab/recorded/server.py) | Added | [1-94](../../../tests/contract/git/host/gitlab/recorded/server.py#L1) | +94 | −0 |
| [`tests/contract/git/host/gitlab/recorded/test_server.py`](../../../tests/contract/git/host/gitlab/recorded/test_server.py) | Added | [1-87](../../../tests/contract/git/host/gitlab/recorded/test_server.py#L1) | +87 | −0 |
| [`tests/contract/git/host/gitlab/test_contract.py`](../../../tests/contract/git/host/gitlab/test_contract.py) | Added | [1-90](../../../tests/contract/git/host/gitlab/test_contract.py#L1) | +90 | −0 |
| [`tests/contract/git/host/gitlab/test_documentation.py`](../../../tests/contract/git/host/gitlab/test_documentation.py) | Added | [1-24](../../../tests/contract/git/host/gitlab/test_documentation.py#L1) | +24 | −0 |
| [`tests/contract/git/host/gitlab/test_secrecy.py`](../../../tests/contract/git/host/gitlab/test_secrecy.py) | Added | [1-55](../../../tests/contract/git/host/gitlab/test_secrecy.py#L1) | +55 | −0 |
| [`tests/lifecycle/doctor/helpers.py`](../../../tests/lifecycle/doctor/helpers.py) | Modified | [89](../../../tests/lifecycle/doctor/helpers.py#L89) | +1 | −1 |
| [`tests/lifecycle/doctor/host/cassette/access.yaml`](../../../tests/lifecycle/doctor/host/cassette/access.yaml) | Added | [1-17](../../../tests/lifecycle/doctor/host/cassette/access.yaml#L1) | +17 | −0 |
| [`tests/lifecycle/doctor/host/cassette/missing.yaml`](../../../tests/lifecycle/doctor/host/cassette/missing.yaml) | Added | [1-17](../../../tests/lifecycle/doctor/host/cassette/missing.yaml#L1) | +17 | −0 |
| [`tests/lifecycle/doctor/host/conftest.py`](../../../tests/lifecycle/doctor/host/conftest.py) | Added | [1-68](../../../tests/lifecycle/doctor/host/conftest.py#L1) | +68 | −0 |
| [`tests/lifecycle/doctor/host/test_access.py`](../../../tests/lifecycle/doctor/host/test_access.py) | Added | [1-73](../../../tests/lifecycle/doctor/host/test_access.py#L1) | +73 | −0 |
| **56 files** | | | **+23676** | **−14904** |
<!-- /changes -->

- [`src/hscaffold/adapter/git/gitlab/`](../../../src/hscaffold/adapter/git/gitlab/gitlab.py): the adapter, its API client and four readers (new, see steps 2 to 8), plus its [README](../../../src/hscaffold/adapter/git/gitlab/README.md).
- [`pyproject.toml:24`](../../../pyproject.toml#L24): the `gitlab` entry point.
- [`tests/adapter/git/gitlab/`](../../../tests/adapter/git/gitlab/gitlab/test_branch.py): unit tests with recorded cassettes for the client, the adapter and each reader.
- [`tests/contract/git/host/gitlab/`](../../../tests/contract/git/host/gitlab/test_contract.py): the contract suite, a recorded server ([`server.py`](../../../tests/contract/git/host/gitlab/recorded/server.py)), a documentation test and a secrecy test; the contract [README](../../../tests/contract/README.md) and graph are refreshed.
- [`tests/lifecycle/doctor/host/test_access.py`](../../../tests/lifecycle/doctor/host/test_access.py), [`helpers.py`](../../../tests/lifecycle/doctor/helpers.py): the doctor's Git host lines driven through `Doctor.diagnose()` on a GitLab project.
- [`docs/technical/adapters/gitlab.md`](../../../docs/technical/adapters/gitlab.md), [`docs/technical/index.md:8`](../../../docs/technical/index.md#L8), [`docs/technical/README.md`](../../../docs/technical/README.md), [`mkdocs.yml:56`](../../../mkdocs.yml#L56), [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md): the token scopes, degradations and menu entries.

## 🧪 How to test it

```bash
uv run pytest tests/adapter/git/gitlab -n 2
uv run pytest tests/contract/git/host/gitlab -n 2
uv run pytest tests/lifecycle/doctor/host -n 2
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 12660 passed, 16 skipped.
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt), [mypy](tests-evidences/mypy.txt): pass.
- [Harness tests](tests-evidences/pytest-harness.txt), [onto develop](tests-evidences/onto-develop.txt), [ticket refs](tests-evidences/ticket-refs.txt), [verdict](tests-evidences/verdict.json): pass.

## 🧐 Assumptions accepted

- The doctor's Git host lines sit in the Git host section under the host's subject (`gitlab`), not in the project-scope section the plan proposed. This keeps a single check and matches the section the doctor already had.
- When GitLab gives no scopes (404 on `personal_access_tokens/self`), the line is INFO "not read: <reason> <instead>". This is the most conservative reading of REQ-T08-05 AC3 and AC4: nothing is guessed.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/adapter/git/gitlab/api/client.py`](../../../src/hscaffold/adapter/git/gitlab/api/client.py) | urllib's redirect handler copies request headers, PRIVATE-TOKEN included, onto a 30x to any host, and an http git.site sends the token in clear. Refuse redirects, or drop the token on a cross-host redirect, and warn on (or refuse) an http site other than loopback. Do this in all three clients at once. |
| [`src/hscaffold/adapter/git/gitlab/gitlab.py`](../../../src/hscaffold/adapter/git/gitlab/gitlab.py) | check_status takes any all-digit ref as a merge request number, so a branch named '2024' is misread, and it takes any SHA shorter than 40 characters as a branch. pipeline_files picks its degradation by index (degradations()[1]): pick it by operation name instead. |
| [`src/hscaffold/adapter/git/gitlab/protection/protection.py`](../../../src/hscaffold/adapter/git/gitlab/protection/protection.py) | NOTE_CHECKS_REQUIRED holds a semicolon. Split it into two sentences. |
| [`src/hscaffold/adapter/git/gitlab/merge/request.py`](../../../src/hscaffold/adapter/git/gitlab/merge/request.py) | Approvals are found by matching the exact English text of the system notes. Check the replayed result against the /merge_requests/:iid/approvals endpoint, so that a wording change in GitLab does not silently empty the approvals. |
| [`src/hscaffold/adapter/git/README.md`](../../../src/hscaffold/adapter/git/README.md) | The parent README is still a five-line stub that names none of the GitHub, GitLab or Bitbucket adapters (already so before this ticket). Give it the root README's shape when the adapters' READMEs are next touched. |
| [`src/hscaffold/adapter/git/gitlab/api/client.py:439-452`](../../../src/hscaffold/adapter/git/gitlab/api/client.py#L439-L452), [`tests/adapter/git/gitlab/api/test_client.py`](../../../tests/adapter/git/gitlab/api/test_client.py) | GitLabApi.patch is now used by the branch protection, but no test of test_client.py sends a PATCH to the recorded server. Add one, with its JSON body and parsed answer. |
| [`tests/lifecycle/doctor/host/test_access.py`](../../../tests/lifecycle/doctor/host/test_access.py) | test_the_git_host_is_checked_once only checks that every gitlab line is in the GIT_HOST section. Also assert exactly one GET /api/v4/user and one GET /api/v4/personal_access_tokens/self per diagnose(). |
| [`tests/lifecycle/doctor/host/conftest.py`](../../../tests/lifecycle/doctor/host/conftest.py) | The config_for fixture is unused now that HostAccessCheck is gone. Remove it. |
| [`tests/lifecycle/doctor/host/test_access.py`](../../../tests/lifecycle/doctor/host/test_access.py) | TestDoctorGitHost tests Doctor.diagnose() but sits in a file that mirrors a deleted source file. Move it to a name that mirrors doctor.py, for example tests/lifecycle/doctor/git/test_host.py, keeping the five-file limit. |
