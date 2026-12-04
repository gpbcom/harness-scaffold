<p align="center">
  <h1 align="center">🧾 <code>models/managed/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The models of managed files</b>: one <b>Pydantic model</b> for a <b>template</b> and one for a <b>rendered file</b>,
  each of which <b>refuses</b> a bad field and says <b>which field</b> is wrong and <b>what it must be</b>.
</p>

> [!NOTE]
> **Status:** T1.01 writes the two models of the managed-files domain, `Template` and `RenderedFile`, with their
> exceptions. [`TemplateRenderer`](../../managed/templates/template_renderer.py) builds a `RenderedFile` from a
> `Template`. The manifest that records the id and version of each file is still to come, with the tickets that use it. The domain is specified by
> [T07](../../../../docs/specs/03-technical/t07-templates-and-managed-files/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🧪 Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

A managed file is a file of a project that the engine writes from a template, and that the engine can later check for
drift. This folder holds the two models that describe it: the `Template` the text comes from, and the `RenderedFile`
the text becomes. Each has its own folder, and one entity per folder, as the
[one folder per entity](../../../../docs/specs/06-decisions/technical/d580-one-folder-per-entity.md) rule asks:

| Folder | Entity | Holds |
| --- | --- | --- |
| [`templates/`](templates/) | `Template` | one template, its id, its version and the file it is read from |
| [`rendered_files/`](rendered_files/) | `RenderedFile` | one rendered text, with the id and version of the template that produced it |

The models deliver the following specifications:

| Delivers | Specification |
| --- | --- |
| Templates rendered with the project's configuration, each with an id and a version, returned for the manifest | [REQ-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md) |
| The manifest of managed files, which records the id and version of each file | [E-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md) |
| The layout of the template and override folders | [I-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) |
| The layer rule of the models | [D37](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) |

## 💼 Business logic

- **Every managed file says which template wrote it.** The manifest records the id and the version of the template for
  each file ([E-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)),
  so that a later run knows whether the file is out of date. The `RenderedFile` carries those two values with its text
  ([REQ-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md), criterion 4).
- **A template with no id or no version is refused.** Both are needed to name a template in the manifest, so an empty
  one never reaches a file.
- **The text is kept byte for byte.** A rendered file is written as the template produced it, so the drift check
  compares like with like.

## ⚙️ How it works

The two models do not depend on each other. A `Template` describes where a text comes from, and a `RenderedFile` holds
the text once it exists, with the id and version copied from the template that produced it. The
[`TemplateRenderer`](../../managed/templates/template_renderer.py) builds the `RenderedFile` from a `Template`, and is
the only place that makes one from the other.

```mermaid
flowchart LR
    subgraph models["models/managed"]
        T["Template<br/>id, version, path"]
        R["RenderedFile<br/>text, template_id, template_version"]
    end
    F[("Template file<br/>on disk")]
    X["TemplateRenderer<br/>builds the RenderedFile"]
    M[("Manifest<br/>E-F3-01")]
    F -->|"read from path"| X
    T -->|"describes the file"| X
    X -->|"returns"| R
    R -->|"id and version copied"| M
```

Each model is a frozen Pydantic model with `extra="forbid"`, so an unknown key is refused. The mechanism, in the order
it runs:

1. **Each field is validated by its own validator.** A `@field_validator` named `validate_<field>`, with
   `mode="before"`, reads the raw value and raises its model's own exception. It does not rely on Pydantic's coercion,
   so a number is never turned into a text, and a `bool` is never read as a number.
2. **A failure names the field.** The exception message reads `Invalid <field>: <value>.` followed by what the field
   must be, so the person sees which key is wrong.
3. **The models never log.** They raise, and the code that calls them logs the error at `ERROR` before it exits
   ([D37](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)). They import
   only `hscaffold.models` and `hscaffold.exceptions`.

### 🧩 `Template`

[`templates/template.py`](templates/template.py) holds `Template`, which has three fields:

| Field | Rule | Exception when refused |
| --- | --- | --- |
| `id` | A non-empty string, stripped of its spaces at both ends | `SETemplateInvalidId` |
| `version` | A non-empty string, stripped of its spaces at both ends | `SETemplateInvalidVersion` |
| `path` | A `Path`, or a non-empty string that Pydantic turns into one; a string is stripped | `SETemplateInvalidPath` |

The exceptions are in [`templates/exceptions/template_exceptions.py`](templates/exceptions/template_exceptions.py).
`SEInvalidTemplateException` is the base, derived from `SEInvalidModelException` of
[`hscaffold.exceptions`](../../exceptions/), and the three field exceptions derive from it, so a caller can catch
either the whole `Template` or one field.

### 🧩 `RenderedFile`

[`rendered_files/rendered_file.py`](rendered_files/rendered_file.py) holds `RenderedFile`, which has three fields:

| Field | Rule | Exception when refused |
| --- | --- | --- |
| `text` | A string, empty or not, never stripped, since the text is kept byte for byte | `SERenderedFileInvalidText` |
| `template_id` | A non-empty string, stripped of its spaces at both ends | `SERenderedFileInvalidTemplateId` |
| `template_version` | A non-empty string, stripped of its spaces at both ends | `SERenderedFileInvalidTemplateVersion` |

The exceptions are in
[`rendered_files/exceptions/rendered_file_exceptions.py`](rendered_files/exceptions/rendered_file_exceptions.py), with
`SEInvalidRenderedFileException` as their base.

## 🕸️ Code graph

![Code graph of models/managed](.graphify/graph.svg)

The graph draws every class and function of this folder as a node, grouped by community. A solid edge is a call or an
inheritance, and a dashed edge is a link the analysis infers. Here every edge is extracted from the code, and the
communities are the two models with their exceptions. The most connected nodes (the god nodes) are the two base
exceptions and the two models, listed in [`.graphify/GRAPH_REPORT.md`](.graphify/GRAPH_REPORT.md). Redraw both with:

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/managed
```

## 📁 Structure

```text
managed/
├── __init__.py                       # Package marker, no code
├── templates/                        # Template, one template of the engine
│   ├── template.py                   # Id, version and path, with their validators
│   └── exceptions/                   # SEInvalidTemplateException and its field errors
└── rendered_files/                   # RenderedFile, the text a template renders to
    ├── rendered_file.py              # Text, template id and template version, with their validators
    └── exceptions/                   # SEInvalidRenderedFileException and its field errors
```

## 🧪 Testing

The tests of this folder mirror it in [`tests/models/managed/`](../../../../tests/models/managed/). They run with:

```bash
uv run pytest tests/models/managed -n 2
```

Each model has its `Test<Model>` class with the six tests of the models: defaults, a full valid construction, `None`
becoming the default, refused bad values, refused unknown keys and the round trip.

## 📖 Related documentation

- [`src/hscaffold/models/README.md`](../README.md): the models layer, which this folder is part of.
- [`src/hscaffold/exceptions/README.md`](../../exceptions/README.md): the roots every error derives from.
- [`src/hscaffold/managed/README.md`](../../managed/README.md): the managed-files domain that uses these models.
- [T07, templates and managed files](../../../../docs/specs/03-technical/t07-templates-and-managed-files/README.md): the specification of the domain.
