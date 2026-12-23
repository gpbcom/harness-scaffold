# 🎫 T4.02: Git host adapter interface

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Gives the engine one abstract interface for every Git host, with 27 operations (branches, pull requests, labels, automerge, CI status, branch protection, issue forms and others).
- Marks the operations reserved to a person apart, and refuses an agent that calls one. No caller, a person included, may push to or delete a long-lived branch.
- Lets a host without an equivalent answer with a reported degradation instead of dropping the call in silence.
- Finds the adapter of `git.host` through the registry, naming no host, and ships a reusable contract suite that every adapter runs.

## 🏗️ How it works

1. **The contract is declared:** `GitHostAdapter` holds `OPERATIONS`, the 27 names of I-T03-01, in [`src/hscaffold/adapters/git/git_host.py:56`](../../../src/hscaffold/adapters/git/git_host.py#L56). The registry checks each adapter of the group `hscaffold.git_hosts` against `CONTRACT`, which lists them ([`git_host.py:108-112`](../../../src/hscaffold/adapters/git/git_host.py#L108-L112)).
2. **Reserved and capability maps:** `RESERVED_OPERATIONS` ([`git_host.py:85`](../../../src/hscaffold/adapters/git/git_host.py#L85)) lists merge, set branch protection, start workflow and create release. `LONG_LIVED_OPERATIONS` ([`git_host.py:91`](../../../src/hscaffold/adapters/git/git_host.py#L91)) lists push and delete of a branch. `CAPABILITY_OPERATIONS` ([`git_host.py:92`](../../../src/hscaffold/adapters/git/git_host.py#L92)) maps each capability to its operations.
3. **The caller is fixed at construction:** the constructor takes a `GitCaller` that defaults to `agent` ([`git_host.py:114-134`](../../../src/hscaffold/adapters/git/git_host.py#L114-L134)).
4. **A reserved call is guarded:** a public method such as `merge_pull_request` first calls `check_caller`, then the abstract hook `_merge_pull_request` ([`git_host.py:331-345`](../../../src/hscaffold/adapters/git/git_host.py#L331-L345)). `check_caller` logs at ERROR and raises `SEGitHostReservedError` when the caller is an agent ([`git_host.py:245-262`](../../../src/hscaffold/adapters/git/git_host.py#L245-L262)). An adapter writes the hooks ([`git_host.py:136-206`](../../../src/hscaffold/adapters/git/git_host.py#L136-L206)) and never the guard.
5. **Long-lived branches are guarded for everyone:** `push_branch` and `delete_branch` call `check_branch` ([`git_host.py:264-282`](../../../src/hscaffold/adapters/git/git_host.py#L264-L282)), which refuses the configured main and development branches by exact match on the stripped name ([`git_host.py:299-313`](../../../src/hscaffold/adapters/git/git_host.py#L299-L313)).
6. **An unsupported operation degrades:** `degrade` logs a WARNING and returns a `Degradation` ([`git_host.py:284-297`](../../../src/hscaffold/adapters/git/git_host.py#L284-L297)), the model in [`src/hscaffold/models/git_adapters/degradations/degradation.py:15`](../../../src/hscaffold/models/git_adapters/degradations/degradation.py#L15). `describe()` ([`git_host.py:209`](../../../src/hscaffold/adapters/git/git_host.py#L209)) reports the capabilities, so the engine asks what a host has.
7. **The adapter is resolved:** `HostResolver.adapter_class` reads `git.host` and asks the registry ([`src/hscaffold/adapters/git/host_resolver.py:41-62`](../../../src/hscaffold/adapters/git/host_resolver.py#L41-L62)). A registered class that is no `GitHostAdapter` is refused with `SERegistryContractError`. `adapter` builds it, with the caller defaulting to `agent` ([`host_resolver.py:64-76`](../../../src/hscaffold/adapters/git/host_resolver.py#L64-L76)).
8. **The contract suite runs:** `GitHostContract` ([`tests/contracts/git_hosts/git_host_contract.py:21`](../../../tests/contracts/git_hosts/git_host_contract.py#L21)) checks the operations by name ([`:74`](../../../tests/contracts/git_hosts/git_host_contract.py#L74)), the version, the description, the degradations, the reserved operations ([`:131`](../../../tests/contracts/git_hosts/git_host_contract.py#L131)), the marked-apart sets and an idempotent pull request ([`:195`](../../../tests/contracts/git_hosts/git_host_contract.py#L195)). A missing operation fails naming it and the adapter.
9. **Models and errors:** the data exchanged are Pydantic models under [`src/hscaffold/models/git_adapters/`](../../../src/hscaffold/models/git_adapters/__init__.py), the enums (`GitCaller`, `GitHostCapability`, `CheckState`, `GitAccountKind`) in [`enums.py`](../../../src/hscaffold/models/git_adapters/enums.py) and the `SEGitHost*Error` family in [`exceptions/git_host_errors.py`](../../../src/hscaffold/models/git_adapters/exceptions/git_host_errors.py).

```mermaid
flowchart LR
  R[HostResolver] -->|git.host| G[Registry]
  G --> A[GitHostAdapter subclass]
  A -->|reserved call| C[check_caller]
  A -->|push or delete| B[check_branch]
  C --> H[hook of the adapter]
  B --> H
  A -->|no equivalent| D[degrade]
  S[GitHostContract] --> A
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/adapters/git/git_host.py`](../../../src/hscaffold/adapters/git/git_host.py) | Added | [1-639](../../../src/hscaffold/adapters/git/git_host.py#L1) | +639 | −0 |
| [`src/hscaffold/adapters/git/host_resolver.py`](../../../src/hscaffold/adapters/git/host_resolver.py) | Added | [1-76](../../../src/hscaffold/adapters/git/host_resolver.py#L1) | +76 | −0 |
| [`src/hscaffold/models/git_adapters/__init__.py`](../../../src/hscaffold/models/git_adapters/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/git_adapters/accesses/__init__.py`](../../../src/hscaffold/models/git_adapters/accesses/__init__.py) | Added | [1](../../../src/hscaffold/models/git_adapters/accesses/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/git_adapters/accesses/access.py`](../../../src/hscaffold/models/git_adapters/accesses/access.py) | Added | [1-110](../../../src/hscaffold/models/git_adapters/accesses/access.py#L1) | +110 | −0 |
| [`src/hscaffold/models/git_adapters/accesses/exceptions/__init__.py`](../../../src/hscaffold/models/git_adapters/accesses/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/git_adapters/accesses/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/git_adapters/accesses/exceptions/git_access_exceptions.py`](../../../src/hscaffold/models/git_adapters/accesses/exceptions/git_access_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/git_adapters/accesses/exceptions/git_access_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/git_adapters/accounts/__init__.py`](../../../src/hscaffold/models/git_adapters/accounts/__init__.py) | Added | [1](../../../src/hscaffold/models/git_adapters/accounts/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/git_adapters/accounts/account.py`](../../../src/hscaffold/models/git_adapters/accounts/account.py) | Added | [1-99](../../../src/hscaffold/models/git_adapters/accounts/account.py#L1) | +99 | −0 |
| [`src/hscaffold/models/git_adapters/accounts/exceptions/__init__.py`](../../../src/hscaffold/models/git_adapters/accounts/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/git_adapters/accounts/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/git_adapters/accounts/exceptions/git_account_exceptions.py`](../../../src/hscaffold/models/git_adapters/accounts/exceptions/git_account_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/git_adapters/accounts/exceptions/git_account_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/git_adapters/approvals/__init__.py`](../../../src/hscaffold/models/git_adapters/approvals/__init__.py) | Added | [1](../../../src/hscaffold/models/git_adapters/approvals/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/git_adapters/approvals/approval.py`](../../../src/hscaffold/models/git_adapters/approvals/approval.py) | Added | [1-78](../../../src/hscaffold/models/git_adapters/approvals/approval.py#L1) | +78 | −0 |
| [`src/hscaffold/models/git_adapters/approvals/exceptions/__init__.py`](../../../src/hscaffold/models/git_adapters/approvals/exceptions/__init__.py) | Added | [1-13](../../../src/hscaffold/models/git_adapters/approvals/exceptions/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/models/git_adapters/approvals/exceptions/approval_exceptions.py`](../../../src/hscaffold/models/git_adapters/approvals/exceptions/approval_exceptions.py) | Added | [1-15](../../../src/hscaffold/models/git_adapters/approvals/exceptions/approval_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/models/git_adapters/branches/__init__.py`](../../../src/hscaffold/models/git_adapters/branches/__init__.py) | Added | [1](../../../src/hscaffold/models/git_adapters/branches/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/git_adapters/branches/branch.py`](../../../src/hscaffold/models/git_adapters/branches/branch.py) | Added | [1-69](../../../src/hscaffold/models/git_adapters/branches/branch.py#L1) | +69 | −0 |
| [`src/hscaffold/models/git_adapters/branches/exceptions/__init__.py`](../../../src/hscaffold/models/git_adapters/branches/exceptions/__init__.py) | Added | [1-13](../../../src/hscaffold/models/git_adapters/branches/exceptions/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/models/git_adapters/branches/exceptions/git_branch_exceptions.py`](../../../src/hscaffold/models/git_adapters/branches/exceptions/git_branch_exceptions.py) | Added | [1-15](../../../src/hscaffold/models/git_adapters/branches/exceptions/git_branch_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/models/git_adapters/check_runs/__init__.py`](../../../src/hscaffold/models/git_adapters/check_runs/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/git_adapters/check_runs/check_run.py`](../../../src/hscaffold/models/git_adapters/check_runs/check_run.py) | Added | [1-131](../../../src/hscaffold/models/git_adapters/check_runs/check_run.py#L1) | +131 | −0 |
| [`src/hscaffold/models/git_adapters/check_runs/exceptions/__init__.py`](../../../src/hscaffold/models/git_adapters/check_runs/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/git_adapters/check_runs/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/git_adapters/check_runs/exceptions/check_run_exceptions.py`](../../../src/hscaffold/models/git_adapters/check_runs/exceptions/check_run_exceptions.py) | Added | [1-23](../../../src/hscaffold/models/git_adapters/check_runs/exceptions/check_run_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/models/git_adapters/degradations/__init__.py`](../../../src/hscaffold/models/git_adapters/degradations/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/git_adapters/degradations/degradation.py`](../../../src/hscaffold/models/git_adapters/degradations/degradation.py) | Added | [1-112](../../../src/hscaffold/models/git_adapters/degradations/degradation.py#L1) | +112 | −0 |
| [`src/hscaffold/models/git_adapters/degradations/exceptions/__init__.py`](../../../src/hscaffold/models/git_adapters/degradations/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/git_adapters/degradations/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/git_adapters/degradations/exceptions/degradation_exceptions.py`](../../../src/hscaffold/models/git_adapters/degradations/exceptions/degradation_exceptions.py) | Added | [1-23](../../../src/hscaffold/models/git_adapters/degradations/exceptions/degradation_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/models/git_adapters/descriptions/__init__.py`](../../../src/hscaffold/models/git_adapters/descriptions/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/git_adapters/descriptions/description.py`](../../../src/hscaffold/models/git_adapters/descriptions/description.py) | Added | [1-104](../../../src/hscaffold/models/git_adapters/descriptions/description.py#L1) | +104 | −0 |
| [`src/hscaffold/models/git_adapters/descriptions/exceptions/__init__.py`](../../../src/hscaffold/models/git_adapters/descriptions/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/git_adapters/descriptions/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/git_adapters/descriptions/exceptions/git_host_description_exceptions.py`](../../../src/hscaffold/models/git_adapters/descriptions/exceptions/git_host_description_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/git_adapters/descriptions/exceptions/git_host_description_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/git_adapters/enums.py`](../../../src/hscaffold/models/git_adapters/enums.py) | Added | [1-87](../../../src/hscaffold/models/git_adapters/enums.py#L1) | +87 | −0 |
| [`src/hscaffold/models/git_adapters/exceptions/__init__.py`](../../../src/hscaffold/models/git_adapters/exceptions/__init__.py) | Added | [1-21](../../../src/hscaffold/models/git_adapters/exceptions/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/models/git_adapters/exceptions/git_host_errors.py`](../../../src/hscaffold/models/git_adapters/exceptions/git_host_errors.py) | Added | [1-54](../../../src/hscaffold/models/git_adapters/exceptions/git_host_errors.py#L1) | +54 | −0 |
| [`src/hscaffold/models/git_adapters/issues/__init__.py`](../../../src/hscaffold/models/git_adapters/issues/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/git_adapters/issues/exceptions/__init__.py`](../../../src/hscaffold/models/git_adapters/issues/exceptions/__init__.py) | Added | [1-13](../../../src/hscaffold/models/git_adapters/issues/exceptions/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/models/git_adapters/issues/exceptions/git_issue_exceptions.py`](../../../src/hscaffold/models/git_adapters/issues/exceptions/git_issue_exceptions.py) | Added | [1-15](../../../src/hscaffold/models/git_adapters/issues/exceptions/git_issue_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/models/git_adapters/issues/issue.py`](../../../src/hscaffold/models/git_adapters/issues/issue.py) | Added | [1-70](../../../src/hscaffold/models/git_adapters/issues/issue.py#L1) | +70 | −0 |
| [`src/hscaffold/models/git_adapters/pipeline_files/__init__.py`](../../../src/hscaffold/models/git_adapters/pipeline_files/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/git_adapters/pipeline_files/exceptions/__init__.py`](../../../src/hscaffold/models/git_adapters/pipeline_files/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/git_adapters/pipeline_files/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/git_adapters/pipeline_files/exceptions/pipeline_file_exceptions.py`](../../../src/hscaffold/models/git_adapters/pipeline_files/exceptions/pipeline_file_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/git_adapters/pipeline_files/exceptions/pipeline_file_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/git_adapters/pipeline_files/pipeline_file.py`](../../../src/hscaffold/models/git_adapters/pipeline_files/pipeline_file.py) | Added | [1-99](../../../src/hscaffold/models/git_adapters/pipeline_files/pipeline_file.py#L1) | +99 | −0 |
| [`src/hscaffold/models/git_adapters/protections/__init__.py`](../../../src/hscaffold/models/git_adapters/protections/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/git_adapters/protections/exceptions/__init__.py`](../../../src/hscaffold/models/git_adapters/protections/exceptions/__init__.py) | Added | [1-21](../../../src/hscaffold/models/git_adapters/protections/exceptions/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/models/git_adapters/protections/exceptions/branch_protection_exceptions.py`](../../../src/hscaffold/models/git_adapters/protections/exceptions/branch_protection_exceptions.py) | Added | [1-31](../../../src/hscaffold/models/git_adapters/protections/exceptions/branch_protection_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/models/git_adapters/protections/protection.py`](../../../src/hscaffold/models/git_adapters/protections/protection.py) | Added | [1-172](../../../src/hscaffold/models/git_adapters/protections/protection.py#L1) | +172 | −0 |
| [`src/hscaffold/models/git_adapters/pull_requests/__init__.py`](../../../src/hscaffold/models/git_adapters/pull_requests/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/git_adapters/pull_requests/exceptions/__init__.py`](../../../src/hscaffold/models/git_adapters/pull_requests/exceptions/__init__.py) | Added | [1-27](../../../src/hscaffold/models/git_adapters/pull_requests/exceptions/__init__.py#L1) | +27 | −0 |
| [`src/hscaffold/models/git_adapters/pull_requests/exceptions/pull_request_exceptions.py`](../../../src/hscaffold/models/git_adapters/pull_requests/exceptions/pull_request_exceptions.py) | Added | [1-43](../../../src/hscaffold/models/git_adapters/pull_requests/exceptions/pull_request_exceptions.py#L1) | +43 | −0 |
| [`src/hscaffold/models/git_adapters/pull_requests/pull_request.py`](../../../src/hscaffold/models/git_adapters/pull_requests/pull_request.py) | Added | [1-246](../../../src/hscaffold/models/git_adapters/pull_requests/pull_request.py#L1) | +246 | −0 |
| [`src/hscaffold/models/git_adapters/workflow_runs/__init__.py`](../../../src/hscaffold/models/git_adapters/workflow_runs/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/git_adapters/workflow_runs/exceptions/__init__.py`](../../../src/hscaffold/models/git_adapters/workflow_runs/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/git_adapters/workflow_runs/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/git_adapters/workflow_runs/exceptions/workflow_run_exceptions.py`](../../../src/hscaffold/models/git_adapters/workflow_runs/exceptions/workflow_run_exceptions.py) | Added | [1-23](../../../src/hscaffold/models/git_adapters/workflow_runs/exceptions/workflow_run_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/models/git_adapters/workflow_runs/workflow_run.py`](../../../src/hscaffold/models/git_adapters/workflow_runs/workflow_run.py) | Added | [1-120](../../../src/hscaffold/models/git_adapters/workflow_runs/workflow_run.py#L1) | +120 | −0 |
| [`tests/adapters/git/conftest.py`](../../../tests/adapters/git/conftest.py) | Added | [1-59](../../../tests/adapters/git/conftest.py#L1) | +59 | −0 |
| [`tests/adapters/git/test_git_host.py`](../../../tests/adapters/git/test_git_host.py) | Added | [1-208](../../../tests/adapters/git/test_git_host.py#L1) | +208 | −0 |
| [`tests/adapters/git/test_host_resolver.py`](../../../tests/adapters/git/test_host_resolver.py) | Added | [1-106](../../../tests/adapters/git/test_host_resolver.py#L1) | +106 | −0 |
| [`tests/contracts/.graphify/GRAPH_REPORT.md`](../../../tests/contracts/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +54 | −40 |
| [`tests/contracts/.graphify/graph.svg`](../../../tests/contracts/.graphify/graph.svg) | Modified | 🔄 generated | +8604 | −4401 |
| [`tests/contracts/README.md`](../../../tests/contracts/README.md) | Modified | [15-18](../../../tests/contracts/README.md#L15), [24-26](../../../tests/contracts/README.md#L24), [42-49](../../../tests/contracts/README.md#L42), [58-61](../../../tests/contracts/README.md#L58), [103-117](../../../tests/contracts/README.md#L103), [152-161](../../../tests/contracts/README.md#L152), [194-208](../../../tests/contracts/README.md#L194), [211](../../../tests/contracts/README.md#L211), [218-220](../../../tests/contracts/README.md#L218), [229-231](../../../tests/contracts/README.md#L229), [238-245](../../../tests/contracts/README.md#L238), [253-255](../../../tests/contracts/README.md#L253), [278-287](../../../tests/contracts/README.md#L278), [307-310](../../../tests/contracts/README.md#L307), [318-319](../../../tests/contracts/README.md#L318), [329-332](../../../tests/contracts/README.md#L329), [340](../../../tests/contracts/README.md#L340) | +98 | −28 |
| [`tests/contracts/git_hosts/conftest.py`](../../../tests/contracts/git_hosts/conftest.py) | Added | [1-66](../../../tests/contracts/git_hosts/conftest.py#L1) | +66 | −0 |
| [`tests/contracts/git_hosts/fakes/fake_git_host.py`](../../../tests/contracts/git_hosts/fakes/fake_git_host.py) | Added | [1-178](../../../tests/contracts/git_hosts/fakes/fake_git_host.py#L1) | +178 | −0 |
| [`tests/contracts/git_hosts/fakes/incomplete_git_host.py`](../../../tests/contracts/git_hosts/fakes/incomplete_git_host.py) | Added | [1-20](../../../tests/contracts/git_hosts/fakes/incomplete_git_host.py#L1) | +20 | −0 |
| [`tests/contracts/git_hosts/fakes/limited_git_host.py`](../../../tests/contracts/git_hosts/fakes/limited_git_host.py) | Added | [1-64](../../../tests/contracts/git_hosts/fakes/limited_git_host.py#L1) | +64 | −0 |
| [`tests/contracts/git_hosts/git_host_contract.py`](../../../tests/contracts/git_hosts/git_host_contract.py) | Added | [1-207](../../../tests/contracts/git_hosts/git_host_contract.py#L1) | +207 | −0 |
| [`tests/contracts/git_hosts/test_git_host_contract.py`](../../../tests/contracts/git_hosts/test_git_host_contract.py) | Added | [1-50](../../../tests/contracts/git_hosts/test_git_host_contract.py#L1) | +50 | −0 |
| [`tests/contracts/git_hosts/test_git_host_contract_failures.py`](../../../tests/contracts/git_hosts/test_git_host_contract_failures.py) | Added | [1-47](../../../tests/contracts/git_hosts/test_git_host_contract_failures.py#L1) | +47 | −0 |
| [`tests/contracts/git_hosts/test_git_host_registration.py`](../../../tests/contracts/git_hosts/test_git_host_registration.py) | Added | [1-55](../../../tests/contracts/git_hosts/test_git_host_registration.py#L1) | +55 | −0 |
| [`tests/exceptions/test_exception_catalog.py`](../../../tests/exceptions/test_exception_catalog.py) | Modified | [43-44](../../../tests/exceptions/test_exception_catalog.py#L43) | +2 | −0 |
| [`tests/models/git_adapters/accesses/test_access.py`](../../../tests/models/git_adapters/accesses/test_access.py) | Added | [1-97](../../../tests/models/git_adapters/accesses/test_access.py#L1) | +97 | −0 |
| [`tests/models/git_adapters/accounts/test_account.py`](../../../tests/models/git_adapters/accounts/test_account.py) | Added | [1-76](../../../tests/models/git_adapters/accounts/test_account.py#L1) | +76 | −0 |
| [`tests/models/git_adapters/approvals/test_approval.py`](../../../tests/models/git_adapters/approvals/test_approval.py) | Added | [1-73](../../../tests/models/git_adapters/approvals/test_approval.py#L1) | +73 | −0 |
| [`tests/models/git_adapters/branches/test_branch.py`](../../../tests/models/git_adapters/branches/test_branch.py) | Added | [1-62](../../../tests/models/git_adapters/branches/test_branch.py#L1) | +62 | −0 |
| [`tests/models/git_adapters/check_runs/test_check_run.py`](../../../tests/models/git_adapters/check_runs/test_check_run.py) | Added | [1-102](../../../tests/models/git_adapters/check_runs/test_check_run.py#L1) | +102 | −0 |
| [`tests/models/git_adapters/degradations/test_degradation.py`](../../../tests/models/git_adapters/degradations/test_degradation.py) | Added | [1-95](../../../tests/models/git_adapters/degradations/test_degradation.py#L1) | +95 | −0 |
| [`tests/models/git_adapters/descriptions/test_description.py`](../../../tests/models/git_adapters/descriptions/test_description.py) | Added | [1-91](../../../tests/models/git_adapters/descriptions/test_description.py#L1) | +91 | −0 |
| [`tests/models/git_adapters/exceptions/test_git_host_errors.py`](../../../tests/models/git_adapters/exceptions/test_git_host_errors.py) | Added | [1-69](../../../tests/models/git_adapters/exceptions/test_git_host_errors.py#L1) | +69 | −0 |
| [`tests/models/git_adapters/issues/test_issue.py`](../../../tests/models/git_adapters/issues/test_issue.py) | Added | [1-73](../../../tests/models/git_adapters/issues/test_issue.py#L1) | +73 | −0 |
| [`tests/models/git_adapters/pipeline_files/test_pipeline_file.py`](../../../tests/models/git_adapters/pipeline_files/test_pipeline_file.py) | Added | [1-86](../../../tests/models/git_adapters/pipeline_files/test_pipeline_file.py#L1) | +86 | −0 |
| [`tests/models/git_adapters/protections/test_protection.py`](../../../tests/models/git_adapters/protections/test_protection.py) | Added | [1-128](../../../tests/models/git_adapters/protections/test_protection.py#L1) | +128 | −0 |
| [`tests/models/git_adapters/pull_requests/test_pull_request.py`](../../../tests/models/git_adapters/pull_requests/test_pull_request.py) | Added | [1-164](../../../tests/models/git_adapters/pull_requests/test_pull_request.py#L1) | +164 | −0 |
| [`tests/models/git_adapters/test_enums.py`](../../../tests/models/git_adapters/test_enums.py) | Added | [1-79](../../../tests/models/git_adapters/test_enums.py#L1) | +79 | −0 |
| [`tests/models/git_adapters/workflow_runs/test_workflow_run.py`](../../../tests/models/git_adapters/workflow_runs/test_workflow_run.py) | Added | [1-88](../../../tests/models/git_adapters/workflow_runs/test_workflow_run.py#L1) | +88 | −0 |
| **83 files** | | | **+13854** | **−4469** |
<!-- /changes -->

- [`src/hscaffold/adapters/git/git_host.py`](../../../src/hscaffold/adapters/git/git_host.py), lines [`29-639`](../../../src/hscaffold/adapters/git/git_host.py#L29-L639): the abstract base, its maps, the guards, `degrade` and the 27 operations.
- [`src/hscaffold/adapters/git/host_resolver.py`](../../../src/hscaffold/adapters/git/host_resolver.py), lines [`16-76`](../../../src/hscaffold/adapters/git/host_resolver.py#L16-L76): the resolver, which names no host.
- [`src/hscaffold/models/git_adapters/`](../../../src/hscaffold/models/git_adapters/__init__.py): enums, the error family and one folder per entity (accesses, accounts, approvals, branches, check runs, degradations, descriptions, issues, pipeline files, protections, pull requests, workflow runs), each with its own exceptions.
- [`tests/contracts/git_hosts/`](../../../tests/contracts/git_hosts/git_host_contract.py): the reusable contract suite, its three fakes (complete, incomplete, limited), the entry-point registration test and the failure tests.
- [`tests/adapters/git/`](../../../tests/adapters/git/test_git_host.py): unit tests of the base class and of the resolver.
- [`tests/models/git_adapters/`](../../../tests/models/git_adapters/test_enums.py): one test file per model, the enums and the errors.
- [`tests/contracts/README.md`](../../../tests/contracts/README.md) and its graph: the Git host suite is documented. [`tests/exceptions/test_exception_catalog.py`](../../../tests/exceptions/test_exception_catalog.py): two lines for the new error family.

## 🧪 How to test it

```bash
uv run pytest tests/contracts/git_hosts tests/adapters/git tests/models/git_adapters -n 2
uv run pytest tests/conventions -n 2
uv run mypy src/hscaffold
```

The first runs the contract suite on the fakes and the unit tests, the second checks the file-shape and naming rules, the third the types.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 7351 passed, the convention tests included.
- [mypy](tests-evidences/mypy.txt): the type check.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): lint and format.
- [onto develop](tests-evidences/onto-develop.txt): the ticket's changes merged onto `origin/develop`.
- [verdict](tests-evidences/verdict.json): every check passed.
- [ticket refs](tests-evidences/ticket-refs.txt), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- The roadmap row names no use case or business rule, so REQ-T03-01, I-T03-01, REQ-T08-04, REQ-T01-05 and D5 are linked instead: accepted, these are the pages the row cites.
- docs/technical/ holds no design page for the Git host interface, so the T3 specification pages serve as the technical pages: accepted.
- I-T03-01 and REQ-T03-01 are Proposed and are built as written: accepted, TKT-8 conservative reading.
- The contract suite lives in tests/contracts/git_hosts/ (roadmap row), not tests/contracts/git/ (interface page): accepted, the roadmap row is the ticket's source and the README records the path.
- Degradation and the SEGitHost*Error names are built as the interface page names them: accepted.
- The reserved set is the interface page's: merge_pull_request, set_branch_protection, start_workflow, create_release, plus delete_branch of a long-lived branch (guarded for every caller, together with push_branch): accepted, it matches the (reserved) marks of I-T03-01 and is stricter for push.
- Operations the roadmap row does not list (accounts, milestones, workflows, releases, pipeline files) are built as signatures only: accepted, their adapters come with T4.03 to T4.07.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/adapters/git/git_host.py:264`](../../../src/hscaffold/adapters/git/git_host.py#L264), [`tests/adapters/git/test_git_host.py`](../../../tests/adapters/git/test_git_host.py) | `check_branch` compares only `branch.strip()` with the configured main and development branches. A long-lived branch written another way, such as `refs/heads/main` or `origin/develop`, gets past the guard for every caller. Before matching, strip a leading `refs/heads/` (and a remote prefix, if the adapters accept one), and add parametrised cases to the long-lived-branch tests. No adapter calls push_branch yet, so nothing is exposed today. It must be fixed by T4.03 at the latest. |
| [`tests/contracts/git_hosts/test_git_host_registration.py`](../../../tests/contracts/git_hosts/test_git_host_registration.py) | The entry-point test runs only `check_operations` and `check_reserved` on the loaded class. It still holds today: the loaded class is `FakeGitHost`, and conftest runs the whole suite on that class. To make AC2 direct, run all seven `GitHostContract` checks on the class the registry returns. |
| [`src/hscaffold/adapters/git/README.md`](../../../src/hscaffold/adapters/git/README.md), [`src/hscaffold/models/README.md`](../../../src/hscaffold/models/README.md) | `adapters/git/README.md` is still the T0.01 stub. It does not mention `GitHostAdapter`, `HostResolver`, the reserved operations or the long-lived-branch guard, and it lacks the root README's shape and a Mermaid diagram. The tree in `models/README.md` does not list `git_adapters/`. The approved plan left both to integration as container folders. Write the prose at integration or in T4.03. |
| [`tests/contracts/git_hosts/git_host_contract.py`](../../../tests/contracts/git_hosts/git_host_contract.py) | The contract checks degradations only for operations mapped to a capability. milestones, close_milestone, list_branches and create_release are never asserted to degrade. The spec's "a token never appears in an answer, a log line or an error" check is also missing. Add both when the credential store (T4.01) and the first real adapter (T4.03) land. |
| [`src/hscaffold/adapters/git/host_resolver.py:53`](../../../src/hscaffold/adapters/git/host_resolver.py#L53) | `HostResolver` uses `config.git.host.value`, and `git.host` is the closed `GitHost` enum of I-T01-02. A third-party host registered by entry point can be found by the registry but cannot be named in harness.yaml. Record this against I-T01-02 or the Q-pages. The fix belongs to the config schema, not to this ticket. |
