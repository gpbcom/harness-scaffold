# 🦊 GitLab adapter

The GitLab adapter is the Git host adapter of Harness-Scaffold for GitLab, on gitlab.com or a self-managed instance. It
implements the Git host interface of
[I-T03-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) on the
GitLab REST API, as [REQ-T03-03](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md)
states. Its code is in `src/hscaffold/extension/adapter/git/gitlab/`, and its least-privilege token scopes are listed below, as
[REQ-T08-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
asks.

Its operations are coroutines: the engine awaits each one, and the adapter awaits its HTTP client, as
[the Git host interface](../interfaces/git-host.md) states.

## What the adapter does

GitLab names its objects differently from GitHub, and the adapter hides the difference behind the interface:

| Harness-Scaffold concept | GitLab object |
| --- | --- |
| Pull request | Merge request |
| Automerge | Merge when the pipeline succeeds, set on the merge request |
| Check of a pull request | Job of the latest pipeline of the merge request, branch or commit |
| Branch protection | Protected branch, with the approval rules and push rules of the project |
| Issue form | Markdown issue template, with no form fields |

The adapter opens, reads and lists merge requests, reads and answers their comments, applies labels, sets automerge, reads the jobs of the latest
pipeline as checks, and reads and writes the protection of a branch. Pushes go through Git, and the branch deletions
and the merges go through the REST API.

It works with gitlab.com and with a self-managed instance: the same calls go to the address of the instance.

## CI pipeline

The adapter writes one managed file, `.gitlab-ci.yml`, at the root of the project, as
[REQ-T03-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)
asks. Its template is `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/ci.yml`, and `pipeline_files` gives the
file with no call to GitLab and never degrades. The engine fills the template with one job per language pack, through
`PipelineRender`, and records the file and its hash in the manifest.

```mermaid
flowchart LR
    Template[pipeline/ci.yml] --> Render[PipelineRender]
    Packs[Language packs with CI steps] --> Render
    Render --> File[.gitlab-ci.yml]
    File --> Manifest[Manifest with hash]
    Manifest --> Doctor[hscaffold doctor --drift-only]
```

**When it runs.** The file has one stage, `checks`, and its jobs run in two cases only:

- on a merge request event, when GitLab's pipeline source is `merge_request_event`;
- on a push to the main branch or to the development branch of `harness.yaml`.

**The jobs.** Each language pack that gives CI steps has one job, whose id is the pack's id (`python`, `typescript`). When
a pack has several folders, the second and later ones get the id followed by their position, such as `python-2`. A job
runs the steps of its pack in order, each one in the folder of the pack, and sets up the tools it needs:

| Pack | Image of the job | Tools set up by the job | Steps |
| --- | --- | --- | --- |
| `python`, with the `uv` toolchain | `python:<version>` | `uv`, installed with `pip` | `install`, `lint`, `typecheck` and `test` of the toolchain, such as `uv sync` and `uv run pytest` |
| `python`, with the `poetry` toolchain | `python:<version>` | `poetry`, installed with `pip` | The same four steps, run with `poetry` |
| `typescript` | `node:<version>` | `pnpm`, installed with `npm` | `install`, then the `lint`, `typecheck` and `test` checks, run with `pnpm` |

The image is the one of the first tool of the job that has an image, and `buildpack-deps:bookworm` when none has one. The
versions come from the pack, not from this page.

**Managed, not edited.** The file is a managed file of [D15](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md),
rewritten by `upgrade`. A hand edit is drift: `hscaffold doctor --drift-only` flags it, as
[REQ-T03-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) asks.
To change the pipeline, write an override in the configuration and the overrides folder, which is merged into the file
on each render, and never edit `.gitlab-ci.yml` itself.

The release job is rendered from `templates/adapter/git/gitlab/pipeline/release.yml`, as the last stage of the pipeline. It
waits for the jobs the pipeline has, through `needs`, and it runs only when the pipeline gets a `version` variable, which
`hscaffold release` sets when the person starts it. It runs `hscaffold release "$version" --local`, pushes `release/<version>`,
opens a merge request to the main branch with the `automerge` label, waits for its merge, creates the tag and the release,
then opens the merge request that brings the main branch back into the development branch. Only the person starts it, through
`hscaffold release`, never an agent ([REQ-T08-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

**The rebase job.** When `git.rebase-after-merge` is true, which is false by default, the pipeline gets a `rebase` job,
rendered from `templates/adapter/git/gitlab/pipeline/rebase.yml`, in the `.post` stage on the `python:3.13-slim` image. It
runs only on a push to the development branch. It lists the open merge requests whose target is that branch, and for each
one it asks GitLab to rebase it with `PUT /merge_requests/:iid/rebase`, authenticated by the `REBASE_TOKEN` CI/CD variable.
A merge request that is up to date is skipped. A merge request that has conflicts, or that GitLab refuses to rebase, is
commented on with a request to rebase it by hand: the job never forces a branch
([REQ-T03-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md),
[D47](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md),
[BR-F6-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)).
Bitbucket and plain Git have no such job: their pipeline render reports the lack through `PipelineRender.rebase_lack`.

**Not in it yet.** These are Proposed in the specifications and are not rendered:

- the run only for what changed;
- the safeguards of projects with images, an API or front ends, of [REQ-T03-08](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md);
- the names of the secrets the pipeline reads, which are the GitLab variables of the project.

## Configuration

| Key | Value | Use |
| --- | --- | --- |
| `git.host` | `gitlab` | Selects this adapter. Proposed. |
| `git.site` | The address of the instance, such as `https://gitlab.com` | Where the calls go. Proposed. |
| `git.repository` | The project path, such as `group/name` | The project the calls act on. Proposed. |

The REST calls go below the site, to its `/api/v4` path. A project is named by its path, percent-encoded in the
address. The trailing slash of the site is ignored.

## Credential

The adapter reads the token `gitlab` of the credential store, which holds it in the operating system keyring
([D19](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)).

- Set it with `hscaffold credentials set gitlab`.
- The environment variable `HSCAFFOLD_GITLAB_TOKEN` overrides the keyring when it is set.
- The same token serves the GitLab project-management adapter of
  [REQ-T04-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md),
  so one token needs the scopes of both adapters.
- The token is never written to a configuration file or to a log, and never appears in an answer or an error
  ([REQ-T08-03](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

### One token for both adapters

The GitLab Git host adapter and the GitLab issues and boards adapter read the same `gitlab` token. Both need the scope
`api`, and the issues and boards adapter needs no other, so the one token holds `api` for both. Its per-feature table is
in [gitlab-issues.md](gitlab-issues.md).

## Merge request fields, comments and leases

The adapter reads three fields of a merge request beside its checks and approvals:

| Field | Read from | How it is read |
| --- | --- | --- |
| `head_commit` | `GET /projects/{id}/merge_requests/{iid}` | The `sha` of the merge request, so a lease can name the commit read. `None` when GitLab gives none. |
| `mergeable` | `GET /projects/{id}/merge_requests/{iid}` | `True` when `detailed_merge_status` is `mergeable`, `False` for any other status, and `None` while GitLab is still checking (`checking`, `unchecked`, `preparing`) or gives none. |
| `review_state` | The approval system notes of the merge request | `APPROVED` while an approval stands, else `NONE`. GitLab has no request for changes, so `CHANGES_REQUESTED` never comes from it. |

`review_comments(number, since)` returns a list of `ReviewComment` models, read from the discussions of the merge request with
`GET /projects/{id}/merge_requests/{iid}/discussions`, every page. Each note that is not a system note is a comment, and
its thread is the id of its discussion. When `since` is given, the comments are kept by their posting or change time, as
on GitHub. They are sorted by posting date, then by id.

`reply_to_comment(number, comment, body)` posts the answer as a note of the discussion of the comment, with
`POST /projects/{id}/merge_requests/{iid}/discussions/{discussion}/notes`. The adapter never resolves a discussion: no
call sets its `resolved` state. The answer returns with the thread of the comment it answers.

`push_branch(branch, lease)` pushes through Git from the working folder of the process, the same way a branch push does.
The lease is checked first: the commit it names must be an ancestor of the branch, else nothing is pushed. The push then
uses `--force-with-lease` on that one reference, so a remote branch that has moved is refused and nothing is
overwritten, and a rewrite of its history is refused too. The refusal messages are those of
[the Git host interface](../interfaces/git-host.md#leases).

The token scope is unchanged: `api` already covers the merge request reads and the Git push, and the comment reads and
answers use the same scope.

## Token scopes

The adapter declares `NEEDED_SCOPES = ("api",)`. The scope `api` is the one GitLab scope that covers the write calls
of the adapter: opening and merging merge requests, setting protected branches, and deleting branches. A token with
`read_api` can read every feature below, but it cannot change any of them, so the engine cannot work with it.

| Feature | Scope | Project role | Why |
| --- | --- | --- | --- |
| Pull requests (merge requests): open, read, list, merge | `api` | Developer | Opening, reading and merging the merge requests of the tickets. |
| Labels: ensure, apply to a merge request | `api` | Developer | Labelling the merge requests, such as the automerge label. |
| Automerge: merge when the pipeline succeeds | `api` | Developer | Setting `merge_when_pipeline_succeeds` on a merge request. |
| Check status: jobs of the latest pipeline | `api` | Reporter | Reading the pipelines and jobs of a merge request, branch or commit. |
| Branch protection: read | `api` | Maintainer | Reading the protected branch and the project's approval and push rules. |
| Branch protection: set | `api` | Maintainer | Writing the protected branch. GitLab keeps this to maintainers. A protected branch is read, then changed in place with a `PATCH` of the force push rule, so its access levels and code owner approval are kept. An unprotected branch is protected with a `POST`. The protection is never deleted. |
| Issues: create, milestones | `api` | Reporter | Creating issues and reading or closing milestones. |
| Workflows: start a pipeline, follow it | `api` | Developer | Creating a pipeline and reading its status. |
| Releases: create | `api` | Developer | Creating a release for a tag. |
| Accounts: current account, find an account, approvals | `api` | Reporter | Reading the account of the token, other accounts and the approvals of a merge request. |

The project role is the least role assumed for the feature, on the project named by `git.repository`. Read-only
features need a role of Reporter or above. The roles are the engine's reading of GitLab's default permissions, and
they are not yet confirmed against a recorded API.

The scope list is checked against the adapter's declaration by a test, so a change to `NEEDED_SCOPES` changes this
page.

## What `hscaffold doctor` reports

`hscaffold doctor` calls `check_access` once: it reads the account of the token and the scopes of the token from the
GitLab API, and compares them with `NEEDED_SCOPES`. Its lines are in the Git host section, under the subject `gitlab`:

- **OK:** `account <login>, every needed scope held`.
- **WARN, missing:** `missing scopes: <names>`, a needed scope the token does not hold. The feature that needs it is
  refused until the scope is added.
- **INFO, in excess:** `scopes in excess: <names>`, a scope the token holds and the adapter does not need, reported so
  that the person can remove it.
- **INFO, not read:** `not read: <reason> <instead>`, when GitLab did not give the scopes. `doctor` guesses nothing.
- **FAIL:** GitLab refused the token (401). The token itself is never printed.

## Degradations

A degradation is a result the adapter returns in place of the answer, when GitLab cannot give it or lacks the
feature. The adapter makes no network call for a degradation that it always has. Each degradation below is reported
with its reason and the step a person takes instead.

| Operation | When it degrades | What a person does instead |
| --- | --- | --- |
| `check_access` | GitLab does not give the scopes of the token, because the token cannot read its own scopes. | Give the `gitlab` token the scope `api`, and check the scopes on GitLab. |
| `delete_branch` | GitLab refuses to delete the branch. The branch is already gone, and that is not a degradation. | Delete the branch on GitLab by hand. |
| `enable_automerge` | GitLab refuses to merge the merge request when its pipeline succeeds. | Merge the merge request by hand once its pipeline succeeds. |
| `issue_form_files` | Always: GitLab issue templates are Markdown and have no form fields. The Markdown templates in `.gitlab/issue_templates/` stand in, and the fields of the form are lost. | Keep the Markdown templates, and check the fields by hand. |
| `read_branch_protection` | The token may not read the protection, or GitLab refuses the read. A branch that is not protected is no degradation. | Read the protection in the project's settings on GitLab. |
| `set_branch_protection` | GitLab does not set the required checks, the required approvals or the signed commits of a protected branch. The force push rule is set, and the branch's other settings are kept. | Set them in the project's merge request approvals and push rules on GitLab. |

### Notes of `read_branch_protection`

The protection the adapter returns carries the same fields as GitHub's: required checks, required approvals, force
push and signed commits. Each field GitLab lacks is reported in the notes of the protection, and the person reads it
there:

- **Required checks:** GitLab names no required checks. When a pipeline must succeed before a merge, the note says the
  whole pipeline must succeed instead. When no pipeline is required, the note says so.
- **Required approvals:** when GitLab gives no approval rules for the project, the note says so. The approvals are
  then read in the project's merge request settings.
- **Signed commits:** when GitLab gives no push rule for the project, the note says so. The signed commits are then
  read in the project's push rules on GitLab.
- **Not protected:** a branch that is not protected gets a note that says it is not protected on GitLab.

## Tests

The contract tests replay a recorded GitLab API. The page is checked by
`tests/contract/git/host/gitlab/test_documentation.py`, which fails when a scope of `NEEDED_SCOPES` or an operation of
`DEGRADED_OPERATIONS` is missing from this page.

## Open questions

None for this page. The configuration keys and the project role of each feature are Proposed in the specifications.
