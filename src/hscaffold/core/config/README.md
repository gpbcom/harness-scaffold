<p align="center">
  <h1 align="center">🧾 <code>config/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The reader and the writer of <code>harness.yaml</code></b>: it <b>reads</b> the file, <b>validates</b> it through
  its Pydantic models, and <b>writes</b> it back with the same bytes, <b>never</b> with a credential in it. It also
  <b>reads</b> the <code>app.yaml</code> shipped with the engine, and the folders of its templates.
</p>

> [!NOTE]
> **Status:** T0.06 writes the loader, the writer and the three refusals of the file, `SEHarnessFileMissing`,
> `SEHarnessFileUnparsable` and `SEHarnessFileUnreadable`, with `SEHarnessFileUnwritable` for the writer. T2.05 adds
> `HarnessConfigFile.read_data`, which reads the file without validating it. The models the loader validates against are
> in [`model/core/config/`](../../model/core/config/README.md). T2.12 adds `HarnessConfigFile.write_keys`, which sets dotted keys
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
writer to create or change it. The models that describe its sections are in [`model/core/config/`](../../model/core/config/README.md),
and the errors of the folder are in [`exception/`](exception/) under the `SEHarnessFileError` family.

The folder also holds `app/`, with `AppConfigFile`, the reader of the catalogue file shipped with the engine,
[`conf/app.yaml`](../../conf/app.yaml), and of the folders of the templates beside it
([`conf/`](../../conf/README.md)). Its errors are the `SEAppConfigError` family, in [`app/exception/`](app/exception/).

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
| One catalogue file, with a section per catalogue, and the templates of each owner in one folder | [D56](../../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md) |

## 💼 Business logic

- **A valid file comes back the same.** Reading and writing a valid `harness.yaml` gives the same bytes: UTF-8, line
  ends `\n`, and the keys in the order of the model ([E-F1-01](../../../../docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)).
- **A wrong file is refused before it is used.** An unknown key, a value outside its list, a wrong type or a missing
  required key is refused, and the message names the file, the field, the value and the values expected
  ([REQ-T01-02](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
- **No credential in the file.** A key that names a credential is refused before anything is written, so the file that a
  team shares in its repository never holds a secret ([BR-F1-06](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).
- **A routed tool is a configured tool.** Each tool that `orchestrator.routing` names must be an id of `ai-tools`. A
  routing that names another tool is refused by `load` and `validate` with `SEOrchestratorConfigInvalidRouting`, whose
  message names the tool and the tools of `ai-tools`, so that the person can fix the file before any agent runs. The
  key is Proposed: its design waits for the owner's confirmation ([REQ-T06-16](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md),
  [REQ-T01-02](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
- **An answer already given is not asked again.** The setup wizard reads the file as data, key by key, so that the
  technical answers the requirements interview wrote are reused rather than asked a second time, even when the file as a
  whole is not yet valid ([BR-F11-07](../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md),
  [I-T01-02](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)).
- **An answer is written only when it changes.** When the interview answers a technical topic, the dotted keys it gives
  are set in `harness.yaml`, each section they touch is validated, and the file is replaced only if a value differs. A
  refused answer writes nothing, so the file stays as it was ([FL-F11-02](../../../../docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md)).
- **The engine's data is read, never hard-coded.** A catalogue, a rule or a template is a section or a file of
  [`conf/`](../../conf/README.md), so a change to the engine's data is a change to one file, not to the code
  ([D56](../../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)).
- **The shared file changes only through a pull request.** `harness.yaml` is shared in the repository, with its
  `team` section, so a change to the people, their roles or the approvers is proposed and reviewed like any other
  change ([BR-F9-05](../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md),
  [UC-F9-08](../../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md)).
- **Credentials and personal settings never go into the shared file.** Each person keeps their own credentials and
  personal settings outside the project, in a personal settings file at their machine, so the shared file never holds
  them ([BR-F9-06](../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md),
  [E-F9-05](../../../../docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md)).
- **A person of the team is checked against the git host.** Each active person's git account must be an account the
  host knows, and not an automation. A person who left the project is skipped
  ([E-F9-01](../../../../docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md),
  [E-F9-02](../../../../docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md)).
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
    validate -->|accepted| routing{every routed tool in ai-tools?}
    routing -->|no| misrouted[SEOrchestratorConfigInvalidRouting]
    routing -->|yes| config[HarnessConfig]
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
   [`model/core/config/`](../../model/core/config/README.md). The first error of Pydantic becomes an
   `SEInvalidHarnessConfigException` that names the field, and `load` puts the path of the file in front of the cause, so
   that the person knows which file to fix. Once the data is valid, `validate` checks the routing: each tool of
   `orchestrator.routing` must be an id of `ai-tools`, so that a routing to a tool the file does not configure is refused
   with `SEOrchestratorConfigInvalidRouting`, which names the tool and the tools of `ai-tools`. For example, with
   `ai-tools` holding `claude` and `codex`, this routing is accepted:

   ```yaml
   orchestrator:
     routing:
       reviewer: codex
   ```

   and `reviewer: gemini` is refused. The routing is checked after the models, because the tools are only known once
   the file is valid.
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
8. **Languages.** An entry of `languages` is either a bare pack id or a mapping `{id, toolchain}`. It is written back by
   its content, not by the form it was read in: an entry with no toolchain is written as a bare id, even when it was a
   mapping `{id: python}`, and an entry with a toolchain is written as a mapping with both keys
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
    [`exception/`](exception/harness_file_errors.py). The two errors of the models that `HarnessConfigFile` raises,
    `SEInvalidHarnessConfigException` and `SEHarnessConfigCredential`, derive from `SEInvalidModelException`, so they end
    the command with exit code `2`.

| Error | Raised by | Raised when | Left behind |
| --- | --- | --- | --- |
| `SEHarnessFileMissing` | `load`, `read_data` | The path does not exist (exit `1`) | Nothing is read |
| `SEHarnessFileUnreadable` | `load`, `read_data`, `write_keys` | The path is a folder, cannot be read or is not UTF-8 (exit `1`) | Nothing is changed |
| `SEHarnessFileUnparsable` | `load`, `read_data`, `write_keys` | The text is not valid YAML, with its line and column (exit `1`) | Nothing is changed |
| `SEHarnessFileUnwritable` | `write`, `write_keys` | The temporary file cannot be written or moved onto the target (exit `1`) | The temporary file is removed, the target keeps its old text |
| `SEHarnessFileKeyInvalid` | `write_keys` | A key or value is refused, with the key and the value, or the file holds no mapping (exit `2`) | Nothing is written |
| `SEInvalidHarnessConfigException` | `validate`, `load` | Pydantic refuses the data; `load` puts the path of the file before the cause (exit `2`) | Nothing is changed |
| `SEHarnessConfigCredential` | `dump`, `write`, `write_keys` | A key names a credential (exit `2`) | No temporary file, the target untouched |
| `SEOrchestratorConfigInvalidRouting` | `validate`, `load` | A tool of `orchestrator.routing` is not an id of `ai-tools` (exit `2`) | Nothing is changed |

### The public methods of `HarnessConfigFile`

| Method | Does |
| --- | --- |
| `load(path)` | Reads, parses and validates the file, and returns a `HarnessConfig` |
| `read_data(path)` | Reads and parses the file without validating it |
| `is_telemetry_on(path)` | Tells whether the file turns telemetry on: `True` only when it is a readable UTF-8 YAML mapping whose `telemetry` key is exactly `true`. It never raises, writes or logs above `DEBUG`, because a missing or broken file must change no output, and it logs only the type name of a failure |
| `validate(data)` | Gives parsed data to `HarnessConfig.model_validate`, turns the first Pydantic error into `SEInvalidHarnessConfigException` naming its field, then checks that each routed tool is in `ai-tools` |
| `dump(config)` | Renders a model as YAML text, refusing a credential key |
| `write(config, path)` | Dumps a model and replaces the file atomically |
| `write_keys(values, path)` | Sets dotted keys, validates the sections changed and writes only when something changed |

The helpers `_read`, `_parse`, `_find_credential`, `_merge`, `_check_section`, `_check_leaves`, `_refuse_key` and
`_replace` are the steps above: `_check_section` validates one top-level key against the matching field of
`HarnessConfig`, and `_check_leaves` checks the keys given one by one, through the `validate_<field>` method of the
model, when a section lacks required keys and so cannot be validated whole.

### The shipped configuration, `AppConfigFile`

`AppConfigFile` reads [`conf/app.yaml`](../../conf/app.yaml), the one catalogue file shipped with the engine, and gives the
folders of the templates. It reads the file on the first section asked for, and shares the parsed document between instances while the file is
unchanged. It never logs a value of it, only paths and keys.

```mermaid
flowchart LR
    yaml[(app.yaml)] -->|read once, C safe loader, shared while unchanged| document[_document]
    document -->|find| value[the value, or nothing]
    document -->|section| section[the value, or SEAppConfigSectionMissing]
    document -->|cannot be read or parsed| unreadable[SEAppConfigUnreadable]
    module[a pack or an adapter] -->|templates_of| folder[the folder of its templates]
```

1. **Locate.** [`AppConfigFile`](app/file.py) reads `conf/app.yaml` of the package by default, or the path given to it.
2. **Read once.** `_document` reads the file as UTF-8 and parses it with the C safe loader (`yaml.CSafeLoader` when
   present, else `yaml.SafeLoader`). The parsed document is shared between instances in `DOCUMENTS`, keyed by path, time of
   the last change and size, so it is parsed again only when the file changes, and each instance keeps it in `cache`. A file that is missing, cannot be read or is not YAML raises `SEAppConfigUnreadable`, logged at `ERROR`
   just before it is raised.
3. **Find or section.** `find(*keys)` follows the keys and gives `None` when one is missing, which is how an optional
   section is read. `section(*keys)` raises `SEAppConfigSectionMissing`, naming the file and the keys, when one is missing.
4. **Templates.** `templates(*owner)` gives `templates/<owner>` beside the file. `templates_of(module)` finds the owner of
   a module of the package, such as `("pack", "python")` for a first-party pack, and gives its folder in `conf/templates/`.
   A module outside the package, a third party's, keeps its templates in a `templates` folder beside itself.

| Method | Does |
| --- | --- |
| `find(*keys)` | Gives the value under the keys, or `None` when a key is not found |
| `section(*keys)` | Gives the value under the keys, or raises `SEAppConfigSectionMissing` |
| `templates(*owner)` | Gives the folder `templates/<owner>` beside the file |
| `owner_of(module)` | Gives the folders below the extension folder of a shipped module, such as `("adapter", "ai", "claude")` |
| `templates_of(module)` | Gives the folder of the templates of a shipped pack or adapter, or the `templates` folder beside a third party's module |

The errors are `SEAppConfigSectionMissing` and `SEAppConfigUnreadable`, both under the `SEAppConfigError` family, in
[`app/exception/`](app/exception/app_config_errors.py). The sections and their readers are listed in
[`conf/`](../../conf/README.md#the-catalogue-file).

### The people of the team

The `people/` folder holds the checks of the people of `team.people` against the file, the machine and the git host.
It is one class, `People`, in [`people/people.py`](people/people.py). It finds the line of a location in the YAML text
(`find`, `line_of`), so that a refusal names its file and its line and a wrong person is found at once:
`HarnessConfigFile.load` gives the file, the line and the location of the refused item, and keeps the location on the
error. Its `check` looks up the git account of each active person through a look-up of the host that is given to it.
An account the host does not know, or an automation, is refused with the line of that account. A person who left is
skipped, and the look-up is given so that `core` never imports an adapter.

Its other part is:

- [`settings/`](people/settings/settings.py), `PersonalSettingsFile`, which reads and writes the personal settings
  file, outside every project. `team.me` holds the id of the person at this machine. A missing file is an empty
  one, and a write happens only when the id changes. `record_me` changes only `team.me`: every other section of the
  file, such as `method`, is kept as it was read, so recording the person never drops the personal method. The file is:

| System | Path of `settings.yaml` |
| --- | --- |
| Linux and the other systems | `~/.config/hscaffold/settings.yaml` |
| macOS | `~/Library/Application Support/hscaffold/settings.yaml` |
| Windows | `%APPDATA%\hscaffold\settings.yaml` |

No value of the personal settings file is ever logged, only its path and the names of the errors.

### Company level

The engine reads `harness.yaml` in three levels, the engine's own defaults, then the company's, then the project's
(D61, [`REQ-T01-13`](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md)). `CompanyLevelFile` reads the company level of a project from its pack store. It reads the project's
`hscaffold.lock` for the one company pin, which must be signed (`SECompanyLevelUnsignedError`) and have the source and
version of `extends` (`SECompanyLevelPinError`). It hashes the folder of the pack with `FolderDigest` against the pinned
hash (`SECompanyLevelHashError`), then parses the folder's `harness.yaml`, with its `locked` keys, and notes its
`overrides/` folder. It pins nothing: `PackSource.install` writes the pin, and the company's own lock is read by
`CompanyPins`. `HarnessConfigFile.load` then calls `resolve`, which overlays the project on the company and refuses a
project that sets a key the company locked ([`BR-F3-11`](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md)): a locked key stays locked, and no level weakens a control.

`FolderDigest`, in [`core/file/digest/`](../file/digest/digest.py), hashes a folder's tree; the company level and the
extension registry use it to check what they read.

A company repository holds one pack folder of kind `company`: its `harness.yaml`, with the `locked` keys the projects
cannot change, an optional `overrides/` folder merged over the engine's files, and an optional `hscaffold.lock` that
pins the packs the company offers, each with its hash (read by `CompanyPins`). The company pin and its signature live
in the project's `hscaffold.lock`, the signature being the signed Git tag checked by `PackSource`. A project names the
company with `extends`, as `<url>@<version>` (`CompanyReference`).

```mermaid
flowchart LR
    E[Engine defaults] --> C[Company harness.yaml]
    C -->|locked keys stay| P[Project harness.yaml]
    P --> R[HarnessConfigFile.resolve]
    R --> H[HarnessConfig]
```

## 🕸️ Code graph

![graphify graph of config](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, and each colour a community of code that works together.
Four nodes are the hubs. `HarnessConfigFile` is the one class the commands use for `harness.yaml`, and it bridges the
`SEHarnessFileError` family, which every refusal of that file belongs to, with its five subclasses around it. `AppConfigFile`
is the reader of `app.yaml`, with the `SEAppConfigError` family of its two errors beside it.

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
├── app/                        # The reader of app.yaml and of the folders of the templates
│   ├── __init__.py             # Makes the package importable
│   ├── file.py                 # AppConfigFile: find, section, templates and templates_of
│   └── exception/              # The family SEAppConfigError and its two errors
│       ├── __init__.py         # Re-exports the family through a sorted __all__
│       └── app_config_errors.py  # SEAppConfigError and its two subclasses
├── people/                     # The checks of the people of the team, against the file, the machine and the host
│   ├── exception/              # The errors of the people, grouped by family
│   ├── people.py               # People: finds the line of a location and checks the git account of each person
│   └── settings/               # PersonalSettingsFile: the personal settings of the machine
│       ├── exception/          # The errors of the personal settings file
│       └── settings.py         # The path per system, the reader and the writer of team.me
└── exception/                  # The family SEHarnessFileError and its five errors
    ├── __init__.py             # Re-exports the family through a sorted __all__
    └── harness_file_errors.py  # SEHarnessFileError and its five subclasses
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

```python
from hscaffold.core.config.app.file import AppConfigFile

interview = AppConfigFile().section("interview-catalog", "functional")
```

## ✅ Testing

```bash
uv run pytest tests/core/config -n 2
```

## 📖 Related documentation

- [Models of harness.yaml](../../model/core/config/README.md), the Pydantic models `HarnessConfigFile` validates against.
- [Exceptions of the engine](../exception/README.md), the roots of the errors.
- [`conf/`, the catalogue file, the logging file and the templates](../../conf/README.md).
- [D56, the engine's data and templates in one conf folder](../../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md).
- [E-F1-01, the configuration of harness.yaml](../../../../docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).
- [I-T01-02, the schema of harness.yaml](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).
- [D37, Pydantic models, layers and no class methods](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
