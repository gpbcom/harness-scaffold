<p align="center">
  <h1 align="center">🧾 <code>models/specs/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The models of the specification templates</b>: one <b>template entry</b> of a <b>templates.yaml</b>, with its
  <b>kind</b> of page, and a <b>Pydantic model</b> that <b>refuses</b> a bad field and says <b>which field</b> is wrong and
  <b>what it must be</b>.
</p>

> [!NOTE]
> **Status:** T3.05 writes the model `SpecTemplate`, the enum `SpecTemplateKind` and its exceptions, under
> [`spec_templates/`](spec_templates/). The reading of `templates.yaml` and the writing of the pages from these templates
> are left to the tickets that use these models, on the [roadmap](../../../../docs/specs/00-vision/roadmap/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🧪 Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

Harness-Scaffold ships templates for the pages of its specifications, and a project may override them. This folder holds
the models that describe one shipped template, one entity per folder, as the
[one folder per entity](../../../../docs/specs/06-decisions/technical/d580-one-folder-per-entity.md) rule asks:

| Folder | Entity | Holds |
| --- | --- | --- |
| [`spec_templates/`](spec_templates/) | `SpecTemplate` | One entry of a `templates.yaml`: its id, its version, its kind, the template file it is read from and the path it is written to |

The enum of the folder, `SpecTemplateKind`, is in [`spec_templates/enums.py`](spec_templates/enums.py), and the
exceptions of the model are in [`spec_templates/exceptions/`](spec_templates/exceptions/). The models deliver the
following specifications:

| Delivers | Specification |
| --- | --- |
| The layout of the template and override folders, with the file each template is read from | [I-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) |
| The specification templates, adapted to a developer tool | [D25](../../../../docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md) |
| Every use case and every flow has its flowchart, so a template of a page holds the flowchart section | [BR-F4-07](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md) |
| The layer rule of the models | [D37](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) |

## 💼 Business logic

- **Every shipped template is identified and versioned.** A template has a kebab-case id and a version, so that a project
  knows which template wrote each page and when it changed, and the id is the name a project uses to override it.
- **Every template writes inside the specifications.** Its `target` is a relative path under the specifications folder,
  and its `file` is a relative path under the folder of `templates.yaml`. A template cannot read or write outside them.
- **Every page the template writes has the sections it must hold.** Its `required-sections` are level-two headings, so a
  page cannot be written without the sections the method asks for ([BR-F4-07](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)).
- **Only the two kinds of the tool are accepted.** A template makes a page of the specifications or a README of a folder,
  as [D25](../../../../docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md) decides, and no
  ERP-only kind.

## ⚙️ How it works

```mermaid
flowchart LR
    yaml[templates.yaml entry] --> model[SpecTemplate]
    model --> id{id is kebab-case?}
    model --> paths{file and target are relative?}
    model --> kind{kind is page or readme?}
    model --> sections{required-sections are ## headings?}
    id -- no --> err[SE exception naming the field]
    paths -- no --> err
    kind -- no --> err
    sections -- no --> err
    id -- yes --> ok[Frozen SpecTemplate]
    paths -- yes --> ok
    kind -- yes --> ok
    sections -- yes --> ok
```

1. **The entry is read.** A `templates.yaml` lists one entry per template. Each entry is passed to `SpecTemplate`, whose
   fields are `id`, `version`, `kind`, `file`, `target` and `required-sections` (read by its alias), in
   [`spec_template.py`](spec_templates/spec_template.py). Any other key is refused, because the model forbids extra keys.
2. **The id and the version are checked.** `validate_id` strips the id and matches it against `ID_PATTERN`, a lower-case
   kebab-case string. `validate_version` strips the version and refuses an empty one. Each raises its own exception,
   `SESpecTemplateInvalidId` or `SESpecTemplateInvalidVersion`, with the value it got and what it must be.
3. **The kind is checked.** `validate_kind` accepts a `SpecTemplateKind` as it is, or one of its values, `page` or
   `readme`, from [`enums.py`](spec_templates/enums.py). Any other value raises `SESpecTemplateInvalidKind`, which lists
   the allowed values.
4. **The paths are checked.** `validate_file` and `validate_target` call the same helper, which refuses a path that is
   empty, holds a backslash, is absolute, starts with a drive letter, or has an empty, `.` or `..` segment. Such a path
   raises `SESpecTemplateInvalidFile` or `SESpecTemplateInvalidTarget`.
5. **The required sections are checked.** `validate_required_sections` turns a missing value into an empty list, and
   refuses anything that is no list or holds an item that does not start with `## `, with
   `SESpecTemplateInvalidRequiredSections`.
6. **The model is frozen.** Once every field is valid, the `SpecTemplate` is frozen, so that the rest of the engine reads
   the same entry from every place that uses it.

## 🕸️ Code graph

![graphify graph of specs](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `SpecTemplate` (12 edges),
`SEInvalidSpecTemplateException` (9 edges) and `SpecTemplateKind` (6 edges); the
[graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/specs
```

## 📁 Structure

```text
specs/
├── __init__.py                              # The package of the specification models
└── spec_templates/
    ├── __init__.py                          # The package of the template model
    ├── enums.py                             # SpecTemplateKind: page or readme
    ├── spec_template.py                     # SpecTemplate: one entry of templates.yaml
    └── exceptions/
        ├── __init__.py                      # Re-exports the exceptions, sorted
        └── spec_template_exceptions.py      # The base exception and one per field
```

## 🧪 Testing

```bash
uv run pytest tests/models/specs -n 2
```

## 📖 Related documentation

- [I-T07-01, the template and override layout](../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)
- [D25, the specification templates adapted to a developer tool](../../../../docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md)
- [BR-F4-07, every use case and every flow has its flowchart](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)
- [D37, Pydantic models, layers and no classmethods](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)
- [`models/managed/`](../managed/README.md), the models of managed files, which share the same conventions
