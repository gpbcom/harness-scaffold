<p align="center">
  <h1 align="center">🧾 <code>config/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The reader and the writer of <code>harness.yaml</code></b>: it <b>reads</b> the file, <b>validates</b> it through
  its Pydantic models, and <b>writes</b> it back with the same bytes, <b>never</b> with a credential in it.
</p>

> [!NOTE]
> **Status:** T0.06 writes the loader, the writer and the three refusals of the file, `SEHarnessFileMissing`,
> `SEHarnessFileUnparsable` and `SEHarnessFileUnreadable`, with `SEHarnessFileUnwritable` for the writer. The models the
> loader validates against are in [`models/config/`](../models/config/README.md). The commands that call them come with
> the tickets that use them.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`harness.yaml` is the file in which a project declares how the harness works on it. This folder is the only code that
reads it and the only code that writes it: the commands of the engine call the loader to check a project's file, and the
writer to create or change it. The models that describe its sections are in [`models/config/`](../models/config/README.md),
and the errors of the folder are in [`exceptions/`](exceptions/README.md) under the `SEHarnessFileError` family.

The folder sits in the `hscaffold` package of the [repository layout](../../../docs/specs/03-technical/repository-layout.md),
beside [`models/`](../models/README.md), and delivers the following specifications:

| Delivers | Specification |
| --- | --- |
| The keys, their values and their defaults of `harness.yaml`, read and written | [E-F1-01](../../../docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) |
| The schema of the file, validated section by section | [I-T01-02](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md) |
| A file validated, with a clear error for each problem | [REQ-T01-02](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md) |
| No credential written to the file | [BR-F1-06](../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md) |

## 💼 Business logic

- **A valid file comes back the same.** Reading and writing a valid `harness.yaml` gives the same bytes: UTF-8, line
  ends `\n`, and the keys in the order of the model ([E-F1-01](../../../docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)).
- **A wrong file is refused before it is used.** An unknown key, a value outside its list, a wrong type or a missing
  required key is refused, and the message names the file, the field, the value and the values expected
  ([REQ-T01-02](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
- **No credential in the file.** A key that names a credential is refused before anything is written, so the file that a
  team shares in its repository never holds a secret ([BR-F1-06](../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).
- **A secret is never printed.** The value of a credential is never shown in a message or a log. A key ending in `-key`
  names an entry of the keyring instead, where the secret lives ([REQ-T08-03](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    file[(harness.yaml)] -->|read as UTF-8| loader[HarnessConfigLoader]
    loader -->|parse YAML| parse{valid YAML?}
    parse -->|no| unparsable[SEHarnessFileUnparsable]
    parse -->|yes| validate[HarnessConfig.model_validate]
    validate -->|refused| refused[SEInvalidHarnessConfigException, path added]
    validate -->|accepted| config[HarnessConfig]
    config --> writer[HarnessConfigWriter]
    writer -->|credential key found| credential[SEHarnessConfigCredential]
    writer -->|dump canonical YAML| text[UTF-8 text, LF line ends]
    text -->|write| file
```

1. **Read.** [`HarnessConfigLoader.load`](harness_config_loader.py) reads the file as UTF-8, with any line end accepted.
   A missing path raises `SEHarnessFileMissing`, and a path that is a folder or is not UTF-8 raises
   `SEHarnessFileUnreadable`.
2. **Parse.** The text goes through `yaml.safe_load`. A text that is not YAML raises `SEHarnessFileUnparsable`, with the
   line and the column of the problem.
3. **Validate.** `HarnessConfigLoader.validate` gives the data to `HarnessConfig.model_validate`, the root model of
   [`models/config/`](../models/config/README.md). The first error of Pydantic becomes an
   `SEInvalidHarnessConfigException` that names the field, and `load` puts the path of the file in front of the cause, so
   that the person knows which file to fix.
4. **Dump.** [`HarnessConfigWriter.dump`](harness_config_writer.py) turns a model into YAML: `model_dump` in JSON mode,
   without the `None` values and with the keys in kebab-case, then `yaml.safe_dump` with the keys in the model's order.
5. **Credential guard.** Before any text is made, `_find_credential` walks the dumped data and finds the first key that
   names a credential. The writer then raises `SEHarnessConfigCredential` and writes nothing.
6. **Write.** `HarnessConfigWriter.write` writes the text with `encoding="utf-8"` and `newline="\n"`, so that every system
   gets the same bytes. A file that cannot be written raises `SEHarnessFileUnwritable`.
7. **Errors.** Every error of the folder derives from `SEHarnessFileError`, which derives from `SEError`, so the command
   line ends it with exit code `1`. The family is in [`exceptions/`](exceptions/README.md).

## 🕸️ Code graph

![graphify graph of config](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, and each colour a community of code that works together.
Three nodes are the hubs. `SEHarnessFileError` is the family that every refusal of the folder belongs to, with its four
subclasses around it. `HarnessConfigLoader` and `HarnessConfigWriter` are the two classes the commands use, and each
bridges the family to its own module. The [graph report](.graphify/GRAPH_REPORT.md) lists the communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/config
```

## 📁 Structure

```text
src/hscaffold/config/
├── .graphify/                        # The code graph of this folder, drawn by readmes.py
├── README.md                         # This page
├── __init__.py                       # Makes the package importable
├── exceptions/                       # The family SEHarnessFileError and its four refusals
│   ├── __init__.py                   # Re-exports the family through a sorted __all__
│   └── harness_file_errors.py        # SEHarnessFileError and its subclasses
├── harness_config_loader.py          # HarnessConfigLoader: read, parse and validate
└── harness_config_writer.py          # HarnessConfigWriter: credential guard, canonical YAML and write
```

## 🚀 Usage

```python
from pathlib import Path

from hscaffold.config.harness_config_loader import HarnessConfigLoader
from hscaffold.config.harness_config_writer import HarnessConfigWriter

config = HarnessConfigLoader().load(Path("harness.yaml"))
HarnessConfigWriter().write(config, Path("harness.yaml"))
```

## ✅ Testing

```bash
uv run pytest tests/config -n 2
```

## 📖 Related documentation

- [Models of harness.yaml](../models/config/README.md), the Pydantic models the loader validates against.
- [Exceptions of the engine](../exceptions/README.md), the roots of the errors.
- [E-F1-01, the configuration of harness.yaml](../../../docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).
- [I-T01-02, the schema of harness.yaml](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).
- [D37, Pydantic models, layers and no class methods](../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
