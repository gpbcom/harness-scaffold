<p align="center">
  <h1 align="center">♻️ <code>lifecycle/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-blue">
</p>

<p align="center">
  <b>The lifecycle</b> of an installed harness: <b>upgrade</b> the engine and its managed files, <b>diagnose</b> the
  installation with <code>doctor</code>, and <b>uninstall</b> it from one scope, without ever touching a file it did not
  write. Every write is previewed first, and a file edited by hand is never overwritten silently.
</p>

> [!NOTE]
> **Status:** the flows of the lifecycle exist and are covered by their tests, built by the ticket that fills this
> folder (`T1.10`). The commands that call them are wired in the command layer. What comes next: the rest of the
> engine's roadmap, in the [roadmap](../../../../docs/specs/00-vision/roadmap/README.md).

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

`lifecycle/` is the module behind the three commands that keep an installation up to date: `upgrade`, `doctor` and
`uninstall`. It works per **scope**: the project scope (`.`, the project root) and the global scope (`~`, the person's
home folder). Each scope has its own manifest of the files the engine wrote, and each command reads the manifest before
it touches anything.

The commands are thin: a command class in `src/hscaffold/command/` calls one of the flows of this module, and the
flows use the models of [`model/lifecycle/`](../../model/lifecycle/), the AI tool adapters of the toolset, the
managed-file helpers of `hscaffold/managed/` and the terminal kit. The module writes its output only through the
terminal console, never with `print`.

The three flows share one base class, [`LifecycleFlow`](lifecycle.py): it holds the roots of the scopes, the scope the
person chose, the console and the logger, the constants they all use (`harness.yaml`, `--yes`, the backup stamp, the two
scopes), and the steps they repeated: loading `harness.yaml` (refused with an `SELifecycleConfigRefused`), reading the
manifest of a scope (refused with an `SELifecycleManifestUnreadable`), and naming a new backup folder. Each flow keeps
its own public method, `upgrade()`, `uninstall()` or `doctor()`, which its command calls. The screens it prints,
`PreviewScreen` and `DiagnosticPrinter`, are `TerminalView`s of the terminal kit, each with one `display()`.

| Delivers | Specification |
| --- | --- |
| Upgrade the engine and its managed files, after a preview | [UC-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md) |
| Diagnose an installation, and write nothing | [UC-F3-05](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md) |
| Uninstall the harness from one scope | [UC-F3-06](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md) |
| Show every change before it is written | [REQ-T07-06](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md) |
| Running a command again changes nothing the second time | [REQ-T01-03](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) |

## 💼 Business logic

- **Nothing is written without a preview.** An upgrade lists what it will add, change, remove or leave alone, then asks
  (or waits for `--yes`). The preview is the screen of [S-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)
  and follows [BR-F3-07](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md).
- **A hand-edited file is never overwritten silently.** A managed file whose content no longer matches the manifest is
  reported as drifted. It is replaced only when the person confirms that file, and a copy of it is saved first in the
  backups folder. This is [BR-F3-03](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md).
- **Uninstall removes only what the manifest lists.** A file the engine did not write stays, even inside the scope. A
  file edited by hand is kept unless the person confirms its removal, and the overrides folder is kept unless asked
  for ([BR-F3-06](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md)).
- **Diagnosis writes nothing.** `doctor` reports every problem with the fix to apply, one line per finding, and its
  exit code tells a script whether the installation is healthy ([S-F3-02](../../../../docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md)).
- **Every command can run again.** A second run on the same input does nothing twice
  ([REQ-T01-03](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- **A path that leaves the scope is refused.** A manifest entry that resolves outside the scope root stops the
  uninstall before anything is removed.

## ⚙️ How it works

```mermaid
flowchart TD
    cmd[Upgrade command] --> cfg[HarnessConfigFile]
    cfg --> render[ScopeRender]
    render --> toolset[Toolset]
    render --> diff[UpgradeDiff]
    diff --> preview[PreviewScreen]
    preview --> ask{Confirmed?}
    ask -- no --> stop[Nothing written]
    ask -- yes --> backup[BackupFolder]
    backup --> write[Write and remove managed files]
    write --> manifest[(Manifest)]
```

The upgrade flow, in the order it runs:

1. **Read the configuration.** [`Upgrade`](upgrade/upgrade.py) loads `harness.yaml` through `HarnessConfigFile`, with
   `LifecycleFlow._load_config`. A missing or invalid file stops the flow with an `SELifecycleConfigRefused`.
2. **Render the scope.** [`ScopeRender`](upgrade/scope_render.py) renders every managed file of the scope from its
   templates, and merges the overrides of `.hscaffold/overrides/` on top. The adapters come from
   [`Toolset`](toolset/toolset.py), which loads each AI tool adapter through the registry and refuses a class that is no
   adapter (`SELifecycleAdapterInvalid`). A template is found where its adapter keeps it: through the adapter's own
   `templates()` when it has one, through the `templates.yaml` of its templates folder, or as the file of its folder
   named by the template id. `ScopeRender._known` lists the templates whose file exists, the adapter's own first, and
   the renderer refuses an id that no listed template holds. Before this change only the file named by the template id
   was looked for, so an adapter that keeps its templates under other names could not render its files. Nothing is
   written by the render. Like `init`, it places the rules of the project and of its chosen language packs in the
   instruction file of each chosen tool before the overrides merge, at the project scope only, through
   [`RuleRender`](../rule/render/render.py). The bytes match those that `init` writes, as
   [BR-F7-04](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)
   and [REQ-T07-02](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)
   require.
3. **Diff against the disk and the manifest.** [`UpgradeDiff`](upgrade/diff.py) compares the render with the
   files on disk and with the manifest, and classifies each path (see the table below). It only reads.
4. **Preview.** [`PreviewScreen`](preview/screen.py), built with the name of the command, prints the header,
   the pending changes, the orphans and the drifted files through the terminal console, in `display(preview)`.
5. **Confirm.** The person answers the question, or `--yes` answers it. A file edited by hand is asked about on its own,
   and `--yes` skips every such file.
6. **Back up.** [`BackupFolder`](backup/folder.py) copies each hand-edited file, byte for byte, under
   `.hscaffold/backups/<UTC stamp>/` before it is replaced or removed. The backup is created only when there is
   something to copy.
7. **Write.** The added and changed files are written, the removed files are deleted, the orphans are left alone, and the manifest is
   updated. Each step logs paths and counts, never a file's content.

### The kinds of change

`UpgradeDiff` gives each path one of the kinds of the `ChangeKind` enumeration. The same kinds are used by the preview,
by the uninstall and by the doctor's drift check.

| Kind | Meaning | Written or removed |
| --- | --- | --- |
| `added` | The render has a file the disk does not hold | Written |
| `changed` | The file exists and its render has changed (a template or an override changed) | Rewritten, after a backup if it was edited by hand |
| `drifted` | The file was edited by hand and differs from the manifest | Replaced only when the person confirms it |
| `orphan` | An override that targets no managed file | Reported only, never deleted (BR-F3-02) |
| `removed` | The manifest lists the file, and it is gone from the render (or is to be uninstalled) | Deleted |
| `unchanged` | The file already holds the expected content | Nothing |

### The uninstall flow

[`Uninstall`](uninstall/uninstall.py) runs for one scope only, named with `--scope`, and does this:

1. Read the manifest of the scope (`LifecycleFlow._read_manifest`), and refuse a path that resolves outside the scope
   root (`_check_inside`).
2. Build the preview. Drifted files are listed apart from the untouched ones.
3. Ask about each drifted file, then once about the untouched managed files. `--yes` answers both, and keeps the
   drifted files.
4. Back up the hand-edited files the person confirmed, delete the files that go, then remove the folders they leave empty, deepest first, never the root.
5. Keep the overrides folder unless the person asks for it (`purge_overrides`). The manifest is deleted when nothing is left,
   or saved with the entries that were kept.

### The doctor

[`Doctor`](doctor/doctor.py) reads `harness.yaml`, the manifest of each scope, the adapters, the overrides folder and
the drift check, and returns a `Diagnostic` of checks. It writes nothing. Its checks fall into four sections of
[S-F3-02](../../../../docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md): the project scope,
the global scope, the drift, and the files that both scopes manage (the project file wins). An orphan override and a
hand-edited file are failures, a missing adapter on the machine is a warning.

`diagnose()` and `doctor()` are coroutines, unlike the public methods of `Upgrade` and `Uninstall`: the check of each
adapter awaits its `check_available()`, which reads the tool's version through a `ToolVersionProbe`, an
`AsyncRunnable` of [`adapter/ai/version/`](../../adapter/ai/version/probe.py). The `doctor` command runs them with
`asyncio.run`.

[`DiagnosticPrinter`](doctor/diagnostic.py) writes that diagnostic as the report in `display(diagnostic)`,
section by section, with the word `ok`, `warn`, `FAIL` or `info` before each line and the fix under every failure.

### Errors and exit codes

Every error of this module is an `SELifecycleError`, and its `EXIT_CODE` is the exit code of the command.

| Error | Raised when | Exit code |
| --- | --- | --- |
| `SELifecycleError` | The base class of every lifecycle error | `FAILURE` (1) |
| `SELifecycleAdapterInvalid` | The registry gives a class that is no AI tool adapter | `USAGE` (2) |
| `SELifecycleBackupFailed` | A backup copy cannot be read or written | `FAILURE` (1) |
| `SELifecycleConfigRefused` | `harness.yaml` is missing, unreadable, unparsable or invalid | `USAGE` (2) |
| `SELifecycleManifestUnreadable` | The manifest of a scope cannot be read or parsed | `FAILURE` (1) |
| `SELifecyclePathOutsideScope` | A manifest entry resolves outside the scope root | `FAILURE` (1) |
| `SELifecycleScopeMissing` | An uninstall is asked for without `--scope` | `USAGE` (2) |

The errors are grouped in [`exception/lifecycle_errors.py`](exception/lifecycle_errors.py). The doctor does not raise
them: it reports them as failures and its exit code is `SUCCESS` (0) only for a healthy installation.

## 🕸️ Code graph

![graphify graph of lifecycle](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and
a dashed edge a link graphify inferred rather than read. Its most connected nodes are `Uninstall` (18 edges), `Upgrade`
(15), `Toolset` (13), `Doctor` (12) and `SELifecycleError` (9). The [graph report](.graphify/GRAPH_REPORT.md) lists its
communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/lifecycle
```

## 📁 Structure

```text
lifecycle/
├── README.md                   # This page
├── lifecycle.py                # LifecycleFlow: the base of the three flows, with what they share
├── upgrade/                    # The upgrade flow, the diff of changes and the render of a scope
│   ├── upgrade.py              # Upgrade: preview, confirm, back up, write
│   ├── diff.py                 # UpgradeDiff: classifies every path
│   └── scope_render.py         # ScopeRender: renders a scope, overrides merged, templates found where each adapter keeps them
├── uninstall/
│   └── uninstall.py            # Uninstall: one scope, manifest files only
├── doctor/                     # The doctor run and its report
│   ├── doctor.py               # Doctor: diagnoses, writes nothing
│   └── diagnostic.py           # DiagnosticPrinter: the doctor report
├── preview/
│   └── screen.py               # PreviewScreen: the preview of a change
├── toolset/
│   └── toolset.py              # Toolset: the AI tool adapters of the config
├── backup/
│   └── folder.py               # BackupFolder: copies before a replace
├── exception/
│   └── lifecycle_errors.py     # The SELifecycleError family
└── .graphify/                  # The code graph and its report
```

## 🚀 Usage

The module is used by the commands, not run directly. A command builds the flow with the roots of each scope and runs it:

```python
from hscaffold.module.lifecycle.upgrade.upgrade import Upgrade

exit_code = Upgrade(roots, engine_version, dry_run=True).upgrade()
```

`dry_run=True` shows the preview and writes nothing. `assume_yes=True` writes without asking, and keeps every file
edited by hand.

## ✅ Testing

```bash
uv run --package hscaffold pytest tests/lifecycle -n 2
```

## 📖 Related documentation

- [f03-harness-lifecycle](../../../../docs/specs/02-functional/f03-harness-lifecycle/README.md): the use cases, screens
  and business rules of the lifecycle.
- [t07-templates-and-managed-files](../../../../docs/specs/03-technical/t07-templates-and-managed-files/README.md): the
  templates and the managed files that the upgrade writes.
- [Roadmap](../../../../docs/specs/00-vision/roadmap/README.md): the ticket `T1.10` that builds this module.

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the harness of SimpleERP · Apache-2.0</sub></p>
