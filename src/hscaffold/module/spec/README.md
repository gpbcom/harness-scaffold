<p align="center">
  <h1 align="center">📚 <code>spec/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-blue">
</p>

<p align="center">
  <b>The specifications folder</b> of a project: <b>create</b> it with <code>hscaffold spec init</code>, from ten page
  templates and seven section READMEs, with two GUI templates when a graphical interface is declared, and <b>override</b>
  any of them from <code>.hscaffold/overrides/</code>. Every page keeps the sections and the flowchart its kind needs,
  and nothing is written without a preview.
</p>

> [!NOTE]
> **Status:** the creation of the folder (`T3.05`), the creation of a page with its next free ID (`T3.06`) and the
> checks of the five structural rules (`T3.07`) and of the releases page (`T9.64`) exist and are covered by their
> tests. The folder is reached through
> `hscaffold spec init`, a page through `hscaffold spec new`, the checks through `hscaffold spec check` and the change
> proposals through the four sub-commands of `hscaffold spec change`, all wired in the command layer. The clarification flow that turns the findings of the semantic checks into questions
> ([BR-F4-08](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md))
> exists with its base class `SemanticCheck` and its tests. The glossary check and the drift check (`T3.34`) are built and
> tested. `spec check` now runs the contradiction, usage and duplicate checks by default; the glossary and drift checks
> run only when they are passed through `SpecCheck(checks=[...])`. The `specs.checks` and `specs.duplicates` keys are not
> read yet, and neither is the `specs.glossary` key of `app.yaml`, as the
> [roadmap](../../../../docs/specs/00-vision/roadmap/README.md) orders the wiring.
> The impact flow, `spec impact` (`T3.35`), lists what cites some IDs: the pages, the plan tasks and the other files.
> It only reads. Its flow and its readers are built and tested; the command class of `spec impact` is task `K15` of the
> same ticket, which wires it in the command layer.
>
> The GUI screen templates (`T3.09`) are offered only when `harness.yaml` declares a graphical interface under
> `gui.interfaces`. `spec new s` makes a screen page, and `spec new s --variant list` makes a list view. The mock-ups of the screen states are drawn by the flow of [`mockup/`](mockup/), `T3.10`, which is [the mock-up flow](#the-mock-up-flow); the screenshots of the screens and their checks come with `T3.11` and `T3.12`. The command `hscaffold spec gui mockups`, of [`command/spec/mockups.py`](../../command/spec/mockups.py), runs that flow: it calls `SpecMockups` and nothing else.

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

`spec/` is the module behind `hscaffold spec init`, `hscaffold spec new`, `hscaffold spec check` and `hscaffold spec impact`. It creates the specifications folder of a project, `docs/specs/` by
default, in the layout of SimpleERP's specifications: a root README, one README per section (vision, users, functional,
technical, decisions, questions) and a `_templates/` folder holding the page templates that the person copies to write a
new page. The folder is a **flow**, not a store: it renders the shipped templates, shows what it would write, and writes
only the files that differ from the disk and the manifest. `spec new` creates one page, or the pages of a batch file, each with the next free ID of its kind and owner, and writes it with the index row of its folder and the record of the IDs given.
`spec check` reads every page of the folder and reports each breach of its six structural checks, with its page and its line. It writes no file of its own: the clarification flow of the semantic checks may write an approved edit to a page and a record of its answers, beside the report ([the clarification flow](#the-clarification-flow)). `spec impact` lists what cites one or more
IDs, in the pages, the plan tasks and the other files of the project, and writes nothing: it is [the impact flow](#the-impact-flow).

A project with a graphical interface also gets two templates for its screens, the screen and the list view, which
[`SpecScreenTemplate`](screen/screen.py) offers only when an interface is declared
([UC-F10-01](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), [UC-F10-02](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md)). Without a declared interface the folder holds no screen template, and a
screen page is refused.

The module also holds the change flows of the delta format, the opt-in way to propose a change to the living pages as
one proposal file that is checked, previewed, merged and archived. They are described in [the change flows](#the-change-flows),
and nothing changes in the pages without the `specs.change-format: delta` switch. Without it, the in-place editing of
the pages stays the default ([BR-F4-11](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md)).

The module also holds the retro-spec side, which specifies code written before its specification. Three folders do the
work, each a flow of its own on the same base: [`inventory/`](inventory/inventory.py) lists the routes, jobs, events,
states and screens of the code with their owners; [`coverage/`](coverage/coverage.py) writes one coverage file per owner
and judges the rows of that file, with the file, cell, drawing and finding parts beside it; and [`gate/`](gate/gate.py)
refuses a change that adds an item no specification covers. The command layer reaches them through the
`hscaffold spec retro` sub-commands, `inventory`, `skeleton`, `new`, `check`, `gate` and `findings`, registered by
[`RetroCommand`](../../command/spec/retro.py) and covered by its tests.

The module also holds the mock-up flow, which draws the mock-up of every state of every screen: one HTML file per state, device and persona, under `docs/specs/04-ux/mockups/` by default, or `gui.mockups.folder` of `harness.yaml`. [`SpecMockups`](mockup/mockup.py) reads the states of the screen pages, has an AI coding tool draw each one, or draws a skeleton when no tool is configured, and writes a file only when a headless browser has opened it without an error and its visible text holds no real-looking personal data. It draws nothing when the project declares no graphical interface. The steps are in [the mock-up flow](#the-mock-up-flow).

The module sits in the lifecycle of the harness. Its flows share one base, [`SpecFlow`](flow.py), which extends the
[`LifecycleFlow`](../lifecycle/flow.py) base of [`module/lifecycle/`](../lifecycle/README.md) and holds the project
root, the folder of the specifications and the switch of the module. [`SpecFolder`](folder/folder.py) (`spec init`),
[`SpecPageCreation`](page/creation.py) (`spec new`) and [`SpecCheck`](check/check.py) (`spec check`) extend it. `spec init`
reads `harness.yaml`, writes its manifest and shows its preview through the same steps as `upgrade`. The templates are read
through [`SpecPageTemplate`](page/template/template.py), and the render of a page goes through the managed-file helpers of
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
| Declare the graphical interfaces of the project, which the screen templates need | [UC-F10-01](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md) |
| Specify a screen and its states, from the GUI templates | [UC-F10-02](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), [E-F10-02](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md) |
| Only a project with a graphical interface has mock-ups and screenshots, so only it has screen pages | [BR-F10-01](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md) |
| Every state of every screen has its mock-up | [UC-F10-03](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [BR-F10-02](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md) |
| The mock-ups show fictional data from the entities, as each persona sees it | [BR-F10-03](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md), [E-F10-03](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md) |
| The mock-ups are rendered by a headless browser | [REQ-T12-01](../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md) |
| Screenshots never show real personal data, and the privacy scan of the mock-ups applies the same test | [BR-F10-06](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md) |
| Every use case and every flow has its flowchart | [BR-F4-07](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md) |
| Check the specifications: sections, IDs, links, navigation and flowcharts, with the page and the line of each breach | [UC-F4-03](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md) |
| The semantic checks ask a question and never change the behaviour, the exit code included | [BR-F4-08](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [FL-F4-03](../../../../docs/specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md) |
| The questions of a check, asked one at a time, with the recommended option first, and their record | [S-F4-02](../../../../docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md), [E-F4-06](../../../../docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md) |
| The glossary of the specifications: one row per term, with its definition and its aliases | [E-F4-04](../../../../docs/specs/02-functional/f04-specifications/data/e-f4-04-glossary-term.md) |
| One term, one word: a page that spells a glossary term another way is asked about | [BR-F4-10](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md), [UC-F4-08](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md) |
| The report of the check: one line per breach, and the exit code | [S-F4-01](../../../../docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md) |
| The templates are adapted to a developer tool | [D25](../../../../docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md) |
| The layout of the templates and of the overrides | [I-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) |
| A manifest lists every managed file | [REQ-T07-02](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md) |
| Running a command again changes nothing the second time | [REQ-T01-03](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) |
| Specify existing code from the code, one owner at a time | [UC-F4-05](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md), [FL-F4-02](../../../../docs/specs/02-functional/f04-specifications/flows/fl-f4-02-specify-code-from-the-code.md) |
| Gate the code a change adds: every added item is specified | [UC-F4-06](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md), [BR-F4-05](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md) |
| Collect the findings of a retro-spec run into one dated page | [UC-F4-07](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md) |
| List what a change touches: the pages, plan tasks and files that cite some IDs | [UC-F4-10](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) |
| Propose a change as a delta, opt-in, with the digests of the living pages | [UC-F4-11](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md), [E-F4-05](../../../../docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md) |
| In-place editing stays the default, the delta format is opt-in | [BR-F4-11](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md) |
| Nothing is written without the person's approval | [BR-F3-08](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md) |
| Nothing is invented: a fact no page states is marked as proposed | [BR-F4-04](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md) |

## 💼 Business logic

- **A project starts from a complete folder.** `spec init` writes every section README and every template of
  `_templates/`, so a team can write its first page without setting the layout up by hand
  ([UC-F4-01](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md)).
- **A project with no graphical interface has no screen page.** Only a project that declares a graphical interface under
  `gui.interfaces` of `harness.yaml` gets the screen templates, and so the screen pages
  ([BR-F10-01](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [UC-F10-01](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md)). A `spec new s` for a project with none is refused, and nothing is written.
- **A screen specifies its states.** The two GUI templates keep a `## States` section, which the override of a template
  must keep too ([UC-F10-02](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), [E-F10-02](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md)).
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
- **The checks read the folder and change nothing by themselves.** `spec check` reads every page once and prints each
  breach with its page, its line and its check. A clean folder prints nothing in plain mode
  ([UC-F4-03](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)).
- **A semantic check asks, and never decides.** Its findings are questions with options, the recommended one first. An
  edit is written only when the person approves it, and no question changes the exit code
  ([BR-F4-08](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md),
  [FL-F4-03](../../../../docs/specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md)).
- **A glossary term has one word, and its other spellings are asked about.** The glossary gives each term once, with its
  definition and its aliases. A check asks when a page spells a term another way, uses it as a second word or in another
  sense, or writes a bold word that is no term. Nothing changes until the person answers
  ([BR-F4-10](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md),
  [UC-F4-08](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md)).
- **A hint is no question.** An alias that a page uses in place of its term is a notice, shown once, that never changes
  the exit code ([BR-F4-08](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).
- **A page keeps its sections, its IDs and its links.** The checks refuse a section that is missing, out of order, repeated or
  blank, an ID that is duplicated or cited but unknown, and a relative link or anchor that resolves to nothing
  ([BR-F4-03](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md),
  [BR-F4-07](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)).
- **Every item of the code has one owner.** The owner is the one its cited IDs name most, else the owner of the longest
  code folder above it in `specs.owners`, else `unowned`
  ([UC-F4-05](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md)).
- **Each item is covered once, with a cell a person can check.** A coverage row names the pages that cover the item, a
  technical design anchor, or a decision that leaves it out. A cell naming an unknown ID, a missing anchor or a
  decision that does not exist is reported, and a row that points at a line that moved is stale
  ([E-F4-03](../../../../docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md)).
- **Nothing is invented.** A fact drawn from the code that no specification or decision states is written as
  `(Proposed)`, and a fact with a source ends with that source's ID
  ([BR-F4-04](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).
- **A change cannot add an unspecified item.** The gate judges only the items the change adds, against the Git base, and
  leaves the legacy code alone
  ([BR-F4-05](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md),
  [UC-F4-06](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md)).
- **The findings of a run are kept, not lost.** The reports of the run's agents become one dated page, per owner and per
  kind, and a line repeated by two reports is written once
  ([UC-F4-07](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md)).
- **The impact command only reads.** `spec impact` writes no file, starts no process and asks nothing, so a person can
  list what a change touches before making it ([UC-F4-10](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md)).
- **A withdrawn ID stays allocated.** The IDs of the pages and of every `ids.md` record count, so an ID whose page was
  removed is still known, and `spec impact` lists what still cites it
  ([BR-F4-02](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)).
- **An ID nobody allocated is refused.** `spec impact` stops with `SESpecIdUnknown` (exit code `2`) before it walks the
  project, and names the three closest allocated IDs, or says that no ID is allocated
  ([BR-F4-01](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)).
- **Nothing changes without the delta switch.** The change flows read and write nothing unless `specs.change-format` is
  `delta` in `harness.yaml`. The default stays in-place editing, and a refused run writes nothing
  ([BR-F4-11](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md),
  [UC-F4-11](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md)).
- **A proposal is a file the person writes, and the tools only check it.** The proposal of a ticket is
  `docs/harness/changes/<ticket>.md`, and its archive is `docs/harness/changes/archive/<ticket>.md`. `new` writes its
  base table, and nothing else is written by `check`.
- **A merge writes all or nothing, and only with the person's approval.** The files are written together under the ID
  lock, after the confirmation, or none of them is changed. A confirmation that nobody gives refuses the merge
  ([BR-F3-08](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
- **A living page that changed since the proposal stops the merge.** The digest of a modified or removed page must
  match its base row, or nothing is written.
- **A contradiction is a question, never a failure.** The check of a proposal prints the contradictions with their
  options, and no contradiction changes the exit code ([BR-F4-08](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).
- **A contradiction is searched for across the whole folder.** `spec check` runs the contradiction check by default. The
  `spec contradictions` command is Proposed (UC-F4-09) and not wired yet: its flow, `ContradictionSearch`, would call the same check. Two statements are candidates when two pages cite the same IDs and state different
  values. An AI coding tool, when one is set up, confirms or clears each candidate, and a candidate it cannot judge stays
  a possible contradiction. The search asks and never changes a page or the behaviour the pages state
  ([UC-F4-09](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md), [D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- **The module must be on.** `spec init`, `spec new` and `spec check` refuse to run while `modules.specs` is `false` in `harness.yaml`.



- **Every state of every screen has its mock-up.** `SpecMockups` draws one mock-up for each state of each screen that
  shows images, for each persona and each device the state lists, so that a reviewer sees every state the screen can
  show ([UC-F10-03](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [BR-F10-02](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md)).
- **The data is fictional.** A mock-up shows the fields of the entities of its state, as the persona that sees the state
  sees them, and the brief asks the agent for fictional data only ([BR-F10-03](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md),
  [E-F10-03](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md)).
- **A mock-up with a problem is not written.** A page whose visible text holds a real-looking e-mail address on a domain
  that is not reserved, a phone number without a fictional prefix or a card number that passes the Luhn check fails at
  once, and a page that a browser cannot open cleanly is not written either ([BR-F10-06](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
- **No graphical interface, no mock-up.** A project that declares no interface under `gui.interfaces` gets the message
  `Mock-ups: off` and no file, and the run ends with `SUCCESS` ([BR-F10-01](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).

## ⚙️ How it works

```mermaid
flowchart TD
    cmd[spec init command] --> init[SpecFolder.init]
    init --> cfg[harness.yaml: modules.specs]
    cfg --> render[SpecFolder.render]
    render --> tpl[SpecPageTemplate and TemplateRenderer]
    render --> ovr[OverrideFolder.merge_all]
    ovr --> sec{Page override keeps its sections?}
    sec -- no --> refuse[Refused, nothing written]
    sec -- yes --> check[SpecFolder.check: no foreign file]
    check --> diff[UpgradeDiff and UpgradePreview]
    diff --> ask{Confirmed?}
    ask -- no --> stop[Nothing written]
    ask -- yes --> backup[BackupFolder: only the hand-edited files replaced]
    backup --> gen[Generation writes the files]
    gen --> manifest[(Manifest)]
```

The creation flow, in the order it runs:

1. **Read the configuration.** [`SpecFolder.init`](folder/folder.py) reads `harness.yaml` through `SpecFlow._spec_config`,
   which calls the `_load_config` of `LifecycleFlow`, and refuses the run with an `SESpecModuleOff` when `modules.specs` is `false`. The folder is then normalised by
   `_normalised_folder`: a path that is absolute, empty or holds a `.` or `..` segment is refused with an
   `SESpecFolderInvalid`.
2. **Render the folder.** [`SpecFolder.render`](folder/folder.py) renders every entry of the template set. The entries
   come from [`SpecPageTemplate`](page/template/template.py), which reads the `spec-templates` section of `app.yaml`: one
   id, a version, a kind (`readme` or `page`), the template file and the target path. Each entry is rendered by
   `TemplateRenderer` with the values of `harness.yaml`, from the files of [`conf/templates/spec/`](../../conf/templates/spec/).
3. **Merge the overrides.** `OverrideFolder.merge_all` reads the files of `.hscaffold/overrides/` and puts each one on
   the render of the same target path. An override with no shipped target is an orphan, and is reported but never
   written. A page override goes through [`SpecPageTemplate.check_sections`](page/template/template.py), which
   refuses it with `SESpecTemplateNoSection` when it has no level-two section, or with
   `SESpecTemplateSectionRemoved` when it lacks one of the entries of its `required-sections` in the `spec-templates` section of `app.yaml`. Only
   the use-case and flow templates list such entries (`## Flowchart` and `## Sequence diagram`).
4. **Refuse foreign files.** [`SpecFolder.check`](folder/folder.py) refuses the run with an `SESpecFolderForeignFile` when
   the folder holds a file that is neither in the manifest nor in the render, and whose suffix is not a specification
   suffix (`.md`), or when the folder path is itself a file.
5. **Preview.** [`UpgradeDiff.compare`](../lifecycle/upgrade/diff/diff.py) compares the render with the disk and the
   manifest, restricted to the paths of this render. A file whose bytes are already on disk is unchanged. A file absent
   from disk and from the manifest is added, and one on disk but not in the manifest is drifted (`not a managed file,
   skipped`). A file in the manifest but missing from disk is changed again, and one whose hash differs from its manifest
   entry is drifted (`edited by hand, skipped`). `SpecFolder._mark_overrides` then gives the reason `override` to every
   added or changed file that an override replaced, and
   [`UpgradePreview`](../lifecycle/upgrade/preview/preview.py) displays the result. A folder with nothing pending and
   nothing drifted ends here with `SUCCESS`.
6. **Confirm.** With `--yes` nothing is asked, and no hand-edited file is replaced: it stays drifted. Without it, each
   drifted file whose reason is `edited by hand, skipped` is asked about on its own (`_replaced`, the default is no),
   then the write is asked (`_confirmed`). A declined write prints `Nothing written.` and ends with `SUCCESS`.
7. **Back up.** When the person agreed to replace some hand-edited files,
   [`BackupFolder`](../lifecycle/backup/backup.py) saves those files under `.hscaffold/backups/<UTC stamp>/` before
   anything is written. With no replacement there is no backup.
8. **Write.** [`Generation.generate`](../../engine/managed/generation/generation.py) receives the added, changed and
   unchanged files, plus the replaced ones. It lets `SafetyScan.review` leave files out, writes each file in path order
   (a file whose bytes are already on disk is left as it is), and saves the manifest, merged with the entries it did
   not touch, so the next run compares with what was written. A failed write removes the files and folders it created
   and raises `SEGenerationFileUnwritable`. The run prints each written path, then `Next: hscaffold spec new, to create
   a page.`, and ends with `FAILURE` when a drifted file was left unwritten.

### The page creation flow

`spec new` runs the flow of [`SpecPageCreation`](page/creation.py). It is the flow of
[UC-F4-02](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md),
in this order: refuse, lock, allocate, build every text, write each page all or none, release, print.

```mermaid
flowchart TD
    cmd[spec new command] --> req[SpecPageCreation.new]
    req --> refuse{Request, module, folder, owner and interface fit?}
    refuse -- no --> stop[Refused: nothing written, no ID taken]
    refuse -- yes --> lock[IdAllocationLock.acquire]
    lock --> alloc[SpecIdAllocator.next_id]
    alloc --> build[Build every text of the page in memory]
    build --> write{TextFile.replace_all, one page at a time}
    write -- failure --> roll[This page rolled back, earlier pages of a batch kept]
    write -- success --> more{Another request?}
    more -- yes --> alloc
    more -- no --> rel[IdAllocationLock.release]
    roll --> rel
    rel --> print[Print the ID and the path of each page, on success only]
```

1. **Read the request.** [`SpecPageRequest`](../../model/module/spec/page/request.py) checks the kind, the owner and the title of
   one page. A batch file, read by `SpecPageCreation.read_batch`, gives one request per object. A batch file given with
   a kind or a title is refused, and so is a missing kind or title when no batch file is given.
2. **Refuse before the lock.** The configuration is read, `modules.specs` must be `true`, and the folder is normalised: a
   folder that is absolute, empty or holds a `.` or `..` segment is refused. Each request then finds its kind in
   [`SpecKindCatalog`](page/kind/kind.py), from the `spec-kinds` section of `app.yaml`, and its owner folder. An owner
   that does not fit the kind, or an owner folder that does not exist, refuses the whole run, so no page of a batch is
   written. A screen kind (`s`) is read by [`SpecScreenTemplate.kind_for`](screen/screen.py) before the lock: with no
   declared interface it is refused with `SESpecInterfaceMissing`, and a variant given for another kind is refused with
   `SESpecPageRequestInvalid`. A screen page takes the template `gui-list` for the variant `list`, and `gui-screen` otherwise.
3. **Lock.** [`IdAllocationLock`](../../core/file/lock/id/lock.py) creates `.ids.lock` in the specifications folder, exclusively, and retries
   until its timeout (10 seconds by default). Two runs cannot give the same number, and a lock that stays held raises
   `SELockTimeoutError`.
4. **Allocate.** [`SpecIdAllocator`](page/id/id.py) reads the file names of the folder (for a kind with no owner, such
   as a decision, every file below it), the IDs listed in the record `ids.md` of that folder, and every ID of the kind
   and owner found anywhere in the text of the folder's `README.md`, which is more than its Contents table. It takes the
   highest number plus one, or `1` when there is none. It only reads: the lock is held by the caller.
5. **Build every text.** For each page, `SpecPageCreation.file_name` gives the file name from the ID and the title,
   and a page that already exists is refused. [`SpecPageTemplate`](page/template/template.py) builds the page from the template of
   its kind: the project's override under `docs/specs/_templates/`, merged by the override rules and checked for its
   sections, or else the shipped template. The breadcrumb, the footer and the heading come from
   [`SpecPageNavigation`](page/navigation/navigation.py), which also links the previous page of the same kind and owner by its
   footer and adds the row of the page to the README's Contents table. The allocator adds the new ID to the text of
   `ids.md`. Nothing is written yet.
6. **Write all or none.** [`TextFile.replace_all`](../../core/file/text/text.py) writes each text to a temporary file beside its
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
  ASCII letters, digits and dashes ([`SpecPageCreation.file_name`](page/creation.py)).
- **The template** is the shipped page template of the kind, rendered from [`conf/templates/spec/pages/`](../../conf/templates/spec/pages/) through
  the `spec-templates` section of `app.yaml`. A project overrides it with a file at `docs/specs/_templates/<template>.md`
  in the override folder, and an override that loses a required section is refused, as in the rule above
  ([BR-F4-06](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)).
- **The breadcrumb** links each README from the specifications root down to the owner folder, then the page itself.
- **The footer** links the previous page of the same kind and owner, and the up link. The previous page gets the link to
  the new one in its own footer.
- **The Contents** of the owner folder's README gets one row for the page, `| icon | ID | title linked to the page | ⬜ |`, after the
  last row of its table. A README with no `## Contents` heading, or a row of the table that does not have four cells,
  refuses the run. A README whose Contents has no table gets one, with its header, written under the section.
- **The file name** is cut at the last dash that fits when the slug would take the name past `NAME_CHARS_MAX` (100)
  characters, with a `WARNING`. A title with no ASCII letter or digit is refused.

### The icons of the documents

Every icon of a specification page, of an index, of a template the engine writes and of the home page's legend comes from
one list, the `document-icons` section of `app.yaml`, so that a change of an icon is made in one place
([REQ-T07-09](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md),
[D53](../../../../docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md)).
[`DocumentIcons`](../document/icon/icon.py) reads the list once, and fills the placeholders of a text before it is written:

- `{{icon:<name>}}` becomes the icon of the entry `<name>`, such as `{{icon:contents}}` before the `## Contents` heading
  of a README;
- `{{badge:<name>}}` and `{{badge:<name>:<word>}}` become the icon, a space and the words of the entry, such as
  `{{badge:done:specified}}` for the status of a finished page;
- `{{legend:icon}}` becomes the legend of the whole list, one table per group (States, Kinds of item, Sections and
  Navigation), in the icon legend of the home page.

The writers of the engine take their icons from the same list, and no icon is written in Python:

- **The page templates** of each kind, their title line and the headings of their sections. A template with no
  placeholder keeps its text as written.
- **The Contents of a README.** A new row takes the `not-started` entry as its status, and its kind's icon.
- **The navigation.** The previous link takes the `previous` entry, the next link the `next` entry and the up link the
  `up` entry. The up link's text stays `[Up](README.md)`, whichever way its icon is placed
  ([`SpecPageNavigation`](page/navigation/navigation.py)).
- **The status of a new page**, and the status badge of a page drawn from the code, which is the `running` entry with the
  words `drawn from the code` ([`SpecPageTemplate`](page/template/template.py)).
- **The clarification report.** The header of each question takes the `question` entry, and a plain terminal keeps its
  text label ([`SpecClarification`](clarification/clarification.py)).

**Headings are read by their words.** Every check compares a heading by its words, through
[`DocumentHeading`](../document/heading/heading.py), which ignores the icon on either side. So `spec check` reads
`## 🔀 Flowchart` and `## Flowchart` as the same section, and a page written before the icons, with no icon at all, passes
the sections, navigation and flowchart checks as before. A message quotes a heading as the page writes it, and a heading
that is missing by its words. The `## Contents` heading of a README is found the same way.

The templates of the AI coding tools are not filled, so they stay plain Markdown with no icon, as the
[conf folder](../../conf/README.md) says.

### The GUI screen templates

[`SpecScreenTemplate`](screen/screen.py) holds the two GUI templates, which are read from the `spec-screen-templates`
section of `app.yaml`: `gui-screen`, a screen with its `## States` section, and `gui-list`, a list view with the same
section. They are rendered from [`conf/templates/spec/pages/gui-screen.md`](../../conf/templates/spec/pages/gui-screen.md)
and [`gui-list.md`](../../conf/templates/spec/pages/gui-list.md) to `_templates/gui-screen.md` and `_templates/gui-list.md`,
and only when `gui.interfaces` declares an interface. Its `declared_entries` gives them only then, so a project with no
interface gets neither file.

When `spec init` shows its preview, [`SpecScreenTemplate.report`](screen/screen.py) prints one information line. With no
interface it says `Graphical interfaces: off, none is declared in harness.yaml.`. With interfaces it lists each as its
name and its kind, then tells the person to make a screen page with `hscaffold spec new s`, and to add `--variant list`
for a list view.

The check of the sections chooses the best template for a screen page. [`SpecSectionCheck`](check/structure/page/section.py)
judges the page against `gui-screen` first, then against `gui-list` and the shipped terminal screen template, and keeps
the findings of the candidate that gives the fewest, the first on a tie. [`SpecCheck._alternatives`](check/check.py) builds
these candidates only when an interface is declared.

```mermaid
flowchart TD
    cfg[harness.yaml gui.interfaces] --> declared{An interface is declared?}
    declared -- no --> none[No GUI template rendered, spec new s refused]
    declared -- yes --> render[spec init renders gui-screen and gui-list]
    render --> judge[spec check judges a screen page]
    judge --> fit[gui-screen, then gui-list and the terminal screen template]
    fit --> best[The candidate with the fewest findings wins, the first on a tie]
```

### The IDs

[`SpecIdAllocator`](page/id/id.py) reads the numbers of an ID of one kind and owner, with the pattern of its prefix and
owner, such as `BR-F4-<number>`. [`IdAllocationLock`](../../core/file/lock/id/lock.py) guards the allocation with `.ids.lock`.
The allocator also reads and renders `ids.md` in the owner folder, a list of every ID the command gave there, which
must not be edited by hand. The record is what keeps an ID from being reused after its page is removed.

The page templates and the section READMEs are plain Markdown. The shipped set is:

| Part | Files | Holds |
| --- | --- | --- |
| The root README | `conf/templates/spec/readmes/root.md` | The entry page of the specifications, for the whole project |
| Six section READMEs | `conf/templates/spec/readmes/vision.md`, `users.md`, `functional.md`, `technical.md`, `decisions.md`, `questions.md` | The index of each section, one table of its items |
| The templates' README | `conf/templates/spec/readmes/templates.md` | The page of `_templates/`, what each template is for |
| Two GUI templates, only when `gui.interfaces` declares an interface | `conf/templates/spec/pages/gui-screen.md`, `gui-list.md` | The screen, with `## States`, and the list view, with `## States`, rendered to `_templates/` |
| Ten page templates | `conf/templates/spec/pages/use-case.md`, `entity.md`, `business-rule.md`, `flow.md`, `screen.md`, `persona.md`, `requirement.md`, `interface.md`, `decision.md`, `question.md` | One page per item, with its sections and, for a use case and a flow, its flowchart |

The copies that the person writes from are the page templates under `docs/specs/_templates/`, rendered from these files
with the target of the `spec-templates` section of `app.yaml`.

### The flowchart rule

A use case and a flow each show a Mermaid flowchart. `SpecPageTemplate.check_sections` reads the text of an overriding page
template: it lists the level-two headings (`## `) outside code fences, and refuses an override that removes a section
its kind needs. The check reads only the override's text, so it never judges the pages that already exist.

### The check flow

`spec check` runs the flow of [`SpecCheck`](check/check.py), which writes no file. It is the part of
[UC-F4-03](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md) that reads
the structure of the pages. Its semantic checks, step 8 of that use case, run after the structural ones through the
[clarification flow](#the-clarification-flow), which asks and never changes the exit code. The contradiction check runs by
default: a `SpecCheck` built with no `checks` runs `ContradictionCheck`, and the exit code is still the structural one,
decided before any question is asked. The wording and measure checks, in [`wording/`](wording/README.md), are such semantic
checks, not yet wired into this flow.

```mermaid
flowchart TD
    cmd[spec check command] --> check[SpecCheck.check]
    check --> cfg{modules.specs is true?}
    cfg -- no --> off[SESpecModuleOff]
    cfg -- yes --> read[SpecCheck.read: SpecTree of every page]
    read -- folder missing or invalid --> missing[SESpecFolderMissing or SESpecFolderInvalid]
    read -- page not UTF-8 --> unreadable[SESpecPageUnreadable]
    read --> tpl[Sections of the template of each kind]
    tpl --> six[Six structural checks]
    six --> sort[Sort by page, line, check and message]
    check -.-> wording[wording: WordingCheck and MeasureCheck, not wired yet]
    sort --> report[SpecCheck.write_report]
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
   shipped, through [`SpecPageTemplate`](page/template/template.py), the project's override of that template included.
4. **Run the six checks.** `SpecCheck.findings` runs each check on the tree, and each one is a subclass of
   [`StructuralCheck`](check/structure/structure.py) that builds its findings with `_finding`:

   | Check (`SpecCheckName`) | Class | Refuses |
   | --- | --- | --- |
   | `sections` | [`SpecSectionCheck`](check/structure/page/section.py) | A `##` section that the template lacks, that is out of order, that appears twice or that is blank, and a template section that the page is missing. A section holding only blank lines, comments or headings is blank, but a code fence counts as content, so a section holding only a code block is not blank. A page whose ID has no known kind, or whose kind has no shipped template, is reported as having no template. A page with no ID is not checked here |
   | `ids` | [`SpecIdCheck`](check/structure/reference/id.py) | A file name with no ID, except that of the releases page (`release.definitions-file`, `00-vision/roadmap/releases.md` by default) and of a page directly in the phases folder, `00-vision/roadmap/phases/` (a page of one of its sub-folders is still refused); an ID of the wrong form for its kind, a title that does not hold its ID, a second item in one page (a later level-one heading that holds an ID), an ID outside the folder of its kind and owner, an ID that two pages give, and an ID cited in a text that resolves to no page |
   | `links` | [`SpecLinkCheck`](check/structure/reference/link.py) | A relative link to a file that does not exist, and an anchor that the page itself, or a target `.md` file, does not have. It reads every page and README. A target that is empty, starts with `/` or has a scheme is left alone |
   | `navigation` | [`SpecNavigationCheck`](check/structure/page/navigation.py) | A page with no breadcrumb, no title, no status line or no footer. A page that the `## Contents` of its folder's README does not link to is reported on that README, at the Contents line, or on the page itself, at line 1, when the folder has no README |
   | `flowcharts` | [`SpecFlowchartCheck`](check/structure/page/flowchart.py) | A use case or a flow with no Mermaid block of at least two lines that starts `flowchart TD` or `flowchart LR` under `## Flowchart`, or none that starts `sequenceDiagram` under `## Sequence diagram`. The finding is on the section's heading, or on the title when the section is missing |
   | `releases` | [`SpecReleaseCheck`](check/structure/release/release.py) | Each refused row of the releases page, checked by [`ReleaseDefinitionCheck`](../board/release/definition/check/check.py) against the IDs of the roadmap, the names declared in `release.artefacts` and the local version tags, and a page with no releases table, at line 1. Every message ends `The page defines no release until it is fixed.` With no releases page there is no finding, and neither Git nor the roadmap is read. A missing or malformed roadmap leaves no ID known, and a Git failure no tag, each with a warning in the log. A page that is not UTF-8 raises `SESpecPageUnreadable`. The Git host is never called |

   What is **left alone**: in the links and the cited IDs, the code of a page, its fenced blocks and its inline code are
   skipped; a link with a scheme, such as a remote site, which is never fetched; the `_templates/` folder, which
   `SpecTree.paths` skips with every folder whose name starts with a dot; the `ids.md` record of
   [`SpecIdAllocator`](page/id/id.py), which is not a page; and the breadcrumb and the footer of a README, which is no page
   and so needs neither a breadcrumb nor a footer.
5. **Sort and report.** `SpecCheck.findings` sorts the findings by page, line, check in the order of the report, and
   message. `SpecCheck.write_report` then prints them: in plain mode one line per finding,
   `FAIL  <page>  line <line>  <check>  <message>`, which splits into two lines on a terminal narrower than 80 columns,
   and nothing when there is none; on a rich terminal the findings grouped by page, the count of each check and the
   result.
6. **Exit.** `SpecCheck.check` returns `ExitCode.SUCCESS` with no finding and `ExitCode.FAILURE` with one or more. The code
   is decided from the structural findings before any question is raised, so no question, refused edit or unwritten record
   changes it.

### The clarification flow

A semantic check reads the pages for what is unclear, such as a vague word, a term outside the glossary or two statements
that contradict each other, and it only proposes questions. [`SpecClarification`](clarification/clarification.py) runs the
checks, turns each finding into a numbered question and, in a terminal, asks the person one question at a time. Nothing is
written without a `y` to the edit shown first ([BR-F4-08](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md),
[BR-F3-08](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
The screen is [S-F4-02](../../../../docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md) and
the question's data is [E-F4-06](../../../../docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md).

```mermaid
flowchart TD
    raise[SpecClarification.raise_all: run each SemanticCheck] --> gather{A check fails?}
    gather -- yes --> skip[Pass it over with a notice] --> sort
    gather -- no --> notes[Keep its notices, each text once] --> sort[Sort the findings and number them Q-001 on]
    sort --> closed{Closed in a record?}
    closed -- yes --> gone[Not raised again]
    closed -- no --> mode{Text format and a terminal?}
    mode -- no --> warn[Warning line of the report, nothing asked]
    mode -- yes --> list[SpecClarification.settle: list the questions]
    list --> ask[Ask one question: a number, s or k]
    ask -- s --> later[Skipped, raised again at the next run]
    ask -- k --> keep[Kept as it is, not asked again for this text]
    ask -- number --> shown[Show the proposed edit]
    shown --> confirm{Write this edit? y}
    confirm -- no --> declined[Answered, nothing written]
    confirm -- yes --> write[SpecPageEdit.apply: replace the line]
    write -- page no longer as shown --> refused[Notice, the question stays open]
    write -- written --> applied[Answered and applied]
    later --> record[ClarificationRecord.write]
    keep --> record
    declined --> record
    applied --> record
    refused --> record
    warn --> done[Report printed, exit code as before]
    record --> done
```

- **The exit code is the structural one.** A question, a refused edit, a record that cannot be written and a check that
  fails never change it ([BR-F4-08](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).
- **No edit without a `y`.** The edit is shown with its removed and added lines, and only a `y` writes it. `n`, Enter and
  Ctrl-C decline it. `SpecPageEdit.apply` writes only when the page still holds the line that was shown, else it refuses
  with `SEClarificationEditRefused` and the question stays open.
- **Nothing is asked or written without a terminal.** With no terminal, or with `--format json`, each question is a warning
  line of the report, mode `warning`, and no prompt is shown.
- **The text typed and the text of a page are never logged.** Only the names of the checks, the counts and the types of
  the errors reach the logs.

**The record** is one JSON file per run, `.hscaffold/clarifications/<run>.json`, where `<run>` is the UTC time of the run
(`%Y%m%dT%H%M%S%fZ`). It is written by [`ClarificationRecord`](clarification/record/record.py) only when at least one
question of the run has an answer, and it is rewritten after each answer, so an interrupted run keeps what it had
answered. It holds every question of the run with its `id`, `check`, `page`, `line`, `finding`, `options`, `mode`,
`answer`, `answered-at`, `applied` and `text-digest`. A question is **closed** when it is answered `k`, when its edit is
applied, or when its option changes nothing. A closed question is not raised again, because its key holds its check, page, finding and the digest of its
line: **a question comes back when the text of its line changes**, and a skipped or warned question comes back at every
run. An unreadable record is passed over with a warning, and the other records of the folder still count.

**The report** is printed by [`ClarificationReport`](clarification/report/report.py). In the text format, `spec check`
prints the question list and the summary after the structural report; in the JSON format it prints one object, with the
structural `findings` and the `questions` each with its `mode`, and asks nothing.

**Writing a semantic check.** Subclass [`SemanticCheck`](check/semantic/semantic.py) and set its `NAME` to a member of
`ClarificationCheck`, in `model/module/spec/clarification/enums.py`. Implement `questions(tree, config)`, which returns one
`ClarificationFinding` per line, built with `self._clarification(document, line, finding, options)`, and whose options are
at least two, the recommended one first. Each option may carry an edit, and the free option is added when none is free. A
check must not change a page, and it may read only the tree and the configuration it is given. Pass the instances to
`SpecCheck(..., checks=[...])`: `spec check` passes none yet, so an empty list is the current behaviour.
`SpecClarification` passes over a check that raises, so a broken check is reported as a notice and never stops the run.

**The JSON report and `--format`.** `hscaffold spec check --format json` prints one object, with sorted keys and an
indent of two, and nothing else:

```json
{
  "findings": [{"check": "links", "line": 7, "message": "...", "page": "02-functional/f01-x/README.md"}],
  "questions": []
}
```

`--format text` is the default. The format accepts only `text` and `json`, and any other value is a usage error (exit `2`).

### The agent calls

Every AI agent that a specification flow starts is a one-shot call. [`OneShotAgent`](../../engine/orchestrator/run/agent/call/call.py)
is the engine's one path for one agent of one kind, asked once, with a typed answer: its brief goes in, and the answer is
validated against the Pydantic model the caller gives ([REQ-T06-20](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md),
[D59](../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)). [`OneShotAgentFactory`](../../engine/orchestrator/run/agent/call/factory/factory.py)
builds the call, so no class of this module starts a tool itself.

Each agent class keeps only three things: its brief, its typed answer model and the guard that maps the call's errors to
its own family. Its kind is fixed by the call, and the kind decides the tools and the folder the agent works in
([REQ-T06-21](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)):

| Agent class | Kind | Tools | Works in | Errors mapped to |
| --- | --- | --- | --- | --- |
| [`ContradictionAgent`](contradiction/agent/agent.py) | `spec-judge` | none | an empty throwaway folder | `SEContradictionError` |
| [`DuplicateAgent`](duplicate/agent/agent.py) | `spec-judge` | none | an empty throwaway folder | `SEDuplicateError` |
| [`MockupGeneration`](mockup/generation/generation.py) | `mockup-drawer` | read-only | a throwaway worktree of the project | `SESpecMockupError` |
| [`GenerationAgents`](generation/agent/agent.py), writer | `spec-writer` | editing | a worktree of its own | `SESpecGenerationError` |
| [`GenerationAgents`](generation/agent/agent.py), reviewer | `spec-reviewer` | read-only | a throwaway worktree | `SESpecGenerationError` |

The folder follows the tools. A read-only agent runs in a throwaway worktree of the project, which is removed when the call
ends, so it reads the project as it is and changes nothing in it. A no-tools agent runs in an empty throwaway folder. The
writer is the one agent that edits: it works in a worktree of its own, and the engine integrates the files below the
specifications. Any file a read-only or no-tools agent changes is refused: `SEAgentWriteRefused` is raised, and the
refusal is reported in the family of the class that made the call, so the flow reads it as its own failure
([`ScratchSpace`](../../engine/orchestrator/worktree/scratch/scratch.py)).

```mermaid
flowchart TD
    cls["Agent class: brief, answer model, error guard"] --> factory[OneShotAgentFactory]
    factory --> call["OneShotAgent[AnswerT]: one kind, asked once"]
    call --> kind{Kind of the agent}
    kind -- spec-judge --> none["Empty throwaway folder, no tool"]
    kind -- data-modeller --> none
    kind -- interviewer --> none
    kind -- mockup-drawer --> ro["Throwaway worktree, read-only"]
    kind -- spec-reviewer --> ro
    kind -- spec-writer --> ed["Worktree of its own, editing"]
    none --> answer["Typed answer, validated"]
    ro --> answer
    ed --> answer
    call -. changed file .-> refused["SEAgentWriteRefused, in the class's family"]
```

1. **The class builds its call.** The agent class gives the factory its kind, its brief and its answer model. It holds
   nothing else of the call: no tool, no command line, no retry.
2. **The call runs under the kind's policy.** `OneShotAgent` takes a credit share and a slot of the machine throttle,
   runs the tool of the kind's routing, and writes one line to the journal. The brief and the answer are never logged.
3. **The folder is chosen by the kind.** The read-only and no-tools kinds run in a throwaway folder, and the editing kind in
   its own worktree, as the table above says.
4. **The answer is checked.** A run that does not finish, or whose answer does not fit the answer model, is an error of the
   call, and the guard of the class maps it to its family. A changed file in a read-only or no-tools folder raises
   `SEAgentWriteRefused`, which the guard reports in that family too.

### The contradiction search

The contradiction search finds two statements of two pages that are about the same thing and disagree, such as two
pages that give a different limit for the same ID. [`ContradictionSearch`](contradiction/search/search.py) is the module flow that the
Proposed `hscaffold spec contradictions` command will call, and that command is not wired yet: it reads every page of the folder, runs the [`ContradictionCheck`](contradiction/contradiction.py)
through the clarification flow, and prints the questions, as text in a terminal or as one JSON object. It exits with
`SUCCESS` once the pages are read, whatever it finds, and it never changes a page
([UC-F4-09](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md),
[BR-F4-08](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).

```mermaid
flowchart TD
    tree[SpecTree of the pages] --> ids{Pages whose IDs check fails?}
    ids -- yes --> skip[Left out, with a notice]
    ids -- no --> pairs[CitingPairs: pages sharing at least two IDs]
    skip --> pairs
    pairs --> lines[Lines of the two pages citing the same IDs]
    lines --> values{Values about the same thing differ?}
    values -- no --> drop[Dropped]
    values -- yes --> cand[ContradictionCandidate, possible]
    cand --> tool{AI coding tool set up?}
    tool -- no --> keep[Stays possible]
    tool -- yes --> agent[ContradictionAgent: spec-judge, confirm or clear]
    agent -- cleared --> gone[Dropped]
    agent -- confirmed --> keep
    agent -- failed --> stays[Stays possible, with a notice]
    keep --> finding[Finding with four options]
    stays --> finding
    finding --> ask[SpecClarification: asks, or writes JSON]
```

1. **The pages are read.** `ContradictionSearch.read` builds the [`SpecTree`](tree/tree.py) of the folder. A folder that
   does not exist raises `SESpecFolderMissing`, and a page that is not UTF-8 text raises `SESpecPageUnreadable`. A
   progress line is shown on a rich terminal in the text format only.
2. **The pages with a broken ID are left out.** `ContradictionCheck.candidates` runs
   [`SpecIdCheck`](check/structure/reference/id.py) and drops every page it reports. The notice counts the pages and names
   them, so the person knows what was not searched.
3. **The pages are paired through the IDs.** [`CitingPairs`](contradiction/pair/pair.py) reads the IDs each line cites, skipping
   code spans and fences, and builds an index from each ID to the pages that cite it. Two pages are paired when they share
   at least `SHARED_IDS_MIN` IDs, which is two. The corpus is never compared pair by pair.
4. **The lines are compared.** For each pair of pages, `CitingPairs._candidate` takes each line of the first page and each
   line of the second. It keeps two lines that share at least two IDs, and whose values differ.
5. **The values are read.** [`StatementValues`](contradiction/value/value.py) reads the numbers with their unit, the
   limits such as `at most` or `at least`, the modals such as `must not` or `may`, and the enum values in code spans. Its
   spellings come from the `spec-contradiction` section of `app.yaml`, read into `ContradictionVocabulary`. A number with
   no known unit gives nothing. `StatementValues.differences` pairs the values that are about the same thing, the same kind
   and key, whose sets disagree. The text of a line is never logged.
6. **The candidate is possible.** [`ContradictionCandidate`](../../model/module/spec/contradiction/candidate/candidate.py) holds
   its two statements, each with its page, its line, its text, its IDs and its values, the IDs they share and the status
   `POSSIBLE`.
7. **The agent confirms or clears each candidate.** `ContradictionCheck.confirm` uses the adapter given, or the first AI
   tool of `harness.yaml`. When there is none, every candidate stays possible. Otherwise
   [`ContradictionAgent`](contradiction/agent/agent.py) reviews each candidate in order through the one-shot call
   ([`OneShotAgent`](../../engine/orchestrator/run/agent/call/call.py)) of kind `spec-judge`: the light tier and the
   300-second timeout of the `spec-judge` entry of `agent-kinds` in `conf/app.yaml`, no tool, and an empty throwaway
   folder. Its brief and its typed answer are the only parts the class keeps. It answers whether the two statements
   contradict, and never which one holds. A cleared candidate is dropped, and any other one is kept. An agent that
   fails, or answers outside its brief, keeps its candidate as possible, and the notice counts those candidates. A
   changed file in the folder is refused (`SEAgentWriteRefused`) and reported in the family `SEContradictionError`.
8. **The finding has four options.** `ContradictionCheck.finding` writes one line, marked `Confirmed` or `Possible`, that
   quotes both statements with their pages and lines. Its options are, in this order:

   | Option | Label | Edit |
   | --- | --- | --- |
   | 1 | The first page holds | Changes the second line to the values of the first, when the span is unique in its line |
   | 2 | The second page holds | Changes the first line to the values of the second, when the span is unique in its line |
   | 3 | Both hold, for different cases | None: the person keeps both |
   | 4 | Neither: I will write a new value | Free text: the person writes the new value |

9. **The questions are asked.** `SpecClarification.raise_all` runs the check, numbers the questions and, in the text
   format on a terminal, asks each one in turn, with the edit shown first. In the JSON format the questions are written as
   one object and nothing is asked.

**The notices.** The check gives two notices, a `SemanticCheck` notice in the sense of the clarification flow:
`SKIPPED_NOTICE`, for the pages left out at step 2, and `UNCONFIRMED_NOTICE`, for the candidates the agent could not judge,
or none could be checked because the adapter lookup failed. `SpecClarification` shows them beside the findings, and they
never change the exit code.

### The usage check

The usage check finds the persona and entity pages that nothing uses. [`UsageCheck`](usage/usage.py) is a
[`SemanticCheck`](check/semantic/semantic.py), so it asks and never changes a page
([BR-F4-08](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).
It runs by default in `spec check`, and it is the check of
[UC-F4-12](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md)
and [BR-F4-13](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-13-every-persona-and-every-entity-is-used.md).

The check reads the citations of the pages through [`CitationGraph`](usage/graph/graph.py), which lists the IDs each page
cites and the pages that cite each ID. Its `citations(document)` gives a list of
[`CitedLine`](../../model/module/spec/usage/line/line.py), one per citing line, sorted by line. It judges only the pages of the persona (`u`) and entity (`e`) kinds, and a page
that the [`OutOfScope`](usage/scope/scope.py) rules mark as out of scope is left out. A page is used when a use case
(`uc`) or a business rule (`br`) cites its ID. [`PageName`](usage/name/name.py) gives the name of each page for its
finding. When no use case page exists, the check judges nothing. A page whose IDs check fails is left out, and one
notice names those pages.

```mermaid
flowchart TD
    graph[CitationGraph of the pages] --> uc{A use case page exists?}
    uc -- no --> none[No page judged]
    uc -- yes --> scope[OutOfScope: out-of-scope IDs left out]
    scope --> ids{The page's IDs check fails?}
    ids -- yes --> skip[Left out, with a notice]
    ids -- no --> cited{Cited by a use case or a business rule?}
    cited -- yes --> used[Used: passes]
    cited -- no --> finding["Finding with three options: cite it, remove its page, keep it"]
```

### The duplicate check

The duplicate check finds two persona pages, or two entity pages, that may describe one thing
([BR-F4-14](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md)).
[`DuplicateCheck`](duplicate/duplicate.py) is a [`SemanticCheck`](check/semantic/semantic.py) too, and it runs by default
in `spec check`. It writes no file, and the agent it may call never picks an option (D58).

[`CandidatePairs`](duplicate/candidate/candidate.py) finds the candidate pairs, the persona pages first and then the entity
pages. Its `aliases()` gives a list of [`TermAliases`](../../model/module/spec/duplicate/term/term.py), one per glossary
term, sorted by term. A pair is a candidate when the two names are equal once case, plural and punctuation are set aside, when one name
is a glossary alias of the other, when two entities share at least 80 % of their fields (`FIELD_SHARE_MIN`, read by
[`EntityFields`](duplicate/field/field.py)), or when two personas are cited by the same use cases. A persona and an entity
are never paired. Each candidate is a possible pair. When an AI coding tool is set up, [`DuplicateAgent`](duplicate/agent/agent.py)
reviews each pair in order through the one-shot call of kind `spec-judge`, with no tool and an empty throwaway folder: a
pair the agent clears is dropped, and a pair it confirms or fails to judge is kept, the agent failure being a warning. A
changed file is refused and reported in `SEDuplicateError`. Without a tool, every candidate stays possible.

Each kept pair becomes one finding with three options, the recommended one first. [`DuplicateEdits`](duplicate/edit/edit.py)
writes the edits of two of them: the merge moves the links of the second page to the first, and the alias records the second
name in the glossary. The third option keeps both pages and asks the person to say how they differ.

```mermaid
flowchart TD
    pages[Pages whose IDs check passes] --> pairs["CandidatePairs: personas, then entities"]
    pairs --> rules{"Same name, glossary alias, 80 % of fields or same use cases?"}
    rules -- no --> dropped[Not a pair]
    rules -- yes --> tool{An AI coding tool set up?}
    tool -- no --> possible[Kept as possible]
    tool -- yes --> agent[DuplicateAgent: spec-judge reviews the pair]
    agent -- cleared --> gone[Dropped]
    agent -- confirmed --> kept[Kept as confirmed]
    agent -- failed --> possible
    possible --> finding["Finding with three options: merge, keep both, record an alias"]
    kept --> finding
```

### Refusals and approved merges

A finding of the usage or the duplicate check refuses the change when no option is picked (D58), unlike the other semantic
checks, whose answers never change the exit code ([BR-F4-08](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).
A question that is skipped, answered freely, or not asked because there is no terminal is written as a failure line,
`FAIL: <n> unanswered findings. Exit code 1.`, and `spec check` exits `1`. An answered question never changes the
structural exit code. In a terminal, the summary of the questions gives the exit code the command returns: `SpecCheck`
passes `refusals` to `SpecClarification.settle`, so a refused question makes it read `Result FAIL. Exit code 1.`.

A merge is one approved edit. The merge option carries its first move as `edit` and the others as `more_edits`, and
[`SpecPageEdit.apply_all`](clarification/edit/edit.py) writes them together, once the person approves: every page must still
hold the lines the person was shown, or nothing is written and the question is refused.

### The glossary checks

The glossary page gives each term of the project once. [`GlossaryPage`](glossary/page/page.py) reads its first table with
a `Term` and a `Definition` column: one row per term, its definition, and in the optional `Also called` column its aliases,
separated by commas. It reads the words of ordinary English from the list of the section whose heading ends with
`Exceptions`. The default page is `00-vision/glossary.md`. A page that is missing, is not UTF-8 text, has no such table or
holds an invalid row raises `SEGlossaryUnreadable` ([BR-F4-10](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md)).

Two semantic checks read the glossary and the pages. They only ask ([BR-F4-08](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md),
[D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)):

- [`GlossaryCheck`](glossary/check/check.py) asks about the words that the glossary does not settle: a term defined twice,
  an alias that is also a term of its own, a second word for a term, and a bold text that is no term. A bold text of at
  most four words, not ending with a colon, a full stop, a comma, an exclamation or a question mark, is a candidate, and
  the nearest term, at least 0.6 alike, is offered first. A page that uses an alias in place of its term gives a hint.
- [`DriftCheck`](glossary/drift/drift.py) asks about the other spellings and the other senses of the terms over the whole
  corpus. A spelling is a run of words whose key, the normal form without its spaces, is the key of a term or an alias, so
  that `Work-flow` and `workflow` agree. A sense is a line that starts with a bold term and a colon and defines the term again.

[`GlossaryVariant`](glossary/variant/variant.py) gives the spellings. Its normal form lower-cases the words, reads `-` and
`_` as spaces and drops the plural ending of each word. Its exact pattern finds a term with its optional plural, and its
stem pattern also finds the other endings of a word longer than five letters: `workflow` finds `workflows`, while `scope`
does not find `scoped`.

```mermaid
flowchart TD
    read[GlossaryPage: the table of terms and the Exceptions] --> exists{Is the glossary page a file?}
    exists -- no --> missing[GlossaryCheck: one question, create the page or go on without one]
    exists -- yes --> rows{Readable, with a table of terms?}
    rows -- no --> unread[One notice and one warning, no question from either check]
    rows -- yes --> glossary[GlossaryCheck: terms defined twice, aliases that are terms]
    glossary --> pages[Each other page of the tree]
    pages --> second[Second words, by stem pattern]
    pages --> bold[Bold texts that are no term, nearest term at least 0.6 alike]
    pages --> hints[Aliases used in place of their term]
    pages --> drift[DriftCheck: other spellings by key, other senses in definition lines]
    second --> asks[Questions, the recommended option first]
    bold --> asks
    drift --> asks
    glossary --> asks
    missing --> asks
    hints --> notice[Notices, each text shown once]
    unread --> notice
```

- **The checks only ask.** Each finding is a question with at least two options, and no page changes unless the person
  approves an edit ([BR-F4-08](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).
- **An unreadable glossary gives one warning.** Both checks then skip their work and give the same notice, which
  `SpecClarification` shows once, and the exit code does not change.
- **A hint is a notice.** The text `Hint: <page> line <n> says <alias>, the glossary's main word is <term>.` is printed
  beside the questions and is never a question of its own.
- **The glossary page is not checked against itself.** Its own rows are read for the terms, and its `Exceptions` words are
  never asked about.
- **Not wired yet.** `spec check` still passes no semantic check. The two checks run only when they are passed through
  `SpecCheck(checks=[...])`, and the `specs.glossary` and `specs.checks` keys of `app.yaml` are not read yet, so the page
  is always the default one.

### The impact flow

`spec impact` runs the flow of [`SpecImpact`](impact/impact.py). It answers one question, what cites these IDs, for a
person about to change a page or an ID. It is the reading part of
[UC-F4-10](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md): it
writes no file, starts no process and asks nothing.

```mermaid
flowchart TD
    cmd[spec impact command] --> impact[SpecImpact.impact]
    impact --> read[read: SpecTree of every page]
    read --> alloc[allocated: the pages and the ids.md records]
    alloc --> resolve{every ID allocated?}
    resolve -- no --> unknown[SESpecIdUnknown, exit 2]
    resolve -- yes --> pages[PageCitations.of_tree]
    pages --> project[ProjectCitations.of_project]
    project --> plan[PlanCitations.of_plan, for each PLAN.md]
    project --> files[ticket, test and other files]
    plan --> sort[sort by kind, path, line and task]
    files --> sort
    sort --> print[write_report: text or JSON]
```

The steps, in the order they run:

1. **Read the pages.** `read` reads every page of the specifications folder once, through [`SpecTree`](tree/tree.py).
2. **Allocate the IDs.** `allocated` gives the IDs that the pages hold and those of every `ids.md` record below the
   folder, so a withdrawn ID stays allocated.
3. **Resolve the IDs.** `resolve` strips and upper-cases each ID asked, keeps each once in the order given, and refuses
   an ID that is not allocated, before the project is walked.
4. **Cite the pages.** [`PageCitations`](impact/page/page.py) searches each page for the asked IDs, through
   [`IdSearch`](impact/search/search.py), and gives one citation per line that holds one. **None of these is a citation:**
   the ID a page holds, its breadcrumb line, its footer (the last line after a `---` rule), the Contents table of a README,
   the code fences, the inline code and the HTML comments. Every allocated ID is written in its own page, in the Contents
   of its folder and in its breadcrumb, so counting them would make "nothing cites" impossible to print.
5. **Cite the plan tasks.** [`PlanCitations`](impact/plan/plan.py) reads the json block of each `PLAN.md` and gives one
   citation per task that cites an ID, with the ID of the task in `task`. A plan whose tasks cannot be read gives a
   warning, and its lines are read as those of an ordinary ticket file.
6. **Cite the other files.** [`ProjectCitations`](impact/project/project.py) walks the project root once and lists each
   text line that holds an asked ID. Its kind comes from its path: below the tickets folder (`docs/tickets/`) it is a
   **ticket**; below a folder named `tests`, `test`, `__tests__` or `e2e`, or named `test_*`, `*_test.*` or `*.spec.*`, it
   is a **test**; any other file is a **file**. The specification pages are not read here, step 4 reads them.
7. **Sort.** The citations are sorted by kind (page, ticket, task, test, file), then by path, line and task.
8. **Print.** `write_report` prints the warnings, then one line per citation. With `--format json`, only the array of
   citations goes to stdout, and the warnings stay in the log.

**What is never read:** the folders `.git`, `.hg`, `.svn`, `.venv`, `venv`, `node_modules`, `__pycache__`,
`.mypy_cache`, `.pytest_cache`, `.ruff_cache`, `.tox`, `.nox`, `dist` and `build`; the backups of `.hscaffold/backups`; a
checkout nested below the root, which is a folder holding `.git`; the symbolic links; and the binary files, which hold a
null byte in their first 8 KB. A text file that is not UTF-8 is skipped without a word, except a ticket's page, which
gets a warning.

**What a warning means:** a warning names a file or a folder that could not be read, so its citations are missing from
the list and the list is incomplete. The exit code stays `0`. The warnings are sorted, printed before the list and
logged at `WARNING`.

### The change flows

The change flows are opt-in. Their switch is `specs.change-format: delta` in `harness.yaml`, and with the switch off
[`SpecChangeFlow`](change/flow.py) refuses with `SESpecChangeFormatOff` before it reads anything more
([UC-F4-11](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md)).
Each flow is a class of its own on that base. The command layer of `command/spec/` wires them as the four sub-commands
of `hscaffold spec change`, `new`, `check`, `merge` and `archive`, described in [the command layer](../../command/README.md).

A proposal is a Markdown file of the open changes, `docs/harness/changes/<ticket>.md`, that lists three tables and one
base table. Its archive is `docs/harness/changes/archive/<ticket>.md`
([E-F4-05](../../../../docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md)). Its text, written by [`SpecChangeProposalFile`](change/proposal/file.py), has a title, the ticket and the state, then the
tables of the added, modified and removed items, then the base table. Each added or modified item has a heading with its
ID and one fence of language `markdown` holding the whole page. This example modifies one page:

```markdown
# Change proposal T2.13

- ticket: T2.13
- state: open

## Added

| ID | Text |
| --- | --- |

## Modified

| ID | Text |
| --- | --- |
| UC-F4-03 | Check the specifications |

## Removed

| ID | Text |
| --- | --- |

## Base

<details>
<summary>The digest of each page when this proposal was written</summary>

| ID | Digest |
| --- | --- |
| UC-F4-03 | sha256:<64 hex digits of the body> |

</details>

### UC-F4-03

```markdown
# 📋 UC-F4-03 Check the specifications

The whole page, from its heading to its last section.
```
```

The three tables say what changes. Each added or modified item has its block below the tables, a heading with its ID
and one fence holding the whole page. The base table holds the digest of each living page when the proposal was
written, so that a later change to that page is noticed. The state is `open`, then `merged`, then `archived`.

The four flows are:

1. **`new`**, [`SpecChangeCreation`](change/creation/creation.py), writes the proposal of a roadmap ticket, with a base
   row for every living page that has an ID. It refuses when a proposal or its archive exists already.
2. **`check`**, [`SpecChangeCheck`](change/check/check.py), judges the proposal as if it were merged. It prints each
   problem as a `FAIL` line, runs the structural checks on the merged view and prints the contradictions as `WARN`
   lines. It writes no file.
3. **`merge`**, [`SpecChangeMerge`](change/merge/merge.py), runs the judge, then the stale check, the preview, the
   confirmation, the write, `spec check` and the archive, in that order.
4. **`archive`**, [`SpecChangeArchive`](change/archive/archive.py), moves a merged proposal to the archive folder with
   the state `archived`. A proposal that is not merged is refused, and an archive that holds another text is never
   overwritten.

The merge of a proposal, the flow that writes, goes in these steps. [`SpecChangePlan`](change/plan/plan.py) computes
every text first, as `SpecChangeText` models, and [`SpecChangePreview`](change/merge/preview/preview.py) prints one line per file before anything
is written:

```mermaid
flowchart TD
    judge[1 judge: problems and findings, nothing written] --> problems{Problems or findings?}
    problems -- yes --> stop[FAIL, nothing written]
    problems -- no --> stale{2 living pages changed since their base row?}
    stale -- yes --> refused[FAIL with the digest, nothing written]
    stale -- no --> preview[3 preview: one line per file]
    preview --> dry{Dry run?}
    dry -- yes --> shown[Nothing written]
    dry -- no --> confirm{4 Confirmed by the person?}
    confirm -- no --> declined[Nothing written]
    confirm -- yes --> write[5 write: every file under the ID lock, or none]
    write --> check[6 spec check of the living folder]
    check -- findings --> kept[Proposal stays merged, not archived]
    check -- clean --> archive[7 archive: state archived]
```

Contradictions are judged in step 1 and printed by `check`, but they never stop a merge, and they never change the
exit code. The confirmation is skipped with `--yes`, and on a run without a terminal the merge writes nothing.

**What each kind of item does to the pages.** The effects are computed by [`SpecChangePlan`](change/plan/plan.py) and
written all together:

- **Added:** the page is created in its owner folder, with its breadcrumb, its body from the block, and a footer. The
  page before it in the same kind gets a footer link to the new page. The folder's README lists the new row in its
  Contents, and the ID is appended to the folder's `ids.md` record, so that it is never given again. An added ID is
  refused when its kind, its owner folder or its number is wrong, or when the ID is already given.
- **Modified:** the body of the page is replaced by the block of the proposal, and its footer and its Contents row are
  kept. When the title changes too, the Contents row and the footer labels of the neighbouring pages are renamed.
- **Removed:** the page keeps its file and gets the status line `🚫 withdrawn`, and its row in the Contents is marked
  `🚫`. Its ID stays in `ids.md`, so it is never reused.
- **Footers and Contents:** a footer is built from the links of the page, and a Contents table is the list of the rows
  of a folder's README. Both are changed only by the rows of the items the proposal names.

**When a living page changed.** A modified or removed page whose digest is no longer its base row stops the merge, and
nothing is written. Its ID and its digest are printed. On a terminal the person may ask to see both versions, the
living body and the proposal's text. To go on, take the living change into the proposal, that is into the block of the
modified item, or into the reason of the removed one, then set the base row of that ID to the digest printed, and run
the merge again.

### The classes and their public methods

| Class | Method | What it does |
| --- | --- | --- |
| `SpecPageCreation` | `new(kind, owner, title, batch)` | Is `spec new`: builds the requests, creates the pages and prints `<ID> <path>` for each |
| | `create_all(requests)` | Refuses first, then creates each page in its own transaction under one lock, and returns the ID and path of each |
| | `owner_folder(kind, owner)` | Finds the folder of an owner and kind, creating nothing, or raises `SESpecOwnerInvalid` or `SESpecOwnerFolderMissing` |
| | `read_batch(path)`, `slug(title)`, `file_name(id, title)` | Read a batch file, fold a title to a slug, and build `<id>-<slug>.md` within `NAME_CHARS_MAX` characters |
| `SpecIdAllocator` | `parse(text, kind, owner)` | Reads the ID that starts a text, or gives `None` when it is not of that kind and owner |
| | `recorded(folder)` | Lists the IDs of `ids.md`, empty when the file does not exist |
| | `record_with(folder, id)` | Writes the text of the record with one more ID, `RECORD_HEADER` first for a new file, and writes no file |
| | `next_id(kind, owner, folder)` | Gives the highest number found plus one, or 1 |
| `SpecClarification` | `raise_all(checks, config, asking)` | Runs the semantic checks, sorts their findings, numbers them `Q-001` on and drops the questions a record closed |
| | `can_ask()` | Tells whether the input and the out stream are a terminal |
| | `settle(questions, failure_count, code, refusals)` | Prints the list, asks each question in turn, records the answers and prints the summary, which reads `FAIL` when `refusals` lists a question; nothing when no question is asked |
| `SemanticCheck` | `questions(tree, config)` | The abstract method of a check: returns its findings, each with at least two options |
| | `notices` | The lines a check gives beside its findings, emptied at each `questions` call and shown once by `SpecClarification` |
| `ContradictionSearch` | `read()`, `write_json(questions)`, `search()` | Read every page of the folder, write the questions as one JSON object, and run the search that the Proposed `spec contradictions` command will call (not wired yet), which returns `SUCCESS` once the pages are read |
| `ContradictionCheck` | `candidates(tree)`, `adapter_for(config)`, `confirm(tree, config, candidates)`, `finding(tree, candidate)`, `questions(tree, config)` | Find the candidates of the IDs and the values, pick the adapter, have the agent confirm or clear them, build each finding with its four options, and collect the findings |
| `CitingPairs` | `citations(document)`, `pairs(documents)`, `candidates(documents)` | Read the IDs each line cites, as one `LineCitation` per line that cites one, pair the pages that share at least two of them, and build the candidates of the lines whose values differ |
| `StatementValues` | `of_line(text)`, `differences(first, second)` | Read the values of a line, and pair the values about the same thing that differ |
| `ContradictionAgent` | `review(candidate, number)` | Ask the AI coding tool whether two statements contradict, with no tool, and read its answer |
| `GlossaryPage` | `exists()`, `document()`, `rows()`, `exceptions()` | Tell whether the glossary page is a file, read it as a document, read its term rows with their lines, and read the words of its `Exceptions` section. `rows()` raises `SEGlossaryUnreadable` when it has no table of terms |
| `GlossaryVariant` | `normalised(text)`, `key(text)`, `exact(text)`, `pattern(text)` | Give the normal form of a text, its key without spaces, the pattern of its exact spelling and the stem pattern that also finds its other endings |
| `GlossaryCheck` | `questions(tree, config)` | Asks about the terms defined twice, the aliases that are terms, the second words and the bold texts that are no term, and gives the hints |
| `DriftCheck` | `questions(tree, config)` | Asks about the other spellings of the terms, by key, and the other senses, in a line that defines a term again |
| | `_clarification(document, line, finding, options)` | Builds one finding with the page and the name of the check |
| `ClarificationRecord` | `closed()` | Collects the keys of the questions closed in every record of `.hscaffold/clarifications/`, passing over an unreadable one |
| | `write(questions)` | Replaces the file of this run with the questions of the run |
| `ClarificationReport` | `write_list`, `write_question`, `write_edit`, `write_warnings`, `write_summary`, `write_notice` | Print the questions, the proposed edit, the warnings, the summary and the notices |
| `SpecPageEdit` | `lines(edit)`, `apply(edit)` | List the lines that show an edit, and replace one line of a page when the page still holds the line that was shown |
| `SpecPageTemplate` | `entries()` | Reads and validates the `spec-templates` section of `app.yaml`, and refuses a repeated ID, a repeated target or a file that is missing |
| | `templates()`, `sections(text)` | Build the engine's `Template` list, and list the `## ` lines outside code fences |
| | `check_sections(entry, text, source)` | Refuses an override with no section, or without a section of the entry's `required-sections` |
| | `text(root, folder, kind, config)` | Renders the shipped template of a kind, merges the project's override of `<folder>/_templates/<id>.md`, and checks its sections only when an override applied |
| | `page(template_text, heading, breadcrumb, footer)` | Builds a page: the breadcrumb, the heading, the status `**Status:** ⬜ to specify`, the template body without its title and its own status line, a `---` rule and the footer |
| `SpecScreenTemplate` | `is_declared(config)`, `report(config)` | Tell whether `gui.interfaces` declares an interface, and write the line `spec init` prints about the graphical interfaces |
| | `declared_entries(config)` | Give the two GUI entries when an interface is declared, none otherwise |
| | `kinds(kind)` | Make the two copies of the screen kind, one per GUI template |
| | `kind_for(kind, variant, config)` | Give the screen kind with its template, or raise `SESpecInterfaceMissing` or `SESpecPageRequestInvalid` |
| `DataModelPages` | `sections(entity)` | Gives one `PageSection` per section of an entity's page (fields, relations and lifecycle), with `None.` for a section with nothing to show, and `write(entities, owner)` writes the pages |
| `SpecKindCatalog` | `kinds()` | Reads and validates the `spec-kinds` section of `app.yaml`, and refuses two entries that share a code or a prefix |
| | `find(code)` | Finds a kind by its code, stripped and lower-cased, or raises `SESpecKindUnknown` |
| `SpecPageNavigation` | `breadcrumb`, `link`, `footer` | Build the breadcrumb, the link to a page and the footer line of a new page |
| | `linked(text, path, next_link)` | Adds the next link as the last part of the footer of the previous page |
| | `listed_ids(text, readme)` | Lists the second cell of each row of the Contents table |
| | `listed(...)` | Adds the row of a new page after the last row of the table |
| `SpecImpact` | `impact(spec_ids, output_format)` | Is `spec impact`: reads the pages, resolves the IDs, lists the citations and prints them. `read()`, `allocated(tree)`, `resolve(spec_ids, allocated)`, `citations(tree, spec_ids)` and `write_report(...)` are its steps |
| `IdSearch` | `in_text(text)` | Finds the lines of a text that hold an asked ID, with the IDs of each line; `grouped(found)` gives one entry per line |
| `PageCitations` | `of_tree(tree)` | Lists the citations of the pages, the navigation lines left out |
| `PlanCitations` | `of_plan(relative, text)` | Lists one citation per task of a `PLAN.md` that cites an ID, or `None` when the tasks cannot be read |
| `ProjectCitations` | `of_project()`, `kind_of(relative)` | Walks the project once and lists the citations of the other files; `kind_of` gives the ticket, test or file kind of a path |
| `SpecTree` | `paths()` | Lists the `.md` files below the folder, sorted, but those in `_templates`, in a dot folder and `ids.md` |
| | `add(path)` | Reads and parses a page once, and gives the document already added when the path is known |
| | `pages()`, `readmes()` | Split the documents into pages and folder READMEs |
| | `id_of(document)` | Reads the ID that starts the name, in upper case. The form with an owner is read for any prefix, the one without only for a kind with no owner |
| | `kind_of(document)` | Finds the kind whose prefix starts that ID. The kinds are the catalogue's, then the persona kind of the `spec-tree-kinds` section of `app.yaml` |
| | `holders(id)` | Lists the pages that carry an ID, in the order they were added |
| | `citation_pattern()` | Builds, once, the pattern of an ID cited in a text: upper case only, no letter, digit, `_` or `-` touching it |
| | `document(path)` | Finds the document of a path, or `None` |
| `SpecDocument` | `is_readme`, `title_line` | Properties: whether the file is named `README.md`, and the line of the first level-one heading, `1` when there is none |
| | `title()` | Gives the text of the first level-one heading, or `None` |
| | `headings()`, `sections()` | List the headings outside code fences and comments (line, level, text), and the level-two sections with their raw bodies, each ending before the next heading of level one or two or before the footer rule |
| | `links()`, `anchors()` | List the link targets outside code, footnotes left out, and the anchors a link may name: GitHub's for each heading, repeats numbered, plus HTML `id` and `name` |
| | `matches(pattern)` | Finds a pattern outside code and comments, `^` and `$` matching at each line |
| | `diagrams(heading)` | Reads the Mermaid blocks of a section, blank lines and `%%` comments left out |
| | `breadcrumb()`, `footer()` | Read the first non-blank line when it comes before the title and holds a link, and the last non-blank line when a `---` precedes it and it holds the up arrow |

The page is masked with spaces, line breaks kept, so line numbers stay true: fenced blocks and HTML comments for the headings, anchors and sections, and inline code too for the links and for `matches`. Diagrams are read from the raw lines of their fence.

### Errors

Every error is in [`spec_errors.py`](exception/spec_errors.py), under `SESpecError`.

| Error | Raised when | Exit code |
| --- | --- | --- |
| `SESpecFolderInvalid` | The folder is empty, absolute, or has a `.` or `..` segment | `2` |
| `SESpecFolderMissing` | The folder to check does not exist | `2` |
| `SESpecKindUnknown` | The kind of a page is not in the catalogue | `2` |
| `SESpecOwnerInvalid` | The owner is missing, malformed, of the wrong type, or given for a kind that takes none | `2` |
| `SESpecOwnerFolderMissing` | The folder of the owner, or its kind folder, does not exist | `2` |
| `SESpecPageRequestInvalid` | A request has no kind or title, a batch is given with them, a variant is given for a kind other than the screen, or the model refuses it | `2` |
| `SESpecInterfaceMissing` | A screen page is asked for and `harness.yaml` declares no graphical interface | `2` |
| `SESpecPageUnreadable` | A page to check is not UTF-8 | `2` |
| `SESpecIdUnknown` | An ID given to `spec impact` is not allocated, with the closest IDs | `2` |
| `SESpecModuleOff` | `modules.specs` is false | `1` |
| `SESpecFolderForeignFile` | A file that is not a specification is in the folder | `1` |
| `SESpecPageUnwritable` | The file of a new page already exists | `1` |
| `SESpecIdRecordUnreadable` | `ids.md` cannot be read, or is not UTF-8 | `1` |
| `SESpecKindCatalogUnreadable` | The `spec-kinds` section of `app.yaml` is missing or invalid | `1` |
| `SESpecContentsUnparsable` | The Contents of a README is missing or has a row with the wrong cells | `1` |
| `SESpecNavigationUnparsable` | A README heading, or the heading or footer of the previous page, cannot be parsed | `1` |
| `SESpecTemplateNoSection` | An overriding page template has no `## ` section | `1` |
| `SESpecTemplateSectionRemoved` | An overriding page template lacks a required section | `1` |
| `SESpecTemplateSetUnreadable` | The `spec-templates` section of `app.yaml` is missing or invalid | `1` |

The clarification errors are in [`clarification_errors.py`](clarification/exception/clarification_errors.py), under
`SEClarificationError`. They never reach the command: the flow prints them as notices and the exit code stays as it was.

| Error | Raised when | Exit code |
| --- | --- | --- |
| `SEClarificationEditRefused` | An approved edit cannot be applied, because its page is no longer what the person was shown | Not raised to the command |

### The retro-spec folders

The retro-spec side reads the code and never runs it. [`SpecInventory`](inventory/inventory.py) lists its items, one
owner at a time; [`SpecCoverage`](coverage/coverage.py) keeps one coverage file per owner and judges its rows, with
[`SpecCoverageFile`](coverage/file/file.py) and [`SpecCoverageCell`](coverage/cell/cell.py) doing the reading and the
judging of a cell; [`SpecPageDrawing`](coverage/drawing/drawing.py) draws a page from a facts file;
[`SpecRetroFindings`](coverage/finding/finding.py) gathers the reports of a run; and [`SpecGate`](gate/gate.py) judges the
items a change adds, against the base read by [`SpecGateBase`](gate/base/base.py).

```mermaid
flowchart TD
    inv["SpecInventory.items: routes, jobs, events, states, screens"] --> owner["SpecInventoryOwner.owner_of"]
    owner --> skel["SpecCoverage.skeleton: one file per owner"]
    skel --> file["coverage/owner.md: one row per item"]
    file --> cell["SpecCoverageCell.reason: judge each Covered by cell"]
    cell --> check["SpecCoverage.check: covered, empty, invalid, missing, stale"]
    draw["SpecPageDrawing.new: pages drawn from a facts file"] --> pages["pages marked drawn from the code"]
    journals["run journals, the reports of the agents"] --> find["SpecRetroFindings.findings"]
    find --> runs["runs/date.md: one page of the run"]
    base["SpecGateBase: merge base and changed files"] --> gate["SpecGate.gate"]
    inv --> gate
    gate --> added{"Every added item specified?"}
    added -- no --> fail["FAIL line, exit 1"]
    added -- yes --> pass["Exit 0, no output"]
```

1. **The inventory.** [`SpecInventory.items`](inventory/inventory.py) asks each language pack of the project for the
   folders it scans, walks them and skips the hidden folders, `node_modules`, `dist`, `build`, `__pycache__`, `venv`,
   the test folders (`tests`, `test`, `e2e`) and the test files. The specifications folder and the retro-specs folder
   are never code. A file that is not UTF-8 gives an `unreadable` gap at line 1, and a file no pack scans is left out.
   The items are sorted by file, line, kind and name.
2. **The owner of an item.** [`SpecInventoryOwner`](inventory/owner/owner.py) gives each item the owner its cited IDs
   name most (an ID such as `UC-F4-01` names `F4`, the first cited on a tie), else the owner of the longest folder of
   `specs.owners` above its file, else `unowned`. The citations are the IDs of the comment directly above the item and
   of its own lines.
3. **The printed inventory.** `SpecInventory.inventory` prints one tab-separated line per item: its kind, its name,
   its `file:line`, its owner and its IDs. With `--json` it prints one array of objects instead. An owner that has no
   folder in the specifications is refused.
4. **The skeleton.** [`SpecCoverage.skeleton`](coverage/coverage.py) writes the coverage file of one owner once, under
   `specs.retro.folder` (`docs/harness/retro-specs/` by default), in `coverage/<owner>.md`. Its title is
   `# Coverage of <owner>`, two `Scanned` and `Not scanned` lines list the kinds a pack scans, and a table of four
   columns (Kind, Item, Evidence, Covered by) holds one row per item. The Evidence cell links the item's line, and the
   Covered by cell is empty. A later run adds the rows that are missing and refreshes the two lines, but never changes a
   cell a person filled or a text they added, and writes nothing when nothing changes. A damaged file is left as it is
   and raises `SESpecCoverageUnreadable`.
5. **The Covered by cell.** [`SpecCoverageCell.reason`](coverage/cell/cell.py) accepts three forms, and gives the reason
   in one sentence when none fits:
   - **IDs** separated by commas, each of which a page of the specifications holds;
   - **a technical form**, `🛠 technical: [link](page.md#anchor)`, whose page exists inside the project and has the
     anchor;
   - **a not specified form**, `🚫 not specified: Dnnn`, where `Dnnn` is an existing decision.
6. **The check.** [`SpecCoverage.check`](coverage/coverage.py) judges the coverage files of every owner, or of one, and
   prints one `FAIL` line per finding, with its file, its line, its state and its reason. Each row and each item of the
   code gets one of five states ([`SpecCoverageState`](../../model/module/spec/coverage/enums.py)):
   - `covered`, the row names a valid cell and is not a finding;
   - `empty`, the Covered by cell is blank;
   - `invalid`, the cell names a page or a decision that does not exist, or does not cover the item;
   - `missing`, the item has no row, or the file does not exist yet;
   - `stale`, the row names a kind, a name and a file that no item of the code has any more.

   It exits `0` without a finding and `1` with one or more.
7. **The drawn pages.** [`SpecPageDrawing.new`](coverage/drawing/drawing.py) creates one page of a kind and owner from a
   JSON list of facts. Each fact is an object with a `section` of the template, a `text` on one line and an optional
   `source`, an ID that a page holds. Every fact is validated before the first write. The page gets the status
   `🔄 drawn from the code`, and a fact with no source is marked `(Proposed)`, so that a person sees what no
   specification states. The number of the page comes from the same allocator as `spec new`.
8. **The findings of a run.** [`SpecRetroFindings.findings`](coverage/finding/finding.py) reads each run journal, a JSON
   object whose `reports` list holds one report per agent: its owner (`F<n>`, `T<nn>` or a lower-case word such as
   `unowned`), its role, and the five optional lists `probable-bugs`, `unsourced-facts`, `open-questions`, `remaining`
   and `harness-problems`. A journal that cannot be read, is not JSON or holds no report is skipped with its reason. The
   notes of each owner and each list are merged, a note that repeats one already written is kept once, and each line
   keeps its source and its journal. A list no report gave reads `not reported`, and an empty one `None.`. The page is
   `runs/<date>.md` under the retro-specs folder, with a `# Findings of the retro-spec run of <date>` title, one section
   per owner and one heading per list. The date is today unless it is given, and it must be a calendar date written
   `YYYY-MM-DD`.
9. **The gate.** [`SpecGate.gate`](gate/gate.py) does nothing and passes when `specs.retro.gate` is `false`. Otherwise
   it resolves the base: the development branch, read locally on plain Git and as `origin/<branch>` on a hosted
   repository, and the merge base of that reference with `HEAD`. Its changed files are those Git reports since the
   base, the staged and unstaged ones and the untracked ones, or the files named on the command line. It leaves out
   the Markdown files, the specifications and retro-specs folders, the files that are not code and the files that no
   longer exist.
10. **The added items.** For each remaining file, the gate scans it now and at the base
    ([`SpecGateBase`](gate/base/base.py)). An item is added when the base does not define an item of the same kind and
    name. A file that is not UTF-8 gives one `unreadable` line, and a file no pack scans gives one `SKIP` line.
11. **The verdict.** An added item passes when its code cites at least one ID that a page holds, or when its owner's
    coverage file has a row for it whose Covered by cell is valid. Otherwise the gate prints
    `FAIL <file>  line <line>  <kind> <name>: <reason>`, and exits `1`. Lines are sorted by file and line, and a clean
    change prints nothing and exits `0`.

**The cover of a row.** [`SpecCoverageFile.cover`](coverage/file/file.py) writes a page ID into the Covered by cell of
one row of a coverage file, the empty cell an item of the code has when no page covers it yet. It fills only a cell
that is empty: a cell a person filled is never overwritten, and every other byte of the file, its line ends and its
byte order mark included, is kept. It returns `False` and writes nothing when the file, the row or the empty cell is
missing. The screen drawing of [`module/adoption/screen/spec/`](../../adoption/screen/spec/) uses it to cover the screen
items it has drawn a page for, as [UC-F10-08](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md)
sets out. The row format is [E-F4-03](../../../../docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md).

**The base is never guessed.** A base that cannot be read, a reference that starts with a dash or is unknown, and a
Git failure all raise `SESpecBaseUnreadable`, which exits `2`, so the gate never passes by default. Git is never asked
to prompt, and nothing is written by the gate.

### The mock-up flow

The command `hscaffold spec gui mockups` runs the flow. Its class `SpecMockupsCommand` (in [`command/spec/mockups.py`](../../command/spec/mockups.py)) holds no logic: it calls `SpecMockups(...).mockups()`, and `SpecCommand` registers it as the `gui` group. The command name it writes in each stamp is `hscaffold spec gui mockups`. [`SpecMockups`](mockup/mockup.py) is a [`SpecFlow`](flow.py): it holds the project root, the folder and the switch of the module, and every rule lives in the classes it calls.

```mermaid
flowchart TD
    entry[hscaffold spec gui mockups] --> cmd[SpecMockups.mockups] --> cfg{gui declared in harness.yaml?}
    cfg -- no --> off[Mock-ups off, SUCCESS]
    cfg -- yes --> browser[CaptureDriver of gui.capture.driver: launch check]
    browser --> states[ScreenStateReader.states]
    states --> targets[SpecMockups.targets: one Mockup per persona and device]
    targets --> fresh{Sources and stamp match?}
    fresh -- yes --> kept[KEPT]
    fresh -- no --> tool{AI tool configured?}
    tool -- yes --> agent[MockupGeneration: mockup-drawer, read-only]
    tool -- no --> skel[MockupSkeleton: placeholder table]
    agent --> stamp[MockupFile.stamp]
    skel --> stamp
    stamp --> scan{PrivacyScan finds nothing?}
    scan -- no --> failed[FAILED, no retry]
    scan -- yes --> open[MockupBrowser opens the staged files]
    open --> clean{Clean render?}
    clean -- no --> again[Drawn once more with an AI tool, else FAILED]
    clean -- yes --> write[MockupFile.write: whole or not at all]
    write --> written[WRITTEN or SKELETON]
    kept --> report[MockupReport]
    failed --> report
    again --> report
    written --> report
```

The run, in the order it runs:

1. **The switch is read.** `SpecMockups.mockups` reads `harness.yaml` through `_spec_config`. When `gui` is absent or
   declares no interface, it writes `Mock-ups: off, no graphical interface is declared in harness.yaml.` and ends with
   `SUCCESS`, and nothing else runs.
2. **The driver is checked first.** `MockupBrowserFactory([], driver, executable).create()`, over the driver that
   `gui.capture.driver` names ([`CaptureDriver`](capture/driver/driver.py)), launches the browser with no file, so a
   missing browser stops the run with `SESpecMockupBrowserMissing` before any agent is asked.
3. **The states are read.** [`ScreenStateReader`](mockup/state/state.py) reads the States section of every screen page.
   A screen with a refused row is left out, and its page and line are reported.
4. **Each mock-up is named.** `targets` turns each state into one `Mockup` per persona and per device, at
   `<mockups folder>/<owner>/states/[<persona>/]<page>-<state>-<device>.html`. A state whose interface is missing, or
   whose device the interface does not declare, is a problem of the report, and the others go on. The `interface`,
   `screen`, `state`, `persona` and `force` options narrow the run.
5. **Freshness is judged by fingerprint.** [`MockupSources`](mockup/source/source.py) lists the sources of a mock-up: its
   screen page, every page the state links to (the entity pages included, filtered to the mock-up's own persona page
   when it has one), and the design tokens file of its interface. `fingerprint` hashes their
   relative posix paths and their bytes, with the line ends turned into line feeds, and gives `sha256:` and the digest.
   A file whose `hscaffold-sources` stamp matches is kept (`KEPT`), unless `force` is asked or it is a skeleton while an
   AI tool is now configured.
6. **The page is drawn.** [`MockupGeneration`](mockup/generation/generation.py) takes the first AI tool of the project
   and asks one read-only agent per mock-up through the one-shot call of kind `mockup-drawer`, with the brief of
   `conf/templates/spec/mockup/brief.md`. The agent works in a throwaway worktree of the project, and a changed file is
   refused and reported in `SESpecMockupError`. At most `orchestrator.max_agents` agents run at once. A failed agent keeps
   the old file and is reported. With no tool,
   [`MockupSkeleton`](mockup/skeleton/skeleton.py) fills `skeleton.html` with a table holding one column per field, read
   from the `## Fields` section of each entity page.
7. **The page is stamped and scanned.** [`MockupFile`](mockup/file/file.py) adds the meta tags `hscaffold-sources`,
   `hscaffold-generated-by` and, for a skeleton, `hscaffold-skeleton`. [`PrivacyScan`](mockup/privacy/privacy.py) reads the
   visible text only, with the hidden elements, the comments and the attributes that are not visible left out. It finds
   e-mail addresses on domains that are not reserved, international numbers of 8 to 15 digits without a fictional prefix,
   and card numbers that pass the Luhn check. The reserved domains, the reserved top-level domains and the fictional
   prefixes come from the `spec-mockup` `privacy` section of `app.yaml`. A page with a finding fails at once, with no
   retry, and its findings are named in the report.
8. **The browser opens each page.** Each page that passed the scan is written to a staging file beside its target, and
   [`MockupBrowser`](mockup/browser/browser.py) opens all of them through the capture driver, one after the other, with one
   `Capture.inspect` call per file. The default driver, `playwright`, uses headless Chromium. A request that leaves the machine is aborted and named, never sent: only the `file`, `data`, `about` and `blob`
   schemes go through. A console error, a failed local request or a blocked request makes the page unclean. With an AI
   tool the page is drawn once more and then fails, and a skeleton fails at once. The staging files are always removed.
9. **The file is written whole or not at all.** `MockupFile.write` writes a temporary file in the target folder and
   replaces the target in one step, and a file that already holds the same bytes is left untouched. A write that fails
   raises `SESpecMockupUnwritable`, and that mock-up is reported as failed.
10. **The report closes the run.** [`MockupReport`](mockup/report/report.py) writes each result, `written`, `skeleton`,
    `kept` or `failed`, and each skipped problem, as text or as JSON. The run ends with `FAILURE` when a mock-up failed,
    and with `SUCCESS` otherwise.

### The mock-up errors

Every error of the family has its exit code as a class attribute, read by the command layer.

| Error | Exit code | Raised when |
| --- | --- | --- |
| `SESpecMockupError` | `ExitCode.FAILURE` | The base class of the family |
| `SESpecMockupAgentFailed` | `ExitCode.FAILURE` | The agent run fails or answers no HTML. The flow catches it, keeps the old file and reports the mock-up as failed |
| `SESpecMockupBrowserMissing` | `ExitCode.USAGE` | No headless Chromium can be launched, or the executable given does not exist |
| `SESpecMockupPrivacyUnreadable` | `ExitCode.FAILURE` | The `spec-mockup` `privacy` section of `app.yaml` is missing or invalid |
| `SESpecMockupRenderFailed` | `ExitCode.FAILURE` | Exported, but no code raises it yet |
| `SESpecMockupUnwritable` | `ExitCode.FAILURE` | A mock-up file cannot be written. The flow records that mock-up as failed |

The family is in [`exception/spec_mockup_errors.py`](mockup/exception/spec_mockup_errors.py).

### The capture interface

The capture interface (I-T12-01) is the one contract every screenshot tool meets. [`Capture`](../../extension/adapter/capture/capture.py)
is an `AsyncRunnable` with an abstract base: it takes a list of `CaptureRequest`, one per screenshot, and a `limit` of captures
that run at once. Its methods follow the lifecycle of every runnable of the engine:

- `capabilities()` says what the tool can photograph: its version (`VERSION_MAJOR` and `VERSION_MINOR`), the interface
  kinds, the engines, the origins and the features it supports. The engine refuses an interface that no tool lists.
- `initialize()`, `capture(request)` and `close()` launch the tool, take one screenshot and release the tool.
- `run()` captures every request with `asyncio.gather` under a semaphore of `limit` places, and keeps one outcome per
  request, in the order of the requests. A `SECaptureError` is kept as that request's outcome and the others go on. An
  `SECaptureUnavailableError` is never kept: it ends the run.

The tool is chosen by name. [`CaptureDriver`](capture/driver/driver.py) reads `gui.capture.driver` (`playwright` when it is
unset) and finds the class of that driver through the registry of the installed packages, without importing any of them.
An unknown name writes nothing: its error names `gui.capture.driver`, the installed drivers and the package to install.
[`CaptureFactory`](capture/factory/factory.py) builds the capture of the driver, the only way it is created, with the
[`PrivacyScan`](mockup/privacy/privacy.py) that screens every page. The `playwright` driver is the one of
[`extension/adapter/capture/playwright/`](../../extension/adapter/capture/playwright/playwright.py): it drives a headless
Chromium through Playwright. The Playwright driver keeps its captures stable, so that a screenshot taken twice on the same
machine is byte-identical ([REQ-T12-06](../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)):

- **Fonts:** the browser launches with `--font-render-hinting=none`, and the page waits until `document.fonts` is ready.
- **Animation:** a style turns off animations and transitions, hides the text caret, and the screenshot is taken with
  animations disabled.
- **Clock:** the page clock is fixed to the `clock` of the capture settings (`gui.capture`), with their locale and time zone.
- **Randomness:** `Math.random` is replaced by a seeded generator before the page runs.
- **Theme and device:** the colour scheme follows the theme, `dark` or `light`, and a mobile device is emulated with its
  viewport, its scale factor and a mobile user agent ([REQ-T12-03](../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md)).
- **Network:** every request that leaves the machine is aborted and named in the result. Only `file`, `data`, `about` and
  `blob` addresses are let through.
- **Privacy:** before the screenshot, [`PrivacyScan`](mockup/privacy/privacy.py) reads the visible text of the page. A
  page that shows real-looking personal data is refused and no file is written ([BR-F10-06](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).

The errors of the family share [`capture_errors.py`](../../model/extension/adapter/capture/exception/capture_errors.py). Each one carries its exit code
as a class attribute, read by the command layer:

| Error | Exit code | Raised when |
| --- | --- | --- |
| `SECaptureError` | `ExitCode.FAILURE` | The base class of the family |
| `SECaptureRefusedError` | `ExitCode.USAGE` | The page shows real-looking personal data, so no screenshot is taken |
| `SECaptureStateNotReachedError` | `ExitCode.FAILURE` | The state of a screen cannot be reached before the screenshot |
| `SECaptureTargetUnreachableError` | `ExitCode.FAILURE` | The target does not exist or cannot be opened |
| `SECaptureTimeoutError` | `ExitCode.FAILURE` | The page does not settle within the time allowed |
| `SECaptureUnavailableError` | `ExitCode.USAGE` | No browser can be launched: the message says to run `playwright install chromium` or `hscaffold doctor` |
| `SECaptureUnsupportedInterfaceError` | `ExitCode.FAILURE` | The tool cannot photograph the kind, the engine or the origin asked, such as a native toolkit |

### The screenshots flow

The flow [`SpecScreenshots`](screenshot/screenshot.py) takes the screenshot of every mock-up, on every device and in every
theme ([UC-F10-04](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md)).
Only a project with a graphical interface has any ([BR-F10-01](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).
Its steps, in the order it runs them:

1. **The switch is read.** Without a declared graphical interface, it prints that the screenshots are off and ends with
   `SUCCESS`. Otherwise the driver that `gui.capture.driver` names is resolved and launched once with no page, so a missing
   browser stops the run before any capture. An unknown driver stops it before anything is written, and names the key, the
   installed drivers and the package to install.
2. **The targets are listed.** `SpecMockups` gives every mock-up of every state, and each one is expanded into one target per
   device and theme, at `<screenshots folder>/<owner>/[<persona>/]<page>-<state>-<device>-<theme>.png`. Its
   `ScreenshotSources` digest hashes the mock-up bytes, then the device, the theme and the clock, locale and time zone.
   The timeout, the engine version and the machine never enter it.
3. **The fresh ones are kept.** A target is fresh when its PNG exists and `gui-manifest.json` holds the same digest. A
   changed source, or the `force` option, redraws it ([BR-F10-04](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md)).
4. **A native interface is not captured.** A desktop interface with no engine, a native engine, or one the browser does
   not fit is reported as `not captured: native toolkit, see Q13`. It writes no image and is no failure
   ([REQ-T12-04](../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md)).
5. **The rest are captured.** `CaptureFactory` builds one capture of the driver that `gui.capture.driver` names over the
   pending requests, with as many places as
   the machine has CPUs. Each request writes to a hidden staging file beside its PNG.
6. **Each PNG is published whole or not at all.** A successful capture is moved onto its PNG with `os.replace`, unless the
   PNG already holds the same bytes. A failed one has its staging file removed and is reported as failed. A file that
   cannot be written is reported as failed too.
7. **The manifest is written once.** The rows of the new screenshots are added to `gui-manifest.json` in one write, whole
   or not at all.
8. **The report is printed.** `ScreenshotReport` writes each result with its outcome (`written`, `kept`, `not-captured`
   or `failed`) and the problems, in text or JSON.

The run ends with `FAILURE` when a screenshot failed or a mock-up is missing, and `SUCCESS` otherwise. The errors of the
flow are in [`spec_screenshot_errors.py`](screenshot/exception/spec_screenshot_errors.py): `SESpecScreenshotManifestUnreadable`
and `SESpecScreenshotUnwritable` stop the run, and `SESpecScreenshotMockupMissing` is reported as a problem.

```mermaid
sequenceDiagram
    actor Persona
    participant Flow as SpecScreenshots
    participant Sources as ScreenshotSources
    participant Manifest as ScreenshotManifestFile
    participant Factory as CaptureFactory
    participant Capture as Capture of the driver
    participant File as ScreenshotFile
    participant Report as ScreenshotReport

    Persona->>Flow: hscaffold spec gui screenshots
    Flow->>Flow: read harness.yaml, stop when no interface is declared
    Flow->>Factory: launch the driver with no page
    Flow->>Sources: digest of every mock-up, device and theme
    Flow->>Manifest: read gui-manifest.json
    loop each target
        alt fresh digest and PNG present
            Flow->>Flow: keep it
        else native interface
            Flow->>Flow: not captured, no image
        else to capture
            Flow->>Flow: build a request, staging file beside the PNG
        end
    end
    Flow->>Factory: capture the pending requests
    Factory->>Capture: run, at most one per CPU at once
    Capture-->>Flow: one outcome per request
    loop each outcome
        alt captured
            Flow->>File: publish the staging file whole
        else failed
            Flow->>File: discard the staging file
        end
    end
    Flow->>Manifest: write the new rows, whole or not at all
    Flow->>Report: write the results and the problems
    Report-->>Persona: FAILURE when a capture failed or a mock-up is missing, else SUCCESS
```

### The freshness check

The flow [`SpecFreshness`](freshness/freshness.py) checks that every screen state has a fresh mock-up and a fresh screenshot
of it, at each device and in each theme ([UC-F10-05](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md)),
and reports each gap with its screen, state, device, theme and reason ([S-F10-01](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md)).
It is the command `hscaffold spec gui check`. It only reads: it writes no file, starts no browser and makes no network call.
Git is used only for `--changed`. Only a project with a graphical interface has anything to check
([BR-F10-01](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).
Its steps, in the order it runs them:

1. **The switch is read.** Without a declared graphical interface, the check reports that there is nothing to check and ends
   with `SUCCESS`. A specifications folder that does not exist is refused.
2. **The declared states are listed.** `ScreenStateReader` reads the States section of every screen page. A page that cannot
   be read as UTF-8 text is refused, and a page with an invalid state becomes a `page` finding, `invalid`.
3. **The targets are taken from the drawing and capture flows.** `SpecMockups` gives the mock-up of every state, and
   `SpecScreenshots` gives the screenshot of each mock-up, device and theme. The check reuses their targets, so it never
   derives a path or a digest of its own.
4. **The mock-ups are judged.** `MockupFreshness` reports a mock-up as `missing` when its file does not exist. It reports it
   as `stale` when the sources recorded in its file differ from the sources it has now. A skeleton mock-up counts as present.
5. **The screenshots are judged, by the first rule each one breaks.** `ScreenshotFreshness` checks, in this order: a native
   interface is `not-captured`, a `NOTE` that does not fail the check; a missing PNG is `missing`; a screenshot whose mock-up
   is stale is `stale`; a manifest that cannot be used, or a row whose sources differ, is `stale`; a file that is not a PNG
   is `unreadable`; a PNG whose size differs from its row is `wrong-size`. A missing mock-up leaves its screenshots missing,
   one finding per device and theme.
6. **The fingerprints are compared, not recomputed by drawing.** A screenshot is fresh when the digest of its sources, written
   in `gui-manifest.json`, equals the digest of the sources now. The comparison reads the files and the manifest, and nothing
   else.
7. **The orphans are listed.** `OrphanFinder` lists each mock-up and each screenshot that no declared state calls for, as a
   `NOTE`. It runs only when the whole tree is checked, because a narrowed check does not know every expected file.
8. **The report is written.** `FreshnessReport` orders the findings, failures first, then by screen, state, check, device,
   theme and path, and writes them as text, or as JSON with `--format json`.

**The scope of the options.** `--screen <ID>` keeps only the pages of that screen, and an unknown screen is refused.
`--changed --base <ref>` keeps only the pages that a change touches: a page whose file changed, a page of a screen whose
screenshot changed, and a page whose mock-up has a source among the changed files. Both options together keep the pages that
satisfy both. `--changed` needs `--base`, and `--base` needs `--changed`, otherwise the options are refused. A narrowed check
still resolves the fingerprints against the whole tree, and the findings it keeps are only those of the pages it selects.

**The exit codes.** `0` when the check is clean, or when the graphical interface is not declared. `1` when a finding fails the
check. `2` when the check cannot run: no usable `harness.yaml`, a missing or invalid folder, an unreadable page or Git base, or
wrong options. A `NOTE` never changes the code. The errors of the flow are in
[`spec_freshness_errors.py`](freshness/exception/spec_freshness_errors.py): `SESpecFreshnessOptionsInvalid` for the options and
the screen, and the errors of the base and the folder that the other flows share.

```mermaid
flowchart TD
    cmd[SpecGuiCheckCommand] --> flow[SpecFreshness.check]
    flow --> scope[FreshnessScope: validate and select the pages]
    scope --> base[SpecGateBase: the changed files, only with the changed option]
    flow --> states[ScreenStateReader and the targets of SpecMockups and SpecScreenshots]
    flow --> mock[MockupFreshness.judge]
    flow --> shot[ScreenshotFreshness.judge and missing]
    flow --> orphan[OrphanFinder.find, whole tree only]
    mock --> finding[FreshnessFinding]
    shot --> finding
    orphan --> finding
    flow --> report[FreshnessReport: text or JSON]
    finding --> report
    report --> exit{A FAIL finding?}
    exit -- yes --> one[Exit code 1]
    exit -- no --> zero[Exit code 0]
```

## 🕸️ Code graph

![graphify graph of specs](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and
a dashed edge a link graphify inferred rather than read. Its most connected nodes are `SpecDocument` (103 edges), the parsed page, `SpecTree` (79), the index of the pages, `SESpecError` (28), `SpecInventory` (28), the scan of the code, `SpecChangePlan` (26), the plan of a change merge, `SpecCheck` (24), the flow of `spec check`, `SpecClarification` (24), the runner of the semantic checks, `SpecPageTemplate` (24), the template of a page, `ContradictionCheck` (21), the semantic check of the contradictions, and `SpecCoverage` (20), the coverage of the code by the pages.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/spec
```

## 📁 Structure

```text
spec/
├── README.md                  # This page
├── __init__.py
├── flow.py                    # SpecFlow: the base of the flows, the folder normalisation and the module switch
├── change/                    # The change flows of the delta format, one folder per flow
│   ├── __init__.py
│   ├── flow.py                # SpecChangeFlow: the opt-in, the ticket and the files of a proposal
│   ├── proposal/file.py       # SpecChangeProposalFile: the text of a proposal, read, written and edited for its state
│   ├── creation/creation.py   # SpecChangeCreation: spec change new, with the base digests of the living pages
│   ├── check/check.py         # SpecChangeCheck: judges a proposal as if merged, and writes nothing
│   ├── plan/plan.py           # SpecChangePlan: the problems, the stale pages and the texts a merge would write, one SpecChangeText per file
│   ├── page/page.py           # SpecChangePage: the body, the digest and the withdrawn status of a page
│   ├── readme/readme.py       # SpecChangeReadme: the Contents rows of a folder README
│   ├── tree/tree.py           # SpecChangeTree: the living pages, with the texts a change computes
│   ├── contradiction/search.py # SpecChangeContradictionSearch: the questions on the IDs two pages share
│   ├── merge/
│   │   ├── merge.py           # SpecChangeMerge: the flow behind spec change merge, all or none
│   │   └── preview/preview.py # SpecChangePreview: one line per file a merge would write
│   ├── archive/archive.py     # SpecChangeArchive: moves a merged proposal to its archive
│   └── exception/             # The SESpecChangeError family
├── check/
│   ├── __init__.py
│   ├── check.py               # SpecCheck: the flow behind spec check, the six checks and the plain and rich report
│   ├── semantic/
│   │   ├── __init__.py
│   │   └── semantic.py        # SemanticCheck: the base of a check that asks and never decides
│   └── structure/             # The structural checks, one class each
│       ├── structure.py       # StructuralCheck: the base of a check that reads the parsed pages
│       ├── page/
│       │   ├── __init__.py
│       │   ├── flowchart.py   # SpecFlowchartCheck: the flowchart and the sequence diagram of a use case or a flow
│       │   ├── navigation.py  # SpecNavigationCheck: the breadcrumb, title, status line, footer and Contents entry
│       │   └── section.py     # SpecSectionCheck: the sections of a page, against its template
│       ├── reference/         # The checks of what a page refers to
│       │   ├── id.py          # SpecIdCheck: the IDs of the pages and the IDs they cite
│       │   └── link.py        # SpecLinkCheck: the relative links and their anchors
│       └── release/
│           ├── __init__.py
│           └── release.py     # SpecReleaseCheck: the releases page, against the roadmap, the artefacts and the tags
├── clarification/
│   ├── __init__.py
│   ├── clarification.py       # SpecClarification: runs the semantic checks, asks the questions and writes the approved edits
│   ├── edit/
│   │   ├── __init__.py
│   │   └── edit.py            # SpecPageEdit: replaces one line of a page, when it still holds the line shown
│   ├── exception/
│   │   ├── __init__.py
│   │   └── clarification_errors.py # SEClarificationError and its edit refusal
│   ├── record/
│   │   ├── __init__.py
│   │   └── record.py          # ClarificationRecord: the JSON record of a run and the closed questions of every run
│   └── report/
│       ├── __init__.py
│       └── report.py          # ClarificationReport: prints the questions, the edits, the warnings and the summary
├── contradiction/
│   ├── __init__.py
│   ├── contradiction.py       # ContradictionCheck: the semantic check of the contradictions, with its four options
│   ├── agent/
│   │   ├── __init__.py
│   │   └── agent.py           # ContradictionAgent: asks the AI coding tool whether two statements contradict
│   ├── exception/
│   │   ├── __init__.py
│   │   └── contradiction_errors.py # SEContradictionError and its agent failure
│   ├── pair/
│   │   ├── __init__.py
│   │   └── pair.py            # CitingPairs: the pages that share IDs, and the lines whose values differ
│   ├── search/
│   │   ├── __init__.py
│   │   └── search.py          # ContradictionSearch: the flow the Proposed spec contradictions command will call
│   └── value/
│       ├── __init__.py
│       └── value.py           # StatementValues: reads the values of a line and compares two lines
├── coverage/
│   ├── __init__.py
│   ├── coverage.py            # SpecCoverage: the coverage skeleton of an owner and the judge of its files
│   ├── cell/
│   │   ├── __init__.py
│   │   └── cell.py            # SpecCoverageCell: judges a Covered by cell, shared with the gate
│   ├── drawing/
│   │   ├── __init__.py
│   │   └── drawing.py         # SpecPageDrawing: a page drawn from the code, its facts marked as proposed
│   ├── file/
│   │   ├── __init__.py
│   │   └── file.py            # SpecCoverageFile: reads and writes the coverage file of one owner
│   └── finding/
│       ├── __init__.py
│       └── finding.py         # SpecRetroFindings: the findings page of a retro-spec run
├── exception/
│   ├── __init__.py
│   └── spec_errors.py         # The SESpecError family
├── folder/
│   ├── __init__.py
│   └── folder.py              # SpecFolder: init, render, check, first_foreign, the flow of spec init
├── gate/
│   ├── __init__.py
│   ├── gate.py                # SpecGate: judges the items a change adds, the flow behind the gate
│   └── base/
│       ├── __init__.py
│       └── base.py            # SpecGateBase: the Git base, its changed files and their text there
├── usage/                     # The usage check: the personas and entities that nothing cites, one folder per part
│   ├── usage.py               # UsageCheck: the semantic check that finds the unused persona and entity pages
│   ├── graph/graph.py         # CitationGraph: the IDs each page cites and the pages that cite each ID
│   ├── name/name.py           # PageName: the name of a page, without its icons, for a finding
│   └── scope/scope.py         # OutOfScope: the IDs of the pages marked out of scope
├── duplicate/                 # The duplicate check: persona or entity pages that may describe one thing
│   ├── duplicate.py           # DuplicateCheck: the semantic check that asks what to do with each pair
│   ├── agent/agent.py         # DuplicateAgent: asks the AI coding tool whether a pair describes one thing
│   ├── candidate/candidate.py # CandidatePairs: the pairs of names, aliases, fields and use cases
│   ├── edit/edit.py           # DuplicateEdits: the merge and the alias edits of a pair
│   ├── field/field.py         # EntityFields: the field names of an entity page
│   └── exception/duplicate_errors.py # SEDuplicateError and SEDuplicateAgentFailed
├── glossary/
│   ├── __init__.py
│   ├── check/
│   │   ├── __init__.py
│   │   └── check.py           # GlossaryCheck: the words the glossary does not settle, the second words and the hints
│   ├── drift/
│   │   ├── __init__.py
│   │   └── drift.py           # DriftCheck: the other spellings and the other senses of the terms, over the whole corpus
│   ├── exception/
│   │   ├── __init__.py
│   │   └── glossary_errors.py # SEGlossaryError and SEGlossaryUnreadable
│   ├── page/
│   │   ├── __init__.py
│   │   └── page.py            # GlossaryPage: reads the table of terms and the Exceptions section
│   └── variant/
│       ├── __init__.py
│       └── variant.py         # GlossaryVariant: the normal form, the key and the patterns of a term
├── impact/
│   ├── __init__.py
│   ├── impact.py              # SpecImpact: the flow behind spec impact, the IDs asked, the citations sorted and printed
│   ├── page/
│   │   ├── __init__.py
│   │   └── page.py            # PageCitations: the citations of the pages, the navigation lines left out
│   ├── plan/
│   │   ├── __init__.py
│   │   └── plan.py            # PlanCitations: the citations of the tasks of a PLAN.md
│   ├── project/
│   │   ├── __init__.py
│   │   └── project.py         # ProjectCitations: the walk of the project, the tickets, the tests and the other files
│   └── search/
│       ├── __init__.py
│       └── search.py          # IdSearch: the search of the asked IDs in a text, with the line of each
├── inventory/
│   ├── __init__.py
│   ├── inventory.py           # SpecInventory: the routes, jobs, events, states and screens of the code
│   └── owner/
│       ├── __init__.py
│       └── owner.py           # SpecInventoryOwner: the owner of an item, from its IDs or its folder
├── page/
│   ├── __init__.py
│   ├── creation.py            # SpecPageCreation: the flow behind spec new, its batch file and the file name of a page
│   ├── id/
│   │   ├── __init__.py
│   │   └── id.py              # SpecIdAllocator: the next free ID of a kind and owner, and the ids.md record
│   ├── kind/
│   │   ├── __init__.py
│   │   └── kind.py            # SpecKindCatalog: reads the spec-kinds section of app.yaml
│   ├── navigation/
│   │   ├── __init__.py
│   │   └── navigation.py      # SpecPageNavigation: the breadcrumb, the footer, the next link and the Contents table
│   └── template/
│       ├── __init__.py
│       └── template.py        # SpecPageTemplate: reads the spec-templates section of app.yaml, the overrides, their sections and a page's text
├── capture/                   # The capture driver (I-T12-01): the one gui.capture.driver names, found through the registry
│   ├── __init__.py
│   ├── driver/
│   │   ├── __init__.py
│   │   └── driver.py          # CaptureDriver: names, describes and resolves the installed capture drivers
│   └── factory/
│       ├── __init__.py
│       └── factory.py         # CaptureFactory: builds the capture of a driver over its requests, with the privacy scan
├── screenshot/                # The screenshots flow: a PNG of every mock-up, device and theme, with its manifest
│   ├── __init__.py
│   ├── screenshot.py          # SpecScreenshots: takes the fresh and missing screenshots, publishes them and reports
│   ├── exception/
│   │   ├── __init__.py
│   │   └── spec_screenshot_errors.py # SESpecScreenshotError and its family
│   ├── file/
│   │   ├── __init__.py
│   │   └── file.py            # ScreenshotFile: the staging file of a PNG, published whole or discarded
│   ├── manifest/
│   │   ├── __init__.py
│   │   └── manifest.py        # ScreenshotManifestFile: the gui-manifest.json file, read and written whole
│   ├── report/
│   │   ├── __init__.py
│   │   └── report.py          # ScreenshotReport: the report of one run, in text or JSON
│   └── source/
│       ├── __init__.py
│       └── source.py          # ScreenshotSources: the digest of what a screenshot is drawn from
├── freshness/                 # The freshness check: every screen state has a fresh mock-up and screenshot, read only
│   ├── freshness.py           # SpecFreshness: the flow of spec gui check, which orchestrates the judges below
│   ├── mockup/
│   │   └── mockup.py          # MockupFreshness: judges each mock-up missing, stale or fresh
│   ├── screenshot/
│   │   └── screenshot.py      # ScreenshotFreshness: judges each screenshot by the first rule it breaks
│   ├── orphan/
│   │   └── orphan.py          # OrphanFinder: lists the mock-ups and screenshots that no state calls for, as notes
│   ├── report/
│   │   └── report.py          # FreshnessReport: writes the findings in text or JSON, failures first
│   ├── scope/
│   │   └── scope.py           # FreshnessScope: validates --screen, --changed and --base, and selects the pages
│   └── exception/
│       └── spec_freshness_errors.py # SESpecFreshnessError and its family
├── mockup/                    # The mock-up flow: one HTML file per state, device and persona, drawn and checked
│   ├── __init__.py
│   ├── mockup.py              # SpecMockups: draws, checks and writes the mock-up of every state, then reports
│   ├── browser/
│   │   ├── __init__.py
│   │   ├── browser.py         # MockupBrowser: opens the staged files through a capture driver, no request leaves the machine
│   │   └── factory/
│   │       ├── __init__.py
│   │       └── factory.py     # MockupBrowserFactory: builds the browser over the staged files and their driver
│   ├── exception/
│   │   ├── __init__.py
│   │   └── spec_mockup_errors.py # SESpecMockupError and its family, each with its exit code
│   ├── file/
│   │   ├── __init__.py
│   │   └── file.py            # MockupFile: the meta tags of a page, and its write, whole or not at all
│   ├── generation/
│   │   ├── __init__.py
│   │   └── generation.py      # MockupGeneration: one read-only agent per mock-up, through the AI coding tool
│   ├── privacy/
│   │   ├── __init__.py
│   │   └── privacy.py         # PrivacyScan: finds the real-looking personal data in the visible text
│   ├── report/
│   │   ├── __init__.py
│   │   └── report.py          # MockupReport: the report of one run, in text or JSON
│   ├── skeleton/
│   │   ├── __init__.py
│   │   └── skeleton.py        # MockupSkeleton: the table drawn when no AI tool is configured
│   ├── source/
│   │   ├── __init__.py
│   │   └── source.py          # MockupSources: the sources of a mock-up and their fingerprint
│   └── state/
│       ├── __init__.py
│       └── state.py           # ScreenStateReader: the states of every screen page
├── screen/
│   ├── __init__.py
│   └── screen.py              # SpecScreenTemplate: the GUI screen and list-view templates, offered when an interface is declared
├── tree/
│   ├── __init__.py
│   ├── tree.py                # SpecTree: the pages of the folder, each read and indexed once
│   └── document/
│       ├── __init__.py
│       └── document.py        # SpecDocument: one page read once, with its code and comments masked
└── wording/                   # The wording and measure checks, semantic checks that only ask (see its README)
    ├── __init__.py
    ├── wording.py             # WordingCheck: the requirement words, scenario, placeholders, length and vague words
    ├── measure/               # MeasureCheck: a quality word without a measure and a target
    ├── catalog/               # WordingCatalogSection: the spec-wording section of app.yaml
    ├── exception/             # The SEWordingError family
    ├── selection/             # WordingSelection: the checks a project switched on
    └── statement/             # SpecStatementReader: a page split into its statements
```

## 🚀 Usage

The command `spec init` runs the flow in the project root, and writes the folder after the preview:

```bash
hscaffold spec init [--folder <path>] [--yes]
hscaffold spec new <kind> --owner <owner> --title "<title>" [--batch <file.json>] [--variant list] [--folder <path>]
hscaffold spec check [--folder <path>]
hscaffold spec impact <ID>... [--format text|json] [--folder <path>]
```

`spec new` creates one page of the kind `<kind>` under the owner `<owner>` (`F<n>` or `T<nn>`, none for `d` and `q`), or
the pages of a batch file, and prints `<ID> <path>` for each. A screen page is `hscaffold spec new s --owner <F<n>>
--title "<title>"`, and it needs a graphical interface declared in `harness.yaml`: without one it exits with `2` and
`SESpecInterfaceMissing`, and writes nothing. Its exit codes are `0` on success, `1` for a page that
already exists, a failed write, an unreadable README or record, a timed-out lock or a module that is off, and `2` for an
unknown kind, an invalid owner or owner folder, a missing title, a bad batch file, a screen page with no declared
interface, an invalid folder or a missing or invalid `harness.yaml`.

`--folder` names the folder of the specifications, `docs/specs` when omitted, and `--yes` writes without asking. Exit
codes: `0` on success or when there is nothing to do; `1` for a module that is off, a foreign file, a template error, a
drifted file left unwritten or a failed write; `2` for a missing or invalid `harness.yaml`, an invalid folder or a usage
error. The flow itself is built with the roots of each scope, the engine version, and the choice of folder and of
unattended writing, as the command does:

```python
from hscaffold.module.spec.folder.folder import SpecFolder

exit_code = SpecFolder(roots, engine_version, assume_yes=True).init()
```

`spec check [--folder <path>] [--format text|json]` checks the pages of the folder, `docs/specs` when `--folder` is omitted,
and prints the breaches of the six checks of [the check flow](#the-check-flow), then the questions of
[the clarification flow](#the-clarification-flow). `--format json` prints one object and asks nothing. A clean folder prints nothing in plain mode. Its exit
codes are `0` with no breach, `1` with one breach or more, or a module that is off, and `2` when the check cannot run: no
usable `harness.yaml`, a folder that is missing or invalid, or a page that cannot be read as UTF-8.

`spec impact <ID>...` lists what cites the IDs given, in the pages, the plan tasks and the other files of the project, and
prints one line per citation: the path, the line, the kind and the IDs, with ` in <task>` for a plan task. `--format text`
(the default) prints the lines, and `--format json` prints one array of the citations, each with its `kind`, `path`, `line`,
`ids` and `task`. `--folder` names the specifications folder, `docs/specs` when omitted. An example of the lines, with
their format (the IDs and the paths are illustrative):

```text
docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md  line 58  page  BR-F4-02
docs/tickets/T3.35/PLAN.md  line 41  task  UC-F4-10 in K17
tests/module/spec/impact/test_impact.py  line 12  test  UC-F4-10
```

A terminal narrower than 80 columns gets the path on its own line. The exit codes are `0` on success, whether or not
anything cites the IDs and whatever the warnings; `1` for a module that is off or an unreadable `ids.md` record; and `2`
for an ID that is not allocated (`SESpecIdUnknown`), a missing or invalid `harness.yaml`, an invalid or missing folder
or a page that is not UTF-8.

## 🧩 Overriding a template

A project changes a shipped template by writing a file at the same path under `.hscaffold/overrides/`. For a page
template, the file is `.hscaffold/overrides/docs/specs/_templates/use-case.md`, and it replaces the shipped
`_templates/use-case.md` when the folder is rendered. An override must keep:

- at least one level-two heading (`## `), outside code fences;
- every section listed under `required-sections` of its entry in the `spec-templates` section of `app.yaml`: the use-case
  and flow templates list `## Flowchart` and `## Sequence diagram`, so that a use case or a flow keeps its flowchart
  ([BR-F4-07](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)),
  and the two GUI templates, `gui-screen` and `gui-list` in the `spec-screen-templates` section, list `## States`, so that
  a screen keeps its states ([UC-F10-02](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md)). An override of a GUI template is written at
  `.hscaffold/overrides/docs/specs/_templates/gui-screen.md`, and it is refused without `## States`.

The override is shown in the preview with the reason `override`, and `hscaffold doctor` reports an override that targets
no managed file as an orphan. Removing the override file brings the shipped template back at the next `spec init`.

## 📋 Known findings of this repository

`spec check` on this repository's own `docs/specs/` reports findings that predate the check. They are listed in
[`known-findings.yaml`](../../../../tests/module/spec/check/repository/known-findings.yaml), under the key `findings`, one
entry per distinct finding with its `page`, its `check` and its `message`, and no line number, so that an edit elsewhere
in a page does not break the list. Two findings with the same page, check and message share an entry. A line goes once
its page is fixed, and a new page adds none, because a new page passes the check.
`test_every_finding_of_the_repository_is_listed` fails on a finding that the list does not hold, and
`test_the_list_is_sorted_and_holds_no_double` keeps the list sorted and free of repeats.

## ✅ Testing

```bash
uv run --package hscaffold pytest tests/module/spec -n 2
```

The change flows are covered by `tests/module/spec/change/`: the proposal file, the creation, the check, the plan, the
merge with its preview, the archive and the contradiction search, each in its own folder.

The clarification flow is covered by `tests/module/spec/clarification/`: the raise of the questions, the asking and the
applied edits (`clarification/`), the edit of a page (`edit/`), the record (`record/`), the report (`report/`) and the
errors (`exception/`). The semantic check base is covered by `tests/module/spec/check/semantic/`, and the glossary and drift checks by
`tests/module/spec/glossary/`. The impact flow is covered by
`tests/module/spec/impact/` and its command by `tests/command/spec/impact/`.

## 📖 Related documentation

- [`document/`, the icon list that every specification page takes its icons from](../document/README.md).
- [REQ-T07-09, every generated document takes its icons from one list](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md).
- [UC-F4-08, check the wording and terminology of a change](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md), [BR-F4-10, one term, one word](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md), [BR-F4-08](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), and [D47, v2 keeps today's behaviour and asks when in doubt](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [E-F4-04, the glossary term](../../../../docs/specs/02-functional/f04-specifications/data/e-f4-04-glossary-term.md)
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
- [UC-F4-03, check the specifications](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md),
  with its clarification rule [BR-F4-08](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md),
  its flow [FL-F4-03](../../../../docs/specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md),
  its screen [S-F4-02](../../../../docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md),
  its data [E-F4-06](../../../../docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md) and the
  decision [D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- [UC-F4-11, propose a change as a delta](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md),
  with its data [E-F4-05](../../../../docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md) and its rule
  [BR-F4-11](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md).
- [BR-F3-08, nothing is written without the person's approval](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md),
  which the merge follows.
- [Roadmap](../../../../docs/specs/00-vision/roadmap/README.md): the tickets `T3.05`, `T3.06` and `T3.07` that build this module.
- [UC-F4-05, specify existing code from the code](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md),
  with its flow [FL-F4-02](../../../../docs/specs/02-functional/f04-specifications/flows/fl-f4-02-specify-code-from-the-code.md).
- [UC-F4-06, gate the code a change adds](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md),
  with [BR-F4-05](../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md).
- [UC-F4-07, collect the findings of a retro-spec run](../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md),
  and the coverage row [E-F4-03](../../../../docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md).

- [UC-F10-03, generate the mock-up of every screen state](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), and
  [BR-F10-02, every state of every screen has its mock-up](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md).
- [BR-F10-03, mock-ups show fictional data](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md), [BR-F10-06, screenshots never show real personal data](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md),
  and the mock-up [E-F10-03](../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md).
- [REQ-T12-01, mock-ups rendered by a headless browser](../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the harness of SimpleERP · Apache-2.0</sub></p>
