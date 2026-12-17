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
> `SEHarnessFileUnparsable` and `SEHarnessFileUnreadable`, with `SEHarnessFileUnwritable` for the writer. T2.05 adds
> `HarnessConfigFile.read_data`, which reads the file without validating it. The models the loader validates against are
> in [`model/config/`](../../model/core/config/README.md). T2.12 adds `HarnessConfigFile.write_keys`, which sets dotted keys
> such as `git.host` from the technical answers of the interview, and `SEHarnessFileKeyInvalid`, refused with exit code
> `2`. The commands that call them come with the tickets that use them.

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
writer to create or change it. The models that describe its sections are in [`model/config/`](../../model/core/config/README.md),
and the errors of the folder are in [`exception/`](exception/) under the `SEHarnessFileError` family.

The folder sits in the `hscaffold` package of the [repository layout](../../../../docs/specs/03-technical/repository-layout.md),
beside [`model/`](../../model/README.md), and delivers the following specifications:

| Delivers | Specification |
| --- | --- |
| The keys, their values and their defaults of `harness.yaml`, read and written | [E-F1-01](../../../../docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) |
| The schema of the file, validated section by section | [I-T01-02](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md) |
| A file validated, with a clear error for each problem | [REQ-T01-02](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md) |
| The technical answers of the interview written to the file, key by key | [FL-F11-02](../../../../docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md) |
| A wrong value named with its field, its value and the values expected, exit code 2 | [REQ-T09-06](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md) |
| No credential written to the file | [BR-F1-06](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md) |

## 💼 Business logic

- **A valid file comes back the same.** Reading and writing a valid `harness.yaml` gives the same bytes: UTF-8, line
  ends `\n`, and the keys in the order of the model ([E-F1-01](../../../../docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)).
- **A wrong file is refused before it is used.** An unknown key, a value outside its list, a wrong type or a missing
  required key is refused, and the message names the file, the field, the value and the values expected
  ([REQ-T01-02](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
- **No credential in the file.** A key that names a credential is refused before anything is written, so the file that a
  team shares in its repository never holds a secret ([BR-F1-06](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).
- **An answer already given is not asked again.** The setup wizard reads the file as data, key by key, so that the
  technical answers the requirements interview wrote are reused rather than asked a second time, even when the file as a
  whole is not yet valid ([BR-F11-07](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md),
  [I-T01-02](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)).
- **An answer is written only when it changes.** When the interview answers a technical topic, the dotted keys it gives
  are set in `harness.yaml`, each section they touch is validated, and the file is replaced only if a value differs. A
  refused answer writes nothing, so the file stays as it was ([FL-F11-02](../../../../docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md)).
- **A secret is never printed.** The value of a credential is never shown in a message or a log. A key ending in `-key`
  names an entry of the keyring instead, where the secret lives ([REQ-T08-03](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    file[(harness.yaml)] -->|read as UTF-8| load[HarnessConfigFile.load]
    file -->|read and parse, no validation| data[HarnessConfigFile.read_data]
    data -->|raw YAML data, key by key| wizard[setup wizard reuses the answers]
    load -->|parse YAML| parse{valid YAML?}
    parse -->|no| unparsable[SEHarnessFileUnparsable]
    parse -->|yes| validate[HarnessConfig.model_validate]
    validate -->|refused| refused[SEInvalidHarnessConfigException, path added]
    validate -->|accepted| config[HarnessConfig]
    config --> write[HarnessConfigFile.write]
    write -->|dump canonical YAML| dump{credential key found?}
    dump -->|yes, nothing created| credential[SEHarnessConfigCredential]
    dump -->|no| text[UTF-8 text, LF line ends]
    text -->|mkstemp beside the target| temporary[temporary file]
    temporary -->|write the text| temporary
    temporary -->|os.replace onto the target| file
    temporary -->|failure: temporary file removed| unwritable[SEHarnessFileUnwritable]
```

1. **Read.** [`HarnessConfigFile.load`](file.py), the one class of the file, reads the file as UTF-8, with any line end accepted.
   A missing path raises `SEHarnessFileMissing`, and a path that is a folder or is not UTF-8 raises
   `SEHarnessFileUnreadable`.
2. **Parse.** The text goes through `yaml.safe_load`. A text that is not YAML raises `SEHarnessFileUnparsable`, with the
   line and the column of the problem.
3. **Read the data.** `HarnessConfigFile.read_data` stops after the parse: it returns the parsed YAML as it is, a dict for
   a mapping file and `None` for an empty one, and never validates it. The setup wizard uses it to keep the answers that
   are already valid in the file, key by key. The file is not changed and no value of it is logged.
4. **Validate.** `HarnessConfigFile.validate` gives the data to `HarnessConfig.model_validate`, the root model of
   [`model/config/`](../../model/core/config/README.md). The first error of Pydantic becomes an
   `SEInvalidHarnessConfigException` that names the field, and `load` puts the path of the file in front of the cause, so
   that the person knows which file to fix.
5. **Dump.** `HarnessConfigFile.dump` turns a model into YAML: `model_dump` in JSON mode,
   without the `None` values and with the keys in kebab-case, then `yaml.safe_dump` with the keys in the model's order.
6. **Credential guard.** Before anything is created, `_find_credential` walks the dumped data and finds the first key that
   names a credential. `dump` then raises `SEHarnessConfigCredential`, and `write` stops there: no temporary file is made
   and the target is not touched ([BR-F1-06](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).
7. **Atomic write.** `HarnessConfigFile.write` makes a temporary file beside the target with `mkstemp`, writes the text to it
   with `encoding="utf-8"` and `newline="\n"`, so that every system gets the same bytes, then moves it onto the target with
   `os.replace`. The replacement is one step: a reader sees the old file or the new one, never a half-written file. Any
   `OSError` removes the temporary file, leaves an existing target as it was and raises `SEHarnessFileUnwritable`, which
   names the file and the cause ([UC-F1-06](../../../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md#error-flows)).
8. **Languages.** An entry of `languages` is either a bare pack id or a mapping `{id, toolchain}`, and it is written back
   as it was read: a bare id stays a bare id, and a mapping keeps its `toolchain`, or none when it has none
   ([I-T01-02](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)).
9. **Write keys.** `HarnessConfigFile.write_keys` takes a mapping of dotted keys, such as `git.host`, and their values. It
   reads the file as data (a missing file starts from nothing), and sets each key in a copy: a dotted key goes through
   its mappings and creates the missing ones, and a key whose path crosses a value that is not a mapping is refused.
   It then refuses a credential key of the result, as `dump` does, and validates each top-level section changed, one
   field at a time for a section that lacks required keys. A refused value raises `SEHarnessFileKeyInvalid`, which
   names the key, the value and the values expected, and is ended with exit code `2`, the usage code, as
   [REQ-T09-06](../../../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)
   asks. The write is the atomic one of step 7, and it happens only when the merged data differs from the file: the
   method returns `True` when it wrote the file and `False` when the file already held every value.

```mermaid
flowchart TD
    answer[A technical answer of the interview] --> keys[Dotted keys and values]
    keys --> read[Read the file as data]
    read --> merge[Set each key in a copy]
    merge --> credential{Credential key?}
    credential -- yes --> refuse[SEHarnessConfigCredential, nothing written]
    credential -- no --> sections{Each section changed valid?}
    sections -- no --> key[SEHarnessFileKeyInvalid, exit 2]
    sections -- yes --> same{Same as the file?}
    same -- yes --> kept[Return False, file untouched]
    same -- no --> replace[Atomic write, return True]
```

10. **Errors.** Every error of the folder derives from `SEHarnessFileError`, which derives from `SEError`, so the command
    line ends it with exit code `1`, except `SEHarnessFileKeyInvalid`, which ends it with exit code `2`. The family is in
    [`exception/`](exception/).

| Error | Raised when | Nothing left behind |
| --- | --- | --- |
| `SEHarnessFileKeyInvalid` | A key or value written is refused, with the key, the value and the values expected (exit code `2`) | Nothing is written |
| `SEHarnessFileMissing` | The path given to `load` or `read_data` does not exist | Nothing is read |
| `SEHarnessFileUnreadable` | The path is a folder, cannot be read or is not UTF-8 | Nothing is changed |
| `SEHarnessFileUnparsable` | The text is not valid YAML, with its line and column | Nothing is changed |
| `SEHarnessConfigCredential` | A key of the model names a credential | No temporary file, the target untouched |
| `SEHarnessFileUnwritable` | The temporary file cannot be written or moved onto the target | The temporary file is removed, the target keeps its old text |

## 🕸️ Code graph

![graphify graph of config](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, and each colour a community of code that works together.
Three nodes are the hubs. `SEHarnessFileError` is the family that every refusal of the folder belongs to, with its four
subclasses around it. `HarnessConfigFile` is the one class the commands use, and it
bridges the family to the models. The [graph report](.graphify/GRAPH_REPORT.md) lists the communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/core/config
```

## 📁 Structure

```text
src/hscaffold/core/config/
├── .graphify/                  # The code graph of this folder, drawn by readmes.py
├── README.md                   # This page
├── __init__.py                 # Makes the package importable
├── file.py                     # HarnessConfigFile: read, parse, validate, credential guard and write
└── exception/                  # The family SEHarnessFileError and its four refusals
    ├── __init__.py             # Re-exports the family through a sorted __all__
    └── harness_file_errors.py  # SEHarnessFileError and its subclasses
```

## 🚀 Usage

```python
from pathlib import Path

from hscaffold.core.config.file import HarnessConfigFile

harness_file = HarnessConfigFile()
config = harness_file.load(Path("harness.yaml"))
harness_file.write(config, Path("harness.yaml"))

changed = harness_file.write_keys({"git.host": "github.com"}, Path("harness.yaml"))
```

## ✅ Testing

```bash
uv run pytest tests/core/config -n 2
```

## 📖 Related documentation

- [Models of harness.yaml](../../model/core/config/README.md), the Pydantic models `HarnessConfigFile` validates against.
- [Exceptions of the engine](../exception/README.md), the roots of the errors.
- [E-F1-01, the configuration of harness.yaml](../../../../docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).
- [I-T01-02, the schema of harness.yaml](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).
- [D37, Pydantic models, layers and no class methods](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
