🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D48 Each ticket names its real prerequisites

# 📜 D48 Each ticket names its real prerequisites

**Status:** ✅ decided by the owner on 2026-12-11

## 🗺️ Context

[D33](d33-as-many-tickets-at-once-as-allowed.md) made a sprint an ordering group, and the roadmap read a ticket's prerequisites as the tickets of the sprint before its own. That holds back tickets that need nothing of the sprint before, so fewer tickets run at once than the start rule ([BR-F5-08](../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)) and the machine's limits allow. V2 adds about thirty tickets to P3 to P9, and the team features that P5 needs (the assignee, the person behind each account, the command skills) sit in P6, which the sprint order cannot reach.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **A ticket's prerequisites are the tickets that build what it uses, written in the ticket graph. A sprint only groups tickets for reading** | More tickets run at once, and the order says why. The graph must be derived with care |
| Keep the whole previous sprint as the prerequisites | Safe and simple, but it holds back tickets that need nothing of it |
| Renumber tickets to move them to an earlier phase | The same effect for some tickets, but board issues keep their IDs and the history is lost |

## 🔑 Choice

A ticket's prerequisites are **the tickets that build what it uses**: an interface, a module, a command, a model, a template or a file it extends, as its row's Delivers, Where and Done when say, and the specification items it closes. They are the `deps` of the ticket graph ([the roadmap](../../00-vision/roadmap/README.md)).

- **A sprint groups tickets for reading only.** A ticket starts as soon as its own prerequisites are merged and the start rule allows it.
- **The set is minimal**: a prerequisite that another prerequisite already needs is dropped.
- **When unsure whether a ticket needs another, it keeps it** as a prerequisite. This is the conservative option (TKT-8), so no ticket starts on what is not built.
- A prerequisite may be in a later phase. The P5 ticket that needs the claim (T5.23) depends on T6.08 and T6.09, and nothing holds T6.09 until P5 is done. This has the effect of moving the team features before the ticket commands, with no renumbering: the board issues keep their IDs.
- **Areas name the narrowest folder or file** a ticket changes, so the start rule keeps apart only tickets that really share one.
- The start rule is otherwise unchanged. It still keeps apart tickets that share an area or a file (but a mergeable one since [D52](d52-tickets-that-share-only-mergeable-files-run-at-once.md)), still wants every prerequisite done, and still holds a later phase while an earlier DONE phase lacks its efficiency report (TKT-30).

D33's "a sprint is an ordering group" is read as "a sprint groups tickets for reading", and its other consequences stand: as many tickets at once as the start rule and the limits allow, the cap set by the team.

## 🖋️ Decided by

The owner, on 2026-12-11, accepting the recommended option, with the change that the team features are moved by real prerequisites and not by renumbering.

## 🌱 Consequences

- [📜 D33](d33-as-many-tickets-at-once-as-allowed.md) is amended by a note, and each phase page says that a sprint groups tickets for reading.
- Every open ticket of P3 to P10 gets its `deps` re-derived in `gantt/ticket-graph.json`, and its area narrowed, by the roadmap pages.
- [📏 BR-F5-08](../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) reads each ticket's own prerequisites.
- It rules out a prerequisite that is only a neighbour in the same sprint, and the renumbering of a ticket.

## 🔗 Related

[D33 As many tickets at once as allowed, the cap set by the team](d33-as-many-tickets-at-once-as-allowed.md), [D44](d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [the roadmap phases](../../00-vision/roadmap/phases/README.md), [F5 Tickets](../../02-functional/f05-tickets/README.md)

---

⬅️ [D45 Rules in any language, and rule packs](d45-rules-in-any-language-and-rule-packs.md) · ⬆️ [Up](README.md) · ➡️ [D49 Nothing is written without the person's approval, nor into the engine's own repository](d49-nothing-written-without-the-person-s-approval.md)
