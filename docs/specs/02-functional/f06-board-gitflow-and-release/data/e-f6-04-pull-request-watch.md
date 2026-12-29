🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F6-04 Pull request watch

# 🗃️ E-F6-04 Pull request watch

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A pull request watch is what the engine knows of one open pull request between two babysitting rounds: its CI, review and merge status, each comment with its author, its verdict and what was done with it, and the fix round in progress, if any. The engine needs it to show the status ([UC-F6-08](../use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md)), to never handle a comment twice when a scheduled run comes again ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)), and to resume a round that waits for the person ([UC-F6-09](../use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md)).

## 🏷️ Fields

The key names are Proposed. A watch holds these fields:

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `number` | integer | yes | The pull request's number on the host | `42` |
| `url` | string | yes | Its address on the host | `https://github.com/acme/shop/pull/42` |
| `title` | string | yes | As the host gives it. Untrusted text: shown, never handed to an agent as instructions ([REQ-T08-08](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)) | `T6.03: Board in the terminal` |
| `ticket` | `roadmap-id` | no | The ticket of its branch, when it has one. A pull request with none is shown, never fixed | `T6.03` |
| `head`, `base` | string | yes | The branch and the base | `feature/tickets`, `develop` |
| `head-sha` | string | yes | The commit of the head when it was read | `9f2c41a` |
| `draft` | boolean | yes | A draft is shown, never fixed | `false` |
| `automerge` | boolean | yes | Whether it carries `git.automerge-label` | `true` |
| `checks` | `pending`, `success` or `failure` | yes | The worst state of its checks, each judged by its latest run ([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)) | `failure` |
| `failed-checks` | list of string | no | The names of the failed checks | `["python / pytest"]` |
| `review` | `none`, `approved` or `changes-requested` | yes | From the approvals and reviews the host gives | `changes-requested` |
| `merge` | `will-merge`, `waits-for-checks`, `waits-for-approval`, `conflicts`, `behind` or `no-automerge` | yes | What stands between it and its merge | `waits-for-checks` |
| `comments` | list of watched comments | yes | Every comment read, below | |
| `round` | fix round | no | The fix round in progress, below | |
| `read-at` | time | yes | ISO 8601, when the host was last read | `2026-12-29T09:00:12Z` |

A **watched comment**:

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `id` | string | yes | The host's comment id | `1744120` |
| `author` | string | yes | The host's account login | `ana-martin` |
| `allowed` | boolean | yes | By [BR-F6-08](../business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md) | `true` |
| `path`, `line` | string, integer | no | Where an inline comment is attached | `src/shop/cart.py`, `12` |
| `body-sha` | string | yes | A hash of its text, so an edit is seen. The text itself is not stored | `b51e…` |
| `verdict` | `simple`, `not-simple`, `not-allowed` or `own` | yes | `own` for an answer the engine posted | `simple` |
| `reason` | string | yes | Why: the classifier's reason or the bound that failed, written by the engine | `asks a question` |
| `outcome` | `pending`, `planned`, `declined`, `fixed`, `pushed`, `answered` or `reported` | yes | What was done | `answered` |
| `fix-sha` | string | no | The commit pushed that holds the fix | `0c7d2e9` |

A **fix round**:

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `id` | string | yes | Unique per round | `T6.03-r2` |
| `comments` | list of comment `id` | yes | The comments the round fixes | `["1744120"]` |
| `gate` | `plan-approval`, `running`, `qa-fleet`, `code-review`, `pushing` or `stopped` | yes | Where it waits | `code-review` |
| `reason` | string | no | Why a stopped round stopped | `QA fleet not set up` |
| `qa-run` | string | no | The run key of the QA fleet's run ([UC-F8-03](../../f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md)) | `qa-7d1e…` |

## 🧬 Relations

- Refers to the ticket of its branch ([E-F5-01](../../f05-tickets/data/e-f5-01-ticket.md)); a fix round writes the ticket's run journal ([E-F5-03](../../f05-tickets/data/e-f5-03-run-journal.md)) as any run does.
- A comment's author is matched to a person ([E-F9-01](../../f09-team-collaboration/data/e-f9-01-person.md)).
- Its branch has a verdict ([E-F6-02](e-f6-02-branch-verdict.md)); a watch never changes it.
- The board item of the ticket shows it In review ([E-F6-01](e-f6-01-board-item.md)).

## ♻️ Lifecycle

| State | Means | Moved by |
| --- | --- | --- |
| Watched | The pull request is open and was read | A round, scheduled or called by the person |
| Fixing | A fix round runs or waits at one of its gates | A round that found few and simple comments ([UC-F6-09](../use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md)) |
| Closed | The host says merged or closed | The next round, which removes the watch and the round's worktrees |

A comment's outcome only moves forward: `pending` to `planned` to `fixed` to `pushed` to `answered`, or to `declined` or `reported`. A comment whose `body-sha` changed starts again at `pending`.

## 📍 Where it is stored

- **Machine scope, never tracked:** one JSON file per pull request, `.git/hscaffold/watch/<number>.json` (Proposed), beside the run journal, so that no round changes a tracked file ([BR-F6-02](../business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)).
- Nothing on the host but the answers the engine posts.

## 🛂 Format and validation

JSON, loaded into a Pydantic model of the engine with `extra="forbid"`. A file that does not load is reported once and set aside, and the next round reads the host again: a comment that loses its record is classified again, and an answer already posted is recognised by its marker, so nothing is done twice. No comment text, title body or secret is stored: only hashes, ids and what the engine wrote.

## 🔗 Used by

[UC-F6-08](../use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md), [UC-F6-09](../use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md), the `pull-request-watch` tool of the MCP server ([REQ-T06-24](../../../03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md)).

## ❓ Open questions

None: the names are Proposed.

---

⬅️ [E-F6-03 Release](e-f6-03-release.md) · ⬆️ [Up](README.md) · ➡️ [E-F6-05 Release definition](e-f6-05-release-definition.md)
