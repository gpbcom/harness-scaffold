<p align="center">
  <h1 align="center">🔁 <code>models/lifecycle/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The models of the harness lifecycle</b>: the <b>changes</b> an upgrade or an uninstall would make, the <b>preview</b>
  that lists them, the <b>checks</b> and the <b>diagnostic</b> of the doctor report, and the <b>roots</b> of the two scopes,
  each a <b>Pydantic model</b> that <b>refuses</b> a bad field and says <b>which field</b> is wrong and <b>what it must be</b>.
</p>

> [!NOTE]
> **Status:** T1.10 writes the models `FileChange` with its enum `ChangeKind`, `ChangePreview`, `DoctorCheck` with the
> enums `CheckSection` and `CheckStatus`, `Diagnostic`, and `ScopeRoots`, with their exceptions. The upgrade, the uninstall
> and the doctor that use these models are written by the tickets of the [roadmap](../../../../docs/specs/00-vision/roadmap/README.md)
> that deliver their use cases, and are not in this folder.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🧪 Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The harness lifecycle is what a person does with an installation after it exists: upgrade the engine and its managed
files, check them, diagnose them, or uninstall the harness from a scope. This folder holds the data those operations
show and return, one entity per folder, as the [one folder per entity](../../../../docs/specs/06-decisions/technical/d580-one-folder-per-entity.md)
rule asks:

| Folder | Entity | Holds |
| --- | --- | --- |
| [`changes/`](changes/) | `FileChange`, `ChangeKind` | One managed file an upgrade or an uninstall would touch, and what would happen to it |
| [`previews/`](previews/) | `ChangePreview` | The list of changes of one scope, shown before anything is written |
| [`doctors/checks/`](doctors/checks/) | `DoctorCheck`, `CheckSection`, `CheckStatus` | One line of the doctor report, with its section, its status and its fix |
| [`doctors/diagnostics/`](doctors/diagnostics/) | `Diagnostic` | The facts of one doctor run, with its exit code |
| [`roots/`](roots/) | `ScopeRoots` | The folder of the project scope and the folder of the global scope |

The enums are in each folder's `enums.py`: `ChangeKind` in [`changes/enums.py`](changes/enums.py), `CheckSection` and
`CheckStatus` in [`doctors/checks/enums.py`](doctors/checks/enums.py). The models deliver the following specifications:

| Delivers | Specification |
| --- | --- |
| The preview of an upgrade of the engine and of the managed files, before anything is written | [UC-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [S-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md) |
| The doctor report of an installation, with its lines and its exit code | [UC-F3-05](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md), [S-F3-02](../../../../docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md) |
| The list of files an uninstall removes from a scope | [UC-F3-06](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md) |

## 💼 Business logic

- **Nothing changes silently.** An upgrade or an uninstall first shows a `ChangePreview`: every file it would add,
  change, remove, or leave as an orphan or a drifted file, so that the person can read it before it writes. Each
  `FileChange` has a `path` relative to the scope root, with `/` separators, and no segment that escapes it.
- **Hand edits are visible.** A file edited by hand is shown as `drifted`, and an orphan (a file no longer generated but
  still present) is shown as `orphan`, so the person decides what to do with it.
- **The doctor report is a verdict.** Each `DoctorCheck` is one line, in one section (`both-scopes`, `drift`,
  `global-scope` or `project-scope`), with a status of `ok`, `info`, `warn` or `fail`, and a `fix` when one exists.
  A `Diagnostic` turns the report into an exit code: a usage error is `USAGE`, a failed check is `FAILURE`, and anything
  else, a warning included, is `SUCCESS`.
- **Two scopes, two roots.** `ScopeRoots` keeps the project folder, where `harness.yaml` is, apart from the user's
  folder, the root of the global scope, so that a change to one never touches the other.

Rules: [D37](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) (Pydantic
models, no `@classmethod`, and the layers of `models/`).

## ⚙️ How it works

The models are plain data with validation. Each one is a frozen Pydantic model that forbids unknown fields, and each
field has a `mode="before"` validator that accepts the raw input, checks it and raises its own `SE` exception, naming the
field, the value it was given and what it must be. The enums are `StrEnum`s marked `@unique`, and a validator also accepts
an enum's value as a string.

```mermaid
classDiagram
    direction LR
    class ChangeKind {
        <<enumeration>>
        ADDED
        CHANGED
        DRIFTED
        ORPHAN
        REMOVED
        UNCHANGED
    }
    class FileChange {
        +str path
        +ChangeKind kind
        +Optional~str~ reason
    }
    class ChangePreview {
        +AiToolScope scope
        +str manifest
        +List~FileChange~ changes
        +int overrides_kept
    }
    class CheckSection {
        <<enumeration>>
        BOTH_SCOPES
        DRIFT
        GLOBAL_SCOPE
        PROJECT_SCOPE
    }
    class CheckStatus {
        <<enumeration>>
        FAIL
        INFO
        OK
        WARN
    }
    class DoctorCheck {
        +CheckSection section
        +CheckStatus status
        +str subject
        +str detail
        +Optional~str~ fix
    }
    class Diagnostic {
        +str engine_version
        +Dict~str, str~ manifests
        +List~DoctorCheck~ checks
        +Optional~str~ usage_error
        +exit_code ExitCode
    }
    class ScopeRoots {
        +Path project
        +Path home
    }
    FileChange --> ChangeKind
    ChangePreview --> FileChange
    DoctorCheck --> CheckSection
    DoctorCheck --> CheckStatus
    Diagnostic --> DoctorCheck
```

The mechanism, in the order it runs:

1. **A change is built.** [`FileChange`](changes/change.py) validates its `path` (relative, `/`-separated, with no empty,
   `.` or `..` segment and no drive letter) and its `kind` (a `ChangeKind` or its value), and keeps a non-empty `reason`
   or `None`.
2. **A preview gathers the changes.** [`ChangePreview`](previews/preview.py) validates its `scope` (an `AiToolScope`), its
   `manifest` path, the two engine versions and the count of kept overrides. Its `changes` list is sorted by path, and
   two changes may not share one path (`SEChangePreviewDuplicatePath`).
3. **A check is written.** [`DoctorCheck`](doctors/checks/doctor_check.py) validates its `section`, its `status`, its `subject` and its
   `detail` (non-empty strings) and its optional `fix`.
4. **A diagnostic collects the report.** [`Diagnostic`](doctors/diagnostics/doctor_diagnostic.py) keeps the engine version, the manifest
   path of each scope (only `project` and `global` keys are accepted), and the checks in the order they were made. Its
   `problems` and `warnings` properties count the `fail` and `warn` lines, and its `exit_code` property follows the rule
   of the Business logic section: a usage error first, then a failed check, then success.
5. **The roots are fixed.** [`ScopeRoots`](roots/roots.py) accepts a path or a non-empty string for the `project` and the
   `home` folders, and turns both into `Path`s.

Nothing in this folder logs: the models raise, and the caller that runs the operation logs the outcome, as the
[logging rules](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) of `models/` ask.
The folder imports only `hscaffold.models` and `hscaffold.exceptions`, as the layer rule of D37 requires.

## 🕸️ Code graph

![Code graph of models/lifecycle](.graphify/graph.svg)

The graph draws every class and function of this folder as a node, grouped by community. A solid edge is a call or an
inheritance, and a dashed edge is a link the analysis infers. Here almost every edge is extracted from the code, and the
communities are the models with their exceptions. The most connected nodes (the god nodes) are `ChangePreview`,
`FileChange`, `Diagnostic` and `DoctorCheck`, listed in [`.graphify/GRAPH_REPORT.md`](.graphify/GRAPH_REPORT.md). Redraw both with:

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/lifecycle
```

## 📁 Structure

```text
lifecycle/
├── __init__.py                       # Package marker, no code
├── changes/                          # FileChange, one managed file an upgrade or an uninstall touches
│   ├── change.py                     # Path, kind and reason, with their validators
│   ├── enums.py                      # ChangeKind: added, changed, drifted, orphan, removed, unchanged
│   └── exceptions/                   # SEInvalidFileChangeException and its field errors
├── previews/                         # ChangePreview, the changes of one scope, shown before a write
│   ├── preview.py                    # Scope, manifest, engine versions, changes and kept overrides
│   └── exceptions/                   # SEInvalidChangePreviewException and its field errors, with the duplicate path
├── doctors/                          # The models of the doctor run
│   ├── checks/                       # DoctorCheck, one line of the doctor report
│   │   ├── doctor_check.py           # Section, status, subject, detail and fix, with their validators
│   │   ├── enums.py                  # CheckSection and CheckStatus
│   │   └── exceptions/               # SEInvalidDoctorCheckException and its field errors
│   └── diagnostics/                  # Diagnostic, the facts of one doctor run and its exit code
│       ├── doctor_diagnostic.py      # Engine version, manifests, checks, usage error, problems and exit code
│       └── exceptions/               # SEInvalidDiagnosticException and its field errors
└── roots/                            # ScopeRoots, the folders of the project and global scopes
    ├── roots.py                      # Project and home folders, with their validators
    └── exceptions/                   # SEInvalidScopeRootsException and its field errors
```

## 🧪 Testing

```bash
uv run pytest tests/models/lifecycle -n 2
```

## 📖 Related documentation

- [Managed files](../managed/README.md), the models of the files the lifecycle operations change.
- [Configuration of harness.yaml](../config/README.md), where the AI tool scopes of `ChangePreview` and `Diagnostic` come from.
- [D37, Pydantic models, layers and no class methods](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).
- [D580, one folder per entity](../../../../docs/specs/06-decisions/technical/d580-one-folder-per-entity.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
