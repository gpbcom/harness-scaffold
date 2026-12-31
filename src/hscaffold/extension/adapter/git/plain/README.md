<p align="center">
  <h1 align="center">🌱 <code>plain/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The plain Git adapter</b> is the Git host of a repository with no hosting service: <b>plain Git</b> only, with
  every hosting feature <b>off</b>. It pushes branches to a remote when there is one, tells whether a branch is merged
  into its base from Git alone, and tells a person in plain words what to do by hand wherever a host would have acted.
  It opens no connection other than to the Git remote, and only pushing, deleting and listing the branches of a remote
  reach it, so the harness keeps working on a laptop, in a private network or in a repository that has no host at all.
</p>

> [!NOTE]
> **Status:** the plain adapter exists, built by ticket `T4.06`, with its Git calls, its degradations and its contract
> suite. Its registration as `plain` is in the `hscaffold.git_hosts` group of `pyproject.toml`. The other Git hosts
> (GitHub, GitLab and Bitbucket) come with their own tickets of phase P4 on the
> [roadmap](../../../../../../docs/specs/00-vision/roadmap/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🧾 Operations](#-operations)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The plain adapter implements `GitHostAdapter`, the interface every Git host adapter of the engine implements, for a
repository whose host offers no feature the harness can use. It is the answer for a team that keeps its code in Git
without GitHub, GitLab or Bitbucket, and for a repository that has no remote yet. The adapter is one of the Git host
adapters of [`adapter/git/`](../README.md), and the engine loads it by its registered name, `plain`, from the
`hscaffold.git_hosts` entry-point group. It sits in the layout of
[the repository layout](../../../../../../docs/specs/03-technical/repository-layout.md): the engine calls it through `GitHostAdapter`, and it calls the engine's `GitCommandFactory` to run Git.

| Delivers | Specification |
| --- | --- |
| Plain Git with the hosting features off, and a manual instruction wherever a host would act | [REQ-T03-05](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md) |
| The interface every Git host adapter implements | [I-T03-01](../../../../../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) |
| The choice of the Git hosts of the first release, the plain one among them | [D5](../../../../../../docs/specs/06-decisions/product/d5-git-hosts-of-the-first-release.md) |
| Publishing a branch, with its automerge pull request, where the host has one | [UC-F6-04](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md) |
| Verifying a ticket, its branch merged into the development branch | [UC-F5-05](../../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) |
| The CI pipeline of each host, which the plain adapter does not have | [REQ-T03-06](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) |

## 💼 Business logic

- **Git without a host still works (REQ-T03-05).** A team with no hosting service keeps its branches, its merges and
  its history in Git. The harness pushes what can be pushed and never fails because a host feature is missing.
- **Every hosting feature is off, and says so.** Each hosting operation answers a `Degradation` with `off` set, naming
  the feature it belongs to, so the caller can tell a feature that is off from one that failed. The feature is
  reported once per feature on an adapter instance, at `INFO`, and at `DEBUG` after that.
- **A person does the merge.** Where a host would open or merge a pull request, the adapter gives the steps to type:
  switch to the development branch, merge the feature branch with `--no-ff`, then push (`merge_instructions`).
- **A branch is done when Git says it is merged (UC-F5-05).** `is_merged` checks that the branch is an ancestor of its
  base, using Git alone, so verifying a ticket never needs a host.
- **The base is the development branch, or else the main branch (UC-F6-04).** `base_branch` takes the development
  branch when the repository has it, locally or on the remote, and the main branch otherwise. A repository with
  neither is refused.

- **The account is the one the person states, never Git's.** The `account/` folder (`PlainAccount`) gives the handle stated once with `hscaffold whoami --set <handle>`, kept in the personal settings, matched to a person of `team.people` in `harness.yaml`. `git config` is never read for it: until a handle is stated, `current_account` answers an off degradation that says how to state it ([REQ-T03-07](../../../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md), [E-F9-05](../../../../../../docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    caller[Engine caller] --> adapter[PlainGitAdapter]
    adapter -->|off answers| degradation[Degradation, off]
    adapter --> repository[PlainRepository]
    repository --> factory[GitCommandFactory]
    factory -->|await, no shell| git[Git executable]
    git --> local[(Local repository)]
    git -->|push and delete| remote[(Remote, when there is one)]
    repository -->|refusal| error[SEGitHostRefusedError]
```

1. **The adapter is registered.** The `plain` entry of the `hscaffold.git_hosts` group in
   [`pyproject.toml`](../../../../../../pyproject.toml) names [`PlainGitAdapter`](plain.py), so the registry loads it by
   the `git.host` value `plain`.
2. **A hosting operation is answered off.** Every method of [`plain.py`](plain.py) that a host would perform, such as
   `open_pull_request`, `find_pull_request` or `check_status`, returns the degradation built by
   `off`. `feature` names the hosting feature, and the `instead` text, `INSTEAD` by default, says what to do by hand.
3. **A push goes to the remote, when there is one.** `_push_branch` asks [`PlainRepository`](repository/repository.py)
   for the remote, named `origin` when several exist. Without one, it answers the degradation with `NO_REMOTE` and
   `ADD_REMOTE`, and raises nothing. With one, it pushes the branch and returns it as a `GitBranch`.
4. **A branch name is resolved.** `_resolve` looks for the branch as a local reference, then as its remote one, and
   `_require` refuses a name found in neither place with `SEGitHostNotFoundError`.
5. **The base branch is chosen.** `base_branch` tests the development branch, then the main branch, from
   [`config`](../../../../model/core/config/git/config.py) names, and raises when neither exists.
6. **Merged is an ancestry test.** `is_merged` resolves the branch and its base, then asks
   `PlainRepository.is_ancestor` whether the branch's commit is an ancestor of the base's commit.
7. **Git runs without a shell.** [`PlainRepository`](repository/repository.py) builds each Git invocation with
   `GitCommandFactory`, one list item per argument, a timeout of `GIT_TIMEOUT_S` seconds, and awaits it in the
   repository folder, as every operation of the repository is a coroutine. It lists branches (`branches`), reads the remote (`remote`), checks references (`has_ref`,
   `commit_of`), pushes (`push`), deletes (`delete`) and tests ancestry (`is_ancestor`).
8. **A refusal is an error.** When Git refuses a push or a delete, `_refuse` logs at `ERROR` the operation, the branch
   and the remote, then raises `SEGitHostRefusedError`. It is that error which quotes the first line of Git's output,
   with the fix to try again. Only the name of the remote is logged, never its address.

## 🧾 Operations

`PlainGitAdapter` implements the 29 operations of [`GitHostAdapter.OPERATIONS`](../host.py) with `CAPABILITIES` empty:
`describe` therefore lists no capability. Its only real calls are Git commands, run by
[`PlainRepository`](repository/repository.py) in the working folder (`root`, the current folder by default), each
limited to 120 seconds. It opens no network connection of its own, and has no credential, no paging and no retry: a
Git command that cannot run or times out raises `SEGitHostUnreachableError`.

Every "off" answer is a `Degradation` with `off=True`, built by `off`. Its reason reads "The hosting feature `<feature>`
is off: the Git host is plain Git." The feature is the capability value of the operation (`accounts`, `automerge`,
`branch-protection`, `check-status`, `issue-forms`, `labels`, `pipeline`, `pull-requests`, `workflows`), or for the
operations no capability holds, `merge_pull_request` gives `pull-requests`, `check_access` gives `accounts`,
`milestones` and `close_milestone` give `milestones`, `create_release` gives `releases`. The first time a feature is
reported it is remembered in `reported_features`, and the next answers for it are logged at a lower level.

| Operation | What it does | Real command | Returns | Raises or degrades |
| --- | --- | --- | --- | --- |
| `describe` | Names the adapter | none | `GitHostDescription`, no capability | nothing |
| `check_access` | Would check a token | none | off (`accounts`) | always off |
| `current_account` | Would read an account | none | off (`accounts`) | always off |
| `find_account` | Would look an account up | none | off (`accounts`) | always off |
| `push_branch` | Pushes a branch to the remote. With a lease, the push goes through the repository: `git merge-base --is-ancestor <lease> <branch>`, then `git push --force-with-lease=refs/heads/<branch>:<lease>`, so a remote branch that moved is refused and never rewritten | `git remote`, `git check-ref-format refs/heads/<branch>`, `git push --set-upstream <remote> refs/heads/<branch>:refs/heads/<branch>`, `git rev-parse --verify --quiet refs/heads/<branch>^{commit}` | `GitBranch` with the commit | `SEGitHostReservedError` on a long-lived branch. A `Degradation` ("add a remote with `git remote add origin <address>`") when there is no remote. `SEGitHostRefusedError` with Git's first line when the name is invalid or Git refuses |
| `list_branches` | Lists the branches | `git ls-remote --heads <remote>`, or `git for-each-ref refs/heads/` with no remote | `List[GitBranch]` sorted by name | When the remote cannot be listed, the local branches are given instead |
| `delete_branch` | Deletes a remote branch | `git check-ref-format`, `git ls-remote --heads <remote>`, `git push <remote> --delete refs/heads/<branch>` | `None` | `SEGitHostReservedError` on a long-lived branch. A `Degradation` ("delete the local branch with `git branch -d <name>`") with no remote. `SEGitHostRefusedError` when the remote has no such branch or Git refuses |
| `find_pull_request` | Would find a pull request | none | off (`pull-requests`) with the hand merge instructions | always off |
| `open_pull_request` | Would open a pull request | none | off (`pull-requests`) with the instructions: a person runs `git switch <development>`, `git merge --no-ff <branch>`, `git push` | always off |
| `get_pull_request` | Would read a pull request | none | off (`pull-requests`) | always off |
| `list_pull_requests` | Would list pull requests | none | off (`pull-requests`) | always off |
| `ensure_label` | Would create a label | none | off (`labels`) | always off |
| `label_pull_request` | Would label a pull request | none | off (`labels`) | always off |
| `enable_automerge` | Would turn automerge on | none | off (`automerge`) | always off |
| `merge_pull_request` | Would merge a pull request | none | off (`pull-requests`) | always off, after the reserved check that refuses an agent |
| `check_status` | Would read the checks | none | off (`check-status`) | always off |
| `read_branch_protection` | Would read the protection | none | off (`branch-protection`) | always off |
| `set_branch_protection` | Would write the protection | none | off (`branch-protection`) | always off, after the reserved check |
| `approvals` | Would list approvals | none | off (`accounts`) | always off |
| `review_comments` | Would read the review comments of a pull request | none | off (`review-comments`) | always off |
| `reply_to_comment` | Would answer a review comment | none | off (`review-comments`) | always off |
| `milestones` | Would list milestones | none | off (`milestones`) | always off |
| `close_milestone` | Would close a milestone | none | off (`milestones`) | always off |
| `create_issue` | Would create an issue | none | off (`issue-forms`) | always off |
| `issue_form_files` | Would list the issue forms | none | off (`issue-forms`) | always off |
| `pipeline_files` | Would list the pipeline files | none | off (`pipeline`) | always off |
| `start_workflow` | Would start a workflow | none | off (`workflows`) | always off, after the reserved check |
| `follow_run` | Would read a run | none | off (`workflows`) | always off |
| `create_release` | Would create a release | none | off (`releases`) | always off, after the reserved check |

The adapter has five public methods of its own beyond the interface:

| Method | What it does |
| --- | --- |
| `feature` | Gives the hosting feature an operation belongs to, as above |
| `off` | Builds the `Degradation` of an operation, with `instead` or the default "Do it by hand: plain Git has no hosting features." |
| `merge_instructions` | Gives the sentence that tells a person to merge a branch into the development branch by hand |
| `base_branch` | Gives the development branch, else the main branch, whichever exists locally or on the remote. `SEGitHostNotFoundError` when neither does |
| `is_merged` | Tells whether a branch is merged into a base (the base branch by default): `git merge-base --is-ancestor <branch> <base>`, each name resolved locally, then as `<remote>/<name>`. `SEGitHostNotFoundError` when a name is found in neither place or Git cannot compare them |

`PlainRepository` has `remote` (`origin` when it exists, else the first remote by name, else none; `SEGitHostNotFoundError`
when the folder is not a Git repository), `has_ref`, `commit_of` (`SEGitHostNotFoundError` when the reference is missing),
`branches`, `push`, `delete` and `is_ancestor`, as used above.

## 📦 Releases and secrets

Plain Git has no host, so it creates no release and attaches no file. `create_release` and its file attachment answer
an `off` degradation, after the reserved check that refuses an agent, and `release_assets` and `secret_exists` answer
the same `off` degradation, so no CI secret is read. The person publishes the release and its files on their own host
(see [the Git host interface page](../../../../../../docs/technical/interfaces/git-host.md#releases-files-and-secrets)).

## 🕸️ Code graph

![graphify graph of src/hscaffold/extension/adapter/git/plain](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its labelled nodes include `PlainGitAdapter` and
`PlainRepository`.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/git/plain
```

## 📁 Structure

```text
src/hscaffold/extension/adapter/git/plain/
├── README.md          # This page
├── __init__.py        # The package of the plain adapter
├── plain.py           # PlainGitAdapter: plain Git, every hosting feature off
└── repository/
    ├── __init__.py    # The package of the Git calls
    └── repository.py  # PlainRepository: the Git calls, through GitCommandFactory
```

## 🚀 Usage

A repository chooses the plain adapter in its harness configuration:

```yaml
git:
  host: plain
```

A person who must merge a branch by hand types the steps the adapter gives:

```bash
git switch develop
git merge --no-ff feature/my-branch
git push
```

## ✅ Testing

The tests of the adapter are in [`tests/contract/git/host/plain/`](../../../../../../tests/contract/git/host/plain/). They
run offline, on a local bare repository that stands in for the remote: the `offline` fixture makes any socket connection
an error, so a test that reaches for the network fails. The suite runs on the three systems of the CI matrix, with
[`tests/contract/README.md`](../../../../../../tests/contract/README.md) describing its fixtures and its files.

The unit tests of the engine's side of the adapter are in [`tests/extension/adapter/git/plain/`](../../../../../../tests/extension/adapter/git/plain/):
`test_plain.py` (`TestPlainGitAdapter`) for [`plain.py`](plain.py), and [`repository/`](../../../../../../tests/extension/adapter/git/plain/repository/)
for [`PlainRepository`](repository/repository.py).

```bash
uv run pytest tests/contract/git/host/plain tests/extension/adapter/git/plain -n 2
```

## 📖 Related documentation

- [Git host adapters (T3)](../../../../../../docs/specs/03-technical/t03-git-host-adapters/README.md), the specification
  of the adapters, their interface and their requirements.
- [The Git host adapter interface](../../../../../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md).
- [The Git hosts of the first release (D5)](../../../../../../docs/specs/06-decisions/product/d5-git-hosts-of-the-first-release.md).
- [The contract suite](../../../../../../tests/contract/README.md), which every Git host adapter passes.
