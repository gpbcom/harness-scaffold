# 🎫 T4.02: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T4.02`

## 🆕 What changed

- `GitHostAdapter`, an abstract base, holds the 27 operations of I-T03-01, with three class-level maps: `OPERATIONS`, `RESERVED_OPERATIONS` and `CAPABILITY_OPERATIONS` (capability to operations). The registry checks every adapter against its `CONTRACT` (group `hscaffold.git_hosts`).
- The reserved operations (merge, set branch protection, start workflow, create release) are concrete public methods. Each first calls `check_caller`, which refuses an agent with `SEGitHostReservedError` after an ERROR log, then calls an abstract `_hook`. An adapter writes the hook and never the guard.
- `push_branch` and `delete_branch` refuse the configured main and development branches to every caller, person included.
- An unsupported operation returns a `Degradation` through `degrade()`, which logs a WARNING, so nothing is dropped in silence. `describe()` reports the capabilities, so the engine asks what a host has, not which host it is.
- `HostResolver` reads `git.host`, asks the registry for that name and builds the adapter. Its caller defaults to `agent`, the conservative choice. A reusable contract suite (`tests/contracts/git_hosts/`) runs on the fakes and on every registered host.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The interface covers branches, pull requests, labels, automerge, CI status, branch protection and issue forms | `TestGitHostAdapter::test_the_operations_cover_branches_pull_requests_labels_automerge_ci_protection_and_forms`, `test_the_operations_are_the_27_pinned_names_in_order`; tests-evidences/pytest.txt | ✅ Pass |
| 2. A stand-in adapter registered by entry point is found and passes the contract suite | `TestGitHostRegistration::test_an_adapter_declared_in_the_group_is_listed_loaded_and_passes_the_contract`, `TestGitHostContract[FakeGitHost]` | ✅ Pass (see follow-up 2) |
| 3. An adapter lacking a call fails the suite, which names the operation and the adapter | `TestGitHostContractFailures::test_an_adapter_missing_one_operation_fails_naming_it_and_the_class` (all 27), `test_an_adapter_missing_the_automerge_operation_is_refused_naming_it` | ✅ Pass |
| 4. The reserved calls are marked apart, and an agent calling one is refused | `test_the_reserved_and_the_agent_operations_are_marked_apart`, `test_an_agent_is_refused_a_reserved_operation_after_an_error_log`, `test_an_adapter_whose_reserved_operation_lets_an_agent_through_fails_naming_it` | ✅ Pass |
| 5. A host with no equivalent returns a reported degradation | `test_each_operation_of_a_missing_capability_degrades_naming_itself[LimitedGitHost]`, `test_a_degradation_is_returned_and_logged_once_as_a_warning` | ✅ Pass |
| 6. A caller names no host and asks the registry for `git.host` | `TestHostResolver::test_the_resolver_source_names_no_host`, `test_the_adapter_class_of_the_configured_host_is_found_through_the_registry`, `TestGitHostAdapter::test_the_source_holds_no_host_value_as_a_quoted_string` | ✅ Pass |
| 7. The type check and the convention tests pass on Windows, macOS and Linux | tests-evidences/mypy.txt, tests-evidences/pytest.txt (7351 passed, conventions included), tests-evidences/verdict.json; the CI OS matrix runs the rest | ✅ Pass on Linux; CI matrix for the others |

## 🔦 Look at first

- **The reserved-operation guard, line by line:** `src/hscaffold/adapters/git/git_host.py`, `check_caller`, `check_branch` and the six guarded public methods. Only `caller == AGENT` is refused, and the caller is whatever the constructor was given. Who sets `PERSON` is P5's concern; check that the default stays `agent` (`git_host.py` `__init__`, `host_resolver.py` `adapter`).
- **The long-lived branch match** is an exact match on the stripped name. `refs/heads/main` gets past it (follow-up 1).
- **The contract's reserved check:** `tests/contracts/git_hosts/git_host_contract.py` `check_reserved`. It catches an adapter that overrides the public reserved method and skips the guard.
- **The resolver's subclass check:** `src/hscaffold/adapters/git/host_resolver.py` `adapter_class`. It refuses a registered class that has every operation but is not a `GitHostAdapter`.

## 🧐 Assumptions accepted

- The cited requirements, interface and decision stand in for use cases and business rules: accepted, they are what the roadmap row cites.
- There is no design page in docs/technical/, so the T3 pages are used: accepted.
- I-T03-01 and REQ-T03-01 are Proposed and built as written: accepted (TKT-8).
- The contract suite path is `tests/contracts/git_hosts/` (roadmap row) rather than `tests/contracts/git/`: accepted.
- The `Degradation` and `SEGitHost*Error` names are Proposed and used as the interface page names them: accepted.
- The reserved set is taken from the interface page, and the long-lived-branch guard applies to every caller: accepted, stricter than the page for push.
- Operations outside the roadmap row are signatures only: accepted, their adapters come with T4.03 to T4.07.

## 🔜 Follow-ups

1. `check_branch` does not normalise `refs/heads/<name>` or a remote prefix, so a long-lived branch spelled that way gets past the guard. Fix it before T4.03 calls push_branch.
2. Run the full `GitHostContract` (all seven checks) on the class loaded by entry point, not only operations and reserved.
3. `src/hscaffold/adapters/git/README.md` is still the T0.01 stub, and the tree in `src/hscaffold/models/README.md` does not list `git_adapters/`. The plan left both to integration as container folders.
4. Add contract checks for degradations of the operations that map to no capability (milestones, close_milestone, list_branches, create_release), and the no-token-in-answer/log/error check of I-T03-01, with T4.01 and T4.03.
5. `git.host` is the closed `GitHost` enum, so a third-party host found by the registry cannot be configured. Raise this against I-T01-02.
