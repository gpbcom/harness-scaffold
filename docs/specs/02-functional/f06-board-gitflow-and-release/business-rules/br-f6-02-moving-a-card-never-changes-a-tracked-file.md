🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F6-02 Moving a card never changes a tracked file

# 📏 BR-F6-02 Moving a card never changes a tracked file

**Status:** ✅ specified

**Built:** ⬜ not yet: `board.cache-file`, `board.ids-file`.

## 🗣️ Statement

Moving a card never changes a tracked file: the tracked board file records only what exists on the tool, and each card's column and the closed items live in a local cache outside the working tree.

## 💭 Why

A run moves several cards. If each move changed a tracked file, every run would leave the working tree dirty, and the next ticket would refuse to start because the tree has uncommitted changes. It generalises the source project's TKT-17.

## 🔎 Examples

| Case | Result |
| --- | --- |
| A ticket goes from Running to In review | The local cache changes, `git status` shows nothing |
| `hscaffold board create` records the identifiers of new items | The tracked board file changes, once, and is committed by a person or by the finishing step |
| `hscaffold board sync` closes a done item | The cache changes, no tracked file does |
| A column's name is changed in `harness.yaml` | A tracked file changes, but by a person, not by a move |
| The cache is deleted | The next `sync` rebuilds it from the repository and the tool |
| A column kept in the tracked board file | Refused by the test of this rule |

## 📍 Applies to

[UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), [UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md), [UC-F6-03](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md), [E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md), [BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md).

## 🚧 Exceptions

`hscaffold board create` and `refresh` change the tracked board file when items are created, since an identifier is a fact about the tool that must be shared by the team ([UC-F9-04](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md)). No other command of the module does.

## 🎛️ Configurable

No. Only the place of the cache and of the tracked file are configurable (`board.cache-file`, `board.ids-file`, both Proposed). The cache is always untracked and the tool never commits it.

## ❓ Open questions

None.

---

⬅️ [BR-F6-01 Long-lived branches change only through pull requests](br-f6-01-long-lived-branches-change-only-through-pull-requests.md) · ⬆️ [Up](README.md) · ➡️ [BR-F6-03 A release reaches the main branch by itself](br-f6-03-a-release-reaches-the-main-branch-by-itself.md)
