# 🎫 T9.31: Pull request comments, answers and a lease push on every Git host

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.31](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates (sprints are ordering groups): every new epic starts, the Git host operations among them
- **Epic:** [E9.5 Claude Desktop and ChatGPT Desktop](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the desktop capabilities, the notification sink, the read-only MCP server, one plugin bundle with its setup skill, and the open pull requests babysat on a schedule, their simple comments fixed through the ticket flow and the person's code review

## 🔭 What it delivers

- The operation `review_comments(id, since)` on GitHub, GitLab and Bitbucket, returning each comment of a pull request with its id, author's login, body, file and line when inline, thread, time and whether it was edited, as [I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations) states.
- The operation `reply_to_comment(id, comment, body)`, which posts an answer in the comment's thread and never resolves the thread, as [I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations) states.
- A push with a lease: `push_branch` optionally takes the commit the remote branch must still be at, and never rewrites the remote branch's history, as [I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations) states.
- The `ReviewComment` model, and the new fields of `PullRequest` (head commit, review state, mergeable), as [I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) lists them under its data exchanged.
- Plain Git reporting the new hosting features off, as [REQ-T03-05](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md) states.
- The contract tests of the new operations on every adapter against recorded APIs, as [I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#tests) states.

## 📚 Features, use cases and business rules

- [📝 UC-F6-08: Babysit the open pull requests on a schedule](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md): the round reads each pull request's comments posted or changed since its last reading with `review_comments`.
- [📝 UC-F6-09: Fix a pull request's simple comments](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md): the fix is pushed without rewriting the history, "the push is refused if the remote branch moved since it was read (Proposed)", and each comment is answered with `reply_to_comment`, its thread never resolved.
- [📝 UC-F5-13: Fix a finished ticket on its open pull request](../../specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md): the fix-up commit reaches the same pull request without a rewrite of its history.
- [📏 BR-F6-01: Long-lived branches change only through pull requests](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md): a push with a lease stays refused on a long-lived branch.
- [📏 BR-F6-08: Only the comments of the team's people are acted on](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md): the author's login of each comment is what the rule sorts by.
- [📏 BR-F6-09: Every fix goes through the ticket flow, its tests and the QA fleet](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md): the rule of the fix that the lease push and the answers of this ticket serve.
- [🗃️ E-F6-04: Pull request watch](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-04-pull-request-watch.md): what the watch of T9.32 reads from the host, the comment's id, author, path, line and text among it.
- [📌 REQ-T03-01: One interface for every Git host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md): "every adapter must pass one contract test suite that fails by name on any operation it lacks".
- [📌 REQ-T03-05: Plain Git, with the hosting features off](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md): "every hosting call must answer that the feature is off, reported once, with what the person does instead".
- [📌 REQ-T08-03: No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md): an error names the credential and never its value.
- [📌 REQ-T08-04: Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): a push to a long-lived branch is refused to an agent.
- [📜 D60: Claude Desktop and ChatGPT Desktop](../../specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md): "The Git host interface gains two operations, to read a pull request's comments and to answer one".

## 🏗️ Technical pages it builds on

- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations): the new operations, their inputs, outputs and errors, and "a new optional operation with a default (a degradation) keeps the version".
- [🏗️ Git host interface](../../technical/interfaces/git-host.md#degradations): how a missing capability returns a `Degradation`, and the signatures of the class the new operations join.
- [🏗️ GitHub adapter](../../technical/adapters/github.md): the adapter's capabilities, credential and least-privilege scopes.
- [🏗️ GitLab adapter](../../technical/adapters/gitlab.md): the GitLab adapter the new operations are added to.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds operations of the Git host adapters and their models, and changes no front end.

## 📊 Budgets touched

- [🔒 Security](../../specs/05-non-functional/security.md#measure): secrets found in the output, the logs and the files of a DEBUG run of every command, 0; actions reserved to a person that an agent credential can take, 0.
- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): network calls without a time limit, 0; silent degradations of an adapter, 0.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): commands with a test that ran on all three systems, all.

## ☑️ Acceptance criteria

1. **Given** GitHub, GitLab or Bitbucket against its recorded API, **when** `review_comments` is called with a pull request and a time, **then** each comment comes back with its id, author's login, body, file and line when inline, thread, time and edited mark, as a `ReviewComment`. ([📏 BR-F6-08](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md), [📝 UC-F6-08](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md))
2. **Given** a review comment of a pull request, **when** `reply_to_comment` is called with a text, **then** the answer is posted in the comment's thread and the thread is not resolved, and a refusal of the host is reported. ([📏 BR-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md), [📝 UC-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md))
3. **Given** a short-lived branch whose remote moved since it was read, **when** `push_branch` is called with a lease on the old commit, **then** the push is refused, the refusal says the branch moved, and nothing is overwritten. ([📏 BR-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md), [📝 UC-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md))
4. **Given** a lease that matches the remote branch, **when** the branch holds new commits on top of it, **then** they are pushed, and a push that would rewrite the remote branch's history never happens. ([📏 BR-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md), [📝 UC-F5-13](../../specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md))
5. **Given** the main or the development branch, **when** a push with a lease is asked, **then** it is refused as a push without one is. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F5-13](../../specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md))
6. **Given** a pull request on GitHub, GitLab or Bitbucket, **when** it is read, **then** it carries its head commit, review state and whether it is mergeable, beside the fields it has today. ([📏 BR-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md), [📝 UC-F6-08](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md))
7. **Given** `git.host: plain`, **when** `review_comments` or `reply_to_comment` is called, **then** the answer is off with the feature name, no network call is made to a host, and no error is raised. ([📏 BR-F6-08](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md), [📝 UC-F6-08](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md), [📌 REQ-T03-05](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md))
8. **Given** every registered adapter, **when** the contract suite runs, **then** it runs the new operations against recorded APIs, and against a local bare repository for plain Git, and fails by name on one an adapter lacks, on Windows, macOS and Linux. ([📏 BR-F6-08](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md), [📝 UC-F6-08](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md), [📌 REQ-T03-01](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md))
9. **Given** a known token, **when** the new operations run, a failing one included, **then** the token appears in no answer, log line or error. ([📏 BR-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md), [📝 UC-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md), [📌 REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md))

## 🚫 Out of scope

- Turning the Git host operations into coroutines (version 2 of the interface), see [T9.25](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- The pull request watch, its store, the sorting and classifying of comments and the treatment of their text as untrusted data, see [T9.32](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).
- The comment fixer, the fix-up commit of a round, the text of an answer and its marker, see [T9.33](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s31).
- The release attachments of `create_release`, see [T9.66](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).

## 🧐 Assumptions

- I-T03-01 marks `review_comments`, `reply_to_comment`, the lease, the capability `review-comments`, the `ReviewComment` model and the field `mergeable` as Proposed, and E-F6-04 and UC-F6-09 are proposed too. The ticket takes them as written.
- The roadmap row says "the new fields of a pull request" without naming them. They are read as the head commit, the review state and `mergeable` of I-T03-01, which the `PullRequest` model lacks today. No title field is added, although E-F6-04 holds a pull request's title, since I-T03-01 does not list it.
- No page gives the types or values of those fields, of a comment's thread and edited mark, or the meaning of `since` for an edited comment. The plan proposes them: the review values follow E-F6-04 (`none`, `approved`, `changes-requested`), and a comment edited after `since` is returned, as UC-F6-08 reads comments "posted or changed".
- The operations stay synchronous and the interface version unchanged, since a new optional operation keeps the version and the coroutines belong to T9.25.
- `reply_to_comment` is not marked reserved: I-T03-01 does not mark it so.
- No page says which token scopes or recorded API endpoints the new operations need on each host. Each adapter documents any scope it adds (REQ-T08-05, NFR-SEC-04).
- The roadmap row's paths leave out `docs/technical/interfaces/git-host.md` and the adapter pages, which describe the operations and signatures. The plan lists any file it changes outside those paths.
- The roadmap row names E-F6-04 and D60 only. The use cases and business rules cited are those of the epic that call the new operations.
