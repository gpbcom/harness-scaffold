🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🌿 [T3 Git host adapters](../README.md) › 🔌 [Interfaces](README.md) › 🔌 I-T03-01 Git host adapter interface

# 🔌 I-T03-01 Git host adapter interface

**Status:** ✅ specified

## 🧭 Purpose

What a Git host gives the engine: branches, pull requests, labels, automerge, check status, branch protection, issue forms, the CI pipeline, workflows, releases and the account behind a credential. The engine calls it from the tickets, the board, GitFlow, the release and the adoption ([F5](../../../02-functional/f05-tickets/README.md), [F6](../../../02-functional/f06-board-gitflow-and-release/README.md), [F2](../../../02-functional/f02-project-adoption/README.md), [F9](../../../02-functional/f09-team-collaboration/README.md)). One adapter implements it per host: GitHub, GitLab, Bitbucket and plain Git ([D5](../../../06-decisions/product/d5-git-hosts-of-the-first-release.md)). Operations marked (reserved) are the ones only a person may make ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)): an agent's role never calls them.

## <a id="operations"></a>🕹️ Operations

| Operation | Inputs | Output | Errors |
| --- | --- | --- | --- |
| `describe()` | None | The host id, the interface version and the capabilities it has: `pull-requests`, `labels`, `automerge`, `check-status`, `branch-protection`, `issue-forms`, `pipeline`, `workflows`, `accounts`, `review-comments` (Proposed) | None |
| `check_access()` | None | The account, the scopes the token has and the ones the adapter needs, for `doctor` ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)) | Credential missing or refused: names the credential |
| `current_account()` | None | The account behind the credential: login, display name, kind (person or automation) | As `check_access` |
| `find_account(handle)` | A login | The account, or none | Host unreachable |
| `push_branch(branch, lease)` | A short-lived branch, and optionally the commit the remote branch must still be at (a push with a lease, Proposed). The lease only guards against a branch that moved: a push never rewrites the remote branch's history ([UC-F5-13](../../../02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md)) | The branch on the remote, upstream set | Remote refuses, no rights, no network, the branch moved (lease refused: nothing overwritten) |
| `list_branches()` | None | The host's branches with their last commit | Host unreachable: the local ones only, reported ([UC-F6-05](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md)) |
| `delete_branch(name)` | A branch that is not long-lived | The branch is gone on the host | Refused: kept and reported |
| `delete_branch(name)` (reserved) | A long-lived branch | Never called by the engine's commands; refused by every adapter | Always refused |
| `find_pull_request(branch)` | A branch | The open pull request, or none | None |
| `open_pull_request(branch, base, title, body, draft)` | A pushed branch, its base, a title and a body | The pull request: number, address, state | Nothing to compare, a protection rule: the host's reason quoted |
| `get_pull_request(id)` | A number | The pull request with its state (open, merged, closed), its labels and its checks | Not found |
| `list_pull_requests(state)` | A state | The pull requests, for the start rule and the board ([UC-F9-04](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md)) | Host unreachable |
| `ensure_label(name, colour)` | A label | The label exists | Refused |
| `label_pull_request(id, label)` | A number and a label | The label is on the pull request | Label cannot be applied: the pull request will not merge by itself |
| `enable_automerge(id)` | A number | The host's own mechanism is on, or a degradation that names what stands in | Refused: reported |
| `merge_pull_request(id)` (reserved) | A number | The pull request is merged | Checks not green, approvals missing |
| `check_status(ref)` | A branch, a commit or a pull request | The checks, each judged by its latest run: name, state, address | None |
| `read_branch_protection(branch)` | A branch | Required checks, required approvals, force-push rule, signed commits, and notes | Not allowed to read: reported, not fatal ([UC-F2-04](../../../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md)) |
| `set_branch_protection(branch, rules)` (reserved) | A branch and rules | The protection is set | Not allowed |
| `approvals(id)` | A pull request | Each approval with its account and time ([REQ-T03-07](../../../03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)) | None |
| `review_comments(id, since)` (Proposed) | A pull request and a time | Each comment: id, author's login, body, file and line when inline, thread, time, edited ([UC-F6-08](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md)) | Not supported (plain Git): off |
| `reply_to_comment(id, comment, body)` (Proposed) | A pull request, a comment, a text the engine wrote | The answer is posted in the comment's thread; the thread is never resolved ([UC-F6-09](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md)) | Refused: reported |
| `milestones()`, `close_milestone(name)` | A phase's name | The host's milestones; one is closed when its items are | Not supported: a degradation |
| `create_issue(title, body, labels)` | A title, a body, labels | The issue: number, address | Not supported (plain Git): off |
| `issue_form_files()` | None | The issue forms or templates the host reads, as managed files ([T7](../../../03-technical/t07-templates-and-managed-files/README.md)) | None |
| `pipeline_files(config)` | The validated configuration | The CI files of the host: GitHub Actions, `.gitlab-ci.yml` or `bitbucket-pipelines.yml`, none for plain Git, as managed files ([REQ-T03-06](../../../03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)) | None |
| `start_workflow(name, ref, inputs)` (reserved) | A workflow and an input such as a version | A run reference ([UC-F6-06](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md)) | No such workflow, missing release credential |
| `follow_run(run)` | A run reference | The run's state until it ends | The run fails: its state and address |
| `create_release(tag, notes, assets)` (reserved) | A tag, notes and, optionally, the release's built files (Proposed) | The host's release is published with the files attached: GitHub release assets, GitLab release links, Bitbucket Downloads; a host with none gives a degradation and attaches nothing ([BR-F6-11](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)) | Refused; an attachment refused: the release stays and the file is named |

Every operation that the host cannot do returns a `Degradation` value instead of raising: the operation, the reason, and what a person does instead. Plain Git returns `Off` for every hosting operation, once per run. The engine reports each degradation and never drops one.

## 🏷️ Data exchanged

| Model | Holds |
| --- | --- |
| `GitAccount` | Login, display name, kind (`person` or `automation`), never a token |
| `PullRequest` | Number, address, head, head commit, base, state, draft, labels, checks, approvals, review state, mergeable (Proposed) |
| `CheckRun` | Name, state (`pending`, `success`, `failure`), address, time of the latest run |
| `BranchProtection` | Branch, required checks, required approvals, force-push allowed, signed commits, notes |
| `PipelineFile` | Path, template, managed-file kind |
| `ReviewComment` | Id, author's login, body, path, line, thread, time, edited (Proposed). The body is untrusted text ([REQ-T08-08](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)) |
| `Degradation` | Operation, reason, what to do instead |

The models are the engine's, defined once. The pull request and the branch relate to [E-F6-02](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) and [E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md), the account to the people of [F9](../../../02-functional/f09-team-collaboration/README.md). The configuration is [I-T01-02](../../../03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): `git.host`, `git.main-branch`, `git.development-branch`, `git.automerge-label`, `git.site` and `git.repository`.

## <a id="errors"></a>🚨 Errors

| Error | Raised when | The engine reports |
| --- | --- | --- |
| `SEGitHostUnreachableError` | No network, DNS or timeout | The call is named, the command exits 1, a run goes on and the move is kept pending ([FL-F6-01](../../../02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md)) |
| `SEGitHostUnauthorizedError` | Credential missing, expired or without the scope | The adapter and the credential's name, `hscaffold credentials set`, never the value ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)) |
| `SEGitHostRefusedError` | The host refuses (protection rule, nothing to compare) | The host's reason quoted, the branch left as it is |
| `SEGitHostNotFoundError` | A pull request, branch or run that does not exist | The identifier and where it looked |
| `SEGitHostRateLimitedError` | The host rate-limits the calls | The adapter waits and retries within its limit, then raises |
| `SEGitHostReservedError` | An agent's role calls a reserved operation | The call is refused and logged ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)) |

An unsupported feature is not an error: it is a `Degradation` or `Off`. An error names the adapter, the operation and the cause, and logs before it is raised.

## 🪛 Implementations

First release: `github` ([REQ-T03-02](../../../03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md)), `gitlab` ([REQ-T03-03](../../../03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md)), `bitbucket` ([REQ-T03-04](../../../03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md)) and `plain` ([REQ-T03-05](../../../03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)), in `src/hscaffold/extension/adapter/git/<host>/`, each with its `templates/` folder. A new host (Azure DevOps, Gitea) is its own package, with an entry point in the group `hscaffold.git_hosts` ([I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)); its name is the value of `git.host`. It passes the contract suite and documents its token scopes ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)). The guide is [REQ-T11-05](../../../03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md).

## 🔖 Versioning

The interface has a version that an adapter declares in `describe()`. A new optional operation with a default (a degradation) keeps the version, so adapters written before it keep working. Removing or changing an operation raises the version, and the engine supports the current one and the one before ([I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)). The capability list lets the engine ask what a host has instead of testing its name. Version 2 makes every operation that calls the host or Git a coroutine ([D59](../../../06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), [REQ-T01-10](../../../03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md)).

## <a id="tests"></a>🧪 Tests

One contract suite in `tests/contract/git/` runs on every registered adapter: each operation exists; an unsupported one returns a `Degradation`; a reserved one raises `SEGitHostReservedError` for an agent's role; a token never appears in an answer, a log line or an error; a second `open_pull_request` for the same branch returns the first. GitHub, GitLab and Bitbucket run it against a recorded API, plain Git against a local bare repository. All run on Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬆️ [Up](README.md)
