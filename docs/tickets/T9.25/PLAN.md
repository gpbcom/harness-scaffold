# 🎫 T9.25: The Git host adapters as coroutines

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [📌 REQ-T01-10](../../specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md)
- [Git host interface](../../technical/interfaces/git-host.md#operations)
- [📜 D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)
- [📜 D65: The first published release is 1.0.0, with every P9 epic](../../specs/06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [Git host interface](../../technical/interfaces/git-host.md#signatures)
- [GitHub adapter](../../technical/adapters/github.md)
- [GitLab adapter](../../technical/adapters/gitlab.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Maintainability](../../specs/05-non-functional/maintainability.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.25 turns every operation of the Git host adapters (I-T03-01) that calls the host or Git into a coroutine and declares interface version 2 (REQ-T01-10 criteria 7, 8 and 12; D59; D47). The plan has 20 tasks in four waves. Wave 1 is eight test-writers: the contract suite in two parts, the base class with the HTTP client and plain Git, GitHub, GitLab with Bitbucket, and the board, ticket and lifecycle/adoption callers. Wave 2 has two tasks: the core (`GitHostAdapter` v2, `ProtectionReader`, `GitHostClient` awaiting `_send_async`) and the own-repository guard with its lifecycle callers. Wave 3 holds the four adapters, the identity/doctor chain and adoption. Wave 4 holds the board callers, then the ticket callers, then two doc-writer tasks: the interface and adapter pages with the adapter READMEs, and the module READMEs. Two prerequisite links follow the call graph, not the waves: the board callers wait for the identity chain, and the ticket callers wait for the board's async `Claimant`. Three files are held by other tickets and cannot be avoided: `doctor.py` (T9.41), `module/ticket/plan/planning.py` (T9.30), and the READMEs of `module/lifecycle` (T9.41) and `module/ticket` (T9.30). This is recorded in the assumptions. The relayed user request (claim and plan seven tickets, auto-approve) was addressed to the coordinator, not to this planner. Nothing was changed for it.

## 🧐 Assumptions

- REQ-T01-10 is "proposed, waiting for the owner's confirmation of its (Proposed) items", among them support for version 2 only (criterion 8): it is taken as written.
- The synchronous path of the HTTP client (`asyncio.run` in `extension/adapter/http/client.py`) is shared with the project-management adapters, and the roadmap gives its removal to T9.26: it stays for them, so criterion 7's "none left in `src/hscaffold/extension/`" is met here for the Git hosts only.
- "Callers" means the callers of the Git host adapters, the plain repository and the own-repository guard. An `asyncio.run` or `asyncio.to_thread` that serves something else (files, locks, project tools, agents) stays.
- Some code that uses these classes is outside the row's areas (for example `module/lifecycle/upgrade/`, `uninstall/`, `own/` and `approval/change/` name the guard or the plain repository, and `module/ticket/start/rule/rule.py` calls the team check in a thread): the plan lists any such file it needs, within the start rule.
- Criterion 4 needs the engine to refuse version 1 of this interface only. Where the supported versions are kept is not among the row's areas: the plan lists the file it needs, within the start rule, and leaves the other interfaces' versions as they are.
- The roadmap does not name `docs/technical/interfaces/git-host.md`, whose signatures block is compared with `host.py`: it is taken to be updated with the code.
- pipeline_files and issue_form_files stay synchronous. In every adapter they only return file descriptions and call neither the host nor Git, and AC1 makes coroutines only of the operations that call the service or Git. So module/setup/generation/pipeline/render.py and module/board/issue/form/form.py do not change.
- HttpClient._send (asyncio.run in extension/adapter/http/client.py) stays for the project-management adapters until T9.26, as TICKET.md assumes. GitHostClient stops using it and awaits _send_async, so client.py is not changed.
- AC4 needs no registry change. Setting CONTRACT.interface_versions to ["2"] and INTERFACE_VERSION to "2" in host.py makes the existing Registry._version check refuse a version-1 adapter with the versions it speaks. The versions are kept in host.py, the file TICKET.md left to the plan, and the other interfaces' versions are untouched.
- Four files held by other tickets cannot be avoided. doctor.py and module/lifecycle/README.md are held by T9.41 (committed on feature/tickets, not merged). module/ticket/plan/planning.py and module/ticket/README.md are held by T9.30 (open). doctor.py and planning.py run the Git host checks and the assignee through asyncio.to_thread, which AC2 removes. TKT-29 makes the ticket own the READMEs above the code it changes. T9.25's own areas already overlap those tickets' files, so under the start rule (TKT-16) T9.25 starts only once T9.41 is merged and T9.30 is done. The tasks change only the Git host lines of those files.
- The guard of the engine's own repository must await its GitCommand (AC3). So OwnRepositoryGuard.is_own and check become coroutines, and so do their callers: ChangeSetApproval.apply, Upgrade.upgrade, Uninstall.uninstall, and OwnFlow.add and remove. Their commands run them with asyncio.run, as the other commands of command/ already do. Their existing tests then call them through asyncio.run. This reads AC6's exception (tests that call an adapter operation now await it) as covering the callers of the guard and of the plain repository.
- Identity.resolve awaits current_account, so the identity chain becomes coroutines up to an existing coroutine or a command: Claimant.verified, TicketClaim.take, hand_over and release (with command/claim.py), TicketAssignee.ensure and require, TeamCheck.checks, Whoami.whoami (with command/whoami.py) and TicketGroupRun._claim. TicketClaim.release_idle, which does not verify the person, stays synchronous.
- An asyncio.to_thread or asyncio.run that serves something other than a Git host call stays, as TICKET.md assumes. Examples: StartTeam.publish and the board sync and view (project tool), documents.write and the release index (files), the finish locks, and the start rule's force.
- Nothing under src/hscaffold/extension/adapter/git/ calls asyncio.run, asyncio.to_thread or a thread pool any more. This is checked by a source scan in tests/contract/git/host/test_interface.py. The convention rule that fails them anywhere is T9.28's, as TICKET.md puts it out of scope.
- Several test folders are at or near the five-file limit (planner facts), so the plan adds one new test file only: tests/contract/git/host/test_interface.py, which takes tests/contract/git/host from 4 to 5 files. Every other test change edits an existing file.
- The contract tests run on Windows, macOS and Linux in the existing CI matrix (Platforms budget). The plan changes no CI file.
- The relayed user request (claim and plan T9.20, T9.21, T9.22, T9.23, T9.25, T9.29 and T9.50, and auto-approve the plans) was addressed to the coordinator. This planner acted only on its brief, planning T9.25, and changed nothing for that request (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K22](#k22) | 8 of 9 |
| 2 | [K09](#k09), [K15](#k15) | 2 of 2 |
| 3 | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K16](#k16), [K21](#k21) | 7 of 7 |
| 4 | [K17](#k17), [K19](#k19), [K23](#k23) | 3 of 3 |
| 5 | [K18](#k18) | 1 of 1 |
| 6 | [K20](#k20) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Contract suite v2: core contract, fakes, plain Git and the interface test | 🧪 test-writer | none | [K09](#k09), [K10](#k10) |
| 1 | [K02](#k02) Contract suite v2: the GitHub, GitLab and Bitbucket suites | 🧪 test-writer | none | [K11](#k11), [K12](#k12), [K13](#k13) |
| 1 | [K03](#k03) Unit tests v2: the base class, the protection reader, the HTTP client and plain Git | 🧪 test-writer | none | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) |
| 1 | [K04](#k04) Unit tests v2: the GitHub adapter | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Unit tests v2: the GitLab and Bitbucket adapters | 🧪 test-writer | none | [K12](#k12), [K13](#k13) |
| 1 | [K06](#k06) Tests of the board callers awaiting the Git host | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K07](#k07) Tests of the ticket callers awaiting the Git host | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K08](#k08) Tests of the lifecycle and adoption callers: identity, doctor team, the own-repository guard and protection rules | 🧪 test-writer | none | [K15](#k15), [K14](#k14), [K16](#k16) |
| 2 | [K09](#k09) GitHostAdapter version 2, ProtectionReader and GitHostClient as coroutines | 🐍 implementer | [K01](#k01), [K03](#k03) | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K16](#k16), [K17](#k17), [K19](#k19), [K18](#k18), [K21](#k21) |
| 2 | [K15](#k15) OwnRepositoryGuard awaiting its GitCommand, and its lifecycle callers | 🐍 implementer | [K08](#k08) | [K20](#k20) |
| 3 | [K10](#k10) The plain Git adapter and PlainRepository as coroutines | 🐍 implementer | [K09](#k09), [K01](#k01), [K03](#k03) | [K19](#k19) |
| 3 | [K11](#k11) The GitHub adapter as coroutines | 🐍 implementer | [K09](#k09), [K02](#k02), [K03](#k03), [K04](#k04) | [K19](#k19) |
| 3 | [K12](#k12) The GitLab adapter as coroutines | 🐍 implementer | [K09](#k09), [K02](#k02), [K03](#k03), [K05](#k05) | [K19](#k19) |
| 3 | [K13](#k13) The Bitbucket adapter as coroutines | 🐍 implementer | [K09](#k09), [K02](#k02), [K05](#k05) | [K19](#k19) |
| 3 | [K14](#k14) Identity, whoami and the doctor's Git host and team checks awaiting the adapter | 🐍 implementer | [K09](#k09), [K08](#k08) | [K17](#k17), [K20](#k20) |
| 3 | [K16](#k16) Adoption: the protection rules read awaiting the adapter | 🐍 implementer | [K09](#k09), [K08](#k08) | [K20](#k20) |
| 4 | [K17](#k17) Board callers awaiting the Git host: publication, branches, release, view link, issue filing and claims | 🐍 implementer | [K09](#k09), [K14](#k14), [K06](#k06) | [K18](#k18), [K20](#k20) |
| 4 | [K19](#k19) Git host interface page, adapter pages and the adapter READMEs for version 2 | 📝 doc-writer | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | none |
| 5 | [K18](#k18) Ticket callers awaiting the Git host: finish, approver, start team and the assignee | 🐍 implementer | [K09](#k09), [K17](#k17), [K07](#k07) | [K20](#k20) |
| 6 | [K20](#k20) Module and command READMEs for the awaited Git host calls | 📝 doc-writer | [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18) | none |
| 1 | [K22](#k22) Setup tests: the init fixture's registry speaks Git host interface version 2 | 🧪 test-writer | none | [K21](#k21) |
| 3 | [K21](#k21) Setup: the default registry speaks Git host interface version 2 | 🐍 implementer | [K09](#k09), [K22](#k22) | [K23](#k23) |
| 4 | [K23](#k23) Setup README: the default registry of init and its replay | 📝 doc-writer | [K21](#k21) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Contract suite v2: core contract, fakes, plain Git and the interface test"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Contract suite v2: the GitHub, GitLab and Bitbucket suites"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Unit tests v2: the base class, the protection reader, the HTTP client and plain Git"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Unit tests v2: the GitHub adapter"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Unit tests v2: the GitLab and Bitbucket adapters"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the board callers awaiting the Git host"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the ticket callers awaiting the Git host"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the lifecycle and adoption callers: identity, doctor team, the own-repository guard and protection rules"]:::test_writer
    K22["K22 · 🧪 test-writer<br/>Setup tests: the init fixture's registry speaks Git host interface version 2"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>GitHostAdapter version 2, ProtectionReader and GitHostClient as coroutines"]:::implementer
    K15["K15 · 🐍 implementer<br/>OwnRepositoryGuard awaiting its GitCommand, and its lifecycle callers"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>The plain Git adapter and PlainRepository as coroutines"]:::implementer
    K11["K11 · 🐍 implementer<br/>The GitHub adapter as coroutines"]:::implementer
    K12["K12 · 🐍 implementer<br/>The GitLab adapter as coroutines"]:::implementer
    K13["K13 · 🐍 implementer<br/>The Bitbucket adapter as coroutines"]:::implementer
    K14["K14 · 🐍 implementer<br/>Identity, whoami and the doctor's Git host and team checks awaiting the adapter"]:::implementer
    K16["K16 · 🐍 implementer<br/>Adoption: the protection rules read awaiting the adapter"]:::implementer
    K21["K21 · 🐍 implementer<br/>Setup: the default registry speaks Git host interface version 2"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K17["K17 · 🐍 implementer<br/>Board callers awaiting the Git host: publication, branches, release, view link, issue filing and claims"]:::implementer
    K19["K19 · 📝 doc-writer<br/>Git host interface page, adapter pages and the adapter READMEs for version 2"]:::doc_writer
    K23["K23 · 📝 doc-writer<br/>Setup README: the default registry of init and its replay"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K18["K18 · 🐍 implementer<br/>Ticket callers awaiting the Git host: finish, approver, start team and the assignee"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K20["K20 · 📝 doc-writer<br/>Module and command READMEs for the awaited Git host calls"]:::doc_writer
  end
  K01 --> K09
  K03 --> K09
  K08 --> K15
  K09 --> K10
  K01 --> K10
  K03 --> K10
  K09 --> K11
  K02 --> K11
  K03 --> K11
  K04 --> K11
  K09 --> K12
  K02 --> K12
  K03 --> K12
  K05 --> K12
  K09 --> K13
  K02 --> K13
  K05 --> K13
  K09 --> K14
  K08 --> K14
  K09 --> K16
  K08 --> K16
  K09 --> K17
  K14 --> K17
  K06 --> K17
  K09 --> K19
  K10 --> K19
  K11 --> K19
  K12 --> K19
  K13 --> K19
  K09 --> K18
  K17 --> K18
  K07 --> K18
  K14 --> K20
  K15 --> K20
  K16 --> K20
  K17 --> K20
  K18 --> K20
  K09 --> K21
  K22 --> K21
  K21 --> K23
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Contract suite v2: core contract, fakes, plain Git and the interface test

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/contract/git/host/contract.py`
- `tests/contract/git/host/conftest.py`
- `tests/contract/git/host/fake/host.py`
- `tests/contract/git/host/fake/limited_git_host.py`
- `tests/contract/git/host/fake/incomplete_git_host.py`
- `tests/contract/git/host/test_contract.py`
- `tests/contract/git/host/test_failures.py`
- `tests/contract/git/host/test_registration.py`
- `tests/contract/git/host/test_interface.py`
- `tests/contract/git/host/plain/conftest.py`
- `tests/contract/git/host/plain/test_contract.py`
- `tests/contract/git/host/plain/test_push.py`
- `tests/contract/git/host/plain/test_branches.py`
- `tests/contract/git/host/plain/test_offline.py`
- `tests/contract/git/host/plain/test_done.py`
- `tests/contract/git/host/plain/lease/test_lease.py`
- `tests/contract/git/host/plain/comment/test_comment.py`
- `tests/contract/mcp/server/fake/host.py`

**Done when:** The tests load and are collected: `uv run pytest tests/contract/git/host tests/contract/mcp --collect-only -q` exits 0. Against today's code, test_interface.py fails on the version and coroutine checks. `uv run ruff check tests/contract/git tests/contract/mcp` passes.

**Brief:**

Rewrite the core of the Git host contract suite for version 2 of the interface, before the code changes. Specs: REQ-T01-10 criteria 7, 8 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and the design page docs/technical/interfaces/git-host.md.

1. In contract.py, the fakes (FakeGitHost, the limited and incomplete hosts, conftest.py), test_contract.py, test_failures.py, test_registration.py and the plain/ contract tests, call each coroutine operation through asyncio.run. There are no async tests: the async-test convention forbids them. The fakes declare every coroutine operation as async def. Keep the class names, fixtures and helpers contract.py exposes, because the per-host suites (tests/contract/git/host/github|gitlab|bitbucket) reuse them unchanged. The assertions stay the same: an unsupported operation returns a Degradation, a reserved one raises SEGitHostReservedError for an agent, and no token appears in an answer, a log line or an error.
2. Update tests/contract/mcp/server/fake/host.py (RecordingGitHost, a FakeGitHost) to async def overrides that await super().
3. Add tests/contract/git/host/test_interface.py with one class, TestGitHostInterface, holding sentence-named tests:
   - every registered adapter (github, gitlab, bitbucket, plain) declares INTERFACE_VERSION "2", and describe() says so;
   - each name of GitHostAdapter.OPERATIONS but describe is a coroutine function on every adapter (inspect.iscoroutinefunction), while describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files are not;
   - a Git host class that declares INTERFACE_VERSION "1" is refused by the registry with SERegistryContractError, naming version 2. Register it the way test_registration.py does;
   - no file under src/hscaffold/extension/adapter/git/, nor src/hscaffold/extension/adapter/http/git.py, nor src/hscaffold/module/lifecycle/approval/repository/repository.py, holds asyncio.run, to_thread, ThreadPoolExecutor or threading. This is a source scan;
   - no file under src/hscaffold/module/ calls asyncio.to_thread with an attribute named after an operation of GitHostAdapter.OPERATIONS as its first argument. This is a regex scan.

Follow AGENT.md, Tests. tests/contract/git/host holds 4 Python files, so test_interface.py is the 5th and last. If you need a file not listed here, report it in blocked_by.

Interface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).

Module hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):
- INTERFACE_VERSION: ClassVar[str] = "2"
- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=["2"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.
- Synchronous and unchanged:
  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None
  - describe(self) -> GitHostDescription, with interface_version "2"
  - claims_remote(self, host: str) -> bool
  - ci_files(self, root: Path) -> List[Path]
  - ci_actor(self) -> Optional[str]
  - reserved_operations(self) -> List[str]
  - agent_operations(self) -> List[str]
  - long_lived_branches(self) -> List[str]
  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError
  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError
  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation
  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]
  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]
  - private _check_git, _in_utc, _comments_since and _host_name
- Coroutines (async def), with the parameters and return types of version 1:
  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]
  - delete_branch(self, name: str) -> Optional[Degradation]
  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]
  - release_assets(self, tag: str) -> Union[List[str], Degradation]
  - secret_exists(self, name: str) -> Union[bool, Degradation]
  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]
  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]
- Abstract coroutines:
  - check_access(self) -> Union[GitAccess, Degradation]
  - current_account(self) -> Union[GitAccount, Degradation]
  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]
  - list_branches(self) -> Union[List[GitBranch], Degradation]
  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]
  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]
  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]
  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]
  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]
  - enable_automerge(self, number: int) -> Optional[Degradation]
  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]
  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]
  - approvals(self, number: int) -> Union[List[Approval], Degradation]
  - milestones(self) -> Union[List[str], Degradation]
  - close_milestone(self, name: str) -> Optional[Degradation]
  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]
  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]
- Private coroutines:
  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]
  - abstract _delete_branch(self, name: str) -> Optional[Degradation]
  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]
  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]
  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]
  - _ci_account(self) -> Optional[GitAccount]
  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount
  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError
  - _check_lease(self, folder: Path, branch: str, lease: str) -> None
  - _push_leased(self, folder: Path, branch: str, lease: str) -> None
  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch
- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.

Errors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.

Registry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is "1" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says "needs interface version '1'" and "The engine speaks interface versions 2."

Module hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):
- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]
- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]

Module hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):
- __init__ is unchanged.
- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue
- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue
- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]
- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.
- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.

Module hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:
- __init__(self, root: Path, executable: str = "git", logger: Optional[Logger] = None) -> None
- coroutines, with the same errors as today:
  - remote(self) -> Optional[str]
  - has_ref(self, name: str) -> bool
  - commit_of(self, name: str) -> str
  - branches(self, remote: Optional[str] = None) -> List[GitBranch]
  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch
  - delete(self, branch: str, remote: str) -> None
  - is_ancestor(self, commit: str, of: str) -> bool
- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.
- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.

Per-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.

Tests call every coroutine through asyncio.run and never write an async test.

### <a id="k02"></a>K02: Contract suite v2: the GitHub, GitLab and Bitbucket suites

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11), [K12](#k12), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/contract/git/host/github/conftest.py`
- `tests/contract/git/host/github/test_contract.py`
- `tests/contract/git/host/github/test_comment.py`
- `tests/contract/git/host/github/test_secret.py`
- `tests/contract/git/host/github/test_doctor.py`
- `tests/contract/git/host/gitlab/conftest.py`
- `tests/contract/git/host/gitlab/test_contract.py`
- `tests/contract/git/host/gitlab/test_comment.py`
- `tests/contract/git/host/gitlab/test_secrecy.py`
- `tests/contract/git/host/bitbucket/conftest.py`
- `tests/contract/git/host/bitbucket/test_contract.py`
- `tests/contract/git/host/bitbucket/test_registration.py`
- `tests/contract/git/host/bitbucket/access/test_access.py`
- `tests/contract/git/host/bitbucket/branch/test_branch.py`
- `tests/contract/git/host/bitbucket/comment/test_comment.py`
- `tests/contract/git/host/bitbucket/degradation/test_degradation.py`
- `tests/contract/git/host/bitbucket/failure/test_failure.py`
- `tests/contract/git/host/bitbucket/pull/test_pull.py`
- `tests/contract/git/host/bitbucket/restriction/test_restriction.py`
- `tests/contract/git/host/bitbucket/status/test_status.py`
- `tests/contract/git/host/bitbucket/fake/adapter/adapter.py`

**Done when:** `uv run pytest tests/contract/git/host/github tests/contract/git/host/gitlab tests/contract/git/host/bitbucket --collect-only -q` exits 0 and `uv run ruff check tests/contract/git/host` passes.

**Brief:**

Rewrite the contract suites of the GitHub, GitLab and Bitbucket adapters for version 2 of the Git host interface. Specs: I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and the design pages docs/technical/interfaces/git-host.md, docs/technical/adapters/github.md and docs/technical/adapters/gitlab.md.

- Every call of an operation that is now a coroutine runs through asyncio.run. No async tests.
- The stand-in servers (replay, recorded and fake handlers and servers) stay as they are.
- The fake Bitbucket adapter (bitbucket/fake/adapter/adapter.py) declares its coroutine operations async def.
- Keep every assertion: degradations, SEGitHostReservedError for an agent on a reserved operation, and no token in an answer, a log line or an error (caplog and the error texts).
- Reuse tests/contract/git/host/contract.py as it is. Its class names and fixtures do not change, and K01 converts its calls.

If you need a file not listed here, report it in blocked_by.

Interface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).

Module hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):
- INTERFACE_VERSION: ClassVar[str] = "2"
- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=["2"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.
- Synchronous and unchanged:
  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None
  - describe(self) -> GitHostDescription, with interface_version "2"
  - claims_remote(self, host: str) -> bool
  - ci_files(self, root: Path) -> List[Path]
  - ci_actor(self) -> Optional[str]
  - reserved_operations(self) -> List[str]
  - agent_operations(self) -> List[str]
  - long_lived_branches(self) -> List[str]
  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError
  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError
  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation
  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]
  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]
  - private _check_git, _in_utc, _comments_since and _host_name
- Coroutines (async def), with the parameters and return types of version 1:
  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]
  - delete_branch(self, name: str) -> Optional[Degradation]
  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]
  - release_assets(self, tag: str) -> Union[List[str], Degradation]
  - secret_exists(self, name: str) -> Union[bool, Degradation]
  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]
  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]
- Abstract coroutines:
  - check_access(self) -> Union[GitAccess, Degradation]
  - current_account(self) -> Union[GitAccount, Degradation]
  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]
  - list_branches(self) -> Union[List[GitBranch], Degradation]
  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]
  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]
  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]
  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]
  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]
  - enable_automerge(self, number: int) -> Optional[Degradation]
  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]
  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]
  - approvals(self, number: int) -> Union[List[Approval], Degradation]
  - milestones(self) -> Union[List[str], Degradation]
  - close_milestone(self, name: str) -> Optional[Degradation]
  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]
  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]
- Private coroutines:
  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]
  - abstract _delete_branch(self, name: str) -> Optional[Degradation]
  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]
  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]
  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]
  - _ci_account(self) -> Optional[GitAccount]
  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount
  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError
  - _check_lease(self, folder: Path, branch: str, lease: str) -> None
  - _push_leased(self, folder: Path, branch: str, lease: str) -> None
  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch
- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.

Errors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.

Registry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is "1" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says "needs interface version '1'" and "The engine speaks interface versions 2."

Module hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):
- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]
- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]

Module hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):
- __init__ is unchanged.
- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue
- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue
- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]
- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.
- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.

Module hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:
- __init__(self, root: Path, executable: str = "git", logger: Optional[Logger] = None) -> None
- coroutines, with the same errors as today:
  - remote(self) -> Optional[str]
  - has_ref(self, name: str) -> bool
  - commit_of(self, name: str) -> str
  - branches(self, remote: Optional[str] = None) -> List[GitBranch]
  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch
  - delete(self, branch: str, remote: str) -> None
  - is_ancestor(self, commit: str, of: str) -> bool
- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.
- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.

Per-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.

Tests call every coroutine through asyncio.run and never write an async test.

### <a id="k03"></a>K03: Unit tests v2: the base class, the protection reader, the HTTP client and plain Git

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/conftest.py`
- `tests/extension/adapter/git/helpers.py`
- `tests/extension/adapter/git/test_host.py`
- `tests/extension/adapter/git/test_push.py`
- `tests/extension/adapter/git/lease/test_default.py`
- `tests/extension/adapter/git/lease/test_github.py`
- `tests/extension/adapter/git/lease/test_gitlab.py`
- `tests/extension/adapter/git/account/conftest.py`
- `tests/extension/adapter/git/account/ci_host.py`
- `tests/extension/adapter/git/account/test_actor.py`
- `tests/extension/adapter/git/account/test_host.py`
- `tests/extension/adapter/git/account/test_plain.py`
- `tests/extension/adapter/git/protection/stand_in_adapter.py`
- `tests/extension/adapter/git/protection/stand_in_reader.py`
- `tests/extension/adapter/git/protection/test_protection.py`
- `tests/extension/adapter/git/host/asset/stand_in.py`
- `tests/extension/adapter/git/host/asset/test_asset.py`
- `tests/extension/adapter/git/plain/test_plain.py`
- `tests/extension/adapter/git/plain/test_release.py`
- `tests/extension/adapter/git/plain/repository/conftest.py`
- `tests/extension/adapter/git/plain/repository/test_repository.py`
- `tests/extension/adapter/http/git/upload/client.py`
- `tests/extension/adapter/http/git/upload/test_upload.py`

**Done when:** `uv run pytest tests/extension/adapter/git/test_host.py tests/extension/adapter/git/lease tests/extension/adapter/git/account tests/extension/adapter/git/protection tests/extension/adapter/git/host tests/extension/adapter/git/plain tests/extension/adapter/http/git --collect-only -q` exits 0 and `uv run ruff check tests/extension/adapter` passes.

**Brief:**

Rewrite the unit tests of the Git host base class, ProtectionReader, GitHostClient, the plain adapter and PlainRepository for version 2. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and docs/technical/interfaces/git-host.md (Leases, Releases, Degradations).

- Call each coroutine through asyncio.run, and make every stand-in host, reader and client subclass declare its coroutine methods async def.
- Keep every assertion on messages, logs and errors. The lease refusals keep their exact texts, and the upload refusals still come before the token leaves.
- Add one sentence-named test in test_repository.py: PlainRepository.push and branches run inside an already running event loop (call them from one coroutine through asyncio.run). This proves there is no event loop of its own (criterion 7).
- Add one test in test_upload.py: GitHostClient.request and upload are coroutine functions.

The folders of tests/extension/adapter/git are at or near the five-file limit, so add no new file. If you need a file not listed here, report it in blocked_by.

Interface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).

Module hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):
- INTERFACE_VERSION: ClassVar[str] = "2"
- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=["2"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.
- Synchronous and unchanged:
  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None
  - describe(self) -> GitHostDescription, with interface_version "2"
  - claims_remote(self, host: str) -> bool
  - ci_files(self, root: Path) -> List[Path]
  - ci_actor(self) -> Optional[str]
  - reserved_operations(self) -> List[str]
  - agent_operations(self) -> List[str]
  - long_lived_branches(self) -> List[str]
  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError
  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError
  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation
  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]
  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]
  - private _check_git, _in_utc, _comments_since and _host_name
- Coroutines (async def), with the parameters and return types of version 1:
  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]
  - delete_branch(self, name: str) -> Optional[Degradation]
  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]
  - release_assets(self, tag: str) -> Union[List[str], Degradation]
  - secret_exists(self, name: str) -> Union[bool, Degradation]
  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]
  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]
- Abstract coroutines:
  - check_access(self) -> Union[GitAccess, Degradation]
  - current_account(self) -> Union[GitAccount, Degradation]
  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]
  - list_branches(self) -> Union[List[GitBranch], Degradation]
  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]
  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]
  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]
  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]
  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]
  - enable_automerge(self, number: int) -> Optional[Degradation]
  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]
  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]
  - approvals(self, number: int) -> Union[List[Approval], Degradation]
  - milestones(self) -> Union[List[str], Degradation]
  - close_milestone(self, name: str) -> Optional[Degradation]
  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]
  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]
- Private coroutines:
  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]
  - abstract _delete_branch(self, name: str) -> Optional[Degradation]
  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]
  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]
  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]
  - _ci_account(self) -> Optional[GitAccount]
  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount
  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError
  - _check_lease(self, folder: Path, branch: str, lease: str) -> None
  - _push_leased(self, folder: Path, branch: str, lease: str) -> None
  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch
- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.

Errors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.

Registry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is "1" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says "needs interface version '1'" and "The engine speaks interface versions 2."

Module hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):
- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]
- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]

Module hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):
- __init__ is unchanged.
- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue
- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue
- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]
- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.
- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.

Module hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:
- __init__(self, root: Path, executable: str = "git", logger: Optional[Logger] = None) -> None
- coroutines, with the same errors as today:
  - remote(self) -> Optional[str]
  - has_ref(self, name: str) -> bool
  - commit_of(self, name: str) -> str
  - branches(self, remote: Optional[str] = None) -> List[GitBranch]
  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch
  - delete(self, branch: str, remote: str) -> None
  - is_ancestor(self, commit: str, of: str) -> bool
- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.
- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.

Per-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.

Tests call every coroutine through asyncio.run and never write an async test.

### <a id="k04"></a>K04: Unit tests v2: the GitHub adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/github/test_registration.py`
- `tests/extension/adapter/git/github/test_answer.py`
- `tests/extension/adapter/git/github/client/conftest.py`
- `tests/extension/adapter/git/github/client/test_page.py`
- `tests/extension/adapter/git/github/client/test_graphql.py`
- `tests/extension/adapter/git/github/client/test_site.py`
- `tests/extension/adapter/git/github/client/test_token.py`
- `tests/extension/adapter/git/github/client/test_failure.py`
- `tests/extension/adapter/git/github/github/pull/conftest.py`
- `tests/extension/adapter/git/github/github/pull/test_label.py`
- `tests/extension/adapter/git/github/github/pull/test_check.py`
- `tests/extension/adapter/git/github/github/pull/test_automerge.py`
- `tests/extension/adapter/git/github/github/pull/test_open.py`
- `tests/extension/adapter/git/github/github/pull/test_review.py`
- `tests/extension/adapter/git/github/github/repository/conftest.py`
- `tests/extension/adapter/git/github/github/repository/test_reserved.py`
- `tests/extension/adapter/git/github/github/repository/test_branch.py`
- `tests/extension/adapter/git/github/github/repository/test_access.py`
- `tests/extension/adapter/git/github/github/repository/test_protection.py`
- `tests/extension/adapter/git/github/github/repository/test_tracking.py`
- `tests/extension/adapter/git/github/protection/test_protection.py`
- `tests/extension/adapter/git/github/release/test_release.py`
- `tests/extension/adapter/git/github/release/stand_in_api.py`

**Done when:** `uv run pytest tests/extension/adapter/git/github --collect-only -q` exits 0 and `uv run ruff check tests/extension/adapter/git/github` passes.

**Brief:**

Rewrite the unit tests of the GitHub adapter (github.py, client/, reader/, protection/, release/) for version 2. Specs: I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and the design pages docs/technical/adapters/github.md and docs/technical/interfaces/git-host.md.

- Every adapter operation and every client, reader, protection or release method that sends a request is called through asyncio.run.
- Parsing helpers stay synchronous, among them the answer reader of test_answer.py and read_jobs.
- Keep every assertion and the local stand-in servers. There are no mocks.

All the github/ test folders are at or near the five-file limit, so add no file. If you need a file not listed here, report it in blocked_by.

Interface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).

Module hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):
- INTERFACE_VERSION: ClassVar[str] = "2"
- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=["2"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.
- Synchronous and unchanged:
  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None
  - describe(self) -> GitHostDescription, with interface_version "2"
  - claims_remote(self, host: str) -> bool
  - ci_files(self, root: Path) -> List[Path]
  - ci_actor(self) -> Optional[str]
  - reserved_operations(self) -> List[str]
  - agent_operations(self) -> List[str]
  - long_lived_branches(self) -> List[str]
  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError
  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError
  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation
  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]
  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]
  - private _check_git, _in_utc, _comments_since and _host_name
- Coroutines (async def), with the parameters and return types of version 1:
  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]
  - delete_branch(self, name: str) -> Optional[Degradation]
  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]
  - release_assets(self, tag: str) -> Union[List[str], Degradation]
  - secret_exists(self, name: str) -> Union[bool, Degradation]
  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]
  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]
- Abstract coroutines:
  - check_access(self) -> Union[GitAccess, Degradation]
  - current_account(self) -> Union[GitAccount, Degradation]
  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]
  - list_branches(self) -> Union[List[GitBranch], Degradation]
  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]
  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]
  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]
  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]
  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]
  - enable_automerge(self, number: int) -> Optional[Degradation]
  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]
  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]
  - approvals(self, number: int) -> Union[List[Approval], Degradation]
  - milestones(self) -> Union[List[str], Degradation]
  - close_milestone(self, name: str) -> Optional[Degradation]
  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]
  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]
- Private coroutines:
  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]
  - abstract _delete_branch(self, name: str) -> Optional[Degradation]
  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]
  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]
  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]
  - _ci_account(self) -> Optional[GitAccount]
  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount
  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError
  - _check_lease(self, folder: Path, branch: str, lease: str) -> None
  - _push_leased(self, folder: Path, branch: str, lease: str) -> None
  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch
- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.

Errors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.

Registry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is "1" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says "needs interface version '1'" and "The engine speaks interface versions 2."

Module hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):
- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]
- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]

Module hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):
- __init__ is unchanged.
- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue
- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue
- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]
- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.
- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.

Module hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:
- __init__(self, root: Path, executable: str = "git", logger: Optional[Logger] = None) -> None
- coroutines, with the same errors as today:
  - remote(self) -> Optional[str]
  - has_ref(self, name: str) -> bool
  - commit_of(self, name: str) -> str
  - branches(self, remote: Optional[str] = None) -> List[GitBranch]
  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch
  - delete(self, branch: str, remote: str) -> None
  - is_ancestor(self, commit: str, of: str) -> bool
- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.
- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.

Per-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.

Tests call every coroutine through asyncio.run and never write an async test.

### <a id="k05"></a>K05: Unit tests v2: the GitLab and Bitbucket adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/gitlab/client/conftest.py`
- `tests/extension/adapter/git/gitlab/client/test_client.py`
- `tests/extension/adapter/git/gitlab/gitlab/conftest.py`
- `tests/extension/adapter/git/gitlab/gitlab/test_request.py`
- `tests/extension/adapter/git/gitlab/gitlab/test_branch.py`
- `tests/extension/adapter/git/gitlab/gitlab/test_access.py`
- `tests/extension/adapter/git/gitlab/gitlab/test_issue.py`
- `tests/extension/adapter/git/gitlab/gitlab/test_pipeline.py`
- `tests/extension/adapter/git/gitlab/reader/test_account.py`
- `tests/extension/adapter/git/gitlab/reader/test_protection.py`
- `tests/extension/adapter/git/gitlab/reader/test_job.py`
- `tests/extension/adapter/git/gitlab/reader/test_request.py`
- `tests/extension/adapter/git/gitlab/protection/test_protection.py`
- `tests/extension/adapter/git/gitlab/release/test_release.py`
- `tests/extension/adapter/git/gitlab/release/stand_in_api.py`
- `tests/extension/adapter/git/bitbucket/protection/test_protection.py`
- `tests/extension/adapter/git/bitbucket/release/test_release.py`
- `tests/extension/adapter/git/bitbucket/release/stand_in_api.py`

**Done when:** `uv run pytest tests/extension/adapter/git/gitlab tests/extension/adapter/git/bitbucket --collect-only -q` exits 0 and `uv run ruff check tests/extension/adapter/git/gitlab tests/extension/adapter/git/bitbucket` passes.

**Brief:**

Rewrite the unit tests of the GitLab and Bitbucket adapters (gitlab.py, bitbucket.py and their client/, reader/, protection/, release/) for version 2. Specs: I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and the design pages docs/technical/adapters/gitlab.md and docs/technical/interfaces/git-host.md.

- Call every coroutine through asyncio.run. GitLab's push through Git is now awaited inside the adapter, so test_branch.py drives it from asyncio.run.
- Keep every assertion and the stand-in servers.

The gitlab/gitlab folder is at the five-file limit, so add no file. If you need a file not listed here, report it in blocked_by.

Interface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).

Module hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):
- INTERFACE_VERSION: ClassVar[str] = "2"
- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=["2"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.
- Synchronous and unchanged:
  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None
  - describe(self) -> GitHostDescription, with interface_version "2"
  - claims_remote(self, host: str) -> bool
  - ci_files(self, root: Path) -> List[Path]
  - ci_actor(self) -> Optional[str]
  - reserved_operations(self) -> List[str]
  - agent_operations(self) -> List[str]
  - long_lived_branches(self) -> List[str]
  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError
  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError
  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation
  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]
  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]
  - private _check_git, _in_utc, _comments_since and _host_name
- Coroutines (async def), with the parameters and return types of version 1:
  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]
  - delete_branch(self, name: str) -> Optional[Degradation]
  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]
  - release_assets(self, tag: str) -> Union[List[str], Degradation]
  - secret_exists(self, name: str) -> Union[bool, Degradation]
  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]
  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]
- Abstract coroutines:
  - check_access(self) -> Union[GitAccess, Degradation]
  - current_account(self) -> Union[GitAccount, Degradation]
  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]
  - list_branches(self) -> Union[List[GitBranch], Degradation]
  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]
  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]
  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]
  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]
  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]
  - enable_automerge(self, number: int) -> Optional[Degradation]
  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]
  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]
  - approvals(self, number: int) -> Union[List[Approval], Degradation]
  - milestones(self) -> Union[List[str], Degradation]
  - close_milestone(self, name: str) -> Optional[Degradation]
  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]
  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]
- Private coroutines:
  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]
  - abstract _delete_branch(self, name: str) -> Optional[Degradation]
  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]
  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]
  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]
  - _ci_account(self) -> Optional[GitAccount]
  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount
  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError
  - _check_lease(self, folder: Path, branch: str, lease: str) -> None
  - _push_leased(self, folder: Path, branch: str, lease: str) -> None
  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch
- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.

Errors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.

Registry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is "1" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says "needs interface version '1'" and "The engine speaks interface versions 2."

Module hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):
- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]
- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]

Module hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):
- __init__ is unchanged.
- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue
- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue
- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]
- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.
- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.

Module hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:
- __init__(self, root: Path, executable: str = "git", logger: Optional[Logger] = None) -> None
- coroutines, with the same errors as today:
  - remote(self) -> Optional[str]
  - has_ref(self, name: str) -> bool
  - commit_of(self, name: str) -> str
  - branches(self, remote: Optional[str] = None) -> List[GitBranch]
  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch
  - delete(self, branch: str, remote: str) -> None
  - is_ancestor(self, commit: str, of: str) -> bool
- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.
- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.

Per-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.

Tests call every coroutine through asyncio.run and never write an async test.

### <a id="k06"></a>K06: Tests of the board callers awaiting the Git host

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/board/publication/publication/stand_in_host.py`
- `tests/module/board/publication/publication/test_failure.py`
- `tests/module/board/publication/publication/test_host.py`
- `tests/module/board/publication/publication/test_plain.py`
- `tests/module/board/publication/publication/test_refusal.py`
- `tests/module/board/branch/survey/test_base.py`
- `tests/module/board/branch/survey/test_remote.py`
- `tests/module/board/branch/survey/test_survey.py`
- `tests/module/board/branch/prune/test_deletion.py`
- `tests/module/board/branch/prune/test_option.py`
- `tests/module/board/branch/prune/test_refusal.py`
- `tests/module/board/branch/prune/test_forward.py`
- `tests/module/board/release/job/asset_host.py`
- `tests/module/board/release/job/test_job.py`
- `tests/module/board/view/view/stand_in_host.py`
- `tests/module/board/view/link/test_link.py`
- `tests/module/board/issue/filing/test_filing.py`
- `tests/module/board/claim/claim/conftest.py`
- `tests/module/board/claim/claim/test_take.py`
- `tests/module/board/claim/claim/test_hand_over.py`
- `tests/module/board/claim/claim/test_release.py`
- `tests/module/board/claim/claim/test_release_idle.py`
- `tests/module/board/claim/person/test_person.py`
- `tests/command/claim/test_claim.py`
- `tests/module/adoption/pipeline/protection/stand_in_adapter.py`
- `tests/module/board/branch/prune/stand_in_host.py`
- `tests/module/board/branch/survey/stand_in_host.py`
- `tests/module/board/issue/filing/stand_in_host.py`
- `tests/module/board/release/release/artefact/asset_host.py`
- `tests/module/board/release/release/stand_in_host.py`
- `tests/module/board/view/link/stand_in_host.py`
- `tests/module/lifecycle/doctor/git/stand_in_host.py`
- `tests/module/lifecycle/doctor/team/people_host.py`
- `tests/module/lifecycle/identity/team_host.py`
- `tests/module/ticket/assignee/host/stand_in_host.py`
- `tests/module/ticket/start/rule/team/stand_in_host.py`
- `tests/module/board/claim/claim/network/tool.py`

**Done when:** `uv run pytest tests/module/board tests/command/claim --collect-only -q` exits 0 and `uv run ruff check tests/module/board tests/command/claim` passes.

**Brief:**

Update the tests of the board's callers of the Git host to version 2: publication, branch survey and prune, the release job, the view link, the customer issue filing, and the claim flow (Claimant, TicketClaim and its command). Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and docs/technical/interfaces/git-host.md.

- Every stand-in host that subclasses GitHostAdapter (stand_in_host.py, asset_host.py) declares its operations async def.
- Claimant.verified, TicketClaim.take, hand_over and release, and CustomerIssueFiling.file are called through asyncio.run.
- tests/command/claim/test_claim.py still drives the Typer command, whose output and exit codes are as today (D47).
- Assert the same messages and exit codes as today.

If a test of module/board/release/release.py or another board test needs a stand-in host change, report the file in blocked_by.

Interface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).

Base: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.

Callers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.

module/lifecycle:
- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.
- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.
- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = "git", logger: Optional[Logger] = None):
  - async def is_own(self, root: Path) -> bool
  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff
  - dogfooding_on(self, root: Path) -> bool stays synchronous
  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.
- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.
- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.
- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.
- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.
- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.

module/adoption:
- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].
- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.

module/board:
- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.
- hscaffold.module.board.claim.claim.TicketClaim:
  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode
  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode
  - async def release(self, ticket_id: str) -> ExitCode
  - release_idle(self) -> ExitCode stays synchronous
  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.
- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.
- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).

module/ticket:
- hscaffold.module.ticket.assignee.assignee.TicketAssignee:
  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]
  - async def require(self, ticket_id: str) -> None
  - same exceptions as today
  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous
- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.
- The planning flow of module/ticket/plan/planning.py awaits require.
- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.
- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].
- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.

Tests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.

### <a id="k07"></a>K07: Tests of the ticket callers awaiting the Git host

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/finish/stand_in_host.py`
- `tests/module/ticket/finish/publish/test_publish.py`
- `tests/module/ticket/finish/finish/test_refusal.py`
- `tests/module/ticket/finish/fixup/checkout/test_checkout.py`
- `tests/module/ticket/approval/approver/test_approver.py`
- `tests/module/ticket/start/rule/team/change/test_change.py`
- `tests/module/ticket/start/rule/team/publication/test_publication.py`
- `tests/module/ticket/start/rule/team/team/test_forced.py`
- `tests/module/ticket/start/rule/team/team/test_publish.py`
- `tests/module/ticket/start/rule/team/team/test_read.py`
- `tests/module/ticket/assignee/helpers.py`
- `tests/module/ticket/assignee/flow/stand_in_assignee.py`
- `tests/module/ticket/assignee/page/test_page.py`
- `tests/module/ticket/assignee/assignee/test_unverified.py`
- `tests/module/ticket/assignee/assignee/test_unattended.py`
- `tests/module/ticket/assignee/assignee/test_plain.py`
- `tests/module/ticket/assignee/assignee/test_other.py`
- `tests/module/ticket/assignee/assignee/test_claim.py`
- `tests/module/ticket/assignee/assignee/group/test_group.py`
- `tests/module/ticket/group/run/test_assignee.py`
- `tests/module/ticket/group/planning/test_assignee.py`
- `tests/module/ticket/plan/planning/test_assignee.py`
- `tests/e2e/parity/start/test_assignee.py`

**Done when:** `uv run pytest tests/module/ticket/finish tests/module/ticket/approval tests/module/ticket/start/rule/team tests/module/ticket/assignee tests/module/ticket/group tests/module/ticket/plan/planning/test_assignee.py tests/e2e/parity/start --collect-only -q` exits 0 and `uv run ruff check tests/module/ticket tests/e2e/parity` passes.

**Brief:**

Update the tests of the ticket flows that call the Git host to version 2: the finish publication and fix-up checkout, the approver, the start rule's team read, TicketAssignee, and the group run, group planning and plan flows that use the assignee. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and docs/technical/interfaces/git-host.md.

- Stand-in hosts declare their operations async def. The stand-in assignee (flow/stand_in_assignee.py) declares ensure and require async def.
- TicketAssignee.ensure and require are called through asyncio.run.
- The flows that were already coroutines keep their tests' shape.
- Keep every message and exit code (D47).

If you need a file not listed here, report it in blocked_by.

Interface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).

Base: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.

Callers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.

module/lifecycle:
- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.
- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.
- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = "git", logger: Optional[Logger] = None):
  - async def is_own(self, root: Path) -> bool
  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff
  - dogfooding_on(self, root: Path) -> bool stays synchronous
  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.
- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.
- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.
- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.
- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.
- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.

module/adoption:
- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].
- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.

module/board:
- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.
- hscaffold.module.board.claim.claim.TicketClaim:
  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode
  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode
  - async def release(self, ticket_id: str) -> ExitCode
  - release_idle(self) -> ExitCode stays synchronous
  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.
- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.
- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).

module/ticket:
- hscaffold.module.ticket.assignee.assignee.TicketAssignee:
  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]
  - async def require(self, ticket_id: str) -> None
  - same exceptions as today
  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous
- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.
- The planning flow of module/ticket/plan/planning.py awaits require.
- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.
- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].
- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.

Tests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.

### <a id="k08"></a>K08: Tests of the lifecycle and adoption callers: identity, doctor team, the own-repository guard and protection rules

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15), [K14](#k14), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/identity/test_identity.py`
- `tests/module/lifecycle/whoami/helpers.py`
- `tests/module/lifecycle/whoami/test_question.py`
- `tests/module/lifecycle/whoami/test_statement.py`
- `tests/module/lifecycle/doctor/team/helpers.py`
- `tests/module/lifecycle/doctor/team/test_people.py`
- `tests/module/lifecycle/doctor/team/test_section.py`
- `tests/module/lifecycle/doctor/team/user/test_user.py`
- `tests/module/lifecycle/doctor/team/user/test_record.py`
- `tests/module/lifecycle/approval/repository/test_repository.py`
- `tests/module/lifecycle/approval/change/test_pack.py`
- `tests/module/lifecycle/approval/change/test_refusal.py`
- `tests/module/lifecycle/approval/change/test_rule.py`
- `tests/module/lifecycle/upgrade/test_dogfooding.py`
- `tests/module/lifecycle/upgrade/upgrade/helpers.py`
- `tests/module/lifecycle/upgrade/upgrade/test_merge.py`
- `tests/module/lifecycle/upgrade/upgrade/test_preview.py`
- `tests/module/lifecycle/upgrade/upgrade/test_write.py`
- `tests/module/lifecycle/upgrade/upgrade/test_confirmation.py`
- `tests/module/lifecycle/upgrade/upgrade/key/test_key.py`
- `tests/module/lifecycle/upgrade/upgrade/clash/test_clash.py`
- `tests/module/lifecycle/upgrade/upgrade/team/test_team.py`
- `tests/module/lifecycle/uninstall/test_dogfooding.py`
- `tests/module/lifecycle/uninstall/test_confirmation.py`
- `tests/module/lifecycle/uninstall/test_refusals.py`
- `tests/module/lifecycle/uninstall/test_removal.py`
- `tests/module/lifecycle/uninstall/key/test_key.py`
- `tests/module/lifecycle/uninstall/team/test_team.py`
- `tests/module/lifecycle/own/test_own.py`
- `tests/command/lifecycle/test_own.py`
- `tests/module/adoption/pipeline/protection/test_protection.py`
- `tests/module/adoption/install/install/journey/test_journey.py`

**Done when:** `uv run pytest tests/module/lifecycle/identity tests/module/lifecycle/whoami tests/module/lifecycle/doctor/team tests/module/lifecycle/approval tests/module/lifecycle/upgrade tests/module/lifecycle/uninstall tests/module/lifecycle/own tests/command/lifecycle tests/module/adoption/pipeline tests/module/adoption/install --collect-only -q` exits 0 and `uv run ruff check tests/module/lifecycle tests/module/adoption tests/command/lifecycle` passes.

**Brief:**

Update the tests of the lifecycle and adoption callers to version 2: Identity, Whoami, TeamCheck, OwnRepositoryGuard and its callers (ChangeSetApproval, Upgrade, Uninstall, OwnFlow), and the adoption ProtectionRuleReader. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and docs/technical/interfaces/git-host.md.

- Call each coroutine of the interface through asyncio.run. The stand-in hosts of the helpers declare their operations async def.
- In tests/module/lifecycle/approval/repository/test_repository.py, add one sentence-named test: OwnRepositoryGuard.is_own is a coroutine function and runs inside a running event loop. This proves there is no thread pool and no event loop of its own (criterion 7).
- The command tests (tests/command/lifecycle/test_own.py) still go through Typer, with today's output and exit codes.

Do not touch tests/module/lifecycle/doctor/desktop, tests/module/lifecycle/doctor/layer or tests/module/lifecycle/doctor/withdrawal: they belong to T9.30 and T9.41. If you need a file not listed here, report it in blocked_by.

Interface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).

Base: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.

Callers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.

module/lifecycle:
- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.
- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.
- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = "git", logger: Optional[Logger] = None):
  - async def is_own(self, root: Path) -> bool
  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff
  - dogfooding_on(self, root: Path) -> bool stays synchronous
  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.
- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.
- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.
- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.
- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.
- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.

module/adoption:
- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].
- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.

module/board:
- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.
- hscaffold.module.board.claim.claim.TicketClaim:
  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode
  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode
  - async def release(self, ticket_id: str) -> ExitCode
  - release_idle(self) -> ExitCode stays synchronous
  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.
- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.
- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).

module/ticket:
- hscaffold.module.ticket.assignee.assignee.TicketAssignee:
  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]
  - async def require(self, ticket_id: str) -> None
  - same exceptions as today
  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous
- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.
- The planning flow of module/ticket/plan/planning.py awaits require.
- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.
- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].
- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.

Tests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.

### <a id="k09"></a>K09: GitHostAdapter version 2, ProtectionReader and GitHostClient as coroutines

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01), [K03](#k03) | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K16](#k16), [K17](#k17), [K19](#k19), [K18](#k18), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/host.py`
- `src/hscaffold/extension/adapter/git/protection.py`
- `src/hscaffold/extension/adapter/http/git.py`

**Done when:** `uv run pytest tests/extension/adapter/git/test_host.py tests/extension/adapter/git/protection tests/extension/adapter/git/host tests/extension/adapter/http/git -n 2` passes, `uv run mypy src/hscaffold/extension/adapter/git/host.py src/hscaffold/extension/adapter/git/protection.py src/hscaffold/extension/adapter/http/git.py` passes, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Make the shared core of the Git host adapters asynchronous and declare interface version 2. Specs: REQ-T01-10 criteria 7, 8 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D65 (docs/specs/06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and the design page docs/technical/interfaces/git-host.md.

In host.py:
- Set INTERFACE_VERSION to "2" and CONTRACT.interface_versions to ["2"]. The registry then refuses version 1 with no change of its own (criterion 4).
- Turn every operation that calls the host or Git, and their private helpers, into async def, as the interface lists. _verified_account takes an awaitable reader.
- _run_git awaits command.execute(), and the asyncio import goes.
- describe, the checks, degrade, issue_form_files and pipeline_files stay synchronous.
- Keep every message, log line and error text (D47).
- Respect async-after-sync within each banner section.

In protection.py, read_protection becomes async and awaits adapter.read_branch_protection.

In http/git.py, _call, request, upload and user become async and await self._send_async. Leave http/client.py unchanged: its synchronous _send stays for the project-management adapters until T9.26.

The adapters themselves (github, gitlab, bitbucket, plain) are other tasks. Their tests may fail until they land, but the tests of the base class (K03) and tests/contract/git/host/test_interface.py's checks on the base must pass. Follow AGENT.md (docstrings, logging, typing: Awaitable and Callable from typing).

Interface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).

Module hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):
- INTERFACE_VERSION: ClassVar[str] = "2"
- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=["2"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.
- Synchronous and unchanged:
  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None
  - describe(self) -> GitHostDescription, with interface_version "2"
  - claims_remote(self, host: str) -> bool
  - ci_files(self, root: Path) -> List[Path]
  - ci_actor(self) -> Optional[str]
  - reserved_operations(self) -> List[str]
  - agent_operations(self) -> List[str]
  - long_lived_branches(self) -> List[str]
  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError
  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError
  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation
  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]
  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]
  - private _check_git, _in_utc, _comments_since and _host_name
- Coroutines (async def), with the parameters and return types of version 1:
  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]
  - delete_branch(self, name: str) -> Optional[Degradation]
  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]
  - release_assets(self, tag: str) -> Union[List[str], Degradation]
  - secret_exists(self, name: str) -> Union[bool, Degradation]
  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]
  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]
- Abstract coroutines:
  - check_access(self) -> Union[GitAccess, Degradation]
  - current_account(self) -> Union[GitAccount, Degradation]
  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]
  - list_branches(self) -> Union[List[GitBranch], Degradation]
  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]
  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]
  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]
  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]
  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]
  - enable_automerge(self, number: int) -> Optional[Degradation]
  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]
  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]
  - approvals(self, number: int) -> Union[List[Approval], Degradation]
  - milestones(self) -> Union[List[str], Degradation]
  - close_milestone(self, name: str) -> Optional[Degradation]
  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]
  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]
- Private coroutines:
  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]
  - abstract _delete_branch(self, name: str) -> Optional[Degradation]
  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]
  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]
  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]
  - _ci_account(self) -> Optional[GitAccount]
  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount
  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError
  - _check_lease(self, folder: Path, branch: str, lease: str) -> None
  - _push_leased(self, folder: Path, branch: str, lease: str) -> None
  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch
- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.

Errors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.

Registry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is "1" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says "needs interface version '1'" and "The engine speaks interface versions 2."

Module hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):
- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]
- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]

Module hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):
- __init__ is unchanged.
- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue
- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue
- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]
- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.
- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.

Module hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:
- __init__(self, root: Path, executable: str = "git", logger: Optional[Logger] = None) -> None
- coroutines, with the same errors as today:
  - remote(self) -> Optional[str]
  - has_ref(self, name: str) -> bool
  - commit_of(self, name: str) -> str
  - branches(self, remote: Optional[str] = None) -> List[GitBranch]
  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch
  - delete(self, branch: str, remote: str) -> None
  - is_ancestor(self, commit: str, of: str) -> bool
- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.
- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.

Per-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.

Tests call every coroutine through asyncio.run and never write an async test.

### <a id="k15"></a>K15: OwnRepositoryGuard awaiting its GitCommand, and its lifecycle callers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K08](#k08) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/approval/repository/repository.py`
- `src/hscaffold/module/lifecycle/approval/change/change.py`
- `src/hscaffold/module/lifecycle/upgrade/upgrade.py`
- `src/hscaffold/module/lifecycle/uninstall/uninstall.py`
- `src/hscaffold/module/lifecycle/own/own.py`
- `src/hscaffold/command/lifecycle/upgrade.py`
- `src/hscaffold/command/lifecycle/uninstall.py`
- `src/hscaffold/command/lifecycle/own.py`

**Done when:** `uv run pytest tests/module/lifecycle/approval tests/module/lifecycle/upgrade tests/module/lifecycle/uninstall tests/module/lifecycle/own tests/command/lifecycle -n 2` passes, `uv run mypy src/hscaffold/module/lifecycle src/hscaffold/command/lifecycle` passes and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Make OwnRepositoryGuard await its Git call as a GitCommand of core/git/, with no thread pool and no event loop of its own, and await the guard in its callers. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- In repository.py, _origin_url awaits command.execute(). Remove the ThreadPoolExecutor and the asyncio.run. is_own and check become async, and dogfooding_on stays synchronous.
- ChangeSetApproval.apply, Upgrade.upgrade, Uninstall.uninstall, and OwnFlow.add and remove become async and await guard.check. Only the methods on the path to the guard change, and the other helpers stay synchronous.
- The commands of command/lifecycle/ run them with asyncio.run, as the other commands do, and hold no logic.
- Output, messages and exit codes are unchanged (D47).

Interface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).

Base: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.

Callers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.

module/lifecycle:
- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.
- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.
- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = "git", logger: Optional[Logger] = None):
  - async def is_own(self, root: Path) -> bool
  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff
  - dogfooding_on(self, root: Path) -> bool stays synchronous
  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.
- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.
- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.
- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.
- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.
- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.

module/adoption:
- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].
- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.

module/board:
- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.
- hscaffold.module.board.claim.claim.TicketClaim:
  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode
  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode
  - async def release(self, ticket_id: str) -> ExitCode
  - release_idle(self) -> ExitCode stays synchronous
  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.
- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.
- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).

module/ticket:
- hscaffold.module.ticket.assignee.assignee.TicketAssignee:
  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]
  - async def require(self, ticket_id: str) -> None
  - same exceptions as today
  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous
- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.
- The planning flow of module/ticket/plan/planning.py awaits require.
- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.
- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].
- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.

Tests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.

### <a id="k10"></a>K10: The plain Git adapter and PlainRepository as coroutines

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K09](#k09), [K01](#k01), [K03](#k03) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/plain/plain.py`
- `src/hscaffold/extension/adapter/git/plain/repository/repository.py`

**Done when:** `uv run pytest tests/extension/adapter/git/plain tests/contract/git/host/plain tests/extension/adapter/git/account -n 2` passes, `uv run mypy src/hscaffold/extension/adapter/git/plain` passes and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Make the plain Git adapter and PlainRepository await each Git call as a GitCommand of core/git/, with no thread pool and no event loop of their own. Specs: REQ-T01-10 criterion 7 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and docs/technical/interfaces/git-host.md.

- In repository.py, remove _execute and the ThreadPoolExecutor. _run awaits command.execute(), and every public method that runs Git becomes async def.
- In plain.py, every operation and private helper that uses the repository becomes async def and awaits it, as the interface lists. The off and degradation answers keep their texts.
- PlainAccount stays synchronous: it runs no Git.
- Keep messages and errors identical (D47).

Interface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).

Module hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):
- INTERFACE_VERSION: ClassVar[str] = "2"
- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=["2"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.
- Synchronous and unchanged:
  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None
  - describe(self) -> GitHostDescription, with interface_version "2"
  - claims_remote(self, host: str) -> bool
  - ci_files(self, root: Path) -> List[Path]
  - ci_actor(self) -> Optional[str]
  - reserved_operations(self) -> List[str]
  - agent_operations(self) -> List[str]
  - long_lived_branches(self) -> List[str]
  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError
  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError
  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation
  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]
  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]
  - private _check_git, _in_utc, _comments_since and _host_name
- Coroutines (async def), with the parameters and return types of version 1:
  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]
  - delete_branch(self, name: str) -> Optional[Degradation]
  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]
  - release_assets(self, tag: str) -> Union[List[str], Degradation]
  - secret_exists(self, name: str) -> Union[bool, Degradation]
  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]
  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]
- Abstract coroutines:
  - check_access(self) -> Union[GitAccess, Degradation]
  - current_account(self) -> Union[GitAccount, Degradation]
  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]
  - list_branches(self) -> Union[List[GitBranch], Degradation]
  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]
  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]
  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]
  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]
  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]
  - enable_automerge(self, number: int) -> Optional[Degradation]
  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]
  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]
  - approvals(self, number: int) -> Union[List[Approval], Degradation]
  - milestones(self) -> Union[List[str], Degradation]
  - close_milestone(self, name: str) -> Optional[Degradation]
  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]
  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]
- Private coroutines:
  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]
  - abstract _delete_branch(self, name: str) -> Optional[Degradation]
  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]
  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]
  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]
  - _ci_account(self) -> Optional[GitAccount]
  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount
  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError
  - _check_lease(self, folder: Path, branch: str, lease: str) -> None
  - _push_leased(self, folder: Path, branch: str, lease: str) -> None
  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch
- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.

Errors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.

Registry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is "1" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says "needs interface version '1'" and "The engine speaks interface versions 2."

Module hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):
- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]
- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]

Module hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):
- __init__ is unchanged.
- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue
- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue
- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]
- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.
- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.

Module hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:
- __init__(self, root: Path, executable: str = "git", logger: Optional[Logger] = None) -> None
- coroutines, with the same errors as today:
  - remote(self) -> Optional[str]
  - has_ref(self, name: str) -> bool
  - commit_of(self, name: str) -> str
  - branches(self, remote: Optional[str] = None) -> List[GitBranch]
  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch
  - delete(self, branch: str, remote: str) -> None
  - is_ancestor(self, commit: str, of: str) -> bool
- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.
- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.

Per-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.

Tests call every coroutine through asyncio.run and never write an async test.

### <a id="k11"></a>K11: The GitHub adapter as coroutines

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K09](#k09), [K02](#k02), [K03](#k03), [K04](#k04) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/github/github.py`
- `src/hscaffold/extension/adapter/git/github/client/client.py`
- `src/hscaffold/extension/adapter/git/github/reader/reader.py`
- `src/hscaffold/extension/adapter/git/github/protection/protection.py`
- `src/hscaffold/extension/adapter/git/github/release/release.py`

**Done when:** `uv run pytest tests/extension/adapter/git/github tests/extension/adapter/git/lease/test_github.py tests/contract/git/host/github -n 2` passes, `uv run mypy src/hscaffold/extension/adapter/git/github` passes and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Make the GitHub adapter speak version 2. Every operation that calls GitHub or Git, and every client, reader, protection and release method that sends a request, becomes async def and awaits GitHostClient.request, upload and user. Specs: I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and the design pages docs/technical/adapters/github.md and docs/technical/interfaces/git-host.md.

- Parsing helpers, issue_form_files, pipeline_files and read_jobs stay synchronous.
- Internal calls between operations are awaited: ensure_label, label_pull_request, find_pull_request, check_status and get_pull_request.
- Keep every message, log line and error.
- No asyncio.run or to_thread.

Interface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).

Module hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):
- INTERFACE_VERSION: ClassVar[str] = "2"
- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=["2"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.
- Synchronous and unchanged:
  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None
  - describe(self) -> GitHostDescription, with interface_version "2"
  - claims_remote(self, host: str) -> bool
  - ci_files(self, root: Path) -> List[Path]
  - ci_actor(self) -> Optional[str]
  - reserved_operations(self) -> List[str]
  - agent_operations(self) -> List[str]
  - long_lived_branches(self) -> List[str]
  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError
  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError
  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation
  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]
  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]
  - private _check_git, _in_utc, _comments_since and _host_name
- Coroutines (async def), with the parameters and return types of version 1:
  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]
  - delete_branch(self, name: str) -> Optional[Degradation]
  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]
  - release_assets(self, tag: str) -> Union[List[str], Degradation]
  - secret_exists(self, name: str) -> Union[bool, Degradation]
  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]
  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]
- Abstract coroutines:
  - check_access(self) -> Union[GitAccess, Degradation]
  - current_account(self) -> Union[GitAccount, Degradation]
  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]
  - list_branches(self) -> Union[List[GitBranch], Degradation]
  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]
  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]
  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]
  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]
  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]
  - enable_automerge(self, number: int) -> Optional[Degradation]
  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]
  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]
  - approvals(self, number: int) -> Union[List[Approval], Degradation]
  - milestones(self) -> Union[List[str], Degradation]
  - close_milestone(self, name: str) -> Optional[Degradation]
  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]
  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]
- Private coroutines:
  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]
  - abstract _delete_branch(self, name: str) -> Optional[Degradation]
  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]
  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]
  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]
  - _ci_account(self) -> Optional[GitAccount]
  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount
  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError
  - _check_lease(self, folder: Path, branch: str, lease: str) -> None
  - _push_leased(self, folder: Path, branch: str, lease: str) -> None
  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch
- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.

Errors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.

Registry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is "1" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says "needs interface version '1'" and "The engine speaks interface versions 2."

Module hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):
- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]
- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]

Module hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):
- __init__ is unchanged.
- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue
- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue
- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]
- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.
- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.

Module hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:
- __init__(self, root: Path, executable: str = "git", logger: Optional[Logger] = None) -> None
- coroutines, with the same errors as today:
  - remote(self) -> Optional[str]
  - has_ref(self, name: str) -> bool
  - commit_of(self, name: str) -> str
  - branches(self, remote: Optional[str] = None) -> List[GitBranch]
  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch
  - delete(self, branch: str, remote: str) -> None
  - is_ancestor(self, commit: str, of: str) -> bool
- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.
- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.

Per-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.

Tests call every coroutine through asyncio.run and never write an async test.

### <a id="k12"></a>K12: The GitLab adapter as coroutines

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K09](#k09), [K02](#k02), [K03](#k03), [K05](#k05) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/gitlab/gitlab.py`
- `src/hscaffold/extension/adapter/git/gitlab/client/client.py`
- `src/hscaffold/extension/adapter/git/gitlab/reader/reader.py`
- `src/hscaffold/extension/adapter/git/gitlab/protection/protection.py`
- `src/hscaffold/extension/adapter/git/gitlab/release/release.py`

**Done when:** `uv run pytest tests/extension/adapter/git/gitlab tests/extension/adapter/git/lease/test_gitlab.py tests/contract/git/host/gitlab -n 2` passes, `uv run mypy src/hscaffold/extension/adapter/git/gitlab` passes and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Make the GitLab adapter speak version 2. Every operation that calls GitLab or Git, and every client, reader, protection and release method that sends a request, becomes async def and awaits GitHostClient. In gitlab.py, the push through Git awaits self.git.call(...) directly in place of the two asyncio.run calls. Specs: I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and the design pages docs/technical/adapters/gitlab.md and docs/technical/interfaces/git-host.md.

- issue_form_files, pipeline_files and read_jobs stay synchronous.
- The race re-read in open_pull_request awaits find_pull_request.
- Keep every message and error.

Interface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).

Module hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):
- INTERFACE_VERSION: ClassVar[str] = "2"
- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=["2"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.
- Synchronous and unchanged:
  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None
  - describe(self) -> GitHostDescription, with interface_version "2"
  - claims_remote(self, host: str) -> bool
  - ci_files(self, root: Path) -> List[Path]
  - ci_actor(self) -> Optional[str]
  - reserved_operations(self) -> List[str]
  - agent_operations(self) -> List[str]
  - long_lived_branches(self) -> List[str]
  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError
  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError
  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation
  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]
  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]
  - private _check_git, _in_utc, _comments_since and _host_name
- Coroutines (async def), with the parameters and return types of version 1:
  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]
  - delete_branch(self, name: str) -> Optional[Degradation]
  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]
  - release_assets(self, tag: str) -> Union[List[str], Degradation]
  - secret_exists(self, name: str) -> Union[bool, Degradation]
  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]
  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]
- Abstract coroutines:
  - check_access(self) -> Union[GitAccess, Degradation]
  - current_account(self) -> Union[GitAccount, Degradation]
  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]
  - list_branches(self) -> Union[List[GitBranch], Degradation]
  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]
  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]
  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]
  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]
  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]
  - enable_automerge(self, number: int) -> Optional[Degradation]
  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]
  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]
  - approvals(self, number: int) -> Union[List[Approval], Degradation]
  - milestones(self) -> Union[List[str], Degradation]
  - close_milestone(self, name: str) -> Optional[Degradation]
  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]
  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]
- Private coroutines:
  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]
  - abstract _delete_branch(self, name: str) -> Optional[Degradation]
  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]
  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]
  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]
  - _ci_account(self) -> Optional[GitAccount]
  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount
  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError
  - _check_lease(self, folder: Path, branch: str, lease: str) -> None
  - _push_leased(self, folder: Path, branch: str, lease: str) -> None
  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch
- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.

Errors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.

Registry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is "1" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says "needs interface version '1'" and "The engine speaks interface versions 2."

Module hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):
- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]
- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]

Module hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):
- __init__ is unchanged.
- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue
- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue
- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]
- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.
- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.

Module hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:
- __init__(self, root: Path, executable: str = "git", logger: Optional[Logger] = None) -> None
- coroutines, with the same errors as today:
  - remote(self) -> Optional[str]
  - has_ref(self, name: str) -> bool
  - commit_of(self, name: str) -> str
  - branches(self, remote: Optional[str] = None) -> List[GitBranch]
  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch
  - delete(self, branch: str, remote: str) -> None
  - is_ancestor(self, commit: str, of: str) -> bool
- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.
- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.

Per-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.

Tests call every coroutine through asyncio.run and never write an async test.

### <a id="k13"></a>K13: The Bitbucket adapter as coroutines

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K09](#k09), [K02](#k02), [K05](#k05) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py`
- `src/hscaffold/extension/adapter/git/bitbucket/client/client.py`
- `src/hscaffold/extension/adapter/git/bitbucket/reader/reader.py`
- `src/hscaffold/extension/adapter/git/bitbucket/protection/protection.py`
- `src/hscaffold/extension/adapter/git/bitbucket/release/release.py`

**Done when:** `uv run pytest tests/extension/adapter/git/bitbucket tests/contract/git/host/bitbucket -n 2` passes, `uv run mypy src/hscaffold/extension/adapter/git/bitbucket` passes and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Make the Bitbucket adapter speak version 2. Every operation that calls Bitbucket or Git becomes async def. So does every client, reader (merge_pull_request, open_pull_request...), protection and release (downloads, secret_exists) method that sends a request, and each awaits GitHostClient. Specs: I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and docs/technical/interfaces/git-host.md.

- The degradations (_degraded, issue_form_files), pipeline_files and read_jobs stay synchronous.
- Keep every message and error.

Interface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).

Module hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):
- INTERFACE_VERSION: ClassVar[str] = "2"
- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=["2"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.
- Synchronous and unchanged:
  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None
  - describe(self) -> GitHostDescription, with interface_version "2"
  - claims_remote(self, host: str) -> bool
  - ci_files(self, root: Path) -> List[Path]
  - ci_actor(self) -> Optional[str]
  - reserved_operations(self) -> List[str]
  - agent_operations(self) -> List[str]
  - long_lived_branches(self) -> List[str]
  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError
  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError
  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation
  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]
  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]
  - private _check_git, _in_utc, _comments_since and _host_name
- Coroutines (async def), with the parameters and return types of version 1:
  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]
  - delete_branch(self, name: str) -> Optional[Degradation]
  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]
  - release_assets(self, tag: str) -> Union[List[str], Degradation]
  - secret_exists(self, name: str) -> Union[bool, Degradation]
  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]
  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]
- Abstract coroutines:
  - check_access(self) -> Union[GitAccess, Degradation]
  - current_account(self) -> Union[GitAccount, Degradation]
  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]
  - list_branches(self) -> Union[List[GitBranch], Degradation]
  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]
  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]
  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]
  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]
  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]
  - enable_automerge(self, number: int) -> Optional[Degradation]
  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]
  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]
  - approvals(self, number: int) -> Union[List[Approval], Degradation]
  - milestones(self) -> Union[List[str], Degradation]
  - close_milestone(self, name: str) -> Optional[Degradation]
  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]
  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]
- Private coroutines:
  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]
  - abstract _delete_branch(self, name: str) -> Optional[Degradation]
  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]
  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]
  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]
  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]
  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]
  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]
  - _ci_account(self) -> Optional[GitAccount]
  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount
  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError
  - _check_lease(self, folder: Path, branch: str, lease: str) -> None
  - _push_leased(self, folder: Path, branch: str, lease: str) -> None
  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch
- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.

Errors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.

Registry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is "1" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says "needs interface version '1'" and "The engine speaks interface versions 2."

Module hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):
- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]
- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]

Module hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):
- __init__ is unchanged.
- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue
- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue
- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]
- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.
- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.

Module hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:
- __init__(self, root: Path, executable: str = "git", logger: Optional[Logger] = None) -> None
- coroutines, with the same errors as today:
  - remote(self) -> Optional[str]
  - has_ref(self, name: str) -> bool
  - commit_of(self, name: str) -> str
  - branches(self, remote: Optional[str] = None) -> List[GitBranch]
  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch
  - delete(self, branch: str, remote: str) -> None
  - is_ancestor(self, commit: str, of: str) -> bool
- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.
- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.

Per-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.

Tests call every coroutine through asyncio.run and never write an async test.

### <a id="k14"></a>K14: Identity, whoami and the doctor's Git host and team checks awaiting the adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K09](#k09), [K08](#k08) | [K17](#k17), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/identity/identity.py`
- `src/hscaffold/module/lifecycle/whoami/whoami.py`
- `src/hscaffold/command/whoami.py`
- `src/hscaffold/module/lifecycle/doctor/team/team.py`
- `src/hscaffold/module/lifecycle/doctor/doctor.py`
- `src/hscaffold/module/lifecycle/doctor/section/section.py`

**Done when:** `uv run pytest tests/module/lifecycle/identity tests/module/lifecycle/whoami tests/module/lifecycle/doctor tests/command -n 2` passes, `uv run mypy src/hscaffold/module/lifecycle src/hscaffold/command/whoami.py` passes and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Make the lifecycle callers of the account operations await the adapter. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- Identity.resolve awaits current_account.
- Whoami.whoami and its _state and _show_resolved helpers become async. WhoamiCommand runs whoami with asyncio.run, as the other commands do, and holds no logic.
- TeamCheck.checks and its helpers that call find_account or Identity.resolve become async.
- In doctor.py, _git_host_checks awaits adapter.check_access, _team_checks awaits TeamCheck.checks, and diagnose() awaits both in place of the two asyncio.to_thread calls.
- Output, messages and exit codes stay as today (D47).

doctor.py is in a commit of T9.41 that is not merged yet. Build on that version, and change only the Git host and team check lines.

Interface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).

Base: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.

Callers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.

module/lifecycle:
- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.
- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.
- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = "git", logger: Optional[Logger] = None):
  - async def is_own(self, root: Path) -> bool
  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff
  - dogfooding_on(self, root: Path) -> bool stays synchronous
  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.
- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.
- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.
- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.
- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.
- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.

module/adoption:
- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].
- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.

module/board:
- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.
- hscaffold.module.board.claim.claim.TicketClaim:
  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode
  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode
  - async def release(self, ticket_id: str) -> ExitCode
  - release_idle(self) -> ExitCode stays synchronous
  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.
- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.
- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).

module/ticket:
- hscaffold.module.ticket.assignee.assignee.TicketAssignee:
  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]
  - async def require(self, ticket_id: str) -> None
  - same exceptions as today
  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous
- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.
- The planning flow of module/ticket/plan/planning.py awaits require.
- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.
- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].
- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.

Tests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.

### <a id="k16"></a>K16: Adoption: the protection rules read awaiting the adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K09](#k09), [K08](#k08) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/pipeline/protection/protection.py`
- `src/hscaffold/module/adoption/pipeline/step/step.py`

**Done when:** `uv run pytest tests/module/adoption/pipeline tests/module/adoption/install -n 2` passes, `uv run mypy src/hscaffold/module/adoption/pipeline` passes and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Make the adoption pipeline step await the branch protection read. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- ProtectionRuleReader.read becomes async and awaits self.reader.read_protection(self.adapter, branch).
- PipelineStep.perform awaits it, in place of asyncio.to_thread(protection.read, self.BRANCHES). Leave PipelineStep's other asyncio.to_thread calls, if any serve files.
- Messages and the report stay as today.

Interface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).

Base: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.

Callers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.

module/lifecycle:
- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.
- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.
- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = "git", logger: Optional[Logger] = None):
  - async def is_own(self, root: Path) -> bool
  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff
  - dogfooding_on(self, root: Path) -> bool stays synchronous
  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.
- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.
- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.
- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.
- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.
- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.

module/adoption:
- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].
- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.

module/board:
- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.
- hscaffold.module.board.claim.claim.TicketClaim:
  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode
  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode
  - async def release(self, ticket_id: str) -> ExitCode
  - release_idle(self) -> ExitCode stays synchronous
  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.
- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.
- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).

module/ticket:
- hscaffold.module.ticket.assignee.assignee.TicketAssignee:
  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]
  - async def require(self, ticket_id: str) -> None
  - same exceptions as today
  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous
- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.
- The planning flow of module/ticket/plan/planning.py awaits require.
- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.
- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].
- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.

Tests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.

### <a id="k17"></a>K17: Board callers awaiting the Git host: publication, branches, release, view link, issue filing and claims

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K09](#k09), [K14](#k14), [K06](#k06) | [K18](#k18), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/publication/publication.py`
- `src/hscaffold/module/board/branch/survey/survey.py`
- `src/hscaffold/module/board/branch/prune/prune.py`
- `src/hscaffold/module/board/release/job/job.py`
- `src/hscaffold/module/board/release/release.py`
- `src/hscaffold/module/board/view/link/link.py`
- `src/hscaffold/module/board/issue/filing/filing.py`
- `src/hscaffold/module/board/claim/person/person.py`
- `src/hscaffold/module/board/claim/claim.py`
- `src/hscaffold/command/claim.py`

**Done when:** `uv run pytest tests/module/board tests/command/claim -n 2` passes, `uv run mypy src/hscaffold/module/board src/hscaffold/command/claim.py` passes and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Make every board caller of a Git host operation await it, with no asyncio.to_thread left for it. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and docs/technical/interfaces/git-host.md.

- publication.py: push_branch, find_pull_request, open_pull_request, ensure_label, label_pull_request and enable_automerge are awaited.
- survey.py and prune.py: list_branches and delete_branch are awaited.
- job.py: create_release and release_assets are awaited.
- release.py: check_access, secret_exists, start_workflow and follow_run are awaited. pipeline_files stays synchronous, and the asyncio.to_thread of documents.write stays, because it serves files.
- link.py: find_pull_request and check_status are awaited.
- filing.py: CustomerIssueFiling.file becomes async and awaits ensure_label and create_issue. Its project-tool calls stay synchronous (T9.26).
- person.py: Claimant.verified becomes async and awaits Identity.resolve, which is async after K14.
- claim.py: TicketClaim.take, hand_over and release become async and await claimant.verified. command/claim.py runs them with asyncio.run and holds no logic.

Leave module/board/view/view.py and sync/sync.py as they are: their to_thread calls serve the project tool. Keep messages and exit codes (D47).

Interface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).

Base: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.

Callers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.

module/lifecycle:
- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.
- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.
- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = "git", logger: Optional[Logger] = None):
  - async def is_own(self, root: Path) -> bool
  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff
  - dogfooding_on(self, root: Path) -> bool stays synchronous
  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.
- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.
- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.
- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.
- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.
- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.

module/adoption:
- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].
- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.

module/board:
- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.
- hscaffold.module.board.claim.claim.TicketClaim:
  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode
  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode
  - async def release(self, ticket_id: str) -> ExitCode
  - release_idle(self) -> ExitCode stays synchronous
  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.
- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.
- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).

module/ticket:
- hscaffold.module.ticket.assignee.assignee.TicketAssignee:
  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]
  - async def require(self, ticket_id: str) -> None
  - same exceptions as today
  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous
- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.
- The planning flow of module/ticket/plan/planning.py awaits require.
- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.
- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].
- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.

Tests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.

### <a id="k19"></a>K19: Git host interface page, adapter pages and the adapter READMEs for version 2

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `docs/technical/interfaces/git-host.md`
- `docs/technical/adapters/github.md`
- `docs/technical/adapters/gitlab.md`
- `src/hscaffold/extension/adapter/git/README.md`
- `src/hscaffold/extension/adapter/git/github/README.md`
- `src/hscaffold/extension/adapter/git/gitlab/README.md`
- `src/hscaffold/extension/adapter/git/bitbucket/README.md`
- `src/hscaffold/extension/adapter/git/plain/README.md`
- `src/hscaffold/extension/adapter/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git`, the same for src/hscaffold/extension/adapter/git/github, src/hscaffold/extension/adapter/git/gitlab, src/hscaffold/extension/adapter/git/bitbucket, src/hscaffold/extension/adapter/git/plain and src/hscaffold/extension/adapter each print nothing, and `uv run pytest tests/layout/documentation tests/contract/guide tests/contract/git/host/gitlab/test_documentation.py -n 2` passes.

**Brief:**

Document version 2 of the Git host interface. Specs: I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), REQ-T01-10 criteria 7 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) and D65 (docs/specs/06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md). Rules: TKT-29 (docs/harness/rules/tkt-29.md).

- In docs/technical/interfaces/git-host.md:
  - Rewrite the Signatures block from the new host.py, with async def on each coroutine. tests/layout/documentation compares it.
  - Say that the operations which call the host or Git are coroutines, that the engine supports only interface version 2, and that a version-1 adapter is refused at load.
  - Show the registration entry and how a third-party adapter writes its operations as async def.
- Update docs/technical/adapters/github.md and gitlab.md where they show a call, so it reads as awaited.
- Update the READMEs of extension/adapter/git and its github, gitlab, bitbucket and plain folders: how a call flows (await, GitHostClient, GitCommand), the Mermaid diagram and the prose. Update extension/adapter/README.md for the HTTP client of the Git hosts, now awaited.
- Follow the readme skill (.claude/skills/readme/). Draw no .graphify graph.
- The specifications in docs/specs/ are read-only.

### <a id="k18"></a>K18: Ticket callers awaiting the Git host: finish, approver, start team and the assignee

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K09](#k09), [K17](#k17), [K07](#k07) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/finish/publish/publish.py`
- `src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py`
- `src/hscaffold/module/ticket/approval/approver/approver.py`
- `src/hscaffold/module/ticket/start/rule/team/team.py`
- `src/hscaffold/module/ticket/assignee/assignee.py`
- `src/hscaffold/module/ticket/group/planning/planning.py`
- `src/hscaffold/module/ticket/group/run/run.py`
- `src/hscaffold/module/ticket/plan/planning.py`

**Done when:** `uv run pytest tests/module/ticket tests/e2e/parity/start -n 2` passes, `uv run mypy src/hscaffold/module/ticket` passes and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Make every ticket flow that calls a Git host operation await it. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- publish.py: push_branch, find_pull_request and open_pull_request are awaited, and _decorate awaits an awaitable call. The partials become lambdas or bound coroutine functions.
- checkout.py: find_pull_request is awaited.
- approver.py: current_account is awaited.
- team.py: StartTeam._pull_requests awaits list_pull_requests. publish and forced stay synchronous, because they serve the project tool.
- assignee.py: ensure and require become async and await Claimant.verified, which is async after K17. The project-tool calls stay synchronous (T9.26).
- group/planning/planning.py: own = await self.assignee.ensure(todo).
- group/run/run.py: _claim becomes async and initialize awaits it directly, in place of the two asyncio.to_thread calls.
- plan/planning.py: await self.assignee.require(identifier) in place of asyncio.to_thread.

Leave the asyncio.to_thread calls that serve locks, files or rules (finish.py, fixup.py, rule.force). plan/planning.py is held by T9.30: change only the assignee line. Keep messages and exit codes (D47).

Interface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).

Base: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.

Callers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.

module/lifecycle:
- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.
- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.
- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = "git", logger: Optional[Logger] = None):
  - async def is_own(self, root: Path) -> bool
  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff
  - dogfooding_on(self, root: Path) -> bool stays synchronous
  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.
- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.
- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.
- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.
- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.
- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.

module/adoption:
- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].
- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.

module/board:
- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.
- hscaffold.module.board.claim.claim.TicketClaim:
  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode
  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode
  - async def release(self, ticket_id: str) -> ExitCode
  - release_idle(self) -> ExitCode stays synchronous
  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.
- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.
- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).

module/ticket:
- hscaffold.module.ticket.assignee.assignee.TicketAssignee:
  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]
  - async def require(self, ticket_id: str) -> None
  - same exceptions as today
  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous
- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.
- The planning flow of module/ticket/plan/planning.py awaits require.
- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.
- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].
- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.

Tests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.

### <a id="k20"></a>K20: Module and command READMEs for the awaited Git host calls

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/README.md`
- `src/hscaffold/module/lifecycle/README.md`
- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/module/adoption/README.md`
- `src/hscaffold/command/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board`, the same for src/hscaffold/module/lifecycle, src/hscaffold/module/ticket, src/hscaffold/module/adoption and src/hscaffold/command each print nothing.

**Brief:**

Update the READMEs of the folders whose code now awaits the Git host. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) and D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). Rules: TKT-29 (docs/harness/rules/tkt-29.md).

- module/board: publication, branches, release, view link, issue filing and claims await the host.
- module/lifecycle: Identity, whoami, the doctor's Git host and team checks, and OwnRepositoryGuard, which awaits its GitCommand with no thread pool, together with upgrade, uninstall and own.
- module/ticket: finish, approver, the start team read and TicketAssignee.
- module/adoption: the protection rules read.
- command: whoami, claim, upgrade, uninstall and own run their flows with asyncio.run.
- Change only the prose, tables and Mermaid parts these changes touch, and keep the readme skill's shape. Draw no .graphify graph.
- module/lifecycle/README.md and module/ticket/README.md are also held by T9.41 and T9.30: build on their versions and change only the paragraphs about the Git host calls.

### <a id="k22"></a>K22: Setup tests: the init fixture's registry speaks Git host interface version 2

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/module/setup/init/init/conftest.py`

**Done when:** `uv run pytest tests/module/setup/init/init --collect-only -q` exits 0 and `uv run ruff check tests/module/setup/init` passes.

**Brief:**

Make the init fixture build its registry with the Git host contract of interface version 2. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) and D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).

- In tests/module/setup/init/init/conftest.py, the InitFlow fixture passes registry=Registry(), which gives the Git host kind interface versions ["1"] and so refuses the version-2 adapters. Pass registry=Registry([GitHostAdapter.CONTRACT]), importing GitHostAdapter from hscaffold.extension.adapter.git.host.
- Change no test and no other fixture.

Interface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).

Base: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.

Callers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.

module/lifecycle:
- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.
- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.
- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = "git", logger: Optional[Logger] = None):
  - async def is_own(self, root: Path) -> bool
  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff
  - dogfooding_on(self, root: Path) -> bool stays synchronous
  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.
- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.
- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.
- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.
- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.
- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.

module/adoption:
- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].
- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.

module/board:
- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.
- hscaffold.module.board.claim.claim.TicketClaim:
  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode
  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode
  - async def release(self, ticket_id: str) -> ExitCode
  - release_idle(self) -> ExitCode stays synchronous
  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.
- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.
- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).

module/ticket:
- hscaffold.module.ticket.assignee.assignee.TicketAssignee:
  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]
  - async def require(self, ticket_id: str) -> None
  - same exceptions as today
  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous
- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.
- The planning flow of module/ticket/plan/planning.py awaits require.
- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.
- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].
- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.

Tests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.

### <a id="k21"></a>K21: Setup: the default registry speaks Git host interface version 2

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K09](#k09), [K22](#k22) | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/init/init.py`
- `src/hscaffold/module/setup/init/replay/replay.py`

**Done when:** `uv run pytest tests/module/setup/init tests/e2e/init -n 2` passes, `uv run mypy src/hscaffold/module/setup/init` passes and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Make the setup flows build their default registry with the Git host contract of interface version 2, as module/adoption/scan/scan.py and module/adoption/flow/flow.py already do. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) and D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).

- InitFlow (module/setup/init/init.py) and SetupReplay (module/setup/init/replay/replay.py): when no registry is given, build Registry([GitHostAdapter.CONTRACT]) in place of Registry(), importing GitHostAdapter from hscaffold.extension.adapter.git.host. Today Registry() gives the Git host kind the default RegistryContract, whose interface_versions are ["1"], so the version-2 adapters are refused and init and its replay fail.
- Update the two docstrings that say the default is ``Registry()``.
- Change nothing in src/hscaffold/extension/registry/registry.py: the other kinds keep their default contract.
- Messages and the report stay as today.

Interface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).

Base: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.

Callers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.

module/lifecycle:
- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.
- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.
- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = "git", logger: Optional[Logger] = None):
  - async def is_own(self, root: Path) -> bool
  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff
  - dogfooding_on(self, root: Path) -> bool stays synchronous
  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.
- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.
- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.
- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.
- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.
- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.

module/adoption:
- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].
- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.

module/board:
- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.
- hscaffold.module.board.claim.claim.TicketClaim:
  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode
  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode
  - async def release(self, ticket_id: str) -> ExitCode
  - release_idle(self) -> ExitCode stays synchronous
  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.
- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.
- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).

module/ticket:
- hscaffold.module.ticket.assignee.assignee.TicketAssignee:
  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]
  - async def require(self, ticket_id: str) -> None
  - same exceptions as today
  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous
- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.
- The planning flow of module/ticket/plan/planning.py awaits require.
- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.
- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].
- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.

Tests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.

### <a id="k23"></a>K23: Setup README: the default registry of init and its replay

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K21](#k21) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check` prints nothing for src/hscaffold/module/setup/README.md.

**Brief:**

Update the setup module's README for K21's change. Specs: REQ-T01-10 criterion 7 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) and TKT-29 (docs/harness/rules/tkt-29.md).

- Where the README describes InitFlow or the replay of a setup, add one sentence: with no registry given, init and its replay build one with the Git host contract of interface version 2 (GitHostAdapter.CONTRACT), so the shipped Git host adapters load.
- Change no Mermaid diagram, no tree and no other section, and draw no graph.

Interface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).

Base: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.

Callers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.

module/lifecycle:
- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.
- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.
- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.
- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = "git", logger: Optional[Logger] = None):
  - async def is_own(self, root: Path) -> bool
  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff
  - dogfooding_on(self, root: Path) -> bool stays synchronous
  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.
- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.
- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.
- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.
- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.
- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.

module/adoption:
- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].
- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.

module/board:
- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.
- hscaffold.module.board.claim.claim.TicketClaim:
  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode
  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode
  - async def release(self, ticket_id: str) -> ExitCode
  - release_idle(self) -> ExitCode stays synchronous
  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.
- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.
- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).

module/ticket:
- hscaffold.module.ticket.assignee.assignee.TicketAssignee:
  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]
  - async def require(self, ticket_id: str) -> None
  - same exceptions as today
  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous
- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.
- The planning flow of module/ticket/plan/planning.py awaits require.
- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.
- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].
- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.

Tests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Contract suite v2: core contract, fakes, plain Git and the interface test",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/git/host/contract.py",
      "tests/contract/git/host/conftest.py",
      "tests/contract/git/host/fake/host.py",
      "tests/contract/git/host/fake/limited_git_host.py",
      "tests/contract/git/host/fake/incomplete_git_host.py",
      "tests/contract/git/host/test_contract.py",
      "tests/contract/git/host/test_failures.py",
      "tests/contract/git/host/test_registration.py",
      "tests/contract/git/host/test_interface.py",
      "tests/contract/git/host/plain/conftest.py",
      "tests/contract/git/host/plain/test_contract.py",
      "tests/contract/git/host/plain/test_push.py",
      "tests/contract/git/host/plain/test_branches.py",
      "tests/contract/git/host/plain/test_offline.py",
      "tests/contract/git/host/plain/test_done.py",
      "tests/contract/git/host/plain/lease/test_lease.py",
      "tests/contract/git/host/plain/comment/test_comment.py",
      "tests/contract/mcp/server/fake/host.py"
    ],
    "brief": "Rewrite the core of the Git host contract suite for version 2 of the interface, before the code changes. Specs: REQ-T01-10 criteria 7, 8 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and the design page docs/technical/interfaces/git-host.md.\n\n1. In contract.py, the fakes (FakeGitHost, the limited and incomplete hosts, conftest.py), test_contract.py, test_failures.py, test_registration.py and the plain/ contract tests, call each coroutine operation through asyncio.run. There are no async tests: the async-test convention forbids them. The fakes declare every coroutine operation as async def. Keep the class names, fixtures and helpers contract.py exposes, because the per-host suites (tests/contract/git/host/github|gitlab|bitbucket) reuse them unchanged. The assertions stay the same: an unsupported operation returns a Degradation, a reserved one raises SEGitHostReservedError for an agent, and no token appears in an answer, a log line or an error.\n2. Update tests/contract/mcp/server/fake/host.py (RecordingGitHost, a FakeGitHost) to async def overrides that await super().\n3. Add tests/contract/git/host/test_interface.py with one class, TestGitHostInterface, holding sentence-named tests:\n   - every registered adapter (github, gitlab, bitbucket, plain) declares INTERFACE_VERSION \"2\", and describe() says so;\n   - each name of GitHostAdapter.OPERATIONS but describe is a coroutine function on every adapter (inspect.iscoroutinefunction), while describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files are not;\n   - a Git host class that declares INTERFACE_VERSION \"1\" is refused by the registry with SERegistryContractError, naming version 2. Register it the way test_registration.py does;\n   - no file under src/hscaffold/extension/adapter/git/, nor src/hscaffold/extension/adapter/http/git.py, nor src/hscaffold/module/lifecycle/approval/repository/repository.py, holds asyncio.run, to_thread, ThreadPoolExecutor or threading. This is a source scan;\n   - no file under src/hscaffold/module/ calls asyncio.to_thread with an attribute named after an operation of GitHostAdapter.OPERATIONS as its first argument. This is a regex scan.\n\nFollow AGENT.md, Tests. tests/contract/git/host holds 4 Python files, so test_interface.py is the 5th and last. If you need a file not listed here, report it in blocked_by.\n\nInterface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "done_when": "The tests load and are collected: `uv run pytest tests/contract/git/host tests/contract/mcp --collect-only -q` exits 0. Against today's code, test_interface.py fails on the version and coroutine checks. `uv run ruff check tests/contract/git tests/contract/mcp` passes.",
    "interface": "Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Contract suite v2: the GitHub, GitLab and Bitbucket suites",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/git/host/github/conftest.py",
      "tests/contract/git/host/github/test_contract.py",
      "tests/contract/git/host/github/test_comment.py",
      "tests/contract/git/host/github/test_secret.py",
      "tests/contract/git/host/github/test_doctor.py",
      "tests/contract/git/host/gitlab/conftest.py",
      "tests/contract/git/host/gitlab/test_contract.py",
      "tests/contract/git/host/gitlab/test_comment.py",
      "tests/contract/git/host/gitlab/test_secrecy.py",
      "tests/contract/git/host/bitbucket/conftest.py",
      "tests/contract/git/host/bitbucket/test_contract.py",
      "tests/contract/git/host/bitbucket/test_registration.py",
      "tests/contract/git/host/bitbucket/access/test_access.py",
      "tests/contract/git/host/bitbucket/branch/test_branch.py",
      "tests/contract/git/host/bitbucket/comment/test_comment.py",
      "tests/contract/git/host/bitbucket/degradation/test_degradation.py",
      "tests/contract/git/host/bitbucket/failure/test_failure.py",
      "tests/contract/git/host/bitbucket/pull/test_pull.py",
      "tests/contract/git/host/bitbucket/restriction/test_restriction.py",
      "tests/contract/git/host/bitbucket/status/test_status.py",
      "tests/contract/git/host/bitbucket/fake/adapter/adapter.py"
    ],
    "brief": "Rewrite the contract suites of the GitHub, GitLab and Bitbucket adapters for version 2 of the Git host interface. Specs: I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and the design pages docs/technical/interfaces/git-host.md, docs/technical/adapters/github.md and docs/technical/adapters/gitlab.md.\n\n- Every call of an operation that is now a coroutine runs through asyncio.run. No async tests.\n- The stand-in servers (replay, recorded and fake handlers and servers) stay as they are.\n- The fake Bitbucket adapter (bitbucket/fake/adapter/adapter.py) declares its coroutine operations async def.\n- Keep every assertion: degradations, SEGitHostReservedError for an agent on a reserved operation, and no token in an answer, a log line or an error (caplog and the error texts).\n- Reuse tests/contract/git/host/contract.py as it is. Its class names and fixtures do not change, and K01 converts its calls.\n\nIf you need a file not listed here, report it in blocked_by.\n\nInterface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "done_when": "`uv run pytest tests/contract/git/host/github tests/contract/git/host/gitlab tests/contract/git/host/bitbucket --collect-only -q` exits 0 and `uv run ruff check tests/contract/git/host` passes.",
    "interface": "Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Unit tests v2: the base class, the protection reader, the HTTP client and plain Git",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/conftest.py",
      "tests/extension/adapter/git/helpers.py",
      "tests/extension/adapter/git/test_host.py",
      "tests/extension/adapter/git/test_push.py",
      "tests/extension/adapter/git/lease/test_default.py",
      "tests/extension/adapter/git/lease/test_github.py",
      "tests/extension/adapter/git/lease/test_gitlab.py",
      "tests/extension/adapter/git/account/conftest.py",
      "tests/extension/adapter/git/account/ci_host.py",
      "tests/extension/adapter/git/account/test_actor.py",
      "tests/extension/adapter/git/account/test_host.py",
      "tests/extension/adapter/git/account/test_plain.py",
      "tests/extension/adapter/git/protection/stand_in_adapter.py",
      "tests/extension/adapter/git/protection/stand_in_reader.py",
      "tests/extension/adapter/git/protection/test_protection.py",
      "tests/extension/adapter/git/host/asset/stand_in.py",
      "tests/extension/adapter/git/host/asset/test_asset.py",
      "tests/extension/adapter/git/plain/test_plain.py",
      "tests/extension/adapter/git/plain/test_release.py",
      "tests/extension/adapter/git/plain/repository/conftest.py",
      "tests/extension/adapter/git/plain/repository/test_repository.py",
      "tests/extension/adapter/http/git/upload/client.py",
      "tests/extension/adapter/http/git/upload/test_upload.py"
    ],
    "brief": "Rewrite the unit tests of the Git host base class, ProtectionReader, GitHostClient, the plain adapter and PlainRepository for version 2. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and docs/technical/interfaces/git-host.md (Leases, Releases, Degradations).\n\n- Call each coroutine through asyncio.run, and make every stand-in host, reader and client subclass declare its coroutine methods async def.\n- Keep every assertion on messages, logs and errors. The lease refusals keep their exact texts, and the upload refusals still come before the token leaves.\n- Add one sentence-named test in test_repository.py: PlainRepository.push and branches run inside an already running event loop (call them from one coroutine through asyncio.run). This proves there is no event loop of its own (criterion 7).\n- Add one test in test_upload.py: GitHostClient.request and upload are coroutine functions.\n\nThe folders of tests/extension/adapter/git are at or near the five-file limit, so add no new file. If you need a file not listed here, report it in blocked_by.\n\nInterface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "done_when": "`uv run pytest tests/extension/adapter/git/test_host.py tests/extension/adapter/git/lease tests/extension/adapter/git/account tests/extension/adapter/git/protection tests/extension/adapter/git/host tests/extension/adapter/git/plain tests/extension/adapter/http/git --collect-only -q` exits 0 and `uv run ruff check tests/extension/adapter` passes.",
    "interface": "Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Unit tests v2: the GitHub adapter",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/github/test_registration.py",
      "tests/extension/adapter/git/github/test_answer.py",
      "tests/extension/adapter/git/github/client/conftest.py",
      "tests/extension/adapter/git/github/client/test_page.py",
      "tests/extension/adapter/git/github/client/test_graphql.py",
      "tests/extension/adapter/git/github/client/test_site.py",
      "tests/extension/adapter/git/github/client/test_token.py",
      "tests/extension/adapter/git/github/client/test_failure.py",
      "tests/extension/adapter/git/github/github/pull/conftest.py",
      "tests/extension/adapter/git/github/github/pull/test_label.py",
      "tests/extension/adapter/git/github/github/pull/test_check.py",
      "tests/extension/adapter/git/github/github/pull/test_automerge.py",
      "tests/extension/adapter/git/github/github/pull/test_open.py",
      "tests/extension/adapter/git/github/github/pull/test_review.py",
      "tests/extension/adapter/git/github/github/repository/conftest.py",
      "tests/extension/adapter/git/github/github/repository/test_reserved.py",
      "tests/extension/adapter/git/github/github/repository/test_branch.py",
      "tests/extension/adapter/git/github/github/repository/test_access.py",
      "tests/extension/adapter/git/github/github/repository/test_protection.py",
      "tests/extension/adapter/git/github/github/repository/test_tracking.py",
      "tests/extension/adapter/git/github/protection/test_protection.py",
      "tests/extension/adapter/git/github/release/test_release.py",
      "tests/extension/adapter/git/github/release/stand_in_api.py"
    ],
    "brief": "Rewrite the unit tests of the GitHub adapter (github.py, client/, reader/, protection/, release/) for version 2. Specs: I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and the design pages docs/technical/adapters/github.md and docs/technical/interfaces/git-host.md.\n\n- Every adapter operation and every client, reader, protection or release method that sends a request is called through asyncio.run.\n- Parsing helpers stay synchronous, among them the answer reader of test_answer.py and read_jobs.\n- Keep every assertion and the local stand-in servers. There are no mocks.\n\nAll the github/ test folders are at or near the five-file limit, so add no file. If you need a file not listed here, report it in blocked_by.\n\nInterface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "done_when": "`uv run pytest tests/extension/adapter/git/github --collect-only -q` exits 0 and `uv run ruff check tests/extension/adapter/git/github` passes.",
    "interface": "Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Unit tests v2: the GitLab and Bitbucket adapters",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/gitlab/client/conftest.py",
      "tests/extension/adapter/git/gitlab/client/test_client.py",
      "tests/extension/adapter/git/gitlab/gitlab/conftest.py",
      "tests/extension/adapter/git/gitlab/gitlab/test_request.py",
      "tests/extension/adapter/git/gitlab/gitlab/test_branch.py",
      "tests/extension/adapter/git/gitlab/gitlab/test_access.py",
      "tests/extension/adapter/git/gitlab/gitlab/test_issue.py",
      "tests/extension/adapter/git/gitlab/gitlab/test_pipeline.py",
      "tests/extension/adapter/git/gitlab/reader/test_account.py",
      "tests/extension/adapter/git/gitlab/reader/test_protection.py",
      "tests/extension/adapter/git/gitlab/reader/test_job.py",
      "tests/extension/adapter/git/gitlab/reader/test_request.py",
      "tests/extension/adapter/git/gitlab/protection/test_protection.py",
      "tests/extension/adapter/git/gitlab/release/test_release.py",
      "tests/extension/adapter/git/gitlab/release/stand_in_api.py",
      "tests/extension/adapter/git/bitbucket/protection/test_protection.py",
      "tests/extension/adapter/git/bitbucket/release/test_release.py",
      "tests/extension/adapter/git/bitbucket/release/stand_in_api.py"
    ],
    "brief": "Rewrite the unit tests of the GitLab and Bitbucket adapters (gitlab.py, bitbucket.py and their client/, reader/, protection/, release/) for version 2. Specs: I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and the design pages docs/technical/adapters/gitlab.md and docs/technical/interfaces/git-host.md.\n\n- Call every coroutine through asyncio.run. GitLab's push through Git is now awaited inside the adapter, so test_branch.py drives it from asyncio.run.\n- Keep every assertion and the stand-in servers.\n\nThe gitlab/gitlab folder is at the five-file limit, so add no file. If you need a file not listed here, report it in blocked_by.\n\nInterface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "done_when": "`uv run pytest tests/extension/adapter/git/gitlab tests/extension/adapter/git/bitbucket --collect-only -q` exits 0 and `uv run ruff check tests/extension/adapter/git/gitlab tests/extension/adapter/git/bitbucket` passes.",
    "interface": "Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the board callers awaiting the Git host",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/publication/publication/stand_in_host.py",
      "tests/module/board/publication/publication/test_failure.py",
      "tests/module/board/publication/publication/test_host.py",
      "tests/module/board/publication/publication/test_plain.py",
      "tests/module/board/publication/publication/test_refusal.py",
      "tests/module/board/branch/survey/test_base.py",
      "tests/module/board/branch/survey/test_remote.py",
      "tests/module/board/branch/survey/test_survey.py",
      "tests/module/board/branch/prune/test_deletion.py",
      "tests/module/board/branch/prune/test_option.py",
      "tests/module/board/branch/prune/test_refusal.py",
      "tests/module/board/branch/prune/test_forward.py",
      "tests/module/board/release/job/asset_host.py",
      "tests/module/board/release/job/test_job.py",
      "tests/module/board/view/view/stand_in_host.py",
      "tests/module/board/view/link/test_link.py",
      "tests/module/board/issue/filing/test_filing.py",
      "tests/module/board/claim/claim/conftest.py",
      "tests/module/board/claim/claim/test_take.py",
      "tests/module/board/claim/claim/test_hand_over.py",
      "tests/module/board/claim/claim/test_release.py",
      "tests/module/board/claim/claim/test_release_idle.py",
      "tests/module/board/claim/person/test_person.py",
      "tests/command/claim/test_claim.py",
      "tests/module/adoption/pipeline/protection/stand_in_adapter.py",
      "tests/module/board/branch/prune/stand_in_host.py",
      "tests/module/board/branch/survey/stand_in_host.py",
      "tests/module/board/issue/filing/stand_in_host.py",
      "tests/module/board/release/release/artefact/asset_host.py",
      "tests/module/board/release/release/stand_in_host.py",
      "tests/module/board/view/link/stand_in_host.py",
      "tests/module/lifecycle/doctor/git/stand_in_host.py",
      "tests/module/lifecycle/doctor/team/people_host.py",
      "tests/module/lifecycle/identity/team_host.py",
      "tests/module/ticket/assignee/host/stand_in_host.py",
      "tests/module/ticket/start/rule/team/stand_in_host.py",
      "tests/module/board/claim/claim/network/tool.py"
    ],
    "brief": "Update the tests of the board's callers of the Git host to version 2: publication, branch survey and prune, the release job, the view link, the customer issue filing, and the claim flow (Claimant, TicketClaim and its command). Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and docs/technical/interfaces/git-host.md.\n\n- Every stand-in host that subclasses GitHostAdapter (stand_in_host.py, asset_host.py) declares its operations async def.\n- Claimant.verified, TicketClaim.take, hand_over and release, and CustomerIssueFiling.file are called through asyncio.run.\n- tests/command/claim/test_claim.py still drives the Typer command, whose output and exit codes are as today (D47).\n- Assert the same messages and exit codes as today.\n\nIf a test of module/board/release/release.py or another board test needs a stand-in host change, report the file in blocked_by.\n\nInterface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "done_when": "`uv run pytest tests/module/board tests/command/claim --collect-only -q` exits 0 and `uv run ruff check tests/module/board tests/command/claim` passes.",
    "interface": "Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the ticket callers awaiting the Git host",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/finish/stand_in_host.py",
      "tests/module/ticket/finish/publish/test_publish.py",
      "tests/module/ticket/finish/finish/test_refusal.py",
      "tests/module/ticket/finish/fixup/checkout/test_checkout.py",
      "tests/module/ticket/approval/approver/test_approver.py",
      "tests/module/ticket/start/rule/team/change/test_change.py",
      "tests/module/ticket/start/rule/team/publication/test_publication.py",
      "tests/module/ticket/start/rule/team/team/test_forced.py",
      "tests/module/ticket/start/rule/team/team/test_publish.py",
      "tests/module/ticket/start/rule/team/team/test_read.py",
      "tests/module/ticket/assignee/helpers.py",
      "tests/module/ticket/assignee/flow/stand_in_assignee.py",
      "tests/module/ticket/assignee/page/test_page.py",
      "tests/module/ticket/assignee/assignee/test_unverified.py",
      "tests/module/ticket/assignee/assignee/test_unattended.py",
      "tests/module/ticket/assignee/assignee/test_plain.py",
      "tests/module/ticket/assignee/assignee/test_other.py",
      "tests/module/ticket/assignee/assignee/test_claim.py",
      "tests/module/ticket/assignee/assignee/group/test_group.py",
      "tests/module/ticket/group/run/test_assignee.py",
      "tests/module/ticket/group/planning/test_assignee.py",
      "tests/module/ticket/plan/planning/test_assignee.py",
      "tests/e2e/parity/start/test_assignee.py"
    ],
    "brief": "Update the tests of the ticket flows that call the Git host to version 2: the finish publication and fix-up checkout, the approver, the start rule's team read, TicketAssignee, and the group run, group planning and plan flows that use the assignee. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and docs/technical/interfaces/git-host.md.\n\n- Stand-in hosts declare their operations async def. The stand-in assignee (flow/stand_in_assignee.py) declares ensure and require async def.\n- TicketAssignee.ensure and require are called through asyncio.run.\n- The flows that were already coroutines keep their tests' shape.\n- Keep every message and exit code (D47).\n\nIf you need a file not listed here, report it in blocked_by.\n\nInterface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "done_when": "`uv run pytest tests/module/ticket/finish tests/module/ticket/approval tests/module/ticket/start/rule/team tests/module/ticket/assignee tests/module/ticket/group tests/module/ticket/plan/planning/test_assignee.py tests/e2e/parity/start --collect-only -q` exits 0 and `uv run ruff check tests/module/ticket tests/e2e/parity` passes.",
    "interface": "Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the lifecycle and adoption callers: identity, doctor team, the own-repository guard and protection rules",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/identity/test_identity.py",
      "tests/module/lifecycle/whoami/helpers.py",
      "tests/module/lifecycle/whoami/test_question.py",
      "tests/module/lifecycle/whoami/test_statement.py",
      "tests/module/lifecycle/doctor/team/helpers.py",
      "tests/module/lifecycle/doctor/team/test_people.py",
      "tests/module/lifecycle/doctor/team/test_section.py",
      "tests/module/lifecycle/doctor/team/user/test_user.py",
      "tests/module/lifecycle/doctor/team/user/test_record.py",
      "tests/module/lifecycle/approval/repository/test_repository.py",
      "tests/module/lifecycle/approval/change/test_pack.py",
      "tests/module/lifecycle/approval/change/test_refusal.py",
      "tests/module/lifecycle/approval/change/test_rule.py",
      "tests/module/lifecycle/upgrade/test_dogfooding.py",
      "tests/module/lifecycle/upgrade/upgrade/helpers.py",
      "tests/module/lifecycle/upgrade/upgrade/test_merge.py",
      "tests/module/lifecycle/upgrade/upgrade/test_preview.py",
      "tests/module/lifecycle/upgrade/upgrade/test_write.py",
      "tests/module/lifecycle/upgrade/upgrade/test_confirmation.py",
      "tests/module/lifecycle/upgrade/upgrade/key/test_key.py",
      "tests/module/lifecycle/upgrade/upgrade/clash/test_clash.py",
      "tests/module/lifecycle/upgrade/upgrade/team/test_team.py",
      "tests/module/lifecycle/uninstall/test_dogfooding.py",
      "tests/module/lifecycle/uninstall/test_confirmation.py",
      "tests/module/lifecycle/uninstall/test_refusals.py",
      "tests/module/lifecycle/uninstall/test_removal.py",
      "tests/module/lifecycle/uninstall/key/test_key.py",
      "tests/module/lifecycle/uninstall/team/test_team.py",
      "tests/module/lifecycle/own/test_own.py",
      "tests/command/lifecycle/test_own.py",
      "tests/module/adoption/pipeline/protection/test_protection.py",
      "tests/module/adoption/install/install/journey/test_journey.py"
    ],
    "brief": "Update the tests of the lifecycle and adoption callers to version 2: Identity, Whoami, TeamCheck, OwnRepositoryGuard and its callers (ChangeSetApproval, Upgrade, Uninstall, OwnFlow), and the adoption ProtectionRuleReader. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and docs/technical/interfaces/git-host.md.\n\n- Call each coroutine of the interface through asyncio.run. The stand-in hosts of the helpers declare their operations async def.\n- In tests/module/lifecycle/approval/repository/test_repository.py, add one sentence-named test: OwnRepositoryGuard.is_own is a coroutine function and runs inside a running event loop. This proves there is no thread pool and no event loop of its own (criterion 7).\n- The command tests (tests/command/lifecycle/test_own.py) still go through Typer, with today's output and exit codes.\n\nDo not touch tests/module/lifecycle/doctor/desktop, tests/module/lifecycle/doctor/layer or tests/module/lifecycle/doctor/withdrawal: they belong to T9.30 and T9.41. If you need a file not listed here, report it in blocked_by.\n\nInterface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "done_when": "`uv run pytest tests/module/lifecycle/identity tests/module/lifecycle/whoami tests/module/lifecycle/doctor/team tests/module/lifecycle/approval tests/module/lifecycle/upgrade tests/module/lifecycle/uninstall tests/module/lifecycle/own tests/command/lifecycle tests/module/adoption/pipeline tests/module/adoption/install --collect-only -q` exits 0 and `uv run ruff check tests/module/lifecycle tests/module/adoption tests/command/lifecycle` passes.",
    "interface": "Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "GitHostAdapter version 2, ProtectionReader and GitHostClient as coroutines",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K03"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/host.py",
      "src/hscaffold/extension/adapter/git/protection.py",
      "src/hscaffold/extension/adapter/http/git.py"
    ],
    "brief": "Make the shared core of the Git host adapters asynchronous and declare interface version 2. Specs: REQ-T01-10 criteria 7, 8 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D65 (docs/specs/06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and the design page docs/technical/interfaces/git-host.md.\n\nIn host.py:\n- Set INTERFACE_VERSION to \"2\" and CONTRACT.interface_versions to [\"2\"]. The registry then refuses version 1 with no change of its own (criterion 4).\n- Turn every operation that calls the host or Git, and their private helpers, into async def, as the interface lists. _verified_account takes an awaitable reader.\n- _run_git awaits command.execute(), and the asyncio import goes.\n- describe, the checks, degrade, issue_form_files and pipeline_files stay synchronous.\n- Keep every message, log line and error text (D47).\n- Respect async-after-sync within each banner section.\n\nIn protection.py, read_protection becomes async and awaits adapter.read_branch_protection.\n\nIn http/git.py, _call, request, upload and user become async and await self._send_async. Leave http/client.py unchanged: its synchronous _send stays for the project-management adapters until T9.26.\n\nThe adapters themselves (github, gitlab, bitbucket, plain) are other tasks. Their tests may fail until they land, but the tests of the base class (K03) and tests/contract/git/host/test_interface.py's checks on the base must pass. Follow AGENT.md (docstrings, logging, typing: Awaitable and Callable from typing).\n\nInterface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "done_when": "`uv run pytest tests/extension/adapter/git/test_host.py tests/extension/adapter/git/protection tests/extension/adapter/git/host tests/extension/adapter/http/git -n 2` passes, `uv run mypy src/hscaffold/extension/adapter/git/host.py src/hscaffold/extension/adapter/git/protection.py src/hscaffold/extension/adapter/http/git.py` passes, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "OwnRepositoryGuard awaiting its GitCommand, and its lifecycle callers",
    "agent": "implementer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/approval/repository/repository.py",
      "src/hscaffold/module/lifecycle/approval/change/change.py",
      "src/hscaffold/module/lifecycle/upgrade/upgrade.py",
      "src/hscaffold/module/lifecycle/uninstall/uninstall.py",
      "src/hscaffold/module/lifecycle/own/own.py",
      "src/hscaffold/command/lifecycle/upgrade.py",
      "src/hscaffold/command/lifecycle/uninstall.py",
      "src/hscaffold/command/lifecycle/own.py"
    ],
    "brief": "Make OwnRepositoryGuard await its Git call as a GitCommand of core/git/, with no thread pool and no event loop of its own, and await the guard in its callers. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- In repository.py, _origin_url awaits command.execute(). Remove the ThreadPoolExecutor and the asyncio.run. is_own and check become async, and dogfooding_on stays synchronous.\n- ChangeSetApproval.apply, Upgrade.upgrade, Uninstall.uninstall, and OwnFlow.add and remove become async and await guard.check. Only the methods on the path to the guard change, and the other helpers stay synchronous.\n- The commands of command/lifecycle/ run them with asyncio.run, as the other commands do, and hold no logic.\n- Output, messages and exit codes are unchanged (D47).\n\nInterface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "done_when": "`uv run pytest tests/module/lifecycle/approval tests/module/lifecycle/upgrade tests/module/lifecycle/uninstall tests/module/lifecycle/own tests/command/lifecycle -n 2` passes, `uv run mypy src/hscaffold/module/lifecycle src/hscaffold/command/lifecycle` passes and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The plain Git adapter and PlainRepository as coroutines",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K01",
      "K03"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/plain/plain.py",
      "src/hscaffold/extension/adapter/git/plain/repository/repository.py"
    ],
    "brief": "Make the plain Git adapter and PlainRepository await each Git call as a GitCommand of core/git/, with no thread pool and no event loop of their own. Specs: REQ-T01-10 criterion 7 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and docs/technical/interfaces/git-host.md.\n\n- In repository.py, remove _execute and the ThreadPoolExecutor. _run awaits command.execute(), and every public method that runs Git becomes async def.\n- In plain.py, every operation and private helper that uses the repository becomes async def and awaits it, as the interface lists. The off and degradation answers keep their texts.\n- PlainAccount stays synchronous: it runs no Git.\n- Keep messages and errors identical (D47).\n\nInterface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "done_when": "`uv run pytest tests/extension/adapter/git/plain tests/contract/git/host/plain tests/extension/adapter/git/account -n 2` passes, `uv run mypy src/hscaffold/extension/adapter/git/plain` passes and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "The GitHub adapter as coroutines",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K02",
      "K03",
      "K04"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/github/github.py",
      "src/hscaffold/extension/adapter/git/github/client/client.py",
      "src/hscaffold/extension/adapter/git/github/reader/reader.py",
      "src/hscaffold/extension/adapter/git/github/protection/protection.py",
      "src/hscaffold/extension/adapter/git/github/release/release.py"
    ],
    "brief": "Make the GitHub adapter speak version 2. Every operation that calls GitHub or Git, and every client, reader, protection and release method that sends a request, becomes async def and awaits GitHostClient.request, upload and user. Specs: I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and the design pages docs/technical/adapters/github.md and docs/technical/interfaces/git-host.md.\n\n- Parsing helpers, issue_form_files, pipeline_files and read_jobs stay synchronous.\n- Internal calls between operations are awaited: ensure_label, label_pull_request, find_pull_request, check_status and get_pull_request.\n- Keep every message, log line and error.\n- No asyncio.run or to_thread.\n\nInterface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "done_when": "`uv run pytest tests/extension/adapter/git/github tests/extension/adapter/git/lease/test_github.py tests/contract/git/host/github -n 2` passes, `uv run mypy src/hscaffold/extension/adapter/git/github` passes and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "The GitLab adapter as coroutines",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K02",
      "K03",
      "K05"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/gitlab/gitlab.py",
      "src/hscaffold/extension/adapter/git/gitlab/client/client.py",
      "src/hscaffold/extension/adapter/git/gitlab/reader/reader.py",
      "src/hscaffold/extension/adapter/git/gitlab/protection/protection.py",
      "src/hscaffold/extension/adapter/git/gitlab/release/release.py"
    ],
    "brief": "Make the GitLab adapter speak version 2. Every operation that calls GitLab or Git, and every client, reader, protection and release method that sends a request, becomes async def and awaits GitHostClient. In gitlab.py, the push through Git awaits self.git.call(...) directly in place of the two asyncio.run calls. Specs: I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and the design pages docs/technical/adapters/gitlab.md and docs/technical/interfaces/git-host.md.\n\n- issue_form_files, pipeline_files and read_jobs stay synchronous.\n- The race re-read in open_pull_request awaits find_pull_request.\n- Keep every message and error.\n\nInterface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "done_when": "`uv run pytest tests/extension/adapter/git/gitlab tests/extension/adapter/git/lease/test_gitlab.py tests/contract/git/host/gitlab -n 2` passes, `uv run mypy src/hscaffold/extension/adapter/git/gitlab` passes and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "The Bitbucket adapter as coroutines",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K02",
      "K05"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py",
      "src/hscaffold/extension/adapter/git/bitbucket/client/client.py",
      "src/hscaffold/extension/adapter/git/bitbucket/reader/reader.py",
      "src/hscaffold/extension/adapter/git/bitbucket/protection/protection.py",
      "src/hscaffold/extension/adapter/git/bitbucket/release/release.py"
    ],
    "brief": "Make the Bitbucket adapter speak version 2. Every operation that calls Bitbucket or Git becomes async def. So does every client, reader (merge_pull_request, open_pull_request...), protection and release (downloads, secret_exists) method that sends a request, and each awaits GitHostClient. Specs: I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and docs/technical/interfaces/git-host.md.\n\n- The degradations (_degraded, issue_form_files), pipeline_files and read_jobs stay synchronous.\n- Keep every message and error.\n\nInterface (the tests and the code meet on it): Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "done_when": "`uv run pytest tests/extension/adapter/git/bitbucket tests/contract/git/host/bitbucket -n 2` passes, `uv run mypy src/hscaffold/extension/adapter/git/bitbucket` passes and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Git host adapter interface version 2 (I-T03-01, REQ-T01-10 criterion 7).\n\nModule hscaffold.extension.adapter.git.host, class GitHostAdapter(ABC):\n- INTERFACE_VERSION: ClassVar[str] = \"2\"\n- CONTRACT: ClassVar[RegistryContract] = RegistryContract(kind=RegistryKind.GIT_HOST, interface_versions=[\"2\"], operations=list(OPERATIONS)). OPERATIONS, RESERVED_OPERATIONS, LONG_LIVED_OPERATIONS, CAPABILITY_OPERATIONS, ID, CAPABILITIES, DISPLAY_NAME, REMOTE_HOSTS, CI_PATHS, GIT_REMOTE, GIT_EXECUTABLE, GIT_TIMEOUT_S, CI_FLAG and CI_ACTOR are unchanged.\n- Synchronous and unchanged:\n  - __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None\n  - describe(self) -> GitHostDescription, with interface_version \"2\"\n  - claims_remote(self, host: str) -> bool\n  - ci_files(self, root: Path) -> List[Path]\n  - ci_actor(self) -> Optional[str]\n  - reserved_operations(self) -> List[str]\n  - agent_operations(self) -> List[str]\n  - long_lived_branches(self) -> List[str]\n  - check_caller(self, operation: str) -> None, raises SEGitHostReservedError\n  - check_branch(self, operation: str, branch: str) -> None, raises SEGitHostReservedError\n  - degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation\n  - abstract issue_form_files(self) -> Union[List[PipelineFile], Degradation]\n  - abstract pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]\n  - private _check_git, _in_utc, _comments_since and _host_name\n- Coroutines (async def), with the parameters and return types of version 1:\n  - push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]\n  - delete_branch(self, name: str) -> Optional[Degradation]\n  - merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - create_release(self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None) -> Optional[Degradation]\n  - release_assets(self, tag: str) -> Union[List[str], Degradation]\n  - secret_exists(self, name: str) -> Union[bool, Degradation]\n  - review_comments(self, number: int, since: Optional[datetime] = None) -> Union[List[ReviewComment], Degradation]\n  - reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]\n- Abstract coroutines:\n  - check_access(self) -> Union[GitAccess, Degradation]\n  - current_account(self) -> Union[GitAccount, Degradation]\n  - find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]\n  - list_branches(self) -> Union[List[GitBranch], Degradation]\n  - find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]\n  - open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> Union[PullRequest, Degradation]\n  - get_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]\n  - ensure_label(self, name: str, colour: str) -> Optional[Degradation]\n  - label_pull_request(self, number: int, label: str) -> Optional[Degradation]\n  - enable_automerge(self, number: int) -> Optional[Degradation]\n  - check_status(self, ref: str) -> Union[List[CheckRun], Degradation]\n  - read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]\n  - approvals(self, number: int) -> Union[List[Approval], Degradation]\n  - milestones(self) -> Union[List[str], Degradation]\n  - close_milestone(self, name: str) -> Optional[Degradation]\n  - create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]\n  - follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]\n- Private coroutines:\n  - abstract _push_branch(self, branch: str) -> Union[GitBranch, Degradation]\n  - abstract _delete_branch(self, name: str) -> Optional[Degradation]\n  - abstract _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]\n  - abstract _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]\n  - abstract _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]\n  - abstract _create_release(self, tag: str, notes: str) -> Optional[Degradation]\n  - _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]\n  - _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]\n  - _ci_account(self) -> Optional[GitAccount]\n  - _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount\n  - _run_git(self, folder: Path, arguments: List[str]) -> GitCommand: awaits command.execute(), with no asyncio.run, and raises SEGitHostUnreachableError from SEGitError\n  - _check_lease(self, folder: Path, branch: str, lease: str) -> None\n  - _push_leased(self, folder: Path, branch: str, lease: str) -> None\n  - _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch\n- Nothing under src/hscaffold/extension/adapter/git/ uses asyncio.run, asyncio.to_thread, ThreadPoolExecutor or threading.\n\nErrors, unchanged, re-exported by hscaffold.model.extension.adapter.git.exception: SEGitHostError(SEError) and its subclasses SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError and SEGitHostUnreachableError, each __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None.\n\nRegistry, unchanged: hscaffold.extension.registry.registry.Registry refuses a Git host class whose INTERFACE_VERSION is \"1\" with SERegistryContractError (hscaffold.extension.registry.exception.registry_errors). Its message says \"needs interface version '1'\" and \"The engine speaks interface versions 2.\"\n\nModule hscaffold.extension.adapter.git.protection, class ProtectionReader(ABC):\n- sync claims(self, path: str) -> bool, resource(self, branch: str) -> str, mask(self, command: str, environment: Mapping[str, str]) -> str and read_jobs(self, root: Path, path: str) -> List[PipelineJob]\n- coroutine async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]\n\nModule hscaffold.extension.adapter.http.git, class GitHostClient(HttpClient[SEGitHostError]):\n- __init__ is unchanged.\n- async def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]] = None, body: Optional[JsonValue] = None) -> JsonValue\n- async def upload(self, operation: str, method: str, url: str, content_type: str, data: bytes) -> JsonValue\n- async def user(self, operation: str) -> Tuple[JsonValue, List[str]]\n- the private async def _call(self, operation: str, method: str, url: str, body: Optional[JsonValue] = None) -> Tuple[JsonValue, Dict[str, str]] awaits HttpClient._send_async, never _send.\n- HttpClient (hscaffold.extension.adapter.http.client) is unchanged.\n\nModule hscaffold.extension.adapter.git.plain.repository.repository, class PlainRepository:\n- __init__(self, root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n- coroutines, with the same errors as today:\n  - remote(self) -> Optional[str]\n  - has_ref(self, name: str) -> bool\n  - commit_of(self, name: str) -> str\n  - branches(self, remote: Optional[str] = None) -> List[GitBranch]\n  - push(self, branch: str, remote: str, lease: Optional[str] = None) -> GitBranch\n  - delete(self, branch: str, remote: str) -> None\n  - is_ancestor(self, commit: str, of: str) -> bool\n- the private async def _run(self, operation: str, arguments: List[str]) -> Tuple[int, str, str] awaits GitCommandFactory(executable, arguments, root, GIT_TIMEOUT_S).create().execute(). The _execute helper and the ThreadPoolExecutor go.\n- PlainAccount (hscaffold.extension.adapter.git.plain.account.account) runs no Git and stays synchronous.\n\nPer-host helpers (github, gitlab and bitbucket: client/client.py, reader/reader.py, protection/protection.py, release/release.py): every method that sends a request through GitHostClient or runs Git becomes async def, with the same name, parameters and return type. Methods that only parse or build stay synchronous, and read_jobs stays synchronous. GitLab's push through Git awaits its Git call, with no asyncio.run.\n\nTests call every coroutine through asyncio.run and never write an async test.",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "Identity, whoami and the doctor's Git host and team checks awaiting the adapter",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/identity/identity.py",
      "src/hscaffold/module/lifecycle/whoami/whoami.py",
      "src/hscaffold/command/whoami.py",
      "src/hscaffold/module/lifecycle/doctor/team/team.py",
      "src/hscaffold/module/lifecycle/doctor/doctor.py",
      "src/hscaffold/module/lifecycle/doctor/section/section.py"
    ],
    "brief": "Make the lifecycle callers of the account operations await the adapter. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- Identity.resolve awaits current_account.\n- Whoami.whoami and its _state and _show_resolved helpers become async. WhoamiCommand runs whoami with asyncio.run, as the other commands do, and holds no logic.\n- TeamCheck.checks and its helpers that call find_account or Identity.resolve become async.\n- In doctor.py, _git_host_checks awaits adapter.check_access, _team_checks awaits TeamCheck.checks, and diagnose() awaits both in place of the two asyncio.to_thread calls.\n- Output, messages and exit codes stay as today (D47).\n\ndoctor.py is in a commit of T9.41 that is not merged yet. Build on that version, and change only the Git host and team check lines.\n\nInterface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "done_when": "`uv run pytest tests/module/lifecycle/identity tests/module/lifecycle/whoami tests/module/lifecycle/doctor tests/command -n 2` passes, `uv run mypy src/hscaffold/module/lifecycle src/hscaffold/command/whoami.py` passes and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "Adoption: the protection rules read awaiting the adapter",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/adoption/pipeline/protection/protection.py",
      "src/hscaffold/module/adoption/pipeline/step/step.py"
    ],
    "brief": "Make the adoption pipeline step await the branch protection read. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- ProtectionRuleReader.read becomes async and awaits self.reader.read_protection(self.adapter, branch).\n- PipelineStep.perform awaits it, in place of asyncio.to_thread(protection.read, self.BRANCHES). Leave PipelineStep's other asyncio.to_thread calls, if any serve files.\n- Messages and the report stay as today.\n\nInterface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "done_when": "`uv run pytest tests/module/adoption/pipeline tests/module/adoption/install -n 2` passes, `uv run mypy src/hscaffold/module/adoption/pipeline` passes and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "Board callers awaiting the Git host: publication, branches, release, view link, issue filing and claims",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K14",
      "K06"
    ],
    "files": [
      "src/hscaffold/module/board/publication/publication.py",
      "src/hscaffold/module/board/branch/survey/survey.py",
      "src/hscaffold/module/board/branch/prune/prune.py",
      "src/hscaffold/module/board/release/job/job.py",
      "src/hscaffold/module/board/release/release.py",
      "src/hscaffold/module/board/view/link/link.py",
      "src/hscaffold/module/board/issue/filing/filing.py",
      "src/hscaffold/module/board/claim/person/person.py",
      "src/hscaffold/module/board/claim/claim.py",
      "src/hscaffold/command/claim.py"
    ],
    "brief": "Make every board caller of a Git host operation await it, with no asyncio.to_thread left for it. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and docs/technical/interfaces/git-host.md.\n\n- publication.py: push_branch, find_pull_request, open_pull_request, ensure_label, label_pull_request and enable_automerge are awaited.\n- survey.py and prune.py: list_branches and delete_branch are awaited.\n- job.py: create_release and release_assets are awaited.\n- release.py: check_access, secret_exists, start_workflow and follow_run are awaited. pipeline_files stays synchronous, and the asyncio.to_thread of documents.write stays, because it serves files.\n- link.py: find_pull_request and check_status are awaited.\n- filing.py: CustomerIssueFiling.file becomes async and awaits ensure_label and create_issue. Its project-tool calls stay synchronous (T9.26).\n- person.py: Claimant.verified becomes async and awaits Identity.resolve, which is async after K14.\n- claim.py: TicketClaim.take, hand_over and release become async and await claimant.verified. command/claim.py runs them with asyncio.run and holds no logic.\n\nLeave module/board/view/view.py and sync/sync.py as they are: their to_thread calls serve the project tool. Keep messages and exit codes (D47).\n\nInterface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "done_when": "`uv run pytest tests/module/board tests/command/claim -n 2` passes, `uv run mypy src/hscaffold/module/board src/hscaffold/command/claim.py` passes and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "wave": 4
  },
  {
    "id": "K19",
    "title": "Git host interface page, adapter pages and the adapter READMEs for version 2",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10",
      "K11",
      "K12",
      "K13"
    ],
    "files": [
      "docs/technical/interfaces/git-host.md",
      "docs/technical/adapters/github.md",
      "docs/technical/adapters/gitlab.md",
      "src/hscaffold/extension/adapter/git/README.md",
      "src/hscaffold/extension/adapter/git/github/README.md",
      "src/hscaffold/extension/adapter/git/gitlab/README.md",
      "src/hscaffold/extension/adapter/git/bitbucket/README.md",
      "src/hscaffold/extension/adapter/git/plain/README.md",
      "src/hscaffold/extension/adapter/README.md"
    ],
    "brief": "Document version 2 of the Git host interface. Specs: I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), REQ-T01-10 criteria 7 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) and D65 (docs/specs/06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md). Rules: TKT-29 (docs/harness/rules/tkt-29.md).\n\n- In docs/technical/interfaces/git-host.md:\n  - Rewrite the Signatures block from the new host.py, with async def on each coroutine. tests/layout/documentation compares it.\n  - Say that the operations which call the host or Git are coroutines, that the engine supports only interface version 2, and that a version-1 adapter is refused at load.\n  - Show the registration entry and how a third-party adapter writes its operations as async def.\n- Update docs/technical/adapters/github.md and gitlab.md where they show a call, so it reads as awaited.\n- Update the READMEs of extension/adapter/git and its github, gitlab, bitbucket and plain folders: how a call flows (await, GitHostClient, GitCommand), the Mermaid diagram and the prose. Update extension/adapter/README.md for the HTTP client of the Git hosts, now awaited.\n- Follow the readme skill (.claude/skills/readme/). Draw no .graphify graph.\n- The specifications in docs/specs/ are read-only.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git`, the same for src/hscaffold/extension/adapter/git/github, src/hscaffold/extension/adapter/git/gitlab, src/hscaffold/extension/adapter/git/bitbucket, src/hscaffold/extension/adapter/git/plain and src/hscaffold/extension/adapter each print nothing, and `uv run pytest tests/layout/documentation tests/contract/guide tests/contract/git/host/gitlab/test_documentation.py -n 2` passes.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K18",
    "title": "Ticket callers awaiting the Git host: finish, approver, start team and the assignee",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K17",
      "K07"
    ],
    "files": [
      "src/hscaffold/module/ticket/finish/publish/publish.py",
      "src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py",
      "src/hscaffold/module/ticket/approval/approver/approver.py",
      "src/hscaffold/module/ticket/start/rule/team/team.py",
      "src/hscaffold/module/ticket/assignee/assignee.py",
      "src/hscaffold/module/ticket/group/planning/planning.py",
      "src/hscaffold/module/ticket/group/run/run.py",
      "src/hscaffold/module/ticket/plan/planning.py"
    ],
    "brief": "Make every ticket flow that calls a Git host operation await it. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md), D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- publish.py: push_branch, find_pull_request and open_pull_request are awaited, and _decorate awaits an awaitable call. The partials become lambdas or bound coroutine functions.\n- checkout.py: find_pull_request is awaited.\n- approver.py: current_account is awaited.\n- team.py: StartTeam._pull_requests awaits list_pull_requests. publish and forced stay synchronous, because they serve the project tool.\n- assignee.py: ensure and require become async and await Claimant.verified, which is async after K17. The project-tool calls stay synchronous (T9.26).\n- group/planning/planning.py: own = await self.assignee.ensure(todo).\n- group/run/run.py: _claim becomes async and initialize awaits it directly, in place of the two asyncio.to_thread calls.\n- plan/planning.py: await self.assignee.require(identifier) in place of asyncio.to_thread.\n\nLeave the asyncio.to_thread calls that serve locks, files or rules (finish.py, fixup.py, rule.force). plan/planning.py is held by T9.30: change only the assignee line. Keep messages and exit codes (D47).\n\nInterface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "done_when": "`uv run pytest tests/module/ticket tests/e2e/parity/start -n 2` passes, `uv run mypy src/hscaffold/module/ticket` passes and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "wave": 5
  },
  {
    "id": "K20",
    "title": "Module and command READMEs for the awaited Git host calls",
    "agent": "doc-writer",
    "depends_on": [
      "K14",
      "K15",
      "K16",
      "K17",
      "K18"
    ],
    "files": [
      "src/hscaffold/module/board/README.md",
      "src/hscaffold/module/lifecycle/README.md",
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/module/adoption/README.md",
      "src/hscaffold/command/README.md"
    ],
    "brief": "Update the READMEs of the folders whose code now awaits the Git host. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) and D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md). Rules: TKT-29 (docs/harness/rules/tkt-29.md).\n\n- module/board: publication, branches, release, view link, issue filing and claims await the host.\n- module/lifecycle: Identity, whoami, the doctor's Git host and team checks, and OwnRepositoryGuard, which awaits its GitCommand with no thread pool, together with upgrade, uninstall and own.\n- module/ticket: finish, approver, the start team read and TicketAssignee.\n- module/adoption: the protection rules read.\n- command: whoami, claim, upgrade, uninstall and own run their flows with asyncio.run.\n- Change only the prose, tables and Mermaid parts these changes touch, and keep the readme skill's shape. Draw no .graphify graph.\n- module/lifecycle/README.md and module/ticket/README.md are also held by T9.41 and T9.30: build on their versions and change only the paragraphs about the Git host calls.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board`, the same for src/hscaffold/module/lifecycle, src/hscaffold/module/ticket, src/hscaffold/module/adoption and src/hscaffold/command each print nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K22",
    "title": "Setup tests: the init fixture's registry speaks Git host interface version 2",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/setup/init/init/conftest.py"
    ],
    "brief": "Make the init fixture build its registry with the Git host contract of interface version 2. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) and D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).\n\n- In tests/module/setup/init/init/conftest.py, the InitFlow fixture passes registry=Registry(), which gives the Git host kind interface versions [\"1\"] and so refuses the version-2 adapters. Pass registry=Registry([GitHostAdapter.CONTRACT]), importing GitHostAdapter from hscaffold.extension.adapter.git.host.\n- Change no test and no other fixture.\n\nInterface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "done_when": "`uv run pytest tests/module/setup/init/init --collect-only -q` exits 0 and `uv run ruff check tests/module/setup/init` passes.",
    "interface": "Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "wave": 1
  },
  {
    "id": "K21",
    "title": "Setup: the default registry speaks Git host interface version 2",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K22"
    ],
    "files": [
      "src/hscaffold/module/setup/init/init.py",
      "src/hscaffold/module/setup/init/replay/replay.py"
    ],
    "brief": "Make the setup flows build their default registry with the Git host contract of interface version 2, as module/adoption/scan/scan.py and module/adoption/flow/flow.py already do. Specs: REQ-T01-10 criteria 7 and 12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) and D59 (docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).\n\n- InitFlow (module/setup/init/init.py) and SetupReplay (module/setup/init/replay/replay.py): when no registry is given, build Registry([GitHostAdapter.CONTRACT]) in place of Registry(), importing GitHostAdapter from hscaffold.extension.adapter.git.host. Today Registry() gives the Git host kind the default RegistryContract, whose interface_versions are [\"1\"], so the version-2 adapters are refused and init and its replay fail.\n- Update the two docstrings that say the default is ``Registry()``.\n- Change nothing in src/hscaffold/extension/registry/registry.py: the other kinds keep their default contract.\n- Messages and the report stay as today.\n\nInterface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "done_when": "`uv run pytest tests/module/setup/init tests/e2e/init -n 2` passes, `uv run mypy src/hscaffold/module/setup/init` passes and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "wave": 3
  },
  {
    "id": "K23",
    "title": "Setup README: the default registry of init and its replay",
    "agent": "doc-writer",
    "depends_on": [
      "K21"
    ],
    "wave": 4,
    "files": [
      "src/hscaffold/module/setup/README.md"
    ],
    "brief": "Update the setup module's README for K21's change. Specs: REQ-T01-10 criterion 7 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md) and TKT-29 (docs/harness/rules/tkt-29.md).\n\n- Where the README describes InitFlow or the replay of a setup, add one sentence: with no registry given, init and its replay build one with the Git host contract of interface version 2 (GitHostAdapter.CONTRACT), so the shipped Git host adapters load.\n- Change no Mermaid diagram, no tree and no other section, and draw no graph.\n\nInterface (the tests and the code meet on it): Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check` prints nothing for src/hscaffold/module/setup/README.md.",
    "interface": "Callers of the Git host adapter interface version 2 (REQ-T01-10 criterion 7, D59).\n\nBase: hscaffold.extension.adapter.git.host.GitHostAdapter. These operations are coroutines (async def) with the parameters and return types of version 1: check_access, current_account, find_account, push_branch, list_branches, delete_branch, find_pull_request, open_pull_request, get_pull_request, list_pull_requests, review_comments, reply_to_comment, ensure_label, label_pull_request, enable_automerge, merge_pull_request, check_status, read_branch_protection, set_branch_protection, approvals, milestones, close_milestone, create_issue, start_workflow, follow_run, create_release, release_assets and secret_exists. These stay synchronous: describe, claims_remote, ci_files, ci_actor, reserved_operations, agent_operations, long_lived_branches, check_caller, check_branch, degrade, issue_form_files and pipeline_files. hscaffold.extension.adapter.git.protection.ProtectionReader has async def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]. The errors of hscaffold.model.extension.adapter.git.exception are unchanged.\n\nCallers that change. Each awaits the adapter, and no asyncio.to_thread, thread pool or asyncio.run is left for a Git host call. An asyncio.to_thread that serves files, locks, agents or a project tool stays.\n\nmodule/lifecycle:\n- hscaffold.module.lifecycle.identity.identity.Identity: async def resolve(self) -> Tuple[Optional[GitAccount], Optional[TeamPerson]]. self_stated(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.whoami.whoami.Whoami: async def whoami(self, handle: Optional[str] = None) -> ExitCode. hscaffold.command.whoami.WhoamiCommand runs it with asyncio.run.\n- hscaffold.module.lifecycle.doctor.team.team.TeamCheck: async def checks(self) -> List[DoctorCheck]. record(self) -> bool stays synchronous.\n- hscaffold.module.lifecycle.doctor.doctor.Doctor: _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck] and _team_checks(self, config: HarnessConfig) -> List[DoctorCheck] become async and are awaited in diagnose(). Doctor's public signatures do not change.\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard(executable: str = \"git\", logger: Optional[Logger] = None):\n  - async def is_own(self, root: Path) -> bool\n  - async def check(self, root: Path) -> None, raises SELifecycleDogfoodingOff\n  - dogfooding_on(self, root: Path) -> bool stays synchronous\n  - the private async def _origin_url(self, root: Path) -> Optional[str] awaits GitCommandFactory(...).create().execute(), with no ThreadPoolExecutor and no asyncio.run.\n- hscaffold.module.lifecycle.approval.change.change.ChangeSetApproval: async def apply(self, changes: RequiredChangeSet) -> ExitCode. preview stays synchronous.\n- hscaffold.module.lifecycle.upgrade.upgrade.Upgrade: async def upgrade(self) -> ExitCode.\n- hscaffold.module.lifecycle.uninstall.uninstall.Uninstall: async def uninstall(self) -> ExitCode.\n- hscaffold.module.lifecycle.own.own.OwnFlow: async def add(self, path: str) -> ExitCode and async def remove(self, path: str) -> ExitCode.\n- hscaffold.command.lifecycle.upgrade, uninstall and own run these with asyncio.run. Their output and exit codes are unchanged.\n\nmodule/adoption:\n- hscaffold.module.adoption.pipeline.protection.protection.ProtectionRuleReader: async def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]].\n- hscaffold.module.adoption.pipeline.step.step.PipelineStep.perform awaits it.\n\nmodule/board:\n- hscaffold.module.board.claim.person.person.Claimant: async def verified(self) -> Tuple[TeamPerson, ClaimVerification]. receiver(self, person_id: str) -> TeamPerson and can_take_over(self, person: TeamPerson) -> bool stay synchronous.\n- hscaffold.module.board.claim.claim.TicketClaim:\n  - async def take(self, ticket_ids: List[str], take_over: bool = False) -> ExitCode\n  - async def hand_over(self, ticket_id: str, to: str) -> ExitCode\n  - async def release(self, ticket_id: str) -> ExitCode\n  - release_idle(self) -> ExitCode stays synchronous\n  - hscaffold.command.claim runs take, hand_over and release with asyncio.run.\n- hscaffold.module.board.issue.filing.filing.CustomerIssueFiling: async def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue.\n- These keep their public signatures and await their Git host calls directly: BranchPublication (module/board/publication/publication.py), BranchSurvey (branch/survey/survey.py), BranchPrune (branch/prune/prune.py), the release job (release/job/job.py), the release flow (release/release.py) and the view link (view/link/link.py).\n\nmodule/ticket:\n- hscaffold.module.ticket.assignee.assignee.TicketAssignee:\n  - async def ensure(self, ticket_ids: Sequence[str]) -> List[str]\n  - async def require(self, ticket_id: str) -> None\n  - same exceptions as today\n  - active(self) -> bool and write_line(self, ticket_id: str) -> None stay synchronous\n- TicketGroupPlanning (module/ticket/group/planning/planning.py) awaits ensure.\n- The planning flow of module/ticket/plan/planning.py awaits require.\n- TicketGroupRun (module/ticket/group/run/run.py): async def _claim(self, ticket_ids: Sequence[str], config: HarnessConfig, limit: LimitGate) -> None, awaited in initialize.\n- hscaffold.module.ticket.finish.publish.publish.FinishPublish: push(self, branch: str) -> None and open_pull_request stay coroutines with today's signatures. Its private _decorate takes call: Callable[[], Awaitable[Optional[Degradation]]].\n- These keep their public signatures and await their Git host calls directly: Approver.find (module/ticket/approval/approver/approver.py), the fix-up checkout (module/ticket/finish/fixup/checkout/checkout.py), and StartTeam._pull_requests (module/ticket/start/rule/team/team.py). StartTeam.publish stays synchronous, because it serves the project tool.\n\nTests call every coroutine through asyncio.run and never write an async test. Every stand-in Git host that subclasses GitHostAdapter declares its operations async def."
  }
]
```

</details>
