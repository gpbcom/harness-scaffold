# 🎫 T3.35: What a change touches: `spec impact`

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.35](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.5 Specification safety checks](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the clarification question, the wording, glossary, drift, contradiction and measurability checks, `spec impact` and change proposals as deltas, all asking and never refusing

## 🔭 What it delivers

- The command `hscaffold spec impact <ID>` (name Proposed), read-only, that lists every page, ticket, task, test and file that cites the ID, grouped by kind with the line of each citation, as [UC-F4-10](../../specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) states, in `src/hscaffold/module/spec/impact/`.
- The command class in `src/hscaffold/command/spec/impact.py`, holding no logic, as the [repository layout](../../specs/03-technical/repository-layout.md) states.
- An unknown ID reported with the closest IDs and a non-zero exit code, and nothing written on any run.
- The tests in `tests/module/spec/impact/`.

## 📚 Features, use cases and business rules

- [📝 UC-F4-10 List what a change touches](../../specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md)
- [📏 BR-F4-01 One page per item, with its ID](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)
- [📏 BR-F4-02 IDs never change and are never reused](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)
- [🗃️ E-F4-01 Specification page](../../specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md)
- [🗃️ E-F4-02 Specification ID](../../specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/module/spec/` holds the specifications (F4), and `command/` holds one Typer command class per command, holding no logic.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end, and the list it prints is plain lines in the layout of the S-F4-01 Specification check report, a command line output.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md): about 1,000 pages and 500 tickets listed in under 10 seconds (UC-F4-10 non-functional notes, Proposed).

## ☑️ Acceptance criteria

1. **Given** an ID cited by two pages, one ticket and one test, **when** `hscaffold spec impact <ID>` runs, **then** the four items are listed by kind with their lines and the exit code is 0. ([📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [📝 UC-F4-10](../../specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md))
2. **Given** an allocated ID that nothing cites, **when** the command runs, **then** it prints "Nothing cites <ID>." and exits 0. ([📏 BR-F4-02](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [📝 UC-F4-10](../../specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md))
3. **Given** an unallocated ID, **when** the command runs, **then** it names the ID, lists the closest IDs and exits 2. ([📏 BR-F4-02](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [📝 UC-F4-10](../../specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md))
4. **Given** `--format json`, **when** the command runs, **then** the output is valid JSON with the same items. ([📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [📝 UC-F4-10](../../specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md))
5. **Given** several IDs on the command line, **when** the command runs, **then** the union of their citing items is printed. ([📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [📝 UC-F4-10](../../specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md))
6. **Given** a ticket folder that is unreadable, **when** the command runs, **then** a warning names it and the rest is listed. ([📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [📝 UC-F4-10](../../specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md))
7. **Given** any run, **when** it ends, **then** no file changed, and two runs print the same text, sorted by kind, path and line. ([📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [📝 UC-F4-10](../../specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md))
8. **Given** this repository's specifications, **when** the command runs on an ID they cite, **then** the pages that cite it are listed. ([📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [📝 UC-F4-10](../../specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md))

## 🚫 Out of scope

- Contradictions across the specifications, which use the ID graph, see [T3.36](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- Change proposals as deltas, see [T3.37](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The structural checks of the specifications, see [T3.07](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- Resolving a source ID of another tool through the import map, which belongs to the import of [UC-F2-08](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md).

## 🧐 Assumptions

- The command name `hscaffold spec impact`, the options `--format text|json` and the repeated ID are Proposed in UC-F4-10 and the roadmap row; the ticket takes them as written there, to be confirmed by the owner.
- The 10 second budget for about 1,000 pages and 500 tickets is Proposed in UC-F4-10.
- The ticket graph gives T3.35 the prerequisite T3.07, so the page and ID reading of the checks is taken as merged on `develop`.
- The spec pages of this repository state the exit code 2 for an unknown ID, while the roadmap row says only "non-zero"; the ticket follows UC-F4-10 (2).
- The resolution through the import map (UC-F4-10 step 3) is left to the ticket that delivers the import, as the roadmap row does not name it.
