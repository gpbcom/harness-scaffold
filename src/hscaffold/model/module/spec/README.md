<p align="center">
  <h1 align="center">🧾 <code>model/spec/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The models of the specification templates and checks</b>: one <b>template entry</b> of a <b>templates.yaml</b>, with its
  <b>kind</b> of page, and a <b>Pydantic model</b> that <b>refuses</b> a bad field and says <b>which field</b> is wrong and
  <b>what it must be</b>, and the <b>finding</b> of a check, one breach with its page and its line.
</p>

> [!NOTE]
> **Status:** T3.05 writes the model `SpecTemplate`, the enum `SpecTemplateKind` and its exceptions, under
> [`template/`](template/). T3.06 writes the models of the page creation: `SpecKind` with its enum `SpecOwnerKind`, under
> [`kind/`](kind/), `SpecId`, under [`id/`](id/), and `SpecPageRequest`, under [`page/`](page/), each with its exceptions.
> T3.07 writes the models of the checks: `SpecFinding` and the enum `SpecCheckName`, under [`check/`](check/), each with its
> exceptions. The reading of `templates.yaml` and of `kinds.yaml`, the writing of the pages and the checks themselves are in
> the module [`module/spec/`](../../../module/spec/README.md). The roadmap is in [the roadmap](../../../../../docs/specs/00-vision/roadmap/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🧪 Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

Harness-Scaffold ships templates for the pages of its specifications, and a project may override them. The checks of the
specifications report what is wrong in them. This folder holds the models that describe both, one entity per folder, as the
one folder per entity (D580, a decision of SimpleERP with no page here) rule asks:

| Folder | Entity | Holds |
| --- | --- | --- |
| [`template/`](template/) | `SpecTemplate` | One entry of a `templates.yaml`: its id, its version, its kind, the template file it is read from and the path it is written to |
| [`kind/`](kind/) | `SpecKind` | One kind of page of `kinds.yaml`: its code, its ID prefix, its template, its icon, its section and folder, and the kind of its owner |
| [`id/`](id/) | `SpecId` | One ID of a page, such as `BR-F4-07` or `D25`: its prefix, its owner, its number and its width |
| [`page/`](page/) | `SpecPageRequest` | One page asked for by `spec new`: its kind, its owner and its title |
| [`check/`](check/) | `SpecFinding` | One breach found by `spec check`: the page, the line, the check and the message |

The enum of the template folder, `SpecTemplateKind`, is in [`template/enums.py`](template/enums.py), the enum of the kind
folder, `SpecOwnerKind`, is in [`kind/enums.py`](kind/enums.py), the enum of the check folder, `SpecCheckName`, is in
[`check/enums.py`](check/enums.py), and the exceptions of each folder are in its `exception/` folder. The models deliver
the following specifications:

| Delivers | Specification |
| --- | --- |
| The layout of the template and override folders, with the file each template is read from | [I-T07-01](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) |
| The specification templates, adapted to a developer tool | [D25](../../../../../docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md) |
| Every use case and every flow has its flowchart, so a template of a page holds the flowchart section | [BR-F4-07](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md) |
| The layer rule of the models | [D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) |
| Create a page with its next free ID: the kind, the ID and the request of one page | [UC-F4-02](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md) |
| One page per item, with its ID | [BR-F4-01](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md) |
| The ID of a page, the data of a specification ID | [E-F4-02](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md) |
| The page of a specification, the data it holds | [E-F4-01](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md) |
| Check the specifications, and report each breach with its page and its line | [UC-F4-03](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md) |
| The report of the check: one line per breach, and the exit code | [S-F4-01](../../../../../docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md) |

## 💼 Business logic

- **Every shipped template is identified and versioned.** A template has a kebab-case id and a version, so that a project
  knows which template wrote each page and when it changed, and the id is the name a project uses to override it.
- **Every template writes inside the specifications.** Its `target` is a relative path under the specifications folder,
  and its `file` is a relative path under the folder of `templates.yaml`. A template cannot read or write outside them.
- **Every page the template writes has the sections it must hold.** Its `required-sections` are level-two headings, so a
  page cannot be written without the sections the method asks for ([BR-F4-07](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)).
- **Only the two kinds of the tool are accepted.** A template makes a page of the specifications or a README of a folder,
  as [D25](../../../../../docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md) decides, and no
  ERP-only kind.
- **Every kind of page has one prefix, one template and one place.** A kind of `kinds.yaml` names its ID prefix, its
  template, its icon, the section and the folder its pages go in, and whether its pages belong to a functional capability,
  a technical capability or nobody, so that a page of a kind is always written where its kind says
  ([BR-F4-01](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)).
- **An ID is one text.** Its prefix, its owner when it has one, and its zero-padded number make the text of the ID, such as
  `BR-F4-07`, or `D25` for a kind with no owner, so that the same ID is always written the same way
  ([BR-F4-02](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)).
- **A page request holds one title on one line.** A request names the kind, the owner and the title of one page. A title
  that holds a line break is refused, so that the title fits the first line of the page and of its index row.
- **A finding names one check and one place.** A finding names the check that found it, one of five names, and the page and
  the line it is about. The page is a relative path with forward slashes that stays inside the specifications folder, and
  the message is one non-empty line, so that a report prints each breach on one line.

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
    request --> rkind{kind is text, lower-cased?}
    request --> rtitle{title is one line?}
    id[prefix, owner, number] --> sid[SpecId]
    sid --> text[The text: BR-F4-07, or D25 with no owner]
```

1. **The kind is read.** [`SpecKind`](kind/kind.py) is one entry of `kinds.yaml`, with the fields `code`, `prefix`,
   `template`, `icon`, `section`, `folder`, `owner` and `digits`. `code` is a lower-case word, `prefix` an upper-case word,
   and `template` a kebab-case id. `digits` is between `1` and `4`. A `folder` is refused when the owner is `none` and
   required otherwise, which `validate_owner_folder` checks across the fields. The kind of owner is a
   [`SpecOwnerKind`](kind/enums.py): `functional`, `technical` or `none`. Each refusal raises an `SESpecKind...`
   exception that names the field.
2. **The ID is built.** [`SpecId`](id/id.py) holds a prefix, an optional owner, a number of at least `1` and a `digits`
   width. Its `text` joins the parts with dashes, and an ID with no owner has none, as `D25`. Its `slug` is the text in
   lower case, which the file name of a page uses.
3. **The request is read.** [`SpecPageRequest`](page/request.py) takes `kind`, `owner` and `title`. The kind is stripped
   and lower-cased, the owner stripped and upper-cased, and an empty owner becomes `None`. A title is stripped and refused
   when it is empty or holds a carriage return or a line feed. Each refusal raises an `SESpecPageRequest...` exception.

The models do not check the owner against the catalogue: [`module/spec/`](../../../module/spec/README.md) does, because it
knows the folders on disk.

### The finding of a check

```mermaid
flowchart LR
    check[A structural check] --> finding[SpecFinding]
    finding --> page{page is a relative path with /?}
    finding --> line{line is an integer of at least 1?}
    finding --> name{check is one of the five names?}
    finding --> text{message is one line?}
    page -- no --> err[SE exception naming the field]
    line -- no --> err
    name -- no --> err
    text -- no --> err
    page -- yes --> ok[Frozen SpecFinding]
    line -- yes --> ok
    name -- yes --> ok
    text -- yes --> ok
```

1. **The finding is read.** [`SpecFinding`](check/finding/finding.py) takes `page`, `line`, `check` and `message`, and its
   model is frozen and forbids extra keys. Its `page` is a relative path below the specifications folder, with forward
   slashes, and it is refused when it is empty, absolute, holds a drive letter, a backslash or an empty, `.` or `..` segment,
   with `SESpecFindingInvalidPage`.
2. **The line is checked.** `line` is an integer of at least `LINE_MIN`, which is `1`. A boolean is refused, because Python
   reads it as an integer, with `SESpecFindingInvalidLine`.
3. **The check is checked.** `check` is a [`SpecCheckName`](check/enums.py) or its value: `sections`, `ids`, `links`,
   `navigation` or `flowcharts`. Any other value raises `SESpecFindingInvalidCheck`, which lists the allowed values.
4. **The message is checked.** `message` is stripped and refused when it is empty or holds a line break, with
   `SESpecFindingInvalidMessage`.

### The fields

Every model forbids extra keys, is frozen, and validates its defaults.

| Model | Field | Rule | Default |
| --- | --- | --- | --- |
| `SpecTemplate` | `id` | Kebab-case, stripped | none, required |
| | `version` | A non-empty string, stripped | none, required |
| | `kind` | `page` or `readme` (`SpecTemplateKind`) | none, required |
| | `file` | A relative path below the folder of `templates.yaml`: no backslash, drive letter or empty, `.` or `..` segment | none, required |
| | `target` | The same rule, below the specifications folder | none, required |
| | `required-sections` | A list of level-two headings, each starting with `## ` | empty list |
| `SpecKind` | `code` | A lower-case word, stripped | none, required |
| | `prefix` | An upper-case word, stripped | none, required |
| | `template` | A kebab-case template ID | none, required |
| | `icon` | A non-empty string | none, required |
| | `section` | A relative path below the specifications folder | none, required |
| | `folder` | A kebab-case folder name, absent when the owner is `none` and present otherwise | `None` |
| | `owner` | `functional`, `technical` or `none` (`SpecOwnerKind`) | none, required |
| | `digits` | An integer from 1 to 4 | `2` |
| `SpecId` | `prefix` | An upper-case word | none, required |
| | `owner` | `F` and a number not starting with zero, or `T` and two digits, such as `F4` or `T07` | `None` |
| | `number` | An integer of at least 1 | none, required |
| | `digits` | An integer from 1 to 4, the width the number is zero-padded to | `2` |
| `SpecPageRequest` | `kind` | A non-empty string, stripped and lower-cased | none, required |
| | `owner` | A string, stripped and upper-cased | `None` |
| | `title` | A non-empty string on one line, stripped | none, required |
| `SpecFinding` | `page` | A relative path below the specifications folder, with forward slashes | none, required |
| | `line` | An integer from 1 | none, required |
| | `check` | `sections`, `ids`, `links`, `navigation` or `flowcharts` (`SpecCheckName`) | none, required |
| | `message` | A non-empty string on one line, stripped | none, required |

`SpecId` has two read-only properties: `text`, such as `BR-F4-07`, or `D25` with no owner, and `slug`, its lower case.

### The exceptions

Each model has one file of exceptions in the `exception/` folder beside it. Its first class is the base,
`SEInvalid<Model>Exception`, which derives from `SEInvalidModelException`. Every other class is named
`SE<Model>Invalid<Field>` and is raised by the validator of that field. `SESpecKindInvalidFolder` is also raised by
the cross-field check of the folder and the owner.

| Model | Base and field exceptions |
| --- | --- |
| `SpecTemplate` | [`SEInvalidSpecTemplateException`](template/exception/spec_template_exceptions.py) and `SESpecTemplateInvalidFile`, `SESpecTemplateInvalidId`, `SESpecTemplateInvalidKind`, `SESpecTemplateInvalidRequiredSections`, `SESpecTemplateInvalidTarget`, `SESpecTemplateInvalidVersion` |
| `SpecKind` | [`SEInvalidSpecKindException`](kind/exception/spec_kind_exceptions.py) and `SESpecKindInvalidCode`, `SESpecKindInvalidDigits`, `SESpecKindInvalidFolder`, `SESpecKindInvalidIcon`, `SESpecKindInvalidOwner`, `SESpecKindInvalidPrefix`, `SESpecKindInvalidSection`, `SESpecKindInvalidTemplate` |
| `SpecId` | [`SEInvalidSpecIdException`](id/exception/spec_id_exceptions.py) and `SESpecIdInvalidDigits`, `SESpecIdInvalidNumber`, `SESpecIdInvalidOwner`, `SESpecIdInvalidPrefix` |
| `SpecPageRequest` | [`SEInvalidSpecPageRequestException`](page/exception/spec_page_request_exceptions.py) and `SESpecPageRequestInvalidKind`, `SESpecPageRequestInvalidOwner`, `SESpecPageRequestInvalidTitle` |
| `SpecFinding` | [`SEInvalidSpecFindingException`](check/finding/exception/spec_finding_exceptions.py) and `SESpecFindingInvalidCheck`, `SESpecFindingInvalidLine`, `SESpecFindingInvalidMessage`, `SESpecFindingInvalidPage` |

## 🕸️ Code graph

![graphify graph of specs](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its most connected nodes are `SpecKind` (15 edges),
`SEInvalidSpecKindException` (11), `SpecTemplate` (11), `SpecId` (10) and `SpecFinding` (8), the finding of a check, and
`SpecCheckName` (6).

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/spec
```

## 📁 Structure

```text
spec/
├── __init__.py                              # The package of the specification models
├── check/
│   ├── __init__.py                          # The package of the check models
│   ├── enums.py                             # SpecCheckName: sections, ids, links, navigation or flowcharts
│   └── finding/
│       ├── __init__.py                      # The package of the finding model
│       ├── finding.py                       # SpecFinding: one breach, with its page, its line, its check and its message
│       └── exception/
│           ├── __init__.py                  # Re-exports the exceptions, sorted
│           └── spec_finding_exceptions.py   # The base exception and one per field
├── id/
│   ├── __init__.py                          # The package of the ID model
│   ├── id.py                                # SpecId: one ID of a page, with its text and its slug
│   └── exception/
│       ├── __init__.py                      # Re-exports the exceptions, sorted
│       └── spec_id_exceptions.py            # The base exception and one per field
├── kind/
│   ├── __init__.py                          # The package of the kind model
│   ├── enums.py                             # SpecOwnerKind: functional, technical or none
│   ├── kind.py                              # SpecKind: one kind of page of kinds.yaml
│   └── exception/
│       ├── __init__.py                      # Re-exports the exceptions, sorted
│       └── spec_kind_exceptions.py          # The base exception and one per field
├── page/
│   ├── __init__.py                          # The package of the page request model
│   ├── request.py                           # SpecPageRequest: the kind, the owner and the title of one page
│   └── exception/
│       ├── __init__.py                      # Re-exports the exceptions, sorted
│       └── spec_page_request_exceptions.py  # The base exception and one per field
└── template/
    ├── __init__.py                          # The package of the template model
    ├── enums.py                             # SpecTemplateKind: page or readme
    ├── template.py                          # SpecTemplate: one entry of templates.yaml
    └── exception/
        ├── __init__.py                      # Re-exports the exceptions, sorted
        └── spec_template_exceptions.py      # The base exception and one per field
```

## 🧪 Testing

```bash
uv run pytest tests/model/module/spec -n 2
```

## 📖 Related documentation

- [UC-F4-02, create a page with its next free ID](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), and [E-F4-02, the specification ID](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md)
- [UC-F4-03, check the specifications](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), and its report [S-F4-01](../../../../../docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md)
- [I-T07-01, the template and override layout](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)
- [D25, the specification templates adapted to a developer tool](../../../../../docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md)
- [BR-F4-07, every use case and every flow has its flowchart](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)
- [D37, Pydantic models, layers and no classmethods](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)
- [`model/engine/managed/`](../../engine/managed/README.md), the models of managed files, which share the same conventions
