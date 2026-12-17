<p align="center">
  <h1 align="center">📚 <code>spec/</code></h1>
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
> **Status:** the creation of the folder (`T3.05`), the creation of a page with its next free ID (`T3.06`) and the
> checks of the five structural rules (`T3.07`) exist and are covered by their tests. The folder is reached through
> `hscaffold spec init`, a page through `hscaffold spec new` and the checks through `hscaffold spec check`, all wired in
> the command layer. What comes next: the semantic checks of step 8 of [UC-F4-03](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md),
> which are not built yet, in the [roadmap](../../../../docs/specs/00-vision/roadmap/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [🧩 Overriding a template](#-overriding-a-template)
- [📋 Known findings of this repository](#-known-findings-of-this-repository)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`spec/` is the module behind `hscaffold spec init`, `hscaffold spec new` and `hscaffold spec check`. It creates the specifications folder of a project, `docs/specs/` by
default, in the layout of SimpleERP's specifications: a root README, one README per section (vision, users, functional,
technical, decisions, questions) and a `_templates/` folder holding the page templates that the person copies to write a
new page. The folder is a **flow**, not a store: it renders the shipped templates, shows what it would write, and writes
only the files that differ from the disk and the manifest. `spec new` creates one page, or the pages of a batch file, each with the next free ID of its kind and owner, and writes it with the index row of its folder and the record of the IDs given.
`spec check` reads every page of the folder and reports each breach of its five structural checks, with its page and its line, and writes no file.

The module sits in the lifecycle of the harness. Its flows share one base, [`SpecFlow`](flow.py), which extends the
[`LifecycleFlow`](../lifecycle/flow.py) base of [`module/lifecycle/`](../lifecycle/README.md) and holds the project
root, the folder of the specifications and the switch of the module. [`SpecFolder`](folder/folder.py) (`spec init`),
[`SpecPageCreation`](page/creation.py) (`spec new`) and [`SpecCheck`](check/check.py) (`spec check`) extend it. `spec init`
reads `harness.yaml`, writes its manifest and shows its preview through the same steps as `upgrade`. The templates are read
through [`SpecTemplateSet`](page/template/set.py), and the render of a page goes through the managed-file helpers of
`hscaffold/engine/managed/`.

| Delivers | Specification |
| --- | --- |
| Create the specifications folder, from the shipped templates | [UC-F4-01](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md) |
| Create a page with its next free ID, or none at all when a step fails | [UC-F4-02](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md) |
| One page per item, with its ID and its own file | [BR-F4-01](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md) |
| An ID never changes and is never reused | [BR-F4-02](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md) |
| A page keeps its template's sections, in order and none blank | [BR-F4-03](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md) |
| The record of a page and the ID it was given | [E-F4-01](../../../../docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md), [E-F4-02](../../../../docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md) |
| A project may override the templates | [BR-F4-06](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md) |
| Every use case and every flow has its flowchart | [BR-F4-07](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md) |
| Check the specifications: sections, IDs, links, navigation and flowcharts, with the page and the line of each breach | [UC-F4-03](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md) |
| The report of the check: one line per breach, and the exit code | [S-F4-01](../../../../docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md) |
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
- **A new page takes the next free ID, and the ID never changes.** `spec new` gives a page the number after the highest one
  of its kind and owner, counting the pages of the folder, the rows of its README and the record of the IDs already given.
  An ID is never reused, even when its page is removed later
  ([BR-F4-01](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md),
  [BR-F4-02](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)).
- **A page is written whole or not at all.** Its file, the file of the previous page, the README index and the record of
  IDs are written together, or none of them is changed, and a failed run gives no ID away
  ([UC-F4-02](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md)).
- **A project's template keeps the sections of its kind.** A page is built from the template of its kind, the project's
  override first, so the sections of a use case or a flow stay in order and none is left blank
  ([BR-F4-03](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md),
  [BR-F4-06](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)).
- **The checks read the folder and change nothing.** `spec check` reads every page once and prints each breach with its page,
  its line and its check. A clean folder prints nothing in plain mode
  ([UC-F4-03](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)).
- **A page keeps its sections, its IDs and its links.** The checks refuse a section that is missing, out of order, repeated or
  blank, an ID that is duplicated or cited but unknown, and a relative link or anchor that resolves to nothing
  ([BR-F4-03](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md),
  [BR-F4-07](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)).
- **The module must be on.** `spec init`, `spec new` and `spec check` refuse to run while `modules.specs` is `false` in `harness.yaml`.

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

1. **Read the configuration.** [`SpecFolder.init`](folder/folder.py) reads `harness.yaml` through `SpecFlow._spec_config`,
   which calls the `_load_config` of `LifecycleFlow`, and refuses the run with an `SESpecModuleOff` when `modules.specs` is `false`. The folder is then normalised by
   `_normalised_folder`: a path that is absolute, empty or holds a `.` or `..` segment is refused with an
   `SESpecFolderInvalid`.
2. **Render the folder.** [`SpecFolder.render`](folder/folder.py) renders every entry of the template set. The entries
   come from [`SpecTemplateSet`](page/template/set.py), which reads [`templates.yaml`](page/template/templates.yaml): one
   id, a version, a kind (`readme` or `page`), the template file and the target path. Each entry is rendered by
   `TemplateRenderer` with the values of `harness.yaml`, from the files of [`template/`](page/template/).
3. **Merge the overrides.** `OverrideFolder.merge_all` reads the files of `.hscaffold/overrides/` and puts each one on
   the render of the same target path. An override with no shipped target is an orphan, and is reported but never
   written. A page override goes through [`TemplateSectionCheck`](page/template/section/check.py), which
   refuses it with `SESpecTemplateNoSection` when it has no level-two section, or with
   `SESpecTemplateSectionRemoved` when it lacks one of the entries of its `required-sections` in `templates.yaml`. Only
   the use-case and flow templates list such entries (`## Flowchart` and `## Sequence diagram`).
4. **Refuse foreign files.** [`SpecFolder.check`](folder/folder.py) refuses the run with an `SESpecFolderForeignFile` when
   the folder holds a file that is neither in the manifest nor in the render, and whose suffix is not a specification
   suffix (`.md`).
5. **Preview.** [`UpgradeDiff`](../lifecycle/upgrade/diff/diff.py) compares the render with the disk and the
   manifest. `_mark_overrides` gives the reason `override` to every added or changed file that an override replaced, and
   [`PreviewScreen`](../lifecycle/upgrade/preview/preview.py) displays the result. A folder that is up to date ends here
   with `SUCCESS`.
6. **Confirm.** The person answers the question, or `--yes` answers it. A file edited by hand is asked about on its own
   (`_replaced`), and a declined answer writes nothing.
7. **Back up.** [`BackupFolder`](../lifecycle/backup/backup.py) saves each replaced file under
   `.hscaffold/backups/<UTC stamp>/` before anything is written.
8. **Write.** The `Generation` of [`managed/generation/`](../../engine/managed/generation/generation.py) writes the added,
   changed and confirmed files, and records the manifest of the folder, so the next run compares with what was written.

### The page creation flow

`spec new` runs the flow of [`SpecPageCreation`](page/creation.py). It is the flow of
[UC-F4-02](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md),
in this order: refuse, lock, allocate, build every text, write all or none, release, print.

```mermaid
flowchart TD
    cmd[spec new command] --> req[SpecPageCreation.new]
    req --> refuse{Request, module, folder and owner fit?}
    refuse -- no --> stop[Refused: nothing written, no ID taken]
    refuse -- yes --> lock[IdAllocationLock.acquire]
    lock --> alloc[SpecIdAllocator.next_id]
    alloc --> build[Build every text of the page in memory]
    build --> write{SpecWriteTransaction.write}
    write -- failure --> roll[Rolled back: nothing kept]
    write -- success --> rel[IdAllocationLock.release]
    rel --> print[Print the ID and the path of each page]
```

1. **Read the request.** [`SpecPageRequest`](../../model/module/spec/page/request.py) checks the kind, the owner and the title of
   one page. A batch file, read by [`PageBatchFile`](page/batch.py), gives one request per object. A batch file given with
   a kind or a title is refused, and so is a missing kind or title when no batch file is given.
2. **Refuse before the lock.** The configuration is read, `modules.specs` must be `true`, and the folder is normalised: a
   folder that is absolute, empty or holds a `.` or `..` segment is refused. Each request then finds its kind in
   [`SpecKindCatalog`](page/kind/kind.py), from [`kinds.yaml`](page/kind/kinds.yaml), and its owner folder. An owner
   that does not fit the kind, or an owner folder that does not exist, refuses the whole run, so no page of a batch is
   written.
3. **Lock.** [`IdAllocationLock`](../../core/file/lock/id/lock.py) creates `.ids.lock` in the specifications folder, exclusively, and retries
   until its timeout (10 seconds by default). Two runs cannot give the same number, and a lock that stays held raises
   `SESpecIdLockTimeout`.
4. **Allocate.** [`SpecIdAllocator`](page/id/id.py) reads the file names of the owner folder, the IDs of the README
   table and the record [`ids.md`](page/id/record.py) of that folder, and takes the highest number of its kind and owner plus
   one, or `1` when there is none. It only reads: the lock is held by the caller.
5. **Build every text.** For each page, [`PageFileName`](page/name.py) gives the file name from the ID and the title,
   and a page that already exists is refused. [`PageTemplateSource`](page/template/template.py) builds the page from the template of
   its kind: the project's override under `docs/specs/_templates/`, merged by the override rules and checked for its
   sections, or else the shipped template. The breadcrumb, the footer and the heading come from
   [`SpecPageNavigation`](page/navigation/navigation.py), which also links the previous page of the same kind and owner by its
   footer. [`SpecFolderContents`](page/navigation/contents.py) adds the row of the page to the README's Contents table, and
   the record adds the new ID to `ids.md`. Nothing is written yet.
6. **Write all or none.** [`SpecWriteTransaction`](../../core/file/text/transaction.py) writes each text to a temporary file beside its
   target, then moves it into place with `os.replace`. A failure puts back the files it replaced, removes the new ones and
   every temporary file, so the folder is left as it was. The record is one of the texts, so it is written with the page.
7. **Release.** The lock is released in a `finally` block, whether the write succeeded or not.
8. **Print.** The command prints one line per page, `<ID> <path>`, with the path relative to the project root.

**Why a failed run takes no ID.** The number of an ID is never stored by itself: it is the number that follows the pages
and records that exist. A run that fails before its write leaves no file, no README row and no record line, so the next
run finds the same highest number and gives the same ID to the same page. The record is written last, in the same
transaction as the page, so a page never exists without its ID being recorded.

**A batch is not one transaction.** Each page of a batch is written in its own transaction, under one lock. A batch that
fails on a later page keeps the pages written before it, and the command reports the failure of that page.

### The page template, the navigation and the Contents

- **The file name** is the ID in lower case, then the slug of the title: `br-f4-07-<slug>.md`, with a slug of lower-case
  ASCII letters, digits and dashes ([`PageFileName`](page/name.py)).
- **The template** is the shipped page template of the kind, rendered from [`template/pages/`](page/template/pages/) through
  [`templates.yaml`](page/template/templates.yaml). A project overrides it with a file at `docs/specs/_templates/<template>.md`
  in the override folder, and an override that loses a required section is refused, as in the rule above
  ([BR-F4-06](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)).
- **The breadcrumb** links each README from the specifications root down to the owner folder, then the page itself.
- **The footer** links the previous page of the same kind and owner, and the up link. The previous page gets the link to
  the new one in its own footer.
- **The Contents** of the owner folder's README gets one row for the page, with its icon, its ID, its title and its link.
  A README without a usable Contents table refuses the run.

### The IDs

[`SpecIdAllocator`](page/id/id.py) reads the numbers of an ID of one kind and owner, with the pattern of its prefix and
owner, such as `BR-F4-<number>`. [`IdAllocationLock`](../../core/file/lock/id/lock.py) guards the allocation with `.ids.lock`, and
[`RetiredIdRecord`](page/id/record.py) keeps `ids.md` in the owner folder, a list of every ID the command gave there, which
must not be edited by hand. The record is what keeps an ID from being reused after its page is removed.

The page templates and the section READMEs are plain Markdown. The shipped set is:

| Part | Files | Holds |
| --- | --- | --- |
| The root README | `template/readmes/root.md` | The entry page of the specifications, for the whole project |
| Six section READMEs | `template/readmes/vision.md`, `users.md`, `functional.md`, `technical.md`, `decisions.md`, `questions.md` | The index of each section, one table of its items |
| The templates' README | `template/readmes/templates.md` | The page of `_templates/`, what each template is for |
| Ten page templates | `template/pages/use-case.md`, `entity.md`, `business-rule.md`, `flow.md`, `screen.md`, `persona.md`, `requirement.md`, `interface.md`, `decision.md`, `question.md` | One page per item, with its sections and, for a use case and a flow, its flowchart |

The copies that the person writes from are the page templates under `docs/specs/_templates/`, rendered from these files
with the target of `templates.yaml`.

### The flowchart rule

A use case and a flow each show a Mermaid flowchart. `TemplateSectionCheck` reads the text of an overriding page
template: it lists the level-two headings (`## `) outside code fences, and refuses an override that removes a section
its kind needs. The check reads only the override's text, so it never judges the pages that already exist.

### The check flow

`spec check` runs the flow of [`SpecCheck`](check/check.py), which writes no file. It is the part of
[UC-F4-03](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md) that reads
the structure of the pages, and it leaves out the semantic checks of its step 8.

```mermaid
flowchart TD
    cmd[spec check command] --> check[SpecCheck.check]
    check --> cfg{modules.specs is true?}
    cfg -- no --> off[SESpecModuleOff]
    cfg -- yes --> read[SpecCheck.read: SpecTree of every page]
    read -- folder missing or invalid --> missing[SESpecFolderMissing or SESpecFolderInvalid]
    read -- page not UTF-8 --> unreadable[SESpecPageUnreadable]
    read --> tpl[Sections of the template of each kind]
    tpl --> five[Five structural checks]
    five --> sort[Sort by page, line, check and message]
    sort --> report[SpecCheckReport.write_report]
    report --> result{Any finding?}
    result -- no --> ok[ExitCode.SUCCESS]
    result -- yes --> ko[ExitCode.FAILURE]
```

1. **Read the configuration.** `SpecCheck.check` reads `harness.yaml` through `SpecFlow._spec_config`, and refuses a
   project whose `modules.specs` is `false`.
2. **Read the folder.** `SpecCheck.read` normalises the folder with `SpecFlow._normalised_folder`, refuses a folder that
   does not exist with `SESpecFolderMissing`, and builds the [`SpecTree`](tree/tree.py). The tree lists every `.md`
   file below the folder, and it parses each page once into a [`SpecDocument`](tree/document/document.py). A page that
   cannot be read as UTF-8 raises `SESpecPageUnreadable`. A progress line is shown on a rich terminal only.
3. **Read the templates.** `SpecCheck._templates` reads the sections of the template of each kind whose template is
   shipped, through [`PageTemplateSource`](page/template/template.py) and [`TemplateSectionCheck`](page/template/section/check.py).
4. **Run the five checks.** `SpecCheck.findings` runs each check on the tree, and each one is a subclass of
   [`StructuralCheck`](check/structure/structure.py) that builds its findings with `_finding`:

   | Check (`SpecCheckName`) | Class | Refuses |
   | --- | --- | --- |
   | `sections` | [`SpecSectionCheck`](check/structure/page/section.py) | A `##` section that the template lacks, that is out of order, that appears twice or that is blank, and a template section that the page is missing. A section holding only blank lines, comments or headings is blank, but a code fence counts as content, so a section holding only a code block is not blank. A page whose ID has no known kind, or whose kind has no shipped template, is reported as having no template. A page with no ID is not checked here |
   | `ids` | [`SpecIdCheck`](check/structure/reference/id.py) | A file name with no ID, an ID of the wrong form for its kind, a title that does not hold its ID, a second item in one page, an ID outside the folder of its kind and owner, an ID that two pages give, and an ID cited in a text that resolves to no page |
   | `links` | [`SpecLinkCheck`](check/structure/reference/link.py) | A relative link to a file that does not exist, and an anchor that the target page does not have |
   | `navigation` | [`SpecNavigationCheck`](check/structure/page/navigation.py) | A page with no breadcrumb, no title, no status line or no footer, a page that its folder's README does not list in its Contents, and a folder with no README |
   | `flowcharts` | [`SpecFlowchartCheck`](check/structure/page/flowchart.py) | A use case or a flow with no flowchart block, or with no sequence diagram block |

   What is **left alone**: in the links and the cited IDs, the code of a page, its fenced blocks and its inline code are
   skipped; a link with a scheme, such as a remote site, which is never fetched; the `_templates/` folder, which
   `SpecTree.paths` skips with every folder whose name starts with a dot; the `ids.md` record of
   [`RetiredIdRecord`](page/id/record.py), which is not a page; and the breadcrumb and the footer of a README, which is no page
   and so needs neither a breadcrumb nor a footer.
5. **Sort and report.** `SpecCheck.findings` sorts the findings by page, line, check in the order of the report, and
   message. [`SpecCheckReport`](check/report/report.py) then prints them: in plain mode one line per finding,
   `FAIL  <page>  line <line>  <check>  <message>`, which splits into two lines on a terminal narrower than 80 columns,
   and nothing when there is none; on a rich terminal the findings grouped by page, the count of each check and the
   result.
6. **Exit.** `SpecCheck.check` returns `ExitCode.SUCCESS` with no finding and `ExitCode.FAILURE` with one or more.

## 🕸️ Code graph

![graphify graph of specs](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and
a dashed edge a link graphify inferred rather than read. Its most connected nodes are `SpecDocument` (57 edges), the parsed page, `SpecTree` (43), the
index of the pages, `SpecPageCreation` (22), the flow of `spec new`, `SESpecError` (21), `SpecCheck` (17), the flow of
`spec check`, and `SpecIdCheck` (17). The [graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/spec
```

## 📁 Structure

```text
spec/
├── README.md                  # This page
├── __init__.py
├── flow.py                    # SpecFlow: the base of the flows, the folder normalisation and the module switch
├── check/
│   ├── __init__.py
│   ├── check.py               # SpecCheck: the flow behind spec check, the five checks and the report
│   ├── report/
│   │   ├── __init__.py
│   │   └── report.py          # SpecCheckReport: the plain and the rich report of the findings
│   └── structure/             # The structural checks, one class each
│       ├── structure.py       # StructuralCheck: the base of a check that reads the parsed pages
│       ├── page/
│       │   ├── __init__.py
│       │   ├── flowchart.py   # SpecFlowchartCheck: the flowchart and the sequence diagram of a use case or a flow
│       │   ├── navigation.py  # SpecNavigationCheck: the breadcrumb, title, status line, footer and Contents entry
│       │   └── section.py     # SpecSectionCheck: the sections of a page, against its template
│       └── reference/         # The checks of what a page refers to
│           ├── id.py          # SpecIdCheck: the IDs of the pages and the IDs they cite
│           └── link.py        # SpecLinkCheck: the relative links and their anchors
├── exception/
│   ├── __init__.py
│   └── spec_errors.py         # The SESpecError family
├── folder/
│   ├── __init__.py
│   └── folder.py              # SpecFolder: init, render, check, first_foreign, the flow of spec init
├── page/
│   ├── __init__.py
│   ├── batch.py               # PageBatchFile: the JSON batch file of spec new
│   ├── creation.py            # SpecPageCreation: the flow behind spec new
│   ├── name.py                # PageFileName: the file name of a page, from its ID and title
│   ├── id/
│   │   ├── __init__.py
│   │   ├── id.py              # SpecIdAllocator: the next free ID of a kind and owner, read only
│   │   └── record.py          # RetiredIdRecord: the ids.md record of every ID given
│   ├── kind/
│   │   ├── __init__.py
│   │   ├── kind.py            # SpecKindCatalog: reads kinds.yaml
│   │   └── kinds.yaml         # The kinds of page: code, prefix, template, icon, section, folder, owner, digits
│   ├── navigation/
│   │   ├── __init__.py
│   │   ├── contents.py        # SpecFolderContents: the Contents table of a folder README
│   │   └── navigation.py      # SpecPageNavigation: the breadcrumb, the footer and the next link
│   └── template/
│       ├── __init__.py
│       ├── set.py             # SpecTemplateSet: reads templates.yaml into the entries to render
│       ├── template.py        # PageTemplateSource: the template of a kind, the override first
│       ├── templates.yaml     # The shipped set: id, kind, file and target of each template
│       ├── pages/             # The ten page templates
│       ├── readmes/           # The root README, the six section READMEs and the templates' README
│       └── section/
│           ├── __init__.py
│           └── check.py       # TemplateSectionCheck: the sections of an overriding page template
└── tree/
    ├── __init__.py
    ├── kinds.yaml             # The persona kind, which the tree adds to the kinds of the catalogue
    ├── tree.py                # SpecTree: the pages of the folder, each read and indexed once
    └── document/
        ├── __init__.py
        └── document.py        # SpecDocument: one page read once, with its code and comments masked
```

## 🚀 Usage

The command `spec init` runs the flow in the project root, and writes the folder after the preview:

```bash
hscaffold spec init [--folder <path>] [--yes]
hscaffold spec new <kind> --owner <owner> --title "<title>" [--batch <file.json>] [--folder <path>]
hscaffold spec check [--folder <path>]
```

`spec new` creates one page of the kind `<kind>` under the owner `<owner>` (`F<n>` or `T<nn>`, none for `d` and `q`), or
the pages of a batch file, and prints `<ID> <path>` for each. Its exit codes are `0` on success, `1` for a page that
already exists, a failed write, an unreadable README or record, a timed-out lock or a module that is off, and `2` for an
unknown kind, an invalid owner or owner folder, a missing title, a bad batch file or an invalid folder.

`--folder` names the folder of the specifications, `docs/specs` when omitted, and `--yes` writes without asking. Exit
codes: `0` on success or when there is nothing to do; `1` for a module that is off, a foreign file, a template error, a
drifted file left unwritten or a failed write; `2` for a missing or invalid `harness.yaml`, an invalid folder or a usage
error. The flow itself is built with the roots of each scope, the engine version, and the choice of folder and of
unattended writing, as the command does:

```python
from hscaffold.module.spec.folder.folder import SpecFolder

exit_code = SpecFolder(roots, engine_version, assume_yes=True).init()
```

`spec check [--folder <path>]` checks the pages of the folder, `docs/specs` when `--folder` is omitted, and prints the
breaches of the five checks of [the check flow](#the-check-flow). A clean folder prints nothing in plain mode. Its exit
codes are `0` with no breach, `1` with one breach or more, or a module that is off, and `2` when the check cannot run: no
usable `harness.yaml`, a folder that is missing or invalid, or a page that cannot be read as UTF-8.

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

## 📋 Known findings of this repository

`spec check` on this repository's own `docs/specs/` reports 121 findings at the time of writing, which the list holds as
119 entries. They are listed in
[`known-findings.yaml`](../../../../tests/module/spec/check/repository/known-findings.yaml), one entry per distinct
finding with its page, its check and its message, and no line number, so that an edit elsewhere in a page does not break
the list. Two findings with the same page, check and message share an entry. A line goes once its page is fixed, and a
new page adds none, because a new page passes the check.
`test_every_finding_of_the_repository_is_listed` fails on a finding that the list does not hold, and
`test_the_list_is_sorted_and_holds_no_double` keeps the list sorted and free of repeats.

## ✅ Testing

```bash
uv run --package hscaffold pytest tests/module/spec -n 2
```

## 📖 Related documentation

- [f04-specifications](../../../../docs/specs/02-functional/f04-specifications/README.md): the use cases, screens and
  business rules of the specifications folder.
- [t07-templates-and-managed-files](../../../../docs/specs/03-technical/t07-templates-and-managed-files/README.md): the
  templates, the overrides and the manifest that the folder writes.
- [lifecycle](../lifecycle/README.md): the base flow that `SpecFolder` extends, and the upgrade that keeps the folder
  up to date.
- [UC-F4-02, create a page with its next free ID](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md),
  and its business rules [BR-F4-01](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)
  and [BR-F4-02](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md).
- [UC-F4-03, check the specifications](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md),
  with its report [S-F4-01](../../../../docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md)
  and [BR-F4-03](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md).
- [Roadmap](../../../../docs/specs/00-vision/roadmap/README.md): the tickets `T3.05`, `T3.06` and `T3.07` that build this module.

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the harness of SimpleERP · Apache-2.0</sub></p>
