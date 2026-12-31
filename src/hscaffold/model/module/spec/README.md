<p align="center">
  <h1 align="center">🧾 <code>model/spec/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The models of the specification templates and checks</b>: one <b>template entry</b> of a <b>templates.yaml</b>, with its
  <b>kind</b> of page, and a <b>Pydantic model</b> that <b>refuses</b> a bad field and says <b>which field</b> is wrong and
  <b>what it must be</b>, and the <b>finding</b> of a check, one breach with its page and its line.
</p>

> [!NOTE]
> **Status:** T3.05 writes the model `SpecTemplate`, the enum `SpecTemplateKind` and its exceptions, under
> [`template/`](template/). T3.06 writes the models of the page creation: `SpecKind` with its enum `SpecOwnerKind`, under
> [`kind/`](kind/), `SpecId`, under [`id/`](id/), and `SpecPageRequest`, under [`page/`](page/), each with its exceptions.
> T3.09 adds the `variant` of `SpecPageRequest`, with its enum `SpecPageVariant` (`list`) under [`page/`](page/) and its exception.
> T3.07 writes the models of the checks: `SpecFinding` and the enum `SpecCheckName`, under [`check/`](check/), each with its
> exceptions. T3.32 writes the models of the clarification questions, that a semantic check asks the person about, under
> [`clarification/`](clarification/): `ClarificationFinding`, `ClarificationOption`, `ClarificationEdit` and
> `ClarificationQuestion`, with the enums `ClarificationAnswer`, `ClarificationCheck` and `ClarificationMode`, each with its
> exceptions, and the enum `SpecReportFormat` of the report, under [`check/`](check/). The reading of `templates.yaml` and of `kinds.yaml`, the writing of the pages and the checks themselves are in
> the module [`module/spec/`](../../../module/spec/README.md). T3.08 writes the models of the specification inventory and coverage, under [`inventory/`](inventory/) and [`coverage/`](coverage/), the models of the retro-spec run, under [`retro/`](retro/), and the model of a drawn fact, under [`drawing/`](drawing/), each with its exceptions. T3.35 writes the model of a citation, `SpecCitation`, under [`impact/`](impact/), with the enums `SpecCitationKind` and `SpecImpactFormat` in [`impact/enums.py`](impact/enums.py), and its exceptions. T3.37 writes the models of a change proposal, under [`change/`](change/): `SpecChangeProposal`, the items it adds, modifies or removes as `SpecChangeItem`, the contradictions a semantic check finds between two pages, `SpecChangeContradiction`, and the enum `SpecChangeState`, in [`change/enums.py`](change/enums.py), each with its exceptions. T3.36 writes the models of the contradiction search, under [`contradiction/`](contradiction/): `ContradictionCandidate`, the two `ContradictionStatement`s it holds, each with its `StatementValue`s, and the vocabulary the values are read with, `ContradictionVocabulary`, each with its exceptions. T3.10 writes the models of the mock-ups, under [`mockup/`](mockup/): `ScreenState`, `Mockup`, `MockupResult`, `MockupRender`, `MockupPrivacy` and `PrivacyFinding`, with the enums `MockupOutcome`, `MockupReportFormat` and `PrivacyKind`, each with its exceptions. T3.11 writes the models of the captures and the screenshots: under [`capture/`](capture/), `CaptureCapabilities`, `CaptureRequest` and `CaptureResult`, with the enums `CaptureFeature` and `CaptureOrigin`, and under [`screenshot/`](screenshot/), `Screenshot`, `ScreenshotManifest`, `ScreenshotEntry` and `ScreenshotResult`, with the enums `ScreenshotOutcome` and `ScreenshotReportFormat`, each with its exceptions. T3.38 writes the models of the duplicate pairs, that a semantic check asks the person about, under [`duplicate/`](duplicate/): `DuplicatePair`, with the enums `DuplicateKind`, `DuplicateReason` and `DuplicateStatus` in [`duplicate/enums.py`](duplicate/enums.py), each with its exceptions. It also adds the values `duplicate` and `usage` to `ClarificationCheck`, and the further edits, `more-edits`, of `ClarificationOption`. The roadmap is in [the roadmap](../../../../../docs/specs/00-vision/roadmap/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🧪 Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

Harness-Scaffold ships templates for the pages of its specifications, and a project may override them. The checks of the
specifications report what is wrong in them. This folder holds the models that describe both, one entity per folder, as the
one folder per entity (D580, a decision of SimpleERP with no page here) rule asks:

| Folder | Entity | Holds |
| --- | --- | --- |
| [`template/`](template/) | `SpecTemplate` | One entry of a `templates.yaml`: its id, its version, its kind, the template file it is read from and the path it is written to |
| [`kind/`](kind/) | `SpecKind` | One kind of page of `kinds.yaml`: its code, its ID prefix, its template, its icon, its section and folder, and the kind of its owner |
| [`id/`](id/) | `SpecId` | One ID of a page, such as `BR-F4-07` or `D25`: its prefix, its owner, its number and its width |
| [`page/`](page/) | `SpecPageRequest`, `SpecPageVariant` | One page asked for by `spec new`: its kind, its owner, its title and its variant, the variant being one of the templates of its kind |
| [`check/`](check/) | `SpecFinding` | One breach found by `spec check`: the page, the line, the check and the message |
| [`clarification/`](clarification/) | `ClarificationFinding`, `ClarificationOption`, `ClarificationEdit`, `ClarificationQuestion` | One semantic problem found by a check, with the options that settle it, one option, the edit a line of a page would take, and the question put to the person with its answer |
| [`inventory/`](inventory/) | `SpecInventoryItem` | One item of the code an inventory lists: its kind, its name, its file and line, its citations, its owner and the pack that found it |
| [`coverage/`](coverage/) | `SpecCoverageRow`, `SpecCoverageFinding` | One row of the coverage file, that maps an item of the code to the page that covers it, and one problem found in that file, with its state |
| [`retro/`](retro/) | `RetroNote`, `RetroReport` | One line a retro-spec agent reports, and the report of one agent about one owner, with its role |
| [`drawing/`](drawing/) | `DrawnFact` | One fact drawn from the code for a section of a page, with the ID of the page or decision that states it |
| [`duplicate/`](duplicate/) | `DuplicatePair` | Two persona pages or two entity pages that may describe one thing, with the reasons they look alike, the fields or use cases they share and the state of the pair |
| [`duplicate/term/`](duplicate/term/) | `TermAliases` | The aliases of one glossary term, as name keys, sorted and unique |
| [`usage/line/`](usage/line/) | `CitedLine` | The IDs one line of a page cites, each once and in order of appearance, with the number of the line |
| [`glossary/`](glossary/) | `GlossaryTerm` | One term of the glossary page of the specifications: its term, its definition, its aliases and the pages that use it |
| [`impact/`](impact/) | `SpecCitation` | One line of one file that cites an asked specification ID, with the kind of the file and, for a task, its ID |
| [`contradiction/`](contradiction/) | `ContradictionCandidate`, `ContradictionStatement`, `StatementValue`, `ContradictionVocabulary` | The search of the specifications for two statements that disagree: a candidate pair of lines, each statement with its page, its line, its IDs and its values, and the vocabulary of the values read from `app.yaml` |
| [`contradiction/citation/`](contradiction/citation/) | `LineCitation` | The IDs one line of a page cites, sorted and unique, with the number of the line |
| [`change/`](change/) | `SpecChangeProposal`, `SpecChangeItem`, `SpecChangeContradiction` | One change of the specifications as items added, modified and removed, the item of a page with its whole new text, and one contradiction between two statements, with the options that settle it |
| [`change/text/`](change/text/) | `SpecChangeText` | The whole new text of one file that a change writes, with its absolute path |
| [`data/model/section/`](data/model/section/) | `PageSection` | One section of an entity page: its heading and its body lines |
| [`mockup/`](mockup/) | `ScreenState`, `Mockup`, `MockupResult`, `MockupRender`, `MockupPrivacy`, `PrivacyFinding` | One row of the States section of a screen page, one mock-up to draw, the result of one run on it, what the browser saw of its file, the privacy catalogue, and one real-looking datum a scan found |
| [`wording/`](wording/) | `WordingCatalog` | The `spec-wording` section of `app.yaml`: the words and headings the wording and measure checks read |
| [`capture/`](capture/) | `CaptureCapabilities`, `CaptureRequest`, `CaptureResult` | What one capture tool photographs, one screen state to photograph with its device, theme, clock and output, and the PNG a capture wrote with its size, digest and browser |
| [`screenshot/`](screenshot/) | `Screenshot`, `ScreenshotManifest`, `ScreenshotEntry`, `ScreenshotResult` | One PNG to take from a mock-up, the `gui-manifest.json` that lists every screenshot with its digest and its sources, one row of it, and the outcome of one run on one screenshot |

The enums of the contradiction folder, `ContradictionStatus` and `ContradictionValueKind`, are in [`contradiction/enums.py`](contradiction/enums.py). The enum of the template folder, `SpecTemplateKind`, is in [`template/enums.py`](template/enums.py), the enum of the kind
folder, `SpecOwnerKind`, is in [`kind/enums.py`](kind/enums.py), the enums of the check folder, `SpecCheckName` and `SpecReportFormat`, are in
[`check/enums.py`](check/enums.py), the enums of the clarification folder, `ClarificationAnswer`, `ClarificationCheck` and `ClarificationMode`, are in
[`clarification/enums.py`](clarification/enums.py), the enums of the duplicate folder, `DuplicateKind`, `DuplicateReason` and `DuplicateStatus`, are in
[`duplicate/enums.py`](duplicate/enums.py), and the exceptions of each folder are in its `exception/` folder. The enum of the coverage folder, `SpecCoverageState`, is in [`coverage/enums.py`](coverage/enums.py), and the enum of the retro folder, `RetroRole`, is in [`retro/report/enums.py`](retro/report/enums.py). The enum of the change folder, `SpecChangeState`, is in [`change/enums.py`](change/enums.py). The enums of the impact folder, `SpecCitationKind` and `SpecImpactFormat`, are in [`impact/enums.py`](impact/enums.py). The enums of the capture folder, `CaptureFeature` and `CaptureOrigin`, are in [`capture/enums.py`](capture/enums.py), and the enums of the screenshot folder, `ScreenshotOutcome` and `ScreenshotReportFormat`, are in [`screenshot/enums.py`](screenshot/enums.py). The models deliver
the following specifications:

| Delivers | Specification |
| --- | --- |
| The layout of the template and override folders, with the file each template is read from | [I-T07-01](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) |
| The specification templates, adapted to a developer tool | [D25](../../../../../docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md) |
| Every use case and every flow has its flowchart, so a template of a page holds the flowchart section | [BR-F4-07](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md) |
| The glossary of the specifications: one row per term, with its definition and its aliases | [E-F4-04](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-04-glossary-term.md), [BR-F4-10](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md) |
| The layer rule of the models | [D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) |
| Create a page with its next free ID: the kind, the ID and the request of one page | [UC-F4-02](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md) |
| One page per item, with its ID | [BR-F4-01](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md) |
| The ID of a page, the data of a specification ID | [E-F4-02](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md) |
| The page of a specification, the data it holds | [E-F4-01](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-01-specification-page.md) |
| Check the specifications, and report each breach with its page and its line | [UC-F4-03](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md) |
| Specify existing code from the code: the inventory of one owner, its coverage file and the pages it lacks | [UC-F4-05](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md) |
| Gate the code a change adds: every item it adds is specified, with its file and line | [UC-F4-06](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md) |
| Collect the findings of a retro-spec run: the probable bugs, the unsourced facts, the questions and what remains | [UC-F4-07](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md) |
| The coverage row of one item of the code, and its state | [E-F4-03](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md) |
| A change of the specifications, as items added, modified and removed, merged when its ticket is done | [E-F4-05](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md) |
| Ask rather than change: a semantic check produces a clarification question, with its options and the recommended one first | [E-F4-06](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md) |
| The semantic checks ask, and never change the behaviour of the check | [BR-F4-08](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md) |
| The report of the check: one line per breach, and the exit code | [S-F4-01](../../../../../docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md) |
| List what a change touches: every page, ticket, task, test and file that cites one ID | [UC-F4-10](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md) |
| The capture interface: what a tool photographs, the request it is given and the result it returns | [I-T12-01](../../../../../docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) |
| The screenshot of a mock-up at one device size and one theme, with the fingerprint of its sources | [E-F10-04](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md) |
| A screenshot is redrawn when a specification it comes from changes | [BR-F10-04](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md) |
| Stable screenshots: the fonts, the clock and the data fixed, so that a screenshot taken twice is byte-identical | [REQ-T12-06](../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md) |
| Take the screenshots of the mock-ups, one per state, device and theme | [UC-F10-04](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) |

## 💼 Business logic

- **Every shipped template is identified and versioned.** A template has a kebab-case id and a version, so that a project
  knows which template wrote each page and when it changed, and the id is the name a project uses to override it.
- **Every template writes inside the specifications.** Its `target` is a relative path under the specifications folder,
  and its `file` is a relative path under the folder of `templates.yaml`. A template cannot read or write outside them.
- **Every page the template writes has the sections it must hold.** Its `required-sections` are level-two headings, so a
  page cannot be written without the sections the method asks for ([BR-F4-07](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)).
- **Only the two kinds of the tool are accepted.** A template makes a page of the specifications or a README of a folder,
  as [D25](../../../../../docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md) decides, and no
  ERP-only kind.
- **Every kind of page has one prefix, one template and one place.** A kind of `kinds.yaml` names its ID prefix, its
  template, its icon, the section and the folder its pages go in, and whether its pages belong to a functional capability,
  a technical capability or nobody, so that a page of a kind is always written where its kind says
  ([BR-F4-01](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)).
- **An ID is one text.** Its prefix, its owner when it has one, and its zero-padded number make the text of the ID, such as
  `BR-F4-07`, or `D25` for a kind with no owner, so that the same ID is always written the same way
  ([BR-F4-02](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)).
- **A page request holds one title on one line.** A request names the kind, the owner and the title of one page. A title
  that holds a line break is refused, so that the title fits the first line of the page and of its index row.
- **A page may ask for a variant of its kind's template.** A request may name a variant, `list` for a list view, and
  otherwise the page is written from the kind's own template. A variant that is not a known one is refused, and the
  refusal names the variants that are accepted.
- **A finding names one check and one place.** A finding names the check that found it, one of five names, and the page and
  the line it is about. The page is a relative path with forward slashes that stays inside the specifications folder, and
  the message is one non-empty line, so that a report prints each breach on one line.

- **One citation is one line of one file.** A citation names the kind of the file (a page, a task, a test, a ticket or any
  other file), its path with forward slashes, the line that cites the IDs and the asked IDs cited on that line. A task
  citation also names its task, and no other kind does, so that `hscaffold spec impact` can say which task of a plan
  cites an ID ([UC-F4-10](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md)).
- **Every item of the code has one owner.** An inventory item names its kind (a route, a job, an event, a state, a screen,
  a class, a function or a gap), its name, its file and its line, the pack that found it, and the feature or the ticket
  that owns it, or `unowned`. An owner is `F<n>` or `T<nn>`, so that an item nobody owns is visible
  ([UC-F4-05](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md)).
- **Every item of the code is covered or named as missing.** A coverage row maps one item to the page that covers it, or
  names none. Its state is one of five: `covered`, `empty`, `invalid`, `missing` or `stale`, so that a page that no longer
  exists, or a line that moved, is never taken for coverage ([E-F4-03](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md)).
- **A change cannot add an unspecified item.** The gate reads the item of each route, job, event, state or screen a change
  adds, and refuses it, with its file and line, when no page covers it. Legacy code never blocks a change
  ([UC-F4-06](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md)).
- **Nothing an agent noticed is lost.** A retro-spec report names its owner and its role, a reviewer or a writer, and holds
  up to five lists of notes: probable bugs, unsourced facts, open questions, remaining work and harness problems. Each
  note is one line, so that the findings page of a run lists each one on one line
  ([UC-F4-07](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md)).
- **A clarification question asks, and never changes the behaviour.** A semantic check produces a question with at least
  two options, the recommended one first, and the person's answer is the only effect of the check. The question is a
  warning in the report when there is no terminal, and an answer is applied only with the person's approval
  ([BR-F4-08](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).
- **A clarification edit changes one line, and really changes it.** An edit names the page, the line and the exact text
  before and after, both on one line, and an edit whose after equals its before is refused, so that an option never
  claims a change it does not make ([E-F4-06](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md)).
- **A persona or an entity is used, and is named once.** A check asks about each persona and each entity that no use case and
  no business rule cites, so that a page nobody uses is seen ([BR-F4-13](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-13-every-persona-and-every-entity-is-used.md),
  [UC-F4-12](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md)).
- **Two pages that may describe one thing are asked about, never merged.** A duplicate pair names two persona pages or two
  entity pages, the reasons they look alike and what they share. Its status is `possible` until the person judges it, so that
  two pages are never taken for one thing, nor for two, without a decision ([BR-F4-14](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md)).
- **A drawn fact names the section it belongs to.** A fact drawn from the code is one line for one section of a page, and
  may name the ID that states it, so that a reviewer can check it against its source
  ([UC-F4-05](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md)).

- **A change names what it adds, modifies and removes.** A proposal names its roadmap ticket, such as `T3.37`, and lists the
  pages it adds, the pages it modifies and the IDs it withdraws. It must change something, and no ID may be listed twice, so
  that each page is changed once ([E-F4-05](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md)).
- **An item is one whole page.** An item names an ID and holds the whole new text of its page. The first line of that text
  is the heading of the same ID, `# <icon> <id> <title>`, so that the page written from the change is filed under its own ID.
- **A proposal is open until it is merged or archived.** Its state is `open`, `merged` or `archived`. Its merge date is set
  when it is merged or archived and unset while it is open, so that the state and the date never disagree
  ([E-F4-05](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md)).
- **A contradiction asks, and never decides.** A contradiction names two statements, each by its page and its line, with
  the finding on one line and at least two options, the recommended one first. The finding stays a question for the person,
  and the check never settles it ([BR-F4-08](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).

- **A glossary term names one word, once.** A term is one line of one word or phrase, with a definition and aliases that
  differ from the term and from each other, ignoring case, so that a page names a thing one way
  ([E-F4-04](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-04-glossary-term.md), [BR-F4-10](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md)).- **A capture photographs only what its tool declares.** A tool states in its capabilities the kinds of interface, the engines,
  the origins and the optional features it supports, and `CaptureCapabilities.fits` answers whether it can photograph one
  kind, one engine and one origin. An interface it does not list is refused rather than guessed at
  ([I-T12-01](../../../../../docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md)).
- **A screenshot is stable.** A capture request fixes the device, the theme, the locale, the time zone and the clock, so that
  the same screen state gives the same bytes on the same system, and a screenshot changes only when its screen does
  ([REQ-T12-06](../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)).
- **A screenshot is judged by its sources.** Each row of the manifest records the digest of the sources a screenshot was taken
  from, so a screenshot whose specification changed is redrawn, and never kept by mistake
  ([BR-F10-04](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md),
  [E-F10-04](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md)).
- **A missing screenshot is named.** Each run reports one outcome per screenshot, `written`, `kept`, `failed` or `not-captured`,
  so a screenshot that could not be taken is listed, never silently absent
  ([UC-F10-04](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md)).
- **Screenshots show fictional data only.** The models hold no personal data. [`BrowserCapture`](../../../module/spec/capture/browser/browser.py) refuses a page
  that holds real-looking personal data and writes no file, as [I-T12-01](../../../../../docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) says.

## ⚙️ How it works

```mermaid
flowchart LR
    yaml[templates.yaml entry] --> model[SpecTemplate]
    model --> id{id is kebab-case?}
    model --> paths{file and target are relative?}
    model --> kind{kind is page or readme?}
    model --> sections{required-sections are ## headings?}
    id -- no --> err[SE exception naming the field]
    paths -- no --> err
    kind -- no --> err
    sections -- no --> err
    id -- yes --> ok[Frozen SpecTemplate]
    paths -- yes --> ok
    kind -- yes --> ok
    sections -- yes --> ok
```

### The template entry

1. **The entry is read.** A `templates.yaml` lists one entry per template. Each entry is passed to `SpecTemplate`, whose
   fields are `id`, `version`, `kind`, `file`, `target` and `required-sections` (read by its alias), in
   [`template.py`](template/template.py). Any other key is refused, because the model forbids extra keys.
2. **The id and the version are checked.** `validate_id` strips the id and matches it against `ID_PATTERN`, a lower-case
   kebab-case string. `validate_version` strips the version and refuses an empty one. Each raises its own exception,
   `SESpecTemplateInvalidId` or `SESpecTemplateInvalidVersion`, with the value it got and what it must be.
3. **The kind is checked.** `validate_kind` accepts a `SpecTemplateKind` as it is, or one of its values, `page` or
   `readme`, from [`enums.py`](template/enums.py). Any other value raises `SESpecTemplateInvalidKind`, which lists
   the allowed values.
4. **The paths are checked.** `validate_file` and `validate_target` call the same helper, which refuses a path that is
   empty, holds a backslash, is absolute, starts with a drive letter, or has an empty, `.` or `..` segment. Such a path
   raises `SESpecTemplateInvalidFile` or `SESpecTemplateInvalidTarget`.
5. **The required sections are checked.** `validate_required_sections` turns a missing value into an empty list, and
   refuses anything that is no list or holds an item that does not start with `## `, with
   `SESpecTemplateInvalidRequiredSections`.
6. **The model is frozen.** Once every field is valid, the `SpecTemplate` is frozen, so that the rest of the engine reads
   the same entry from every place that uses it.

### The wording catalogue

The section `spec-wording` of `app.yaml` is read by `WordingCatalog`, which refuses a word list that names a word twice. Its
fields are in [`wording/`](wording/README.md).

```mermaid
flowchart LR
    yaml[spec-wording section] --> wording[WordingCatalog]
    wording --> ok{word lists distinct?}
    ok -- no --> err[SE exception naming the field]
    ok -- yes --> frozen[Frozen WordingCatalog]
```

### The kinds, the IDs and the page requests

```mermaid
flowchart LR
    kinds[kinds.yaml entry] --> kind[SpecKind]
    kind --> ksec{prefix, template, icon, section are valid?}
    kind --> kown{folder agrees with the owner kind?}
    req[spec new arguments] --> request[SpecPageRequest]
    request --> rkind{kind is text, lower-cased?}
    request --> rtitle{title is one line?}
    request --> rvariant{variant is a known one, or none?}
    id[prefix, owner, number] --> sid[SpecId]
    sid --> text[The text: BR-F4-07, or D25 with no owner]
```

1. **The kind is read.** [`SpecKind`](kind/kind.py) is one entry of `kinds.yaml`, with the fields `code`, `prefix`,
   `template`, `icon`, `section`, `folder`, `owner` and `digits`. `code` is a lower-case word, `prefix` an upper-case word,
   and `template` a kebab-case id. `digits` is between `1` and `4`. A `folder` is refused when the owner is `none` and
   required otherwise, which `validate_owner_folder` checks across the fields. The kind of owner is a
   [`SpecOwnerKind`](kind/enums.py): `functional`, `technical` or `none`. Each refusal raises an `SESpecKind...`
   exception that names the field.
2. **The ID is built.** [`SpecId`](id/id.py) holds a prefix, an optional owner, a number of at least `1` and a `digits`
   width. Its `text` joins the parts with dashes, and an ID with no owner has none, as `D25`. Its `slug` is the text in
   lower case, which the file name of a page uses.
3. **The request is read.** [`SpecPageRequest`](page/request.py) takes `kind`, `owner`, `title` and `variant`. The kind is stripped
   and lower-cased, the owner stripped and upper-cased, and an empty owner becomes `None`. A title is stripped and refused
   when it is empty or holds a carriage return or a line feed. The variant is `None` for the kind's own template, and
   otherwise a [`SpecPageVariant`](page/enums.py) given as a member or as its exact value, so `list` is the only one
   today. A value that is no variant, or is not a string, is refused with `SESpecPageRequestInvalidVariant`, which names
   the accepted values. Each refusal raises an `SESpecPageRequest...` exception.

The models do not check the owner against the catalogue: [`module/spec/`](../../../module/spec/README.md) does, because it
knows the folders on disk.

### The finding of a check

```mermaid
flowchart LR
    check[A structural check] --> finding[SpecFinding]
    finding --> page{page is a relative path with /?}
    finding --> line{line is an integer of at least 1?}
    finding --> name{check is one of the five names?}
    finding --> text{message is one line?}
    page -- no --> err[SE exception naming the field]
    line -- no --> err
    name -- no --> err
    text -- no --> err
    page -- yes --> ok[Frozen SpecFinding]
    line -- yes --> ok
    name -- yes --> ok
    text -- yes --> ok
```

1. **The finding is read.** [`SpecFinding`](check/finding/finding.py) takes `page`, `line`, `check` and `message`, and its
   model is frozen and forbids extra keys. Its `page` is a relative path below the specifications folder, with forward
   slashes, and it is refused when it is empty, absolute, holds a drive letter, a backslash or an empty, `.` or `..` segment,
   with `SESpecFindingInvalidPage`.
2. **The line is checked.** `line` is an integer of at least `LINE_MIN`, which is `1`. A boolean is refused, because Python
   reads it as an integer, with `SESpecFindingInvalidLine`.
3. **The check is checked.** `check` is a [`SpecCheckName`](check/enums.py) or its value: `sections`, `ids`, `links`,
   `navigation` or `flowcharts`. Any other value raises `SESpecFindingInvalidCheck`, which lists the allowed values.
4. **The message is checked.** `message` is stripped and refused when it is empty or holds a line break, with
   `SESpecFindingInvalidMessage`.

### The clarification question

```mermaid
flowchart LR
    finding[ClarificationFinding] --> option[ClarificationOption, two or more]
    option -. optional .-> edit[ClarificationEdit]
    question[ClarificationQuestion] -.->|extends| finding
    question --> answer{"answer: option number, keep or skip"}
    answer --> closed{is_closed?}
    closed -- no --> open[Still asked to the person]
    closed -- yes --> done[Closed, nothing left to do]
```

1. **The edit is read.** [`ClarificationEdit`](clarification/edit/edit.py) takes `page`, `line`, `before` and `after`. The
   page is a relative path below the specifications folder, the line is an integer from `LINE_MIN`, which is `1`, and
   `before` and `after` are single lines of text, kept as they are. An edit whose `after` equals its `before` is refused
   with `SEClarificationEditUnchanged`.
2. **The option is read.** [`ClarificationOption`](clarification/option/option.py) takes a `label`, an optional `reason`,
   an optional `edit` and `free`. A `free` option, where the person writes the new text of the line, carries no `edit`,
   which `validate_free_without_edit` checks across the fields with `SEClarificationOptionFreeWithEdit`. The option may also
   name `more_edits`, the further edits approved with its `edit`, as a list of `ClarificationEdit`s on other lines or pages,
   written `more-edits` in a file ([E-F4-06](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md)). A list of further edits with no
   `edit` is refused with `SEClarificationOptionMoreWithoutEdit`, and a value that is no list of edits, or holds a bad item,
   with `SEClarificationOptionInvalidMoreEdits`. **A dump leaves `more-edits` out when the list is empty**, so that an option
   with no further edits is written with the same keys as before the field existed.
3. **The finding is read.** [`ClarificationFinding`](clarification/finding/finding.py) takes the `check`, a
   [`ClarificationCheck`](clarification/enums.py), the `page`, the `line`, the `finding` in one line, and the `options`. It
   holds at least `OPTIONS_MIN`, which is `2`, options, and its `recommended` is always `RECOMMENDED`, which is `1`, the
   first option.
4. **The question is read.** [`ClarificationQuestion`](clarification/question/question.py) is a finding with an `id` of the
   form `Q-` and at least three digits, a `mode` (`asked` or `warning`, from [`ClarificationMode`](clarification/enums.py)),
   a `text_digest` of the line concerned, and an optional `answer`, `answered_at` and `applied`. The `answer` is a number
   from 1, `keep` or `skip`, and it must be complete and within the options, and only a number can be applied. The time
   of the answer is timezone-aware and stored in UTC. A question is changed only by a copy: `answered()` gives a copy
   holding an answer, and `warned()` a copy whose mode is `warning`, when there is no terminal.
5. **When a question is closed.** `is_closed` is true when the answer is `keep`, when the edit is applied, or when the
   chosen option changes nothing, which is an option with no `edit` that is not `free`. Otherwise the question stays open.
6. **When two questions are the same.** The `key` of a question is its check, its page, its finding and the digest of its
   text, with the line left out, so that a question whose line moved is still the same question.
7. **The usage and duplicate checks ask too.** The `usage` check asks about a persona or an entity that no use case and no
   business rule cites ([UC-F4-12](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md)),
   and the `duplicate` check about two pages that look like one thing, as [the duplicate pair](#the-duplicate-pair) records.
   Both produce a question of the same kind, with its page and its line, so that the person decides.

### The duplicate pair

```mermaid
flowchart LR
    pair[DuplicatePair] --> kind{kind is entity or persona?}
    pair --> pages{first and second are two pages?}
    pair --> ids{first_id and second_id are IDs?}
    pair --> reasons{reasons: one or more, each once?}
    pair --> status{status is cleared, confirmed or possible?}
    kind -- no --> err[SE exception naming the field]
    pages -- no --> err
    ids -- no --> err
    reasons -- no --> err
    status -- no --> err
    kind -- yes --> ok[Frozen DuplicatePair]
    pages -- yes --> ok
    ids -- yes --> ok
    reasons -- yes --> ok
    status -- yes --> ok
```

1. **The pair is read.** [`DuplicatePair`](duplicate/pair/pair.py) takes `kind`, `first`, `second`, `first_id`, `second_id`,
   `reasons`, `shared` and `status`. In a file the keys are their hyphenated aliases, such as `first-id`. The model is frozen
   and forbids extra keys.
2. **The kind and the status are checked.** `kind` is a [`DuplicateKind`](duplicate/enums.py), `entity` or `persona`. `status`
   is a [`DuplicateStatus`](duplicate/enums.py), `cleared`, `confirmed` or `possible`, and `None` becomes `possible`, a pair
   not judged yet. Each refusal raises `SEDuplicatePairInvalidKind` or `SEDuplicatePairInvalidStatus`, which lists the values.
3. **The pages and the IDs are checked.** `first` and `second` are relative paths with forward slashes below the specifications
   folder, and `first_id` and `second_id` are IDs such as `E-F4-06`, which [BR-F4-02](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)
   keeps fixed. A pair is refused with `SEDuplicatePairSamePage` when both sides are one page or one ID.
4. **The reasons and the shared names are checked.** `reasons` holds at least one [`DuplicateReason`](duplicate/enums.py),
   `alias`, `fields`, `name` or `use-cases`, each once. `shared` lists the field names or use case IDs the two pages share, one
   per item, and is empty by default.
5. **A pair is changed by a copy.** `with_status()` gives a new, validated pair with another status and the rest unchanged, so
   that the state of a pair is never changed in place.

### The change proposal

```mermaid
flowchart LR
    item[SpecChangeItem] --> id{id is an ID and text starts with its heading?}
    id -- no --> err[SE exception naming the field]
    id -- yes --> ok[Frozen SpecChangeItem]
    proposal[SpecChangeProposal] --> ticket{ticket is T and a number?}
    ticket -- no --> err
    ticket -- yes --> any{at least one added, modified or removed item?}
    any -- no --> err
    any -- yes --> once{each ID listed once?}
    once -- no --> err
    once -- yes --> dated{merged_at set exactly when not open?}
    dated -- no --> err
    dated -- yes --> ok2[Frozen SpecChangeProposal]
    contradiction[SpecChangeContradiction] --> opts{at least two options?}
    opts -- no --> err
    opts -- yes --> ok3[Frozen SpecChangeContradiction]
```

1. **The item is read.** [`SpecChangeItem`](change/item/item.py) takes an `id` and the whole `text` of its page. The ID
   matches `ID_PATTERN`, such as `BR-F4-12` or `D47`, with `SESpecChangeItemInvalidId` when it does not. The text must be
   non-empty, with `SESpecChangeItemInvalidText`, and its first line must read `# <icon> <id> <title>` for that same ID,
   with `SESpecChangeItemNoHeading`. The `heading` and the `title` are read from the text.
2. **The proposal is read.** [`SpecChangeProposal`](change/proposal/proposal.py) takes the `ticket`, the lists `added`,
   `modified` and `removed`, the `state`, the `merged_at` date and the `base`. The ticket matches `TICKET_PATTERN`, a
   roadmap ticket such as `T3.37`, with `SESpecChangeProposalInvalidTicket`. Each list defaults to empty, and a list of
   items holds [`SpecChangeItem`](change/item/item.py) values. The `state` defaults to `open`, and is one of
   [`SpecChangeState`](change/enums.py): `open`, `merged` or `archived`. The `base` maps each ID to the digest of the page
   the change was written against, and neither a key nor a digest may be empty.
3. **The proposal is checked across its fields.** `validate_change` refuses a proposal with no item in its three lists,
   with `SESpecChangeProposalNoItem`, and one that lists an ID twice, with `SESpecChangeProposalDuplicateId`, which names
   the duplicates. It also refuses a `merged_at` that is unset when the state is `merged` or `archived`, or set while it
   is `open`, with `SESpecChangeProposalInvalidMergedAt`.
4. **The contradiction is read.** [`SpecChangeContradiction`](change/contradiction/contradiction.py) takes the `page` and
   the `line` of the first statement, the `other_page` and the `other_line` of the other one, the `finding` and the
   `options`. Each line is an integer from `LINE_MIN`, which is `1`, and `OTHER_LINE_MIN`, also `1`. The `finding` is one
   line, with no carriage return or line feed, and the `options` hold at least `OPTIONS_MIN`, which is `2`, non-empty
   strings, the first one recommended. Each refusal raises its own `SESpecChangeContradiction...` exception.

### The fields

Every model forbids extra keys, is frozen, and validates its defaults.

| Model | Field | Rule | Default |
| --- | --- | --- | --- |
| `SpecTemplate` | `id` | Kebab-case, stripped | none, required |
| | `version` | A non-empty string, stripped | none, required |
| | `kind` | `page` or `readme` (`SpecTemplateKind`) | none, required |
| | `file` | A relative path below the folder of `templates.yaml`: no backslash, drive letter or empty, `.` or `..` segment | none, required |
| | `target` | The same rule, below the specifications folder | none, required |
| | `required-sections` | A list of level-two headings, each starting with `## ` | empty list |
| `SpecKind` | `code` | A lower-case word, stripped | none, required |
| | `prefix` | An upper-case word, stripped | none, required |
| | `template` | A kebab-case template ID | none, required |
| | `icon` | A non-empty string | none, required |
| | `section` | A relative path below the specifications folder | none, required |
| | `folder` | A kebab-case folder name, absent when the owner is `none` and present otherwise | `None` |
| | `owner` | `functional`, `technical` or `none` (`SpecOwnerKind`) | none, required |
| | `digits` | An integer from 1 to 4 | `2` |
| `SpecId` | `prefix` | An upper-case word | none, required |
| | `owner` | `F` and a number not starting with zero, or `T` and two digits, such as `F4` or `T07` | `None` |
| | `number` | An integer of at least 1 | none, required |
| | `digits` | An integer from 1 to 4, the width the number is zero-padded to | `2` |
| `SpecPageRequest` | `kind` | A non-empty string, stripped and lower-cased | none, required |
| | `owner` | A string, stripped and upper-cased | `None` |
| | `title` | A non-empty string on one line, stripped | none, required |
| | `variant` | `list`, one of the `SpecPageVariant` values, or none for the kind's own template | `None` |
| `SpecFinding` | `page` | A relative path below the specifications folder, with forward slashes | none, required |
| | `line` | An integer from 1 | none, required |
| | `check` | `sections`, `ids`, `links`, `navigation` or `flowcharts` (`SpecCheckName`) | none, required |
| | `message` | A non-empty string on one line, stripped | none, required |
| `SpecCitation` | `kind` | `file`, `page`, `task`, `test` or `ticket` (`SpecCitationKind`) | none, required |
| | `path` | A relative path below the project root, with forward slashes | none, required |
| | `line` | An integer from 1, not a boolean | none, required |
| | `ids` | A non-empty list of non-empty strings, stripped, in the order given | none, required |
| | `task` | A non-empty string, stripped; required for a task and refused otherwise | `None` |
| `SpecInventoryItem` | `kind` | A `CodeItemKind`: `class`, `event`, `function`, `gap`, `job`, `route`, `screen` or `state` | none, required |
| | `name` | A non-empty string, stripped | none, required |
| | `file` | A relative path below the repository, with forward slashes | none, required |
| | `line` | An integer from 1, not a boolean | none, required |
| | `citations` | A list of non-empty strings, stripped | empty list |
| | `owner` | `unowned`, or `F<n>` or `T<nn>` | `unowned` |
| | `pack` | A non-empty string, stripped | none, required |
| `SpecCoverageRow` | `kind` | A `CodeItemKind` | none, required |
| | `item` | A non-empty string, stripped | none, required |
| | `file` | A relative path below the repository, with forward slashes | none, required |
| | `evidence_line` | An integer from 1, not a boolean | none, required |
| | `covered_by` | A string, stripped; `None` gives the empty string | empty string |
| | `row_line` | An integer from 1, not a boolean | none, required |
| `SpecCoverageFinding` | `file` | A relative path below the repository, with forward slashes | none, required |
| | `line` | An integer from 1, not a boolean; `None` gives 1 | `1` |
| | `state` | `covered`, `empty`, `invalid`, `missing` or `stale` (`SpecCoverageState`) | none, required |
| | `kind` | A `CodeItemKind` | none, required |
| | `item` | A non-empty string, stripped | none, required |
| | `reason` | A non-empty string, stripped | none, required |
| `RetroNote` | `source` | A non-empty string, stripped | none, required |
| | `text` | A non-empty string, its line breaks folded to one space | none, required |
| `RetroReport` | `owner` | `F<n>`, `T<nn>` or `unowned` | none, required |
| | `role` | `reviewer` or `writer` (`RetroRole`) | none, required |
| | `probable-bugs`, `unsourced-facts`, `open-questions`, `remaining`, `harness-problems` | A list of notes, or absent | `None` |
| `DrawnFact` | `section` | A non-empty string, stripped, without the hashes | none, required |
| | `text` | A non-empty string, its line breaks folded to one space | none, required |
| | `source` | A non-empty string, stripped, or absent | `None` |
| `ClarificationEdit` | `page` | A relative path below the specifications folder, with forward slashes | none, required |
| | `line` | An integer from 1 | none, required |
| | `before` | A single line of text, kept as it is | none, required |
| | `after` | A string without a carriage return, kept as it is, and different from `before` | none, required |
| `ClarificationOption` | `label` | A non-empty string on one line, stripped | none, required |
| | `reason` | Absent, or a non-empty string on one line, stripped | `None` |
| | `edit` | Absent, a `ClarificationEdit` or a mapping of one | `None` |
| | `free` | A boolean, `None` becoming `False` | `False` |
| | `more_edits` | A list of `ClarificationEdit`, or of mappings of them, written with the `edit`; left out of a dump when empty | empty list |
| `ClarificationFinding` | `check` | `wording`, `glossary`, `drift`, `contradiction`, `measure`, `data-model`, `duplicate` or `usage` (`ClarificationCheck`) | none, required |
| | `page` | A relative path below the specifications folder, with forward slashes | none, required |
| | `line` | An integer from 1 | none, required |
| | `finding` | A non-empty string on one line, stripped | none, required |
| | `options` | At least 2 options, each a `ClarificationOption` or a mapping of one | none, required |
| | `recommended` | Always 1, the first option; `None` becomes 1 | `1` |
| `ClarificationQuestion` | `id` | `Q-` and at least three digits | none, required |
| | `mode` | `asked` or `warning` (`ClarificationMode`) | none, required |
| | `text_digest` | `sha256:` and 64 lower-case hexadecimal digits | none, required |
| | `answer` | Absent, a number from 1, `keep` or `skip` (`ClarificationAnswer`) | `None` |
| | `answered_at` | Absent, or timezone-aware and stored in UTC | `None` |
| | `applied` | A boolean, `None` becoming `False` | `False` |
| `DuplicatePair` | `kind` | `entity` or `persona` (`DuplicateKind`) | none, required |
| | `first` | A relative path below the specifications folder, with forward slashes | none, required |
| | `second` | A relative path below the specifications folder, with forward slashes, other than `first` | none, required |
| | `first_id` | An ID such as `E-F4-06` | none, required |
| | `second_id` | An ID such as `E-F4-06`, other than `first_id` | none, required |
| | `reasons` | A non-empty list, each once, of `alias`, `fields`, `name` or `use-cases` (`DuplicateReason`) | none, required |
| | `shared` | A list of non-empty names on one line, stripped | empty list |
| | `status` | `cleared`, `confirmed` or `possible` (`DuplicateStatus`) | `possible` |
| `SpecChangeProposal` | `ticket` | A roadmap ticket ID such as `T3.37` | none, required |
| | `added` | A list of `SpecChangeItem`, the new pages | empty list |
| | `modified` | A list of `SpecChangeItem`, the existing pages with their new text | empty list |
| | `removed` | A list of IDs, the withdrawn pages | empty list |
| | `state` | `open`, `merged` or `archived` (`SpecChangeState`) | `open` |
| | `merged_at` | A date, set when merged or archived and unset while open | `None` |
| | `base` | A mapping from each ID to the non-empty digest of its page | empty mapping |
| `SpecChangeItem` | `id` | An ID such as `BR-F4-12` or `D47` | none, required |
| | `text` | A non-empty string whose first line is `# <icon> <id> <title>` | none, required |
| `SpecChangeContradiction` | `page` | A non-empty string, stripped | none, required |
| | `line` | An integer from 1, not a boolean | none, required |
| | `other_page` | A non-empty string, stripped | none, required |
| | `other_line` | An integer from 1, not a boolean | none, required |
| | `finding` | A non-empty string on one line, stripped | none, required |
| | `options` | At least 2 non-empty strings, the first one recommended | none, required |

`SpecId` has two read-only properties: `text`, such as `BR-F4-07`, or `D25` with no owner, and `slug`, its lower case.

### The exceptions

Each model has one file of exceptions in the `exception/` folder beside it. Its first class is the base,
`SEInvalid<Model>Exception`, which derives from `SEInvalidModelException`. Every other class is named
`SE<Model>Invalid<Field>` and is raised by the validator of that field. `SESpecKindInvalidFolder` is also raised by
the cross-field check of the folder and the owner.

| Model | Base and field exceptions |
| --- | --- |
| `SpecTemplate` | [`SEInvalidSpecTemplateException`](template/exception/spec_template_exceptions.py) and `SESpecTemplateInvalidFile`, `SESpecTemplateInvalidId`, `SESpecTemplateInvalidKind`, `SESpecTemplateInvalidRequiredSections`, `SESpecTemplateInvalidTarget`, `SESpecTemplateInvalidVersion` |
| `SpecKind` | [`SEInvalidSpecKindException`](kind/exception/spec_kind_exceptions.py) and `SESpecKindInvalidCode`, `SESpecKindInvalidDigits`, `SESpecKindInvalidFolder`, `SESpecKindInvalidIcon`, `SESpecKindInvalidOwner`, `SESpecKindInvalidPrefix`, `SESpecKindInvalidSection`, `SESpecKindInvalidTemplate` |
| `SpecId` | [`SEInvalidSpecIdException`](id/exception/spec_id_exceptions.py) and `SESpecIdInvalidDigits`, `SESpecIdInvalidNumber`, `SESpecIdInvalidOwner`, `SESpecIdInvalidPrefix` |
| `SpecPageRequest` | [`SEInvalidSpecPageRequestException`](page/exception/spec_page_request_exceptions.py) and `SESpecPageRequestInvalidKind`, `SESpecPageRequestInvalidOwner`, `SESpecPageRequestInvalidTitle`, `SESpecPageRequestInvalidVariant` |
| `SpecFinding` | [`SEInvalidSpecFindingException`](check/finding/exception/spec_finding_exceptions.py) and `SESpecFindingInvalidCheck`, `SESpecFindingInvalidLine`, `SESpecFindingInvalidMessage`, `SESpecFindingInvalidPage` |
| `SpecCitation` | [`SEInvalidSpecCitationException`](impact/citation/exception/spec_citation_exceptions.py) and `SESpecCitationInvalidIds`, `SESpecCitationInvalidKind`, `SESpecCitationInvalidLine`, `SESpecCitationInvalidPath`, `SESpecCitationInvalidTask` |
| `SpecInventoryItem` | [`SEInvalidSpecInventoryItemException`](inventory/item/exception/spec_inventory_item_exceptions.py) and `SESpecInventoryItemInvalidCitations`, `SESpecInventoryItemInvalidFile`, `SESpecInventoryItemInvalidKind`, `SESpecInventoryItemInvalidLine`, `SESpecInventoryItemInvalidName`, `SESpecInventoryItemInvalidOwner`, `SESpecInventoryItemInvalidPack` |
| `SpecCoverageRow` | [`SEInvalidSpecCoverageRowException`](coverage/row/exception/spec_coverage_row_exceptions.py) and `SESpecCoverageRowInvalidCoveredBy`, `SESpecCoverageRowInvalidEvidenceLine`, `SESpecCoverageRowInvalidFile`, `SESpecCoverageRowInvalidItem`, `SESpecCoverageRowInvalidKind`, `SESpecCoverageRowInvalidRowLine` |
| `SpecCoverageFinding` | [`SEInvalidSpecCoverageFindingException`](coverage/finding/exception/spec_coverage_finding_exceptions.py) and `SESpecCoverageFindingInvalidFile`, `SESpecCoverageFindingInvalidItem`, `SESpecCoverageFindingInvalidKind`, `SESpecCoverageFindingInvalidLine`, `SESpecCoverageFindingInvalidReason`, `SESpecCoverageFindingInvalidState` |
| `RetroNote` | [`SEInvalidRetroNoteException`](retro/note/exception/retro_note_exceptions.py) and `SERetroNoteInvalidSource`, `SERetroNoteInvalidText` |
| `RetroReport` | [`SEInvalidRetroReportException`](retro/report/exception/retro_report_exceptions.py) and `SERetroReportInvalidNotes`, `SERetroReportInvalidOwner`, `SERetroReportInvalidRole` |
| `DrawnFact` | [`SEInvalidDrawnFactException`](drawing/fact/exception/drawn_fact_exceptions.py) and `SEDrawnFactInvalidSection`, `SEDrawnFactInvalidSource`, `SEDrawnFactInvalidText` |
| `ClarificationEdit` | [`SEInvalidClarificationEditException`](clarification/edit/exception/clarification_edit_exceptions.py) and `SEClarificationEditInvalidAfter`, `SEClarificationEditInvalidBefore`, `SEClarificationEditInvalidLine`, `SEClarificationEditInvalidPage`, `SEClarificationEditUnchanged` |
| `ClarificationOption` | [`SEInvalidClarificationOptionException`](clarification/option/exception/clarification_option_exceptions.py) and `SEClarificationOptionFreeWithEdit`, `SEClarificationOptionInvalidEdit`, `SEClarificationOptionInvalidFree`, `SEClarificationOptionInvalidLabel`, `SEClarificationOptionInvalidMoreEdits`, `SEClarificationOptionInvalidReason`, `SEClarificationOptionMoreWithoutEdit` |
| `ClarificationFinding` | [`SEInvalidClarificationFindingException`](clarification/finding/exception/clarification_finding_exceptions.py) and `SEClarificationFindingInvalidCheck`, `SEClarificationFindingInvalidFinding`, `SEClarificationFindingInvalidLine`, `SEClarificationFindingInvalidOptions`, `SEClarificationFindingInvalidPage`, `SEClarificationFindingInvalidRecommended` |
| `ClarificationQuestion` | [`SEInvalidClarificationQuestionException`](clarification/question/exception/clarification_question_exceptions.py) and `SEClarificationQuestionAnswerIncomplete`, `SEClarificationQuestionInvalidAnswer`, `SEClarificationQuestionInvalidAnsweredAt`, `SEClarificationQuestionInvalidApplied`, `SEClarificationQuestionInvalidId`, `SEClarificationQuestionInvalidMode`, `SEClarificationQuestionInvalidTextDigest` |
| `DuplicatePair` | [`SEInvalidDuplicatePairException`](duplicate/pair/exception/duplicate_pair_exceptions.py) and `SEDuplicatePairInvalidFirst`, `SEDuplicatePairInvalidFirstId`, `SEDuplicatePairInvalidKind`, `SEDuplicatePairInvalidReasons`, `SEDuplicatePairInvalidSecond`, `SEDuplicatePairInvalidSecondId`, `SEDuplicatePairInvalidShared`, `SEDuplicatePairInvalidStatus`, `SEDuplicatePairSamePage` |

### The citation

```mermaid
flowchart LR
    cite[Line of a file that cites IDs] --> citation[SpecCitation]
    citation --> kind{kind is file, page, task, test or ticket?}
    citation --> path{path is relative with forward slashes?}
    citation --> line{line is an integer of at least 1?}
    citation --> ids{ids is a non-empty list of IDs?}
    citation --> task{task is set only for a task?}
    kind -- no --> err[SE exception naming the field]
    path -- no --> err
    line -- no --> err
    ids -- no --> err
    task -- no --> err
    kind -- yes --> ok[Frozen SpecCitation]
    path -- yes --> ok
    line -- yes --> ok
    ids -- yes --> ok
    task -- yes --> ok
```

1. **The citation is read.** [`SpecCitation`](impact/citation/citation.py) takes `kind`, `path`, `line`, `ids` and an
   optional `task`, and it is frozen and forbids extra keys. Its `kind` is a [`SpecCitationKind`](impact/enums.py) or its
   value, and any other value raises `SESpecCitationInvalidKind`.
2. **The path is checked.** `path` is stripped and refused when it is empty, absolute, holds a backslash, a drive letter or
   an empty, `.` or `..` segment, with `SESpecCitationInvalidPath`. It is a path relative to the project root.
3. **The line and the IDs are checked.** `line` is an integer of at least `LINE_MIN`, which is `1`, and a boolean is refused
   with `SESpecCitationInvalidLine`. `ids` is a non-empty list in the order given, and each item is stripped and must not be
   empty, with `SESpecCitationInvalidIds`.
4. **The task is checked.** `task` is absent or a non-empty string. Across the fields, `validate_task_kind` requires `task`
   when the kind is `task`, and refuses it for any other kind, with `SESpecCitationInvalidTask`.

### The inventory and the coverage

```mermaid
flowchart LR
    code[Item found by a pack scanner] --> item[SpecInventoryItem]
    item --> ikind{kind is a code item kind?}
    item --> ifile{file is a relative path with slashes?}
    item --> iowner{owner is F, T or unowned?}
    row[Row of the coverage file] --> crow[SpecCoverageRow]
    crow --> ckind{kind and evidence line are valid?}
    finding[Problem found in the file] --> sfinding[SpecCoverageFinding]
    sfinding --> state{state is one of the five states?}
    ikind -- no --> err[SE exception naming the field]
    ifile -- no --> err
    iowner -- no --> err
    ckind -- no --> err
    state -- no --> err
    ikind -- yes --> ok[Frozen model]
    ifile -- yes --> ok
    iowner -- yes --> ok
    ckind -- yes --> ok
    state -- yes --> ok
```

1. **The item is read.** [`SpecInventoryItem`](inventory/item/item.py) takes `kind`, `name`, `file`, `line`, `citations`,
   `owner` and `pack`. Its `name` and `pack` are stripped and refused when empty, its `file` is refused when absolute, when
   it holds a backslash, a drive letter or a `..` segment, and its `line` must be an integer of at least `LINE_MIN`, and not
   a boolean. Its `owner` is `unowned` when it is absent, and otherwise `F<n>` or `T<nn>`, from `OWNER_PATTERN`.
2. **The row is read.** [`SpecCoverageRow`](coverage/row/row.py) names the kind, the item, its file and its evidence line,
   the page that covers it (`covered_by`, empty when none does) and the line of the row in the coverage file. Its checks
   are those of the item, and a `covered_by` that is not text is refused.
3. **The finding is read.** [`SpecCoverageFinding`](coverage/finding/finding.py) is one problem in the coverage file. Its
   `state` is a [`SpecCoverageState`](coverage/enums.py), and its `reason` says why the row is in that state. A `line`
   that is absent is `1`.

### The retro-spec report

```mermaid
flowchart LR
    agent[Retro-spec agent] --> report[RetroReport]
    report --> owner{owner is F, T or unowned?}
    report --> role{role is reviewer or writer?}
    report --> lists{each list is absent or a list of notes?}
    lists --> note[RetroNote]
    note --> text{text is one non-empty line?}
    owner -- no --> err[SE exception naming the field]
    role -- no --> err
    lists -- no --> err
    text -- no --> err
```

1. **The note is read.** [`RetroNote`](retro/note/note.py) takes a `source`, the item or the page concerned, and a `text`.
   Its `text` folds every line break to one space, so that the note fits on one line of the findings page.
2. **The report is read.** [`RetroReport`](retro/report/report.py) takes the `owner`, the `role` and five lists of notes:
   `probable-bugs`, `unsourced-facts`, `open-questions`, `remaining` and `harness-problems`, read by their aliases.
   A list that is not reported is `None`, so that a report says what it saw and nothing more.

### The drawn fact

```mermaid
flowchart LR
    code[Fact read from the code] --> fact[DrawnFact]
    fact --> section{section is a non-empty title?}
    fact --> text{text is one line?}
    fact --> source{source is absent or a non-empty ID?}
    section -- no --> err[SE exception naming the field]
    text -- no --> err
    source -- no --> err
    section -- yes --> ok[Frozen DrawnFact]
    text -- yes --> ok
    source -- yes --> ok
```

1. **The fact is read.** [`DrawnFact`](drawing/fact/fact.py) takes a `section`, the title of a section of the template
   without its hashes, a `text` and an optional `source`. Its `text` folds its line breaks, and an empty `source` is refused
   while an absent one is `None`.

### The contradiction models

A candidate is a [`ContradictionCandidate`](contradiction/candidate/candidate.py): two [`ContradictionStatement`](contradiction/statement/statement.py)s
on two different pages, the IDs they share, and a `ContradictionStatus`, `possible` at first, then `confirmed` or
`cleared` once the agent has judged it. Each statement keeps its page, its line, its text, its IDs and its
[`StatementValue`](contradiction/value/value.py)s. A value has a `ContradictionValueKind` (`enum`, `limit`, `modal` or
`number`), its canonical unit key when it has one, the value and the span of the line it was read from. The spellings of
the units, the limits and the modals come from [`ContradictionVocabulary`](contradiction/vocabulary/vocabulary.py), which
reads the `spec-contradiction` section of `app.yaml`.

```mermaid
classDiagram
    class ContradictionCandidate {
        first ContradictionStatement
        second ContradictionStatement
        shared_ids List
        status ContradictionStatus
    }
    class ContradictionStatement {
        page str
        line int
        text str
        ids List
        values List
    }
    class StatementValue {
        kind ContradictionValueKind
        unit str
        value str
        span str
    }
    class ContradictionVocabulary {
        units Dict
        limits Dict
        modals Dict
    }
    ContradictionCandidate --> ContradictionStatement : first and second
    ContradictionStatement --> StatementValue : values
    ContradictionVocabulary ..> StatementValue : reads the spellings of
```

- **Every field has a validator that raises its own exception.** A statement refuses a text that is empty or runs over
  one line, a list of no IDs, and a list of values that are not values. A value refuses a kind that is not a
  `ContradictionValueKind`, a unit that is not a kebab-case key, and a value or a span that is empty or runs over one line.
- **A candidate compares two pages, never one.** A candidate whose two statements are on the same page is refused by
  `SEContradictionCandidateSamePage`, so the search only ever sets two pages against each other.
- **The vocabulary is checked when it is read.** Its units, limits and modals must each be a mapping with at least one
  entry, or its own exceptions refuse it, so a bad `app.yaml` stops the search and does not give wrong values.
- **The models never log.** The text of a statement is never written to a log, and nothing here logs a value.

### The glossary term

One term of the glossary is a [`GlossaryTerm`](glossary/term/term.py), read from one row of the table of terms of the
glossary page ([E-F4-04](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-04-glossary-term.md)). The model forbids extra keys and is frozen. Each field
is stripped and checked by its own validator, and a cross-field check refuses an alias that is the term itself.

| Model | Field | Rule | Default |
| --- | --- | --- | --- |
| `GlossaryTerm` | `term` | A non-empty string on one line | none, required |
| | `definition` | A non-empty string | none, required |
| | `aliases` | A list of distinct non-empty strings on one line, none equal to another or to the term ignoring case | empty list |
| | `pages` | A list of distinct non-empty strings, the ids of the pages that use the term | empty list |

| Model | Base and field exceptions |
| --- | --- |
| `GlossaryTerm` | [`SEInvalidGlossaryTermException`](glossary/term/exception/glossary_term_exceptions.py) and `SEGlossaryTermInvalidAliases`, `SEGlossaryTermInvalidDefinition`, `SEGlossaryTermInvalidPages`, `SEGlossaryTermInvalidTerm` |

The glossary reader leaves `pages` empty, and no check fills it yet.

### The mock-up models

```mermaid
flowchart LR
    row[States row of a screen page] --> state[ScreenState]
    state --> mock[Mockup: one file to draw]
    mock --> result[MockupResult: the outcome of one run]
    file[Mock-up file] --> render[MockupRender: what the browser reported]
    catalog[spec-mockup privacy of app.yaml] --> privacy[MockupPrivacy]
    privacy --> finding[PrivacyFinding: one datum found]
    state --> bad{fields valid?}
    mock --> bad
    bad -- no --> err[SE exception naming the field]
    bad -- yes --> ok[Pydantic model, extra keys refused]
```

1. **A state is read.** [`ScreenState`](mockup/state/state.py) is one row of the States section of a screen page: its
   screen, owner, state, personas, entities, links, devices, images, page and line. Each field has its own validator,
   for instance `validate_screen` for the screen ID and `validate_images` for `generated` or `none: <reason>`, and a
   refused value raises the exception of that field, `SEScreenStateInvalid<Field>` or the matching one.
2. **A mock-up is named.** [`Mockup`](mockup/mockup.py) holds the relative path of one HTML file, its screen, state,
   interface, device and persona, the digest of its sources (`validate_sources`, a `sha256:` digest) and what generated
   it. A path that is absolute, has a drive letter or leaves the project is refused.
3. **A result is recorded.** [`MockupResult`](mockup/result/result.py) is what one run did with one mock-up: its path,
   its screen, state, device and persona, its `MockupOutcome` and an optional message. The outcome is the enum
   [`MockupOutcome`](mockup/enums.py): `failed`, `kept`, `skeleton` or `written`.
4. **The browser's view is kept.** [`MockupRender`](mockup/render/render.py) holds the path of the file opened, and the
   console errors, the failed requests and the blocked requests the page reported. Its `is_clean` tells whether the page
   raised no problem at all.
5. **The privacy catalogue is read.** [`MockupPrivacy`](mockup/privacy/privacy.py) holds the reserved domains, the
   reserved top-level domains and the fictional phone prefixes, which must be digits only. It is read from the
   `spec-mockup` `privacy` section of `app.yaml`.
6. **A finding is kept.** [`PrivacyFinding`](mockup/privacy/finding/finding.py) holds one datum found in the visible text
   of a page, its `PrivacyKind` (`card`, `email` or `phone`, in [`privacy/enums.py`](mockup/privacy/enums.py)) and its
   text. The text is never logged, only its kind and its count.
7. **The exceptions.** Each model has its base, `SEInvalidScreenStateException`, `SEInvalidMockupException`,
   `SEInvalidMockupResultException`, `SEInvalidMockupRenderException`, `SEInvalidMockupPrivacyException` or
   `SEInvalidPrivacyFindingException`, and one exception per field, in its `exception/` folder.

### The capture and screenshot models

```mermaid
flowchart LR
    caps[CaptureCapabilities of a tool] --> fits{fits kind, engine and origin?}
    fits -- no --> notcap[ScreenshotResult: not-captured]
    fits -- yes --> request[CaptureRequest: one screen state]
    shot[Screenshot: one PNG to take] --> request
    request --> result[CaptureResult: the PNG written]
    result --> entry[ScreenshotEntry: one row]
    entry --> manifest[ScreenshotManifest with_entries]
    manifest --> file[gui-manifest.json]
    result --> outcome[ScreenshotResult: written]
```

1. **A tool declares what it photographs.** [`CaptureCapabilities`](capture/capability/capability.py) is the answer of a
   capture tool to `capabilities`: its `version_major` (at least `1`) and `version_minor` (at least `0`), the lists `kinds`,
   `engines`, `origins` and `features`, read from the kebab-case keys of the file. Its `fits` method returns `True` only when
   the kind, the engine and the origin are all listed. The features are the enum [`CaptureFeature`](capture/enums.py):
   `full-page` and `gestures`. The origins are the enum [`CaptureOrigin`](capture/enums.py): `application` and `mock-up`.
2. **A request is built.** [`CaptureRequest`](capture/request/request.py) holds one screen state to photograph: the interface,
   its kind, engine and origin, the `target` file, the `screen` and `state`, the `device` (a `DeviceConfig`), the `theme`,
   `locale`, `timezone` and `clock`, the `output` PNG and the `timeout_s` in seconds. Each field has its own validator, and a
   refused value raises the exception of that field, `SECaptureRequestInvalid<Field>`.
3. **A result is recorded.** [`CaptureResult`](capture/result/result.py) holds the `output`, the `width_px` and `height_px`, the
   `digest` (SHA-256) of the PNG, the `browser`, the `system`, the `duration_ms`, and the lists `blocked_requests` and
   `warnings`, both empty by default.
4. **A screenshot is named.** [`Screenshot`](screenshot/screenshot.py) is one PNG to take: its `path`, its `origin`, its
   `screen`, `state`, optional `persona`, `interface`, `device`, `theme`, the `mockup` it is drawn from and the `sources`
   digest, which must be a `sha256:` digest.
5. **A row is kept.** [`ScreenshotEntry`](screenshot/manifest/entry/entry.py) is one row of the manifest: the same keys as a
   screenshot, with the `width_px`, `height_px`, `digest`, `browser` and `system` of the PNG written. An entry also keeps its `origin` (`CaptureOrigin`: `mock-up` by default, or
   `application` for a screenshot of a running application), its `account`, the name of the test account the screen inventory says reached the
   screen (a capture reads no credential), and its `route`, the route of the application (both `null` for a mock-up). The `origin` is set by
   [UC-F10-07](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md),
   the `account` must be a test account ([BR-F10-06](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)),
   and the keys are described in [E-F10-04](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md).
   The manifest,
   [`ScreenshotManifest`](screenshot/manifest/manifest.py), holds the `version` and the `entries`, sorted by path, with each
   path once. Its `entry(path)` method finds a row, and `with_entries(entries)` returns a new manifest where the given rows
   replace the ones with the same path and the others are kept.
6. **An outcome is recorded.** [`ScreenshotResult`](screenshot/result/result.py) is what one run did with one screenshot: its
   path, screen, state, optional persona, device, theme, its `outcome` and an optional `message`. The outcome is the enum
   [`ScreenshotOutcome`](screenshot/enums.py): `failed`, `kept`, `not-captured` or `written`. The report format is the enum
   `ScreenshotReportFormat`, `json` or `text`.
7. **The models are frozen, with kebab-case keys.** Every model forbids extra keys and is frozen. The keys of a file are
   kebab-case (`width-px`, `timeout-s`), and the model reads them by alias, so the Python names stay snake_case.

[`SpecScreenshots`](../../../module/spec/screenshot/screenshot.py) builds and reads every model above, and
[`BrowserCapture`](../../../module/spec/capture/browser/browser.py) takes each request with the models of `capture/`. The command
`hscaffold spec gui screenshots` ([UC-F10-04](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md)) runs them.

**The `gui-manifest.json` of one screenshot**, with its keys in kebab-case and a shortened digest:

```json
{
  "version": 1,
  "entries": [
    {
      "path": "docs/specs/04-ux/screenshots/f06/s-f6-01-pipeline-empty-desktop-dark.png",
      "screen": "S-F6-01",
      "state": "empty",
      "persona": null,
      "device": "desktop",
      "theme": "dark",
      "sources": "sha256:41ab...",
      "width-px": 1440,
      "height-px": 900,
      "digest": "sha256:9c0e...",
      "browser": "chromium 130",
      "system": "linux",
      "origin": "mock-up",
      "account": null,
      "route": null
    }
  ]
}
```

### The exceptions

Each model has its base and one exception per field, in its `exception/` folder, re-exported by the package.

| Model | Base and field exceptions |
| --- | --- |
| `CaptureCapabilities` | [`SEInvalidCaptureCapabilitiesException`](capture/capability/exception/capture_capabilities_exceptions.py) and `SECaptureCapabilitiesInvalid` for each of `engines`, `features`, `kinds`, `origins`, `version_major` and `version_minor` |
| `CaptureRequest` | [`SEInvalidCaptureRequestException`](capture/request/exception/capture_request_exceptions.py) and `SECaptureRequestInvalid` for each of its fields, such as `Clock`, `Device`, `Interface` and `TimeoutS` |
| `CaptureResult` | [`SEInvalidCaptureResultException`](capture/result/exception/capture_result_exceptions.py) and `SECaptureResultInvalid` for each of its fields, such as `Digest`, `DurationMs` and `WidthPx` |
| `Screenshot` | [`SEInvalidScreenshotException`](screenshot/exception/screenshot_exceptions.py) and `SEScreenshotInvalid` for each of `Device`, `Interface`, `Mockup`, `Origin`, `Path`, `Persona`, `Screen`, `Sources`, `State` and `Theme` |
| `ScreenshotManifest` | [`SEInvalidScreenshotManifestException`](screenshot/manifest/exception/screenshot_manifest_exceptions.py), `SEScreenshotManifestInvalidEntries` and `SEScreenshotManifestInvalidVersion` |
| `ScreenshotEntry` | [`SEInvalidScreenshotEntryException`](screenshot/manifest/entry/exception/screenshot_entry_exceptions.py) and `SEScreenshotEntryInvalid` for each of its fields, such as `Digest`, `Path` and `WidthPx` |
| `ScreenshotResult` | [`SEInvalidScreenshotResultException`](screenshot/result/exception/screenshot_result_exceptions.py) and `SEScreenshotResultInvalid` for `Device`, `Message`, `Outcome`, `Path`, `Persona`, `Screen`, `State` and `Theme` |
| `FreshnessFinding` | [`SEInvalidFreshnessFindingException`](freshness/finding/exception/freshness_finding_exceptions.py) and `SEFreshnessFindingInvalidCheck`, `SEFreshnessFindingInvalidDevice`, `SEFreshnessFindingInvalidHint`, `SEFreshnessFindingInvalidMessage`, `SEFreshnessFindingInvalidPath`, `SEFreshnessFindingInvalidPersona`, `SEFreshnessFindingInvalidProblem`, `SEFreshnessFindingInvalidScreen`, `SEFreshnessFindingInvalidState`, `SEFreshnessFindingInvalidStatus` and `SEFreshnessFindingInvalidTheme` |

### The freshness models

The freshness check of [`module/spec/freshness/`](../../../module/spec/freshness/freshness.py) reports its gaps as one model,
`FreshnessFinding` ([`finding/finding.py`](freshness/finding/finding.py)), which is one row of the report of
[S-F10-01](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md).
Each finding names what it is about, with the screen, state, persona, device, theme, path and hint it has, and it is frozen and
forbids unknown keys. Its fields are validated one by one: a screen ID must match `S-F<n>-<nn>`, a state, device or theme is a
single word, and a persona is `U<n>`. A path that starts with a drive letter is refused, so that a report reads the same on
every system.

The enums of the folder are in [`freshness/enums.py`](freshness/enums.py):

- `FreshnessCheck`, the check that made the finding: `manifest`, `mock-up`, `page` or `screenshot`;
- `FreshnessProblem`, what is wrong: `invalid`, `missing`, `not-captured`, `orphaned`, `stale`, `unreadable` or `wrong-size`;
- `FreshnessReportFormat`, the format of the report: `json` or `text`;
- `FreshnessStatus`, the weight of the finding: `fail`, which fails the check, or `note`, which does not.

```mermaid
flowchart LR
    flow[SpecFreshness] --> finding[FreshnessFinding]
    finding --> check[FreshnessCheck]
    finding --> problem[FreshnessProblem]
    finding --> status[FreshnessStatus]
    flow --> format[FreshnessReportFormat]
```

### The answer models

An agent answers a one-shot call with one structured answer, and that answer is a Pydantic model of this folder. The
one-shot call of the orchestrator, [`call.py`](../../../engine/orchestrator/run/agent/call/call.py), validates the answer
as the model its caller names, field by field: the first field it refuses raises the exception that names that field, so
a caller reads the reason from the exception (REQ-T06-20, [D59](../../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).
Each model forbids unknown keys, is frozen, and reads and writes its keys in kebab-case (D38).

```mermaid
flowchart LR
    call[One-shot agent call] --> model{Answer model}
    model --> field{Each field accepted?}
    field -- no --> err[Exception of the first refused field]
    field -- yes --> answer[Frozen answer]
```

- [`ContradictionJudgement`](contradiction/judgement/judgement.py) is the answer of the agent that judges whether two
  statements contradict each other (BR-F4-08). Its `contradiction` is a bool and its `reason` is optional.
- [`DuplicateJudgement`](duplicate/judgement/judgement.py) is the answer of the agent that judges whether two pages
  describe one persona or entity (BR-F4-14). Its `same` is a bool and its `reason` is optional.
- [`MockupDrawing`](mockup/drawing/drawing.py) is the answer of the agent that draws one mock-up: its `html`, a text that
  is not blank, kept as the agent gave it.
- [`GenerationReview`](generation/review/review.py) is the answer of the agent that reviews one generated page: its
  `accepted` is a bool, and its `unsourced` lists the statements of the page that the record does not hold.
- [`GenerationHandback`](generation/handback/handback.py) is the answer of the spec writer. The call removes its `status`
  key first, so the model holds no field.
- [`DataModelDraft`](data/model/draft/draft.py) is itself the answer of the data-modeller agent: the draft of the entities
  it writes, described in [`data/model/`](data/model/README.md).

A refused field has its own exception: `SEContradictionJudgementInvalidContradiction` for a `contradiction` that is not a
bool, `SEDuplicateJudgementInvalidSame` for a `same` that is not one, `SEMockupDrawingInvalidHtml` for a blank `html`, and
`SEGenerationReviewInvalidAccepted` and `SEGenerationReviewInvalidUnsourced` for the two fields of the review. Each family
is in its folder's `exception/` package.

## 🕸️ Code graph

![graphify graph of specs](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its most connected nodes are `ClarificationQuestion` (15 edges), `SpecKind` (15), `SpecChangeProposal` (13), `SEInvalidSpecChangeProposalException` (12), `ContradictionStatement` (12), `ClarificationFinding` (11), `ClarificationOption` (11), `SEInvalidSpecKindException` (11), `SpecTemplate` (11) and `ClarificationEdit` (10), the models of the clarification questions, the kinds, the change proposals, the contradiction statements and the templates.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/spec
```

## 📁 Structure

```text
spec/
├── __init__.py                              # The package of the specification models
├── check/
│   ├── __init__.py                          # The package of the check models
│   ├── enums.py                             # SpecCheckName: sections, ids, links, navigation or flowcharts; SpecReportFormat: json or text
│   └── finding/
│       ├── __init__.py                      # The package of the finding model
│       ├── finding.py                       # SpecFinding: one breach, with its page, its line, its check and its message
│       └── exception/                       # Re-exports the exceptions, sorted, and the base and one per field
├── capture/
│   ├── __init__.py                          # The package of the capture models
│   ├── enums.py                             # CaptureFeature: full-page or gestures; CaptureOrigin: application or mock-up
│   ├── capability/
│   │   ├── __init__.py                      # The package of the capture capabilities model
│   │   ├── capability.py                    # CaptureCapabilities: what one capture tool photographs, with fits
│   │   └── exception/                       # The base and one exception per field
│   ├── request/
│   │   ├── __init__.py                      # The package of the capture request model
│   │   ├── request.py                       # CaptureRequest: one screen state to photograph, with its device, theme, clock and output
│   │   └── exception/                       # The base and one exception per field
│   └── result/
│       ├── __init__.py                      # The package of the capture result model
│       ├── result.py                        # CaptureResult: the PNG written, its size, its digest, its browser and its duration
│       └── exception/                       # The base and one exception per field
├── change/
│   ├── __init__.py                          # The package of the change models
│   ├── enums.py                             # SpecChangeState: open, merged or archived
│   ├── contradiction/
│   │   ├── __init__.py                      # The package of the contradiction model
│   │   ├── contradiction.py                 # SpecChangeContradiction: two statements that disagree, with the options that settle them
│   │   └── exception/                       # The base and its exceptions, one per field
│   ├── text/
│   │   ├── __init__.py                      # The package of the change text model
│   │   ├── text.py                          # SpecChangeText: the whole new text of one file, with its absolute path
│   │   └── exception/                       # The base and its exceptions, one per field
│   ├── item/
│   │   ├── __init__.py                      # The package of the change item model
│   │   ├── item.py                          # SpecChangeItem: one page of a change, with its whole new text
│   │   └── exception/                       # The base and its exceptions
│   └── proposal/
│       ├── __init__.py                      # The package of the change proposal model
│       ├── proposal.py                      # SpecChangeProposal: the pages a change adds, modifies and removes
│       └── exception/                       # The base and its exceptions
├── clarification/
│   ├── __init__.py                          # The package of the clarification models
│   ├── enums.py                             # ClarificationAnswer, ClarificationCheck and ClarificationMode
│   ├── edit/
│   │   ├── __init__.py                      # The package of the clarification edit model
│   │   ├── edit.py                          # ClarificationEdit: the replacement of one line of one page
│   │   └── exception/                       # The base and one exception per field
│   ├── finding/
│   │   ├── __init__.py                      # The package of the clarification finding model
│   │   ├── finding.py                       # ClarificationFinding: one semantic problem, with the options that settle it
│   │   └── exception/                       # The base and one exception per field
│   ├── option/
│   │   ├── __init__.py                      # The package of the clarification option model
│   │   ├── option.py                        # ClarificationOption: one answer proposed for a question, with its further edits
│   │   └── exception/                       # The base and one exception per field
│   └── question/
│       ├── __init__.py                      # The package of the clarification question model
│       ├── question.py                      # ClarificationQuestion: a finding put to the person, with its answer
│       └── exception/                       # The base and one exception per field
├── data/
│   └── model/
│       └── section/                         # PageSection: one section of an entity page, its heading and its body lines
├── contradiction/
│   ├── __init__.py                          # The package of the contradiction models
│   ├── enums.py                             # ContradictionStatus: cleared, confirmed or possible; ContradictionValueKind: enum, limit, modal or number
│   ├── candidate/
│   │   ├── __init__.py                      # The package of the candidate model
│   │   ├── candidate.py                     # ContradictionCandidate: two statements of two pages, the IDs they share and the status
│   │   └── exception/                       # The base and its exceptions, one per field and the same-page refusal
│   ├── citation/
│   │   ├── __init__.py                      # The package of the line citation model
│   │   ├── citation.py                      # LineCitation: the IDs one line of a page cites, with the line number
│   │   └── exception/                       # The base and its exceptions, one per field
│   ├── judgement/
│   │   ├── __init__.py                      # The package of the contradiction judgement model
│   │   ├── judgement.py                     # ContradictionJudgement: the agent's answer, whether two statements contradict each other
│   │   └── exception/                       # The base and one exception per field
│   ├── statement/
│   │   ├── __init__.py                      # The package of the statement model
│   │   ├── statement.py                     # ContradictionStatement: one line of a page, with its IDs and its values
│   │   └── exception/                       # The base and its exceptions, one per field
│   ├── value/
│   │   ├── __init__.py                      # The package of the value model
│   │   ├── value.py                         # StatementValue: one value read from a line, with its kind, unit and span
│   │   └── exception/                       # The base and its exceptions, one per field
│   └── vocabulary/
│       ├── __init__.py                      # The package of the vocabulary model
│       ├── vocabulary.py                    # ContradictionVocabulary: the spellings of the units, the limits and the modals
│       └── exception/                       # The base and its exceptions, one per field
├── coverage/
│   ├── __init__.py                          # The package of the coverage models
│   ├── enums.py                             # SpecCoverageState: covered, empty, invalid, missing or stale
│   ├── finding/
│   │   ├── __init__.py                      # The package of the coverage finding model
│   │   ├── finding.py                       # SpecCoverageFinding: one problem found in the coverage file
│   │   └── exception/                       # The base and one exception per field
│   └── row/
│       ├── __init__.py                      # The package of the coverage row model
│       ├── row.py                           # SpecCoverageRow: one row, mapping an item to the page that covers it
│       └── exception/                       # The base and one exception per field
├── drawing/
│   ├── __init__.py                          # The package of the drawing models
│   └── fact/
│       ├── __init__.py                      # The package of the drawn fact model
│       ├── fact.py                          # DrawnFact: one fact drawn from the code for a section of a page
│       └── exception/                       # The base and one exception per field
├── id/
│   ├── __init__.py                          # The package of the ID model
│   ├── id.py                                # SpecId: one ID of a page, with its text and its slug
│   └── exception/                           # The base and one exception per field
├── duplicate/
│   ├── __init__.py                          # The package of the duplicate models
│   ├── enums.py                             # DuplicateKind: entity or persona; DuplicateReason: alias, fields, name or use-cases; DuplicateStatus: cleared, confirmed or possible
│   ├── judgement/
│   │   ├── __init__.py                      # The package of the duplicate judgement model
│   │   ├── judgement.py                     # DuplicateJudgement: the agent's answer, whether two pages describe one thing
│   │   └── exception/                       # The base and one exception per field
│   └── pair/
│       ├── __init__.py                      # The package of the duplicate pair model
│       ├── pair.py                          # DuplicatePair: two persona pages or two entity pages that may describe one thing
│       └── exception/                       # The base and one exception per field, and the same-page refusal
├── generation/
│   ├── handback/
│   │   ├── __init__.py                      # The package of the generation handback model
│   │   ├── handback.py                      # GenerationHandback: the spec writer's answer, which holds no field
│   │   └── exception/                       # The base of the handback
│   └── review/
│       ├── __init__.py                      # The package of the generation review model
│       ├── review.py                        # GenerationReview: the reviewer's answer on one page, with the statements the record does not hold
│       └── exception/                       # The base and one exception per field
├── glossary/
│   ├── __init__.py                          # The package of the glossary models
│   └── term/
│       ├── __init__.py                      # The package of the glossary term model
│       ├── term.py                          # GlossaryTerm: one term of the glossary, with its definition and its aliases
│       └── exception/                       # The base and one exception per field
├── impact/
│   ├── __init__.py                          # The package of the impact models
│   ├── enums.py                             # SpecCitationKind: file, page, task, test or ticket; SpecImpactFormat: json or text
│   └── citation/
│       ├── __init__.py                      # The package of the citation model
│       ├── citation.py                      # SpecCitation: one line of one file that cites asked IDs
│       └── exception/                       # The base and one exception per field
├── inventory/
│   ├── __init__.py                          # The package of the inventory models
│   └── item/
│       ├── __init__.py                      # The package of the inventory item model
│       ├── item.py                          # SpecInventoryItem: one item of the code the inventory lists
│       └── exception/                       # The base and one exception per field
├── kind/
│   ├── __init__.py                          # The package of the kind model
│   ├── enums.py                             # SpecOwnerKind: functional, technical or none
│   ├── kind.py                              # SpecKind: one kind of page of kinds.yaml
│   └── exception/                           # The base and one exception per field
├── mockup/
│   ├── __init__.py                          # The package of the mock-up models
│   ├── drawing/
│   │   ├── __init__.py                      # The package of the mock-up drawing model
│   │   ├── drawing.py                       # MockupDrawing: the agent's answer, the HTML of one mock-up
│   │   └── exception/                       # The base and one exception per field
│   ├── enums.py                             # MockupOutcome: failed, kept, skeleton or written; MockupReportFormat: json or text
│   ├── mockup.py                            # Mockup: one mock-up to draw, with its path, screen, state, device, persona and sources
│   ├── exception/                           # The base and one exception per field
│   ├── privacy/
│   │   ├── __init__.py                      # The package of the privacy catalogue model
│   │   ├── enums.py                         # PrivacyKind: card, email or phone
│   │   ├── privacy.py                       # MockupPrivacy: the reserved domains, the reserved top-level domains and the fictional prefixes
│   │   ├── exception/                       # The base and one exception per field
│   │   └── finding/
│   │       ├── __init__.py                  # The package of the finding model
│   │       ├── finding.py                   # PrivacyFinding: one real-looking datum found in the visible text
│   │       └── exception/                   # The base and one exception per field
│   ├── render/
│   │   ├── __init__.py                      # The package of the render model
│   │   ├── render.py                        # MockupRender: what the browser reported when it opened one file
│   │   └── exception/                       # The base and one exception per field
│   ├── result/
│   │   ├── __init__.py                      # The package of the result model
│   │   ├── result.py                        # MockupResult: what one run did with one mock-up
│   │   └── exception/                       # The base and one exception per field
│   └── state/
│       ├── __init__.py                      # The package of the screen state model
│       ├── state.py                         # ScreenState: one row of the States section of a screen page
│       └── exception/                       # The base and one exception per field
├── page/
│   ├── __init__.py                          # The package of the page request model
│   ├── enums.py                             # SpecPageVariant: list, the variant of a page
│   ├── request.py                           # SpecPageRequest: the kind, the owner, the title and the variant of one page
│   └── exception/                           # The base and one exception per field
├── retro/
│   ├── __init__.py                          # The package of the retro-spec models
│   ├── note/
│   │   ├── __init__.py                      # The package of the retro note model
│   │   ├── note.py                          # RetroNote: one line a retro-spec agent reports
│   │   └── exception/                       # The base and one exception per field
│   └── report/
│       ├── __init__.py                      # The package of the retro report model
│       ├── enums.py                         # RetroRole: reviewer or writer
│       ├── report.py                        # RetroReport: what one agent reports about one owner
│       └── exception/                       # The base and one exception per field
├── screenshot/
│   ├── __init__.py                          # The package of the screenshot models
│   ├── enums.py                             # ScreenshotOutcome: written, kept, failed or not-captured; ScreenshotReportFormat: json or text
│   ├── screenshot.py                        # Screenshot: one PNG to take, from one mock-up, state, device and theme
│   ├── exception/                           # The base and one exception per field
│   ├── manifest/
│   │   ├── __init__.py                      # The package of the manifest model
│   │   ├── manifest.py                      # ScreenshotManifest: the gui-manifest.json, with entry and with_entries
│   │   ├── entry/
│   │   │   ├── __init__.py                  # The package of the manifest entry model
│   │   │   ├── entry.py                     # ScreenshotEntry: one row of the manifest, one PNG with its digest and its sources
│   │   │   └── exception/                   # The base and one exception per field
│   │   └── exception/                       # The base and one exception per field
│   └── result/
│       ├── __init__.py                      # The package of the screenshot result model
│       ├── result.py                        # ScreenshotResult: what one run did with one screenshot
│       └── exception/                       # The base and one exception per field
├── freshness/
│   ├── __init__.py                          # The package of the freshness model
│   ├── enums.py                             # FreshnessCheck, FreshnessProblem, FreshnessReportFormat and FreshnessStatus
│   └── finding/
│       ├── __init__.py                      # The package of the finding model
│       ├── finding.py                       # FreshnessFinding: one row of the freshness report, validated field by field
│       └── exception/                       # Re-exports the exceptions, and the base and one per field
├── template/
    ├── __init__.py                          # The package of the template model
    ├── enums.py                             # SpecTemplateKind: page or readme
    ├── template.py                          # SpecTemplate: one entry of templates.yaml
    └── exception/                           # Re-exports the exceptions, sorted, and the base and one per field
└── wording/
    ├── __init__.py                          # The package of the wording catalogue model
    └── catalog/
        ├── __init__.py                      # The package of the catalogue model
        ├── catalog.py                       # WordingCatalog: the spec-wording section of app.yaml, validated field by field
        └── exception/                       # Re-exports the exceptions, and the base and one per field
```

## 🧪 Testing

```bash
uv run pytest tests/model/module/spec -n 2
```

## 📖 Related documentation

- [E-F4-05, the change proposal](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md)
- [E-F4-04, the glossary term](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-04-glossary-term.md), and [BR-F4-10, one term, one word](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md)
- [E-F4-06, the clarification question](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), and [BR-F4-08, the semantic checks ask and never change the behaviour](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
- [UC-F4-02, create a page with its next free ID](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), and [E-F4-02, the specification ID](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-02-specification-id.md)
- [UC-F4-03, check the specifications](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), and its report [S-F4-01](../../../../../docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md)
- [UC-F4-05, specify existing code from the code](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md), [UC-F4-06, gate the code a change adds](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md) and [UC-F4-07, collect the findings of a retro-spec run](../../../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md)
- [E-F4-03, the coverage row](../../../../../docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md)
- [I-T07-01, the template and override layout](../../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)
- [D25, the specification templates adapted to a developer tool](../../../../../docs/specs/06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md)
- [BR-F4-07, every use case and every flow has its flowchart](../../../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)
- [D37, Pydantic models, layers and no classmethods](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)
- [`model/engine/managed/`](../../engine/managed/README.md), the models of managed files, which share the same conventions

- [I-T12-01, the capture interface](../../../../../docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md), [E-F10-04, the screenshot](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md), [BR-F10-04, a screenshot is redrawn when its specification changes](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [REQ-T12-06, stable screenshots](../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md) and [UC-F10-04, take the screenshots of the mock-ups](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md).
- [UC-F10-03, generate the mock-up of every screen state](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), and the mock-up
  [E-F10-03](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md).
- [BR-F10-03, mock-ups show fictional data](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md), and [BR-F10-06, screenshots never show real personal data](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md).
- [REQ-T12-01, mock-ups rendered by a headless browser](../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md).
- [REQ-T06-20, one-off agent calls go through one engine path with a typed answer](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md).
- [D59, one path for every one-off agent call](../../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md).
