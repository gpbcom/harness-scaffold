<p align="center">
  <h1 align="center">🔁 <code>model/lifecycle/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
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
> enums `CheckSection` and `CheckStatus`, `Diagnostic`, and `ScopeRoots`, with their exceptions. T3.30 adds the change
> set of a rule or a pack, `RequiredChange` and `RequiredChangeSet`, with `ChangeCaller` and their exceptions. The upgrade, the uninstall
> and the doctor that use these models are in [`module/lifecycle/`](../../../module/lifecycle/README.md).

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
show and return, one entity per folder, as the [one class per entity](../../../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)
rule asks:

| Folder | Entity | Holds |
| --- | --- | --- |
| [`change/`](change/) | `FileChange`, `ChangeKind` | One managed file an upgrade or an uninstall would touch, and what would happen to it |
| [`preview/`](preview/) | `ChangePreview` | The list of changes of one scope, shown before anything is written |
| [`doctor/check/`](doctor/check/) | `DoctorCheck`, `CheckSection`, `CheckStatus` | One line of the doctor report, with its section, its status and its fix |
| [`doctor/diagnostic/`](doctor/diagnostic/) | `Diagnostic` | The facts of one doctor run, with its exit code |
| [`root/`](root/) | `ScopeRoots` |
| [`approval/change/`](approval/change/) | `RequiredChange`, `ChangeCaller` | One file a rule or a pack calls for, with its content, its summary and its caller |
| [`approval/change/set/`](approval/change/set/) | `RequiredChangeSet` | The files a rule or a pack calls for, previewed and approved as one change set | The folder of the project scope and the folder of the global scope |

The enums are in each folder's `enums.py`: `ChangeKind` in [`change/enums.py`](change/enums.py), `CheckSection` and
`CheckStatus` in [`doctor/check/enums.py`](doctor/check/enums.py). The models deliver the following specifications:

| Delivers | Specification |
| --- | --- |
| The preview of an upgrade of the engine and of the managed files, before anything is written | [UC-F3-01](../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [S-F3-01](../../../../../docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md) |
| The doctor report of an installation, with its lines and its exit code | [UC-F3-05](../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md), [S-F3-02](../../../../../docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md) |
| The list of files an uninstall removes from a scope | [UC-F3-06](../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md) |

| The change set a rule or a pack calls for, previewed before anything is written | [REQ-T07-08](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md), [REQ-T07-06](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md), [D49](../../../../../docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) |

## 💼 Business logic

- **Nothing changes silently.** An upgrade or an uninstall first shows a `ChangePreview`: every file it would add,
  change, remove, or leave as an orphan or a drifted file, so that the person can read it before it writes. Each
  `FileChange` has a `path` relative to the scope root, with `/` separators, and no segment that escapes it.
- **Hand edits are visible.** A file edited by hand is shown as `drifted`, and an orphan (a file no longer generated but
  still present) is shown as `orphan`, so the person decides what to do with it.
- **The doctor report is a verdict.** Each `DoctorCheck` is one line, in one section (`both-scopes`, `drift`,
  `git-host`, `global-scope`, `project-scope` or `team`), with a status of `ok`, `info`, `warn` or `fail`, and a `fix` when one exists.
  A `Diagnostic` turns the report into an exit code: a usage error is `USAGE`, a failed check is `FAILURE`, and anything
  else, a warning included, is `SUCCESS`.
- **The team section checks the people.** The `team` section of the report holds one line per person of
  `team.people`: `ok` for a person whose account the host knows, `info` for a person who left the project, and `warn`
  for an account the host does not know. An approving role that no active person holds is a `fail`. A line named
  `you` says which person the machine is, from the personal settings, and warns or fails when the account of the
  machine does not match that person. Each line that needs a fix gives one, through a pull request for the shared file
  ([UC-F9-08](../../../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md)).
- **A change set is one previewed list.** A rule or a pack that needs files in the project gives them as one
  `RequiredChangeSet`: at least one `RequiredChange`, no path listed twice, and every file under a harness folder
  (`.claude/`, `.github/`, `.githooks/`, `.husky/` or `.git/hooks/`). Each change names the rule or the pack that calls
  for it, so the preview says why it is there ([REQ-T07-08](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md)).
- **Two scopes, two roots.** `ScopeRoots` keeps the project folder, where `harness.yaml` is, apart from the user's
  folder, the root of the global scope, so that a change to one never touches the other.

Rules: [D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) (Pydantic
models, no `@classmethod`, and the layers of `model/`).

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
        +Optional~str~ engine_from
        +Optional~str~ engine_to
        +List~FileChange~ changes
        +int overrides_kept
        +pending() List~FileChange~
        +drifted() List~FileChange~
        +orphans() List~FileChange~
        +unchanged_count() int
        +is_up_to_date() bool
    }
    class CheckSection {
        <<enumeration>>
        BOTH_SCOPES
        DRIFT
        GIT_HOST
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
        +Optional~str~ usage_fix
        +problems() int
        +warnings() int
        +exit_code() ExitCode
    }
    class ScopeRoots {
        +Path project
        +Path home
        +of(scope) Path
    }
    FileChange --> ChangeKind
    ChangePreview --> FileChange
    DoctorCheck --> CheckSection
    DoctorCheck --> CheckStatus
    Diagnostic --> DoctorCheck
```

The mechanism, in the order it runs:

1. **A change is built.** [`FileChange`](change/change.py) validates its `path` (relative, `/`-separated, with no empty,
   `.` or `..` segment and no drive letter) and its `kind` (a `ChangeKind` or its value), and keeps a non-empty `reason`
   or `None`.
2. **A preview gathers the changes.** [`ChangePreview`](preview/preview.py) validates its `scope` (an `AiToolScope`), its
   `manifest` path, the two engine versions and the count of kept overrides. Its `changes` list is sorted by path, and
   two changes may not share one path (`SEChangePreviewDuplicatePath`). Its `pending` property lists the `added`, `changed` and
   `removed` changes, `drifted` and `orphans` the changes of those kinds, `unchanged_count` counts the `unchanged` ones,
   and `is_up_to_date` is true when nothing is pending and nothing has drifted: an orphan alone does not make a scope
   out of date.
3. **A check is written.** [`DoctorCheck`](doctor/check/check.py) validates its `section`, its `status`, its `subject` and its
   `detail` (non-empty strings) and its optional `fix`.
4. **A diagnostic collects the report.** [`Diagnostic`](doctor/diagnostic/diagnostic.py) keeps the engine version, the manifest
   path of each scope (only `project` and `global` keys are accepted), and the checks in the order they were made. Its
   `problems` and `warnings` properties count the `fail` and `warn` lines, and its `exit_code` property follows the rule
   of the Business logic section: a usage error first, then a failed check, then success.
5. **The roots are fixed.** [`ScopeRoots`](root/roots.py) accepts a path or a non-empty string for the `project` and the
   `home` folders, and turns both into `Path`s. `of(scope)` gives `project` for the project scope and `home` for the global one.

Nothing in this folder logs: the models raise, and the caller that runs the operation logs the outcome, as the
[logging rules](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) of `model/` ask.
The folder imports only `hscaffold.model` and `hscaffold.core.exception`, as the layer rule of D37 requires.

**Fields at a glance.**

| Model | Field | Type | Default | Rule |
| --- | --- | --- | --- | --- |
| `FileChange` | `path` | `str` | required | Relative, `/`-separated: no backslash, no leading `/`, no drive letter, no empty, `.` or `..` segment |
| `FileChange` | `kind` | `ChangeKind` | required | A kind or its value: `added`, `changed`, `drifted`, `orphan`, `removed`, `unchanged` |
| `FileChange` | `reason` | `Optional[str]` | `None` | Stripped, non-empty when given |
| `ChangePreview` | `scope` | `AiToolScope` | required | A scope or its value |
| `ChangePreview` | `manifest` | `str` | required | Stripped, non-empty |
| `ChangePreview` | `engine_from`, `engine_to` | `Optional[str]` | `None` | Stripped, non-empty when given |
| `ChangePreview` | `changes` | `List[FileChange]` | `[]` | Changes or mappings, sorted by path, one change per path |
| `ChangePreview` | `overrides_kept` | `int` | `0` | 0 or more, never a bool |
| `DoctorCheck` | `section` | `CheckSection` | required | `both-scopes`, `drift`, `git-host`, `global-scope`, `project-scope` or `team` |
| `DoctorCheck` | `status` | `CheckStatus` | required | `fail`, `info`, `ok` or `warn` |
| `DoctorCheck` | `subject`, `detail` | `str` | required | Stripped, non-empty |
| `DoctorCheck` | `fix` | `Optional[str]` | `None` | Stripped, non-empty when given |
| `Diagnostic` | `engine_version` | `str` | required | Stripped, non-empty |
| `Diagnostic` | `manifests` | `Dict[str, str]` | `{}` | Keys `project` or `global` only, values non-empty paths |
| `Diagnostic` | `checks` | `List[DoctorCheck]` | `[]` | Checks or mappings, in the order given |
| `Diagnostic` | `usage_error`, `usage_fix` | `Optional[str]` | `None` | Stripped, non-empty when given |
| `ScopeRoots` | `project`, `home` | `Path` | required | A path or a non-empty string |

### The change set

A `RequiredChange` holds one managed file, its path relative to the project root, its full `content`, a `summary`, the
`caller` id and its `caller_kind`, a `ChangeCaller` of `pack` or `rule`. A `RequiredChangeSet` is the list of them, in
the order given, and its `paths` property is the sorted list of their paths.

```mermaid
classDiagram
    class RequiredChangeSet {
        +List changes
        +paths() List
    }
    class RequiredChange {
        +ManagedFile file
        +str content
        +str summary
        +str caller
        +ChangeCaller caller_kind
    }
    RequiredChangeSet "1" o-- "1..*" RequiredChange
```

The validators refuse an empty set, a path listed twice (`SERequiredChangeSetDuplicatePath`) and a file outside the harness
folders (`SERequiredChangeOutsideHarness`).

### The exceptions

Each model has a base that derives from `SEInvalidModelException` and one subclass per refused field or rule.

[`change/exception/file_change_exceptions.py`](change/exception/file_change_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidFileChangeException` | An invalid FileChange is provided. |
| `SEFileChangeInvalidKind` | An invalid ``kind`` is provided. |
| `SEFileChangeInvalidPath` | An invalid ``path`` is provided. |
| `SEFileChangeInvalidReason` | An invalid ``reason`` is provided. |

[`doctor/check/exception/doctor_check_exceptions.py`](doctor/check/exception/doctor_check_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidDoctorCheckException` | An invalid DoctorCheck is provided. |
| `SEDoctorCheckInvalidDetail` | An invalid ``detail`` is provided. |
| `SEDoctorCheckInvalidFix` | An invalid ``fix`` is provided. |
| `SEDoctorCheckInvalidSection` | An invalid ``section`` is provided. |
| `SEDoctorCheckInvalidStatus` | An invalid ``status`` is provided. |
| `SEDoctorCheckInvalidSubject` | An invalid ``subject`` is provided. |

[`doctor/diagnostic/exception/diagnostic_exceptions.py`](doctor/diagnostic/exception/diagnostic_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidDiagnosticException` | An invalid Diagnostic is provided. |
| `SEDiagnosticInvalidChecks` | An invalid ``checks`` is provided. |
| `SEDiagnosticInvalidEngineVersion` | An invalid ``engine_version`` is provided. |
| `SEDiagnosticInvalidManifests` | An invalid ``manifests`` is provided. |
| `SEDiagnosticInvalidUsageError` | An invalid ``usage_error`` is provided. |
| `SEDiagnosticInvalidUsageFix` | An invalid ``usage_fix`` is provided. |

[`preview/exception/change_preview_exceptions.py`](preview/exception/change_preview_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidChangePreviewException` | An invalid ChangePreview is provided. |
| `SEChangePreviewDuplicatePath` | Two changes of a preview share one ``path``. |
| `SEChangePreviewInvalidChanges` | An invalid ``changes`` is provided. |
| `SEChangePreviewInvalidEngineFrom` | An invalid ``engine_from`` is provided. |
| `SEChangePreviewInvalidEngineTo` | An invalid ``engine_to`` is provided. |
| `SEChangePreviewInvalidManifest` | An invalid ``manifest`` is provided. |
| `SEChangePreviewInvalidOverridesKept` | An invalid ``overrides_kept`` is provided. |
| `SEChangePreviewInvalidScope` | An invalid ``scope`` is provided. |

[`root/exception/scope_roots_exceptions.py`](root/exception/scope_roots_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidScopeRootsException` | An invalid ScopeRoots is provided. |
| `SEScopeRootsInvalidHome` | An invalid ``home`` is provided. |
| `SEScopeRootsInvalidProject` | An invalid ``project`` is provided. |

### The change set exceptions

[`approval/change/exception/required_change_exceptions.py`](approval/change/exception/required_change_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidRequiredChangeException` | An invalid RequiredChange is provided. |
| `SERequiredChangeInvalidCaller` | An invalid ``caller`` is provided. |
| `SERequiredChangeInvalidCallerKind` | An invalid ``caller_kind`` is provided. |
| `SERequiredChangeInvalidContent` | An invalid ``content`` is provided. |
| `SERequiredChangeInvalidFile` | An invalid ``file`` is provided. |
| `SERequiredChangeInvalidSummary` | An invalid ``summary`` is provided. |
| `SERequiredChangeOutsideHarness` | A ``file`` is outside the harness folders. |

[`approval/change/set/exception/required_change_set_exceptions.py`](approval/change/set/exception/required_change_set_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidRequiredChangeSetException` | An invalid RequiredChangeSet is provided. |
| `SERequiredChangeSetDuplicatePath` | Two changes of a set share one ``path``. |
| `SERequiredChangeSetInvalidChanges` | An invalid ``changes`` is provided. |

## 🕸️ Code graph

![Code graph of model/lifecycle](.graphify/graph.svg)

The graph draws every class and function of this folder as a node, grouped by community. A solid edge is a call or an
inheritance, and a dashed edge is a link the analysis infers. Here almost every edge is extracted from the code, and the
communities are the models with their exceptions. Among the nodes it shows are `ChangePreview`,
`FileChange`, `Diagnostic` and `DoctorCheck`. Redraw it with:

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/lifecycle
```

## 📁 Structure

```text
lifecycle/
├── __init__.py            # Package marker, no code
├── approval/
│   └── change/            # RequiredChange and RequiredChangeSet, the files a rule or a pack calls for
│       ├── change.py      # RequiredChange: one file, its content, its summary and its caller
│       ├── enums.py       # ChangeCaller: pack or rule
│       ├── exception/     # SEInvalidRequiredChangeException and its field errors
│       └── set/           # RequiredChangeSet: the changes, with no path listed twice
│           ├── set.py     # The changes and their sorted paths, with their validators
│           └── exception/ # SEInvalidRequiredChangeSetException and its errors
├── change/                # FileChange, one managed file an upgrade or an uninstall touches
│   ├── change.py          # Path, kind and reason, with their validators
│   ├── enums.py           # ChangeKind: added, changed, drifted, orphan, removed, unchanged
│   └── exception/         # SEInvalidFileChangeException and its field errors
├── doctor/                # The models of the doctor run
│   ├── check/             # DoctorCheck, one line of the doctor report
│   │   ├── check.py       # Section, status, subject, detail and fix, with their validators
│   │   ├── enums.py       # CheckSection and CheckStatus
│   │   └── exception/     # SEInvalidDoctorCheckException and its field errors
│   └── diagnostic/        # Diagnostic, the facts of one doctor run and its exit code
│       ├── diagnostic.py  # Engine version, manifests, checks, usage error, problems and exit code
│       └── exception/     # SEInvalidDiagnosticException and its field errors
├── preview/               # ChangePreview, the changes of one scope, shown before a write
│   ├── preview.py         # Scope, manifest, engine versions, changes and kept overrides
│   └── exception/         # SEInvalidChangePreviewException and its field errors, with the duplicate path
└── root/                  # ScopeRoots, the folders of the project and global scopes
    ├── roots.py           # Project and home folders, with their validators
    └── exception/         # SEInvalidScopeRootsException and its field errors
```

## 🧪 Testing

```bash
uv run pytest tests/model/module/lifecycle -n 2
```

## 📖 Related documentation

- [Managed files](../../engine/managed/README.md), the models of the files the lifecycle operations change.
- [Configuration of harness.yaml](../../core/config/README.md), where the AI tool scopes of `ChangePreview` and `Diagnostic` come from.
- [D37, Pydantic models, layers and no class methods](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).
- [D54, the engine's code in layers and one class per entity](../../../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md).

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
