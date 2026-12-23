# 🎫 T3.05: Specifications folder from the templates

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.05](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09), no fixed dates (sprints are ordering groups): Rules, enforcement, the specifications folder, packs and the bootstrap harness fixes
- **Epic:** [E3.2 Specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the folder from the templates, page creation, the checks and the retro-specs

## 🔭 What it delivers

- The specifications folder created by `hscaffold spec init` (name Proposed): its root `README.md`, one `README.md` per section and `_templates/` with one template per kind of page, as [UC-F4-01](../../specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md) states, in `src/hscaffold/modules/specs/folders/` and `src/hscaffold/commands/specs/spec_init.py`.
- The templates adapted to a developer tool, shipped by the engine and held in `src/hscaffold/modules/specs/templates/`, as [D25](../../specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md) decides, with the set of this repository's own `docs/specs/_templates/` as its model.
- The folder and its templates written through the managed files of P1, each file recorded in the manifest, as [REQ-T07-02](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md) states.
- A project's own template, placed in its overrides folder, replacing the shipped one of the same kind, as [BR-F4-06](../../specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md) states.
- A second run that changes nothing, as [REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) states.
- The tests in `tests/modules/specs/folders/` and `tests/modules/specs/templates/`.

## 📚 Features, use cases and business rules

- [📝 UC-F4-01 Create the specifications folder](../../specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md)
- [📏 BR-F4-06 A project may override the templates](../../specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)
- [📏 BR-F4-01 One page per item with its ID](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)
- [📏 BR-F4-03 A page keeps its template's sections in order, none blank](../../specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md)
- [📏 BR-F4-07 Every use case and every flow has its flowchart](../../specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)
- [🗃️ E-F4-01 Specification page](../../specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md)
- [📜 D25 Specification templates adapted to a developer tool](../../specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/modules/specs/` holds the specifications (F4), and `commands/` holds one Typer command class per command, holding no logic.
- [🔌 I-T07-01 Template and override layout](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md): the layout of templates and overrides, and `render`, `plan` and `apply`, which write the folder.
- [📌 REQ-T07-01 Templates rendered with the project's configuration](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md): each template is rendered with the project's configuration.
- [📌 REQ-T07-03 Overrides merged at every generation](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md): an override is merged into the render and never changed.
- [📌 REQ-T07-06 Preview of every change](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md): the preview shown before the files are written.
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md): running `spec init` twice changes nothing.

## 🖥️ Screens touched

- ➖ No screen: the command has no screen of its own, only the preview and the done message of the shared kit (UC-F4-01, "Terminal screens").

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): the shipped templates generate in under 5 seconds on a laptop (NFR-PERF-02, Proposed in UC-F4-01).
- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): a second run changes 0 files and a write is whole or not at all (NFR-REL-01, NFR-REL-03).
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the folder is created on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** an empty project with `modules.specs` on, **when** `hscaffold spec init` runs, **then** `docs/specs/README.md`, the section `README.md` files and `_templates/` with one template per kind of page exist, each file recorded in the manifest. ([📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [📝 UC-F4-01](../../specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md))
2. **Given** the folder of criterion 1, **when** the command runs again, **then** no file changes and the manifest is the same. ([📏 BR-F4-06](../../specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md), [📝 UC-F4-01](../../specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md))
3. **Given** an override of `use-case.md` in the overrides folder, **when** the command runs, **then** `_templates/use-case.md` holds the override and the preview marks it "override". ([📏 BR-F4-06](../../specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md), [📝 UC-F4-01](../../specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md))
4. **Given** an override that removes the `## Flowchart` or `## Sequence diagram` section of the use case template, **when** the command runs, **then** it is refused. ([📏 BR-F4-07](../../specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md), [📝 UC-F4-01](../../specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md))
5. **Given** `modules.specs` is off, **when** the command runs, **then** it writes nothing and names the key `modules.specs`. ([📏 BR-F4-06](../../specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md), [📝 UC-F4-01](../../specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md))
6. **Given** `specs.folder` holds a file that is not a specification, **when** the command runs, **then** it stops before writing and names that file. ([📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [📝 UC-F4-01](../../specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md))
7. **Given** a template edited by hand, **when** the command runs, **then** the file is reported as drift and is not overwritten without confirmation. ([📏 BR-F4-06](../../specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md), [📝 UC-F4-01](../../specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md))
8. **Given** a non-interactive run with `--yes`, **when** the command runs, **then** it asks no question and its exit code is 0. ([📏 BR-F4-06](../../specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md), [📝 UC-F4-01](../../specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md))
9. **Given** a missing or invalid `harness.yaml`, **when** the command runs, **then** it prints the file, the key and the fix, writes nothing and exits with code 2. ([📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [📝 UC-F4-01](../../specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md))

## 🚫 Out of scope

- A page created with its next free ID, its breadcrumb, its footer and its Contents row, see [T3.06](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The checks of sections, IDs, links and navigation, see [T3.07](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The retro-specs, see [T3.08](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The GUI screen and list-view templates, added to this set only when a graphical interface is declared, see [T3.09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The three-way merge of an overridden managed file at upgrade, see [T3.29](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).

## 🧐 Assumptions

- The command name `hscaffold spec init`, the keys `modules.specs`, `specs.folder` and `specs.templates`, and exit code 2 for an invalid `harness.yaml` are Proposed in UC-F4-01 and in the roadmap row; this ticket takes them as written there, to be confirmed by the owner.
- The kinds of template are those of this repository's `docs/specs/_templates/` (use case, entity, business rule, flow, terminal screen, persona, requirement, interface, decision, question), as D25 keeps the same kinds adapted to a developer tool; the kinds a pack may add are Proposed and not built here.
- The sections of the generated folder follow UC-F4-01 (vision, users, functional, technical, decisions, questions); which sections each module needs is not settled further, so all those are written.
- The refusal of an override that removes the flowchart sections is stated by BR-F4-06 and D29; where the refusal is made (this command or the checks of T3.07) is not stated, so this ticket refuses it at `spec init` and leaves the check of existing pages to T3.07.
- The 5-second target of NFR-PERF-02 is Proposed and kept as a target only.
