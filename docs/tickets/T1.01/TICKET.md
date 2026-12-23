# 🎫 T1.01: Template rendering

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T1.01](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04) in [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Phase:** [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Sprint:** [S04](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04), no fixed dates (sprints are ordering groups): Managed files and the adapter interface
- **Epic:** [E1.1 Managed files](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#epics): template rendering, the manifest, the overrides folder and the drift check

## 🔭 What it delivers

- Templates rendered with the project's `harness.yaml`: the same template and configuration give the same bytes on every system, in `src/hscaffold/managed/`, as [REQ-T07-01](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md) states.
- A variable the configuration does not hold is an error that names it and the template, and no file is written, as the `render` operation of [I-T07-01](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) states (`SETemplateVariableMissing`).
- The id and version of each template returned with the rendered text, for the manifest, as [REQ-T07-01](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md) states.
- Text files written as UTF-8 with LF line endings and no byte order mark, as [REQ-T07-05](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md) states.
- Tests in `tests/managed/`.

## 📚 Features, use cases and business rules

- [📌 REQ-T07-01: Templates rendered with the project's configuration](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)
- [📌 REQ-T07-05: Line endings and encodings right on every platform](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)
- [🔌 I-T07-01: Template and override layout](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)
- [🗃️ E-F3-01: Manifest of managed files](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)
- [📜 D15: Managed files plus overrides](../../specs/06-decisions/product/d15-managed-files-plus-overrides.md)

## 🏗️ Technical pages it builds on

- [⚙️ T7 Templates and managed files](../../specs/03-technical/t07-templates-and-managed-files/README.md): the technical capability that holds REQ-T07-01 to REQ-T07-06 and I-T07-01.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `managed/` is "templates, rendering, manifest, overrides, drift (T7)".

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a module of a command line engine, and no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): bytes that differ between two systems for the same generated files: 0; generated text is UTF-8 with `\n` line ends.

## ☑️ Acceptance criteria

1. **Given** a template and a `harness.yaml`, **when** the file is rendered on Windows, macOS and Linux, **then** the bytes are the same. ([REQ-T07-01](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md))
2. **Given** a template that uses a variable the configuration does not hold, **when** it is rendered, **then** rendering stops, the error names the variable and the template, and no file is written. ([REQ-T07-01](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md), [I-T07-01](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md))
3. **Given** a template with an id and a version, **when** a file is rendered, **then** the id and version are returned with the text. ([REQ-T07-01](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md), [E-F3-01](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md))
4. **Given** rendering the same input twice, **when** the second render is compared with the first, **then** they are identical. ([REQ-T07-01](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md))
5. **Given** a template with any line endings, **when** it is rendered and written, **then** the file is written with `\n` and encoded as UTF-8, with no byte order mark. ([REQ-T07-05](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md))
6. **Given** a text that is not valid UTF-8 in a template, **when** it is read, **then** the error names the file. ([REQ-T07-05](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md))
7. **Given** a template that names a template id that does not exist, **when** it is rendered, **then** the error names the template and nothing is written. ([I-T07-01](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md))

## 🚫 Out of scope

- The manifest and its hashes, see [T1.02](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04).
- The overrides folder merged at generation, see [T1.03](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04).
- The drift check and the hash of a file, see [T1.04](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04).
- The templates of each AI coding tool adapter, see [T1.05](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04).

## 🧐 Assumptions

- The roadmap row names no use case, business rule or flow, so the acceptance criteria cite the technical requirements and the interface that state them.
- The rule that a template reads the configuration and nothing else (no file, environment variable, clock or command) is Proposed in REQ-T07-01 and is left out of the criteria.
- The names of I-T07-01 (`render`, `SETemplateVariableMissing`, `SETemplateNotFound`) and the `templates.yaml` metadata are Proposed; the ticket keeps the behaviour and picks no further names.
- The ticket's exact behaviour on a template that is not text (REQ-T07-05, Proposed) is left out.
- The template engine library is not stated by the specifications and the ticket picks none.
- Running the three systems in CI is the work of the CI matrix of P0; this ticket writes tests that run on whichever system runs them.
