# 🎫 T3.06: Page creation with its next free ID

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.06](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09), no fixed dates (sprints are ordering groups): Rules, enforcement, the specifications folder, packs and the bootstrap harness fixes
- **Epic:** [E3.2 Specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the folder from the templates, page creation, the checks and the retro-specs

## 🔭 What it delivers

- A page created from the template of its kind (the project's override if there is one, else the shipped one) with the next free ID of its kind and owner, as [UC-F4-02](../../specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md) states, in `src/hscaffold/module/spec/page/`.
- The allocation of the next ID, the highest number of the kind and owner plus one and never one a page held before, under a lock, as [E-F4-02](../../specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md) and [BR-F4-02](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md) state, in `src/hscaffold/module/spec/id/`.
- The page's breadcrumb, its footer and its row in the Contents of its folder README, with the status `⬜ to specify`, as [E-F4-01](../../specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md) states.
- The command `hscaffold spec new <kind> <title>` (name Proposed), in `src/hscaffold/command/spec/new.py`, holding no logic.
- The tests in `tests/module/spec/page/` and `tests/module/spec/id/`.

## 📚 Features, use cases and business rules

- [📝 UC-F4-02 Create a page with its next free ID](../../specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md)
- [📏 BR-F4-01 One page per item, with its ID](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)
- [📏 BR-F4-02 IDs never change and are never reused](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)
- [📏 BR-F4-03 A page keeps its template's sections, in order, none blank](../../specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md)
- [📏 BR-F4-06 A project may override the templates](../../specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)
- [🗃️ E-F4-01 Specification page](../../specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md)
- [🗃️ E-F4-02 Specification ID](../../specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md)
- [📜 D25 Specification templates adapted to a developer tool](../../specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/module/spec/` holds the specifications (F4), and `command/` holds one Typer command class per command, holding no logic.
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md): a failed run writes nothing and takes no ID.

## 🖥️ Screens touched

- ➖ No screen: the command prints one line per page, `<ID> <path>` (UC-F4-02, "Terminal screens").

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): allocation is under a lock and safe when several agents create pages at once, and a failed write takes no ID (UC-F4-02, "Non-functional notes").
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): file names are valid on Windows, macOS and Linux (UC-F4-02, criterion 6).

## ☑️ Acceptance criteria

1. **Given** a folder whose last business rule of F4 is `BR-F4-07`, **when** `hscaffold spec new br --owner F4 --title "X"` runs, **then** the new page is `BR-F4-08` and its file name starts `br-f4-08-`. ([📏 BR-F4-02](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [📝 UC-F4-02](../../specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md))
2. **Given** `BR-F4-03` was deleted, **when** a rule of F4 is created, **then** its ID is the one after the highest, and `BR-F4-03` is not reused. ([📏 BR-F4-02](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [📝 UC-F4-02](../../specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md))
3. **Given** the page of criterion 1, **when** it is read, **then** it holds the sections of its template in order, the status `⬜ to specify`, its breadcrumb and its footer, its previous page links to it, and its row is in the Contents of its folder README. ([📏 BR-F4-03](../../specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), [📝 UC-F4-02](../../specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md))
4. **Given** two runs started at the same time for the same kind and owner, **when** both finish, **then** their IDs differ and neither is lost. ([📏 BR-F4-02](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [📝 UC-F4-02](../../specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md))
5. **Given** an unknown kind, **when** the command runs, **then** it creates nothing, lists the kinds and exits with 2. ([📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [📝 UC-F4-02](../../specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md))
6. **Given** an owner with no folder, **when** the command runs, **then** it creates no folder and names the one expected. ([📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [📝 UC-F4-02](../../specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md))
7. **Given** the project overrides the business rule template, **when** a rule is created, **then** the page has the override's sections. ([📏 BR-F4-06](../../specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md), [📝 UC-F4-02](../../specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md))
8. **Given** a write that fails or a Contents that cannot be parsed, **when** the command runs, **then** no page, no navigation change and no Contents row is written, the ID is not taken, and the reason is printed. ([📏 BR-F4-02](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [📝 UC-F4-02](../../specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md))

## 🚫 Out of scope

- The checks of sections, IDs, links and navigation, which later verify the new page, see [T3.07](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The specifications folder and its templates, see [T3.05](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The GUI screen and list-view templates, see [T3.09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- Pages drawn from the code (`--from-code`), see [T3.08](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).

## 🧐 Assumptions

- The command name `hscaffold spec new`, its options (`--owner`, `--title`, `--batch`), the list of kinds, `specs.folder` and exit code 2 are Proposed in UC-F4-02 and the roadmap row; this ticket takes them as written there, to be confirmed by the owner.
- How a deleted ID is remembered (the file system alone, or a record of retired IDs) is left to this ticket by UC-F4-02 and BR-F4-02; the Proposed option, a record kept beside the folder README, is taken.
- The lock timeout `specs.lock-timeout-s` is Proposed; the batch file (`--batch`) is in UC-F4-02 but not in the roadmap row, so it is taken as part of this ticket and flagged for the reviewer.
- The paths are those of the roadmap row (`src/hscaffold/module/spec/page/`, `module/spec/id/`, `command/spec/new.py`).
