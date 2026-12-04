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
  <b>The models of managed files</b>: a <b>template</b>, a <b>rendered file</b>, a <b>managed file</b>, a <b>manifest entry</b>
  and the <b>manifest</b> of a scope, each a <b>Pydantic model</b> that <b>refuses</b> a bad field and says <b>which field</b>
  is wrong and <b>what it must be</b>.
</p>

> [!NOTE]
> **Status:** T1.01 writes the models `Template` and `RenderedFile`, with their exceptions. T1.02 adds `ManagedFile`,
> `ManifestEntry` and `Manifest`, the kind enum `ManagedFileKind`, and their exceptions. The reading and writing of the
> manifest are in [`managed/`](../../managed/README.md), which uses these models. The overrides and the drift check come
> with T1.03 and T1.04 of the [roadmap](../../../../docs/specs/00-vision/roadmap/README.md).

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
drift. This folder holds the models that describe it, one entity per folder, as the
[one folder per entity](../../../../docs/specs/06-decisions/technical/d580-one-folder-per-entity.md) rule asks:

| Folder | Entity | Holds |
| --- | --- | --- |
| [`templates/`](templates/) | `Template` | One template, its id, its version and the file it is read from |
| [`rendered_files/`](rendered_files/) | `RenderedFile` | One rendered text, with the id and version of the template that produced it |
| [`managed_files/`](managed_files/) | `ManagedFile` | One file the tool generates in a scope: its path, tool, kind, template and override |
| [`manifest_entries/`](manifest_entries/) | `ManifestEntry` | A managed file with the `sha256:` hash of its content |
| [`manifests/`](manifests/) | `Manifest` | The managed files of one scope, with the engine version and the manifest version |

The enum of the folder, `ManagedFileKind`, is in [`enums.py`](enums.py). The models deliver the following
specifications:

| Delivers | Specification |
| --- | --- |
| Templates rendered with the project's configuration, each with an id and a version | [REQ-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md) |
| The manifest of managed files, which records each file with its hash, id and version | [REQ-T07-02](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md) |
| The manifest file of a scope, with its fields | [E-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md) |
| The layout of the template and override folders | [I-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) |
| The layer rule of the models | [D37](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) |

## 💼 Business logic

- **Every managed file says which template wrote it.** The manifest records the id and the version of the template for
  each file ([E-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)),
  so that a later run knows whether the file is out of date. The `RenderedFile` carries those two values with its text
  ([REQ-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md), criterion 4).
- **Only a file of the manifest is managed** ([BR-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)).
  `Manifest.is_managed` tells whether a path is listed, and the engine never touches any other file.
- **A path stays inside its root.** A managed file's path and override must stay inside the root of the scope, with no
  backslash, no drive letter and no `..` segment, so that a manifest cannot point the engine outside the project.
- **A manifest lists each path once.** Two entries with the same path are refused, because a path has one hash.
- **A template with no id or no version is refused.** Both are needed to name a template in the manifest, so an empty
  one never reaches a file.
- **The text is kept byte for byte.** A rendered file is written as the template produced it, so the drift check
  compares like with like.

## ⚙️ How it works

```mermaid
classDiagram
    class ManagedFile {
        +str path
        +str tool
        +ManagedFileKind kind
        +str template
        +Optional~str~ override
    }
    class ManifestEntry {
        +str hash
    }
    class Manifest {
        +int manifest_version
        +str engine_version
        +AiToolScope scope
        +str root
        +List~ManifestEntry~ files
        +entry(path)
        +is_managed(path)
    }
    class ManagedFileKind {
        <<enumeration>>
    }
    ManifestEntry --|> ManagedFile
    Manifest o-- ManifestEntry
    ManagedFile --> ManagedFileKind
```

Each model is a frozen Pydantic model with `extra="forbid"`, so an unknown key is refused. The mechanism, in the order it
runs:

1. **Each field is validated by its own validator.** A `@field_validator` named `validate_<field>`, with
   `mode="before"`, reads the raw value and raises its model's own exception. It does not rely on Pydantic's coercion,
   so a number is never turned into a text, and a `bool` is never read as a number.
2. **A failure names the field.** The exception message reads `Invalid <field>: <value>.` followed by what the field
   must be, so the person sees which key is wrong.
3. **Cross-field rules run last.** `Manifest.validate_unique_paths` runs after every field is valid, and refuses two
   entries that share a path.
4. **The keys are kebab-case.** `Manifest` and `ManifestEntry` read and write their keys with `-` in place of `_`, as
   [D38](../../../../docs/specs/06-decisions/technical/d38-kebab-case-data-names.md) asks, so the file reads
   `manifest-version` and `engine-version`.
5. **The models never log.** They raise, and the code that calls them logs the error at `ERROR` before it exits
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
[`hscaffold.exceptions`](../../exceptions/).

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

### 🧩 `ManagedFile`

[`managed_files/managed_file.py`](managed_files/managed_file.py) holds `ManagedFile`, one file of a scope, without its
hash. Its fields are `path`, the path relative to the root, `tool`, the AI tool the file is made for, `kind`, a
`ManagedFileKind`, `template`, the id of the template it is rendered from, and `override`, the project's own file that
replaces the template, or nothing.

| Field | Rule | Exception when refused |
| --- | --- | --- |
| `path` | Stripped, relative, inside the root; `_inside_root` refuses any path that would leave it | `SEManagedFileInvalidPath` |
| `tool` | A non-empty string | `SEManagedFileInvalidTool` |
| `kind` | A `ManagedFileKind` or its value | `SEManagedFileInvalidKind` |
| `template` | A non-empty string | `SEManagedFileInvalidTemplate` |
| `override` | `None`, or a path inside the root | `SEManagedFileInvalidOverride` |

The kinds are listed in [`enums.py`](enums.py): `agent`, `ci`, `command`, `hook`, `instructions`, `permissions`, `rule`,
`skeleton` and `skill`, each a file the engine writes for an AI tool or for the project skeleton. The exceptions are in
[`managed_files/exceptions/managed_file_exceptions.py`](managed_files/exceptions/managed_file_exceptions.py), with
`SEInvalidManagedFileException` as their base.

### 🧩 `ManifestEntry`

[`manifest_entries/manifest_entry.py`](manifest_entries/manifest_entry.py) holds `ManifestEntry`, a `ManagedFile` with one
more field, `hash`. The hash must be `sha256:` followed by sixty-four lowercase hexadecimal digits, the form
`ContentDigest` writes, and any other value raises `SEManifestEntryInvalidHash`.

### 🧩 `Manifest`

[`manifests/manifest.py`](manifests/manifest.py) holds `Manifest`, the manifest of one scope. The file it describes is
`.hscaffold/manifest.json` in the project, or `~/.hscaffold/manifest.json` at global scope.

| Field | Rule | Exception when refused |
| --- | --- | --- |
| `manifest_version` | An integer the engine reads, currently `1` | `SEManifestInvalidManifestVersion` |
| `engine_version` | A non-empty string, stripped | `SEManifestInvalidEngineVersion` |
| `scope` | An `AiToolScope`, `project` or `global` | `SEManifestInvalidScope` |
| `root` | A non-empty string with no backslash, stripped | `SEManifestInvalidRoot` |
| `files` | A list of `ManifestEntry` | `SEManifestInvalidFiles` |

`Manifest.entry(path)` finds the entry of one path, and `Manifest.is_managed(path)` tells whether a path is listed. A
manifest that lists one path twice is refused with `SEManifestDuplicatePath`. The exceptions are in
[`manifests/exceptions/manifest_exceptions.py`](manifests/exceptions/manifest_exceptions.py), with
`SEInvalidManifestException` as their base.

## 🕸️ Code graph

![Code graph of models/managed](.graphify/graph.svg)

The graph draws every class and function of this folder as a node, grouped by community. A solid edge is a call or an
inheritance, and a dashed edge is a link the analysis infers. Here every edge is extracted from the code, and the
communities are the models with their exceptions. The most connected nodes (the god nodes) are the base exceptions and
the models, listed in [`.graphify/GRAPH_REPORT.md`](.graphify/GRAPH_REPORT.md). Redraw both with:

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/managed
```

## 📁 Structure

```text
managed/
├── __init__.py                       # Package marker, no code
├── enums.py                          # ManagedFileKind: the kinds of managed file
├── templates/                        # Template, one template of the engine
│   ├── template.py                   # Id, version and path, with their validators
│   └── exceptions/                   # SEInvalidTemplateException and its field errors
├── rendered_files/                   # RenderedFile, the text a template renders to
│   ├── rendered_file.py              # Text, template id and template version, with their validators
│   └── exceptions/                   # SEInvalidRenderedFileException and its field errors
├── managed_files/                    # ManagedFile, one file the tool generates
│   ├── managed_file.py               # Path, tool, kind, template and override, with their validators
│   └── exceptions/                   # SEInvalidManagedFileException and its field errors
├── manifest_entries/                 # ManifestEntry, a managed file with its hash
│   ├── manifest_entry.py             # The hash, checked against the sha256 form
│   └── exceptions/                   # SEInvalidManifestEntryException and SEManifestEntryInvalidHash
└── manifests/                        # Manifest, the managed files of one scope
    ├── manifest.py                   # Version, engine version, scope, root and files, with their validators
    └── exceptions/                   # SEInvalidManifestException and its field errors
```

## 🧪 Testing

```bash
uv run pytest tests/models/managed -n 2
```

## 📖 Related documentation

- [Managed files](../../managed/README.md), the reader, writer and generator that use these models.
- [Configuration of harness.yaml](../config/README.md), the values the templates read.
- [T7 Templates and managed files](../../../../docs/specs/03-technical/t07-templates-and-managed-files/README.md), the capability these models belong to.
- [D15, managed files plus overrides](../../../../docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
