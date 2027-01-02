🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D53 One rich icon list for every specification and ticket document

# 📜 D53 One rich icon list for every specification and ticket document

**Status:** ✅ decided by the owner on 2026-12-16

## 🗺️ Context

[D32](d32-colourised-terminal-with-icons.md) gives the terminal its icons and says nothing of the Markdown documents the engine writes. The source project's specifications and ticket documents are rich in icons, which is how its owner finds a section or a state at a glance, but they are not standardised: one icon has several meanings, and some kinds of document have none in their headings. The engine's own templates are plainer still: a specification page has the icon of its kind and the one of its status, and ticket documents and rule pages have none. The owner asked, on 2026-12-16, whether the generated documents would be as rich as the source project's, then for them to be richer, and standardised across the specifications and the ticket documents.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **One icon list, shared by every document the engine writes, with an icon for each kind of item, section and state** | A reader learns the icons once and finds the same one everywhere, and a new template has nothing to invent. Every template has to take its icons from the list, and a test has to hold that |
| Each template chooses its own icons, as the source project's do | No shared list to keep, but the same section has two icons in two documents, and one icon has two meanings |
| Keep the documents plain, and the icons in the terminal only | Nothing to build, but the documents people read most are the hardest to scan |

## 🔑 Choice

Every specification page, ticket document and rule page that the engine writes carries a rich set of icons, taken from **one list**.

- **Rich:** each title, each section heading, each state and each item listed in a table has its icon, so no document has a bare heading.
- **Standardised:** one icon has one meaning, and one kind of item, section or state has one icon, the same in every document. The list is in [REQ-T07-09](../../03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md); the owner confirmed its icons on 2026-12-17.
- **An icon never stands alone:** it goes with its word, as in the terminal ([NFR-ACC-08](../../05-non-functional/accessibility.md)), so a screen reader loses nothing.
- **The terminal and the documents agree:** a state shown in both has the same icon and the same word ([REQ-T09-07](../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).
- **What an AI coding tool loads stays plain:** the instruction files, the rule index, the skills and the agent definitions take no icon from the list, because each one costs bytes in every session ([BR-F7-02](../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)).

## 🖋️ Decided by

The owner, on 2026-12-16, accepting the recommended option and asking for a set that is richer and standardised throughout the specifications and the ticket documents.

## 🌱 Consequences

- [📌 REQ-T07-09](../../03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md) holds the list and its checks.
- T5.30 of [P5](../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md) builds the list and gives the existing templates their icons. The tickets that write a new kind of document later take theirs from it.
- **This repository's own specification and ticket pages are restyled** with the same list, by T5.31, as the owner asked on 2026-12-17. Their words, IDs and links do not change.
- In any other project, a page already written keeps its headings. The checks read a heading by its words, so a page without icons stays valid ([D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- It rules out an icon written straight into a template or into the Python code.

## 🔗 Related

[D25 Specification templates adapted to a developer tool](d25-spec-templates-adapted-to-a-developer-tool.md), [D32 A colourised terminal with icons](d32-colourised-terminal-with-icons.md), [T7 Templates and managed files](../../03-technical/t07-templates-and-managed-files/README.md), [F4 Specifications](../../02-functional/f04-specifications/README.md), [F5 Tickets](../../02-functional/f05-tickets/README.md)

---

⬅️ [D52 Tickets that share only mergeable files run at once](d52-tickets-that-share-only-mergeable-files-run-at-once.md) · ⬆️ [Up](README.md) · ➡️ [D57 Code graphs are drawn only when a phase ends](d57-code-graphs-are-drawn-only-when-a-phase-ends.md)
