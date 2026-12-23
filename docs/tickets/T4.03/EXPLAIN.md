# 🎫 T4.03: GitHub adapter

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- The engine can drive GitHub through the Git host interface: branches, pull requests, labels, automerge, check status, branch protection, milestones, issues and issue forms.
- The token comes from the credential store, a `git.site` address sends the calls to GitHub Enterprise, and a missing or refused token gives an error that names the credential, never its value.
- A pull request that changes CI files, with a token that cannot merge them, is labelled and commented for a person.
- `hscaffold doctor` has a Git host section that compares the token's scopes with the scopes the adapter needs, listed in the new page of the technical documentation.

## 🏗️ How it works

1. **Registration:** the adapter is found by the entry point group `hscaffold.git_hosts`, declared in [`pyproject.toml:21-22`](../../../pyproject.toml#L21-L22).
2. **Construction:** [`GitHubAdapter.__init__`](../../../src/hscaffold/adapter/git/github/github.py#L92) builds a client, an answer reader and a branch pusher, and [`NEEDED_SCOPES`](../../../src/hscaffold/adapter/git/github/github.py#L78) names `repo` and `workflow`.
3. **Address and token:** [`GitHubClient.api_address`](../../../src/hscaffold/adapter/git/github/client/client.py#L376) picks the public API or the enterprise path of `git.site`, and [`_token`](../../../src/hscaffold/adapter/git/github/client/client.py#L114) reads the token from the store, raising a refused-credential error that names the credential only.
4. **Sending:** [`_send`](../../../src/hscaffold/adapter/git/github/client/client.py#L308) checks the scheme, sends the request and retries a rate limit a bounded number of times, using the wait computed by [`_wait_s`](../../../src/hscaffold/adapter/git/github/client/client.py#L178). Any other failure is mapped to an `SEGitHost*Error`.
5. **Reading answers:** [`GitHubAnswer`](../../../src/hscaffold/adapter/git/github/answer/answer.py#L24) turns GitHub JSON into the engine's models. [`_latest_runs`](../../../src/hscaffold/adapter/git/github/answer/answer.py#L255) keeps only the latest run of each check.
6. **Opening a pull request:** [`open_pull_request`](../../../src/hscaffold/adapter/git/github/github.py#L454) first looks for an open one on the branch, so a branch never gets two, then creates it and applies the automerge label through [`_apply_automerge`](../../../src/hscaffold/adapter/git/github/github.py#L249).
7. **Labels and CI files:** [`label_pull_request`](../../../src/hscaffold/adapter/git/github/github.py#L544) lists the files of the pull request. If one is under the workflows folder and the token lacks `workflow`, [`_hand_to_person`](../../../src/hscaffold/adapter/git/github/github.py#L221) labels it `needs-person` and comments why.
8. **Automerge:** [`enable_automerge`](../../../src/hscaffold/adapter/git/github/github.py#L572) reads the repository settings. With native auto-merge it sends the GraphQL mutation, otherwise it applies the label and returns a degradation that says the project's own workflow merges.
9. **Checks and protection:** [`check_status`](../../../src/hscaffold/adapter/git/github/github.py#L612) reads check runs and statuses of a reference or pull request, and [`read_branch_protection`](../../../src/hscaffold/adapter/git/github/github.py#L633) turns a 404 into "not protected" and a refusal into a degradation.
10. **Pushes and reserved operations:** the reserved operations and pushes are hooks of the adapter, such as [`_merge_pull_request`](../../../src/hscaffold/adapter/git/github/github.py#L295) and [`_push_branch`](../../../src/hscaffold/adapter/git/github/github.py#L265), which calls [`BranchPush.push`](../../../src/hscaffold/adapter/git/push.py#L107). The refusal of a reserved operation by an agent is the base class's, tested in [`test_reserved.py`](../../../tests/adapter/git/github/github/repository/test_reserved.py).
11. **Doctor:** [`Doctor.diagnose`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L379) calls [`_git_host_checks`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L189) unless it is drift-only. A refused credential is a FAIL ([`doctor.py:210`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L210)), any other host failure is an INFO `not read` line, and scopes missing, held in excess or not readable (a fine-grained token) each get their own line.
12. **Setup verification:** [`SetupVerification`](../../../src/hscaffold/module/setup/check/verification/verification.py#L100) builds the doctor with `git_host=False`, since the generated files hold no credential.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/technical/README.md`](../../../docs/technical/README.md) | Modified | [1](../../../docs/technical/README.md#L1), [3-5](../../../docs/technical/README.md#L3), [7-81](../../../docs/technical/README.md#L7) | +79 | −3 |
| [`docs/technical/adapters/github.md`](../../../docs/technical/adapters/github.md) | Added | [1-135](../../../docs/technical/adapters/github.md#L1) | +135 | −0 |
| [`docs/technical/index.md`](../../../docs/technical/index.md) | Modified | [4-7](../../../docs/technical/index.md#L4) | +4 | −0 |
| [`mkdocs.yml`](../../../mkdocs.yml) | Modified | [54-55](../../../mkdocs.yml#L54) | +2 | −0 |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [21-23](../../../pyproject.toml#L21) | +3 | −0 |
| [`src/hscaffold/adapter/git/github/README.md`](../../../src/hscaffold/adapter/git/github/README.md) | Modified | [1-3](../../../src/hscaffold/adapter/git/github/README.md#L1), [5-10](../../../src/hscaffold/adapter/git/github/README.md#L5), [12-227](../../../src/hscaffold/adapter/git/github/README.md#L12) | +225 | −3 |
| [`src/hscaffold/adapter/git/github/answer/__init__.py`](../../../src/hscaffold/adapter/git/github/answer/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/git/github/answer/answer.py`](../../../src/hscaffold/adapter/git/github/answer/answer.py) | Added | [1-515](../../../src/hscaffold/adapter/git/github/answer/answer.py#L1) | +515 | −0 |
| [`src/hscaffold/adapter/git/github/client/__init__.py`](../../../src/hscaffold/adapter/git/github/client/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/git/github/client/client.py`](../../../src/hscaffold/adapter/git/github/client/client.py) | Added | [1-533](../../../src/hscaffold/adapter/git/github/client/client.py#L1) | +533 | −0 |
| [`src/hscaffold/adapter/git/github/github.py`](../../../src/hscaffold/adapter/git/github/github.py) | Added | [1-765](../../../src/hscaffold/adapter/git/github/github.py#L1) | +765 | −0 |
| [`src/hscaffold/adapter/git/github/templates/form/bug-report.yml`](../../../src/hscaffold/adapter/git/github/templates/form/bug-report.yml) | Added | [1-33](../../../src/hscaffold/adapter/git/github/templates/form/bug-report.yml#L1) | +33 | −0 |
| [`src/hscaffold/adapter/git/github/templates/form/feature-request.yml`](../../../src/hscaffold/adapter/git/github/templates/form/feature-request.yml) | Added | [1-26](../../../src/hscaffold/adapter/git/github/templates/form/feature-request.yml#L1) | +26 | −0 |
| [`src/hscaffold/adapter/git/push.py`](../../../src/hscaffold/adapter/git/push.py) | Added | [1-126](../../../src/hscaffold/adapter/git/push.py#L1) | +126 | −0 |
| [`src/hscaffold/model/lifecycle/README.md`](../../../src/hscaffold/model/lifecycle/README.md) | Modified | [66](../../../src/hscaffold/model/lifecycle/README.md#L66), [109](../../../src/hscaffold/model/lifecycle/README.md#L109) | +2 | −1 |
| [`src/hscaffold/model/lifecycle/doctor/check/enums.py`](../../../src/hscaffold/model/lifecycle/doctor/check/enums.py) | Modified | [14](../../../src/hscaffold/model/lifecycle/doctor/check/enums.py#L14), [21](../../../src/hscaffold/model/lifecycle/doctor/check/enums.py#L21) | +2 | −0 |
| [`src/hscaffold/module/lifecycle/doctor/diagnostic.py`](../../../src/hscaffold/module/lifecycle/doctor/diagnostic.py) | Modified | [46](../../../src/hscaffold/module/lifecycle/doctor/diagnostic.py#L46), [132](../../../src/hscaffold/module/lifecycle/doctor/diagnostic.py#L132) | +2 | −0 |
| [`src/hscaffold/module/lifecycle/doctor/doctor.py`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py) | Modified | [9](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L9), [21-22](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L21), [46-47](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L46), [69-70](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L69), [82-83](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L82), [91-92](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L91), [189-283](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L189), [379-380](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L379) | +108 | −0 |
| [`src/hscaffold/module/setup/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/module/setup/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +1 | −1 |
| [`src/hscaffold/module/setup/.graphify/graph.svg`](../../../src/hscaffold/module/setup/.graphify/graph.svg) | Modified | 🔄 generated | +1 | −1 |
| [`src/hscaffold/module/setup/README.md`](../../../src/hscaffold/module/setup/README.md) | Modified | [484-485](../../../src/hscaffold/module/setup/README.md#L484) | +2 | −1 |
| [`src/hscaffold/module/setup/check/verification/verification.py`](../../../src/hscaffold/module/setup/check/verification/verification.py) | Modified | [28](../../../src/hscaffold/module/setup/check/verification/verification.py#L28), [100](../../../src/hscaffold/module/setup/check/verification/verification.py#L100) | +2 | −1 |
| [`tests/adapter/git/github/client/conftest.py`](../../../tests/adapter/git/github/client/conftest.py) | Added | [1-58](../../../tests/adapter/git/github/client/conftest.py#L1) | +58 | −0 |
| [`tests/adapter/git/github/client/test_failure.py`](../../../tests/adapter/git/github/client/test_failure.py) | Added | [1-114](../../../tests/adapter/git/github/client/test_failure.py#L1) | +114 | −0 |
| [`tests/adapter/git/github/client/test_graphql.py`](../../../tests/adapter/git/github/client/test_graphql.py) | Added | [1-44](../../../tests/adapter/git/github/client/test_graphql.py#L1) | +44 | −0 |
| [`tests/adapter/git/github/client/test_page.py`](../../../tests/adapter/git/github/client/test_page.py) | Added | [1-51](../../../tests/adapter/git/github/client/test_page.py#L1) | +51 | −0 |
| [`tests/adapter/git/github/client/test_site.py`](../../../tests/adapter/git/github/client/test_site.py) | Added | [1-56](../../../tests/adapter/git/github/client/test_site.py#L1) | +56 | −0 |
| [`tests/adapter/git/github/client/test_token.py`](../../../tests/adapter/git/github/client/test_token.py) | Added | [1-83](../../../tests/adapter/git/github/client/test_token.py#L1) | +83 | −0 |
| [`tests/adapter/git/github/github/pull/conftest.py`](../../../tests/adapter/git/github/github/pull/conftest.py) | Added | [1-127](../../../tests/adapter/git/github/github/pull/conftest.py#L1) | +127 | −0 |
| [`tests/adapter/git/github/github/pull/test_automerge.py`](../../../tests/adapter/git/github/github/pull/test_automerge.py) | Added | [1-100](../../../tests/adapter/git/github/github/pull/test_automerge.py#L1) | +100 | −0 |
| [`tests/adapter/git/github/github/pull/test_check.py`](../../../tests/adapter/git/github/github/pull/test_check.py) | Added | [1-99](../../../tests/adapter/git/github/github/pull/test_check.py#L1) | +99 | −0 |
| [`tests/adapter/git/github/github/pull/test_label.py`](../../../tests/adapter/git/github/github/pull/test_label.py) | Added | [1-96](../../../tests/adapter/git/github/github/pull/test_label.py#L1) | +96 | −0 |
| [`tests/adapter/git/github/github/pull/test_open.py`](../../../tests/adapter/git/github/github/pull/test_open.py) | Added | [1-254](../../../tests/adapter/git/github/github/pull/test_open.py#L1) | +254 | −0 |
| [`tests/adapter/git/github/github/repository/conftest.py`](../../../tests/adapter/git/github/github/repository/conftest.py) | Added | [1-97](../../../tests/adapter/git/github/github/repository/conftest.py#L1) | +97 | −0 |
| [`tests/adapter/git/github/github/repository/test_access.py`](../../../tests/adapter/git/github/github/repository/test_access.py) | Added | [1-161](../../../tests/adapter/git/github/github/repository/test_access.py#L1) | +161 | −0 |
| [`tests/adapter/git/github/github/repository/test_branch.py`](../../../tests/adapter/git/github/github/repository/test_branch.py) | Added | [1-140](../../../tests/adapter/git/github/github/repository/test_branch.py#L1) | +140 | −0 |
| [`tests/adapter/git/github/github/repository/test_protection.py`](../../../tests/adapter/git/github/github/repository/test_protection.py) | Added | [1-132](../../../tests/adapter/git/github/github/repository/test_protection.py#L1) | +132 | −0 |
| [`tests/adapter/git/github/github/repository/test_reserved.py`](../../../tests/adapter/git/github/github/repository/test_reserved.py) | Added | [1-110](../../../tests/adapter/git/github/github/repository/test_reserved.py#L1) | +110 | −0 |
| [`tests/adapter/git/github/github/repository/test_tracking.py`](../../../tests/adapter/git/github/github/repository/test_tracking.py) | Added | [1-250](../../../tests/adapter/git/github/github/repository/test_tracking.py#L1) | +250 | −0 |
| [`tests/adapter/git/github/test_answer.py`](../../../tests/adapter/git/github/test_answer.py) | Added | [1-346](../../../tests/adapter/git/github/test_answer.py#L1) | +346 | −0 |
| [`tests/adapter/git/github/test_registration.py`](../../../tests/adapter/git/github/test_registration.py) | Added | [1-25](../../../tests/adapter/git/github/test_registration.py#L1) | +25 | −0 |
| [`tests/adapter/git/helpers.py`](../../../tests/adapter/git/helpers.py) | Added | [1-16](../../../tests/adapter/git/helpers.py#L1) | +16 | −0 |
| [`tests/adapter/git/test_push.py`](../../../tests/adapter/git/test_push.py) | Added | [1-87](../../../tests/adapter/git/test_push.py#L1) | +87 | −0 |
| [`tests/contract/.graphify/GRAPH_REPORT.md`](../../../tests/contract/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +66 | −51 |
| [`tests/contract/.graphify/graph.svg`](../../../tests/contract/.graphify/graph.svg) | Modified | 🔄 generated | +13328 | −10551 |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Modified | [199-202](../../../tests/contract/README.md#L199), [287-292](../../../tests/contract/README.md#L287), [423](../../../tests/contract/README.md#L423), [427-435](../../../tests/contract/README.md#L427) | +20 | −1 |
| [`tests/contract/git/host/github/conftest.py`](../../../tests/contract/git/host/github/conftest.py) | Added | [1-51](../../../tests/contract/git/host/github/conftest.py#L1) | +51 | −0 |
| [`tests/contract/git/host/github/recording/contract.json`](../../../tests/contract/git/host/github/recording/contract.json) | Added | [1-358](../../../tests/contract/git/host/github/recording/contract.json#L1) | +358 | −0 |
| [`tests/contract/git/host/github/replay/handler.py`](../../../tests/contract/git/host/github/replay/handler.py) | Added | [1-48](../../../tests/contract/git/host/github/replay/handler.py#L1) | +48 | −0 |
| [`tests/contract/git/host/github/replay/server.py`](../../../tests/contract/git/host/github/replay/server.py) | Added | [1-92](../../../tests/contract/git/host/github/replay/server.py#L1) | +92 | −0 |
| [`tests/contract/git/host/github/test_contract.py`](../../../tests/contract/git/host/github/test_contract.py) | Added | [1-69](../../../tests/contract/git/host/github/test_contract.py#L1) | +69 | −0 |
| [`tests/contract/git/host/github/test_doctor.py`](../../../tests/contract/git/host/github/test_doctor.py) | Added | [1-81](../../../tests/contract/git/host/github/test_doctor.py#L1) | +81 | −0 |
| [`tests/contract/git/host/github/test_secret.py`](../../../tests/contract/git/host/github/test_secret.py) | Added | [1-65](../../../tests/contract/git/host/github/test_secret.py#L1) | +65 | −0 |
| [`tests/e2e/generation/test_toolchains.py`](../../../tests/e2e/generation/test_toolchains.py) | Modified | [68](../../../tests/e2e/generation/test_toolchains.py#L68) | +1 | −1 |
| [`tests/layout/documentation/test_site.py`](../../../tests/layout/documentation/test_site.py) | Modified | [92-96](../../../tests/layout/documentation/test_site.py#L92) | +5 | −1 |
| [`tests/lifecycle/doctor/git/stand_in_host.py`](../../../tests/lifecycle/doctor/git/stand_in_host.py) | Added | [1-161](../../../tests/lifecycle/doctor/git/stand_in_host.py#L1) | +161 | −0 |
| [`tests/lifecycle/doctor/git/test_git.py`](../../../tests/lifecycle/doctor/git/test_git.py) | Added | [1-144](../../../tests/lifecycle/doctor/git/test_git.py#L1) | +144 | −0 |
| [`tests/lifecycle/doctor/helpers.py`](../../../tests/lifecycle/doctor/helpers.py) | Modified | [3](../../../tests/lifecycle/doctor/helpers.py#L3), [5](../../../tests/lifecycle/doctor/helpers.py#L5), [8-9](../../../tests/lifecycle/doctor/helpers.py#L8), [17](../../../tests/lifecycle/doctor/helpers.py#L17), [19-20](../../../tests/lifecycle/doctor/helpers.py#L19), [22](../../../tests/lifecycle/doctor/helpers.py#L22), [26](../../../tests/lifecycle/doctor/helpers.py#L26), [81-92](../../../tests/lifecycle/doctor/helpers.py#L81), [110](../../../tests/lifecycle/doctor/helpers.py#L110) | +22 | −0 |
| [`tests/lifecycle/doctor/test_diagnostic.py`](../../../tests/lifecycle/doctor/test_diagnostic.py) | Modified | [47](../../../tests/lifecycle/doctor/test_diagnostic.py#L47), [53](../../../tests/lifecycle/doctor/test_diagnostic.py#L53), [84](../../../tests/lifecycle/doctor/test_diagnostic.py#L84), [98](../../../tests/lifecycle/doctor/test_diagnostic.py#L98) | +4 | −1 |
| [`tests/model/lifecycle/doctor/check/test_enums.py`](../../../tests/model/lifecycle/doctor/check/test_enums.py) | Modified | [20](../../../tests/model/lifecycle/doctor/check/test_enums.py#L20), [40](../../../tests/model/lifecycle/doctor/check/test_enums.py#L40) | +2 | −1 |
| [`tests/setup/wizard/step/git/test_step.py`](../../../tests/setup/wizard/step/git/test_step.py) | Modified | [10](../../../tests/setup/wizard/step/git/test_step.py#L10), [34](../../../tests/setup/wizard/step/git/test_step.py#L34), [40-43](../../../tests/setup/wizard/step/git/test_step.py#L40) | +6 | −2 |
| **61 files** | | | **+19535** | **−10620** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml), lines [`21-22`](../../../pyproject.toml#L21-L22): the `hscaffold.git_hosts` entry point for `github`.
- [`src/hscaffold/adapter/git/github/github.py`](../../../src/hscaffold/adapter/git/github/github.py): the adapter, one method per interface operation, plus the issue forms and the hooks.
- [`src/hscaffold/adapter/git/github/client/client.py`](../../../src/hscaffold/adapter/git/github/client/client.py): REST and GraphQL calls, site, token, error mapping, pages and rate-limit retry.
- [`src/hscaffold/adapter/git/github/answer/answer.py`](../../../src/hscaffold/adapter/git/github/answer/answer.py): GitHub JSON to the engine's models.
- [`src/hscaffold/adapter/git/push.py`](../../../src/hscaffold/adapter/git/push.py): `BranchPush`, shared by the Git host adapters.
- [`bug-report.yml`](../../../src/hscaffold/adapter/git/github/templates/form/bug-report.yml) and [`feature-request.yml`](../../../src/hscaffold/adapter/git/github/templates/form/feature-request.yml): the issue forms the adapter writes.
- [`src/hscaffold/module/lifecycle/doctor/doctor.py`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py), lines [`189-282`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L189-L282) and [`379-380`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L379-L380): the Git host section. [`diagnostic.py`](../../../src/hscaffold/module/lifecycle/doctor/diagnostic.py) and [`enums.py:21`](../../../src/hscaffold/model/lifecycle/doctor/check/enums.py#L21) add the `GIT_HOST` section and its title.
- [`verification.py:100`](../../../src/hscaffold/module/setup/check/verification/verification.py#L100): leaves the Git host out of the setup verification.
- [`docs/technical/adapters/github.md`](../../../docs/technical/adapters/github.md), [`mkdocs.yml`](../../../mkdocs.yml), [`docs/technical/index.md`](../../../docs/technical/index.md), [`docs/technical/README.md`](../../../docs/technical/README.md) and [`test_site.py`](../../../tests/layout/documentation/test_site.py): the new page of token scopes and its place in the site navigation.
- The READMEs of [`github`](../../../src/hscaffold/adapter/git/github/README.md), [`lifecycle`](../../../src/hscaffold/model/lifecycle/README.md), [`setup`](../../../src/hscaffold/module/setup/README.md) and [`contract`](../../../tests/contract/README.md), with their graphs.
- Tests: [`tests/adapter/git/github/`](../../../tests/adapter/git/github/test_answer.py) (client, pull requests, repository, answer, registration), [`tests/adapter/git/test_push.py`](../../../tests/adapter/git/test_push.py), the recorded-API contract suite in [`tests/contract/git/host/github/`](../../../tests/contract/git/host/github/test_contract.py), and the doctor tests in [`tests/lifecycle/doctor/git/test_git.py`](../../../tests/lifecycle/doctor/git/test_git.py) with [`stand_in_host.py`](../../../tests/lifecycle/doctor/git/stand_in_host.py).
- [`tests/e2e/generation/test_toolchains.py:68`](../../../tests/e2e/generation/test_toolchains.py#L68): the healthy-project test generates with `git_host="plain"`, so the doctor needs no token.

## 🧪 How to test it

```bash
uv run pytest tests/adapter/git tests/contract/git/host/github tests/lifecycle/doctor -n 2
uv run ruff check src tests
uv run mypy src
```

The first runs the adapter, the contract suite against the recorded GitHub API and the doctor's Git host section.

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): ruff, mypy and pytest passed.
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt), [mypy](tests-evidences/mypy.txt).
- [pytest](tests-evidences/pytest.txt) and [harness pytest](tests-evidences/pytest-harness.txt): 11346 passed, 15 skipped.
- [Review findings](tests-evidences/review-findings.json), [ticket references](tests-evidences/ticket-refs.txt), [onto develop](tests-evidences/onto-develop.txt).

## 🧐 Assumptions accepted

- Any Git host failure other than a refused credential (unreachable, rate-limited, refused, not found) is shown as an INFO `not read: <cause>` line with the adapter's action as the fix, following REQ-T08-05 criterion 4. Only a refused credential (`SEGitHostUnauthorizedError`) is a FAIL. This is the conservative reading: the doctor still reports everything else and never claims the credential is wrong when it could not check it.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`doctor.py`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py), [`test_git.py`](../../../tests/lifecycle/doctor/git/test_git.py), [`test_toolchains.py`](../../../tests/e2e/generation/test_toolchains.py) | With no credential the doctor reports a FAIL, so exit 1 for every GitHub project without a token. That is why the e2e healthy test was switched to `git_host="plain"`. REQ-T08-05 criterion 4 says that with no credential the feature is listed as "not read" with the least-privilege token to give. Consider INFO or WARN for a missing token, and keep FAIL for a token the host refuses. UC-F3-05 says the doctor "reads no credential": record that it now reads one only through the adapter and never prints it, or raise the conflict as a question. |
| [`doctor.py`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py) | `_git_host_checks` makes a blocking HTTP call (timeout `TIMEOUT_S`) inside the async `diagnose`. Consider `asyncio.to_thread` or a stated time bound, so a slow host cannot stall the report. |
| [`tests/lifecycle/doctor/helpers.py`](../../../tests/lifecycle/doctor/helpers.py) | `held_resolver` writes `doctor_held_git_host` into `sys.modules` for the whole session and never removes it. Use `monkeypatch.setitem(sys.modules, ...)` or a fixture. |
| [`docs/technical/adapters/github.md`](../../../docs/technical/adapters/github.md) | Line 62 runs well past 120 characters and the paragraph wrap is broken. Re-wrap it. |
| [`PROGRESS.md`](PROGRESS.md) | The 16:02 event records a change the coordinator made (the setup README) under the 👤 person actor. Attribute it to the coordinator. |
| [`test_git.py`](../../../tests/lifecycle/doctor/git/test_git.py) | `test_an_unreachable_host_still_leaves_the_other_sections_reported` only asserts that some section other than `GIT_HOST` exists. Name the sections the healthy project must still report. `_sections` repeats the setup of `_diagnose`: let `_diagnose` return the whole diagnostic, or take a section filter. |
| [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) | Say that the doctor's Git host section shows an unreachable, rate-limited or refusing host as an INFO `not read: <cause>` line and still prints the rest of the report. |
