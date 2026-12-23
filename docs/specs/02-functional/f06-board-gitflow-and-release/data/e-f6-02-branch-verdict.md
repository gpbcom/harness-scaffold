🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F6-02 Branch verdict

# 🗃️ E-F6-02 Branch verdict

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A branch verdict is the single judgement the engine gives each branch, local and on the host, against the development branch. It decides whether the branch is kept, rebased or deleted, so that branches live as long as their work ([BR-F6-04](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md)).

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `branch` | string | yes | A local or remote branch name | `feature/billing` |
| `location` | `local`, `remote` or `both` | yes | Where the branch exists | `both` |
| `verdict` | `live`, `merged`, `abandoned` or `keep` | yes | One only. The names are Proposed | `merged` |
| `reason` | string | yes | `protected` or `open` for keep; `ancestor` or `integrated` for merged; `superseded` for abandoned; `own commits` for live | `integrated` |
| `base` | string | yes | The branch judged against: the development branch, else the main branch | `develop` |
| `worktree` | path | no | The worktree to remove with it | `../repo-tickets/T6.03` |
| `ticket` | `roadmap-id` | no | The open or done ticket it belongs to | `T6.03` |
| `action` | `none`, `rebase` or `delete` | yes | What `prune` does | `delete` |

## 🧬 Relations

- Refers to a ticket ([E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md)) and its pull request.
- Another person's claim keeps a branch as `keep` with the reason open ([E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md)).
- Deleted branches are held by the backup bundle.

## ♻️ Lifecycle

A verdict is not stored: it is recomputed each time. A branch moves between verdicts as its work does.

| Verdict | Means | Action |
| --- | --- | --- |
| `keep` | The main branch and the development branch (protected), the branch checked out, an open ticket's branch, a branch of another person's claim (open) | Left alone, never rebased, reset, force-pushed or deleted |
| `merged` | An ancestor of the development branch, or every change already in it under other commits | Deleted after the backup |
| `abandoned` | A worker's or a ticket's branch whose own commits all belong to done tickets, and leftover folders of done tickets | Deleted after the backup, never rebased |
| `live` | Commits of its own | The only one rebased onto the development branch |

## 📍 Where it is stored

Nowhere. It is printed by `hscaffold board branches` and acted on by `prune`. The backup bundle, with the branches deleted, is in the backup folder (Proposed `.git/hscaffold/backups/`).

## 🛂 Format and validation

An in-memory model of the engine, printed as a table or, with `--json`, as JSON (Proposed). A branch that cannot be compared is `live` with its reason, and a branch name outside the allowed characters is reported and skipped.

## 🔗 Used by

[UC-F6-05](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md) (the host deletes a merged branch), [UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md).

## ❓ Open questions

None: the names of the verdicts are Proposed.

---

⬅️ [E-F6-01 Board item](e-f6-01-board-item.md) · ⬆️ [Up](README.md) · ➡️ [E-F6-03 Release](e-f6-03-release.md)
