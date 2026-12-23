# T5.31: This repository's specification and ticket pages restyled from the icon list

**Status:** ✅ Done

## Roadmap

- **Ticket:** [T5.31](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): The whole method, for one ticket and for a group, the flow as data, the specifications from the interview and parity with the bootstrap
- **Epic:** [E5.2 Tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the ticket method on the orchestrator: open, plan, run, check, review, push approval, finish, groups, efficiency, plan questions, the verified assignee, fix routing, progress states, the documents' icons and parity

## What it delivers

- Every existing page of `docs/specs/` and of the merged tickets in `docs/tickets/` takes the icons of the list of T5.30 on its title, headings, states and listed items, as [REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list) and [D53](../../specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) state.
- An icon that has another meaning in the list is replaced, such as 📝 on the events of a ticket.
- Only icons change: the words, the IDs and the anchors stay, and a link to a heading that gains an icon still leads to it (criterion 8 of REQ-T07-09).
- The bootstrap harness's ticket templates, and the code that writes or reads these headings, follow the list, so that the next tickets match.
- The work is in `docs/specs/`, `docs/tickets/`, `.claude/skills/ticket/templates/`, `.claude/scripts/bootstrap_harness/plans/rendering/`, `.claude/scripts/bootstrap_harness/reports/progress/`, `.claude/scripts/bootstrap_harness/tickets/` and `tests/harness/`, as the roadmap row says.

## Features, use cases and business rules

- [📌 REQ-T07-09 Every generated document takes its icons from one list](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md)
- [📜 D53 One rich icon list for every specification and ticket document](../../specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## Technical pages it builds on

- [📌 REQ-T07-09 Every generated document takes its icons from one list](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md#icon-list): the icon list, which the restyled pages follow, and criteria 1 to 3 and 8.
- [📄 T7 Templates and managed files](../../specs/03-technical/t07-templates-and-managed-files/README.md): the templates the bootstrap harness's ticket templates follow.

## Screens touched

- ➖ No screen: the ticket changes Markdown pages and bootstrap harness code, and no front end.

## Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure.

## Acceptance criteria

1. **Given** the pages of `docs/specs/` and of the merged tickets in `docs/tickets/`, **when** a check reads them, **then** no heading, state or listed item is without its icon and no icon is used against the list. ([📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md))
2. **Given** each page before and after the change, **when** the icons and anchors are taken out, **then** its text is the same as before. ([📜 D53](../../specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md))
3. **Given** a heading that gained an icon, **when** another page links to it, **then** every link and every anchor resolves. ([📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md))
4. **Given** an icon that has another meaning in the list, such as 📝 on the events of a ticket, **when** the pages are restyled, **then** it is replaced by the icon the list gives. ([📜 D53](../../specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md))
5. **Given** the bootstrap harness's ticket templates and the code that writes or reads their headings, **when** a new ticket is opened, **then** its documents carry the icons of the list. ([📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md))
6. **Given** the restyled repository, **when** `hscaffold spec check` and the bootstrap harness's checks run, **then** they give the same result as before. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## Out of scope

- The icon list and the templates and code of the engine that write documents, see [T5.30](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The instruction files, the rule index, the skills and the agent definitions stay plain, see [REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md) criterion 11.

## Assumptions

- The roadmap row's "Done when" is taken as the acceptance criteria, completed by criterion 8 of REQ-T07-09 for the links.
- No use case or business rule is named for the restyling, so the criteria cite REQ-T07-09, D53 and D47.
- The `docs/technical/` folder holds no page on icons, so the technical pages are those of `docs/specs/03-technical/`.
- "Merged tickets" is taken as the tickets whose pull request is merged into `develop`; a ticket still open is left as it is.
