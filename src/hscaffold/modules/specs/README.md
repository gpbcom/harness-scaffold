<p align="center">
  <h1 align="center">📚 <code>specs/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-blue">
</p>

<p align="center">
  <b>The specifications folder</b> of a project: <b>create</b> it with <code>hscaffold spec init</code>, from ten page
  templates and seven section READMEs, and <b>override</b> any of them from <code>.hscaffold/overrides/</code>. Every
  page keeps the sections and the flowchart its kind needs, and nothing is written without a preview.
</p>

> [!NOTE]
> **Status:** the creation of the folder exists and is covered by its tests, built by the ticket that fills this module
> (`T3.05`). The folder is reached through `hscaffold spec init`, wired in the command layer. What comes next: the page
> commands (`spec new`, the checks of the specifications), in the [roadmap](../../../../docs/specs/00-vision/roadmap/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [🧩 Overriding a template](#-overriding-a-template)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`specs/` is the module behind `hscaffold spec init`. It creates the specifications folder of a project, `docs/specs/` by
default, in the layout of SimpleERP's specifications: a root README, one README per section (vision, users, functional,
technical, decisions, questions) and a `_templates/` folder holding the page templates that the person copies to write a
new page. The folder is a **flow**, not a store: it renders the shipped templates, shows what it would write, and writes
only the files that differ from the disk and the manifest.

The module sits in the lifecycle of the harness. Its one class, [`SpecFolder`](folders/folder.py), extends the
[`LifecycleFlow`](../lifecycle/lifecycle.py) base of [`modules/lifecycle/`](../lifecycle/README.md), so it reads
`harness.yaml`, writes its manifest and shows its preview through the same steps as `upgrade`. The templates are read
through [`SpecTemplateSet`](templates/template_set.py), and the render of a page goes through the managed-file helpers of
`hscaffold/managed/`.

| Delivers | Specification |
| --- | --- |
| Create the specifications folder, from the shipped templates | [UC-F4-01](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md) |
| A project may override the templates | [BR-F4-06](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md) |
| Every use case and every flow has its flowchart | [BR-F4-07](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md) |
| The templates are adapted to a developer tool | [D25](../../../../docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md) |
| The layout of the templates and of the overrides | [I-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) |
| A manifest lists every managed file | [REQ-T07-02](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md) |
| Running a command again changes nothing the second time | [REQ-T01-03](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) |

## 💼 Business logic

- **A project starts from a complete folder.** `spec init` writes every section README and every template of
  `_templates/`, so a team can write its first page without setting the layout up by hand
  ([UC-F4-01](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md)).
- **A project may change a template, and keep its own wording.** A file in `.hscaffold/overrides/` replaces the shipped
  file of the same path, and its change is shown in the preview as an override
  ([BR-F4-06](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)).
- **A page template keeps its flowchart.** An overriding page template that loses a section a use case or a flow needs
  is refused before anything is written
  ([BR-F4-07](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)).
- **The folder holds specifications and nothing else.** A file that is not a specification, in the folder the command
  writes, stops the run: the person picks another folder or empties this one.
- **A file edited by hand is never overwritten silently.** A replacement is confirmed file by file, and the previous
  content is saved in `.hscaffold/backups/` first
  ([BR-F3-03](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)).
- **A second run changes nothing.** The folder is compared with the render and the manifest, so an up-to-date folder
  ends with a preview that says so ([REQ-T01-03](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- **The module must be on.** `spec init` refuses to run while `modules.specs` is `false` in `harness.yaml`.

## ⚙️ How it works

```mermaid
flowchart TD
    cmd[spec init command] --> init[SpecFolder.init]
    init --> cfg[harness.yaml: modules.specs]
    cfg --> render[SpecFolder.render]
    render --> tpl[SpecTemplateSet and TemplateRenderer]
    render --> ovr[OverrideFolder.merge_all]
    ovr --> sec{Page override keeps its sections?}
    sec -- no --> refuse[Refused, nothing written]
    sec -- yes --> check[SpecFolder.check: no foreign file]
    check --> diff[UpgradeDiff and PreviewScreen]
    diff --> ask{Confirmed?}
    ask -- no --> stop[Nothing written]
    ask -- yes --> backup[BackupFolder]
    backup --> gen[Generation writes the files]
    gen --> manifest[(Manifest)]
```

The creation flow, in the order it runs:

1. **Read the configuration.** [`SpecFolder.init`](folders/folder.py) loads `harness.yaml` through `_load_config`, and
   refuses the run with an `SESpecModuleOff` when `modules.specs` is `false`. The folder is then normalised by
   `_normalised_folder`: a path that is absolute, empty or holds a `.` or `..` segment is refused with an
   `SESpecFolderInvalid`.
2. **Render the folder.** [`SpecFolder.render`](folders/folder.py) renders every entry of the template set. The entries
   come from [`SpecTemplateSet`](templates/template_set.py), which reads [`templates.yaml`](templates/templates.yaml): one
   id, a version, a kind (`readme` or `page`), the template file and the target path. Each entry is rendered by
   `TemplateRenderer` with the values of `harness.yaml`, from the files of [`templates/`](templates/).
3. **Merge the overrides.** `OverrideFolder.merge_all` reads the files of `.hscaffold/overrides/` and puts each one on
   the render of the same target path. An override with no shipped target is an orphan, and is reported but never
   written. A page override goes through [`TemplateSectionCheck`](templates/sections/template_section_check.py), which
   refuses it with `SESpecTemplateNoSection` when it has no level-two section, or with
   `SESpecTemplateSectionRemoved` when it lacks one of the entries of its `required-sections` in `templates.yaml`. Only
   the use-case and flow templates list such entries (`## Flowchart` and `## Sequence diagram`).
4. **Refuse foreign files.** [`SpecFolder.check`](folders/folder.py) refuses the run with an `SESpecFolderForeignFile` when
   the folder holds a file that is neither in the manifest nor in the render, and whose suffix is not a specification
   suffix (`.md`).
5. **Preview.** [`UpgradeDiff`](../lifecycle/upgrades/upgrade_diff.py) compares the render with the disk and the
   manifest. `_mark_overrides` gives the reason `override` to every added or changed file that an override replaced, and
   [`PreviewScreen`](../lifecycle/previews/preview_screen.py) displays the result. A folder that is up to date ends here
   with `SUCCESS`.
6. **Confirm.** The person answers the question, or `--yes` answers it. A file edited by hand is asked about on its own
   (`_replaced`), and a declined answer writes nothing.
7. **Back up.** [`BackupFolder`](../lifecycle/backups/backup_folder.py) saves each replaced file under
   `.hscaffold/backups/<UTC stamp>/` before anything is written.
8. **Write.** The `Generation` of [`managed/generations/`](../../managed/generations/generation.py) writes the added,
   changed and confirmed files, and records the manifest of the folder, so the next run compares with what was written.

The page templates and the section READMEs are plain Markdown. The shipped set is:

| Part | Files | Holds |
| --- | --- | --- |
| The root README | `templates/readmes/root.md` | The entry page of the specifications, for the whole project |
| Six section READMEs | `templates/readmes/vision.md`, `users.md`, `functional.md`, `technical.md`, `decisions.md`, `questions.md` | The index of each section, one table of its items |
| The templates' README | `templates/readmes/templates.md` | The page of `_templates/`, what each template is for |
| Ten page templates | `templates/pages/use-case.md`, `entity.md`, `business-rule.md`, `flow.md`, `screen.md`, `persona.md`, `requirement.md`, `interface.md`, `decision.md`, `question.md` | One page per item, with its sections and, for a use case and a flow, its flowchart |

The copies that the person writes from are the page templates under `docs/specs/_templates/`, rendered from these files
with the target of `templates.yaml`.

### The flowchart rule

A use case and a flow each show a Mermaid flowchart. `TemplateSectionCheck` reads the text of an overriding page
template: it lists the level-two headings (`## `) outside code fences, and refuses an override that removes a section
its kind needs. The check reads only the override's text, so it never judges the pages that already exist.

## 🕸️ Code graph

![graphify graph of specs](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and
a dashed edge a link graphify inferred rather than read. Its most connected nodes are `SpecFolder` (15 edges),
`SESpecError` (9), `SpecTemplateSet` (9) and `TemplateSectionCheck` (7). The [graph report](.graphify/GRAPH_REPORT.md)
lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/modules/specs
```

## 📁 Structure

```text
specs/
├── README.md                     # This page
├── __init__.py
├── folders/
│   ├── __init__.py
│   └── folder.py                 # SpecFolder: init, render, check, first_foreign, the flow of spec init
├── templates/
│   ├── __init__.py
│   ├── template_set.py           # SpecTemplateSet: reads templates.yaml into the entries to render
│   ├── templates.yaml            # The shipped set: id, kind, file and target of each template
│   ├── sections/
│   │   ├── __init__.py
│   │   └── template_section_check.py # TemplateSectionCheck: the sections of an overriding page template
│   ├── readmes/                  # The root README, the six section READMEs and the templates' README
│   └── pages/                    # The ten page templates
└── exceptions/
    ├── __init__.py
    └── spec_errors.py            # The SESpecError family
```

## 🚀 Usage

The command `spec init` runs the flow in the project root, and writes the folder after the preview:

```bash
hscaffold spec init [--folder <path>] [--yes]
```

`--folder` names the folder of the specifications, `docs/specs` when omitted, and `--yes` writes without asking. Exit
codes: `0` on success or when there is nothing to do; `1` for a module that is off, a foreign file, a template error, a
drifted file left unwritten or a failed write; `2` for a missing or invalid `harness.yaml`, an invalid folder or a usage
error. The flow itself is built with the roots of each scope, the engine version, and the choice of folder and of
unattended writing, as the command does:

```python
from hscaffold.modules.specs.folders.folder import SpecFolder

exit_code = SpecFolder(roots, engine_version, assume_yes=True).init()
```

## 🧩 Overriding a template

A project changes a shipped template by writing a file at the same path under `.hscaffold/overrides/`. For a page
template, the file is `.hscaffold/overrides/docs/specs/_templates/use-case.md`, and it replaces the shipped
`_templates/use-case.md` when the folder is rendered. An override must keep:

- at least one level-two heading (`## `), outside code fences;
- every section listed under `required-sections` of its entry in `templates.yaml`, which only the use-case and flow
  templates have (`## Flowchart` and `## Sequence diagram`), so that a use case or a flow keeps its flowchart
  ([BR-F4-07](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)).

The override is shown in the preview with the reason `override`, and `hscaffold doctor` reports an override that targets
no managed file as an orphan. Removing the override file brings the shipped template back at the next `spec init`.

## ✅ Testing

```bash
uv run --package hscaffold pytest tests/modules/specs -n 2
```

## 📖 Related documentation

- [f04-specifications](../../../../docs/specs/02-functional/f04-specifications/README.md): the use cases, screens and
  business rules of the specifications folder.
- [t07-templates-and-managed-files](../../../../docs/specs/03-technical/t07-templates-and-managed-files/README.md): the
  templates, the overrides and the manifest that the folder writes.
- [lifecycle](../lifecycle/README.md): the base flow that `SpecFolder` extends, and the upgrade that keeps the folder
  up to date.
- [Roadmap](../../../../docs/specs/00-vision/roadmap/README.md): the ticket `T3.05` that builds this module.

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the harness of SimpleERP · Apache-2.0</sub></p>
