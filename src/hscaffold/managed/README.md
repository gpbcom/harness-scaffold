<p align="center">
  <h1 align="center">🧾 <code>managed/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The renderer of the managed files</b>: it fills a <b>template</b> with the values of <b>harness.yaml</b>, and
  <b>writes</b> the result as the <b>same bytes</b> on every system: UTF-8, <b>LF</b> line ends and <b>no byte order mark</b>.
</p>

> [!NOTE]
> **Status:** T1.01 delivers the rendering of a template, `TemplateRenderer`, and the text file, `TextFile`, with their
> refusals, `SETemplateError` and `SETextFileError`. The manifest of managed files, the overrides, the drift check and
> the adapter templates come with T1.02 to T1.05 of the [roadmap](../../../docs/specs/00-vision/roadmap/README.md).
> The models the renderer reads are in [`models/managed/`](../models/managed/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

Every file the engine writes into a project comes from a template: a text with placeholders such as
`{{ project.name }}`, rendered with the project's validated `harness.yaml`. This folder holds the two classes that do
that work. `TemplateRenderer` finds a template by its id, fills its placeholders and writes the result. `TextFile` is
the only code that reads and writes text, so that the line ends and the encoding are the same on every system.

The folder sits in the `hscaffold` package of the [repository layout](../../../docs/specs/03-technical/repository-layout.md),
beside [`config/`](../config/README.md), and delivers the following specifications of the
[T7 capability, templates and managed files](../../../docs/specs/03-technical/t07-templates-and-managed-files/README.md):

| Delivers | Specification |
| --- | --- |
| Every file the tool writes rendered from a template with the project's configuration | [REQ-T07-01](../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md) |
| Managed text files written as UTF-8, LF and no byte order mark | [REQ-T07-05](../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md) |
| The layout of the templates, and the render step of the engine | [I-T07-01](../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) |
| The manifest that lists the managed files, which T1.02 brings | [E-F3-01](../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md) |
| Managed files plus overrides, the decision behind the folder | [D15](../../../docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md) |

## 💼 Business logic

- **The same input gives the same bytes.** A template rendered twice with the same `harness.yaml` gives the same text, on
  Linux, macOS and Windows alike, because the text is always written as UTF-8 with LF line ends
  ([REQ-T07-01](../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md),
  [REQ-T07-05](../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)).
- **A missing value stops the rendering.** A placeholder whose variable is absent from `harness.yaml` is refused. The
  message names the template and the variable, so that the person knows which key to set, and nothing is written
  ([I-T07-01](../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)).
- **No half-written file.** A rendering that fails creates no file: `TemplateRenderer.write` renders the whole text
  before it opens the target.
- **A placeholder holds one value.** A variable that names a mapping or a list is refused, because a template can only
  place a text, a number or a boolean in a line.
- **Byte order marks and foreign line ends do not leak.** A leading byte order mark is removed, and every `\r\n` or `\r`
  becomes `\n`, both when a template is read and when a file is written.

## ⚙️ How it works

```mermaid
flowchart TD
    render[TemplateRenderer.render] --> find[_find: template by id]
    find -->|no template| notfound[SETemplateNotFound]
    find --> read[TextFile.read: UTF-8, then normalise]
    read -->|unreadable| unreadable[SETextFileUnreadable]
    read --> dump[config.model_dump in JSON mode]
    dump --> fill{each placeholder}
    fill --> lookup[_lookup: follow the dotted path]
    lookup -->|absent| missing[SETemplateVariableMissing]
    lookup --> text[_text_of: scalar to text]
    text -->|mapping or list| invalid[SETemplateVariableInvalid]
    text --> join[join the pieces, then normalise]
    join --> rendered[RenderedFile]
    rendered --> write[TextFile.write: normalise, UTF-8, create folders]
    write -->|cannot write| unwritable[SETextFileUnwritable]
    write --> file[(target file)]
```

1. **Find.** [`TemplateRenderer._find`](templates/template_renderer.py) returns the template of the given id, from the
   templates it was built with. An unknown id raises `SETemplateNotFound`.
2. **Read.** [`TextFile.read`](texts/text_file.py) reads the template bytes, decodes them as strict UTF-8 and normalises
   them. A missing file, a folder or a file that is not UTF-8 raises `SETextFileUnreadable`.
3. **Dump.** The configuration is turned into JSON data with `model_dump(mode="json")`, so that every placeholder reads
   plain values.
4. **Find the placeholders.** `VARIABLE_PATTERN` matches each `{{ dotted.kebab.path }}` of the text, see
   [the placeholder syntax](#the-placeholder-syntax).
5. **Look up.** [`_lookup`](templates/template_renderer.py) follows the path one segment at a time, through the keys of a
   mapping and the indexes of a list. An absent key, an index out of range or a `null` value raises
   `SETemplateVariableMissing`.
6. **Turn into text.** [`_text_of`](templates/template_renderer.py) writes a boolean as `true` or `false`, a string as
   it is and any other scalar with `str`. A mapping or a list raises `SETemplateVariableInvalid`.
7. **Join.** The text between the placeholders and the replaced values are joined, then normalised once more.
   The result is a `RenderedFile` with the template's id and version.
8. **Write.** [`TemplateRenderer.write`](templates/template_renderer.py) renders first, so that a failure creates nothing,
   then gives the text to [`TextFile.write`](texts/text_file.py), which normalises it, encodes it as UTF-8, creates the
   missing parent folders and writes the bytes. A failure raises `SETextFileUnwritable`.
9. **Errors.** The refusals of the folder come in two families, both derived from `SEError`, so the command line ends with
   exit code `1`. [`SETemplateError`](exceptions/template_errors.py) covers the templates: `SETemplateNotFound`,
   `SETemplateVariableMissing` and `SETemplateVariableInvalid`. [`SETextFileError`](exceptions/text_file_errors.py)
   covers the text files: `SETextFileUnreadable` and `SETextFileUnwritable`.

### The placeholder syntax

A placeholder is a dotted path between double braces, `{{ project.name }}`. The spaces inside the braces are optional.
Each segment is lower-case letters, digits and hyphens, starting with a letter or a digit, so the key is the kebab-case
name of the field in `harness.yaml`.

| Placeholder | Reads | Text written |
| --- | --- | --- |
| `{{ project.name }}` | The key `name` of the mapping `project` | The text of the value |
| `{{ modules.0.name }}` | The key `name` of the first item of the list `modules` | The text of the value |
| `{{ enabled }}` | A boolean | `true` or `false` |
| `{{ project }}` | A mapping | Refused with `SETemplateVariableInvalid` |

A list is followed by its index, a decimal number that must be inside the list, and nothing else is read from it. A
placeholder of a key that is not in the data, or whose value is `null`, is refused as missing.

## 🕸️ Code graph

![graphify graph of managed](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, and each colour a community of code that works together.
Two hubs stand out. `TemplateRenderer` is the class that holds the templates and reads `TextFile`, and `TextFile` is the
only reader and writer of text, so every file written by the engine passes through it. The two families of errors,
`SETemplateError` and `SETextFileError`, are the other large communities. The [graph report](.graphify/GRAPH_REPORT.md)
lists the communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/managed
```

## 📁 Structure

```text
src/hscaffold/managed/
├── .graphify/                        # The code graph of this folder, drawn by readmes.py
├── README.md                         # This page
├── __init__.py                       # Makes the package importable
├── exceptions/                       # The two error families of the folder
│   ├── __init__.py                   # Re-exports the errors through a sorted __all__
│   ├── template_errors.py            # SETemplateError and its three refusals
│   └── text_file_errors.py           # SETextFileError and its two refusals
├── templates/                        # The rendering of a template
│   ├── __init__.py                   # Makes the package importable
│   └── template_renderer.py          # TemplateRenderer: find, fill and write a template
└── texts/                            # The reading and the writing of text files
    ├── __init__.py                   # Makes the package importable
    └── text_file.py                  # TextFile: read, normalise and write UTF-8 text
```

## 🚀 Usage

```python
from pathlib import Path

from hscaffold.managed.templates.template_renderer import TemplateRenderer
from hscaffold.models.managed.templates.template import Template

renderer = TemplateRenderer(templates=[Template(id="...", path=Path("..."), version="...")])
renderer.write("...", config, Path("target-file.txt"))
```

The `config` argument is the validated `HarnessConfig` that [`config/`](../config/README.md) loads from `harness.yaml`.

## ✅ Testing

```bash
uv run pytest tests/managed -n 2
```

## 📖 Related documentation

- [Models of the managed files](../models/managed/README.md), the `Template` and `RenderedFile` models the renderer uses.
- [Configuration of harness.yaml](../config/README.md), the reader of the values the placeholders take.
- [T7 Templates and managed files](../../../docs/specs/03-technical/t07-templates-and-managed-files/README.md), the capability this folder implements.
- [D15, managed files plus overrides](../../../docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md).
- [D37, Pydantic models, layers and no class methods](../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
