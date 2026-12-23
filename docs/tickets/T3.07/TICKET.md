# 🎫 T3.07: Specification checks: sections, IDs, links, navigation

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.07](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.2 Specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the folder from the templates, page creation, the checks and the retro-specs

## 🔭 What it delivers

- The structural checks of `hscaffold spec check` (name Proposed): sections in the order of the template and none blank, IDs unique and every ID cited resolving, relative links and anchors that work, breadcrumbs, footers and a Contents row for every page, as [UC-F4-03](../../specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md) states, in `src/hscaffold/module/spec/check/`.
- The flowcharts check: a use case or a flow page with no Mermaid `flowchart` or no `sequenceDiagram` block is refused, as [BR-F4-07](../../specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md) and [D29](../../specs/06-decisions/product/d29-flowcharts-are-mandatory.md) state.
- The report, one finding per breach with its page, line, check and message, nothing printed on a clean tree, and the exit codes, as [S-F4-01](../../specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md) states.
- The command `hscaffold spec check` in `src/hscaffold/command/spec/check.py`, holding no logic, as the [repository layout](../../specs/03-technical/repository-layout.md) states.
- This repository's own `docs/specs/` as the first tree the checks meet: each finding is fixed or listed by this ticket.
- The tests in `tests/module/spec/check/`.

## 📚 Features, use cases and business rules

- [📝 UC-F4-03 Check the specifications](../../specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)
- [📏 BR-F4-01 One page per item, with its ID](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)
- [📏 BR-F4-02 IDs never change and are never reused](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)
- [📏 BR-F4-03 A page keeps its template's sections, in order, none blank](../../specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md)
- [📏 BR-F4-07 Every use case and every flow has its flowchart](../../specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)
- [🗃️ E-F4-01 Specification page](../../specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md)
- [🗃️ E-F4-02 Specification ID](../../specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md)
- [📜 D29 Flowcharts are mandatory](../../specs/06-decisions/product/d29-flowcharts-are-mandatory.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/module/spec/` holds the specifications (F4), and `command/` holds one Typer command class per command, holding no logic.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end, and the report it prints is the one S-F4-01 states, a command line output.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): 1,000 specification pages are checked in under 10 seconds (NFR-PERF-03, Proposed).

## ☑️ Acceptance criteria

1. **Given** a tree whose pages all keep their template, **when** `hscaffold spec check` runs, **then** it prints nothing in plain mode and exits 0. ([📏 BR-F4-03](../../specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), [📝 UC-F4-03](../../specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md))
2. **Given** a page with a blank section, **when** the check runs, **then** it exits 1 and names the page and the line of that heading. ([📏 BR-F4-03](../../specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), [📝 UC-F4-03](../../specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md))
3. **Given** two pages with the same ID, **when** the check runs, **then** it reports both files. ([📏 BR-F4-02](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [📝 UC-F4-03](../../specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md))
4. **Given** a page that cites an ID no page holds, **when** the check runs, **then** it reports the line and the ID. ([📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [📝 UC-F4-03](../../specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md))
5. **Given** a link to a missing file and a link to a missing anchor, **when** the check runs, **then** it reports both, and it fetches no remote link. ([📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [📝 UC-F4-03](../../specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md))
6. **Given** a page with no breadcrumb or no footer, or one absent from the Contents of its folder, **when** the check runs, **then** it reports the page or the folder README. ([📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [📝 UC-F4-03](../../specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md))
7. **Given** a use case or a flow with no `flowchart` or no `sequenceDiagram` block, or with an empty one, **when** the check runs, **then** it reports it under the flowcharts check. ([📏 BR-F4-07](../../specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md), [📝 UC-F4-03](../../specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md))
8. **Given** a folder that does not exist, **when** the command runs, **then** it names `specs.folder` and exits 2. ([📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [📝 UC-F4-03](../../specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md))
9. **Given** the repository's own `docs/specs/`, **when** the check runs for the first time, **then** every finding is fixed or listed in this ticket. ([📏 BR-F4-03](../../specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), [📝 UC-F4-03](../../specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md))

## 🚫 Out of scope

- The semantic checks (wording, glossary, drift, contradictions), see [T3.32](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) and the tickets after it.
- The retro-spec inventory, coverage and gate, see [T3.08](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The checks of mock-ups and screenshots, see [T3.12](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- Page creation, see [T3.06](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).

## 🧐 Assumptions

- The command name `hscaffold spec check` and its exit codes (0, 1, 2) are Proposed in UC-F4-03 and the roadmap row; the ticket takes them as written there, to be confirmed by the owner.
- The options `--path`, `--changed --base`, `--format json` and `--summary`, and `specs.checks`, are Proposed alternatives in UC-F4-03 and not in the roadmap row; the most conservative option is taken: they are not delivered unless the plan flags them for the reviewer.
- The 10 second budget for 1,000 pages is Proposed (NFR-PERF-03).
- The ticket graph gives T3.07 no prerequisite, so templates and page creation of T3.05 and T3.06 are taken as already merged on `develop`.
