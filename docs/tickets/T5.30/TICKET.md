# 🎫 T5.30: The icons of every generated document, from one list

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.30](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): The whole method, for one ticket and for a group, the flow as data, the specifications from the interview and parity with the bootstrap
- **Epic:** [E5.2 Tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the ticket method on the orchestrator: open, plan, run, check, review, push approval, finish, groups, efficiency, plan questions, the verified assignee, fix routing, progress states, the documents' icons and parity

## 🔭 What it delivers

- One icon list for every document the engine writes: an icon for each kind of item, section and state, one meaning each, as [REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list) and [D53](../../specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) state.
- The specification pages and their indexes, `TICKET.md`, `PLAN.md`, `PROGRESS.md` and the rule pages take their icons from the list, in their title, headings, states and lists, and the specifications' home page gets its legend.
- Review notes, timings and the efficiency report (T5.09, T5.12) and generated specifications (T5.13) take their icons from the same list.
- The instruction files, the rule index, the skills and the agent definitions stay plain, as [BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md) requires.
- The code is in `src/hscaffold/module/document/`, `src/hscaffold/model/document/`, `src/hscaffold/module/spec/page/template/`, `src/hscaffold/module/spec/page/`, `src/hscaffold/module/rule/index/`, `src/hscaffold/module/ticket/opening/` and `src/hscaffold/module/ticket/plan/`, with its tests in `tests/module/document/` and `tests/model/document/`, as the roadmap row says.

## 📚 Features, use cases and business rules

- [📌 REQ-T07-09 Every generated document takes its icons from one list](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md)
- [📜 D53 One rich icon list for every specification and ticket document](../../specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md)
- [📌 REQ-T09-07 Colours and icons in every output](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)
- [📌 REQ-T07-03 Overrides merged at every generation](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)
- [📏 BR-F7-02 What every session loads stays under its byte budget](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📜 D32 A colourised terminal with icons](../../specs/06-decisions/product/d32-colourised-terminal-with-icons.md)

## 🏗️ Technical pages it builds on

- [⚙️ T7 Templates and managed files](../../specs/03-technical/t07-templates-and-managed-files/README.md): the templates the icons are taken into, never written in them.
- [📌 REQ-T07-09 Every generated document takes its icons from one list](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list): the icon list, its 13 acceptance criteria and its tests.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the Markdown documents the engine writes, and no front end.

## 📊 Budgets touched

- [♿ Accessibility](../../specs/05-non-functional/accessibility.md#measure): NFR-ACC-08, an icon always goes with its word, so that a reader loses nothing.

## ☑️ Acceptance criteria

1. **Given** every template of the engine, **when** a test renders it, **then** no heading, state or listed item is without its icon, and no icon is written in a template or in Python outside the terminal. ([📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md))
2. **Given** the icon list, **when** it is loaded with an icon used twice, a kind, section or state with no icon, or an icon with no word, **then** each is refused with the entry named. ([📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md))
3. **Given** an icon changed in the list, **when** every kind of document is rendered again, **then** it changes in each, with no change to a template or to Python. ([📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md))
4. **Given** a sample project without icons, **when** `hscaffold spec check` runs, **then** the result is the same as before. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md))
5. **Given** an instruction file, the rule index, a skill or an agent definition rendered for an AI coding tool, **when** it is written, **then** it holds no icon of the list and the bytes loaded are the same as before. ([📏 BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md))
6. **Given** a state shown in both a document and the terminal, **when** both are compared, **then** the icon and the word are the same. ([📌 REQ-T09-07](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md))
7. **Given** the specifications' home page of a project, **when** it is written, **then** it holds the legend of the icons generated from the list. ([📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md))

## 🚫 Out of scope

- Restyling this repository's existing specification and ticket pages and the bootstrap harness's templates, see [T5.31](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The terminal's own icons, see [REQ-T09-07](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md).

## 🧐 Assumptions

- The roadmap row's "Done when" is taken as the acceptance criteria, completed by criteria 5 to 7 of the REQ-T07-09 page, which the row's code folders cover.
- No use case or business rule is named for the icons beyond BR-F7-02, so the criteria cite REQ-T07-09, D47 and BR-F7-02.
- The `docs/technical/` folder holds no page on icons, so the technical pages are those of `docs/specs/03-technical/`.
