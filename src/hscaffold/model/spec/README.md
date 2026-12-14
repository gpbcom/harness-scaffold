<p align="center">
  <h1 align="center">🧾 <code>model/spec/</code></h1>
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
> [`template/`](template/). T3.06 writes the models of the page creation: `SpecKind` with its enum `SpecOwnerKind`, under
> [`kind/`](kind/), `SpecId`, under [`id/`](id/), and `SpecPageRequest`, under [`page/`](page/), each with its exceptions.
> The reading of `templates.yaml` and of `kinds.yaml`, and the writing of the pages, are in the module
> [`module/spec/`](../../../module/spec/README.md). The roadmap is in [the roadmap](../../../../docs/specs/00-vision/roadmap/README.md).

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
the models that describe them, one entity per folder, as the
[one folder per entity](../../../../docs/specs/06-decisions/technical/d580-one-folder-per-entity.md) rule asks:

| Folder | Entity | Holds |
| --- | --- | --- |
| [`template/`](template/) | `SpecTemplate` | One entry of a `templates.yaml`: its id, its version, its kind, the template file it is read from and the path it is written to |
| [`kind/`](kind/) | `SpecKind` | One kind of page of `kinds.yaml`: its code, its ID prefix, its template, its icon, its section and folder, and the kind of its owner |
| [`id/`](id/) | `SpecId` | One ID of a page, such as `BR-F4-07` or `D25`: its prefix, its owner, its number and its width |
| [`page/`](page/) | `SpecPageRequest` | One page asked for by `spec new`: its kind, its owner and its title |

The enum of the template folder, `SpecTemplateKind`, is in [`template/enums.py`](template/enums.py), the enum of the kind
folder, `SpecOwnerKind`, is in [`kind/enums.py`](kind/enums.py), and the exceptions of each folder are in its
`exception/` folder. The models deliver the following specifications:

| Delivers | Specification |
| --- | --- |
| The layout of the template and override folders, with the file each template is read from | [I-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) |
| The specification templates, adapted to a developer tool | [D25](../../../../docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md) |
| Every use case and every flow has its flowchart, so a template of a page holds the flowchart section | [BR-F4-07](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md) |
| The layer rule of the models | [D37](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) |
| Create a page with its next free ID: the kind, the ID and the request of one page | [UC-F4-02](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md) |
| One page per item, with its ID | [BR-F4-01](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md) |
| The ID of a page, the data of a specification ID | [E-F4-02](../../../../docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md) |
| The page of a specification, the data it holds | [E-F4-01](../../../../docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md) |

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
- **Every kind of page has one prefix, one template and one place.** A kind of `kinds.yaml` names its ID prefix, its
  template, its icon, the section and the folder its pages go in, and whether its pages belong to a functional capability,
  a technical capability or nobody, so that a page of a kind is always written where its kind says
  ([BR-F4-01](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)).
- **An ID is one text.** Its prefix, its owner when it has one, and its zero-padded number make the text of the ID, such as
  `BR-F4-07`, or `D25` for a kind with no owner, so that the same ID is always written the same way
  ([BR-F4-02](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)).
- **A page request holds one title on one line.** A request names the kind, the owner and the title of one page. A title
  that holds a line break is refused, so that the title fits the first line of the page and of its index row.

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

### The template entry

1. **The entry is read.** A `templates.yaml` lists one entry per template. Each entry is passed to `SpecTemplate`, whose
   fields are `id`, `version`, `kind`, `file`, `target` and `required-sections` (read by its alias), in
   [`template.py`](template/template.py). Any other key is refused, because the model forbids extra keys.
2. **The id and the version are checked.** `validate_id` strips the id and matches it against `ID_PATTERN`, a lower-case
   kebab-case string. `validate_version` strips the version and refuses an empty one. Each raises its own exception,
   `SESpecTemplateInvalidId` or `SESpecTemplateInvalidVersion`, with the value it got and what it must be.
3. **The kind is checked.** `validate_kind` accepts a `SpecTemplateKind` as it is, or one of its values, `page` or
   `readme`, from [`enums.py`](template/enums.py). Any other value raises `SESpecTemplateInvalidKind`, which lists
   the allowed values.
4. **The paths are checked.** `validate_file` and `validate_target` call the same helper, which refuses a path that is
   empty, holds a backslash, is absolute, starts with a drive letter, or has an empty, `.` or `..` segment. Such a path
   raises `SESpecTemplateInvalidFile` or `SESpecTemplateInvalidTarget`.
5. **The required sections are checked.** `validate_required_sections` turns a missing value into an empty list, and
   refuses anything that is no list or holds an item that does not start with `## `, with
   `SESpecTemplateInvalidRequiredSections`.
6. **The model is frozen.** Once every field is valid, the `SpecTemplate` is frozen, so that the rest of the engine reads
   the same entry from every place that uses it.

### The kinds, the IDs and the page requests

```mermaid
flowchart LR
    kinds[kinds.yaml entry] --> kind[SpecKind]
    kind --> ksec{prefix, template, icon, section are valid?}
    kind --> kown{folder agrees with the owner kind?}
    req[spec new arguments] --> request[SpecPageRequest]
    request --> rkind{kind is text, lower-cased}
    request --> rtitle{title is one line?}
    id[prefix, owner, number] --> sid[SpecId]
    sid --> text[The text: BR-F4-07, or D25 with no owner]
```

1. **The kind is read.** [`SpecKind`](kind/kind.py) is one entry of `kinds.yaml`, with the fields `code`, `prefix`,
   `template`, `icon`, `section`, `folder`, `owner` and `digits`. `code` is a lower-case word, `prefix` an upper-case word,
   and `template` a kebab-case id. `digits` is between `1` and `4`. A `folder` is refused when the owner is `none` and
   required otherwise, which `validate_owner_folder` checks across the fields. The kind of owner is a
   [`SpecOwnerKind`](kind/enums.py): `functional`, `technical` or `none`. Each refusal raises an `SESpecKindInvalid...`
   exception that names the field.
2. **The ID is built.** [`SpecId`](id/id.py) holds a prefix, an optional owner, a number of at least `1` and a `digits`
   width. Its `text` joins the parts with dashes, and an ID with no owner has none, as `D25`. Its `slug` is the text in
   lower case, which the file name of a page uses.
3. **The request is read.** [`SpecPageRequest`](page/request.py) takes `kind`, `owner` and `title`. The kind is stripped
   and lower-cased, the owner stripped and upper-cased, and an empty owner becomes `None`. A title is stripped and refused
   when it is empty or holds a carriage return or a line feed. Each refusal raises an `SESpecPageRequest...` exception.

The models do not check the owner against the catalogue: [`module/spec/`](../../../module/spec/README.md) does, because it
knows the folders on disk.

## 🕸️ Code graph

![graphify graph of specs](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are `SpecKind` (16 edges),
`SEInvalidSpecKindException` (11), `SpecTemplate` (11) and `SpecId` (10); the
[graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/spec
```

## 📁 Structure

```text
spec/
├── __init__.py                          # The package of the specification models
└── template/
    ├── __init__.py                      # The package of the template model
    ├── enums.py                         # SpecTemplateKind: page or readme
    ├── template.py                      # SpecTemplate: one entry of templates.yaml
    └── exception/
        ├── __init__.py                  # Re-exports the exceptions, sorted
        └── spec_template_exceptions.py  # The base exception and one per field
├── kind/
│   ├── __init__.py                      # The package of the kind model
│   ├── enums.py                         # SpecOwnerKind: functional, technical or none
│   ├── kind.py                          # SpecKind: one kind of page of kinds.yaml
│   └── exception/
│       ├── __init__.py                  # Re-exports the exceptions, sorted
│       └── spec_kind_exceptions.py      # The base exception and one per field
├── id/
│   ├── __init__.py                      # The package of the ID model
│   ├── id.py                            # SpecId: one ID of a page, with its text and its slug
│   └── exception/
│       ├── __init__.py                  # Re-exports the exceptions, sorted
│       └── spec_id_exceptions.py        # The base exception and one per field
└── page/
    ├── __init__.py                      # The package of the page request model
    ├── request.py                       # SpecPageRequest: the kind, the owner and the title of one page
    └── exception/
        ├── __init__.py                  # Re-exports the exceptions, sorted
        └── spec_page_request_exceptions.py  # The base exception and one per field
```

## 🧪 Testing

```bash
uv run pytest tests/model/spec -n 2
```

## 📖 Related documentation

- [UC-F4-02, create a page with its next free ID](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), and [E-F4-02, the specification ID](../../../../docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md)
- [I-T07-01, the template and override layout](../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)
- [D25, the specification templates adapted to a developer tool](../../../../docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md)
- [BR-F4-07, every use case and every flow has its flowchart](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)
- [D37, Pydantic models, layers and no classmethods](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)
- [`model/managed/`](../managed/README.md), the models of managed files, which share the same conventions
