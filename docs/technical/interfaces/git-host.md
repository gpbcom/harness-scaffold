# Git host interface

The Git host interface is the contract of a Git host adapter: the part of the engine that does what a Git host does for
the project, such as pushing a branch, opening a pull request or reading the checks of a commit. It is the interface
`GitHostAdapter` of
[`host.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/extension/adapter/git/host.py),
specified as [I-T03-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md).
The adapters that implement it are documented beside it: the [GitHub adapter](../adapters/github.md) and the
[GitLab adapter](../adapters/gitlab.md).

```mermaid
flowchart LR
    Engine[Engine] -->|awaits the operations| Adapter[GitHostAdapter]
    Adapter -->|check_caller and check_branch| Guard{Guards}
    Guard -->|refused| Error[SE errors]
    Guard -->|allowed| Host[Git host service]
    Adapter -->|missing capability| Degradation[Degradation]
```

## Operations

Each operation of `OPERATIONS` is a public method of the class, and the operations of `RESERVED_OPERATIONS` are
described below. A host that cannot do an operation returns a `Degradation` for it, and never raises for that.

Every operation that calls the Git host or Git is a coroutine, declared `async def` and awaited by the engine, so the
engine never blocks on the network: the adapter awaits its `GitHostClient` and its `GitCommand` calls. `describe`,
`check_caller`, `check_branch`, `degrade` and the other descriptive methods stay synchronous, because they call no host.

The engine speaks only interface version 2 (`INTERFACE_VERSION`, and `RegistryContract.interface_versions`). A
version-1 adapter is refused at load: the registry reads its version and raises an `SE` error that names the version
the engine speaks, before the adapter is ever called. An adapter that does not declare version 2 is never registered.

| Operation | What it does |
| --- | --- |
| `describe` | Describes the adapter, with its id, its interface version and its capabilities. |
| `check_access` | Checks the access the credentials give. |
| `current_account` | Gives the account the credentials belong to. |
| `find_account` | Finds an account by its handle. |
| `push_branch` | Pushes one branch, through Git. With an optional `lease`, pushes only while the remote branch is still at that commit. |
| `list_branches` | Lists the branches of the repository. |
| `delete_branch` | Deletes one branch. |
| `find_pull_request` | Finds the pull request of a branch. |
| `open_pull_request` | Opens a pull request, or gives the first one of the branch. |
| `get_pull_request` | Reads one pull request. |
| `list_pull_requests` | Lists the pull requests in one state. |
| `review_comments` | Lists the comments of a pull request, inline and in the conversation, optionally those changed since a time. |
| `reply_to_comment` | Answers one comment of a pull request in its thread. The thread is never resolved. |
| `ensure_label` | Creates a label when it is missing. |
| `label_pull_request` | Puts a label on a pull request. |
| `enable_automerge` | Turns automerge on for a pull request. |
| `merge_pull_request` | Merges one pull request. Reserved to a person. |
| `check_status` | Reads the checks of a reference. |
| `read_branch_protection` | Reads the protection of a branch. |
| `set_branch_protection` | Sets the protection of one branch. Reserved to a person. |
| `approvals` | Lists the approvals of a pull request. |
| `milestones` | Lists the open milestones. |
| `close_milestone` | Closes a milestone. |
| `create_issue` | Creates an issue. |
| `issue_form_files` | Gives the issue form files the host reads. |
| `pipeline_files` | Gives the pipeline files the host runs. |
| `start_workflow` | Starts one workflow. Reserved to a person. |
| `follow_run` | Reads the current state of a workflow run. |
| `create_release` | Creates one release and attaches its files. Reserved to a person. |

The public methods `describe`, `reserved_operations`, `agent_operations` and `long_lived_branches` describe the adapter
itself, and `check_caller`, `check_branch` and `degrade` are its guards and its degradation, as the signatures below show.

## Reserved operations

`RESERVED_OPERATIONS` lists the four operations only a person may call: `merge_pull_request`,
`set_branch_protection`, `start_workflow` and `create_release`. `check_caller` refuses each of them to an agent (the
caller `GitCaller.AGENT`) with `SEGitHostReservedError`, and logs the refusal at `ERROR`. The other operations are the
ones `agent_operations()` gives.

## Releases, files and secrets

`create_release(tag, notes, assets)` is reserved to a person, like the other reserved operations ([I-T03-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)). Its
``assets`` argument is optional: none, or an empty list, creates the release alone. When files are given, the adapter
creates the release, then attaches each file that is not on the host yet (`_attach_assets` in the interface, which a
host overrides). The files are attached even when the release itself degrades, so the person is told of every file
that is left to them. The release is created once and never replaced, and a file already attached is never sent
again, so the call can run again (BR-F6-11, REQ-T02-07).

Attaching files is optional. A host that cannot attach them returns the degradation of `_attach_assets`, which names
the files to attach by hand. Two other operations are optional in the same way, and degrade until an adapter overrides
them:

- `release_assets(tag)` lists the sorted file names of a release, so that the engine knows what is already there;
- `secret_exists(name)` says whether the host's CI holds a secret or variable of that exact name. It reads the name
  only, never the value (the operation is not reserved).

Both are optional reads that add no operation: neither is listed in `OPERATIONS` or in the table above, and the interface
version is the same with them.

The adapters that implement them, and what each host does with a file, are:

| Host | Files of a release | Names of `release_assets` and `secret_exists` |
| --- | --- | --- |
| GitHub | Uploaded to the release, through `uploads.github.com` | The release's assets; the repository's Actions secrets |
| GitLab | Uploaded to the generic package registry, and linked to the release | The release's asset links; the project's CI/CD variables |
| Bitbucket | Uploaded to the Downloads of the repository, which has no releases | The Downloads; the pipeline variables |
| Plain Git | Off: no file is attached, and the degradation says so | Off: nothing is read |

The upload itself is one awaited client call, ``await GitHostClient.upload``, in the HTTP client of the adapters
([`git.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/extension/adapter/http/git.py)). It
sends bytes with the token to an absolute address, and only to two kinds of host. An address must use the scheme of the
REST API and carry no user before its host. Its host must be the host of the REST API, or one of the ``UPLOAD_HOSTS``
of the adapter's client, which GitHub sets to `uploads.github.com`. Any other address is refused with
`SEGitHostRefusedError`, before the token leaves.

```mermaid
flowchart LR
    Engine[Engine: create_release] --> Guard[check_caller: a person only]
    Guard --> Create[_create_release]
    Create --> Attach{Files given?}
    Attach -- no --> Done[None]
    Attach -- yes --> Files[_attach_assets of the adapter]
    Files --> Upload[GitHostClient.upload]
    Upload --> Host{Host allowed?}
    Host -- yes --> Remote[(Host release)]
    Host -- no --> Refused[SEGitHostRefusedError]
```

## Long-lived branches

`LONG_LIVED_OPERATIONS` lists `push_branch` and `delete_branch`. `check_branch` refuses any caller those operations on
the main branch or the development branch of the configuration (`long_lived_branches()`), with `SEGitHostReservedError`.
A pull request is the way a change reaches a long-lived branch. A lease never opens one: `check_branch` runs before the
lease is read, so a `push_branch` with a `lease` is refused on those branches as it is without one.

## Leases

`push_branch(branch, lease)` pushes only while the remote branch is still at the commit `lease` names, the commit read
before the change. The adapter first checks that the lease is an ancestor of the branch, so the push builds on it, then
pushes with a force-with-lease option on that one reference. When the remote branch has moved, Git refuses the push,
and the host raises `SEGitHostRefusedError` with the reason "The branch <branch> moved on the remote since it was read:
nothing is overwritten." A push that would rewrite the history of the remote branch is refused the same way, with
"The push would rewrite the history of the remote branch <branch>: nothing is pushed." Nothing is overwritten in either
case, and a rewrite is never forced through. A host without the lease degrades it through `degrade()`, and pushes
nothing. An adapter that can push with a lease overrides the private `_push_branch_with_lease`, which the Signatures block
leaves out, as it leaves out every private method that is not abstract.

## Degradations

A host declares its capabilities in `CAPABILITIES`, and each capability stands for a group of operations in
`CAPABILITY_OPERATIONS`:

| Capability | Operations |
| --- | --- |
| `accounts` | `current_account`, `find_account`, `approvals` |
| `automerge` | `enable_automerge` |
| `branch-protection` | `read_branch_protection`, `set_branch_protection` |
| `check-status` | `check_status` |
| `issue-forms` | `issue_form_files`, `create_issue` |
| `labels` | `ensure_label`, `label_pull_request` |
| `pipeline` | `pipeline_files` |
| `pull-requests` | `find_pull_request`, `open_pull_request`, `get_pull_request`, `list_pull_requests` |
| `review-comments` | `review_comments`, `reply_to_comment` |
| `workflows` | `start_workflow`, `follow_run` |

When a host does not have a capability, each of its operations returns a `Degradation` through `degrade()`, which
names the operation, the reason, what is done instead, and whether the feature is off. The degradation is logged at
`WARNING`, so that a missing capability is reported and never silently dropped, as
[REQ-T05-07](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
states for the tools, and as the host degradations apply here.

## Signatures

The block is the class and each compared method of
[`host.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/extension/adapter/git/host.py), with its
decorators and docstrings left out and each body `...`.

```python
class GitHostAdapter(ABC):
    def __init__(
        self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None
    ) -> None: ...
    async def _push_branch(self, branch: str) -> Union[GitBranch, Degradation]: ...
    async def _delete_branch(self, name: str) -> Optional[Degradation]: ...
    async def _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]: ...
    async def _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]: ...
    async def _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]: ...
    async def _create_release(self, tag: str, notes: str) -> Optional[Degradation]: ...
    def ci_actor(self) -> Optional[str]: ...
    def describe(self) -> GitHostDescription: ...
    def claims_remote(self, host: str) -> bool: ...
    def ci_files(self, root: Path) -> List[Path]: ...
    def reserved_operations(self) -> List[str]: ...
    def agent_operations(self) -> List[str]: ...
    def long_lived_branches(self) -> List[str]: ...
    def check_caller(self, operation: str) -> None: ...
    def check_branch(self, operation: str, branch: str) -> None: ...
    def degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation: ...
    def issue_form_files(self) -> Union[List[PipelineFile], Degradation]: ...
    def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]: ...
    async def push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]: ...
    async def review_comments(
        self, number: int, since: Optional[datetime] = None
    ) -> Union[List[ReviewComment], Degradation]: ...
    async def reply_to_comment(
        self, number: int, comment: ReviewComment, body: str
    ) -> Union[ReviewComment, Degradation]: ...
    async def delete_branch(self, name: str) -> Optional[Degradation]: ...
    async def merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]: ...
    async def set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]: ...
    async def start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]: ...
    async def create_release(
        self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None
    ) -> Optional[Degradation]: ...
    async def release_assets(self, tag: str) -> Union[List[str], Degradation]: ...
    async def secret_exists(self, name: str) -> Union[bool, Degradation]: ...
    async def check_access(self) -> Union[GitAccess, Degradation]: ...
    async def current_account(self) -> Union[GitAccount, Degradation]: ...
    async def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]: ...
    async def list_branches(self) -> Union[List[GitBranch], Degradation]: ...
    async def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]: ...
    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]: ...
    async def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]: ...
    async def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]: ...
    async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]: ...
    async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]: ...
    async def enable_automerge(self, number: int) -> Optional[Degradation]: ...
    async def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]: ...
    async def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]: ...
    async def approvals(self, number: int) -> Union[List[Approval], Degradation]: ...
    async def milestones(self) -> Union[List[str], Degradation]: ...
    async def close_milestone(self, name: str) -> Optional[Degradation]: ...
    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]: ...
    async def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]: ...
```

## Models

The operations take and return these Pydantic models, each in the module named beside it.

| Model | Module |
| --- | --- |
| `GitHostDescription` | `hscaffold.model.extension.adapter.git.description.description` |
| `GitAccess` | `hscaffold.model.extension.adapter.git.access.access` |
| `GitAccount` | `hscaffold.model.extension.adapter.git.account.account` |
| `GitBranch` | `hscaffold.model.extension.adapter.git.branch.branch` |
| `Degradation` | `hscaffold.model.extension.adapter.git.degradation.degradation` |
| `PullRequest` | `hscaffold.model.extension.adapter.git.pull.request.request` |
| `Approval` | `hscaffold.model.extension.adapter.git.approval.approval` |
| `BranchProtection` | `hscaffold.model.extension.adapter.git.protection.protection` |
| `CheckRun` | `hscaffold.model.extension.adapter.git.run.check.run` |
| `WorkflowRun` | `hscaffold.model.extension.adapter.git.run.workflow.run` |
| `GitIssue` | `hscaffold.model.extension.adapter.git.issue.issue` |
| `PipelineFile` | `hscaffold.model.extension.adapter.git.pipeline.file.file` |
| `ReviewComment` | `hscaffold.model.extension.adapter.git.review.comment.comment` |

## Errors

The operations raise these `SE` errors. The refusals of the guards are `SEGitHostReservedError`, and the failures of a
host call are `SEGitHostUnreachableError` and `SEGitHostRefusedError`, all under the base `SEGitHostError`. A failed Git
invocation is `SEGitError`.

| Error | Module |
| --- | --- |
| `SEGitHostError` | `hscaffold.model.extension.adapter.git.exception.git_host_errors` |
| `SEGitHostReservedError` | `hscaffold.model.extension.adapter.git.exception.git_host_errors` |
| `SEGitHostRefusedError` | `hscaffold.model.extension.adapter.git.exception.git_host_errors` |
| `SEGitHostUnreachableError` | `hscaffold.model.extension.adapter.git.exception.git_host_errors` |
| `SEGitError` | `hscaffold.core.git.exception.git_errors` |

## Registration

An adapter is found through the entry-point group `hscaffold.git_hosts` (`RegistryKind.GIT_HOST.group`), with no change
to the engine, as [REQ-T01-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
states. The package declares its adapter in its own `pyproject.toml`:

```toml
[project.entry-points."hscaffold.git_hosts"]
my-host = "my_package.host:MyGitHostAdapter"
```

The class subclasses `GitHostAdapter`, sets `ID` and `CAPABILITIES`, and keeps `INTERFACE_VERSION` at `"2"`. Each
operation it implements is an `async def`, so the engine can await it. An operation its host cannot do is not written:
the interface answers with its `degrade()` result for any capability the adapter does not declare.

```python
class MyGitHostAdapter(GitHostAdapter):
    ID = "my-host"
    CAPABILITIES = frozenset({GitHostCapability.CHECK_STATUS})

    async def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]: ...
```

## Contract tests

The contract tests of the interface are in
[`tests/contract/git/host/`](https://github.com/gpbcom/harness-scaffold/tree/develop/tests/contract/git/host/). They check
each adapter against the contract, the failures it raises and its registration under the group:

- [`test_contract.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/tests/contract/git/host/test_contract.py)
  checks the operations, the capabilities and the degradations of every adapter;
- [`test_failures.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/tests/contract/git/host/test_failures.py)
  checks the `SE` errors of the table above, and the refusals of the reserved operations and long-lived branches;
- [`test_registration.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/tests/contract/git/host/test_registration.py)
  checks that an adapter declared in the group is listed and loaded.

Run them from the repository root, one folder at a time:

```bash
uv run pytest tests/contract/git/host -n 2
```

## Related pages

- [Language pack interface](language-pack.md), the other interface of the engine's extensions.
- [GitHub adapter](../adapters/github.md) and [GitLab adapter](../adapters/gitlab.md), the Git host adapters documented so far.
