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
> and the doctor that use these models are in [`module/lifecycle/`](../../../module/lifecycle/README.md). `workflow/` holds
> the models of an update of the workflow packs (UC-F3-08): `PackChange`, `PackRefusal` with its enum `PackRefusalReason`,
> and `WorkflowUpdatePlan`. `workflow/merge/` holds `ExtensionMerge`, a team extension merged three ways with a newer
> base, and `workflow/resolved/` holds `ResolvedWorkflowPack`, a pack as it runs with the packs that made it (REQ-T06-26).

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
files, check them, diagnose them, or uninstall the harness from a scope, and update its workflow packs. This folder holds the data those operations
show and return, one entity per folder, as the [one class per entity](../../../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)
rule asks:

| Folder | Entity | Holds |
| --- | --- | --- |
| [`change/`](change/) | `FileChange`, `ChangeKind` | One managed file an upgrade or an uninstall would touch, and what would happen to it |
| [`own/clash/`](own/clash/) | `NameClash`, `ClashChoice` | A team file that takes the name of a harness file, and the person's choice of override, rename or replace (BR-F2-07) |
| [`preview/`](preview/) | `ChangePreview` | The list of changes of one scope, shown before anything is written |
| [`doctor/check/`](doctor/check/) | `DoctorCheck`, `CheckSection`, `CheckStatus` | One line of the doctor report, with its section, its status and its fix |
| [`doctor/diagnostic/`](doctor/diagnostic/) | `Diagnostic`, `DiagnosticManifests` | The facts of one doctor run, with its exit code, and the manifest of each scope the run read |
| [`root/`](root/) | `ScopeRoots` | The folders of the project scope and of the global scope |
| [`approval/change/`](approval/change/) | `RequiredChange`, `ChangeCaller` | One file a rule or a pack calls for, with its content, its summary and its caller |
| [`approval/change/set/`](approval/change/set/) | `RequiredChangeSet` | The files a rule or a pack calls for, previewed and approved as one change set |
| [`workflow/change/`](workflow/change/) | `PackChange` | One workflow pack or catalogue an update offers, beside the pin in force now |
| [`workflow/plan/`](workflow/plan/) | `WorkflowUpdatePlan` | What an update of the workflow packs offers, refuses and merges |
| [`workflow/merge/`](workflow/merge/) | `ExtensionMerge` | One team extension merged three ways with a newer base, with its overlaps |
| [`workflow/resolved/`](workflow/resolved/) | `ResolvedWorkflowPack` | A workflow pack as it runs, with the chain of packs that made it and the pack that set each step |
| [`workflow/refusal/`](workflow/refusal/) | `PackRefusal`, `PackRefusalReason` | One pack whose update is refused, with its kind, its name, its reason and the cause |

The enums are in each folder's `enums.py`: `ChangeKind` in [`change/enums.py`](change/enums.py), `CheckSection` and
`CheckStatus` in [`doctor/check/enums.py`](doctor/check/enums.py). The models deliver the following specifications:

| Delivers | Specification |
| --- | --- |
| The preview of an upgrade of the engine and of the managed files, before anything is written | [UC-F3-01](../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [S-F3-01](../../../../../docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md) |
| The doctor report of an installation, with its lines and its exit code | [UC-F3-05](../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md), [S-F3-02](../../../../../docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md) |
| The list of files an uninstall removes from a scope | [UC-F3-06](../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md) |
| The change set a rule or a pack calls for, previewed before anything is written | [REQ-T07-08](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md), [REQ-T07-06](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md), [D49](../../../../../docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) |
| The update of the workflow packs: the change a pack offers, the refusal of a pack and the plan of the update | [UC-F3-08](../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), [E-F3-04](../../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), [D43](../../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) |
| A layered pack that extends another: the three-way merge of a newer base, and the chain a pack runs with | [REQ-T06-26](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md), [UC-F3-08](../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md) |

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
  (the folder of every supported AI tool, `.claude/`, `.codex/`, `.gemini/`, `.cursor/`, `.grok/`, `.agents/` and
  `.opencode/`, as [REQ-T13-08](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md)
  asks, or `.github/`, `.githooks/`, `.husky/` or `.git/hooks/`). Each change names the rule or the pack that calls
  for it, so the preview says why it is there ([REQ-T07-08](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md)).
- **Two scopes, two roots.** `ScopeRoots` keeps the project folder, where `harness.yaml` is, apart from the user's
  folder, the root of the global scope, so that a change to one never touches the other.
- **A refused pack has one reason.** A `PackRefusal` names the kind and the name of the pack, one `PackRefusalReason` (`engine-range`, `not-neutral`, `signature` or `unsigned`), and the detail shown to the person. Its name is kebab-case.
- **An update plan holds one change per pack.** A `WorkflowUpdatePlan` lists the `PackChange`s offered, the `PackRefusal`s and the
  `ExtensionMerge`s. Two changes of one kind and name are refused, and `idle` tells whether there is no change to apply.
  Its `overlaps` property sums the overlaps of every merge.
- **A merge keeps what does not overlap.** An `ExtensionMerge` holds a team extension, the newer base `version` offered and
  the `PackMerge` of the three-way merge. Changes of the base and of the extension that touch different settings both
  survive. Each setting both sides changed is an overlap, and the person chooses between them: `overlaps` counts them.
- **A resolved pack says where each step comes from.** A `ResolvedWorkflowPack` holds the pack with every extension applied,
  its `chain` of `<name>@<version>` links from the deepest base up to the pack itself, and the `origins` that name the pack
  which set each step. A pack that extends nothing has a chain of one link, so `extends_nothing` is true.
- **A change matches its pin.** A `PackChange` holds the fetched preview, the pin in force now and the differences, one line each. Its preview must be of the same kind and name as its pin.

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
        KEPT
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
        +kept() List~FileChange~
        +unchanged_count() int
        +is_up_to_date() bool
    }
    class CheckSection {
        <<enumeration>>
        BOTH_SCOPES
        CAPTURE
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
    class ExtensionMerge {
        +PackExtension extension
        +str version
        +PackMerge merge
    }
    class ResolvedWorkflowPack {
        +WorkflowPack pack
        +List~str~ chain
        +Dict~str, str~ origins
        +extends_nothing() bool
    }
    FileChange --> ChangeKind
    ChangePreview --> FileChange
    DoctorCheck --> CheckSection
    DoctorCheck --> CheckStatus
    Diagnostic --> DoctorCheck
    ResolvedWorkflowPack --> WorkflowPack
    ExtensionMerge --> PackExtension
```

The mechanism, in the order it runs:

1. **A change is built.** [`FileChange`](change/change.py) validates its `path` (relative, `/`-separated, with no empty,
   `.` or `..` segment and no drive letter) and its `kind` (a `ChangeKind` or its value), and keeps a non-empty `reason`
   or `None`.
2. **A preview gathers the changes.** [`ChangePreview`](preview/preview.py) validates its `scope` (an `AiToolScope`), its
   `manifest` path, the two engine versions and the count of kept overrides. Its `changes` list is sorted by path, and
   two changes may not share one path (`SEChangePreviewDuplicatePath`). Its `pending` property lists the `added`, `changed` and
   `removed` changes, `drifted`, `kept` and `orphans` the changes of those kinds, `unchanged_count` counts the `unchanged` ones,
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
6. **A merge is kept.** [`ExtensionMerge`](workflow/merge/merge.py) validates its `version` (a non-empty text, stripped) and
   holds the `PackExtension` and the `PackMerge` of the three-way merge, whose items and overlaps are checked by the engine's
   `managed/layer/merge` model. [`WorkflowUpdatePlan`](workflow/plan/plan.py) collects the merges beside its changes and refusals.
7. **A resolved pack is checked.** [`ResolvedWorkflowPack`](workflow/resolved/resolved.py) validates its `chain` (a non-empty
   list of `<name>@<version>` links, as `WorkflowPack` names them) and its `origins`, which must name every step of the
   `pack` and no other. `extends_nothing` is true when the chain holds the pack alone.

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
| `DoctorCheck` | `section` | `CheckSection` | required | `both-scopes`, `capture`, `drift`, `git-host`, `global-scope`, `project-scope` or `team` |
| `DoctorCheck` | `status` | `CheckStatus` | required | `fail`, `info`, `ok` or `warn` |
| `DoctorCheck` | `subject`, `detail` | `str` | required | Stripped, non-empty |
| `DoctorCheck` | `fix` | `Optional[str]` | `None` | Stripped, non-empty when given |
| `Diagnostic` | `engine_version` | `str` | required | Stripped, non-empty |
| `Diagnostic` | `manifests` | `List[DiagnosticManifests]` | `[]` | Entries with a `project` or `global` scope only, each with a non-empty path, never a dictionary |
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

### The workflow update models

`PackChange` is one update offered, `PackRefusal` one pack whose update is refused, and `WorkflowUpdatePlan` the two lists
of an update. The enum `PackRefusalReason` is in [`workflow/refusal/enums.py`](workflow/refusal/enums.py).

```mermaid
classDiagram
    direction LR
    class WorkflowUpdatePlan {
        +List~PackChange~ changes
        +List~PackRefusal~ refusals
        +idle() bool
    }
    class PackChange {
        +PackPreview preview
        +PackPin current
        +List~str~ differences
    }
    class PackRefusal {
        +PackKind kind
        +str name
        +PackRefusalReason reason
        +str detail
    }
    class PackRefusalReason {
        <<enumeration>>
        ENGINE_RANGE
        NOT_NEUTRAL
        SIGNATURE
        UNSIGNED
    }
    WorkflowUpdatePlan "1" o-- "0..*" PackChange
    WorkflowUpdatePlan "1" o-- "0..*" PackRefusal
    PackRefusal --> PackRefusalReason
```

The validators of `PackChange` accept a preview or a pin as a mapping, and check that the offered pack is the kind and the name
of the current pin. `WorkflowUpdatePlan` refuses two changes of one pack. `PackRefusal` checks its kind, its kebab-case name,
its reason and a non-empty detail.

#### The workflow update exceptions

[`workflow/merge/exception/extension_merge_exceptions.py`](workflow/merge/exception/extension_merge_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidExtensionMergeException` | An invalid ExtensionMerge is provided. |
| `SEExtensionMergeInvalidVersion` | An invalid ``version`` is provided. |

[`workflow/resolved/exception/resolved_workflow_pack_exceptions.py`](workflow/resolved/exception/resolved_workflow_pack_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidResolvedWorkflowPackException` | An invalid ResolvedWorkflowPack is provided. |
| `SEResolvedWorkflowPackInvalidChain` | An invalid ``chain`` is provided. |
| `SEResolvedWorkflowPackInvalidOrigins` | An invalid ``origins`` is provided. |


[`workflow/change/exception/pack_change_exceptions.py`](workflow/change/exception/pack_change_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidPackChangeException` | An invalid PackChange is provided. |
| `SEPackChangeInvalidCurrent` | An invalid ``current`` is provided. |
| `SEPackChangeInvalidDifferences` | An invalid ``differences`` is provided. |
| `SEPackChangeInvalidPreview` | An invalid ``preview`` is provided. |
| `SEPackChangeMismatch` | The offered pack is not the kind and the name of the current pin. |

[`workflow/plan/exception/workflow_update_plan_exceptions.py`](workflow/plan/exception/workflow_update_plan_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidWorkflowUpdatePlanException` | An invalid WorkflowUpdatePlan is provided. |
| `SEWorkflowUpdatePlanDuplicateChange` | Two changes update the same pack. |
| `SEWorkflowUpdatePlanInvalidChanges` | An invalid ``changes`` is provided. |
| `SEWorkflowUpdatePlanInvalidMerges` | An invalid ``merges`` is provided. |
| `SEWorkflowUpdatePlanInvalidRefusals` | An invalid ``refusals`` is provided. |

[`workflow/refusal/exception/pack_refusal_exceptions.py`](workflow/refusal/exception/pack_refusal_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidPackRefusalException` | An invalid PackRefusal is provided. |
| `SEPackRefusalInvalidDetail` | An invalid ``detail`` is provided. |
| `SEPackRefusalInvalidKind` | An invalid ``kind`` is provided. |
| `SEPackRefusalInvalidName` | An invalid ``name`` is provided. |
| `SEPackRefusalInvalidReason` | An invalid ``reason`` is provided. |

### The team-owned files

A team-owned file is a file of an AI tool's folder that the person marked with `hscaffold own add`
([REQ-T07-10](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md)).
Two models carry it through the lifecycle:

- **`ChangeKind.KEPT`** is the kind of a managed file the team owns. An upgrade or an uninstall shows it as `kept`, and
  `ChangePreview.kept` lists those changes, apart from the pending ones, so the preview can say they stay as they are.
  A kept change is never written, removed or asked about, so it is never counted as pending or drifted.
- **`NameClash`** is a team file that takes the name of one of the harness's files
  ([BR-F2-07](../../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md)).
  It holds the team file's `path`, the `renamed_to` path it takes on a rename, its `choice` and the `hidden_command` that
  a kept override hides. Its `path` and `renamed_to` are relative paths with `/` separators and no `.` or `..` part, and a
  rename to the same path is refused (`SENameClashSamePath`).
- **`ClashChoice`** has three values: `override` keeps the team's file and hides the harness's, `rename` moves the team's
  file to a free suffixed path, and `replace` puts the harness's file in its place. `rename` is the default.

### The override proposal

Four models carry an override proposed upwards ([UC-F3-10](../../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-10-propose-an-override-upwards.md)), and the module [`OverrideProposer`](../../../module/lifecycle/override/propose/propose.py) builds them before anything is shown or pushed:

- **`OverrideLevel`** is the level an override is proposed to: `company`, `engine` or `project`
  ([`override/enums.py`](override/enums.py)).
- **`FigureSide`** holds the measures of one side of a proposal, over a set of tickets: the ticket IDs, sorted and without
  duplicates, and the time, tokens, cost, rework rounds and review findings. Each measure is optional and bounded below.
  The side holds **ticket IDs and measures only**, never ticket or override content ([`side/side.py`](override/side/side.py)).
- **`ProposalFigures`** holds the two sides of a proposal: the `shaped` tickets, which the override or variant shaped, and
  the `others`, the project's tickets of the same period without it. No ticket may be on both sides
  (`SEProposalFiguresSharedTicket`), and `measured` tells whether a ticket was shaped ([`figure/figure.py`](override/figure/figure.py)).
- **`OverrideProposal`** is one override proposed to a level. It holds the level, the source and target paths, the SHA-256
  hash of the content, its text, the target repository, the development branch and the proposal's branch, the unified
  difference with what is at the target, the figures and, for the engine only, the https address of the issue. The
  base, the branch and the issue address must fit the level, or `SEOverrideProposalLevelMismatch` is raised
  ([`proposal/proposal.py`](override/proposal/proposal.py)).

The exceptions of each model are grouped in their own `exception/` folder, and the errors of the flow are in the module
([the override proposal](../../../module/lifecycle/README.md#the-override-proposal)).

| Exception | Raised when |
| --- | --- |
| `SEInvalidFigureSideException` | An invalid FigureSide is provided. |
| `SEFigureSideInvalidCost` | An invalid ``cost`` is provided. |
| `SEFigureSideInvalidFindings` | An invalid ``findings`` is provided. |
| `SEFigureSideInvalidRework` | An invalid ``rework`` is provided. |
| `SEFigureSideInvalidTickets` | An invalid ``tickets`` is provided. |
| `SEFigureSideInvalidTimeS` | An invalid ``time_s`` is provided. |
| `SEFigureSideInvalidTokens` | An invalid ``tokens`` is provided. |
| `SEInvalidProposalFiguresException` | An invalid ProposalFigures is provided. |
| `SEProposalFiguresInvalidOthers` | An invalid ``others`` is provided. |
| `SEProposalFiguresInvalidShaped` | An invalid ``shaped`` is provided. |
| `SEProposalFiguresSharedTicket` | A ticket is on both sides of a proposal. |
| `SEInvalidOverrideProposalException` | An invalid OverrideProposal is provided. |
| `SEOverrideProposalInvalidBase` | An invalid ``base`` is provided. |
| `SEOverrideProposalInvalidBranch` | An invalid ``branch`` is provided. |
| `SEOverrideProposalInvalidDifference` | An invalid ``difference`` is provided. |
| `SEOverrideProposalInvalidFigures` | An invalid ``figures`` is provided. |
| `SEOverrideProposalInvalidHash` | An invalid ``hash`` is provided. |
| `SEOverrideProposalInvalidIssueUrl` | An invalid ``issue_url`` is provided. |
| `SEOverrideProposalInvalidLevel` | An invalid ``level`` is provided. |
| `SEOverrideProposalInvalidRepository` | An invalid ``repository`` is provided. |
| `SEOverrideProposalInvalidSource` | An invalid ``source`` is provided. |
| `SEOverrideProposalInvalidTarget` | An invalid ``target`` is provided. |
| `SEOverrideProposalInvalidText` | An invalid ``text`` is provided. |
| `SEOverrideProposalLevelMismatch` | The base, the branch or the issue address does not fit the level. |

### Company change

`CompanyChange` is the change a company update would make: the keys and files that differ between the current and the
offered company. The person sees it before anything is written ([`REQ-T01-13`](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md)).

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
│   ├── enums.py           # ChangeKind: added, changed, drifted, kept, orphan, removed, unchanged
│   └── exception/         # SEInvalidFileChangeException and its field errors
├── doctor/                # The models of the doctor run
│   ├── check/             # DoctorCheck, one line of the doctor report
│   │   ├── check.py       # Section, status, subject, detail and fix, with their validators
│   │   ├── enums.py       # CheckSection and CheckStatus
│   │   └── exception/     # SEInvalidDoctorCheckException and its field errors
│   └── diagnostic/        # Diagnostic, the facts of one doctor run and its exit code
│       ├── diagnostic.py  # Engine version, manifests, checks, usage error, problems and exit code
│       └── exception/     # SEInvalidDiagnosticException and its field errors
├── own/
│   ├── clash/
│   │   ├── clash.py         # NameClash: a team file that takes a harness file's name, and its choice
│   │   ├── enums.py         # ClashChoice: override, rename or replace
│   │   └── exception/       # SENameClash* errors: the path, the renamed path, the choice, the command and the same path
├── preview/               # ChangePreview, the changes of one scope, shown before a write
│   ├── preview.py         # Scope, manifest, engine versions, changes and kept overrides
│   └── exception/         # SEInvalidChangePreviewException and its field errors, with the duplicate path
├── workflow/              # The update of the workflow packs: a change, a refusal and the plan
│   ├── change/            # PackChange: one pack update offered, beside the pin in force
│   │   ├── change.py      # Preview, current pin and differences, with their validators
│   │   └── exception/     # SEInvalidPackChangeException and its field errors
│   ├── plan/              # WorkflowUpdatePlan: the changes offered, the packs refused and the merges
│   │   ├── plan.py        # Changes, refusals and merges, with their validators, the idle check and the overlaps
│   │   └── exception/     # SEInvalidWorkflowUpdatePlanException and its field errors
│   ├── refusal/           # PackRefusal: one pack whose update is refused, and why
│   │   ├── enums.py       # PackRefusalReason: engine-range, not-neutral, signature, unsigned
│   │   ├── refusal.py     # Kind, name, reason and detail, with their validators
│   │   └── exception/     # SEInvalidPackRefusalException and its field errors
│   ├── merge/             # ExtensionMerge: a team extension merged three ways with a newer base
│   │   ├── merge.py       # Extension, version and the three-way merge, with the version validator
│   │   └── exception/     # SEInvalidExtensionMergeException and its version error
│   └── resolved/          # ResolvedWorkflowPack: a pack with its extensions applied, its chain and its origins
│       ├── resolved.py    # Pack, chain and origins, with their validators
│       └── exception/     # SEInvalidResolvedWorkflowPackException and its field errors
├── override/              # The override proposal: its level, its figures and the proposal itself
│   ├── enums.py           # OverrideLevel: company, engine or project
│   ├── figure/            # ProposalFigures: the shaped and the other tickets of a proposal
│   │   ├── figure.py      # Shaped and others sides, with their validators and the shared-ticket check
│   │   └── exception/     # SEInvalidProposalFiguresException and its field errors
│   ├── proposal/          # OverrideProposal: one override proposed to a level
│   │   ├── proposal.py    # Level, paths, hash, text, repository, branches, difference, figures and issue address
│   │   └── exception/     # SEInvalidOverrideProposalException and its field errors
│   └── side/              # FigureSide: the measures of one side of a proposal
│       ├── side.py        # Ticket IDs and measures, with their validators
│       └── exception/     # SEInvalidFigureSideException and its field errors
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
