🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F6-07 A card move updates the tickets that waited on it

# 📏 BR-F6-07 A card move updates the tickets that waited on it

**Status:** ✅ specified

## 🗣️ Statement

When a ticket's card moves, the engine also recomputes the column of each ticket the moved one blocked, so that a ticket whose last prerequisite just became Done moves from Backlog to Ready at once. The extra moves are paced under the tracker's write limits. `hscaffold board sync` stays for a move that was missed.

## 💭 Why

Until now a move recomputed the ticket, its epic and its phase. The tickets that waited on it stayed in Backlog until someone ran a full sync, so the board showed work as blocked when it could start. The blocked-by links exist since [D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md), and a ticket's prerequisites are its real ones ([D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md)). The change only moves cards the full sync would move anyway, so no behaviour of today changes ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 🔎 Examples

| Case | Result |
|---|---|
| T5.06 becomes Done, and T5.07 and T5.08 waited only on it | Both move from Backlog to Ready, in the same move |
| T5.09 waited on T5.06 and on T5.08, which is not Done | T5.09 stays in Backlog |
| A ticket Done moves four tickets and the tracker's write limit is near | The moves are spaced, and the rest are made as the limit allows. None is dropped |
| A write is refused or the tool is down | The move is reported once and kept pending, as in [UC-F6-02](../use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md), and the next move or `sync` brings the card up to date |
| A person moved a card by hand | Left as it is until `sync` |
| No project-management tool | No move, nothing reported as an error |

## 📍 Applies to

- [📝 UC-F6-02](../use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)
- [🗃️ E-F6-01](../data/e-f6-01-board-item.md)
- [📏 BR-F6-02](br-f6-02-moving-a-card-never-changes-a-tracked-file.md)
- [📏 BR-F6-06](br-f6-06-columns-map-to-each-tool-s-own-states.md)

## 🚧 Exceptions

None. A move still never changes a tracked file ([BR-F6-02](br-f6-02-moving-a-card-never-changes-a-tracked-file.md)).

## 🎛️ Configurable

No. How many writes the engine paces per minute follows the tool's own limit, set by its adapter.

## ❓ Open questions

None.

---

⬅️ [BR-F6-06 Columns map to each tool's own states](br-f6-06-columns-map-to-each-tool-s-own-states.md) · ⬆️ [Up](README.md) · ➡️ [BR-F6-08 Only the comments of the team's people are acted on](br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md)
