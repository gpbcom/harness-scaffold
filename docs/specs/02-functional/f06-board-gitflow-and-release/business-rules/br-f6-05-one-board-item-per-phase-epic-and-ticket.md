🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F6-05 One board item per phase, epic and ticket

# 📏 BR-F6-05 One board item per phase, epic and ticket

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The board holds exactly one item per phase, epic and ticket of the roadmap, linked as parent and child, and creating or refreshing it twice never makes a duplicate.

## 💭 Why

The roadmap's pages are the source: the board only shows them. One item per element keeps counts exact and lets a card's column follow its ticket. Duplicates would make a ticket look planned and waiting at once. It generalises SimpleERP's TKT-17.

## 🔎 Examples

| Case | Result |
| --- | --- |
| A roadmap of 2 phases, 3 epics and 6 tickets | 11 items |
| `hscaffold board create` run twice | No item created the second time |
| A new ticket added to the roadmap | `hscaffold board refresh` creates its item and link |
| A ticket's title changed on its page | `refresh` updates the item and keeps the labels a person added |
| An item deleted on the tool | `refresh` creates it again and records the new identifier |
| A customer issue ([UC-F6-07](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md)) | Not a roadmap item: it joins the first column apart from the roadmap's items |
| No tool configured | No item, and no error |

## 📍 Applies to

[UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), [UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md), [UC-F6-07](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md), [E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md), [E-F5-01 Ticket](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md).

## 🚧 Exceptions

Customer issues and issues filed by agents are on the board but are not part of the roadmap: they are the only items outside it, and they are not created by `board create`.

## 🎛️ Configurable

No. The tool, project and columns are configurable, the one-to-one mapping is not. How an adapter links parent and child depends on the tool, and each says which link it uses ([REQ-T04-01](../../../03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md)).

## ❓ Open questions

None.

---

⬅️ [BR-F6-04 A branch is deleted only after a backup](br-f6-04-a-branch-is-deleted-only-after-a-backup.md) · ⬆️ [Up](README.md) · ➡️ [BR-F6-06 Columns map to each tool's own states](br-f6-06-columns-map-to-each-tool-s-own-states.md)
