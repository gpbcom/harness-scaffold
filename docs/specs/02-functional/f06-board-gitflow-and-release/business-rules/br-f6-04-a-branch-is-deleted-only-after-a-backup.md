🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F6-04 A branch is deleted only after a backup

# 📏 BR-F6-04 A branch is deleted only after a backup

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A branch is deleted only after a backup bundle of it is written, and only when its verdict allows it. The main branch and the development branch are never rebased, reset, force-pushed or deleted.

## 💭 Why

After weeks of parallel tickets, a repository holds many branches and worktrees, most with no work of their own. Some hold first attempts that later rounds replaced, and worktrees hold uncommitted copies. Deleting them by hand loses work with no way back, and rebasing them puts replaced code back on top of the development branch. It generalises SimpleERP's TKT-25.

## 🔎 Examples

| Branch | Verdict | What happens |
| --- | --- | --- |
| The main branch, the development branch | to keep (protected) | Never touched |
| The branch checked out, an open ticket's branch | to keep (open) | Left alone |
| An ancestor of the development branch | merged | Deleted after the backup |
| Changes all in the development branch under other commits | merged (integrated) | Deleted after the backup |
| A worker's branch whose commits belong to done tickets | abandoned | Deleted after the backup, never rebased |
| Commits of its own, not merged | live | Kept, the only one rebased onto the development branch |
| `prune --force` on the development branch | to keep | Refused |
| A bundle that cannot be written | any | Nothing is deleted |

## 📍 Applies to

[UC-F6-05](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [E-F6-02](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md), [BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [BR-F5-04](../../../02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md).

## 🚧 Exceptions

None for the protected branches. A person may restore any deleted branch from the bundle. A branch a person marks as to keep (Proposed: a list `git.keep-branches`) is never deleted.

## 🎛️ Configurable

The backup folder (`board.backup-dir`) and the list of branches to keep (`git.keep-branches`), both Proposed. The order is not: the bundle is written first.

## ❓ Open questions

None.

---

⬅️ [BR-F6-03 A release reaches the main branch by itself](br-f6-03-a-release-reaches-the-main-branch-by-itself.md) · ⬆️ [Up](README.md) · ➡️ [BR-F6-05 One board item per phase, epic and ticket](br-f6-05-one-board-item-per-phase-epic-and-ticket.md)
