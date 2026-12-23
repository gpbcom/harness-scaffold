🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D57 Code graphs are drawn only when a phase ends

# 📜 D57 Code graphs are drawn only when a phase ends

**Status:** ✅ decided by the owner on 2026-12-21

## 🗺️ Context

A folder's README carries a code graph, the graphify graph of its code, in the folder's `.graphify/`. Each ticket redrew the graphs of the folders it touched, and the tickets ran in parallel ([D33](d33-as-many-tickets-at-once-as-allowed.md)). So every ticket carried graph edits, two tickets conflicted on the same generated graph and on the README paragraphs that summarise it, and one graph was redrawn many times in a phase. [D52](d52-tickets-that-share-only-mergeable-files-run-at-once.md) had made a code graph changed by two tickets take the development branch's version and be written again by its command. The owner asked, on 2026-12-21, for the code graphs to be drawn only at the end of each phase.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **No ticket draws a code graph: the engine draws every code graph of the project once, when a phase is done** | No ticket carries a graph, two tickets never meet on one, and each graph is drawn once a phase. Between two phase ends, a graph shows the code as it was at the last one |
| Each ticket redraws the graphs of the folders it touches, a graph changed by two tickets written again by its command ([D52](d52-tickets-that-share-only-mergeable-files-run-at-once.md)) | Each graph follows the code ticket by ticket, but every ticket carries graph edits, the README paragraphs that summarise a graph conflict, and a graph is redrawn many times a phase |

## 🔑 Choice

**No ticket step draws, regenerates or commits a code graph.** When a phase is done, at the same moment as its efficiency report ([UC-F7-06](../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)), the engine draws every code graph of the project once and publishes them as a change of their own.

- **No ticket step:** no worker, integration, done check, review or finish of a ticket writes a code graph, and a ticket's commit never holds one.
- **Once a phase:** the phase-end step draws the graph of every folder that has one, in one pass, apart from the efficiency report and from every ticket.
- **Lock files are unchanged:** a lock file changed by two tickets still takes the development branch's version, then its command writes it again ([D52](d52-tickets-that-share-only-mergeable-files-run-at-once.md)).

## 🖋️ Decided by

The owner, on 2026-12-21, asking for the code graphs to be drawn only at the end of each phase, and choosing T5.12 to build it in the engine.

## 🌱 Consequences

- The code graphs are up to date at each phase boundary only.
- A ticket's commit never contains a code graph ([BR-F5-05](../../02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)).
- The start rule no longer treats a code graph as a mergeable file changed by two tickets: [D52](d52-tickets-that-share-only-mergeable-files-run-at-once.md) and [BR-F5-08](../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) say so.
- T5.12 of [P5](../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md) builds it in the engine, beside the efficiency report. The bootstrap harness ([D34](../technical/d34-bootstrap-harness-copied-from-simpleerp.md)) follows the same rule.
- It rules out a ticket that redraws a graph, and two tickets that meet on one.

## 🔗 Related

[D52 Tickets that share only mergeable files run at once](d52-tickets-that-share-only-mergeable-files-run-at-once.md), [D33 As many tickets at once as allowed, the cap set by the team](d33-as-many-tickets-at-once-as-allowed.md), [UC-F7-06 Write the efficiency report of a phase](../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), [F5 Tickets](../../02-functional/f05-tickets/README.md)

---

⬅️ [D53 One rich icon list for every specification and ticket document](d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) · ⬆️ [Up](README.md) · ➡️ [D58 An unclear persona or entity refuses the change](d58-an-unclear-persona-or-entity-refuses-the-change.md)
